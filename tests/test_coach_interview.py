"""Interview state machine: one question at a time, scored and persisted."""

from __future__ import annotations

from sqlalchemy import select

from app.coach import interviewer
from app.coach.models import (
    InterviewAnswer,
    InterviewSession,
    KnowledgeScore,
    RevisionItem,
    WeakTopic,
)
from app.coach.seed import get_or_create_profile, seed_all


def _profile(session):
    seed_all(session)
    return get_or_create_profile(session)


def test_pick_questions_respects_the_format(session):
    profile = _profile(session)
    picks = interviewer.pick_questions(session, "technical_screen", count=4, seed=7)
    assert len(picks) == 4
    assert all(p["source"] == "bank" for p in picks)


def test_unknown_format_is_rejected(session):
    profile = _profile(session)
    try:
        interviewer.create_interview(session, profile, "not_a_format")
    except interviewer.InterviewError as exc:
        assert "Unknown interview format" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("expected InterviewError")


def test_full_interview_flow_persists_and_scores(session):
    class StrongJudge:
        def generate_json(self, prompt, num_predict=320):
            return {
                "covered": ["retrieval", "context", "the model weights are not updated"],
                "factual_errors": [],
                "missing": [],
                "why_followup": "How would you evaluate it?",
            }

    profile = _profile(session)
    interview = interviewer.create_interview(session, profile, "technical_screen", count=3, seed=11)
    assert interview.status == "active"
    assert interview.total_questions == 3

    seen_prompts = []
    for _ in range(3):
        question = interviewer.current_question(session, interview)
        assert question is not None
        seen_prompts.append(question["prompt"])
        answer = question["interview_answer"]
        interviewer.submit_answer(session, interview, answer, llm=StrongJudge())

    assert len(set(seen_prompts)) == 3
    assert interview.status == "completed"
    assert interview.current_index == 3
    assert interview.score is not None and interview.score > 0
    assert interview.summary

    answers = session.scalars(
        select(InterviewAnswer).where(InterviewAnswer.session_id == interview.id)
    ).all()
    assert len(answers) == 3
    assert [a.position for a in answers] == [1, 2, 3]
    assert all(a.dimension_scores for a in answers)

    assert session.scalar(select(KnowledgeScore.id)) is not None
    assert session.scalar(select(RevisionItem.id)) is not None


def test_short_answers_create_weak_topics(session):
    class StrictJudge:
        def generate_json(self, prompt, num_predict=320):
            return {
                "covered": [],
                "factual_errors": [],
                "missing": ["the mechanism"],
                "why_followup": "Can you explain why?",
            }

    profile = _profile(session)
    interview = interviewer.create_interview(session, profile, "technical_screen", count=2, seed=3)
    for _ in range(2):
        interviewer.submit_answer(session, interview, "I don't know.", llm=StrictJudge())
    assert interview.status == "completed"
    assert interview.score < 60
    weak = session.scalars(select(WeakTopic)).all()
    assert weak
    assert all(row.status == "open" for row in weak)


def test_cannot_answer_after_completion(session):
    profile = _profile(session)
    interview = interviewer.create_interview(session, profile, "technical_screen", count=1, seed=5)
    interviewer.submit_answer(session, interview, "A complete answer with a definition and an example.")
    assert interview.status == "completed"
    try:
        interviewer.submit_answer(session, interview, "extra")
    except interviewer.InterviewError as exc:
        assert "already complete" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected InterviewError")


def test_finish_early_scores_submitted_answers_only(session):
    class StrongJudge:
        def generate_json(self, prompt, num_predict=320):
            return {
                "covered": ["python"],
                "factual_errors": [],
                "missing": [],
                "why_followup": "What else?",
            }

    profile = _profile(session)
    interview = interviewer.create_interview(session, profile, "technical_screen", count=5, seed=2)
    interviewer.submit_answer(
        session, interview, "Python is a language. For example, it is used for data work.", llm=StrongJudge()
    )
    interviewer.finalise(session, interview)
    assert interview.status == "completed"
    answers = session.scalars(
        select(InterviewAnswer).where(InterviewAnswer.session_id == interview.id)
    ).all()
    assert len(answers) == 1
    assert interview.score == answers[0].score


def test_history_helpers_return_completed_sessions(session):
    profile = _profile(session)
    interview = interviewer.create_interview(session, profile, "technical_screen", count=1, seed=1)
    interviewer.submit_answer(session, interview, "SQL joins combine rows from two tables. For example, an inner join keeps matches.")
    history = interviewer.score_history(session, profile.id)
    assert [row.id for row in history] == [interview.id]
    dims = interviewer.dimension_history(session, profile.id)
    assert set(dims) == {"technical", "conceptual", "practical", "clarity", "structure"}


def test_company_question_can_be_included(session):
    from app.coach import company as company_tools

    profile = _profile(session)
    research = company_tools.research_company(
        session,
        "Acme",
        jd_text="We need Python, SQL and RAG experience with LangChain and embeddings.",
        fetch=False,
    )
    assert research.id
    picks = interviewer.pick_questions(session, "technical_screen", company="Acme", count=3, seed=4)
    assert any(p["source"] == "company" for p in picks)
    interview = interviewer.create_interview(session, profile, "technical_screen", company="Acme", count=3)
    question = interviewer.current_question(session, interview)
    assert question is not None
    assert question["evidence"] in {"PREDICTED", "REPORTED", "VERIFIED"}
