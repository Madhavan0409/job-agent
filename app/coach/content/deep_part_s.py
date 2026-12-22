"""Deep-topic batch S: data engineering, cloud/DevOps and security blueprints.

Hand-written lessons for topics that have no deep blueprint yet. Each entry
follows the schema in ``deep_topics``: prose, runnable code and the exact
output that code produces. The code is standard library only and simulates
the services it teaches; nothing here touches the network or the filesystem.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "de-quality": {
        "depth": "full",
        "intro": (
            "In one sentence: data quality is the set of explicit checks that decide whether a "
            "batch of data is fit to load, quarantine or reject - and a gate is only useful when "
            "it says which row failed which rule. This topic covers the check families, where they "
            "run, the trade-offs, working code over a job feed, a real silent-data-loss bug and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "Data quality is the practice of stating expectations about data - shape, values, "
            "freshness, uniqueness and business rules - and testing them at ingestion, before a "
            "warehouse table and in production. A failing check either blocks the pipeline, "
            "quarantines the offending rows, or raises a warning with enough context to act on. "
            "The output of a gate is not a boolean: it is a report of rule, row and severity."
        ),
        "why": (
            "Bad data rarely fails loudly. A null company name, a duplicate url_hash or a stale "
            "row silently changes a count, a score or a report, and the error surfaces days later "
            "in a decision. Explicit checks make the failure happen at the boundary, attach it to "
            "a row and a rule, and keep bad rows out of the curated table while preserving them "
            "for inspection. They also turn 'the pipeline ran' into a defensible statement: "
            "'it loaded N good rows and quarantined M, for these reasons'."
        ),
        "where": [
            "Ingestion from APIs, RSS feeds and file drops",
            "Before a warehouse or lakehouse load",
            "Feature tables consumed by machine learning",
            "Dashboard aggregates and recruiter exports",
            "Content packs, like this repo's coach topics, that are validated as data",
        ],
        "how": [
            "State an expectation per column and per batch, in code, next to the pipeline.",
            "Run cheap structural checks first: required keys, types, not-null.",
            "Then value checks: accepted set, range, regex; then uniqueness and referential integrity.",
            "Then time checks: freshness, monotonic row counts, late-arriving data.",
            "Then business rules: an expired listing must not stay active; a score must be 0-100.",
            "Classify severity: block, quarantine or warn - decided when the rule is written.",
            "Record one metric per check so the trend is visible, not just today's pass/fail.",
            "Alert with the rule, the count, a sample of bad rows and the run id.",
            "Reconcile rows in and out: source = clean + quarantined + deliberately dropped.",
        ],
        "tradeoffs": [
            "Blocking stops bad data but also stops the business; too many warnings get ignored. Severity must match consequence.",
            "Quarantine preserves evidence and allows replay, but it grows storage and needs an owner and a re-drive path.",
            "Checks cost reads and time; heavy checks belong after a cheap structural gate, not before it.",
            "CI catches rule bugs on fixtures; production monitoring catches real data. Neither replaces the other.",
            "A central framework standardises rules but can hide what a pipeline actually promises; local checks are explicit but inconsistent.",
            "More alert context helps the responder and hurts the reader; one page per real problem beats ten informative warnings.",
        ],
        "architecture": [
            "sources -> raw zone -> structural checks -> row checks (quarantine branch) -> business rules -> curated zone",
            "check results -> metrics and lineage metadata -> dashboard + alerts",
            "quarantine table: row payload, failed rule, run id, created_at, status (open/reprocessed)",
            "CI: fixture rows with known defects must fail the gate; a golden batch must pass it",
            "reconciliation: source_count == clean_count + quarantine_count + dropped_count",
        ],
        "worked_example": (
            "Six job rows are checked against a baseline of four. Row 2 is quarantined because "
            "company is empty; row 3 because url_hash 'h1' already appeared on row 1; row 4 for a "
            "status outside the allowed set and a last_seen 21 days old; row 5 because 'linkedin' "
            "is not a configured source. Rows 1 and 6 pass. The batch-level count check warns at "
            "+50% even though only four rows failed: a sudden volume jump is a signal on its own, "
            "for example a source starting to emit duplicates. Row rules and batch rules answer "
            "different questions - 'is this row valid' versus 'does this batch look like the last one'."
        ),
        "skeleton": '''REQUIRED = ("id", "title", "company", "url_hash", "status", "source_key", "last_seen")
SOURCES = {"remotive", "jobicy", "himalayas"}
ALLOWED_STATUS = {"new", "verified", "expired"}


def row_problems(row):
    # TODO: schema, not-null, accepted values, referential integrity, freshness
    ...


def quality_gate(rows, baseline):
    # TODO: quarantine bad rows, warn on row-count drift, return the clean rows
    ...


clean = quality_gate(ROWS, baseline=4)
print("clean ids:", [row["id"] for row in clean])
''',
        "implementation": '''from datetime import date

TODAY = date(2026, 12, 22)
REQUIRED = ("id", "title", "company", "url_hash", "status", "source_key", "last_seen")
SOURCES = {"remotive", "jobicy", "himalayas"}
ALLOWED_STATUS = {"new", "verified", "expired"}

ROWS = [
    {"id": 1, "title": "Data Engineer", "company": "Acme", "url_hash": "h1", "status": "verified", "source_key": "remotive", "last_seen": date(2026, 12, 21)},
    {"id": 2, "title": "ML Intern", "company": "", "url_hash": "h2", "status": "new", "source_key": "jobicy", "last_seen": date(2026, 12, 20)},
    {"id": 3, "title": "Backend Engineer", "company": "Beta", "url_hash": "h1", "status": "new", "source_key": "himalayas", "last_seen": date(2026, 12, 18)},
    {"id": 4, "title": "Data Analyst", "company": "Gamma", "url_hash": "h4", "status": "closed", "source_key": "remotive", "last_seen": date(2026, 12, 1)},
    {"id": 5, "title": "Platform Engineer", "company": "Delta", "url_hash": "h5", "status": "verified", "source_key": "linkedin", "last_seen": date(2026, 12, 21)},
    {"id": 6, "title": "QA Engineer", "company": "Epsilon", "url_hash": "h6", "status": "new", "source_key": "jobicy", "last_seen": date(2026, 12, 21)},
]


def row_problems(row):
    problems = []
    missing = [key for key in REQUIRED if key not in row]
    if missing:
        return [f"schema: missing {missing}"]
    for key in ("title", "company"):
        if not str(row[key]).strip():
            problems.append(f"not_null: {key} is empty")
    if row["status"] not in ALLOWED_STATUS:
        problems.append(f"accepted_values: status={row['status']!r}")
    if row["source_key"] not in SOURCES:
        problems.append(f"referential: unknown source {row['source_key']!r}")
    age = (TODAY - row["last_seen"]).days
    if age > 7:
        problems.append(f"freshness: last seen {age} days ago")
    return problems


def quality_gate(rows, baseline):
    seen = {}
    quarantine = []
    for row in rows:
        problems = row_problems(row)
        if row.get("url_hash") in seen:
            problems.append(f"uniqueness: duplicate url_hash {row['url_hash']!r}")
        seen[row.get("url_hash")] = row["id"]
        if problems:
            quarantine.append((row["id"], problems))

    drift = (len(rows) - baseline) / baseline
    if abs(drift) > 0.25:
        print(f"row_count: {len(rows)} rows vs baseline {baseline} ({drift:+.0%}) - warn")

    for row_id, problems in quarantine:
        print(f"quarantine id={row_id}")
        for problem in problems:
            print(f"  {problem}")

    bad_ids = {row_id for row_id, _ in quarantine}
    print(f"passed={len(rows) - len(quarantine)} quarantined={len(quarantine)}")
    return [row for row in rows if row["id"] not in bad_ids]


clean = quality_gate(ROWS, baseline=4)
print("clean ids:", [row["id"] for row in clean])''',
        "line_notes": [
            "Required keys are checked first and return early: a row without an id cannot be traced later.",
            "Row checks return messages, not booleans, so the operator sees the rule and the offending value.",
            "Uniqueness is batch-level: it needs the rows already seen, which a per-row function does not have.",
            "Freshness is measured against a fixed TODAY in the demo; in production it is now, in UTC.",
            "The row-count check warns instead of blocking: a volume anomaly needs a human decision.",
            "Quarantined rows are excluded from the clean set but never deleted - they are the evidence.",
        ],
        "expected_output": """row_count: 6 rows vs baseline 4 (+50%) - warn
quarantine id=2
  not_null: company is empty
quarantine id=3
  uniqueness: duplicate url_hash 'h1'
quarantine id=4
  accepted_values: status='closed'
  freshness: last seen 21 days ago
quarantine id=5
  referential: unknown source 'linkedin'
