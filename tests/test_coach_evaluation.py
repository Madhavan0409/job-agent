"""Evaluation rubric behaviour: weights, caps and anti-memorisation gates."""

from __future__ import annotations

import pytest

from app.coach.content import QUESTIONS
from app.coach.evaluation import DIMENSION_LABELS, WEIGHTS, evaluate_answer

RAG = next(q for q in QUESTIONS if q["slug"] == "genai-what-is-rag")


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


def test_empty_answer_scores_zero():
    result = evaluate_answer(RAG, "")
    assert result.score == 0.0
    assert "No answer submitted." in result.notes
    assert result.improved_answer


def test_very_short_answer_is_capped():
    result = evaluate_answer(RAG, "RAG retrieves documents for the model.")
    assert result.score <= 25.0
    assert any("too short" in note for note in result.notes)


def test_short_but_meaningful_answer_is_capped_below_excellent():
    answer = (
        "RAG retrieves relevant chunks with embeddings and puts them in the prompt, so the answer is grounded "
        "in my documents and can cite them."
    )
    result = evaluate_answer(RAG, answer)
    assert result.score <= 55.0
    assert any("definition" in item.lower() for item in result.corrections)


def test_keyword_stuffing_does_not_score_high():
    answer = (
        "Retrieval chunks grounding retrieval chunks grounding retrieval chunks grounding retrieval chunks "
        "grounding retrieval chunks grounding retrieval chunks grounding retrieval chunks grounding retrieval "
        "chunks grounding retrieval chunks grounding retrieval chunks grounding retrieval chunks grounding "
        "retrieval chunks grounding retrieval chunks grounding retrieval chunks grounding."
    )
    result = evaluate_answer(RAG, answer)
    assert result.score <= 65.0
    assert any("recalled keywords" in note for note in result.notes)


def test_missing_key_concepts_caps_the_technical_dimension():
    answer = (
        "I think RAG is a way to fine-tune the model on my own documents by training it with new data. "
        "It changes the weights so the model remembers my files. It is always better than prompting because "
        "the model then knows everything about my company and never hallucinates."
    )
    result = evaluate_answer(RAG, answer)
    assert result.score <= 60.0
    assert result.missing_points
    assert result.incorrect_points


def test_strong_structured_answer_scores_well():
    answer = (
        "RAG, retrieval-augmented generation, separates what the model knows from what it can look up. "
        "At ingestion I chunk documents, embed them and store the vectors with metadata. At query time I embed "
        "the question, retrieve the top chunks, optionally rerank, and put them in the prompt so the answer is "
        "grounded and can cite sources. For example, in my citation project I chunked PDFs and showed the source "
        "snippet next to each claim, which made wrong answers easy to spot. However, it does not eliminate "
        "hallucination: if retrieval misses the right chunk, the model can still answer confidently from its "
        "weights. That is why I evaluate recall@k separately from answer quality."
    )
    result = evaluate_answer(RAG, answer)
    assert result.score >= 75.0
    assert result.dimensions["technical"] >= 80
    assert result.correct_points
    assert result.improved_answer


def test_copying_the_model_answer_is_flagged():
    result = evaluate_answer(RAG, RAG["interview_answer"])
    assert any("closely matches the model answer" in note for note in result.notes)


def test_every_dimension_is_present_and_bounded():
    result = evaluate_answer(RAG, RAG["advanced_answer"])
    assert set(result.dimensions) == set(WEIGHTS)
    for value in result.dimensions.values():
        assert 0.0 <= value <= 100.0
    assert 0.0 <= result.score <= 100.0


def test_followup_is_always_offered():
    result = evaluate_answer(RAG, "RAG means retrieval.")
    assert result.followup.strip()


def test_company_question_without_must_mention_uses_keywords():
    company_question = {
        "prompt": "How would you evaluate a RAG pipeline?",
        "simple_answer": "",
        "interview_answer": "Measure retrieval and generation separately.",
        "advanced_answer": "",
        "keywords": ["recall", "precision", "faithfulness"],
        "must_mention": [],
        "avoid": [],
        "common_wrong": [],
        "example": "",
        "followups": ["Which metric first?"],
        "kind": "company",
        "answer_structure": "definition-working-example",
        "difficulty": "intermediate",
    }
    result = evaluate_answer(
        company_question,
        "Evaluate retrieval with recall and precision, then generation with faithfulness, because they fail "
        "independently. For example, retrieval can recall the right chunk while the generator still ignores it.",
    )
    assert result.score > 0
    assert result.dimensions["technical"] > 50
