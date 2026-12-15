"""Interactive mentor: one concept at a time, with evidence before progress.

A lesson is a 16-part blueprint (stored in ``topic.meta['mentor']`` when
hand-authored, otherwise derived from the topic's own authored fields). A
session is a ``learning_sessions`` row with ``mode='mentor'`` and state in
``meta``.

Progress rules:

* Reading never advances a task.
* A code task passes only when the submitted code runs (and matches the
  expected output when the exercise defines it).
* An explanation task passes only with a rubric score at or above the
  threshold.
* The lesson is marked done only after the challenge and the assessment.
"""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach.coding import run_submission
from app.coach.content.mentor_code import IMPLEMENTATIONS
from app.coach.evaluation import evaluate_answer
from app.coach.models import (
    CodingExercise,
    CurriculumTopic,
    LearningProfile,
    LearningSession,
    QuestionBankItem,
    utcnow,
)

MENTOR_MODE = "mentor"
PASS_SCORE = 70.0
MAX_HISTORY = 40


# ---------------------------------------------------------------------------
# Blueprint
# ---------------------------------------------------------------------------
def _first_python(topic: CurriculumTopic) -> str:
    for item in (topic.meta or {}).get("implementations") or []:
        if item.get("language") == "Python" and item.get("code"):
            return str(item["code"])
    return ""


def pick_exercise(session: Session, topic: CurriculumTopic) -> CodingExercise | None:
    """Best matching runnable exercise for a topic (same track, token overlap)."""
    rows = session.scalars(
        select(CodingExercise).where(CodingExercise.track == topic.track)
    ).all()
    if not rows:
        return None
    wanted = set(re.findall(r"[a-z0-9]+", topic.title.lower()))
    best, best_score = None, 0
    for row in rows:
        haystack = f"{row.title} {row.prompt} {' '.join(row.tags or [])}".lower()
        score = sum(1 for word in wanted if len(word) > 3 and word in haystack)
        if score > best_score:
            best, best_score = row, score
    return best