passed=2 quarantined=4
clean ids: [1, 6]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly load reports success but the warehouse count is lower than the source "
            "count. Reconcile each stage before touching a rule: fetched, parsed, validated, "
            "loaded. The usual cause is one try/except around the whole batch - the first bad row "
            "raises, the rest of the batch is dropped, and the run still commits the earlier rows. "
            "Reproduce with the offending row, confirm the exception, then handle rows one by one: "
            "quarantine the bad row, continue, and emit a metric per stage. Two other causes worth "
            "ruling out: a uniqueness check that only compares within the current batch, so "
            "duplicates across days load twice; and a status renamed upstream ('closed' -> "
            "'expired') that the accepted-values check rejects while the warning is filtered out "
            "of the log. After the fix, assert source_count == clean_count + quarantine_count + "
            "dropped_count in the pipeline itself, not in a notebook."
        ),
        "followups": [
            {
                "q": "Should a failed check stop the pipeline or just warn?",
                "a": "Severity should follow consequence. A check protecting correctness or compliance - duplicate primary keys, PII in the wrong column, a negative salary - blocks. A freshness or volume anomaly warns and pages. A business-rule violation quarantines the row and lets the rest load. Decide the severity when you write the rule, not in the caller's mood at 2 a.m.",
            },
            {
                "q": "Why quarantine instead of dropping bad rows?",
                "a": "Quarantine keeps the evidence: you can see the payload, the rule and the run, fix the cause and re-drive. Dropping loses the reason and makes 'where did row 42 go' unanswerable. The cost is that quarantine needs an owner, a retention policy and a replay path, or it becomes a graveyard nobody reads.",
            },
            {
                "q": "How do you test the checks themselves?",
                "a": "Use fixture rows with one known defect each and assert that exactly the expected rule fires and no other. Add a golden batch that must pass unchanged. Then mutate a rule on purpose and watch the test fail - a test that cannot fail proves nothing. For batch-level rules, test the boundary values, not just the middle.",
            },
            {
                "q": "What is the difference between data quality and data observability?",
                "a": "Quality is declarative: you assert what the data must satisfy. Observability is exploratory: you measure freshness, volume, schema changes and distributions to discover problems you did not think to assert. They share metadata and alerting, but one catches known failure modes and the other surfaces unknown ones. Mature pipelines need both.",
            },
            {
                "q": "Which checks belong in CI and which in production?",
                "a": "CI: the rule logic, fixtures, schema contracts and the gate run against a golden dataset. Production: freshness, volume, distribution drift and referential integrity against live dimensions, because CI cannot see today's source outage or upstream rename. A rule that needs live data can still be unit-tested with a recorded snapshot.",
            },
        ],
        "spoken_answer": (
            "Data quality is what turns 'the pipeline ran' into 'the data is fit for use'. I state "
            "expectations as code - schema and not-null first, then accepted values, uniqueness, "
            "referential integrity, freshness and business rules - and give each rule a severity. "
            "Blocking stops the business, so only correctness or compliance issues block; anomalies "
            "warn; bad rows are quarantined with their rule and run id so they can be fixed and "
            "replayed. The gate has to reconcile rows in and out, because silent drops are the worst "
            "failure. I test the rules with fixtures that each trigger exactly one defect, and I "
            "monitor the same rules in production because CI cannot see a source outage. In this "
            "repo the requirement extractor follows the same principle: it marks a field "
            "not_disclosed instead of guessing it."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py returns not_disclosed or ambiguous instead of None when a field is absent. Why does that matter for data quality?",
                "a": "Because absence is a fact, not a parse failure. Downstream can distinguish 'the posting did not state a CGPA' from 'the extractor could not read the text', so the verdict becomes POTENTIALLY ELIGIBLE - VERIFY instead of a false NOT ELIGIBLE. The module docstring is explicit: nothing is guessed, a missing CGPA is not invented and an unstated deadline stays unstated.",
            },
            {
                "q": "Why is the requirement extractor deterministic regex and phrase rules rather than only an LLM?",
                "a": "So it can be tested and audited. tests/test_requirements.py pins the behaviour on known descriptions, and the docstring says an LLM may add to the extraction later but must never override these values. A deterministic core gives a reproducible answer and a diffable change; the model is an optional enrichment.",
            },
            {
                "q": "app/coach/content/__init__.py exposes validate(). What does it check?",
                "a": "Duplicate topic, question and exercise slugs; questions pointing at unknown topics; missing answer levels, must_mention or followups; invalid topic level or track; a prerequisite graph that is not closed or has a cycle; exercises missing starter/solution code or cases; SQL exercises without setup; Java cases without stdin and expected_stdout. Content is data, so the same integrity checks that protect a warehouse protect the content pack.",
            },
            {
                "q": "app/discovery/service.py deduplicates by URL hash, external id and normalised employer plus title. Why several keys?",
                "a": "Each catches a different duplicate shape: the same URL fetched again, the same posting re-listed under a new URL but the same source id, and the same job re-posted with a slightly different title. The code's matching order is external id from the same source, then normalised company + title, then a company + title + location signature. One key would miss the other shapes.",
            },
            {
                "q": "DiscoveredJob.url_hash is unique in app/db/models.py. What does that buy quality-wise?",
                "a": "A constraint the application cannot forget: even if dedupe code has a bug, the database refuses a duplicate insert, and the lookup that dedupe performs is fast. It is the same argument as a primary key - a quality rule enforced by the storage layer rather than by the caller's memory.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set row 5's source_key to 'jobicy' and row 4's last_seen "
            "to 2026-12-20, and predict the summary before running. Finally add one business rule: "
            "a row whose status is 'expired' must not appear in the clean set."
        ),
        "common_errors": [
            "A bare except around the whole batch, which drops every row after the first bad one.",
            "Counting only loaded rows instead of reconciling source = clean + quarantine + dropped.",
            "Checks that log a message but never fail and never alert.",
            "Uniqueness checks scoped to the current batch, so cross-day duplicates pass.",
            "Treating every warning as a blocker until the team disables all checks.",
        ],
        "modifications": [
            "Change the baseline and the drift threshold. When should the volume check block instead of warn?",
            "Add a range check on a score column (0-100) and a referential check against a source dimension.",
            "Return a report dict instead of printing, and render it as a table.",
            "Add a second batch of otherwise valid rows and confirm the duplicate check catches a cross-batch duplicate.",
        ],
        "challenge": (
            "Design the quality contract for the job feed: every rule, its severity (block, "
            "quarantine, warn), the owner and what happens to a quarantined row. Then implement "
            "the gate so a test with one fixture per rule proves each severity."
        ),
        "interview": [
            {"q": "How do you decide whether a data quality failure blocks the pipeline?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Design a quarantine and replay flow for bad rows.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you test data quality checks?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-partitioning": {
        "depth": "full",
        "intro": (
            "In one sentence: partitioning groups rows by a predicate - usually a date, sometimes "
            "a tenant - so a query can skip whole groups instead of reading the table. This topic "
            "covers the mechanism, when the planner can prune, the small-file trap, working code "
            "that counts examined rows for different layouts, a slow-report debugging case and the "
            "follow-ups."
        ),
        "what": (
            "Partitioning is a physical layout decision: rows are stored in separate files, "
            "tables or directories keyed by a column value. A query that filters on that key can "
            "prune: the planner reads only the matching partitions. The win is not only speed - a "
            "partition can be dropped, archived, backfilled or rebuilt as a unit."
        ),
        "why": (
            "A full scan costs proportionally to table size, and tables grow. Pruning turns 'read "
            "everything' into 'read the matching slice', cutting I/O, CPU and cloud bytes scanned. "
            "Lifecycle is the second win: dropping yesterday's raw partition is metadata work, not "
            "a row-by-row DELETE. Isolation is the third: a backfill touches one partition while "
            "the rest stays queryable. But the layout only helps when it matches the query "
            "predicates - otherwise you pay metadata and small-file overhead for nothing."
        ),
        "where": [
            "Warehouse tables partitioned by ingestion date",
            "Lake directories such as dt=2026-12-22/",
            "Event and log storage split by day",
            "Large multi-tenant tables partitioned by tenant",
            "Rotated application logs",
        ],
        "how": [
            "Read the query log first: which predicates appear on large scans, and how selective are they?",
            "Pick the key with the right cardinality - usually event or ingestion date, tenant when isolation dominates.",
            "Pick the granularity: daily for most, monthly for cold history, hourly only for very large streams.",
            "Target healthy partition sizes - tens to hundreds of MB per file, not thousands of tiny files.",
            "Cluster or sort inside a partition by the next most-filtered column.",
            "Keep the partition key out of functions in predicates: date(ts) = ... defeats pruning, ts >= ... AND ts < ... works.",
            "Monitor partition count, file sizes and skew; compact small files on a schedule.",
            "Use partition lifecycle - attach, drop, archive - instead of deleting rows.",
        ],
        "tradeoffs": [
            "More partitions prune better but add metadata and small files; fewer partitions are simpler but scan more.",
            "Date partitioning fits time queries and lifecycle, but does nothing for tenant-only queries.",
            "Tenant partitioning isolates tenants and speeds per-tenant queries, but can create hot or huge partitions.",
            "Clustering inside partitions costs sort work on write and saves reads later.",
            "Over-partitioning is the classic failure: a thousand one-row partitions look organised and are slower than one file.",
            "Partitioning is coarse; indexes and row-group stats are what prune inside a partition.",
        ],
        "architecture": [
            "storage layout: one partition per key value (directory or table)",
            "catalog: the partition list plus statistics - row count, size, min/max per column",
            "planner: prune partitions from predicates, then files by min/max, then row groups",
            "lifecycle job: create new partitions, compact small files, drop or archive old ones",
            "monitoring: partition count, average file size, skew, and bytes scanned per query",
        ],
        "worked_example": (
            "Ten daily partitions of 100 rows each. A point query on one day touches 1 partition "
            "and examines 100 of the 1000 rows. A tenant filter over all days touches all 10 and "
            "examines 1000 rows to return 100 - the partition key is not the filter, so nothing is "
            "pruned. Re-partitioning by tenant makes the same query examine 100 rows in 1 "
            "partition. Splitting into one-row partitions for a 3-day range touches 300 partition "
            "entries for the same 300 rows: identical answer, far more metadata work."
        ),
        "skeleton": '''def query(partitions, partition_filter=None, tenant=None):
    # TODO: skip partitions the filter excludes; count examined rows and matches
    ...


show("day=2026-12-05", query(by_day, lambda day: day == point))
show("partitioned by tenant, tenant=3", query(by_tenant, lambda t: t == 3, tenant=3))
''',
        "implementation": '''from datetime import date, timedelta

START = date(2026, 12, 1)
DAYS = 10
ROWS_PER_DAY = 100

by_day = {
    START + timedelta(days=d): [
        {"id": d * ROWS_PER_DAY + i, "tenant": i % 10} for i in range(ROWS_PER_DAY)
    ]
    for d in range(DAYS)
}


def query(partitions, partition_filter=None, tenant=None):
    scanned = examined = matched = 0
    for key, rows in partitions.items():
        if partition_filter and not partition_filter(key):
            continue
        scanned += 1
        for row in rows:
            examined += 1
            if tenant is not None and row["tenant"] != tenant:
                continue
            matched += 1
    return scanned, examined, matched


def show(label, result):
    scanned, examined, matched = result
    print(f"{label}: partitions={scanned} rows_examined={examined} matched={matched}")


point = date(2026, 12, 5)
show("day=2026-12-05", query(by_day, lambda day: day == point))
show("tenant=3, all days", query(by_day, tenant=3))
show("days 03..05", query(by_day, lambda day: date(2026, 12, 3) <= day <= date(2026, 12, 5)))

by_row = {i: [{"id": i, "tenant": i % 10}] for i in range(DAYS * ROWS_PER_DAY)}
show("1 row/partition, days 03..05", query(by_row, lambda key: 200 <= key < 500))

by_tenant = {
    t: [{"id": t * 100 + i, "tenant": t} for i in range(DAYS * 10)] for t in range(10)
}
show("partitioned by tenant, tenant=3", query(by_tenant, lambda t: t == 3, tenant=3))''',
        "line_notes": [
            "The partition filter runs before any row is read: that is pruning.",
            "Filtering a non-partition column (tenant) still visits every partition.",
            "Partitioning by the filtered column changes 1000 examined rows into 100.",
            "One row per partition examines the same rows but touches far more partitions.",
            "matched is identical in every scenario: layout changes cost, not the answer.",
        ],
        "expected_output": """day=2026-12-05: partitions=1 rows_examined=100 matched=100
tenant=3, all days: partitions=10 rows_examined=1000 matched=100
days 03..05: partitions=3 rows_examined=300 matched=300
1 row/partition, days 03..05: partitions=300 rows_examined=300 matched=300
partitioned by tenant, tenant=3: partitions=1 rows_examined=100 matched=100""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report got slower after the table was 'optimised' with hourly partitions. The "
            "query filters a 30-day range and a tenant. The plan lists 720 partitions, almost all "
            "tiny. Measure before changing anything: partitions touched, files opened, average file "
            "size and rows per partition. Hourly was the wrong granularity for a daily filter - "
            "each partition carries fixed overhead. Fix it by moving to daily partitions (monthly "
            "for cold history), compacting the small files and keeping tenant as a sort key inside "
            "the partition. Then re-run the same query and compare partitions touched and bytes "
            "read, not just wall time, which is noisy. A second common cause: the predicate is "
            "wrapped, WHERE date(created_at) = '2026-12-22', so the planner cannot prune at all."
        ),
        "followups": [
            {
                "q": "How do you choose the partition key?",
                "a": "From the query log, not from taste: the predicate that appears most often on large scans, has moderate cardinality and aligns with lifecycle. Date is the default because time filters and retention are universal. Tenant wins when isolation or per-tenant queries dominate. Then test with real queries - examined rows before and after - instead of assuming.",
            },
            {
                "q": "What is the difference between partitioning and clustering?",
                "a": "Partitioning splits data into separate physical units, and the planner prunes whole units. Clustering sorts rows within a partition (or file), so min/max statistics and row-group metadata let the engine skip blocks it would otherwise read. Partitioning is coarse and cheap to reason about; clustering is finer and costs sort work on write. They compose: partition by date, cluster by tenant.",
            },
            {
                "q": "Why can a partitioned query still be slow?",
                "a": "Because pruning did not happen or did not matter: the predicate is on a non-key column or wrapped in a function, statistics are stale, there are thousands of small files to open, one partition is huge or skewed, or the partition key is selective but the per-partition scan is still big. Check the plan for the partitions actually read before blaming the hardware.",
            },
            {
                "q": "When is partitioning a bad idea?",
                "a": "Small tables, low-cardinality keys, workloads that never filter on the key, write patterns that make one hot partition, and teams with no compaction or lifecycle automation. In each case you pay overhead without pruning. An index or a sort key may be the better first move.",
            },
            {
                "q": "How does partition lifecycle help operations?",
                "a": "Drop and attach are metadata operations, not row-by-row deletes. A backfill replaces exactly one partition while the rest stays queryable. Archiving is a move, and a bad load has a bounded blast radius. That is why partitioning is an operational decision as much as a performance one.",
            },
        ],
        "spoken_answer": (
            "Partitioning is physical layout by a key, usually date, so the planner can skip "
            "partitions that cannot match a predicate. The benefit is pruning - fewer bytes read - "
            "plus lifecycle: drop or rebuild a partition as a unit. The key must come from the "
            "query predicates; filtering a column you did not partition by still scans everything. "
            "Granularity is a trade-off: too coarse scans too much, too fine creates metadata and "
            "small-file overhead, which is the classic over-partitioning failure. Inside a "
            "partition, clustering and indexes do the finer pruning. I would choose the key from "
            "the query log, target healthy file sizes, compact on a schedule and measure examined "
            "rows and bytes read before and after - not wall-clock time."
        ),
        "project_drill": [
            {
                "q": "SQLite has no table partitioning. What plays that role in app/db/models.py?",
                "a": "Indexes. Columns used in dashboard filters - status, verification_level, the eligibility verdict, source_key, title - and the foreign keys are declared index=True, so the planner seeks instead of scanning. At this data size an index is the pruning mechanism; a separate partition table would add complexity with no scan to remove.",
            },
            {
                "q": "/jobs runs a count and then a limit/offset select with page_size 100. Why is that partitioning-like?",
                "a": "It bounds the working set the template materialises: page N reads only 100 rows, while the count keeps the true total for 'page X of Y'. Loading every row to display one page is the same mistake as scanning every partition to answer a point query. The page number is clamped to the real page range, so a bad query string cannot request an empty tail.",
            },
            {
                "q": "Why expire stale listings before building the report?",
                "a": "app/pipeline.py step 2 calls expire_stale and commits before scoring and reporting. Age-based lifecycle keeps the active set small - old data leaves the hot path instead of being filtered forever - exactly like dropping old partitions. It also stops the agent from acting on a listing whose deadline has passed.",
            },
            {
                "q": "DiscoveredJob.url_hash is indexed and unique. What does that have to do with partitioning?",
                "a": "A unique index is a point-lookup structure: deduplication asks 'does this URL already exist' and gets an answer without scanning the table. It is the extreme case of pruning - a direct seek to one key - and the uniqueness constraint additionally prevents duplicates that dedupe code misses.",
            },
            {
                "q": "The coach content is split across deep_part_*.py files loaded by a glob. Why is that a partition too?",
                "a": "deep_topics.py says the batches live in separate modules so they can be written and verified independently. The split is by authoring batch, so a missing or broken batch is isolated: a missing one is simply not merged, and a broken one raises instead of being silently ignored. That is the isolation benefit of partitioning applied to code.",
            },
        ],
        "exercise": (
            "Run the code. Change the point query to a 30-day range - how many partitions are "
            "touched? Then add tenant=3 to the by_day query and explain why rows_examined does not "
            "drop. Finally run the same tenant query against by_tenant and compare."
        ),
        "common_errors": [
            "Partitioning by a column that no query filters on.",
            "Wrapping the partition key in a function inside the predicate.",
            "One file or partition per row, then wondering why everything is slower.",
            "Never compacting small files or dropping old partitions.",
            "Assuming partitioning removes the need for indexes inside a partition.",
        ],
        "modifications": [
            "Raise ROWS_PER_DAY and confirm the examined-row numbers scale while partitions stay the same.",
            "Add a monthly layout on top of the daily one and compare a 30-day query.",
            "Simulate clustering: sort each partition's rows by tenant and count how many rows a tenant query must examine before finding all 100.",
            "Add a second partition key (tenant) and measure a mixed query - date range plus tenant.",
        ],
        "challenge": (
            "Given three queries - last 7 days for one tenant, one day for all tenants, and one "
            "tenant over all history - choose a partition key and granularity, measure examined "
            "rows for each, and justify the choice you could not make perfect."
        ),
        "interview": [
            {"q": "When would you partition a table, and by what?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between partitioning and clustering?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can partitioning make a query slower?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-observability": {
        "depth": "full",
        "intro": (
            "In one sentence: logs, metrics and traces answer different questions about the same "
            "request, and a request id is what lets you move between them. This topic covers the "
            "three signals, what each one is bad at, working instrumentation, a real "
            "intermittent-500 debugging case and the follow-ups."
        ),
        "what": (
            "Observability is the ability to ask new questions about a running system without "
            "shipping new code. It rests on three signals: logs, which record discrete events and "
            "their details; metrics, which aggregate numerically over time; and traces, which "
            "follow one request through its spans. Correlation - the same request id in all "
            "three - is what turns them into one tool instead of three silos."
        ),
        "why": (
            "You cannot fix what you cannot see, and you cannot see a distributed request in one "
            "process's stdout. Metrics tell you something is wrong (error rate, latency), traces "
            "tell you where, and logs tell you why. They also make capacity, SLOs and incidents "
            "measurable instead of anecdotal: 'it feels slow' becomes a p95 and a span."
        ),
        "where": [
            "Web requests and background jobs",
            "Database calls and queue consumers",
            "External APIs and LLM calls",
            "Scheduled pipelines and their per-source results",
            "Browser errors and slow page interactions",
        ],
        "how": [
            "Instrument at boundaries: inbound request, outbound call, DB query, job step.",
            "Generate or accept a request id and propagate it through every layer and log line.",
            "Log structured events - timestamp, level, request id, event, context - not prose.",
            "Emit RED metrics for services: rate, errors, duration; USE for resources: utilisation, saturation, errors.",
            "Wrap work in spans with a name, duration, status and attributes; link parent to child.",
            "Sample high-volume traces, but never sample errors out.",
            "Dashboard against SLOs, not against whatever is easy to graph.",
            "Alert on symptoms users feel (error rate, latency) and keep cause-level graphs for investigation.",
            "Set retention per signal: metrics cheap and long, logs expensive and shorter, traces sampled.",
        ],
        "tradeoffs": [
            "Metrics are cheap to store but aggregate away per-request detail; labels with unbounded values explode cardinality.",
            "Logs are detailed but expensive at volume; structured logs cost more to write and far less to query.",
            "Tracing gives causality but adds overhead and sampling decisions; unsampled errors are useless.",
            "More dashboards feel like more visibility and often become noise; fewer, SLO-linked ones get read.",
            "Alerting on causes (CPU) pages you before users notice; alerting on symptoms (error rate) pages when it matters.",
            "Retention is a cost decision: keep what you will actually query during an incident.",
        ],
        "architecture": [
            "instrumentation -> collector/agent -> storage (log store, time-series DB, trace store)",
            "request id generated at the edge and propagated in context",
            "query layer -> dashboards + alert rules -> on-call",
            "exemplars link a metric spike to a trace, and a trace to its logs",
        ],
        "worked_example": (
            "Five requests: four 200s and one 500 on /apply taking 840 ms. The metrics view shows "
            "requests=5, errors=1, error rate 20% and p95 300 ms - enough to page, not enough to "
            "fix. The log line for request r3 gives the path and status. The trace for r3 breaks "
            "the 840 ms into db.commit 700 ms, pdf.render 100 ms and serialize 20 ms, leaving 20 ms "
            "unaccounted - usually queueing or framework overhead. One request id connects all "
            "three signals, and the trace names the span to investigate."
        ),
        "skeleton": '''REQUESTS = [...]
SPANS = {"r3": [("db.commit", 700), ("pdf.render", 100), ("serialize", 20)]}
LOGS = []


def handle(req):
    # TODO: append a structured log line with a request id
    ...


# TODO: aggregate metrics (rate, errors, p95) from the same data
# TODO: print the log and the span breakdown for the failing request
''',
        "implementation": '''import json
from collections import Counter

REQUESTS = [
    {"id": "r1", "path": "/jobs", "status": 200, "ms": 120},
    {"id": "r2", "path": "/jobs", "status": 200, "ms": 90},
    {"id": "r3", "path": "/apply", "status": 500, "ms": 840},
    {"id": "r4", "path": "/jobs", "status": 200, "ms": 150},
    {"id": "r5", "path": "/coach", "status": 200, "ms": 300},
]

SPANS = {"r3": [("db.commit", 700), ("pdf.render", 100), ("serialize", 20)]}
LOGS = []


def handle(req):
    LOGS.append(
        json.dumps(
            {"request_id": req["id"], "path": req["path"], "status": req["status"], "ms": req["ms"]},
            sort_keys=True,
        )
    )
    return req["status"]


statuses = Counter(handle(req) for req in REQUESTS)
latencies = sorted(req["ms"] for req in REQUESTS)
p95 = latencies[int(0.95 * (len(latencies) - 1))]
errors = sum(count for status, count in statuses.items() if status >= 500)
error_rate = errors / len(REQUESTS)

print("metrics:")
print(f"  requests={len(REQUESTS)} errors={errors} error_rate={error_rate:.0%} p95_ms={p95}")
print("alert:", "page - error rate above 10%" if error_rate > 0.10 else "ok")

print("logs for r3:")
for line in LOGS:
    if '"r3"' in line:
        print(" ", line)

print("trace r3:")
for name, ms in SPANS["r3"]:
    print(f"  {name}: {ms} ms")
accounted = sum(ms for _, ms in SPANS["r3"])
print(f"  accounted={accounted} ms of 840 ms, unaccounted={840 - accounted} ms")''',
        "line_notes": [
            "The log line is JSON with a request id: machine-queryable and correlatable, not prose.",
            "Metrics are derived from the same events, which is why they agree with the logs.",
            "p95 is computed from sorted latencies; with five samples it is an index, not an interpolation.",
            "The alert fires on a symptom - error rate - not on CPU or queue depth.",
            "The trace accounts for 820 of 840 ms; the remainder is itself information (queueing or framework overhead).",
        ],
        "expected_output": """metrics:
  requests=5 errors=1 error_rate=20% p95_ms=300
alert: page - error rate above 10%
logs for r3:
  {"ms": 840, "path": "/apply", "request_id": "r3", "status": 500}
trace r3:
  db.commit: 700 ms
  pdf.render: 100 ms
  serialize: 20 ms
  accounted=820 ms of 840 ms, unaccounted=20 ms""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report intermittent 500s, but the logs show nothing obvious. Work from broad "
            "to narrow: the error-rate metric confirms the symptom and its window; pick a failing "
            "request id from a log line; open its trace and find the span that dominates or is "
            "marked error; then read the detailed log for that span. Typical causes are a "
            "downstream timeout that is caught and logged at warning level, a connection pool "
            "exhausted under concurrency, or a lock wait that shows up as unaccounted time. "
            "Common instrumentation bugs: no request id, so the log cannot be joined to the "
            "trace; a metric label with a user id, which explodes cardinality; traces that stop "
            "at an async boundary because the context was not propagated. Fix the instrumentation "
            "first - a missing signal is a bug in the system, not just in the dashboard - then "
            "reproduce and confirm the cause."
        ),
        "followups": [
            {
                "q": "Why not just log everything in more detail?",
                "a": "Volume and cost: logs are the most expensive signal per byte, and a wall of detail makes the one relevant line harder to find. Structured, sampled, correlated logs with a retention policy beat verbose ones. Detail should be one query away, not always on.",
            },
            {
                "q": "What is the difference between metrics and traces for finding a slow endpoint?",
                "a": "A metric tells you which endpoint is slow and how often, aggregated over time. A trace tells you which span inside one slow request consumed the time. Metrics detect, traces locate, logs explain. You need the first to know there is a problem and the second to stop guessing.",
            },
            {
                "q": "What would you alert on first for a small service?",
                "a": "Symptoms: error rate and latency against an SLO, plus saturation of the resource that would actually stop it (connections, memory, queue lag). One or two pages that mean 'users are affected' beat twenty that mean 'something moved'.",
            },
            {
                "q": "How does sampling affect debugging?",
                "a": "Uniform sampling can drop the rare error you care about. Sample head-based for volume, but keep all errors and slow requests (tail-based sampling), or you will have perfect visibility of the boring cases. Always record the sampling decision on the trace.",
            },
            {
                "q": "What is an SLO and why tie dashboards to it?",
                "a": "A service level objective is a target for a measurable user outcome, such as 99.9% of requests under 500 ms over 30 days. Dashboards not tied to an SLO accumulate and stop being read. An SLO says which graph matters and when to page, and the error budget says how much risk you can spend.",
            },
        ],
        "spoken_answer": (
            "Observability is being able to ask new questions of a running system without new "
            "code. I use three signals: metrics to detect - rate, errors, duration, plus "
            "saturation; traces to locate - which span inside a slow request; logs to explain - "
            "what exactly failed, with a request id tying them together. I instrument at "
            "boundaries, propagate a request id, keep logs structured and redacted, and alert on "
            "symptoms users feel rather than CPU. The trade-offs are cardinality and cost, "
            "sampling versus missing the rare error, and detail versus noise. In an incident I go "
            "metric -> trace -> log, and if a signal is missing I treat that as a bug to fix, not a "
            "reason to guess."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py defines ApplicationLog with level, event, message, meta JSON and an indexed created_at. Why columns instead of a plain text file?",
                "a": "Because the activity page and an audit need to filter and join: by level, by event, by time, and by application_id. The meta JSON carries structured context without a schema migration per new field, and the index on created_at makes 'latest first' cheap. A text file is for humans; this table is queryable evidence.",
            },
            {
                "q": "app/tracking/service.py truncates message to 4000 characters, and docs/SECURITY.md section 8 lists what logs must not contain. Why both?",
                "a": "Truncation bounds storage and keeps a runaway traceback from bloating a row; redaction bounds exposure. The security doc says logs exclude passwords, cookies, auth headers, OTPs and full page HTML, while screenshots can still contain personal data and must be treated as sensitive. A log is a data store with the same obligations as any other.",
            },
            {
                "q": "The /activity page reads the last 150 ApplicationLog rows, newest first. Why those two choices?",
                "a": "Newest first because an operator is looking for what just happened; a limit because an unbounded table render is slow and unreadable. 150 is enough context to spot a pattern and small enough to stay responsive. It is the same principle as pagination - bound the working set, keep the query aligned with an index.",
            },
            {
                "q": "The runs page shows source_health from the latest run, and the README says a blocked source is a failure, never a silent success. Why per-source health?",
                "a": "A single run status hides partial failure: the run can finish while one source was rate-limited or missing credentials. Per-source rows make each attempt accountable, so 'zero jobs from this source' is distinguishable from 'this source worked and had zero jobs'. Silent success is the worst observability bug because it looks healthy.",
            },
            {
                "q": "app/config.py takes log_level from LOG_LEVEL and writes logs under the data directory. What is the observability gap in this repo?",
                "a": "It has structured logs and run statistics, but no metrics or trace backend - the dashboard reads the database, and there is no request-latency series. The first additions would be a request id in every log line and RED metrics per route, because logs answer 'what happened to this request' but not 'how often is this slow'. Keeping logs out of the repo and OneDrive is also deliberate: runtime data is not source.",
            },
        ],
        "exercise": (
            "Run the code. Then add a sixth request that is a 200 but takes 2000 ms and re-check "
            "the p95 and the alert: the error-rate alert stays quiet while a user-visible latency "
            "problem exists. Add a latency alert and decide its threshold."
        ),
        "common_errors": [
            "Logs without a request id, so they cannot be joined to a trace.",
            "Metric labels with unbounded values (user id, URL with ids), which explode cardinality.",
            "Alerting on causes like CPU instead of symptoms like error rate.",
            "Sampling away the rare errors you actually need.",
            "Logging secrets, tokens or full request bodies.",
        ],
        "modifications": [
            "Add a per-path latency breakdown and see which endpoint dominates.",
            "Add an unaccounted-time line to the trace and attribute it to queueing.",
            "Turn the alert into an SLO: error budget over a 30-day window.",
            "Make the log line include the trace id and a span id, then join them in the output.",
        ],
        "challenge": (
            "Instrument the demo end to end: one request id, a structured log per request, RED "
            "metrics, and a span tree with parent/child relations. Then write the three queries "
            "an on-call engineer would run first during an incident."
        ),
        "interview": [
            {"q": "Walk me through debugging a slow endpoint using metrics, traces and logs.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What would you monitor for a new service?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between monitoring and observability?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-scaling": {
        "depth": "full",
        "intro": (
            "In one sentence: scaling is adding capacity in the right dimension after finding the "
            "actual bottleneck - vertical, horizontal, cache or queue - and each option needs a "
            "different property from your system. This topic covers those options, a deterministic "
            "queue simulation, the SQLite concurrency lessons from this repo, a debugging case and "
            "the follow-ups."
        ),
        "what": (
            "Scaling is how a system handles more load: bigger machines (vertical), more instances "
            "(horizontal), fewer expensive operations (caching), or deferred work (queues and "
            "async processing). Which one works depends on the bottleneck - CPU, memory, I/O, "
            "locks, or a downstream dependency - so the first step is measurement, not more servers."
        ),
        "why": (
            "Load grows, and blind scaling adds cost and complexity without fixing the limit. A "
            "service that is slow because of one database lock gets no faster with ten more app "
            "servers; a service that is CPU-bound gets no faster from a bigger cache. Knowing the "
            "options and their preconditions - statelessness for horizontal scaling, a "
            "consistency budget for caching, idempotency for queues - is what lets you choose."
        ),
        "where": [
            "Web servers behind a load balancer",
            "Background workers consuming a queue",
            "Databases with read replicas and connection pools",
            "Caches in front of expensive queries or APIs",
            "External services with rate limits",
        ],
        "how": [
            "Measure latency, throughput and saturation per component; find the one at its limit.",
            "Apply the simple test: is the bottleneck work, waiting, or a shared resource?",
            "Scale vertically when the limit is a single process and the machine has headroom.",
            "Scale horizontally when the service is stateless and the bottleneck is per-request work.",
            "Remove state from the app tier - sessions in a shared store, not in process memory - before adding instances.",
            "Cache the expensive, repeated, tolerant-of-staleness reads; measure hit rate, not just speed.",
            "Queue work that can be asynchronous; bound the queue and decide what happens when it is full.",
            "Re-measure after every change: scaling is a hypothesis, and the next bottleneck is often the database.",
            "Use Little's law (concurrency = arrival rate x latency) to size workers instead of guessing.",
        ],
        "tradeoffs": [
            "Vertical scaling is simple and keeps state in one place, but it is bounded by the machine and expensive at the top.",
            "Horizontal scaling removes the machine ceiling but requires statelessness, shared storage and coordination.",
            "Caching improves latency and cuts load but introduces staleness, invalidation and a cold-start problem.",
            "Queues absorb spikes and decouple producers from consumers, at the cost of latency, ordering and retry complexity.",
            "Sticky sessions are easy but make load uneven and deployments disruptive; shared sessions are harder but scale.",
            "More concurrency raises throughput until contention - usually the database write lock - reverses the gain.",
        ],
        "architecture": [
            "load balancer -> stateless app instances -> shared session store",
            "app -> cache (hot reads) and -> queue (slow writes) -> workers",
            "app -> database: connection pool, WAL for read/write concurrency, batched commits",
            "metrics per tier: request latency, queue depth, pool saturation, DB lock waits",
        ],
        "worked_example": (
            "Eight requests arrive every 20 ms, each costing 100 ms. One worker serves them "
            "serially: average latency 380 ms, worst 660. Four workers drop that to 110 and 120 - "
            "horizontal scaling works because each request is independent. A cache that makes "
            "repeated keys free lowers it further to 62. Sticky sessions, where a key is pinned to "
            "one worker, raise the average back to 142 and the worst to 260: two workers stay idle "
            "while one queues. The work is identical in every row; only the scheduling and reuse "
            "change."
        ),
        "skeleton": '''def simulate(requests, workers, cache=False, sticky=False):
    # TODO: track when each worker is free, assign the request, record latency
    ...


report("workers=1", simulate(REQUESTS, workers=1))
report("workers=4", simulate(REQUESTS, workers=4))
''',
        "implementation": '''REQUESTS = [
    {"at": 0, "key": "a", "cost": 100},
    {"at": 20, "key": "b", "cost": 100},
    {"at": 40, "key": "a", "cost": 100},
    {"at": 60, "key": "c", "cost": 100},
    {"at": 80, "key": "b", "cost": 100},
    {"at": 100, "key": "d", "cost": 100},
    {"at": 120, "key": "a", "cost": 100},
    {"at": 140, "key": "e", "cost": 100},
]


def simulate(requests, workers, cache=False, sticky=False):
    free_at = [0] * workers
    cached = set()
    latencies = []
    for req in requests:
        if sticky:
            worker = sum(map(ord, req["key"])) % workers
        else:
            worker = free_at.index(min(free_at))
        start = max(req["at"], free_at[worker])
        cost = 0 if (cache and req["key"] in cached) else req["cost"]
        cached.add(req["key"])
        free_at[worker] = start + cost
        latencies.append(free_at[worker] - req["at"])
    return latencies


def report(label, latencies):
    avg = sum(latencies) / len(latencies)
    print(f"{label}: avg_ms={avg:.0f} max_ms={max(latencies)}")


report("workers=1", simulate(REQUESTS, workers=1))
report("workers=4", simulate(REQUESTS, workers=4))
report("workers=4 + cache", simulate(REQUESTS, workers=4, cache=True))
report("workers=4 + sticky sessions", simulate(REQUESTS, workers=4, sticky=True))''',
        "line_notes": [
            "free_at tracks when each worker becomes available: the queue is implicit in the max().",
            "The least-loaded worker gets the request only when the service is stateless.",
            "Sticky assignment pins a key to a worker and creates idle capacity elsewhere.",
            "The cache changes cost per request, not worker count - a different scaling lever.",
            "Latency is finish minus arrival, so queue wait is included.",
        ],
        "expected_output": """workers=1: avg_ms=380 max_ms=660
workers=4: avg_ms=110 max_ms=120
workers=4 + cache: avg_ms=62 max_ms=100
workers=4 + sticky sessions: avg_ms=142 max_ms=260""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The dashboard becomes unresponsive while the daily pipeline runs: approvals time "
            "out and the log says 'database is locked'. Do not add app workers first - the "
            "bottleneck is the single SQLite writer. Confirm it by watching lock waits and by "
            "noting that reads are fine until a long write transaction starts. The repo already "
            "addresses this: scoring commits every 100 jobs so the write lock is released "
            "between batches, WAL lets readers proceed during a write, and busy_timeout makes a "
            "waiter retry instead of failing instantly. If it still stalls, look for a long "
            "transaction held open by a request handler, or a connection pool ceiling - the "
            "NullPool change exists because a fixed pool of 15 ran out. The general lesson: find "
            "the shared resource, then reduce hold time or increase concurrency there, not in the "
            "tier that merely waits."
        ),
        "followups": [
            {
                "q": "When do you scale up instead of out?",
                "a": "When the workload is a single process that cannot be split - a database primary, a stateful service - or when you need a quick fix and the machine has headroom. Scaling up is simple and preserves state, but it is bounded by the largest machine and gets expensive. Scale out when requests are independent and the service can be stateless.",
            },
            {
                "q": "Why are stateless services easier to scale?",
                "a": "Any instance can serve any request, so the load balancer is free to spread work and an instance can die without losing a user's state. That means sessions in a shared store or token, no local files, and no in-process cache that correctness depends on. Sticky sessions are the compromise that quietly reintroduces the problem.",
            },
            {
                "q": "What does a cache cost you?",
                "a": "Staleness, invalidation logic and a cold-start cliff. A cache is a bet that the same expensive read repeats and that slightly old data is acceptable. You must measure the hit rate and decide the TTL or invalidation event; a cache with a low hit rate just adds a hop and a consistency bug.",
            },
            {
                "q": "When is a queue the right answer?",
                "a": "When work can be asynchronous, when producers are faster than consumers in bursts, or when you need retries and isolation. The price is added latency, eventual completion, ordering questions and a new failure mode - a full or poisoned queue. Bound it and decide the backpressure policy before you add it.",
            },
            {
                "q": "How do you know scaling worked?",
                "a": "Re-measure the same latency and saturation metrics at the same load. If throughput rose and the bottleneck moved, it worked; if latency is flat, you scaled the wrong tier. Keep the before/after numbers, because 'feels faster' is not evidence.",
            },
        ],
        "spoken_answer": (
            "Scaling has four levers: up, out, cache and queue, and the bottleneck decides which "
            "one applies. I start by measuring latency and saturation to find the resource at its "
            "limit - CPU, memory, I/O, a lock or a downstream service. Vertical scaling is simple "
            "but bounded; horizontal needs statelessness, so sessions and other state move out of "
            "the process first. Caching removes repeated expensive work at the cost of staleness "
            "and invalidation, and a queue absorbs spikes at the cost of latency and complexity. "
            "In a SQLite app like this one, the shared writer is usually the limit, so the fixes "
            "are shorter write transactions, WAL and enough pool headroom - not more web workers. "
            "After every change I re-measure, because scaling is a hypothesis."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py uses NullPool instead of a fixed connection pool. Why not simply raise the pool size?",
                "a": "Because the comment records that a fixed pool of 15 eventually ran out and every later request timed out, while SQLite connections are cheap. A bigger pool just moves the ceiling and keeps sessions alive longer; opening one connection per session removes the ceiling. It is a reminder to fix the actual constraint - connection lifetime - rather than the symptom.",
            },
            {
                "q": "The SQLite pragmas set journal_mode=WAL and busy_timeout=30000. What does each one buy under concurrency?",
                "a": "WAL lets readers proceed while a writer is active, so a dashboard read does not block behind the pipeline's write. busy_timeout makes a competing writer wait up to 30 seconds for the lock instead of failing at once with 'database is locked'. Neither removes the single-writer rule - they manage contention around it.",
            },
            {
                "q": "app/pipeline.py calls run_matching with commit_every=100. Why does batching commits help concurrency?",
                "a": "On SQLite one write transaction holds the write lock. Scoring thousands of jobs in a single transaction blocked dashboard approvals with 'database is locked'; committing every 100 releases the lock between batches. It trades a little throughput for concurrency - the right trade when a human is waiting on the dashboard.",
            },
            {
                "q": "/jobs does a count query and then a limit/offset select with page_size 100. How is that a scaling decision?",
                "a": "It bounds the work and the response size per request: rendering one page touches 100 rows, not the whole table, and the count keeps the UI honest. Unbounded queries are a classic way to make a small app fall over as data grows. The page number is clamped so the offset stays within the real range.",
            },
            {
                "q": "The dashboard binds 127.0.0.1 and runs as one local process. Does horizontal scaling apply here?",
                "a": "Not really, and that is deliberate - docs/SECURITY.md says there is no login because there is no remote access by default. The scaling work in this repo is about concurrency and latency on one machine: WAL, batched commits, pool choice, bounded queries. Pretending to scale out a single-user local app would add complexity that the deployment does not need.",
            },
        ],
        "exercise": (
            "Run the simulation. Then double every request cost and predict which rows change. "
            "Add a seventh worker and see whether the sticky-session case improves; explain why "
            "more workers can make stickiness worse."
        ),
        "common_errors": [
            "Adding workers before finding the bottleneck.",
            "Scaling the app tier when the database write lock is the limit.",
            "Keeping session state in process memory and then adding instances.",
            "Caching without measuring the hit rate or deciding invalidation.",
            "Unbounded queues and unbounded queries - both fail later, harder.",
        ],
        "modifications": [
            "Change the request cost and see how the gap between 1 and 4 workers moves.",
            "Add a warm cache (pre-populated) and compare with the cold-cache run.",
            "Make sticky assignment hash by tenant instead of key and compare balance.",
            "Add a queue delay before service and watch latency grow while worker utilisation stays high.",
        ],
        "challenge": (
            "Given only latency and saturation numbers for app, database and queue, decide where "
            "to scale first, predict the effect of each option, and design the before/after "
            "measurement that would prove you right."
        ),
        "interview": [
            {"q": "A service is slow under load - how do you find the bottleneck?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you scale up, out, cache or queue?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why are stateless services easier to scale?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-authn": {
        "depth": "full",
        "intro": (
            "In one sentence: authentication proves who the caller is, and everything downstream "
            "- authorization, audit, approvals - inherits its strength. This topic covers the "
            "credential flow, MFA, sessions and rotation, working code with a lockout, the "
            "dashboard-access decisions in this repo, a debugging case and the follow-ups."
        ),
        "what": (
            "Authentication is establishing an identity claim: something you know (a password), "
            "have (an OTP device, a passkey) or are (biometrics). It usually ends with a session "
            "or token that represents the identity on later requests. Authorization is a "
            "separate question - what may this identity do - and must never be folded into "
            "authentication."
        ),
        "why": (
            "Every authorization decision inherits the strength of the authentication behind it. "
            "A stolen credential or a fixed session makes every permission check irrelevant. It "
            "also makes the audit trail meaningful: an approval row is only evidence if the person "
            "who approved was authenticated. Weak authentication is the shortest path from an "
            "anonymous attacker to all of the user's data and actions."
        ),
        "where": [
            "Dashboard or app login",
            "API tokens and service accounts",
            "Remote administration access",
            "Privileged actions such as approving an application",
            "Password reset and account recovery flows",
        ],
        "how": [
            "Store passwords with a memory-hard KDF and a per-user salt: argon2id first, bcrypt or scrypt acceptable.",
            "Compare in constant time and return the same generic error for a wrong password and an unknown user.",
            "Do the same work for unknown users (a dummy hash) so timing does not leak existence.",
            "Rate-limit and back off; treat lockout as a trade-off because it can deny service to the real user.",
            "Add a second factor - TOTP now, passkeys where possible - and check it after the password, not instead of it.",
            "Issue an opaque session in an httpOnly, Secure, SameSite cookie, or a short-lived token with refresh rotation.",
            "Rotate the session on login and on any privilege change; keep a server-side record so it can be revoked.",
            "Require re-authentication for sensitive actions and log auth events without secrets.",
            "Treat password reset as part of the surface: single-use, expiring, no user enumeration.",
        ],
        "tradeoffs": [
            "MFA adds friction and removes most credential-stuffing and phishing risk; passkeys add phishing resistance but complicate recovery.",
            "Cookie sessions are easy to protect from XSS with httpOnly but need CSRF defenses; bearer tokens in JS are CSRF-free but XSS-readable.",
            "Long sessions are convenient and riskier; short sessions with refresh rotation are safer and more complex.",
            "Lockout stops brute force and enables a denial-of-service against a known user; exponential backoff plus signals is often better.",
            "Server-side sessions are revocable and need a store; stateless JWTs scale without one and are hard to revoke.",
            "Recovery codes and reset flows are usually the weakest link - they deserve the same review as the login form.",
        ],
        "architecture": [
            "client -> login endpoint -> credential store (hash + salt) -> MFA challenge -> session store -> httpOnly cookie",
            "every later request: cookie -> session lookup -> identity -> authorization -> audit log",
            "privilege change: re-verify -> rotate token -> invalidate the old one",
            "logout and revocation: delete the server-side session, not just the cookie",
        ],
        "worked_example": (
            "The demo has two users. A wrong password and an unknown user both return the same "
            "'invalid credentials', so the caller learns nothing about which accounts exist. A "
            "correct password with a wrong MFA code still fails. A correct password and code "
            "issue tok-asha-1; elevating it pops the old token, so the old one is no longer valid, "
            "and tok-asha-2 carries admin. Three failed attempts for ravi lock the account, and "
            "the fourth attempt is refused even with the right password and code - the lockout "
            "check runs first."
        ),
        "skeleton": '''def hash_password(password, salt=SALT):
    # TODO: memory-hard KDF, not plain sha256
    ...


def login(user, password, code=None):
    # TODO: lockout check, constant-time verify, MFA, session issuance
    ...


def elevate(token):
    # TODO: rotate the session on privilege change
    ...
''',
        "implementation": '''import hashlib
import hmac

SALT = b"demo-salt"
PASSWORDS = {"asha": "correct horse", "ravi": "battery staple"}
MFA = {"asha": "654321", "ravi": "111111"}


def hash_password(password, salt=SALT):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 20_000).hex()


STORED = {user: hash_password(pw) for user, pw in PASSWORDS.items()}
DUMMY = hash_password("no such user")
sessions = {}
failures = {}
counter = 0


def login(user, password, code=None):
    global counter
    if failures.get(user, 0) >= 3:
        return "locked", None
    stored = STORED.get(user)
    supplied = hash_password(password)
    if stored is None or not hmac.compare_digest(supplied, stored):
        failures[user] = failures.get(user, 0) + 1
        return "invalid credentials", None
    if code != MFA[user]:
        failures[user] = failures.get(user, 0) + 1
        return "invalid credentials", None
    counter += 1
    token = f"tok-{user}-{counter}"
    sessions[token] = {"user": user, "mfa": True, "admin": False}
    failures[user] = 0
    return "ok", token


def elevate(token):
    global counter
    session = sessions.pop(token, None)
    if session is None:
        return None
    counter += 1
    new_token = f"tok-{session['user']}-{counter}"
    sessions[new_token] = {**session, "admin": True}
    return new_token


print(login("asha", "wrong"))
print(login("nobody", "wrong"))
print(login("asha", "correct horse", "000000"))
status, token = login("asha", "correct horse", "654321")
print(status, token, sessions[token])
admin = elevate(token)
print("old token still valid:", token in sessions)
print(admin, sessions[admin])
for attempt in range(3):
    print(login("ravi", "nope"))
print(login("ravi", "battery staple", "111111"))''',
        "line_notes": [
            "The KDF output is compared, never the password itself; the demo salt is fixed only for reproducibility.",
            "The generic message is identical for a wrong password and an unknown user: no account enumeration.",
            "compare_digest avoids leaking the match position through timing.",
            "MFA is checked only after the password succeeds, and a wrong code counts as a failure.",
            "The token is a key into a server-side store, which is what makes rotation and revocation possible.",
            "elevate pops the old token: a privilege change rotates the session instead of upgrading it in place.",
            "The lockout check runs before any credential work, so a locked account cannot be probed further.",
        ],
        "expected_output": """('invalid credentials', None)
('invalid credentials', None)
('invalid credentials', None)
ok tok-asha-1 {'user': 'asha', 'mfa': True, 'admin': False}
old token still valid: False
tok-asha-2 {'user': 'asha', 'mfa': True, 'admin': True}
('invalid credentials', None)
('invalid credentials', None)
('invalid credentials', None)
('locked', None)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users are randomly logged out, or a login always fails, with nothing in the log. For "
            "random logouts, check the session storage first: several app instances with "
            "in-memory sessions will lose a user on the next request unless sessions live in a "
            "shared store. Then the cookie attributes - domain, path, Secure, SameSite - because a "
            "cookie dropped on the redirect back from an identity provider looks like a logout. "
            "Then expiry: a short token with no refresh rotation expires silently, and clock skew "
            "makes a JWT 'expired' on one host and valid on another. For a login that always "
            "fails, inspect the hash encoding (hex vs base64), the salt handling, and whether the "
            "stored hash was produced with different KDF parameters. Never debug by logging the "
            "password or the token; log the outcome, the user id and the failure reason."
        ),
        "followups": [
            {
                "q": "Authentication versus authorization - why keep them separate?",
                "a": "Authentication answers 'who is this'; authorization answers 'may they do this'. Mixing them produces checks like 'is the user an admin' scattered in place of 'may this user approve this application', which cannot be audited or changed per resource. A clean identity at the edge plus explicit policy checks is easier to reason about and to test.",
            },
            {
                "q": "Why return the same error for a wrong password and an unknown user?",
                "a": "Different errors turn the login form into an account-enumeration oracle: an attacker learns which emails exist, then targets them for phishing or stuffing. The same message plus the same computational work - a dummy hash for unknown users - closes both the response and the timing channel. The cost is a slightly less helpful error for genuine typos.",
            },
            {
                "q": "Cookie session or bearer token?",
                "a": "A cookie session with httpOnly, Secure and SameSite protects the credential from XSS reads and needs CSRF protection; it is revocable server-side. A bearer token in JS is CSRF-free but readable by any XSS, and revocation needs a denylist or short expiry. Choose by which failure you can defend against better - and never store a bearer token in localStorage without accepting that trade.",
            },
            {
                "q": "How do you revoke a JWT?",
                "a": "You usually cannot revoke a self-contained token directly. Practical answers: keep expiry short and rotate refresh tokens, store a token version or session id per user and reject stale ones, or maintain a denylist for the remaining lifetime. That is why many systems keep a server-side session even when the token is signed.",
            },
            {
                "q": "Is account lockout always good?",
                "a": "No. It stops online guessing and lets an attacker lock a known user out. Exponential backoff, per-IP and per-account rate limits, MFA and anomaly detection usually give better protection with less denial-of-service. If you lock, make the unlock path (time-based or verified recovery) predictable.",
            },
        ],
        "spoken_answer": (
            "Authentication proves identity; authorization decides what that identity may do, and "
            "the second is only as trustworthy as the first. I hash passwords with a memory-hard "
            "KDF and a per-user salt, compare in constant time, return one generic error and do "
            "the same work for unknown users. I add MFA, rate-limit and back off, and issue a "
            "server-side session in an httpOnly, SameSite cookie so it can be revoked. Sessions "
            "rotate on login and on privilege change, and sensitive actions re-authenticate. The "
            "trade-offs are friction versus risk, cookies versus bearer tokens, and lockout versus "
            "denial of service. Password reset and recovery codes are part of the surface, not an "
            "afterthought."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py guards every request with a loopback check. Is that authentication?",
                "a": "No - it is a network boundary standing in for authentication. LOCAL_HOSTS covers 127.0.0.1, ::1, localhost and the test client, and anything else gets 403. docs/SECURITY.md section 9 is explicit: there is no login because there is no remote access by default. That is a deliberate design for a single-user local app, not a claim that authentication is unnecessary.",
            },
            {
                "q": "Remote access needs ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN. What does the code do when the token is empty?",
                "a": "It refuses: it returns 403 saying remote access needs REMOTE_UI_TOKEN set on the server. That is failing closed - an environment flag alone can never expose the dashboard. When a token exists, it is compared with secrets.compare_digest against a query parameter, cookie or bearer header, and the cookie it sets is httpOnly, SameSite=Lax, 30 days.",
            },
            {
                "q": "Why is a compare_digest comparison used instead of ==?",
                "a": "== can return early at the first differing byte, which leaks information about the token through timing. compare_digest takes the same time regardless of where the mismatch is. For a local dashboard the risk is small, but the pattern is correct and cheap, and it is the same reason the demo compares password hashes that way.",
            },
            {
                "q": "docs/SECURITY.md says remote use should sit behind a VPN or reverse proxy with authentication. Why doesn't the app provide multi-user auth?",
                "a": "Because it is a single-user local tool, and building a multi-user identity system would add a large attack surface for a deployment it does not have. The honest design is to state the boundary: localhost by default, a shared token if you insist on remote, and real authentication in the layer you put in front. Pretending a shared token is multi-user auth would be worse.",
            },
            {
                "q": "Why do approvals exist at all, from an authentication standpoint?",
                "a": "Because the dashboard can approve applications and read personal documents - docs/SECURITY.md section 9 compares it to a password manager. The approval queue in section 3 ensures ambiguous or sensitive questions (salary, relocation, criminal record) are answered by a human, and application_logs records who decided and when. The human decision is only auditable if the human's identity is established.",
            },
        ],
        "exercise": (
            "Run the code. Then break the lockout on purpose - reset failures between attempts - "
            "and explain what an attacker gains. Then remove the MFA check and see which output "
            "lines change."
        ),
        "common_errors": [
            "Storing passwords in plaintext or with a reversible encryption.",
            "Different error messages for unknown users and wrong passwords.",
            "No rate limit or lockout on the login endpoint.",
            "Keeping the same session after login or after a privilege change.",
            "Trusting a token without verifying signature, algorithm, issuer, audience and expiry.",
            "Logging passwords, tokens or full auth headers.",
        ],
        "modifications": [
            "Add a dummy KDF call for unknown users and reason about the timing difference.",
            "Replace the fixed lockout with exponential backoff and compare the behaviour.",
            "Add an expiry timestamp to each session and reject an expired one.",
            "Add a password-reset flow with a single-use, expiring token - and test re-use.",
        ],
        "challenge": (
            "Threat-model the dashboard: list what an attacker could do with a stolen session, "
            "with a stolen REMOTE_UI_TOKEN, and with local machine access. For each, name the "
            "control that helps and the control that is honestly missing."
        ),
        "interview": [
            {"q": "Walk me through a secure login flow.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Cookie sessions or JWT - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent account enumeration?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-xss": {
        "depth": "full",
        "intro": (
            "In one sentence: cross-site scripting is untrusted data being interpreted as code by "
            "the browser, so the fix is context-aware output encoding at the sink - not stripping "
            "words from the input. This topic covers stored, reflected and DOM XSS, the encoding "
            "matrix, working code with attack payloads, a sanitizer that fails, a debugging case "
            "and the follow-ups."
        ),
        "what": (
            "XSS happens when data from an attacker reaches a browser context that treats it as "
            "markup or code: HTML text, an attribute, a script block, a URL, CSS. It comes in "
            "three shapes: stored (the payload is saved and served to others), reflected (it "
            "comes back in the same response, often from a parameter) and DOM-based (client-side "
            "code writes untrusted data into a dangerous sink such as innerHTML)."
        ),
        "why": (
            "A script running in your origin acts with the user's authority: it can read the DOM, "
            "send requests with their cookies, exfiltrate data, change what they see and phish them "
            "convincingly. Server-side authorization does not help, because the request comes from "
            "the user's own browser. It is consistently among the most common web vulnerabilities "
            "because every place that echoes data is a potential sink."
        ),
        "where": [
            "Comments, names and profile fields rendered in HTML",
            "Job descriptions and other scraped text shown in a dashboard",
            "Search terms echoed into a results page or error message",
            "URLs used in href or src attributes",
            "Markdown and rich-text editors",
            "Client-side code that writes data into innerHTML",
        ],
        "how": [
            "Encode at output, for the exact context: HTML text, attribute, JavaScript string, URL, CSS.",
            "Keep framework autoescaping on and treat every |safe or bypass as a reviewed exception.",
            "Avoid innerHTML and eval; use textContent, createElement and JSON APIs.",
            "If rich HTML is a requirement, sanitize it with a maintained allow-list library, not a regex.",
            "Validate URL schemes to http/https before putting a value in href or src - quoting alone does not stop javascript:.",
            "Set cookies httpOnly (and Secure, SameSite) so a successful XSS cannot read them.",
            "Add Content-Security-Policy as defence in depth, not as the primary fix.",
            "Render markdown through a sanitizer, and test with a payload corpus in every context.",
        ],
        "tradeoffs": [
            "Escaping everything is safe but cannot render rich text; sanitizing enables formatting with a larger attack surface.",
            "A strict CSP breaks inline scripts and third-party widgets; a loose one protects little.",
            "Sanitizing on input looks convenient and destroys data - you cannot know the output context yet; encode on output instead.",
            "Client-side rendering moves the sink into JS, where innerHTML is one habit away.",
            "httpOnly cookies reduce XSS impact on the token but do not stop the script from acting in the page.",
        ],
        "architecture": [
            "input -> store raw (validate length/type, do not destroy) -> render with a context-specific encoder -> HTML parser -> browser",
            "contexts: element text, attribute value, JS string, URL, CSS - each needs its own encoding",
            "defence in depth: CSP, httpOnly cookies, sanitized rich text, trusted types where available",
            "tests: a payload corpus rendered through every template context, asserting no executable output",
        ],
        "worked_example": (
            "Three payloads are rendered in five contexts. In raw HTML the img payload becomes a "
            "live element and the script payload executes. html.escape neutralises both as text. "
            "In an attribute, html.escape(quote=True) also escapes the quotes that would break out. "
            "In a JavaScript string, json.dumps plus escaping '<' prevents a closing script tag. "
            "In a URL, quote() percent-encodes everything. The naive script-tag stripper still "
            "lets the img onerror payload through, and misses a closing tag written as "
            "'</script >' - proof that blocklists lose."
        ),
        "skeleton": '''def safe_html(text):
    # TODO: escape for an HTML text context
    ...


def safe_attr(text):
    # TODO: escape quotes as well
    ...


def safe_js(text):
    # TODO: encode as a JS string without a closing script tag
    ...


def safe_url(text):
    # TODO: percent-encode for a query parameter
    ...
''',
        "implementation": '''import html
import json
import re
from urllib.parse import quote

ATTACKS = [
    '<img src=x onerror=alert(1)>',
    '"><script>alert(document.cookie)</script>',
    "'; alert(1); //",
]


def unsafe(text):
    return f"<div class='comment'>{text}</div>"


def safe_html(text):
    return f"<div class='comment'>{html.escape(text)}</div>"


def safe_attr(text):
    return f'<a title="{html.escape(text, quote=True)}">profile</a>'


def safe_js(text):
    payload = json.dumps(text).replace("<", "\\\\u003c")
    return f"<script>const comment = {payload};</script>"


def safe_url(text):
    return f'<a href="/search?q={quote(text, safe="")}">search</a>'


for attack in ATTACKS:
    print("payload:", attack)
    print("  unsafe:", unsafe(attack))
    print("  html:  ", safe_html(attack))
    print("  attr:  ", safe_attr(attack))
    print("  js:    ", safe_js(attack))
    print("  url:   ", safe_url(attack))

print("naive sanitizer (strip script tags):")
for attack in ATTACKS + ["<script>alert(1)</script >"]:
    stripped = re.sub(r"<script.*?</script>", "", attack, flags=re.S | re.I)
    dangerous = bool(re.search(r"<(script|img|svg|iframe)|on\\w+\\s*=", stripped, re.I))
    print(f"  {attack!r} -> {stripped!r} dangerous={dangerous}")''',
        "line_notes": [
            "The unsafe renderer is the control: it shows what the browser would execute.",
            "html.escape handles text contexts; quote=True adds the quote characters an attribute needs.",
            "json.dumps makes a valid JS string, and escaping '<' stops a payload from closing the script element.",
            "quote with safe='' percent-encodes the whole value for a URL parameter.",
            "The naive sanitizer only knows script tags, so event handlers survive and a space before '>' defeats it.",
        ],
        "expected_output": """payload: <img src=x onerror=alert(1)>
  unsafe: <div class='comment'><img src=x onerror=alert(1)></div>
  html:   <div class='comment'>&lt;img src=x onerror=alert(1)&gt;</div>
  attr:   <a title="&lt;img src=x onerror=alert(1)&gt;">profile</a>
  js:     <script>const comment = "\\u003cimg src=x onerror=alert(1)>";</script>
  url:    <a href="/search?q=%3Cimg%20src%3Dx%20onerror%3Dalert%281%29%3E">search</a>
payload: "><script>alert(document.cookie)</script>
  unsafe: <div class='comment'>"><script>alert(document.cookie)</script></div>
  html:   <div class='comment'>&quot;&gt;&lt;script&gt;alert(document.cookie)&lt;/script&gt;</div>
  attr:   <a title="&quot;&gt;&lt;script&gt;alert(document.cookie)&lt;/script&gt;">profile</a>
  js:     <script>const comment = "\\">\\u003cscript>alert(document.cookie)\\u003c/script>";</script>
  url:    <a href="/search?q=%22%3E%3Cscript%3Ealert%28document.cookie%29%3C%2Fscript%3E">search</a>
payload: '; alert(1); //
  unsafe: <div class='comment'>'; alert(1); //</div>
  html:   <div class='comment'>&#x27;; alert(1); //</div>
  attr:   <a title="&#x27;; alert(1); //">profile</a>
  js:     <script>const comment = "'; alert(1); //";</script>
  url:    <a href="/search?q=%27%3B%20alert%281%29%3B%20%2F%2F">search</a>
naive sanitizer (strip script tags):
  '<img src=x onerror=alert(1)>' -> '<img src=x onerror=alert(1)>' dangerous=True
  '"><script>alert(document.cookie)</script>' -> '">' dangerous=False
  "'; alert(1); //" -> "'; alert(1); //" dangerous=False
  '<script>alert(1)</script >' -> '<script>alert(1)</script >' dangerous=True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report says user content is escaped, yet a payload still fires. Inspect the sink "
            "before changing the encoder: is the value landing in HTML text, an attribute, a "
            "script block, an href, or inside innerHTML? Then check for double encoding - escaping "
            "on input and inserting the result with innerHTML turns entities back into live "
            "markup. Check href values for a javascript: scheme: quoting does not remove it. Check "
            "for a |safe filter, a markdown renderer, or an internal source everyone trusts (job "
            "descriptions from the internet are not trusted). Reproduce with a harmless payload "
            "that writes to document.title instead of alert, fix at the sink, add the exact "
            "payload as a regression test, and add a CSP so the next miss is not a full compromise."
        ),
        "followups": [
            {
                "q": "Why encode on output instead of sanitizing on input?",
                "a": "Because the correct encoding depends on where the value will be used, and at input time you do not know. Escaping for HTML text and then inserting into a JavaScript string is still wrong. Storing raw data also keeps it usable for non-HTML outputs such as CSV or PDF. Validate type and length on input, encode at every output.",
            },
            {
                "q": "What is the difference between escaping and sanitizing?",
                "a": "Escaping converts every special character so nothing can be interpreted as markup - correct for plain text. Sanitizing parses the input and keeps an allow-listed subset of HTML - necessary when you intentionally render rich text. Sanitizing with regex is not sanitizing; use a maintained parser-based library and keep it updated.",
            },
            {
                "q": "Does httpOnly stop XSS?",
                "a": "No. It stops the injected script from reading the cookie, which limits token theft, but the script still runs in the page: it can read the DOM, send requests with the session cookie attached, and change what the user sees. httpOnly reduces impact; output encoding and CSP address the cause.",
            },
            {
                "q": "What is DOM-based XSS and how does it differ?",
                "a": "The payload never has to reach the server: client-side code reads a source (location, localStorage, a fetched field) and writes it into a dangerous sink (innerHTML, eval, document.write). Server-side escaping is irrelevant because the browser creates the markup after the response. The fix is at the sink: textContent, createElement, or a sanitizer.",
            },
            {
                "q": "Where does CSP fit?",
                "a": "As defence in depth: it restricts where scripts may load from and blocks inline script, so a missed encoding is contained. It is not the primary fix, because a CSP that still allows inline or 'unsafe-eval' protects little, and a broken page from an over-strict policy gets disabled. Deploy it in report-only mode first, then tighten.",
            },
        ],
        "spoken_answer": (
            "XSS is data being treated as code by the browser - stored, reflected or DOM-based. "
            "The fix is context-aware output encoding: HTML text, attributes, JS strings, URLs and "
            "CSS each need different treatment, and frameworks' autoescaping should stay on. "
            "innerHTML and eval are the usual DOM sinks; textContent and createElement replace "
            "them. Rich text needs a maintained sanitizer, not a regex. URLs need scheme "
            "validation, because quoting does not stop javascript:. httpOnly cookies and CSP limit "
            "the damage but do not fix the cause. I would test with payloads in every context, and "
            "treat the browser the same way I treat the model: untrusted data stays data."
        ),
        "project_drill": [
            {
                "q": "The dashboard templates render values with {{ ... }} and no |safe filter appears in app/api/templates. Why is opt-out escaping the right default?",
                "a": "Because forgetting to escape is the common failure, and autoescaping makes the safe path the easy one. Jinja escapes &, <, >, \" and ' in HTML contexts, so a job title or log message cannot become markup. A |safe is then an explicit, greppable, reviewable exception instead of an invisible omission.",
            },
            {
                "q": "activity.html renders entry.message from ApplicationLog. Where does that text come from, and what would |safe change?",
                "a": "log_event in app/tracking/service.py writes it, and the message can contain exception text, page evidence or other content influenced by a job page. Autoescape shows it as text. With |safe, any HTML in that message would execute in the dashboard origin - and logs are exactly the kind of 'internal' data people forget is untrusted.",
            },
            {
                "q": "app/api/static/app.js uses textContent for the copy button. Why does that matter for XSS?",
                "a": "textContent assigns text; innerHTML parses markup. The moment a value from the page or an API is concatenated into innerHTML, it becomes a DOM-XSS sink. Using textContent for a label is the small, correct habit that scales - the vulnerability is usually one convenient innerHTML away.",
            },
            {
                "q": "docs/SECURITY.md section 6 treats job descriptions as untrusted input for prompt injection. How is XSS the browser-side analogue?",
                "a": "Both are injection: data crossing into an interpreter that cannot tell it from instructions. The model prompt and the HTML parser are the two interpreters. The repo's answer is the same in both cases - deterministic scoring stays authoritative, the LLM only extracts fields, and form values come from the profile, not the page; in the browser, the analogue is encoding at the sink rather than trusting the source.",
            },
            {
                "q": "The remote-access cookie is httpOnly and SameSite=Lax, but no Content-Security-Policy header is set in the app. How honest should the README be about that?",
                "a": "Fully honest: httpOnly limits what an XSS can steal and SameSite limits cross-site sending, but neither stops an injected script from acting in the page, and CSP would be the missing second layer. The app also renders job URLs into href attributes - escaping stops attribute breakout but does not validate the URL scheme. These are real gaps to state, not to hide behind a 'secure' label.",
            },
        ],
        "exercise": (
            "Run the code. Then add a payload that breaks out of a single-quoted attribute, such as "
            "' onmouseover='alert(1), and check which renderer contains it. Then change "
            "safe_js to use json.dumps alone, without escaping '<', and explain what could close "
            "the script element."
        ),
        "common_errors": [
            "Sanitizing input with a regex and calling it safe.",
            "Using innerHTML with data from an API or the page.",
            "Escaping for HTML and then inserting into a JavaScript string or URL.",
            "Putting an unvalidated URL into href - javascript: is not stopped by quoting.",
            "Assuming httpOnly or CSP fixes XSS instead of limiting its impact.",
            "Double encoding: escaping and then decoding via innerHTML.",
        ],
        "modifications": [
            "Add a javascript: URL payload and show that quoting alone leaves it dangerous; add a scheme check.",
            "Add a markdown-style renderer that allows <b> and strips everything else with an allow-list.",
            "Add a CSP line to the output and decide which scripts it would break.",
            "Turn the payload matrix into a test that asserts no raw payload appears in any rendered context.",
        ],
        "challenge": (
            "Write a context matrix - text, attribute, JS string, URL, CSS - with one payload per "
            "context, the correct encoder for each, and a test that fails if any context is left "
            "unencoded. Then add a CSP that would block the remaining mistakes without breaking "
            "the dashboard's own scripts."
        ),
        "interview": [
            {"q": "What are the three types of XSS and how do you fix each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is escaping not enough in every context?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Does httpOnly or CSP prevent XSS?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
