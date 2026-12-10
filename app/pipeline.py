"""Daily pipeline: discover → verify → match → prepare → apply → report."""

from __future__ import annotations

import logging
import time
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.apply.policy import decide_workflow
from app.apply.runner import attempt_application
from app.config import Settings, get_settings
from app.db.models import (
    AgentRun,
    DiscoveredJob,
    JobApplication,
    JobMatchScore,
)
from app.discovery.service import deep_verify, expire_stale, run_discovery
from app.domain.matching import run_matching
from app.domain.profile import Profile, load_profile, sync_profile_to_db
from app.materials.generator import generate_materials
from app.tracking import service as tracking
from app.tracking.reports import daily_report, send_email

log = logging.getLogger(__name__)


@dataclass
class RunOptions:
    discover: bool = True
    use_llm: bool = False
    dry_run: bool = True
    prepare: bool = True
    render_pdf: bool = True
    target: int | None = None
    max_prepare: int | None = None
    verify_top: int = 6
    job_ids: list[int] = field(default_factory=list)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _candidates(
    session: Session,
    profile_id: int,
    min_score: float,
    limit: int,
    job_ids: list[int] | None = None,
) -> list[tuple[DiscoveredJob, JobMatchScore]]:
    stmt = (
        select(DiscoveredJob, JobMatchScore)
        .join(JobMatchScore, JobMatchScore.job_id == DiscoveredJob.id)
        .outerjoin(JobApplication, JobApplication.job_id == DiscoveredJob.id)
        .where(
            DiscoveredJob.is_active.is_(True),
            JobMatchScore.profile_id == profile_id,
            JobMatchScore.total_score >= min_score,
            JobMatchScore.eligibility != "rejected",
            JobApplication.id.is_(None),
            DiscoveredJob.verification_status.in_(["verified", "verified_feed", "unverified", "needs_review", "demo"]),
        )
        .order_by(JobMatchScore.total_score.desc())
        .limit(limit)
    )
    if job_ids:
        stmt = stmt.where(DiscoveredJob.id.in_(job_ids))
    return [(job, score) for job, score in session.execute(stmt).all()]


def _prepare_one(
    session: Session,
    job: DiscoveredJob,
    score: JobMatchScore,
    profile: Profile,
    profile_row_id: int,
    settings: Settings,
    options: RunOptions,
    target: int,
) -> dict[str, Any]:
    decision = decide_workflow(
        job.url,
        score.total_score,
        score.eligibility,
        job.verification_status,
        settings,
    )

    application, created = tracking.get_or_create_application(
        session, job, profile_row_id, score=score.total_score, workflow=decision.workflow
    )
    if not created:
        return {"status": "skipped", "reason": "already tracked", "application_id": application.id}

    tracking.log_event(
        session,
        application,
        "workflow.decided",
        f"{decision.workflow}: {decision.reason}",
        meta={"policy": decision.policy, "can_submit": decision.can_submit},
    )

    generated = generate_materials(
        session,
        job,
        profile_row_id,
        profile,
        score,
        settings,
        render_pdf=options.render_pdf,
    )
    application.resume_id = generated.resume.id if generated.resume else None
    application.cover_letter_id = generated.cover_letter.id if generated.cover_letter else None

    try:
        tracking.transition(session, application, "prepared", note="Resume, cover letter and answers generated")
    except tracking.TransitionError:
        pass

    # Ask about every answer the agent does not know.
    if generated.answers:
        for answer in generated.answers.missing:
            tracking.request_approval(
                session,
                application,
                question=f"{answer.label}: {answer.source}",
                kind="answer",
                field_name=answer.field,
                proposed_answer="" if answer.status == "unknown" else answer.value,
            )

    outcome: dict[str, Any] = {"application_id": application.id, "score": score.total_score, "workflow": decision.workflow}

    if decision.can_submit and options.prepare and not options.dry_run:
        resume_path = generated.resume.file_path if generated.resume else None
        result = attempt_application(
            session,
            application,
            generated.answers,
            decision,
            resume_path,
            allow_submit=not options.dry_run,
            settings=settings,
            score=score,
        )
        outcome.update({"status": result.status, "message": result.message})
        if result.submitted:
            outcome["submitted"] = True
        return outcome

    if decision.workflow == "assisted" or (score.band == "approval_required" and decision.workflow != "manual"):
        tracking.transition(session, application, "awaiting_approval", note=decision.reason)
        tracking.request_approval(session, application, question=f"Approve applying to {job.title} at {job.company}?", kind="submit")
        outcome["status"] = "awaiting_approval"
    elif score.band == "approval_required":
        tracking.transition(session, application, "awaiting_approval", note="Score between 70 and 84: approval required")
        tracking.request_approval(
            session,
            application,
            question=f"Score {score.total_score:.1f}: approve preparing and applying to {job.title} at {job.company}?",
            kind="submit",
            proposed_answer="Review the description and approve if the role fits.",
        )
        outcome["status"] = "awaiting_approval"
    else:
        tracking.transition(session, application, "ready_for_manual", note="Manual handoff package ready")
        outcome["status"] = "ready_for_manual"

    return outcome


