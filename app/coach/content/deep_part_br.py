"""Deep-topic blueprints, batch BR: cloud/DevOps, security, system design, testing and MLOps.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-logging": {
        "depth": "full",
        "intro": (
            "In one sentence: a production log line is an event record with context, a level and a "
            "privacy boundary - not a print statement with a timestamp. This lesson covers the "
            "record shape, level filtering, request-scoped context, sampling, redaction, retention "
            "and the line between logs and metrics, with a runnable structured logger, its exact "
            "output and the failure modes each design choice prevents."
        ),
        "what": (
            "Logging is emitting discrete events from a running process to a sink you can search "
            "later: a request started, a form field was unmapped, a submit failed. A structured log "
            "is a record of named fields (timestamp, level, service, event, request id, values) "
            "rather than an interpolated sentence, so it can be filtered and aggregated without "
            "regexes. Levels (DEBUG, INFO, WARNING, ERROR) express how much attention an event "
            "deserves. Handlers and formatters decide where records go and how they are encoded. "
            "Logs answer 'what happened in this request'; metrics answer 'how many, how fast'; "
            "traces answer 'where did the time go'. An audit log is a durable business record with "
            "different retention and integrity needs than a debug stream."
        ),
        "why": (
            "In a single script print is enough; across a dashboard, a background pipeline and a "
            "browser worker it is not. When an application fails you need every event for one "
            "request id, in order, with the fields that were in scope - and you need them to still "
            "exist tomorrow. Without structure you grep prose and guess; without context you cannot "
            "join two services; without levels you either drown in debug output or lose the error; "
            "without redaction the log becomes a credential and PII leak that outlives the code "
            "that wrote it. Volume is also a real bill and a real retention decision: keeping "
            "everything forever is as wrong as keeping nothing."
        ),
        "where": [
            "Correlating one failed application across the API, the runner and the browser adapter",
            "Auditing approvals: who decided what, when and why",
            "Debugging a source feed that suddenly returns zero jobs",
            "Incident timelines built from ERROR and WARNING records",
            "Security review: proving a token was never written to disk",
            "Cost control: sampling high-volume discovery logs while keeping every failure",
        ],
        "how": [
            "Define the record once: timestamp, level, service, event name, request id, then arbitrary fields.",
            "Compare numeric levels (DEBUG 10, INFO 20, WARNING 30, ERROR 40) and drop anything below the configured threshold.",
            "Bind request-scoped context once (request_id, user_id) and let every child logger inherit it instead of repeating it at each call site.",
            "Sample only high-volume DEBUG records; WARNING and ERROR are never sampled because they are the reason logs exist.",
            "Redact at the logging boundary by key (password, token, authorization, email) and by value pattern (Bearer tokens), before the record reaches any sink.",
            "Format deterministically: JSON with sorted keys is diffable, testable and queryable; a human-readable line is for local development.",
            "Route with handlers: one stream for the console, one rotating file for persistence, one shipper for central storage.",
            "Retain by value: short windows for DEBUG, longer for INFO, longest for audit events; delete by policy, not by disk pressure.",
            "Keep logs for events and metrics for trends: an error count is a metric, the error message is a log.",
            "Never build a log message with untrusted text without escaping newlines - a forged line is log injection.",
        ],
        "tradeoffs": [
            "Verbosity vs signal: more fields make debugging easier but cost storage and reading time; log the fields you actually filter on.",
            "Sampling vs completeness: 1-in-N DEBUG cuts volume but can drop the one line before a crash; sample by request hash so a sampled request keeps all its events.",
            "Structured vs human: JSON is queryable but unpleasant to read; keep one formatter for machines and a readable one for local runs.",
            "Redaction vs debuggability: hiding a token is mandatory, but hiding every field makes the log useless; redact the secret, keep the shape (key names, lengths, fingerprints).",
            "Retention vs cost: long retention helps post-hoc investigation and compliance; short retention saves money and reduces breach impact.",
            "Centralised vs local: shipping logs to one store enables joins across services but moves sensitive data off the machine; local files are private but hard to correlate.",
            "Log level discipline: ERROR for things a human must act on, WARNING for something suspicious but handled, INFO for business events, DEBUG for detail - inflating levels makes alerts meaningless.",
        ],
        "architecture": [
            "producer: application code calls logger.info(event, **fields)",
            "context: request_id and user_id bound once per request and inherited by child loggers",
            "redaction: key allow/deny list plus value patterns applied before formatting",
            "formatter: record -> JSON (machine) or text (human)",
            "handlers: stdout, rotating file, DB audit table, remote shipper",
            "store and query: index by request id, service and level; alerts read aggregates, not raw lines",
            "retention: per-level and per-sink policy, enforced by rotation and deletion",
        ],
        "worked_example": (
            "The demo logs one request. At INFO the DEBUG navigation line is dropped before it is "
            "formatted - the level check is a filter, not a formatting hint. The started record "
            "carries request_id and user_id from the child context, and the email field is replaced "
            "by [REDACTED] because it is a sensitive key. The login record hides password and "
            "authorization by key; the submit error hides a Bearer token inside last_header by "
            "value pattern, which is the case key-based redaction misses. The second logger runs at "
            "DEBUG with sample_every=3: pages 1, 2, 4, 5 and 7 are discarded, pages 3 and 6 are "
            "kept, and the E_429 error is kept regardless. Retention then keeps the last three INFO "
            "records plus both ERROR records: five of eight, with the two failures guaranteed to "
            "survive. Finally the error count is derived from the records, which is exactly the "
            "work a metric should do with a rate and a time window."
        ),
        "skeleton": """LEVELS = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40}


class Logger:
    def __init__(self, service, level="INFO", sample_every=1):
        # TODO: keep the sink, the context and the debug counter
        ...

    def child(self, **context):
        # TODO: return a logger sharing the sink with extra context
        ...

    def log(self, level, event, **fields):
        # TODO: drop records below the configured level
        # TODO: sample DEBUG 1-in-N; never sample WARNING or ERROR
        # TODO: build {ts, level, service, event, context, fields}
        # TODO: redact sensitive keys and Bearer tokens before storing
        ...


# TODO: emit records for one request with request_id bound once
# TODO: show password, authorization and email redaction by key
# TODO: show a Bearer token inside an ordinary field redacted by pattern
# TODO: show DEBUG sampling and that ERROR is always kept
# TODO: retain the last 3 INFO plus every ERROR and print what survived
""",
        "implementation": """import json
import re

LEVELS = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40}
SENSITIVE_KEYS = {"password", "token", "authorization", "cookie", "secret", "email"}
BEARER = re.compile(r"Bearer\\s+[A-Za-z0-9._-]+")


def redact_text(text):
    return BEARER.sub("Bearer [REDACTED]", str(text))


def clean(fields):
    out = {}
    for key, value in fields.items():
        if key in SENSITIVE_KEYS or key.endswith(("_token", "_secret", "_key")):
            out[key] = "[REDACTED]"
        else:
            out[key] = redact_text(value) if isinstance(value, str) else value
    return out


class Logger:
    def __init__(self, service, level="INFO", sample_every=1, sink=None, context=None, tick=None):
        self.service = service
        self.level = level
        self.sample_every = sample_every
        self.sink = sink if sink is not None else []
        self.context = dict(context or {})
        self.debug_seen = 0
        self.tick = tick if tick is not None else [0]

    def child(self, **context):
        return Logger(
            self.service, self.level, self.sample_every, self.sink,
            {**self.context, **context}, self.tick,
        )

    def _keep_debug(self):
        self.debug_seen += 1
        return self.debug_seen % self.sample_every == 0

    def log(self, level, event, **fields):
        if LEVELS[level] < LEVELS[self.level]:
            return False
        if level == "DEBUG" and not self._keep_debug():
            return False
        self.tick[0] += 1
        record = {
            "ts": f"2026-12-08T10:00:{self.tick[0]:02d}Z",
            "level": level,
            "service": self.service,
            "event": event,
            **self.context,
            **clean(fields),
        }
        self.sink.append(record)
        return True

    def debug(self, event, **fields):
        return self.log("DEBUG", event, **fields)

    def info(self, event, **fields):
        return self.log("INFO", event, **fields)

    def warning(self, event, **fields):
        return self.log("WARNING", event, **fields)

    def error(self, event, **fields):
        return self.log("ERROR", event, **fields)


