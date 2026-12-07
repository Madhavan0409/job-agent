"""Daily learning schedule: defaults, validation and formatting."""

from __future__ import annotations

from typing import Any

DEFAULT_BLOCKS: list[dict[str, Any]] = [
    {
        "key": "learn",
        "label": "Learn concepts",
        "minutes": 60,
        "mode": "learn",
        "detail": "One topic from the weakest track: explanation, example, then explain it back.",
    },
    {
        "key": "coding",
        "label": "Coding and SQL practice",
        "minutes": 45,
        "mode": "practice",
        "detail": "One Python or SQL exercise with tests and an interview narrative.",
    },
    {
        "key": "practical",
        "label": "Data Science / AI practical",
        "minutes": 45,
        "mode": "practice",
        "detail": "Pandas, scikit-learn or a RAG component, applied to a real task.",
    },
    {
        "key": "interview",
        "label": "Interview questions",
        "minutes": 30,
        "mode": "interview",
        "detail": "Answer one question aloud, then compare with the three-level model answer.",
    },
    {
        "key": "revision",
        "label": "Revision and communication",
        "minutes": 30,
        "mode": "revision",
        "detail": "Clear due revision items, then practise one behavioural answer.",
    },
]

MIN_TOTAL_MINUTES = 120
MAX_TOTAL_MINUTES = 300


def default_schedule() -> dict[str, Any]:
    return {
        "blocks": [dict(block) for block in DEFAULT_BLOCKS],
        "total_minutes": sum(block["minutes"] for block in DEFAULT_BLOCKS),
        "notes": "Adjust minutes per block. Total should stay between 2 and 5 hours.",
    }


def normalise_schedule(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Validate a user-edited schedule, falling back to defaults per block."""
    default = default_schedule()
    if not isinstance(raw, dict) or not isinstance(raw.get("blocks"), list):
        return default

    by_key = {block["key"]: block for block in default["blocks"]}
    blocks: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw["blocks"]:
        if not isinstance(item, dict):
            continue
        key = str(item.get("key", "")).strip()
        if key not in by_key or key in seen:
            continue
        seen.add(key)
        try:
            minutes = int(item.get("minutes", by_key[key]["minutes"]))
        except (TypeError, ValueError):
            minutes = by_key[key]["minutes"]
        minutes = max(5, min(180, minutes))
        block = dict(by_key[key])
        block["minutes"] = minutes
        blocks.append(block)

    for key, block in by_key.items():
        if key not in seen:
            blocks.append(dict(block))

    total = sum(block["minutes"] for block in blocks)
    if not (MIN_TOTAL_MINUTES <= total <= MAX_TOTAL_MINUTES):
        return default
    return {
        "blocks": blocks,
        "total_minutes": total,
        "notes": str(raw.get("notes", default["notes"]))[:400],
    }
