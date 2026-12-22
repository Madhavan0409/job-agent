"""Answer judging with a configurable model provider.

The judge decides correctness against the question's reference points. It is
not a keyword counter: the model reads the answer and returns which points
were covered, which claims are factually wrong and what is missing.

Providers (``COACH_JUDGE_PROVIDER``):

* ``ollama`` - the local Ollama server (default model from ``OLLAMA_MODEL``)
* ``openai_compatible`` - any OpenAI-compatible endpoint
  (``COACH_JUDGE_BASE_URL``, ``COACH_JUDGE_API_KEY``, ``COACH_JUDGE_MODEL``)
* ``auto`` - Ollama if reachable, else the compatible endpoint if configured
* ``none`` - never judge; the UI shows a self-check checklist with no score
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from typing import Any

import httpx

from app.config import get_settings
from app.domain.llm import OllamaClient, extract_json

log = logging.getLogger(__name__)

SYSTEM_RULES = (
    "You are a strict but fair technical interviewer. Judge only the candidate's "
    "factual correctness against the reference points. Rules: never reward keyword "
    "stuffing; a fluent wrong answer is worse than a plain correct one; flag any "
    "claim that contradicts the reference (for example, that RAG retrains or "
    "fine-tunes the model weights on documents); do not invent requirements."
)


@dataclass(frozen=True)
class JudgeConfig:
    provider: str = "auto"
    model: str = ""
    base_url: str = ""
    api_key: str = ""
    timeout: float = 120.0


def judge_config() -> JudgeConfig:
    return JudgeConfig(
        provider=os.environ.get("COACH_JUDGE_PROVIDER", "auto").strip().lower() or "auto",
        model=os.environ.get("COACH_JUDGE_MODEL", "").strip(),
        base_url=os.environ.get("COACH_JUDGE_BASE_URL", "").strip().rstrip("/"),
        api_key=os.environ.get("COACH_JUDGE_API_KEY", "").strip(),
        timeout=float(os.environ.get("COACH_JUDGE_TIMEOUT", "120") or 120),
    )


def judge_prompt(question: dict[str, Any], answer: str) -> str:
    reference = question.get("must_mention") or question.get("keywords") or []
    return (
        f"{SYSTEM_RULES}\n\n"
        f"QUESTION: {question.get('prompt', '')}\n"
        f"REFERENCE POINTS (one verdict for each): {json.dumps(list(reference))}\n"
        f"KNOWN WRONG CLAIMS: {json.dumps(list(question.get('common_wrong') or question.get('avoid') or []))}\n"
        f"MODEL ANSWER (for reference, not to copy): {question.get('interview_answer', '')[:1500]}\n\n"
        f"CANDIDATE ANSWER:\n{answer[:6000]}\n\n"
        "Return JSON only, with exactly one entry per reference point:\n"
        '{"points": [{"point": "the reference point", "verdict": "correct|wrong|missing", '
        '"note": "short reason"}], "why_followup": "one why/how follow-up question"}\n'
        "verdict=correct if the answer states the point correctly; wrong if it contradicts it; "
        "missing if it never addresses it. Add extra entries with verdict=wrong for wrong claims "
        "that are not reference points (for example, that RAG changes model weights).\n"
        'Example: {"points": [{"point": "retrieval", "verdict": "correct", "note": "names retrieval"}, '
        '{"point": "weights are updated", "verdict": "wrong", "note": "RAG does not change weights"}], '
        '"why_followup": "What changes at query time?"}'
    )


def normalise_judgement(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        return {}

    def items(key: str) -> list[str]:
        values = data.get(key)
        if isinstance(values, str):
            values = [values]
        if not isinstance(values, list):
            return []
        return [str(value).strip()[:300] for value in values if str(value).strip()][:8]

    covered = items("covered")
    errors = items("factual_errors")
    missing = items("missing")
    points = data.get("points")
    if isinstance(points, list) and points:
        covered, errors, missing = [], [], []
        for entry in points[:20]:
            if not isinstance(entry, dict):
                continue
            point = str(entry.get("point") or "").strip()[:200]
            verdict = str(entry.get("verdict") or "").strip().lower()
            note = str(entry.get("note") or "").strip()[:200]
            if not point:
                continue
            if verdict == "correct":
                covered.append(point)
            elif verdict == "wrong":
                errors.append(f"{point} ({note})" if note else point)
            else:
                missing.append(point)
    followup = data.get("why_followup") or data.get("followup") or ""
    return {
        "covered": covered[:8],
        "factual_errors": errors[:8],
        "missing": missing[:8],
        "why_followup": str(followup).strip()[:300],
    }


class OllamaJudge:
    name = "ollama"

    def __init__(self, model: str = "", client: OllamaClient | None = None) -> None:
        self.client = client or OllamaClient(get_settings())
        settings = getattr(self.client, "settings", None)
        self.model = model or getattr(settings, "ollama_model", "") or "ollama"

    @property
    def available(self) -> bool:
        return bool(self.client.available)

    def judge(self, question: dict[str, Any], answer: str) -> dict[str, Any] | None:
        data = self.client.generate_json(prompt=judge_prompt(question, answer), num_predict=700)
        return normalise_judgement(data) or None


class OpenAICompatibleJudge:
    name = "openai_compatible"

    def __init__(self, config: JudgeConfig) -> None:
        self.config = config
        self.model = config.model or "gpt-4o-mini"

    @property
    def available(self) -> bool:
        return bool(self.config.base_url and self.config.api_key)

    def judge(self, question: dict[str, Any], answer: str) -> dict[str, Any] | None:
        if not self.available:
            return None
        try:
            response = httpx.post(
                f"{self.config.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.config.api_key}"},
                json={
                    "model": self.model,
                    "temperature": 0,
                    "messages": [
                        {"role": "system", "content": SYSTEM_RULES},
                        {"role": "user", "content": judge_prompt(question, answer)},
                    ],
                },
                timeout=self.config.timeout,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
            log.warning("Judge request failed: %s", type(exc).__name__)
            return None
        return normalise_judgement(extract_json(content)) or None


def get_judge(config: JudgeConfig | None = None) -> OllamaJudge | OpenAICompatibleJudge | None:
    cfg = config or judge_config()
    if cfg.provider == "none":
        return None
    if cfg.provider in {"auto", "ollama"}:
        judge = OllamaJudge(cfg.model)
        if judge.available:
            return judge
        if cfg.provider == "ollama":
            return None
    if cfg.provider in {"auto", "openai_compatible"} and cfg.base_url and cfg.api_key:
        judge = OpenAICompatibleJudge(cfg)
        if judge.available:
            return judge
    return None
