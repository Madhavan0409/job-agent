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
from app.coach.content.deep_topics import DEEP_BLUEPRINTS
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


READING_GUIDE = [
    "Code is a recipe: lines run from top to bottom, one at a time.",
    "Indentation is part of the language. Lines indented under a line ending in `:` belong to it.",
    "`=` stores a value. `==` compares two values. They are not the same.",
    "A function is a machine: you give it inputs in brackets, and `return` gives back the output.",
    "A loop repeats. A condition chooses. Most code is made of these two.",
    "A list is a row of boxes numbered from 0. `items[0]` is the first box.",
    "You are not supposed to memorise it. Run it, change one thing, and read what happens.",
    "When confused, print the value. Guessing is slower than looking.",
]

GLOSSARY: dict[str, tuple[str, str]] = {
    "function": ("A reusable machine with a name. `def add(a, b):` defines one.", "def add(a, b): return a + b"),
    "parameter": ("An input listed in the function's brackets.", "in add(a, b), a and b are parameters"),
    "variable": ("A named box that stores a value.", "total = 0"),
    "list": ("An ordered row of values, indexed from 0.", "scores = [90, 75, 60]"),
    "dictionary": ("A mapping from keys to values.", "ages = {'Asha': 23}"),
    "loop": ("A block repeated for each item or while a condition holds.", "for x in items: ..."),
    "condition": ("A yes/no test that decides which block runs.", "if score >= 60: ..."),
    "string": ("Text in quotes.", "'bengaluru'"),
    "integer": ("A whole number.", "42"),
    "float": ("A number with a decimal point.", "0.5"),
    "boolean": ("True or False.", "is_ready = True"),
    "index": ("A position in a sequence, starting at 0.", "items[2] is the third item"),
    "return": ("The value a function gives back; it also stops the function.", "return total"),
    "class": ("A blueprint for objects that bundle data and behaviour.", "class Agent: ..."),
    "import": ("Loading code from a module or library.", "import math"),
    "comment": ("Text after # that Python ignores; it is for humans.", "# explain why"),
    "None": ("The value that means 'nothing here'.", "result = None"),
}


def glossary_for(code: str) -> list[dict[str, str]]:
    """Only the words this snippet actually uses, defined simply."""
    hits: list[str] = []
    checks = [
        ("function", r"\bdef\b"),
        ("parameter", r"\bdef\s+\w+\s*\([^)]*\w"),
        ("variable", r"(?<![=!<>])=(?!=)"),
        ("list", r"\["),
        ("dictionary", r"\{"),
        ("loop", r"\b(for|while)\b"),
        ("condition", r"\bif\b"),
        ("string", r"['\"]"),
        ("integer", r"\b\d+\b"),
        ("float", r"\b\d+\.\d+"),
        ("boolean", r"\b(True|False)\b"),
        ("index", r"\[\w"),
        ("return", r"\breturn\b"),
        ("class", r"\bclass\b"),
        ("import", r"\b(import|from)\b"),
        ("comment", r"#"),
        ("None", r"\bNone\b"),
    ]
    for term, pattern in checks:
        if re.search(pattern, code or ""):
            hits.append(term)
    return [
        {"term": term, "meaning": GLOSSARY[term][0], "example": GLOSSARY[term][1]}
        for term in hits
        if term in GLOSSARY
    ]


