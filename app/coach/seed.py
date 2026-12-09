"""Idempotent seeding of curriculum, questions, exercises and the profile."""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach.content import EXERCISES, QUESTIONS, TOPICS, validate
from app.coach.models import (
    CodingExercise,
    CurriculumTopic,
    LearningProfile,
    QuestionBankItem,
)
from app.coach.schedule import default_schedule
from app.config import get_settings

log = logging.getLogger(__name__)

PROFILE_KEY = "default"


def get_or_create_profile(session: Session) -> LearningProfile:
    profile = session.scalar(select(LearningProfile).where(LearningProfile.candidate_key == PROFILE_KEY))
    if profile:
        return profile

    settings = get_settings()
    candidate = (settings.profile or {}).get("candidate", {})
    profile = LearningProfile(
        candidate_key=PROFILE_KEY,
        full_name=str(candidate.get("full_name", "")),
        target_role="Data Science / Generative AI / Python developer (fresher)",
        current_level="beginner",
        weekly_hours=24.0,
        schedule=default_schedule(),
        preferences={
            "location": candidate.get("location", "Bengaluru, India"),
            "remote": bool(candidate.get("willing_remote", True)),
            "answer_style": "plain English, technically accurate",
            "fresher": True,
        },
    )
    session.add(profile)
    session.flush()
    return profile


def _upsert_topics(session: Session) -> tuple[int, int]:
    existing = {t.slug: t for t in session.scalars(select(CurriculumTopic)).all()}
    created = updated = 0
    for order, item in enumerate(TOPICS):
        row = existing.get(item["slug"])
        fields: dict[str, Any] = {
            "track": item["track"],
            "title": item["title"],
            "level": item["level"],
            "summary": item["summary"],
            "explanation": item["explanation"],
            "key_points": item.get("key_points", []),
            "misconceptions": item.get("misconceptions", []),
            "expectations": item.get("expectations", []),
            "real_world": item.get("real_world", []),
            "prerequisites": item.get("prerequisites", []),
            "meta": item.get("meta", {}),
            "est_minutes": item.get("est_minutes", 25),
            "order_index": order,
            "is_core": True,
        }
        if row is None:
            session.add(CurriculumTopic(slug=item["slug"], **fields))
            created += 1
        else:
            for key, value in fields.items():
                setattr(row, key, value)
            updated += 1
    session.flush()
    return created, updated


def _upsert_questions(session: Session) -> tuple[int, int]:
    topics = {t.slug: t for t in session.scalars(select(CurriculumTopic)).all()}
    existing = {q.slug: q for q in session.scalars(select(QuestionBankItem)).all()}
    created = updated = 0
    for item in QUESTIONS:
        topic = topics.get(item["topic"])
        if topic is None:
            log.warning("Skipping question %s: unknown topic %s", item["slug"], item["topic"])
            continue
        fields: dict[str, Any] = {
            "topic_id": topic.id,
            "prompt": item["prompt"],
            "kind": item.get("kind", "concept"),
            "difficulty": item.get("difficulty", "beginner"),
            "simple_answer": item["simple_answer"],
            "interview_answer": item["interview_answer"],
            "advanced_answer": item["advanced_answer"],
            "interviewer_goal": item.get("interviewer_goal", ""),
            "keywords": item.get("keywords", []),
            "must_mention": item.get("must_mention", []),
            "avoid": item.get("avoid", []),
            "common_wrong": item.get("common_wrong", []),
            "example": item.get("example", ""),
            "followups": item.get("followups", []),
            "answer_structure": item.get("answer_structure", "definition-working-example"),
            "source": item.get("source", item.get("source_kind", "authored")),
            "options": item.get("options", []),
            "correct_index": item.get("correct_index"),
        }
        row = existing.get(item["slug"])
        if row is None:
            session.add(QuestionBankItem(slug=item["slug"], **fields))
            created += 1
        else:
            for key, value in fields.items():
                setattr(row, key, value)
            updated += 1
    session.flush()
    return created, updated


def _upsert_exercises(session: Session) -> tuple[int, int]:
    existing = {e.slug: e for e in session.scalars(select(CodingExercise)).all()}
    created = updated = 0
    for item in EXERCISES:
        fields: dict[str, Any] = {
            "title": item["title"],
            "track": item["track"],
            "difficulty": item["difficulty"],
            "prompt": item["prompt"],
            "starter_code": item["starter_code"],
            "entrypoint": item.get("entrypoint", "solve"),
            "harness": item.get("harness", "python"),
            "setup_sql": item.get("setup_sql", ""),
            "cases": item.get("cases", []),
            "solution_code": item["solution_code"],
            "explanation": item["explanation"],
            "complexity": item["complexity"],
            "interview_narrative": item["interview_narrative"],
            "tags": item.get("tags", []),
            "est_minutes": item.get("est_minutes", 20),
        }
        row = existing.get(item["slug"])
        if row is None:
            session.add(CodingExercise(slug=item["slug"], **fields))
            created += 1
        else:
            for key, value in fields.items():
                setattr(row, key, value)
            updated += 1
    session.flush()
    return created, updated


def seed_all(session: Session) -> dict[str, Any]:
    """Seed content. Safe to run on every startup and in tests."""
    problems = validate()
    if problems:
        raise ValueError("Coach content failed validation: " + "; ".join(problems[:10]))

    get_or_create_profile(session)
    topics_new, topics_upd = _upsert_topics(session)
    questions_new, questions_upd = _upsert_questions(session)
    exercises_new, exercises_upd = _upsert_exercises(session)
    session.commit()

    stats = {
        "topics_created": topics_new,
        "topics_updated": topics_upd,
        "questions_created": questions_new,
        "questions_updated": questions_upd,
        "exercises_created": exercises_new,
        "exercises_updated": exercises_upd,
        "topics_total": len(TOPICS),
        "questions_total": len(QUESTIONS),
        "exercises_total": len(EXERCISES),
    }
    log.info("Coach seed complete: %s", stats)
    return stats
