"""Deep-topic blueprints, batch AT: SQL index and schema design, probability,
distributions, descriptive statistics and backfills.

Six full-depth entries for topics that were still on the guided path. Each
follows the hand-written format: the mechanism, real trade-offs, a runnable
example with its exact output, a debugging case, five answered follow-ups, a
spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-indexes": {
        "depth": "full",
        "intro": (
            "In one sentence: a composite index is a sorted list of rows ordered by its columns "
            "from left to right, so it can seek only on a prefix of that order - and it can answer "
            "a query without touching the table when it already contains every column the query "
            "needs. This lesson covers the leftmost-prefix rule, covering indexes, why ORDER BY "
            "sometimes still sorts, a runnable SQLite example, a debugging case and the follow-ups."
        ),
        "what": (
            "An index is an auxiliary B-tree keyed by one or more columns, storing each key with a "
            "pointer to the row. For a composite index (a, b, c) the entries are sorted by a, then "
            "by b, then by c. A predicate on a selects one contiguous range; a predicate on a and b "
            "selects a narrower range; a predicate on b alone is scattered across the whole index, "
            "so the engine cannot seek and must scan. A covering index contains every column the "
            "query reads, so the engine answers from the index and skips the table lookup entirely."
        ),
        "why": (
            "Because the difference between a seek and a scan is the difference between a page or "
            "two and the whole table, and because an index is not free: every INSERT, UPDATE and "
            "DELETE maintains every index on the table. The planner chooses an index only when its "
            "estimated cost beats a scan, so an index that exists is not an index that is used. "
            "Column order inside a composite index decides which queries it can serve at all - "
            "(profile_id, status, due_at) serves a profile filter, but not a status-only filter. "
            "Knowing this turns 'add an index' from a reflex into a measured hypothesis."
        ),
        "where": [
            "A revision queue filtered by profile and ordered by due date",
            "Foreign-key columns used by joins",
            "Dashboard filters such as saved or dismissed listings",
            "Deduplication lookups on a unique natural key such as url_hash",
            "ORDER BY and pagination on a large table",
            "Unique constraints, which are indexes with a rule attached",
        ],
        "how": [
            "Write down the query: equality predicates, range predicates, ORDER BY, and the columns it selects.",
            "Put equality columns first, then the range or sort column - the leftmost prefix is the only part that can be sought.",
            "Check whether the index covers the selected columns; if it does, the table lookup disappears.",
            "Read EXPLAIN QUERY PLAN (SQLite) or EXPLAIN ANALYZE (PostgreSQL): SEARCH means a seek, SCAN means a full pass, USE TEMP B-TREE means a sort.",
            "Estimate selectivity: an index on a column where most rows match usually loses to a scan.",
            "Measure the write cost too: each extra index slows inserts and updates and takes space.",
            "Remove indexes no query uses; the planner has more choices than it needs."
        ],
        "tradeoffs": [
            "Read speed vs write speed: every index must be updated on every write to its table.",
            "Storage: a wide composite index can approach the size of the table it indexes.",
            "Covering vs narrow: covering avoids table lookups but duplicates more columns and costs more writes.",
            "Selectivity: a high-cardinality predicate benefits; a boolean where half the rows match usually does not.",
            "Index order: one composite index can serve many queries by prefix, but only one order - the wrong order serves nothing.",
            "More indexes give the planner more options, including bad ones; unused indexes are pure overhead.",
        ],
        "architecture": [
            "table heap: the rows, read page by page",
            "B-tree index: sorted key entries -> row ids",
            "planner statistics: row counts, distinct values and histograms",
            "cost model: estimated pages for a scan vs seeks plus row fetches",
            "chosen plan: SCAN, SEARCH ... USING INDEX, or SEARCH ... USING COVERING INDEX",
            "execution: seeks the range, walks it, fetches rows only when a column is not covered",
        ],
        "worked_example": (
            "2,000 revisions, 5 profiles, so 400 rows per profile; status is open for two rows in "
            "three, about 1,334 open rows. With ix_rev_queue(profile_id, status, due_at): the query "
            "profile_id = 3 seeks 400 entries and count(*) is covered. The query status = 'open' "
            "matches two thirds of the table: there is no seek, SQLite scans the narrower covering "
            "index instead of the table. ORDER BY due_at with only profile_id filtered still needs a "
            "sort, because inside a profile the index is ordered by status first; adding status = "
            "'open' makes due_at the leading remaining column and the sort disappears. Selecting "
            "due_at stays covered; selecting front forces a table lookup per match."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
# TODO: create revisions(id, profile_id, status, due_at, front)
# TODO: insert 2,000 rows and create ix_rev_queue(profile_id, status, due_at)


def plan(sql):
    return [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql)]


# TODO: print the plan for a leftmost filter, a two-column filter,
# a non-leftmost filter, an ORDER BY with and without the full prefix,
# a covered select and a non-covered select.
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute(
    "CREATE TABLE revisions ("
    "id INTEGER PRIMARY KEY, profile_id INTEGER, status TEXT, due_at TEXT, front TEXT)"
)
conn.executemany(
    "INSERT INTO revisions (profile_id, status, due_at, front) VALUES (?, ?, ?, ?)",
    [
        (i % 5, "open" if i % 3 else "done", f"2026-02-{i % 28 + 1:02d}", f"card {i}")
        for i in range(2000)
    ],
)
conn.execute("CREATE INDEX ix_rev_queue ON revisions(profile_id, status, due_at)")


def plan(sql):
    return [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql)]


print("leftmost:", plan("SELECT count(*) FROM revisions WHERE profile_id = 3"))
print("two columns:", plan("SELECT count(*) FROM revisions WHERE profile_id = 3 AND status = 'open'"))
print("skips leftmost:", plan("SELECT count(*) FROM revisions WHERE status = 'open'"))
print("order by:", plan("SELECT front FROM revisions WHERE profile_id = 3 ORDER BY due_at LIMIT 3"))
print("order by, full prefix:", plan("SELECT front FROM revisions WHERE profile_id = 3 AND status = 'open' ORDER BY due_at LIMIT 3"))
print("covered:", plan("SELECT due_at FROM revisions WHERE profile_id = 3 AND status = 'open' ORDER BY due_at"))
print("not covered:", plan("SELECT front FROM revisions WHERE profile_id = 3 AND status = 'open'"))
print("unindexed:", plan("SELECT count(*) FROM revisions WHERE front = 'card 7'"))""",
        "line_notes": [
            "EXPLAIN QUERY PLAN names the access method: SEARCH is a seek, SCAN is a full pass, USE TEMP B-TREE is a sort.",
            "The first two plans are covering: count(*) needs no table column, and the index has all the filter columns.",
            "SCAN revisions USING COVERING INDEX is still a scan - status is not a prefix, so there is no range to seek; the index is just narrower than the table.",
            "ORDER BY due_at with only profile_id filtered still sorts, because inside a profile the index is ordered by status before due_at.",
            "Adding status = 'open' makes due_at the leading remaining column, and the temp B-tree disappears.",
            "SELECT due_at is covered by the index; SELECT front is not, so every match costs a table lookup.",
            "The unindexed column falls back to a plain table scan.",
        ],
        "expected_output": """leftmost: ['SEARCH revisions USING COVERING INDEX ix_rev_queue (profile_id=?)']
two columns: ['SEARCH revisions USING COVERING INDEX ix_rev_queue (profile_id=? AND status=?)']
skips leftmost: ['SCAN revisions USING COVERING INDEX ix_rev_queue']
order by: ['SEARCH revisions USING INDEX ix_rev_queue (profile_id=?)', 'USE TEMP B-TREE FOR ORDER BY']
order by, full prefix: ['SEARCH revisions USING INDEX ix_rev_queue (profile_id=? AND status=?)']
covered: ['SEARCH revisions USING COVERING INDEX ix_rev_queue (profile_id=? AND status=?)']
not covered: ['SEARCH revisions USING INDEX ix_rev_queue (profile_id=? AND status=?)']
unindexed: ['SCAN revisions']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A revision-queue endpoint got slow. The plan shows SEARCH ... USING INDEX ix_rev_queue, "
            "so the first conclusion is 'the index works'. But the same plan also shows USE TEMP "
            "B-TREE FOR ORDER BY, and the query fetches 400 rows with a table lookup each. Diagnose "
            "in order: (1) how many rows match this parameter, and how many table lookups follow; "
            "(2) is every predicate on a leftmost prefix; (3) does the ORDER BY match the index order "
            "given the equality predicates; (4) is the index covering for the selected columns; "
            "(5) would a different column order or a partial index serve this query better. Measure "
            "the same query with the same parameters before and after each change. Never drop an "
            "index because one run looked slow - and never keep one because a plan mentions it."
        ),
        "followups": [
            {
                "q": "Why can an index on (profile_id, status, due_at) not serve ORDER BY due_at when only profile_id is filtered?",
                "a": "Because the index is sorted by profile_id, then status, then due_at. Within one profile, rows are grouped by status, so due_at is not globally ordered: 'done' rows with a late due date can precede 'open' rows with an early one. The engine would have to merge several sorted runs, so it sorts instead. Add equality on status and the remaining order is due_at, which the index provides for free.",
            },
            {
                "q": "What is a covering index, and when is it worth the extra width?",
                "a": "An index that contains every column the query reads, so the engine never visits the table. It is worth it for a hot, read-heavy query whose table lookup dominates - the index is wider and costs more on writes, so it earns its place only when that query runs often or scans many rows. In the demo, count(*) and SELECT due_at are covered; SELECT front is not.",
            },
            {
                "q": "Why is SCAN revisions USING COVERING INDEX still a scan?",
                "a": "Because a scan means the engine visits entries in order without being able to jump to a range. The predicate is on status, which is not the leftmost column, so matching entries are spread across the whole index. SQLite still prefers scanning the index to scanning the table because the index is narrower - but the work grows with the table, exactly like a table scan.",
            },
            {
                "q": "When does a boolean column deserve an index?",
                "a": "Almost never on its own: with two values, one of them is at least half the rows, so the planner usually scans. It can pay off when the filter is highly skewed (1% saved, 99% not) and the query always uses that filter, or better as a partial index: CREATE INDEX ... WHERE saved_by_user = 1 keeps only the interesting rows and stays small. The dashboard's saved/dismissed filters are exactly that shape.",
            },
            {
                "q": "How do you find indexes that cost more than they return?",
                "a": "Compare each index with the real query workload: read the plans of the slow and frequent queries, and check usage counters where the engine exposes them (PostgreSQL's pg_stat_user_indexes). An index with zero scans still pays on every write and in storage. Before dropping one, measure on a copy: the plan and the latency of the queries that might have used it. Keep the decision with the measurement attached.",
            },
        ],
        "spoken_answer": (
            "An index is a sorted structure from key values to rows. For a composite index the sort is "
            "by the columns in order, so the engine can seek only on a leftmost prefix - a filter on a "
            "later column alone cannot use the order and falls back to scanning, possibly scanning the "
            "narrower index. A covering index contains all selected columns and avoids the table "
            "lookup. The cost is on writes and storage: every index is maintained on every insert, "
            "update and delete, and low-selectivity indexes rarely repay it. So the workflow is: find "
            "the slow query, read the plan, check selectivity and coverage and prefix, try the smallest "
            "change, and re-measure. In the demo I show a seek, a scan that is still covering, a sort "
            "that disappears once the full prefix is filtered, and a covered versus non-covered select."
        ),
        "project_drill": [
            {
                "q": "In app/db/models.py, discovered_jobs.url_hash is declared unique=True and index=True, and app/discovery/service.py looks a job up by url_hash on every ingest. Why both?",
                "a": "Uniqueness is the business rule: one row per canonical URL. The index is the mechanism that enforces it and makes the per-ingest lookup a seek instead of a scan. In SQLAlchemy, unique=True plus index=True produces a unique index rather than a separate constraint and index, so one structure does both jobs. Without the index every discovered listing would scan the table to check for a duplicate.",
            },
            {
                "q": "job_match_scores has UniqueConstraint('job_id', 'profile_id', 'score_version') and also index=True on job_id and profile_id. Which index is redundant, and which is not?",
                "a": "The standalone job_id index is redundant: job_id is the leftmost column of the unique composite index, so job_id-only lookups are served by it. The profile_id index is not redundant: profile_id is the second column, so a profile-only query cannot use the composite order. Measure before dropping anything, but that is the prefix rule applied to a real schema.",
            },
            {
                "q": "Why does app/db/base.py set PRAGMA busy_timeout=30000 and journal_mode=WAL on every SQLite connection?",
                "a": "WAL lets readers keep reading while one writer is active, so dashboard reads do not block on a scoring run. busy_timeout makes a second writer wait up to 30 seconds instead of failing immediately with 'database is locked'. Both matter more as indexes grow, because each write must update every index: a long write transaction holds the lock longer. That is also why the pipeline commits in batches rather than once at the end.",
            },
            {
                "q": "app/db/models.py indexes source_key, title, verification_status, eligibility_verdict, saved_by_user and dismissed_by_user. How would you decide whether each index earns its keep?",
                "a": "For each one, find the queries that filter or order by that column. A title index serves equality or prefix search, but not a leading-wildcard LIKE '%x%' - if that is how search works, the index is write overhead only. A boolean index helps only when the filter is selective. The decision is per workload: read the plans of real queries, check whether the index appears, and compare write cost. Existence in the model file is not evidence of use.",
            },
            {
                "q": "Why does JobMatchScore keep index=True on the foreign keys when the relationship already implies a join?",
                "a": "A foreign key is a constraint, not an index - SQLite and many engines do not create one automatically. The join and the ON DELETE CASCADE both look rows up by job_id, and deleting a job otherwise scans the child table per parent row. The index makes the join and the cascade cheap; the constraint only enforces that the value exists.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then replace the index with "
            "CREATE INDEX ix_rev_queue ON revisions(profile_id, due_at) and predict which of the "
            "eight plans change before re-running. Finally add status back as a second column and "
            "explain why the ORDER BY plan changed again."
        ),
        "common_errors": [
            "Reading the list of indexes instead of the query plan",
            "Expecting a composite index to serve filters in any column order",
            "Forgetting that each non-covered match costs a table lookup",
            "Adding an index for a predicate that matches most rows",
            "Never removing indexes that no query uses",
        ],
        "modifications": [
            "Create a partial index WHERE status = 'open' and compare the plan for the open-only query.",
            "Run ANALYZE and see whether the planner changes any plan.",
            "Replace the composite index with two single-column indexes and compare every plan.",
        ],
        "challenge": (
            "Given three real queries - the revision queue, a dashboard count and a history page - "
            "design the smallest set of indexes that serves all three, and defend each choice with a "
            "plan and a write-cost argument."
        ),
        "interview": [
            {"q": "When does an index make a query slower?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain the leftmost-prefix rule with an example.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is a covering index and why does it help?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-practical-database": {
        "depth": "full",
        "intro": (
            "In one sentence: schema design is deciding which facts live in which table, which "
            "rules the database itself enforces, and which indexes the real queries need - before "
            "the first row exists. This lesson works through a small jobs-and-scores schema: keys, "
            "foreign keys, CHECK and UNIQUE constraints, cascade behaviour, a runnable SQLite "
            "example, a debugging case and the follow-ups."
        ),
        "what": (
            "A schema is the set of tables, columns, types, keys, constraints and indexes that define "
            "what a database can store. Normalisation gives each fact one home; keys identify rows; "
            "foreign keys connect them; CHECK, UNIQUE and NOT NULL constrain values; indexes make the "
            "access paths fast. The schema is a contract: application code comes and goes, but every "
            "writer - a script, a dashboard, a migration - meets the same constraints."
        ),
        "why": (
            "Because data outlives code, and application-level checks are suggestions while database "
            "constraints are guarantees. A service can forget a check, a second process can race "
            "between SELECT and INSERT, a manual SQL fix can bypass everything. A unique constraint "
            "or a foreign key cannot be bypassed. The cost is real - every constraint is work on "
            "writes, cascades can delete more than expected, and a bad constraint is expensive to "
            "remove - so each one should encode a fact you are willing to defend, and the schema "
            "should be tested like code."
        ),
        "where": [
            "Job listings deduplicated by a canonical URL hash",
            "Applications with a unique row per job and profile",
            "Score versions per job, each bounded to a 0-100 scale",
            "Audit logs that must survive the row they describe",
            "Coach progress rows keyed by profile and topic",
            "Additive migrations that upgrade an existing SQLite database in place",
        ],
        "how": [
            "List the entities and the facts each one owns; one table per entity, one fact per column.",
            "Pick a surrogate primary key for stable references, then add the natural unique key that defines identity (url_hash, profile plus version).",
            "Add foreign keys and say explicitly what a delete does: CASCADE when the child is meaningless without the parent, RESTRICT when it must not happen, SET NULL when the child outlives it.",
            "Add CHECK constraints for ranges and invariants, and NOT NULL for every column that must always have a value.",
            "Normalise until each fact has one home, then denormalise only with a measured read reason.",
            "Derive indexes from actual query patterns, not from every column that might be filtered.",
            "Evolve with additive migrations: add nullable or defaulted columns, backfill, switch reads, then contract.",
            "Test the constraints by inserting bad rows on purpose and asserting the failure."
        ],
        "tradeoffs": [
            "Database constraints vs application validation: the database cannot be bypassed, but its errors are less friendly and changing it needs a migration.",
            "Surrogate vs natural keys: an integer key is stable and compact for joins; the natural key is what users and dedupe actually mean - keep both.",
            "CASCADE vs RESTRICT vs SET NULL: automatic cleanup versus a loud failure versus an orphan that keeps its history.",
            "Normalised vs denormalised: fewer anomalies versus fewer joins; analytics warehouses denormalise deliberately.",
            "Enum table vs string column: enforced values versus easy evolution; a CHECK is the middle ground.",
            "Every index speeds some read and slows every write; every constraint protects some invariant and adds write work.",
        ],
        "architecture": [
            "tables: entities and their columns",
            "keys: primary key for identity, unique constraints for natural identity",
            "relationships: foreign keys plus an explicit delete action",
            "checks: ranges, allowed values and invariants enforced by the engine",
            "indexes: the access paths the queries actually use",
            "migration ledger: schema_migrations records what has been applied",
            "service layer: transactions, state machines and user-facing errors on top",
        ],
        "worked_example": (
            "One job, many score versions. jobs.url_hash is UNIQUE, so the same listing cannot be "
            "inserted twice. scores has UNIQUE(job_id, version), so v1 exists once per job but many "
            "versions coexist; CHECK total BETWEEN 0 AND 100 rejects an impossible score; and "
            "job_id REFERENCES jobs(id) ON DELETE CASCADE means a score cannot outlive its job. The "
            "demo inserts one valid job and score, then three bad rows: a duplicate (job_id, v1), a "
            "total of 140, and an orphan job_id of 999. Each fails at a different layer - unique, "
            "check, foreign key - and the error names it. Deleting the job leaves zero scores, but "
            "only because PRAGMA foreign_keys is ON."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")
# TODO: CREATE TABLE jobs(id, url_hash UNIQUE, company, title)
# TODO: CREATE TABLE scores(id, job_id REFERENCES jobs ON DELETE CASCADE,
#                           version, total CHECK (0 <= total <= 100),
#                           UNIQUE (job_id, version))
# TODO: insert one valid job and score
# TODO: try a duplicate, an out-of-range score and an orphan; print each error
# TODO: delete the job and print the remaining score count
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(
    \"\"\"
    CREATE TABLE jobs (
        id INTEGER PRIMARY KEY,
        url_hash TEXT NOT NULL UNIQUE,
        company TEXT NOT NULL DEFAULT '',
        title TEXT NOT NULL
    );
    CREATE TABLE scores (
        id INTEGER PRIMARY KEY,
        job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
        version TEXT NOT NULL,
        total REAL NOT NULL CHECK (total >= 0 AND total <= 100),
        UNIQUE (job_id, version)
    );
    CREATE INDEX ix_scores_job ON scores(job_id);
    \"\"\"
)
job_id = conn.execute(
    "INSERT INTO jobs (url_hash, company, title) VALUES (?, ?, ?)",
    ("h1", "Acme", "Data Analyst"),
).lastrowid
conn.execute("INSERT INTO scores (job_id, version, total) VALUES (?, ?, ?)", (job_id, "v1", 82.5))
for row, label in [
    ((job_id, "v1", 91.0), "duplicate"),
    ((job_id, "v2", 140.0), "out of range"),
    ((999, "v1", 70.0), "orphan"),
]:
    try:
        conn.execute("INSERT INTO scores (job_id, version, total) VALUES (?, ?, ?)", row)
    except sqlite3.IntegrityError as exc:
        print(f"{label} rejected: {exc}")
conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
print("scores after cascade:", conn.execute("SELECT count(*) FROM scores").fetchone()[0])""",
        "line_notes": [
            "PRAGMA foreign_keys = ON is per connection: SQLite defaults to OFF, so the foreign key is only enforced when it is set.",
            "url_hash UNIQUE gives deduplication and a fast lookup in one structure.",
            "UNIQUE (job_id, version) allows many versions per job but only one row per version.",
            "CHECK total >= 0 AND total <= 100 rejects impossible scores before a report ever sees them.",
            "Each bad insert fails for a different reason, and the message names the constraint that fired.",
            "ON DELETE CASCADE cleans up children when the parent goes - but only if the pragma is on; otherwise it silently does nothing.",
        ],
        "expected_output": """duplicate rejected: UNIQUE constraint failed: scores.job_id, scores.version
out of range rejected: CHECK constraint failed: total >= 0 AND total <= 100
orphan rejected: FOREIGN KEY constraint failed
scores after cascade: 0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Deleting one job left its scores behind. The foreign key declares ON DELETE CASCADE, so "
            "the declaration is not the problem. Check the connection first: SQLite has foreign keys "
            "OFF by default, and it is a per-connection setting, so a pooled connection may never have "
            "run the pragma. Then confirm the table really has the constraint with PRAGMA "
            "foreign_key_list(scores), and find rows that already violate it with PRAGMA "
            "foreign_key_check. Fix the connection setup (an event listener at connect time, as "
            "app/db/base.py does), clean the orphans in an explicit transaction, and add a regression "
            "test: insert a parent and child, delete the parent, assert the child is gone. Do not "
            "'fix' it by deleting children in application code only - the next writer bypasses that "
            "code."
        ),
        "followups": [
            {
                "q": "Why keep both a surrogate primary key and a natural unique key?",
                "a": "The surrogate key (an integer id) is stable, compact and never changes, which makes foreign keys and joins simple. The natural key (url_hash, or job plus version) is what the business means by identity and is what deduplication and upserts target. Using only the natural key makes every child row carry a long string; using only the surrogate lets duplicates in. Keeping both costs one extra index and buys correctness plus convenience.",
            },
            {
                "q": "When would you choose ON DELETE RESTRICT instead of CASCADE?",
                "a": "When deleting the parent should be a deliberate decision rather than a silent side effect - financial records, audit trails, anything where losing the child is worse than a failed delete. CASCADE is right when the child has no meaning alone (a score belongs to a job). SET NULL is for children that outlive the parent but should lose the link (a recruitment message after a job is deleted). The delete action is a statement about ownership.",
            },
            {
                "q": "Why is a CHECK constraint better than an application-level if?",
                "a": "It runs inside the same transaction as the write, for every writer, with no race. An application check can be skipped by a script, a second service, or a bug, and between checking and inserting another transaction may change the data. The CHECK is also visible in the schema, so a reviewer sees the invariant. The trade-off is a less friendly error and a migration to change it - which is why you keep the friendly validation in the app as well.",
            },
            {
                "q": "What is the difference between a UNIQUE constraint and a PRIMARY KEY in SQLite?",
                "a": "A PRIMARY KEY is the row's main identity: one per table, NOT NULL, and in SQLite an INTEGER PRIMARY KEY aliases the rowid. A UNIQUE constraint can appear many times per table, allows NULLs (and SQLite treats multiple NULLs as distinct), and creates a unique index. Both enforce uniqueness through an index; only the primary key defines the row identity used by foreign keys.",
            },
            {
                "q": "How would you change this schema without downtime on a live database?",
                "a": "Expand, migrate, contract: add the new column or table (nullable or with a default), deploy code that writes both shapes, backfill in batches, switch reads, then remove the old column in a later release. Every step must tolerate both old and new code running at once. On SQLite some changes require a table rebuild, so test the whole sequence on a copy and keep a backup. No down migration saves you from a bad forward one.",
            },
        ],
        "spoken_answer": (
            "Schema design is where I decide what the data means before code depends on it. I start "
            "with entities and facts, give each table a primary key, and add the natural unique key "
            "that defines identity - like a URL hash for a job. Then I write down relationships and "
            "what a delete does: cascade when the child cannot exist alone, restrict when deletion "
            "must be deliberate, set null when history should survive. CHECK and NOT NULL encode "
            "invariants that must hold for every writer, because application checks can be bypassed "
            "or raced. Indexes come from real queries, not from every column. I evolve the schema "
            "additively and test the constraints by inserting bad rows on purpose. The main trade-off "
            "is protection versus flexibility: each constraint is a guarantee and a cost."
        ),
        "project_drill": [
            {
                "q": "JobApplication has UniqueConstraint('job_id', 'profile_id'), yet app/tracking/service.py find_application already checks for an existing row. Why keep the database constraint?",
                "a": "Because check-then-insert is not atomic: two requests can both find nothing and both insert. The service check is a friendly early return; the constraint is the guarantee. It also documents the rule in the schema, so any other writer - a script, a test fixture - is held to it. The right pattern is both: the check for the normal path, the constraint for the race.",
            },
            {
                "q": "JobMatchScore and JobApplication use ondelete='CASCADE' on job_id, but RecruitmentMessage uses ondelete='SET NULL' for company_id and job_id. What does that difference say?",
                "a": "It encodes ownership. A score or an application has no meaning without its job, so it should disappear with it. A recruitment message is external evidence - an email that arrived from a company - and should survive even if the local job row is deleted; it only loses the link. The foreign key action is the ownership statement, and choosing it per relationship is the design work.",
            },
            {
                "q": "app/tracking/service.py enforces the status state machine from TRANSITIONS in Python, while job_applications.status is a plain String column. What does the database fail to guarantee?",
                "a": "That status is one of STATUSES and that each transition is legal. Raw SQL, an old script or a bug can write any string, and the DB will accept it. Options are a CHECK IN (...) constraint (needs a migration whenever the set changes), a statuses lookup table with a foreign key, or a trigger - each trades flexibility for enforcement. The current design keeps the state machine testable in Python but relies on every writer going through the service.",
            },
            {
                "q": "app/db/base.py applies COLUMN_MIGRATIONS by checking PRAGMA table_info first. Why is that safer than a single ALTER TABLE at startup?",
                "a": "Because init_db runs on every process start, so the migration must be idempotent: after the first run the column exists, and a blind ALTER would fail and stop the app. Checking existing columns makes it a no-op on later runs. It is also additive: existing rows are preserved, and a constant default lets old rows read a value without a rewrite on SQLite. The limit is that it handles only added columns - renames and drops still need a deliberate migration.",
            },
            {
                "q": "TimestampMixin stores naive UTC datetimes with default=utcnow and onupdate=utcnow. What are the consequences?",
                "a": "Every timestamp is comparable and the DB stores a simple DATETIME, which SQLite handles well; the cost is that the timezone is a convention, not a type, so a caller that inserts local time silently corrupts comparisons. Storing aware datetimes or an ISO string with an offset would make it explicit but complicates SQLite storage and comparisons. The convention must be documented and enforced at the boundary - one helper, not ad-hoc datetime.now().",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change ON DELETE CASCADE to RESTRICT, "
            "delete the job again, and read the error. Finally remove PRAGMA foreign_keys = ON and "
            "repeat: explain why the orphan insert succeeds and why the cascade does nothing."
        ),
        "common_errors": [
            "Declaring a foreign key and assuming SQLite enforces it without the pragma",
            "Relying on an application check for uniqueness",
            "Cascading deletes on data you wanted to keep",
            "Storing a list as a comma-separated string and calling it 1NF",
            "Adding a NOT NULL column without a default to a populated table",
            "Indexing every column and paying on every write",
        ],
        "modifications": [
            "Add a partial unique index on scores(job_id) WHERE version = 'latest'.",
            "Insert 10,000 scores and time the inserts with and without ix_scores_job.",
            "Add a statuses lookup table for a state column and a foreign key to it.",
        ],
        "challenge": (
            "Design the schema for one new feature - saved interview notes with tags and revisions - "
            "with keys, constraints, delete actions and the two indexes its queries need, then write "
            "the additive migration that adds it to an existing database."
        ),
        "interview": [
            {"q": "Design the tables for a job tracker. What are the keys and constraints?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you denormalise a schema?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you safely add a NOT NULL column to a live table?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-probability": {
        "depth": "full",
        "intro": (
            "In one sentence: probability assigns numbers between 0 and 1 to events so that "
            "conditional probability can update a belief with evidence - and the base rate is part "
            "of the evidence. This lesson covers conditional probability, independence, Bayes' "
            "theorem, expectation, a runnable base-rate example, a debugging case and the follow-ups."
        ),
        "what": (
            "A probability space is a set of outcomes, a set of events and a measure: every event "
            "gets a number in [0, 1], the whole space gets 1, and disjoint events add. A random "
            "variable maps outcomes to numbers, and its expectation is the probability-weighted "
            "average. Conditional probability restricts the space to the evidence: P(A|B) = "
            "P(A and B) / P(B). Independence means P(A and B) = P(A)P(B), equivalently P(A|B) = "
            "P(A). Bayes' theorem follows from the symmetry of the joint probability and turns "
            "P(evidence|hypothesis) into P(hypothesis|evidence)."
        ),
        "why": (
            "Because intuition fails exactly where the numbers matter: rare events, screening tests, "
            "classifiers, fraud and retrieval relevance. A 99% accurate test at 1% prevalence leaves "
            "a 50% posterior - half of the positives are false - and most people expect 99%. Base-rate "
            "neglect drives bad product decisions, and confusing P(A|B) with P(B|A) drives bad "
            "explanations. Expectation is how weighted scores and experiment metrics are read. These "
            "are also the questions an interviewer uses to see whether you reason or just recite."
        ),
        "where": [
            "Medical or fraud screening with a rare positive class",
            "Classifier precision and recall at a deployment base rate",
            "RAG: is a retrieved chunk relevant, and is it sufficient",
            "Weighted interview rubrics and match scores",
            "A/B tests and any metric with uncertainty",
            "Spam filters, anomaly detection and alerting thresholds",
        ],
        "how": [
            "Define the sample space and the event precisely; vague events give vague probabilities.",
            "Assign or estimate probabilities and check they sum to 1 over the outcomes.",
            "Condition: restrict the space to the evidence, P(A|B) = P(A and B) / P(B).",
            "Use the multiplication rule P(A and B) = P(A) P(B|A); drop the condition only with a justified independence assumption.",
            "For a test, expand the denominator with total probability: P(+) = P(+|sick)P(sick) + P(+|healthy)P(healthy).",
            "Invert with Bayes to get the posterior, and sanity-check it with natural frequencies per 100,000.",
            "Compute expectation as the sum of value times probability, and check the weights.",
            "State which number changed when the answer surprises you - usually the prior."
        ],
        "tradeoffs": [
            "Prior choice: it is a modelling decision, not a detail; a flat prior is not neutral when the base rate is 1%.",
            "Sensitivity vs specificity: which error matters depends on the cost of a false negative versus a false positive.",
            "Exact computation vs simulation: formulas are precise but assume the model; simulation handles complex dependence but needs a seed, enough samples and a confidence interval.",
            "Independence assumptions simplify the math and are often wrong - check with data or a causal story.",
            "The deployment base rate differs from the training base rate; a model is only as good as the prior it meets.",
            "A p-value is not a posterior: P(data|H0) is not P(H0|data), however often they are confused.",
        ],
        "architecture": [
            "outcomes: what can happen",
            "events: the subsets you ask about",
            "probability measure: weights that sum to 1",
            "conditioning: restrict to observed evidence",
            "Bayes update: prior x likelihood -> posterior",
            "expectation: value x probability, summed",
            "decision: compare expected costs, not raw rates",
        ],
        "worked_example": (
            "A disease affects 1% of people; a test catches 99% of the sick and wrongly flags 1% of "
            "the healthy. Per 100,000 people: 1,000 are sick and 990 test positive; 99,000 are "
            "healthy and 990 test positive. So P(sick | positive) = 990 / (990 + 990) = 0.5, not 0.99. "
            "The two groups contribute the same number of positives. Raise the base rate to 10% with "
            "the same test: 9,900 positives from the sick and 900 from the healthy, so the posterior "
            "is 0.917. The test did not change; the prior did. The same arithmetic is why a fraud "
            "model with 99% accuracy is useless at a 0.1% base rate."
        ),
        "skeleton": """def bayes(prior, sensitivity, specificity):
    # TODO: total probability of a positive test, then the posterior
    ...


