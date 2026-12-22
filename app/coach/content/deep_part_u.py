"""Deep-topic blueprints, batch U.

Testing, system-design and project entries follow the hand-written format:
mechanism, real trade-offs, a runnable standard-library example with its
exact output, a debugging case, five answered follow-ups, a spoken answer and
a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "test-unit": {
        "depth": "full",
        "intro": (
            "In one sentence: a unit test pins one behaviour with a fast, deterministic "
            "check, so a refactor that breaks it fails in milliseconds and the failure names "
            "the rule, not the line. This lesson covers the mechanism, the trade-offs, "
            "working code, a red-to-green bug and the follow-ups."
        ),
        "what": (
            "A unit test calls one small unit - a function, a method, a pure module - with "
            "controlled inputs and asserts on its observable result: the return value, the "
            "raised error, or the state it owns. It crosses no network, database, clock or "
            "filesystem boundary; when a collaborator must appear, it is replaced by a double "
            "(see the mocks topic). Fast, isolated and repeatable: the same result on every "
            "machine, every run."
        ),
        "why": (
            "The suite below has four tests. Version 1 of the parser passes three and fails "
            "exactly one, with the message 'mixed units: ValueError: ...'. That message is the "
            "whole value proposition: without it, '90m' and '2h' working would hide '1h30m' "
            "being broken until a user typed it. Unit tests also make refactoring safe - "
            "version 2 changes the algorithm completely and the unchanged tests prove the "
            "behaviour survived - and they document edge cases better than comments because "
            "they execute."
        ),
        "where": [
            "Parsers and formatters: durations, dates, money, phone numbers",
            "Scoring and ranking functions with weights and cut-offs",
            "Eligibility rules with many branches and verdicts",
            "State machines and status transitions",
            "Pure transforms in a data pipeline: chunking, normalisation, dedupe keys",
        ],
        "how": [
            "Name the behaviour and the condition, not the function: 'mixed units add up', not 'test_parse_2'.",
            "Arrange the smallest input that shows the behaviour; avoid a fixture when a literal will do.",
            "Act once per test.",
            "Assert on the observable result - return value, raised error, persisted state - not on private attributes.",
            "Keep one reason to fail: if the assertion message needs 'and', split the test.",
            "Cover the edges explicitly: empty, zero, boundary, invalid input, duplicate input.",
            "Run the test red first and read the failure: a test that has never failed has not been shown to test anything.",
            "Keep it deterministic: no wall clock, randomness, network or shared mutable state; inject or seed what you cannot remove.",
        ],
        "tradeoffs": [
            "Isolation vs realism: units are fast and precise but cannot catch wiring bugs; integration tests cover those.",
            "Granularity: one big test is cheap to write but reports vaguely; many small tests diagnose precisely but cost more setup.",
            "Doubles vs real small objects: mocks isolate but couple the test to call shape; fakes keep behaviour (see the mocks topic).",
            "Coverage number vs assertion quality: a test can execute every line and assert nothing.",
            "Test-first vs test-after: TDD drives design but can slow exploration; a regression test after a real bug is non-negotiable.",
            "Table-driven tests: compact and easy to extend, but a failure is harder to attribute unless each row has an id.",
        ],
        "architecture": [
            "code under test -> controlled inputs -> observable output",
            "test case: arrange -> act -> assert, with a message that prints the actual value",
            "runner: collects the cases, reports pass/fail, never aborts the suite on the first crash",
            "feedback loop: red -> green -> refactor, with the whole suite run on every save",
        ],
        "worked_example": (
            "Version 1 handles '90m' and '2h' but fails '1h30m': it only looks at the last "
            "character, so it calls int('1h30') and raises. The suite reports 3 passed, 1 "
            "failed and names mixed units. Version 2 scans left to right, accumulating a "
            "number and applying it when the unit arrives; the same four tests now all pass. "
            "Nothing in the test file changed between runs - only the implementation did. "
            "That is the point: assert behaviour, then refactor freely."
        ),
        "skeleton": """def parse_duration(text):
    \"\"\"'90m' -> 90, '2h' -> 120, '1h30m' -> 90. Raise ValueError otherwise.\"\"\"
    # TODO: scan left to right, accumulate digits, apply the unit
    ...


def test_mixed_units(parse):
    # TODO: one behaviour, one assertion, a message that prints the actual value
    ...


def test_empty_is_rejected(parse):
    # TODO: assert the error contract, not the error text
    ...


TESTS = [
    ("mixed units", test_mixed_units),
    ("empty input raises ValueError", test_empty_is_rejected),
]


def check(name, test, parse):
    # TODO: run one test, print PASS/FAIL, return 1 or 0
    ...


def suite(label, parse):
    # TODO: run every case and print 'N passed, M failed'
    ...
""",
        "implementation": """def parse_duration(text):
    \"\"\"Parse '90m', '2h' or '1h30m' into minutes.\"\"\"
    text = (text or "").strip()
    if not text:
        raise ValueError("empty duration")
    total, number = 0, ""
    for char in text:
        if char.isdigit():
            number += char
        elif char in "hm" and number:
            total += int(number) * (60 if char == "h" else 1)
            number = ""
        else:
            raise ValueError(f"bad duration: {text!r}")
    if number:
        raise ValueError(f"missing unit in {text!r}")
    return total


def parse_duration_v1(text):
    \"\"\"First attempt: handles one unit only.\"\"\"
    text = (text or "").strip()
    if text.endswith("m"):
        return int(text[:-1])
    if text.endswith("h"):
        return int(text[:-1]) * 60
    raise ValueError(f"bad duration: {text!r}")


def test_minutes_only(parse):
    assert parse("90m") == 90, f"expected 90, got {parse('90m')!r}"


def test_hours_only(parse):
    assert parse("2h") == 120, f"expected 120, got {parse('2h')!r}"


def test_mixed_units(parse):
    assert parse("1h30m") == 90, f"expected 90, got {parse('1h30m')!r}"


def test_empty_is_rejected(parse):
    try:
        parse("")
    except ValueError:
        return
    raise AssertionError("expected ValueError for empty input")


TESTS = [
    ("minutes only", test_minutes_only),
    ("hours only", test_hours_only),
    ("mixed units", test_mixed_units),
    ("empty input raises ValueError", test_empty_is_rejected),
]


def check(name, test, parse):
    try:
        test(parse)
    except AssertionError as exc:
        print(f"FAIL  {name}: {exc}")
        return 0
    except Exception as exc:  # noqa: BLE001 - report, do not stop the suite
        print(f"FAIL  {name}: {type(exc).__name__}: {exc}")
        return 0
    print(f"PASS  {name}")
    return 1


def suite(label, parse):
    print(label)
    passed = sum(check(name, test, parse) for name, test in TESTS)
    print(f"{passed} passed, {len(TESTS) - passed} failed")
    print()


suite("parse_duration v1", parse_duration_v1)
suite("parse_duration v2", parse_duration)
""",
        "line_notes": [
            "Each test takes the parser as an argument, so the same suite runs against v1 and v2: a test tied to one implementation is not a behaviour test.",
            "The assertion message prints the actual value. A failure should tell you what happened, not just that something did.",
            "test_empty_is_rejected asserts the error contract, not the error text, so rewording the message cannot break it.",
            "The harness catches AssertionError and every other exception: a crash is a failure, not an aborted run.",
            "Nothing here touches time, randomness, network or a database, so the result is identical on every machine and every run.",
        ],
        "expected_output": """parse_duration v1
PASS  minutes only
PASS  hours only
FAIL  mixed units: ValueError: invalid literal for int() with base 10: '1h30'
PASS  empty input raises ValueError
3 passed, 1 failed

parse_duration v2
PASS  minutes only
PASS  hours only
PASS  mixed units
PASS  empty input raises ValueError
4 passed, 0 failed

