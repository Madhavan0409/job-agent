"""Company research: evidence classification and honest failure modes."""

from __future__ import annotations

from sqlalchemy import select

from app.coach import company as company_tools
from app.coach.models import CompanyQuestion, CompanyResearch


def test_private_and_invalid_urls_are_refused(monkeypatch):
    for url in (
        "http://127.0.0.1:8000/",
        "http://localhost/",
        "http://192.168.1.10/",
        "file:///etc/passwd",
        "ftp://example.com/",
        "https://example.com:8443/",
    ):
        ok, reason = company_tools.is_allowed_url(url)
        assert ok is False, url
        assert reason


def test_public_url_is_allowed_when_dns_is_public(monkeypatch):
    monkeypatch.setattr(company_tools, "_is_public_host", lambda host: host == "example.com")
    ok, reason = company_tools.is_allowed_url("https://example.com/about")
    assert ok is True
    assert reason == ""


def test_fetch_refuses_private_hosts_without_network(monkeypatch):
    monkeypatch.setattr(company_tools, "_is_public_host", lambda host: False)
    page = company_tools.fetch_page("http://127.0.0.1/")
    assert page["ok"] is False
    assert "public" in page["error"].lower()


def test_jd_only_research_creates_predicted_questions(session):
    from app.coach.seed import seed_all

    seed_all(session)
    research = company_tools.research_company(
        session,
        "Acme Analytics",
        jd_text=(
            "We are hiring a data scientist. You will write Python and SQL, build machine learning models "
            "with scikit-learn, and ship RAG pipelines with LangChain and embeddings."
        ),
        fetch=False,
    )
    assert research.status == "jd_only"
    assert research.website == ""
    assert research.fetched_at is None
    assert "No official site" in research.evidence_note

    questions = company_tools.company_questions(session, research.id)
    assert questions
    assert {q.evidence for q in questions} == {"PREDICTED"}
    # A predicted question is grounded in a curriculum topic, not invented.
    assert all(q.source_kind in {"job_description", "technology_stack"} for q in questions)
    assert all(q.question.strip() for q in questions)
    assert all(q.expected_answer.strip() for q in questions)


def test_no_website_and_no_jd_is_unresearched(session):
    research = company_tools.research_company(session, "Unknown Co", fetch=False)
    assert research.status == "unresearched"
    assert research.questions == []
    assert "Add the company website" in research.evidence_note


def test_reported_experience_is_classified_and_sourced(session):
    text = (
        "Round 1 was a Python coding screen. Round 2 asked: What is the difference between a list and a tuple? "
        "Then they asked: How would you debug a slow SQL join?"
    )
    result = company_tools.add_reported_experience(
        session, "Acme Analytics", "https://example.com/interview-experience", text
    )
    assert result["created"] == 2
    research = result["research"]
    rows = company_tools.company_questions(session, research.id)
    reported = [q for q in rows if q.evidence == "REPORTED"]
    assert len(reported) == 2
    assert all(q.source_url == "https://example.com/interview-experience" for q in reported)
    assert all("No verified answer key" in q.expected_answer for q in reported)
    counts = company_tools.evidence_counts(rows)
    assert counts["REPORTED"] == 2
    assert counts["VERIFIED"] == 0
    assert "not company-endorsed" in research.evidence_note


def test_reported_requirement_is_enforced(session):
    try:
        company_tools.add_reported_experience(session, "Acme", "", "")
    except ValueError as exc:
        assert "Paste" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected ValueError")


def test_company_research_is_upserted(session):
    first = company_tools.research_company(session, "Acme Analytics", fetch=False)
    second = company_tools.research_company(session, "acme analytics", fetch=False)
    assert first.id == second.id
    assert session.query(CompanyResearch).count() == 1


def test_evidence_ordering_puts_verified_first(session):
    research = company_tools.research_company(session, "Acme", fetch=False)
    session.add_all(
        [
            CompanyQuestion(
                company_research_id=research.id,
                company="Acme",
                question="Predicted question?",
                evidence="PREDICTED",
            ),
            CompanyQuestion(
                company_research_id=research.id,
                company="Acme",
                question="Verified question?",
                evidence="VERIFIED",
                source_url="https://acme.example/careers",
            ),
        ]
    )
    session.flush()
    rows = company_tools.company_questions(session, research.id)
    assert [q.evidence for q in rows] == ["VERIFIED", "PREDICTED"]
