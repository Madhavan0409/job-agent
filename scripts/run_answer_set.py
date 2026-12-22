"""Run the labelled answer set against the configured judge.

    python scripts/run_answer_set.py

Pass condition: every ``correct`` answer scores above every ``wrong``,
``keyword_dump`` and ``too_short`` answer. The script prints the real scores
per answer and a per-category summary - no invented numbers.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.coach.content.answer_eval_set import ANSWER_SET
from app.coach.evaluation import evaluate_answer
from app.coach.judge import get_judge, judge_config


def main() -> int:
    cfg = judge_config()
    judge = get_judge(cfg)
    if judge is None:
        print(
            "No judge available. Set COACH_JUDGE_PROVIDER (ollama/openai_compatible), "
            "COACH_JUDGE_MODEL and, for a hosted endpoint, COACH_JUDGE_BASE_URL and "
            "COACH_JUDGE_API_KEY. Or start Ollama."
        )
        return 1

    model = getattr(judge, "model", "?")
    print(f"judge={judge.name} model={model} answers={len(ANSWER_SET)}")
    rows: list[tuple[str, str, float | None]] = []
    for number, item in enumerate(ANSWER_SET, 1):
        result = evaluate_answer(item["question"], item["answer"], judge=judge)
        rows.append((item["category"], item["id"], result.score))
        print(f"{number:2}/{len(ANSWER_SET)} {item['category']:12} {item['id']:12} score={result.score}")

    by_category: dict[str, list[float]] = {}
    for category, _id, score in rows:
        if score is not None:
            by_category.setdefault(category, []).append(score)

    print("--- summary ---")
    for category, scores in sorted(by_category.items()):
        print(
            f"{category:12} n={len(scores):2} min={min(scores):5.1f} "
            f"max={max(scores):5.1f} mean={sum(scores) / len(scores):5.1f}"
        )

    negatives = (
        by_category.get("wrong", [])
        + by_category.get("keyword_dump", [])
        + by_category.get("too_short", [])
    )
    if by_category.get("correct") and negatives:
        ok = min(by_category["correct"]) > max(negatives)
        print("PASS" if ok else "FAIL", "- every correct answer is above every wrong/dump/short answer")
        return 0 if ok else 2
    print("INCOMPLETE - no scored answers")
    return 2


if __name__ == "__main__":
    sys.exit(main())
