"""Deep blueprints for Python environment, packaging and Git topics.

Each blueprint is merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when this
module is imported, so this file imports nothing from the app at import time.
The implementations are stdlib-only and their stored expected output was
captured from an actual run.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "py-virtual-environments": {
        "depth": "full",
        "intro": (
            "In one sentence: a virtual environment is a directory that owns a Python "
            "executable and its site-packages, and activating it only changes which "
            "executable PATH finds first. This lesson models the resolution rules, the "
            "pyvenv.cfg truth, and why you recreate an environment instead of repairing it."
        ),
        "what": (
            "A virtual environment (a venv) is a project-local directory - usually .venv - "
            "containing a Python executable (or a link to the base one), its own "
            "Lib/site-packages, activation scripts and a pyvenv.cfg file. It is not a copy "
            "of Python: the standard library and the base installation are shared through "
            "pyvenv.cfg's home entry. Only the interpreter entry point and the installed "
            "packages are local."
        ),
        "why": (
            "Two projects often need incompatible versions of the same package, and a "
            "shared global install cannot satisfy both. A venv gives each project its own "
            "site-packages. Activation is a shell convenience that puts the venv's scripts "
            "first on PATH - the isolation itself comes from the interpreter setting "
            "sys.prefix to the environment and importing from its site-packages. Without "
            "one, installing a package for one project changes every project that shares "
            "the global interpreter."
        ),
        "where": [
            "Local development: one .venv per repository",
            "CI matrices: a fresh environment per Python version",
            "Containers and servers, where the image is the isolated environment",
            "Notebook and data-science projects with conflicting scientific stacks",
            "Browser tooling such as Playwright, installed beside the app",
        ],
        "how": [
            "`python -m venv .venv` runs the venv module from the base interpreter and creates pyvenv.cfg, Scripts/ (Windows) or bin/ (POSIX), Lib/site-packages and activation scripts.",
            "pyvenv.cfg records home (the base installation), include-system-site-packages and the Python version. It is what makes the directory an environment.",
            "When the venv interpreter starts it finds pyvenv.cfg above its own directory, sets sys.prefix to the venv and sys.base_prefix to the base installation.",
            "sys.path receives the venv's site-packages; only when include-system-site-packages is true does the base site-packages get appended as well.",
            "Activation prepends Scripts/ or bin/ to PATH and sets VIRTUAL_ENV. It changes shell name resolution, not what the interpreter does.",
            "`python -m pip` runs the pip module of the running interpreter; bare `pip` is whatever PATH resolves, which is the classic wrong-environment install.",
            "Recreating is cheap and deterministic; repairing a moved or upgraded environment is guesswork because pyvenv.cfg holds absolute paths.",
        ],
        "tradeoffs": [
            "Isolation vs convenience: one environment per project is clean but adds activation; a global environment is convenient but shared.",
            "--system-site-packages saves disk and install time by reusing global packages, but leaks global versions into resolution and makes the environment machine-dependent.",
            "Recreate vs repair: recreating costs an install but gives a known state; repairing is faster when it works and misleading when it does not.",
            "Activation vs an absolute interpreter path: activation is ergonomic; .venv/Scripts/python.exe is unambiguous and works in scripts and CI.",
            "venv vs conda/uv/Docker: venv is stdlib and minimal; the others add faster resolution, non-Python packages or full system isolation.",
            "Never commit the environment: it is platform-specific generated state. Commit the declaration (requirements or lock) instead.",
        ],
        "architecture": [
            "base interpreter -> venv module -> .venv (pyvenv.cfg, Scripts/ or bin/, site-packages)",
            "shell activation -> PATH with the environment's scripts first -> `python` resolves there",
            "interpreter start -> detect pyvenv.cfg -> sys.prefix = .venv, sys.base_prefix = base",
            "import -> venv site-packages -> optional base site-packages when opted in",
            "install -> `python -m pip` -> the pip belonging to the chosen interpreter",
        ],
        "worked_example": (
            "Before activation PATH starts with C:\\Python312, so `where python` reports the "
            "base interpreter. After activation the venv's Scripts directory is first, so "
            "the same command reports .venv\\Scripts\\python.exe. prefix_for returns the venv "
            "because pyvenv.cfg sits one level above Scripts; for the base executable the "
            "parent of the parent is C:\\, which is not an environment, so it falls back to "
            "the base prefix. Calling .venv\\Scripts\\python.exe directly gives the venv "
            "prefix even with the global PATH, because detection uses the executable's "
            "location, not PATH. Finally sys_path shows the isolation: the global "
            "site-packages appears only after include-system-site-packages is flipped to "
            "true - the exact difference `python -m venv --system-site-packages` writes."
        ),
        "skeleton": r"""from pathlib import PureWindowsPath

BASE = PureWindowsPath(r"C:\Python312")
VENV = PureWindowsPath(r"C:\work\shop\.venv")
ENVIRONMENTS = {VENV}  # each directory here has a pyvenv.cfg
INSTALLED = {VENV / "Scripts" / "python.exe", BASE / "python.exe"}
PYVENV_CFG = {"home": str(BASE), "include-system-site-packages": "false"}

def which_python(path):
    # TODO: first python.exe on PATH
    ...

def prefix_for(executable):
    # TODO: the venv when pyvenv.cfg sits above it, else BASE
    ...

def sys_path(prefix):
    # TODO: this environment first, global only when opted in
    ...

# TODO: print the before/after activation resolution, prefixes and import paths
""",
        "implementation": r"""from pathlib import PureWindowsPath