def explain_lines(code: str) -> list[dict[str, Any]]:
    """A deterministic, honest line-by-line description of what the code does.

    It describes structure (functions, loops, branches, returns, state), not
    deep domain semantics. When in doubt it says what the line evaluates
    instead of inventing an intent.
    """
    rows: list[dict[str, Any]] = []
    for number, line in enumerate((code or "").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            text = "Comment: records the intent of the code around it."
        elif re.match(r"def\s+\w+\s*\(", stripped):
            match = re.match(r"def\s+(\w+)\s*\((.*?)\)", stripped)
            text = (
                f"Defines `{match.group(1)}` with parameters `{match.group(2) or 'none'}`. "
                "This is the unit you call and test."
            )
        elif re.match(r"class\s+\w+", stripped):
            name = re.match(r"class\s+(\w+)", stripped).group(1)
            text = f"Defines the class `{name}`, grouping related state and behaviour."
        elif stripped.startswith(("import ", "from ")):
            text = "Imports a module. Keep imports at the top and import only what is used."
        elif stripped.startswith("for "):
            text = "Runs the block once per item. This is the repeated work."
        elif stripped.startswith("while "):
            text = "Repeats while the condition holds. Check that something changes to end it."
        elif stripped.startswith("if "):
            text = "Decision point: the block runs only when the condition is true."
        elif stripped.startswith("elif "):
            text = "Alternative branch, checked only when earlier conditions failed."
        elif stripped.startswith("else"):
            text = "Fallback branch when nothing above matched."
        elif stripped.startswith("return "):
            text = "Returns the value. This is what the caller or the tests compare."
        elif stripped.startswith("try"):
            text = "Starts a guarded block for expected failures."
        elif stripped.startswith("except"):
            text = "Handles a specific failure. It should be narrow and never silent."
        elif stripped.startswith(("raise ", "assert ")):
            text = "Stops early when something is wrong, instead of continuing with bad state."
        elif "=" in stripped and not stripped.startswith(("==", "!=", "<=", ">=")):
            target = stripped.split("=", 1)[0].strip()
            text = f"Assigns a value to `{target}`. Later lines read this state."
        elif stripped.endswith(":"):
            text = "Opens a block; the indented lines below belong to it."
        else:
            text = f"Evaluates `{stripped[:70]}`."
        rows.append({"line": number, "code": line.rstrip(), "explanation": text})
    return rows


def blueprint_for(topic: CurriculumTopic, exercise: CodingExercise | None = None) -> dict[str, Any]:
    """The 16-part lesson for one concept.

    ``depth`` says whether this is a hand-authored blueprint or a guided
    skeleton derived from the topic. It is never silently upgraded.
    """
    stored = (topic.meta or {}).get("mentor")
    if isinstance(stored, dict) and stored:
        return {**stored, "depth": stored.get("depth", "full")}

    points = list(topic.key_points or [])
    mistakes = list(topic.misconceptions or [])
    real = list(topic.real_world or [])
    expectations = list(topic.expectations or [])
    python_impl = _first_python(topic)
    skeleton = exercise.starter_code if exercise and exercise.starter_code else (
        f"# {topic.title}\n# Goal: {topic.summary}\n\n"
        "def solve(*args, **kwargs):\n"
        "    # TODO: write the smallest version, run it, then improve it\n"
        "    raise NotImplementedError\n"
    )
    implementation = ""
    implementation_language = ""
    registry = IMPLEMENTATIONS.get(topic.slug) or {}
    if registry.get("code"):
        implementation = str(registry["code"])
        implementation_language = str(registry.get("language") or "Python")
    elif exercise and exercise.solution_code:
        implementation, implementation_language = exercise.solution_code, "Python (exercise)"
    elif python_impl:
        implementation, implementation_language = python_impl, "Python"
    else:
        for item in (topic.meta or {}).get("implementations") or []:
            if item.get("code"):
                implementation = str(item["code"])
                implementation_language = str(item.get("language") or "")
                break
    expected = ""
    if exercise and exercise.cases:
        first = exercise.cases[0]
        expected = (
            f"stdin:\n{first.get('stdin', '')}\nexpected stdout:\n{first.get('expected_stdout', '')}"
            if "expected_stdout" in first
            else f"args: {first.get('args')}\nexpected: {first.get('expected')}"
        )
    interview = [
        {"q": item.get("q", ""), "company": item.get("company", ""), "evidence": item.get("evidence", "")}
        for item in (topic.meta or {}).get("interview") or []
        if item.get("q")
    ]

    return {
        "depth": "guided",
        "intro": f"This lesson teaches {topic.title}: {topic.summary}",
        "what": topic.summary,
        "why": topic.explanation,
        "where": real or ["A technical interview or a project that needs this concept."],
        "how": points,
        "architecture": [
            "Read the goal and the smallest example.",
            "Write the skeleton and make it run.",
            "Add one requirement at a time, testing after each.",
            "Handle the failure cases listed below.",
            "Explain the result and measure it.",
        ],
        "skeleton": skeleton,
        "implementation": implementation,
        "implementation_language": implementation_language,
        "has_code": bool(implementation),
        "line_explanations": explain_lines(implementation),
        "line_notes": [
            f"Important idea: {point}" for point in points
        ] + [f"Interviewer expectation: {item}" for item in expectations[:2]],
        "expected_output": expected or "Compare with the explanation; there is no stored expected output for this concept yet.",
        "run_command": (
            f"python -m pytest -q tests/test_coach_coding.py -k {exercise.slug}"
            if exercise
            else "python lesson.py"
        ),
        "exercise": (
            f"Complete the starter code for '{exercise.title}' so the first case passes."
            if exercise
            else f"Write a five-line example that demonstrates {topic.title} and print the result."
        ),
        "common_errors": mistakes,
        "modifications": [
            "Change the input to an edge case (empty, one element, duplicate) and explain the result.",
            "Add one piece of error handling and a test for it.",
        ],
        "challenge": (
            f"Implement {topic.title} from scratch without looking at the solution, "
            "then compare your version and explain the differences."
        ),
        "interview": interview,
    }


# ---------------------------------------------------------------------------
# Sessions
# ---------------------------------------------------------------------------
STAGES = ("task1", "task2", "challenge", "assessment", "done")


def topic_by_slug(session: Session, slug: str) -> CurriculumTopic | None:
    return session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == slug))


def latest_open(session: Session, profile_id: int) -> LearningSession | None:
    return session.scalars(
        select(LearningSession)
        .where(LearningSession.profile_id == profile_id, LearningSession.mode == MENTOR_MODE)
        .order_by(LearningSession.started_at.desc())
        .limit(1)
    ).first()


def start_or_resume(
    session: Session, profile: LearningProfile, topic: CurriculumTopic
) -> LearningSession:
    existing = session.scalars(
        select(LearningSession)
        .where(
            LearningSession.profile_id == profile.id,
            LearningSession.mode == MENTOR_MODE,
            LearningSession.topic_id == topic.id,
        )
        .order_by(LearningSession.started_at.desc())
        .limit(1)
    ).first()
    if existing is not None:
        return existing
    row = LearningSession(
        profile_id=profile.id,
        mode=MENTOR_MODE,
        topic_id=topic.id,
        meta={"stage": "task1", "passed": {}, "history": []},
    )
    session.add(row)
    session.flush()
    return row


