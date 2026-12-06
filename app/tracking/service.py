"""Application tracking: state machine, approvals, audit log, statistics."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import (
    ACTIVE_STATUSES,
    ApplicationApproval,
    ApplicationLog,
    DiscoveredJob,
    JobApplication,
    JobMatchScore,
    TRANSITIONS,
    utcnow,
)

log = logging.getLogger(__name__)


class TransitionError(ValueError):
    pass


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# --------------------------------------------------------------------------
# Audit log
# --------------------------------------------------------------------------
def log_event(
    session: Session,
    application: JobApplication | None,
    event: str,
    message: str = "",
    level: str = "info",
    meta: dict[str, Any] | None = None,
) -> ApplicationLog:
    row = ApplicationLog(
        application_id=application.id if application else None,
        level=level,
        event=event,
        message=message[:4000],
        meta=meta or {},
    )
    session.add(row)
    session.flush()
    return row


# --------------------------------------------------------------------------
# Applications
# --------------------------------------------------------------------------
def find_application(session: Session, job_id: int, profile_id: int) -> JobApplication | None:
    return session.scalar(
        select(JobApplication).where(
            JobApplication.job_id == job_id, JobApplication.profile_id == profile_id
        )
    )


def get_or_create_application(
    session: Session,
    job: DiscoveredJob,
    profile_id: int,
    score: float = 0.0,
    workflow: str = "manual",
) -> tuple[JobApplication, bool]:
    existing = find_application(session, job.id, profile_id)
    if existing:
        return existing, False

    application = JobApplication(
        job_id=job.id,
        profile_id=profile_id,
        workflow=workflow,
        status="matched",
        match_score=score,
        status_history=[{"status": "matched", "at": _now().isoformat(), "note": "created"}],
    )
    session.add(application)
    session.flush()
    log_event(session, application, "application.created", f"Application row created for job {job.id}")
    return application, True


def transition(
    session: Session,
    application: JobApplication,
    status: str,
    note: str = "",
    source: str = "agent",
) -> JobApplication:
    if status == application.status:
        return application
    allowed = TRANSITIONS.get(application.status, set())
    if status not in allowed:
        raise TransitionError(f"Cannot move application {application.id} from {application.status} to {status}")

    previous = application.status
    application.status = status
    if status == "submitted":
        application.submitted_at = _now()
    if status == "submission_confirmed":
        application.confirmed_at = _now()
    history = list(application.status_history or [])
    history.append({"status": status, "from": previous, "at": _now().isoformat(), "note": note, "source": source})
    application.status_history = history
    log_event(session, application, f"status.{status}", note or f"{previous} -> {status}", meta={"source": source})
    session.flush()
    return application


def record_submission(
    session: Session,
    application: JobApplication,
    confirmation_ref: str = "",
    confirmation_text: str = "",
    evidence: bool = True,
) -> JobApplication:
    """Mark submitted only when there is evidence of a real submission."""
    if not evidence:
        log_event(
            session,
            application,
            "submission.unconfirmed",
            "Submit was attempted but no confirmation evidence was found.",
            level="warning",
        )
        application.last_error = "Submit clicked without confirmation evidence; needs human review."
        session.flush()
        return application

    application.confirmation_ref = confirmation_ref[:200]
    application.confirmation_text = confirmation_text[:2000]
    if application.status != "submitted":
        transition(session, application, "submitted", note=f"Confirmation evidence: {confirmation_ref or 'page confirmation'}")
    return application


def confirm_submission(
    session: Session, application: JobApplication, ref: str = "", text: str = "", by: str = "human"
) -> JobApplication:
    if application.status == "prepared" or application.status == "ready_for_manual":
        transition(session, application, "submitted", note=f"Human submitted manually ({by})", source=by)
    if application.status == "submitted":
        application.confirmation_ref = ref or application.confirmation_ref
        application.confirmation_text = text or application.confirmation_text
        transition(session, application, "submission_confirmed", note=f"Confirmed by {by}", source=by)
    return application


def set_interview(session: Session, application: JobApplication, when: datetime | None = None, note: str = "") -> JobApplication:
    application.interview_at = when
    if application.status not in {"interview_scheduled"}:
        if application.status != "submission_confirmed":
            transition(session, application, "submission_confirmed", note="Interview received", source="human")
        transition(session, application, "interview_scheduled", note=note or "Interview scheduled", source="human")
    session.flush()
    return application


# --------------------------------------------------------------------------
# Approvals
# --------------------------------------------------------------------------
def request_approval(
    session: Session,
    application: JobApplication,
    question: str,
    kind: str = "submit",
    proposed_answer: str = "",
    field_name: str = "",
) -> ApplicationApproval:
    existing = session.scalar(
        select(ApplicationApproval).where(
            ApplicationApproval.application_id == application.id,
            ApplicationApproval.kind == kind,
            ApplicationApproval.field_name == field_name,
            ApplicationApproval.status == "pending",
        )
    )
    if existing:
        return existing

    row = ApplicationApproval(
        application_id=application.id,
        kind=kind,
        question=question,
        proposed_answer=proposed_answer,
        field_name=field_name,
        status="pending",
    )
    session.add(row)
    session.flush()
    log_event(session, application, "approval.requested", question, meta={"kind": kind, "field": field_name})
    return row


def decide_approval(
    session: Session,
    approval: ApplicationApproval,
    approved: bool,
    note: str = "",
    decided_by: str = "human",
) -> ApplicationApproval:
    approval.status = "approved" if approved else "rejected"
    approval.decided_at = _now()
    approval.decided_by = decided_by
    approval.note = note
    application = session.get(JobApplication, approval.application_id)
    if application:
        log_event(
            session,
            application,
            "approval.decided",
            f"{'Approved' if approved else 'Rejected'}: {approval.question}",
            meta={"approval_id": approval.id, "note": note},
        )
    session.flush()
    return approval


def pending_approvals(session: Session) -> list[ApplicationApproval]:
    return session.scalars(
        select(ApplicationApproval).where(ApplicationApproval.status == "pending").order_by(ApplicationApproval.created_at.desc())
    ).all()


# --------------------------------------------------------------------------
# Queries / dashboard stats
# --------------------------------------------------------------------------
def _count(session: Session, model, *conditions) -> int:
    return int(session.scalar(select(func.count()).select_from(model).where(*conditions)) or 0)


def dashboard_stats(session: Session, target: int = 25) -> dict[str, Any]:
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)

    discovered_today = _count(session, DiscoveredJob, DiscoveredJob.first_seen_at >= today_start)
    active_jobs = _count(session, DiscoveredJob, DiscoveredJob.is_active.is_(True))
    verified_jobs = _count(session, DiscoveredJob, DiscoveredJob.verification_status == "verified")

    high = _count(session, JobMatchScore, JobMatchScore.band == "high_match")
    approval_band = _count(session, JobMatchScore, JobMatchScore.band == "approval_required")
    eligible = _count(session, JobMatchScore, JobMatchScore.eligibility == "eligible")

    by_status = dict(
        session.execute(select(JobApplication.status, func.count()).group_by(JobApplication.status)).all()
    )
    submitted_total = int(by_status.get("submitted", 0) + by_status.get("submission_confirmed", 0) + by_status.get("interview_scheduled", 0))
    submitted_today = _count(
        session, JobApplication, JobApplication.submitted_at.is_not(None), JobApplication.submitted_at >= today_start
    )

    pending = _count(session, ApplicationApproval, ApplicationApproval.status == "pending")
    manual_tasks = int(by_status.get("ready_for_manual", 0))

    return {
        "discovered_today": discovered_today,
        "active_jobs": active_jobs,
        "verified_jobs": verified_jobs,
        "high_match": high,
        "approval_band": approval_band,
        "eligible": eligible,
        "applications_total": sum(by_status.values()),
        "submitted_total": submitted_total,
        "submitted_today": submitted_today,
        "pending_approvals": pending,
        "manual_tasks": manual_tasks,
        "awaiting_human_verification": int(by_status.get("awaiting_human_verification", 0)),
        "failed": int(by_status.get("failed", 0)),
        "interviews": int(by_status.get("interview_scheduled", 0)),
        "by_status": by_status,
        "target": target,
    }


def recent_activity(session: Session, limit: int = 20) -> list[ApplicationLog]:
    return session.scalars(select(ApplicationLog).order_by(ApplicationLog.created_at.desc()).limit(limit)).all()


def pipeline_counts(session: Session) -> dict[str, int]:
    rows = session.execute(select(JobApplication.status, func.count()).group_by(JobApplication.status)).all()
    counts = {status: int(count) for status, count in rows}
    for status in ["prepared", "awaiting_approval", "awaiting_human_verification", "ready_for_manual", "submitted", "submission_confirmed", "interview_scheduled", "rejected", "failed"]:
        counts.setdefault(status, 0)
    return counts
