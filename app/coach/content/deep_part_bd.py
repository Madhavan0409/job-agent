"""Deep-topic batch BD: data-engineering blueprints for orchestration and governance.

Hand-written lessons for the last data-engineering topics that had no deep
blueprint. Each entry follows the schema in ``deep_topics``: prose, runnable
code and the exact output that code produces. The code is standard library
only and simulates the systems it teaches; nothing here touches the network
or the filesystem.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "de-orchestration": {
        "depth": "full",
        "intro": (
            "In one sentence: an orchestrator is the control plane of a data platform - it decides what runs, "
            "in what order, with what retries, and what happens when a step fails - while the heavy compute stays "
            "in the tasks it coordinates. This topic covers the DAG model, retry and dead-letter policy, "
            "idempotency and watermarks, the trade-offs, working code, a real 'the retry duplicated a day' bug and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "Orchestration is the coordination layer around data work: a directed acyclic graph of tasks with "
            "dependencies, a scheduler that starts a run (time, event or manual), a state machine per task "
            "(queued, running, succeeded, failed, skipped, retried) and a record of every run with logs, metrics and "
            "alerts. It also owns backfills (re-running history through the same code path), SLAs and the "
            "dead-letter path. Airflow, Dagster and Prefect are different models for the same job: define the "
            "graph, schedule it, observe it, retry it."
        ),
        "why": (
            "Without it, cron lines multiply, dependencies live in people's heads, a failed step leaves half the "
            "warehouse updated, and nobody can answer 'did yesterday's load finish?'. A real orchestrator gives one "
            "place where the order is explicit, retries are bounded, a failure stops only the dependent branch, and "
            "every run leaves a record. The deeper reason: retries and backfills are only safe if tasks are "
            "idempotent, so orchestration forces the team to define the replay contract instead of discovering it "
            "at 3 a.m."
        ),
        "where": [
            "Nightly warehouse and lakehouse loads",
            "Machine-learning feature pipelines",
            "Cross-system sync: CRM -> warehouse -> dashboard",
            "Backfills after a metric bug",
            "Data-quality gates between stages",
            "This repo's scheduled daily job-agent run",
        ],
        "how": [
            "Declare tasks and dependencies as a DAG - data, not a script with sleeps.",
            "Give each task an idempotency key or watermark so a retry writes the same result.",
            "Set a retry policy per task: attempts, delay/backoff, and which errors are retryable.",
            "Isolate failure: one task fails, its downstream is skipped, independent branches continue.",
            "Route exhausted tasks to a dead-letter queue with the payload, error and run id.",
            "Alert on failure and on SLA breach, and record metrics per run.",
            "Backfill through the same parameterised code path, bounded by date window, verified by counts.",
            "Keep heavy compute out: the orchestrator starts work, it should not do it.",
        ],
        "tradeoffs": [
            "Retries hide transient failures but multiply side effects if the task is not idempotent; more attempts is not more reliability.",
            "One monolithic DAG is easy to see but couples unrelated pipelines; many small DAGs decouple but fragment ownership.",
            "Short retry delays recover quickly but hammer a struggling dependency; exponential backoff is slower to recover but protects both sides.",
            "Schedules are simple and predictable; event triggers are timely but can stampede on replay.",
            "Orchestrator-managed compute gives locality but scales badly; external compute (Spark, dbt) scales but adds another system to observe.",
            "Backfills are just runs - cheap to start, expensive to finish: cost, downstream invalidation and late data need guardrails.",
        ],
        "architecture": [
            "scheduler: time/event trigger -> run record (run id, params, status)",
            "DAG definition: tasks, dependencies, retry policy, resources",
            "executor/worker: runs one task, captures logs and exit state",
            "metadata store: run history, task instances, attempts, durations",
            "dead-letter queue: payload + error + run id for exhausted tasks",
            "observability: metrics, SLA checks, alerts",
            "backfill controller: date-window parameters fed through the same DAG",
        ],
        "worked_example": (
            "Five tasks: extract first; then validate -> load -> report on one branch and archive on another. "
            "validate fails once and succeeds on its second attempt. load fails both attempts, so it is "
            "dead-lettered and report is skipped - while archive, which depends only on extract, still runs. "
            "Then the same day's two-event batch is loaded twice: the first load writes two rows and advances the "
            "watermark, the replay writes zero, and the next day writes one. The naive loader without a watermark "
            "writes four rows for two real events."
        ),
        "skeleton": '''TASKS = {
    "extract": {"deps": (), "max_attempts": 1},
    "validate": {"deps": ("extract",), "max_attempts": 2},
    "load": {"deps": ("validate",), "max_attempts": 2},
    "report": {"deps": ("load",), "max_attempts": 1},
    "archive": {"deps": ("extract",), "max_attempts": 1},
}


def run_dag(plan):
    # TODO: a task is ready only when all its dependencies succeeded
    # TODO: retry up to max_attempts, then mark failed and dead-letter it
    # TODO: skip downstream of a failed task but keep other branches running
    ...


# TODO: print the log, the final status and the alert
# TODO: load the same day twice through a watermark and through a naive loader
''',
        "implementation": '''TASKS = {
    "extract": {"deps": (), "max_attempts": 1},
    "validate": {"deps": ("extract",), "max_attempts": 2},
    "load": {"deps": ("validate",), "max_attempts": 2},
    "report": {"deps": ("load",), "max_attempts": 1},
    "archive": {"deps": ("extract",), "max_attempts": 1},
}
FAIL_PLAN = {"validate": {1}, "load": {1, 2}}


def run_dag(plan):
    status, attempts, log, dead_letter = {}, {}, [], []
    while len(status) < len(TASKS):
        progressed = False
        for name, spec in TASKS.items():
            if name in status:
                continue
            deps = spec["deps"]
            if any(status.get(dep) == "failed" for dep in deps):
                status[name] = "skipped"
                log.append(f"{name}: skipped (upstream failed)")
                progressed = True
                continue
            if not all(status.get(dep) == "ok" for dep in deps):
                continue
            attempts[name] = attempts.get(name, 0) + 1
            progressed = True
            if attempts[name] in plan.get(name, set()):
                log.append(f"{name}: attempt {attempts[name]} failed")
                if attempts[name] >= spec["max_attempts"]:
                    status[name] = "failed"
                    dead_letter.append(name)
                    log.append(f"{name}: dead letter after {spec['max_attempts']} attempts")
            else:
                status[name] = "ok"
                log.append(f"{name}: attempt {attempts[name]} ok")
        if not progressed:
            break
    return status, log, dead_letter


status, log, dead_letter = run_dag(FAIL_PLAN)
for line in log:
    print(line)
print("status:", " ".join(f"{name}={status[name]}" for name in TASKS))
print("dead letter:", dead_letter)
if dead_letter:
    print("alert: run finished with failures ->", ", ".join(dead_letter))

print("--- idempotent replay ---")
loaded, watermark = [], None


def load_day(day, records):
    global watermark
    if watermark is not None and day <= watermark:
        return 0
    fresh = [record for record in records if record["day"] == day]
    loaded.extend(fresh)
    watermark = day
    return len(fresh)


batch = [{"day": "2026-12-20", "id": 1}, {"day": "2026-12-20", "id": 2}]
print("load 2026-12-20:", load_day("2026-12-20", batch), "rows:", len(loaded))
print("replay 2026-12-20:", load_day("2026-12-20", batch), "rows:", len(loaded))
print("load 2026-12-21:", load_day("2026-12-21", [{"day": "2026-12-21", "id": 3}]), "rows:", len(loaded))

print("--- without the watermark ---")
naive = []


def load_naive(day, records):
    naive.extend(record for record in records if record["day"] == day)


load_naive("2026-12-20", batch)
load_naive("2026-12-20", batch)
print("naive rows after replay:", len(naive))''',
        "line_notes": [
            "TASKS declares the DAG as data: dependencies and a retry budget per task.",
            "FAIL_PLAN is the injected failure schedule: which attempt numbers fail, so the demo is deterministic.",
            "run_dag tracks four things: status per task, attempts, the human-readable log and the dead letter.",
            "A task is skipped only when a dependency failed - not when it merely has not run yet.",
            "Ready means every dependency succeeded: `all(... == 'ok')` is the gate.",
            "The attempt counter is bounded by max_attempts; after that the task moves to the dead letter.",
            "The status line iterates TASKS, not the status dict, so the report order is stable.",
            "load_day checks the watermark before writing: a day at or below it is a no-op.",
            "load_naive has no watermark, so replaying the same day doubles the rows.",
        ],
        "expected_output": """extract: attempt 1 ok
