"""Dynamic role prep: concepts, answered questions, honest evidence labels."""

from __future__ import annotations

from sqlalchemy import select

from app.coach.models import CompanyQuestion, CompanyResearch
from app.coach.prep import build_role_prep, latest_plan, manual_question_links, role_skills
from app.coach.seed import seed_all


def _questions(session, plan):
    return session.scalars(
        select(CompanyQuestion).where(
            CompanyQuestion.company_research_id == plan.company_research_id
        )
    ).all()


def test_ai_developer_prep_builds_concepts_and_answered_questions(session):
    seed_all(session)
    plan = build_role_prep(session, "Google", "AI Developer")

    assert plan.role == "AI Developer"
    assert plan.concepts
    assert any(concept["track"] == "generative_ai" for concept in plan.concepts)
    assert all(concept["learn_url"].startswith("/coach/learn/") for concept in plan.concepts)

    questions = _questions(session, plan)
    assert questions
    # The engine never claims the company asked a question.
    assert {question.evidence for question in questions} == {"PREDICTED"}
    assert all(question.expected_answer for question in questions)
    assert all(question.source_kind for question in questions)
    assert all("google" not in question.question.lower() for question in questions)


def test_role_hints_are_generic_not_company_specific():
    ai = role_skills("AI Developer")
    analyst = role_skills("Data Analyst")
    assert "RAG" in ai and "Python" in ai
    assert "SQL" in analyst and "Power BI" in analyst


def test_prep_works_for_another_company_with_the_same_role(session):
    seed_one = build_role_prep(session, "Acme Corp", "AI Developer", max_questions=6)
    seed_two = build_role_prep(session, "Globex", "AI Developer", max_questions=6)

    assert [c["slug"] for c in seed_one.concepts] == [c["slug"] for c in seed_two.concepts]
    assert {q.evidence for q in _questions(session, seed_one)} == {"PREDICTED"}
    assert {q.evidence for q in _questions(session, seed_two)} == {"PREDICTED"}


def test_reported_questions_only_come_from_pasted_text(session):
    seed_all(session)
    plan = build_role_prep(
        session,
        "Google",
        "AI Developer",
        report_text=(
            "The first round asked: How does attention work? "
            "Then: How would you evaluate a RAG pipeline?"
        ),
        source_url="https://example.com/interview-experience",
        max_questions=4,
    )
    assert plan.reported_questions == 2
    reported = [q for q in _questions(session, plan) if q.evidence == "REPORTED"]
    assert len(reported) == 2
    assert all(q.source_url == "https://example.com/interview-experience" for q in reported)
    assert all(q.question.endswith("?") for q in reported)


def test_no_verified_claims_when_fetching_is_disabled(session):
    seed_all(session)
    plan = build_role_prep(
        session,
        "Google",
        "AI Developer",
        source_url="https://careers.google.com",
        fetch=False,
        max_questions=4,
    )
    research = session.get(CompanyResearch, plan.company_research_id)
    assert plan.verified_rounds == 0
    assert not (research.interview_rounds or [])
    assert any("Fetching was disabled" in note for note in plan.notes)


def test_uncovered_skill_is_reported_as_a_gap(session, monkeypatch):
    from app.coach import skills as skill_tools

    seed_all(session)
    base = skill_tools.synonyms()
    monkeypatch.setattr(
        skill_tools,
        "synonyms",
        lambda: {**base, "Quantum widgets": ["quantum widget"]},
    )
    plan = build_role_prep(session, "Acme", "Quantum Widget Developer", max_questions=4)
    assert "Quantum widgets" in plan.skills
    assert "Quantum widgets" in plan.gaps
    # Gaps are never silently filled with invented curriculum.
    assert all("quantum" not in concept["title"].lower() for concept in plan.concepts)


def test_repeating_the_same_prep_does_not_duplicate_questions(session):
    seed_all(session)
    first = build_role_prep(session, "Google", "AI Developer", max_questions=8)
    first_count = len(_questions(session, first))
    second = build_role_prep(session, "Google", "AI Developer", max_questions=8)
    assert len(_questions(session, second)) == first_count
    assert second.created_questions == 0


def test_manual_question_links_are_search_only():
    links = manual_question_links("Google", "AI Developer")
    names = {link["name"] for link in links}
    assert {"Reddit", "Glassdoor", "LeetCode Discuss", "Blind", "LinkedIn"} <= names
    assert all(link["url"].startswith("https://") for link in links)
    assert all("Google" in link["url"] for link in links)


def test_latest_plan_is_returned_for_display(session):
    seed_all(session)
    first = build_role_prep(session, "Google", "AI Developer", max_questions=3)
    second = build_role_prep(session, "Google", "Data Analyst", max_questions=3)
    latest = latest_plan(session, first.company_research_id)
    assert latest is not None
    assert latest.role == second.role == "Data Analyst"


def test_prep_over_http_renders_concepts(client):
    created = client.post(
        "/coach/company/research",
        data={"company": "Google", "website": "", "careers_url": "", "jd_text": ""},
        follow_redirects=False,
    )
    assert created.status_code == 303

    response = client.post(
        "/coach/company/google/prep",
        data={
            "role": "AI Developer",
            "jd_text": "Python, RAG, embeddings and vector search.",
            "max_questions": "8",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    page = client.get(response.headers["location"])
    assert page.status_code == 200
    assert "Prep plan: AI Developer" in page.text
    assert "Concepts to learn" in page.text
    assert "PREDICTED" in page.text
    assert "No authored topic yet" not in page.text or "gaps" in page.text
