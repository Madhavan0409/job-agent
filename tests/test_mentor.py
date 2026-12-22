"""Mentor: blueprints for every concept, evidence-based progress, resume."""

from __future__ import annotations

from sqlalchemy import select

from app.coach import mentor, mentor_routing, workspace
from app.coach.content import TOPICS
from app.coach.models import CodingExercise, CurriculumTopic, LearningSession
from app.coach.seed import get_or_create_profile, seed_all


def test_every_concept_has_a_blueprint():
    from types import SimpleNamespace

    for topic in TOPICS:
        blueprint = mentor.blueprint_for(SimpleNamespace(**{"meta": {}, **topic}))
        assert blueprint["depth"] in {"full", "guided"}
        for key in (
            "intro", "what", "why", "where", "how", "architecture", "skeleton",
            "line_notes", "exercise", "common_errors", "modifications", "challenge",
            "reading_guide", "glossary", "practice_steps", "tradeoffs",
            "worked_example", "debugging_case", "followups", "spoken_answer",
            "project_drill",
        ):
            assert blueprint[key], (topic["slug"], key)
        assert all(item["q"] and item["a"] for item in blueprint["followups"])
        if blueprint["has_code"]:
            assert blueprint["line_explanations"]
        assert all("why" in row for row in blueprint["line_explanations"])


def test_session_starts_once_and_resumes(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "genai-rag-architecture"))
    first = mentor.start_or_resume(session, profile, topic)
    second = mentor.start_or_resume(session, profile, topic)
    assert first.id == second.id
    assert mentor.stage(first) == "task1"
    assert mentor.latest_open(session, profile.id).id == first.id


def test_code_task_advances_only_when_it_passes(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "dsa-arrays"))
    lesson = mentor.start_or_resume(session, profile, topic)
    exercise = CodingExercise(
        slug="mentor-test-exercise",
        title="Return nothing",
        track=topic.track,
        difficulty="beginner",
        harness="python",
        entrypoint="solve",
        cases=[{"args": [], "expected": None}],
    )
    failed = mentor.review_code(lesson, exercise, "def solve():\n    return 1\n")
    assert failed["passed"] is False
    assert mentor.stage(lesson) == "task1"

    passed = mentor.review_code(lesson, exercise, "def solve():\n    return None\n")
    assert passed["passed"] is True
    assert mentor.stage(lesson) == "task2"


def test_explanation_advances_only_above_the_threshold(session):
    class StrongJudge:
        def generate_json(self, prompt, num_predict=320):
            from app.coach.content import TOPICS as _TOPICS

            topic_row = next(t for t in _TOPICS if t["slug"] == "genai-rag-architecture")
            return {
                "covered": list(topic_row["key_points"]),
                "factual_errors": [],
                "missing": [],
                "why_followup": "How would you evaluate it?",
            }

    seed_all(session)
    profile = get_or_create_profile(session)
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "genai-rag-architecture"))
    lesson = mentor.start_or_resume(session, profile, topic)
    lesson.meta = {"stage": "task2", "passed": {}, "history": []}

    weak = mentor.review_explanation(lesson, topic, "it is used for ai")
    assert weak["passed"] is False
    assert mentor.stage(lesson) == "task2"

    strong = (
        f"{topic.explanation} {' '.join(topic.key_points)} "
        "For example, I would measure retrieval quality before blaming the answer model. "
        "The main trade-off is latency versus how much context I send."
    )
    good = mentor.review_explanation(lesson, topic, strong, llm=StrongJudge())
    assert good["score"] >= 70
    assert good["passed"] is True
    assert mentor.stage(lesson) == "challenge"


def test_reading_never_marks_the_lesson_done(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "python-decorators"))
    lesson = mentor.start_or_resume(session, profile, topic)
    summary = mentor.progress_summary(lesson)
    assert summary["percent"] < 100
    assert summary["stage"] != "done"


def test_intent_routing_is_deterministic():
    assert mentor_routing.parse("Teach me Python decorators") == ("teach", "Python decorators")
    assert mentor_routing.parse("Give me the skeleton for linear regression") == (
        "skeleton",
        "linear regression",
    )
    assert mentor_routing.parse("Resume")[0] == "resume"


def test_topic_search_finds_the_subject(session):
    seed_all(session)
    results = mentor_routing.find_topics(session, "decorators")
    assert results
    assert any("decorator" in row["title"].lower() for row in results)


def test_workspace_files_are_generated_and_downloads_are_allowlisted(session):
    seed_all(session)
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "ds-eda"))
    files = workspace.write_lesson(topic, mentor.blueprint_for(topic), None)
    assert "lesson.py" in files
    assert "lesson.ipynb" in files
    import json

    notebook = json.loads(files["lesson.ipynb"])
    assert len(notebook["cells"]) >= 8
    joined = "\n".join("".join(cell["source"]) for cell in notebook["cells"])
    assert "Complete implementation" in joined
    assert "Independent challenge" in joined
    assert workspace.read_file(topic.slug, "lesson.py") is not None
    assert workspace.read_file(topic.slug, "../job-agent.db") is None
    assert workspace.read_file(topic.slug, "not-allowed.txt") is None


def test_mentor_pages_render_and_review_over_http(client, session):
    index = client.get("/coach/mentor")
    assert index.status_code == 200
    assert "Mentor" in index.text

    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "python-decorators"))
    lesson = client.get(f"/coach/mentor/{topic.slug}")
    assert lesson.status_code == 200
    assert "Core skeleton" in lesson.text
    assert "guided skeleton" in lesson.text or "full blueprint" in lesson.text

    wrong = client.post(
        f"/coach/mentor/{topic.slug}",
        data={"action": "code", "code": "this is not python"},
    )
    assert wrong.status_code == 200
    assert "Not yet" in wrong.text

    download = client.get(f"/coach/mentor/{topic.slug}/file/lesson.py")
    assert download.status_code == 200
    assert download.text.startswith("#")


def test_first_step_checks_only_the_first_case(session):
    seed_all(session)
    profile = get_or_create_profile(session)
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == "dsa-arrays"))
    lesson = mentor.start_or_resume(session, profile, topic)
    exercise = CodingExercise(
        slug="mentor-easy-first",
        title="Double small numbers",
        track=topic.track,
        difficulty="beginner",
        harness="python",
        entrypoint="solve",
        cases=[
            {"args": [1], "expected": 2},
            {"args": [2], "expected": 4},
        ],
    )
    partial = "def solve(x):\n    return 2 if x == 1 else 0\n"

    first = mentor.review_code(lesson, exercise, partial)
    assert first["passed"] is True          # only case 1 is checked at task 1
    assert mentor.stage(lesson) == "task2"

    lesson.meta = {**lesson.meta, "stage": "challenge"}
    full = mentor.review_code(lesson, exercise, partial)
    assert full["passed"] is False          # the challenge runs every case
