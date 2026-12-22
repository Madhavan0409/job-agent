"""Deep interview blueprints for the SQL, data science, math/stats and data engineering tracks.

Each entry follows the format documented in ``deep_topics.py``: the full set of
Mentor sections, a runnable ``implementation`` with its exact
``expected_output``, five answered follow-ups and a project drill grounded in
this repository. The implementation code is self-contained (in-memory sqlite3,
the standard library, pandas) and deterministic.

This module intentionally imports nothing from ``app`` so it can be loaded on
its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-database-fundamentals": {
        "depth": "full",
        "intro": (
            "In one sentence: a relational database is tables of rows with typed columns, identity "
            "enforced by keys, and rules enforced by constraints at the storage layer. This lesson "
            "shows how the pieces fit together in SQLite and PostgreSQL, runs a schema whose "
            "constraints actually reject bad writes, and then reproduces the orphan-row bug that "
            "appears when foreign keys are silently off."
        ),
        "what": (
            "A relational database stores data as relations: tables whose rows are records and whose "
            "columns are typed fields. A primary key gives each row identity, a foreign key points at a "
            "row in another table, and NOT NULL / UNIQUE / CHECK constraints reject invalid writes. "
            "SQLite is an embedded engine (a library over a file); PostgreSQL is a client-server engine "
            "with richer types, roles and concurrency."
        ),
        "why": (
            "Constraints are the cheapest place to enforce correctness: the database rejects a duplicate "
            "email or an order for a customer that does not exist no matter which code path wrote it. "
            "Without them every caller must remember the rules, and one forgotten check corrupts the data "
            "that every later report and model depends on. Keys also make joins possible and meaningful."
        ),
        "where": [
            "Orders referencing customers, applications referencing jobs",
            "A job tracker storing applications with a foreign key to jobs",
            "Auth tables where email must be unique",
            "Ledgers where amounts must be non-negative",
        ],
        "how": [
            "Connect to an engine and open a transaction.",
            "DDL creates tables with typed columns and inline constraints.",
            "INSERT is checked against every constraint; a violation raises an error and the row is not written.",
            "The primary key is the row's identity; SQLite's INTEGER PRIMARY KEY aliases the hidden rowid.",
            "A foreign key makes the child row depend on a parent row - but SQLite enforces it only when PRAGMA foreign_keys=ON.",
            "UNIQUE is implemented with an index, so it is also the fast lookup path for duplicates.",
            "COMMIT makes changes durable; ROLLBACK discards them.",
        ],
        "tradeoffs": [
            "Constraints cost a little on every write and complicate migrations on dirty data; they save far more later.",
            "Surrogate integer keys are stable and narrow; natural keys (email) are meaningful but change.",
            "SQLite is zero-config and fast for one writer; PostgreSQL handles concurrent writers and richer types.",
            "Foreign key cascades prevent orphans but delete data silently - RESTRICT forces a decision.",
            "Normalisation removes duplication but adds joins; denormalisation speeds reads and risks inconsistency.",
            "CHECK constraints encode a rule once but need a migration to change it.",
        ],
        "architecture": [
            "client or application -> connection -> parser and planner -> storage engine",
            "storage engine: tables (B-trees of rows) plus indexes (B-trees of keys)",
            "constraints are enforced by the engine during each write, inside the transaction",
            "SQLite: one file with a WAL journal; PostgreSQL: a server with shared buffers and MVCC",
            "a schema_migrations table tracks which structural changes were applied",
        ],
        "worked_example": (
            "The demo defines customers and orders. The first order is valid. A duplicate email fails the "
            "UNIQUE index, an order for customer 99 fails the foreign key, and a negative total fails the "
            "CHECK - each as IntegrityError. Then foreign_keys is turned off, the same bad order succeeds, "
            "and turning the pragma back on does not repair it: the orphan remains and PRAGMA "
            "foreign_key_check reports it. The constraint was never the problem; enforcement was off."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
# TODO: enable foreign key enforcement
# TODO: create customers(id, email UNIQUE NOT NULL, name NOT NULL)
# TODO: create orders(customer_id REFERENCES customers, total CHECK >= 0)
# TODO: try a valid insert, a duplicate email, an unknown customer, a negative total
# TODO: turn enforcement off, insert an orphan, turn it back on
# TODO: count orphans and run PRAGMA foreign_key_check
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(
    '''
    CREATE TABLE customers (
        id INTEGER PRIMARY KEY,
        email TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL
    );
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        total REAL NOT NULL CHECK (total >= 0)
    );
    '''
)
conn.execute("INSERT INTO customers (email, name) VALUES ('ada@example.com', 'Ada')")
conn.execute("INSERT INTO orders (customer_id, total) VALUES (1, 49.5)")
conn.commit()


def attempt(sql, params=()):
    try:
        conn.execute(sql, params)
        return "ok"
    except sqlite3.IntegrityError as exc:
        return type(exc).__name__


print("valid order:", attempt("INSERT INTO orders (customer_id, total) VALUES (1, 10)"))
print("duplicate email:", attempt("INSERT INTO customers (email, name) VALUES ('ada@example.com', 'Ada 2')"))
print("unknown customer:", attempt("INSERT INTO orders (customer_id, total) VALUES (99, 5)"))
print("negative total:", attempt("INSERT INTO orders (customer_id, total) VALUES (1, -1)"))

conn.commit()
conn.execute("PRAGMA foreign_keys = OFF")
print("fk off, unknown customer:", attempt("INSERT INTO orders (customer_id, total) VALUES (99, 5)"))
conn.commit()
conn.execute("PRAGMA foreign_keys = ON")
orphans = conn.execute(
    "SELECT count(*) FROM orders WHERE customer_id NOT IN (SELECT id FROM customers)"
).fetchone()[0]
print("orphans left behind:", orphans)
print("foreign_key_check:", conn.execute("PRAGMA foreign_key_check").fetchall())""",
        "line_notes": [
            "PRAGMA foreign_keys = ON must run per connection - SQLite defaults to off.",
            "The pragma is a no-op inside an open transaction, which is why the demo commits before toggling it.",
            "executescript runs several DDL statements at once; each INSERT is still checked individually.",
            "UNIQUE on email is backed by an index: it rejects duplicates and speeds lookups.",
            "attempt() catches only IntegrityError - a constraint violation. A typo in SQL raises OperationalError and should not be swallowed.",
            "foreign_key_check is the audit you run when you suspect orphans; it lists (table, rowid, parent, fk index).",
        ],
        "expected_output": """valid order: ok
duplicate email: IntegrityError
unknown customer: IntegrityError
negative total: IntegrityError
fk off, unknown customer: ok
orphans left behind: 1
foreign_key_check: [('orders', 3, 'customers', 0)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A production report shows orders whose customer no longer exists. The schema declares the "
            "foreign key, so check enforcement before the DDL: run PRAGMA foreign_keys (per connection) and "
            "PRAGMA foreign_key_check (lists violations). In SQLite the pragma is off by default and is a "
            "no-op inside a transaction, so an application that never sets it per connection happily inserts "
            "orphans, and deleting a parent leaves them behind. Diagnose by querying for children whose "
            "parent id is missing, then decide per row: re-point to a real customer, delete, or keep with a "
            "nullable key. Fix forward: enforce the pragma at connect time (this repo does it in "
            "app/db/base.py), add ON DELETE rules, and run foreign_key_check in CI. Do not just add the "
            "constraint to a schema file and assume the existing database changed."
        ),
        "followups": [
            {
                "q": "Primary key vs UNIQUE index - what is the difference?",
                "a": "Both enforce uniqueness, but a primary key is the row's identity: one per table, NOT NULL, and the target of foreign keys. UNIQUE can appear many times and, in SQLite, allows multiple NULLs because NULLs are not equal to each other. In SQLite an INTEGER PRIMARY KEY is also the rowid alias; a UNIQUE index is a separate B-tree.",
            },
            {
                "q": "Why does SQLite not enforce foreign keys by default?",
                "a": "For backwards compatibility: older versions had no foreign key support, so enforcing by default would break existing databases and drivers. You enable it per connection with PRAGMA foreign_keys=ON; this repo does exactly that on every SQLite connect in app/db/base.py.",
            },
            {
                "q": "When is a natural key better than a surrogate id?",
                "a": "When the natural key is stable, unique and short - an ISO country code or a URL hash. Use a surrogate when the natural value can change (email, company name) or is wide, because foreign keys copy it into every child row and index. Many schemas keep both: a surrogate primary key for joins and a UNIQUE natural key for identity.",
            },
            {
                "q": "CHECK constraint or application validation?",
                "a": "Both, with different jobs: the application gives a friendly message and enforces workflow rules; the CHECK is the last line of defence for every writer, including scripts and admin tools. Keep CHECKs simple and stable (amount >= 0), not policy that changes weekly.",
            },
            {
                "q": "How do you add a NOT NULL column to a large existing table?",
                "a": "Add it nullable (or with a constant default), backfill in batches, then enforce. Some engines rebuild the table for certain ALTERs; this repo's app/db/base.py sticks to additive ALTER TABLE ADD COLUMN migrations precisely because those are safe on existing data.",
            },
        ],
        "spoken_answer": (
            "A relational database is tables of rows with typed columns, plus keys and constraints. The "
            "primary key identifies a row, a foreign key references another table's row, and NOT NULL, "
            "UNIQUE and CHECK reject invalid writes at the storage layer - cheaper than cleaning bad data "
            "later. SQLite is an embedded engine over a file; PostgreSQL is a client-server engine with real "
            "concurrency. The trap I have actually hit is assuming the foreign key is enforced: SQLite needs "
            "PRAGMA foreign_keys=ON on every connection, and it silently ignores the setting inside a "
            "transaction. So I verify enforcement with PRAGMA foreign_key_check instead of trusting the "
            "schema file."
        ),
        "project_drill": [
            {
                "q": "In app/db/models.py, why do JobMatchScore and JobApplication declare ForeignKey(..., ondelete='CASCADE')?",
                "a": "Because a score or an application has no meaning without its job: deleting a discovered job should not leave orphan children. CASCADE lets the database clean up in one statement. The alternative - RESTRICT or SET NULL - is a deliberate choice: RESTRICT protects history, SET NULL keeps the row but loses the link.",
            },
            {
                "q": "app/db/base.py runs PRAGMA foreign_keys=ON on every SQLite connection. Why is that not redundant?",
                "a": "Because SQLite defaults to off and the pragma is per connection, not stored in the file. With connection pooling every new connection needs it; without it the declared foreign keys are documentation only. The same hook also sets WAL and busy_timeout, which matter for concurrent writers.",
            },
            {
                "q": "Why is DiscoveredJob.url_hash declared unique=True and index=True?",
                "a": "It is the canonical identity of a listing: discovery looks rows up by it and a duplicate insert must fail rather than create a second copy. A UNIQUE index gives both the correctness guarantee and the fast lookup. It is a natural key derived from the canonical URL, while the surrogate integer id remains the primary key used by foreign keys.",
            },
            {
                "q": "app/db/base.py keeps a schema_migrations table and a COLUMN_MIGRATIONS map. Why not just recreate the database?",
                "a": "Production data cannot be dropped. Additive ALTER TABLE ADD COLUMN statements are safe and idempotent, and the version table records what already ran so init_db can be called on every start. Schema changes become code, reviewed in Git and applied in order.",
            },
            {
                "q": "Where does the repo rely on NOT NULL or defaults rather than application code?",
                "a": "Models declare nullable=False for required fields and defaults for JSON columns such as requirements or raw. The default is a safety net for writers that omit a column; the NOT NULL is the real guarantee. Application code still validates meaning - the database enforces shape.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove PRAGMA foreign_keys=ON from the first line and explain "
            "every output line that changes. Then try to turn the pragma off without committing and explain "
            "why nothing changes."
        ),
        "common_errors": [
            "Assuming SQLite enforces foreign keys by default.",
            "Toggling PRAGMA foreign_keys inside a transaction and believing it worked.",
            "Using a natural key that changes as the primary key.",
            "Forgetting that UNIQUE allows several NULLs in SQLite.",
            "Adding constraints to a schema file while the existing database keeps its old shape.",
        ],
        "modifications": [
            "Add ON DELETE RESTRICT and try deleting a customer that has orders.",
            "Add a UNIQUE index on (customer_id, total) and explain what business rule it encodes.",
            "Replace the integer customer id with the email natural key and list what breaks.",
            "Run the same schema in PostgreSQL (if available) and compare the default foreign key behaviour.",
        ],
        "challenge": (
            "Model this repository's applications domain - jobs, applications, approvals, logs - with "
            "primary keys, foreign keys and the constraints each table really needs. Then write one SQL "
            "statement per constraint that proves it rejects a bad row."
        ),
        "interview": [
            {"q": "Explain primary keys, foreign keys and constraints with a real example.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How would you find and clean orphaned child rows?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "SQLite vs PostgreSQL - when do you choose each?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-select-where": {
        "depth": "full",
        "intro": (
            "In one sentence: a SELECT is evaluated in a logical order that puts WHERE before grouping and "
            "before SELECT, so WHERE sees rows - not aliases or aggregates - and it filters with "
            "three-valued logic where NULL means unknown. This lesson runs each rule, then debugs the "
            "classic 'my filter dropped rows' bug."
        ),
        "what": (
            "SELECT chooses columns; WHERE filters individual rows before grouping. The logical order is "
            "FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT. Predicates combine with "
            "AND / OR (AND binds tighter), IN, BETWEEN (inclusive), LIKE and IS NULL. NULL is unknown: "
            "comparisons with it produce NULL, which WHERE treats as false."
        ),
        "why": (
            "Almost every analytics bug is a filter that quietly removed rows: a != comparison that "
            "dropped NULLs, an AND/OR precedence mistake, or a NOT IN against a list containing NULL. "
            "Understanding the evaluation order and NULL semantics turns 'the query is wrong' into a "
            "precise question about which rows survived which step."
        ),
        "where": [
            "Filtering active jobs posted in the last 30 days",
            "Excluding rows with a missing salary before computing an average",
            "Search boxes that build optional predicates",
            "Report queries combining status, date and text filters",
        ],
        "how": [
            "FROM builds the row set (and joins).",
            "WHERE tests each row; a predicate with NULL evaluates to unknown, which is not true, so the row is dropped.",
            "AND / OR combine predicates; AND binds tighter, so parenthesise mixed conditions.",
            "IN is shorthand for a list of equality tests; NOT IN with a NULL in the list is never true.",
            "BETWEEN is inclusive on both ends.",
            "LIKE matches patterns: % any run, _ one character; a leading % prevents an index seek.",
            "GROUP BY collapses rows; HAVING filters groups; SELECT computes expressions and aliases; ORDER BY sorts; LIMIT cuts.",
        ],
        "tradeoffs": [
            "Readable predicates vs index-friendly ones: lower(email) = ... is clear but not sargable.",
            "Filtering early in WHERE reduces rows before aggregation; HAVING is sometimes the only option.",
            "Coalescing NULLs makes comparisons simple but hides missing data.",
            "Leading-wildcard LIKE is flexible but scans; full-text search is faster and more complex.",
            "OR conditions are harder for the planner than a UNION of two indexable queries.",
            "Putting business rules in SQL can be fast but duplicates rules that live in application code.",
        ],
        "architecture": [
            "SQL text -> parser -> logical plan (filter, join, aggregate) -> optimised physical plan -> executor",
            "the executor pulls rows through operators: scan -> filter -> aggregate -> sort -> limit",
            "an index turns a filter into a seek; otherwise the filter tests each scanned row",
            "NULL is a marker in every row, not a value: three-valued logic is built into the executor",
        ],
        "worked_example": (
            "The demo table has four jobs, one with a NULL salary. salary = NULL matches nothing while "
            "salary IS NULL matches one - NULL is never equal to anything. id NOT IN (1, NULL) matches "
            "nothing because each test is id <> NULL, which is unknown. active = 0 OR active = 1 AND "
            "salary > 50000 returns three rows because AND groups first; adding parentheses returns two. "
            "BETWEEN includes both endpoints, and avg over the column divides by three, not four, because "
            "aggregates skip NULLs."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
# TODO: create jobs(id, title, salary, active) and insert four rows, one NULL salary
# TODO: compare `salary = NULL` with `salary IS NULL`
# TODO: show why NOT IN (1, NULL) returns no rows
# TODO: compare the two AND/OR precedence queries
# TODO: try an aggregate in WHERE and catch the error
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT, salary INTEGER, active INTEGER)")
conn.executemany(
    "INSERT INTO jobs (title, salary, active) VALUES (?, ?, ?)",
    [
        ("Data Analyst", 60000, 1),
        ("Data Engineer", 90000, 1),
        ("ML Engineer", None, 1),
        ("Intern", 20000, 0),
    ],
)


def rows(sql):
    return conn.execute(sql).fetchall()


print("total rows:", rows("SELECT count(*) FROM jobs")[0][0])
print("salary = NULL:", rows("SELECT count(*) FROM jobs WHERE salary = NULL")[0][0])
print("salary IS NULL:", rows("SELECT count(*) FROM jobs WHERE salary IS NULL")[0][0])
print("NOT IN with NULL:", rows("SELECT count(*) FROM jobs WHERE id NOT IN (1, NULL)")[0][0])

print("no parentheses:", rows("SELECT title FROM jobs WHERE active = 0 OR active = 1 AND salary > 50000"))
print("parentheses:", rows("SELECT title FROM jobs WHERE (active = 0 OR active = 1) AND salary > 50000"))
print("BETWEEN:", rows("SELECT title FROM jobs WHERE salary BETWEEN 20000 AND 60000 ORDER BY salary"))
print("IN:", rows("SELECT title FROM jobs WHERE id IN (1, 4) ORDER BY id"))
print("LIKE:", rows("SELECT title FROM jobs WHERE title LIKE '%Engineer%' ORDER BY title"))

try:
    rows("SELECT title FROM jobs WHERE count(*) > 1")
except sqlite3.OperationalError as exc:
    print("aggregate in WHERE:", type(exc).__name__)

print("avg ignores NULL:", rows("SELECT round(avg(salary), 2) FROM jobs")[0][0])""",
        "line_notes": [
            "WHERE runs before SELECT, so aliases defined in SELECT are not standard SQL there (SQLite happens to allow some).",
            "NULL is not a value: = NULL is unknown, IS NULL is the only reliable test.",
            "NOT IN (list with NULL) is unknown for every row - use NOT EXISTS or filter the NULL.",
            "AND binds tighter than OR: the parenthesised version is a different query.",
            "BETWEEN is inclusive: 20000 and 60000 both match.",
            "count(*) counts rows; avg(salary) ignores NULL rows - two different denominators.",
        ],
        "expected_output": """total rows: 4
salary = NULL: 0
salary IS NULL: 1
NOT IN with NULL: 0
no parentheses: [('Data Analyst',), ('Data Engineer',), ('Intern',)]
parentheses: [('Data Analyst',), ('Data Engineer',)]
BETWEEN: [('Intern',), ('Data Analyst',)]
IN: [('Data Analyst',), ('Intern',)]
LIKE: [('Data Engineer',), ('ML Engineer',)]
aggregate in WHERE: OperationalError
avg ignores NULL: 56666.67""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard filter returns fewer rows than the raw table and nobody changed the data. The "
            "prime suspect is a predicate that drops NULLs: WHERE status != 'expired' is never true for a "
            "NULL status, and NOT IN (SELECT ...) is empty if the subquery yields one NULL. Diagnose by "
            "counting at each step: count(*), count(status), count(*) WHERE status IS NULL, then the "
            "filtered count. The fix depends on intent: (status != 'expired' OR status IS NULL) keeps "
            "unknowns, COALESCE(status, '') != 'expired' supplies a default, and IS NOT treats NULL as "
            "distinct. Then test the predicate explicitly against a NULL row before blaming the engine. "
            "A second classic: mixing AND and OR without parentheses changes which rows pass - print the "
            "two versions side by side."
        ),
        "followups": [
            {
                "q": "Why does `= NULL` never match?",
                "a": "NULL means unknown, and any comparison with unknown is unknown. WHERE keeps only true rows. IS NULL / IS NOT NULL are the dedicated tests. The same rule explains why NOT IN with a NULL list is empty and why != drops NULLs.",
            },
            {
                "q": "WHERE vs HAVING?",
                "a": "WHERE filters rows before grouping; HAVING filters groups after aggregation. An aggregate cannot appear in WHERE, just as an ungrouped row column cannot be used meaningfully in HAVING. Filter early in WHERE whenever the condition does not need the aggregate, because fewer rows reach the group by.",
            },
            {
                "q": "Why does an alias work in WHERE in SQLite but not elsewhere?",
                "a": "SQLite is lenient; the SQL standard and PostgreSQL evaluate WHERE before SELECT, so the alias does not exist yet. Use a CTE or repeat the expression for portable SQL.",
            },
            {
                "q": "How does a leading wildcard in LIKE affect performance?",
                "a": "The B-tree is sorted by the full value, so '%x' gives no usable prefix and the engine scans. Options: a full-text index, a trigram index, or a normalised/reversed column. The prefix form 'x%' can still seek.",
            },
            {
                "q": "What is the logical evaluation order and why does it matter?",
                "a": "FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. It explains why WHERE cannot see aggregates or aliases, why HAVING exists at all, and why LIMIT only means 'top n' after ORDER BY.",
            },
        ],
        "spoken_answer": (
            "A SELECT runs logically FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. WHERE filters "
            "rows, so it cannot use an aggregate or a SELECT alias. The subtle part is NULL: it means "
            "unknown, so salary = NULL and NOT IN (1, NULL) return nothing, != silently drops NULL rows, "
            "and AND binds tighter than OR. My debugging habit is to count rows at each step - count(*), "
            "count(column), rows where the column is NULL - before touching the predicate. And I check the "
            "plan when the predicate is not sargable, because LIKE '%x%' and lower(column) cannot use a "
            "normal index."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key and filters DiscoveredJob.is_active.is_(True). What does that WHERE clause change for the report?",
                "a": "It keeps the report to live listings: expired jobs should not shape the skill gap. The projection is deliberate too - the report never reads the full description, only the structured requirements. Fewer columns and fewer rows is the same idea as filter early, project only what you use.",
            },
            {
                "q": "gaps.py filters skills through _plausible_skill before counting. Why is that filter needed after extraction?",
                "a": "Because extraction produces sentence fragments and stopwords that look like skills. The filter is a WHERE on the candidate set: length limits, balanced parentheses, a short-word allowlist and function words. Without it the counter reports noise as demand. It is the 'filter rows before you aggregate' rule written in Python instead of SQL.",
            },
            {
                "q": "app/api/routes.py builds a conditions list for state, q and band, then applies the same list to both the count and the page query. Why both?",
                "a": "If the count and the page used different filters, 'page 2 of 5' would be wrong. Applying one list to both statements guarantees they describe the same row set, and keeps the logic in one place instead of duplicating predicates.",
            },
            {
                "q": "The q filter in app/api/routes.py wraps columns in func.lower(...).like('%q%'). What does that cost?",
                "a": "It is not sargable: lower() on the column and a leading % both prevent a normal B-tree seek, so the engine scans. For a small local SQLite database that is acceptable; at scale you would use a case-insensitive column, a trigram or a full-text index. The trade-off is explicit: simple portable SQL now, an index later.",
            },
            {
                "q": "app/db/base.py uses PRAGMA table_info(table) to decide which columns exist. How is that a WHERE-like check?",
                "a": "It reads the catalog, then the migration loop only adds columns not already present: if name in existing: continue. That condition is what makes init_db idempotent - the same idea as a WHERE NOT EXISTS guard around an insert.",
            },
        ],
        "exercise": (
            "Run the code. Then change salary = NULL to salary IS NULL and the NOT IN list to (1, 2) and "
            "explain each new row count. Finally add a row with active = NULL and predict both precedence "
            "queries before running them."
        ),
        "common_errors": [
            "Using `column = NULL` instead of IS NULL.",
            "Forgetting that `!=` and NOT IN drop NULL rows.",
            "Mixing AND and OR without parentheses.",
            "Putting an aggregate in WHERE instead of HAVING.",
            "Assuming an alias is visible in WHERE in every engine.",
            "Using BETWEEN on dates where the upper bound is midnight (drops the last day).",
        ],
        "modifications": [
            "Add a row with active = NULL and compare the two precedence queries again.",
            "Replace the IN list with a subquery that returns NULL and observe NOT IN.",
            "Rewrite the OR predicate as a UNION of two indexed queries and compare plans.",
            "Add an index on salary and check with EXPLAIN QUERY PLAN whether BETWEEN uses it.",
        ],
        "challenge": (
            "Given a report query that returns three rows fewer than the raw table, find every predicate "
            "that can drop NULLs and rewrite the query so each exclusion is deliberate - with a comment "
            "saying whether NULLs should be kept or dropped."
        ),
        "interview": [
            {"q": "What is the evaluation order of a SELECT and why does it matter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why does NOT IN with NULL return nothing?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "WHERE vs HAVING - give an example of each.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-eda": {
        "depth": "full",
        "intro": (
            "In one sentence: exploratory data analysis is a structured conversation with a dataset - "
            "shape, missingness, distributions, relationships, anomalies - whose output is testable "
            "hypotheses, not charts. This lesson runs that sequence on a small table and shows how the "
            "mean hides two of its most important findings."
        ),
        "what": (
            "EDA summarises and visualises a dataset before modelling: row and column counts, types, "
            "missing values, univariate distributions, relationships between variables, time patterns "
            "and outliers. It is iterative and open-ended, and its artefacts are notes, hypotheses and "
            "cleaning decisions - not p-values."
        ),
        "why": (
            "A model trained on misunderstood data learns the misunderstanding. EDA catches a date column "
            "stored as text, a mean pulled by one outlier, missingness that depends on the target, and "
            "duplicated users - each far cheaper to fix now than after a training run. It also tells you "
            "which modelling assumptions are even plausible."
        ),
        "where": [
            "The first hour with a new dataset",
            "Checking a pipeline's output after a schema change",
            "Investigating a metric that moved",
            "Preparing features and cleaning rules",
        ],
        "how": [
            "Shape and types first: how many rows and columns, which dtypes, which columns are objects that should be numbers or dates.",
            "Missingness per column and per group: count it, and ask whether it correlates with a target or a segment.",
            "Univariate distributions: counts for categoricals, quantiles and a histogram for numerics - never the mean alone.",
            "Outliers: use the IQR fence, inspect the raw rows, and decide keep / cap / drop with a reason.",
            "Bivariate: group means and counts, scatter for two numerics, correlation for linear association.",
            "Time patterns: sort by date and look for gaps, duplicates and format changes.",
            "Write each finding as a hypothesis plus how you would test it.",
        ],
        "tradeoffs": [
            "Time exploring vs modelling: EDA is open-ended; timebox it and keep a findings log.",
            "Drop vs impute vs model missingness: dropping loses rows, imputing invents values, a missing-indicator is often the honest middle.",
            "Outlier removal vs keeping: removal can bias the story; a robust statistic (median) may be better first.",
            "Charts vs tables: charts reveal shape, tables give exact values - use both.",
            "Correlation is cheap but only linear; it misses non-linear relationships and says nothing about causation.",
            "Doing EDA by hand vs reusable profile code: reuse speeds repetition but can hide the specifics.",
        ],
        "architecture": [
            "raw data -> profile (shape, types, missingness, duplicates) -> clean (types, units, dedupe) -> univariate summaries -> bivariate and time views -> findings log -> hypotheses / features",
            "each step is a note with the reason, not just the output",
            "plots are for shape; printed summaries are for exactness and for regression-testing a claim",
        ],
        "worked_example": (
            "The demo table has six rows and one missing spend value. Counting non-null values first "
            "explains why mean(spend) is 66.0 over five rows but 55.0 if the missing value is filled with "
            "0 - same column, different denominator. Grouping by channel shows the missing value lives in "
            "search, whose mean is 105.0 on two values, while email is 40.0 on three. The IQR fence is 80.0 "
            "and flags only user e (200.0) - a real outlier worth inspecting, not deleting. days has only "
            "four distinct values ({1: 1, 3: 2, 5: 2, 9: 1}), information the mean would hide. Correlation "
            "between days and spend is 0.256: weak, positive, and computed on five rows only."
        ),
        "skeleton": """import pandas as pd

