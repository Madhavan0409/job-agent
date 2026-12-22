"""Deep-topic batch O: backend and cloud/DevOps blueprints.

JSON at the boundary, API testing, cache-aside with TTL and invalidation,
secrets handling, password storage and injection defences. Each blueprint
follows the topic's existing explanation in the authored track modules; every
``implementation`` is standard-library Python whose exact stdout is stored in
``expected_output``.

This module imports nothing from the app at import time so the content
registry can load it without creating a cycle.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "be-json-serialization": {
        "depth": "full",
        "intro": (
            "In one sentence: JSON is a tiny text format with six value types, and "
            "serialization is the boundary where Python objects become text and untrusted "
            "text becomes Python objects again - every type JSON does not have (datetime, "
            "Decimal, set) must be handled explicitly. This lesson shows the round trip, the "
            "float trap, strict encoding, working code and the parsing bug that hides in model output."
        ),
        "what": (
            "JSON is a text interchange format built from objects (string keys mapped to "
            "values), arrays, strings, numbers, booleans and null. Python's json module maps "
            "dict to object, list and tuple to array, str to string, int and float to number, "
            "bool to boolean and None to null. Anything else needs a conversion rule: a "
            "datetime has no JSON type, a Decimal is not a float, and a set is not a list. "
            "Serialization is encoding objects to text; deserialization is parsing text back, "
            "and validation is the separate step that checks the parsed shape is what you expect."
        ),
        "why": (
            "Every boundary in a backend speaks JSON: HTTP request and response bodies, "
            "stored metadata, model output, queue messages and logs. A serializer that silently "
            "drops or mangles a field is worse than one that fails, because the bug surfaces "
            "later as a wrong timestamp or a rounded invoice. json.loads proves the text is "
            "syntactically valid JSON - it proves nothing about types, required fields or "
            "ranges. Treating parse success as validation is how an API ends up trusting an "
            "attacker-supplied shape."
        ),
        "where": [
            "Request and response bodies in a FastAPI service",
            "Structured metadata stored in a SQLite TEXT column",
            "LLM output parsed into a tool call or extraction result",
            "Queue messages and event payloads between workers",
            "State files for small local tools such as a notification log",
        ],
        "how": [
            "Decide the wire schema first: field names, types, which fields are optional and how null is represented. The schema is the contract, not the Python object.",
            "Encode with json.dumps. Use default= for non-native types, sort_keys=True when the output must be stable, and allow_nan=False because NaN and Infinity are not valid JSON.",
            "Tag types you must round-trip: a wrapper such as {\"__type__\": \"datetime\", \"value\": ...} survives a trip that a bare string would lose.",
            "Decode with json.loads and object_hook= when tags need to become objects again.",
            "Use parse_float=Decimal when exact decimal values matter; the default parser returns binary floats.",
            "Validate after parsing: Pydantic models (or hand-written checks) enforce required keys, types and bounds, and reject unknown fields when the contract is strict.",
            "Serialize responses from a response model, never directly from ORM rows: that keeps the schema stable and stops internal columns leaking.",
            "Handle failure explicitly: malformed JSON raises JSONDecodeError; a valid JSON value of the wrong shape must be rejected by validation, not by a later AttributeError.",
        ],
        "tradeoffs": [
            "Plain fields vs tagged types: tags round-trip datetime and Decimal exactly but make the payload noisier and require a matching decoder.",
            "Float vs Decimal vs string for money: floats are fast and native but lose exactness; Decimal is exact but not JSON-native; a string is interoperable and needs parsing at both ends.",
            "Strict vs lenient parsing: rejecting unknown fields catches client bugs early but breaks when a producer adds a field; permissive parsing is resilient but hides drift.",
            "Custom default vs pre-converting to dicts: one central encoder is easy to audit; scattered .isoformat() calls are easy to forget.",
            "JSON vs a binary format: JSON is debuggable and universal but larger and slower; binary formats win for large payloads, JSON wins for contracts and logs.",
            "Storing JSON in a database column: flexible for evolving metadata, but you lose typed columns, constraints and cheap indexing.",
        ],
        "architecture": [
            "producer: domain object -> encoder (default / object_hook) -> JSON text",
            "consumer: JSON text -> json.loads -> validator (Pydantic) -> domain object",
            "response path: ORM row -> response model -> JSON, so no internal field leaks",
            "storage path: metadata dict -> JSON text column -> parse + validate on read",
            "failure path: JSONDecodeError (syntax) is separate from ValidationError (shape)",
        ],
        "worked_example": (
            "An event has id 7, a timezone-aware datetime, a Decimal amount and a set of tags. "
            "json.dumps cannot encode any of the last three, so default() turns them into tagged "
            "objects; sort_keys makes the text stable. Loading with object_hook rebuilds a real "
            "datetime, Decimal and set. The float line shows why money must not travel as a float: "
            "0.1 + 0.2 is 0.30000000000000004, while the Decimal path prints 20.00 exactly. "
            "Finally json.dumps of NaN succeeds by default but produces text that is not valid "
            "JSON - allow_nan=False turns that into an immediate ValueError."
        ),
        "skeleton": """import json
from datetime import datetime, timezone
from decimal import Decimal


def default(value):
    # TODO: encode datetime, Decimal and set as tagged dicts
    ...


def object_hook(obj):
    # TODO: rebuild the tagged types
    return obj


event = {
    "id": 7,
    "at": datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc),
    "amount": Decimal("19.90"),
    "tags": {"api", "retry"},
}
# TODO: dump with sort_keys=True, load with object_hook, print both sides
""",
        "implementation": """import json
from datetime import datetime, timezone
from decimal import Decimal


def default(value):
    if isinstance(value, datetime):
        return {"__type__": "datetime", "value": value.isoformat()}
    if isinstance(value, Decimal):
        return {"__type__": "decimal", "value": str(value)}
    if isinstance(value, set):
        return {"__type__": "set", "value": sorted(value)}
    raise TypeError(f"cannot encode {type(value).__name__}")


def object_hook(obj):
    kind = obj.get("__type__")
    if kind == "datetime":
        return datetime.fromisoformat(obj["value"])
    if kind == "decimal":
        return Decimal(obj["value"])
    if kind == "set":
        return set(obj["value"])
    return obj


event = {
    "id": 7,
    "at": datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc),
    "amount": Decimal("19.90"),
    "tags": {"api", "retry"},
}
text = json.dumps(event, default=default, sort_keys=True)
print(text)
back = json.loads(text, object_hook=object_hook)
print(back["at"].isoformat(), type(back["amount"]).__name__, back["amount"], sorted(back["tags"]))

print("float:", 0.1 + 0.2)
print("float json:", json.loads(json.dumps(0.1 + 0.2)))
print("decimal:", back["amount"] + Decimal("0.10"))

try:
    json.dumps({"score": float("nan")}, allow_nan=False)
except ValueError as exc:
    print("nan rejected:", str(exc).split(":")[0])
""",
        "line_notes": [
            "default() is only called for values the encoder cannot handle, so the happy path stays fast and the conversion rule lives in one auditable place.",
            "Raising TypeError for an unknown type is deliberate: a silent str(value) would hide a schema change.",
            "Tags are namespaced with __type__ so the decoder can tell a wrapper from a real business field.",
            "sort_keys=True makes the output deterministic - the same object always produces the same bytes, which matters for hashing, diffs and tests.",
            "object_hook runs bottom-up on every decoded object, so it must return ordinary dicts unchanged.",
            "The Decimal branch prints 20.00 while the float branch prints 0.30000000000000004: the format of the number is part of the contract.",
            "allow_nan=False is the strict encoder: NaN is a Python float, not a JSON value, and many clients reject it.",
        ],
        "expected_output": """{"amount": {"__type__": "decimal", "value": "19.90"}, "at": {"__type__": "datetime", "value": "2026-01-05T09:30:00+00:00"}, "id": 7, "tags": {"__type__": "set", "value": ["api", "retry"]}}
