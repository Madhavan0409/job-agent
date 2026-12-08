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
    assert len(TOPICS) >= 380
    assert len(QUESTIONS) >= 3000
    assert len(EXERCISES) >= 20


def test_prerequisite_graph_is_closed_and_acyclic():
    by_slug = {topic["slug"]: topic for topic in TOPICS}
    for topic in TOPICS:
        for prereq in topic.get("prerequisites") or []:
            assert prereq in by_slug, f"{topic['slug']} requires unknown {prereq}"

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(slug: str) -> None:
        assert slug not in visiting, f"cycle at {slug}"
        if slug in visited:
            return
        visiting.add(slug)
        for prereq in by_slug[slug].get("prerequisites") or []:
            visit(prereq)
        visiting.remove(slug)
        visited.add(slug)

    for slug in by_slug:
        visit(slug)


def test_generated_questions_are_labelled_and_grounded():
    from app.coach.content import GENERATED_QUESTIONS

    assert GENERATED_QUESTIONS
    topic_slugs = {topic["slug"] for topic in TOPICS}
    for question in GENERATED_QUESTIONS:
        assert question["source_kind"] == "generated_from_topic"
        assert question["topic"] in topic_slugs
        # Answers come from authored topic fields, never from a company claim.
        assert "company says" not in question["interview_answer"].lower()


def test_scenario_bank_is_large_labelled_and_complete():
    from app.coach.content import SCENARIO_QUESTIONS

    assert len(SCENARIO_QUESTIONS) >= 2000
    topic_slugs = {topic["slug"] for topic in TOPICS}
    prompts = set()
    for question in SCENARIO_QUESTIONS:
        assert question["kind"] == "scenario_lab"
        assert question["topic"] in topic_slugs
        assert question["source_kind"] in {"generated_scenario", "authored_scenario"}
        assert len(question["must_mention"]) >= 4, question["slug"]
        assert len(question["followups"]) >= 2, question["slug"]
        assert question["simple_answer"].strip()
        assert len(question["simple_answer"]) < len(question["interview_answer"])
        assert question["prompt"] not in prompts
        prompts.add(question["prompt"])
        # A practice scenario never claims a company asked it.
        assert "google asked" not in question["prompt"].lower()


def test_every_track_has_scenarios():
    from app.coach.content import SCENARIO_QUESTIONS

    tracks = {topic["track"] for topic in TOPICS}
    covered = {
        topic["track"]
        for topic in TOPICS
        for question in SCENARIO_QUESTIONS
        if question["topic"] == topic["slug"]
    }
    assert tracks == covered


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