rows = [
    # TODO: six rows with user, days, spend (one missing), channel
]
df = pd.DataFrame(rows)
# TODO: shape and column kinds
# TODO: missing counts
# TODO: distribution of days (value_counts)
# TODO: mean with and without the missing spend
# TODO: groupby channel: count and mean
# TODO: IQR fence and outliers
# TODO: correlation days~spend
""",
        "implementation": """import pandas as pd

rows = [
    {"user": "a", "days": 1, "spend": 10.0, "channel": "search"},
    {"user": "b", "days": 3, "spend": None, "channel": "search"},
    {"user": "c", "days": 3, "spend": 30.0, "channel": "email"},
    {"user": "d", "days": 5, "spend": 40.0, "channel": "email"},
    {"user": "e", "days": 5, "spend": 200.0, "channel": "search"},
    {"user": "f", "days": 9, "spend": 50.0, "channel": "email"},
]
df = pd.DataFrame(rows)

print("shape:", list(df.shape))
print(
    "columns:",
    {
        column: ("numeric" if pd.api.types.is_numeric_dtype(dtype) else "text")
        for column, dtype in df.dtypes.items()
    },
)
print("missing:", {column: int(count) for column, count in df.isna().sum().items()})
print("days counts:", {int(k): int(v) for k, v in df["days"].value_counts().sort_index().items()})

