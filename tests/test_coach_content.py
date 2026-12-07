"""Content integrity: the authored curriculum must be complete and coherent."""

from __future__ import annotations

import pytest

from app.coach.content import EXERCISES, QUESTIONS, TOPICS, TRACK_MODULES, validate
from app.coach.models import TRACKS
from app.db.models import Base

EXPECTED_TABLES = {
    "learning_profiles",
    "curriculum_topics",
    "learning_sessions",
    "question_bank",
    "company_question_bank",
    "interview_sessions",
    "interview_answers",
    "coding_exercises",
    "coding_submissions",
    "revision_schedule",
    "knowledge_scores",
    "weak_topics",
    "company_research",
    "job_preparation_plans",
    "learning_progress",
}


def test_content_has_no_integrity_problems():
    assert validate() == []


def test_all_fifteen_tables_are_registered():
    import app.coach.models  # noqa: F401 - registers the tables

    missing = EXPECTED_TABLES - set(Base.metadata.tables)
    assert not missing, f"missing tables: {sorted(missing)}"


def test_curriculum_is_large_enough():
    assert len(TOPICS) >= 83
    assert len(QUESTIONS) >= 36
    assert len(EXERCISES) >= 16


def test_every_track_has_topics_and_questions():
    assert set(TRACKS) == set(TRACK_MODULES)
    for track in TRACKS:
        assert any(t["track"] == track for t in TOPICS), f"{track} has no topics"
        topic_slugs = {t["slug"] for t in TOPICS if t["track"] == track}
        assert any(q["topic"] in topic_slugs for q in QUESTIONS), f"{track} has no questions"


def test_questions_carry_three_levels_and_coaching_metadata():
    for question in QUESTIONS:
        assert question["simple_answer"].strip()
        assert question["interview_answer"].strip()
        assert question["advanced_answer"].strip()
        assert question["interviewer_goal"].strip()
        assert question["keywords"], question["slug"]
        assert question["must_mention"], question["slug"]
        assert question["common_wrong"], question["slug"]
        assert question["followups"], question["slug"]
        # The simple answer must be shorter than the interview answer; otherwise
        # the "levels" are not actually distinct.
        assert len(question["simple_answer"]) < len(question["interview_answer"])


def test_exercises_are_runnable():
    for exercise in EXERCISES:
        assert exercise["starter_code"].strip()
        assert exercise["solution_code"].strip()
        assert exercise["explanation"].strip()
        assert exercise["complexity"].strip()
        assert exercise["interview_narrative"].strip()
        if exercise["harness"] in {"python", "sql"}:
            assert exercise["cases"], exercise["slug"]
        if exercise["harness"] == "sql":
            assert exercise["setup_sql"].strip()


@pytest.mark.parametrize("track", sorted(TRACKS))
def test_topic_levels_are_valid(track):
    for topic in TOPICS:
        if topic["track"] != track:
            continue
        assert topic["level"] in {"beginner", "intermediate", "advanced"}
        assert len(topic["key_points"]) >= 2
        assert len(topic["misconceptions"]) >= 1