# TODO: print the posterior at 1% and at 10% prevalence
# TODO: show P(A and B) with and without independence
# TODO: compute a weighted rubric score and check the weights sum to 1
""",
        "implementation": """def bayes(prior, sensitivity, specificity):
    evidence = sensitivity * prior + (1 - specificity) * (1 - prior)
    return sensitivity * prior / evidence


prevalence, sensitivity, specificity = 0.01, 0.99, 0.99
print("P(sick | positive):", round(bayes(prevalence, sensitivity, specificity), 3))
print("with a 10% base rate:", round(bayes(0.10, sensitivity, specificity), 3))
print("true positives per 100k:", int(100_000 * prevalence * sensitivity))
print("false positives per 100k:", int(100_000 * (1 - prevalence) * (1 - specificity)))

# P(A and B) = P(A) * P(B | A); only independence lets you drop the condition.
print("two heads, fair coin:", round(0.5 * 0.5, 3))
print("two reds, with replacement:", round((2 / 4) * (2 / 4), 3))
print("two reds, without replacement:", round((2 / 4) * (1 / 3), 3))

# Expected value: the rubric is a weighted average, and the weights sum to 1.
weights = {"technical": 0.35, "conceptual": 0.20, "practical": 0.20, "clarity": 0.15, "structure": 0.10}
scores = {"technical": 80, "conceptual": 60, "practical": 70, "clarity": 90, "structure": 50}
print("weights sum:", round(sum(weights.values()), 2))
print("expected rubric score:", round(sum(scores[k] * w for k, w in weights.items()), 2))""",
        "line_notes": [
            "The denominator is total probability: positives come from sick people and from healthy people.",
            "At 1% prevalence the two groups contribute 990 and 990 positives, so the posterior is exactly one half.",
            "Raising the base rate to 10% moves the same test from 0.5 to 0.917 - the prior changed, not the test.",
            "With replacement the two draws are independent; without replacement P(second red | first red) = 1/3.",
            "The rubric is an expectation: the weights are probabilities over dimensions, and they sum to 1.",
        ],
        "expected_output": """P(sick | positive): 0.5