print("rows:", len(df), "non-null spend:", int(df["spend"].notna().sum()))
print("mean drops missing:", round(float(df["spend"].mean()), 2))
print("mean filled with 0:", round(float(df["spend"].fillna(0).mean()), 2))

by_channel = df.groupby("channel")["spend"].agg(["count", "mean"])
print(
    "by channel:",
    {name: (int(row["count"]), round(float(row["mean"]), 2)) for name, row in by_channel.iterrows()},
)

q1, q3 = (float(x) for x in df["spend"].quantile([0.25, 0.75]))
upper = q3 + 1.5 * (q3 - q1)
print("upper fence:", round(upper, 2))
print("outliers:", df.loc[df["spend"] > upper, "user"].tolist())
print("corr days~spend:", round(float(df["days"].corr(df["spend"])), 3))""",
        "line_notes": [
            "shape first: six rows and four columns tells you how much evidence exists.",
            "The column-kind check exposes the classic bug: numbers stored as strings, dates as objects.",
            "Missingness is a column-level fact; mean() silently changes its denominator.",
            "value_counts shows the distribution; the mean would have hidden the repeats at 3 and 5.",
            "groupby with count and mean shows that a group mean can rest on very few rows.",
            "The IQR fence is a heuristic: an outlier is a question, not an error.",
            "corr drops rows with missing values pairwise - report the n it used.",
        ],
        "expected_output": """shape: [6, 4]