def run_daily(session: Session, settings: Settings | None = None, options: RunOptions | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    options = options or RunOptions()
    target = int(options.target or settings.daily_target)
    max_prepare = int(options.max_prepare or target)

    run = AgentRun(run_type="daily", dry_run=options.dry_run, status="running", started_at=_now())
    session.add(run)
    session.flush()

    started = time.monotonic()
    stats: dict[str, Any] = {
        "run_id": run.id,
        "dry_run": options.dry_run,
        "target": target,
        "started_at": run.started_at.strftime("%Y-%m-%d %H:%M:%S"),
        "prepared": 0,
        "automated_submitted": 0,
        "awaiting_approval": 0,
        "manual_tasks": 0,
        "failed": 0,
        "verification": {},
        "application_ids": [],
    }

    try:
        profile = load_profile(settings)
        profile_row = sync_profile_to_db(session, profile, settings)
        session.commit()

        if options.discover:
            log.info("Step 1/6: discovering jobs")
            stats["discovery"] = run_discovery(session, settings)
            session.commit()
        else:
            stats["discovery"] = {"fetched": 0, "new": 0, "updated": 0, "sources": [], "errors": []}

        log.info("Step 2/6: expiring stale listings")
        stats["expired"] = expire_stale(session, settings)
        session.commit()

        log.info("Step 3/6: scoring jobs")
        stats["matching"] = run_matching(
            session,
            profile_row,
            profile,
            settings,
            use_llm=options.use_llm,
            only_job_ids=options.job_ids or None,
            commit_every=100,
        )
        session.commit()

        stats["llm"] = (
            f"{settings.ollama_model}: {stats['matching'].get('llm_calls', 0)} call(s)"
            if options.use_llm
            else "disabled for this run (deterministic scoring)"
        )

        # Deep verification of the strongest candidates only (network politeness).
        if options.verify_top > 0:
            log.info("Step 4/6: deep-verifying top %s candidates", options.verify_top)
            top = _candidates(session, profile_row.id, float(settings.preference("daily", "min_score_to_prepare", default=70)), options.verify_top)
            verified = 0
            for job, _score in top:
                if job.source_key.startswith(("remotive", "jobicy", "himalayas", "arbeitnow", "rss", "wework")):
                    try:
                        deep_verify(session, job, settings=settings)
                        verified += 1
                    except Exception as exc:  # noqa: BLE001
                        log.warning("Deep verify failed for job %s: %s", job.id, exc)
            stats["verification"] = {"checked": len(top), "attempted": verified}
            session.commit()

        log.info("Step 5/6: preparing applications")
        min_score = float(settings.preference("daily", "min_score_to_prepare", default=70))
        candidates = _candidates(session, profile_row.id, min_score, max_prepare, options.job_ids or None)
        for job, score in candidates:
            try:
                with session.begin_nested():
                    outcome = _prepare_one(
                        session, job, score, profile, profile_row.id, settings, options, target
                    )
                if outcome.get("status") == "skipped":
                    continue
                stats["prepared"] += 1
                stats["application_ids"].append(outcome["application_id"])
                if outcome.get("submitted"):
                    stats["automated_submitted"] += 1
                elif outcome.get("status") == "awaiting_approval":
                    stats["awaiting_approval"] += 1
                else:
                    stats["manual_tasks"] += 1
            except Exception as exc:  # noqa: BLE001 - one job must not kill the run
                stats["failed"] += 1
                log.exception("Failed to prepare job %s: %s", job.id, exc)
                tracking.log_event(
                    None,
                    f"job.{job.id}.error",
                    f"{type(exc).__name__}: {exc}",
                    level="error",
                    meta={"traceback": traceback.format_exc()[-2000:]},
                )

        stats["duration_seconds"] = round(time.monotonic() - started, 1)
        stats["finished_at"] = _now().strftime("%Y-%m-%d %H:%M:%S")

        log.info("Step 6/6: writing report")
        report_path = daily_report(session, stats, settings)
        stats["report_path"] = str(report_path)

        run.status = "completed"
        run.stats = stats
        run.report_path = str(report_path)
        run.finished_at = _now()
        session.commit()

        summary = (
            f"Prepared {stats['prepared']} application(s) toward the {target}/day target "
            f"(automated submissions: {stats['automated_submitted']}, awaiting approval: "
            f"{stats['awaiting_approval']}, manual handoffs: {stats['manual_tasks']})."
        )
        send_email(f"Job agent: {stats['prepared']}/{target} prepared", summary + "\n\n" + (report_path.read_text(encoding="utf-8") if report_path.exists() else ""), settings)
        from app.notifications.telegram import notify_digest

        notify_digest(summary, day=str(_now().date()))
        return stats

    except Exception as exc:  # noqa: BLE001 - always record the failure
        run.status = "failed"
        run.error = f"{type(exc).__name__}: {exc}"
        run.finished_at = _now()
        stats["error"] = run.error
        session.commit()
        log.exception("Daily run failed")
        raise