def stage(lesson_session: LearningSession) -> str:
    return str((lesson_session.meta or {}).get("stage") or "task1")


def _record(lesson_session: LearningSession, entry: dict[str, Any]) -> None:
    meta = dict(lesson_session.meta or {})
    history = list(meta.get("history") or [])
    history.append(entry)
    meta["history"] = history[-MAX_HISTORY:]
    lesson_session.meta = meta


def _advance(lesson_session: LearningSession) -> None:
    meta = dict(lesson_session.meta or {})
    current = meta.get("stage") or "task1"
    index = STAGES.index(current) if current in STAGES else 0
    meta["stage"] = STAGES[min(index + 1, len(STAGES) - 1)]
    if meta["stage"] == "done":
        meta["completed_at"] = utcnow().isoformat()
        lesson_session.ended_at = utcnow()
    lesson_session.meta = meta


# ---------------------------------------------------------------------------
# Reviews (the only path to progress)
# ---------------------------------------------------------------------------
def review_code(
    lesson_session: LearningSession,
    exercise: CodingExercise | None,
    code: str,
) -> dict[str, Any]:
    if not (code or "").strip():
        return {"passed": False, "message": "Write some code first.", "details": {}}
    if exercise is not None:
        result = run_submission(exercise, code)
        passed = bool(result.passed)
        details = result.as_dict()
        message = (
            f"All {result.tests_total} cases pass." if passed
            else f"{result.tests_passed}/{result.tests_total} cases pass. {result.error or ''}".strip()
        )
    else:
        probe = CodingExercise(
            slug=f"mentor-{lesson_session.id}",
            title="Mentor probe",
            track="python",
            harness="python",
            entrypoint="solve",
            cases=[{"args": [], "expected": None}],
        )
        result = run_submission(probe, code)
        passed = not result.error
        details = result.as_dict()
        message = "The code ran." if passed else str(result.error or "The code failed.")
    _record(
        lesson_session,
        {"stage": stage(lesson_session), "kind": "code", "passed": passed, "message": message},
    )
    if passed:
        meta = dict(lesson_session.meta or {})
        passed_map = dict(meta.get("passed") or {})
        passed_map[stage(lesson_session)] = True
        meta["passed"] = passed_map
        lesson_session.meta = meta
        _advance(lesson_session)
    return {"passed": passed, "message": message, "details": details}


def review_explanation(
    lesson_session: LearningSession,
    topic: CurriculumTopic,
    answer: str,
    llm: Any | None = None,
) -> dict[str, Any]:
    if not (answer or "").strip():
        return {"passed": False, "message": "Explain it in your own words first.", "score": 0.0}
    question = {
        "prompt": f"Explain {topic.title} and where it is used.",
        "must_mention": list(topic.key_points or []),
        "keywords": list(topic.key_points or []),
        "avoid": [],
        "common_wrong": list(topic.misconceptions or []),
        "interview_answer": topic.explanation,
        "simple_answer": topic.summary,
        "advanced_answer": topic.explanation,
    }
    evaluation = evaluate_answer(question, answer, llm=llm)
    passed = evaluation.score >= PASS_SCORE
    message = (
        f"Score {evaluation.score:.0f}: strong enough to move on."
        if passed
        else f"Score {evaluation.score:.0f}. Missing: {', '.join(evaluation.missing_points[:3]) or 'more detail and an example'}."
    )
    _record(
        lesson_session,
        {"stage": stage(lesson_session), "kind": "explanation", "passed": passed, "message": message},
    )
    if passed:
        meta = dict(lesson_session.meta or {})
        passed_map = dict(meta.get("passed") or {})
        passed_map[stage(lesson_session)] = True
        meta["passed"] = passed_map
        lesson_session.meta = meta
        _advance(lesson_session)
    return {"passed": passed, "message": message, "score": evaluation.score}


def progress_summary(lesson_session: LearningSession) -> dict[str, Any]:
    meta = lesson_session.meta or {}
    current = stage(lesson_session)
    index = STAGES.index(current) if current in STAGES else 0
    return {
        "stage": current,
        "percent": round(100 * index / (len(STAGES) - 1), 1) if current != "done" else 100.0,
        "passed": meta.get("passed") or {},
        "history": list(meta.get("history") or [])[-8:],
    }