""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test is green but the code is wrong. Example: someone writes "
            "`assert parse('1h30m')` or `assert isinstance(parse('1h30m'), int)` - both pass "
            "when the parser returns 60, because a non-zero int is truthy and is an int. "
            "Diagnose by asking what the assertion actually proves: print the actual value, "
            "then replace the weak assertion with equality against a known expected value. "
            "Next, check the test would fail for the bug: temporarily break the code and "
            "confirm red before green. Then add the boundary cases the weak test skipped "
            "(empty, zero, unit-less input). A test you have never seen fail is a comment "
            "with syntax."
        ),
        "followups": [
            {
                "q": "What makes a good unit test name?",
                "a": "It describes the behaviour and the condition, and reads as a sentence: 'mixed units add up' or 'empty input raises ValueError'. When it fails in CI, the name plus the assertion message should tell you which rule broke without opening the file.",
            },
            {
                "q": "What is the difference between a unit test and an integration test?",
                "a": "The boundary crossed. A unit test exercises one unit with real collaborators absent or replaced; an integration test exercises real wiring - database, HTTP layer, serialisation, dependency injection. Both are valuable: units localise a logic bug, integration tests catch the bug where your code meets the framework or the SQL.",
            },
            {
                "q": "How do you test something that depends on time or randomness?",
                "a": "Inject the dependency: pass a clock function or a seed instead of calling datetime.now() or random inside. Freeze time or seed the generator in the test, assert on the exact result, and never sleep. If the value is genuinely nondeterministic, assert an invariant or a range, and make the test say why exactness is impossible.",
            },
            {
                "q": "Does 100% coverage mean the tests are good?",
                "a": "No. Coverage says which lines or branches executed, not which behaviours were asserted. A test can call a function and assert nothing, and a missed edge case can sit on a covered line. Track branch coverage as a floor, review the assertions, and prefer a regression test for every real bug over a coverage number.",
            },
            {
                "q": "How do you decide what to unit test?",
                "a": "Prioritise logic with branches and edge cases, core invariants (money, eligibility, scoring), and every bug that ever escaped. Skip trivial getters, framework glue and code whose only bug would be wiring - that is what integration tests are for.",
            },
        ],
        "spoken_answer": (
            "A unit test pins one behaviour of one small piece of logic with a fast, "
            "deterministic check. I arrange the smallest input, act once, and assert on the "
            "observable result - the return value, the error, or the state - with a message "
            "that prints the actual value. I keep one reason to fail per test and cover the "
            "edges explicitly: empty, zero, boundary, invalid. I run it red first, because a "
            "test that has never failed has not been shown to test anything. In this repo the "
            "unit tests avoid the network and the clock, set the environment before app "
            "imports because Settings is cached, and use a deterministic fake when a model "
            "would otherwise be involved. The trade-off is realism: units catch logic bugs "
            "cheaply, integration tests catch wiring bugs, and I want both."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py sets JOB_AGENT_DATA_DIR, OLLAMA_HOST and SMTP_ENABLED before any app import. Why must that happen before the imports?",
                "a": "Because app/config.py caches Settings with @lru_cache(maxsize=1), and app/db/base.py creates the SQLAlchemy engine at import time from those settings. Set the environment afterwards and the cached settings and the engine still point at the real data directory and database. The fixture file says so explicitly: 'Must be set before any app import'. That is unit-test isolation at the process boundary, not a mock.",
            },
            {
                "q": "tests/test_eligibility.py asserts result.verdict and inspects result.checks and result.reasons rather than calling private helpers. Why is that the right level?",
                "a": "Because the verdict and its reasons are the contract the rest of the app depends on. Private helpers can be renamed or restructured freely; if the tests called them directly, a refactor would break tests without changing behaviour. The helper _run in that file builds the input, and each test names one listing scenario - BCA eligible, B.Tech-only not eligible, completed MCA fails for a pursuing candidate - so a failure names the rule.",
            },
            {
                "q": "tests/test_coach_judging.py defines a FakeJudge instead of calling the real model. What is it testing?",
                "a": "The plumbing of evaluate_answer: that a judge's verdict is turned into the right evaluation result, not whether the model judges well. A fake is deterministic and free, so the test is fast and cannot flake. The real model belongs in an evaluation set with recorded answers, not in a unit test.",
            },
            {
                "q": "tests/test_integrations.py calls get_settings.cache_clear() around a monkeypatched JOB_AGENT_DATA_DIR. Why is monkeypatch alone not enough?",
                "a": "Because @lru_cache(maxsize=1) on get_settings means the first call wins for the whole process: changing the environment later does not re-run load_settings. The test clears the cache before and in a finally block after, so it sees the temp directory and does not leak its settings into later tests. This is one of the most common hidden-state bugs in test suites.",
            },
            {
                "q": "tests/test_coach_coding.py parametrises every reference solution from EXERCISES with ids=lambda e: e['slug']. Why is that better than one test with a loop?",
                "a": "Each exercise becomes its own test result: a failure names the slug, the rest still run, and the runner can retry or report per exercise. A loop aborts on the first failure and hides which other exercises would also fail. The same reasoning applies to any large table of cases.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a boundary test for '0m' and one for a unit-less "
            "'90', and make both pass without weakening the empty-input check. Finally break "
            "parse_duration on purpose (return total + 1) and confirm the suite goes red for "
            "the right reason."
        ),
        "common_errors": [
            "Asserting that nothing raised instead of asserting the value: passes for wrong answers.",
            "Several behaviours in one test, so the first failure hides the rest.",
            "Depending on the wall clock, dict ordering, hash randomisation or the network.",
            "Testing private helpers, then paying for every refactor.",
            "Never running the test red, so it may not test anything at all.",
            "Sharing mutable fixtures between tests and inheriting their order dependence.",
        ],
        "modifications": [
            "Replace the four hand-written cases with a table of (input, expected or error) rows and compare the failure messages.",
            "Add a test for a whitespace-only string and decide whether it should behave like empty.",
            "Make the harness report the first failing input only, then all failures, and compare which is more useful while debugging.",
        ],
        "challenge": (
            "Turn parse_duration into a table-driven suite with ids, add a hypothesis-style "
            "invariant without third-party libraries (for example: for any total minutes, "
            "formatting as f'{h}h{m}m' then parsing returns the total), and explain which "
            "failure messages you gained and lost compared with the named tests."
        ),
        "interview": [
            {"q": "What makes a unit test valuable rather than just present?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you test time-dependent or random code?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you write an integration test instead?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-mocking": {
        "depth": "full",
        "intro": (
            "In one sentence: a test double replaces a real collaborator at a boundary, and the "
            "kind of double you choose decides what the test can actually prove. This lesson "
            "covers the mechanism, the trade-offs, working code, a mock-that-proves-nothing bug "
            "and the follow-ups."
        ),
        "what": (
            "Four common doubles: a stub returns canned data; a mock records calls and can be "
            "asserted on them; a spy is a real object that also records; a fake is a working "
            "lightweight implementation - an in-memory repository instead of a database. They "
            "all stand in for a collaborator, but only a fake preserves the collaborator's "
            "behaviour, so only a fake can prove that data really persisted."
        ),
        "why": (
            "Real collaborators are slow, flaky, costly or dangerous: SMTP sends mail, a payment "
            "gateway moves money, an LLM is nondeterministic. Doubles keep tests fast and "
            "deterministic. The trap is doubling the thing you are supposed to be testing: the "
            "Mock in the code records save('b@example.test') while storing nothing, and a test "
            "that only asserts the call passes even when the real repository would reject the "
            "row. The fake shows the difference: it actually keeps the email, so the test can "
            "read it back."
        ),
        "where": [
            "Payment and email gateways: never hit them in tests",
            "Repositories: a fake over a dict instead of a database",
            "HTTP APIs: a fake client with canned responses",
            "Clocks, randomness and file systems: injectable fakes",
            "LLM judges: a deterministic fake for plumbing tests",
        ],
        "how": [
            "Name the boundary first: network, database, clock, filesystem, model, payment.",
            "Prefer a fake when your code depends on the collaborator's behaviour (a repository you write and read).",
            "Use a stub when you only need to force a return value or an error path.",
            "Use a mock or spy when the interaction itself is the contract: exactly one email, with this body.",
            "Patch where the name is used, not where it was defined.",
            "Assert outcomes first - what persisted, what was returned - and interactions second.",
            "Keep the double faithful to the real interface; a double that accepts anything hides bugs.",
        ],
        "tradeoffs": [
            "Mocks isolate the unit but couple the test to call shape; a refactor that keeps behaviour can still break the test.",
            "Fakes are realistic and reusable but need maintenance and can drift from the real implementation.",
            "Stubs are simple but may encode a scenario the real service never produces.",
            "Patching module globals is convenient but hides wiring; constructor injection makes the boundary explicit.",
            "Too few doubles means slow, flaky tests; too many means confident tests of nothing.",
            "Contract tests against the real interface keep a fake honest at a cost.",
        ],
        "architecture": [
            "service under test -> collaborator interface -> double",
            "stub: canned return or error; mock/spy: records calls; fake: real behaviour in memory",
            "boundary: network, database, clock, filesystem, model",
            "patch target: the attribute looked up at call time, not the definition site",
        ],
        "worked_example": (
            "The fake repository prints the persisted row and can be read back. The Mock prints "
            "call('b@example.test') but is not a MemoryRepo, so nothing can be read back: the "
            "assertion proves the call, not the effect. The stub raises TimeoutError and the "
            "service's error branch runs exactly once. Patching gateway.send changes send_now "
            "to 'queued' because send_now looks the attribute up at call time, while "
            "bound_send still returns 'sent:d@example.test' because it captured the function "
            "object earlier. That single contrast explains most 'the mock did not work' bugs."
        ),
        "skeleton": """from unittest.mock import Mock, patch


class MemoryRepo:
    # TODO: a fake with a real rows list and save()
    ...


class SignupService:
    def __init__(self, repo, gateway):
        ...

    def signup(self, email):
        # TODO: validate, save, send
        ...


# TODO: show a fake persisting, a Mock only recording, a stub raising, and patch-at-use-site
""",
        "implementation": """from unittest.mock import Mock, patch


class MemoryRepo:
    \"\"\"A fake: a real, tiny implementation with no database.\"\"\"

    def __init__(self):
        self.rows = []

    def save(self, email):
        self.rows.append(email)


class EmailGateway:
    def send(self, to, body):
        return f"sent:{to}"


class SignupService:
    def __init__(self, repo, gateway):
        self.repo = repo
        self.gateway = gateway

    def signup(self, email):
        if "@" not in email:
            raise ValueError("invalid email")
        self.repo.save(email)
        return self.gateway.send(email, "welcome")


print("== fake: a working in-memory repo ==")
repo = MemoryRepo()
service = SignupService(repo, EmailGateway())
print("result:", service.signup("a@example.test"))
print("persisted rows:", repo.rows)

print("== mock: asserts calls, not behaviour ==")
mock_repo = Mock()
service = SignupService(mock_repo, EmailGateway())
service.signup("b@example.test")
print("save called with:", mock_repo.save.call_args_list)
print("is it a real repo?", isinstance(mock_repo, MemoryRepo))

print("== stub: force an error path ==")
stub = Mock()
stub.send.side_effect = TimeoutError("smtp timeout")
try:
    SignupService(MemoryRepo(), stub).signup("c@example.test")
except TimeoutError as exc:
    print("handled:", exc)
print("send attempts:", stub.send.call_count)

print("== patch where it is used ==")
gateway = EmailGateway()


def send_now(to):
    return gateway.send(to, "now")


bound_send = gateway.send

with patch.object(gateway, "send", return_value="queued"):
    print("module lookup:", send_now("d@example.test"))
    print("bound reference:", bound_send("d@example.test", "now"))
""",
        "line_notes": [
            "MemoryRepo is a fake, not a mock: it stores data, so a test can assert what was saved.",
            "Mock() invents an attribute for any name, so `mock_repo.rows` would never raise AttributeError - which is why 'it has rows' proves nothing.",
            "stub.send.side_effect = TimeoutError(...) forces the error branch deterministically, without a slow or real timeout.",
            "bound_send = gateway.send captures the function object; patching the attribute later cannot change it.",
            "patch.object(gateway, 'send', ...) replaces the attribute for the with block and restores it afterwards.",
        ],
        "expected_output": """== fake: a working in-memory repo ==
result: sent:a@example.test
persisted rows: ['a@example.test']
== mock: asserts calls, not behaviour ==
save called with: [call('b@example.test')]
is it a real repo? False
== stub: force an error path ==
handled: smtp timeout
send attempts: 1
== patch where it is used ==
module lookup: queued
bound reference: sent:d@example.test
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a test with a patched collaborator passes locally but the same path fails "
            "in production. Diagnose in this order. (1) Is the patch target the name the code "
            "actually looks up? If the module did `from gateway import send`, patching "
            "gateway.send changes nothing; patch module_that_uses.send. (2) Does the double "
            "behave enough like the real thing? A Mock accepts any argument and returns a Mock; "
            "the real repository validates and can raise. Replace it with a fake or the real "
            "in-memory implementation and assert on state. (3) Is the assertion about a call "
            "instead of an outcome? Call assertions survive a broken implementation as long as "
            "the call happens. Add an outcome assertion. (4) Check the mock is not silently a "
            "new child: mock_repo.sav(email) (typo) creates a second child and never fails. "
            "Use spec=MemoryRepo or autospec so wrong names raise."
        ),
        "followups": [
            {
                "q": "What is the difference between a stub, a mock, a spy and a fake?",
                "a": "A stub supplies canned answers; a mock records calls and is asserted on them; a spy wraps a real object and records while behaving; a fake is a small working implementation, such as an in-memory repository. Choose by what the test must prove: behaviour -> fake, interaction contract -> mock or spy, error path -> stub.",
            },
            {
                "q": "Why patch where it is used rather than where it is defined?",
                "a": "Python binds names at import time. If a module does `from gateway import send`, its global `send` points at the original function; patching gateway.send replaces a different name. Patch the attribute on the module that looks it up at call time, which is why the code's send_now sees the patch but the earlier bound reference does not.",
            },
            {
                "q": "When is a mock the right choice?",
                "a": "When the interaction is the contract: exactly one email must be sent, with this recipient and body; a payment must be authorised once; a retry must call the API twice and not three times. For anything where you care about the result rather than the call, prefer a fake or the real in-memory collaborator.",
            },
            {
                "q": "How do you keep a fake honest?",
                "a": "Run the same contract test suite against the fake and the real implementation, keep the fake's interface small, and fail loudly on anything the real one rejects. If the fake drifts, the contract tests catch it. An in-memory database with the same schema is more honest than a dict pretending to be one.",
            },
            {
                "q": "What is wrong with asserting every call a collaborator receives?",
                "a": "It turns the test into a description of the current implementation: reorder two independent calls or extract a helper and the test fails although behaviour is unchanged. Assert only the interactions that are part of the contract, and assert outcomes for the rest.",
            },
        ],
        "spoken_answer": (
            "A test double replaces a collaborator at a boundary, and the kind matters. A stub "
            "returns canned data, a mock records calls so I can assert on them, a spy behaves "
            "and records, and a fake is a small working implementation - an in-memory "
            "repository instead of a database. I prefer fakes when the code depends on "
            "behaviour, because only a fake can prove persistence, and mocks when the "
            "interaction itself is the contract, like sending exactly one email. I patch where "
            "the name is used, not where it is defined, because Python binds names at import "
            "time. And I keep doubles faithful: a Mock that accepts anything hides typos, so I "
            "use spec or a real fake."
        ),
        "project_drill": [
            {
                "q": "tests/test_ats.py defines FakeHttp, FakeClient and FakeResponse instead of patching every httpx call. Why is the fake at that boundary better?",
                "a": "Because the parser depends on HTTP behaviour - status codes, JSON payloads, pagination - not on httpx specifically. The fake implements get() with canned responses and records calls, so the test is deterministic, needs no network and does not break when the HTTP client changes. Patching each call site would couple the tests to the client library and the exact call sequence.",
            },
            {
                "q": "tests/test_coach_judging.py and tests/test_coach_evaluation.py both define a FakeJudge with name = 'fake'. Why a fake rather than mocking the model client?",
                "a": "The judge is the boundary: evaluate_answer only needs something with a judge(question, answer) method that returns a verdict dict. The fake keeps the tests deterministic and free, and the test then measures the scoring plumbing. Mocking a deep client would assert implementation details of the model call instead.",
            },
            {
                "q": "tests/conftest.py sets OLLAMA_HOST to an unreachable port and SMTP_ENABLED to 0 instead of mocking those services. What kind of double is that?",
                "a": "Configuration-level stubbing: the real code path runs, but it cannot reach a live service, so a test that accidentally depends on one fails fast instead of hanging or sending mail. It is less precise than a fake but catches accidental integration, and it requires no knowledge of the client internals.",
            },
            {
                "q": "tests/test_integrations.py monkeypatches gmail_tools.httpx.post. Why that attribute rather than a patch on the httpx module itself?",
                "a": "Because gmail.py imported the httpx module and calls httpx.post; the lookup happens through gmail_tools.httpx at call time. Patching there changes exactly what the code under test sees, and the patch is undone afterwards. The same file also clears get_settings.cache_clear() around an env change - two different pieces of hidden state handled explicitly.",
            },
            {
                "q": "app/config.py caches get_settings with @lru_cache(maxsize=1). What does that do to a test that monkeypatches an environment variable?",
                "a": "Nothing unless the cache is cleared: the first call in the process already built Settings from the old environment. The correct pattern is monkeypatch.setenv(...) then get_settings.cache_clear(), and clear again in a finally block so later tests do not inherit the patched settings. That is exactly what tests/test_integrations.py does around JOB_AGENT_DATA_DIR.",
            },
        ],
        "exercise": (
            "Run the code, then replace the Mock repository with a fake that rejects a duplicate "
            "email. Add a test that signs up the same address twice and asserts the second call "
            "raises. Then restore the Mock and explain which failure the mock version cannot see."
        ),
        "common_errors": [
            "Patching where the function is defined instead of where it is used.",
            "Mocking the very thing under test, then asserting the mock was called.",
            "Asserting every call, so refactors break tests without behaviour changing.",
            "Using a bare Mock without spec, so a typo silently creates a new child mock.",
            "Letting a double accept impossible inputs the real collaborator would reject.",
            "Forgetting to undo a patch or clear a cache, leaking state into later tests.",
        ],
        "modifications": [
            "Add spec=MemoryRepo to the Mock and show that mock_repo.sav(...) now raises.",
            "Replace the stub with a fake gateway that fails only for one address, and test both branches.",
            "Move the patch target from gateway.send to a module-level `from` import and observe the patch stop working.",
        ],
        "challenge": (
            "Write one contract test suite for a repository interface, run it against both "
            "MemoryRepo and a SQLite-backed implementation, and explain which bugs the shared "
            "contract catches that a Mock-based test would miss."
        ),
        "interview": [
            {"q": "When do you mock and when do you use a fake?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does patching the wrong target make a mock test pass?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you test an external payment integration?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-url-shortener": {
        "depth": "full",
        "intro": (
            "In one sentence: a URL shortener is a read-heavy key-value service - map a short "
            "code to a long URL, redirect fast, and count the click without blocking the "
            "redirect. This lesson covers the mechanism, the trade-offs, working code, a "
            "cache-and-collision bug and the follow-ups."
        ),
        "what": (
            "A service with two paths. Write: accept a long URL (and optionally a custom "
            "alias), allocate a unique short code, store code -> URL with an owner and an "
            "expiry. Read: look the code up and redirect, usually with a cache in front, and "
            "record the click. Analytics, abuse handling and expiry hang off those two paths. "
            "The code is either a representation of an id (base62) or a truncated hash/random "
            "string with collision handling."
        ),
        "why": (
            "It is the canonical read-heavy design problem: one write is followed by thousands "
            "of redirects, so the read path decides the architecture. It also forces the "
            "uniqueness question - a collision does not return an error, it sends a user to "
            "the wrong site - and the analytics question, where doing the work inline makes "
            "the redirect slower. Those three tensions appear in almost every public service."
        ),
        "where": [
            "Marketing and campaign links with click tracking",
            "SMS and QR codes, where every character counts",
            "Internal permalinks that must survive document moves",
            "Link management with custom aliases and expiry",
            "Any public write endpoint that must resist abuse",
        ],
        "how": [
            "Requirements: create, redirect, custom alias, expiry, analytics, abuse limits.",
            "Estimate: reads dominate writes by roughly 100:1, so cache the hot redirects.",
            "API: POST /links returns the code; GET /{code} redirects; a stats endpoint reads aggregates.",
            "Allocate a code: a counter encoded in base62 (unique, short, guessable), a truncated hash with collision retry (opaque), or a pre-generated key pool.",
            "Store with a unique constraint on code; the constraint, not a check-then-insert, is the real guard.",
            "Redirect: cache -> store -> 301/302, then enqueue a click event.",
            "Aggregate clicks asynchronously: queue -> worker -> per-day counters.",
            "Expire with a TTL or a sweeper, and invalidate the cache on delete.",
        ],
        "tradeoffs": [
            "Counter ids: short, collision-free, but enumerable and they leak volume; hashes are opaque but need retry logic.",
            "301 (permanent, cached by browsers) is faster but loses repeats from analytics; 302 measures every hit.",
            "Caching hot links cuts latency and database load but adds staleness after deletes and updates.",
            "Synchronous analytics is accurate and slow; asynchronous is fast and can drop events under load.",
            "Custom aliases delight users but invite squatting and impersonation, so they need moderation.",
            "One relational table is simple and consistent; a KV store scales reads but weakens queries and secondary indexes.",
        ],
        "architecture": [
            "write path: validate URL and alias -> allocate code -> unique insert -> return short URL",
            "read path: code -> cache -> store -> redirect response + click event",
            "analytics: event queue -> aggregator -> per-link/day counters",
            "expiry: TTL column + sweeper, or store-level TTL, plus cache invalidation",
        ],
        "worked_example": (
            "Six base62 characters give 62^6 = 56,800,235,584 codes; at 1,000 creates per second "
            "that is about 657 days before exhaustion, which is why the length is a capacity "
            "decision, not a style one. In the code, resolving 'docs' twice costs one database "
            "read and one cache hit, and the click counter shows 2 - the cache must not skip "
            "the counter. The custom alias 'docs' collides with the generated namespace only if "
            "generated codes could spell it; sharing one dictionary and one unique constraint "
            "makes the collision impossible to miss."
        ),
        "skeleton": """import re

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def to_base62(number):
    # TODO: repeated divmod by 62, most significant digit first
    ...


def from_base62(code):
    # TODO: inverse of to_base62
    ...


class Shortener:
    def __init__(self):
        # TODO: id counter, url store, click counters, cache
        ...

    def create(self, url, alias=None):
        # TODO: validate the alias, reject duplicates, allocate a code
        ...

    def resolve(self, code):
        # TODO: cache first, then store; count the click in both cases
        ...
""",
        "implementation": """import re

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALIAS = re.compile(r"^[a-z0-9-]{3,16}$")


def to_base62(number):
    if number == 0:
        return ALPHABET[0]
    digits = []
    while number:
        number, rest = divmod(number, len(ALPHABET))
        digits.append(ALPHABET[rest])
    return "".join(reversed(digits))


def from_base62(code):
    number = 0
    for char in code:
        number = number * len(ALPHABET) + ALPHABET.index(char)
    return number


class Shortener:
    def __init__(self, cache_size=2):
        self._next_id = 0
        self._urls = {}
        self._clicks = {}
        self._cache = {}
        self._cache_size = cache_size
        self.db_reads = 0
        self.cache_hits = 0

    def create(self, url, alias=None):
        if alias is not None:
            if not ALIAS.match(alias):
                raise ValueError(f"invalid alias: {alias!r}")
            if alias in self._urls:
                raise ValueError(f"alias already taken: {alias!r}")
            code = alias
        else:
            while True:
                self._next_id += 1
                code = to_base62(self._next_id)
                if code not in self._urls:
                    break
        self._urls[code] = url
        self._clicks[code] = 0
        return code

    def resolve(self, code):
        if code in self._cache:
            self.cache_hits += 1
            self._clicks[code] += 1
            return self._cache[code]
        self.db_reads += 1
        url = self._urls.get(code)
        if url is None:
            return None
        if len(self._cache) >= self._cache_size:
            self._cache.pop(next(iter(self._cache)))  # naive FIFO eviction
        self._cache[code] = url
        self._clicks[code] += 1
        return url


store = Shortener(cache_size=2)
first = store.create("https://example.com/a/very/long/path")
second = store.create("https://example.com/b")
print("codes:", first, second)
print("decode:", from_base62(first), from_base62(second))
print("base62(12345):", to_base62(12345))
print("custom:", store.create("https://example.com/docs", alias="docs"))
try:
    store.create("https://example.com/other-docs", alias="docs")
except ValueError as exc:
    print("collision:", exc)
try:
    store.create("https://example.com/api", alias="api/v1")
except ValueError as exc:
    print("invalid alias:", exc)
print("resolve:", store.resolve("docs"))
print("resolve again:", store.resolve("docs"))
print("cache hits:", store.cache_hits, "| db reads:", store.db_reads)
print("unknown:", store.resolve("missing"))
print("clicks:", store._clicks)
print("6-char capacity:", len(ALPHABET) ** 6)
print("roundtrip:", from_base62(to_base62(123456)) == 123456)
""",
        "line_notes": [
            "base62 keeps the code short and URL-safe; the id is the source of truth and the code is its representation.",
            "from_base62 exists to debug and to map a code back to an id - a shortener that only encodes is hard to investigate.",
            "Custom aliases share the generated namespace, so one dictionary and one uniqueness check cover both.",
            "The alias regex rejects 'api/v1' because a slash would change the route, not just the value.",
            "The cache is checked before the store, but the click counter is incremented in both branches: analytics must not be a cache side effect.",
            "FIFO eviction is naive; an LRU would keep the genuinely hot links.",
        ],
        "expected_output": """codes: 1 2
decode: 1 2
base62(12345): 3d7
custom: docs
collision: alias already taken: 'docs'
invalid alias: invalid alias: 'api/v1'
resolve: https://example.com/docs
resolve again: https://example.com/docs
cache hits: 1 | db reads: 1
unknown: None
clicks: {'1': 0, '2': 0, 'docs': 2}
6-char capacity: 56800235584
roundtrip: True
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a link that was deleted still redirects, or a newly created alias "
            "sometimes redirects to the previous owner's URL. Diagnose before changing "
            "anything: print the cache entry, the database row and the response for the same "
            "code. Three common causes. (1) The cache was not invalidated on delete or "
            "re-create, so it serves the old value until TTL; fix by invalidating on every "
            "write, or by short TTLs plus accept staleness. (2) Uniqueness was enforced by a "
            "check-then-insert in application code, and two concurrent requests both passed "
            "the check; fix with a unique index and retry on the constraint error - the "
            "database must be the arbiter. (3) Alias normalisation differs between create and "
            "resolve ('Docs' stored, 'docs' looked up), so two rows exist; fix by normalising "
            "once at the boundary. Re-run the same code before and after each fix."
        ),
        "followups": [
            {
                "q": "Why base62 rather than hex or base64?",
                "a": "Base62 uses only alphanumerics, so the code is safe in a path, a query string, an SMS and a QR code without escaping. Hex is longer for the same id space (16 vs 62 symbols), and base64 brings '+', '/' and '=' which are awkward or reserved in URLs. The alphabet is a compatibility choice as much as a capacity one.",
            },
            {
                "q": "301 or 302 for the redirect?",
                "a": "302 (or 307) if clicks matter: the browser asks again, so every hit reaches you. 301 lets the browser and intermediaries cache permanently - fewer requests, less analytics, and a deleted or changed link may keep resolving in someone's browser. Most shorteners choose 302 and pay the extra request.",
            },
            {
                "q": "How do you guarantee uniqueness under concurrent creates?",
                "a": "The database: a unique index on code plus retry on the constraint violation. A counter allocated in one transaction is also safe if the sequence is atomic. A check-then-insert in Python is a race - two requests can both see the code free. For hash-based codes, catch the duplicate and try the next salt or a longer prefix.",
            },
            {
                "q": "How would you scale the read path to millions of redirects per second?",
                "a": "Cache aggressively: a CDN or edge cache for the hottest codes, an in-process LRU, then Redis, then the database as the source of truth. Keep the redirect handler tiny and push click events to a queue. Read replicas help cold misses, and a KV store can replace the relational lookup if you do not need secondary indexes on the hot path.",
            },
            {
                "q": "How do you handle expiry and deletion?",
                "a": "Store an expires_at column, treat expired rows as missing at read time, and run a sweeper for storage and a cache invalidation on delete. If the cache has a TTL, accept that a deleted link may redirect briefly and document it; if not, delete from both store and cache in the same operation. Analytics rows can outlive the link if the aggregate is kept separately.",
            },
        ],
        "spoken_answer": (
            "A URL shortener is a read-heavy key-value service: create maps a long URL to a "
            "unique short code, and redirect looks that code up. I would clarify requirements "
            "first - custom aliases, expiry, analytics, abuse - then size it: reads dominate "
            "writes, so the redirect path gets a cache. For codes I can use a counter in "
            "base62, which is short and collision-free but enumerable, or a truncated hash "
            "with collision retry, which is opaque. Uniqueness lives in a database unique "
            "index, never in a check-then-insert. Clicks go to a queue so the redirect stays "
            "fast. The interesting failures are cache staleness after delete and alias "
            "normalisation, and both are found by comparing cache, row and response for the "
            "same code."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py canonicalize_url lowercases the host, strips 'www.', drops tracking parameters and forces https. Why is that the same discipline a shortener needs for aliases?",
                "a": "Both decide identity. If 'Example.com/job?utm_source=x' and 'example.com/job' hash differently, the same job is stored twice; if 'Docs' and 'docs' are different aliases, the same short link has two owners. Canonicalise once at the boundary, then every key, lookup and uniqueness check agrees. The function is a concrete checklist for what 'the same URL' means.",
            },
            {
                "q": "hash_url in app/discovery/base.py returns the full sha256 hex digest. Why not truncate it to 7 characters and use it as the short code?",
                "a": "Because a truncated hash has collisions and a collision here is silent misdirection: two jobs or links share a key. The full digest makes collision negligible and is used only as an internal identity. A short code is a user-facing identifier, so it needs either a counter or an explicit collision check and retry - the birthday bound at 7 base62 characters is small enough to matter at scale.",
            },
            {
                "q": "app/notifications/telegram.py builds a dedupe key as sha256(url)[:16]. Why is a truncated hash acceptable there but not for a redirect code?",
                "a": "The consequence of a collision differs. The dedupe key only decides whether to send a duplicate notification: a collision suppresses one message, an annoyance but not a wrong destination. A redirect collision sends every user of one code to the wrong URL. The same technique is fine or not depending on what a collision costs.",
            },
            {
                "q": "app/db/models.py declares UniqueConstraint('job_id', 'profile_id', name='uq_one_application_per_job') and a unique score version. How does that relate to the shortener's alias check?",
                "a": "It is the same rule: uniqueness is enforced by the database, not by a Python if-statement. The application can still check first for a friendly error, but the constraint is what survives concurrency. A shortener should have exactly that on code.",
            },
            {
                "q": "app/api/routes.py keeps a single-entry TTL cache (_llm_cache) refreshed after 120 seconds. What does that design gain and what does it give up?",
                "a": "It gains cheap repeated reads and bounded staleness: at most two minutes old, one value in memory. It gives up freshness after a change and any per-key granularity - it caches one thing for everyone. A shortener cache is the same trade at a larger scale: shorter TTLs mean fresher deletes and more database reads; invalidation on write is more precise but more code.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then resolve the two generated codes once each before "
            "resolving 'docs' twice, and watch the FIFO cache evict. Explain the cache-hit "
            "count, then replace FIFO with LRU and re-run."
        ),
        "common_errors": [
            "Generating a random code and inserting without a uniqueness check.",
            "Enforcing uniqueness with a SELECT before INSERT instead of a unique index.",
            "Forgetting to count clicks on cache hits.",
            "Letting custom aliases skip normalisation and collide with generated codes.",
            "Caching forever and never invalidating on delete or update.",
            "Returning 301 and then wondering why analytics lose repeat clicks.",
        ],
        "modifications": [
            "Add expires_at and make resolve() return None for an expired link.",
            "Add an LRU cache (OrderedDict.move_to_end) and compare hits with the FIFO version on the same sequence.",
            "Add a per-IP create limit and decide what to return when it is exceeded.",
        ],
        "challenge": (
            "Implement a pre-generated key pool: a worker fills a queue with unused base62 "
            "codes, create pops one atomically, and a unique index catches any double use. "
            "Measure how many collisions the constraint sees when two consumers pop the same "
            "key, and explain why the index is still necessary."
        ),
        "interview": [
            {"q": "Design a URL shortener. Walk me through requirements, estimates and storage.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you generate unique short codes at scale?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you count clicks without slowing the redirect?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-sharding": {
        "depth": "full",
        "intro": (
            "In one sentence: sharding splits one logical dataset across independent nodes by a "
            "shard key, trading cross-shard simplicity for horizontal scale - and the hard part "
            "is not the split, it is choosing the key and moving data later. This lesson covers "
            "the mechanism, the trade-offs, working code, a hot-shard bug and the follow-ups."
        ),
        "what": (
            "Horizontal partitioning: each shard is a complete database holding a subset of the "
            "rows, and a router maps a key to a shard. Range sharding keeps ordered ranges (good "
            "for range scans, prone to hotspots); hash sharding spreads keys uniformly (good for "
            "writes, bad for range queries); directory sharding keeps an explicit mapping (flexible, "
            "but the directory is critical infrastructure). Each choice changes which queries are "
            "cheap."
        ),
        "why": (
            "A single node has limits on storage, write throughput and connection count. Sharding "
            "is the escape hatch when replication and caching are exhausted - but it multiplies "
            "operational cost: every query that spans keys becomes scatter-gather, transactions "
            "become two-phase or saga, unique constraints become global problems, and resharding "
            "moves real data. The code shows why the key matters: with modulo hashing, adding a "
            "node moved 754 of 1,000 keys; with a consistent-hash ring, only 272."
        ),
        "where": [
            "Multi-tenant SaaS where one tenant's rows must be isolated",
            "User data beyond one database's write capacity",
            "Time-series and event tables partitioned by time",
            "Search indexes split by document hash",
            "Message queues partitioned by consumer key",
        ],
        "how": [
            "Estimate: rows, bytes, read and write QPS per node, and the growth horizon.",
            "Choose a key: high cardinality, evenly distributed, present in most queries, stable.",
            "Pick a strategy: range for range queries, hash for even writes, directory for flexibility.",
            "Route in one layer - client, service or proxy - and make the mapping explicit.",
            "Co-locate related rows under the same key so joins stay local.",
            "Plan resharding before you need it: many logical shards over few physical nodes, consistent hashing, or backfill plus dual writes plus cutover.",
            "Handle hotspots, cross-shard queries, distributed transactions, global unique keys and per-shard migrations.",
            "Monitor per-shard QPS, size, latency and replication lag; an average hides a hot shard.",
        ],
        "tradeoffs": [
            "Range sharding: efficient range scans and simple splits, but sequential keys create a hot tail.",
            "Hash sharding: even spread, but every range query becomes scatter-gather.",
            "Directory sharding: move any key anywhere, at the cost of a lookup service on the critical path.",
            "More shards: more parallelism and isolation, more connections, migrations and operational surface.",
            "Resharding: consistent hashing moves less data but adds ring complexity; modulo is simple but moves almost everything.",
            "Co-location: local joins and transactions, but a hot tenant can drag its whole shard down.",
            "Shard early: avoid the limit but pay complexity before you need it; shard late: simpler, but the migration is urgent.",
        ],
        "architecture": [
            "client -> router (key -> shard map) -> shard database",
            "each shard: its own storage, indexes, replication and backup",
            "mapping: hash ring, range table or directory service",
            "migration: backfill -> dual writes -> verify -> cut over -> retire",
        ],
        "worked_example": (
            "One thousand keys over three nodes, then four. Modulo hashing moved 754 keys "
            "(75.4%) because almost every key's remainder changed. A 100-virtual-node ring moved "
            "272 (27.2%) - only the share the new node took - and its per-node counts were 219 "
            "to 272. Drop to four virtual nodes and the same keys split 107 to 500: virtual "
            "nodes are what smooth the ring. Range sharding by the last digit, with one tenant "
            "sending 500 requests, produced shard loads from 20 to 510: a hash ring does not "
            "fix a hot key, only a smarter key does."
        ),
        "skeleton": """import hashlib
from bisect import bisect_left
from collections import Counter


def position(key):
    # TODO: a stable hash, not Python's random hash()
    ...


class Ring:
    def __init__(self, nodes, vnodes=100):
        # TODO: build and sort (point, node) pairs
        ...

    def owner(self, key):
        # TODO: bisect and wrap around
        ...


def modulo_owner(key, nodes):
    ...


# TODO: compare keys moved when adding a node, distribution min/max, and a range-shard hotspot
""",
        "implementation": """import hashlib
from bisect import bisect_left
from collections import Counter


def position(key):
    return int(hashlib.md5(key.encode("utf-8")).hexdigest()[:8], 16)


class Ring:
    def __init__(self, nodes, vnodes=100):
        self.nodes = list(nodes)
        self.points = sorted(
            (position(f"{node}#{i}"), node) for node in self.nodes for i in range(vnodes)
        )
        self.positions = [point for point, _ in self.points]

    def owner(self, key):
        index = bisect_left(self.positions, position(key))
        return self.points[index % len(self.points)][1]


def modulo_owner(key, nodes):
    return nodes[position(key) % len(nodes)]


KEYS = [f"user:{i}" for i in range(1000)]
NODES = ["node-a", "node-b", "node-c"]

ring_before = Ring(NODES)
ring_after = Ring([*NODES, "node-d"])
ring_moved = sum(ring_before.owner(k) != ring_after.owner(k) for k in KEYS)
mod_moved = sum(
    modulo_owner(k, NODES) != modulo_owner(k, [*NODES, "node-d"]) for k in KEYS
)
print("keys:", len(KEYS))
print("modulo moved:", mod_moved)
print("ring moved:", ring_moved)

counts = Counter(ring_after.owner(k) for k in KEYS)
print("ring distribution:", sorted(counts.items()))
print("ring min/max:", min(counts.values()), max(counts.values()))

coarse = Ring([*NODES, "node-d"], vnodes=4)
coarse_counts = Counter(coarse.owner(k) for k in KEYS)
print("4-vnode min/max:", min(coarse_counts.values()), max(coarse_counts.values()))

traffic = Counter()
for tenant, requests in {"tenant-00": 500, **{f"tenant-{i:02d}": 10 for i in range(1, 20)}}.items():
    traffic[tenant[-1]] += requests
print("range shard min/max:", min(traffic.values()), max(traffic.values()))
""",
        "line_notes": [
            "md5 stands in for a cluster hash: deterministic across runs, unlike Python's salted hash().",
            "Each physical node owns many virtual-node points, which is what smooths the distribution.",
            "owner() bisects the ring and wraps with modulo, so a key past the last point lands on the first.",
            "Modulo remaps almost every key when the node count changes; the ring only moves the keys the new node takes over.",
            "min/max per shard quantifies imbalance that an average would hide.",
            "The range-shard counter shows that a hot key defeats even distribution: no hashing scheme fixes skew inside one key.",
        ],
        "expected_output": """keys: 1000
modulo moved: 754
ring moved: 272
ring distribution: [('node-a', 256), ('node-b', 219), ('node-c', 253), ('node-d', 272)]
ring min/max: 219 272
4-vnode min/max: 107 500
range shard min/max: 20 510
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: after onboarding one large tenant, one shard sits at 90% CPU while the "
            "others idle. Diagnose with per-shard metrics, not global averages: QPS, slow "
            "queries, row count and connection count per shard. If one key dominates, it is a "
            "hot key, and hashing cannot split it - options are splitting the tenant's rows "
            "with a suffix key, moving that tenant to its own shard, caching its reads, or "
            "changing the key to include a sub-entity. If every shard is hot but one is worse, "
            "check range boundaries: sequential ids create a hot tail. A second classic: adding "
            "a node caused a cache-miss storm because 75% of keys moved under modulo; the fix is "
            "consistent hashing (or a two-level mapping) and warming the cache before cutover."
        ),
        "followups": [
            {
                "q": "How do you choose a shard key?",
                "a": "High cardinality, even distribution, present in most queries, stable over time. User id is common because one user's data co-locates; tenant id isolates tenants; order id spreads writes but scatters customer queries. Write down the top five queries and check which key keeps them single-shard. If no key does, you accept scatter-gather or add a secondary index.",
            },
            {
                "q": "Range vs hash sharding?",
                "a": "Range keeps ordered data local, so range scans and time queries hit few shards, but monotonic keys concentrate writes on the tail. Hash spreads writes evenly but turns range queries into scatter-gather. Many systems combine them: hash for the primary key, a sort key inside each shard, or directory-based placement for the few big tenants.",
            },
            {
                "q": "How do you reshard without downtime?",
                "a": "Backfill the new shard while the old one serves, dual-write or stream changes, verify counts and checksums, then cut reads over behind a flag, then retire the old copy. Use many logical shards so the next move is small. The code's ring comparison is the argument: moving 27% is a migration, moving 75% is a rewrite.",
            },
            {
                "q": "What breaks when you shard?",
                "a": "Cross-shard joins and transactions, global unique constraints, foreign keys, aggregations and pagination that need a merge, per-shard migrations and backups, and any query that does not carry the shard key. Plan for them explicitly: co-locate, saga, globally unique id service, scatter-gather with a merge layer, and a migration tool that runs per shard.",
            },
            {
                "q": "Why virtual nodes?",
                "a": "One ring position per node gives uneven ownership with a small node count. Many positions per node average out the variance, as the 100-vnode vs 4-vnode min/max shows (219-272 vs 107-500). The cost is more ring entries and slightly more bookkeeping; the benefit is that adding or removing a node moves a predictable share.",
            },
        ],
        "spoken_answer": (
            "Sharding is horizontal partitioning: each shard is a complete database holding a "
            "subset of rows, and a router maps a key to a shard. I would only do it after "
            "replication and caching are exhausted, because it adds cross-shard queries, "
            "transactions and migrations. The key decision is the shard key: high cardinality, "
            "even, present in most queries, stable. Range keeps range scans cheap but hotspots; "
            "hash spreads writes but scatters ranges; directory is flexible but needs a lookup "
            "service. Resharding is the hard part, which is why consistent hashing or many "
            "logical shards matter: modulo moved 75% of keys when I added a node, a ring moved "
            "27%. And a hot tenant defeats any hash - the key, not the algorithm, is the limit."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py builds one engine and one SessionLocal for a single SQLite file, with WAL and a 30-second busy timeout. If you sharded by user, what breaks first?",
                "a": "Every assumption that there is one connection target: session_scope and get_session bind one session to one engine, so cross-shard reads or a transaction touching two users would need a router and a distributed transaction. WAL helps concurrent readers on one file, but SQLite is still single-writer - the busy_timeout exists because of that. Sharding is the same problem pushed across processes: you would run the migration and the pragmas per shard and route each session explicitly.",
            },
            {
                "q": "app/discovery/base.py hash_url gives every job URL a stable sha256 identity. Could that be a shard key for discovered jobs?",
                "a": "It spreads perfectly and is stable, so writes balance - but every useful query (by company, date, source, score) would scatter-gather because none of them carry the URL hash. A user or company key keeps related rows together at the cost of skew. The hash is an identity key, not automatically a shard key: distribution and query locality are different requirements.",
            },
            {
                "q": "app/db/base.py applies MIGRATIONS and COLUMN_MIGRATIONS at startup to one database. What changes with ten shards?",
                "a": "The migration must run on every shard and the schema_migrations table is per shard. A partial rollout leaves shards on different schemas, so code that assumes a column exists fails only on some keys - the worst kind of bug to reproduce. You need a migration coordinator, a compatibility window (expand, migrate, contract), and per-shard verification before routing traffic.",
            },
            {
                "q": "app/db/models.py has UniqueConstraint('job_id', 'profile_id') and a unique score version. Which of these survive sharding by profile_id, and which become hard?",
                "a": "If profile_id is the shard key, both constraints are local to one shard and stay cheap. A global unique constraint on job_id alone would need a coordinator or a lookup table. Sharding by job_id instead would split one profile's applications across shards and break the local uniqueness check. The key choice determines which invariants stay enforceable.",
            },
            {
                "q": "The telegram notifier in app/notifications/telegram.py deduplicates by a hash key. If notifications were sent by many workers, what would the sharding equivalent be?",
                "a": "Partition the dedupe store by the same key so all workers checking one URL hit the same shard - a keyed queue or a shared Redis key. Otherwise two workers race: both miss, both send. It is the same lesson as the shortener's uniqueness check: the arbiter must be one place for the key, whether that is a unique index, a lock or a shard.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change NODES to two and add a fifth node, and compare "
            "the ring-moved percentage with the modulo one. Finally, change the hot tenant's "
            "weight to 50 and explain why the ring distribution does not change while the "
            "range-shard skew does."
        ),
        "common_errors": [
            "Sharding before exhausting indexes, caching and replication.",
            "Choosing a low-cardinality key, then discovering shards of wildly different sizes.",
            "Forgetting cross-shard queries and transactions until after the migration.",
            "Using range keys on sequential ids and creating a hot tail.",
            "Assuming consistent hashing fixes a hot key - it only spreads keys.",
            "Running migrations on one shard and letting schemas drift.",
            "Monitoring the global average instead of per-shard metrics.",
        ],
        "modifications": [
            "Add a directory-based mapping class and move one tenant between shards without rehashing others.",
            "Measure the moved-key percentage for 2 -> 3 nodes and 10 -> 11 nodes under both schemes.",
            "Add a salted key for the hot tenant and compute its new distribution.",
        ],
        "challenge": (
            "Implement two-level sharding: 64 fixed logical shards mapped onto N physical nodes "
            "by a directory. Move one logical shard from a busy node to a quiet one and show "
            "that the data movement is bounded by one shard, not by the hash ring."
        ),
        "interview": [
            {"q": "Design a multi-tenant system that must scale writes. When do you shard?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you pick a shard key and what breaks when you get it wrong?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you reshard a live database with no downtime?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-sql-assistant": {
        "depth": "full",
        "intro": (
            "In one sentence: a SQL assistant turns a natural-language question into exactly "
            "one read-only query, validates it against the schema before running it, and shows "
            "both the SQL and the rows so a human can judge the answer. This lesson covers the "
            "mechanism, the trade-offs, working code, a validator bug and the follow-ups."
        ),
        "what": (
            "A pipeline: give the model the schema, constraints and a few examples; ask for one "
            "SELECT; parse and validate it (single statement, read-only, allowlisted tables and "
            "columns); execute it on a read-only connection with a timeout and a row limit; "
            "return the query, the rows and any error. Evaluation compares result sets against "
            "reference queries - execution accuracy - not the SQL text."
        ),
        "why": (
            "The model is a plausible-text generator attached to a database. It will invent "
            "columns, write UPDATE or DROP, join a table the user may not see, or produce a "
            "query that runs but answers a different question. The code below rejects a DROP, a "
            "SELECT from a secrets table and a multi-statement injection, then scores two "
            "queries: a reformatted correct one and a plausible ASC one. String similarity "
            "would rate both highly; execution accuracy separates them, because one returns "
            "the right rows and the other returns the opposite order."
        ),
        "where": [
            "Analytics copilots over a warehouse",
            "Internal BI tools where analysts ask questions",
            "Support dashboards that must stay read-only",
            "Data exploration over a schema too large to memorise",
            "Agents that call a SQL tool under an allowlist",
        ],
        "how": [
            "Build context: relevant tables, columns, types, keys, constraints, three good examples and known gotchas.",
            "Ask for exactly one SELECT, with the dialect named and no prose around it.",
            "Parse and validate before execution: one statement, starts with SELECT, no write keywords, tables in the allowlist.",
            "Run on a read-only connection or user, with a timeout and a hard row cap.",
            "Return the SQL alongside the rows, and the database error verbatim when it fails.",
            "Ask a clarifying question when the question names an unknown column or two plausible interpretations.",
            "Evaluate with execution accuracy on a golden set, per difficulty, and log the failures.",
            "Never let the model's confidence decide whether to execute - the validator does.",
        ],
        "tradeoffs": [
            "Whole schema vs retrieved subset: more context improves accuracy and costs tokens; retrieval can drop the table that mattered.",
            "Strict allowlist vs expressiveness: safe but rejects legitimate CTEs and functions; permissive needs a real parser.",
            "Denylist vs allowlist: a denylist misses obfuscation; an allowlist rejects unknown good queries. Prefer allowlisting tables plus read-only credentials.",
            "Validator alone vs read-only account: defence in depth beats either; the account survives a validator bug.",
            "Row limit vs completeness: a cap protects the server but truncates silently unless you say so.",
            "Execution accuracy vs exact SQL match: the former accepts any correct query but needs reference results; the latter is easy to compute and wrong.",
            "Showing SQL vs a polished answer: SQL builds trust and lets the user correct you; a hidden query cannot be audited.",
        ],
        "architecture": [
            "question -> prompt builder (schema, examples, rules) -> model -> candidate SQL",
            "candidate -> validator (single statement, SELECT-only, allowlist) -> executor (read-only, timeout, limit) -> rows or error",
            "response: SQL + rows + row count + truncation flag",
            "evaluation: golden questions -> reference result sets -> execution accuracy per difficulty",
        ],
        "worked_example": (
            "The reference is 'SELECT title, salary FROM jobs ORDER BY salary DESC LIMIT 2'. A "
            "reformatted, lowercased, semicolon-terminated version returns the same two rows and "
            "scores True. The plausible variant with ASC returns the two lowest salaries and "
            "scores False, even though it is almost identical text. The secrets query is a "
            "perfectly valid SELECT and still rejected: the allowlist is about authority, not "
            "syntax. That is why a SQL assistant needs both a semantic check (does it answer the "
            "question?) and a security check (is it allowed to?)."
        ),
        "skeleton": """import re
import sqlite3

ALLOWED_TABLES = {"jobs", "applications"}


def validate(sql):
    # TODO: one statement, SELECT only, no write keywords, allowlisted tables
    ...


def run(conn, sql, limit=5):
    # TODO: validate, execute, fetchmany
    ...


def execution_accuracy(conn, generated, reference):
    # TODO: compare result rows, not SQL strings
    ...


# TODO: seed a tiny schema, show rejections, then accuracy for a correct and a wrong query
""",
        "implementation": """import re
import sqlite3

SCHEMA = \"\"\"
CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT, company TEXT, salary INTEGER);
CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, status TEXT);
CREATE TABLE secrets (id INTEGER PRIMARY KEY, token TEXT);
INSERT INTO jobs VALUES (1, 'ML Engineer', 'Acme', 1200000);
INSERT INTO jobs VALUES (2, 'Data Analyst', 'Beta', 900000);
INSERT INTO jobs VALUES (3, 'Python Developer', 'Acme', 1100000);
INSERT INTO jobs VALUES (4, 'Intern', 'Gamma', 300000);
INSERT INTO applications VALUES (1, 1, 'applied');
INSERT INTO applications VALUES (2, 1, 'interview');
INSERT INTO applications VALUES (3, 2, 'applied');
INSERT INTO secrets VALUES (1, 'token-123');
\"\"\"

ALLOWED_TABLES = {"jobs", "applications"}
WRITE = re.compile(
    r"\\b(insert|update|delete|drop|alter|create|attach|detach|pragma|vacuum|replace)\\b",
    re.I,
)
TABLE = re.compile(r"\\b(?:from|join)\\s+([a-z_][a-z0-9_]*)", re.I)


def validate(sql):
    text = sql.strip().rstrip(";").strip()
    if ";" in text:
        raise ValueError("exactly one statement")
    if not re.match(r"^select\\b", text, re.I):
        raise ValueError("only SELECT")
    if WRITE.search(text):
        raise ValueError("write keyword")
    unknown = set(TABLE.findall(text)) - ALLOWED_TABLES
    if unknown:
        raise ValueError(f"table not allowlisted: {sorted(unknown)}")
    return text


def run(conn, sql, limit=5):
    query = validate(sql)
    return conn.execute(query).fetchmany(limit)


def execution_accuracy(conn, generated, reference):
    try:
        got = run(conn, generated, limit=100)
    except Exception:  # noqa: BLE001 - a rejected query is simply wrong
        return False
    want = conn.execute(reference).fetchmany(100)
    return got == want


conn = sqlite3.connect(":memory:")
conn.executescript(SCHEMA)

for bad in ("DROP TABLE jobs", "SELECT * FROM secrets", "SELECT 1; DROP TABLE jobs"):
    try:
        run(conn, bad)
    except ValueError as exc:
        print(f"rejected {bad!r}: {exc}")

print("limited:", run(conn, "SELECT title FROM jobs ORDER BY id", limit=2))

reference = "SELECT title, salary FROM jobs ORDER BY salary DESC LIMIT 2"
same_sql = "  select title, salary from jobs order by salary desc limit 2;  "
wrong_sql = "SELECT title, salary FROM jobs ORDER BY salary ASC LIMIT 2"
print("same query, different text:", execution_accuracy(conn, same_sql, reference))
print("plausible but wrong:", execution_accuracy(conn, wrong_sql, reference))
print("accuracy: 1/2")
""",
        "line_notes": [
            "Validation runs on the stripped text before execution, and every caller goes through the same gate.",
            "rstrip(';') accepts one trailing semicolon; any inner ';' is rejected as multiple statements.",
            "The table regex sees names after FROM and JOIN, including in subqueries, because every subquery has a FROM.",
            "The table allowlist is primary; the write-keyword check is a second layer for statements that slip through.",
            "fetchmany(limit) caps what is returned, not what the database scans - a timeout and a read-only user are still required.",
            "Execution accuracy compares rows, so formatting and aliases do not matter, but row order does until you normalise it.",
        ],
        "expected_output": """rejected 'DROP TABLE jobs': only SELECT
rejected 'SELECT * FROM secrets': table not allowlisted: ['secrets']
rejected 'SELECT 1; DROP TABLE jobs': exactly one statement
limited: [('ML Engineer',), ('Data Analyst',)]
same query, different text: True
plausible but wrong: False
accuracy: 1/2
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the validator rejects a perfectly good generated query, or accepts a "
            "dangerous one. Example of the first: WITH recent AS (SELECT * FROM jobs) SELECT * "
            "FROM recent - the regex sees FROM recent and rejects it because 'recent' is a CTE, "
            "not a table. Diagnose by printing the extracted table names and the statement, "
            "then decide: parse the query with a real parser, expand CTE names before checking, "
            "or allowlist CTE names for the duration of one statement. Example of the second: "
            "a write hidden in a subquery or a comment; strip comments first and rely on the "
            "read-only connection, because a regex is not a parser. After every fix, re-run "
            "both the rejected case and the earlier accepted cases so the gate does not drift."
        ),
        "followups": [
            {
                "q": "How do you stop generated SQL from damaging data?",
                "a": "Layers: a read-only database user or connection, one statement only, SELECT-only plus a table allowlist, a timeout and a row limit, and human review for anything that writes. The model never gets the last word - the validator and the database permissions do. Log every query and its outcome.",
            },
            {
                "q": "How do you evaluate a text-to-SQL system?",
                "a": "Execution accuracy on a golden set: for each question, run the generated query and a reference query, compare result sets (order-insensitive unless the question asks for an order). Keep several reference queries per question where many are correct. Report per difficulty and per schema size, and inspect failures by category: wrong join, wrong filter, wrong aggregation, hallucinated column.",
            },
            {
                "q": "Why show the generated SQL to the user?",
                "a": "Trust and correction: the user can spot a wrong filter before acting on the number, and can rephrase the question. It also makes failures debuggable and turns the UI into a teaching tool. Hiding the SQL makes a wrong answer indistinguishable from a right one.",
            },
            {
                "q": "What should the assistant do with an ambiguous question?",
                "a": "Ask one clarifying question when the ambiguity changes the result - 'revenue' could be sum of salary or count of applications, 'recent' could be 7 or 30 days. Guessing is worse than asking because a confident wrong number is hard to notice. If it must proceed, state the interpretation next to the query.",
            },
            {
                "q": "How do you handle a schema too large for the prompt?",
                "a": "Retrieve the relevant tables from the question and a column index, show only those with keys and descriptions, and always include the join paths. Add three examples per table family and a glossary for business terms. If the question names an unknown column, ask instead of inventing one.",
            },
        ],
        "spoken_answer": (
            "A SQL assistant is a generate-validate-execute pipeline. I give the model the "
            "relevant schema, constraints and examples, and ask for exactly one SELECT. Before "
            "executing anything I validate: one statement, SELECT only, no write keywords, and "
            "every table in an allowlist; the connection itself is read-only with a timeout and "
            "a row cap. Then I execute and return the SQL, the rows and any error, because the "
            "user must be able to check the query. I evaluate by execution accuracy against "
            "reference result sets, not by string similarity - a reformatted correct query "
            "should pass, and a nearly identical query that sorts the other way should fail. "
            "The regex validator is not a parser, so the read-only user is not optional."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py _run_sql gates SQL exercises with SQL_WRITE, strips '--' comments, rejects multiple statements, executes against in-memory SQLite with setup SQL, sets a progress-handler deadline and fetches at most 1000 rows. Which parts of that did our mini version reproduce, and which did it omit?",
                "a": "We reproduced the write-keyword gate, the single-statement check and the row cap. We omitted comment stripping (a write hidden after '--' would fool our regex), the setup script, the SQL_TIMEOUT deadline, and the try/finally close. The timeout matters even for a read-only query: a cartesian join can run forever. The comment strip matters because the regex sees text, not semantics.",
            },
            {
                "q": "app/coach/coding.py _rows_equal rounds floats to six decimals, decodes bytes and takes an ordered flag. Why compare normalised rows instead of SQL strings?",
                "a": "Because many queries are correct and their text differs: aliases, whitespace, join order, a subquery instead of a join. Rows are the observable result. Normalisation handles float representation and driver types; the ordered flag reflects that SQL row order is undefined without ORDER BY, so an unordered exercise must compare as a multiset. Our mini version compared raw tuples, which is the strict version of the same idea.",
            },
            {
                "q": "app/coach/content/backend.py argues that identifiers cannot be parameterised and must go through an allowlist, and that a read-only account is the strongest control for an agent that executes generated SQL. Why both?",
                "a": "Parameters protect values, not table or column names - 'SELECT * FROM ?' is not valid - so identifiers need an allowlist. A validator can have a bug, so the account's privileges are the backstop: with a read-only account, a validator bypass still cannot drop a table. The two controls fail independently, which is the point of defence in depth.",
            },
            {
                "q": "tests/test_coach_coding.py parametrises every reference SQL solution and asserts it passes. How is that an evaluation harness rather than a unit test?",
                "a": "It runs the same judge against a corpus of known-good queries and checks the verdict - the definition of evaluating the judge. Because each exercise is a separate parametrised case, a failure names the slug. If a reference solution fails, either the solution or the judge is wrong, and that ambiguity is exactly what a golden set is for.",
            },
            {
                "q": "app/coach/coding.py's module docstring calls the Python runner 'best-effort, not a sandbox'. What does that imply for a SQL assistant that executes model-written queries?",
                "a": "That a static scan or regex is never sufficient on its own. The runner layers a subprocess, a timeout, an isolated interpreter and a static scan, and still says it runs with your privileges. A SQL assistant should likewise layer validation, a read-only account, a timeout and a row cap, and should say plainly what it does not protect against rather than implying safety it does not have.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a query that joins jobs and applications, and a "
            "second query that joins the same tables in the opposite order with the same result. "
            "Check whether execution accuracy treats them as equal, and decide whether it should."
        ),
        "common_errors": [
            "Executing model output without parsing or validating it.",
            "Trusting a denylist of keywords instead of an allowlist plus read-only credentials.",
            "No timeout, so one cartesian join blocks the server.",
            "Comparing SQL strings instead of result sets when evaluating.",
            "Hiding the generated SQL from the user.",
            "Letting the model invent a column instead of asking a clarifying question.",
        ],
        "modifications": [
            "Strip comments before validation and show that 'SELECT 1 -- ; DROP TABLE jobs' is handled correctly.",
            "Add ORDER BY normalisation to execution accuracy and re-score the two queries.",
            "Allow a CTE by expanding its name before the table allowlist check and test a WITH query.",
        ],
        "challenge": (
            "Build a five-question golden set with reference result sets, add two "
            "wrong-but-plausible queries, and report execution accuracy plus a failure category "
            "for each miss. Then add a read-only SQLite authorizer callback and show it blocks "
            "a write that your validator missed."
        ),
        "interview": [
            {"q": "How do you make an LLM-generated SQL query safe to execute?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a text-to-SQL feature?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is string similarity a bad metric for generated SQL?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-support-chatbot": {
        "depth": "full",
        "intro": (
            "In one sentence: a support chatbot is a grounded retrieval system that answers with "
            "a citation, asks when the question is ambiguous, and hands off to a human with "
            "context when the evidence is weak - it is judged by when it stops, not only by "
            "what it says. This lesson covers the mechanism, the trade-offs, working code, an "
            "over-escalation bug and the follow-ups."
        ),
        "what": (
            "A conversational assistant over a support knowledge base: retrieve the relevant "
            "articles, answer from them with the source, score confidence, ask a clarifying "
            "question when two articles tie, and escalate with the transcript and retrieved "
            "context when nothing is good enough. Resolution rate, escalation reasons and "
            "repeat contacts are the metrics, not the number of messages."
        ),
        "why": (
            "Support is high-volume and repetitive, which is why it is worth automating, and "
            "policy answers are high-risk, which is why it must know when to stop. A bot that "
            "answers everything will invent a refund window; a bot that escalates everything "
            "saves nothing. The code makes the three outcomes explicit - answer, clarify, "
            "escalate - and records the reason, so the threshold can be tuned with evidence and "
            "the escalation log doubles as a content roadmap."
        ),
        "where": [
            "Customer support over help-centre articles",
            "Internal helpdesk over runbooks and policies",
            "Onboarding assistants over a handbook",
            "Billing and account questions with human handoff",
            "Any RAG product where a wrong policy answer has real cost",
        ],
        "how": [
            "Ingest the knowledge base with article ids, owners and update dates.",
            "Retrieve with a hybrid of lexical and semantic search; normalise and stem tokens.",
            "Score confidence as matched evidence over query terms, and keep the top candidates.",
            "Tie-break: if several articles explain the question equally well, ask one clarifying question instead of guessing.",
            "Answer with a citation and no policy detail that is not in the retrieved text.",
            "Escalate on no evidence or low confidence, with the transcript and the candidate articles.",
            "Log every outcome and escalation reason; review the misses weekly with the content owners.",
            "Feed resolved escalations back into the knowledge base.",
        ],
        "tradeoffs": [
            "Coverage vs risk: answering more raises containment and the chance of a wrong policy answer.",
            "Threshold: lower means fewer escalations and more mistakes; higher means safety and a bored human queue.",
            "Clarifying questions cost a turn but prevent a wrong answer from an ambiguous match.",
            "Lexical retrieval is explainable and cheap but misses paraphrase; embeddings help but are harder to debug.",
            "Human handoff is expensive; a bad handoff (no context) is expensive twice.",
            "Deflection metrics can reward not-answering; track repeat contacts and satisfaction instead.",
            "Logging the transcript helps the human and raises privacy questions - redact and retain deliberately.",
        ],
        "architecture": [
            "message -> intake/normalisation -> retrieval -> confidence and ambiguity check",
            "-> answer with citation | clarifying question | escalation with context",
            "-> ticket/CRM for escalations -> analytics on outcomes and reasons",
            "knowledge base <- content feedback loop from escalation themes",
        ],
        "worked_example": (
            "Six questions, six outcomes. 'how long do refunds take' matches only the refund "
            "article and answers with a citation. 'where is my order' matches order lookup and "
            "shipping equally at 1.0, so it asks which one - a tie is a question, not a guess. "
            "'my card was charged twice' matches nothing and escalates with no_evidence. "
            "'refund email' scores 0.5 on two articles because 'email' appears in the order "
            "article, below the 0.6 threshold, so it escalates with low_confidence and both "
            "candidates - a shared word is not evidence, and the log shows it. The counters: 3 "
            "answered, 1 clarified, 2 escalated."
        ),
        "skeleton": """KB = {
    "refund-policy": "Refunds are available within 30 days of purchase with a receipt.",
    # TODO: a few more articles
}


def tokens(text):
    # TODO: lowercase, split, drop stopwords, crude stemming
    ...


def ranked(query):
    # TODO: score each article by overlap and sort deterministically
    ...


def answer(query, threshold=0.6):
    # TODO: no evidence -> escalate; low -> escalate; tie -> clarify; else answer with source
    ...


# TODO: run a handful of questions and print outcomes and escalation reasons
""",
        "implementation": """import re
from collections import Counter

KB = {
    "refund-policy": "Refunds are available within 30 days of purchase with a receipt.",
    "shipping-times": "Orders ship within 2 business days; delivery takes 3 to 5 days.",
    "password-reset": "Open Settings, then Security, then Reset password.",
    "order-lookup": "Find your order under Orders with the order number and email.",
}

STOP = set(
    "a an the is are do does how what when where why i my can get take long "
    "to of in on for it this that and or was were be been with".split()
)


def tokens(text):
    words = re.findall(r"[a-z]+", text.lower())
    return {
        word[:-1] if len(word) > 3 and word.endswith("s") else word
        for word in words
        if word not in STOP
    }


def ranked(query):
    wanted = tokens(query)
    rows = []
    for slug, text in KB.items():
        overlap = wanted & tokens(text)
        score = round(len(overlap) / len(wanted), 2) if wanted else 0.0
        rows.append((score, slug))
    return sorted(rows, key=lambda row: (-row[0], row[1]))


ESCALATIONS = []


def escalate(reason, hits):
    context = [slug for score, slug in hits if score]
    ESCALATIONS.append(reason)
    return f"Escalating to a human ({reason}). Context passed along: {context or 'none'}"


def answer(query, threshold=0.6):
    hits = ranked(query)
    best = hits[0][0]
    if best == 0:
        return escalate("no_evidence", hits)
    if best < threshold:
        return escalate("low_confidence", hits)
    tied = [slug for score, slug in hits if score == best]
    if len(tied) > 1:
        return f"Which did you mean: {' or '.join(tied)}?"
    return f"{KB[tied[0]]} [source: {tied[0]}]"


outcomes = Counter()
for query in [
    "how long do refunds take",
    "where is my order",
    "my card was charged twice",
    "refund email",
    "password reset",
    "can I get a refund",
]:
    reply = answer(query)
    if reply.startswith("Escalating"):
        outcomes["escalated"] += 1
    elif reply.startswith("Which"):
        outcomes["clarified"] += 1
    else:
        outcomes["answered"] += 1
    print(">", query)
    print(" ", reply)

print("outcomes:", outcomes)
print("escalation reasons:", Counter(ESCALATIONS))
print("debug scores:", ranked("where is my order"))
""",
        "line_notes": [
            "tokens() lowercases, strips punctuation, drops stopwords and a trailing 's' - a crude stemmer, not a semantic model.",
            "ranked() divides overlap by query terms, so a vague long question scores lower than a short precise one.",
            "Zero evidence and weak evidence are different escalations: the reason tells the content team what to fix.",
            "The tie check runs only after the threshold, so two weak matches escalate instead of asking a pointless question.",
            "ESCALATIONS is the content roadmap: every reason is a class of missing or unclear article.",
            "The context passed to the human is the matched slugs here; in production it would be the transcript, the customer record and the retrieved text.",
        ],
        "expected_output": """> how long do refunds take
  Refunds are available within 30 days of purchase with a receipt. [source: refund-policy]
> where is my order
  Which did you mean: order-lookup or shipping-times?
> my card was charged twice
  Escalating to a human (no_evidence). Context passed along: none
> refund email
  Escalating to a human (low_confidence). Context passed along: ['order-lookup', 'refund-policy']
> password reset
  Open Settings, then Security, then Reset password. [source: password-reset]
> can I get a refund
  Refunds are available within 30 days of purchase with a receipt. [source: refund-policy]
outcomes: Counter({'answered': 3, 'escalated': 2, 'clarified': 1})
escalation reasons: Counter({'no_evidence': 1, 'low_confidence': 1})
debug scores: [(1.0, 'order-lookup'), (1.0, 'shipping-times'), (0.0, 'password-reset'), (0.0, 'refund-policy')]
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: users say the bot escalates too often, or answers confidently with the "
            "wrong article. Diagnose with the outcome counters and the score list before "
            "changing the threshold. Print ranked(query) for ten real questions. If the right "
            "article is absent or below the wrong ones, it is a retrieval problem: synonyms, "
            "typos, stemming ('refundable' vs 'refund'), or a shared word like 'email' matching "
            "the wrong article - the code shows exactly that at 0.5. Fix retrieval first "
            "(normalise, add synonyms, weight rare terms by IDF). If the right article is on "
            "top but the score is low, the threshold is the problem. Change one thing, re-run "
            "the labelled questions, and count both new correct answers and new wrong answers; "
            "an escalation is visible, a confident wrong policy answer is not."
        ),
        "followups": [
            {
                "q": "When should a support bot stop answering?",
                "a": "When the evidence is weak or absent, when two articles explain the question equally well, when the customer is upset or the issue is account-specific, or when the request is outside the bot's authority - refunds, legal, security. Escalating with context is a success mode, not a failure: a wrong policy answer costs more than a handoff.",
            },
            {
                "q": "How do you measure a support bot?",
                "a": "Resolution rate (resolved without a human), escalation reasons, repeat contacts for the same issue, time to resolution, and satisfaction - plus a sampled accuracy audit of the answers it did give. Containment alone is gameable: a bot can 'contain' a conversation by failing to help. Segment by intent and compare with the human baseline.",
            },
            {
                "q": "Why require citations?",
                "a": "They make grounding checkable and give the user a way to read the policy themselves. They also create a measurable failure: an answer whose cited article does not support it is wrong regardless of how fluent it sounds. Without citations, evaluation is a matter of taste.",
            },
            {
                "q": "How do you keep it from inventing policy?",
                "a": "Generate only from retrieved text, refuse when retrieval is empty, keep article ownership and freshness visible, and evaluate faithfulness against the source. The prompt says 'if the context does not answer, say so'; the code enforces the same rule with a threshold and an escalation path. Test with adversarial questions that have no answer in the KB.",
            },
            {
                "q": "What context should a handoff include?",
                "a": "The transcript, the customer and order identifiers, the retrieved articles and scores, what the bot already tried, and the reason for escalation. The human should not have to ask the customer to repeat themselves. Redact secrets and set a retention policy - a helpful handoff is also a data-handling decision.",
            },
        ],
        "spoken_answer": (
            "A support chatbot is grounded RAG with an explicit stop policy. I retrieve from the "
            "knowledge base, answer only from the retrieved text with a citation, and score my "
            "confidence. If several articles explain the question equally well, I ask one "
            "clarifying question instead of guessing. If there is no evidence or the score is "
            "below a threshold, I escalate to a human with the transcript, the customer context "
            "and the candidate articles - a handoff is a success mode, not a failure. I track "
            "resolution rate, escalation reasons and repeat contacts, and I review the "
            "escalation log with the content owners, because it is the roadmap. The failure I "
            "fear most is a confident wrong policy answer, so the threshold and the citation "
            "check are deliberately conservative."
        ),
        "project_drill": [
            {
                "q": "app/apply/runner.py returns ApplyOutcome('manual_handoff', ...) when the workflow is manual or can_submit is false, instead of attempting the submission. Why is that the same design as escalating a support conversation?",
                "a": "Because the automated path stops when it is not safe, and a human finishes with context. The runner does not treat a handoff as an exception - it is a named outcome with a reason. A support bot's escalation is the same: a first-class result with a reason, not a crash. Both systems are judged by whether the handoff carries enough context for the human to continue.",
            },
            {
                "q": "app/tracking/reports.py lists 'Manual application handoffs' and tells the user to review and submit them. What does that imply for a support escalation?",
                "a": "That a handoff is a queue item with an owner and a next action, not a message into the void. The report includes the job title, company and URL. A support escalation should likewise include the customer, the transcript and the retrieved articles, and be tracked until resolved - otherwise the bot has moved the failure, not handled it.",
            },
            {
                "q": "app/apply/runner.py applies answers from paused_state['approved_answers'] when resuming. How is that analogous to a clarifying question?",
                "a": "The flow pauses when it needs a human decision and resumes with the approved input, rather than guessing. A clarifying question is the conversational version: stop, ask one precise question, continue with the answer. Both avoid the failure mode of confidently filling in a value the user never confirmed.",
            },
            {
                "q": "app/coach/mentor.py labels a topic 'guided' honestly when no deep blueprint exists, rather than upgrading it silently. What is the support-bot equivalent?",
                "a": "Never presenting a guess as policy. If the article does not cover the question, say so and escalate; do not smooth over the gap with plausible text. The 'never silently upgraded' rule is the same honesty invariant, applied to answer confidence.",
            },
            {
                "q": "app/integrations/gmail.py requests only the read-only Gmail scope. Why does a support bot that reads customer email need that discipline?",
                "a": "Least privilege: reading mail to draft a reply does not require sending or deleting. The narrower the scope, the smaller the blast radius of a bug or a leaked token, and the easier the consent story for the customer. The same reasoning applies to what the bot logs and how long it keeps it.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a synonym map that maps 'charged' to 'refund' and "
            "'card' to 'payment', re-run, and explain which outcome changed and whether it "
            "changed for the right reason."
        ),
        "common_errors": [
            "Optimising containment while ignoring wrong answers and repeat contacts.",
            "Escalating without context, so the human starts from zero.",
            "Treating a tie as a reason to answer the first article.",
            "Using one shared word as evidence, without IDF or stopword care.",
            "Letting the bot answer policy questions the article does not cover.",
            "Never reviewing the escalation log with the content owners.",
        ],
        "modifications": [
            "Add IDF weighting to ranked() and see whether 'refund email' stops matching order-lookup.",
            "Lower the threshold to 0.5 and list the new answers; mark which are wrong.",
            "Add an article with no unique words and show that it ties with everything - then fix the tokenisation.",
        ],
        "challenge": (
            "Build a labelled set of 20 questions with the correct article or 'escalate', "
            "measure accuracy at thresholds 0.4, 0.5, 0.6 and 0.7, and plot the trade-off "
            "between wrong answers and escalations. Choose a threshold and defend it."
        ),
        "interview": [
            {"q": "Design a customer support chatbot that knows when to escalate.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a support assistant beyond containment?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When should an assistant ask a clarifying question instead of answering?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
}
# __TAIL__
