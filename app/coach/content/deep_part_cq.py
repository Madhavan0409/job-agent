"""Deep-topic blueprints, batch CQ: JavaScript testing and npm, Go modules,
testing, HTTP and memory.

Six full-depth entries for curriculum topics that had none: ``js-testing``,
``js-npm``, ``go-modules``, ``go-testing``, ``go-http`` and ``go-memory``.
Each follows the hand-written format - the mechanism, real trade-offs, a
runnable pure-Python analogue with its exact output, a debugging case, five
answered follow-ups, a spoken answer and a project drill grounded in this
repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "js-testing": {
        "depth": "full",
        "intro": (
            "In one sentence: a good test asserts observable behaviour through a stable interface, "
            "in isolation, and fails for exactly one reason. This lesson goes past 'write tests': "
            "where to mock, why shared state makes a suite order-dependent, how to kill a flaky "
            "async assertion, and a runnable harness that shows a test passing alone and failing "
            "in the suite."
        ),
        "what": (
            "JavaScript testing means running code under a test runner (Jest, Vitest, node:test, "
            "Mocha) and asserting on what it does: returned values, rendered text, emitted events "
            "and calls at the network boundary. Unit tests isolate one behaviour; integration "
            "tests exercise the wiring - router, store, HTTP handler - together."
        ),
        "why": (
            "Tests are the only cheap way to change code without fear: they catch regressions "
            "before users do, document expected behaviour, and make refactoring safe. But a suite "
            "that asserts internals resists refactoring, and a flaky suite trains people to ignore "
            "red - which is worse than no suite. The skill is writing tests that fail only when "
            "behaviour is actually broken."
        ),
        "where": [
            "A form submit handler: validation, one POST, success and error text",
            "A React or plain-DOM component queried by role and text",
            "An async assertion after a debounce or a promise",
            "An API client tested against a fixture at the fetch boundary",
            "CI, where a flaky test blocks every pull request",
            "A regression test added after a production bug",
        ],
        "how": [
            "Arrange: build the smallest input and a fake of the boundary (fetch, clock, storage).",
            "Act: call one public function, or fire one user event - not three things at once.",
            "Assert: check the observable result - return value, visible text, one boundary call.",
            "Isolate: a fresh fixture per test, no module-level mutable state, no order dependence.",
            "Control time: fake timers advance explicitly instead of sleeping for 100 ms.",
            "Mock at the edge: replace the network, not your own modules, so the wiring stays real.",
            "Name the behaviour, not the function: 'shows an error for an invalid email'.",
            "Reproduce failures alone and in the full suite before changing anything.",
        ],
        "tradeoffs": [
            "Unit vs integration: units are fast and precise, integration catches the wiring bugs units fake away.",
            "Mock the boundary vs mock everything: boundary mocks keep most code real; internal mocks couple tests to structure.",
            "Snapshot vs explicit assertion: snapshots are cheap to write but assert 'unchanged', not 'correct'.",
            "Fake timers vs real waits: fake timers are deterministic but need care with promises that resolve on timers.",
            "Coverage vs confidence: 100% line coverage can still miss every wrong branch.",
            "Many small tests vs fewer end-to-end: the pyramid - many fast units, fewer integration, a few e2e.",
        ],
        "architecture": [
            "runner -> per-test fixture (fresh state, fake network, fake clock) -> arrange -> act -> assert -> teardown",
            "unit: one module, collaborators replaced at the edge",
            "integration: real router/store/handler, only external services faked",
            "e2e: real browser, real server, few and slow",
            "CI: run the whole suite, fail on order-dependent tests by shuffling the order",
        ],
        "worked_example": (
            "A signup form. The bad test asserts that `validate()` called `fetch` once with the "
            "exact options object - it breaks when you rename an internal function or add a header. "
            "The behaviour test types an invalid email and asserts the visible message, then types "
            "a valid one and asserts 'Welcome!' plus exactly one POST to /api/users. It survives a "
            "refactor because it only touches what a user or the server can observe. The flaky test "
            "is a different story: it awaits 100 ms with a real timer, which passes on a laptop and "
            "fails on a loaded CI box. The fix is not a longer sleep - it is advancing a fake clock "
            "or awaiting the promise the code already returns."
        ),
        "skeleton": """# A tiny Jest-shaped harness: fill in the runner and the tests.

class FakeApi:
    # TODO: record calls and return canned responses
    ...

def submit(api, email):
    # TODO: validate, call the API once, map the response to a message
    ...

shared_log = []

def test_shared_log_starts_empty():
    # TODO: this passes alone and fails on the second run
    ...

def run(tests):
    # TODO: run each test, print PASS/FAIL, return (passed, failed)
    ...
""",
        "implementation": """# A tiny Jest-shaped harness in Python: behaviour tests, a fake network
# boundary, and the shared state that makes a suite order-dependent.

class FakeApi:
    def __init__(self, responses):
        self.responses = dict(responses)
        self.calls = []

    def post(self, path, payload):
        self.calls.append((path, payload))
        return self.responses.get(path, {"status": 404, "body": "missing"})


def submit(api, email):
    if "@" not in email:
        return "Please enter a valid email"
    response = api.post("/api/users", {"email": email})
    if response["status"] != 201:
        return "Signup failed, try again"
    return "Welcome!"


shared_log = []


def test_invalid_email_never_calls_the_network():
    api = FakeApi({})
    assert submit(api, "not-an-email") == "Please enter a valid email"
    assert api.calls == []


def test_success_posts_once():
    api = FakeApi({"/api/users": {"status": 201, "body": "ok"}})
    assert submit(api, "ada@example.com") == "Welcome!"
    assert len(api.calls) == 1


def test_server_error_is_shown():
    api = FakeApi({"/api/users": {"status": 500, "body": "boom"}})
    assert submit(api, "ada@example.com") == "Signup failed, try again"


def test_shared_log_starts_empty():
    shared_log.append("ran")
    assert shared_log == ["ran"], f"expected fresh state, got {shared_log}"


TESTS = [
    ("invalid email never calls the network", test_invalid_email_never_calls_the_network),
    ("success posts once", test_success_posts_once),
    ("server error is shown", test_server_error_is_shown),
    ("shared log starts empty", test_shared_log_starts_empty),
]


def run(tests):
    passed = failed = 0
    for name, fn in tests:
        try:
            fn()
        except AssertionError as error:
            failed += 1
            print(f"FAIL {name}: {error}")
        else:
            passed += 1
            print(f"PASS {name}")
    return passed, failed


print("run 1")
print(run(TESTS))
print("run 2: same suite, same process, no reset")
print(run(TESTS))


def with_fresh_state(fn):
    def wrapped():
        shared_log.clear()
        return fn()
    return wrapped


print("run 3: reset before each test")
print(run([(name, with_fresh_state(fn)) for name, fn in TESTS]))""",
        "line_notes": [
            "FakeApi is the boundary: tests control the network without mocking submit itself.",
            "calls records interactions so a test can assert one POST, not the internal steps.",
            "Each test builds its own FakeApi - no state is shared between the first three.",
            "shared_log is module-level, which is exactly why it leaks between runs.",
            "The third run wraps every test in a reset, the equivalent of beforeEach.",
        ],
        "expected_output": """run 1
