"""Judge-based evaluation: correctness from a model, never from keyword counts."""

from __future__ import annotations

from collections import Counter

from app.coach.content.answer_eval_set import ANSWER_SET, RAG_QUESTION
from app.coach.evaluation import evaluate_answer

GLOSSARY = {
    "retrieval", "chunks", "embedding", "context", "prompt", "vector", "database",
    "grounding", "citations", "precision", "recall", "f1", "confusion", "matrix",
    "roc", "auc", "b-tree", "index", "query", "plan", "cardinality", "mutable",
    "default", "argument", "shared", "state", "none", "sentinel", "list", "object",
    "depends", "fastapi", "dependency", "injection", "yield", "override", "request",
    "scope", "true", "positive", "false", "negative",
}


class FakeJudge:
    """Deterministic stand-in: it checks the plumbing, not the model."""

    name = "fake"

    def judge(self, question, answer):
        words = answer.lower().split()
        terms = [w.strip(".,:;()[]") for w in words]
        if len(words) < 5:
            return {
                "covered": [],
                "factual_errors": [],
                "missing": list(question.get("must_mention") or [])[:2],
                "why_followup": "Can you say more?",
            }
        if "retrain" in answer.lower() or "fine-tun" in answer.lower():
            return {
                "covered": [],
                "factual_errors": ["RAG does not retrain the model weights on documents."],
                "missing": list(question.get("must_mention") or [])[:3],
                "why_followup": "What changes at query time?",
            }
        ratio = sum(1 for t in terms if t in GLOSSARY) / max(1, len(terms))
        if ratio > 0.6:
            return {
                "covered": [],
                "factual_errors": [],
                "missing": list(question.get("must_mention") or [])[:3],
                "why_followup": "Which point can you explain without the term?",
            }
        return {
            "covered": list(question.get("must_mention") or [])[:4],
            "factual_errors": [],
            "missing": [],
            "why_followup": "How would you evaluate it?",
        }


def test_no_judge_gives_a_checklist_and_no_score():
    result = evaluate_answer(RAG_QUESTION, "RAG retrieves chunks and puts them in the prompt.")
    assert result.score is None
    assert result.evaluator == "self-check"
    assert result.checklist
    assert any("retrain" in item.lower() for item in result.checklist)
    assert result.dimensions == {}


def test_judge_failure_falls_back_to_the_checklist():
    class Silent:
        name = "silent"

        def judge(self, question, answer):
            return None

    result = evaluate_answer(RAG_QUESTION, "RAG retrieves chunks for the model.", judge=Silent())
    assert result.score is None
    assert any("did not return" in note for note in result.notes)


def test_retraining_claim_is_a_factual_error_with_a_judge():
    wrong = evaluate_answer(
        RAG_QUESTION,
        "RAG retrains the model weights on your documents so it remembers them.",
        judge=FakeJudge(),
    )
    right = evaluate_answer(
        RAG_QUESTION,
        "RAG retrieves chunks into the prompt; the model weights are not updated.",
        judge=FakeJudge(),
    )
    assert wrong.incorrect_points
    assert any("weights" in item.lower() for item in wrong.incorrect_points)
    assert right.score > wrong.score


def test_labelled_set_is_large_and_balanced():
    assert len(ANSWER_SET) >= 30
    categories = Counter(item["category"] for item in ANSWER_SET)
    assert set(categories) == {"correct", "wrong", "keyword_dump", "too_short"}
    per_question = Counter(item["question"]["prompt"] for item in ANSWER_SET)
    assert all(count >= 4 for count in per_question.values())
    assert any(
        "retrain" in item["answer"].lower()
        for item in ANSWER_SET
        if item["category"] == "wrong"
    )
    for item in ANSWER_SET:
        assert item["question"].get("must_mention")