validate: attempt 1 failed
archive: attempt 1 ok
validate: attempt 2 ok
load: attempt 1 failed
load: attempt 2 failed
load: dead letter after 2 attempts
report: skipped (upstream failed)
status: extract=ok validate=ok load=failed report=skipped archive=ok
dead letter: ['load']
alert: run finished with failures -> load
--- idempotent replay ---
load 2026-12-20: 2 rows: 2
replay 2026-12-20: 0 rows: 2
load 2026-12-21: 1 rows: 3
--- without the watermark ---
naive rows after replay: 4""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The nightly job ran twice and the daily revenue table shows double yesterday's numbers. Diagnose by "
            "reading the run history first: two runs with the same date window, one retried after a timeout. Then "
            "look at the write: an INSERT with no key, or an overwrite keyed on the wrong partition. Do not 'fix' "
            "it by deleting rows by hand and re-running - fix the write: MERGE on (day, id) or a partition "
            "overwrite, and add a watermark so a replay refuses work already done. Verify with the invariant "
            "row_count(day) == source_count(day), and replay the same day twice on purpose in a test. Also check "
            "the retry policy: a validation error should never have been retried. Prevent it with an idempotency "
            "test in CI and a dead-letter path, so a failed run is visible instead of being blindly re-run."
        ),
        "followups": [
            {
                "q": "Why not just cron?",
                "a": "Cron schedules but knows nothing about dependencies, retries, state or history. Once one job depends on another, or a failure needs only the failed part re-run, you need a DAG and a run record. Cron is fine for one independent script; it becomes an unmaintainable web of lines as soon as the pipeline has a shape.",
            },
            {
                "q": "How do you make a retried task safe?",
                "a": "Idempotency: a stable key plus upsert/merge, or a partition overwrite, or dedupe on event id - plus a watermark so the task can refuse work it already did. Then a retry is a no-op or a same-result write. Test it by running the task twice and comparing, not by reasoning about it.",
            },
            {
                "q": "What belongs in the dead-letter queue?",
                "a": "The failed task instance, its parameters, the error and traceback, the run id, and enough input to replay it. It is a work queue for a human or an automated re-drive, not a log: if you cannot replay from it, it is just a sad message.",
            },
            {
                "q": "How do you backfill without clobbering corrections?",
                "a": "Parameterise the date window, write to the same partitions as the normal run, and respect late-arriving data and manual corrections (or route corrections to a separate table). Run in chunks, verify counts and spot-check after each one, and coordinate downstream: invalidate or recompute dependent models instead of leaving them stale.",
            },
            {
                "q": "How do you catch an SLA breach before the user does?",
                "a": "Record per-run start/finish and per-task durations, set the SLA on pipeline completion (not only on failure), and alert early when the critical path is behind. Mark the run late in the dashboard. A failed run is loud; a slow run is the one that surprises you.",
            },
        ],
        "spoken_answer": (
            "Orchestration is the control plane of a data platform: a DAG of tasks, a scheduler, a per-task state "
            "machine and a record of every run. It matters because retries and backfills are only safe when tasks "
            "are idempotent - so the orchestrator is where the replay contract becomes explicit. In practice I "
            "declare dependencies as data, give each task a retry budget and a watermark or upsert key, skip "
            "downstream of a failure while independent branches continue, and send exhausted tasks to a dead "
            "letter with enough context to replay. I alert on failures and SLA breaches, and I backfill through "
            "the same parameterised code path, verified by counts. Heavy compute stays out of the orchestrator. "
            "In this repo the daily pipeline is the run record, the per-job savepoint is failure isolation, and "
            "the Windows scheduled task is only the trigger."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py's run_daily writes an AgentRun row with status running, then completed or failed with the error. Why is that run record part of orchestration, not just logging?",
                "a": "It is the state machine for one run: the dashboard's Runs view can answer what ran, with which options, how long it took and what failed, and the failed state is persisted before the exception is re-raised. Logs are prose; the run row is queryable state that a retry or a human decision can be based on.",
            },
            {
                "q": "app/pipeline.py wraps each job preparation in `with session.begin_nested()` and catches the exception outside it. What does the savepoint buy?",
                "a": "Per-job atomicity inside the run: a failed job rolls back its own partial writes - application, materials, approvals - without losing the jobs prepared before it, and the run continues. The comment says it: one job must not kill the run. A single transaction would lose everything; no transaction would leave half-written applications.",
            },
            {
                "q": "app/pipeline.py calls run_matching with commit_every=100. Why does an orchestrated batch commit mid-step?",
                "a": "On SQLite one write transaction holds the write lock, so scoring thousands of jobs in one transaction blocks dashboard approvals with 'database is locked'. Batched commits release the lock, trading a little atomicity - a crash can leave a partially scored batch - for concurrency. That is safe here because scoring is idempotent per job and the next run rescores.",
            },
            {
                "q": "scripts/install_schedule.ps1 registers the Windows task with -StartWhenAvailable and a 2-hour execution limit. Why those settings?",
                "a": "StartWhenAvailable catches up after sleep or shutdown - docs/SCHEDULING.md notes that if the laptop is off for days the task runs once when it next starts, rather than replaying every missed day - and the 2-hour limit kills a hung run instead of leaving it holding locks forever. The trigger is the scheduler; the DAG is still the pipeline.",
            },
            {
                "q": "app/db/base.py's init_db is safe to call on every start: it records applied migrations in schema_migrations and only adds columns that are missing. Why does idempotent setup matter in an orchestrated system?",
                "a": "Because the startup task, the scheduled run and a manual run may all execute it repeatedly; a non-idempotent migration would fail the second time or duplicate work. The same property that makes a task retryable makes a migration repeatable, and the schema_migrations table is the watermark that proves what already ran.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change FAIL_PLAN so load succeeds on attempt 2 and predict the log and "
            "the status line before running. Finally give load a third attempt and explain why the dead letter "
            "still matters even when retries usually succeed."
        ),
        "common_errors": [
            "Retrying a non-idempotent task and duplicating data.",
            "Treating 'the DAG finished' as success without checking task states.",
            "Putting heavy compute inside the orchestrator.",
            "No dead-letter path: a failed task is lost or blindly re-run.",
            "Alerting on every retry instead of on exhausted retries and SLA breaches.",
            "Backfilling by editing the schedule instead of parameterising the window.",
        ],
        "modifications": [
            "Add a retry delay (attempt -> seconds) and print the backoff schedule.",
            "Replace the watermark with an upsert dict and compare the replay behaviour.",
            "Add a diamond: two tasks that both feed a third, and check the order.",
            "Mark validate's error as non-retryable and confirm it goes straight to the dead letter.",
        ],
        "challenge": (
            "Design the orchestration contract for this repo's daily run: which steps are tasks, which are "
            "idempotent, the retry policy per task, what goes to a dead letter and which alert fires when. Then "
            "implement a mini runner that proves a re-run of the same day does not duplicate applications."
        ),
        "interview": [
            {"q": "How do you make an Airflow retry safe?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Design a backfill for a year of data.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When is cron enough?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-governance": {
        "depth": "full",
        "intro": (
            "In one sentence: governance is privacy engineering - classify the data, grant the least access it "
            "needs, mask it outside production, delete it on a schedule, and keep an audit trail that proves all "
            "of it. This topic covers classification, role and column policies, masking, retention, the "
            "trade-offs, working code over a customer table, a real leak through a 'safe' export and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "Data governance is the set of controls over who can see and do what with data, how long it is kept, "
            "and how that is proven. Concretely: a classification of each column (public, internal, PII, "
            "sensitive/regulated), a policy mapping roles to classes, enforcement at the query layer (column "
            "masks, row filters) rather than in dashboards, masking in non-production, retention and deletion "
            "rules including legal hold, consent tracking, and access logs. Policy documents matter only where "
            "they change behaviour."
        ),
        "why": (
            "A leaked email or card number cannot be un-leaked, and the legal exposure sits with the person or "
            "company that held the data. Least privilege limits the blast radius of a compromised account or a "
            "careless export; masking lets developers debug with realistic shapes without real values; retention "
            "limits how much there is to lose; audit answers 'who saw this' after an incident. The spreadsheet "
            "version of governance - a document nobody enforces - fails exactly when it matters."
        ),
        "where": [
            "Customer tables that hold PII",
            "Analytics warehouses where analysts need aggregates, not raw identifiers",
            "Non-production copies used for debugging",
            "User-requested deletion and consent workflows",
            "Regulated data: payments, health, identity documents",
            "Logs, screenshots and generated documents",
            "This repo, which handles a real person's CV, contact details and applications",
        ],
        "how": [
            "Inventory columns, classify them - public, internal, PII, sensitive - and record an owner.",
            "Map roles to classes; default deny for sensitive classes.",
            "Enforce at the data layer: column masks, row-level filters, views - not by asking dashboards to hide columns.",
            "Mask in non-production, keeping format but dropping identity; keep raw values only where a role needs them.",
            "Define retention per dataset, delete on schedule, and exempt legal holds explicitly.",
            "Log access decisions, grants and denials, so you can reconstruct who read what.",
            "Treat consent and deletion requests as workflows with an audit trail.",
            "Test the policy like code: a denied role must get nothing, a masked field must never contain the raw value.",
        ],
        "tradeoffs": [
            "Usability vs least privilege: too tight and analysts export data around you; too loose and the policy is decoration.",
            "Masking vs debugging: format-preserving masks keep tests realistic; aggressive masks break them.",
            "A central policy engine gives consistency; local checks give ownership and lower latency.",
            "Retention vs reproducibility: deleting old data is cheaper and safer, but kills backfills and model audits.",
            "Encryption at rest protects a stolen disk, not a leaked export.",
            "Legal hold vs deletion: holds override retention for a reason, but need an owner and an expiry.",
            "Column masks answer 'can I see this field'; row filters answer 'can I see this person' - you usually need both.",
        ],
        "architecture": [
            "data catalog: column, class, owner, retention, consent tag",
            "policy store: role -> class -> allow/deny plus a mask function",
            "enforcement point: query layer, views, masks and row filters",
            "environment policy: production raw for authorised roles, non-production masked",
            "retention jobs: purge by age, skip legal hold",
            "audit log: who, which column, grant or deny, when",
            "request workflow: access request, deletion/consent request",
        ],
        "worked_example": (
            "A customer row has order_id (public), email and phone (PII), card_number (sensitive). The analyst "
            "sees only order_id in both environments. The engineer sees email and phone raw in production, but "
            "a***@example.com and ***-***-3210 in dev - same shape, no identity. card_number is denied to everyone "
            "because its class has no grants. Eight column decisions were denials. Retention then purges the "
            "82-day-old record, keeps the 12-day-old one, and keeps the September record because a legal hold "
            "overrides the age rule."
        ),
        "skeleton": '''COLUMNS = [
    {"name": "order_id", "class": "public"},
    {"name": "email", "class": "pii"},
    {"name": "phone", "class": "pii"},
    {"name": "card_number", "class": "sensitive"},
]
POLICY = {"public": {"analyst", "engineer"}, "pii": {"engineer"}, "sensitive": set()}


def can_access(role, column):
    # TODO: default deny for a class with no grant
    ...


def mask(value, classification):
    # TODO: keep the format, drop the identity
    ...


def project(role, row, production=True):
    # TODO: drop denied columns, mask outside production, audit every decision
    ...


# TODO: retention: purge older than 30 days unless a legal hold is set
''',
        "implementation": '''from datetime import date

COLUMNS = [
    {"name": "order_id", "class": "public"},
    {"name": "email", "class": "pii"},
    {"name": "phone", "class": "pii"},
    {"name": "card_number", "class": "sensitive"},
]
POLICY = {
    "public": {"analyst", "engineer"},
    "pii": {"engineer"},
    "sensitive": set(),
}
ROW = {
    "order_id": 7,
    "email": "asha@example.com",
    "phone": "9876543210",
    "card_number": "4111111111111111",
}
AUDIT = []


def can_access(role, column):
    return role in POLICY[column["class"]]


def mask(value, classification):
    if classification == "pii" and "@" in value:
        local, domain = value.split("@", 1)
        return f"{local[0]}***@{domain}"
    if classification == "pii":
        return "***-***-" + value[-4:]
    if classification == "sensitive":
        return "*" * (len(value) - 4) + value[-4:]
    return value


def project(role, row, production=True):
    out = {}
    for column in COLUMNS:
        allowed = can_access(role, column)
        AUDIT.append((role, column["name"], "grant" if allowed else "deny"))
        if not allowed:
            continue
        value = row[column["name"]]
        out[column["name"]] = value if production else mask(value, column["class"])
    return out


print("analyst prod :", project("analyst", ROW))
print("analyst dev  :", project("analyst", ROW, production=False))
print("engineer prod:", project("engineer", ROW))
print("engineer dev :", project("engineer", ROW, production=False))
print("audit denies:", sum(1 for entry in AUDIT if entry[2] == "deny"))

TODAY = date(2026, 12, 22)
RETENTION_DAYS = 30
RECORDS = [
    {"id": 1, "created": date(2026, 10, 1), "hold": False},
    {"id": 2, "created": date(2026, 12, 10), "hold": False},
    {"id": 3, "created": date(2026, 9, 1), "hold": True},
]


def retention(records, today=TODAY, days=RETENTION_DAYS):
    keep, purge = [], []
    for record in records:
        age = (today - record["created"]).days
        if record["hold"]:
            keep.append((record["id"], "legal hold"))
        elif age > days:
            purge.append((record["id"], age))
        else:
            keep.append((record["id"], age))
    return keep, purge


keep, purge = retention(RECORDS)
print("keep:", keep)
print("purge:", purge)''',
        "line_notes": [
            "COLUMNS is the classification inventory: the class belongs to the column, not the table.",
            "POLICY maps each class to the roles allowed; the empty set for sensitive means default deny.",
            "can_access is the single decision function - every path that reads data should call it.",
            "mask keeps the format: first initial plus domain for email, last four digits for phone and card.",
            "project audits the decision before skipping, so a denial is recorded as a fact.",
            "A denied column is never put in the output dict: absent, not merely hidden in a template.",
            "The production flag changes the value, not the policy: the same role sees raw or masked.",
            "retention checks the legal hold before the age rule.",
            "The hold reason is returned with the kept id so the exception is visible.",
        ],
        "expected_output": """analyst prod : {'order_id': 7}
analyst dev  : {'order_id': 7}
engineer prod: {'order_id': 7, 'email': 'asha@example.com', 'phone': '9876543210'}
engineer dev : {'order_id': 7, 'email': 'a***@example.com', 'phone': '***-***-3210'}
audit denies: 8
keep: [(2, 12), (3, 'legal hold')]
purge: [(1, 82)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An analyst downloaded a CSV of production users to debug a report, and the file had plain emails. "
            "Diagnose: the export path bypassed the projection layer - probably a raw SELECT * or a pandas read "
            "of the table - so the column mask never applied. Do not quietly delete the file; find every copy "
            "(downloads, shared drive, mail), revoke access and log the incident. Then fix the class of bug: "
            "exports must go through the same view or projection, add a test that a denied role's export "
            "contains no raw PII, and prefer masked dev data for debugging. Check whether the file sat in a "
            "synced folder and how long it was there. Prevention is one enforcement point plus a canary value "
            "that a leak scan can detect."
        ),
        "followups": [
            {
                "q": "Why enforce in the data layer rather than the dashboard?",
                "a": "Because every dashboard, notebook, CSV export and ad-hoc query is another client; hiding a column in one UI leaves the table open everywhere else. A view or mask at the data layer is one policy with one implementation, and a bypass requires changing the database rather than forgetting a flag.",
            },
            {
                "q": "What is the difference between masking and encryption?",
                "a": "Masking is an irreversible transformation for display: the original value is not needed back. Encryption is reversible with a key: the data must be recoverable, so the key becomes the thing to protect. Masking shrinks the value of the data to an attacker; encryption moves the risk to key management - it does not remove the plaintext's existence.",
            },
            {
                "q": "How do you handle a deletion request when you also need history?",
                "a": "Separate the person from the events: delete or tokenise the identifying fields and keep the fact rows, or keep them in a restricted archive with an expiry. If the law requires deletion, a legal hold is the only exception, and it needs a recorded reason. The audit trail records the request and the action, never the deleted data.",
            },
            {
                "q": "Why is default-deny important for sensitive data?",
                "a": "Because grants are deliberate and mistakes are silent. If the default is allow, a new column inherits access the day it is added; with deny, a class without an explicit grant is unreadable, so the failure is loud (someone asks) instead of quiet (nobody notices).",
            },
            {
                "q": "How do you test governance controls?",
                "a": "Like any policy: a table of role x column x environment with expected allow/mask/deny, run against the enforcement point; a canary row with a unique fake email that a leak scan searches for; a retention test with a held and an expired record; and an audit assertion that a denied access still produced a log entry.",
            },
        ],
        "spoken_answer": (
            "Governance is privacy engineering, not a spreadsheet. I start from a classification of every column "
            "- public, PII, sensitive - and a policy mapping roles to classes with default deny for the sensitive "
            "ones. The policy is enforced at the data layer with column masks and row filters, because every "
            "dashboard and notebook is another client. Non-production gets format-preserving masks so developers "
            "can debug without real identities; production returns raw values only to roles that need them. "
            "Retention deletes by age but respects an explicit legal hold, and every access decision, including "
            "denials, is audited. I test the controls like code: an expected matrix per role, a canary value for "
            "leak detection, and held versus expired records. In this repo the same thinking shows up in the "
            "gitignore for personal data, the fail-closed remote guard and the two-key live-submit policy."
        ),
        "project_drill": [
            {
                "q": ".gitignore ignores .env, google_oauth_token.json, config/profile.local.yaml, *.db and the documents/logs/screenshots/cookies/browser directories, and it ignores *.pdf/*.docx as 'Generated artefacts that may contain personal data' while keeping docs/screenshots/*.png. Why is a gitignore line a governance control?",
                "a": "Because the first copy that escapes is usually a commit: a runtime database or a generated resume in Git is permanent history, often pushed to a remote. Ignoring the data directory and generated documents keeps personal data out of the repo, and the explicit !docs/screenshots/*.png keeps the reviewed marketing images while excluding everything else - default deny applied to files.",
            },
            {
                "q": "app/api/main.py's access_guard rejects non-loopback clients unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN is set, and even then compares with secrets.compare_digest. Why fail closed instead of just binding localhost?",
                "a": "Binding is a network decision; the middleware is an explicit policy that also covers proxies and test clients. A missing token returns 403 instead of 'open', and compare_digest avoids timing leaks on the secret. The cookie is httponly and samesite=lax because the dashboard can read documents and approve applications - the code treats it like a password manager.",
            },
            {
                "q": "app/config.py's _default_data_dir puts runtime data under %LOCALAPPDATA% 'out of Git and OneDrive', and live_submit_effective() requires both the env flag and the YAML switch. What do these two have in common?",
                "a": "Both are defence in depth: the data-directory choice reduces accidental sync and exposure of personal data, and live submission needs two independent keys plus an allow-list, so one mistaken setting cannot submit applications. Governance works the same way - overlapping controls, each cheap, none sufficient alone.",
            },
            {
                "q": "app/apply/policy.py defaults to manual-only and requires policy=automated, live config, an authorised domain, eligibility, verification, score >= threshold and known truthful answers before can_submit. Which of these is a governance control rather than a matching rule?",
                "a": "All of them are policy gates, not relevance: a high score alone never authorises submission. docs/SECURITY.md lists the always-human questions - CTC, relocation, criminal record, gender/disability/veteran status, CAPTCHA/OTP/login - that become approvals rather than guesses. That is consent and legal sensitivity encoded as a blocking gate.",
            },
            {
                "q": "docs/SECURITY.md says there is no encryption at rest, recommends BitLocker for a shared laptop, states retention is manual, and says application_logs excludes passwords, cookies, auth headers, OTPs and full page HTML while screenshots can contain personal data. Why be explicit about what the logs do not contain?",
                "a": "Because logs are the most-copied artefact - debugging, support, alerting - so secret material in them spreads. The same document is honest about what is not solved: no encryption at rest, manual retention, sensitive screenshots. That honesty is how a governance document stays trustworthy: claims you can verify, gaps you can act on.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then grant the analyst the PII class and confirm both the projection and "
            "the deny count change. Finally add a second customer row and a row-level filter so an analyst sees "
            "only one tenant, and explain why a column mask alone cannot express that rule."
        ),
        "common_errors": [
            "Hiding a column in the UI while the table stays readable.",
            "Treating governance as a document instead of an enforced policy.",
            "Masking in production but copying raw data to dev 'for realistic tests'.",
            "Default-allow for new columns, so every addition inherits access.",
            "Deleting old data without a legal-hold check, or keeping it forever 'just in case'.",
            "Logging the sensitive value in the error message that was supposed to protect it.",
            "No audit of denied access, so you cannot tell an attack from a typo.",
        ],
        "modifications": [
            "Add a 'masked' policy that returns None instead of a mask and compare the debugging experience.",
            "Summarise the audit by role and column instead of a single deny count.",
            "Give the legal hold an expiry date and let it expire.",
            "Add a second tenant row and a row filter; show that column policy alone cannot express it.",
        ],
        "challenge": (
            "Write the data classification and access policy for this repo's own database: every table, the "
            "class of each sensitive column, which roles (dashboard user, scheduled task, coach) need it, what "
            "is masked in dev, and the retention for logs, screenshots and generated documents. Then implement "
            "a projection function with tests for allow, mask and deny."
        ),
        "interview": [
            {"q": "How do you mask PII in non-production?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you execute a user deletion request across a warehouse and backups?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Who should own a data classification policy?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
