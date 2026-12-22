"""Answer evaluation.

The rubric is deterministic first. A local LLM may refine the wording of
feedback and nudge dimension scores, but it cannot rescue an answer that
the rubric found thin: the LLM contribution is bounded, and the final
score is always recomputed from the five weighted dimensions.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from app.coach.models import QuestionBankItem

WEIGHTS = {
    "technical": 0.35,
    "conceptual": 0.20,
    "practical": 0.20,
    "clarity": 0.15,
    "structure": 0.10,
}

DIMENSION_LABELS = {
    "technical": "Technical correctness",
    "conceptual": "Conceptual understanding",
    "practical": "Practical knowledge",
    "clarity": "Communication clarity",
    "structure": "Structure and completeness",
}

CONNECTIVES = [
    "because",
    "therefore",
    "so that",
    "which means",
    "that means",
    "depends",
    "trade-off",
    "tradeoff",
    "however",
    "whereas",
    "instead",
    "on the other hand",
    "so",
    "which",
    "if",
    "when",
    "while",
    "but",
    "that is why",
]

DEFINITION_MARKERS = [" is a ", " is an ", " refers to ", " means ", " defined as ", " stands for "]

EXAMPLE_MARKERS = [
    "for example",
    "for instance",
    "e.g.",
    "in practice",
    "in my project",
    "in our project",
    "i built",
    "i used",
    "we used",
    "use case",
    "such as",
    "concretely",
]

PRACTICAL_MARKERS = [
    "python",
    "sql",
    "pandas",
    "numpy",
    "fastapi",
    "langchain",
    "embedding",
    "chunk",
    "retriev",
    "prompt",
    "rerank",
    "vector",
    "database",
    "index",
    "api",
    "production",
    "latency",
    "cost",
    "dataset",
    "model",
    "query",
    "deploy",
    "test",
    "cache",
    "log",
    "citation",
    "ground",
]

ORDER_MARKERS = [
    "first",
    "second",
    "third",
    "then",
    "next",
    "finally",
    "to summarise",
    "in summary",
    "overall",
    "at ingestion",
    "at query time",
    "however",
    "that is why",
]

STAR_MARKERS = ["situation", "task", "action", "result", "the problem was", "my role", "i decided"]

LIMITATION_MARKERS = ["limitation", "trade-off", "tradeoff", "downside", "however", "but ", "caveat", "does not"]

FILLERS = ["um", "uh", "like,", "you know", "basically", "actually", "kind of", "sort of", "stuff"]

ABSOLUTES = ["always", "never", "guarantees", "guaranteed", "100%", "impossible", "no risk", "eliminates"]

GRAMMAR_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bi\b"), "'I' should be capitalised."),
    (re.compile(r"\bam having\b", re.I), "Use 'I have' instead of 'I am having'."),
    (re.compile(r"\bdidn't went\b", re.I), "Use 'didn't go' after 'didn't'."),
    (re.compile(r"\bmore better\b", re.I), "Use 'better', not 'more better'."),
    (re.compile(r"\bexplain about\b", re.I), "Use 'explain' without 'about'."),
    (re.compile(r"\s{2,}"), "Remove repeated spaces."),
]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", _norm(text))


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", (text or "").strip()) if s.strip()]


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _phrase_present(text: str, phrase: str) -> bool:
    """Lenient phrase match: exact, or most content words present.

    Words are compared by a light stem so that "grounding"/"grounded",
    "embeddings"/"embed" and "citations"/"cite" count as the same idea.
    """
    p = _norm(phrase)
    if not p:
        return False
    if p in text:
        return True
    parts = [w for w in re.findall(r"[a-z0-9']+", p) if len(w) > 2]
    if not parts:
        return False
    text_stems = {_stem(word) for word in re.findall(r"[a-z0-9']+", text)}
    hits = sum(1 for word in parts if _stem(word) in text_stems)
    return hits / len(parts) >= 0.8


_SUFFIXES = (
    "ations",
    "ation",
    "ings",
    "ing",
    "ions",
    "ion",
    "ments",
    "ment",
    "ness",
    "ities",
    "ity",
    "ies",
    "ied",
    "ers",
    "er",
    "ed",
    "es",
    "s",
)


def _stem(word: str) -> str:
    value = word
    for suffix in _SUFFIXES:
        if len(value) - len(suffix) >= 3 and value.endswith(suffix):
            value = value[: -len(suffix)]
            break
    if len(value) > 3 and value.endswith("e"):
        value = value[:-1]
    return value


def _coverage(text: str, phrases: list[str]) -> tuple[float, list[str], list[str]]:
    if not phrases:
        return 0.0, [], []
    matched = [p for p in phrases if _phrase_present(text, p)]
    missing = [p for p in phrases if p not in matched]
    return len(matched) / len(phrases), matched, missing


NEGATIONS = re.compile(
    r"\b(?:not|never|no|without|doesn't|don't|isn't|aren't|cannot|can't|rather than|instead of)\b"
)


def _negated_claim(text: str, phrase: str) -> bool:
    """True when every mention of the claim is inside a negated clause.

    ``avoid`` phrases are wrong claims. "It does not eliminate hallucination"
    must not be penalised as if the candidate had claimed it does.
    """
    words = [w for w in re.findall(r"[a-z0-9']+", _norm(phrase)) if len(w) > 3]
    if not words:
        return False
    candidates = words[1:] or words
    mentions = 0
    for word in candidates:
        for match in re.finditer(rf"\b{re.escape(_stem(word))}", text):
            mentions += 1
            window = text[max(0, match.start() - 45) : match.start()]
            if not NEGATIONS.search(window):
                return False
    return mentions > 0


@dataclass
class Evaluation:
    score: float | None
    dimensions: dict[str, float]
    correct_points: list[str] = field(default_factory=list)
    missing_points: list[str] = field(default_factory=list)
    incorrect_points: list[str] = field(default_factory=list)
    corrections: list[str] = field(default_factory=list)
    improved_answer: str = ""
    followup: str = ""
    evaluator: str = "rubric"
    notes: list[str] = field(default_factory=list)
    checklist: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "score": self.score,
            "dimensions": self.dimensions,
            "correct_points": self.correct_points,
            "missing_points": self.missing_points,
            "incorrect_points": self.incorrect_points,
            "corrections": self.corrections,
            "improved_answer": self.improved_answer,
            "followup": self.followup,
            "evaluator": self.evaluator,
            "notes": self.notes,
            "checklist": self.checklist,
        }


def _question_dict(question: QuestionBankItem | dict[str, Any]) -> dict[str, Any]:
    if isinstance(question, dict):
        return question
    return {
        "prompt": question.prompt,
        "simple_answer": question.simple_answer,
        "interview_answer": question.interview_answer,
        "advanced_answer": question.advanced_answer,
        "keywords": question.keywords or [],
        "must_mention": question.must_mention or [],
        "avoid": question.avoid or [],
        "common_wrong": question.common_wrong or [],
        "example": question.example or "",
        "followups": question.followups or [],
        "kind": question.kind,
        "answer_structure": question.answer_structure,
        "difficulty": question.difficulty,
    }


def _legacy_rubric(
    question: QuestionBankItem | dict[str, Any],
    answer: str,
    *,
    llm: Any | None = None,
) -> Evaluation:
    q = _question_dict(question)
    answer = (answer or "").strip()
    text = _norm(answer)
    words = _words(answer)
    sentences = _sentences(answer)
    word_count = len(words)

    if word_count == 0:
        return Evaluation(
            score=0.0,
            dimensions={k: 0.0 for k in WEIGHTS},
            missing_points=list(q.get("must_mention", [])),
            improved_answer=q.get("interview_answer", ""),
            followup=(q.get("followups") or [""])[0],
            notes=["No answer submitted."],
        )

    must_cov, matched_must, missing_must = _coverage(text, q.get("must_mention", []))
    key_cov, matched_keys, _ = _coverage(text, q.get("keywords", []))
    if not q.get("must_mention"):
        # Company/predicted questions carry criteria rather than curated
        # must-mention phrases; use the keyword coverage for both.
        must_cov = key_cov
        matched_must = matched_keys[:6]
        missing_must = [k for k in q.get("keywords", []) if k not in matched_keys][:6]
    technical = _clamp(0.7 * must_cov * 100 + 0.3 * key_cov * 100)

    connective_hits = sum(1 for c in CONNECTIVES if c in text)
    definition = any(marker in f" {text} " for marker in DEFINITION_MARKERS)
    depth = min(1.0, word_count / 120)
    conceptual = _clamp(28 + min(30, connective_hits * 7) + (12 if definition else 0) + 30 * depth)

    example_hits = sum(1 for m in EXAMPLE_MARKERS if m in text)
    practical_hits = sum(1 for m in PRACTICAL_MARKERS if re.search(rf"\b{re.escape(m)}", text))
    has_numbers = bool(re.search(r"\b\d+(?:\.\d+)?%?\b", text))
    practical = _clamp(
        20
        + min(25, example_hits * 14)
        + min(20, practical_hits * 3)
        + (10 if has_numbers else 0)
        + (15 if word_count >= 70 else 0)
    )

    avg_len = word_count / max(1, len(sentences))
    clarity = 72.0
    if avg_len < 7:
        clarity -= 12
    elif avg_len > 30:
        clarity -= 15
    filler_hits = sum(text.count(f) for f in FILLERS)
    clarity -= min(15, filler_hits * 4)
    if re.search(r"\bi\b", answer):
        clarity -= 5
    if word_count > 450:
        clarity -= 8
    if "\n" in answer:
        clarity += 5
    clarity = _clamp(clarity)

    ordered = sum(1 for m in ORDER_MARKERS if m in text)
    star = sum(1 for m in STAR_MARKERS if m in text)
    limitation = any(m in text for m in LIMITATION_MARKERS)
    structure = 38.0 + min(24, ordered * 8) + min(16, star * 4)
    structure += 8 if limitation else 0
    structure += 7 if "\n" in answer else 0
    structure += 10 if 55 <= word_count <= 300 else 0
    structure = _clamp(structure)

    # Penalties for demonstrably wrong or overconfident claims.
    avoid_hits = [
        p
        for p in q.get("avoid", [])
        if _phrase_present(text, p) and not _negated_claim(text, p)
    ]
    absolute_hits = [p for p in ABSOLUTES if re.search(rf"\b{re.escape(p)}\b", text)]
    technical = _clamp(technical - 10 * len(avoid_hits) - 4 * min(3, len(absolute_hits)))

    dimensions = {
        "technical": round(technical, 1),
        "conceptual": round(conceptual, 1),
        "practical": round(practical, 1),
        "clarity": round(clarity, 1),
        "structure": round(structure, 1),
    }
    raw = sum(dimensions[k] * WEIGHTS[k] for k in WEIGHTS)

    # Gates: thin or keyword-stuffed answers cannot score high.
    caps: list[tuple[float, str]] = []
    if word_count < 15:
        caps.append((25.0, "The answer is too short to demonstrate understanding (under 15 words)."))
    elif word_count < 35:
        caps.append((55.0, "The answer is short; add a definition, a mechanism and an example."))
    if must_cov < 0.3 and (q.get("must_mention") or q.get("keywords")):
        caps.append((60.0, "Key concepts expected in the answer were missing."))
    if must_cov >= 0.8 and connective_hits <= 1 and example_hits == 0:
        caps.append((65.0, "This looks like recalled keywords without explanation. Add why it works and an example."))
    if example_hits == 0 and word_count < 80:
        caps.append((75.0, "No concrete example was given."))

    applied_caps = [cap for cap, _message in caps if raw > cap]
    score = min([raw, *[cap for cap, _message in caps]]) if caps else raw
    score = round(_clamp(score), 1)
    correct_points: list[str] = []
    for phrase in matched_must[:6]:
        correct_points.append(f"Covered: {phrase}")
    for phrase in matched_keys[:8]:
        if len(correct_points) >= 8:
            break
        correct_points.append(f"Mentioned: {phrase}")
    if not correct_points:
        correct_points.append("The answer is on topic but does not yet contain the expected technical terms.")

    incorrect: list[str] = []
    for phrase in avoid_hits:
        incorrect.append(f"Unsupported or oversimplified claim: '{phrase}'.")
    if absolute_hits:
        incorrect.append(
            "Absolute wording detected ("
            + ", ".join(sorted(set(absolute_hits))[:3])
            + "). Interviewers expect qualified, conditional statements."
        )

    corrections: list[str] = []
    for phrase in avoid_hits:
        corrections.append(f"Do not claim '{phrase}'. State the mechanism and its limits instead.")
    if absolute_hits:
        corrections.append("Replace absolutes with conditions: 'in most cases', 'for small inputs', 'this fails when ...'.")
    for pattern, message in GRAMMAR_RULES:
        if pattern.search(answer):
            corrections.append(message)
    if avg_len > 30:
        corrections.append("Split long sentences. Aim for 12–22 words per sentence when speaking.")
    if not definition and word_count >= 15:
        corrections.append("Open with a one-sentence definition before adding detail.")
    if word_count < 35:
        corrections.append("A complete answer needs a definition, the mechanism, and one concrete example.")

    improved = q.get("interview_answer", "")
    notes: list[str] = [message for _cap, message in caps]
    model_overlap = _jaccard(text, _norm(improved))
    if model_overlap > 0.75:
        notes.append("Your wording closely matches the model answer; add a personal example so it sounds like you.")
    followups = q.get("followups") or []
    followup = followups[0] if followups else "Can you give a concrete example from one of your projects?"

    evaluation = Evaluation(
        score=score,
        dimensions=dimensions,
        correct_points=correct_points,
        missing_points=missing_must[:8],
        incorrect_points=incorrect,
        corrections=corrections,
        improved_answer=improved,
        followup=followup,
        evaluator="rubric",
        notes=notes,
    )

    if llm is not None:
        _refine_with_llm(evaluation, q, answer, llm)
    return evaluation


def _jaccard(a: str, b: str) -> float:
    wa = set(_words(a))
    wb = set(_words(b))
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def _refine_with_llm(evaluation: Evaluation, q: dict[str, Any], answer: str, llm: Any) -> None:
    """Bounded LLM refinement. Never raises and never runs without Ollama."""
    prompt = (
        "You are a strict but fair technical interviewer. Evaluate the candidate answer.\n"
        "Return JSON only with this schema:\n"
        '{"dimensions": {"technical": 0-100, "conceptual": 0-100, "practical": 0-100, '
        '"clarity": 0-100, "structure": 0-100}, '
        '"correct_points": ["..."], "missing_points": ["..."], "incorrect_points": ["..."], '
        '"corrections": ["..."], "followup": "one question"}\n'
        "Rules: do not reward keyword stuffing; an answer without a mechanism or example is not excellent; "
        "be concise; do not invent facts.\n\n"
        f"QUESTION: {q.get('prompt', '')}\n"
        f"EXPECTED KEY POINTS: {', '.join(q.get('must_mention', []))}\n"
        f"CANDIDATE ANSWER:\n{answer[:4000]}\n\nJSON:"
    )
    try:
        data = llm.generate_json(prompt, num_predict=420)
    except Exception:  # noqa: BLE001 - optional enrichment
        return
    if not isinstance(data, dict):
        return
    dims = data.get("dimensions")
    if not isinstance(dims, dict):
        return

    changed = False
    for key in WEIGHTS:
        try:
            llm_value = float(dims.get(key))
        except (TypeError, ValueError):
            continue
        rubric_value = evaluation.dimensions[key]
        bounded = max(rubric_value - 12, min(rubric_value + 12, llm_value))
        blended = round(0.6 * rubric_value + 0.4 * bounded, 1)
        if abs(blended - rubric_value) >= 0.5:
            changed = True
        evaluation.dimensions[key] = blended

    if changed:
        evaluation.score = round(
            _clamp(sum(evaluation.dimensions[k] * WEIGHTS[k] for k in WEIGHTS)), 1
        )
        # LLM cannot lift an answer above the deterministic thinness caps.
        if len(_words(answer)) < 35:
            evaluation.score = min(evaluation.score, 55.0)
        evaluation.evaluator = "rubric+llm"

    for field_name in ("correct_points", "missing_points", "incorrect_points", "corrections"):
        values = data.get(field_name)
        if isinstance(values, list) and values:
            cleaned = [str(v)[:240] for v in values[:8] if str(v).strip()]
            if cleaned:
                setattr(evaluation, field_name, cleaned)
    followup = data.get("followup")
    if isinstance(followup, str) and followup.strip():
        evaluation.followup = followup.strip()[:300]


def summary_for_session(answers: list[Any]) -> tuple[float, dict[str, float]]:
    """Average the per-answer scores and the dimension scores separately.

    The session score is the mean of the answer scores because each answer
    already passed through the full rubric, including the thinness caps.
    Recomputing it from the uncapped dimensions would inflate a session made
    of short answers.
    """
    if not answers:
        return 0.0, {k: 0.0 for k in WEIGHTS}
    dims = {k: 0.0 for k in WEIGHTS}
    for answer in answers:
        for key in WEIGHTS:
            value = (answer.dimension_scores or {}).get(key, answer.score)
            try:
                dims[key] += float(value)
            except (TypeError, ValueError):
                dims[key] += float(answer.score or 0)
    n = len(answers)
    dims = {k: round(v / n, 1) for k, v in dims.items()}
    score = round(sum(float(answer.score or 0) for answer in answers) / n, 1)
    return score, dims


def load_feedback(raw: str) -> dict[str, Any]:
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {}


# ---------------------------------------------------------------------------
# Model-judged evaluation (the active implementation)
# ---------------------------------------------------------------------------
def _checklist(question: dict[str, Any]) -> list[str]:
    points = list(question.get("must_mention") or question.get("keywords") or [])
    wrong = list(question.get("common_wrong") or question.get("avoid") or [])
    items = [f"Can you explain: {point}?" for point in points[:8]]
    items += [f"Check that you did NOT claim: {claim}" for claim in wrong[:4]]
    return items or ["State a definition, the mechanism, a trade-off and one example."]


def _self_check(question: dict[str, Any]) -> Evaluation:
    return Evaluation(
        score=None,
        dimensions={},
        improved_answer=question.get("interview_answer", ""),
        followup=(question.get("followups") or [""])[0],
        evaluator="self-check",
        notes=["No judge model is available, so no score is shown. Use this checklist."],
        checklist=_checklist(question),
    )


def _style_dimensions(answer: str) -> tuple[float, float]:
    """Clarity and structure only. They never decide correctness."""
    text = _norm(answer)
    words = _words(answer)
    sentences = _sentences(answer)
    word_count = len(words)
    average_length = word_count / max(1, len(sentences))
    clarity = 72.0
    if average_length < 7:
        clarity -= 12
    elif average_length > 30:
        clarity -= 15
    clarity -= min(15, sum(text.count(filler) for filler in FILLERS) * 4)
    if re.search(r"\bi\b", answer):
        clarity -= 5
    if word_count > 450:
        clarity -= 8
    if "\n" in answer:
        clarity += 5
    clarity = _clamp(clarity)

    ordered = sum(1 for marker in ORDER_MARKERS if marker in text)
    star = sum(1 for marker in STAR_MARKERS if marker in text)
    limitation = any(marker in text for marker in LIMITATION_MARKERS)
    structure = 38.0 + min(24, ordered * 8) + min(16, star * 4)
    structure += 8 if limitation else 0
    structure += 7 if "\n" in answer else 0
    structure += 10 if 55 <= word_count <= 300 else 0
    return clarity, _clamp(structure)


def evaluate_answer(
    question: QuestionBankItem | dict[str, Any],
    answer: str,
    *,
    llm: Any | None = None,
    judge: Any | None = None,
) -> Evaluation:
    """Judge correctness with a model against the question's reference points.

    Keyword counts never decide correctness. Without a judge the result is a
    self-check checklist with ``score=None`` - never a made-up number.
    """
    q = _question_dict(question)
    answer = (answer or "").strip()
    words = _words(answer)

    if not words:
        return Evaluation(
            score=None,
            dimensions={},
            missing_points=list(q.get("must_mention") or []),
            improved_answer=q.get("interview_answer", ""),
            followup=(q.get("followups") or [""])[0],
            evaluator="self-check",
            notes=["No answer submitted."],
            checklist=_checklist(q),
        )

    if judge is None and llm is not None and hasattr(llm, "generate_json"):
        from app.coach.judge import OllamaJudge

        judge = OllamaJudge(client=llm)
    if judge is None:
        return _self_check(q)

    data = judge.judge(q, answer)
    if not data:
        result = _self_check(q)
        result.notes.append("The judge model did not return a usable result, so no score is shown.")
        return result

    covered = data.get("covered") or []
    errors = data.get("factual_errors") or []
    missing = data.get("missing") or []
    total = len(covered) + len(missing)
    base = (100 * len(covered) / total) if total else (0.0 if errors else 50.0)
    score = _clamp(base - 30 * len(errors))
    if len(words) < 15:
        score = min(score, 25.0)

    clarity, structure = _style_dimensions(answer)
    dimensions = {
        "technical": round(score, 1),
        "conceptual": round(score, 1),
        "practical": round(score, 1),
        "clarity": round(clarity, 1),
        "structure": round(structure, 1),
    }
    notes = [f"Still missing: {', '.join(missing[:3])}."] if missing else []
    return Evaluation(
        score=round(score, 1),
        dimensions=dimensions,
        correct_points=[f"Covered: {item}" for item in covered[:8]],
        missing_points=missing[:8],
        incorrect_points=errors[:8],
        corrections=[f"Correct this: {item}" for item in errors[:6]],
        improved_answer=q.get("interview_answer", ""),
        followup=data.get("why_followup") or (q.get("followups") or [""])[0],
        evaluator=f"judge:{judge.name}",
        notes=notes,
    )
