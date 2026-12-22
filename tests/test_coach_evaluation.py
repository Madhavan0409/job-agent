"""Evaluation contract: weights, no score without a judge, judge-based correctness."""

from __future__ import annotations

import pytest

from app.coach.content import QUESTIONS
from app.coach.content.answer_eval_set import RAG_QUESTION
from app.coach.evaluation import DIMENSION_LABELS, WEIGHTS, evaluate_answer

RAG = next(q for q in QUESTIONS if q["slug"] == "genai-what-is-rag")


class FakeJudge:
    name = "fake"

    def judge(self, question, answer):
        low = answer.lower()
        if "retrain" in low or "fine-tun" in low:
            return {
                "covered": [],
                "factual_errors": ["RAG does not retrain the model weights on documents."],
                "missing": ["retrieval", "context"],
                "why_followup": "What changes at query time?",
            }
        if len(answer.split()) < 6:
            return {
                "covered": [],
                "factual_errors": [],
                "missing": ["the mechanism"],
                "why_followup": "Can you say more?",
            }
        return {
            "covered": list(question.get("must_mention") or [])[:4],
            "factual_errors": [],
            "missing": [],
            "why_followup": "How would you evaluate it?",
        }


def test_weights_match_the_specification():
    assert WEIGHTS == {
        "technical": 0.35,
        "conceptual": 0.20,
        "practical": 0.20,
        "clarity": 0.15,
        "structure": 0.10,
    }
    assert sum(WEIGHTS.values()) == pytest.approx(1.0)
    assert set(DIMENSION_LABELS) == set(WEIGHTS)


def test_empty_answer_has_no_score_and_a_checklist():
    result = evaluate_answer(RAG, "")
    assert result.score is None
    assert "No answer submitted." in result.notes
    assert result.checklist
    assert result.improved_answer


def test_without_a_judge_there_is_no_score_only_a_checklist():
    result = evaluate_answer(RAG_QUESTION, "RAG retrieves documents for the model.")
    assert result.score is None
    assert result.evaluator == "self-check"
    assert result.dimensions == {}
    assert result.checklist
    assert any("retrain" in item.lower() for item in result.checklist)


def test_followup_is_always_offered():
    result = evaluate_answer(RAG, "RAG means retrieval.")
    assert result.followup.strip()


def test_judge_scores_a_strong_answer_and_exposes_dimensions():
    answer = (
        "RAG retrieves relevant chunks with embeddings and puts them in the prompt as context, "
        "so the answer is grounded in my documents. The model weights are not updated. "
        "For example, citations make a wrong answer easy to spot."
    )
    result = evaluate_answer(RAG, answer, judge=FakeJudge())
    assert result.score is not None and result.score >= 75
    assert set(result.dimensions) == set(WEIGHTS)
    assert result.correct_points
    assert result.followup == "How would you evaluate it?"


def test_the_retraining_claim_loses_to_a_correct_answer():
    wrong = evaluate_answer(
        RAG,
        "RAG retrains the model weights on your documents and fine-tunes the parameters.",
        judge=FakeJudge(),
    )
    right = evaluate_answer(
        RAG,
        "RAG retrieves chunks into the prompt as context; the model weights stay unchanged.",
        judge=FakeJudge(),
    )
    assert wrong.incorrect_points
    assert wrong.score < right.score
    assert wrong.followup == "What changes at query time?"


def test_a_thin_answer_scores_below_a_complete_one():
    thin = evaluate_answer(RAG, "RAG means retrieval.", judge=FakeJudge())
    full = evaluate_answer(
        RAG,
        "RAG retrieves relevant chunks with embeddings and puts them in the prompt as context. "
        "The model weights are not updated.",
        judge=FakeJudge(),
    )
    assert thin.score < full.score
