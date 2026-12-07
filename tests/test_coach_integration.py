"""Integration with the job agent's discovered jobs and applications."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select

from app.coach import integration
from app.coach.integration import build_plan, gap_analysis, plan_detail, sync_plans
from app.coach.models import JobPreparationPlan, RevisionItem, utcnow
from app.coach.seed import get_or_create_profile, seed_all
from app.db.models import CandidateProfile, DiscoveredJob, JobApplication


def _job(session, suffix: str = "1", description: str | None = None) -> DiscoveredJob:
    job = DiscoveredJob(
        source_key="manual",
        source_job_id=f"job-{suffix}",
        url=f"https://jobs.example.com/{suffix}",
        url_hash=f"hash-{suffix}",
        company="Acme Analytics",
        title="Data Scientist (Generative AI)",
        description=description
        or (
            "We need Python, SQL, pandas and scikit-learn. You will build RAG pipelines with LangChain, "
            "embeddings and vector search, and deploy FastAPI services."
        ),
        is_active=True,
    )
    session.add(job)
    session.flush()
    return job


def _candidate(session) -> CandidateProfile:
    profile = CandidateProfile(full_name="Test Candidate", email="test@example.com")
    session.add(profile)
    session.flush()
    return profile


def test_gap_analysis_extracts_skills_and_maps_topics(session):
    seed_all(session)
    job = _job(session)
    analysis = gap_analysis(session, job)
    assert {"Python", "SQL", "RAG", "LangChain", "FastAPI"} <= set(analysis["required_skills"])
    assert analysis["topics"]
    assert 0 <= analysis["coverage_pct"] <= 100
    assert analysis["has_description"] is True
    # matched and missing partition the required skills
    assert set(analysis["matched_skills"]) | set(analysis["missing_skills"]) == set(
        analysis["required_skills"]
    )


def test_discovered_job_is_not_an_interview(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    job = _job(session, "2")
    candidate = _candidate(session)
    application = JobApplication(
        job_id=job.id, profile_id=candidate.id, status="discovered", match_score=70
    )
    session.add(application)
    session.flush()

    plan = build_plan(session, job, profile)
    assert plan.status == "preparing"
    assert plan.interview_at is None
    assert "No interview is scheduled" in plan.notes
    assert session.scalars(select(RevisionItem)).all() == []


def test_interview_scheduled_creates_interview_plan_and_revisions(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    job = _job(session, "3")
    candidate = _candidate(session)
    when = utcnow() + timedelta(days=4)
    application = JobApplication(
        job_id=job.id,
        profile_id=candidate.id,
        status="interview_scheduled",
        interview_at=when,
    )
    session.add(application)
    session.flush()

    plan = build_plan(session, job, profile)
    assert plan.status == "interview_scheduled"
    assert plan.interview_at is not None
    assert plan.roadmap and len(plan.roadmap) == 3
    assert plan.priority_topics
    revisions = session.scalars(select(RevisionItem)).all()
    assert revisions
    assert all(row.note.startswith("Interview prep") for row in revisions)


def test_plan_detail_returns_topics_and_questions(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    job = _job(session, "4")
    plan = build_plan(session, job, profile)
    detail = plan_detail(session, plan)
    assert detail["plan"].id == plan.id
    assert detail["topics"]
    assert detail["questions"]
    assert detail["gap"]["job_id"] == job.id


def test_sync_plans_builds_from_applications(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    job = _job(session, "5")
    candidate = _candidate(session)
    session.add(
        JobApplication(
            job_id=job.id,
            profile_id=candidate.id,
            status="interview_scheduled",
            interview_at=utcnow() + timedelta(days=2),
        )
    )
    session.flush()

    result = sync_plans(session, profile)
    assert result["jobs_seen"] >= 1
    assert result["created"] >= 1
    assert result["interviews"] >= 1
    plan = session.scalar(select(JobPreparationPlan).where(JobPreparationPlan.job_id == job.id))
    assert plan is not None
    assert plan.status == "interview_scheduled"


def test_plan_upserts_instead_of_duplicating(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    job = _job(session, "6")
    first = build_plan(session, job, profile)
    second = build_plan(session, job, profile)
    assert first.id == second.id
    assert session.query(JobPreparationPlan).count() == 1


def test_progress_reflects_knowledge_scores(session):
    from app.coach import progress

    seed_all(session)
    profile = get_or_create_profile(session)
    job = _job(session, "7")
    plan = build_plan(session, job, profile)
    detail = plan_detail(session, plan)
    # Score every priority topic above the readiness threshold.
    for topic in detail["topics"]:
        progress.update_topic_result(session, profile.id, topic.id, 90.0)
    integration.refresh_plan_progress(session, profile)
    session.refresh(plan)
    assert plan.progress_pct == 100.0
