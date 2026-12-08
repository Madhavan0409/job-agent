"""Scenario Lab: applied questions, rubric feedback and interview format."""

from __future__ import annotations

from sqlalchemy import select

from app.coach.models import InterviewSession, QuestionBankItem


def test_scenario_list_and_detail_render(client, session):
    listing = client.get("/coach/scenarios")
    assert listing.status_code == 200
    assert "Scenario Lab" in listing.text

    scenario = session.scalar(
        select(QuestionBankItem).where(QuestionBankItem.kind == "scenario_lab")
    )
    assert scenario is not None
    detail = client.get(f"/coach/scenarios/{scenario.id}")
    assert detail.status_code == 200
    assert scenario.prompt[:40] in detail.text


def test_scenario_answer_returns_rubric_feedback(client, session):
    client.get("/coach/scenarios")
    scenario = session.scalar(
        select(QuestionBankItem).where(QuestionBankItem.kind == "scenario_lab")
    )
    response = client.post(
        f"/coach/scenarios/{scenario.id}/answer",
        data={
            "answer": (
                "I would state my assumptions, reproduce the problem with a minimal case, "
                "check the contract and the edge cases, measure before changing anything, "
                "and verify the fix with a regression test plus a metric."
            )
        },
    )
    assert response.status_code == 200
    assert "Feedback" in response.text
    assert "Model answer" in response.text


def test_unknown_scenario_is_404(client):
    response = client.get("/coach/scenarios/999999")
    assert response.status_code == 404


def test_applied_scenario_interview_picks_only_scenarios(client, session):
    client.get("/coach/scenarios")
    started = client.post(
        "/coach/interview/start",
        data={"format": "applied_scenario", "mode": "practice", "count": "2"},
        follow_redirects=False,
    )
    assert started.status_code == 303

    interview = session.scalar(select(InterviewSession).order_by(InterviewSession.id.desc()))
    assert interview is not None
    ids = [ref["id"] for ref in interview.question_ids if ref["source"] == "bank"]
    assert ids
    kinds = {session.get(QuestionBankItem, question_id).kind for question_id in ids}
    assert kinds == {"scenario_lab"}