columns: {'user': 'text', 'days': 'numeric', 'spend': 'numeric', 'channel': 'text'}
missing: {'user': 0, 'days': 0, 'spend': 1, 'channel': 0}
days counts: {1: 1, 3: 2, 5: 2, 9: 1}
rows: 6 non-null spend: 5
mean drops missing: 66.0
mean filled with 0: 55.0
by channel: {'email': (3, 40.0), 'search': (2, 105.0)}
upper fence: 80.0
outliers: ['e']
corr days~spend: 0.256""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A teammate reports that average spend fell after a data refresh and concludes customers are "
            "spending less. The EDA sequence says: before believing a mean, check its denominator and its "
            "distribution. Count per month: twice as many rows arrived, most with spend missing - the mean "
            "is diluted by new incomplete rows, not by lower spend. Then check whether missingness "
            "correlates with channel or with a new ingestion source by grouping on a missing-indicator. A "
            "second common case: a date column arrives in two formats ('2026-01-02' and '02/01/2026'), so "
            "sorting splits the data into two blocks; print the distinct patterns with a regex, parse with "
            "an explicit format and reject ambiguous values instead of guessing. Never drop the rows that "
            "cause the drop - investigate them first."
        ),
        "followups": [
            {
                "q": "Mean or median - how do you choose in EDA?",
                "a": "Look at the distribution first. Symmetric with no outliers: the mean is fine. Skewed or heavy-tailed: the median plus the mean tells the story of the pull. Report both with the count, because a mean over five rows is not a stable summary.",
            },
            {
                "q": "What are the three missing-data mechanisms?",
                "a": "MCAR: missingness is random. MAR: it depends on observed variables (spend missing more for one channel). MNAR: it depends on the unobserved value itself (high earners refuse to state salary). MCAR/MAR can be handled by dropping or conditional imputation; MNAR needs a missing-indicator or a sensitivity analysis.",
            },
            {
                "q": "When is an outlier an error vs a signal?",
                "a": "Inspect the raw row: impossible values (negative age) are errors; plausible extremes are signal. Compare with the source system, check units, then decide keep / cap / drop with a documented reason. Deleting by reflex biases every later statistic.",
            },
            {
                "q": "Why can correlation mislead at the end of EDA?",
                "a": "It measures linear association only, is sensitive to outliers and drops missing pairs. A U-shaped relationship can have correlation zero. Plot the scatter and check the group structure before concluding anything - and remember it is not causation.",
            },
            {
                "q": "How does EDA differ from confirmatory analysis?",
                "a": "EDA generates hypotheses and checks assumptions; confirmatory analysis tests pre-specified hypotheses with error control. Doing both on the same data and reporting only the confirmatory result is a subtle form of overfitting - EDA findings must be tested on fresh data.",
            },
        ],
        "spoken_answer": (
            "I do EDA in a fixed order: shape and types, missingness, univariate distributions, then "
            "relationships, time patterns and outliers. The point is to find the things that would make a "
            "model or a metric lie: a mean with a hidden denominator, a date column with two formats, "
            "missingness that depends on the target, duplicated users. I always look at distributions, not "
            "just means, and I write findings as hypotheses. Outliers I inspect, not delete by reflex. And "
            "I keep it timeboxed because EDA is open-ended - the deliverable is a findings log and cleaning "
            "decisions, not a pile of charts."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py counts required vs preferred skills and returns missing, covered and uncovered totals. Is that EDA? What would you check before trusting it?",
                "a": "It is the aggregation part of EDA over a categorical field: a Counter of skills, split by whether the profile has them. Before trusting it I would check the denominator (jobs_scanned vs jobs with requirements), the long tail (most_common hides rare skills) and duplicates (the same skill spelled differently). The code already guards this by counting only skills actually stated and filtering implausible names.",
            },
            {
                "q": "Why does gaps.py keep companies per skill and only the first four sorted names?",
                "a": "Frequency alone does not say whether one employer repeats a skill or twenty employers ask for it. Companies add that context. Truncating to four keeps the payload small - the same summary-vs-detail trade-off as any EDA table. The full set is still in the Counter during the computation.",
            },
            {
                "q": "The ds-eda topic in app/coach/content/data_science.py lists 'ignoring missingness patterns that correlate with the target' as a misconception. How would you actually check that here?",
                "a": "Group by a missing-indicator for each column and compare a target or outcome across groups; if the groups differ, missingness is informative (MAR/MNAR) and deserves an indicator or separate treatment. In the demo, spend missing only in search is exactly that pattern.",
            },
            {
                "q": "app/coach/content/data_science.py says EDA goes univariate, bivariate, multivariate. Why is order important?",
                "a": "Each level depends on the previous: you cannot interpret a group mean before knowing the distribution, and you cannot trust a correlation before handling missingness and outliers. Going in order also means a surprising bivariate result can be traced to a specific univariate fact instead of becoming folklore.",
            },
            {
                "q": "The repo's ds-eda Mentor snippet returns shape, missing counts and means as a dict. What would you add to make it a real profile?",
                "a": "Column kinds, duplicate-row counts, value_counts for categoricals, quantiles and IQR fences for numerics, and n per group for every mean. The current dict is the minimum - exactly the fields that answered the questions in this lesson.",
            },
        ],
        "exercise": (
            "Run the code. Then change user e's spend from 200.0 to 80.0 and predict which lines change: "
            "the mean, the fence, the outlier list, the correlation. Verify, then explain why the search "
            "group mean changes but the email group mean does not."
        ),
        "common_errors": [
            "Reporting a mean without its count or distribution.",
            "Treating missing values as zero by default.",
            "Deleting outliers before inspecting them.",
            "Skipping dtype checks and discovering text-dates during modelling.",
            "Reading causation into an EDA correlation.",
            "Forgetting that corr drops missing pairs and can rest on a handful of rows.",
        ],
        "modifications": [
            "Add a duplicate user row and see how shape, missingness and means change.",
            "Replace the IQR fence with z-scores and compare which users are flagged.",
            "Add a date column with two formats and write the check that detects it.",
            "Group by channel and compute the missing-spend count per group - what does it tell you?",
        ],
        "challenge": (
            "Profile a real CSV from one of your projects end to end: shape, types, missingness by group, "
            "univariate distributions, two bivariate views, an outlier decision for every extreme value, "
            "and a findings log where each finding is phrased as a testable hypothesis."
        ),
        "interview": [
            {"q": "Walk me through your EDA process on a new dataset.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do mean and median differ and when does it matter?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide whether to drop or impute missing values?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-vectors": {
        "depth": "full",
        "intro": (
            "In one sentence: a vector is an ordered list of numbers; the dot product measures alignment, "
            "a norm measures length, and cosine similarity divides one by the other so only direction "
            "matters. This lesson computes each quantity, checks two inequalities numerically, and debugs "
            "the silent zip-length bug."
        ),
        "what": (
            "A vector is an element of a vector space: an ordered tuple of numbers with addition and scalar "
            "multiplication. An inner product (dot product) assigns a scalar to two vectors and induces a "
            "norm (length) and an angle. Common norms are L1 (sum of absolute values), L2 (Euclidean) and "
            "L-infinity (largest absolute value)."
        ),
        "why": (
            "Almost every ML pipeline is geometry: embeddings compared by cosine, gradients as vectors, "
            "projections in least squares, distances in k-NN and clustering. Knowing that cosine ignores "
            "magnitude - and that the dot product does not - explains why normalisation changes a "
            "nearest-neighbour result, and why a zero vector breaks similarity."
        ),
        "where": [
            "Embedding search and RAG retrieval (cosine similarity)",
            "Feature scaling and distance-based models",
            "Least-squares projection and linear regression",
            "Gradient vectors and optimisation",
        ],
        "how": [
            "dot(a, b) = sum(a_i * b_i) = ||a|| ||b|| cos(theta)",
            "L2 norm: ||a|| = sqrt(dot(a, a)); L1 and L-infinity are alternatives",
            "unit vector: a / ||a||, length 1, same direction",
            "cosine similarity: dot(a, b) / (||a|| ||b||), in [-1, 1]",
            "projection of u onto v: (dot(u, v) / dot(v, v)) * v",
            "the residual u - projection is orthogonal to v - the geometry behind least squares",
            "Cauchy-Schwarz: |dot(a, b)| <= ||a|| ||b||; triangle inequality: ||a + b|| <= ||a|| + ||b||",
        ],
        "tradeoffs": [
            "Cosine ignores magnitude: good for text embeddings, bad when magnitude carries meaning (counts, ratings).",
            "L2 is sensitive to outliers; L1 is robust but non-differentiable at zero.",
            "Normalising once upfront is cheaper than dividing per comparison, but changes the stored data.",
            "The dot product is cheaper (no norms) and equivalent to cosine when vectors are unit length.",
            "In high dimensions distances become less discriminative (curse of dimensionality); cosine still ranks but the gaps shrink.",
            "Floating point: exact orthogonality is rare - compare against a tolerance.",
        ],
        "architecture": [
            "vector space R^n -> inner product -> induced norm -> angle / cosine -> projection and decomposition",
            "a similarity index stores vectors (often normalised) and compares a query to candidates",
            "in ML each layer applies linear maps (dot products) plus non-linearities; gradients live in the same space",
        ],
        "worked_example": (
            "u = [3, 4], v = [1, 2]. dot = 3*1 + 4*2 = 11. ||u||2 = sqrt(9+16) = 5, ||u||1 = 7, "
            "||u||inf = 4. Unit u = [0.6, 0.8]. cos = 11 / (5 * sqrt(5)) = 0.984 - nearly aligned. "
            "Projection of u onto v = (11/5) * [1, 2] = [2.2, 4.4]; the residual [0.8, -0.4] has dot zero "
            "with v, so it is orthogonal. The Cauchy-Schwarz gap is 5*sqrt(5) - 11 = 0.18 >= 0, and "
            "||u + v|| = sqrt(52) = 7.21 <= 7.24 = ||u|| + ||v||."
        ),
        "skeleton": """import math

def dot(a, b):
    # TODO: sum of products (beware zip truncation)
    ...

def norm(a):
    # TODO: L2 length
    ...

def unit(a):
    # TODO: divide by the norm
    ...

u = [3.0, 4.0]
v = [1.0, 2.0]
# TODO: print dot, L1, L2, Linf, unit, cosine
# TODO: projection of u onto v and check the residual
# TODO: triangle inequality and Cauchy-Schwarz gap
""",
        "implementation": """import math


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    length = norm(a)
    return [x / length for x in a]


u = [3.0, 4.0]
v = [1.0, 2.0]

print("dot:", dot(u, v))
print("L1:", sum(abs(x) for x in u))
print("L2:", norm(u))
print("Linf:", max(abs(x) for x in u))
print("unit:", unit(u))
print("cosine:", round(dot(u, v) / (norm(u) * norm(v)), 3))

projection = [dot(u, v) / dot(v, v) * x for x in v]
residual = [x - y for x, y in zip(u, projection)]
print("projection:", projection)
print("residual orthogonal:", abs(dot(residual, v)) < 1e-9)
print("triangle inequality:", norm([x + y for x, y in zip(u, v)]) <= norm(u) + norm(v))
print("cauchy-schwarz gap:", round(norm(u) * norm(v) - abs(dot(u, v)), 3))""",
        "line_notes": [
            "zip stops at the shorter input - mismatched dimensions silently drop coordinates.",
            "norm(a) = sqrt(dot(a, a)) is the L2 norm; other norms need explicit code.",
            "unit() divides by the norm: undefined for the zero vector.",
            "cosine divides by both norms, so it is scale-invariant; the dot product is not.",
            "The projection coefficient uses dot(v, v), not ||v||: (u.v / v.v) v.",
            "Residual orthogonality is checked with a tolerance, not == 0, because of floating point.",
        ],
        "expected_output": """dot: 11.0
L1: 7.0
L2: 5.0
Linf: 4.0
unit: [0.6, 0.8]
cosine: 0.984
projection: [2.2, 4.4]
residual orthogonal: True
triangle inequality: True
cauchy-schwarz gap: 0.18""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A retrieval service returns nonsense similarities. Three suspects, in order of frequency: "
            "(1) dimension mismatch - dot uses zip, which silently truncates to the shorter vector, so a "
            "384-d query compared against a 768-d document still returns a number; assert len(a) == len(b) "
            "or use strict=True (Python 3.10+). (2) zero vectors - cosine divides by zero, producing "
            "ZeroDivisionError or nan; guard the norm. (3) unnormalised mixtures - comparing a normalised "
            "query to raw documents makes the dot product track document length, not similarity; either "
            "normalise both or use cosine explicitly. Diagnose by printing the lengths, the norms and the "
            "cosine of a vector with itself (which should be 1.0). Fix the invariant, then re-run the same "
            "queries."
        ),
        "followups": [
            {
                "q": "Why does cosine similarity ignore magnitude?",
                "a": "Both the dot product and the norms scale linearly with each vector, so the ratio is unchanged: cos(cu, v) = cos(u, v) for c > 0. That is why it compares direction only - useful for embeddings whose length reflects frequency rather than meaning. The cost is losing magnitude when it matters.",
            },
            {
                "q": "When is Euclidean distance better than cosine?",
                "a": "When magnitude is part of the signal: sensor readings, counts, ratings, or any feature space where distance in value matters. Cosine only asks whether two vectors point the same way. For unit-length vectors the two are monotonically related (||a-b||^2 = 2 - 2cos), so the ranking is the same.",
            },
            {
                "q": "What does the dot product mean geometrically?",
                "a": "It is the length of one vector times the signed length of the other's projection on it: dot(a,b) = ||a|| ||b|| cos(theta). Positive means the same general direction, zero orthogonal, negative opposite. It is the inner product that induces the L2 norm.",
            },
            {
                "q": "What is a unit vector and why normalise?",
                "a": "A vector divided by its norm, so it has length 1. Normalising makes the dot product equal cosine and makes distances comparable across magnitudes; it is standard preprocessing for embedding indexes. The zero vector cannot be normalised.",
            },
            {
                "q": "Why check exact orthogonality with a tolerance?",
                "a": "Floating point arithmetic is not exact: a residual dot product that is mathematically zero can be 4e-16. Comparing == 0 fails unpredictably; abs(x) < 1e-9 states the precision you actually have.",
            },
        ],
        "spoken_answer": (
            "A vector is an ordered tuple of numbers. The dot product is the sum of products; it equals the "
            "product of lengths times the cosine of the angle. From it I get norms - L1, L2, L-infinity - "
            "and cosine similarity, which normalises away magnitude. The projection of u onto v is "
            "(u dot v / v dot v) times v, and the residual is orthogonal to v, which is exactly least "
            "squares. For embeddings I use cosine because length often reflects frequency, not meaning - "
            "but I normalise first, guard zero vectors, and assert dimensions match, because zip silently "
            "truncates and that bug still returns a plausible number."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_core.py's math-vectors snippet computes dot, norm, cosine and projection in plain Python. Why does it use zip in dot()?",
                "a": "It is concise and works for equal-length vectors - but zip truncates silently on mismatch. In a lesson that is fine; in an embedding service I would assert lengths or use zip(strict=True). That is exactly the bug the debugging case describes.",
            },
            {
                "q": "app/coach/content/math_stats.py lists math-vectors as a prerequisite of math-matrices. Why does matrix multiplication need vectors first?",
                "a": "A matrix product is a grid of dot products between rows and columns - each output cell is an inner product. Without the dot product, norms and shapes, matmul is memorised index juggling. The prerequisite graph in the content registry encodes that dependency.",
            },
            {
                "q": "The repo compares skill strings with sets and matchers (app/coach/skills.py), not embedding vectors. What would you gain and lose by switching to vectors?",
                "a": "Gain: paraphrase matching ('Postgres' vs 'PostgreSQL') and robustness to spelling. Lose: exactness for ids, acronyms and rare skills, plus explainability - a set intersection is auditable, a similarity score is not. A hybrid (lexical for exact, embeddings for the rest) is the usual answer. The honest current behaviour is deterministic matching, not semantic search.",
            },
            {
                "q": "Why does the content registry in app/coach/content/__init__.py validate the prerequisite graph for cycles?",
                "a": "Prerequisites are a directed graph; a cycle ('vectors needs matrices needs vectors') would make ordering impossible and break any path-based UI. validate() runs a DFS with a visiting set - the standard cycle check - and reports the slug involved. Graphs of dependencies need exactly this kind of invariant check.",
            },
            {
                "q": "app/coach/content/deep_topics.py stores this blueprint with code that prints numeric output. Why keep the expected output in the file?",
                "a": "It makes the lesson executable and testable: the implementation can be run and compared, so a refactor that changes the numbers is caught. A prose-only lesson drifts; an expected output is a regression test for the explanation itself.",
            },
        ],
        "exercise": (
            "Run the code. Then change v to [2, 4] (same direction, double length) and predict what "
            "changes: the dot doubles, the norms change, the cosine stays 0.984, the projection changes. "
            "Verify each prediction. Then pass a 3-element vector to dot() with u and explain the output "
            "using zip's behaviour."
        ),
        "common_errors": [
            "Forgetting that zip truncates on mismatched lengths.",
            "Dividing by a zero norm for the zero vector.",
            "Comparing cosine and dot on unnormalised vectors as if they ranked the same.",
            "Using == 0 for floating point orthogonality.",
            "Treating the L2 norm as the only norm - L1 and L-infinity are different geometries.",
            "Normalising along the wrong axis in a matrix of embeddings.",
        ],
        "modifications": [
            "Implement L1 and L-infinity norms and compare the unit balls conceptually (diamond vs square vs circle).",
            "Use zip(strict=True) and observe the error for mismatched lengths.",
            "Compute the cosine matrix between three vectors and check symmetry and a diagonal of 1.0.",
            "Project u onto v twice - once with the formula, once with numpy.linalg.lstsq - and compare.",
        ],
        "challenge": (
            "Implement cosine similarity for a tiny embedding index (a list of dicts with vectors and "
            "labels), add dimension and zero-vector guards, and return the top-2 matches with scores. Then "
            "show a query where normalising changes the ranking of the top result."
        ),
        "interview": [
            {"q": "What is the difference between dot product and cosine similarity?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why do embedding search systems normalise vectors?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain projection and how it relates to least squares.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-etl-elt": {
        "depth": "full",
        "intro": (
            "In one sentence: ETL transforms data before it is loaded, ELT loads it raw and transforms it "
            "inside the warehouse with SQL - and the difference that matters operationally is whether you "
            "can re-run a transform without touching the source again. This lesson builds both paths on "
            "the same four raw rows and shows what ETL throws away."
        ),
        "what": (
            "ETL (extract, transform, load) cleans and shapes data in a separate compute step before "
            "loading it into the target. ELT (extract, load, transform) lands raw data first and transforms "
            "it in the target warehouse, usually with SQL or dbt. Both are pipelines; the difference is "
            "where the transform runs and whether the raw layer is kept."
        ),
        "why": (
            "Transforms have bugs and requirements change. If raw data is kept, a fix is a re-run over "
            "history; if it was transformed in flight and discarded, you must re-fetch from the source - "
            "which may have changed, rate-limit you, or no longer have the old rows. ELT also lets the "
            "warehouse do the heavy compute and gives analysts auditable SQL models. ETL still wins when "
            "data must be masked before it ever lands, or when the target cannot transform."
        ),
        "where": [
            "Nightly ingestion into a warehouse followed by dbt models",
            "Streaming pipelines that clean events in flight",
            "Regulatory environments where PII must be masked before landing",
            "Small scripts that load a CSV into SQLite",
        ],
        "how": [
            "Extract from APIs, files or databases; land exactly what arrived with a timestamp and source metadata.",
            "Load raw into a bronze/raw layer (append-only, strings when needed).",
            "Transform: clean, cast, dedupe, join and aggregate - in SQL for ELT, in a worker for ETL.",
            "Materialise curated tables (silver/gold) that BI and models read.",
            "Orchestrate with dependencies, retries and idempotent writes.",
            "Validate: row counts, accepted values, uniqueness, freshness.",
            "Re-run from raw after a fix; re-extract only when raw itself is wrong.",
        ],
        "tradeoffs": [
            "Re-runnability vs storage: keeping raw history costs space but makes reprocessing possible.",
            "Latency: ETL can deliver a clean row immediately; ELT adds a transform step inside the warehouse.",
            "Cost: warehouse compute is convenient but can be expensive; external ETL compute is priced differently.",
            "Governance: raw landing exposes PII unless masked at ingest; ETL masking is a real reason to transform early.",
            "Skills: ELT favours SQL analysts; ETL favours code and orchestration engineers.",
            "Debugging: raw data lets you replay the exact input; in-flight transforms leave only logs.",
        ],
        "architecture": [
            "sources -> extractor -> raw/bronze (immutable, append) -> transform (SQL/dbt or worker) -> silver/gold marts -> BI / APIs",
            "an orchestrator schedules tasks, retries failures and tracks lineage",
            "metadata: ingestion time, source, schema version, run id",
            "idempotent loaders: upsert by key or overwrite a partition",
        ],
        "worked_example": (
            "Four raw event rows, one with amount 'oops' and one duplicate id. The ETL function parses in "
            "flight and returns three clean rows - the bad row is gone, leaving only a log line. The ELT "
            "path loads all four raw rows into raw_events, then one SQL statement trims and casts, filters "
            "non-numeric amounts and groups by id taking MAX(ts) to dedupe: two clean rows (id 1 and id 2). "
            "The raw table still has all four rows, so deleting clean_events and re-running the same SQL "
            "gives an identical result - and the rejected row is still there to inspect. Same business "
            "result, very different recovery story."
        ),
        "skeleton": """import sqlite3

RAW = [
    # TODO: four rows: two clean, one bad amount, one duplicate id
]

def parse(row):
    # TODO: return a clean dict or None
    ...

def etl(rows):
    # TODO: transform in flight
    ...

# TODO: print ETL rows and how many were lost
# TODO: load RAW into raw_events exactly as received
# TODO: transform into clean_events with SQL (trim, cast, filter, group by id)
# TODO: delete clean_events, re-run, compare
# TODO: query the rejected raw row
""",
        "implementation": """import sqlite3

RAW = [
    {"id": 1, "amount": " 10 ", "ts": "2026-01-02"},
    {"id": 2, "amount": "20", "ts": "2026-01-03"},
    {"id": 3, "amount": "oops", "ts": "2026-01-03"},
    {"id": 2, "amount": "20", "ts": "2026-01-04"},
]


def parse(row):
    text = row["amount"].strip()
    if not text.lstrip("-").isdigit():
        return None
    return {"id": row["id"], "amount": int(text), "ts": row["ts"]}


def etl(rows):
    # Transform in flight: only clean rows are loaded.
    return [parsed for row in rows if (parsed := parse(row)) is not None]


etl_rows = etl(RAW)
print("ETL loaded:", etl_rows)
print("ETL lost rows:", len(RAW) - len(etl_rows))

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE raw_events (id INTEGER, amount TEXT, ts TEXT)")
conn.executemany("INSERT INTO raw_events VALUES (:id, :amount, :ts)", RAW)
conn.execute("CREATE TABLE clean_events (id INTEGER PRIMARY KEY, amount INTEGER, ts TEXT)")

TRANSFORM = '''
INSERT INTO clean_events (id, amount, ts)
SELECT id, CAST(TRIM(amount) AS INTEGER), MAX(ts)
FROM raw_events
WHERE TRIM(amount) GLOB '[0-9]*'
GROUP BY id
'''

conn.execute(TRANSFORM)
print("raw rows kept:", conn.execute("SELECT count(*) FROM raw_events").fetchone()[0])
first = conn.execute("SELECT id, amount, ts FROM clean_events ORDER BY id").fetchall()
print("clean rows:", first)

# A transform bug is fixed: re-run from raw instead of re-fetching the source.
conn.execute("DELETE FROM clean_events")
conn.execute(TRANSFORM)
second = conn.execute("SELECT id, amount, ts FROM clean_events ORDER BY id").fetchall()
print("re-run identical:", first == second)
print(
    "rejected still inspectable:",
    conn.execute("SELECT id, amount FROM raw_events WHERE TRIM(amount) NOT GLOB '[0-9]*'").fetchall(),
)""",
        "line_notes": [
            "ETL's output is already clean - and already lossy: the rejected row exists only in logs.",
            "The raw table keeps strings exactly as received; typing is a transform decision.",
            "GLOB '[0-9]*' is a guard because SQLite's CAST('oops' AS INTEGER) is 0, not an error.",
            "MAX(ts) with GROUP BY id keeps the latest duplicate; SQLite guarantees a bare column comes from the max row in this case.",
            "DELETE + re-insert from raw is the cheap idempotent re-run: the input is unchanged.",
            "The rejected row is still queryable - the audit advantage of ELT.",
        ],
        "expected_output": """ETL loaded: [{'id': 1, 'amount': 10, 'ts': '2026-01-02'}, {'id': 2, 'amount': 20, 'ts': '2026-01-03'}, {'id': 2, 'amount': 20, 'ts': '2026-01-04'}]
ETL lost rows: 1
raw rows kept: 4
clean rows: [(1, 10, '2026-01-02'), (2, 20, '2026-01-04')]
re-run identical: True
rejected still inspectable: [(3, 'oops')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A revenue report is wrong by a factor of ten after a code change. In an ETL pipeline the "
            "transformed rows were the only copy, so the fix requires re-extracting from the source - "
            "which has since updated its API and no longer returns January rows. You are stuck with the "
            "bad history. In an ELT pipeline you fix the SQL, delete the affected partition and re-run "
            "from raw: minutes, deterministic, and old and new numbers can be diffed. The general "
            "diagnosis: when a transform is suspected, first ask whether the raw input still exists "
            "somewhere. If it does, replay; if not, the real bug is architectural - the pipeline discarded "
            "its source of truth. Then check idempotency: a re-run that doubles rows turns a data bug into "
            "a worse data bug."
        ),
        "followups": [
            {
                "q": "Is ELT always better than ETL?",
                "a": "No. ELT wins for re-runnability, audit and analyst-friendly SQL; ETL wins for masking before landing, streaming, targets that cannot transform, and latency. Many modern stacks are ELT inside the warehouse with a light ETL step at ingest for privacy or volume reduction.",
            },
            {
                "q": "Where does data quality testing fit in each?",
                "a": "In ETL, tests run before load - bad rows can be quarantined. In ELT, tests run on raw and on models after transform (dbt tests: unique, not null, relationships, accepted values). ELT can test more because raw is preserved.",
            },
            {
                "q": "How do you keep a raw layer from becoming a PII liability?",
                "a": "Mask or tokenise sensitive fields at ingest (a light ETL step), restrict access with roles, set retention, and never copy production secrets into the warehouse. Raw is powerful precisely because it is a copy of everything.",
            },
            {
                "q": "What makes a pipeline idempotent?",
                "a": "Re-running it produces the same state: upsert on a key, overwrite a partition, or delete-insert in one transaction. Append-only loads without a dedupe step are the classic non-idempotent mistake, and retries make it worse.",
            },
            {
                "q": "How do you decide what belongs in raw vs a curated model?",
                "a": "Raw: exactly what the source sent, plus ingestion metadata. Curated: typed, deduped, joined and aggregated, one model per business question. If you fix the same cast in five models, move it down; if a model needs everything, it is a raw query in disguise.",
            },
        ],
        "spoken_answer": (
            "ETL transforms before loading; ELT loads raw and transforms in the warehouse, usually with SQL "
            "or dbt. The operationally important difference is recovery: with ELT the raw input is still "
            "there, so a transform bug is a re-run, while with ETL you may have to re-fetch from a source "
            "that has changed. ELT also lets analysts own SQL models and keeps an audit trail. ETL still "
            "makes sense when you must mask PII before landing, or when the target cannot transform. In "
            "practice I keep raw immutable, transform idempotently, test row counts and keys, and re-run "
            "from raw after a fix rather than patching bad rows by hand."
        ),
        "project_drill": [
            {
                "q": "app/discovery/service.py's upsert_job stores both normalised fields and job.raw on DiscoveredJob. Is that ETL or ELT?",
                "a": "It is closer to ELT: the raw payload is preserved next to the typed columns, so a parser fix can be replayed over stored raw instead of re-fetching every source. The normalised columns are the transform; raw is the bronze layer inside one table.",
            },
            {
                "q": "Why does upsert_job look up url_hash first and then find_duplicate before inserting?",
                "a": "Two layers of idempotency: url_hash catches the same URL, find_duplicate catches the same vacancy under a different URL (same external id, normalised company+title, or company+title+location signature). Without the second check, re-posting the same job on another board creates a duplicate that pollutes counts and applications. The unique index on url_hash is the backstop.",
            },
            {
                "q": "app/discovery/base.py exposes canonicalize_url and hash_url. Why canonicalise before hashing?",
                "a": "The same page with tracking parameters, different casing or a trailing slash is the same job. Canonicalising first makes the hash stable, which makes dedupe and the unique index work. Hashing the raw URL would treat every variant as new.",
            },
            {
                "q": "app/db/base.py applies additive column migrations to existing databases. How is that related to ELT replay?",
                "a": "Both assume the old data stays and the new shape is layered on. Adding a column with a default keeps existing rows readable while new transforms use it; re-running init_db is idempotent. It is the schema equivalent of keeping raw history instead of rebuilding from scratch.",
            },
            {
                "q": "Where would you add a raw-layer test in this repo?",
                "a": "On the stored raw payloads: every DiscoveredJob.raw should be parseable by the current parser, and a re-parse should reproduce the normalised fields. That test turns 'we keep raw' into 'raw is actually replayable' - otherwise the raw layer is just an expensive archive.",
            },
        ],
        "exercise": (
            "Run the code. Then add a fifth raw row with a negative amount '-5' and predict both paths: "
            "ETL keeps it (lstrip('-').isdigit() accepts it) while the SQL GLOB '[0-9]*' rejects it. "
            "Explain which behaviour is correct and make the two paths agree."
        ),
        "common_errors": [
            "Calling ELT 'no transformation' - the transform moved, it did not disappear.",
            "Loading raw without masking PII.",
            "Non-idempotent appends that double rows on retry.",
            "Casting bad strings to numbers without a validity check (SQLite returns 0).",
            "Discarding raw data and later needing to reprocess history.",
            "Testing only the final table while the bug was in the raw parse.",
        ],
        "modifications": [
            "Make the SQL transform reject negative amounts too and re-run both paths.",
            "Add an ingestion timestamp column and use it to keep the latest duplicate instead of MAX(ts).",
            "Simulate a transform bug (cast before trim), fix it, and compare re-running from raw vs re-fetching.",
            "Add a uniqueness test on clean_events.id and explain why the GROUP BY is what makes it pass.",
        ],
        "challenge": (
            "Take one real ingestion in this repo, keep its raw payload, and write a replay script that "
            "re-derives the normalised columns from raw and diffs them against what is stored. If they "
            "differ, decide whether the parser or the stored row is wrong."
        ),
        "interview": [
            {"q": "ETL vs ELT - when do you choose each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a pipeline idempotent?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "A transform bug shipped yesterday. How do you recover?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-warehouse": {
        "depth": "full",
        "intro": (
            "In one sentence: a data warehouse is a columnar, analytics-optimised store where the cost of "
            "a query is roughly the bytes it scans - so projection, partitioning and clustering matter "
            "more than indexes tuned for single-row lookups. This lesson models those costs on a tiny "
            "fact table and shows which predicates can prune."
        ),
        "what": (
            "A warehouse is a database designed for analytical workloads: large scans, aggregations and "
            "joins over historical data, organised into schemas and often layered as raw/staging/marts. It "
            "is columnar (each column stored contiguously and compressed) and distributed, with partitions "
            "and clustering metadata. It is not the OLTP database that runs the application."
        ),
        "why": (
            "Analytics asks different questions than transactions: 'sum revenue by month' reads millions "
            "of rows and a few columns; 'get order 42' reads one row. Columnar storage plus compression "
            "makes the first cheap, and partitions let the engine skip whole date ranges. Understanding the "
            "cost model explains why SELECT * is expensive, why a filter on a non-partition column does not "
            "prune, and why the production database should not serve dashboards."
        ),
        "where": [
            "Monthly revenue models built from event data",
            "Querying a terabyte of events for one cohort",
            "BI dashboards over curated marts",
            "Feature tables for offline model training",
        ],
        "how": [
            "Ingest into a raw/staging schema, transform into curated marts (star schemas or wide tables).",
            "Store each column contiguously, compressed; the engine reads only referenced columns.",
            "Partition by a column you filter on (usually date); each partition is a separate file or segment.",
            "Keep per-file min/max metadata (zone maps) so a filter can skip whole segments.",
            "Cluster or sort within partitions by common filter/join keys to improve skipping.",
            "Execute vectorised scans and hash joins in a distributed engine.",
            "Cost usually tracks bytes scanned (or compute time) - which is why projection and pruning matter.",
        ],
        "tradeoffs": [
            "Warehouse vs lake: the warehouse gives governance and SQL performance; the lake is cheaper and more flexible but needs a table format for reliability.",
            "Normalised dimensions vs wide flattened tables: fewer joins vs more scan bytes and duplication.",
            "Partition granularity: daily prunes well but creates many small files; monthly is fewer, larger partitions.",
            "Clustering improves pruning but costs maintenance and cannot help every predicate.",
            "Freshness vs cost: near-real-time ingestion is more expensive than nightly batch.",
            "Using the OLTP database for analytics is free until it competes with application writes and locks.",
        ],
        "architecture": [
            "sources -> ingestion -> raw/staging -> transformed marts -> BI / notebooks / ML",
            "storage layer: columnar files/segments organised by partition",
            "compute layer: the planner uses statistics and partition metadata to prune, then vectorised execution",
            "catalog/metadata: schemas, statistics, lineage",
            "cost: bytes scanned per query, plus storage",
        ],
        "worked_example": (
            "Five fact rows across two months. Filtering January scans 3 rows instead of 5 - partition "
            "pruning. Selecting only qty reads one value per row instead of three - projection: 5 values vs "
            "15. With an 8-byte-per-value cost model the full scan is 120 bytes and the pruned, projected "
            "query 24. A filter on product_id cannot prune because product_id is not the partition key: it "
            "still scans all five rows to find two matches. Joining the fact to the product dimension "
            "produces the report names."
        ),
        "skeleton": """fact = [
    # TODO: five rows: date, product_id, qty across two months
]
dim_product = {1: "Laptop", 2: "Mouse", 3: "Keyboard"}
# TODO: build month partitions
# TODO: scan(month=None) with pruning
# TODO: units_by_product(rows) joining the dimension
# TODO: compare rows scanned and values read (columnar vs row)
# TODO: simple bytes-scanned cost model
# TODO: show a non-partition predicate cannot prune
""",
        "implementation": """fact = [
    {"date": "2026-01-01", "product_id": 1, "qty": 2},
    {"date": "2026-01-02", "product_id": 1, "qty": 1},
    {"date": "2026-01-03", "product_id": 2, "qty": 5},
    {"date": "2026-02-01", "product_id": 2, "qty": 3},
    {"date": "2026-02-02", "product_id": 3, "qty": 4},
]
dim_product = {1: "Laptop", 2: "Mouse", 3: "Keyboard"}

partitions = {}
for row in fact:
    partitions.setdefault(row["date"][:7], []).append(row)


def scan(month=None):
    if month:
        return partitions.get(month, [])
    return [row for part in partitions.values() for row in part]


def units_by_product(rows):
    totals = {}
    for row in rows:
        name = dim_product[row["product_id"]]
        totals[name] = totals.get(name, 0) + row["qty"]
    return dict(sorted(totals.items()))


print("all units:", units_by_product(scan()))
print("january units:", units_by_product(scan("2026-01")))
print("rows scanned: all vs january:", len(scan()), "vs", len(scan("2026-01")))

needed = len(scan()) * 1
row_store = len(scan()) * len(fact[0])
print("values read for sum(qty): columnar", needed, "vs row store", row_store)

print("cost all columns:", len(scan()) * len(fact[0]) * 8, "bytes")
print("cost pruned + projected:", len(scan("2026-01")) * 1 * 8, "bytes")

matching = [row for row in scan() if row["product_id"] == 2]
print("product 2 scans:", len(scan()), "rows for", len(matching), "matches")""",
        "line_notes": [
            "Partitions are keyed by the date prefix here; a real warehouse stores each partition separately.",
            "scan(month) reads only that partition: that is pruning.",
            "sum(qty) needs one column - columnar layout reads one value per row, not the whole row.",
            "The cost model is intentionally simple: bytes = rows * columns * width.",
            "Filtering on product_id cannot prune: it is not the partition key, only a per-row predicate.",
            "dim_product is the dimension table: context joined onto the fact by key.",
        ],
        "expected_output": """all units: {'Keyboard': 4, 'Laptop': 3, 'Mouse': 8}
january units: {'Laptop': 3, 'Mouse': 5}
rows scanned: all vs january: 5 vs 3
values read for sum(qty): columnar 5 vs row store 15
cost all columns: 120 bytes
cost pruned + projected: 24 bytes
product 2 scans: 5 rows for 2 matches""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard query that used to cost a few cents now scans a terabyte. First check the "
            "predicate: WHERE created_at >= '2026-01-01' prunes only if the table is partitioned on "
            "created_at AND the literal has the same type - casting the column (DATE(created_at) = ...) or "
            "comparing a string to a timestamp can disable pruning. Then check projection: SELECT * reads "
            "every column even if the chart needs two. Then check join order and whether a filter runs "
            "after a join that first multiplies rows. Diagnose by comparing bytes scanned with and without "
            "each predicate, not by timing alone. The usual fixes: filter on the partition column with a "
            "compatible literal, select only the needed columns, pre-aggregate into a mart, and cluster on "
            "the common filter key. If the production OLTP database is the one being hammered, the real "
            "fix is moving analytics to the warehouse."
        ),
        "followups": [
            {
                "q": "Why is columnar storage faster for analytics?",
                "a": "Analytics touches few columns over many rows. Columnar layout reads only the referenced columns, compresses each column well (values share a type and domain) and vectorises over contiguous values. Row storage wins when you fetch whole rows by key - the OLTP pattern.",
            },
            {
                "q": "Partitioning vs clustering?",
                "a": "Partitioning physically splits the table into independently scanned pieces (usually by date) and is coarser; clustering/sorting orders data within files so zone maps can skip more. Partition on what you always filter by, cluster on the next most common predicate.",
            },
            {
                "q": "Why not run dashboards on the production database?",
                "a": "Analytical scans compete with application writes for CPU, IO and locks; one bad query can slow checkout. Isolation, workload-specific storage and read replicas are the usual answers - warehouses exist for this separation.",
            },
            {
                "q": "What is a star schema and why does BI like it?",
                "a": "One fact table of events with foreign keys to denormalised dimensions. Fewer joins than a snowflake, a clear grain, easy aggregation - the cost is duplicated dimension attributes and careful SCD handling.",
            },
            {
                "q": "How do you control warehouse cost?",
                "a": "Partition and cluster on real predicates, select only needed columns, materialise common aggregates, cap scanned bytes per query, monitor the most expensive queries and their bytes scanned, and expire unused tables.",
            },
        ],
        "spoken_answer": (
            "A warehouse is the analytics side of the house: columnar storage, partitioned and clustered, "
            "optimised for scans and joins rather than single-row updates. The cost model is bytes "
            "scanned, so my main levers are projection - select only the columns - and pruning - filter on "
            "the partition key with a compatible literal. I keep it separate from the production database "
            "so dashboards cannot slow the app. For modelling I usually want a star schema or curated wide "
            "marts, and I watch query cost as a first-class metric. The common failure is not the engine: "
            "it is SELECT *, a cast on the partition column, or running analytics on OLTP."
        ),
        "project_drill": [
            {
                "q": "This repo has no separate warehouse: in the default local setup SQLite is both the application store and the analytics source. What does that trade off?",
                "a": "It gains zero-ops simplicity and one consistent database; it loses workload isolation and columnar scan speed. Analytical queries in app/coach/gaps.py and app/api/routes.py run on the same engine that serves writes. For a single-user local app that is a reasonable trade; at multi-tenant scale you would replicate to a warehouse.",
            },
            {
                "q": "app/coach/gaps.py aggregates skill demand over discovered_jobs with Python Counters instead of a warehouse GROUP BY. Why?",
                "a": "The data volume is small and the logic needs the full requirement structure (JSON) plus a profile match, so Python is clearer than exploding JSON in SQL. It is the 'pull the needed columns, aggregate in code' pattern. The warehouse equivalent would be a staging table of (job_id, skill, kind) and a GROUP BY.",
            },
            {
                "q": "app/api/routes.py runs a count(DISTINCT DiscoveredJob.id) query and then a paginated select. How is that the warehouse habit of separate count and page queries?",
                "a": "The UI needs the total for pagination but only a page of rows; fetching everything to count in Python would read the whole table. The count query is cheap when indexed and the page query reads only the slice. It is the same separation of 'how many' from 'give me some' that BI tools rely on.",
            },
            {
                "q": "Why does the /jobs query join job_match_scores with a score_version filter?",
                "a": "Without it, several scoring versions per job multiply rows and show stale scores - the classic dimension fan-out. The filter pins one row per job, which is the warehouse rule of defining the grain before joining.",
            },
            {
                "q": "app/db/base.py sets WAL mode and a busy timeout on SQLite. What warehouse lessons does that small configuration illustrate?",
                "a": "WAL lets readers proceed while a writer works - the same read/write separation a warehouse gives by construction; busy_timeout is backpressure instead of instant failure. It is a reminder that even a single-file database needs concurrency thinking once background pipelines and dashboards share it.",
            },
        ],
        "exercise": (
            "Run the code. Then add a March row and predict the new all-units total, the rows scanned for "
            "February and the bytes-scanned cost of the pruned query. Then add product_id as a second-level "
            "partition key in the scan function and show which query benefits."
        ),
        "common_errors": [
            "Running heavy analytics on the OLTP database.",
            "SELECT * in a columnar store - paying for columns you never use.",
            "Casting the partition column in WHERE and silently disabling pruning.",
            "Partitioning by a column that is rarely filtered.",
            "Making thousands of tiny partitions/files.",
            "Joining before filtering and multiplying rows.",
            "Ignoring bytes scanned until the bill arrives.",
        ],
        "modifications": [
            "Change the partition key from month to product_id and recompute which query prunes.",
            "Add a clustered sort by product_id inside each partition and explain which predicate benefits.",
            "Add a third dimension (customer) and a join, then check the grain of the fact table before aggregating.",
            "Double the row width and see which cost line changes (the all-columns scan only).",
        ],
        "challenge": (
            "Take a slow analytical query from any project - or write one over this repo's discovered_jobs "
            "- and produce a before/after table of bytes or rows scanned for three changes: projection, "
            "partition pruning and pre-aggregation. Explain which change helped most and why."
        ),
        "interview": [
            {"q": "Why are warehouses columnar and what does that change about query design?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Partition vs cluster - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you control cost in a warehouse?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
