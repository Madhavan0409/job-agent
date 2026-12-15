"""Deterministic intent routing for the mentor input box.

Free text is mapped to one of a fixed set of intents and a subject. An LLM is
never needed here, and can never invent a new action.
"""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach.models import CurriculumTopic

INTENTS: list[tuple[str, str]] = [
    ("give me the skeleton for", "skeleton"),
    ("explain every line", "explain"),
    ("help me debug", "debug"),
    ("review my", "review"),
    ("test my understanding of", "quiz"),
    ("give me an independent challenge", "challenge"),
    ("teach me", "teach"),
    ("resume", "resume"),
]


def parse(text: str) -> tuple[str, str]:
    value = re.sub(r"\s+", " ", (text or "").strip())
    lowered = value.lower()
    for prefix, intent in INTENTS:
        if lowered.startswith(prefix):
            return intent, value[len(prefix):].strip(" .:-")
    return "teach", value


def find_topics(session: Session, subject: str, limit: int = 8) -> list[dict[str, Any]]:
    subject = (subject or "").strip()
    if not subject:
        return []
    tokens = [t for t in re.findall(r"[a-z0-9+#]+", subject.lower()) if len(t) > 2]
    rows = session.scalars(select(CurriculumTopic)).all()
    scored: list[tuple[int, CurriculumTopic]] = []
    for topic in rows:
        haystack = f"{topic.title} {topic.summary} {topic.track}".lower()
        score = sum(1 for token in tokens if token in haystack)
        if subject.lower() in topic.title.lower():
            score += 5
        if score:
            scored.append((score, topic))
    scored.sort(key=lambda pair: (-pair[0], pair[1].order_index))
    return [
        {
            "slug": topic.slug,
            "title": topic.title,
            "track": topic.track,
            "level": topic.level,
            "score": score,
        }
        for score, topic in scored[:limit]
    ]
