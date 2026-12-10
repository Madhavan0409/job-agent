"""The coding runner: correctness on reference solutions plus safety gates."""

from __future__ import annotations

import pytest

from app.coach.coding import run_submission, scan_code
from app.coach.content import EXERCISES
from app.coach.models import CodingExercise
from app.coach.seed import seed_all

PYTHON_EXERCISES = [e for e in EXERCISES if e["harness"] == "python"]
SQL_EXERCISES = [e for e in EXERCISES if e["harness"] == "sql"]
STATIC_EXERCISES = [e for e in EXERCISES if e["harness"] == "static"]
JAVA_EXERCISES = [e for e in EXERCISES if e["harness"] == "java"]


def _row(exercise: dict) -> CodingExercise:
    return CodingExercise(
        slug=exercise["slug"],
        title=exercise["title"],
        track=exercise["track"],
        difficulty=exercise["difficulty"],
        prompt=exercise["prompt"],
        starter_code=exercise["starter_code"],
        entrypoint=exercise["entrypoint"],
        harness=exercise["harness"],
        setup_sql=exercise["setup_sql"],
        cases=exercise["cases"],
        solution_code=exercise["solution_code"],
    )


@pytest.mark.parametrize("exercise", PYTHON_EXERCISES, ids=lambda e: e["slug"])
def test_reference_python_solutions_pass(exercise):
    result = run_submission(_row(exercise), exercise["solution_code"])
    assert result.passed, f"{exercise['slug']} failed: {result.error} {result.feedback}"
    assert result.tests_passed == result.tests_total > 0


@pytest.mark.parametrize("exercise", SQL_EXERCISES, ids=lambda e: e["slug"])
def test_reference_sql_solutions_pass(exercise):
    result = run_submission(_row(exercise), exercise["solution_code"])
    assert result.passed, f"{exercise['slug']} failed: {result.error} {result.feedback}"


@pytest.mark.parametrize("exercise", STATIC_EXERCISES, ids=lambda e: e["slug"])
def test_reference_static_solutions_pass(exercise):
    result = run_submission(_row(exercise), exercise["solution_code"])
    assert result.passed, f"{exercise['slug']} failed: {result.feedback}"


def test_starter_code_does_not_pass():
    exercise = next(e for e in PYTHON_EXERCISES if e["slug"] == "py-two-sum")
    result = run_submission(_row(exercise), exercise["starter_code"])
    assert not result.passed
    assert result.tests_total == len(exercise["cases"])


def test_wrong_answer_is_reported_with_the_case():
    exercise = next(e for e in PYTHON_EXERCISES if e["slug"] == "py-two-sum")
    result = run_submission(_row(exercise), "def solve(nums, target):\n    return [0, 1]\n")
    assert not result.passed
    cases = result.feedback["cases"]
    assert any(case["ok"] for case in cases)
    assert any(not case["ok"] for case in cases)


def test_dangerous_imports_are_blocked():
    problems = scan_code("import os\nos.system('echo hi')\n")
    assert problems
    result = run_submission(_row(PYTHON_EXERCISES[0]), "import socket\n\ndef solve():\n    pass\n")
    assert not result.passed
    assert result.feedback.get("blocked")


def test_file_access_is_blocked():
    result = run_submission(
        _row(PYTHON_EXERCISES[0]),
        "def solve():\n    return open('secret.txt').read()\n",
    )
    assert not result.passed
    assert result.feedback.get("blocked")


def test_sql_writes_and_multiple_statements_are_rejected():
    exercise = next(e for e in SQL_EXERCISES if e["slug"] == "sql-top-customers")
    delete = run_submission(_row(exercise), "DELETE FROM orders")
    assert not delete.passed
    assert "read-only" in delete.error.lower()

    multi = run_submission(_row(exercise), "SELECT 1; SELECT 2;")
    assert not multi.passed
    assert "one sql statement" in multi.error.lower()


def test_timeout_is_reported(monkeypatch):
    import app.coach.coding as coding

    monkeypatch.setattr(coding, "PYTHON_TIMEOUT", 2)
    exercise = next(e for e in PYTHON_EXERCISES if e["slug"] == "py-two-sum")
    result = run_submission(
        _row(exercise),
        "def solve(nums, target):\n    while True:\n        pass\n",
    )
    assert not result.passed
    assert "exceeded" in result.error.lower()


def test_oversized_submission_is_rejected():
    exercise = next(e for e in PYTHON_EXERCISES if e["slug"] == "py-two-sum")
    result = run_submission(_row(exercise), "#" * 20_001 + "\ndef solve():\n    pass\n")
    assert not result.passed
    assert "longer than" in result.error.lower()


def test_seeded_exercises_match_content(session):
    seed_all(session)
    assert session.query(CodingExercise).count() == len(EXERCISES)


@pytest.mark.parametrize("exercise", JAVA_EXERCISES, ids=lambda e: e["slug"])
def test_reference_java_solutions_pass(exercise):
    result = run_submission(_row(exercise), exercise["solution_code"])
    assert result.passed, f"{exercise['slug']} failed: {result.error} {result.feedback}"


def test_java_blocks_process_file_and_reflection_access():
    exercise = JAVA_EXERCISES[0]
    snippets = (
        'Runtime.getRuntime().exec("dir");',
        'new java.io.File(".");',
        'new ProcessBuilder("cmd");',
        'Class.forName("java.lang.Runtime");',
    )
    for snippet in snippets:
        code = f"public class Solution {{ public static void main(String[] a) {{ {snippet} }} }}"
        result = run_submission(_row(exercise), code)
        assert not result.passed, snippet
        assert "blocked" in (result.error or "").lower(), (snippet, result.error)
