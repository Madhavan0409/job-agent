"""Lesson workspace files, generated outside Git in the runtime data dir.

The format follows the concept: notebooks for data/ML lessons, a module for
Python, a small project folder for RAG/agent/backend lessons and a .sql file
for SQL. Files are regenerated deterministically from the blueprint.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.config import get_settings
from app.coach.models import CodingExercise, CurriculumTopic

NOTEBOOK_TRACKS = {
    "data_science", "machine_learning", "deep_learning", "math_stats",
    "nlp", "computer_vision", "reinforcement_learning", "multimodal",
}
PROJECT_TRACKS = {"generative_ai", "ai_agents", "backend", "mlops", "cloud_devops", "projects"}


def lesson_dir(slug: str) -> Path:
    path = get_settings().data_dir / "mentor" / slug
    path.mkdir(parents=True, exist_ok=True)
    return path


def _notebook(cells: list[tuple[str, str]]) -> str:
    notebook_cells = []
    for kind, text in cells:
        if kind == "markdown":
            notebook_cells.append(
                {
                    "cell_type": "markdown",
                    "metadata": {},
                    "source": text.splitlines(keepends=True) or [""],
                }
            )
        else:
            notebook_cells.append(
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": text.splitlines(keepends=True) or [""],
                }
            )
    return json.dumps(
        {
            "cells": notebook_cells,
            "metadata": {
                "kernelspec": {
                    "display_name": "Python 3",
                    "language": "python",
                    "name": "python3",
                }
            },
            "nbformat": 4,
            "nbformat_minor": 5,
        },
        indent=1,
    )


def _lesson_cells(topic: CurriculumTopic, blueprint: dict[str, Any]) -> list[tuple[str, str]]:
    """A complete notebook: explanation, skeleton, full code, notes, practice."""
    cells: list[tuple[str, str]] = [
        (
            "markdown",
            f"# {topic.title}\n\n**Track:** {topic.track} · **Level:** {topic.level}\n\n{topic.summary}",
        ),
        (
            "markdown",
            f"## 1. What it is\n\n{blueprint.get('what', '')}\n\n"
            f"## 2. Why it exists\n\n{blueprint.get('why', '')}",
        ),
        (
            "markdown",
            "## 3. Where it is used\n\n"
            + "\n".join(f"- {item}" for item in blueprint.get("where") or []),
        ),
        (
            "markdown",
            "## 4. How it works\n\n"
            + "\n".join(f"{i}. {item}" for i, item in enumerate(blueprint.get("how") or [], 1)),
        ),
        ("markdown", "## 5. Core skeleton\n\nRun this cell first, before changing anything."),
        ("code", str(blueprint.get("skeleton") or "")),
        (
            "markdown",
            "## 6. Run it\n\n```\n"
            + str(blueprint.get("run_command", "python lesson.py"))
            + "\n```\n\n**Expected output**\n\n```\n"
            + str(blueprint.get("expected_output", ""))
            + "\n```",
        ),
    ]
    if blueprint.get("implementation"):
        cells += [
            (
                "markdown",
                "## 7. Complete implementation\n\nTry first. Read this after, with the line notes below.",
            ),
            ("code", str(blueprint["implementation"])),
        ]
    notes = blueprint.get("line_explanations") or []
    if notes:
        cells.append(
            (
                "markdown",
                "## 8. Line notes\n\n"
                + "\n".join(
                    f"- line {row['line']}: {row['explanation']}" for row in notes[:15]
                ),
            )
        )
    cells += [
        ("markdown", f"## 9. Exercise\n\n{blueprint.get('exercise', '')}"),
        (
            "markdown",
            "## 10. Common errors\n\n"
            + "\n".join(f"- {item}" for item in blueprint.get("common_errors") or []),
        ),
        (
            "markdown",
            "## 11. Modifications to try\n\n"
            + "\n".join(f"- {item}" for item in blueprint.get("modifications") or []),
        ),
        ("markdown", f"## 12. Independent challenge\n\n{blueprint.get('challenge', '')}"),
    ]
    if blueprint.get("interview"):
        cells.append(
            (
                "markdown",
                "## 13. Interview questions\n\n"
                + "\n".join(f"- {item['q']}" for item in blueprint["interview"]),
            )
        )
    return cells


def write_lesson(
    topic: CurriculumTopic,
    blueprint: dict[str, Any],
    exercise: CodingExercise | None,
) -> dict[str, str]:
    """Create the lesson files and return {relative name: content}."""
    header = (
        f"# {topic.title}\n"
        f"# Track: {topic.track} | Level: {topic.level}\n"
        f"# {topic.summary}\n"
        f"# Blueprint depth: {blueprint.get('depth', 'guided')}\n\n"
    )
    files: dict[str, str] = {
        "README.md": (
            f"# {topic.title}\n\n{topic.summary}\n\n"
            f"## Why\n\n{topic.explanation}\n\n"
            f"## Run\n\n```\n{blueprint.get('run_command', 'python lesson.py')}\n```\n"
        ),
        "lesson.py": header + str(blueprint.get("skeleton") or "")
        + "\n\n# ---- Exercise ----\n"
        + "".join(f"# {line}\n" for line in str(blueprint.get("exercise") or "").splitlines())
        + "\n# ---- Challenge ----\n"
        + "".join(f"# {line}\n" for line in str(blueprint.get("challenge") or "").splitlines()),
    }
    solution = str(blueprint.get("implementation") or "")
    if solution:
        files["solution.py"] = (
            f"# Reference solution for {topic.title}\n"
            f"# Try the challenge before reading this.\n\n{solution}\n"
        )
    if topic.track in NOTEBOOK_TRACKS:
        files["lesson.ipynb"] = _notebook(_lesson_cells(topic, blueprint))
    if topic.track in PROJECT_TRACKS:
        files["project/README.md"] = (
            f"# {topic.title} project\n\n{blueprint.get('intro', topic.summary)}\n\n"
            f"## Exercise\n\n{blueprint.get('exercise', '')}\n"
        )
        files["project/app.py"] = header + str(blueprint.get("skeleton") or "")
        files["project/requirements.txt"] = "# add only what you import\n"
    if topic.track == "sql":
        files["queries.sql"] = (
            f"-- {topic.title}\n-- {topic.summary}\n\n"
            "-- Write your query, then compare with the expected result.\n"
            "SELECT 1;\n"
        )
    target = lesson_dir(topic.slug)
    for name, content in files.items():
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return files


def read_file(slug: str, name: str) -> Path | None:
    """Allowlisted read for downloads (no traversal)."""
    allowed = {
        "README.md", "lesson.py", "solution.py", "lesson.ipynb", "queries.sql",
        "project/README.md", "project/app.py", "project/requirements.txt",
    }
    if name not in allowed:
        return None
    path = lesson_dir(slug) / name
    return path if path.exists() else None
