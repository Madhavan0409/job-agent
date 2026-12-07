"""Populate a throwaway coach database so screenshots show real app output.

Run with JOB_AGENT_DATA_DIR pointing at an empty directory:

    $env:JOB_AGENT_DATA_DIR="$env:TEMP\\coach-demo"
    python scripts\\coach_demo.py

Every row below is produced by calling the same functions the HTTP routes
call, so the screenshots are of the real application, not hand-written HTML.
"""
from __future__ import annotations

import sys
from datetime import timedelta

from sqlalchemy import select

from app.coach import company as company_tools
from app.coach import interviewer, progress
from app.coach.coding import run_submission
from app.coach.integration import sync_plans
from app.coach.models import (
    CodingExercise,
    CodingSubmission,
    LearningProgress,
    utcnow,
)
from app.coach.seed import get_or_create_profile, seed_all
from app.db.base import init_db, session_scope
from app.db.models import CandidateProfile, DiscoveredJob, JobApplication


def main() -> int:
    init_db()
    with session_scope() as session:
        seed_all(session)
        profile = get_or_create_profile(session)
        profile.daily_minutes = 240
        profile.target_role = "Data Scientist (Generative AI)"
        profile.target_company = "Acme Analytics"

        candidate = CandidateProfile(full_name="Demo Candidate", email="demo@example.com")
        session.add(candidate)
        session.flush()

        job = DiscoveredJob(
            source_key="manual",
            source_job_id="demo-genai-ds",
            url="https://jobs.example.com/demo-genai-ds",
            url_hash="demo-genai-ds-hash",
            company="Acme Analytics",
            title="Data Scientist (Generative AI)",
            description=(
                "We are hiring a data scientist to build RAG pipelines. You will write Python and SQL, "
                "work with pandas and scikit-learn, use LangChain with embeddings and a vector store, "
                "and ship services with FastAPI."
            ),
            is_active=True,
        )
        session.add(job)
        session.flush()
        session.add(
            JobApplication(
                job_id=job.id,
                profile_id=candidate.id,
                status="interview_scheduled",
                interview_at=utcnow() + timedelta(days=4),
                next_action="Technical screen confirmed for Thursday.",
            )
        )
        session.flush()

        plans = sync_plans(session, profile)
        print("plans:", plans)

        # One real interview: two strong answers and one deliberately thin one,
        # so the dashboard shows both a score and an open weak topic.
        interview = interviewer.create_interview(
            session, profile, "technical_screen", company="Acme Analytics", count=3, seed=11
        )
        for position in range(3):
            question = interviewer.current_question(session, interview)
            if question is None:
                break
            if position == 2:
                # A plausible but thin answer: on topic, no mechanism, no example.
                answer = (
                    f"{question.get('topic') or question['track']}: it is mostly about reusing code, "
                    "and it depends on the situation."
                )
            else:
                answer = question["interview_answer"]
            interviewer.submit_answer(session, interview, answer)
        print("interview score:", interview.score, interview.status)

        # A passing coding submission and one failing attempt for the mistake log.
        def save_submission(exercise, code: str) -> None:
            result = run_submission(exercise, code)
            session.add(
                CodingSubmission(
                    exercise_id=exercise.id,
                    profile_id=profile.id,
                    code=code[:20_000],
                    passed=result.passed,
                    tests_passed=result.tests_passed,
                    tests_total=result.tests_total,
                    output=result.output[:4000],
                    error=result.error[:2000],
                    duration_ms=result.duration_ms,
                    score=result.score,
                    feedback=result.feedback,
                )
            )
            session.flush()

        exercise = session.scalar(
            select(CodingExercise).where(CodingExercise.slug == "py-two-sum")
        )
        if exercise is not None:
            save_submission(exercise, exercise.solution_code)
        broken = session.scalar(
            select(CodingExercise).where(CodingExercise.slug == "sql-second-highest-salary")
        )
        if broken is not None:
            save_submission(broken, "SELECT MAX(salary) FROM employees;")

        # Company research from the same JD, plus one reported experience.
        research = company_tools.research_company(
            session,
            "Acme Analytics",
            jd_text=job.description,
            fetch=False,
        )
        company_tools.add_reported_experience(
            session,
            "Acme Analytics",
            "https://example.com/acme-interview-experience",
            (
                "Round 1 was a Python coding screen: implement a function that finds the first "
                "duplicate in a list. Round 2 asked: How does a RAG pipeline reduce hallucination? "
                "Then: What is the difference between a list and a tuple?"
            ),
        )
        print("research:", research.status, research.id)
        print("questions:", len(company_tools.company_questions(session, research.id)))

        # Activity log: today's real work plus one earlier day for the trend chart.
        progress.record_activity(
            session,
            profile,
            minutes=95,
            topics_learned=2,
            questions_answered=3,
            score=interview.score,
            meta={"source": "demo"},
        )
        progress.record_activity(
            session, profile, minutes=45, coding_passed=1, meta={"source": "demo"}
        )
        session.add(
            LearningProgress(
                profile_id=profile.id,
                activity_date=utcnow().date() - timedelta(days=1),
                goal_minutes=240,
                minutes=150,
                topics_learned=3,
                questions_answered=5,
                coding_passed=2,
                revisions_done=4,
                avg_score=64.0,
                meta={"source": "demo"},
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
