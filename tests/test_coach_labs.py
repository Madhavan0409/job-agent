"""Labs: practical DSA content and graded aptitude drills."""

from __future__ import annotations

from sqlalchemy import select

from app.coach.content import QUESTIONS, TOPICS
from app.coach.models import CurriculumTopic, QuestionBankItem


def test_dsa_labs_teach_practically_in_three_languages():
    dsa = [topic for topic in TOPICS if topic["track"] == "dsa"]
    assert len(dsa) >= 8
    for topic in dsa:
        meta = topic.get("meta") or {}
        assert meta.get("what") and meta.get("why") and meta.get("how"), topic["slug"]
        assert meta.get("mnemonic"), topic["slug"]
        assert len(meta.get("trace") or []) >= 3, topic["slug"]
        languages = {impl["language"] for impl in meta.get("implementations") or []}
        assert {"Python", "C++", "Java"} <= languages, topic["slug"]
        assert any(impl.get("runs") in (True, "True") for impl in meta["implementations"]), topic["slug"]
        for item in meta.get("interview") or []:
            assert item.get("evidence") in {"VERIFIED", "REPORTED", "COMMON PATTERN"}


def test_aptitude_questions_have_valid_options_and_answers():
    aptitude = [q for q in QUESTIONS if q["kind"] == "aptitude"]
    assert len(aptitude) >= 50
    for question in aptitude:
        assert len(question["options"]) == 4, question["slug"]
        index = question["correct_index"]
        assert isinstance(index, int) and 0 <= index < 4, question["slug"]
        assert question["options"][index] in question["interview_answer"]


def test_labs_page_renders(client):
    page = client.get("/coach/labs")
    assert page.status_code == 200
    assert "Labs" in page.text
    assert "Aptitude" in page.text
    assert "DSA" in page.text


def test_dsa_topic_page_shows_trace_and_implementations(client, session):
    client.get("/coach/labs")
    topic = session.scalar(
        select(CurriculumTopic).where(CurriculumTopic.track == "dsa")
    )
    page = client.get(f"/coach/learn/{topic.slug}")
    assert page.status_code == 200
    assert "Implementation lab" in page.text
    assert "Step-by-step trace" in page.text
    assert "C++" in page.text and "Java" in page.text


def test_verbal_quiz_renders_and_has_valid_questions(client):
    from app.coach.content import QUESTIONS

    verbal = [q for q in QUESTIONS if q["kind"] == "verbal"]
    assert len(verbal) >= 40
    for question in verbal:
        assert len(question["options"]) == 4
        assert 0 <= question["correct_index"] < 4
        assert question["options"][question["correct_index"]] in question["interview_answer"]

    page = client.get("/coach/labs/verbal")
    assert page.status_code == 200
    assert "Verbal ability test" in page.text


def test_aptitude_submission_is_graded(client, session):
    listing = client.get("/coach/labs/aptitude")
    assert listing.status_code == 200

    questions = session.scalars(
        select(QuestionBankItem)
        .where(QuestionBankItem.kind == "aptitude")
        .order_by(QuestionBankItem.id)
        .limit(10)
    ).all()
    data = {"ids": ",".join(str(q.id) for q in questions)}
    for question in questions[:5]:
        data[f"q_{question.id}"] = str(question.correct_index)

    page = client.post("/coach/labs/aptitude", data=data)
    assert page.status_code == 200
    assert "50.0%" in page.text
    assert "Correct" in page.text and "Incorrect" in page.text


def test_dsa_mock_interview_uses_dsa_topics_and_shows_hints(client, session):
    from app.coach.models import InterviewSession

    client.get("/coach/labs")
    started = client.post(
        "/coach/interview/start",
        data={"format": "dsa_mock", "mode": "practice", "count": "2"},
        follow_redirects=False,
    )
    assert started.status_code == 303

    interview = session.scalar(
        select(InterviewSession).order_by(InterviewSession.id.desc())
    )
    ids = [ref["id"] for ref in interview.question_ids if ref["source"] == "bank"]
    assert ids
    tracks = {session.get(QuestionBankItem, question_id).topic.track for question_id in ids}
    assert tracks <= {"dsa", "advanced_dsa", "cs_fundamentals"}

    page = client.get(started.headers["location"])
    assert page.status_code == 200
    assert "Need a hint" in page.text


def test_logical_reasoning_bank_and_quiz(client):
    from app.coach.content import QUESTIONS

    reasoning = [q for q in QUESTIONS if q["kind"] == "logical_reasoning"]
    assert len(reasoning) >= 25
    for question in reasoning:
        assert len(question["options"]) == 4
        assert 0 <= question["correct_index"] < 4
        assert question["options"][question["correct_index"]] in question["interview_answer"]

    page = client.get("/coach/labs/reasoning")
    assert page.status_code == 200
    assert "Logical reasoning test" in page.text


def test_generated_questions_are_hidden_by_default(client):
    page = client.get("/coach/learn/java-basics")
    assert page.status_code == 200
    assert "No authored question for this topic yet." in page.text

    full = client.get("/coach/learn/java-basics?include_generated=1")
    assert full.status_code == 200
    assert "No authored question for this topic yet." not in full.text


def test_generated_scenarios_are_hidden_by_default(client, session):
    from app.coach.models import QuestionBankItem

    client.get("/coach/scenarios")
    row = session.scalar(
        select(QuestionBankItem).where(QuestionBankItem.source == "generated_scenario")
    )
    assert row is not None
    needle = row.prompt[:60]

    default = client.get("/coach/scenarios")
    assert needle not in default.text
    full = client.get("/coach/scenarios?include_generated=1")
    assert needle in full.text


def test_deep_blueprints_are_full_and_complete():
    from types import SimpleNamespace

    from app.coach.content import TOPICS
    from app.coach.content.deep_topics import DEEP_BLUEPRINTS, TOPIC_LIST
    from app.coach.mentor import blueprint_for

    assert len(TOPIC_LIST) == 25
    assert DEEP_BLUEPRINTS
    known = {t["slug"] for t in TOPICS}
    for slug in DEEP_BLUEPRINTS:
        assert slug in known
        topic = next(t for t in TOPICS if t["slug"] == slug)
        blueprint = blueprint_for(SimpleNamespace(**{"meta": {}, **topic}))
        assert blueprint["depth"] == "full"
        for key in ("tradeoffs", "worked_example", "debugging_case", "spoken_answer", "project_drill", "line_explanations"):
            assert blueprint[key], (slug, key)
        assert len(blueprint["followups"]) == 5
        assert all(item["q"] and item["a"] for item in blueprint["followups"])
