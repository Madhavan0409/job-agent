"""Persist deterministic match scores and role-family decisions."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import CandidateProfile, DiscoveredJob, JobMatchScore
from app.domain.llm import OllamaClient
from app.domain.profile import Profile
from app.domain.scoring import JobInput, SCORE_VERSION, ScoreBreakdown, score_job

log = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def to_job_input(job: DiscoveredJob) -> JobInput:
    return JobInput(
        title=job.title,
        description=job.description or "",
        company=job.company or "",
        location=job.location or "",
        remote=bool(job.remote),
        salary_text=job.salary_text or "",
        employment_type=job.employment_type or "",
        experience_text=job.experience_text or "",
        education_text=job.education_text or "",
        tags=list(job.tags or []),
        posted_at=job.posted_at,
        deadline=job.deadline,
        source_key=job.source_key or "",
        work_mode=getattr(job, "work_mode", "unknown") or "unknown",
        company_domain=getattr(job, "company_domain", "") or "",
        verification_level=getattr(job, "verification_level", "unverified") or "unverified",
    )


def persist_score(
    session: Session,
    job: DiscoveredJob,
    profile_row: CandidateProfile,
    breakdown: ScoreBreakdown,
) -> JobMatchScore:
    row = session.scalar(
        select(JobMatchScore).where(
            JobMatchScore.job_id == job.id,
            JobMatchScore.profile_id == profile_row.id,
            JobMatchScore.score_version == SCORE_VERSION,
        )
    )
    if row is None:
        row = JobMatchScore(job_id=job.id, profile_id=profile_row.id, score_version=SCORE_VERSION)
        session.add(row)

    row.total_score = breakdown.total
    row.skills_score = breakdown.skills
    row.education_score = breakdown.education
    row.experience_score = breakdown.experience
    row.projects_score = breakdown.projects
    row.location_score = breakdown.location
    row.opportunity_score = breakdown.opportunity
    row.band = breakdown.band
    row.eligibility = breakdown.eligibility
    row.verdict = breakdown.verdict
    row.eligibility_reasons = breakdown.eligibility_reasons
    row.requirements = breakdown.requirements
    row.matched_skills = breakdown.matched_skills
    row.matched_projects = breakdown.matched_projects
    row.reasons = breakdown.reasons
    row.blockers = breakdown.blockers
    row.llm_used = breakdown.llm_used
    row.model = breakdown.model
    row.computed_at = _now()

    # Mirror the decision onto the job so listings and the report can filter
    # without joining the score table.
    job.eligibility_verdict = breakdown.verdict
    job.eligibility_reasons = breakdown.eligibility_reasons
    job.requirements = breakdown.requirements
    if not job.last_updated_at:
        job.last_updated_at = _now()
    session.flush()
    return row


def evaluate_job(
    job: DiscoveredJob,
    profile: Profile,
    prefs: dict[str, Any],
    llm_extra: dict[str, Any] | None = None,
    model: str = "deterministic",
    plan: dict[str, Any] | None = None,
) -> ScoreBreakdown:
    return score_job(to_job_input(job), profile, prefs, llm_extra, model, plan)


def run_matching(
    session: Session,
    profile_row: CandidateProfile,
    profile: Profile,
    settings: Settings | None = None,
    use_llm: bool = False,
    limit: int | None = None,
    only_job_ids: list[int] | None = None,
    commit_every: int = 0,
) -> dict[str, Any]:
    settings = settings or get_settings()
    prefs = settings.preferences
    llm = OllamaClient(settings) if use_llm else None
    llm_budget = int(settings.preference("daily", "max_llm_calls_per_run", default=30))
    llm_calls = 0

    query = select(DiscoveredJob).where(DiscoveredJob.is_active.is_(True))
    if only_job_ids:
        query = query.where(DiscoveredJob.id.in_(only_job_ids))
    if limit:
        query = query.limit(limit)
    jobs = session.scalars(query).all()

    stats = {
        "scored": 0,
        "high": 0,
        "approval": 0,
        "low": 0,
        "rejected": 0,
        "eligible": 0,
        "potentially_eligible": 0,
        "not_eligible": 0,
        "llm_calls": 0,
    }
    for job in jobs:
        llm_extra = None
        model = "deterministic"
        if llm and llm_calls < llm_budget and llm.available and len(job.description or "") > 200:
            llm_extra = llm.enrich_job(job.title, job.description)
            if llm_extra:
                llm_calls += 1
                model = settings.ollama_model
        breakdown = evaluate_job(job, profile, prefs, llm_extra, model)
        persist_score(session, job, profile_row, breakdown)
        stats["scored"] += 1
        if breakdown.band == "high_match":
            stats["high"] += 1
        elif breakdown.band == "approval_required":
            stats["approval"] += 1
        else:
            stats["low"] += 1
        if breakdown.eligibility == "rejected":
            stats["rejected"] += 1
        if breakdown.verdict == "ELIGIBLE":
            stats["eligible"] += 1
        elif breakdown.verdict == "NOT ELIGIBLE":
            stats["not_eligible"] += 1
        else:
            stats["potentially_eligible"] += 1
        if commit_every and stats["scored"] % commit_every == 0:
            # Release the SQLite write lock during long scoring runs so the
            # dashboard can still save approvals and applications.
            session.commit()

    stats["llm_calls"] = llm.calls if llm else 0
    log.info("Matching: %s", stats)
    return stats