PASS invalid email never calls the network
PASS success posts once
PASS server error is shown
PASS shared log starts empty
(4, 0)
run 2: same suite, same process, no reset
PASS invalid email never calls the network
PASS success posts once
PASS server error is shown
FAIL shared log starts empty: expected fresh state, got ['ran', 'ran']
(3, 1)
run 3: reset before each test
PASS invalid email never calls the network
PASS success posts once
PASS server error is shown
PASS shared log starts empty
(4, 0)
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A debounced search test passes locally and fails in CI. First reproduce it: run the "
            "single test alone, then the whole file, then the file twice - order dependence shows up "
            "immediately. Print timestamps around the assertion and check three usual causes: a real "
            "sleep racing a timer, a mock or module-level array not reset between tests, or a promise "
            "the test never awaits. The fix is to make time explicit (fake timers advanced by the "
            "test), reset state in beforeEach, and await the promise the code returns. Do not raise "
            "the timeout and do not add retries: both hide the bug and slow the suite. After the fix, "
            "shuffle the test order and run it ten times to prove it is stable."
        ),
        "followups": [
            {
                "q": "Why query by role and text instead of CSS class names?",
                "a": "Because a class name is an implementation detail: renaming it or moving to a different element breaks the test although the user sees the same thing. Role and text are what a user (and an accessibility tool) perceives, so the test survives refactors and fails when the interface actually changes.",
            },
            {
                "q": "Why mock at the network boundary instead of mocking your own modules?",
                "a": "A boundary mock replaces only fetch or the API client, so validation, state updates and rendering all run for real - the wiring is under test. Mocking your own modules means the test passes even when the wiring between them is broken, and every refactor breaks the mock.",
            },
            {
                "q": "What makes a test flaky, and what do you do about it?",
                "a": "Non-determinism: real time, shared state, order dependence, network, or unawaited async work. Reproduce it (alone vs suite, repeated runs), find the source, and remove it - fake timers, fresh fixtures, await the right promise. Retries and longer sleeps hide the problem and erode trust in the suite.",
            },
            {
                "q": "When are snapshot tests useful?",
                "a": "For stable, serialisable output that is tedious to assert piece by piece: rendered markup, error payloads, formatter output. They detect change, not correctness - every diff must be reviewed - and they should stay small, or a single unrelated change produces a huge unreadable diff.",
            },
            {
                "q": "Where do you draw the line between a unit and an integration test?",
                "a": "A unit tests one behaviour with its collaborators replaced; an integration test exercises the real wiring - router, database, HTTP handler - and fakes only the outside world. Put each risk at the lowest level that can catch it: pure logic in units, serialisation, routing and persistence in integration tests, and a handful of end-to-end flows.",
            },
        ],
        "spoken_answer": (
            "A test should assert behaviour through a stable interface: what the user sees or what "
            "leaves the process, not which internal function ran. I mock at the network boundary so "
            "the rest of the code stays real, and I give every test a fresh fixture because shared "
            "mutable state is what turns a suite order-dependent and flaky. For async code I use "
            "fake timers and always await the promise the code returns; a flaky test is a bug report "
            "about my test or my code, not noise to retry. I keep the pyramid in mind - many fast "
            "units, fewer integration tests, a few end-to-end - and I would rather have a small suite "
            "I trust than high coverage I ignore."
        ),
        "project_drill": [
            {
                "q": "app/api/static/app.js copies [data-copy] text and shows 'Copied' for 1.2 seconds. How would you test that without flakiness?",
                "a": "Fire a click on the element, assert the visible text became 'Copied', then advance fake timers by 1200 ms and assert the original text is back. Never sleep 1.2 s in a test. The handler in app/api/static/app.js uses setTimeout(..., 1200), so fake timers are exactly the control you need.",
            },
            {
                "q": "app/coach/static/coach.js toggles the 'low' class when the countdown drops below 120 seconds. Which cases would you write?",
                "a": "The boundaries: 121 seconds (no class), 120 (no class, because the check is remaining < 120), 119 (class added), and 0 (shows 00:00 and stops). Set data-countdown and advance the fake clock tick by tick. Testing exactly the boundary is what catches an off-by-one that a happy-path test misses.",
            },
            {
                "q": "tests/conftest.py has an autouse clean_db fixture that drops and recreates every table per test. What is the JavaScript equivalent?",
                "a": "A beforeEach that resets the database, the mocks and any module state - the same isolation that makes the shared_log failure in the lesson disappear. The Python suite enforces it globally with an autouse fixture; in Jest or Vitest you would do it in a setup file so no test can forget.",
            },
            {
                "q": "The beforeunload guard in app/coach/static/coach.js only warns when the answer box is dirty and non-empty. How is that a behaviour test?",
                "a": "You drive it through events: type into the textarea, dispatch beforeunload and assert preventDefault was called; then submit the form and assert it is not called afterwards. No internal variable is inspected, so the test still passes if the guard is rewritten.",
            },
            {
                "q": "There is no package.json or JS test runner in this repo, only playwright==1.65.2 in requirements.txt. What does that tell you?",
                "a": "The JavaScript here is progressive enhancement served as static files, tested through the browser rather than a unit runner - Playwright can click the real page and assert the same behaviour. The honest limitation is that unit-level JS tests of these handlers do not exist, so a js-testing lab should say that out loud instead of pretending the suite covers them.",
            },
        ],
        "exercise": (
            "Small step: run the harness and explain why the shared-log test passes in run 1 and "
            "fails in run 2. Then give the test its own fixture (a fresh list) instead of clearing a "
            "global, and finally add one test proving submit posts the trimmed email exactly once."
        ),
        "common_errors": [
            "Asserting that an internal function was called instead of what the user sees",
            "Sharing mocks or module-level state between tests without resetting",
            "Sleeping for real time instead of controlling the clock",
            "Using a snapshot as the only assertion for a whole component",
            "Retrying a flaky test until it passes",
        ],
        "modifications": [
            "Make submit trim the email, then add a failing test first and fix it.",
            "Assert the exact payload FakeApi received, not just the number of calls.",
            "Add a timeout case: FakeApi raises, and the UI should show a retry message.",
            "Run the suite twice in one process and watch the shared-state failure.",
        ],
        "challenge": (
            "Refactor submit into validate() and request() without touching the tests. If the "
            "tests still pass, they were behaviour tests; if they break, explain which assertion "
            "was reaching into the implementation."
        ),
        "interview": [
            {"q": "How do you decide what to mock in a frontend test?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A test is flaky - walk me through your debugging.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Unit, integration, end-to-end: what goes where?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-npm": {
        "depth": "full",
        "intro": (
            "In one sentence: package.json declares intent as version ranges, the lockfile records "
            "the exact resolution, and npm ci installs that record byte for byte. This lesson shows "
            "the resolver, why two installs of the same manifest can differ, what a transitive "
            "dependency really is, and how to audit a tree you never wrote."
        ),
        "what": (
            "npm is the Node package manager: it resolves a dependency graph from the registry, "
            "writes it to node_modules, and runs lifecycle scripts. package.json is the manifest "
            "(ranges, scripts, dependency categories); package-lock.json is the resolved tree with "
            "versions, URLs and integrity hashes."
        ),
        "why": (
            "Almost every Node project is more transitive code than own code. Reproducibility - the "
            "same install on a laptop, CI and production - is what makes a bug reproducible at all. "
            "And because installed packages run with your privileges in install scripts and at "
            "runtime, dependency choices are security decisions, not just convenience."
        ),
        "where": [
            "CI: npm ci instead of npm install",
            "Onboarding a new developer: one lockfile, one tree",
            "Auditing a transitive package you never named",
            "Splitting runtime dependencies from build tooling",
            "Upgrading one package without breaking three others",
            "Docker builds, where a stale lockfile changes the image",
        ],
        "how": [
            "package.json declares ranges: ^1.2.3 means >=1.2.3 <2.0.0, ~1.2.3 means <1.3.0, exact pins one.",
            "npm resolves each range against the registry and writes the chosen versions to the lockfile.",
            "It walks transitive dependencies, hoisting compatible versions and nesting incompatible ones.",
            "npm install may update the lockfile; npm ci refuses to, deletes node_modules and installs exactly.",
            "Dependencies run in production; devDependencies (test runners, bundlers) are omitted with --omit=dev.",
            "Every entry carries an integrity hash, so a tampered tarball fails installation.",
            "npm audit checks the tree against advisories; npm outdated shows what a range is holding back.",
            "Fewer, maintained dependencies mean a smaller tree to trust and upgrade.",
        ],
        "tradeoffs": [
            "Ranges vs pins: ranges get security patches automatically, pins are reproducible only with a lockfile.",
            "Update cadence: frequent small upgrades are cheap to debug; rare big jumps are not.",
            "Dedupe vs correctness: hoisting one version saves disk, but a nested copy is required when ranges conflict.",
            "Few dependencies vs reinventing: a tiny maintained package often beats homegrown code, until it is abandoned.",
            "Audit noise vs risk: every advisory flagged is not exploitable, but ignoring the list is not triage.",
            "Install scripts vs security: some packages need postinstall builds; that hook is also an attack vector.",
        ],
        "architecture": [
            "package.json: ranges, scripts, dependencies vs devDependencies",
            "registry: metadata per version plus tarballs with integrity hashes",
            "resolver: ranges -> concrete versions -> a tree (hoisted and nested)",
            "package-lock.json: the resolved tree, the source of reproducible installs",
            "node_modules: the materialised tree the runtime resolves from",
            "npm ci: lockfile -> node_modules, never the other way around",
        ],
        "worked_example": (
            "The manifest says tiny-log ^1.0.0. Today the registry has 1.0.0, 1.2.0 and 1.3.0, so a "
            "fresh install picks 1.3.0. Tomorrow 1.4.0 is published - same manifest, different tree, "
            "and a bug that only appears on the machine that installed after the release. The "
            "lockfile records 1.3.0, so npm ci reproduces the old tree exactly. Meanwhile tiny-log "
            "itself needs tiny-date ^0.9.0: if the app already resolved a compatible 0.9.1, npm "
            "hoists one copy; if the app pinned 1.0.0, tiny-log gets its own nested 0.9.1. Same "
            "package, two directories."
        ),
        "skeleton": """# A tiny resolver: fill in satisfies(), resolve() and the lockfile path.

REGISTRY = {"tiny-log": ["1.0.0", "1.2.0", "1.3.0", "2.0.0"]}
MANIFEST = {"tiny-log": "^1.0.0"}

def satisfies(version, rng):
    # TODO: exact, ~ and ^ (remember: for 0.x the minor is the breaking digit)
    ...

def best(name, rng):
    # TODO: highest matching version
    ...

def resolve(manifest, locked=None):
    # TODO: locked versions win; otherwise resolve the range
    ...
""",
        "implementation": """# A tiny resolver: package.json declares ranges, the lockfile pins the answer.

REGISTRY = {
    "tiny-log": ["1.0.0", "1.2.0", "1.3.0", "2.0.0"],
    "tiny-date": ["0.9.0", "0.9.1", "1.0.0"],
}
MANIFEST = {"tiny-log": "^1.0.0", "tiny-date": "~0.9.0"}
DEPS = {"tiny-log": {"tiny-date": "^0.9.0"}}


def parse(version):
    return tuple(int(part) for part in version.split("."))


def satisfies(version, rng):
    current = parse(version)
    if rng.startswith("^"):
        base = parse(rng[1:])
        if base[0] > 0:
            return current >= base and current[0] == base[0]
        if base[1] > 0:
            return current >= base and current[:2] == base[:2]
        return current == base
    if rng.startswith("~"):
        base = parse(rng[1:])
        return current >= base and current[:2] == base[:2]
    return current == parse(rng)


def best(name, rng, registry):
    matching = [v for v in registry[name] if satisfies(v, rng)]
    return max(matching, key=parse)


def resolve(manifest, registry, locked=None):
    tree = {}
    for name, rng in manifest.items():
        tree[name] = locked[name] if locked and name in locked else best(name, rng, registry)
    for name in list(tree):
        for dep, rng in DEPS.get(name, {}).items():
            wanted = best(dep, rng, registry)
            if dep in tree and parse(tree[dep]) >= parse(wanted):
                print(f"dedupe: {dep}@{tree[dep]} satisfies both the app and {name}")
            else:
                tree[f"{name}>{dep}"] = wanted
                print(f"nested: {name} needs {dep}@{wanted}, app has {tree.get(dep)}")
    return tree


print("manifest:", MANIFEST)
print("install 1:", resolve(MANIFEST, REGISTRY))
REGISTRY["tiny-log"].append("1.4.0")
print("install 2, after a new patch release:", resolve(MANIFEST, REGISTRY))
LOCKFILE = {"tiny-log": "1.3.0", "tiny-date": "0.9.1"}
print("npm ci with the lockfile:", resolve(MANIFEST, REGISTRY, LOCKFILE))
print("same answer every time:", resolve(MANIFEST, REGISTRY, LOCKFILE) == resolve(MANIFEST, REGISTRY, LOCKFILE))
print("^1.0.0 accepts:", [v for v in REGISTRY["tiny-log"] if satisfies(v, "^1.0.0")])
print("^0.9.0 accepts:", [v for v in REGISTRY["tiny-date"] if satisfies(v, "^0.9.0")])
print("~0.9.0 accepts:", [v for v in REGISTRY["tiny-date"] if satisfies(v, "~0.9.0")])""",
        "line_notes": [
            "satisfies encodes semver: caret keeps the leftmost non-zero digit, tilde keeps the minor.",
            "best picks the highest matching version - the resolver's only real choice.",
            "locked versions short-circuit resolution: that is all npm ci does.",
            "DEPS makes the tree transitive: tiny-log's needs are resolved too, not just the app's.",
            "The dedupe branch mirrors hoisting; the nested branch mirrors a second copy in node_modules.",
        ],
        "expected_output": """manifest: {'tiny-log': '^1.0.0', 'tiny-date': '~0.9.0'}
dedupe: tiny-date@0.9.1 satisfies both the app and tiny-log
install 1: {'tiny-log': '1.3.0', 'tiny-date': '0.9.1'}
dedupe: tiny-date@0.9.1 satisfies both the app and tiny-log
install 2, after a new patch release: {'tiny-log': '1.4.0', 'tiny-date': '0.9.1'}
dedupe: tiny-date@0.9.1 satisfies both the app and tiny-log
npm ci with the lockfile: {'tiny-log': '1.3.0', 'tiny-date': '0.9.1'}
dedupe: tiny-date@0.9.1 satisfies both the app and tiny-log
dedupe: tiny-date@0.9.1 satisfies both the app and tiny-log
same answer every time: True
^1.0.0 accepts: ['1.0.0', '1.2.0', '1.3.0', '1.4.0']
^0.9.0 accepts: ['0.9.0', '0.9.1']
~0.9.0 accepts: ['0.9.0', '0.9.1']
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "'Works on my machine': the app passes locally and fails in CI with a weird error from a "
            "package nobody upgraded. First compare trees, not guesses: npm ls <package> locally and in "
            "CI, then diff package-lock.json against the branch. The usual cause is that the lockfile "
            "was gitignored or regenerated by npm install, so CI resolved the same ranges to newer "
            "versions. Check the range that allowed it, and whether a transitive dependency moved. "
            "Fix by committing the lockfile and switching CI to npm ci; if a specific version is "
            "required, pin it deliberately. Never 'fix' it by deleting the lockfile - that makes every "
            "machine different on purpose."
        ),
        "followups": [
            {
                "q": "What is the difference between npm install and npm ci?",
                "a": "npm install resolves ranges and may rewrite the lockfile. npm ci requires an existing lockfile, deletes node_modules, installs exactly what the lockfile says, and fails if package.json and the lockfile disagree. That is why CI and Docker use ci: the install is a function of committed files, not of today's registry.",
            },
            {
                "q": "What exactly does ^1.2.3 allow, and what changes for 0.x?",
                "a": "Caret allows any version that does not change the leftmost non-zero digit: ^1.2.3 is >=1.2.3 <2.0.0. For 0.x the convention is that the minor is the breaking digit, so ^0.2.3 is >=0.2.3 <0.3.0 and ^0.0.3 is just 0.0.3. Tilde is narrower: ~1.2.3 is <1.3.0.",
            },
            {
                "q": "Why is a transitive dependency part of your attack surface?",
                "a": "It executes in your process and in install scripts with your permissions, and you usually did not choose or review it. A compromised or abandoned package three levels down can read your environment, exfiltrate data or break the build. Mitigations: fewer dependencies, lockfile plus integrity hashes, audit, and review before upgrades.",
            },
            {
                "q": "Should you pin exact versions everywhere instead of using ranges?",
                "a": "No: exact versions in the manifest stop security patches from flowing in, and the lockfile already gives reproducibility. Use ranges for intent, commit the lockfile for determinism, and pin an exact version only when a known-good or known-bad release forces it.",
            },
            {
                "q": "How do you upgrade a dependency safely?",
                "a": "Update one package at a time, read its changelog and the lockfile diff, run the full test suite, then commit the manifest and the lockfile together. Use npm outdated to find what is stale and npm audit for advisories; if something breaks, bisect within the package's own changelog rather than reverting everything.",
            },
        ],
        "spoken_answer": (
            "package.json is intent - ranges like ^1.2.3 - and package-lock.json is the resolved "
            "tree with exact versions and integrity hashes. npm install may re-resolve and rewrite "
            "the lock; npm ci installs exactly the lock, so CI and production are reproducible. "
            "Dependencies are the runtime tree, devDependencies the tooling, and the transitive tree "
            "is usually bigger than both - which makes it the real attack surface. So I commit the "
            "lockfile, use ci in automation, audit and prune the tree, and treat every added package "
            "as code I am shipping."
        ),
        "project_drill": [
            {
                "q": "This repo has no package.json and no node_modules, and app/api/static/app.js calls itself 'dependency-free'. Why is that the strongest form of dependency hygiene?",
                "a": "With no installed packages there is no transitive tree to audit, no lockfile to drift and no install script to trust - the whole supply-chain category disappears. It also means the JS is served as static files by FastAPI (mounted in app/api/main.py), so nothing has to be built at deploy time.",
            },
            {
                "q": "requirements.txt pins fastapi==0.162.0 but says PyYAML>=6.0.2. What is the npm analogy?",
                "a": "The exact pins are like a lockfile entry - reproducible - while PyYAML>=6.0.2 is a package.json range that resolves to whatever is installed. On the Python side there is no separate lockfile, so the range is a real reproducibility hole; npm separates the two files precisely to avoid mixing intent and resolution.",
            },
            {
                "q": "app/api/static/sw.js caches /static/app.js under CACHE = 'job-agent-shell-v1'. What goes wrong if app.js changes and the cache name does not?",
                "a": "The service worker keeps serving the cached old app.js - the browser equivalent of installing from a stale lockfile. Bumping the cache name is the invalidation step, exactly like updating the lockfile when the resolved tree changes. The fetch handler only caches same-origin /static/ GETs, so HTML and API responses are never stale in this way.",
            },
            {
                "q": "playwright is in requirements.txt although the dashboard does not need it at runtime. How is that like a devDependency?",
                "a": "It is tooling for tests and screenshots, not part of serving the app - the npm equivalent would be a devDependency omitted in production with --omit=dev. Keeping it in one requirements file is simpler but means production installs the extra dependency; separating runtime and tooling is the hygiene improvement.",
            },
            {
                "q": "There is no lockfile for the Python side. If you had to add one, what would it pin?",
                "a": "Every transitive package with its exact version and a hash - the same content as package-lock.json: the resolved tree, not the ranges. pip-tools' compiled requirements or uv.lock are the common choices; the key discipline is that deploys install the lock, not the manifest.",
            },
        ],
        "exercise": (
            "Small step: run the resolver, then change MANIFEST to 'tiny-log': '~1.0.0' and predict "
            "the install before running. Finally add a 1.5.0 release to the registry and prove that "
            "the lockfile install does not move."
        ),
        "common_errors": [
            "Committing package.json but not the lockfile",
            "Running npm install in CI instead of npm ci",
            "Assuming a transitive dependency is someone else's problem",
            "Deleting the lockfile to resolve a conflict",
            "Installing devDependencies in production images",
        ],
        "modifications": [
            "Add a 0.x package and confirm ^0.9.0 rejects 1.0.0 but accepts 0.9.1.",
            "Make the app pin tiny-date to 1.0.0 and watch tiny-log get a nested 0.9.1.",
            "Add an integrity check: hash a fake tarball and reject a mismatched lockfile entry.",
        ],
        "challenge": (
            "Reproduce a 'works on my machine' in the toy resolver: two installs from the same "
            "manifest, different trees, then prove npm ci gives one answer. Write the one-paragraph "
            "incident note you would post."
        ),
        "interview": [
            {"q": "Explain package.json vs package-lock.json and why CI uses npm ci.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you assess the risk of a transitive dependency?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does ^ mean, and when has it bitten you?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-modules": {
        "depth": "full",
        "intro": (
            "In one sentence: go.mod declares the module path and the minimum version of each "
            "dependency, and the go command builds with the maximum of those minimums - while "
            "go.sum verifies the bytes it downloads. This lesson shows minimal version selection, "
            "checksum verification and semantic import versioning with a runnable model."
        ),
        "what": (
            "A Go module is a set of packages versioned and released together, identified by its "
            "module path. go.mod records that path, the Go version and require directives; go.sum "
            "records content hashes; the build list is the concrete set of module versions a build "
            "uses, computed from the module graph."
        ),
        "why": (
            "Modules make builds reproducible and imports unambiguous: any Go project can be built "
            "from its go.mod and go.sum alone, without a vendor directory or a global GOPATH. The "
            "design choices matter in interviews because they differ from npm: minimums instead of "
            "ranges, no diamond conflicts, and checksums instead of a lockfile."
        ),
        "where": [
            "Any Go project: go mod init, go.mod, go.sum",
            "Upgrading one dependency safely with go get",
            "A private module reached through GOPRIVATE",
            "Vendored builds in CI or air-gapped environments",
            "Publishing a v2 library at /v2",
            "Debugging 'missing go.sum entry' after a dependency change",
        ],
        "how": [
            "go mod init example.com/app writes the module path into go.mod.",
            "Each import resolves to a module; go mod tidy adds the require and removes unused ones.",
            "A require is a minimum, not a pin: the module may be upgraded by anything in the graph.",
            "Minimal version selection takes the highest required version of each module - the build list.",
            "Downloaded modules are hashed and compared with go.sum (and the checksum database).",
            "v2+ releases must live at a path ending /v2: the import path is the module identity.",
            "go mod vendor copies the build list into vendor/ for a hermetic build.",
            "GOPRIVATE marks modules that skip the proxy and checksum database.",
        ],
        "tradeoffs": [
            "Minimums vs pins: MVS is reproducible from go.mod and lets one high requirement lift everyone, but you may silently build an old version.",
            "go.sum noise vs integrity: two hash lines per module is churn, but it detects tampering and is committed for libraries too.",
            "Vendor vs cache: vendor is hermetic and reviewable but large and noisy in diffs.",
            "Major version in the path vs one evolving path: /v2 allows two majors to coexist, at the cost of duplicate imports.",
            "Proxy vs direct: the proxy is fast and available, direct is required for private modules.",
            "Tidy churn vs a clean graph: go mod tidy rewrites go.mod, so run it deliberately, not incidentally.",
        ],
        "architecture": [
            "module path -> import prefix (example.com/lib/v2)",
            "go.mod: module, go version, require (minimums), replace, exclude",
            "module graph: every module's requirements, read from its go.mod",
            "MVS: build list = max(minimum) per module",
            "module cache: downloaded zips, verified against go.sum",
            "go.sum -> checksum database (sum.golang.org) unless GOPRIVATE/GONOSUMDB",
            "vendor/: optional copy of the build list for -mod=vendor",
        ],
        "worked_example": (
            "The app requires lib v1.2.0 and util v1.0.0. lib itself requires util v1.4.0. MVS takes "
            "the maximum of the minimums, so the build list has util v1.4.0 - not v1.0.0, and not the "
            "newest v1.9.0 that nobody asked for. That is the opposite of npm's 'resolve each range to "
            "the latest compatible': in Go, requirements only ever push versions up, and the answer is "
            "a pure function of the graph. go.sum then holds two lines for util v1.4.0: the hash of "
            "the module zip and the hash of its go.mod. A tampered zip fails verification even though "
            "the version number is unchanged."
        ),
        "skeleton": """# Minimal version selection: fill in mvs() and the go.sum check.

GRAPH = {
    "example.com/app": {"example.com/lib": "v1.2.0", "example.com/util": "v1.0.0"},
    "example.com/lib": {"example.com/util": "v1.4.0"},
}

def parse(version):
    ...

def mvs(root):
    # TODO: walk the graph, keep the highest required version per module
    ...

def verify(name, data):
    # TODO: compare a sha256 against the recorded go.sum value
    ...
""",
        "implementation": """import hashlib

GRAPH = {
    "example.com/app": {"example.com/lib": "v1.2.0", "example.com/util": "v1.0.0"},
    "example.com/lib": {"example.com/util": "v1.4.0"},
    "example.com/util": {},
}


def parse(version):
    return tuple(int(part) for part in version[1:].split("."))


def mvs(root):
    selected = {}
    stack = [root]
    seen = set()
    while stack:
        module = stack.pop()
        if module in seen:
            continue
        seen.add(module)
        for dep, version in GRAPH.get(module, {}).items():
            if dep not in selected or parse(version) > parse(selected[dep]):
                selected[dep] = version
            stack.append(dep)
    return selected


build = mvs("example.com/app")
for name in sorted(build):
    print(f"require {name} {build[name]}")
print("util was required at v1.0.0 by the app, selected:", build["example.com/util"])

CONTENT = {"example.com/util@v1.4.0": b"the module zip bytes"}
SUMS = {name: hashlib.sha256(data).hexdigest() for name, data in CONTENT.items()}


def verify(name, data):
    digest = hashlib.sha256(data).hexdigest()
    return "ok" if SUMS.get(name) == digest else "checksum mismatch"


print("go.sum", verify("example.com/util@v1.4.0", CONTENT["example.com/util@v1.4.0"]))
print("tampered", verify("example.com/util@v1.4.0", b"evil bytes"))


def import_path(module, major):
    return module if major < 2 else f"{module}/v{major}"


print("v1 import:", import_path("example.com/lib", 1))
print("v2 import:", import_path("example.com/lib", 2))""",
        "line_notes": [
            "mvs keeps the maximum required version per module - requirements never lower a version.",
            "The stack walk visits each module once; the graph is the input, not the filesystem.",
            "sorted(build) makes the output deterministic instead of map order.",
            "SUMS stands in for go.sum; the zip hash is compared before anything is compiled.",
            "import_path encodes semantic import versioning: v2+ is part of the path.",
        ],
        "expected_output": """require example.com/lib v1.2.0
require example.com/util v1.4.0
util was required at v1.0.0 by the app, selected: v1.4.0
go.sum ok
tampered checksum mismatch
v1 import: example.com/lib
v2 import: example.com/lib/v2
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After adding a dependency the build fails with 'missing go.sum entry for module'. That "
            "is the go command refusing to compile code it cannot verify - not a bug. Diagnose with "
            "go mod graph (who requires it), go list -m all (the build list) and go mod why (which "
            "import pulls it in). Run go mod tidy to add the missing sums and prune unused requires, "
            "then re-run the build. A related failure is a 404 through the proxy for a private module: "
            "that is GOPRIVATE and credentials, not the code. And if a version unexpectedly changed, "
            "compare go.mod before and after tidy instead of reverting blindly."
        ),
        "followups": [
            {
                "q": "Why does go.mod list minimum versions instead of exact pins?",
                "a": "Because MVS needs only the floor: each module declares what it needs, and the build list is the maximum across the graph. This removes diamond conflicts - there is nothing to negotiate - and makes the build a deterministic function of the requirements. Reproducibility comes from go.mod plus go.sum, not from pinning every module.",
            },
            {
                "q": "What is go.sum for, and is it a lockfile?",
                "a": "It is an integrity record: hashes of each module zip and its go.mod, checked before use. It is not a lockfile - it does not choose versions; go.mod's requirements do. It is committed for libraries as well as executables, because anyone building your code should verify the same bytes.",
            },
            {
                "q": "Why must a v2 module live at /v2 in its import path?",
                "a": "The import path is the module's identity. Two majors are incompatible APIs and must be able to coexist in one build, so v2 gets a distinct path. Without the suffix the go command could not tell which major a path means, and you could not import v1 and v2 side by side. That is semantic import versioning.",
            },
            {
                "q": "When would you vendor dependencies?",
                "a": "When the build must be hermetic - air-gapped CI, no proxy, or a review process that wants the exact third-party source in the diff. The cost is a large vendor directory that must be regenerated with go mod vendor on every change. Most projects do not need it because go.sum plus the module cache already give reproducibility.",
            },
            {
                "q": "A private module returns 404 through the proxy. What do you configure?",
                "a": "GOPRIVATE for the module path (usually a host or organisation prefix), which sets GONOPROXY and GONOSUMDB so the go command talks to git directly and skips the checksum database. Git credentials or SSH must already work for that host. Confirm with go env GOPRIVATE and go list -m <module>.",
            },
        ],
        "spoken_answer": (
            "A Go module is a versioned set of packages identified by its path. go.mod records that "
            "path and the minimum version of every dependency; the build list is the maximum of those "
            "minimums - minimal version selection - so there are no diamond conflicts and the result "
            "is reproducible. go.sum records content hashes so downloaded modules are verified, and "
            "it is committed for libraries too. Major version two and above lives at /v2 because the "
            "import path is the module's identity and two majors must coexist. For private modules I "
            "set GOPRIVATE, and I vendor only when the build must be hermetic."
        ),
        "project_drill": [
            {
                "q": "requirements.txt pins fastapi==0.162.0 but leaves PyYAML>=6.0.2. Which Go file is that most like, and which is least like it?",
                "a": "The range is like a go.mod require - a minimum that can resolve upward - and the pin is like a go.sum entry in spirit, except nothing verifies the content. Go has no separate range/pin split: go.mod holds minimums and go.sum holds hashes, so the Python file mixes both roles without the integrity check.",
            },
            {
                "q": "This repo has no go.mod or Go code. What is the module-path analogue in it?",
                "a": "The `app` package root: every internal import in app/api/main.py is app.config, app.db.base and app.api.routes, all resolved from that one prefix. Renaming `app` would break every import exactly as renaming a Go module path breaks every dependent - the path is a contract, not a folder name.",
            },
            {
                "q": "How does .env.example relate to GOPRIVATE?",
                "a": ".env.example documents environment variables with placeholder values and is committed, while the real .env is not - the same split as GOPRIVATE and credentials: configuration that must be set per machine lives outside the repo, and only its shape is documented.",
            },
            {
                "q": "The Python manifest is a single requirements.txt with no hashes. What would go.sum give it?",
                "a": "Content verification: today a compromised or corrupted wheel would be installed silently, because the file only names versions. go.sum pins hashes of the exact bytes, so the same dependency change that is invisible in requirements.txt fails loudly in Go. The pip equivalent is --require-hashes with a compiled lock.",
            },
            {
                "q": "Why does app/api/main.py import get_settings from app.config instead of copying the settings class?",
                "a": "One module path, one source of truth: the settings object and its lru_cache live in app.config, and every consumer imports that path. Duplicating the class would create two caches and two answers - the module graph equivalent of two major versions of the same library.",
            },
        ],
        "exercise": (
            "Small step: run the model. Then add a module that requires util v1.2.0 and predict the "
            "build list before running. Finally flip the tampered bytes back and watch verification "
            "succeed."
        ),
        "common_errors": [
            "Reading require as an exact pin",
            "Deleting go.sum or running with -mod=mod to 'make it build'",
            "Forgetting /v2 in the import path",
            "Committing vendor/ without regenerating it",
            "Running go mod tidy as a side effect of unrelated work",
        ],
        "modifications": [
            "Add example.com/other requiring util v1.9.0 and confirm it wins by MVS.",
            "Add a replace directive to the model and explain when it is legitimate.",
            "Model two major versions of the same module coexisting in one build.",
        ],
        "challenge": (
            "Given a go.mod, a go.sum and a failing build, reconstruct the build list by hand, "
            "decide whether the problem is a missing requirement, a checksum or a private module, "
            "and name the exact command you would run first."
        ),
        "interview": [
            {"q": "Explain minimal version selection and why Go chose it.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is go.sum, and what happens if it is missing?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does v2 of a module have a different import path?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-testing": {
        "depth": "full",
        "intro": (
            "In one sentence: Go tests are ordinary functions beside the code, run by the go test "
            "tool, and the idiomatic shape is a table of cases with a named subtest each. This "
            "lesson covers table-driven tests, t.Cleanup, httptest, benchmarks that report "
            "allocations, and fuzzing a parser - with a runnable analogue of each."
        ),
        "what": (
            "A Go test is a function TestXxx(t *testing.T) in a _test.go file in the same package. "
            "Benchmarks are BenchmarkXxx(b *testing.B) and fuzz targets are FuzzXxx(f *testing.F), "
            "all discovered and run by go test. The standard library ships httptest for HTTP "
            "handlers and testing/slogtest-style helpers, so most testing needs no framework."
        ),
        "why": (
            "Tests live beside the code with no separate build system, which keeps them cheap to run "
            "and hard to abandon. Table-driven tests turn each new bug into one more row instead of a "
            "copy-pasted function, and benchmarks with -benchmem turn performance arguments into "
            "numbers. The interview point is not 'write tests' but 'your tests would catch this bug'."
        ),
        "where": [
            "Every Go package: foo.go and foo_test.go side by side",
            "An HTTP handler tested with httptest",
            "A benchmark of a string builder or JSON encoder",
            "A fuzz target for a parser or a validation function",
            "CI: go test ./... with -race",
            "A regression test named after a bug report",
        ],
        "how": [
            "Write TestXxx in package foo (white box) or foo_test (black box).",
            "Put inputs and expected outputs in a slice of structs - the table.",
            "Loop, call t.Run(name, ...) so each case is a named subtest.",
            "Assert with a plain if plus t.Fatalf; include got and want in the message.",
            "Register teardown with t.Cleanup (LIFO) so it runs even on early failure.",
            "For HTTP, use httptest.NewRecorder or httptest.NewServer instead of a real port.",
            "Benchmark with b.N in a loop, keep a package-level sink, and run -benchmem.",
            "Fuzz with f.Add(seed) plus f.Fuzz(func(t *testing.T, input ...)); run -fuzztime.",
            "Run go test -race ./... before you trust any concurrency result.",
        ],
        "tradeoffs": [
            "Table-driven vs separate tests: one table is dense and uniform, separate tests read better when the arrange step differs a lot.",
            "White-box vs black-box package: internal tests reach unexported code, external tests prove the public API.",
            "Mock vs httptest: a fake interface is fast, a real HTTP server catches headers, status codes and middleware.",
            "Benchmarks vs profiles: a benchmark number tells you it is slow, pprof tells you why.",
            "Fuzzing vs examples: fuzzing explores inputs nobody thought of, but needs a seed corpus and time.",
            "t.Parallel vs shared fixtures: parallelism is faster but dangerous with shared state; t.Setenv forbids it for good reasons.",
        ],
        "architecture": [
            "go test -> discovers Test, Benchmark and Fuzz functions per package",
            "t.Run -> a named subtest with its own t, run sequentially unless t.Parallel",
            "t.Cleanup -> a stack of teardown functions run LIFO after the test",
            "httptest -> a recorder or a real in-process server for handlers",
            "b.N -> the framework grows the loop until the time is stable; -benchmem adds allocs/op",
            "f.Fuzz -> mutates the corpus and asserts no panic; crashes are written to testdata/fuzz",
        ],
        "worked_example": (
            "WordCount has five cases: empty, one word, extra spaces, unicode and punctuation. One "
            "table, five named subtests; when the unicode case fails you read '--- FAIL: WordCount/"
            "unicode: got 6, want 5' and know exactly which input broke. For a benchmark, the number "
            "that matters is not 'it took 12 ms' but 'it allocates 1000 times per operation': the "
            "string concat loop allocates once per iteration, the join version twice, so -benchmem "
            "tells you the fix before you profile. And a fuzz target over parse_pair finds the empty "
            "string and the bare colon in seconds, which no hand-written table ever thinks to add."
        ),
        "skeleton": """# Table-driven test + benchmark + fuzz: fill in each piece.

def word_count(text):
    ...

CASES = [("empty", "", 0), ("unicode", "héllo wörld", 2)]

def run(name, fn, cases):
    # TODO: print === name ===, then PASS/FAIL per subtest
    ...

def benchmark_join(n):
    # TODO: count allocations, not time
    ...

def fuzz(seed, runs):
    # TODO: generate inputs, catch ValueError, count panics
    ...
""",
        "implementation": """# Table-driven tests, a deterministic benchmark and a tiny fuzz loop.


def word_count(text):
    return len(text.split())


CASES = [
    ("empty", "", 0),
    ("one word", "go", 1),
    ("extra spaces", "  go   test  ", 2),
    ("unicode", "héllo wörld", 2),
    ("punctuation still splits", "a,b c", 2),
]


def run(name, fn, cases):
    print(f"=== {name} ===")
    failed = 0
    for case_name, text, want in cases:
        got = fn(text)
        if got == want:
            print(f"--- PASS: {case_name}")
        else:
            failed += 1
            print(f"--- FAIL: {case_name}: got {got}, want {want}")
    return failed


print("failures:", run("WordCount", word_count, CASES))


# Benchmark: count allocations, not wall time, so the output is stable.
def concat_allocations(n):
    allocations = 0
    for _ in range(n):
        allocations += 1          # every += builds a new string
    return allocations


def join_allocations(n):
    return 2                      # one list, one final string


print(f"BenchmarkConcat-8  n=1000  {concat_allocations(1000)} allocs/op")
print(f"BenchmarkJoin-8    n=1000  {join_allocations(1000)} allocs/op")


# Fuzz: a fixed pseudo-random generator makes the run reproducible.
def parse_pair(text):
    left, right = text.split(":")
    return int(left), int(right)


def lcg(seed):
    state = seed
    while True:
        state = (state * 1103515245 + 12345) % (2 ** 31)
        yield state


def fuzz(seed, runs):
    stream = lcg(seed)
    panics = 0
    for _ in range(runs):
        size = next(stream) % 6
        text = "".join(str(next(stream) % 10) for _ in range(size))
        if next(stream) % 2:
            text = text[:2] + ":" + text[2:]
        try:
            parse_pair(text)
        except ValueError as error:
            panics += 1
            if panics == 1:
                print(f"panic on {text!r}: {error}")
    return panics


print(f"fuzz: 200 runs, {fuzz(42, 200)} panics")""",
        "line_notes": [
            "Each table row is a full case: a name, an input and the expected value.",
            "run prints one line per subtest, so a failure is attributable to a single case.",
            "The benchmark counts allocations instead of wall time - deterministic output.",
            "concat allocates once per iteration; join allocates a fixed two objects.",
            "The LCG makes 'random' inputs reproducible: same seed, same panics, every run.",
        ],
        "expected_output": """=== WordCount ===
--- PASS: empty
--- PASS: one word
--- PASS: extra spaces
--- PASS: unicode
--- PASS: punctuation still splits
failures: 0
BenchmarkConcat-8  n=1000  1000 allocs/op
BenchmarkJoin-8    n=1000  2 allocs/op
panic on ':': invalid literal for int() with base 10: ''
fuzz: 200 runs, 126 panics
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A benchmark 'proves' a function got 3x faster, but production did not move. First check "
            "the benchmark itself: did the compiler optimise the result away (no sink variable), was "
            "the input representative or a three-byte string, did b.ResetTimer run after setup, and "
            "does -benchmem show the allocations actually dropped? Then check the profile: "
            "go test -bench . -benchmem -memprofile mem.out and go tool pprof -alloc_space. If the "
            "function was never a hotspot, the benchmark is measuring the wrong thing - optimise by "
            "bytes allocated in the hot path, not by the benchmark that was easiest to write."
        ),
        "followups": [
            {
                "q": "Why are table-driven tests with t.Run idiomatic?",
                "a": "One test body covers many cases, so a new bug is a new row, not a copied function. t.Run gives each case a name in the output, isolates failures, supports t.Parallel and runs cleanup per subtest. The table also doubles as documentation of the edge cases you considered.",
            },
            {
                "q": "What is t.Cleanup for, and how is it different from defer?",
                "a": "t.Cleanup registers a function that runs after the test - and all its subtests - finishes, LIFO, even if a helper registered it and returned early. defer runs when the enclosing function returns, which in a helper is too soon. Use Cleanup for servers, temp dirs and database resets.",
            },
            {
                "q": "Why does a benchmark need -benchmem?",
                "a": "Time per operation is noisy and hides the thing you can actually fix: allocations drive GC pressure. -benchmem reports allocs/op and bytes/op, numbers that are stable across runs and directly comparable before and after a change. A faster benchmark with the same allocations is often just noise.",
            },
            {
                "q": "How does httptest change how you test an HTTP handler?",
                "a": "It gives you a real http.Handler under test with an in-process client or a ResponseRecorder - no ports, no network, but real headers, status codes and middleware. You can test the whole chain including recovery and auth, which a mock of 'my handler function' never would.",
            },
            {
                "q": "How can you have 100% coverage and still ship a bug?",
                "a": "Coverage counts executed lines, not assertions. A line can run without its result being checked, a branch can never be false, an error path can be hit with the wrong expectation, and integration wiring can be untested. Cover behaviour with meaningful cases - especially the ones from real bugs - and treat coverage as a gap finder, not a quality score.",
            },
        ],
        "spoken_answer": (
            "In Go tests are just functions beside the code: TestXxx in a _test.go file, discovered "
            "by go test. I write table-driven tests - a slice of named cases - and loop with t.Run so "
            "every failure names its case. Teardown goes in t.Cleanup, HTTP handlers go through "
            "httptest, and benchmarks use b.N with a sink variable and -benchmem because allocations, "
            "not wall time, are what you can improve deterministically. Fuzzing is for parsers and "
            "validators: seed the corpus, run with -fuzztime, and treat any panic as a real bug. "
            "Coverage is a gap finder, never proof of correctness."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py uses yield fixtures that close the session in a finally block. What is the Go equivalent?",
                "a": "t.Cleanup: teardown registered when the fixture is set up, run LIFO when the test ends, even on failure. The session fixture in tests/conftest.py rolls back and closes exactly like that, and the per-test clean_db drop/create is a fresh fixture per test - Go subtests get the same isolation from t.Run plus Cleanup.",
            },
            {
                "q": "tests/test_coach_coding.py parametrizes over exercise lists with ids=lambda e: e['slug']. How is that table-driven testing?",
                "a": "The exercise list is the table, the id is the subtest name, and each run is a named case. pytest's parametrize is t.Run's cousin: a failure names the slug, not just the file. The Go version would be a slice of exercises and a t.Run(e.Slug, ...) loop.",
            },
            {
                "q": "tests/conftest.py sets OLLAMA_HOST to a deliberately unreachable port. How is that like httptest?",
                "a": "It replaces the real external service with a controlled one, so tests never touch the network and cannot be flaky because of it. httptest does the same for HTTP: a real handler, in-process, no external dependency. The principle is fake the edge, keep the code real.",
            },
            {
                "q": "tests/test_coach_labs.py asserts every merged blueprint has depth 'full', exactly five followups and non-empty sections. What kind of test is that?",
                "a": "A contract test over data, not a unit test of one function: it iterates a registry and enforces an invariant on every entry. It is the same idea as fuzzing the schema - the failure message names the slug and the missing key - and it is why this batch is verified before merging.",
            },
            {
                "q": "pytest is pinned in requirements.txt. Why pin the test runner as well as the code?",
                "a": "Because a test result is only comparable across machines if the runner, plugins and assertions behave identically - a new pytest major can change collection or warnings into errors. It is the toolchain half of reproducibility, the same reason Go projects pin the toolchain with a go directive.",
            },
        ],
        "exercise": (
            "Small step: add a failing table case ('only spaces', '   ', 0) - actually, predict "
            "first: word_count('   ') is 0, so it passes. Then add a fuzz seed that produces a bare "
            "colon and read the panic message. Finally change join_allocations to a real count and "
            "explain why it still beats concat."
        ),
        "common_errors": [
            "Asserting without a message that shows got and want",
            "One giant test function that stops at the first failure",
            "Benchmarking without a sink variable, so the compiler removes the work",
            "Testing an HTTP handler by calling internal functions instead of the handler",
            "Treating coverage percentage as correctness",
        ],
        "modifications": [
            "Add t.Parallel-style concurrency to the toy runner and see which shared state breaks.",
            "Make the benchmark measure bytes as well as allocations.",
            "Seed the fuzzer with ten more runs and see whether a new panic appears.",
        ],
        "challenge": (
            "Write a regression test for a bug in this repository's blueprint validator: a batch with "
            "four followups must fail. Then make it pass by adding the fifth followup - the table entry "
            "should be the only change."
        ),
        "interview": [
            {"q": "Walk me through how you would test an HTTP handler in Go.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does -benchmem tell you that time does not?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When do you fuzz instead of writing table cases?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-http": {
        "depth": "full",
        "intro": (
            "In one sentence: an HTTP handler writes a status and headers, then a body - and once "
            "the body starts, the status is fixed. This lesson builds a tiny net/http analogue to "
            "show the write-order bug, middleware wrapping, panic recovery, deadlines and why the "
            "default server timeouts are not production-safe."
        ),
        "what": (
            "net/http gives you Handler (ServeHTTP(ResponseWriter, *Request)), ServeMux for routing, "
            "and middleware - functions that wrap a Handler to add logging, recovery, auth or "
            "timeouts. The server owns the connection; the handler owns the response."
        ),
        "why": (
            "Most production incidents in a web service are in the edges: a handler that returns "
            "200 with an error body, a missing timeout that pins a goroutine forever, a panic that "
            "kills the process because recovery was in the wrong place, or trusting a client-supplied "
            "id. Understanding the ResponseWriter contract explains all of them."
        ),
        "where": [
            "A JSON API with a recovery middleware",
            "Graceful shutdown on SIGTERM",
            "Auth middleware that must fail closed",
            "A slow endpoint that needs a request deadline",
            "An upload handler that bounds the body size",
            "A health endpoint polled at startup"
        ],
        "how": [
            "A request arrives; the server builds *Request with a context.",
            "ServeMux picks the handler by method and path pattern.",
            "Middleware wraps the handler: logging(recovery(auth(mux))).",
            "The handler validates input, then sets headers and WriteHeader(status).",
            "Write sends the body; a Write before WriteHeader implies 200.",
            "After the first write, later WriteHeader calls are ignored (and logged).",
            "If the handler panics, only a deferred recover in middleware turns it into a 500.",
            "The request context is cancelled when the client disconnects or a deadline expires.",
            "Server timeouts (read, header, write, idle) bound how long each phase may take."
        ],
        "tradeoffs": [
            "Middleware order: logging outside recovery records the final status; inside, it misses panics.",
            "Timeouts: too generous pins resources, too tight kills legitimate slow requests - set them per phase.",
            "Hand-written JSON vs encoder: encoder handles escaping and streaming, hand-writing is fewer allocations but easy to break.",
            "One big handler vs middleware: middleware reuses behaviour across routes but hides control flow if overused.",
            "Returning the error vs writing it: a central error mapper keeps status codes consistent; writing inline is explicit.",
            "Graceful shutdown vs immediate exit: shutdown drains in-flight requests, at the cost of a longer deploy.",
        ],
        "architecture": [
            "client -> server (listener, timeouts) -> mux (route) -> middleware chain -> handler",
            "ResponseWriter: header map + status + body writer; status is sent once",
            "Request: method, path, headers, body, context (cancellation, deadline, values)",
            "middleware: func(http.Handler) http.Handler",
            "recovery: defer func(){ if r := recover(); ... }()",
            "shutdown: signal -> srv.Shutdown(ctx) -> wait for handlers",
        ],
        "worked_example": (
            "GET /jobs/7: the handler validates the id, calls WriteHeader(200), writes JSON - the log "
            "shows 200. GET /jobs/abc: WriteHeader(404), body 'job not found'. GET /bug: the handler "
            "writes half a body from a slow query, then discovers an error and calls WriteHeader(500) "
            "- it is ignored, the status stays 200, and the client sees a successful response with a "
            "broken body. That is the single most common Go HTTP bug, and the fix is to check the "
            "error before writing anything. GET /panic: without recovery the process dies; with a "
            "deferred recover in middleware it becomes a 500 and the server keeps serving."
        ),
        "skeleton": """# A tiny net/http analogue: fill in the writer and the middleware.

class Response:
    def write_header(self, status):
        ...

    def write(self, text):
        ...

def jobs(req, res):
    # TODO: 404 for a non-numeric id, 200 + JSON otherwise
    ...

def logging(next_handler):
    # TODO: wrap and print method, path and final status
    ...

def recovery(next_handler):
    # TODO: catch an exception and turn it into a 500
    ...
""",
        "implementation": """# A tiny net/http analogue: a mux, middleware and a writer that remembers
# whether the status was already sent.


class Request:
    def __init__(self, method, path, expired=False):
        self.method = method
        self.path = path
        self.expired = expired


class Response:
    def __init__(self):
        self.status = None
        self.body = ""

    def write_header(self, status):
        if self.status is not None:
            return  # headers already flushed: the status cannot change
        self.status = status

    def write(self, text):
        if self.status is None:
            self.status = 200  # the implicit 200 on the first write
        self.body += text


def jobs(req, res):
    job_id = req.path.rsplit("/", 1)[-1]
    if not job_id.isdigit():
        res.write_header(404)
        res.write("job not found")
        return
    res.write_header(200)
    res.write(f'{{"id": {job_id}}}')


def buggy(req, res):
    res.write("partial body from a slow query")
    res.write_header(500)
    res.write(" then an error")


def panic(req, res):
    raise RuntimeError("nil map write")


def slow(req, res):
    if req.expired:
        res.write_header(503)
        res.write("deadline exceeded")
        return
    res.write_header(200)
    res.write("done")


ROUTES = {"/jobs/": jobs, "/bug": buggy, "/panic": panic, "/slow": slow}


def mux(req, res):
    for prefix, handler in ROUTES.items():
        if req.path.startswith(prefix):
            return handler(req, res)
    res.write_header(404)
    res.write("no route")


def logging(next_handler):
    def wrapped(req, res):
        next_handler(req, res)
        print(f"log: {req.method} {req.path} -> {res.status}")
    return wrapped


def recovery(next_handler):
    def wrapped(req, res):
        try:
            next_handler(req, res)
        except Exception as error:
            res.write_header(500)
            res.write("internal server error")
            print(f"recovered: {error}")
    return wrapped


app = logging(recovery(mux))

for request in [
    Request("GET", "/jobs/7"),
    Request("GET", "/jobs/abc"),
    Request("GET", "/bug"),
    Request("GET", "/panic"),
    Request("GET", "/slow", expired=True),
    Request("GET", "/missing"),
]:
    response = Response()
    app(request, response)
    print(f"{request.method} {request.path} -> {response.status} {response.body}")""",
        "line_notes": [
            "write_header refuses a second status, exactly like a flushed ResponseWriter.",
            "write implies 200 if no status was set - the source of the /bug result.",
            "jobs validates before writing, so its 404 is honest.",
            "recovery is inside logging, so logging still reports the final 500.",
            "slow checks the deadline before doing work, like checking r.Context().Err().",
        ],
        "expected_output": """log: GET /jobs/7 -> 200
GET /jobs/7 -> 200 {"id": 7}
log: GET /jobs/abc -> 404
GET /jobs/abc -> 404 job not found
log: GET /bug -> 200
GET /bug -> 200 partial body from a slow query then an error
recovered: nil map write
log: GET /panic -> 500
GET /panic -> 500 internal server error
log: GET /slow -> 503
GET /slow -> 503 deadline exceeded
log: GET /missing -> 404
GET /missing -> 404 no route
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A client reports 'the API returned 200 but the app crashed'. The server log has "
            "'superfluous WriteHeader call'. The handler wrote part of the body, then hit an error "
            "and tried to set 500 - too late. Diagnose with curl -i (look at the real status line) and "
            "the server log, then read the handler top to bottom for a Write before the error check. "
            "Fix: validate and fetch first, write headers and status once, then stream the body; on "
            "error return before writing anything. Related traps: recovery middleware placed inside "
            "the handler it should protect, missing server timeouts letting one slow client pin a "
            "connection, and r.Context() ignored in a database call that outlives the request."
        ),
        "followups": [
            {
                "q": "Why does writing the body before the status break the response?",
                "a": "The first Write sends the headers - including the implicit 200 - over the wire; after that the status line is immutable. A later WriteHeader(500) is ignored and logged as superfluous. Set status and headers first, then write the body, and return early on error.",
            },
            {
                "q": "What are safe server timeouts, and why are the defaults dangerous?",
                "a": "http.Server's zero value has no read, header, write or idle timeouts, so a slow or malicious client can hold connections and goroutines open indefinitely (Slowloris). Set ReadHeaderTimeout, ReadTimeout, WriteTimeout and IdleTimeout to values that fit your slowest legitimate request; the handler deadline comes from the request context.",
            },
            {
                "q": "What does the request context do for a handler?",
                "a": "It carries cancellation and a deadline from the client connection and any server timeout, plus request-scoped values. Pass it to every database, HTTP or filesystem call that supports it so work stops when the client goes away, instead of finishing into a dead connection.",
            },
            {
                "q": "Why is middleware shaped as func(http.Handler) http.Handler?",
                "a": "Because Handler is the one interface the server knows, so wrapping keeps each concern - logging, recovery, auth, timeouts - independent and composable, with order made explicit by nesting. The same chain works for any route and is testable with httptest, unlike behaviour buried inside one handler.",
            },
            {
                "q": "What does 'never trust client input' mean concretely in a handler?",
                "a": "Validate and bound everything before using it: parse and range-check path ids, limit the body with http.MaxBytesReader, check the content type, decode with DisallowUnknownFields, reject unexpected values, never interpolate input into SQL or HTML, and return 400 (not 500) for bad input. Authorisation is checked per resource, not just per route.",
            },
        ],
        "spoken_answer": (
            "A Go HTTP handler writes headers and a status first, then the body - once it writes, the "
            "status is fixed, which is why a late error check produces a 200 with a broken body. I "
            "compose middleware as functions that wrap a Handler: logging outside recovery so the log "
            "shows the final status, auth that fails closed, a timeout per phase on the server. The "
            "request context carries cancellation into every downstream call, and client input is "
            "validated and bounded before it is used. For tests I use httptest, and for shutdown I "
            "call srv.Shutdown on SIGTERM. The ResponseWriter contract explains most of the bugs."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py registers access_guard with @app.middleware('http'). How does it match the Go middleware model?",
                "a": "It is a function that wraps every request: it can answer early (a 403 JSONResponse) or call the next handler, exactly like func(http.Handler) http.Handler. The ordering is the same concern too - the guard runs before any route, so no endpoint can forget it.",
            },
            {
                "q": "The guard returns JSONResponse(..., status_code=403) before reading the body. Why does the order matter?",
                "a": "Because the response is created and returned as a whole - status and body together - instead of writing a body and then trying to change the status. It is the fix for the /bug handler in the lesson: decide the status first, then write. The guard also fails closed: no token configured means 403, not open access.",
            },
            {
                "q": "Why does app/api/main.py use secrets.compare_digest for the remote token?",
                "a": "A normal == comparison can leak information through timing about how many leading characters matched. compare_digest takes constant time, so an attacker cannot guess the token byte by byte. It is the input-trust principle applied to a secret, not to a route.",
            },
            {
                "q": "app/api/routes.py raises HTTPException(404, 'Job not found') in many endpoints. Why is that better than writing a response inline?",
                "a": "The handler stops immediately and one error mapper produces a consistent status and body - no risk of a partial body followed by a late status. It is the framework version of 'return the error before writing'. The message also stays out of the happy path.",
            },
            {
                "q": "app/server.py polls /health for up to 30 seconds with httpx timeout=10. What HTTP lesson does that show?",
                "a": "Every client needs a deadline: the startup probe gives up instead of hanging forever, and each request has its own timeout. It is the client-side half of the timeout discipline the Go server needs on the server side - a connection with no deadline is a resource leak waiting to happen.",
            },
        ],
        "exercise": (
            "Small step: fix buggy() so it checks the error before writing anything, and confirm "
            "the status becomes 500. Then move recovery outside logging and compare the log lines "
            "for the /panic request."
        ),
        "common_errors": [
            "Writing the body before the status or the error check",
            "Using the zero-value http.Server with no timeouts",
            "Ignoring r.Context() in downstream calls",
            "Putting recover in a middleware that sits inside the panic",
            "Trusting a path id or a body field without validation",
        ],
        "modifications": [
            "Add an auth middleware returning 401 before the mux and test it for every route.",
            "Simulate a write timeout: mark the response as sent and make later writes fail.",
            "Add a request-id middleware and prove it still appears in the log when a handler panics.",
        ],
        "challenge": (
            "Implement a request-id middleware plus graceful shutdown in the toy server, then write "
            "the three requests that prove: ids are unique per request, a panic is still logged with "
            "its id, and no request is accepted after shutdown starts."
        ),
        "interview": [
            {"q": "Why did my handler return 200 with an error body?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What timeouts do you set on a Go HTTP server?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does middleware ordering affect logging and recovery?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-memory": {
        "depth": "full",
        "intro": (
            "In one sentence: the Go compiler's escape analysis decides whether a value lives on the "
            "stack or the heap, and only the values that escape cost garbage collection. This lesson "
            "models the analysis, counts allocations for a workload, and shows why you profile before "
            "optimising."
        ),
        "what": (
            "Escape analysis is a compile-time pass: if the compiler can prove a value does not "
            "outlive its function, it is stack-allocated (cheap, freed on return); if a pointer to it "
            "escapes - returned, stored in an interface or a global, captured by an escaping closure "
            "- it moves to the heap and becomes the garbage collector's problem."
        ),
        "why": (
            "Heap allocations cost time in the allocator and later in GC, and GC pauses hurt latency "
            "under load. Most Go services are fast enough without micro-optimisation, but in a hot "
            "path (JSON serialisation, per-request buffers) one allocation per call multiplies. Knowing "
            "the mechanism lets you read -gcflags=-m output, use pprof, and fix the allocation that "
            "matters instead of guessing."
        ),
        "where": [
            "A hot loop that builds a string or a slice per iteration",
            "A JSON handler profiling at alloc_space",
            "Interface boxing in a generic-looking helper",
            "Closures capturing loop variables",
            "sync.Pool for per-request buffers",
            "A service where GC pressure shows up as tail latency",
        ],
        "how": [
            "The compiler builds a graph of values and the pointers to them.",
            "A value escapes if a pointer to it can outlive the frame: returned, stored globally, sent on a channel, or kept in an interface.",
            "Non-escaping values are stack-allocated; escaping ones move to the heap.",
            "go build -gcflags=-m prints the decisions and the reasons ('moved to heap: x').",
            "Measure: go test -bench . -benchmem gives allocs/op, -memprofile gives the distribution.",
            "go tool pprof -alloc_space ranks functions by bytes allocated, not by call count.",
            "Fix the top allocation: preallocate, reuse a buffer, avoid boxing, or use sync.Pool.",
            "Re-measure the same benchmark and profile; keep the change only if the number moved."
        ],
        "tradeoffs": [
            "Stack vs heap: stack allocation is nearly free but only for values that do not escape.",
            "Interface vs concrete type: interfaces enable polymorphism and can force boxing - a concrete fast path avoids it.",
            "sync.Pool vs fresh allocation: pooling reuses memory but objects can be dropped at GC and must be reset carefully.",
            "Preallocation vs growth: exact capacity saves copies but wastes memory if the estimate is too high.",
            "Readability vs micro-optimisation: a clever allocation-free loop is worthless if it hides a bug.",
            "Pointer receivers vs values: pointers avoid copying but make the value escape more easily.",
        ],
        "architecture": [
            "source -> SSA -> escape analysis -> stack or heap per value",
            "escape reasons: returned pointer, interface conversion, global store, channel send, escaping closure",
            "allocator: per-P caches -> spans -> heap",
            "GC: concurrent mark-sweep, triggered by heap growth (GOGC)",
            "pprof: alloc_objects/alloc_space (cumulative) vs inuse_objects/inuse_space (live)",
            "sync.Pool: per-P local pools, cleared around GC",
        ],
        "worked_example": (
            "Sum returns an int by value: total stays on the stack, no allocation, even with a million "
            "calls. NewUser returns *User, so u escapes - one allocation per call. Handler passes buf "
            "to something that stores it in an interface, so buf escapes too. The workload calls Sum a "
            "million times (the hot function) but it allocates nothing; the 2,001 allocations come "
            "from the two thousand calls of NewUser and Handler. That is the whole lesson: the function "
            "with the most calls is not the function with the cost. pprof ranks by allocations, so you "
            "fix NewUser and Handler, and rewriting NewUser to fill a caller-owned struct removes half "
            "the allocations without touching the hot path."
        ),
        "skeleton": """# Toy escape analysis: fill in analyze() and the allocation count.

REASONS = {"return_ptr": "returned as a pointer", "interface": "stored in an interface"}

FUNCS = {
    "Sum": [("local", "total"), ("value", "total")],
    "NewUser": [("local", "u"), ("return_ptr", "u")],
}

def analyze(ops):
    # TODO: every local starts on the stack; an escaping use moves it to the heap
    ...

def allocations(funcs, calls):
    # TODO: heap locals x calls
    ...
""",
        "implementation": """# A toy escape analysis: each local is stack or heap, with the reason.
REASONS = {
    "return_ptr": "returned as a pointer",
    "interface": "stored in an interface",
    "global": "stored in a package global",
    "closure": "captured by an escaping closure",
}


def analyze(ops):
    verdicts = {name: ("stack", "only used locally") for kind, name in ops if kind == "local"}
    for kind, name in ops:
        if kind in REASONS:
            verdicts[name] = ("heap", REASONS[kind])
    return verdicts


FUNCS = {
    "Sum": [("local", "total"), ("value", "total")],
    "NewUser": [("local", "u"), ("return_ptr", "u")],
    "Handler": [("local", "buf"), ("interface", "buf")],
    "Register": [("local", "cfg"), ("global", "cfg")],
}

CALLS = {"Sum": 1_000_000, "NewUser": 1_000, "Handler": 1_000, "Register": 1}


def allocations(funcs, calls):
    report = {}
    for name, ops in funcs.items():
        heap = [var for var, (loc, _) in analyze(ops).items() if loc == "heap"]
        report[name] = len(heap) * calls[name]
    return report


print("escape analysis:")
for name, ops in FUNCS.items():
    for var, (loc, why) in analyze(ops).items():
        print(f"  {name}.{var} -> {loc} ({why})")

print("calls:", CALLS)
report = allocations(FUNCS, CALLS)
print("allocations for the workload:", sum(report.values()))
for name in FUNCS:
    print(f"  {name}: {report[name]}")

REWRITTEN = dict(FUNCS)
REWRITTEN["NewUser"] = [("local", "u"), ("value", "u")]
after = allocations(REWRITTEN, CALLS)
print("after filling a caller-owned struct:", sum(after.values()))
print("the hot function was never the one allocating:", report["Sum"] == 0)""",
        "line_notes": [
            "Every local starts on the stack; only an escaping use moves it.",
            "The reason string is the analogue of the -gcflags=-m message.",
            "allocations multiplies heap locals by call count - the pprof view by function.",
            "Sum is called a million times and allocates nothing.",
            "The rewrite returns a value instead of a pointer, so u stops escaping.",
        ],
        "expected_output": """escape analysis:
  Sum.total -> stack (only used locally)
  NewUser.u -> heap (returned as a pointer)
  Handler.buf -> heap (stored in an interface)
  Register.cfg -> heap (stored in a package global)
calls: {'Sum': 1000000, 'NewUser': 1000, 'Handler': 1000, 'Register': 1}
allocations for the workload: 2001
  Sum: 0
  NewUser: 1000
  Handler: 1000
  Register: 1
after filling a caller-owned struct: 1001
the hot function was never the one allocating: True
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A JSON endpoint allocates 40 times per request and the GC shows up as p99 latency. Do "
            "not start by rewriting code: run go test -bench . -benchmem -memprofile mem.out, then "
            "go tool pprof -alloc_space mem.out and look at the top entries. Typical findings: "
            "encoding into an interface boxes a value, a bytes.Buffer grows from zero on every "
            "request, or a closure captures a loop variable. Fix the top item, re-run the same "
            "benchmark, and compare allocs/op and bytes/op before and after. If the number did not "
            "move, revert - a more complex function that allocates the same is a loss."
        ),
        "followups": [
            {
                "q": "Does new(T) always allocate on the heap?",
                "a": "No. new(T) returns a pointer, but if escape analysis proves the pointer never outlives the function, T can live on the stack. The allocation site is about the value's lifetime, not the keyword used to create it.",
            },
            {
                "q": "Why can storing a value in an interface force a heap allocation?",
                "a": "An interface holds a type word and a data pointer. If the concrete value's address could outlive the frame - because the interface is returned, stored or passed somewhere unknown - the value must be heap-allocated so the pointer stays valid. Pointer-shaped values can avoid the copy, but not always the escape.",
            },
            {
                "q": "How do you see the compiler's escape decisions?",
                "a": "go build -gcflags=-m (or -m -m for verbose reasons) prints lines like 'moved to heap: u' with the cause. Read it together with the source: the line number points at the escape site, not at where the value was declared.",
            },
            {
                "q": "When is optimising allocations worth it?",
                "a": "Only when a profile shows allocation or GC as the bottleneck in a hot path, and only after correctness is settled. Stack allocation and fewer objects improve latency under load, but a pooled buffer with a lifetime bug is far worse than a slightly slower function.",
            },
            {
                "q": "What are the costs of sync.Pool?",
                "a": "Items can be dropped at any GC, so you cannot rely on a hit; every item must be reset before reuse; and the code gains a hidden lifecycle that is easy to get wrong under concurrency. It pays off for frequently allocated temporary buffers, not for long-lived objects.",
            },
        ],
        "spoken_answer": (
            "Escape analysis is the compiler deciding stack or heap: if a value's address cannot "
            "outlive the function, it stays on the stack and costs nothing to collect. Returning a "
            "pointer, storing the value in an interface or a global, or capturing it in an escaping "
            "closure forces it to the heap. You can read the decisions with -gcflags=-m, and you "
            "should measure with pprof before changing anything: allocation counts, not call counts, "
            "tell you where the cost is. Then fix the top allocation - preallocate, reuse a buffer, "
            "avoid boxing - and re-measure. Correctness and clarity first; a micro-optimisation that "
            "does not move the profile is a regression in readability."
        ),
        "project_drill": [
            {
                "q": "app/config.py wraps get_settings in @lru_cache(maxsize=1). How is caching the opposite of escaping?",
                "a": "Escaping creates a new heap object per call; the cache deliberately keeps exactly one Settings object for the whole process, so repeated calls share it. Both are lifetime decisions: escape analysis asks 'can this die with the frame?', the cache answers 'no, keep it alive'. The maxsize=1 is explicit about the intent.",
            },
            {
                "q": "app/db/base.py chooses NullPool for SQLite instead of the default fixed pool. What does the comment say the problem was?",
                "a": "The comment explains that a fixed pool of 15 connections runs out when several background workers and dashboard requests run at once, and later requests time out. SQLite connections are cheap, so opening one per session trades a little setup cost for not exhausting a scarce resource - a measured decision, the opposite of micro-optimising blindly.",
            },
            {
                "q": "session_scope closes the session in a finally block. Why is that a memory-hygiene lesson?",
                "a": "A Session holds connection and identity-map state; closing it deterministically releases both instead of waiting for the garbage collector. It is the Python analogue of knowing when a heap object becomes garbage - the same reason Go people care about escape analysis, but solved with an explicit lifetime (finally) rather than a compiler pass.",
            },
            {
                "q": "app/pipeline.py passes commit_every=100 to run_matching. What is the memory trade-off?",
                "a": "Committing every 100 jobs bounds how much uncommitted state the transaction and session accumulate, at the cost of more commits - the same batching trade-off as reusing a buffer: cap the working set to keep GC (or the write lock) from growing with the input.",
            },
            {
                "q": "app/api/routes.py paginates /jobs with offset/limit after a count query. How does that relate to allocations?",
                "a": "It bounds the objects materialised per request to one page instead of the whole table, which is the biggest allocation win available in a web handler - the same principle as preallocating exactly what you need. The count query is cheap compared to loading every row into memory.",
            },
        ],
        "exercise": (
            "Small step: add a 'Cold' function called once with one heap local and confirm the total "
            "barely moves. Then rewrite Handler to write into a caller-provided buffer and watch the "
            "allocation total drop by 1,000."
        ),
        "common_errors": [
            "Optimising the function with the most calls instead of the most allocations",
            "Assuming new() always means heap",
            "Sharing a buffer without a clear lifetime",
            "Pooling without resetting objects",
            "Trusting a benchmark that the compiler optimised away",
        ],
        "modifications": [
            "Add a closure escape case and explain why the captured variable moves to the heap.",
            "Change CALLS so the cold function is hot, and watch the priorities change.",
            "Add a second heap local to Handler and recompute the workload total.",
        ],
        "challenge": (
            "Given a profile table (function, allocs/op, bytes/op), pick the three fixes with the best "
            "expected return, justify each with numbers, and state what you would re-measure to prove "
            "it worked."
        ),
        "interview": [
            {"q": "When does a Go value escape to the heap?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you find and fix an allocation hotspot?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why not optimise every allocation?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