BASE = PureWindowsPath(r"C:\Python312")
VENV = PureWindowsPath(r"C:\work\shop\.venv")
ENVIRONMENTS = {VENV}  # each directory in here has a pyvenv.cfg
INSTALLED = {VENV / "Scripts" / "python.exe", BASE / "python.exe"}
PYVENV_CFG = {
    "home": str(BASE),
    "include-system-site-packages": "false",
    "version": "3.12.8",
}


def which_python(path):
    # First python.exe on PATH - what `where python` reports.
    for entry in path:
        candidate = entry / "python.exe"
        if candidate in INSTALLED:
            return candidate
    return None


def prefix_for(executable):
    # sys.prefix: the venv when pyvenv.cfg sits above the executable.
    root = executable.parent.parent
    return root if root in ENVIRONMENTS else BASE


def sys_path(prefix):
    # Import path: this environment first, global only when opted in.
    paths = [prefix / "Lib" / "site-packages"]
    if prefix != BASE and PYVENV_CFG["include-system-site-packages"] == "true":
        paths.append(BASE / "Lib" / "site-packages")
    return paths


global_path = [BASE, PureWindowsPath(r"C:\Windows\System32")]
active_path = [VENV / "Scripts", *global_path]

print("before activation:", which_python(global_path))
print("after activation: ", which_python(active_path))
print("prefix:            ", prefix_for(which_python(active_path)))
print("base prefix:       ", prefix_for(which_python(global_path)))
print("direct call:       ", prefix_for(VENV / "Scripts" / "python.exe"))
print("isolated path:     ", "; ".join(map(str, sys_path(VENV))))
PYVENV_CFG["include-system-site-packages"] = "true"
print("shared path:       ", "; ".join(map(str, sys_path(VENV))))""",
        "line_notes": [
            "ENVIRONMENTS stands in for 'a directory containing pyvenv.cfg': the interpreter detects its environment by location, not by PATH.",
            "which_python models `where python`: the first match wins, which is exactly why activation works.",
            "prefix_for checks parent.parent because Scripts (Windows) or bin (POSIX) sits one level below the environment root.",
            "sys_path is where isolation is visible: the global site-packages appears only when pyvenv.cfg opts in.",
            "Flipping include-system-site-packages mirrors recreating with --system-site-packages; activation never touches that file.",
            "PureWindowsPath keeps the demo readable on any OS; the same rules apply with bin/ on POSIX.",
        ],
        "expected_output": r"""before activation: C:\Python312\python.exe