def explain_lines(code: str) -> list[dict[str, Any]]:
    """A plain-language, line-by-line description for a beginner.

    It describes structure (functions, loops, branches, returns, state) and
    why each construct exists. It never invents domain intent.
    """
    rows: list[dict[str, Any]] = []
    for number, line in enumerate((code or "").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        why = ""
        if stripped.startswith("#"):
            text = "A comment: a note for humans. Python ignores this line."
        elif re.match(r"def\s+\w+\s*\(", stripped):
            match = re.match(r"def\s+(\w+)\s*\((.*?)\)", stripped)
            text = (
                f"Creates a reusable machine named `{match.group(1)}`. "
                f"Its inputs are `{match.group(2) or 'none'}`. Defining it runs nothing yet."
            )
            why = "Without a function you would repeat the same lines everywhere."
        elif re.match(r"class\s+\w+", stripped):
            name = re.match(r"class\s+(\w+)", stripped).group(1)
            text = f"Defines a blueprint called `{name}`. Objects made from it carry data and behaviour together."
            why = "Classes exist to keep related state and actions in one place."
        elif stripped.startswith(("import ", "from ")):
            text = "Brings in code written elsewhere so you do not rewrite it."
            why = "Every import is a dependency. Import only what you use."
        elif stripped.startswith("for "):
            text = "Repeat the indented lines once for each item in the collection."
            why = "This is how one short block handles many items."
        elif stripped.startswith("while "):
            text = "Repeat while the condition stays true. Something inside must change, or it never ends."
            why = "A while loop is a for loop without a fixed list."
        elif stripped.startswith("if "):
            text = "Ask a yes/no question. Run the indented lines only when the answer is true."
            why = "This is how the program chooses between paths."
        elif stripped.startswith("elif "):
            text = "Another question, asked only if the earlier ones were false."
        elif stripped.startswith("else"):
            text = "The fallback: run this when nothing above matched."
        elif stripped.startswith("return "):
            text = "Hand the value back and leave the function immediately. Nothing after it runs."
            why = "This is the answer the caller (or the tests) compare."
        elif stripped.startswith(("raise ", "assert ")):
            text = "Stop early because something is wrong, instead of continuing with bad data."
            why = "Failing loudly is better than returning a wrong answer."
        elif stripped.startswith(("try", "except", "finally")):
            text = "Guard code that may fail, and decide what to do when it does."
        elif "=" in stripped and not stripped.startswith(("==", "!=", "<=", ">=")):
            target = stripped.split("=", 1)[0].strip()
            text = f"Stores a value in `{target}`. Later lines read that box."
            why = "This is the program's memory: state that the next lines depend on."
        elif stripped.startswith(("print(", "print ")):
            text = "Shows a value on the screen. Useful for checking, not part of the logic."
        elif stripped.endswith(":"):
            text = "Opens a block. The indented lines below belong to it."
        else:
            text = f"Evaluates `{stripped[:70]}`."
        rows.append({"line": number, "code": line.rstrip(), "explanation": text, "why": why})
    return rows


def _complete(blueprint: dict[str, Any], depth: str) -> dict[str, Any]:
    """Fill the display-only fields a hand-written blueprint may omit."""
    result = dict(blueprint)
    result["depth"] = result.get("depth", depth)
    code = str(result.get("implementation") or "")
    result.setdefault("implementation_language", "Python")
    result["has_code"] = bool(code)
    result.setdefault("line_explanations", explain_lines(code))
    result.setdefault("reading_guide", READING_GUIDE)
    result.setdefault("glossary", glossary_for(code or str(result.get("skeleton") or "")))
    result.setdefault(
        "practice_steps",
        [
            "Run the code unchanged and read the output.",
            "Change exactly one value and predict the result first.",
            "Fix one failure, then re-run everything.",
        ],
    )
    return result


def blueprint_for(topic: CurriculumTopic, exercise: CodingExercise | None = None) -> dict[str, Any]:
    """The 16-part lesson for one concept.

    ``depth`` says whether this is a hand-authored blueprint or a guided
    skeleton derived from the topic. It is never silently upgraded.
    """
    stored = (topic.meta or {}).get("mentor")
    if isinstance(stored, dict) and stored:
        return _complete(stored, "full")
    deep = DEEP_BLUEPRINTS.get(topic.slug)
    if deep:
        return _complete(deep, "full")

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
        "intro": (
            f"In one sentence: {topic.summary} This page shows you the smallest working version, "
            "then explains every line before you change anything."
        ),
        "what": topic.summary,
        "why": topic.explanation,
        "where": real or ["A technical interview or a project that needs this concept."],
        "how": points,
        "architecture": [
            "1. Read the goal and one example.",
            "2. Run the skeleton unchanged and read the output or error.",
            "3. Fill in the smallest missing piece.",
            "4. Test after every single change.",
            "5. Explain the result in one sentence.",
        ],
        "reading_guide": READING_GUIDE,
        "glossary": glossary_for(implementation or skeleton),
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
            f"Small step: make only the FIRST test case of '{exercise.title}' pass. "
            "Then run all cases."
            if exercise
            else f"Small step: run the skeleton, then make it print the result for one simple input."
        ),
        "practice_steps": [
            "Copy the skeleton into lesson.py and run it. Read the output or the error out loud.",
            "Change exactly one value. Predict the output before you run it.",
            "Fix one failing case, then re-run everything.",
            "Say out loud what the function returns and why.",
        ],
        "common_errors": mistakes,
        "modifications": [
            "Change one input to an edge case (empty, one element, duplicate). Predict, then run.",
            "Delete one line and explain what breaks. Undo it.",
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
def _with_cases(exercise: CodingExercise, cases: list[dict[str, Any]]) -> CodingExercise:
    """A copy of an exercise limited to some cases (for a gentler first step)."""
    return CodingExercise(
        slug=exercise.slug,
        title=exercise.title,
        track=exercise.track,
        difficulty=exercise.difficulty,
        prompt=exercise.prompt,
        starter_code=exercise.starter_code,
        entrypoint=exercise.entrypoint,
        harness=exercise.harness,
        setup_sql=exercise.setup_sql,
        cases=cases,
        solution_code=exercise.solution_code,
    )


def review_code(
    lesson_session: LearningSession,
    exercise: CodingExercise | None,
    code: str,
) -> dict[str, Any]:
    if not (code or "").strip():
        return {"passed": False, "message": "Write some code first.", "details": {}}
    current = stage(lesson_session)
    target = exercise
    if exercise is not None and current == "task1" and len(exercise.cases or []) > 1:
        # The first step is deliberately small: only the first case must pass.
        target = _with_cases(exercise, list(exercise.cases)[:1])
    if target is not None:
        result = run_submission(target, code)
        passed = bool(result.passed)
        details = result.as_dict()
        message = (
            f"All {result.tests_total} cases pass." if passed
            else f"{result.tests_passed}/{result.tests_total} cases pass. {result.error or ''}".strip()
        )
        if target is not exercise:
            message += " Step 1 checks only the first case; the challenge runs them all."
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
    passed = evaluation.score is not None and evaluation.score >= PASS_SCORE
    if evaluation.score is None:
        message = (
            "No judge model is available, so no score is shown. "
            "Use the self-check checklist and try again when a model is connected."
        )
    elif passed:
        message = f"Score {evaluation.score:.0f}: strong enough to move on."
    else:
        message = (
            f"Score {evaluation.score:.0f}. Missing: "
            f"{', '.join(evaluation.missing_points[:3]) or 'more detail and an example'}."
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
