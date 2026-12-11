"""Content registry for the coach.

Keeping content in Python modules makes it reviewable in Git, typed by
construction, and impossible to silently mutate at runtime.

Authored modules contribute topics and hand-written questions. Extended
packs contribute topics only; nine grounded question variants per topic are
generated from the authored fields by ``generated.py``.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from app.coach.content import (
    advanced_dsa,
    aptitude,
    backend,
    coding,
    data_science,
    dsa,
    extended,
    generative_ai,
    logical_reasoning,
    machine_learning,
    math_stats,
    projects,
    python,
    scenarios,
    sql,
    verbal,
)
from app.coach.content.generated import build_generated_questions

AUTHORED_MODULES = {
    "python": python,
    "sql": sql,
    "data_science": data_science,
    "machine_learning": machine_learning,
    "generative_ai": generative_ai,
    "backend": backend,
    "projects": projects,
    "aptitude": aptitude,
    "verbal": verbal,
    "logical_reasoning": logical_reasoning,
}

TRACK_MODULES: dict[str, Any] = {
    **AUTHORED_MODULES,
    "dsa": dsa,
    "advanced_dsa": advanced_dsa,
    "math_stats": math_stats,
}
for _track, _module in extended.TRACK_MODULES.items():
    if _track in TRACK_MODULES:
        # Extend an authored track instead of replacing its module.
        _existing = TRACK_MODULES[_track]
        TRACK_MODULES[_track] = SimpleNamespace(
            TOPICS=[*_existing.TOPICS, *_module.TOPICS]
        )
    else:
        TRACK_MODULES[_track] = _module

TOPICS: list[dict[str, Any]] = []
for _module in TRACK_MODULES.values():
    TOPICS.extend(_module.TOPICS)

AUTHORED_QUESTIONS: list[dict[str, Any]] = []
for _module in AUTHORED_MODULES.values():
    AUTHORED_QUESTIONS.extend(_module.QUESTIONS)

GENERATED_QUESTIONS: list[dict[str, Any]] = build_generated_questions(TOPICS)
SCENARIO_QUESTIONS: list[dict[str, Any]] = [
    *scenarios.build_scenarios(TOPICS),
    *scenarios.build_anchors(TOPICS),
]
QUESTIONS: list[dict[str, Any]] = [
    *AUTHORED_QUESTIONS,
    *GENERATED_QUESTIONS,
    *SCENARIO_QUESTIONS,
]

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
        if not question.get("followups"):
            problems.append(f"question {question['slug']} has no follow-ups")
        if len(question.get("simple_answer", "")) >= len(question.get("interview_answer", "")):
            problems.append(f"question {question['slug']} has identical answer levels")
        if question.get("kind") == "scenario_lab":
            if len(question.get("must_mention") or []) < 4:
                problems.append(f"scenario {question['slug']} has fewer than 4 rubric points")
            if len(question.get("followups") or []) < 2:
                problems.append(f"scenario {question['slug']} has fewer than 2 follow-ups")
        if question.get("kind") == "aptitude":
            options = question.get("options") or []
            if len(options) < 2:
                problems.append(f"aptitude {question['slug']} has no options")
            index = question.get("correct_index")
            if not isinstance(index, int) or not 0 <= index < len(options):
                problems.append(f"aptitude {question['slug']} has an invalid correct_index")

    for topic in TOPICS:
        if not topic.get("summary") or not topic.get("explanation"):
            problems.append(f"topic {topic['slug']} has no summary/explanation")
        if topic.get("level") not in {"beginner", "intermediate", "advanced"}:
            problems.append(f"topic {topic['slug']} has an invalid level")
        if topic.get("track") not in TRACK_MODULES:
            problems.append(f"topic {topic['slug']} has an invalid track")

    # The prerequisite graph must be closed and acyclic.
    by_slug = {topic["slug"]: topic for topic in TOPICS}
    for topic in TOPICS:
        for prereq in topic.get("prerequisites") or []:
            if prereq not in by_slug:
                problems.append(f"topic {topic['slug']} requires unknown {prereq}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(slug: str) -> bool:
        if slug in visiting:
            return False
        if slug in visited:
            return True
        visiting.add(slug)
        for prereq in by_slug[slug].get("prerequisites") or []:
            if prereq in by_slug and not visit(prereq):
                return False
        visiting.remove(slug)
        visited.add(slug)
        return True

    for slug in by_slug:
        if not visit(slug):
            problems.append(f"prerequisite cycle involving {slug}")
            break

    for exercise in EXERCISES:
        if not exercise.get("starter_code") or not exercise.get("solution_code"):
            problems.append(f"exercise {exercise['slug']} is missing starter or solution code")
        if exercise["harness"] in {"python", "sql", "java"} and not exercise.get("cases"):
            problems.append(f"exercise {exercise['slug']} has no test cases")
        if exercise["harness"] == "sql" and not exercise.get("setup_sql"):
            problems.append(f"exercise {exercise['slug']} has no setup SQL")
        if exercise["harness"] == "java":
            for case in exercise.get("cases") or []:
                if "stdin" not in case or "expected_stdout" not in case:
                    problems.append(
                        f"java exercise {exercise['slug']} cases need stdin and expected_stdout"
                    )

    return problems


__all__ = [
    "TOPICS",
    "QUESTIONS",
    "EXERCISES",
    "TRACK_MODULES",
    "AUTHORED_MODULES",
    "GENERATED_QUESTIONS",
    "SCENARIO_QUESTIONS",
    "validate",
]