after activation:  C:\work\shop\.venv\Scripts\python.exe
prefix:             C:\work\shop\.venv
base prefix:        C:\Python312
direct call:        C:\work\shop\.venv
isolated path:      C:\work\shop\.venv\Lib\site-packages
shared path:        C:\work\shop\.venv\Lib\site-packages; C:\Python312\Lib\site-packages""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Imports break after moving the project or upgrading Python: `python` still "
            "starts, but a package that is installed raises ModuleNotFoundError, or pip "
            "installs into the global environment. Diagnose in order: `where python`; "
            "`python -c \"import sys; print(sys.executable, sys.prefix, sys.base_prefix)\"`; "
            "`python -m pip -V` (it prints the pip and the site-packages it targets); open "
            "pyvenv.cfg and check that home points at an existing base installation. If "
            "home is stale, the fix is not to pip install again: delete .venv, recreate it "
            "with the current interpreter and install from requirements.txt. Never repair "
            "a moved venv. If activation itself fails in PowerShell it is an execution "
            "policy issue, not an environment issue - you can always call "
            ".venv/Scripts/python.exe directly."
        ),
        "followups": [
            {
                "q": "Is a virtual environment a full copy of Python?",
                "a": "No. It contains a small executable (or a link), its own site-packages and pyvenv.cfg; the standard library and the base installation are shared through the home entry. That is why creating one is fast and why the venv breaks if the base installation moves or is upgraded.",
            },
            {
                "q": "Do I have to activate it to use it?",
                "a": "No. Activation only edits PATH and sets VIRTUAL_ENV for the shell. Calling .venv/Scripts/python.exe (or .venv/bin/python) directly runs inside the environment because the interpreter detects pyvenv.cfg by its own location. Activation is for convenience and for tools that read PATH.",
            },
            {
                "q": "Why `python -m pip` instead of `pip`?",
                "a": "`python -m pip` runs the pip module installed for the running interpreter. Bare `pip` is resolved from PATH and may belong to another Python or another venv, which produces 'I installed it but it is not importable'. The same rule applies to pytest: prefer `python -m pytest`.",
            },
            {
                "q": "What does --system-site-packages change?",
                "a": "It writes include-system-site-packages = true, so sys.path appends the base site-packages after the venv's. It is useful for reusing heavy packages, which is why this repo's setup script uses it, but it makes the environment machine-dependent and can shadow versions. A clean environment plus the requirements file is more reproducible.",
            },
            {
                "q": "Why delete and recreate instead of fixing a broken environment?",
                "a": "An environment is generated state: cheap to rebuild, hard to inspect. A moved or upgraded venv has stale absolute paths in pyvenv.cfg and in console-script shebangs. Recreating gives a known state; repairing gives a maybe. Keep the declaration (requirements or lock) so recreating is one command.",
            },
        ],
        "spoken_answer": (
            "A virtual environment is a directory with its own Python executable, "
            "site-packages and pyvenv.cfg. It is not a copy of Python - the stdlib and base "
            "installation are shared. The interpreter notices pyvenv.cfg above it and sets "
            "sys.prefix to the venv, so imports come from the venv first. Activation only "
            "prepends the scripts directory to PATH; it does not change the code, and you can "
            "skip it by calling the interpreter directly. That is also why I always use "
            "`python -m pip`: bare pip can belong to another interpreter. If an environment "
            "breaks after a move or upgrade, I delete and recreate it from requirements "
            "instead of repairing it. And I never commit it - I commit the declaration."
        ),
        "project_drill": [
            {
                "q": "scripts/setup_windows.ps1 creates .venv with --system-site-packages. What is the trade-off?",
                "a": "It reuses already-installed packages, saving disk and install time, at the cost of isolation: the venv can import global packages, so something may work here and fail on a clean machine. requirements.txt still lists the app's needs, so a clean venv can be rebuilt - the flag is a local convenience, not a guarantee.",
            },
            {
                "q": "The script sets $py to .venv\\Scripts\\python.exe and runs `& $py -m pip install -r requirements.txt` instead of activating. Why is that robust?",
                "a": "Activation is a shell convenience; calling the interpreter by absolute path guarantees which Python and which pip run, in any shell, in CI, and even when activation silently failed. It is the lesson's rule - activation changes PATH, not the code - applied literally.",
            },
            {
                "q": "README.md tells Unix users to `source .venv/bin/activate` while Windows users run the setup script. Why the difference?",
                "a": "The layout (Scripts vs bin) and the activation syntax differ per platform and shell, but the environment is the same idea: isolated site-packages plus a PATH entry. The subsequent `pip install -r requirements.txt` and `python -m app.cli` commands are identical.",
            },
            {
                "q": "Why is .venv in .gitignore while requirements.txt is committed?",
                "a": ".venv holds platform-specific binaries and installed packages - generated state, often hundreds of MB. requirements.txt is the declaration that can rebuild it anywhere. Commit inputs, ignore outputs.",
            },
            {
                "q": "How would you verify which interpreter is active in this repo?",
                "a": "`where python` (or `Get-Command python`) to see PATH order; `python -c \"import sys; print(sys.executable, sys.prefix, sys.base_prefix)\"` to see the actual environment; and `python -m pip -V` to see which pip and site-packages will be used. In this repo the path should start with .venv\\Scripts.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then set include-system-site-packages back to false "
            "and predict the last line before running. Then add a second environment for "
            "another project and show that activating one never changes the other's imports."
        ),
        "common_errors": [
            "Running bare `pip install` instead of `python -m pip install`",
            "Believing activation is required - or that it isolates the process",
            "Committing .venv to Git",
            "Repairing a venv that was moved or created by another Python",
            "Creating the environment with one interpreter and running another",
            "Assuming the venv is a full copy of Python and deleting the base install",
        ],
        "modifications": [
            "Add a second environment and extend which_python to show that the two projects resolve different pythons.",
            "Model --system-site-packages at creation time instead of flipping a dict after the fact.",
            "Add pip_for(interpreter) and show that `python -m pip` always targets the interpreter's own pip.",
            "Raise an error when a package is found in the global path while the venv is active.",
        ],
        "challenge": (
            "Model two projects with incompatible package versions and prove, with printed "
            "resolution and import paths, that activating project A never changes project B's "
            "imports - then explain what happens when one of them is created with "
            "--system-site-packages."
        ),
        "interview": [
            {
                "q": "What is a virtual environment and what does activation actually do?",
                "company": "Amazon",
                "evidence": "COMMON PATTERN",
            },
            {
                "q": "Why does `pip install` sometimes install into the wrong interpreter?",
                "company": "Infosys",
                "evidence": "COMMON PATTERN",
            },
            {
                "q": "When would you use --system-site-packages, and what breaks?",
                "company": "Microsoft",
                "evidence": "COMMON PATTERN",
            },
        ],
    },
    "py-package-management": {
        "depth": "full",
        "intro": (
            "In one sentence: ranges declare compatibility, a resolver picks a concrete set, "
            "and a lockfile freezes that set so every machine installs the same versions. "
            "This lesson builds a tiny backtracking resolver, shows drift with a moving "
            "index, and maps the result to the repo's requirements.txt."
        ),
        "what": (
            "Dependency management is the full chain: declare direct requirements (ranges, "
            "extras, environment markers), resolve them plus their transitive dependencies "
            "against an index, lock the exact result (often with hashes), and install from "
            "the lock. Runtime and development dependencies are separate groups, and every "
            "transitive package is code you ship and must audit."
        ),
        "why": (
            "A build must be reproducible: two machines should install exactly the same "
            "versions. Unpinned installs drift silently because the index keeps moving - a "
            "range that worked yesterday can resolve to a new release today. Ranges express "
            "what you support; the lock records what you tested. Install from the lock and "
            "resolution becomes a lookup instead of a solve."
        ),
        "where": [
            "CI installs and Docker builds",
            "Reproducing a bug reported months ago",
            "Publishing a library (ranges) vs deploying an application (lock)",
            "Security audits of the transitive tree",
            "Upgrading one dependency without breaking the rest",
        ],
        "how": [
            "Declare direct dependencies with ranges, extras and markers in pyproject.toml or requirements.in.",
            "The resolver walks the index: each candidate version brings its own dependency constraints, which accumulate.",
            "When a choice makes a later constraint unsatisfiable the resolver backtracks and tries another version - this is why resolution is a search, not a loop.",
            "The result is the complete graph: direct plus transitive packages.",
            "The lock records exact versions (and hashes); install reads the lock without solving anything.",
            "Runtime and dev groups stay separate so production images do not contain pytest or browser drivers.",
            "Audit and upgrade in small groups, running the test suite after each group, so a regression has one suspect.",
        ],
        "tradeoffs": [
            "Ranges vs pins: ranges stay compatible but drift; pins reproduce but need deliberate upgrades.",
            "Lock size vs determinism: hashes and the full graph are large but verify exactly what is installed.",
            "Resolver speed vs correctness: backtracking is slower but finds valid sets; a greedy resolver is fast and wrong on conflicts.",
            "System site packages: reuse heavy installs vs pollute resolution and hide missing declarations.",
            "Upgrade everything vs one at a time: all at once is fast but hides which change broke the build.",
            "Few dependencies vs features: every dependency brings its whole transitive tree and attack surface.",
            "pip freeze vs a resolved lock: freeze captures whatever is installed, including junk; a lock captures intent.",
        ],
        "architecture": [
            "declaration (pyproject.toml / requirements.in) -> resolver + index metadata -> resolution graph -> lockfile -> installer -> environment",
            "runtime and dev groups -> separate install sets",
            "advisory database -> audit of the locked versions -> targeted upgrade",
            "CI cache key = hash of the lockfile -> install -> test",
        ],
        "worked_example": (
            "Today the fastapi range is <0.163, so the resolver picks 0.162.0. That version "
            "requires starlette <0.42 (so 0.41.2) and pydantic <3 (so 2.13.5); starlette "
            "0.41.2 pulls nothing extra, so anyio is absent. Tomorrow's index adds pydantic "
            "2.14.0 and starlette 0.43.0: the same ranges now resolve pydantic 2.14.0 while "
            "starlette stays capped - that single changed line is drift. Installing the old "
            "lock still yields exactly 2.13.5, because install never consults the index "
            "metadata. Adding a direct starlette >=0.42 conflicts with every fastapi below "
            "0.163: the resolver backtracks through all of them and fails. Relaxing fastapi "
            "to <0.164 lets it choose 0.163.0, which needs starlette 0.42.0, which pulls "
            "anyio 4.9.0: one range change moved four packages."
        ),
        "skeleton": '''INDEX = {"fastapi": [(0, 160, 0), (0, 162, 0)], "starlette": [(0, 40, 0), (0, 41, 2)]}
REQUIRES = {("fastapi", (0, 162, 0)): {"starlette": ((0, 40, 0), (0, 42, 0))}}
ROOT = [("fastapi", ((0, 160, 0), (0, 163, 0)))]

def fmt(version):
    # TODO: (0, 162, 0) -> "0.162.0"
    ...

def inside(version, spec):
    # TODO: lower inclusive, upper exclusive
    ...

def resolve(constraints, index, chosen=None):
    # TODO: check constraints, pick a package, try versions high to low,
    #       recurse with its dependencies, backtrack on LookupError
    ...

def lock_text(versions):
    # TODO: sorted name==version lines
    ...

def install(lock):
    # TODO: parse the lock without touching the index
    ...
''',
        "implementation": '''INDEX = {
    "fastapi": [(0, 160, 0), (0, 162, 0), (0, 163, 0)],
    "pydantic": [(2, 12, 0), (2, 13, 5), (3, 0, 0)],
    "starlette": [(0, 40, 0), (0, 41, 2), (0, 42, 0)],
    "anyio": [(4, 4, 0), (4, 9, 0)],
}
REQUIRES = {
    ("fastapi", (0, 160, 0)): {"starlette": ((0, 40, 0), (0, 42, 0)), "pydantic": ((2, 0, 0), (3, 0, 0))},
    ("fastapi", (0, 162, 0)): {"starlette": ((0, 40, 0), (0, 42, 0)), "pydantic": ((2, 0, 0), (3, 0, 0))},
    ("fastapi", (0, 163, 0)): {"starlette": ((0, 42, 0), (0, 43, 0)), "pydantic": ((2, 0, 0), (3, 0, 0))},
    ("starlette", (0, 42, 0)): {"anyio": ((4, 0, 0), (5, 0, 0))},
}
ROOT = [
    ("fastapi", ((0, 160, 0), (0, 163, 0))),
    ("pydantic", ((2, 0, 0), (3, 0, 0))),
]


def fmt(version):
    return ".".join(str(part) for part in version)


def inside(version, spec):
    low, high = spec
    return low <= version < high


def resolve(constraints, index, chosen=None):
    chosen = dict(chosen or {})
    for name, spec in constraints:
        if name in chosen and not inside(chosen[name], spec):
            raise LookupError(f"{name} {fmt(chosen[name])} is outside {fmt(spec[0])}..{fmt(spec[1])}")
    pending = sorted((name, spec) for name, spec in constraints if name not in chosen)
    if not pending:
        return chosen
    name, spec = pending[0]
    for version in sorted(index.get(name, ()), reverse=True):
        if not inside(version, spec):
            continue
        deps = list(REQUIRES.get((name, version), {}).items())
        try:
            return resolve(constraints + deps, index, {**chosen, name: version})
        except LookupError:
            continue
    raise LookupError(f"no version of {name} satisfies every constraint")


def lock_text(versions):
    return "\\n".join(f"{name}=={fmt(version)}" for name, version in sorted(versions.items()))


def install(lock):
    return {name: version for name, version in (line.split("==") for line in lock.splitlines())}


lock = lock_text(resolve(ROOT, INDEX))
print("--- lock from today's index ---")
print(lock)

TOMORROW = {name: list(versions) for name, versions in INDEX.items()}
TOMORROW["pydantic"].append((2, 14, 0))
TOMORROW["starlette"].append((0, 43, 0))
print("--- same ranges, tomorrow's index ---")
print(lock_text(resolve(ROOT, TOMORROW)))

print("--- install from the lock ---")
print(sorted(install(lock).items()))

print("--- a new direct requirement that conflicts ---")
STRICT = ROOT + [("starlette", ((0, 42, 0), (0, 43, 0)))]
try:
    resolve(STRICT, INDEX)
except LookupError as exc:
    print("capped fastapi:", exc)

RELAXED = [
    ("fastapi", ((0, 160, 0), (0, 164, 0))),
    ("pydantic", ((2, 0, 0), (3, 0, 0))),
    ("starlette", ((0, 42, 0), (0, 43, 0))),
]
print("relaxed fastapi:")
print(lock_text(resolve(RELAXED, INDEX)))''',
        "line_notes": [
            "INDEX is the package index (versions only); REQUIRES is the metadata for each (name, version) pair.",
            "inside() is the range test: lower bound inclusive, upper exclusive - the same convention as `<0.163`.",
            "resolve() carries every accumulated constraint, including transitive ones, so a chosen version is re-checked later.",
            "The recursive call adds dependencies to the constraint list and the except retries a lower version: that is backtracking.",
            "lock_text sorts names so the lock is stable and diffs cleanly.",
            "install() never reads INDEX or REQUIRES - that is the entire point of a lock.",
            "TOMORROW is a copy of the index with two new releases: the ranges did not change, the resolution did.",
        ],
        "expected_output": """--- lock from today's index ---
fastapi==0.162.0
pydantic==2.13.5
starlette==0.41.2
--- same ranges, tomorrow's index ---
fastapi==0.162.0
pydantic==2.14.0
starlette==0.41.2
--- install from the lock ---
[('fastapi', '0.162.0'), ('pydantic', '2.13.5'), ('starlette', '0.41.2')]
--- a new direct requirement that conflicts ---
capped fastapi: no version of fastapi satisfies every constraint
relaxed fastapi:
anyio==4.9.0
fastapi==0.163.0
pydantic==2.13.5
starlette==0.42.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "CI installs different versions than your laptop from the same "
            "requirements.txt. Diagnose in order: (1) is it a lock or only ranges? Run "
            "`pip freeze` on both and diff. (2) Is the environment seeing global packages "
            "(--system-site-packages), so the installer treats a wrong version as already "
            "satisfied? (3) Is the index a mirror with different contents, or a cache "
            "serving an old wheel? (4) Do environment markers (`; sys_platform == 'win32'`) "
            "select different dependencies per OS? (5) Was the file edited but not "
            "committed? Fix by installing from a lock with hashes, using `python -m pip` "
            "consistently, and pinning the index URL; then reproduce in a fresh venv. Do not "
            "'fix' it by pinning only the package that happened to break - the next install "
            "drifts again."
        ),
        "followups": [
            {
                "q": "Why not pin everything directly in requirements.txt?",
                "a": "You can, but then you maintain transitive pins by hand and lose the distinction between what you chose and what your dependencies pulled in. A resolver plus lock regenerates the full graph from your ranges; for a library, the ranges are the published compatibility promise anyway.",
            },
            {
                "q": "What is the difference between pip freeze and a lockfile?",
                "a": "freeze records everything installed in the current environment - including unrelated or globally installed packages - with no dependency intent and no hashes. A lock is generated from your declarations and records the resolved graph deterministically, so it can be reviewed and reproduced.",
            },
            {
                "q": "How does a resolver handle a conflict?",
                "a": "It accumulates constraints. When a candidate violates one, it backtracks and tries another version, possibly revisiting an earlier choice. If the search is exhausted, the ranges are unsatisfiable and one of them must be relaxed - which is exactly what the strict vs relaxed section shows.",
            },
            {
                "q": "Why separate runtime and dev dependencies?",
                "a": "Production needs only runtime packages. pytest, browser drivers and linters add image size and attack surface. Dev groups are installed in development and CI, not in the deployed artifact - requirements.txt with a '# Testing' comment documents intent but does not enforce it.",
            },
            {
                "q": "What does a hash in a lockfile protect against?",
                "a": "A changed or tampered artifact on the index or mirror: the installer refuses a file whose hash differs from the lock. It does not protect against a malicious release that was locked in the first place - that is why review and audit still matter.",
            },
        ],
        "spoken_answer": (
            "Package management separates declaration from resolution from installation. I "
            "declare ranges because I care about compatibility; the resolver picks exact "
            "versions for the whole graph, including transitive dependencies, and "
            "backtracks on conflicts; the lock records that result with hashes so install "
            "is a lookup, not a solve. Ranges drift as the index moves, which is why CI "
            "installs from the lock. Runtime and dev groups stay separate, and every "
            "transitive package is part of my supply chain, so I audit and upgrade in small "
            "batches with tests. pip freeze is not a lock - it snapshots an environment, "
            "including whatever global junk is visible."
        ),
        "project_drill": [
            {
                "q": "requirements.txt mixes exact pins (fastapi==0.162.0) with a range (PyYAML>=6.0.2). What does each style mean here?",
                "a": "The pins freeze what was tested; the range lets PyYAML float across 6.x. Without a lock, the range can resolve differently tomorrow, so the file is only partly reproducible. The honest fix is a lock (or pinning everything) plus a documented upgrade step.",
            },
            {
                "q": "The repo has no lockfile. Which packages in a fresh install are transitive?",
                "a": "fastapi brings starlette and pydantic (and more); httpx brings httpcore; playwright brings its own tree. None is listed, so `pip install -r requirements.txt` resolves them at install time - exactly the drift the lesson models.",
            },
            {
                "q": "setup_windows.ps1 installs into a --system-site-packages venv. How does that affect reproducibility?",
                "a": "The installer can see globally installed packages, so one may count as satisfied and never be installed into the venv. `pip freeze` then misses it, and a clean machine needs it installed explicitly. requirements.txt still lists the app's needs, which mitigates it, but version selection can differ between machines.",
            },
            {
                "q": "Why is pytest==9.2.0 under a '# Testing' comment instead of a separate dev file?",
                "a": "The comment documents intent but does not enforce separation: `pip install -r requirements.txt` installs pytest in production too. A dev extra or requirements-dev.txt would keep runtime images lean.",
            },
            {
                "q": "What would you add before deploying this repo?",
                "a": "A lock with hashes, a split between runtime and dev, `pip-audit` in CI, and an explicit index pin. The current requirements.txt is a good declaration but not yet a reproducible artifact.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a pydantic 2.15.0 release to TOMORROW and "
            "predict both the ranges lock and the lock install before running. Then change "
            "the root fastapi cap and explain each backtrack in the resolver."
        ),
        "common_errors": [
            "Installing with bare `pip` into the wrong interpreter",
            "Treating a requirements file with ranges as a lock",
            "Committing `pip freeze` output that includes unrelated packages",
            "Upgrading every dependency at once and losing the culprit",
            "Auditing only direct dependencies",
            "Generating a lock on another platform without markers",
        ],
        "modifications": [
            "Add hashes to lock_text and make install() verify them.",
            "Add an environment marker for a Windows-only package.",
            "Add a dev constraint group and show that installing runtime does not pull pytest.",
            "Add a demo advisory set and print the flagged pins, then upgrade one package only.",
        ],
        "challenge": (
            "Take this repo's requirements.txt, classify each line as runtime or dev, and "
            "write the exact commands that make a clean-machine install reproducible "
            "without changing the application code."
        ),
        "interview": [
            {
                "q": "Range vs lockfile: what is each for?",
                "company": "Microsoft",
                "evidence": "COMMON PATTERN",
            },
            {
                "q": "How do you reproduce a dependency bug from six months ago?",
                "company": "Amazon",
                "evidence": "COMMON PATTERN",
            },
            {
                "q": "How do you respond when a transitive dependency gets a CVE?",
                "company": "Infosys",
                "evidence": "COMMON PATTERN",
            },
        ],
    },
    "py-git-github": {
        "depth": "full",
        "intro": (
            "In one sentence: Git stores full snapshots as commits and branches are just "
            "movable pointers into that graph - so merging is finding a common ancestor and "
            "deciding whether to move a pointer or create a new commit. This lesson rebuilds "
            "commits, fast-forward, a three-way merge and the reflog in stdlib Python."
        ),
        "what": (
            "A distributed version control system: immutable commits (snapshots) with "
            "parent links form a directed acyclic graph; refs - branches, HEAD, tags - point "
            "at commits; the index/staging area sits between the working tree and history. "
            "GitHub is a hosting and collaboration layer on top: pull requests, review, CI. "
            "Git works without GitHub; GitHub does not work without Git."
        ),
        "why": (
            "You need history, parallel work, review and recovery. Understanding snapshots "
            "and pointers explains what merge, rebase and reset actually do - and why a "
            "force-push to a shared branch can destroy other people's work while the reflog "
            "can recover your own. It also explains why committing generated files or "
            "secrets is so hard to undo: objects are immutable and shared."
        ),
        "where": [
            "Everyday development and code review",
            "Bisecting a regression across history",
            "Release tags and changelogs",
            "CI pipelines triggered by pushes and pull requests",
            "Collaboration on a shared remote",
            "Recovering from a bad reset or rebase",
        ],
        "how": [
            "Working tree -> `git add` -> index (the staged snapshot) -> `git commit` -> a new immutable commit whose parent is HEAD.",
            "A commit is the full tree snapshot plus metadata (parents, author, message); Git deduplicates identical blobs and trees by content hash, which makes snapshots cheap.",
            "A branch is a file holding a commit id. Committing on it moves the pointer; switching branches updates HEAD and the working tree.",
            "Merge: find the merge base (best common ancestor). If it is the target tip, fast-forward the pointer. Otherwise three-way merge base/ours/theirs and create a commit with two parents.",
            "Rebase replays commits onto a new base, producing new ids. It rewrites history, so never do it to a shared branch.",
            "Reset moves a pointer (soft/mixed/hard differ in index and working tree) but deletes nothing; the reflog keeps previous tips for recovery.",
            "Push and fetch exchange objects and update remote-tracking refs; a force-push is a remote pointer overwrite.",
        ],
        "tradeoffs": [
            "Merge vs rebase: merge preserves what happened and is safe on shared branches; rebase gives a linear history but rewrites ids.",
            "Snapshot vs diff storage: snapshots keep history simple and dedupe well; diffs are smaller to reason about but slower to reconstruct.",
            "Commit granularity: atomic commits are reviewable, revertible and bisectable; giant commits are none of those.",
            "Squash merge vs merge commit: a clean main history vs preserved branch topology and authorship.",
            "Force-push with lease vs never: rebasing a pull-request branch is convenient; on shared branches it is destructive.",
            "Long-lived vs short-lived branches: long branches drift and conflict; short ones demand good CI and review.",
            "Monorepo vs many repos: shared tooling and atomic changes vs independent versioning and ownership.",
        ],
        "architecture": [
            "working tree -> index -> objects (blobs, trees, commits) -> refs (branches, tags, HEAD) -> reflog -> remotes",
            "commit = snapshot + parent ids + metadata, addressed by a content hash",
            "merge = merge-base + three-way merge -> merge commit with two parents",
            "remote = another object database; push sends missing objects and moves refs",
        ],
        "worked_example": (
            "c2's snapshot still contains app.py and README.md even though the second "
            "commit only changed tests.py - that is the literal meaning of 'commits are "
            "snapshots'. After the feature commits, merging into main is a fast-forward: "
            "main's commit is an ancestor of feature, so the pointer simply moves and both "
            "names point at the same commit. Then main and feature both commit: the merge "
            "base is the old shared tip, so the merge creates c6 with parents (c4, c5). The "
            "three-way merge keeps main's app.py hotfix because feature never touched "
            "app.py, takes feature's search.py because main never touched it, and reports "
            "no conflicts. Finally `reset --hard HEAD~1` moves main back to c4, but c6 still "
            "exists and the reflog entry recovers it with the merged snapshot: only a "
            "pointer moved, nothing was deleted."
        ),
        "skeleton": '''SNAPSHOTS = {}   # commit -> {path: content}
PARENTS = {}     # commit -> (parent ids)
REFS = {"main": None}
REFLOG = []
NEXT = [1]

def commit(ref, message, changes):
    # TODO: copy the parent snapshot, apply changes, record the parent
    ...

def ancestors(cid):
    # TODO: walk PARENTS
    ...

def merge_base(a, b):
    # TODO: newest common ancestor
    ...

def merge(ref, other):
    # TODO: fast-forward when possible, else three-way merge + two parents
    ...

def three_way(base, ours, theirs):
    # TODO: per path compare base/ours/theirs; both changed -> conflict
    ...

# TODO: commit, branch, fast-forward, diverge, merge, reset and reflog recovery
''',
        "implementation": '''SNAPSHOTS = {}
PARENTS = {}
REFS = {"main": None}
REFLOG = []
NEXT = [1]


def commit(ref, message, changes):
    parent = REFS.get(ref)
    snapshot = dict(SNAPSHOTS[parent]) if parent else {}
    snapshot.update(changes)
    cid = f"c{NEXT[0]}"
    NEXT[0] += 1
    SNAPSHOTS[cid] = snapshot
    PARENTS[cid] = (parent,) if parent else ()
    REFS[ref] = cid
    REFLOG.append((ref, parent, cid, message))
    return cid


def branch(name, start="main"):
    REFS[name] = REFS[start]


def ancestors(cid):
    seen, stack = set(), [cid]
    while stack:
        node = stack.pop()
        if node and node not in seen:
            seen.add(node)
            stack.extend(PARENTS[node])
    return seen


def merge_base(a, b):
    common = ancestors(a) & ancestors(b)
    return max(common, key=lambda cid: int(cid[1:])) if common else None


def three_way(base, ours, theirs):
    merged, conflicts = dict(ours), []
    for path in set(base) | set(ours) | set(theirs):
        b, o, t = base.get(path), ours.get(path), theirs.get(path)
        if o == t:
            if o is None:
                merged.pop(path, None)
        elif o == b:
            if t is None:
                merged.pop(path, None)
            else:
                merged[path] = t
        elif t != b:
            conflicts.append(path)
    return merged, conflicts


def merge(ref, other):
    ours, theirs = REFS[ref], REFS[other]
    base = merge_base(ours, theirs)
    if base == ours:
        REFS[ref] = theirs
        REFLOG.append((ref, ours, theirs, f"merge {other}: fast-forward"))
        return "fast-forward"
    merged, conflicts = three_way(SNAPSHOTS[base], SNAPSHOTS[ours], SNAPSHOTS[theirs])
    cid = f"c{NEXT[0]}"
    NEXT[0] += 1
    SNAPSHOTS[cid] = merged
    PARENTS[cid] = (ours, theirs)
    REFS[ref] = cid
    REFLOG.append((ref, ours, cid, f"merge {other}"))
    return f"merge commit {cid}, conflicts={conflicts}"


commit("main", "init", {"app.py": "v1", "README.md": "hello"})
commit("main", "add tests", {"tests.py": "test v1"})
print("c2 snapshot:", SNAPSHOTS["c2"])

branch("feature")
commit("feature", "search", {"search.py": "v1"})
print("first merge:", merge("main", "feature"))
print("same commit:", REFS["main"] == REFS["feature"])

commit("main", "hotfix", {"app.py": "v2"})
commit("feature", "ranking", {"search.py": "v2"})
print("second merge:", merge("main", "feature"))
print("merge parents:", PARENTS[REFS["main"]])
print("merged snapshot:", SNAPSHOTS[REFS["main"]])

tip = REFS["main"]
REFLOG.append(("main", tip, PARENTS[tip][0], "reset --hard HEAD~1"))
REFS["main"] = PARENTS[tip][0]
print("after reset:", REFS["main"], SNAPSHOTS[REFS["main"]])
lost = [entry for entry in REFLOG if entry[0] == "main" and entry[2] == tip][-1]
print("reflog finds:", lost[2], SNAPSHOTS[lost[2]])''',
        "line_notes": [
            "SNAPSHOTS stores a full file map per commit: 'commits are snapshots' made literal.",
            "PARENTS is the DAG edge list; ancestors() walks it and merge_base() intersects two ancestor sets.",
            "max by commit number is a toy 'best common ancestor': real Git handles criss-cross histories.",
            "merge() fast-forwards when the base is ours; otherwise it creates a two-parent commit.",
            "three_way() compares base/ours/theirs per path: one-sided changes apply, both-changed is a conflict.",
            "REFLOG is the append-only history of ref moves - the reason a reset is recoverable.",
            "Branch pointers live in REFS: deleting a pointer never touches SNAPSHOTS.",
        ],
        "expected_output": """c2 snapshot: {'app.py': 'v1', 'README.md': 'hello', 'tests.py': 'test v1'}
first merge: fast-forward
same commit: True
second merge: merge commit c6, conflicts=[]
merge parents: ('c4', 'c5')
merged snapshot: {'app.py': 'v2', 'README.md': 'hello', 'tests.py': 'test v1', 'search.py': 'v2'}
after reset: c4 {'app.py': 'v2', 'README.md': 'hello', 'tests.py': 'test v1', 'search.py': 'v1'}
reflog finds: c6 {'app.py': 'v2', 'README.md': 'hello', 'tests.py': 'test v1', 'search.py': 'v2'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "You committed to the wrong branch, or a reset/rebase made work disappear. "
            "Commits are immutable and the reflog records every tip, so diagnose before "
            "redoing anything: `git status`, `git log --oneline --graph --all`, "
            "`git reflog`. Recover the lost tip with `git branch rescue <sha>` (safe) or "
            "`git reset --hard <sha>` (if you are sure), then re-apply the intended change. "
            "For a merge conflict: `git diff` shows the conflicted hunks, resolve the "
            "markers, `git add` the file and `git merge --continue`; `git merge --abort` if "
            "you are unsure. If you already rewrote a pushed branch, do not force-push a "
            "shared branch - coordinate, or publish a new commit. The rule: moving "
            "pointers is reversible; rewriting shared history is not."
        ),
        "followups": [
            {
                "q": "Does Git store diffs or snapshots?",
                "a": "Snapshots: each commit references a full tree. Unchanged files are shared by content hash, so storage behaves diff-like without history being diffs. That is why checkout is fast and commits are immutable.",
            },
            {
                "q": "Merge or rebase - when?",
                "a": "Rebase local, unpushed work to keep history linear; merge shared branches to preserve what happened. Never rebase a branch others have pulled - their commits would be based on ids that no longer exist.",
            },
            {
                "q": "What happens to 'lost' commits after a reset?",
                "a": "They stay in the object database, reachable through the reflog until garbage collection. `git reflog` finds the old tip and `git branch rescue <sha>` makes it reachable again.",
            },
            {
                "q": "What is a fast-forward?",
                "a": "A merge where the target branch is an ancestor of the source, so no new commit is needed - the pointer simply moves forward. It records no merge, which is why some teams use --no-ff to keep the branch topology.",
            },
            {
                "q": "Why is force-push dangerous?",
                "a": "It overwrites the remote pointer. Commits other people based work on become unreachable and their next push is rejected or their work is lost. --force-with-lease at least checks that the remote has not moved since your fetch.",
            },
        ],
        "spoken_answer": (
            "Git is a content-addressed object store plus refs. A commit is an immutable "
            "snapshot of the tree with parent links, and a branch is just a pointer to a "
            "commit. The working tree goes through the index into a commit, and HEAD says "
            "where the next one attaches. Merging finds the common ancestor: if it is the "
            "target tip, the pointer fast-forwards; otherwise Git does a three-way merge "
            "and records two parents, possibly with conflicts. Rebase rewrites commits onto "
            "a new base, which is why it is for local branches only. Reset moves a pointer - "
            "the commits survive in the reflog, so recovery is `git reflog` plus a branch. "
            "GitHub adds review and CI on top; the Git rules still decide what is safe."
        ),
        "project_drill": [
            {
                "q": ".gitignore here excludes .env, *.db, /data/* and .venv/. Why each?",
                "a": "Secrets (environment file), local mutable state (SQLite databases and data), and generated environments (venv). None is source: committing them leaks credentials or bloats history. .env.example is kept as the template.",
            },
            {
                "q": "The repo is on feature/combined-agent, not main. Why is a branch pointer the right mental model?",
                "a": "The branch is a name pointing at a commit; the working tree is checked out from it. Switching moves the pointer and updates files - the repository is not copied per branch. The same commits are reachable from both refs until they diverge.",
            },
            {
                "q": "The recent commits read 'feat: wave 8 - 30 more full deep blueprints (211 total)'. What makes them good commits?",
                "a": "One coherent content batch per commit, with a message that says what and how much. They are reviewable, revertible and bisectable - the atomic-commit rule from the lesson.",
            },
            {
                "q": "If a bad reset dropped your last commit in this repo, what would you type?",
                "a": "`git reflog` to find the old tip, then `git branch rescue <sha>` (or `git reset --hard <sha>` once confirmed). The objects are still there; redoing the work is the wrong first move.",
            },
            {
                "q": "What does `git push origin feature/combined-agent` transfer, and why is origin not a backup of the working tree?",
                "a": "It sends the missing objects and updates the remote branch ref. origin holds commits and refs, not the working tree, index, stash or untracked files - so it is a collaboration copy, not a backup of everything.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then make both branches edit README.md differently "
            "and watch the conflict list. Then repeat the reset and recover the commit from "
            "the reflog by hand."
        ),
        "common_errors": [
            "Committing secrets or generated files",
            "Force-pushing a shared branch",
            "Rebasing a branch others use",
            "One giant commit that does not run",
            "Panicking after a reset instead of reading the reflog",
            "Resolving a conflict by deleting the other side blindly",
            "Staging everything with `git add .` without reading the diff",
        ],
        "modifications": [
            "Add a staged index between the working tree and commit, and print status-style states (modified/staged/untracked).",
            "Make three_way insert conflict markers and require an explicit resolution commit.",
            "Add rebase() that replays commits onto a new base and prints the new ids.",
            "Add a GitHub Actions workflow running pytest, and explain what it needs: checkout, Python setup and a pip cache keyed on requirements.txt.",
        ],
        "challenge": (
            "Reconstruct a small repository's history from a table of snapshots, then "
            "answer: which tip is recoverable after a bad reset, and what is the minimal "
            "set of refs you would keep to lose nothing?"
        ),
        "interview": [
            {
                "q": "Merge or rebase - when, and why never on shared branches?",
                "company": "Amazon",
                "evidence": "COMMON PATTERN",
            },
            {
                "q": "How do you recover a commit after a bad reset?",
                "company": "Microsoft",
                "evidence": "COMMON PATTERN",
            },
            {
                "q": "What does `git reset --hard` actually do?",
                "company": "Infosys",
                "evidence": "COMMON PATTERN",
            },
        ],
    },
}
