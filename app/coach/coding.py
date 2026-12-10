"""Local code evaluation.

Security model (read this before trusting it):

* Submissions run in a separate Python process with a timeout, an
  isolated interpreter (``-I``), a temporary working directory and a
  minimal environment.
* Obvious dangerous constructs (shell, sockets, filesystem writes,
  dynamic imports) are rejected by a static scan.
* This is **best-effort**, not a sandbox. It runs with your privileges
  on your machine. Only use it for code you wrote or trust.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from typing import Any

from app.coach.models import CodingExercise
from app.coach.content.coding import required_constructs

MAX_CODE_CHARS = 20_000
MAX_CASES = 50
PYTHON_TIMEOUT = 20
SQL_TIMEOUT = 6
JAVA_TIMEOUT = 10
JAVA_COMPILE_TIMEOUT = 40

BLOCKED_PATTERNS: list[tuple[str, str]] = [
    (r"\bimport\s+(?:os|sys|subprocess|socket|shutil|ctypes|multiprocessing|threading|urllib|requests|httpx|ftplib|pickle|marshal|importlib)\b", "Importing system or network modules is blocked in the runner."),
    (r"\bfrom\s+(?:os|sys|subprocess|socket|shutil|ctypes|multiprocessing|threading|urllib|requests|httpx|ftplib|pickle|marshal|importlib)\s+import\b", "Importing system or network modules is blocked in the runner."),
    (r"__import__\s*\(", "Dynamic imports are blocked."),
    (r"\b(?:eval|exec)\s*\(", "eval/exec are blocked."),
    (r"\bos\.(?:system|popen|remove|unlink|rmdir|rename|replace)\b", "Filesystem and shell calls are blocked."),
    (r"\bshutil\.(?:rmtree|move|copy)\b", "Filesystem calls are blocked."),
    (r"\bopen\s*\(", "File access is blocked in the runner. Work with the provided arguments."),
    (r"\bpathlib\b", "Filesystem paths are blocked in the runner."),
    (r"\b(?:Popen|check_output)\s*\(", "Process execution is blocked."),
]

SQL_WRITE = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum|reindex|trigger)\b",
    re.I,
)

# Best-effort Java restrictions, mirroring the Python scan. Not a sandbox.
JAVA_BLOCKED: list[tuple[str, str]] = [
    (r"\bjava\.io\b|\bjava\.nio\b|\bjava\.net\b|\bjavax\.net\b", "Java network and file packages are blocked in the runner."),
    (r"\bSystem\.(?:load|loadLibrary)\b", "Loading native libraries is blocked."),
    (r"\bRuntime\.getRuntime\b|\bProcessBuilder\b", "Process execution is blocked."),
    (r"\bClass\.forName\b|\bgetDeclaredMethod\b|\bsetAccessible\b", "Reflection is blocked."),
    (r"\bFiles\.\w+|\bFileInputStream\b|\bFileOutputStream\b|\bRandomAccessFile\b", "File access is blocked."),
    (r"\bnew\s+Thread\b|\bExecutorService\b|\bForkJoinPool\b", "Starting threads is blocked."),
    (r"\bsun\.misc\b|\bjdk\.internal\b|\bUnsafe\b", "Unsafe internals are blocked."),
]

HARNESS = r'''
import importlib.util
import json
import math
import sys

BANNED = {"os", "sys", "subprocess", "socket", "shutil", "ctypes", "multiprocessing", "threading", "urllib", "requests", "httpx", "pickle", "marshal", "importlib"}

def safe(value):
    try:
        import numpy as np
        if isinstance(value, np.ndarray):
            value = value.tolist()
        elif isinstance(value, np.generic):
            value = value.item()
    except Exception:
        pass
    try:
        import pandas as pd
        if isinstance(value, pd.DataFrame):
            return value.to_dict(orient="records")
        if isinstance(value, pd.Series):
            value = value.tolist()
    except Exception:
        pass
    if isinstance(value, dict):
        return {str(k): safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [safe(v) for v in value]
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None
        return value
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    return repr(value)

def equal(actual, expected):
    if expected is None:
        try:
            import pandas as pd
            if pd.isna(actual):
                return True
        except Exception:
            pass
        return actual is None
    if isinstance(expected, bool) or isinstance(actual, bool):
        return actual is expected
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        if isinstance(expected, float) or isinstance(actual, float):
            return math.isclose(float(actual), float(expected), rel_tol=1e-6, abs_tol=1e-6)
        return actual == expected
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or set(actual.keys()) != set(expected.keys()):
            return False
        return all(equal(actual[k], expected[k]) for k in expected)
    if isinstance(expected, (list, tuple)):
        try:
            actual_list = list(actual)
        except TypeError:
            return False
        if len(actual_list) != len(expected):
            return False
        return all(equal(a, e) for a, e in zip(actual_list, expected))
    return actual == expected

def main():
    with open("_config.json", "r", encoding="utf-8") as fh:
        config = json.load(fh)
    spec = importlib.util.spec_from_file_location("submission", "submission.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        print("<<<RESULT>>>" + json.dumps({"fatal": f"{type(exc).__name__}: {exc}"}))
        return
    fn = getattr(module, config["entrypoint"], None)
    if not callable(fn):
        print("<<<RESULT>>>" + json.dumps({"fatal": f"Function '{config['entrypoint']}' not found"}))
        return
    results = []
    for index, case in enumerate(config["cases"]):
        args = case.get("args", [])
        try:
            if case.get("dataframe"):
                import pandas as pd
                args = [pd.DataFrame(a) for a in args]
            out = fn(*args)
            ok = equal(out, case.get("expected"))
            results.append({"index": index, "ok": bool(ok), "actual": safe(out), "expected": case.get("expected")})
        except Exception as exc:
            results.append({"index": index, "ok": False, "error": f"{type(exc).__name__}: {exc}", "expected": case.get("expected")})
    print("<<<RESULT>>>" + json.dumps({"results": results}))

main()
'''


@dataclass
class RunResult:
    passed: bool
    tests_passed: int = 0
    tests_total: int = 0
    output: str = ""
    error: str = ""
    duration_ms: int = 0
    score: float = 0.0
    feedback: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "tests_passed": self.tests_passed,
            "tests_total": self.tests_total,
            "output": self.output,
            "error": self.error,
            "duration_ms": self.duration_ms,
            "score": self.score,
            "feedback": self.feedback,
        }


def scan_code(code: str) -> list[str]:
    problems = []
    for pattern, message in BLOCKED_PATTERNS:
        if re.search(pattern, code):
            problems.append(message)
    return sorted(set(problems))


def _subprocess_env(tmpdir: str) -> dict[str, str]:
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "HOME": tmpdir,
        "TMP": tmpdir,
        "TEMP": tmpdir,
    }
    for key in ("SYSTEMROOT", "WINDIR", "NUMBER_OF_PROCESSORS"):
        if key in os.environ:
            env[key] = os.environ[key]
    return env


def _run_python(exercise: CodingExercise, code: str) -> RunResult:
    cases = list(exercise.cases or [])[:MAX_CASES]
    if not cases:
        return RunResult(False, error="This exercise has no test cases.")

    tmpdir = tempfile.mkdtemp(prefix="coach-run-")
    started = time.perf_counter()
    try:
        with open(os.path.join(tmpdir, "submission.py"), "w", encoding="utf-8") as fh:
            fh.write(code)
        with open(os.path.join(tmpdir, "_config.json"), "w", encoding="utf-8") as fh:
            json.dump({"entrypoint": exercise.entrypoint or "solve", "cases": cases}, fh)
        with open(os.path.join(tmpdir, "_harness.py"), "w", encoding="utf-8") as fh:
            fh.write(HARNESS)

        creationflags = 0
        if os.name == "nt":
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

        proc = subprocess.run(
            [sys.executable, "-I", "_harness.py"],
            cwd=tmpdir,
            env=_subprocess_env(tmpdir),
            capture_output=True,
            text=True,
            timeout=PYTHON_TIMEOUT,
            creationflags=creationflags,
        )
        duration = int((time.perf_counter() - started) * 1000)
        stdout = (proc.stdout or "")[-8000:]
        stderr = (proc.stderr or "")[-2000:]

        marker = "<<<RESULT>>>"
        if marker not in stdout:
            return RunResult(
                False,
                output=stdout[-2000:],
                error=(stderr or "The runner produced no result.")[-2000:],
                duration_ms=duration,
                feedback={"note": "Execution failed before tests ran."},
            )

        payload = json.loads(stdout.split(marker, 1)[1].strip() or "{}")
        if payload.get("fatal"):
            return RunResult(
                False,
                output=stdout[-2000:],
                error=str(payload["fatal"])[:2000],
                duration_ms=duration,
            )

        results = payload.get("results", [])
        passed = sum(1 for r in results if r.get("ok"))
        total = len(results)
        ok = total > 0 and passed == total
        notes = []
        if not ok:
            failed = [r for r in results if not r.get("ok")]
            notes.append(
                f"{len(failed)} of {total} cases failed. Check edge cases: empty input, duplicates, "
                "negative values and boundary sizes."
            )
        return RunResult(
            passed=ok,
            tests_passed=passed,
            tests_total=total,
            output=stdout[-3000:],
            error=stderr[-1000:],
            duration_ms=duration,
            score=round(100 * passed / total, 1) if total else 0.0,
            feedback={"cases": results[:MAX_CASES], "notes": notes},
        )
    except subprocess.TimeoutExpired:
        return RunResult(
            False,
            error=f"Execution exceeded {PYTHON_TIMEOUT}s. Check for an infinite loop or very slow input.",
            duration_ms=int((time.perf_counter() - started) * 1000),
        )
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def _normalise_cell(value: Any) -> Any:
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    return value


def _rows_equal(actual: list[tuple], expected: list[list], ordered: bool) -> bool:
    a = [[_normalise_cell(c) for c in row] for row in actual]
    e = [[_normalise_cell(c) for c in row] for row in expected]
    if ordered:
        return a == e
    return sorted(map(repr, a)) == sorted(map(repr, e))


def _run_sql(exercise: CodingExercise, code: str) -> RunResult:
    query = (code or "").strip()
    if not query:
        return RunResult(False, error="Write a SELECT query first.")
    if SQL_WRITE.search(query):
        return RunResult(False, error="Only read-only SELECT queries are allowed in SQL exercises.")
    stripped = re.sub(r"--.*?$", "", query, flags=re.M).strip().rstrip(";")
    if ";" in stripped:
        return RunResult(False, error="Submit exactly one SQL statement.")

    cases = list(exercise.cases or [])[:MAX_CASES]
    if not cases:
        return RunResult(False, error="This exercise has no test cases.")

    started = time.perf_counter()
    try:
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(exercise.setup_sql or "")
            deadline = time.time() + SQL_TIMEOUT
            conn.set_progress_handler(lambda: 1 if time.time() > deadline else 0, 10000)
            cursor = conn.execute(stripped)
            rows = cursor.fetchmany(1000)
        finally:
            conn.close()
    except sqlite3.OperationalError as exc:
        return RunResult(
            False,
            error=f"SQL error: {exc}",
            duration_ms=int((time.perf_counter() - started) * 1000),
        )
    except Exception as exc:  # noqa: BLE001
        return RunResult(False, error=f"{type(exc).__name__}: {exc}")

    duration = int((time.perf_counter() - started) * 1000)
    case = cases[0]
    expected = case.get("expected", [])
    ordered = bool(case.get("ordered", False))
    ok = _rows_equal(rows, expected, ordered)
    return RunResult(
        passed=ok,
        tests_passed=1 if ok else 0,
        tests_total=1,
        output=json.dumps([[_normalise_cell(c) for c in row] for row in rows], default=str)[:3000],
        duration_ms=duration,
        score=100.0 if ok else 0.0,
        feedback={
            "cases": [
                {
                    "index": 0,
                    "ok": ok,
                    "expected": expected,
                    "actual": [[_normalise_cell(c) for c in row] for row in rows],
                    "ordered": ordered,
                }
            ],
            "notes": [] if ok else ["The query ran, but the rows or their order did not match the expected result."],
        },
    )


def _run_static(exercise: CodingExercise, code: str) -> RunResult:
    required = required_constructs(exercise)
    if not required:
        return RunResult(False, error="No static checks are defined for this exercise.")
    hits = [item for item in required if item.lower() in code.lower()]
    missing = [item for item in required if item not in hits]
    ratio = len(hits) / len(required)
    ok = ratio >= 0.85
    notes = []
    if missing:
        notes.append("Missing required constructs: " + ", ".join(missing))
    if "Field(" in code and "min_length" not in code and "max_length" not in code:
        notes.append("Add length constraints with Field(min_length=..., max_length=...).")
    return RunResult(
        passed=ok,
        tests_passed=len(hits),
        tests_total=len(required),
        score=round(100 * ratio, 1),
        feedback={"checks": hits, "missing": missing, "notes": notes},
    )


def scan_java(code: str) -> list[str]:
    problems = []
    for pattern, message in JAVA_BLOCKED:
        if re.search(pattern, code):
            problems.append(message)
    return sorted(set(problems))


def _run_java(exercise: CodingExercise, code: str) -> RunResult:
    """Compile and run a Java solution against stdin/stdout cases.

    Cases use {"stdin": ..., "expected_stdout": ...}. The class is named by
    ``exercise.entrypoint`` (default ``Solution``) and must contain main.
    This is best-effort isolation (timeouts, memory cap, blocked packages),
    not a hardened sandbox.
    """
    cases = list(exercise.cases or [])[:MAX_CASES]
    if not cases:
        return RunResult(False, error="This exercise has no test cases.")
    problems = scan_java(code)
    if problems:
        return RunResult(False, error=" ".join(problems), feedback={"blocked": problems})

    class_name = re.sub(r"\W", "", exercise.entrypoint or "Solution") or "Solution"
    javac = shutil.which("javac")
    java = shutil.which("java")
    if not javac or not java:
        return RunResult(False, error="Java is not installed (javac/java not found on PATH).")

    tmpdir = tempfile.mkdtemp(prefix="coach-java-")
    started = time.perf_counter()
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        with open(os.path.join(tmpdir, f"{class_name}.java"), "w", encoding="utf-8") as fh:
            fh.write(code)
        compiled = subprocess.run(
            [javac, "-encoding", "UTF-8", f"{class_name}.java"],
            cwd=tmpdir,
            env=_subprocess_env(tmpdir),
            capture_output=True,
            text=True,
            timeout=JAVA_COMPILE_TIMEOUT,
            creationflags=creationflags,
        )
        if compiled.returncode != 0:
            return RunResult(
                False,
                error=((compiled.stderr or "") + (compiled.stdout or ""))[-2000:]
                or "Compilation failed.",
                duration_ms=int((time.perf_counter() - started) * 1000),
                feedback={"note": "Fix the compile errors first."},
            )

        results = []
        passed = 0
        for index, case in enumerate(cases):
            expected = str(case.get("expected_stdout", case.get("expected", "")))
            try:
                run = subprocess.run(
                    [
                        java,
                        "-Xmx256m",
                        "-XX:ActiveProcessorCount=1",
                        "-Djava.security.manager=disallow",
                        "-cp",
                        tmpdir,
                        class_name,
                    ],
                    cwd=tmpdir,
                    env=_subprocess_env(tmpdir),
                    input=str(case.get("stdin", "")),
                    capture_output=True,
                    text=True,
                    timeout=JAVA_TIMEOUT,
                    creationflags=creationflags,
                )
            except subprocess.TimeoutExpired:
                results.append(
                    {"index": index, "ok": False, "error": f"Timed out after {JAVA_TIMEOUT}s", "expected": expected}
                )
                continue
            actual = (run.stdout or "").strip()
            ok = actual == expected.strip()
            passed += int(ok)
            results.append(
                {
                    "index": index,
                    "ok": ok,
                    "actual": actual[:2000],
                    "expected": expected.strip(),
                    "stderr": (run.stderr or "")[-500:],
                }
            )
        total = len(results)
        ok = total > 0 and passed == total
        return RunResult(
            passed=ok,
            tests_passed=passed,
            tests_total=total,
            output="\n".join(str(row.get("actual", "")) for row in results)[-3000:],
            duration_ms=int((time.perf_counter() - started) * 1000),
            score=round(100 * passed / total, 1) if total else 0.0,
            feedback={
                "cases": results[:MAX_CASES],
                "notes": [] if ok else ["Compare exact stdout; trailing spaces and extra lines count."],
            },
        )
    except subprocess.TimeoutExpired:
        return RunResult(
            False,
            error=f"Compilation exceeded {JAVA_COMPILE_TIMEOUT}s.",
            duration_ms=int((time.perf_counter() - started) * 1000),
        )
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def run_submission(exercise: CodingExercise, code: str) -> RunResult:
    code = code or ""
    if len(code) > MAX_CODE_CHARS:
        return RunResult(False, error=f"Code is longer than {MAX_CODE_CHARS} characters.")
    if exercise.harness == "java":
        return _run_java(exercise, code)
    problems = scan_code(code)
    if problems:
        return RunResult(False, error=" ".join(problems), feedback={"blocked": problems})

    if exercise.harness == "java":
        return _run_java(exercise, code)
    if exercise.harness == "sql":
        return _run_sql(exercise, code)
    if exercise.harness == "static":
        return _run_static(exercise, code)
    return _run_python(exercise, code)