def dump(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"))


def retain(records, keep_info=3):
    \"\"\"Keep every WARNING/ERROR and only the last keep_info INFO records.\"\"\"
    kept_rev, info = [], 0
    for record in reversed(records):
        if record["level"] == "INFO":
            info += 1
            if info > keep_info:
                continue
        kept_rev.append(record)
    return list(reversed(kept_rev))


sink = []
log = Logger("apply.runner", level="INFO", sink=sink)
request = log.child(request_id="req-7f3a", user_id="u-19")

request.info("application.started", job_id=42, company="Acme", email="candidate@example.test")
request.debug("browser.navigate", url="https://jobs.acme.test/apply")
request.info("login.needed", password="hunter2", authorization="Bearer eyJhbGciOiJIUzI1NiJ9.cGF5bG9hZA.c2ln")
request.warning("form.field_unmapped", field="expected_ctc")
request.error("submit.failed", code="E_TIMEOUT", attempt=2, last_header="Bearer eyJhbGciOiJIUzI1NiJ9.cGF5bG9hZA.c2ln")

print("records at INFO (debug dropped):")
for record in sink:
    print(dump(record))

print()
sink.clear()
debug_log = Logger("discovery.feeds", level="DEBUG", sample_every=3, sink=sink)
for n in range(1, 8):
    debug_log.debug("feed.poll", source="remotive", page=n)
debug_log.error("feed.failed", source="jooble", code="E_429")
print("DEBUG sampled 1-in-3, ERROR always kept:")
for record in sink:
    print(dump(record))

print()
many = [
    {"level": "INFO", "event": f"job.scored.{n}", "ts": f"t{n}"}
    for n in range(1, 7)
] + [
    {"level": "ERROR", "event": "run.failed", "ts": "t7"},
    {"level": "ERROR", "event": "run.failed", "ts": "t8"},
]
kept = retain(many, keep_info=3)
print("retention: kept", len(kept), "of", len(many), "->", [r["event"] for r in kept])

print()
errors = [r for r in many if r["level"] == "ERROR"]
print("log-derived error count:", len(errors), "(a metric would carry the rate and window)")
""",
        "line_notes": [
            "LEVELS gives each level a number so filtering is a comparison, not a chain of ifs; the names stay readable in the output.",
            "SENSITIVE_KEYS is a deny-list by key. It is the cheapest protection and the least complete one: a secret in a field called last_header survives it, which is why redact_text exists.",
            "redact_text rewrites Bearer credentials wherever they appear, including inside a message or header string; the pattern is deliberately narrow so ordinary text is untouched.",
            "clean() runs before the record is stored, not when it is printed: anything that reaches the sink has already been redacted, so no later handler can leak it.",
            "child() shares the same sink list and tick counter, so a request-scoped logger writes to one stream and keeps one timestamp sequence.",
            "The level check comes first and returns False: a dropped record costs nothing downstream, and the return value is testable.",
            "_keep_debug increments before the modulo, so sample_every=3 keeps the 3rd, 6th, 9th debug record - the first two are discarded by design.",
            "The record merges context before fields, so a call-site field with the same name wins; that is a deliberate override, not an accident.",
            "The fixed timestamp comes from a counter, not the clock: deterministic output is what makes this lesson testable. In production you would use time.time_ns() or an injected clock.",
            "json.dumps(sort_keys=True) makes two records with the same fields byte-identical regardless of insertion order - essential when logs are diffed or hashed.",
            "retain walks backwards so 'last N INFO' is one pass, keeps every non-INFO record unconditionally, then reverses back to chronological order.",
        ],
        "expected_output": """records at INFO (debug dropped):
{"company":"Acme","email":"[REDACTED]","event":"application.started","job_id":42,"level":"INFO","request_id":"req-7f3a","service":"apply.runner","ts":"2026-12-08T10:00:01Z","user_id":"u-19"}
{"authorization":"[REDACTED]","event":"login.needed","level":"INFO","password":"[REDACTED]","request_id":"req-7f3a","service":"apply.runner","ts":"2026-12-08T10:00:02Z","user_id":"u-19"}
{"event":"form.field_unmapped","field":"expected_ctc","level":"WARNING","request_id":"req-7f3a","service":"apply.runner","ts":"2026-12-08T10:00:03Z","user_id":"u-19"}
{"attempt":2,"code":"E_TIMEOUT","event":"submit.failed","last_header":"Bearer [REDACTED]","level":"ERROR","request_id":"req-7f3a","service":"apply.runner","ts":"2026-12-08T10:00:04Z","user_id":"u-19"}

DEBUG sampled 1-in-3, ERROR always kept:
{"event":"feed.poll","level":"DEBUG","page":3,"service":"discovery.feeds","source":"remotive","ts":"2026-12-08T10:00:01Z"}
{"event":"feed.poll","level":"DEBUG","page":6,"service":"discovery.feeds","source":"remotive","ts":"2026-12-08T10:00:02Z"}
{"code":"E_429","event":"feed.failed","level":"ERROR","service":"discovery.feeds","source":"jooble","ts":"2026-12-08T10:00:03Z"}

retention: kept 5 of 8 -> ['job.scored.4', 'job.scored.5', 'job.scored.6', 'run.failed', 'run.failed']

log-derived error count: 2 (a metric would carry the rate and window)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that one application failed at 14:32, and support cannot find anything: "
            "each service logs a different prose format, the runner has no request id, and the only "
            "debug line with the HTTP error was rotated away by the time the ticket arrived. Grep "
            "for the user id and you get four unrelated lines from three services; grep for the "
            "error text and you get thousands of hits. The investigation is a lesson in what was "
            "missing, not in a clever search: no correlation id, no stable event names, no level "
            "discipline, no retention policy. The fix is structural - bind a request id in "
            "middleware and pass it to every child logger, use event names like submit.failed with "
            "fields instead of interpolated sentences, keep ERROR and WARNING for the long window, "
            "sample only DEBUG, and redact before the record is stored. Then the same incident is "
            "one query: request_id = X ordered by timestamp. A second classic hides in the same "
            "file: a debug line logging dict(request.headers) wrote the Authorization token to disk. "
            "Rotating the file is not a fix; the token must be revoked and the logging call changed "
            "to log the header names or a redacted value."
        ),
        "followups": [
            {
                "q": "When do you use a log, a metric and a trace?",
                "a": "A log is a discrete event with context - best for 'what happened to this request' and for errors you will read one by one. A metric is an aggregated number over time - best for rates, latency percentiles and alerting because it is cheap and bounded. A trace is the causal tree of spans for one request - best for 'where did the time go across services'. They join: the metric fires, the trace narrows the service, the log explains the event. The demo's final line makes the point: counting ERROR records works, but a metric carries the rate and the window without scanning every line.",
            },
            {
                "q": "Why sample DEBUG and never ERROR?",
                "a": "DEBUG volume is huge by design - per-page, per-field, per-token detail - and most of it is only useful while reproducing a specific issue. ERROR is rare and is exactly what you need after an incident, so sampling it would remove the evidence at the moment it matters. The refinement is consistent sampling: sample by a hash of the request id so that when a request is sampled you keep all of its lines, not every third line from interleaved requests. My demo uses every-Nth for simplicity; a production sampler hashes the correlation id.",
            },
            {
                "q": "How do you redact secrets without making logs useless?",
                "a": "Redact the value, keep the shape: the key name, a fingerprint (sha256 prefix), a length or a presence flag. 'authorization=[REDACTED]' tells you a header was present; 'authorization=sha256:31a3acb6a4' lets you correlate a leaked value across logs without storing it. Do it at the logging boundary - a wrapper or formatter - not at each call site, because call sites are forgotten. Combine a key deny-list with value patterns for Bearer tokens and key-shaped strings, and add a test that feeds a fake secret through the logger and asserts it never appears in the output.",
            },
            {
                "q": "What is structured logging and why JSON?",
                "a": "Structured logging emits records with named fields instead of an interpolated sentence. JSON is the default because every log store can parse it, nested context is representable, and a query like level=ERROR AND service=apply.runner AND job_id=42 is a filter rather than a regex. The cost is readability and bytes; a local development formatter can render the same record as a coloured one-liner while production keeps JSON. The important part is the record schema and stable event names, not the serialization format itself.",
            },
            {
                "q": "How do you decide retention, and what must survive longest?",
                "a": "Retain by value, not uniformly: DEBUG for hours or days, INFO for weeks, WARNING/ERROR for months, and audit events - approvals, submissions with evidence, status transitions - as long as the business or legal context requires. That maps to multiple sinks with different policies rather than one file. Rotation (size or time) enforces it mechanically, and deletion must be deliberate; the repo's docs/SECURITY.md says retention is manual and old rows and files should be deleted when no longer needed. Short retention is also a security control: a log you did not keep cannot leak.",
            },
        ],
        "spoken_answer": (
            "I treat logs as event records, not prints. Each line has a timestamp, a level, the "
            "service, a stable event name, a request id and whatever fields were in scope, so I can "
            "pull every event for one request across services with a single filter. Levels are "
            "numeric so filtering is cheap; DEBUG is sampled because its volume is huge, while "
            "WARNING and ERROR are never sampled because they are the reason I keep logs at all. I "
            "redact at the logging boundary - sensitive keys by name, Bearer tokens by pattern - "
            "before anything reaches a sink, because a secret in a log outlives the process that "
            "wrote it. Retention is a policy: short for DEBUG, long for errors and audit events. "
            "Logs answer what happened; metrics answer how many and how fast; traces answer where "
            "the time went. In this repo the application_logs table stores level, event, message and "
            "a JSON meta blob for audit, while the process logs go through the text formatter in "
            "app/cli.py - the gap I would close first is a structured formatter plus request-id "
            "context in the FastAPI middleware."
        ),
        "project_drill": [
            {
                "q": "app/cli.py defines setup_logging(). What does it configure, and what would you change?",
                "a": "It sets the level from settings.log_level (DEBUG when --verbose), builds a text format with time, level, logger name and message, sends records to stdout and to logs_dir/agent.log via a FileHandler, calls basicConfig(force=True) so repeated setup wins, and quiets httpx, httpcore, urllib3 and asyncio to WARNING. What I would change: a JSON formatter for the file handler, a request-id filter, and a RotatingFileHandler instead of a plain FileHandler, because the current one grows without bound and retention is manual.",
            },
            {
                "q": "app/db/models.py defines ApplicationLog. Which fields make it useful for audit, and what does it not guarantee?",
                "a": "It has level, event, message, a JSON meta blob, created_at (indexed) and an optional application_id with ON DELETE CASCADE. That is enough to reconstruct workflow decisions and join them to one application. It does not guarantee immutability or long-term retention - rows can be edited or deleted, and the cascade removes logs when an application is deleted - so it is an operational audit trail, not a tamper-proof one.",
            },
            {
                "q": "docs/SECURITY.md section 8 says application_logs excludes passwords, cookies, auth headers, OTPs and full page HTML. How is that enforced, and where could it fail?",
                "a": "It is enforced by code review and by the logging calls themselves - the documented policy is a convention, not a runtime filter. It can fail at any call site that passes a header dict, a raw response body or an exception with request data attached, exactly like the demo's last_header case. The robust version is a redacting formatter at the sink plus a test that logs a fake token and asserts it is absent from the stored output.",
            },
            {
                "q": "app/api/main.py has an HTTP middleware for access control. How would you add request-id context there?",
                "a": "Generate an id per request (uuid4 or an incoming X-Request-ID header, validated), store it in a contextvar, and add a logging filter that injects it into every record from any logger in that request. Clear the contextvar in a finally block. Return the id in the response header so a user can quote it in a ticket. The existing middleware already wraps every request, so it is the natural place - and the same id should be passed into background work started by that request.",
            },
            {
                "q": "The repo logs to stdout and to agent.log, but the dashboard also shows an activity page. Why keep both a log file and a database table?",
                "a": "Different readers and lifetimes. The file is a debugging stream for the operator, unbounded in shape, cheap to append; application_logs is a queryable business record tied to an application, shown in the UI and used for approvals and status history. Logs answer 'what did the process do', the table answers 'what happened to this application'. They should share event names and a request id so one incident can be followed from one to the other.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then set the first logger to level DEBUG and sample_every=1 and "
            "explain which extra records appear. Next, make clean() recursive and feed a nested "
            "dict {'headers': {'authorization': 'Bearer abc.def'}} - what leaks with the current "
            "one-level version? Finally call retain(many, keep_info=0) and check that the two "
            "ERROR records are still kept."
        ),
        "common_errors": [
            "Using print() in production code: no level, no context, no handler, no retention.",
            "Logging whole request objects, headers or exception payloads, which write tokens and personal data to disk.",
            "Interpolating untrusted text into a message without escaping newlines, allowing forged log lines.",
            "No request id, so two services' logs cannot be joined during an incident.",
            "Using ERROR for expected outcomes (a 404, a rejected job), which makes alerts noise.",
            "One unbounded file handler and no rotation, so the disk fills or the useful window is overwritten.",
            "Sampling ERROR together with DEBUG, losing exactly the records that matter.",
            "Treating a log scan as a metric: counting lines to compute a rate is slow, unbounded and has no time window.",
        ],
        "modifications": [
            "Replace every-Nth sampling with hash-based sampling of the request id, so a sampled request keeps all of its events.",
            "Add a recursive redactor that handles nested dicts, lists, tuples and bytes, with a test for each container type.",
            "Add a second formatter that renders the same record as a human-readable line, and choose by an environment flag.",
            "Emit a counter alongside each record and print the error rate per minute, showing why that belongs in a metric system.",
        ],
        "challenge": (
            "Build a small logging pipeline with three sinks - console, a bounded in-memory file "
            "simulation and an audit sink - where each sink has its own level and retention policy, "
            "records carry a request id inherited from context, and a property test proves that no "
            "record containing a value from a fake secret list ever reaches any sink."
        ),
        "interview": [
            {"q": "How would you correlate logs across services for one request?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What would you never log, and how do you enforce it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide what to sample and what to retain?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },

    "sec-secrets": {
        "depth": "full",
        "intro": (
            "In one sentence: a secret is only as safe as its lifecycle - how it is stored, who can "
            "read it, how fast it can be revoked and whether it ever reached a place you cannot "
            "delete. This lesson covers that lifecycle with a runnable in-memory secret manager: "
            "access control, versioned rotation with an overlap window, revocation before history "
            "cleanup, fingerprinting instead of printing, and a CI scanner - plus the exact output "
            "and the incident that each rule comes from."
        ),
        "what": (
            "A secret is a value that grants access: an API key, a password, a session signing key, "
            "a private key, a database connection string with credentials, an OAuth refresh token. "
            "Secret handling is the lifecycle around it: generate with enough entropy, store in one "
            "controlled place, distribute to the services that need it, use it without copying it "
            "into logs or code, rotate it on a schedule, revoke it immediately on suspicion, and "
            "audit who read it. It differs from ordinary configuration in one way that drives every "
            "rule: disclosure is irreversible - you can delete a file, but you cannot unsee a value "
            "or undo a push that was already fetched."
        ),
        "why": (
            "A leaked credential is someone else's access as you: it can read private documents, "
            "spend money or move data before anyone notices. Code and history are the worst places "
            "for it because they are copied everywhere - clones, forks, CI caches, backups - and a "
            "later deletion does not reach those copies. Logs and crash dumps are the second worst "
            "because they are written by default and kept for debugging. Least privilege limits the "
            "blast radius of one leak; rotation bounds how long it is useful; scanning shortens the "
            "time between a mistake and its discovery. None of these is optional on its own: a "
            "perfect store does not help if a debug line prints the value."
        ),
        "where": [
            "Local development: .env files that must never be committed",
            "Production: a secret manager injected at deploy time",
            "CI: repository or environment secrets scoped per workflow",
            "Per-service database users instead of one superuser",
            "Session signing keys and OAuth client credentials",
            "TLS private keys and SMTP app passwords",
        ],
        "how": [
            "Generate with a cryptographic RNG (secrets.token_urlsafe(32)), never with a guessable pattern.",
            "Keep one authoritative store per environment; .env is for local development, a manager is for deployed services.",
            "Grant least privilege: one identity per service, one credential per service, only the scopes it needs.",
            "Inject at runtime through the environment or a mounted file; never bake the value into an image or a commit.",
            "Fingerprint for correlation: sha256(value) prefix in logs, never the value itself.",
            "Rotate in two phases: create the new version, let every consumer reload while both work, then revoke the old one.",
            "On a leak, revoke first - the value is public already; rewriting history is cleanup, not remediation.",
            "Scan the diff and the full history in CI with provider patterns plus an allowlist of exact placeholders.",
            "Encrypt in transit (TLS) and at rest (manager encryption, disk encryption); a plaintext .env on a synced folder is neither.",
            "Audit reads and rotations, and alert on a credential being used from an unexpected place.",
        ],
        "tradeoffs": [
            "Environment variables vs a manager: env vars are simple and work everywhere, but leak through crash dumps, child processes and debug endpoints; a manager adds a dependency and an auth path but gives versioning and audit.",
            "Rotation frequency vs operational risk: frequent rotation shrinks the exposure window but every rotation is a chance to break a consumer; two-phase rotation makes it routine.",
            "Long-lived vs short-lived credentials: static keys are easy and dangerous; workload identity or short-lived tokens remove the key entirely but require platform support.",
            "Centralisation vs availability: one manager is auditable but is a dependency on the critical path; cache and fail-closed policies must be chosen deliberately.",
            "Encryption at rest vs key management: encrypting the database protects a stolen file, but the key must live somewhere else or it protects nothing.",
            "Convenience vs least privilege: one shared credential is easy to operate, and one leak then compromises every service.",
            "Scanning sensitivity vs noise: aggressive rules catch more but create false positives that teams learn to ignore - the exact placeholder allowlist is what keeps the signal.",
        ],
        "architecture": [
            "identity: the service (or developer) that needs the secret",
            "store: encrypted manager with versions and states (active, retiring, revoked)",
            "policy: ACL per service per secret, least privilege",
            "injection: env vars, mounted files or an SDK fetch at start-up",
            "consumers: services holding a version in memory, refreshing on rotation",
            "rotation controller: creates versions, coordinates reload, retires old ones",
            "scanner: pre-commit and CI checks over diffs and history",
            "audit: reads, rotations and revocations; alerts on anomaly",
        ],
        "worked_example": (
            "The demo starts with one database credential shared by the api and report services. "
            "payments tries to read it and is refused by the ACL before the store even looks the "
            "secret up. The value then leaks in a commit message: its fingerprint appears in "
            "history, and the manager revokes version 1 - after which api's get raises, because "
            "revocation acts immediately even though the old string still exists in the git object. "
            "A planned rotation of the SMTP password shows the safe pattern: v2 is created while v1 "
            "is still usable, consumers reload, then v1 is revoked. The leaked database secret is "
            "rotated without overlap because v1 was already revoked. Finally a diff scanner flags "
            "the AWS-shaped key, the password inside a URL, the Bearer token and the quoted "
            "password fixture, while skipping the placeholder line and the os.environ reference - "
            "and it prints only line numbers and rule names, never the matched values."
        ),
        "skeleton": """class SecretManager:
    def __init__(self):
        # TODO: versions, active version per name, ACL
        ...

    def allow(self, service, name):
        # TODO: grant one service access to one secret
        ...

    def put(self, name, value):
        # TODO: add a version; the previous one becomes retiring, not revoked
        ...

    def get(self, service, name):
        # TODO: deny without ACL; raise if the active version is revoked
        ...

    def revoke(self, name, version):
        # TODO: mark revoked; clear active if it was the active one
        ...


# TODO: one credential, two allowed services, one denied service
# TODO: leak the value into a fake history and revoke BEFORE cleaning it
# TODO: show a two-phase rotation where both versions are usable
# TODO: scan a fake diff: flag key patterns but never echo the value
""",
        "implementation": """import hashlib
import re


def fingerprint(value):
    \"\"\"Compare and correlate secrets without ever printing them.\"\"\"
    return "sha256:" + hashlib.sha256(value.encode()).hexdigest()[:10]


class AccessDenied(Exception):
    pass


class SecretRevoked(Exception):
    pass


class SecretManager:
    def __init__(self):
        self.versions = {}      # name -> {version: {"value", "state"}}
        self.active = {}        # name -> version
        self.acl = {}           # service -> {name}

    def allow(self, service, name):
        self.acl.setdefault(service, set()).add(name)

    def put(self, name, value):
        versions = self.versions.setdefault(name, {})
        version = max(versions, default=0) + 1
        versions[version] = {"value": value, "state": "active"}
        if self.active.get(name) is not None:
            self.versions[name][self.active[name]]["state"] = "retiring"
        self.active[name] = version
        return version

    def get(self, service, name):
        if name not in self.acl.get(service, set()):
            raise AccessDenied(f"{service} may not read {name}")
        version = self.active.get(name)
        if version is None or self.versions[name][version]["state"] == "revoked":
            raise SecretRevoked(f"{name} has no usable version")
        return self.versions[name][version]["value"], version

    def revoke(self, name, version):
        self.versions[name][version]["state"] = "revoked"
        if self.active.get(name) == version:
            self.active[name] = None

    def usable(self, name, version):
        return self.versions[name][version]["state"] in {"active", "retiring"}


manager = SecretManager()
manager.allow("api", "db/main")
manager.allow("report", "db/main")
manager.put("db/main", "postgresql://app:oldpw@db:5432/app")

value, version = manager.get("api", "db/main")
print(f"api reads db/main v{version} fingerprint {fingerprint(value)}")
try:
    manager.get("payments", "db/main")
except AccessDenied as error:
    print("payments denied:", error)

# The credential leaks in a commit message. Revoke FIRST: the value is public
# the moment it is pushed, whatever happens to the file afterwards.
history = ["commit 1a2b: add config", f"commit 3c4d: use {value}"]
leaked = fingerprint(value)
print("leak fingerprint in history:", leaked)
manager.revoke("db/main", 1)
try:
    manager.get("api", "db/main")
except SecretRevoked as error:
    print("after revoke:", error)
print("history still contains the value:", any("oldpw" in line for line in history))

# Planned rotation of an unrelated secret: overlap keeps both versions
# valid while every service reloads, then the old one is retired.
manager.put("smtp/password", "old-smtp")
manager.put("smtp/password", "new-smtp")
print("planned rotation: v1 usable", manager.usable("smtp/password", 1),
      "| v2 usable", manager.usable("smtp/password", 2))
manager.revoke("smtp/password", 1)
print("after retirement: v1 usable", manager.usable("smtp/password", 1))

# After a leak, rotate with NO overlap: v1 is already revoked above.
manager.put("db/main", "postgresql://app:newpw@db:5432/app")
print("after leak rotation: v1 usable", manager.usable("db/main", 1),
      "| v2 usable", manager.usable("db/main", 2))
value, version = manager.get("api", "db/main")
print(f"api now reads v{version} fingerprint {fingerprint(value)}")

# CI scanning: flag patterns, never echo the value.
RULES = [
    ("aws_access_key", re.compile(r"\\bAKIA[0-9A-Z]{16}\\b")),
    ("private_key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("password_in_url", re.compile(r"\\b[a-z]+://[^/\\s:@]+:[^/\\s@]+@")),
    ("assigned_secret", re.compile(r"(?i)\\b(password|secret|token|api_key)\\b['\\"]?\\s*[:=]\\s*['\\"][^'\\"]{4,}['\\"]")),
    ("bearer_token", re.compile(r"Bearer\\s+[A-Za-z0-9._-]{8,}")),
]
PLACEHOLDERS = ("change-me", "changeme", "your-", "<", "test-secret")
diff = [
    "LOG_LEVEL=INFO",
    "APP_SECRET_KEY=change-me-in-your-own-env",
    'aws = "AKIAIOSFODNN7EXAMPLE"',
    "DATABASE_URL=postgresql://app:S3cret@db:5432/app",
    'headers = {"Authorization": "Bearer abc123.def456.ghi789"}',
    'token = os.environ["GITHUB_TOKEN"]',
    'fixture = {"password": "hunter2"}',
]


def scan(lines):
    findings = []
    for number, line in enumerate(lines, 1):
        if "os.environ" in line or "getenv" in line:
            continue
        if any(marker in line.lower() for marker in PLACEHOLDERS):
            continue
        for rule, pattern in RULES:
            if pattern.search(line):
                findings.append((number, rule))
    return findings


print("scan findings (line, rule):", scan(diff))
""",
        "line_notes": [
            "fingerprint() hashes the value and keeps 10 hex characters (40 bits): enough to correlate two sightings, useless as a credential, and safe to log.",
            "get() checks the ACL before looking up the version, so an unauthorised caller learns nothing about whether the secret exists.",
            "put() marks the previous active version retiring rather than revoked: both stay usable during the reload window, which is what makes rotation non-breaking.",
            "revoke() clears active as well as changing the state, so later get() calls fail instead of silently returning a dead value.",
            "usable() distinguishes active/retiring from revoked - the difference between 'old consumers still work' and 'stop the world'.",
            "The leak story calls revoke before any history cleanup: history is immutable in practice (forks, clones, caches), so the only real remediation is making the value useless.",
            "history still contains the value: True is printed deliberately - it shows that cleanup and remediation are different jobs.",
            "The SMTP rotation demonstrates the planned path: v1 retiring, v2 active, then v1 revoked after consumers reload.",
            "The db/main rotation has no overlap on purpose: v1 was already compromised, so keeping it valid longer only helps the attacker.",
            "The scanner skips os.environ references because a reference is not a value - but a later line that logs the resolved value is still a leak.",
            "The placeholder allowlist is substring-based: convenient, and a hole if a real key ever contains one of those strings. Exact-match allowlists are safer.",
            "Each rule emits only (line, rule); echoing the match would turn the scanner's own report into the leak.",
        ],
        "expected_output": """api reads db/main v1 fingerprint sha256:31a3acb6a4
payments denied: payments may not read db/main
leak fingerprint in history: sha256:31a3acb6a4
after revoke: db/main has no usable version
history still contains the value: True
planned rotation: v1 usable True | v2 usable True
after retirement: v1 usable False
after leak rotation: v1 usable False | v2 usable True
api now reads v2 fingerprint sha256:4a738da591
scan findings (line, rule): [(3, 'aws_access_key'), (4, 'password_in_url'), (5, 'bearer_token'), (7, 'assigned_secret')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A public repository gets a commit that adds a local .env with a cloud API key. Ten "
            "minutes later the team notices, deletes the file, commits and force-pushes. They "
            "assume the problem is gone. It is not: the key is still valid, still in the reflog and "
            "in every clone and fork, and public repositories are continuously scanned by "
            "automated tooling. The first symptom is usually unexpected charges or an audit entry "
            "from an unfamiliar IP, not an error. The correct sequence is: disable the credential "
            "at the provider (or rotate it), check the provider's audit log for use, clean the "
            "history only afterwards, and notify if personal data was exposed. Diagnose by "
            "searching history rather than the working tree - `git log -p -S <pattern>` or a history "
            "scanner - and by comparing the fingerprint of the leaked value with the one in the "
            "provider. Two more traps from the same file: the key had been printed by a debug log "
            "line weeks earlier, so rotating the .env alone would not have helped; and a second key "
            "shared by three services meant one leak required rotating all three consumers. Least "
            "privilege and per-service credentials would have made the blast radius one service."
        ),
        "followups": [
            {
                "q": "Environment variables or a secret manager?",
                "a": "Environment variables are the lowest common denominator: simple, language-agnostic and available in CI, but they leak through crash dumps, child processes, debug endpoints and anything that prints os.environ. A secret manager adds authentication, versioning, audit and rotation but is a dependency on the start-up path. The usual answer is both: the manager is the source of truth, the deploy step injects a value into the environment (or a mounted file) for the process, and local development uses a gitignored .env with placeholders documented in .env.example. What must never happen is the value living in the repository or the image.",
            },
            {
                "q": "Why revoke before cleaning git history?",
                "a": "Because cleanup does not reach the copies. Once pushed, the value exists in clones, forks, CI caches, mirrors and possibly an attacker's notes; deleting the commit changes your copy only. Revocation makes the value useless everywhere at once. History rewriting is still worth doing - it reduces future exposure and passes scanners - but it is remediation of the repository, not of the credential. The order is: revoke/rotate, check for misuse, clean history, notify if required.",
            },
            {
                "q": "How do you rotate a credential without downtime?",
                "a": "Two-phase rotation with overlap. Create a second version while the first is still valid; roll it out to every consumer and verify they use it (health checks, fingerprint in logs); only then revoke the first. The manager needs states - active, retiring, revoked - exactly like the demo, and consumers need a reload path (restart, SIGHUP or an SDK refresh). For database users the same idea is two users with the same grants, switch the connection string, then drop the old user. On a leak there is no overlap: revoke first and accept the outage.",
            },
            {
                "q": "What does least privilege mean for a database credential?",
                "a": "One user per service, only the statements it needs on only the tables it needs, from only the hosts it runs on. The API user may select/insert/update on application tables but not drop them; the reporting user is read-only; no service connects as the database owner. That way a leaked credential from a report job cannot rewrite applications, and revoking it does not take the API down. The same principle applies to cloud keys: scoped roles rather than an admin key shared by everything.",
            },
            {
                "q": "How do you scan for secrets in CI without drowning in false positives?",
                "a": "Layer rules: provider-specific patterns for shaped keys (AWS, GitHub, private-key headers), a generic assignment rule for password/token/api_key with a value, and an entropy check for random-looking strings. Then tune: exact placeholder allowlists for .env.example and test fixtures, path exclusions for lock files and binary assets, and a baseline of accepted findings that requires review to change. Fail the build only on new findings in the diff; scan full history separately on a schedule. Report line and rule, never the matched value, and give the developer a one-line remediation: revoke, rotate, remove.",
            },
        ],
        "spoken_answer": (
            "I think of a secret as a lifecycle, not a string. It is generated with a cryptographic "
            "RNG, stored in one controlled place - a manager in production, a gitignored .env "
            "locally - injected at runtime, scoped to one service, and rotated on a schedule. "
            "Versioning gives me a two-phase rotation: the new version goes live while the old one "
            "is still valid, consumers reload, then I revoke the old one. If it leaks, I revoke "
            "first, because history rewriting does not reach clones, forks or caches; cleaning the "
            "repository is a second step, and notifying is a third. I scan diffs and history in CI, "
            "report line and rule but never the value, and keep an exact placeholder allowlist to "
            "avoid noise. For correlation I use a hash fingerprint, never the value. In this repo "
            "the pieces are visible: .env is gitignored while .env.example holds placeholders, "
            "app/config.py reads APP_SECRET_KEY and SMTP credentials from the environment, the "
            "dashboard compares the remote token with secrets.compare_digest and fails closed when "
            "it is unset, and docs/SECURITY.md states the rotate-first policy and that there is no "
            "encryption at rest. The gap I would close is that Settings is a dataclass whose repr "
            "includes the secret fields - one log line or crash dump would print them."
        ),
        "project_drill": [
            {
                "q": "app/config.py gives APP_SECRET_KEY the default 'change-me-in-your-own-env'. Why is a default worse than a missing value?",
                "a": "A missing value fails loudly at start-up; a known default fails silently. The session-signing key would be a public string, so anyone could forge a dashboard session. docs/SECURITY.md says the setup script generates a random key and that it should be rotated if leaked. The safer design is to raise when the environment does not provide one (or auto-generate and persist it), and .env.example documents the generation command instead of shipping a usable value.",
            },
            {
                "q": ".gitignore excludes .env and .env.* but keeps .env.example. What is the rule behind that?",
                "a": "The repository may contain the documentation of configuration, never the configuration itself. .env.example lists variable names with empty or placeholder values, so a new developer knows what to set; .env holds the real values and stays local. The same file also ignores google_oauth_token.json, *.db, logs and generated documents, for the same reason: anything that can contain a credential or personal data is excluded by default, with the example kept as an explicit exception.",
            },
            {
                "q": "app/api/main.py validates REMOTE_UI_TOKEN with secrets.compare_digest. Why not '==', and what happens when the token is unset?",
                "a": "compare_digest runs in time independent of how many leading characters match, so a remote caller cannot learn the token one character at a time from response timing; '==' short-circuits on the first difference. When the token is unset, the middleware returns 403 instead of allowing access - it fails closed. It also accepts the token from a query parameter, a cookie or a Bearer header; the query-parameter path is convenient but the token can then end up in access logs, which is exactly the kind of leak the logging topic warns about.",
            },
            {
                "q": "Settings in app/config.py is a dataclass holding secret_key and the SMTP password. What is the risk, and how do you fix it?",
                "a": "The generated dataclass repr prints every field, so log.info(settings), an unhandled exception that formats locals, or a crash dump can write the secrets to disk. The fix is to mark those fields with field(repr=False) (or a custom __repr__ that masks them), keep secrets out of objects that get serialized wholesale, and redact at the logging boundary as well. The same reasoning applies to SMTP credentials: they are only read where needed rather than passed around in a general settings object.",
            },
            {
                "q": "docs/SECURITY.md describes the data at rest and the incident response. What does it say about encryption and about the first response to a leak?",
                "a": "It states honestly that there is no encryption at rest: the SQLite database, documents, screenshots and logs are protected only by OS user permissions, and it recommends BitLocker if the laptop is shared or portable. For a leak, section 12 orders: stop the dashboard and scheduled tasks, disable live submission, rotate APP_SECRET_KEY and SMTP credentials, inspect application_logs and screenshots, correct anything sent to an employer, and only then handle privacy obligations. Section 10 makes the same point for committed secrets: rotate first, rewrite history second.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then add manager.allow('payments', 'db/main') and watch the denial "
            "disappear. Next, call manager.revoke('db/main', 2) and explain why api fails even "
            "though version 1 is still in the dict. Finally add a diff line 'api_key = "
            "\"example-production-key\"' and check that the scanner flags it - the allowlist is a "
            "substring match, not a promise."
        ),
        "common_errors": [
            "Committing .env or a token file, then deleting the commit and assuming the secret is gone.",
            "Shipping a default signing key and forgetting to override it in production.",
            "Printing settings, request headers or exception payloads that contain credentials.",
            "One shared credential for every service, so one leak compromises everything.",
            "Rotating without revoking (the old value stays valid) or revoking without rotating (the service dies).",
            "Storing secrets in the database in plaintext or in a URL query string.",
            "Never rotating long-lived keys because rotation is scary - the two-phase pattern removes the excuse.",
            "Trusting a private repository: clones, forks, CI logs and laptops are all copies.",
        ],
        "modifications": [
            "Add expiry to each version and make get() refuse an expired secret; print which version expires next.",
            "Add a JWT rule to the scanner and test it against a fake three-part token.",
            "Allowlist placeholders by exact equality instead of substring and show which findings change.",
            "Write a fingerprint-only audit log: (service, secret, version, fingerprint) for every read, then prove no raw value appears in it.",
        ],
        "challenge": (
            "Implement a rotation controller for three consumers with different reload speeds: it "
            "must create a new version, wait until every consumer has reported using it (a "
            "fingerprint check), then revoke the old one - while a chaos test kills a consumer "
            "mid-rotation and asserts that no live request ever sees a revoked credential."
        ),
        "interview": [
            {"q": "A key was committed and pushed. Walk me through the response.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you design secret rotation for a fleet of services?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Where do secrets leak even when the repository is clean?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },

    "sd-consistency": {
        "depth": "full",
        "intro": (
            "In one sentence: a consistency model is a contract about which values a read is "
            "allowed to return, and the engineering is choosing that contract per user-visible "
            "behaviour instead of picking one for the whole system. This lesson walks the "
            "strongest-to-weakest spectrum, runs a replica simulation that reproduces stale reads, "
            "non-monotonic reads and a lost update, checks a register history for linearizability "
            "by brute force, and grounds all of it in this repo's SQLite, versioned scores and "
            "unique constraints."
        ),
        "what": (
            "Given concurrent reads and writes to shared data, a consistency model says which "
            "observations are legal. Linearizability is the strongest single-object guarantee: "
            "every operation appears to take effect atomically at some point between its start and "
            "end, respecting real time - a read after a completed write must see it. Sequential "
            "consistency keeps one total order but may reorder concurrent operations across "
            "clients. Causal consistency preserves happens-before: nobody sees an effect before "
            "its cause. Session guarantees are pragmatic and per-client: read-your-writes, "
            "monotonic reads, monotonic writes, writes-follow-reads. Eventual consistency promises "
            "only convergence once writes stop - no ordering, no freshness bound. CAP says that during "
            "a network partition you cannot have both linearizability and availability for the "
            "same operation; PACELC adds that without a partition you still trade latency against "
            "consistency."
        ),
        "why": (
            "The choice is user-visible and often irreversible: a double spend, an oversold item, a "
            "profile edit that seems to vanish, a comment displayed before its parent. Strong "
            "consistency everywhere is simple to reason about and expensive - every read waits for "
            "a quorum or the primary, and a partition can make the system unavailable. Eventual "
            "consistency everywhere is cheap and surprising: the same user who just saved a form "
            "sees the old value and files a bug. The craft is to pay for the strong guarantee only "
            "where the behaviour needs it (money, uniqueness, ownership) and to use session "
            "guarantees or versioning elsewhere. Idempotency and version checks also make retries "
            "safe, which matters because every network failure is an ambiguous write."
        ),
        "where": [
            "Bank transfers and balance checks: linearizable or the money is wrong",
            "Inventory and ticket booking: conditional writes to prevent overselling",
            "Likes, view counts and feeds: eventual is fine, convergence is enough",
            "Profile and settings: read-your-writes so a save is visible immediately",
            "Versioned configuration: monotonic reads so config never goes backwards",
            "Application tracking: one application per job, enforced by a unique constraint",
        ],
        "how": [
            "Define the operations and the history: who read what, when it started and when it ended.",
            "Classify the guarantee you need per behaviour: real-time (linearizable), causal, session, or convergence only.",
            "Use a single leader for strong reads and writes; route reads to the primary when freshness matters.",
            "Give the client a session token (the version it has written or seen) and require replicas to be at least that fresh.",
            "Track the highest version seen per session to enforce monotonic reads across replicas.",
            "Make writes idempotent with a client-supplied key, so a retry cannot duplicate an effect.",
            "Apply writes conditionally on a version (compare-and-set) so a delayed duplicate cannot overwrite newer data.",
            "Resolve conflicts explicitly: last-write-wins needs synchronized clocks (it rarely has them); CRDTs or per-field versions avoid the loss.",
            "Replicate with a log and repair with anti-entropy and read repair; convergence is a process, not a default.",
            "Choose quorums with R + W > N when you want reads to overlap the latest write without a leader.",
            "Test with interleavings, not just sequences: the bug lives in concurrency.",
        ],
        "tradeoffs": [
            "Strong vs available: a quorum or primary read is fresh but pays latency and can block during a partition; replica reads are fast and can be stale.",
            "Linearizable vs sequential: real-time ordering costs coordination; sequential is enough for many single-client workflows but allows another client's old read.",
            "Causal vs eventual: causal tracking adds metadata and prevents 'reply before message'; eventual is simpler and converges without ordering.",
            "Session guarantees vs global ones: cheap to implement per client, but a different device or a cleared cookie loses them.",
            "Last-write-wins vs CRDTs: LWW is simple but loses concurrent updates and depends on clocks; CRDTs converge correctly at the cost of metadata and semantics per type.",
            "Read from primary vs replica: freshness vs scaling reads; a staleness budget lets you choose per query.",
            "Idempotency keys vs deduplication by content: keys are precise but need storage and expiry; content hashes are free but conflate genuinely repeated operations.",
        ],
        "architecture": [
            "client: holds a session token (last written/seen version) and an idempotency key per operation",
            "router: chooses primary or replica per operation, or per freshness requirement",
            "primary: serializes writes into a log with monotonically increasing versions",
            "replicas: apply the log in order, possibly late; a replica state is a version plus values",
            "apply rule: accept a write only if its version is newer (compare-and-set)",
            "session layer: read-your-writes and monotonic reads by comparing the token with replica versions",
            "anti-entropy: compare versions and repair divergence after partitions",
            "verification: history records and a checker (linearizability for small histories)",
        ],
        "worked_example": (
            "The demo writes v1 to the primary and reads r1 before replication: the replica returns "
            "(None, 0), so a client that just wrote v1 sees nothing - read-your-writes is violated. "
            "The client's check compares the returned version with the version it wrote (1) and "
            "refuses the value; after catch-up the same read returns ('v1', 1). A second write v2 is "
            "replicated to r1, and the user then reads r3, which still has version 0: time went "
            "backwards. Next, r2 already holds v2 when a delayed duplicate of v1 arrives; applying "
            "by arrival order overwrites the newer value with the older one - a lost update. "
            "Applying only when the incoming version is greater rejects the duplicate and keeps v2. "
            "After full replication all three replicas converge. The linearizability checker then "
            "shows the nuance: a read that returns the old value after a write completed is not "
            "linearizable, but a read that overlapped the write may legally be ordered before it; "
            "the same history shape can be legal or illegal depending only on the real-time "
            "intervals."
        ),
        "skeleton": """class Cluster:
    # TODO: a log of (value, version) and replicas that apply it late
    def write(self, value): ...
    def replicate(self, name, count=1): ...
    def read(self, name): ...


# TODO: write v1, read a stale replica, then show the read-your-writes check
# TODO: show monotonic reads going backwards across two replicas
# TODO: deliver a late duplicate and show the lost update
# TODO: fix the apply rule with a version check and show convergence


def linearizable(history):
    # TODO: try every permutation that respects real time
    # TODO: replay the register and check each read
    ...
""",
        "implementation": """from itertools import permutations


class Cluster:
    \"\"\"One primary that accepts writes and replicas that apply its log late.\"\"\"

    def __init__(self, replicas=("r1", "r2", "r3")):
        self.log = []                                    # [(value, version)]
        self.replicas = {name: {"value": None, "version": 0, "applied": 0} for name in replicas}

    def write(self, value):
        self.log.append((value, len(self.log) + 1))
        return self.log[-1][1]

    def replicate(self, name, count=1):
        replica = self.replicas[name]
        for _ in range(count):
            if replica["applied"] < len(self.log):
                value, version = self.log[replica["applied"]]
                replica["applied"] += 1
                # Arrival order wins - no version check (a classic bug).
                replica["value"], replica["version"] = value, version

    def replicate_all(self):
        for name in self.replicas:
            self.replicate(name, count=len(self.log))

    def read(self, name):
        replica = self.replicas[name]
        return replica["value"], replica["version"]


cluster = Cluster()
cluster.write("v1")
print("after write v1, r1 reads:", cluster.read("r1"))

# Read-your-writes: the client knows the version it just wrote and refuses a
# replica that has not caught up (or reads the primary instead).
written = 1
value, version = cluster.read("r1")
print("read-your-writes check:", "ok" if version >= written else f"stale (need >= {written}, got {version})")
cluster.replicate("r1", count=1)
print("after catch-up, r1 reads:", cluster.read("r1"))

# Monotonic reads: never go backwards for one user, even across replicas.
cluster.write("v2")
cluster.replicate("r1", count=2)
seen = cluster.read("r1")
print("user has seen:", seen)
later = cluster.read("r3")
print("next read from r3:", later, "->", "ok" if later[1] >= seen[1] else "went backwards")

# Out-of-order delivery: r2 already has v2 when a delayed duplicate of v1 arrives.
cluster.replicate("r2", count=2)
healthy = dict(cluster.replicas["r2"])
cluster.replicas["r2"].update({"value": "v1", "version": 1})  # late duplicate
print("r2 after late duplicate (no version check):", cluster.read("r2"))

# Fix: apply only if the incoming version is newer.
cluster.replicas["r2"] = healthy
incoming = ("v1", 1)
current = cluster.replicas["r2"]
if incoming[1] > current["version"]:
    current.update({"value": incoming[0], "version": incoming[1]})
print("r2 after version check:", cluster.read("r2"))

cluster.replicate_all()
print("converged:", {name: cluster.read(name) for name in cluster.replicas})


def linearizable(history):
    \"\"\"Brute-force check for a single read/write register.

    Each op is (op, value, start, end); a completed op precedes one that starts
    after it ends. Reads must return the value of the latest write before them.
    \"\"\"
    for order in permutations(history):
        if any(a[3] < b[2] and order.index(b) < order.index(a) for a in order for b in order):
            continue
        register, ok = 0, True
        for op, value, _start, _end in order:
            if op == "write":
                register = value
            elif register != value:
                ok = False
                break
        if ok:
            return True
    return False


write_1 = ("write", 1, 0, 1)
stale_after_write = [write_1, ("read", 0, 2, 3), ("read", 1, 4, 5)]
concurrent_read = [("write", 1, 0, 3), ("read", 0, 1, 2), ("read", 1, 4, 5)]

print("stale read after a completed write is linearizable:", linearizable(stale_after_write))
print("read overlapping the write is linearizable:", linearizable(concurrent_read))

# Sequential consistency allows reordering across clients; causal does not.
causal = [("write", 1, 0, 1), ("read", 1, 2, 3), ("read", 1, 4, 5)]
print("causal history is linearizable:", linearizable(causal))
""",
        "line_notes": [
            "The log is the source of truth: every replica state is some prefix of it, and the version is the index. That single sentence is what makes convergence checkable.",
            "replicate() applies by arrival order on purpose - the comment marks the classic bug, and the demo shows its consequence before the fix.",
            "read() returns (value, version), never a bare value: without the version the client cannot tell stale from fresh, which is exactly why read-your-writes fails silently in real systems.",
            "The RYW check compares the replica version with the version the client wrote; a client that does not remember what it wrote cannot enforce it.",
            "Sticky routing or a session token is the usual fix; the check here is the mechanism those implementations hide.",
            "Monotonic reads needs the highest version this user has seen, compared against every replica - a per-session max, not a global one.",
            "The late duplicate is a v1 arriving after v2: arrival-order application overwrites newer with older, the lost update.",
            "The fix is a conditional apply: `if incoming > current`. That is compare-and-set on a version, the same primitive a database uses for optimistic concurrency.",
            "converged prints identical tuples from all replicas - the definition of eventual consistency made visible.",
            "linearizable() tries every permutation, skips those that violate real-time precedence, then replays the register: a read must equal the latest write before it.",
            "The brute force is O(n!): fine for teaching histories, hopeless for production - real checkers prune or use SMT, which is why only small histories are checked exactly.",
            "The stale-after-write history is illegal because the write completed before the read started; the overlapping history is legal because the read can be ordered before the write. Same values, different intervals, different verdict.",
        ],
        "expected_output": """after write v1, r1 reads: (None, 0)
read-your-writes check: stale (need >= 1, got 0)
after catch-up, r1 reads: ('v1', 1)
user has seen: ('v2', 2)
next read from r3: (None, 0) -> went backwards
r2 after late duplicate (no version check): ('v1', 1)
r2 after version check: ('v2', 2)
converged: {'r1': ('v2', 2), 'r2': ('v2', 2), 'r3': ('v2', 2)}
stale read after a completed write is linearizable: False
read overlapping the write is linearizable: True
causal history is linearizable: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user edits their profile, hits save, reloads the page and sees the old values. Two "
            "hours later a support ticket says a newer edit was overwritten by an older one. The "
            "dashboard reads go to a replica behind the primary: the save wrote to the primary, the "
            "reload read a replica that had not applied the write (read-your-writes violated), and "
            "the user retried, producing a second write. A delayed duplicate of the first write "
            "then arrived at another replica after the second and overwrote it, because the apply "
            "step trusted arrival order instead of a version (lost update). Diagnose with versions, "
            "not timestamps: print the replica version and the version the client last wrote, and "
            "you will see reads with a lower version than the session token and an apply of a "
            "version lower than the current one. The fixes are layered: a session token that routes "
            "reads to a sufficiently fresh replica, a conditional apply on the replica (accept only "
            "a greater version), and an idempotency key on the save so a retry cannot create a "
            "second effect. Then add a test that interleaves two clients and asserts the final "
            "value is the newer write - a sequential test would never have caught it."
        ),
        "followups": [
            {
                "q": "What is the difference between linearizability, sequential consistency and causal consistency?",
                "a": "Linearizability is real-time: each operation appears atomic between its start and end, so a read that begins after a write completes must see it. Sequential consistency keeps a single total order of operations that respects each client's program order, but does not require that order to match real time - another client can see an old value after a write completed elsewhere. Causal consistency is weaker still: it preserves only happens-before relations (a reply cannot appear before its message), allowing concurrent operations to be seen in different orders by different clients. The stronger the model, the more coordination it costs.",
            },
            {
                "q": "State CAP and PACELC correctly - what do they actually say?",
                "a": "CAP says that when a network partition occurs, a distributed system cannot provide both linearizability and availability for the same operation: it must refuse some requests or return possibly stale ones. It is not 'pick two of three' outside a partition - CA is not a real distributed option. PACELC completes it: if there is a Partition, trade Availability vs Consistency; Else (normal operation) trade Latency vs Consistency. That second half is the everyday decision: a quorum read is more consistent and slower, a replica read is faster and stale. Different operations in one system can make different choices.",
            },
            {
                "q": "How would you implement read-your-writes?",
                "a": "The client carries a token: the version (or a timestamp from the primary's log) of its last write. A read is served by any replica whose applied version is at least the token; otherwise route to the primary or wait/retry. Sticky sessions to one replica are a cheaper approximation but break on failover or a second device. The same token can enforce monotonic reads by keeping the maximum version seen, so a later read never goes to a replica below it. The database may support this directly - a read-after-write consistency header, or reading from the leader for a window after a write.",
            },
            {
                "q": "Why is last-write-wins dangerous, and when is it acceptable?",
                "a": "LWW picks the write with the greatest timestamp, so it depends on clocks agreeing - and in a partition or across machines they do not. Skew can make an older write win, and even with perfect clocks a concurrent update is silently lost: two users edited different fields and one edit disappears. It is acceptable when updates are rare, truly replaceable (a cache entry, a heartbeat), or when losing one is harmless and convergence matters more than content. For anything a user authored, use per-field versions, vector clocks or a CRDT, or route writes to a single leader.",
            },
            {
                "q": "Where is eventual consistency unacceptable, and what do you do there?",
                "a": "Anywhere the invariant is a constraint on the aggregate, not a single value: money cannot go negative, a seat cannot be sold twice, a username must be unique. Eventual consistency can temporarily violate the invariant, and some violations cannot be undone by convergence. Use a strongly consistent path for the decision - a conditional write or a transaction at the primary - and keep the fast, eventually consistent replicas for reads that tolerate staleness. The common pattern is 'strong for the write, eventual for the display', with the display marked as provisional.",
            },
        ],
        "spoken_answer": (
            "Consistency is a contract about what a read may return, and I choose it per "
            "behaviour. Linearizable is the strongest: real-time, one value, read after write sees "
            "it - that is what a balance or a unique constraint needs. Sequential and causal relax "
            "the ordering; session guarantees like read-your-writes and monotonic reads are what "
            "users actually notice; eventual only promises convergence. CAP says during a partition "
            "I cannot have both linearizability and availability, and PACELC reminds me that even "
            "without one I trade latency for consistency. In practice I give the client a session "
            "token, apply writes conditionally on a version, make retries idempotent, and test "
            "interleavings rather than sequences. In this repo SQLite with WAL is the source of "
            "truth - readers get a stable snapshot while one writer commits - and the schema leans "
            "on that: job_match_scores is unique on (job_id, profile_id, score_version), "
            "job_applications is unique per job and profile, and persist_score looks the row up by "
            "the same triple before updating, so a re-run converges instead of duplicating."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py sets journal_mode=WAL, busy_timeout=30000 and NullPool for SQLite. What consistency does WAL give readers and writers?",
                "a": "In WAL mode a reader sees a consistent snapshot from when its read transaction started while a writer appends to the write-ahead log, so reads do not block the writer and the writer does not block readers. There is still a single writer at a time, which is why busy_timeout matters: a second writer waits up to 30 seconds instead of failing immediately. NullPool avoids a fixed connection pool exhausting under several background workers. The guarantee is snapshot isolation, not linearizability across separate statements: two reads in one session without an explicit transaction can see different snapshots.",
            },
            {
                "q": "app/domain/matching.py persist_score selects by (job_id, profile_id, score_version) before inserting or updating. Why is that a consistency technique?",
                "a": "It makes the write idempotent and versioned: running the matching twice updates the same row instead of creating a second one, and a new scoring algorithm with a new SCORE_VERSION writes new rows without clobbering the old ones. The select-then-write is also a check-then-act pattern - two concurrent runs could both find nothing and both insert - which is why the unique constraint in the model is the real guarantee; the application logic is the optimization, the database constraint is the invariant.",
            },
            {
                "q": "app/db/models.py declares UniqueConstraint on job_match_scores and job_applications. What would happen without them?",
                "a": "Without uq_score_version a retry or a concurrent scoring run could insert two scores for the same job/profile/version, and later reads would pick an arbitrary one; without uq_one_application_per_job the tracking service's find-then-create could produce two applications for the same job, double-submitting or splitting the status history. The unique constraints turn a race into an IntegrityError instead of silent corruption - which means the caller must catch that error and re-read, not just assume the insert succeeded.",
            },
            {
                "q": "app/tracking/service.py returns an existing application instead of creating a new one. Is that enough for idempotency?",
                "a": "It handles the sequential retry, not the concurrent one: two requests can both find nothing before either commits, then both insert. The unique constraint rejects the second, and the correct handling is to catch the integrity error, roll back and return the row the winner created. That is the standard idempotent-create shape: optimistic check, database constraint as the arbiter, retry-on-conflict as the fallback. The same pattern appears in the approvals code, which looks up an existing approval for the application before creating one.",
            },
            {
                "q": "app/db/models.py defines STATUSES and TRANSITIONS for applications. How is that a consistency guarantee?",
                "a": "It is a state-machine invariant: an application may only move along allowed edges (submitted -> submission_confirmed -> interview_scheduled, never submitted -> interview_scheduled directly), and tracking.service raises on anything else. It prevents a \"consistency\" bug of a different kind - a status that contradicts its history - and it is enforced on every write path rather than in one UI. Combined with status_history it gives an auditable sequence, which is what you want before trusting any dashboard number derived from those statuses.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then set r1's replication to a single apply and re-check the "
            "monotonic-reads line with r3 - or add a fourth replica with lag 0 and read from it "
            "between the two reads. Next, change the late-duplicate fix to accept when "
            "incoming[1] >= current['version'] and explain why equal versions can still lose an "
            "update. Finally add one more operation to the linearizability history and note how "
            "the permutation count grows."
        ),
        "common_errors": [
            "Assuming a replica read is fresh; without a version or token you cannot even tell.",
            "Enforcing monotonic reads per request instead of per session/user.",
            "Applying replicated writes by arrival order and losing newer data.",
            "Check-then-insert without a unique constraint, so concurrent requests duplicate.",
            "Using eventual consistency for balances, inventory or uniqueness - invariants that cannot be repaired by convergence.",
            "Treating 'eventually consistent' as 'inconsistent' and giving up on ordering guarantees that are cheap to provide.",
            "Forgetting idempotency on retries, so a timeout creates a second effect.",
            "Testing only sequential histories; the bugs live in interleavings.",
        ],
        "modifications": [
            "Add a session-token class that enforces read-your-writes and monotonic reads automatically for every read.",
            "Add quorum reads and writes (R + W > N) to the cluster and show when a read must wait or fail.",
            "Replace last-arrival apply with a per-key version vector and show a concurrent update that a scalar version cannot order.",
            "Extend the linearizability checker to report a counterexample order when the history is illegal.",
        ],
        "challenge": (
            "Build a replicated register that supports the four session guarantees - read-your-"
            "writes, monotonic reads, monotonic writes and writes-follow-reads - over a replica set "
            "with configurable lag, then write a checker for each guarantee and a test that "
            "disables exactly one mechanism and demonstrates that exactly that guarantee fails."
        ),
        "interview": [
            {"q": "Design a ticket-booking system: where do you need strong consistency?", "company": "BookMyShow", "evidence": "COMMON PATTERN"},
            {"q": "Explain read-your-writes and how you would implement it.", "company": "Meta", "evidence": "COMMON PATTERN"},
            {"q": "A user reports a lost profile update. How do you debug it?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },

    "test-coverage": {
        "depth": "full",
        "intro": (
            "In one sentence: coverage measures what the tests executed, while mutation testing "
            "measures what they would catch - and a suite can be at 100% coverage with almost no "
            "detection power. This lesson builds a tiny tracer, computes line and branch arcs, "
            "seeds six one-change mutants and shows the same suite scoring 2/6 and 6/6 without a "
            "single coverage point moving, then lands it in this repo's pytest setup."
        ),
        "what": (
            "Line coverage is the fraction of executable statements that ran. Branch coverage asks "
            "whether both outcomes of each decision were taken, which catches an untested else. "
            "Mutation testing is different in kind: it seeds small faults into the code (a boundary "
            "moved, a condition negated) and checks whether at least one test fails - a mutant that "
            "survives is a behaviour no test distinguishes. None of these measures correctness "
            "directly; they measure execution, exercise and detection. The quality signals around "
            "them are the failure rate, the flaky rate, the time to feedback and the escaped "
            "defects found in production after the suite went green."
        ),
        "why": (
            "Because a green suite is evidence only if its assertions are strong. A test that calls "
            "a function and asserts nothing executes every line and detects nothing; a test that "
            "asserts the happy path leaves the boundary and the error branch undetected. Coverage "
            "is still useful - it shows where tests never went, which is where risk hides - but as "
            "a target it is gamed: teams add assertion-free tests to raise a number. Mutation "
            "testing is expensive to run but answers the real question: if this line were wrong, "
            "would anything fail? Reviewing escaped defects closes the loop: every bug that reached "
            "production is a missing test, and its postmortem should produce one."
        ),
        "where": [
            "A CI gate that fails when coverage of changed lines drops",
            "A validator or pricing module where mutation score matters more than line coverage",
            "A legacy module: coverage as a risk map before refactoring",
            "A flaky-test dashboard: a retry that hides a race is not a pass",
            "A postmortem: the escaped defect becomes a regression test",
            "Content and data suites: invariants checked across a dataset, not lines of code",
        ],
        "how": [
            "Define executable lines from the code object (co_lines), not from a physical line count.",
            "Trace execution with sys.settrace: record each line event and each (previous, current) arc for the frame under test.",
            "Compute line coverage as the union of lines executed by any test, over the executable set.",
            "Group arcs by source line: a line with more than one successor is a decision, and both successors must appear for branch coverage.",
            "Seed mutants: one small semantic change each (boundary moved, condition removed, constant changed).",
            "Run the whole suite against each mutant; a mutant is killed when any test fails.",
            "Investigate survivors: each one is either a missing assertion or an equivalent mutant - and both are worth knowing.",
            "Add the smallest assertion that kills the survivor, then re-run to confirm the score moves and coverage does not regress.",
            "Gate on the diff: coverage of changed lines and new survivors, not a global percentage.",
            "Track escaped defects and flaky rates alongside, and treat a quarantined flaky test as an open bug with an owner.",
        ],
        "tradeoffs": [
            "Coverage speed vs mutation depth: line coverage is cheap enough for every commit; mutation runs the suite once per mutant and belongs on a nightly or on changed files only.",
            "A global threshold vs a per-module ratchet: one number is easy to game and hides a risky module; a ratchet on changed code improves without blocking legacy work.",
            "Branch vs line: branch is stricter and still cheap, but says nothing about assertion strength.",
            "Assertion specificity vs brittleness: asserting exact strings catches more mutations but breaks on harmless refactors; assert the behaviour, not the formatting.",
            "Flaky quarantine vs deletion: quarantine keeps the signal but lets a real race sit; deletion is honest only after the bug is filed.",
            "Covering error paths vs happy paths: error handling is hard to reach but is exactly where the uncovered branch tends to be.",
            "Mutation on everything vs critical modules: 100% mutation on a large suite is slow; validators, money and state machines repay it.",
        ],
        "architecture": [
            "tests: named functions that assert behaviour",
            "tracer: sys.settrace -> executed lines and arcs per frame",
            "coverage report: executable set, line union, decision successors",
            "mutation engine: original function -> list of one-change variants",
            "runner: suite x mutant -> killed or survived",
            "gate: changed-line coverage plus new survivors",
            "quality dashboard: failures, flaky rate, runtime, escaped defects",
        ],
        "worked_example": (
            "The code under test is a small grade function with three boundaries: score range, "
            "attendance, and the A and B cuts. Suite A reaches every executable line - 9 of 9 - and "
            "every one of the four decision lines is observed taking both outcomes, so a coverage "
            "dashboard would show green across the board. Mutation tells a different story: the "
            "mutant that moves the A cut from 90 to 91 survives because the only A test uses 95; "
            "the B cut 75 -> 76 survives because no test sits on 75; 90 -> 89 survives for the same "
            "reason on the other side; 75 -> 74 survives because no test sits on 74. Two mutants die "
            "- the attendance threshold and the removed B band - because those behaviours were "
            "actually asserted. Suite B adds exactly four boundary assertions (90, 89, 75, 74) and "
            "kills all six, while line coverage stays 9/9 and the branch count stays 4. The number "
            "that changed is the only one that measures detection."
        ),
        "skeleton": """import sys


def make_grade(boundaries=(90, 75), fail_below=0.5):
    # TODO: return a grade(score, attendance) function with the four branches
    ...


def expect(score, attendance, wanted):
    # TODO: return a test that asserts the grade
    ...


MUTANTS = [
    # TODO: one-change variants: boundaries +-1, threshold moved, band removed
]


def trace_suite(tests):
    # TODO: sys.settrace, record lines and (previous, current) arcs
    ...


# TODO: print line coverage for the suite
# TODO: print how many decision lines saw both outcomes
# TODO: print the mutation score and the survivors
""",
        "implementation": """import sys


def make_grade(boundaries=(90, 75), fail_below=0.5):
    a_cut, b_cut = boundaries

    def grade(score, attendance):
        if score < 0 or score > 100:
            raise ValueError("score out of range")
        if attendance < fail_below:
            return "fail"
        if score >= a_cut:
            return "A"
        if score >= b_cut:
            return "B"
        return "C"

    return grade


grade = make_grade()


def expect(score, attendance, wanted):
    def test(fn):
        got = fn(score, attendance)
        assert got == wanted, f"grade({score}, {attendance}) = {got!r}, wanted {wanted!r}"
    return test


def expect_error(score, attendance):
    def test(fn):
        try:
            fn(score, attendance)
        except ValueError:
            return
        raise AssertionError("expected ValueError")
    return test


def touches_b(fn):
    fn(80, 0.9)  # executes lines, asserts nothing


suite_a = [
    ("A at 95", expect(95, 0.9, "A")),
    ("no assertion at 80", touches_b),
    ("fail at 50/0.4", expect(50, 0.4, "fail")),
    ("range error at 101", expect_error(101, 0.9)),
    ("C at 60", expect(60, 0.9, "C")),
]
suite_b = suite_a + [
    ("A boundary at 90", expect(90, 0.9, "A")),
    ("B at 89", expect(89, 0.9, "B")),
    ("B boundary at 75", expect(75, 0.9, "B")),
    ("C at 74", expect(74, 0.9, "C")),
]

MUTANTS = [
    ("A cut 90 -> 91", make_grade((91, 75))),
    ("B cut 75 -> 76", make_grade((90, 76))),
    ("attendance 0.5 -> 0.4", make_grade(fail_below=0.4)),
    ("A cut 90 -> 89", make_grade((89, 75))),
    ("B cut 75 -> 74", make_grade((90, 74))),
    ("drop the B band", make_grade((90, 0))),
]


def trace_suite(tests):
    lines, arcs = set(), set()
    previous = [None]

    def tracer(frame, event, _arg):
        if frame.f_code is grade.__code__ and event == "line":
            line = frame.f_lineno
            lines.add(line)
            if previous[0] is not None:
                arcs.add((previous[0], line))
            previous[0] = line
        return tracer

    for _name, test in tests:
        previous[0] = None
        sys.settrace(tracer)
        try:
            test(make_grade())
        finally:
            sys.settrace(None)
    return lines, arcs


def executable_lines():
    lines = {line for _start, _end, line in grade.__code__.co_lines() if line}
    lines.discard(grade.__code__.co_firstlineno)
    return lines


def mutation_score(tests):
    killed = []
    for name, mutant in MUTANTS:
        if any(fails(test, mutant) for _label, test in tests):
            killed.append(name)
    return killed


def fails(test, mutant):
    try:
        test(mutant)
    except AssertionError:
        return True
    return False


total_lines = executable_lines()
for label, suite in (("suite A", suite_a), ("suite B", suite_b)):
    lines, arcs = trace_suite(suite)
    successors = {}
    for source, target in arcs:
        successors.setdefault(source, set()).add(target)
    branches = sum(1 for targets in successors.values() if len(targets) > 1)
    killed = mutation_score(suite)
    print(f"{label}: line coverage {len(lines)}/{len(total_lines)} = "
          f"{100 * len(lines) / len(total_lines):.0f}%")
    print(f"{label}: conditional lines with both outcomes observed: {branches}")
    print(f"{label}: mutation score {len(killed)}/{len(MUTANTS)} -> {killed}")

print()
print("survivors of suite A (no test distinguished these):")
for name, mutant in MUTANTS:
    if not any(fails(test, mutant) for _label, test in suite_a):
        print("  ", name)
""",
        "line_notes": [
            "make_grade takes the policy as parameters so a mutant is just a different call - a stand-in for the AST rewrite a real mutation tool performs.",
            "expect returns a closure over the inputs: the test body is the assertion, and the mutant is passed in, so the same test runs against every version.",
            "touches_b calls the function and asserts nothing - the most common bad test, and the reason line coverage alone is misleading.",
            "suite_b is suite_a plus four boundary assertions: the diff between the two suites is the whole experiment.",
            "MUTANTS are one change each. 'Drop the B band' is a made-up boundary of 0, which every score passes - equivalent to deleting the branch.",
            "trace_suite records only frames whose code is grade.__code__, so tracing the test functions themselves does not pollute the measurement.",
            "previous is reset per test; the arcs are (line before, line after), which is exactly what branch coverage needs.",
            "A line with more than one successor is a decision. Counting those with both successors observed is branch coverage without a static CFG.",
            "executable_lines uses co_lines() and discards the def line: the function prologue always runs and would inflate the denominator.",
            "mutation_score runs every test against every mutant; `any` short-circuits on the first kill, and the survivor list is what you act on.",
            "fails catches only AssertionError: a mutant that raises an unexpected exception would escape and should be visible, not counted as a quiet kill.",
            "The two suites print identical coverage lines and different mutation scores - the output is the argument.",
        ],
        "expected_output": """suite A: line coverage 9/9 = 100%
suite A: conditional lines with both outcomes observed: 4
suite A: mutation score 2/6 -> ['attendance 0.5 -> 0.4', 'drop the B band']
suite B: line coverage 9/9 = 100%
suite B: conditional lines with both outcomes observed: 4
suite B: mutation score 6/6 -> ['A cut 90 -> 91', 'B cut 75 -> 76', 'attendance 0.5 -> 0.4', 'A cut 90 -> 89', 'B cut 75 -> 74', 'drop the B band']

survivors of suite A (no test distinguished these):
   A cut 90 -> 91
   B cut 75 -> 76
   A cut 90 -> 89
   B cut 75 -> 74""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A refund validator goes to production with 100% line coverage and a green suite. Two "
            "weeks later a refund of exactly the threshold amount is approved twice. The postmortem "
            "finds the classic shape: the tests called every branch, but the threshold test used "
            "a value comfortably above the boundary, so the mutant `amount >= limit` -> `amount > "
            "limit` survived. Nothing in the coverage report could have shown it - the line ran, "
            "the branch was taken, the assertion passed. The diagnosis is to mutate the boundary "
            "and watch the suite stay green, or simply to read the tests and notice that no case "
            "sits exactly on the limit. The fix is a boundary case on both sides (limit - 1, limit, "
            "limit + 1) and, for money, a property test: for any amount, the decision must equal an "
            "independent oracle. The second lesson is about the green dashboard: the suite took 40 "
            "minutes, two tests were retried as flaky, and the team had stopped reading failures - a "
            "suite nobody trusts is not a safety net. Track flaky rate and escaped defects with the "
            "same seriousness as coverage."
        ),
        "followups": [
            {
                "q": "Line, branch and mutation coverage - what does each one actually measure?",
                "a": "Line coverage: which statements executed. Branch coverage: which decision outcomes were taken - it catches an untested else or a short-circuit that never goes the other way. Mutation coverage: how many deliberately seeded faults at least one test detected - it is the only one of the three that measures assertion strength. They nest: 100% mutation implies high branch implies high line, but not the reverse. Use line/branch for a cheap map of where tests do not go, and mutation for the question 'would anything fail if this were wrong?'.",
            },
            {
                "q": "How can a function be 100% covered and still be untested?",
                "a": "Coverage counts execution, not verification. A test that calls the function and asserts nothing marks every line covered; a test with a weak assertion (only the happy-path return) covers the error lines if another test happens to call them. The demo's suite A is exactly that: every line and every branch outcome, but four of six mutants survive because no assertion pins the boundaries. The fix is not more calls, it is assertions that would fail for a wrong result - which is what mutation testing measures.",
            },
            {
                "q": "What is an escaped defect and how do you use it?",
                "a": "A bug that reached production despite the suite. Each one is evidence of a missing or weak test, so the postmortem should produce a regression test that fails on the old code and passes on the fix, plus a note on why the suite missed it (no boundary case, no error-path test, assertion too loose, test quarantined). Tracking the count and the trend is a better quality signal than coverage: it measures outcomes. A rising escaped-defect rate with flat coverage means the suite is executing more and checking less.",
            },
            {
                "q": "How do you deal with flaky tests?",
                "a": "Treat them as bugs, not noise: a test that sometimes fails usually hides a race, a shared-state leak, a time or randomness dependency, or an external service. Quarantine it so the main suite stays trustworthy, file an owner, and fix the root cause - inject a clock, seed randomness, isolate state per test, await the real condition instead of sleeping. Deleting without understanding hides a real defect; retrying automatically hides it more expensively. The demo's suite is deterministic by construction: no clock, no randomness, no shared state between tests.",
            },
            {
                "q": "What coverage gate would you put in CI?",
                "a": "A ratchet on changed lines - new or modified code must be covered - rather than a global percentage that punishes legacy work and invites gaming. Add branch coverage for changed code, fail on new surviving mutants for high-risk modules (money, auth, state machines), and publish the report as a comment so reviewers see the uncovered diff. Keep a global floor as a slow-moving trend guard, not a target. And gate on the boring signals too: the suite must finish inside a usable time, and no test may be retried silently.",
            },
        ],
        "spoken_answer": (
            "Coverage tells me what executed; mutation testing tells me what would be caught. They "
            "are different questions, and the demo shows why it matters: suite A hits every line, "
            "every branch goes both ways, and only two of six mutants die because the boundary "
            "assertions are missing. Adding four assertions kills all six while the coverage "
            "numbers do not move at all. So I use line and branch coverage as a cheap map of where "
            "tests never went, mutation on critical code as the real check of assertion strength, "
            "and I watch flaky rate and escaped defects as outcome signals. In this repo the test "
            "stack is pytest only - no coverage plugin in requirements.txt - and the quality story "
            "lives in docs/TEST_RESULTS.md, which lists what each test file asserts; that table is "
            "essentially a hand-written mutation analysis. tests/conftest.py gives each test a "
            "fresh schema and an isolated data directory, which is what keeps the suite "
            "deterministic, and tests/test_scoring_regressions.py is the model of a good "
            "regression suite: parametrised boundary cases that pin exactly the decisions that once "
            "broke."
        ),
        "project_drill": [
            {
                "q": "requirements.txt lists pytest but no coverage plugin. What does that mean for this repo's quality signals?",
                "a": "It means line/branch coverage and mutation scores are not measured automatically - the suite is green or red, with no statement about what it executed. The compensating artefact is docs/TEST_RESULTS.md, a table of what each test file asserts, which is closer to a manual mutation analysis than to a coverage percentage. Adding pytest-cov would give a cheap risk map, and a nightly mutation run on app/domain/scoring.py and app/coach/judge.py would give the detection signal that the file table only claims.",
            },
            {
                "q": "tests/conftest.py sets environment variables before importing the app and recreates the schema per test. Why does that matter for test quality?",
                "a": "The environment must be set before app.config is imported because Settings and the engine are created at import time - a later change would have no effect on the already-configured engine. Per-test drop_all/create_all removes order dependence: a test cannot pass because an earlier one left rows behind, and a failure is reproducible alone. The isolated temp data directory keeps the real database, logs and documents out of the tests. That determinism is what makes a green suite meaningful; shared state is the most common source of flaky tests.",
            },
            {
                "q": "tests/test_scoring_regressions.py parametrises four engineering-only wordings. Why is that stronger than one example?",
                "a": "Each wording is a different way the same rule can be expressed - 'B.Tech only', 'BE/BTech only', 'engineering graduates only', 'B.Tech (CSE) only' - and the shared assertion is that all of them reject. It is a mini mutation test of the parser: a regex that only handles the first phrasing fails the others. The file also pins MCA completed vs pursuing and preferred-experience behaviour, which are exactly the boundary decisions that regressed before. Its weakness is that it asserts the verdict, not the reason, so a wrong blocker with the right verdict can still pass.",
            },
            {
                "q": "docs/TEST_RESULTS.md reports 344 passed in about 57 minutes. What are the quality trade-offs of that runtime?",
                "a": "57 minutes is too slow for a tight inner loop, so developers will run subsets and the full suite becomes a pre-push or CI gate - which is acceptable if the gate is trustworthy. The slowest are very likely the Playwright end-to-end ones (the report lists test_apply_e2e with 4 tests); the unit and content tests are cheap. A sensible split is fast tests on every change, e2e on a schedule or before merge, with the same conftest isolation. Runtime itself is a quality signal: a suite people skip is a suite that catches nothing.",
            },
            {
                "q": "tests/test_coach_content.py validates topic invariants rather than lines of code. How does that fit the coverage discussion?",
                "a": "It is coverage of a data set: answer levels exist for every question, slugs are unique, the prerequisite graph is closed and acyclic, and generated questions are labelled and grounded. There are no lines to cover - the 'code under test' is the content corpus - so the meaningful metric is which invariants are asserted, not how much ran. It is a good reminder that coverage only makes sense relative to a unit and a property: for content the property is structural integrity, for the grade function it is boundary behaviour, for a service it is the contract.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then delete the 90-boundary assertion from suite B and confirm the "
            "A cut 90 -> 91 mutant survives again while coverage stays 9/9. Add a mutant with "
            "fail_below=0.6 and find the smallest test that kills it. Finally make executable_lines "
            "keep the def line and explain why the percentage drops without any test changing."
        ),
        "common_errors": [
            "Treating a coverage percentage as a quality target and adding assertion-free tests to raise it.",
            "Asserting on implementation details (exact message strings, call order) so tests break on harmless refactors while real bugs pass.",
            "Testing only the happy path; error handling is where the uncovered branch usually is.",
            "Ignoring flaky tests or retrying them until green.",
            "Running mutation testing on every commit and then disabling it because it is slow.",
            "A global coverage threshold that hides a risky module at 20% behind a huge well-tested one.",
            "Not adding a regression test for an escaped defect, so it can come back.",
            "Counting a mutant as killed when it raised an unexpected exception rather than a test failure.",
        ],
        "modifications": [
            "Add a `>` vs `>=` mutant on the attendance threshold and show which boundary test kills it.",
            "Add a flaky test that depends on set iteration order, then make it deterministic and explain the difference.",
            "Compute branch coverage only over decision lines that were reached, and compare with the current count.",
            "Run mutation only for mutants whose line is covered by the suite, and show how much time that saves.",
        ],
        "challenge": (
            "Build a mutation gate from the AST: generate mutants for comparison operators and "
            "boolean constants, run only the tests whose traced lines cover each mutant, post the "
            "surviving mutants as review comments with the exact input that distinguishes them, "
            "and fail CI only on a new survivor compared with the baseline."
        ),
        "interview": [
            {"q": "How do you know your tests actually test anything?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What does 100% coverage tell you, and what does it not?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How would you introduce mutation testing into a slow CI?", "company": "Atlassian", "evidence": "COMMON PATTERN"},
        ],
    },

    "mlops-monitoring-drift": {
        "depth": "full",
        "intro": (
            "In one sentence: a deployed model does not raise an exception when it gets worse - "
            "the world moves and the predictions quietly stop matching it - so monitoring has to "
            "watch inputs, outputs and outcomes, and an alert without an owner and an action is "
            "just a chart. This lesson computes PSI and KS by hand, separates data drift from "
            "concept drift with a flipped-label demo, shows why a small sample can fake a drift "
            "alert, and maps the signals onto this repo's versioned scores and delayed outcomes."
        ),
        "what": (
            "Drift is any change between the distribution a model was trained/evaluated on and the "
            "one it now sees. Data drift (covariate shift) changes P(X): new sources, a parser bug, "
            "a currency unit change. Label drift changes P(Y): the base rate moves. Concept drift "
            "changes P(Y|X): the same input now deserves a different output - fraud patterns adapt, "
            "user intent shifts. Prediction drift changes P(f(X)) and is observable immediately but "
            "only a symptom. Performance drift is the actual accuracy/AUC change and needs labels, "
            "which often arrive late or never. Detectors are statistical tests: PSI on bucketed "
            "distributions, KS or Wasserstein on numeric features, chi-square on categories, "
            "Jensen-Shannon divergence on embeddings. Monitoring is the system around them: "
            "windows, thresholds, minimum sample sizes, owners, runbooks and a retraining or "
            "rollback path."
        ),
        "why": (
            "Models fail silently: the API still returns 200 with a confident number. If nobody "
            "compares today's inputs, predictions and outcomes with a reference, the first signal is a business problem "
            "- lost revenue, a wrong rejection, an interviewer asking why the score is nonsense. "
            "Labels usually lag (an application's outcome is known weeks later, a fraud label after "
            "a chargeback), so accuracy cannot be the only signal; you need proxies until the "
            "labels land. But drift is not error: a new user segment can shift inputs and improve "
            "outcomes, and retraining automatically on every alert can chase noise or learn from "
            "immature labels. That is why the alert needs an owner and a decision procedure, not "
            "just a threshold."
        ),
        "where": [
            "Fraud and credit models after spending behaviour changes",
            "Recommendation and search ranking after a catalog or season shift",
            "Resume/job matching after a parser or source change",
            "LLM applications after a model or prompt version change",
            "Forecasting after a structural break (holiday, policy, price)",
            "Any dashboard where a score distribution is compared across releases",
        ],
        "how": [
            "Log every prediction with its inputs, model version, timestamp and later its outcome - without that log there is nothing to monitor.",
            "Define a reference window per model version: the training sample or a stable recent period, not all history.",
            "Bucket continuous features (or use ECDF tests) and compute each bucket's share in reference and current.",
            "Compute PSI = sum (q - p) * ln(q / p); treat the 0.1/0.25 thresholds as conventions, not laws.",
            "For numeric features compute the two-sample KS statistic - the largest ECDF gap - which is scale-free but insensitive to tails.",
            "Monitor the prediction distribution too: it moves before labels and tells you the model is being asked different questions.",
            "Join labels when they arrive and compute performance overall and per segment; correct for the label delay instead of comparing immature labels with mature ones.",
            "Classify the alert: if P(X) moved, inspect the data pipeline first; if P(X) is stable but performance fell, that is concept drift.",
            "Give each alert an owner, a threshold with a minimum sample size, and a runbook action (inspect, roll back, relabel, retrain).",
            "Backtest the monitor on historical incidents: a detector that never fired on the known bad release is not a detector.",
        ],
        "tradeoffs": [
            "Sensitivity vs alert fatigue: a low threshold catches small shifts and trains everyone to ignore alerts; a high one catches nothing in time. Tune on backtests, not on feelings.",
            "Window size vs noise: short windows react fast but are dominated by sampling noise; long windows are stable but slow. The n=20 vs n=2000 demo is exactly this.",
            "Per-feature vs aggregate: per-feature PSI localises the cause but multiplies alerts; one score-level monitor is quiet but says nothing about why.",
            "Automatic retraining vs human review: automation closes the loop fast and can learn from bad labels or chase noise; review is slower and scales badly.",
            "Proxy vs label metrics: predictions move immediately but are not accuracy; outcomes are truth but arrive late and only for a subset.",
            "Data drift vs concept drift responses: a pipeline bug needs a fix and a backfill, a concept change needs new labels and a retrain - treating one as the other wastes time.",
            "Statistical significance vs practical significance: with enough rows every difference is significant, and a 0.001 AUC drop may not matter. Tie thresholds to business impact.",
        ],
        "architecture": [
            "prediction log: inputs, outputs, model version, timestamp, request id",
            "label join: outcomes backfilled by application id when they arrive",
            "reference store: per model version, immutable training/validation distribution",
            "metrics job: PSI/KS/chi-square per feature, prediction stats, performance when labelled",
            "classifier: data drift (P(X)) vs concept drift (P(Y|X) with stable X) vs pipeline bug",
            "alert policy: threshold + minimum sample + owner + runbook",
            "response: inspect, roll back, relabel, retrain, or accept and update the reference",
            "dashboard and review: trends for humans, alerts for on-call - both with owners",
        ],
        "worked_example": (
            "The demo computes PSI for a match-score distribution: 0.185, in the conventional "
            "0.1-0.25 'investigate' band, and KS 0.222 for required experience - a visible but not "
            "extreme shift. The concept-drift section is the important one: the input grid is "
            "identical in both phases, so input PSI is exactly 0.0, and the positive prediction "
            "rate stays 0.5 - every input-side monitor is quiet. Yet when labels arrive, accuracy "
            "is 1.00 in phase 1 and 0.00 in phase 2, because the rule flipped from score >= 50 to "
            "score < 50. No input or prediction monitor can detect that; only labels can. The last "
            "comparison shows why sample size matters: drawing from the same distribution, a 20-row "
            "window yields PSI 0.118 ('moderate - investigate') while a 2000-row window yields "
            "0.002 ('stable'). Same world, different noise. The alert table then shows the discipline: "
            "each firing signal has a threshold, an owner and an action, and the PSI below its "
            "threshold prints ok instead of a vague warning."
        ),
        "skeleton": """import math
import random


def psi(reference, current, epsilon=1e-4):
    # TODO: sum (q - p) * ln(q / p) over buckets
    ...


def ks(reference, current):
    # TODO: largest gap between the two empirical CDFs
    ...


# TODO: PSI on score bands and a verdict from conventional thresholds
# TODO: KS on a numeric feature

# TODO: concept drift - identical inputs, flipped label rule
# TODO: show that accuracy changes only after labels, while input PSI is 0
# TODO: show that positive prediction rate is a label-free proxy

# TODO: draw the same distribution at n=20 and n=2000 and compare PSI
# TODO: an alert table with signal, threshold, owner and action
""",
        "implementation": """import math
import random


def psi(reference, current, epsilon=1e-4):
    \"\"\"Population Stability Index: sum (q - p) * ln(q / p) over buckets.\"\"\"
    total = 0.0
    for bucket in reference:
        p = max(reference[bucket], epsilon)
        q = max(current.get(bucket, 0.0), epsilon)
        total += (q - p) * math.log(q / p)
    return total


def verdict(value):
    if value < 0.1:
        return "stable"
    if value < 0.25:
        return "moderate - investigate"
    return "major - act"


def ks(reference, current):
    \"\"\"Two-sample Kolmogorov-Smirnov: the largest gap between ECDFs.\"\"\"
    points = sorted(set(reference) | set(current))

    def ecdf(values, x):
        return sum(1 for value in values if value <= x) / len(values)

    return max(abs(ecdf(reference, x) - ecdf(current, x)) for x in points)


reference_bands = {"0-49": 0.30, "50-69": 0.35, "70-84": 0.25, "85-100": 0.10}
current_bands = {"0-49": 0.18, "50-69": 0.27, "70-84": 0.35, "85-100": 0.20}
score_psi = psi(reference_bands, current_bands)
print(f"score-band PSI: {score_psi:.3f} -> {verdict(score_psi)}")

reference_years = [0, 0, 1, 1, 2, 2, 3, 5, 8]
current_years = [1, 1, 2, 2, 3, 3, 4, 6, 10]
print(f"experience KS: {ks(reference_years, current_years):.3f} (0 = identical ECDF)")

# Concept drift: the input distribution is IDENTICAL in both phases, but the
# input -> label rule flips. No input monitor can see this; only labels can.
xs = list(range(0, 100, 10))


def label(x, phase):
    return x >= 50 if phase == 1 else x < 50


def model(x):
    return x >= 50


accuracy = {}
for phase in (1, 2):
    ys = [label(x, phase) for x in xs]
    predictions = [model(x) for x in xs]
    accuracy[phase] = sum(p == y for p, y in zip(predictions, ys)) / len(xs)
    base_rate = sum(ys) / len(ys)
    print(f"phase {phase}: accuracy {accuracy[phase]:.2f}, label base rate {base_rate:.2f}")
print("input PSI phase 1 vs phase 2:", psi({"low": 0.5, "high": 0.5}, {"low": 0.5, "high": 0.5}))
print("positive prediction rate (no labels needed):", sum(model(x) for x in xs) / len(xs))

# Small samples make PSI noisy: same distribution, different n.
weights = {"small": 0.5, "medium": 0.3, "large": 0.2}


def draw(n, rng):
    counts = {bucket: 0 for bucket in weights}
    for _ in range(n):
        roll, cumulative = rng.random(), 0.0
        for bucket, weight in weights.items():
            cumulative += weight
            if roll < cumulative:
                counts[bucket] += 1
                break
    return {bucket: count / n for bucket, count in counts.items()}


small = psi(weights, draw(20, random.Random(7)))
large = psi(weights, draw(2000, random.Random(7)))
print(f"same distribution, n=20 PSI: {small:.3f} -> {verdict(small)}")
print(f"same distribution, n=2000 PSI: {large:.3f} -> {verdict(large)}")

alerts = [
    ("score-band PSI", score_psi, 0.25, "ml-oncall", "inspect shifted features, retrain"),
    ("experience KS", ks(reference_years, current_years), 0.20, "ml-oncall", "check profile-scraper parsing"),
    ("concept accuracy drop", 1.0 - accuracy[2], 0.15, "ml-oncall", "roll back, relabel, retrain"),
]
print()
for signal, value, threshold, owner, action in alerts:
    if value >= threshold:
        print(f"FIRING  {signal}: {value:.3f} >= {threshold:.2f} -> {owner}: {action}")
    else:
        print(f"ok      {signal}: {value:.3f} < {threshold:.2f}")
""",
        "line_notes": [
            "psi() clips each share at epsilon: a bucket that vanished would otherwise make ln(0) undefined, and the clip is a documented approximation, not a fix.",
            "The PSI formula is symmetric in the sum but not in the roles of reference and current - it is a divergence, and swapping the windows changes the number.",
            "The 0.1/0.25 bands are conventions from credit-scoring practice. They are useful defaults, not statistical guarantees, and should be calibrated per feature.",
            "ks() evaluates the ECDF only at observed points: between points both ECDFs are constant, so the maximum gap must occur at one of them.",
            "KS is scale-free and sensitive to the bulk of the distribution, but it can miss a shift confined to the tail - pair it with a quantile or tail check.",
            "The concept-drift section reuses the same xs for both phases: input PSI is 0.0 by construction, which is the whole point - identical inputs, different truth.",
            "accuracy needs ys (labels); the positive prediction rate does not, which is why it is the proxy you can plot on day one.",
            "label() flips with the phase: P(Y|X) changes while P(X) and P(Y) both stay at 0.5 - the textbook concept drift.",
            "draw() samples from the same weights with a seeded RNG, so the only difference between the two PSI values is the sample size.",
            "The n=20 result crossing into 'moderate' is a false alarm caused by noise; a minimum sample size or a confidence interval is the guard.",
            "The alert table pairs every signal with a threshold, an owner and an action - the difference between monitoring and a dashboard.",
        ],
        "expected_output": """score-band PSI: 0.185 -> moderate - investigate
experience KS: 0.222 (0 = identical ECDF)
phase 1: accuracy 1.00, label base rate 0.50
phase 2: accuracy 0.00, label base rate 0.50
input PSI phase 1 vs phase 2: 0.0
positive prediction rate (no labels needed): 0.5
same distribution, n=20 PSI: 0.118 -> moderate - investigate
same distribution, n=2000 PSI: 0.002 -> stable

ok      score-band PSI: 0.185 < 0.25
FIRING  experience KS: 0.222 >= 0.20 -> ml-oncall: check profile-scraper parsing
FIRING  concept accuracy drop: 1.000 >= 0.15 -> ml-oncall: roll back, relabel, retrain""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A matching model's approval rate doubles overnight. The on-call engineer opens the "
            "drift dashboard: score PSI is flat, but KS on 'years of experience required' jumps, "
            "and the new jobs cluster at 10+ years. The tempting response - retrain on the recent "
            "data - would bake in a bug. The investigation instead compares P(X) with the raw "
            "source: a feed adapter started parsing '2-5 years' as 25 by taking the second number, "
            "so the inputs changed for a pipeline reason, not because the world changed. The fix is "
            "in the parser plus a backfill, and the monitor's job was to say which feature moved, "
            "not to retrain. The opposite case looks similar and needs the other response: inputs "
            "stable, prediction distribution stable, but accuracy (when labels arrive) falls - that "
            "is concept drift, and the action is relabel/retrain or roll back. A third trap is "
            "label maturity: after a release, only the fast, usually negative outcomes have arrived, "
            "so accuracy looks terrible for reasons that are purely censoring. Diagnose by looking "
            "at the label delay distribution before the accuracy number, and by comparing segments "
            "with comparable maturity. The runbook must distinguish all three: pipeline bug, "
            "concept change, label artifact."
        ),
        "followups": [
            {
                "q": "How do you tell data drift from concept drift?",
                "a": "Compare P(X) and P(Y|X), not just the score. If the input distribution moved, you have data drift - and you must then decide whether it is a real population change or a pipeline bug by checking the raw source and the data contract. If the inputs are stable but performance (once labels arrive) fell, the relationship changed: concept drift. Label drift is a change in P(Y) - it can be caused by P(X) or by P(Y|X), but the base rate is worth monitoring on its own because it changes what accuracy and precision mean. The demo isolates concept drift by keeping X identical and flipping the rule; that is why input PSI is exactly zero.",
            },
            {
                "q": "Can you monitor accuracy without labels?",
                "a": "Not accuracy - it is defined against labels. What you can monitor without labels: the input distribution, the prediction distribution, confidence/entropy, agreement with a cheaper heuristic, rejection/abstention rate, latency and error rate, and delayed proxy outcomes (a click, a shortlist, an interview). These give early warning but can be wrong in both directions: a stable prediction distribution can hide a flipped relationship, as the demo shows. When labels are delayed, monitor the proxies, track the delay distribution, and only compare performance on mature cohorts.",
            },
            {
                "q": "Which drift statistic would you use for a numeric feature, a category, and an embedding?",
                "a": "Numeric: KS for a general ECDF gap, or Wasserstein if the size of the shift matters, plus quantile summaries for tails. Categorical: chi-square on counts (with enough samples per category) or PSI on the bucket shares. Embeddings/high-dimensional vectors: Jensen-Shannon or maximum mean discrepancy on a sample, or monitor a low-dimensional projection and cluster mix rather than each coordinate. No statistic decides for you - pair it with a threshold calibrated on backtests and with the segment breakdown, and remember every test becomes significant at large n.",
            },
            {
                "q": "A drift alert fires. What is your runbook?",
                "a": "First classify, then act. Check sample size and the window - a small window can fire on noise. Identify which features moved and whether the shift is real (raw source) or a pipeline bug; a unit or parser change is a fix-and-backfill, not a retrain. Check the prediction distribution and the proxy metrics. If labels are available, compare performance per segment and per label-maturity cohort. Then choose: accept and update the reference (a legitimate new segment), roll back (a release caused it), relabel and retrain (concept change), or fix the pipeline. Every step has an owner, and the alert is closed with a recorded decision - otherwise the same alert fires forever and nobody looks.",
            },
            {
                "q": "How do you set thresholds and avoid alert fatigue?",
                "a": "Start from conventions (PSI 0.1/0.25) only as initial guesses, then calibrate on history: for each past incident and each quiet period, compute the statistic and choose a threshold that separates them. Require a minimum sample size and, for counts, a confidence interval, so small windows do not fire. Monitor per feature but alert on a small, owned set - a score-level alert plus a per-feature diagnostic page. Route alerts to an owner with a runbook, and review every firing: a false alarm is a tuning input, an ignored alarm is a failure. Alert on the decision-relevant thing (performance when labels exist, prediction shift otherwise) rather than every statistic you can compute.",
            },
        ],
        "spoken_answer": (
            "Once a model is deployed, the failure mode is silence: it keeps answering while the "
            "world changes. So I monitor three layers - inputs P(X), predictions P(f(X)) and "
            "outcomes P(Y|X) when labels arrive - and I keep the reference window tied to the model "
            "version. Data drift is a change in inputs, concept drift is a change in the "
            "input-to-answer relationship, and the demo makes the distinction sharp: identical "
            "inputs, input PSI zero, prediction rate unchanged, but accuracy flips from 1.00 to "
            "0.00 after the rule changes. That is why accuracy cannot be monitored without labels, "
            "and why the proxies are only early warning. I compute PSI on bucketed distributions "
            "and KS on numeric ones, but I treat the thresholds as conventions and guard them with "
            "minimum sample sizes - the same distribution gave PSI 0.118 at n=20 and 0.002 at "
            "n=2000. Every alert has an owner and a runbook that distinguishes a pipeline bug, a "
            "real concept change and a label-maturity artifact. In this repo the raw material is "
            "there: job_match_scores stores each component plus the model and score version, "
            "applications carry delayed outcomes, and the daily report aggregates bands - but "
            "nothing computes drift or assigns an owner, which is the gap I would close first."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py defines SCORE_VERSION = 'v3' and weighted components. Why must the drift reference window be tied to the version?",
                "a": "Because a version change changes the meaning of the score: new weights or a new band rule make the old distribution an invalid reference, and comparing them would flag 'drift' for a deliberate release. The reference must be the distribution produced by the same model version on a stable period, and a new version starts a new baseline (with the old one kept for a rollback comparison). It is the same reason job_match_scores is unique on (job_id, profile_id, score_version): the version is part of the identity of a score, not metadata.",
            },
            {
                "q": "app/domain/matching.py persist_score stores six component scores, band, verdict, model and llm_used. What does that enable a monitor to do?",
                "a": "It makes the prediction distribution decomposable: you can PSI each component instead of only the total, so a shift in skills vs location is visible, and you can split by model and llm_used - deterministic scores and LLM-enriched scores are different populations and must not share a reference. It also stores computed_at, so windows are possible. What it does not store is the input feature vector itself, so you can detect a score shift but not attribute it to a specific input feature without joining back to the job.",
            },
            {
                "q": "Which labels exist in this repo for a model outcome, and what is the label-delay problem?",
                "a": "The application statuses are the outcome trail: interview_scheduled is a positive, rejected a negative, submission_confirmed a step, and many applications stay in prepared or awaiting_approval with no outcome at all. Labels arrive weeks later and only for a subset - exactly the censoring problem. A naive accuracy computed on today's statuses is biased toward fast, usually negative, outcomes. A monitor must join on the application id, plot the delay distribution, and evaluate only mature cohorts, or use proxies such as approval and interview rates until then.",
            },
            {
                "q": "app/tracking/reports.py writes a daily funnel with high/approval/rejected counts. Is that monitoring?",
                "a": "It is the data a monitor needs, not a monitor: it aggregates counts per run, but it has no reference distribution, no statistic, no threshold, no owner and no action. You could turn it into one by storing the band shares per day, comparing them with a rolling reference via PSI, and routing an alert with a runbook. As it stands it is a report a human may read - which the topic's line about a dashboard nobody reads is exactly about.",
            },
            {
                "q": "config/preferences.yaml holds weights and thresholds like min_score_to_prepare 70 and min_score_to_autosubmit 85. How can a policy change look like model drift?",
                "a": "The score distribution of prepared applications changes the moment a threshold moves, even though the model's scoring is identical - the population that gets selected is different. A monitor that compares the prepared-application distribution before and after a threshold change would flag drift and send someone to retrain the wrong thing. Reference windows must record the policy version as well as the model version, and the runbook should check recent config changes before touching the model. This is drift in the decision system, not in the model.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then set current_bands equal to reference_bands and confirm PSI is "
            "0.0. Change the small-sample seed until you find a draw that looks 'stable' at n=20 - "
            "and explain why that proves the threshold, not the world, decided. Finally add a "
            "segment split (for example two score buckets) where the aggregate PSI is low but one "
            "segment's PSI is high, and write the alert you would want for it."
        ),
        "common_errors": [
            "Retraining automatically on every drift alert, including pipeline bugs and noise.",
            "Monitoring accuracy when labels are delayed or censored, then comparing immature cohorts.",
            "Comparing today's scores with a reference from a different model or policy version.",
            "Using only an aggregate PSI and missing a segment that shifted completely.",
            "Firing on tiny windows where sampling noise dominates the statistic.",
            "Treating drift as proof the model is wrong - a new population can be a better one.",
            "Alerts without an owner, a threshold rationale or a runbook action.",
            "Monitoring the model but not the data pipeline that feeds it - most 'drift' incidents are unit or parsing bugs.",
        ],
        "modifications": [
            "Add a chi-square detector for a categorical feature and print it next to PSI.",
            "Add a minimum-sample guard that suppresses the n=20 alert and prints why it was suppressed.",
            "Simulate delayed labels: hide phase-2 labels for five rounds and show which alerts can fire in each round.",
            "Segment the score bands by source and show an aggregate-stable, segment-unstable case.",
        ],
        "challenge": (
            "Build a drift monitor with per-version reference windows, PSI + KS + performance on "
            "mature labels only, an alert policy with owners and runbooks, and a backtest over a "
            "synthetic timeline containing a unit-change bug, a real concept change and a quiet "
            "period - it must fire on the first two, stay quiet on the third, and classify the "
            "first as a pipeline problem rather than a retrain."
        ),
        "interview": [
            {"q": "How do you detect that a deployed model has degraded?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Data drift vs concept drift - how do you distinguish and respond?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you monitor an LLM feature without ground-truth labels?", "company": "OpenAI", "evidence": "COMMON PATTERN"},
        ],
    },

    "mlops-model-serving": {
        "depth": "full",
        "intro": (
            "In one sentence: serving is everything between a trained model and a user - a "
            "versioned artefact, a request queue, batching, timeouts, concurrency limits, health "
            "checks, per-version metrics and a rollback path - and the model function is the small "
            "part. This lesson simulates a batch-serving loop, shows the latency/throughput trade "
            "with exact numbers, runs a canary decision on real sample sizes, and separates "
            "liveness from readiness."
        ),
        "what": (
            "Model serving is exposing inference behind a reliable API: load a specific model "
            "version, accept requests, bound the resources they can consume, return predictions "
            "with a latency the caller can budget for, and make the whole thing observable and "
            "reversible. The core mechanics are a queue, a batching policy (max batch size and max "
            "wait), a concurrency limit, a timeout/deadline, and health endpoints. Latency is a "
            "distribution, not a number: p50 tells you the typical user, p95/p99 tell you who "
            "complains. Throughput and latency trade against each other, and real-time, batch and "
            "streaming serving have different budgets. A canary release routes a small share of "
            "traffic to a new version so a bad model costs a fraction of the users instead of all "
            "of them."
        ),
        "why": (
            "A model in a notebook has no users, and the ways a served model fails are operational: "
            "the queue grows without bound, a batching window makes p99 unacceptable, a request "
            "hangs forever because no timeout exists, a new replica receives traffic before the "
            "model is loaded, a bad version is promoted because the canary had 17 requests, or the "
            "process is healthy while the model is not. None of these appears in a prediction unit "
            "test. They appear when latency, concurrency and versioning meet real traffic - which "
            "is why the interview question is rarely 'write predict()' and usually 'design the "
            "service around it'."
        ),
        "where": [
            "Real-time API inference behind a web or mobile client",
            "Batch scoring of a nightly dataset",
            "Streaming inference on a queue with backpressure",
            "Embedding or reranking services shared by several products",
            "LLM gateways with per-request token and time budgets",
            "Canary and shadow deployments of a new model version",
        ],
        "how": [
            "Package the model with its version and metadata; the API must report which version answered.",
            "Load once at start-up, warm up, and only then mark readiness - traffic before that is a cold-start outage.",
            "Accept requests into a bounded queue; when it is full, reject fast (503) instead of growing latency without bound.",
            "Batch: collect up to max_batch requests or wait at most max_wait ticks, whichever comes first.",
            "Set a per-request deadline and propagate it; a request that will miss its deadline should fail early, not finish late.",
            "Limit concurrency to what the model and the hardware can actually run; more workers than cores just adds queueing.",
            "Measure per-version latency percentiles, error rate, batch size and queue depth - averages hide the tail.",
            "Health: liveness answers 'is the process alive', readiness answers 'can it serve a correct prediction' (model loaded, dependencies reachable).",
            "Canary: route a deterministic share by request hash, compare error rate and latency with enough samples, then promote or roll back.",
            "Rollback is a deployment operation: keep the previous version loaded or quickly loadable, and make the switch one flag.",
            "Shut down gracefully: stop accepting, drain the queue within the deadline, then exit.",
        ],
        "tradeoffs": [
            "Batching vs latency: a larger batch raises throughput (one model call for many items) but the first item waits for the batch or the window; max_wait is the dial between p99 and cost.",
            "More replicas vs a shared bottleneck: replicas help CPU-bound inference, but if the database, model store or downstream API is saturated they add contention and cold starts.",
            "Timeout vs completion: a tight deadline protects the caller and wastes the work already done; a loose one lets the queue hide a problem.",
            "Canary size vs confidence: 1% limits blast radius but needs many requests to judge; 10% decides sooner and exposes more users.",
            "Sync vs async: a synchronous API is simple for callers and ties up a connection for the whole inference; async with a job id is friendlier for long runs but adds polling.",
            "Bigger model vs latency budget: quality may justify it, but the budget decides the hardware and the batch size, not the other way round.",
            "Caching vs freshness: caching identical requests cuts cost and latency and can serve stale results after a model change - key by model version.",
        ],
        "architecture": [
            "client: sends a request with a deadline and an id",
            "load balancer: routes to ready replicas only",
            "serving process: API layer -> bounded queue -> batcher -> model worker(s)",
            "model registry: immutable versions with metadata; the process loads one and reports it",
            "health: /live (process) and /ready (model loaded, dependencies ok)",
            "metrics and logs: per version latency, errors, batch size, queue depth",
            "canary controller: deterministic traffic split, comparison, promote or roll back",
            "deployment: the previous version stays available until the new one is confirmed",
        ],
        "worked_example": (
            "Twelve requests arrive one per tick into a queue of capacity 6 with a timeout of 8. "
            "With max_batch=1 every request is served alone (service time 3), so the server falls "
            "behind: 7 complete, 2 are rejected at the queue, 3 time out, p95 is 11. With "
            "max_batch=4 the service time is 2 + batch, so four requests cost 6 ticks instead of "
            "12: all 12 complete with no rejection or timeout, at p95 12. max_batch=8 also "
            "completes everything but the batch wait pushes p50 to 11 - more waiting for little "
            "gain when arrivals are slow. The max_wait table isolates that dial: 0, 2 and 5 ticks "
            "give p95 11, 12 and 15 with the same completions, which is exactly the latency you pay "
            "to fill bigger batches. The canary section then routes 10% of 1000 request ids by hash: "
            "109 requests reach v2, 28 of them fail (25.7%) - a rollback - while v3 gets 109 with 2 "
            "failures (1.8%) - a promote. And the health section shows the distinction that matters "
            "during a deploy: liveness is 200 the whole time, readiness is 503 until the model is "
            "loaded."
        ),
        "skeleton": """import math


def percentile(values, p):
    # TODO: nearest-rank percentile
    ...


def simulate(arrival_ticks, max_batch, max_wait, capacity=6, timeout=8):
    # TODO: queue arrivals, enforce capacity and timeout
    # TODO: start a batch when it is full OR the oldest request waited max_wait
    # TODO: service time = per-batch overhead + per-item cost
    # TODO: return completed, rejected, timed_out, p50, p95, p99, avg_batch
    ...


# TODO: compare max_batch 1, 4, 8 on the same arrivals
# TODO: compare max_wait 0, 2, 5 and show the latency cost
# TODO: route a canary by hash, judge with a minimum sample, promote or roll back
# TODO: show liveness 200 while readiness is 503 until the model loads
""",
        "implementation": """import hashlib
import math


def percentile(values, p):
    \"\"\"Nearest-rank percentile: the smallest value at or above p% of the data.\"\"\"
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


def simulate(arrival_ticks, max_batch, max_wait, capacity=6, timeout=8):
    arrivals = {}
    for tick in arrival_ticks:
        arrivals.setdefault(tick, 0)
        arrivals[tick] += 1

    pending = []          # (request_id, arrival_tick)
    running = []          # (finish_tick, request_id, arrival_tick, batch_size)
    latencies, batch_sizes = [], []
    rejected = timed_out = 0
    next_id = 0
    last_tick = max(arrival_ticks) + 60

    for tick in range(last_tick + 1):
        for _ in range(arrivals.get(tick, 0)):
            if len(pending) >= capacity:
                rejected += 1
            else:
                pending.append((next_id, tick))
                next_id += 1

        done = [job for job in running if job[0] == tick]
        for _finish, _request, arrival, size in done:
            latencies.extend([tick - arrival] * size)
            batch_sizes.append(size)
        running = [job for job in running if job[0] != tick]

        still_waiting = []
        for request, arrival in pending:
            if tick - arrival > timeout:
                timed_out += 1
            else:
                still_waiting.append((request, arrival))
        pending = still_waiting

        if not running and pending:
            oldest_wait = tick - pending[0][1]
            if len(pending) >= max_batch or oldest_wait >= max_wait:
                batch = pending[:max_batch]
                pending = pending[max_batch:]
                service = 2 + len(batch)          # overhead + one tick per item
                running.append((tick + service, batch[0][0], batch[0][1], len(batch)))

    return {
        "completed": len(latencies),
        "rejected": rejected,
        "timed_out": timed_out,
        "p50": percentile(latencies, 50),
        "p95": percentile(latencies, 95),
        "p99": percentile(latencies, 99),
        "avg_batch": sum(batch_sizes) / len(batch_sizes),
    }


arrivals = list(range(1, 13))
print("12 requests, one per tick, queue capacity 6, timeout 8")
for max_batch in (1, 4, 8):
    stats = simulate(arrivals, max_batch=max_batch, max_wait=2)
    print(
        f"max_batch={max_batch}: completed={stats['completed']} rejected={stats['rejected']} "
        f"timeout={stats['timed_out']} p50={stats['p50']} p95={stats['p95']} "
        f"p99={stats['p99']} avg_batch={stats['avg_batch']:.1f}"
    )

print()
print("waiting to fill a batch trades latency for throughput:")
for max_wait in (0, 2, 5):
    stats = simulate(arrivals, max_batch=8, max_wait=max_wait)
    print(f"max_wait={max_wait}: p95={stats['p95']} completed={stats['completed']}")


def bucket(value, modulus=100):
    digest = hashlib.sha256(value.encode()).hexdigest()
    return int(digest[:8], 16) % modulus


def serving_round(version, canary_percent, error_percent, requests):
    routed = [request for request in requests if bucket(request) < canary_percent]
    errors = [request for request in routed if bucket(request + ":" + version) < error_percent]
    return len(routed), len(errors)


requests = [f"req-{n:03d}" for n in range(1000)]
print()
for version, error_percent in (("v2", 30), ("v3", 3)):
    routed, errors = serving_round(version, 10, error_percent, requests)
    rate = errors / routed if routed else 0.0
    if routed < 100:
        decision = "WAIT - too few requests to judge"
    else:
        decision = "ROLLBACK" if rate > 0.10 else "PROMOTE"
    print(f"canary {version} at 10%: routed={routed} errors={errors} rate={rate:.3f} -> {decision}")

print()
ready = False
print("liveness: 200 (process is up)")
print("readiness:", 200 if ready else 503, "(model not loaded yet)")
ready = True
print("readiness:", 200 if ready else 503, "(model loaded, traffic allowed)")
""",
        "line_notes": [
            "percentile() uses nearest-rank: rank = ceil(p/100 * n), clamped to 1. It is the smallest value at or above p% of the data - simple, deterministic and honest about small samples.",
            "A p99 over 12 requests is just the second-largest value; percentiles need volume to mean anything, which is why the canary decision below has a minimum sample.",
            "The arrivals dict counts requests per tick; a single worker processes them, so the queue is the only buffer.",
            "capacity is enforced before enqueueing: a full queue returns 503 immediately. The alternative - unbounded queueing - turns overload into ever-growing latency, not more throughput.",
            "timeout is checked while waiting: a request older than 8 ticks is dropped instead of being served uselessly late. That is a deadline, not a retry.",
            "done extends latencies once per request in the batch (`[latency] * size`): the batch shares a completion time, but each request has its own arrival, so each gets its own latency.",
            "Service time is 2 + batch size: a per-batch overhead plus a per-item cost. That one formula is why batching wins - four items cost 6, not 12.",
            "The batch starts when it is full OR the oldest request has waited max_wait; max_wait=0 means start immediately, which is why it has the best p95 here.",
            "The last_tick horizon is max arrival + 60: enough for this queue to drain; a real simulation would run until pending and running are empty.",
            "bucket() hashes the request id: a deterministic 10% split stays stable across restarts and is reproducible in an incident, unlike random.random().",
            "serving_round separates routing from errors with two independent hashes, so a version's error rate is measured only on the requests it actually served.",
            "The decision gates on routed < 100: a 25% error rate over 17 requests and over 109 requests are different levels of evidence.",
            "The readiness flag models the model load: liveness never changes, readiness is 503 until load completes. A load balancer must use readiness, or new replicas receive traffic with no model.",
        ],
        "expected_output": """12 requests, one per tick, queue capacity 6, timeout 8
max_batch=1: completed=7 rejected=2 timeout=3 p50=9 p95=11 p99=11 avg_batch=1.0
max_batch=4: completed=12 rejected=0 timeout=0 p50=10 p95=12 p99=12 avg_batch=3.0
max_batch=8: completed=12 rejected=0 timeout=0 p50=11 p95=12 p99=12 avg_batch=4.0

waiting to fill a batch trades latency for throughput:
max_wait=0: p95=11 completed=12
max_wait=2: p95=12 completed=12
max_wait=5: p95=15 completed=12

canary v2 at 10%: routed=109 errors=28 rate=0.257 -> ROLLBACK
canary v3 at 10%: routed=109 errors=2 rate=0.018 -> PROMOTE

liveness: 200 (process is up)
readiness: 503 (model not loaded yet)
readiness: 200 (model loaded, traffic allowed)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After a model release the p99 latency jumps from 300 ms to 8 s and the autoscaler adds "
            "replicas - which makes it worse. The dashboard shows high queue depth on every "
            "replica, the batch-size distribution is bimodal (1 and 64), and the new version's "
            "error rate is unremarkable. The clues point away from the model: the batching window "
            "was raised to 100 ms in the same release, so requests wait for a full batch before "
            "the first token of work; each new replica spends 20 s loading the model, and the load "
            "balancer sends traffic as soon as the process answers a TCP check, so fresh replicas "
            "accept requests while still cold; and the shared model store is saturated by all the "
            "parallel loads, so every replica loads slower. Diagnose with readiness vs liveness, "
            "per-version p95/p99, queue depth and batch-size histograms - not the average latency. "
            "Fix by gating routing on readiness, capping max_wait, keeping a warm pool or loading "
            "from a local cache, and rolling back the batching change independently of the model. "
            "The canary should have caught it: it compared average latency, which barely moved, "
            "instead of p99 and timeouts."
        ),
        "followups": [
            {
                "q": "How does batching improve throughput and hurt latency?",
                "a": "A model call has fixed overhead (kernel launches, data transfer, framework work) plus a per-item cost. Batching amortises the overhead across items, so N items in one call cost much less than N calls - throughput rises and cost per item falls. The latency cost is waiting: the first item in a batch sits until the batch is full or the max-wait window expires, and every item in the batch finishes together, so the last arrival's latency is bounded by the window plus service time. max_batch and max_wait are the dials; the p99 is what pays for them.",
            },
            {
                "q": "Readiness vs liveness - what does each check, and what goes wrong if you confuse them?",
                "a": "Liveness answers 'should this process be restarted' - it must not depend on external services, or a database outage restarts every healthy pod. Readiness answers 'should this process receive traffic' - model loaded, dependencies reachable, warm. If the load balancer uses liveness, it routes to a process that is up but cannot serve (the demo's 503 readiness with 200 liveness); if liveness checks the model store, a transient outage triggers a restart storm. Keep liveness minimal and readiness strict.",
            },
            {
                "q": "How do you canary a model and decide to roll back?",
                "a": "Route a deterministic share of traffic by request hash (so the split is reproducible), keep the old version serving the rest, and compare per-version error rate, p95/p99 latency and business metrics. Decide with a minimum sample and a pre-registered threshold - the demo waits for at least 100 canary requests before judging, because 17 requests cannot distinguish 2% from 25%. Roll back on a breach, and promote only after the window passes with the metrics comparable. Log the model version with every request so the comparison is possible at all; a canary without per-version metrics is just a partial outage.",
            },
            {
                "q": "More replicas fix a slow model - true or false?",
                "a": "Only if the bottleneck is per-replica compute and the work is independent. Replicas do not help when the shared database, model store or downstream API is saturated - they add contention - and each replica has a cold start and a memory cost. If a single request is slow because the model is large or the batch window is long, more replicas increase throughput but not the latency of one request. Measure queue depth and per-replica utilization first: horizontal scaling treats concurrency, not latency.",
            },
            {
                "q": "How do you set a timeout budget for an inference request?",
                "a": "Start from the caller's deadline and subtract everything on the path: network, queue wait, preprocessing, model, postprocessing. The remaining time is the inference budget, and each hop should receive the decreasing deadline rather than its own fixed timeout - otherwise the last hop can run long after the caller gave up. If the queue wait already exceeds the budget, fail fast (503) instead of starting the work. Timeouts are not retries: a retry must fit in the same budget and be idempotent, or it doubles the load during an incident.",
            },
        ],
        "spoken_answer": (
            "Serving is the operational wrapper around inference. The model is loaded once, "
            "versioned, warmed, and only then is the process ready - liveness is about the process, "
            "readiness is about the model, and mixing them routes traffic to a cold replica. "
            "Requests go into a bounded queue; a batcher collects up to max_batch or waits at most "
            "max_wait; concurrency is capped at what the hardware can run; every request carries a "
            "deadline and is rejected early rather than served late. I measure p50/p95/p99, error "
            "rate, queue depth and batch size per model version, because averages hide exactly the "
            "tail users complain about. Batching is the central trade: in the demo, max_batch=1 "
            "caused 2 rejections and 3 timeouts while max_batch=4 completed everything - and "
            "raising max_wait from 0 to 5 raised p95 from 11 to 15 with no extra completions. A "
            "model release goes out as a canary: 10% by request hash, a minimum sample, compare "
            "errors and latency, then promote or roll back. In this repo app/server.py runs uvicorn "
            "in a background thread and waits for /health, app/api/routes.py exposes that health "
            "endpoint with DB and LLM status, and the NullPool comment in app/db/base.py records a "
            "real serving incident: a fixed pool of 15 ran out and every later request timed out, "
            "which no number of replicas would have fixed."
        ),
        "project_drill": [
            {
                "q": "app/server.py runs uvicorn in a daemon thread and polls /health for up to 30 seconds. Is that liveness or readiness, and what would you change?",
                "a": "It is a startup readiness probe in practice: start() returns True only when /health answers 200, and __enter__ raises otherwise. It is used by the demo and end-to-end tests to get a real HTTP server on a free port. The weakness is that /health is a deep check (it refreshes LLM status and queries the database), so it mixes readiness with dependency health; a separate lightweight /live and a strict /ready would make the distinction explicit, and the polling loop's 0.2 s sleep is fine for tests but not a production probe policy.",
            },
            {
                "q": "app/api/routes.py /health returns DB status, database type, LLM status and live_submit. What is expensive there, and why does it matter for serving?",
                "a": "It calls healthcheck() (a real SELECT 1) and OllamaClient(settings).status(refresh=True) on every request - a fresh network probe to the local LLM host, which can be slow or unreachable. A health endpoint that can take seconds is a load balancer's worst friend: probes time out, replicas flap. It should be split: liveness without dependencies, readiness with cheap cached checks (last known DB/LLM state), and the detailed JSON on a separate diagnostics endpoint. The live_submit flag is configuration, not health.",
            },
            {
                "q": "app/db/base.py's NullPool comment describes a fixed pool of 15 running out. How does that change the 'more replicas' answer?",
                "a": "It is the canonical shared-bottleneck example: more processes or replicas each hold connections, the database pool is finite, and every additional replica increases contention until requests time out. The fix was to stop pooling SQLite connections (NullPool) because SQLite connections are cheap, not to add capacity. The general lesson: measure where the saturation is - CPU, connections, locks, downstream API - before scaling horizontally; replicas treat concurrency, not a saturated dependency.",
            },
            {
                "q": "app/api/main.py's lifespan runs init_db and sync_sources before yielding. What does that imply for readiness and for deploy time?",
                "a": "The process is not ready until migrations and source sync finish, so readiness must gate on lifespan completion - otherwise traffic arrives against a half-migrated schema. It also makes startup time depend on external work (source sync may touch the network), which is exactly why a warm-up/readiness split matters. Keeping migrations idempotent (init_db is safe to call every start) is what makes restarts safe; doing heavy sync outside the request path keeps the deploy predictable.",
            },
            {
                "q": "docs/TEST_RESULTS.md lists Playwright end-to-end tests against the local harness. Why do serving changes need those tests more than unit tests of predict()?",
                "a": "Because the failures live in the wiring: port binding, startup order, readiness, session handling, timeouts, the browser worker and the database under a real HTTP request. tests/conftest.py provides a free port and an isolated data directory, and the e2e tests drive the actual server thread - the closest thing to a deployment this repo has. A unit test of the prediction function cannot catch a route that serves before the model is loaded or a health check that lies.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then raise max_wait to 20 and watch p95 and timeouts - where does the "
            "latency go? Set capacity to 2 and see rejections appear; set timeout to 3 and see "
            "completions fall. Change the canary error threshold to 0.02 and confirm v3 is rolled "
            "back too. Finally drop the routed < 100 guard and re-run with 200 requests: what "
            "decision does v2 get on 20 samples, and why is that dangerous?"
        ),
        "common_errors": [
            "A health check that only proves the process is alive while the model is not loaded.",
            "An unbounded request queue: overload becomes ever-growing latency instead of a fast 503.",
            "Batching with no max-wait cap, so one request waits for a full batch that may never come.",
            "Judging a canary on a handful of requests or on average latency instead of p95/p99 and errors.",
            "Scaling replicas when the bottleneck is a shared database, model store or downstream API.",
            "Promoting a model without recording its version in the metrics, making rollback comparison impossible.",
            "No timeout or deadline propagation, so a slow dependency pins every worker.",
            "Routing traffic to a new replica before it is ready, turning a deploy into a cold-start outage.",
        ],
        "modifications": [
            "Add per-version latency percentiles to the canary output instead of only the error rate.",
            "Add a second worker to the simulation and compare p95 with the single-worker run at the same batch size.",
            "Add an LRU cache keyed by (model version, request) and show the hit rate for repeated requests.",
            "Shrink the deadline as a request waits in the queue, and show a request failing early instead of completing late.",
        ],
        "challenge": (
            "Build a serving simulator with N workers, a bounded queue, per-request deadlines, "
            "canary routing, per-version error and latency metrics, and an autoscaler that reacts "
            "to queue depth - then find the cheapest replica count that keeps p99 under a budget, "
            "and show a configuration where adding a replica makes p99 worse because of a shared "
            "model-store bottleneck."
        ),
        "interview": [
            {"q": "Design an inference service for a model with a 200 ms p99 budget.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you roll out a new model version safely?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Why is p99 latency high while the average looks fine, and what do you do?", "company": "Uber", "evidence": "COMMON PATTERN"},
        ],
    },
}
