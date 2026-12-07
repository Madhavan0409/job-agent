"""Content registry for the coach.

Keeping content in Python modules makes it reviewable in Git, typed by
construction, and impossible to silently mutate at runtime.
"""

from __future__ import annotations

from typing import Any

from app.coach.content import (
    backend,
    coding,
    data_science,
    generative_ai,
    machine_learning,
    projects,
    python,
    sql,
)

TRACK_MODULES = {
    "python": python,
    "sql": sql,
    "data_science": data_science,
    "machine_learning": machine_learning,
    "generative_ai": generative_ai,
    "backend": backend,
    "projects": projects,
}

TOPICS: list[dict[str, Any]] = []
for _module in TRACK_MODULES.values():
    TOPICS.extend(_module.TOPICS)

QUESTIONS: list[dict[str, Any]] = []
for _module in TRACK_MODULES.values():
    QUESTIONS.extend(_module.QUESTIONS)

EXERCISES: list[dict[str, Any]] = coding.EXERCISES


def validate() -> list[str]:
    """Return human-readable integrity problems (empty list means valid)."""
    problems: list[str] = []

    topic_slugs = [t["slug"] for t in TOPICS]
    question_slugs = [q["slug"] for q in QUESTIONS]
    exercise_slugs = [e["slug"] for e in EXERCISES]

    for label, values in (
        ("topic", topic_slugs),
        ("question", question_slugs),
        ("exercise", exercise_slugs),
    ):
        duplicates = sorted({v for v in values if values.count(v) > 1})
        if duplicates:
            problems.append(f"duplicate {label} slugs: {duplicates}")

    known_topics = set(topic_slugs)
    for question in QUESTIONS:
        if question["topic"] not in known_topics:
            problems.append(f"question {question['slug']} points at unknown topic {question['topic']}")
        for level in ("simple_answer", "interview_answer", "advanced_answer"):
            if not question.get(level, "").strip():
                problems.append(f"question {question['slug']} is missing {level}")
        if not question.get("must_mention"):
            problems.append(f"question {question['slug']} has no must_mention keywords")

    for topic in TOPICS:
        if not topic.get("summary") or not topic.get("explanation"):
            problems.append(f"topic {topic['slug']} has no summary/explanation")
        if topic.get("level") not in {"beginner", "intermediate", "advanced"}:
            problems.append(f"topic {topic['slug']} has an invalid level")
        if topic.get("track") not in TRACK_MODULES:
            problems.append(f"topic {topic['slug']} has an invalid track")

    for exercise in EXERCISES:
        if not exercise.get("starter_code") or not exercise.get("solution_code"):
            problems.append(f"exercise {exercise['slug']} is missing starter or solution code")
        if exercise["harness"] in {"python", "sql"} and not exercise.get("cases"):
            problems.append(f"exercise {exercise['slug']} has no test cases")
        if exercise["harness"] == "sql" and not exercise.get("setup_sql"):
            problems.append(f"exercise {exercise['slug']} has no setup SQL")

    return problems


__all__ = ["TOPICS", "QUESTIONS", "EXERCISES", "TRACK_MODULES", "validate"]