2026-01-05T09:30:00+00:00 Decimal 19.90 ['api', 'retry']
float: 0.30000000000000004
float json: 0.30000000000000004
decimal: 20.00
nan rejected: Out of range float values are not JSON compliant""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A model reply contains two JSON objects back to back: {\"role\": \"user\"} {\"role\": "
            "\"assistant\"}. extract_json in app/domain/llm.py first tries json.loads on the whole "
            "string, which fails, then falls back to the greedy regex {.*}, which spans both objects, "
            "and json.loads fails again - returning None. The caller sees 'the model returned no "
            "JSON' even though it returned two. Diagnose by logging the raw text and the matched "
            "substring before changing anything. Fixes, cheapest first: use a non-greedy match "
            "({.*?}) for the first object, use json.JSONDecoder().raw_decode to consume one value "
            "and report the remainder, or ask the model for exactly one object and validate the "
            "count. A second, quieter bug is NaN: json.dumps accepts it by default, but the text is "
            "invalid JSON and a strict client rejects it - pass allow_nan=False so the failure "
            "happens on your side of the wire."
        ),
        "followups": [
            {
                "q": "Why not just pickle Python objects instead of JSON?",
                "a": "Pickle is Python-specific, opaque to other languages and dangerous on untrusted input - unpickling can execute code. JSON is language-neutral, human-readable and safe to parse. Pickle is fine for a short-lived local cache that only your process reads; it is not fine at an API boundary.",
            },
            {
                "q": "Why is json.loads succeeding not the same as input being valid?",
                "a": "json.loads only checks syntax. {\"id\": \"seven\"} is valid JSON but the wrong shape. Validation checks required keys, types, ranges and unknown fields - that is what Pydantic models or explicit checks do. Without it the error surfaces later as a TypeError or a wrong database value.",
            },
            {
                "q": "How do you keep money exact through JSON?",
                "a": "Never let it become a binary float. Encode as a string (\"19.90\") or as a tagged Decimal, and parse with Decimal at the other end - json.loads supports parse_float=Decimal. Floats are binary fractions, so 0.1 + 0.2 is not 0.3 and cents drift after enough operations.",
            },
            {
                "q": "Why sort keys when the order of a JSON object is not semantically meaningful?",
                "a": "Because byte-stable output is useful: content hashes for caching or ETags, readable diffs in Git, and tests that compare exact strings. The receiver must still not depend on order - JSON objects are unordered by specification - but the producer can be deterministic for free.",
            },
            {
                "q": "What is wrong with returning database objects directly from an endpoint?",
                "a": "It couples the API to the storage schema: columns leak, lazy relationships fire extra queries or fail after the session closes, and any schema migration becomes a breaking API change. A response model is an explicit, tested contract that also gives you validation and documentation.",
            },
        ],
        "spoken_answer": (
            "JSON is a small text format: objects, arrays, strings, numbers, booleans and null. "
            "Python's dict, list, str, int/float, bool and None map directly; datetime, Decimal and "
            "set do not, so I either tag them with a type wrapper and a matching object_hook, or "
            "convert them at the edge. I encode with json.dumps using default for custom types, "
            "sort_keys for stable output and allow_nan=False so I never emit invalid JSON. On the "
            "way in I treat json.loads as syntax checking only, then validate the shape with "
            "Pydantic before anything touches the domain. The two classic bugs are float money and "
            "assuming a successful parse means the payload is usable - in both cases the failure "
            "moves far away from the cause."
        ),
        "project_drill": [
            {
                "q": "app/discovery/jsonld.py parses scraped JSON-LD blocks with json.loads and silently continues when a block is invalid. Why is that reasonable here, and what would you add?",
                "a": "A listing page can contain several JSON-LD blocks, and one malformed advertisement should not discard the rest - so continue is a availability decision. The risk is silent data loss: nothing distinguishes 'no postings on the page' from 'all blocks failed to parse'. I would count parse failures per source, log the first failure with a truncated snippet, and expose the count in the search report. I would also keep the second attempt that replaces escaped slashes, because it is a real quirk of embedded JSON.",
            },
            {
                "q": "app/domain/llm.py extract_json strips a code fence, tries json.loads, then falls back to a greedy regex {.*}. Why can that fallback return None even when the text contains valid JSON?",
                "a": "The greedy pattern matches from the first brace to the last brace, so two objects become one invalid span. A non-greedy match or raw_decode would return the first object. The function is right to return None instead of raising - model output is untrusted and the caller decides what to do - but the caller needs a way to tell 'no JSON' from 'ambiguous JSON'.",
            },
            {
                "q": "app/integrations/gmail.py save_token writes JSON to a .tmp file, chmods it to 0600 and then replaces the real file. Why all three steps?",
                "a": "The token file holds a refresh token, which is a bearer credential. 0600 limits it to the owner; the temp file plus replace is atomic, so a crash never leaves a half-written token that load_token would treat as disconnected; and writing the temp file first means the permissions are set before the secret appears at the final path. The Windows except OSError is honest: POSIX modes do not map exactly to ACLs.",
            },
            {
                "q": "app/notifications/telegram.py reads a JSON state file and writes back a trimmed list. What should happen when the file is corrupt?",
                "a": "Treat it as empty state, warn once, and continue - the state file is an optimisation (which notifications were already sent), not the source of truth. Crashing would stop notifications because of a stale cache; silently ignoring without a log would hide a real disk problem. The same distinction applies to any JSON blob you persist: decide whether it is a cache you can rebuild or data you cannot lose, and handle corruption accordingly.",
            },
        ],
        "exercise": (
            "Run the code unchanged and read the tagged output. Then add a second event whose amount is "
            "the float 19.9 and explain why the decoded Decimal branch and the float branch disagree. "
            "Fix it by converting at the producer, not by rounding at the consumer."
        ),
        "common_errors": [
            "Assuming JSON has datetime, tuple, set or Decimal types - it has only the six.",
            "Using the default float parser for money and then rounding the drift away.",
            "Emitting NaN or Infinity because allow_nan defaults to True, producing text many clients reject.",
            "Treating json.loads success as validation and crashing later on a missing key.",
            "Returning ORM objects directly so internal columns and lazy relationships leak into the API.",
        ],
        "modifications": [
            "Replace default() with pre-converting the event to dicts at the producer. Which version is easier to forget in a new code path?",
            "Add parse_float=Decimal to json.loads and re-run the float line. What changed and what did not?",
            "Remove sort_keys=True and compare two dumps of the same dict. Explain why the test comparison is now fragile.",
            "Add a strict validation step that rejects an unknown key and a string where an int is required.",
        ],
        "challenge": (
            "Design a versioned JSON envelope ({schema_version, data}) for the notification state "
            "file, with a decoder that accepts version 1 and 2 and refuses a future version instead "
            "of guessing. Write the tests for corrupt, old and future files."
        ),
        "interview": [
            {"q": "How do you serialize a datetime and a Decimal safely through an API?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is json.loads not enough validation for an incoming payload?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between a response model and returning the ORM object?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-testing": {
        "depth": "full",
        "intro": (
            "In one sentence: an API test asserts behaviour at the boundary - status code and "
            "response shape - against an isolated, deterministic app, covering the failure paths "
            "as carefully as the happy one. This lesson builds a testable service with a fake "
            "dependency and a fresh database per test, then shows the partial-write bug a "
            "happy-path-only suite would miss."
        ),
        "what": (
            "Testing an API means calling the app the way a client does - FastAPI's TestClient "
            "does this without a network - and checking observable results: status codes, body "
            "shape, persisted state and side effects on dependencies. A test is isolated when it "
            "cannot see another test's data, deterministic when it never depends on the network, "
            "a clock or a live model, and meaningful when it fails for a real behavioural reason "
            "rather than an implementation detail."
        ),
        "why": (
            "The happy path is the part you already exercised by hand. Bugs live in the empty "
            "string, the missing field, the expired token and the SMTP server that is down - and "
            "only a deterministic suite can run those cases on every commit. Isolation matters "
            "because tests that share state fail in random order; determinism matters because a "
            "flaky suite is ignored, and an ignored suite protects nothing."
        ),
        "where": [
            "Route-level tests with TestClient in CI",
            "Dependency overrides for the LLM, mailer or payment client",
            "A temporary SQLite database created and dropped per test",
            "Regression tests for a fixed bug before the fix ships",
            "Contract tests that pin the response shape a frontend depends on",
        ],
        "how": [
            "Set the environment before importing the app: a temporary data directory, a test database URL, live submission off and an unreachable model host. Settings and the engine are built at import time, so order matters.",
            "Create the schema once per session and reset data per test (drop and create, or a transaction rollback) so each test starts from a known state.",
            "Build the client with TestClient(app) and call endpoints with real paths and real payloads.",
            "Inject fakes through dependency overrides or constructor arguments instead of monkeypatching internals: a FakeNotifier records calls; a Notifier that raises tests the failure path.",
            "Assert the contract: status code, exact error body, required keys, and the state the endpoint should have changed - not log strings or private attributes.",
            "Cover four classes: happy path, validation error (4xx), authorization (401/403) and dependency failure (5xx).",
            "Keep unit tests for pure domain logic separate from HTTP tests; they are faster and point at the exact function when they fail.",
            "Run the same test against the buggy and the fixed version: a test that never failed before the fix proves nothing.",
        ],
        "tradeoffs": [
            "Many small unit tests vs a few end-to-end tests: units are fast and precise, end-to-end tests prove the wiring - you need both, in that order.",
            "Real database vs in-memory fake: the real engine catches SQL and constraint bugs; a fake is faster but can drift from production behaviour.",
            "Strict assertions on the whole body vs a few fields: full-body assertions catch accidental additions but break on every legitimate change.",
            "Mocking the dependency vs running it: mocks are deterministic and fast but test your assumption about the dependency, not the dependency.",
            "Test speed vs realism: a TestClient with an in-memory DB runs in milliseconds; a browser against a real server takes seconds - use the cheapest level that can catch the bug.",
        ],
        "architecture": [
            "tests/conftest.py: environment -> temporary data dir -> engine -> schema -> per-test reset -> client fixture",
            "test module: arrange (fixtures) -> act (client call) -> assert (status, body, state)",
            "fakes: a notifier that records, a notifier that fails, an LLM that returns fixed output",
            "separation: domain unit tests vs HTTP integration tests vs end-to-end tests",
        ],
        "worked_example": (
            "JobService.create writes a row and then notifies. With a FakeNotifier the happy test "
            "gets 201 and can read the row back. With a Notifier that raises, the endpoint catches "
            "RuntimeError and returns 503 - which looks correct until the test reads the database "
            "and finds the job row still there: the write happened before the notification failed. "
            "That partial write is invisible to a test that only asserts the status code, and it is "
            "exactly what a per-test database plus a state assertion reveals."
        ),
        "skeleton": """import sqlite3


class FakeNotifier:
    def __init__(self):
        self.sent = []

    def send(self, to, subject):
        self.sent.append((to, subject))


def fresh_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT)")
    return conn


def create_endpoint(service, payload):
    # TODO: 422 for a non-string title, 201 on success,
    # 400 for a domain error, 503 when the notifier fails
    ...


def test_happy_path():
    # TODO: assert status, body and that the row is readable
    ...


def test_dependency_failure():
    # TODO: use a notifier that raises and assert the 503
    ...
""",
        "implementation": """import sqlite3


class Notifier:
    def send(self, to, subject):
        raise RuntimeError("smtp down")


class FakeNotifier:
    def __init__(self):
        self.sent = []

    def send(self, to, subject):
        self.sent.append((to, subject))


class JobService:
    def __init__(self, conn, notifier):
        self.conn = conn
        self.notifier = notifier

    def create(self, title):
        if not title.strip():
            raise ValueError("title is required")
        cur = self.conn.execute("INSERT INTO jobs (title) VALUES (?)", (title,))
        self.notifier.send("ops@example.test", f"new job: {title}")
        return {"id": cur.lastrowid, "title": title}

    def get(self, job_id):
        row = self.conn.execute("SELECT id, title FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return {"id": row[0], "title": row[1]} if row else None


def fresh_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT)")
    return conn


def create_endpoint(service, payload):
    if not isinstance(payload.get("title"), str):
        return 422, {"detail": "title must be a string"}
    try:
        return 201, service.create(payload["title"])
    except ValueError as exc:
        return 400, {"detail": str(exc)}
    except RuntimeError:
        return 503, {"detail": "notifier unavailable"}


def test_happy_path():
    service = JobService(fresh_db(), FakeNotifier())
    status, body = create_endpoint(service, {"title": "Backend Engineer"})
    assert status == 201
    assert body["title"] == "Backend Engineer"
    assert service.get(body["id"]) == body
    return "happy path: 201 and the row is readable"


def test_validation_error():
    service = JobService(fresh_db(), FakeNotifier())
    status, body = create_endpoint(service, {"title": "   "})
    assert status == 400
    assert body == {"detail": "title is required"}
    assert service.get(1) is None
    return "validation: 400 and nothing was written"


def test_dependency_failure():
    service = JobService(fresh_db(), Notifier())
    status, body = create_endpoint(service, {"title": "Backend Engineer"})
    assert status == 503
    print("PASS dependency failure: 503 returned")
    print("NOTE partial write:", service.get(1))


def test_isolation():
    first = JobService(fresh_db(), FakeNotifier())
    first.create("one")
    second = JobService(fresh_db(), FakeNotifier())
    assert second.get(1) is None
    return "isolation: a new in-memory DB per test"


for test in (test_happy_path, test_validation_error, test_isolation):
    print("PASS", test())
test_dependency_failure()
""",
        "line_notes": [
            "fresh_db() is the isolation boundary: every test gets its own in-memory database, so order cannot matter.",
            "The fake records calls instead of sending mail; the failing notifier is a one-method class, which is all you need to simulate an outage.",
            "create_endpoint maps domain errors to HTTP statuses in one place - the test asserts the mapping, not the exception type.",
            "Asserting the body and the persisted row checks behaviour; asserting internal calls would freeze the implementation.",
            "The validation test also checks that nothing was written: a 400 with a stray row is still a bug.",
            "The dependency-failure test asserts the 503 and then prints the leftover row: the status is right, the transaction is not.",
            "Running tests as plain functions keeps the demo standard-library only; in the real repo pytest collects the same shape.",
        ],
        "expected_output": """PASS happy path: 201 and the row is readable
PASS validation: 400 and nothing was written
PASS isolation: a new in-memory DB per test
PASS dependency failure: 503 returned
NOTE partial write: {'id': 1, 'title': 'Backend Engineer'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test for the create endpoint is green, but production shows jobs that were never "
            "announced. The endpoint returns 503 when the notifier fails, yet the INSERT already "
            "committed, so the caller retries and creates a duplicate. Reproduce it by making the "
            "notifier raise in a test and asserting the database is unchanged - the assertion "
            "fails, which is the bug. The fix is a transaction boundary: write and notify inside "
            "one unit of work, roll back on failure, or make notification async and idempotent "
            "(outbox pattern). Then add a regression test that failed before the fix. A second "
            "lesson: the original test only checked the status code, so it certified a half-done "
            "operation."
        ),
        "followups": [
            {
                "q": "Why set environment variables before importing the app in conftest.py?",
                "a": "Because settings and the database engine are created at import time - get_settings reads the environment once and the engine binds to DATABASE_URL. If a test changes the environment after the import, it silently keeps the old database. Setting JOB_AGENT_DATA_DIR, DATABASE_URL and APP_SECRET_KEY first is what makes the suite isolated from your real local data.",
            },
            {
                "q": "When do you use a fake and when do you hit the real dependency?",
                "a": "Fake it when it is slow, paid, nondeterministic or external: the LLM, SMTP, payment. Keep it real when its behaviour is what you are testing - SQLite for SQL, the FastAPI router for routing. Integration tests against the real dependency belong in a smaller, slower suite, not in every unit test.",
            },
            {
                "q": "What should a test assert - status code, body or both?",
                "a": "Both, plus the state change. The status code is the contract's coarse signal; the body is what the client actually reads; the database row is whether the operation really happened. Avoid asserting log strings or private methods: they change for reasons unrelated to behaviour.",
            },
            {
                "q": "How do you test an authorization failure?",
                "a": "Create two identities - an owner and a stranger - and assert the stranger gets 403 (or 401 when unauthenticated) for each protected route, including the read of someone else's id. Test the negative case per route, not once globally, because a forgotten dependency on a new route is exactly the failure you are looking for.",
            },
            {
                "q": "What makes a test flaky, and how do you fix it?",
                "a": "Shared state, wall-clock time, random values, network calls and ordering assumptions. Fix by isolating storage per test, injecting a clock, seeding randomness, faking the network and never depending on test order. A flaky test should be quarantined and fixed, not retried - retries hide the bug.",
            },
        ],
        "spoken_answer": (
            "I test at the API boundary with TestClient, and I make the suite deterministic before "
            "writing assertions: environment set before app import, a temporary database per test, "
            "external services replaced by fakes. Each endpoint gets four tests - happy path, "
            "validation, authorization and dependency failure - and I assert status, body shape and "
            "the state that should have changed. Pure domain logic gets unit tests separately, "
            "because they fail faster and point at the exact function. I also check that a new "
            "regression test fails on the old code before the fix, otherwise it proves nothing."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py sets JOB_AGENT_DATA_DIR, DATABASE_URL, AGENT_LIVE_SUBMIT and an unreachable OLLAMA_HOST before importing app. Why that order, and why an unreachable host instead of deleting the variable?",
                "a": "Because import-time singletons read the environment once: the engine binds to DATABASE_URL and get_settings caches a Settings object. Setting the variables first guarantees no test can touch the real database or submit live. Pointing OLLAMA_HOST at port 9 with a 2-second timeout makes the 'no model' path fast and deterministic - the client fails quickly the same way every time, instead of hanging on a real local model or depending on whether one happens to be running.",
            },
            {
                "q": "tests/conftest.py has an autouse clean_db fixture that drops and recreates every table per test. What does that buy, and what does it cost?",
                "a": "It buys order independence: every test starts empty, so a test cannot pass because an earlier one left a row. The cost is speed - dropping and recreating every table per test is slower than rolling back a transaction - and it hides code that assumes pre-existing data. For a small SQLite suite the trade is fine; at scale I would wrap each test in a transaction and roll back instead.",
            },
            {
                "q": "tests/test_app_shell.py uses TestClient(app, client=(\"192.168.1.50\", 5000)) and monkeypatch to test the remote-access guard. Why is that better than only testing loopback?",
                "a": "Because the guard's whole purpose is the non-loopback branch: loopback is always allowed. By faking the client address the test exercises the 403 default, the missing-token 403 and the token cookie path exactly as a LAN client would. monkeypatch.setenv and delenv keep each case isolated and restore the environment afterwards, so the tests do not depend on the developer's machine.",
            },
            {
                "q": "tests/test_coach_content.py asserts validate() == [] and that the curriculum is large enough. Is that a unit test or something else?",
                "a": "It is an integrity test over data, not a behaviour test of one function. It catches duplicate slugs, broken prerequisite links, missing summaries and invalid levels across the whole registry - failures that would otherwise surface as a 500 on a topic page. Asserting a minimum size is a guard against accidental truncation; it is a weak assertion by design, because exact counts would break on every content addition.",
            },
        ],
        "exercise": (
            "Run the file unchanged and note the partial write. Then wrap create() in a transaction: use "
            "conn.execute and roll back when the notifier raises, and make the dependency-failure test "
            "assert that get(1) is None. Confirm the test fails before your fix and passes after it."
        ),
        "common_errors": [
            "Testing only the happy path and calling the endpoint covered.",
            "Pointing tests at the production or developer database instead of a temporary one.",
            "Asserting on log strings or private methods, so refactors break tests without a behaviour change.",
            "Calling a live LLM or network in unit tests, making the suite slow and flaky.",
            "Writing a regression test after the fix without checking that it fails on the old code.",
        ],
        "modifications": [
            "Add a test for a non-string title and assert 422 - it is already handled, so the test should pass immediately.",
            "Add a duplicate-title constraint to the table and a test that the second insert returns 400, not a 500 traceback.",
            "Replace the in-memory database with a temporary file and explain what isolation now requires.",
            "Add a FakeNotifier assertion that exactly one email was sent on the happy path.",
        ],
        "challenge": (
            "Refactor the create path to be atomic: persist the job and the pending notification in one "
            "transaction, then send after commit with a retry. Write the failing test first, then the fix, "
            "and keep the 503 contract."
        ),
        "interview": [
            {"q": "How do you test a FastAPI endpoint that calls an external service?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a temporary database per test better than a shared one?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between a unit test and an integration test here?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-caching": {
        "depth": "full",
        "intro": (
            "In one sentence: a cache trades freshness for latency and load, and the hard part is "
            "not the read path - it is expiry, invalidation and the stampede when many requests miss "
            "at once. This lesson implements cache-aside with TTL, shows a stale read after a "
            "write, and spreads expiry with jitter."
        ),
        "what": (
            "A cache is a copy of data kept closer to the reader than the source of truth. "
            "Cache-aside (lazy loading) means the application reads the cache, loads from the "
            "source on a miss, writes the value back and serves it. A TTL bounds how long a copy "
            "may be stale; explicit invalidation removes it earlier. The cache is an optimisation: "
            "the system must still be correct when it is empty, cold or wrong for one TTL."
        ),
        "why": (
            "The same expensive read - a database query, a model status check, a remote API - is "
            "often repeated many times with the same answer. Caching turns repeats into memory "
            "lookups and protects the source from load. It also introduces a second copy of the "
            "truth, so every cache decision is a consistency decision: what stale data is "
            "acceptable, for how long, and who is allowed to see it?"
        ),
        "where": [
            "A product catalogue or search result read many times per second",
            "Session data in Redis shared by several app workers",
            "A model or service status check that is expensive and rarely changes",
            "Settings loaded once per process with lru_cache",
            "An HTTP response cache with ETag or Cache-Control headers",
        ],
        "how": [
            "Read the cache with a key that includes every input that changes the result - user, tenant, filters, locale.",
            "On a hit, return the value. On a miss, load from the source, store it with a TTL, and return it.",
            "Choose the TTL from the acceptable staleness, not from habit: a status check can be minutes old, an account balance cannot.",
            "Invalidate on writes you control (delete or update the key after the transaction commits) instead of waiting for the TTL.",
            "Never cache per-user sensitive data under a shared key; the key must include the identity or the data must not be cached.",
            "Bound memory: an eviction policy (LRU/LFU) plus TTLs stops the cache from becoming an accidental database.",
            "Spread expiry with jitter so a batch of keys written together does not all expire in the same second.",
            "Measure hits, misses and load count - a cache that never hits is pure complexity.",
        ],
        "tradeoffs": [
            "Freshness vs latency: every second of TTL is a second a write can be invisible to readers.",
            "Invalidate-on-write vs TTL-only: invalidation is fresher but adds a failure mode (a failed delete leaves stale data until TTL); TTL-only is simple but always eventually stale.",
            "Cache-aside vs write-through: cache-aside is simple and only caches what is read; write-through keeps the cache warm but couples every write to the cache.",
            "Local in-process cache vs shared Redis: local is fastest but per-process and lost on restart; shared is consistent across workers but adds a network hop and serialization.",
            "Big TTL vs small TTL: big TTL means fewer loads and more staleness; small means fresher and more load - jitter softens the cliff.",
            "Caching everything vs caching the hot path: every cached key needs an invalidation story and memory budget.",
        ],
        "architecture": [
            "read path: request -> key -> cache.get -> hit? return : load source -> cache.set -> return",
            "write path: transaction -> commit -> cache.delete (or update) -> later reads reload",
            "expiry: deadline = now + ttl + jitter; an entry is valid only while now < deadline",
            "stampede: on expiry many requests miss together -> single-flight lock or probabilistic early refresh",
            "observability: hits, misses, loads, evictions, stale-served count",
        ],
        "worked_example": (
            "A user profile is read twice: the first read misses and loads version 1, the second is "
            "a hit. A write changes the database to version 2, but the next read still returns "
            "version 1 from the cache - the stale window. Deleting the key forces a reload and the "
            "reader sees version 2; letting the TTL expire does the same ten seconds later. The "
            "counters show three loads and two hits, which is how you notice a cache that is not "
            "earning its keep. The jitter histogram shows 60 keys with a 60-second TTL spread over "
            "six two-second buckets instead of expiring together."
        ),
        "skeleton": """class Clock:
    def __init__(self):
        self.now = 0.0

    def tick(self, seconds):
        self.now += seconds


class TTLCache:
    def __init__(self, clock, ttl):
        self.clock = clock
        self.ttl = ttl
        self.rows = {}

    def get(self, key):
        # TODO: return None when missing or expired
        ...

    def set(self, key, value):
        # TODO: store (deadline, value)
        ...


def read_user(cache, key):
    # TODO: cache-aside - read, load on miss, write back
    ...
""",
        "implementation": """import random


class Clock:
    def __init__(self):
        self.now = 0.0

    def tick(self, seconds):
        self.now += seconds


class TTLCache:
    def __init__(self, clock, ttl):
        self.clock = clock
        self.ttl = ttl
        self.rows = {}
        self.hits = 0
        self.misses = 0

    def get(self, key):
        row = self.rows.get(key)
        if row is None or self.clock.now >= row[0]:
            self.misses += 1
            return None
        self.hits += 1
        return row[1]

    def set(self, key, value):
        self.rows[key] = (self.clock.now + self.ttl, value)

    def delete(self, key):
        self.rows.pop(key, None)


DB = {"user:1": {"name": "Asha", "version": 1}}
LOADS = []


def read_user(cache, key):
    value = cache.get(key)
    if value is not None:
        return value
    LOADS.append(key)
    value = dict(DB[key])
    cache.set(key, value)
    return value


def write_user(key, name):
    row = DB[key]
    DB[key] = {"name": name, "version": row["version"] + 1}


clock = Clock()
cache = TTLCache(clock, ttl=10)

print("read:", read_user(cache, "user:1"))
print("read:", read_user(cache, "user:1"))
write_user("user:1", "Asha Rao")
print("db after write:", DB["user:1"])
print("read:", read_user(cache, "user:1"), "<- stale")
cache.delete("user:1")
print("after invalidate:", read_user(cache, "user:1"))
clock.tick(10)
print("after ttl:", read_user(cache, "user:1"))
print("loads:", len(LOADS), "hits:", cache.hits, "misses:", cache.misses)

rng = random.Random(7)
buckets = [0] * 6
for _ in range(60):
    ttl = 60 + rng.uniform(-6, 6)
    buckets[min(5, max(0, int((ttl - 54) // 2)))] += 1
print("ttl buckets (54-66s in 2s steps):", buckets)
""",
        "line_notes": [
            "The cache stores (deadline, value), so expiry is one comparison and the clock is injected - tests never sleep.",
            "get() counts hits and misses; without those counters you cannot tell whether the cache helps.",
            "read_user is cache-aside: read, load on miss, write back. The source of truth is still DB.",
            "write_user updates the database only - deliberately, to show the stale window before invalidation.",
            "delete(key) is the invalidation step; after it the next read reloads.",
            "clock.tick(10) reaches the deadline exactly, so the entry expires: the boundary is now >= deadline.",
            "Jitter uses a seeded RNG so the histogram is reproducible; in production it would be ttl * random() per key.",
        ],
        "expected_output": """read: {'name': 'Asha', 'version': 1}
read: {'name': 'Asha', 'version': 1}
db after write: {'name': 'Asha Rao', 'version': 2}
read: {'name': 'Asha', 'version': 1} <- stale
after invalidate: {'name': 'Asha Rao', 'version': 2}
after ttl: {'name': 'Asha Rao', 'version': 2}
loads: 3 hits: 2 misses: 3
ttl buckets (54-66s in 2s steps): [15, 10, 9, 12, 9, 5]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report that a renamed profile keeps showing the old name for up to ten "
            "minutes. The read path is correct; the write path updates the database and never "
            "touches the cache, so readers keep getting the cached copy until the TTL. Reproduce "
            "it with the two reads around write_user in this lesson. Diagnose by checking the "
            "cache counters: a high hit rate during the stale window proves the read never "
            "reached the database. Fixes, in order: delete the key after the write commits; if "
            "deletes can fail, shorten the TTL and accept bounded staleness; for hot keys add "
            "single-flight so a burst of misses causes one load, not one per request. Do not "
            "update the cache before the transaction commits - a rollback then leaves a value "
            "that never existed in the database."
        ),
        "followups": [
            {
                "q": "Why delete the cache key after a write instead of updating it with the new value?",
                "a": "Deleting is a no-op if the key is absent and cannot install a stale value from a race between two writers. Updating looks faster but two concurrent writes can finish out of order and leave the older value in the cache. The pattern 'update the database, then delete' is simpler to reason about; the next read repopulates with whatever the database now says.",
            },
            {
                "q": "What is a thundering herd, and how do you prevent it?",
                "a": "A popular key expires and every request misses at once, all hitting the database - sometimes taking it down. Prevent with single-flight (one loader per key, others wait or serve stale), probabilistic early expiry (refresh before the deadline with rising probability), TTL jitter so keys do not expire together, or serve-stale-while-revalidate. The cheapest first step is jitter plus a short stale-while-revalidate window.",
            },
            {
                "q": "What must be in the cache key?",
                "a": "Every input that can change the result: the entity id, the tenant or user, filters, pagination, locale and any feature flag that changes the output. A missing tenant in the key is a cross-tenant data leak, not a performance bug. When in doubt, add the input - a longer key is cheaper than a wrong hit.",
            },
            {
                "q": "Why not cache everything with a long TTL?",
                "a": "Because each cached key needs memory, an invalidation story and a consistency argument. Long TTLs make stale data normal, memory grows until eviction starts discarding the hot entries, and sensitive values live longer than they should. Cache the measured hot path, with the shortest TTL that meets the latency goal.",
            },
            {
                "q": "When is a cache the wrong answer?",
                "a": "When the data must be strongly consistent (an account balance you are about to debit), when the read is already cheap, when the hit rate would be near zero, or when the key space is unbounded and per-user. In those cases fix the query or the index instead - a cache hides a slow source rather than making it fast.",
            },
        ],
        "spoken_answer": (
            "A cache is a copy closer to the reader. I use cache-aside by default: read the cache "
            "with a key that includes every input, load on a miss, write back with a TTL chosen "
            "from the acceptable staleness, and invalidate on writes I control. The failure modes "
            "are stale reads after a write, a thundering herd when a hot key expires, memory "
            "growth without eviction, and cross-user leaks from a bad key. I spread expiry with "
            "jitter, add single-flight for hot keys, and watch hit rate and load count - if the "
            "cache does not hit, I delete it. And I never let correctness depend on the cache: it "
            "must be correct when empty."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/service.py keeps _CACHE in a module-level dict with CACHE_TTL_SECONDS = 600 and a clear_cache() helper. What does an in-process cache imply for a multi-worker deployment?",
                "a": "Each worker has its own copy, so N workers can each load the same adapter result - N times the work - and an invalidation only clears the worker that served the write. It is also lost on restart. For one desktop process that is fine and simple; for several workers you would move to a shared cache such as Redis and accept the network hop, serialization and a shared invalidation strategy. Naming the trade-off is more important than the choice.",
            },
            {
                "q": "The cache key at app/recruitment/service.py includes adapter.key, role, location and freshness_days. Why every one of those?",
                "a": "Because each changes the fetched result. Reusing a key across two roles would serve one search's listings to another - a correctness bug disguised as a speed-up. The key must encode the full input, and the cheapest way to get that right is to derive it from the request object rather than hand-building a string.",
            },
            {
                "q": "app/api/routes.py caches the model status for 120 seconds while app/coach/routes.py uses 300. Why different TTLs for the same kind of check?",
                "a": "The TTL should follow the staleness the caller can tolerate and the cost of the miss. The main dashboard shows the status prominently and users act on it, so two minutes is a reasonable freshness bound; the coach page uses it as background context where five minutes is fine. The lesson is that TTL is a product decision per call site, not a global constant - and both are short compared with the 600-second recruitment cache because the underlying status can change quickly.",
            },
            {
                "q": "app/config.py marks get_settings with @lru_cache(maxsize=1). What does that give, and what does it break in tests?",
                "a": "It gives one Settings object per process: YAML files are read once, and every caller shares the same configuration. It breaks the assumption that changing an environment variable takes effect immediately - tests must set the environment before the first call, or call get_settings.cache_clear(). That is exactly why tests/conftest.py configures the environment before importing the app.",
            },
        ],
        "exercise": (
            "Run the file unchanged and find the stale read. Then add invalidation inside write_user "
            "(cache.delete) and re-run: the stale line should disappear. Finally, set the TTL to 100 "
            "and explain what changes for the 'after ttl' line and what does not."
        ),
        "common_errors": [
            "Treating the cache as always consistent and reading it after a write that bypassed it.",
            "Omitting a filter or tenant from the key, causing one user to see another's data.",
            "No TTL and no eviction, so the cache grows without bound.",
            "Caching the failure result of a transient error for the full TTL.",
            "Measuring nothing, so nobody knows the hit rate or whether the cache pays for itself.",
        ],
        "modifications": [
            "Add TTL jitter to TTLCache.set and observe that the exact-expiry test needs a different assertion.",
            "Add a per-key lock (a simple dict of booleans is enough) and show how a second miss would wait instead of loading twice.",
            "Cache a None result on purpose and explain the difference between 'absent' and 'known absent' - then fix it with a sentinel.",
            "Add an eviction policy with a maximum size and a counter of evictions.",
        ],
        "challenge": (
            "Implement single-flight cache-aside: concurrent reads of an expired key trigger exactly one load, "
            "others wait and receive its value. Simulate concurrency deterministically with an event list or "
            "threads plus a barrier, and prove the load count is one."
        ),
        "interview": [
            {"q": "How do you handle cache invalidation after a write?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is a cache stampede and how do you prevent it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you use Redis instead of an in-process cache?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-secrets": {
        "depth": "full",
        "intro": (
            "In one sentence: a secret is any value that grants access, so managing it means "
            "keeping it out of Git, logs and images, injecting it at runtime, scoping it tightly "
            "and rotating it when it leaks. This lesson shows redaction, masking, fingerprints "
            "and fail-closed loading, then traces where this repo keeps its credentials."
        ),
        "what": (
            "Secrets management is the lifecycle of credentials: passwords, API keys, tokens, "
            "connection strings and signing keys. The lifecycle has five parts - storage (a "
            "manager, not a file in the repo), distribution (environment injection at start-up), "
            "authorisation (least privilege and short lifetimes), detection (log redaction, "
            "secret scanning) and response (revoke, rotate, audit). A .env file is a local "
            "convenience for development, not a production secret store."
        ),
        "why": (
            "A leaked secret stays leaked: Git history, CI logs, crash dumps, backups and Docker "
            "layers keep copies long after the line is deleted. Rotation is the only real "
            "remediation - deleting the file is cosmetic. Least privilege limits the blast radius "
            "while you rotate, and short-lived credentials make a leak expire on its own. Most "
            "leaks are mundane: a debug log line, a committed .env, a token in a notebook."
        ),
        "where": [
            "API keys and database URLs injected into a service at deploy time",
            "Session signing keys and OAuth client secrets",
            "Refresh tokens stored on disk for a local integration",
            "CI/CD variables consumed by a build",
            "Local development .env files that must never be committed",
        ],
        "how": [
            "Never put a secret in source, a README, a test fixture or a Dockerfile: images are pullable and layers are forever.",
            "Ignore the files that hold secrets (.env, token JSON, *.db) and keep a checked-in .env.example with placeholders only.",
            "Inject at runtime from the environment or a secret manager; do not bake values into the image or the repo.",
            "Fail closed when a required secret is missing - a service that starts with an empty key is worse than one that refuses to start.",
            "Scope each credential: one key per service, least privilege, separate credentials per environment.",
            "Prefer short-lived credentials (OIDC to the cloud, refresh-token rotation) over static long-lived keys.",
            "Never log the value: redact known secrets from log lines and print a mask or a fingerprint for identification.",
            "Rotate on a schedule and immediately on a suspected leak: issue the new one, deploy, verify, revoke the old one.",
            "Scan history if a leak is suspected, then rotate first and clean history second - the old key is already compromised.",
        ],
        "tradeoffs": [
            "Environment variables vs a secret manager: env is simple and universal but visible to child processes, crash dumps and /proc; a manager adds an auth step and a network dependency but gives audit, rotation and short-lived credentials.",
            ".env vs real environment: .env is convenient locally and easy to leak; load_dotenv(override=False) keeps a real environment authoritative over the file.",
            "Rotation frequency vs breakage: rotating often shrinks the leak window but every consumer must read the new value - hard-coded copies break silently.",
            "Redaction vs debuggability: redacting too much makes logs useless; redacting too little leaks. Redact values, keep key names and fingerprints.",
            "Long-lived keys vs short-lived tokens: static keys are simple and dangerous; short-lived tokens need a refresh mechanism but expire when stolen.",
        ],
        "architecture": [
            "source of truth: secret manager or deployment environment -> process env at start-up",
            "local development: .env (gitignored) -> load_dotenv(override=False) -> Settings",
            "consumption: Settings object -> client constructor, never a module-level literal",
            "protection: .gitignore + secret scanning + log redaction",
            "response: detect -> revoke -> rotate -> redeploy -> audit",
        ],
        "worked_example": (
            "A config loader requires DATABASE_URL and API_KEY and refuses to continue when one is "
            "missing, so a misconfigured deploy fails at start-up instead of at the first query. "
            "The API key is shown as sk...4a plus an eight-character SHA-256 fingerprint: enough "
            "to tell which key is deployed, useless to an attacker. A log line that would have "
            "printed the bearer token is passed through redact(), which replaces every known "
            "secret value with a named marker. The fingerprint changes after rotation, which is how "
            "you verify the new key is the one running."
        ),
        "skeleton": """ENV = {
    "DATABASE_URL": "postgres://app@db.internal/jobs",
    "API_KEY": "sk-live-9f8e7d6c5b4a",
}


def load_config(env):
    # TODO: require DATABASE_URL and API_KEY, raise SystemExit if missing
    ...


def mask(secret):
    # TODO: first two and last two characters only
    ...


def redact(line, env):
    # TODO: replace every secret value in the line with a marker
    ...


# TODO: print the loaded names, a masked key, a redacted log line
""",
        "implementation": """import hashlib

ENV = {
    "DATABASE_URL": "postgres://app@db.internal/jobs",
    "API_KEY": "sk-live-9f8e7d6c5b4a",
    "SMTP_PASSWORD": "hunter2-but-longer",
}

REQUIRED = ("DATABASE_URL", "API_KEY")


def load_config(env):
    missing = [name for name in REQUIRED if not env.get(name)]
    if missing:
        raise SystemExit(f"missing required config: {', '.join(missing)}")
    return {name: env[name] for name in REQUIRED}


def fingerprint(secret):
    return hashlib.sha256(secret.encode()).hexdigest()[:8]


def mask(secret):
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:2]}...{secret[-2:]}"


def redact(line, env):
    for name, value in env.items():
        if value and len(value) >= 6:
            line = line.replace(value, f"<{name}:redacted>")
    return line


cfg = load_config(ENV)
print("loaded:", sorted(cfg))
print("api key:", mask(ENV["API_KEY"]), "fingerprint:", fingerprint(ENV["API_KEY"]))
print("db url:", ENV["DATABASE_URL"])

leaky = f"request failed: Authorization: Bearer {ENV['API_KEY']}"
print("raw log:", leaky)
print("redacted:", redact(leaky, ENV))

print("rotate: old", fingerprint("sk-live-9f8e7d6c5b4a"), "new", fingerprint("sk-live-001122334455"))

try:
    load_config({"DATABASE_URL": "sqlite:///local.db"})
except SystemExit as exc:
    print("fail closed:", exc)
""",
        "line_notes": [
            "REQUIRED is the contract: a missing secret raises at start-up, not at the first request.",
            "mask() keeps two characters on each side so a human can recognise a key without seeing it.",
            "fingerprint() hashes the value: it changes when the key changes but cannot be reversed into the key.",
            "redact() matches whole secret values, not patterns, so it cannot mangle unrelated text.",
            "The short-value guard avoids redacting 'true' or '0' and destroying the log line.",
            "The raw/redacted pair prints the same message twice on purpose - the difference is the lesson.",
            "SystemExit is caught only to print the message; in a real service it would stop the process.",
        ],
        "expected_output": """loaded: ['API_KEY', 'DATABASE_URL']
api key: sk...4a fingerprint: 7e65f47d
db url: postgres://app@db.internal/jobs
raw log: request failed: Authorization: Bearer sk-live-9f8e7d6c5b4a
redacted: request failed: Authorization: Bearer <API_KEY:redacted>
rotate: old 7e65f47d new 3ef2f981
fail closed: missing required config: API_KEY""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A support engineer pastes a full log into a ticket and the Authorization header is in "
            "it. The key is now in the ticket system, the chat backup and the mail notification. "
            "Deleting the ticket does not help. Correct response order: (1) revoke and rotate the "
            "key immediately - assume it is compromised; (2) deploy the new value and confirm by "
            "fingerprint that the new key is live; (3) find the logging statement that printed the "
            "header and redact it at the source; (4) scan Git history and logs for other copies; "
            "(5) only then clean up the artefacts. Rotating last, or just deleting the message, is "
            "the classic mistake. The mask-and-fingerprint helpers in this lesson are what (2) and "
            "(4) use."
        ),
        "followups": [
            {
                "q": "Are environment variables a safe place for secrets?",
                "a": "Safer than source code, but not airtight. They are visible to child processes, may appear in crash dumps or /proc, and are easy to print accidentally. A secret manager that injects short-lived credentials at runtime is stronger; the environment is the delivery mechanism, not the vault. On shared hosts, least privilege on the filesystem and process list matters too.",
            },
            {
                "q": "What do you do first when a key leaks - delete the commit or rotate?",
                "a": "Rotate. The old value must be assumed compromised the moment it was exposed; rewriting history does not un-expose it and can break everyone's clone. Rotate and redeploy, verify with a fingerprint, and only then clean history or delete the artefact.",
            },
            {
                "q": "Why keep a .env.example if .env is gitignored?",
                "a": "It documents the names and shape of the configuration without the values: which variables exist, which are required, and what format they take. A new developer copies it to .env and fills in their own values. Secrets never appear in the example - only placeholders and comments.",
            },
            {
                "q": "How do you tell which of five deployed keys is in use without printing any of them?",
                "a": "Publish a non-reversible fingerprint - a truncated hash - alongside the deployment. Comparing fingerprints identifies the key while revealing nothing usable. That is also how you verify a rotation actually took effect.",
            },
            {
                "q": "Why is a secret in a Docker layer still exposed after you delete it in a later layer?",
                "a": "Because layers are immutable: the earlier layer still contains the file, and anyone who pulls the image can read it. Build arguments and COPY of a secret create such layers. The fix is multi-stage builds, BuildKit secret mounts, or injecting at runtime - never baking the value in at all.",
            },
        ],
        "spoken_answer": (
            "I treat secrets as a lifecycle. They never enter the repo - .gitignore covers .env and token "
            "files, and a checked-in .env.example holds only placeholders. They are injected at runtime from "
            "the environment or a secret manager, scoped per service and preferably short-lived. The service "
            "fails closed if a required one is missing. I never log values: logs get a mask or a fingerprint "
            "instead, and redaction happens at the source. If one leaks, I rotate first, verify the new one "
            "by fingerprint, then clean up and audit. Deleting the file or the commit without rotating is "
            "the mistake I watch for."
        ),
        "project_drill": [
            {
                "q": ".gitignore lists .env, .env.* with !.env.example, google_oauth_token.json, *.db and the data directories. Why the negation line, and why is ignoring a file not enough protection?",
                "a": "The negation keeps the documentation file tracked while every real .env variant is ignored. Ignoring is only a default for new files - git add -f, a .env copied to another name, or a value pasted into a tracked file bypasses it, and history keeps anything already committed. So .gitignore is the first layer, not the guarantee: secret scanning and rotation are the others.",
            },
            {
                "q": "app/config.py calls load_dotenv(env_path, override=False) and reads APP_SECRET_KEY with a default of 'change-me-in-your-own-env'. What do those two choices mean together?",
                "a": "override=False means a real environment variable wins over the .env file - the deployment's value is authoritative and a stale local file cannot silently override it. The default is the opposite lesson: a default secret is a known secret, so any real deployment must set APP_SECRET_KEY. A default keeps development frictionless while making the insecure case visible; better still would be failing closed in production.",
            },
            {
                "q": "app/integrations/gmail.py stores the OAuth token under the data directory with chmod 0600 and an atomic replace. Why treat that JSON like a password?",
                "a": "Because a refresh token is a bearer credential: anyone who reads it can act as the account until it is revoked. 0600 limits it to the owner, the temp-then-replace avoids a half-written file, and keeping it out of the repo and out of OneDrive keeps it out of backups and sync. The token is the secret - the client id is not.",
            },
            {
                "q": "app/api/main.py reads REMOTE_UI_TOKEN from the environment on every request and compares with secrets.compare_digest. What operational properties come from reading it per request?",
                "a": "Rotation without a restart: change the variable in the process environment and the next request uses the new value (in practice a restart is still needed to change the environment, but the code does not cache the old one). Failing closed when it is empty, and refusing even when ALLOW_REMOTE_UI is set but the token is missing, is the right default for a dashboard that can approve applications and read documents.",
            },
            {
                "q": "tests/conftest.py sets APP_SECRET_KEY to 'test-secret'. Why is that acceptable in a test and never in production?",
                "a": "The test value only signs cookies inside a throwaway process with a temporary database - there is nothing to protect. In production the same value would let anyone forge a session cookie. The rule: a secret used in tests must be obviously fake, unique to tests, and unable to unlock anything real.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a second log line containing SMTP_PASSWORD and confirm "
            "redact() catches it too. Finally remove the len(value) >= 6 guard, pass a secret of 'on', "
            "and explain why the log line becomes unreadable - then restore the guard."
        ),
        "common_errors": [
            "Committing .env or a token file, then deleting it without rotating the credential.",
            "Logging a request's Authorization header or a Settings repr that includes secrets.",
            "Passing secrets as Docker build arguments or COPY-ing them into an image layer.",
            "Using one long-lived key for every service and environment.",
            "Starting the service with an empty key instead of failing closed.",
        ],
        "modifications": [
            "Add a check that refuses the known default APP_SECRET_KEY value and print the error.",
            "Change redact() to also handle a secret split across two log lines - explain why that is hard and what you would log instead.",
            "Add a fingerprint check that asserts the rotated key differs from the old one.",
            "Move the secrets from the ENV dict into a file-backed store simulation and list what changes for rotation.",
        ],
        "challenge": (
            "Design a rotation procedure for a key used by five services: order the steps, say how you "
            "verify each step, and explain how to roll back without leaving two valid keys forever."
        ),
        "interview": [
            {"q": "What do you do when a secret is committed to Git?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why are environment variables not a complete secrets solution?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep secrets out of logs and images?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-password": {
        "depth": "full",
        "intro": (
            "In one sentence: store passwords only as the output of a slow, salted, memory-hard KDF, verify in constant time, and rehash on login when the parameters improve. This lesson implements scrypt storage, shows why a unique salt matters, and covers the migration and comparison bugs that real systems hit."
        ),
        "what": (
            "Password storage is one-way: you keep a verifier, not the password. A key-derivation "
            "function (Argon2id, bcrypt, scrypt, PBKDF2) is deliberately expensive, a unique random "
            "salt per user makes precomputed tables useless, and a constant-time comparison "
            "prevents a timing side channel during verification. A pepper is an extra "
            "application-wide secret mixed in, stored outside the database."
        ),
        "why": (
            "Databases leak. When they do, the question is how long the attacker needs to recover "
            "passwords: a single SHA-256 is billions of guesses per second on a GPU, while a "
            "memory-hard KDF with tuned cost is thousands. Users reuse passwords, so a leak here "
            "becomes a breach elsewhere. Slow hashing also buys time to force a reset after a breach."
        ),
        "where": [
            "User account tables in any web application",
            "API keys and recovery codes stored hashed at rest",
            "Session signing keys and one-time tokens",
            "CLI tools that store a local unlock password",
            "Migration of a legacy unsalted hash on the next login",
        ],
        "how": [
            "Choose Argon2id if you can add a dependency; otherwise scrypt (stdlib) or bcrypt with a tuned cost. Never MD5/SHA-1/SHA-256 alone.",
            "Generate a unique random salt (16 bytes or more) per stored password; never a global salt.",
            "Tune the cost to your hardware - aim for tens to hundreds of milliseconds per verification - and write the parameters into the stored string.",
            "Verify by recomputing with the stored salt and parameters and comparing with hmac.compare_digest, not ==.",
            "Rehash on successful login when the stored parameters are below the current target (transparent upgrade).",
            "Migrate legacy hashes by verifying the old algorithm once, then storing the new hash on that login; force a reset if you cannot verify.",
            "Add a pepper, kept outside the database, only if you have a plan for rotating it.",
            "Never log the password, the hash or the salt; treat a reset token like a password too.",
        ],
        "tradeoffs": [
            "Cost vs availability: a higher work factor improves offline resistance but also makes a login-flood DoS cheaper for the attacker - rate-limit and cap concurrency.",
            "Argon2id vs scrypt vs bcrypt: Argon2id is the modern default; scrypt is memory-hard and in the stdlib; bcrypt is battle-tested but has a 72-byte input limit and no memory hardness.",
            "Pepper vs salt: salt defeats precomputation and is stored with the hash; pepper adds a second secret but complicates rotation (rehash everything or keep versions).",
            "Rehash-on-login vs forced reset: transparent upgrade keeps users happy but leaves dormant accounts on the old hash; a reset is safer and more disruptive.",
            "Encrypting the hash vs hashing only: encryption helps if the key lives elsewhere, but it is an extra failure mode; a slow hash is the primary defence.",
        ],
        "architecture": [
            "register: password -> random salt -> KDF(cost) -> store (algorithm, params, salt, hash)",
            "login: fetch stored -> KDF with stored salt/params -> compare_digest -> success? maybe rehash",
            "migration: legacy verifier -> on success, write the new format in the same request",
            "defence in depth: rate limit + pepper + short session + breach-password check",
        ],
        "worked_example": (
            "The same password hashed with two different salts produces two different stored "
            "strings, yet both verify correctly - that is the salt doing its job. A wrong password "
            "returns False through the constant-time comparison. The stored parameters are part of "
            "the string, so a verifier written today can still check a hash made with a lower cost; "
            "needs_rehash then flags it for an upgrade on the next login. The unsalted SHA-256 line "
            "shows the failure: the same password always maps to the same digest, so one table "
            "cracks every user at once - and it has no work factor to slow the guesses."
        ),
        "skeleton": """import hashlib
import hmac

N, R, P = 2**14, 8, 1


def hash_password(password, salt, n=N, r=R, p=P):
    # TODO: scrypt with the given parameters, return a self-describing string
    ...


def verify_password(password, stored):
    # TODO: parse the parameters, recompute, compare_digest
    ...


def needs_rehash(stored):
    # TODO: is the stored cost below the current target?
    ...
""",
        "implementation": """import hashlib
import hmac
import secrets

N, R, P = 2**14, 8, 1


def hash_password(password, salt, n=N, r=R, p=P):
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${salt}${digest.hex()}"


def verify_password(password, stored):
    algorithm, n, r, p, salt, expected = stored.split("$")
    if algorithm != "scrypt":
        return False
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    return hmac.compare_digest(digest.hex(), expected)


def needs_rehash(stored):
    algorithm, n, r, p, salt, expected = stored.split("$")
    return int(n) < N


salt_a = "00112233445566778899aabbccddeeff"
salt_b = "ffeeddccbbaa99887766554433221100"
stored = hash_password("correct horse battery", salt_a)
print("scheme:", stored.split("$")[0], "n:", stored.split("$")[1], "r:", stored.split("$")[2], "p:", stored.split("$")[3])
print("same password, other salt:", hash_password("correct horse battery", salt_b) != stored)
print("verify right:", verify_password("correct horse battery", stored))
print("verify wrong:", verify_password("correct horse batterY", stored))
legacy = hash_password("correct horse battery", salt_a, n=2**12)
print("legacy needs rehash:", needs_rehash(legacy), "| current:", needs_rehash(stored))

fast = hashlib.sha256(b"correct horse battery").hexdigest()
print("unsalted sha256 is the same for every user:", fast == hashlib.sha256(b"correct horse battery").hexdigest())
print("fresh salt hex length:", len(secrets.token_hex(16)))
""",
        "line_notes": [
            "N, R and P are the cost parameters: N is the CPU/memory work, r the block size, p the parallelism. Raising N squares the memory and time.",
            "hash_password stores the algorithm and every parameter next to the salt - the verifier needs them and future migrations need to know what produced the hash.",
            "The salt is hex-encoded bytes, not a password-like string; bytes.fromhex is the exact inverse.",
            "verify_password re-derives with the stored parameters, so old hashes keep working after the target cost is raised.",
            "hmac.compare_digest compares without an early exit on the first differing byte - == could leak a prefix through timing.",
            "needs_rehash compares only the cost: a successful login is the moment to upgrade it.",
            "Two different salts for the same password prove the salt is doing its job, and the SHA-256 line shows what happens without one.",
        ],
        "expected_output": """scheme: scrypt n: 16384 r: 8 p: 1
same password, other salt: True
verify right: True
verify wrong: False
legacy needs rehash: True | current: False
unsalted sha256 is the same for every user: True
fresh salt hex length: 32""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After a login migration, users with old accounts cannot sign in, but new accounts work. "
            "The new verifier splits the stored string on $ and assumes six parts; the legacy rows "
            "are plain SHA-1 hex with no parameters, so the split raises ValueError. Reproduce with "
            "one legacy row. The fix is a versioned verifier: detect the format first, verify with "
            "the matching algorithm, and on success immediately rewrite the row in the new format. "
            "A second classic bug is comparing hex digests with == instead of compare_digest - "
            "functionally correct, timing-leaky. A third is truncating the hash column in the "
            "database (VARCHAR(60) for a 100-character scrypt string), which silently breaks every "
            "verification. Check the column length whenever the algorithm changes."
        ),
        "followups": [
            {
                "q": "What is the difference between a salt and a pepper?",
                "a": "A salt is unique per password and stored with the hash; it defeats precomputed tables and makes identical passwords hash differently. A pepper is one extra secret for the whole application, stored outside the database (an env var or HSM); it adds defence if the database alone leaks, but rotating it means rehashing every row or keeping versioned peppers.",
            },
            {
                "q": "Why not encrypt passwords instead of hashing them?",
                "a": "Encryption is reversible: whoever holds the key gets every password back, and the key must live somewhere. Hashing is one-way by design - even a full database plus code leak leaves the attacker with a slow guessing problem. Encrypt only if you need the plaintext for something, which you should not for passwords.",
            },
            {
                "q": "Why rehash on login instead of forcing a password reset?",
                "a": "Rehash-on-login upgrades users transparently: you already have the plaintext at that moment, so you can rewrite the row with the new parameters. Forcing a reset is more disruptive but covers dormant accounts that never log in. A common compromise is to rehash on login and expire old hashes after a deadline.",
            },
            {
                "q": "How do you pick the cost parameter?",
                "a": "Measure on production-like hardware: raise the cost until one verification takes the target time (for example 100-250 ms for Argon2id) and the memory fits the server. Then add rate limiting, because the same cost is what an attacker exploits during a login flood. Re-measure when hardware changes.",
            },
            {
                "q": "Is comparing hashes with == really a security bug?",
                "a": "It is a timing side channel: == may return at the first differing character, so an attacker who can measure many responses can learn the hash prefix byte by byte. It is much harder to exploit over a network than in theory, but compare_digest costs nothing, so there is no reason to keep the leaky version.",
            },
        ],
        "spoken_answer": (
            "I never store a password, only a verifier. I use a memory-hard KDF - Argon2id if the dependency is "
            "allowed, otherwise scrypt or bcrypt - with a unique random salt per user and a cost tuned to "
            "roughly a hundred milliseconds on production hardware. The stored string records the algorithm, "
            "parameters and salt so old hashes still verify. Verification uses hmac.compare_digest, and on a "
            "successful login I rehash if the parameters are below the current target. For legacy hashes I "
            "detect the format, verify with the old algorithm, and upgrade in the same request. Salt defeats "
            "precomputation, cost defeats brute force, and nothing ever logs the password or the hash."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py compares the remote-access token with secrets.compare_digest. What does that share with password verification, and what does it not do?",
                "a": "It shares the constant-time comparison: == can exit at the first mismatched byte, compare_digest cannot, so a timing attacker learns nothing about a prefix. It does not hash anything - the token is an opaque shared secret compared directly, which is fine for one operator but is not a password store: there is no per-user salt, no work factor and no rehash story.",
            },
            {
                "q": "app/integrations/gmail.py builds a PKCE pair with secrets.token_urlsafe(64) and sha256(verifier). Why is the verifier high-entropy, and why is hashing it enough for the challenge?",
                "a": "The verifier is the proof of possession of the authorization request; if it were guessable, an attacker could redeem the code. 64 random bytes make guessing impossible, and the challenge is a one-way hash sent in the authorize request, so the verifier itself never travels in a URL or referrer. The token file that results is a bearer credential, which is why it is stored 0600 and outside Git.",
            },
            {
                "q": "app/config.py defaults APP_SECRET_KEY to 'change-me-in-your-own-env'. What is that secret for, and why is a default dangerous?",
                "a": "It is documented in .env.example as the secret used to sign the local dashboard session cookie. A default is a published value - every deployment that forgets to set it shares the same key, so anyone who knows it could forge a session if the key is used for signing. .env.example even includes the command to generate a proper one with secrets.token_urlsafe(32). The safe design is to fail closed in production, or at least warn loudly.",
            },
            {
                "q": ".env.example says to use an SMTP app password, never the account password. Why does that matter for password storage?",
                "a": "Because the app must never hold the user's real account password: an app password is scoped, revocable and independent. If it leaks, you revoke one app password instead of losing the account. It is the same principle as OAuth delegated scopes - the credential you hand out should be narrow and replaceable.",
            },
            {
                "q": "This repo has no user-account password table - it is a single-operator app that uses OAuth for Gmail. What is the honest way to answer 'how do you store passwords' in an interview about it?",
                "a": "Say exactly that: the app has no multi-user password store; it relies on a local-only dashboard, a shared remote token compared in constant time, and OAuth for Gmail, so there are no user passwords to hash. Then answer the general question with the full design - KDF, salt, cost, compare_digest, rehash-on-login, migration - because that is what the interviewer is testing. Never claim a password table exists.",
            },
        ],
        "exercise": (
            "Run the file unchanged. Then change the salt in the second hash to salt_a and observe that the "
            "two stored strings become equal - the demonstration of why a unique salt matters. Restore it. "
            "Finally add a pepper (a constant appended to the password before scrypt) and explain what "
            "breaking change it creates for existing hashes."
        ),
        "common_errors": [
            "Using MD5/SHA-1/SHA-256 alone, or a single global salt.",
            "Comparing hashes with == instead of hmac.compare_digest.",
            "Storing the hash in a column too short for the new algorithm.",
            "Forgetting rehash-on-login, so old weak hashes stay forever.",
            "Logging the password, the hash or the reset token.",
        ],
        "modifications": [
            "Add a pepper constant, apply it in hash and verify, and list the migration steps for rotating it.",
            "Change the stored format to include a version prefix and make verify accept both versions.",
            "Raise N to 2**15 and measure the difference - then explain the DoS trade-off.",
            "Add an assert that two hashes of the same password with different salts differ, and one that both verify.",
        ],
        "challenge": (
            "Design a migration for a legacy table of unsalted SHA-1 hashes: verify lazily on login, upgrade in "
            "place, expire what never logs in, and never store a plaintext password. Include the failure modes."
        ),
        "interview": [
            {"q": "How do you store user passwords?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is bcrypt preferred over SHA-256 for passwords?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Salt vs pepper - what is the difference?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-injection": {
        "depth": "full",
        "intro": (
            "In one sentence: injection happens when untrusted data is concatenated into a language that will parse it - SQL, a shell, a template - so the defence is encoding at the sink, never parsing data as code. This lesson exploits a string-built query, fixes it with parameters, and compares shell quoting with argument arrays."
        ),
        "what": (
            "Injection is a class of bugs where data crosses a trust boundary into an interpreter: "
            "SQL, a command shell, an HTML template, LDAP, a regex, a log format. The vulnerable "
            "pattern is string concatenation - query = \"... WHERE name = '\" + name + \"'\" - "
            "because quotes in the data change the structure of the statement. The robust fix is "
            "contextual encoding at the sink: bound parameters for SQL, argument arrays for "
            "processes, autoescaping for HTML, allowlists for identifiers that cannot be parameterised."
        ),
        "why": (
            "One unsanitised field can read or destroy a whole database, run an arbitrary command or "
            "steal a session. It is consistently in the OWASP Top 10 because it is easy to write "
            "accidentally and hard to spot in review. Input validation is not a fix: the same value "
            "may be safe in HTML and dangerous in SQL, and blocklists always miss a syntax variant. "
            "Only the sink knows what encoding it needs."
        ),
        "where": [
            "Search and login endpoints that build SQL by concatenation",
            "A filename or user string passed to a shell command",
            "User input rendered into an HTML or email template",
            "ORM .raw() / text() fragments with f-strings",
            "Log lines that are later parsed by a monitoring tool",
        ],
        "how": [
            "Identify every sink: database calls, process execution, template rendering, file paths, headers, URLs.",
            "For SQL, use bound parameters (?, %s, :name) and pass values separately - never interpolate into the statement.",
            "For identifiers (table or column names) that cannot be parameters, use a strict allowlist of known names.",
            "For processes, build an argument list and call subprocess.run(argv, shell=False); never shell=True with user data.",
            "For HTML, rely on autoescaping and never mark user data safe; for other contexts use the matching escaper (URL, JS, attribute).",
            "Avoid eval/exec on data, and avoid dynamic import paths from user input.",
            "Validate input for shape and length as defence in depth, but keep the sink encoding as the primary defence.",
            "Write a test with the classic payload x' OR '1'='1 and assert it returns no rows, not every row.",
        ],
        "tradeoffs": [
            "Parameterisation vs string building: parameters are safe and sometimes limit dynamic SQL (ORDER BY, column names) - solve those with allowlists, not concatenation.",
            "ORM vs raw SQL: the ORM parameterises by default but raw() escape hatches reintroduce the risk; raw SQL with parameters is fine.",
            "Blocklists vs allowlists: blocklists are easy to start and always incomplete; allowlists are stricter and break legitimate input - prefer them at identifiers.",
            "Escaping vs rejecting: escaping preserves data fidelity, rejecting is simpler but can lose legitimate characters; use escaping at the sink and validation for shape.",
            "Sandboxing vs not running untrusted code: a static scan plus a subprocess is best-effort; a real sandbox (container, seccomp, no network) is the only strong version.",
        ],
        "architecture": [
            "untrusted input -> validation (shape, length, allowlist) -> domain value",
            "domain value -> sink-specific encoder/parameter binding -> interpreter",
            "SQL: statement + parameter tuple -> driver -> database",
            "process: argv list -> execve, no shell in between",
            "template: template source (trusted) + escaped data (untrusted) -> output",
        ],
        "worked_example": (
            "The search builds SELECT ... WHERE name = 'x' OR '1'='1' by concatenation; the database "
            "returns every user, including the admin. With a bound parameter the whole string is "
            "treated as one value, so the same payload matches no row and the legitimate 'asha' "
            "still matches. For a shell, the filename report; rm -rf ~ splits into five words when "
            "concatenated, while shlex.quote keeps it one argument - the real fix is an argv list "
            "with shell=False. Templates: formatting user data into a fixed template is fine, but "
            "letting data reach a format field like {name.__class__} reveals attribute traversal, "
            "which is why templates must be trusted and data escaped."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (name TEXT, role TEXT)")
conn.executemany("INSERT INTO users VALUES (?, ?)", [("asha", "admin"), ("ravi", "user")])

attack = "x' OR '1'='1"


def find_unsafe(name):
    # TODO: concatenate - then run it and see every row come back
    ...


def find_safe(name):
    # TODO: use a bound parameter
    ...


# TODO: print both results and compare
""",
        "implementation": """import html
import shlex
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (name TEXT, role TEXT)")
conn.executemany("INSERT INTO users VALUES (?, ?)", [("asha", "admin"), ("ravi", "user")])

attack = "x' OR '1'='1"


def find_unsafe(name):
    query = "SELECT name, role FROM users WHERE name = '" + name + "'"
    return query, conn.execute(query).fetchall()


def find_safe(name):
    query = "SELECT name, role FROM users WHERE name = ?"
    return query, conn.execute(query, (name,)).fetchall()


query, rows = find_unsafe(attack)
print("unsafe query:", query)
print("unsafe rows:", rows)
query, rows = find_safe(attack)
print("safe query:", query)
print("safe rows:", rows)
print("safe rows for asha:", find_safe("asha")[1])

filename = "report; rm -rf ~"
print("naive argv:", shlex.split("cat " + filename))
print("quoted argv:", shlex.split("cat " + shlex.quote(filename)))

template = "Hello {name}"
print("fixed template:", template.format(name="<b>Asha</b>"))
print("escaped:", template.format(name=html.escape("<b>Asha</b>")))
print("attribute leak:", "{name.__class__}".format(name="Asha"))
""",
        "line_notes": [
            "find_unsafe builds the statement with +: the payload's quote closes the string and OR '1'='1' becomes SQL.",
            "find_safe keeps the SQL fixed and sends the value separately; the driver binds it as data, never as syntax.",
            "The printed query shows exactly where the payload landed - read it before running anything.",
            "shlex.split shows how the shell would tokenise the naive concatenation: the semicolon starts a new command.",
            "shlex.quote makes the filename one argument, but the real fix is passing an argv list to subprocess without a shell.",
            "The fixed template is trusted source; only the data varies. html.escape neutralises markup in an HTML context.",
            "The {name.__class__} line is a reminder that format strings traverse attributes - never format a user-controlled template.",
        ],
        "expected_output": """unsafe query: SELECT name, role FROM users WHERE name = 'x' OR '1'='1'
unsafe rows: [('asha', 'admin'), ('ravi', 'user')]
safe query: SELECT name, role FROM users WHERE name = ?
safe rows: []
safe rows for asha: [('asha', 'admin')]
naive argv: ['cat', 'report;', 'rm', '-rf', '~']
quoted argv: ['cat', 'report; rm -rf ~']
fixed template: Hello <b>Asha</b>
escaped: Hello &lt;b&gt;Asha&lt;/b&gt;
attribute leak: <class 'str'>""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A search box returns every record when someone types a quote, and a code review "
            "suggests 'escaping the quote'. That fix fails the moment the value is numeric "
            "(id = 1 OR 1=1 needs no quote) or the database uses backslash escapes. Reproduce with "
            "x' OR '1'='1 and also with a numeric field. Diagnose by printing the final statement "
            "and its parameters separately: if the payload appears inside the statement text, the "
            "bug is concatenation. The fix is to make the statement a constant and pass values as "
            "parameters - then add a regression test that asserts zero rows for the payload and one "
            "for the real name. The same reasoning applies to a shell: if the user string is part "
            "of the command string, quoting is a patch; an argv list with shell=False is the fix."
        ),
        "followups": [
            {
                "q": "Does input validation replace parameterised queries?",
                "a": "No. Validation reduces the shapes you accept, but the same value can be harmless in one sink and dangerous in another, and a valid-looking value can still contain a quote. Parameter binding is the primary defence at the SQL sink; validation is defence in depth for length, type and allowed characters.",
            },
            {
                "q": "How do you safely sort by a user-chosen column?",
                "a": "You cannot bind an identifier as a parameter. Use an allowlist: map the requested key to a known column name ({\"name\": \"name\", \"date\": \"created_at\"}) and reject anything else. Never interpolate the raw string, even after escaping - the set of valid identifiers is finite, so an allowlist is both simpler and safer.",
            },
            {
                "q": "Why is shell=True with subprocess dangerous even if the command looks quoted?",
                "a": "Because the shell parses the string again: metacharacters (;, |, &&, $(), backticks) are interpreted by the shell, and quoting rules differ between shells and platforms. Passing an argv list with shell=False skips the shell entirely, so the OS receives exactly the arguments you built.",
            },
            {
                "q": "What is the difference between stored and reflected XSS, and how does autoescaping help?",
                "a": "Reflected XSS bounces the payload off the current request (a query parameter rendered back); stored XSS persists it (a comment saved and shown to others). Both are injection into an HTML/JS context. Autoescaping encodes the data when it is inserted into the template, so markup becomes text - it fails if you mark data safe or build HTML by string concatenation.",
            },
            {
                "q": "Is a regex blocklist of dangerous code a sandbox?",
                "a": "No. It is a best-effort filter: encodings, aliases, reflection and language features can bypass patterns. A real sandbox restricts the process (container, seccomp, no network, read-only filesystem, dropped privileges). The repo's coding runner says exactly this in its docstring, and that honesty is the correct position.",
            },
        ],
        "spoken_answer": (
            "Injection is untrusted data being parsed as code by a downstream interpreter - SQL, the shell, "
            "an HTML template. I defend at the sink, not at the input: bound parameters for SQL, an argv list "
            "with shell=False for processes, autoescaping and context-specific encoders for templates, and an "
            "allowlist for the rare identifier that cannot be parameterised. Validation is defence in depth, "
            "not the fix - escaping quotes is never enough because a numeric context needs no quote. I test "
            "with the classic payload and assert it matches nothing, and I treat any code runner as best-effort "
            "unless it is a real sandbox."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py scans submissions with regex blocklists and runs Python in a subprocess with -I, a scrubbed environment, a temporary directory and a timeout. Why is that defence in depth rather than a sandbox?",
                "a": "Because the scan is a pattern match that can be bypassed, and the subprocess still runs with the user's privileges - the module docstring says outright it is best-effort, not a sandbox. The real protections are process separation, a timeout, no inherited secrets in the environment and a temp working directory; the scan raises the cost of an accident. For untrusted code you need OS-level isolation (container, seccomp, no network, read-only FS).",
            },
            {
                "q": "coding.py calls subprocess.run([sys.executable, \"-I\", \"_harness.py\"], cwd=tmpdir, env=...). What does the list form prevent, and what does -I add?",
                "a": "The list form passes argv directly to the OS with no shell, so a semicolon or $() in a value cannot become a second command. -I isolates the interpreter: it ignores PYTHON* environment variables and the user site directory, so a crafted environment or a sitecustomize file cannot load code before the harness. The scrubbed env removes secrets and points HOME/TMP at the temp directory.",
            },
            {
                "q": "The SQL runner connects to sqlite3 ':memory:' and rejects statements matching SQL_WRITE. What are the limits of that approach?",
                "a": "The in-memory database gives isolation for free - nothing persists - and the write regex blocks the obvious destructive statements. Before executing, it also strips -- comments and refuses more than one statement, because both are easy ways around a keyword match. But a regex is not a SQL parser: dialect-specific syntax, nested statements or a keyword hidden in a string literal can still behave differently from the intent. It is acceptable here because the database is empty and throwaway, and the timeout uses sqlite's progress handler; it would not be acceptable against a real database. Parameterised statements plus a read-only connection would be stronger.",
            },
            {
                "q": "app/pipeline.py and other services call session.execute(stmt) with SQLAlchemy statements. Why is that different from string concatenation?",
                "a": "SQLAlchemy compiles the statement with bound parameters - the values travel separately from the SQL text - so a value containing quotes stays a value. The danger returns at escape hatches: text() with an f-string, raw SQL, or order_by(user_input). The rule is unchanged: the statement is code and must be constant; user data is only ever a parameter.",
            },
            {
                "q": "app/api/routes.py builds Jinja2Templates from a directory. Why does autoescaping matter for .html templates, and what still bypasses it?",
                "a": "Starlette's Jinja2Templates uses jinja2.select_autoescape(), which enables autoescaping for .html files, so {{ user_input }} is encoded rather than injected. It bypasses when you mark data with |safe, render in a non-HTML context without the right escaper, or build HTML in Python by concatenation. The template source must stay trusted; user data belongs in context variables.",
            },
        ],
        "exercise": (
            "Run the file unchanged and read the unsafe query. Then change find_unsafe to double every "
            "single quote in the payload and run it again - explain why that is not a proper fix for a "
            "numeric field. Finally add a sort_by parameter and implement it with an allowlist."
        ),
        "common_errors": [
            "Escaping quotes instead of using bound parameters.",
            "Building an ORDER BY or column name from user input without an allowlist.",
            "Passing a command string to shell=True because quoting 'looked right'.",
            "Marking user data safe in a template, or concatenating HTML in Python.",
            "Trusting a regex blocklist as a sandbox for untrusted code.",
        ],
        "modifications": [
            "Add a numeric filter (id = <int>) built by concatenation and show that the payload needs no quote to break it.",
            "Replace shlex.quote with a fixed argv list and explain what the shell would have done differently.",
            "Add a template that renders a comment and show the difference between escaped and |safe output.",
            "Extend the SQL test to a stored payload: insert the attack string as a name, then search for it - second-order injection.",
        ],
        "challenge": (
            "Build a small query builder that accepts filters and a sort field, with bound parameters for values and "
            "an allowlist for identifiers. Write tests with the classic payloads and explain why none of them can "
            "change the statement structure."
        ),
        "interview": [
            {"q": "How do you prevent SQL injection?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is shell=True dangerous and what do you use instead?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between escaping and parameterisation?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
}
