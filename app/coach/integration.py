"""Integration with the Job Application Agent.

Both agents share one SQLite database, so integration is a read of the
job agent's own tables. The coach:

* never changes a job or an application row;
* never assumes a discovered job became an interview — only
  ``interview_scheduled`` applications are treated as interviews;
* turns a job description into a preparation plan and a skill gap.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach import company as company_tools
from app.coach import skills as skill_tools
from app.coach.models import (
    CurriculumTopic,
    JobPreparationPlan,
    KnowledgeScore,
    LearningProfile,
    QuestionBankItem,
    RevisionItem,
    utcnow,
)
from app.config import get_settings
from app.db.models import DiscoveredJob, JobApplication, JobMatchScore

INTERVIEW_STATUS = "interview_scheduled"


def profile_skills() -> set[str]:
    candidate = (get_settings().profile or {}).get("candidate", {})
    raw = candidate.get("skills") or {}
    values: list[str] = []
    if isinstance(raw, dict):
        for group in raw.values():
            if isinstance(group, list):
                values.extend(str(v) for v in group)
    elif isinstance(raw, list):
        values.extend(str(v) for v in raw)
    return {v.strip().lower() for v in values if v.strip()}


def _topic_questions(session: Session, topic_ids: list[int], limit: int = 12) -> list[QuestionBankItem]:
    if not topic_ids:
        return []
    return session.scalars(
        select(QuestionBankItem)
        .where(QuestionBankItem.topic_id.in_(topic_ids))
        .order_by(QuestionBankItem.difficulty, QuestionBankItem.id)
        .limit(limit)
    ).all()


def _readiness(session: Session, profile_id: int, topics: list[CurriculumTopic]) -> float:
    if not topics:
        return 0.0
    ids = [t.id for t in topics]
    rows = session.scalars(
        select(KnowledgeScore).where(
            KnowledgeScore.profile_id == profile_id, KnowledgeScore.topic_id.in_(ids)
        )
    ).all()
    if not rows:
        return 0.0
    ready = sum(1 for row in rows if row.score >= 60)
    return round(100 * ready / len(topics), 1)


def gap_analysis(session: Session, job: DiscoveredJob, profile_id: int | None = None) -> dict[str, Any]:
    """Resume/profile vs job description — the 'am I ready?' view."""
    text = f"{job.title} {job.description}"
    required = skill_tools.extract_skills(text)
    if not required:
        # Fall back to the match score's extracted skills when the
        # description is empty (e.g. an imported listing).
        score_row = session.scalar(
            select(JobMatchScore).where(JobMatchScore.job_id == job.id).order_by(JobMatchScore.computed_at.desc())
        )
        if score_row and score_row.matched_skills:
            required = list(dict.fromkeys(score_row.matched_skills))

    mine = profile_skills()
    fit = skill_tools.skill_fit(session, required, mine)
    topics = skill_tools.topics_for_skills(session, required)
    by_slug = {t.slug: t for t in topics}

    readiness = 0.0
    if profile_id:
        readiness = _readiness(session, profile_id, topics)

    return {
        "job_id": job.id,
        "company": job.company,
        "title": job.title,
        "url": job.url,
        "required_skills": required,
        "matched_skills": fit["matched"],
        "missing_skills": fit["missing"],
        "coverage_pct": fit["coverage_pct"],
        "topics": [by_slug[s] for s in fit["topics"] if s in by_slug],
        "readiness_pct": readiness,
        "has_description": len((job.description or "").strip()) > 80,
    }


def build_plan(
    session: Session,
    job: DiscoveredJob,
    profile: LearningProfile,
    *,
    application: JobApplication | None = None,
) -> JobPreparationPlan:
    analysis = gap_analysis(session, job, profile.id)
    required = analysis["required_skills"]
    matched = analysis["matched_skills"]
    missing = analysis["missing_skills"]
    topics: list[CurriculumTopic] = analysis["topics"]

    if application is None:
        # A job has at most one application per candidate profile. The coach
        # is single-candidate, so take the most recently updated application
        # for this job instead of guessing a candidate-profile id.
        application = session.scalar(
            select(JobApplication)
            .where(JobApplication.job_id == job.id)
            .order_by(JobApplication.updated_at.desc())
        )

    is_interview = bool(application and application.status == INTERVIEW_STATUS)
    priority = [t.slug for t in topics][:12]
    gap_topics = [t for t in topics if any(s.lower() in f"{t.title} {t.summary}".lower() for s in missing)]
    revision_topics = [t for t in topics if t not in gap_topics]

    questions = _topic_questions(session, [t.id for t in (gap_topics or topics)[:6]])
    roadmap = [
        {
            "week": 1,
            "focus": "Close the biggest gaps" if missing else "Deepen the matching skills",
            "topics": [t.slug for t in (gap_topics or topics)[:4]],
            "minutes": 240,
            "deliverable": "Explain each topic aloud in 90 seconds and answer one question per topic.",
        },
        {
            "week": 2,
            "focus": "Apply and revise",
            "topics": [t.slug for t in revision_topics[:4]],
            "minutes": 240,
            "deliverable": "One coding or SQL exercise, plus a project story tied to this job description.",
        },
        {
            "week": 3,
            "focus": "Mock interview and company preparation",
            "topics": priority[:3],
            "minutes": 180,
            "deliverable": "Two mock interviews in the matching format, then review the weakest dimension.",
        },
    ]

    plan = session.scalar(select(JobPreparationPlan).where(JobPreparationPlan.job_id == job.id))
    if plan is None:
        plan = JobPreparationPlan(job_id=job.id)
        session.add(plan)

    plan.company = job.company
    plan.title = job.title
    plan.jd_text = (job.description or "")[:20_000]
    plan.required_skills = required
    plan.matched_skills = matched
    plan.missing_skills = missing
    plan.priority_topics = priority
    plan.roadmap = roadmap
    plan.status = "interview_scheduled" if is_interview else "preparing"
    plan.interview_at = application.interview_at if application else None
    plan.progress_pct = analysis["readiness_pct"]
    plan.notes = (
        f"Skill coverage {analysis['coverage_pct']:.0f}% · {len(missing)} gap(s) · "
        f"{len(questions)} question(s) mapped. "
        + ("Application status is interview_scheduled." if is_interview else "No interview is scheduled for this application yet.")
    )
    session.flush()

    if is_interview:
        for topic in (gap_topics or topics)[:5]:
            _ensure_revision(session, profile.id, topic.id, note=f"Interview prep: {job.company}")

    return plan


def _ensure_revision(session: Session, profile_id: int, topic_id: int, note: str) -> None:
    row = session.scalar(
        select(RevisionItem).where(
            RevisionItem.profile_id == profile_id,
            RevisionItem.item_type == "topic",
            RevisionItem.item_id == topic_id,
        )
    )
    if row is None:
        session.add(
            RevisionItem(
                profile_id=profile_id,
                item_type="topic",
                item_id=topic_id,
                due_at=utcnow(),
                status="due",
                note=note[:500],
            )
        )
    elif row.due_at > utcnow():
        row.due_at = utcnow()
        row.status = "due"
        row.note = note[:500]


def sync_plans(session: Session, profile: LearningProfile, limit: int = 200) -> dict[str, int]:
    """Build/refresh plans for high-match jobs and every application."""
    jobs: dict[int, DiscoveredJob] = {}
    high_scores = session.scalars(
        select(JobMatchScore)
        .where(JobMatchScore.band == "high_match")
        .order_by(JobMatchScore.computed_at.desc())
        .limit(limit)
    ).all()
    for score in high_scores:
        job = session.get(DiscoveredJob, score.job_id)
        if job and job.is_active:
            jobs[job.id] = job

    applications = session.scalars(
        select(JobApplication).where(JobApplication.status != "rejected").limit(limit)
    ).all()
    for application in applications:
        job = session.get(DiscoveredJob, application.job_id)
        if job:
            jobs[job.id] = job

    created = updated = interviews = 0
    for job in list(jobs.values())[:limit]:
        existed = session.scalar(select(JobPreparationPlan).where(JobPreparationPlan.job_id == job.id))
        plan = build_plan(session, job, profile)
        if existed:
            updated += 1
        else:
            created += 1
        if plan.status == "interview_scheduled":
            interviews += 1
            _ensure_company_research(session, plan)
    session.flush()
    return {"jobs_seen": len(jobs), "created": created, "updated": updated, "interviews": interviews}


def _ensure_company_research(session: Session, plan: JobPreparationPlan) -> None:
    if not plan.company:
        return
    slug = company_tools.slugify(plan.company)
    existing = company_tools._upsert_company(session, plan.company)  # noqa: SLF001 - same package
    if not existing.questions:
        company_tools.research_company(
            session,
            plan.company,
            jd_text=plan.jd_text,
            jd_url="",
            fetch=False,
        )


def prep_dashboard(session: Session, profile: LearningProfile) -> dict[str, Any]:
    plans = session.scalars(
        select(JobPreparationPlan).order_by(JobPreparationPlan.updated_at.desc()).limit(12)
    ).all()
    upcoming = session.execute(
        select(JobApplication, DiscoveredJob)
        .join(DiscoveredJob, DiscoveredJob.id == JobApplication.job_id)
        .where(
            JobApplication.status == INTERVIEW_STATUS,
            JobApplication.interview_at.is_not(None),
        )
        .order_by(JobApplication.interview_at.asc())
    ).all()
    windows = []
    for application, job in upcoming:
        days = (application.interview_at - utcnow()).days if application.interview_at else None
        windows.append({"application": application, "job": job, "days_left": days})
    return {"plans": plans, "interviews": windows}


def plan_detail(session: Session, plan: JobPreparationPlan) -> dict[str, Any]:
    topics = session.scalars(
        select(CurriculumTopic).where(CurriculumTopic.slug.in_(plan.priority_topics or []))
    ).all()
    by_slug = {t.slug: t for t in topics}
    ordered = [by_slug[s] for s in (plan.priority_topics or []) if s in by_slug]
    questions = _topic_questions(session, [t.id for t in ordered])
    gaps = gap_analysis(session, session.get(DiscoveredJob, plan.job_id), None) if plan.job_id else {}
    return {
        "plan": plan,
        "topics": ordered,
        "questions": questions,
        "gap": gaps,
    }


def refresh_plan_progress(session: Session, profile: LearningProfile) -> None:
    for plan in session.scalars(select(JobPreparationPlan)).all():
        topics = session.scalars(
            select(CurriculumTopic).where(CurriculumTopic.slug.in_(plan.priority_topics or []))
        ).all()
        plan.progress_pct = _readiness(session, profile.id, topics)
    session.flush()