with a 10% base rate: 0.917
true positives per 100k: 990
false positives per 100k: 990
two heads, fair coin: 0.25
two reds, with replacement: 0.25
two reds, without replacement: 0.167
weights sum: 1.0
expected rubric score: 72.5""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fraud model reports 99% accuracy offline, but in production almost no alert is real. "
            "The offline set was balanced 50/50; the deployment base rate is 0.1%. Recompute "
            "precision at the deployment prior instead of retraining blindly: with 99% sensitivity "
            "and 99% specificity, per 100,000 transactions there are 99 true alerts and about 999 "
            "false ones, so precision is roughly 9%. The model did not get worse - the prior "
            "changed. Diagnose by writing the confusion matrix at the real base rate, then decide "
            "whether to improve specificity (the dominant term), move the threshold, or change the "
            "product to review instead of alert. Never compare models on accuracy with imbalanced "
            "classes."
        ),
        "followups": [
            {
                "q": "Why is P(A|B) not the same as P(B|A)?",
                "a": "Conditioning is not symmetric: P(sick | positive) divides by all positives, while P(positive | sick) divides by all sick people. With a rare disease there are many more healthy people, so a small false-positive rate produces many false positives. Bayes' theorem is exactly the correction: P(A|B) = P(B|A) P(A) / P(B), and the prior P(A) does the work that intuition skips.",
            },
            {
                "q": "When is P(A and B) = P(A) P(B)?",
                "a": "Only when A and B are independent - when knowing one does not change the probability of the other. Two coin flips and two draws with replacement qualify; two draws without replacement do not, because the first outcome changes the composition. The general rule P(A and B) = P(A) P(B|A) always holds; independence just lets you replace P(B|A) with P(B).",
            },
            {
                "q": "Why does a rare disease make a 99% test only 50% precise?",
                "a": "Because precision is the share of positives that are true, and at 1% prevalence there are 99 times as many healthy people as sick ones. A 99% specificity still flags 1% of that huge healthy group, which is 990 people per 100,000 - exactly as many as the 990 true positives from the sick group. Improve specificity or raise the prior; improving sensitivity alone barely helps precision.",
            },
            {
                "q": "What is expected value, and why should weights sum to 1?",
                "a": "Expected value is the probability-weighted average of a random variable: sum(value x probability). If the weights are a distribution over dimensions they must sum to 1, otherwise the result is on an arbitrary scale - a rubric out of 110 instead of 100. If configuration can supply weights that do not sum to 1, the code should divide by their sum; app/domain/scoring.py does exactly that.",
            },
            {
                "q": "How would you estimate a probability you cannot compute exactly?",
                "a": "Simulate: draw outcomes from the model with a fixed seed, count the event, and report the proportion with a confidence interval - roughly p +/- 1.96 sqrt(p(1-p)/n). Check convergence by increasing n and by trying several seeds. Simulation is only as good as the model you sample from, so validate the sampler on a case with a known answer. For rare events, plain simulation needs enormous n; use importance sampling or an exact formula for the tail.",
            },
        ],
        "spoken_answer": (
            "Probability is a weight between 0 and 1 on events, summing to 1 over the space. The part "
            "that matters in practice is conditioning: P(A|B) restricts the space to B, and Bayes' "
            "theorem lets me invert P(evidence|hypothesis) into P(hypothesis|evidence) - but only with "
            "the prior. That is why a 99% accurate test at 1% prevalence gives a 50% posterior: the "
            "healthy majority generates as many false positives as the sick minority generates true "
            "ones. Independence is a separate assumption, and only then can I multiply probabilities; "
            "without replacement I cannot. Expectation is the weighted average, which is exactly what "
            "a rubric score is when its weights sum to 1. I sanity-check every result with counts per "
            "100,000 because that representation exposes base-rate errors immediately."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py defines WEIGHTS for five rubric dimensions. Why does the final score behave like an expected value, and what breaks if the weights do not sum to 1?",
                "a": "The score is sum(dimension x weight): a weighted average, which is the expectation of the dimension score under the weight distribution. If the weights sum to 1 the result stays on the same 0-100 scale as the dimensions, so a threshold like 60 means what it says. If they sum to 1.1 the score is inflated by 10% and the threshold silently becomes easier; if they sum to 0.9 it is deflated. Either normalise by the sum or enforce the sum in a test.",
            },
            {
                "q": "app/domain/scoring.py computes total_weight = sum(w.values()) or 1.0 and divides by it. Why is that more robust than assuming the configured weights sum to 1?",
                "a": "Because the weights come from user configuration, not from code. Dividing by the sum makes the score a true weighted mean on a 0-1 scale before multiplying by 100, whatever the configuration totals. The `or 1.0` guards the all-zero case, which would otherwise divide by zero. The trade-off: a misconfigured relative weighting is silently normalised instead of failing loudly, so a validation warning is still worth having.",
            },
            {
                "q": "In app/domain/scoring.py, total is multiplied by (0.6 + 0.4 * relevance). Is that a probability?",
                "a": "No - relevance is a deterministic 0-1 match signal, and the multiplier is a gate between 0.6 and 1.0, not a probability of anything. It encodes the judgement that a role with zero relevance should still keep 60% of its score rather than being zeroed, while a perfect match keeps 100%. If relevance were a probability, the expected multiplier would be 0.6 + 0.4 E[relevance] by linearity - but no randomness is involved here.",
            },
            {
                "q": "app/recruitment/report.py maps a verdict to 100, 60, 40 or 0 with _eligibility_pct. Why is that not a probability?",
                "a": "It is an ordinal display score with no frequency interpretation: nothing was estimated, and the gaps (100 to 60) do not correspond to chances. 'INSUFFICIENT' gets 40 and the fallback gets 60, which is a presentation choice. Calling it a probability would require outcomes per verdict - how often each verdict turns out correct - and calibration. It is fine as a compact summary as long as nobody averages it or treats it as a confidence.",
            },
            {
                "q": "app/coach/progress.py uses PASS_SCORE = 60.0. Why is 'score >= 60' not the same as 'P(mastered) >= 0.6'?",
                "a": "The score is a noisy measurement, not a posterior. P(mastered | score) needs a prior on mastery and a likelihood of scoring given mastery; a fixed threshold ignores both, so with a weak prior a lucky set of questions can pass a topic that is not mastered, and a strong learner can fail on a bad draw. The threshold is a usable policy, but it is not a probability statement, and the difference matters whenever someone interprets 'passed' as 'knows it'.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set prevalence to 0.001 and find the "
            "specificity at which P(sick | positive) falls below 0.5, keeping sensitivity at 0.99. "
            "Explain the result with counts per 100,000, not with the formula."
        ),
        "common_errors": [
            "Ignoring the base rate when reading a test result",
            "Confusing P(A|B) with P(B|A)",
            "Assuming independence without justification",
            "Treating a p-value as P(null hypothesis)",
            "Using accuracy on imbalanced classes",
            "Averaging probabilities of dependent events"
        ],
        "modifications": [
            "Sweep the prevalence from 0.001 to 0.5 and print the posterior at each step.",
            "Hold the prior fixed and vary sensitivity versus specificity: which improves precision more?",
            "Simulate the test with random.Random(seed) and compare the empirical posterior with the exact one.",
            "Add a cost model: false negative costs 100, false positive costs 1 - what threshold minimises expected cost?",
        ],
        "challenge": (
            "Write precision as a function of prevalence for fixed sensitivity and specificity, "
            "tabulate it at 0.1%, 1% and 10%, and explain why the same model can be excellent in "
            "one deployment and useless in another."
        ),
        "interview": [
            {"q": "A test is 99% accurate and the disease affects 1%. A patient tests positive - what do you tell them?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When is P(A and B) not P(A)P(B)? Give an example.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you choose a threshold for a classifier when the classes are imbalanced?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-distributions": {
        "depth": "full",
        "intro": (
            "In one sentence: a distribution is the shape of how values spread - which values are "
            "common, which are rare, and how the tail behaves - and that shape decides which summary "
            "and which test are valid. This lesson covers pmf, pdf and cdf, the binomial, Poisson, "
            "normal and exponential families, checking assumptions, a runnable comparison, a "
            "debugging case and the follow-ups."
        ),
        "what": (
            "A distribution assigns a probability to every possible value of a random variable. For "
            "discrete outcomes it is a probability mass function; for continuous ones a density, with "
            "the cumulative distribution function F(x) = P(X <= x) valid for both. A family (normal, "
            "binomial, Poisson, exponential) is a shape with parameters; fitting means choosing a "
            "family and estimating its parameters. The mean and variance are summaries of the shape, "
            "not the shape itself: many distributions share them and differ everywhere else."
        ),
        "why": (
            "Because the shape determines what is valid downstream. A t-test assumes roughly normal "
            "data or a large enough mean sample; a Poisson model assumes variance equals mean; a mean "
            "is a poor summary of a heavy right tail while a median is not. The same numerical "
            "average can hide a tight bell or a long tail that ruins a latency SLO. Checking the "
            "distribution before choosing the method is the difference between a result and a "
            "formula applied to the wrong object."
        ),
        "where": [
            "Latency and response-time percentiles",
            "Counts per hour: visits, errors, arrivals",
            "Income and spend, which are right-skewed",
            "A/B metrics and their sampling distributions",
            "Score bands in a rubric or match model",
            "Retrieval scores, which are bounded or heavy-tailed depending on the metric",
        ],
        "how": [
            "Identify the support: binary, count, positive continuous, bounded proportion.",
            "Plot before modelling: histogram with a sensible bin width, or an empirical CDF.",
            "Pick a candidate family from the support and the shape, not from habit.",
            "Estimate parameters (mean/variance, or maximum likelihood) and check moments against the data.",
            "Check the tails separately: they are where the mean and the tests usually fail.",
            "Use the CDF for interval questions and the pmf/pdf for likelihoods.",
            "For a statistic such as the mean, reason about its sampling distribution: sd = sigma / sqrt(n), and the central limit theorem as n grows.",
            "Validate a normal approximation against the exact value before trusting it."
        ],
        "tradeoffs": [
            "Parametric vs empirical: a family gives smoothing and extrapolation but can be wrong; the empirical distribution is honest but needs lots of data.",
            "Normal approximation: convenient and often good in the centre, unreliable in the tail and for small n.",
            "Poisson vs binomial: Poisson for rare counts over an interval, binomial for a fixed number of trials.",
            "Log transform: makes a skewed positive variable more symmetric but changes what the mean means.",
            "Mean vs median: the mean uses every value and is sensitive to the tail; the median is robust but ignores magnitudes.",
            "Binning: a histogram depends on the bin width, so always try more than one.",
        ],
        "architecture": [
            "data: a sample of values",
            "empirical view: sorted values, ECDF, histogram",
            "candidate family: support + shape + parameters",
            "parameters: estimated moments or maximum likelihood",
            "checks: moments, tail counts, QQ plot or distance",
            "downstream: confidence interval, test, likelihood or loss",
        ],
        "worked_example": (
            "Ten fair coin flips: the exact counts of heads over 1,024 outcomes are 1, 10, 45, 120, "
            "210, 252, 210, 120, 45, 10, 1, with mean 5 and variance 2.5. The probability of 4 to 6 "
            "heads is exactly 672/1024 = 0.656; the normal approximation with mu=5 and "
            "sigma=sqrt(2.5), with a continuity correction, gives 0.657 - excellent in the centre. "
            "Poisson(4) has pmf 0.0183, 0.0733, 0.1465, 0.1954 for k = 0..3, and mean = variance = 4. "
            "For a normal, 68.3%, 95.4% and 99.7% of the mass lies within 1, 2 and 3 standard "
            "deviations. And the standard deviation of a sample mean is sigma/sqrt(n): 0.1 for "
            "sigma = 1 and n = 100."
        ),
        "skeleton": """import math

# TODO: binomial pmf and the counts for n=10, p=0.5
# TODO: Poisson pmf for lambda=4
# TODO: normal CDF with math.erf and the 68-95-99.7 checks
# TODO: compare the exact P(4..6) with the normal approximation
""",
        "implementation": """import math


def binom_pmf(k, n, p):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def poisson_pmf(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)


def normal_cdf(x, mu=0.0, sigma=1.0):
    return 0.5 * (1 + math.erf((x - mu) / (sigma * math.sqrt(2))))


counts = [round(binom_pmf(k, 10, 0.5) * 1024) for k in range(11)]
print("binomial(10, .5) counts:", counts)
print("sum:", sum(counts))
mean_k = sum(k * binom_pmf(k, 10, 0.5) for k in range(11))
var_k = sum((k - 5) ** 2 * binom_pmf(k, 10, 0.5) for k in range(11))
print("binomial mean/var:", round(mean_k, 1), round(var_k, 1))
print("poisson(4) pmf 0..3:", [round(poisson_pmf(k, 4), 4) for k in range(4)])
mean_p = sum(k * poisson_pmf(k, 4) for k in range(30))
var_p = sum((k - 4) ** 2 * poisson_pmf(k, 4) for k in range(30))
print("poisson mean/var:", round(mean_p, 3), round(var_p, 3))
print("normal within 1 sd:", round(normal_cdf(1) - normal_cdf(-1), 3))
print("normal within 2 sd:", round(normal_cdf(2) - normal_cdf(-2), 3))
print("normal within 3 sd:", round(normal_cdf(3) - normal_cdf(-3), 3))
exact = sum(binom_pmf(k, 10, 0.5) for k in (4, 5, 6))
mu, sigma = 5.0, math.sqrt(2.5)
approx = normal_cdf(6.5, mu, sigma) - normal_cdf(3.5, mu, sigma)
print("P(4..6) exact vs normal:", round(exact, 3), round(approx, 3))
print("sd of the mean, n=100:", round(1 / math.sqrt(100), 2))""",
        "line_notes": [
            "The exact binomial counts sum to 2^10 = 1024: a pmf must sum to 1 over the support.",
            "Mean and variance are computed from the pmf, not assumed - they come out 5.0 and 2.5.",
            "Poisson(4) recovers mean = variance = 4 from its own pmf: that equality is the family's signature, and overdispersion breaks it.",
            "The normal CDF is the erf integral; 68-95-99.7 is what it evaluates to, not a law about arbitrary data.",
            "The normal approximation with a continuity correction lands within 0.001 of the exact probability in the centre of the distribution.",
            "The standard error shrinks as 1/sqrt(n): 100 observations buy a tenth of the single-observation spread.",
        ],
        "expected_output": """binomial(10, .5) counts: [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1]
sum: 1024
binomial mean/var: 5.0 2.5
poisson(4) pmf 0..3: [0.0183, 0.0733, 0.1465, 0.1954]
poisson mean/var: 4.0 4.0
normal within 1 sd: 0.683
normal within 2 sd: 0.954
normal within 3 sd: 0.997
P(4..6) exact vs normal: 0.656 0.657
sd of the mean, n=100: 0.1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team tests whether a UI change raised revenue per user. Revenue is heavy-tailed and "
            "skewed - a few large buyers dominate - and the sample is 200 users per arm. The t-test "
            "reports a significant lift, but a rerun on a new sample flips the sign. Diagnose the "
            "distribution before the test: plot the histogram and the log histogram, compare mean "
            "and median, and look at the top few values. The mean is dominated by the tail and its "
            "standard error is understated when the tail is heavy; the normal approximation for the "
            "mean needs either a large n or a light tail. Options: use a robust statistic (median, "
            "trimmed mean), bootstrap the difference, or cap and model the tail explicitly. Decide "
            "on the metric first - 'average revenue' and 'median revenue' answer different product "
            "questions."
        ),
        "followups": [
            {
                "q": "Binomial or Poisson - how do you choose?",
                "a": "Binomial when there is a fixed number of independent trials with two outcomes and a constant probability - 10 coin flips, 100 users converting. Poisson when you count rare events in an interval of time or space without a fixed trial count - arrivals per hour, errors per million requests. Poisson is the n-large, p-small limit of the binomial, so they agree when events are rare; if the count's variance exceeds its mean, neither plain family fits and you need a negative binomial or an overdispersion term.",
            },
            {
                "q": "Why does the normal distribution appear so often, and when does the central limit theorem fail?",
                "a": "Because sums and averages of many independent, finite-variance effects tend to normal - that is the central limit theorem, and it is why measurement error, heights and sample means are approximately normal. It fails when the variance is infinite (heavy tails such as some income or file-size data), when observations are strongly dependent (time series, clustered users), or when n is small and the underlying skew is severe. It also says nothing about the tails: convergence in the centre is much faster than in the extremes.",
            },
            {
                "q": "What does the 68-95-99.7 rule actually say?",
                "a": "For a normal distribution, about 68.3% of the mass lies within one standard deviation of the mean, 95.4% within two and 99.7% within three. It is a property of the normal family, not a rule for every dataset. Applied to skewed data it can be badly wrong on one side; applied to a sample mean it inherits the CLT's approximation. It is a quick sanity check, not a test.",
            },
            {
                "q": "How do you check a distribution assumption before choosing a test?",
                "a": "Plot first: histogram at two bin widths, ECDF, and a QQ plot against the assumed family. Then look at moments - mean vs median, skew, tail counts beyond 2 and 3 standard deviations - and compare with what the family predicts. For specific tests, prefer methods that are robust by construction (permutation, bootstrap) when the check is marginal. Never decide from a single normality test: with large n it rejects trivial deviations, and with small n it misses big ones.",
            },
            {
                "q": "Why is the standard error of the mean s/sqrt(n)?",
                "a": "The variance of an average of n independent observations is the variance of one observation divided by n, because variances add and the average divides by n^2: Var(mean) = n sigma^2 / n^2 = sigma^2/n. Taking the square root gives sigma/sqrt(n), estimated with s. It shrinks slowly: to halve the error you need four times the data. It assumes independence - clustered or repeated observations reduce the effective n and make the naive formula too optimistic.",
            },
        ],
        "spoken_answer": (
            "A distribution is the shape of a variable: which values are likely, which are rare, and "
            "how heavy the tail is. I identify the support first - binary, count, positive, bounded - "
            "and pick a family from that plus the plot, not from habit. The mean and variance are "
            "summaries, not the shape; two datasets can share them and behave completely differently "
            "in the tail. Before any test I plot a histogram and an ECDF, compare mean and median, and "
            "check tail counts. For statistics of interest, the sampling distribution matters: the "
            "standard error of a mean is sigma over root n, and the central limit theorem justifies a "
            "normal approximation only with finite variance, moderate n and independent observations. "
            "I validate an approximation against the exact answer when I can - in the demo, the normal "
            "approximation of the binomial is within a thousandth in the centre."
        ),
        "project_drill": [
            {
                "q": "app/coach/progress.py classifies scores with fixed cut-offs (WEAK 55, PASS 60, RESOLVE 70). What distribution assumption is hiding in those thresholds?",
                "a": "That a score's distance from a cut-off is meaningful - but a score is a noisy measurement, so if many scores cluster near 60, small noise moves many topics across the band. The thresholds assume the score distribution has enough spread that bands are stable. A better design looks at the distribution first: report the score itself, and if bands are needed choose cut-offs from the observed distribution rather than round numbers.",
            },
            {
                "q": "app/coach/progress.py updates avg_score incrementally. Why does the sampling distribution of that mean matter, especially early on?",
                "a": "The stored value is an estimate of the learner's mean, and its standard error is sigma/sqrt(n): with two questions it is barely distinguishable from noise, and only later does it stabilise. The CLT justifies treating it as approximately normal for moderate n, but the early values are exactly where the band decisions get made. That is an argument for showing the number of observations alongside the average, and for not over-interpreting a 61 versus a 59.",
            },
            {
                "q": "app/recruitment/report.py prints the match score as total out of 100 but prints sub-scores through _pct, which multiplies by 100. What goes wrong if the two kinds of number are mixed?",
                "a": "They live on different supports: total_score is already 0-100, while skills_score and friends are 0-1 fractions. _pct converts fractions for display, but any code that averages or compares a raw sub-score with the total is off by a factor of 100. The lesson is to keep units in the name or type - here the model stores plain Floats, so the convention lives only in the comments and the display code. Distributions on different scales cannot be summarised together.",
            },
            {
                "q": "app/coach/gaps.py counts required skills with Counter and reports most_common. Why is a mean or a standard deviation the wrong summary there?",
                "a": "Because the variable is categorical: a skill name has no numeric value to average. The frequency distribution is the right object - the mode and the top-k are meaningful, a mean is not. The count is also a numerator without its denominator: a skill required by 3 of 3 disclosing jobs and one required by 3 of 300 are both '3'. The report keeps jobs_scanned and skills_seen for exactly that reason, and any proportion should divide by the right one of them.",
            },
            {
                "q": "app/domain/scoring.py band_for turns a continuous total into a handful of bands. What does that discretisation do to the underlying distribution?",
                "a": "It pools every value between two thresholds into one category, so all nuance inside a bin disappears and rows near a boundary flip bands on tiny score changes. If the bands are meant to be comparable in size, their thresholds should come from the score distribution (quantiles), not from round numbers; if they are policy thresholds, that is fine but the band is a decision, not a property of the data. Either way, report the continuous score next to the band.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the binomial to n=40 and compare the "
            "exact P(18..22) with the normal approximation again - and explain why the approximation "
            "improves as n grows."
        ),
        "common_errors": [
            "Assuming every dataset is normally distributed",
            "Confusing the distribution of the data with the sampling distribution of a statistic",
            "Summarising a skewed variable with its mean alone",
            "Using Poisson when the variance clearly exceeds the mean",
            "Applying a t-test to a tiny, heavily skewed sample",
            "Reading a histogram with one arbitrary bin width",
        ],
        "modifications": [
            "Sweep n from 2 to 100 for the binomial and print the exact vs normal error for the central interval.",
            "Increase the Poisson lambda and observe the approach to a symmetric shape.",
            "Compare a log-normal and a normal with the same mean and variance: where do they differ?",
            "Simulate 10,000 means of an exponential sample with random.Random(7), for n = 5, 30 and 200, and print their 1st, 50th and 99th percentiles.",
        ],
        "challenge": (
            "Simulate the sampling distribution of the mean of a heavy-tailed variable for n = 5, 30 "
            "and 200, and show where it approaches normal - and where the tail still disagrees."
        ),
        "interview": [
            {"q": "How do you decide whether a dataset is normal enough for a t-test?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain the central limit theorem and one way it misleads.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Counts arrive per hour with variance much larger than the mean. What do you do?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-descriptive-stats": {
        "depth": "full",
        "intro": (
            "In one sentence: descriptive statistics compress a dataset into centre, spread and "
            "shape - and every one of those numbers is a choice about what to keep and what to "
            "throw away. This lesson covers mean vs median, variance with n and n-1, standard "
            "deviation, quartiles and the IQR rule, skew and trimmed means, a runnable example, a "
            "debugging case and the follow-ups."
        ),
        "what": (
            "Descriptive statistics summarise observed data without a model: centre (mean, median, "
            "mode), spread (range, variance, standard deviation, IQR, MAD), and shape (skew, "
            "kurtosis, or simply a plot). The mean is the sum divided by n and is sensitive to every "
            "value; the median is the middle value and resists outliers. Variance is the average "
            "squared deviation; the population version divides by n, the sample version by n-1. "
            "These are estimates and summaries, not proofs about the process that generated the data."
        ),
        "why": (
            "Because a single number can be true and misleading at the same time. In [1, 2, 3, 4, "
            "100] the mean is 22 and no value is near it; the median is 3. Reporting only the mean "
            "hides the outlier, reporting only the median hides the magnitude of the tail, and "
            "reporting neither the count nor the spread makes both impossible to judge. The n vs n-1 "
            "choice changes the number by 12% in that small sample. Knowing which summary is robust "
            "to what is what lets you look at a dashboard and ask the right next question."
        ),
        "where": [
            "Exploratory data analysis before any model",
            "Dashboards: latency, revenue, error rates",
            "Model monitoring: has the score distribution shifted",
            "Data cleaning: outlier detection with IQR fences",
            "A/B tests: effect size and its uncertainty",
            "Rubric and match scores: which band did this fall into",
        ],
        "how": [
            "Plot the data first - histogram and sorted values - before computing anything.",
            "Report centre with both mean and median; their gap measures skew.",
            "Report spread: standard deviation for symmetric data, IQR or MAD when outliers matter.",
            "Be explicit about n vs n-1: population variance divides by n, the sample estimator by n-1.",
            "Compute quartiles and the IQR fences (Q1 - 1.5 IQR, Q3 + 1.5 IQR) to flag outliers - flag, not delete.",
            "Measure shape: skew sign and magnitude, or just read the plot.",
            "Try a robust alternative (trimmed mean, median) and see whether the conclusion changes.",
            "Always report n, and never aggregate away a grouping that matters."
        ],
        "tradeoffs": [
            "Mean vs median: every value vs the middle; the mean is efficient for symmetric data and misleading for skewed data.",
            "Standard deviation vs IQR/MAD: wider use of information versus resistance to outliers. SD has a breakdown point of 0; the median has 50%; the IQR has 25%.",
            "n vs n-1: the sample variance is unbiased with n-1; the maximum-likelihood estimate of a normal variance is n. The difference matters for small samples and disappears for large ones.",
            "Trimming: removes the influence of extremes but also changes the question - a 10% trimmed mean estimates something else than the mean.",
            "Aggregation: a group mean can reverse the overall comparison (Simpson's paradox), so the grouping is part of the statistic.",
            "Precision vs honesty: more decimal places look scientific but overstate the information in a small or noisy sample.",
        ],
        "architecture": [
            "raw values: a list with duplicates and outliers",
            "order statistics: sorted values -> min, quartiles, median, max",
            "moments: mean -> deviations -> variance -> standard deviation",
            "robust view: median, IQR, MAD, trimmed mean",
            "shape: skew sign, histogram, ECDF",
            "decision: which summary to report, and with what n",
        ],
        "worked_example": (
            "For [1, 2, 3, 4, 100]: the mean is 22 but the median is 3, so the mean is being pulled "
            "by one value. The population standard deviation is 39.01 and the sample one (n-1) is "
            "43.62 - same deviations, different denominator. Inclusive quartiles are 2, 3 and 4, so "
            "the IQR is 2 and the upper fence is 4 + 1.5 x 2 = 7: 100 is an outlier by the standard "
            "rule. Trimming it gives a mean of 2.5, close to the median. The moment skewness is "
            "1.5, strongly right-skewed. Every number is correct; they tell different stories, "
            "which is why you report more than one."
        ),
        "skeleton": """from statistics import mean, median, pstdev, quantiles, stdev

xs = [1, 2, 3, 4, 100]
# TODO: print mean and median
# TODO: print population and sample standard deviation
# TODO: compute quartiles, IQR and the outlier fences
# TODO: compute a trimmed mean and the skewness
""",
        "implementation": """from statistics import mean, median, pstdev, quantiles, stdev

xs = [1, 2, 3, 4, 100]
q1, q2, q3 = quantiles(xs, n=4, method="inclusive")
iqr = q3 - q1
upper = q3 + 1.5 * iqr


def skew(values):
    m, sd = mean(values), pstdev(values)
    return sum((x - m) ** 3 for x in values) / len(values) / sd**3


print("mean:", mean(xs))
print("median:", median(xs))
print("pstdev (n):", round(pstdev(xs), 2))
print("stdev (n-1):", round(stdev(xs), 2))
print("quartiles:", [q1, q2, q3])
print("iqr:", iqr)
print("upper fence:", upper)
print("outliers:", [x for x in xs if x > upper or x < q1 - 1.5 * iqr])
print("trimmed mean:", mean(x for x in xs if x < upper))
print("skew:", round(skew(xs), 2))""",
        "line_notes": [
            "mean 22 vs median 3: the gap is the outlier's influence, not a rounding issue.",
            "pstdev divides by n, stdev by n-1 - the same squared deviations, different denominator, 39.01 vs 43.62.",
            "quantiles with method='inclusive' interpolates between order statistics; another convention gives different quartiles for small n.",
            "The IQR fence is a flagging rule, not a deletion rule: 100 is unusual, not necessarily wrong.",
            "The trimmed mean (2.5) is close to the median and far from the mean - a cross-check, not a replacement.",
            "Skewness 1.5 is the signed, standardised third moment: positive means the right tail is long.",
        ],
        "expected_output": """mean: 22
median: 3
pstdev (n): 39.01
stdev (n-1): 43.62
quartiles: [2.0, 3.0, 4.0]
iqr: 2.0
upper fence: 7.0
outliers: [100]
trimmed mean: 2.5
skew: 1.5""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A latency dashboard shows the average response time doubled overnight, and the team "
            "starts hunting a code regression. The distribution tells a different story: the median "
            "is unchanged and one request took 30 seconds - a retry timeout - so the mean moved while "
            "almost every user saw the same latency. Diagnose by plotting the histogram and the "
            "sorted values before touching the code, and by reporting median and p95 next to the "
            "mean. The fix is not automatically to delete the outlier: if 30 seconds is a real user "
            "experience, it is the most important data point. Decide whether the metric is 'typical "
            "experience' (median, p95) or 'total cost' (mean), and only then decide what to do with "
            "the extreme value."
        ),
        "followups": [
            {
                "q": "Why divide by n-1 for the sample variance?",
                "a": "Because the sample mean is fitted to the same data, the squared deviations from it are on average smaller than deviations from the true mean - dividing by n would underestimate the variance. The expected sum of squared deviations is (n-1) sigma^2, so n-1 makes the estimator unbiased. If the population mean were known, dividing by n would be correct. For large n the difference vanishes; for n=2 it is a factor of two.",
            },
            {
                "q": "When do you report the median instead of the mean?",
                "a": "When the distribution is skewed or heavy-tailed and the question is about a typical value - income, latency, file size. The mean remains right when the question is about a total or an expected sum, or when the data is roughly symmetric. Best practice is to report both plus n and a spread: the gap between them is itself information about the shape.",
            },
            {
                "q": "What does the IQR resist that the standard deviation does not?",
                "a": "Outliers. One extreme value can make the standard deviation arbitrarily large - its breakdown point is 0% - while the IQR only changes once a quarter of the data moves, a 25% breakdown point. The median resists up to 50%. The price is that the IQR ignores the magnitude of the tail entirely, so a heavy tail that matters to the business is invisible in it.",
            },
            {
                "q": "Can two datasets have the same mean and standard deviation but look completely different?",
                "a": "Yes - Anscombe's quartet is the classic demonstration: four datasets with nearly identical summary statistics, one linear, one curved, one with an outlier, one with a high-leverage point. Summary numbers cannot capture shape. This is the strongest argument for plotting before modelling, and for keeping the raw values accessible instead of only aggregates.",
            },
            {
                "q": "How can a group mean mislead even when every number is correct?",
                "a": "Simpson's paradox: a treatment can look better overall and worse in every subgroup (or the reverse) when group sizes and baselines differ. The mean over all rows mixes the group effect with the group composition. Always compute the statistic per group, report the group sizes, and decide which comparison answers the question - the pooled one or the per-group one.",
            },
        ],
        "spoken_answer": (
            "Descriptive statistics are a compression of the data, and the first thing I do is plot "
            "before I compress. I report centre with both the mean and the median, because their gap "
            "is a quick skew detector: in [1,2,3,4,100] the mean is 22 and the median is 3. For "
            "spread I use the standard deviation when the data is symmetric, and the IQR or MAD when "
            "outliers are possible - the SD has a breakdown point of zero, the IQR twenty-five "
            "percent. I am explicit about n versus n-1: the sample variance divides by n-1 to be "
            "unbiased. The IQR fence flags outliers but I never delete them without asking whether "
            "the tail is real, and I cross-check with a trimmed mean. Finally I always report n and "
            "the grouping, because a mean over five rows or across mixed groups can be perfectly "
            "correct and completely misleading."
        ),
        "project_drill": [
            {
                "q": "app/coach/progress.py updates avg_score with ((avg_score * (n - 1)) + score) / n. Why is that the arithmetic mean, and what does it give up?",
                "a": "After n questions, the stored value is the sum of the first n scores divided by n - the same as sum(scores)/n, rewritten so only the previous average and the new score are needed. It gives up the raw values: you cannot later compute the median, the standard deviation or a confidence interval from an average alone. It also rounds to two decimals at every step, so small errors accumulate, and it weights every question equally, including a lucky guess and a careful answer.",
            },
            {
                "q": "app/coach/progress.py decides weak topics with WEAK_SCORE = 55 and PASS_SCORE = 60. Why might the median of a learner's topic scores be a better trigger than the mean?",
                "a": "Topic scores are bounded at 100 and often left-skewed - many mediocre scores, a few perfect ones - so the mean is pulled up by the perfect ones and can cross 60 while most topics sit at 50. The median describes the typical topic and resists a handful of extremes. The mean is still the right number if the question is 'total knowledge', while the median is right for 'is this learner generally struggling'. The band is a decision, so the summary should match the decision.",
            },
            {
                "q": "app/recruitment/report.py picks the latest score with max(job.scores, key=lambda row: row.id). Why is that a different statistic from the mean of the scores, and when is each right?",
                "a": "The latest is one observation - the current model's opinion - while the mean pools every version, including stale ones produced by older code and weights. For a decision about the current listing the latest is usually right; but it is also a single noisy sample, so a recency-weighted mean or the spread across versions would be more informative. Note that max-by-id assumes ids grow with time; ordering by computed_at would be the explicit version of the same assumption.",
            },
            {
                "q": "app/coach/gaps.py counts skills across jobs and reports most_common. What is the denominator problem in that summary?",
                "a": "Counts only include jobs that actually disclosed the skill, and many descriptions are empty or partial. So 'Python: 12' does not mean 12 out of all jobs - it means 12 out of the jobs that mentioned requirements at all. The report keeps jobs_scanned and skills_seen precisely so a reader can form the right proportion. A count without its denominator is the most common descriptive-statistics error in dashboards.",
            },
            {
                "q": "app/domain/scoring.py clamps total to at most 40 when there are blockers, then rounds and bands it. What does that do to the distribution of scores you would summarise later?",
                "a": "It censors it: every blocked job piles up at exactly 40.0, so the mean of stored scores mixes real measurements with a policy cap, and the tail above 40 is truncated. A histogram shows a spike at the cap, and any average across all jobs is biased downward by an amount that depends on how many were blocked. If you analyse scores later you should report the capped and uncapped groups separately, or store the pre-cap value alongside the final one.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then append a second value of 100 and predict all "
            "ten numbers before re-running - especially the two standard deviations and the skew."
        ),
        "common_errors": [
            "Reporting only the mean for a skewed variable",
            "Forgetting to say whether the variance used n or n-1",
            "Deleting outliers instead of investigating them",
            "Comparing means across groups without the group sizes",
            "Treating quartiles as uniquely defined for small n",
            "More decimal places than the data supports",
        ],
        "modifications": [
            "Compute the MAD (median absolute deviation) and compare it with the standard deviation.",
            "Replace the inclusive quartiles with method='exclusive' and explain the difference.",
            "Add a second group with a higher mean but lower median and demonstrate Simpson's paradox.",
            "Compute a 20% trimmed mean and compare it with the fence-trimmed one.",
        ],
        "challenge": (
            "Take a real skewed column - latency, revenue or file size - and write a one-page summary "
            "that reports centre, spread, shape, n and the outliers, with one sentence on what each "
            "number does and does not support."
        ),
        "interview": [
            {"q": "Why is the median often preferred for income or latency?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain why the sample variance divides by n-1.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When is the mean still the right summary for skewed data?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-backfill": {
        "depth": "full",
        "intro": (
            "In one sentence: a backfill reprocesses a historical window with the same code path "
            "as the incremental run, and it is only safe when the write is idempotent, the window is "
            "parameterised and bounded, and the result is verified. This lesson covers those three "
            "requirements, the difference between upsert, partition overwrite and append, a runnable "
            "SQLite example, a debugging case where a backfill doubled the data, and the follow-ups."
        ),
        "what": (
            "A backfill is a bounded re-run over past data: a date range, a list of partitions, or a "
            "set of keys. It differs from a normal run only in the input window - never in the "
            "transformation - so the repaired data is consistent with the newly produced data. The "
            "sink must tolerate the same key being written twice: an upsert or merge on the natural "
            "key, a partition overwrite, or a delete-plus-insert inside one transaction. Progress is "
            "recorded so an interrupted run resumes instead of starting over, and the output is "
            "verified with per-partition counts, checksums or spot checks before anything downstream "
            "trusts it."
        ),
        "why": (
            "Because bugs, metric changes and late data happen after history was already loaded. "
            "Without a backfill you either leave the past wrong or rebuild everything. But the "
            "naive version is dangerous: re-running an appending loader duplicates rows, one giant "
            "transaction blocks every other writer, and a blind overwrite can erase later manual "
            "corrections. Idempotency protects correctness, chunking protects availability and cost, "
            "and verification is the only way to know the repair worked. A backfill is a production "
            "operation with a blast radius, not a one-line rerun."
        ),
        "where": [
            "Rebuilding a daily aggregate after a metric definition changed",
            "Re-scoring jobs after the matching weights changed",
            "Re-embedding documents after a chunking change",
            "Adding a column and populating it for existing rows",
            "Replaying a feed after a parser bug",
            "Repairing one bad partition without touching the other 364 days",
        ],
        "how": [
            "Define the window and the natural key of the output - the unit you can verify and resume.",
            "Run the same transform function as the incremental path; only the window differs.",
            "Choose an idempotent write: upsert on the key, overwrite the partition, or delete and insert in one transaction.",
            "Chunk the window and commit per chunk, so locks are short and a failure loses one chunk.",
            "Record progress in a ledger (window, status, row count, checksum) so a rerun resumes.",
            "Isolate compute and cap concurrency so the backfill does not starve the live pipeline.",
            "Verify: counts per partition, spot-check known rows, compare against a fresh rebuild of a sample.",
            "Invalidate downstream caches, materialised views and reports, and tell the people who read them."
        ],
        "tradeoffs": [
            "Upsert vs partition overwrite: upsert preserves unrelated rows and corrections; overwrite is simpler and faster but assumes you own the whole partition.",
            "Append plus dedupe vs merge: appending keeps history and audit, but every reader must deduplicate and storage grows.",
            "Chunk size: small chunks mean frequent commits and short locks but more overhead; large chunks are faster and block longer.",
            "Full rebuild vs targeted repair: the rebuild is simpler to reason about but costs more and loses edits; the targeted repair is cheap but needs a correct diagnosis.",
            "Running against the live database vs a copy: live is fresh but contends; a copy is isolated but needs a cutover.",
            "Correctness vs speed: verify every partition or sample; skipping verification means you find the bug in a dashboard instead of a report.",
        ],
        "architecture": [
            "source: the immutable events or raw table",
            "window selector: date range, partition list or key set",
            "transform: the same function the incremental run uses",
            "idempotent sink: merge on the natural key or overwrite the partition",
            "ledger: what was processed, when, with what row count and checksum",
            "verification: counts, samples, comparison with a fresh rebuild",
            "downstream: invalidate caches, views and reports",
        ],
        "worked_example": (
            "Five events across two days. The daily aggregate counts distinct users per day: "
            "2026-01-01 has 2, 2026-01-02 has 2. A backfill of both days runs twice with an upsert: "
            "the table still has two rows and the same values. An append-style backfill runs twice "
            "and has four rows - the same two facts stored twice. A late event arrives for "
            "2026-01-01, and a one-day upsert raises that day to 3 without touching the other. The "
            "final check recomputes the window from the source and compares it with the stored "
            "table: equal, so the backfill is verified rather than assumed."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
# TODO: create events, daily_users(day PRIMARY KEY, users), and an append table
# TODO: aggregate distinct users per day
# TODO: backfill the same window twice with an upsert and print the row count
# TODO: repeat with a plain append and show the duplicates
# TODO: add a late event, re-run one day, and verify against a fresh rebuild
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    \"\"\"
    CREATE TABLE events (id INTEGER PRIMARY KEY, day TEXT NOT NULL, user_id INTEGER NOT NULL);
    CREATE TABLE daily_users (day TEXT PRIMARY KEY, users INTEGER NOT NULL);
    CREATE TABLE daily_users_append (day TEXT, users INTEGER NOT NULL);
    \"\"\"
)
conn.executemany(
    "INSERT INTO events (day, user_id) VALUES (?, ?)",
    [("2026-01-01", 1), ("2026-01-01", 2), ("2026-01-02", 1), ("2026-01-02", 1), ("2026-01-02", 3)],
)


def aggregate(day):
    return conn.execute(
        "SELECT count(DISTINCT user_id) FROM events WHERE day = ?", (day,)
    ).fetchone()[0]


def backfill(days, upsert=True):
    for day in days:
        if upsert:
            conn.execute(
                "INSERT INTO daily_users (day, users) VALUES (?, ?) "
                "ON CONFLICT(day) DO UPDATE SET users = excluded.users",
                (day, aggregate(day)),
            )
        else:
            conn.execute(
                "INSERT INTO daily_users_append (day, users) VALUES (?, ?)",
                (day, aggregate(day)),
            )


window = ["2026-01-01", "2026-01-02"]
backfill(window)
backfill(window)
print("upsert rows after two runs:", conn.execute("SELECT count(*) FROM daily_users").fetchone()[0])
print("table:", conn.execute("SELECT day, users FROM daily_users ORDER BY day").fetchall())

conn.execute("INSERT INTO events (day, user_id) VALUES ('2026-01-01', 3)")
backfill(["2026-01-01"])
print("after late event:", conn.execute("SELECT day, users FROM daily_users ORDER BY day").fetchall())

backfill(window, upsert=False)
backfill(window, upsert=False)
print("append rows after two runs:", conn.execute("SELECT count(*) FROM daily_users_append").fetchone()[0])
print("append table:", conn.execute("SELECT day, users FROM daily_users_append ORDER BY day").fetchall())

fresh = {day: aggregate(day) for day in window}
stored = dict(conn.execute("SELECT day, users FROM daily_users").fetchall())
print("matches a fresh rebuild:", stored == fresh)""",
        "line_notes": [
            "The upsert is keyed by day: running the same window twice writes the same two rows, not four.",
            "ON CONFLICT(day) DO UPDATE makes the operation idempotent - the result depends on the input, not on how many times it ran.",
            "The append table has no key, so a rerun silently duplicates; nothing errors, which is exactly what makes it dangerous.",
            "A late event is handled by rebuilding one day, not by patching the number.",
            "The verification compares the stored aggregate with a fresh recomputation - a backfill is not done until that passes.",
        ],
        "expected_output": """upsert rows after two runs: 2
table: [('2026-01-01', 2), ('2026-01-02', 2)]
after late event: [('2026-01-01', 3), ('2026-01-02', 2)]
append rows after two runs: 4
append table: [('2026-01-01', 3), ('2026-01-01', 3), ('2026-01-02', 2), ('2026-01-02', 2)]
matches a fresh rebuild: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A month-long backfill doubled the revenue table. The job was the ordinary daily "
            "loader, which appends - correct once per day, wrong when replayed over data that was "
            "already loaded. Diagnose by counting rows per day against the source: a day with "
            "double the expected rows names the bug immediately. Check the sink: is there a natural "
            "key, and is the write an insert or a merge? Then fix the write (merge on day, or "
            "overwrite the partition), run exactly one day, verify it, and only then run the range. "
            "The tempting shortcut - truncate and reload everything - also works but destroys any "
            "manual corrections downstream: prefer an idempotent upsert when the table has edits. "
            "Finally, add a per-partition row-count check to the job so the next replay fails "
            "loudly instead of quietly doubling."
        ),
        "followups": [
            {
                "q": "Why must a backfill use the same code path as the incremental run?",
                "a": "Because the point is to make history consistent with the present. If the backfill uses a separate script, the two implementations drift: a fix applied to one is missed in the other, and the repaired days disagree with the new ones at the boundaries. One transform, parameterised by window, keeps the semantics identical. If the old behaviour must be preserved for audit, keep the old output in a separate table rather than forking the code."
            },
            {
                "q": "When would you overwrite a partition instead of upserting rows?",
                "a": "When the backfill owns the whole partition and no downstream edits live in it - a daily aggregate rebuilt from raw events is the classic case. Overwriting is simpler, faster and atomic (swap or replace), and it removes rows that should disappear. It is wrong when the partition contains corrections or manual edits that the source cannot reproduce, or when other writers touch the same partition concurrently. Upsert is the safer default; overwrite is the optimisation."
            },
            {
                "q": "How do you bound the cost and blast radius of a backfill?",
                "a": "Parameterise and cap the window, process in chunks with a commit per chunk, record progress so a failure resumes, rate-limit or isolate the compute, and run the smallest useful scope first - one day, one key - with verification before the full range. Announce the window and the expected write load. On SQLite that also means respecting the single writer: a long transaction blocks the dashboard no matter how good the index is."
            },
            {
                "q": "How do you handle late-arriving data and corrections during a backfill?",
                "a": "Late data means a day's output can change after it was written, so the backfill should be re-runnable for any day, and the verification should use the source as it is now. For corrections, do not blindly overwrite: either the source of truth contains the correction, or the correction lives only in the sink and an overwrite destroys it. Decide which, and if the sink has edits, merge with a rule that keeps the newer correction - or move corrections upstream so there is one source of truth."
            },
            {
                "q": "How do you verify a backfill, and when do you re-run downstream?",
                "a": "Per partition: row count against the source, a checksum or sum of the measure, and a few known rows checked by hand; then a comparison of a sample with a fresh rebuild. Fail loudly on a mismatch rather than logging a warning. Downstream must be re-run or invalidated for every affected partition - materialised views, caches, reports, model features - otherwise the repaired table is invisible where it matters. Record the window and the verification result in the ledger so the next person knows what was fixed."
            },
        ],
        "spoken_answer": (
            "A backfill is a bounded replay of history through the same transform as the normal run. "
            "The three requirements are: parameterised and bounded window, an idempotent sink, and "
            "verification. Idempotent means the result depends on the input, not the number of runs - "
            "an upsert on the natural key, a partition overwrite, or a delete and insert in one "
            "transaction. I chunk the window and commit per chunk so I do not hold the write lock, and "
            "I keep a ledger so an interrupted run resumes. Before the full range I run one day, "
            "verify counts and a checksum against a fresh rebuild, and only then widen. The classic "
            "failure is replaying an appending loader and silently doubling the data, which is why "
            "the demo contrasts an upsert with an append. Finally I invalidate downstream caches and "
            "reports, because a correct table nobody reads is not a fix."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py adds columns through COLUMN_MIGRATIONS with NOT NULL DEFAULT values. Is that a backfill, and why is it safe to run on every start?",
                "a": "It is a schema-level backfill: existing rows read the column default without every row being rewritten - on SQLite ADD COLUMN with a constant default is a cheap metadata change. It is safe because _apply_column_migrations reads PRAGMA table_info first and skips columns that already exist, so a second start is a no-op. It only handles additions with a constant; a value that depends on other columns would need a real batched UPDATE, which is a different and much more careful operation."
            },
            {
                "q": "init_db records applied versions in schema_migrations and skips versions already present. How is that the same pattern as a backfill ledger?",
                "a": "It is a high-water mark: the set of applied versions says what has already been done, so a rerun does exactly the missing work and nothing twice. A backfill ledger generalises it with per-window status, row counts and checksums, because a backfill can partially succeed within a window. The migration table's primary key on version is also the backstop against two processes recording the same version. The pattern is identical: idempotent work plus a record of what is done."
            },
            {
                "q": "app/discovery/service.py ingest_job looks a listing up by url_hash and refreshes it instead of inserting. Why does that make replaying a feed safe?",
                "a": "Because the natural key identifies the listing, so the second sighting takes the update path: last_seen_at moves, a longer description or a new salary may replace the old, and no new row appears. The verification level is only ever raised, never weakened, in _refresh. If the URL changed but the job is the same, find_duplicate merges it by the dedupe key - the equivalent of a late-arriving correction. Replaying a feed is therefore a backfill with a well-chosen key."
            },
            {
                "q": "app/pipeline.py calls run_matching with commit_every=100. Why does a long run commit in batches, and what does a backfill lose by doing the same?",
                "a": "On SQLite there is one writer at a time: one transaction for thousands of scored jobs holds the write lock and blocks approvals and dashboard writes, so batching releases it regularly. The cost is atomicity - a crash loses the current batch, and the run must be resumable or idempotent to be safely re-run. A backfill makes exactly the same trade: shorter locks and bounded loss versus a simpler all-or-nothing transaction. Commit frequency is a concurrency decision, not a performance detail."
            },
            {
                "q": "scripts/run_daily.ps1 parameterises a single run and app/cli.py exposes run-daily without a date window. What would you add to make it a backfill tool?",
                "a": "A --since/--until (or --days) argument threaded from the PowerShell script through argparse into RunOptions, a filter on the relevant timestamp, and a per-day ledger that records success and row counts. Then the script could loop over days, one bounded run at a time, with verification after each. The current script is deliberately a daily operator tool: it passes target, verify-top and dry-run flags, but nothing that says which historical day to process - so backfilling today means running the pieces by hand, which is exactly the gap a backfill command should close."
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the ON CONFLICT clause, re-run, and "
            "explain every changed line of output. Finally restrict the window to one day and show "
            "that the verification still passes."
        ),
        "common_errors": [
            "Re-running an appending job and duplicating data",
            "No natural key, so an upsert is impossible",
            "An unbounded window or a single huge transaction",
            "Skipping verification and finding the bug in a dashboard",
            "Overwriting a partition that contains later corrections",
            "Running the backfill during peak hours without rate limits",
            "Forgetting to invalidate downstream caches and reports",
        ],
        "modifications": [
            "Chunk the window and commit after each day, then simulate a failure and resume.",
            "Add a ledger table recording day, status, row count and checksum.",
            "Implement the same repair with delete-plus-insert and compare with the upsert.",
            "Add a row-count assertion that raises instead of printing a mismatch.",
        ],
        "challenge": (
            "Implement a resumable backfill for the daily aggregate: a ledger, bounded chunks, an "
            "idempotent write, and a verification report that fails loudly on a mismatch."
        ),
        "interview": [
            {"q": "How do you backfill a year of data safely?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What makes a job idempotent, and why does a backfill require it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you verify a backfill and roll it out?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
