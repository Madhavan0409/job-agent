"""Deep interview blueprints, batch X.

Six hand-written topics from the SQL, data-science and maths tracks: common
table expressions, normalization, hypothesis testing, correlation and
causation, calculus and gradients, and optimisation. ``deep_topics`` imports
this module and merges ``DEEP_BLUEPRINTS`` into its registry, so this file
imports nothing from the app and can be verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-ctes": {
        "depth": "full",
        "intro": (
            "In one sentence: a CTE names a subquery so one statement reads top to bottom - "
            "and, unlike a view or a temp table, it exists only for that statement. This topic "
            "covers the two shapes (chained and recursive), what materialisation actually "
            "means, working SQLite, a runaway recursion bug and the follow-ups."
        ),
        "what": (
            "A common table expression is a named result defined with WITH before the main "
            "query. It is scoped to one statement, can be referenced several times inside it, "
            "and can be chained: each CTE sees the ones defined before it. WITH RECURSIVE adds "
            "a self-reference - an anchor term plus a recursive term combined with UNION "
            "[ALL] - which is how hierarchies, series and graph walks are expressed. A CTE is "
            "a query, not a table: it has no indexes or statistics of its own."
        ),
        "why": (
            "The same query written as nested subqueries is read inside-out; a CTE chain is "
            "read top to bottom, each step named by what it contains. That matters for review, "
            "for debugging (run each step alone) and for reuse (reference the same CTE twice). "
            "Recursion is the only portable way to express 'repeat until done' in plain SQL. "
            "The trap is believing a CTE is a cached temp table: materialisation is an engine "
            "decision, so a CTE is a readability tool first and a performance tool only after "
            "EXPLAIN says so."
        ),
        "where": [
            "Staging, aggregating and ranking in one readable pipeline",
            "Latest row per group and deduplication",
            "Walking org charts, comment threads and dependency graphs",
            "Splitting a monster report into named steps",
        ],
        "how": [
            "Write `WITH name AS (SELECT ...)`, comma-separate several CTEs, then the final SELECT.",
            "Order matters: a CTE can reference earlier CTEs, never later ones.",
            "Name by content ('recent_applications'), not by step ('cte1', 'step2').",
            "For recursion use WITH RECURSIVE, an anchor term, UNION ALL and a recursive term that joins the CTE back to a base table.",
            "Always add a termination condition: a cycle in the data or a missing WHERE makes the recursion grow without bound.",
            "Debug by running each CTE as its own SELECT, then composing them one at a time.",
            "Check scope: once the statement ends, the CTE name is gone.",
            "Measure before assuming performance: EXPLAIN QUERY PLAN or EXPLAIN ANALYZE shows whether the engine materialised or inlined it.",
        ],
        "tradeoffs": [
            "Readability vs nesting: CTEs name steps, but many trivial CTEs scatter a query that one subquery would keep local.",
            "Reuse vs recomputation: a CTE referenced several times may be materialised once (good) or re-executed per reference (bad) - the engine decides.",
            "Inlining vs optimisation fence: PostgreSQL 12+ inlines non-recursive CTEs by default; MATERIALIZED forces the old behaviour, which can help or hurt.",
            "Recursive elegance vs cost: recursion is clear for hierarchies but has no built-in cycle detection and can explode on fan-out.",
            "CTE vs temp table: a temp table can be indexed and inspected between statements; a CTE cannot and dies with the statement.",
            "UNION vs UNION ALL in recursion: UNION deduplicates (needed sometimes, sorting cost always); UNION ALL is faster but loops forever on cycles.",
        ],
        "architecture": [
            "parser: WITH clause -> named query definitions -> main query",
            "scope: each CTE is visible to later CTEs and the main query, for one statement only",
            "execution: inlined into the main plan or materialised into a transient result - an engine decision",
            "recursive evaluation: anchor rows -> working queue -> recursive term per row -> UNION [ALL] -> repeat until empty",
            "debug surface: every CTE is independently runnable as a SELECT",
        ],
        "worked_example": (
            "Five applications across three jobs. The latest-status CTE ranks rows per job "
            "with ROW_NUMBER and keeps rn = 1: job 10 interview, job 11 applied, job 12 "
            "rejected - identical to the nested-subquery version. The chained CTE filters "
            "created_at >= 2026-01-03 first and aggregates after: applied 2, interview 1, "
            "rejected 1. The recursive org chart starts from ada (manager NULL) and adds one "
            "level per join: ada 0, linus 1, alan 2, grace 2. Finally, selecting from ranked "
            "after the statement fails with 'no such table: ranked' - the CTE was never a "
            "table."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, status TEXT, created_at TEXT);
    INSERT INTO applications VALUES (1, 10, 'applied', '2026-01-02'), (2, 10, 'interview', '2026-01-05');
    CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, manager_id INTEGER);
    INSERT INTO employees VALUES (1, 'ada', NULL), (2, 'linus', 1);
    """
)

# TODO: write the latest-status query as a CTE with ROW_NUMBER and filter rn = 1
# TODO: write the same query as a nested subquery and compare the rows
# TODO: chain two CTEs: filter recent applications, then count by status
# TODO: write a recursive CTE listing each employee with a depth from the root
# TODO: select from the first CTE after the statement and catch the error
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, status TEXT, created_at TEXT);
    INSERT INTO applications VALUES
        (1, 10, 'applied', '2026-01-02'),
        (2, 10, 'interview', '2026-01-05'),
        (3, 11, 'applied', '2026-01-03'),
        (4, 12, 'applied', '2026-01-04'),
        (5, 12, 'rejected', '2026-01-06');
    CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, manager_id INTEGER);
    INSERT INTO employees VALUES (1, 'ada', NULL), (2, 'linus', 1), (3, 'grace', 2), (4, 'alan', 2);
    """
)


def rows(sql):
    return conn.execute(sql).fetchall()


latest = """
WITH ranked AS (
    SELECT job_id, status, created_at,
           ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY created_at DESC) AS rn
    FROM applications
)
SELECT job_id, status FROM ranked WHERE rn = 1 ORDER BY job_id
"""
print("latest per job:", rows(latest))

nested = """
SELECT job_id, status FROM (
    SELECT job_id, status,
           ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY created_at DESC) AS rn
    FROM applications
) WHERE rn = 1 ORDER BY job_id
"""
print("nested agrees:", rows(nested) == rows(latest))

chained = """
WITH recent AS (
    SELECT * FROM applications WHERE created_at >= '2026-01-03'
), counts AS (
    SELECT status, COUNT(*) AS n FROM recent GROUP BY status
)
SELECT status, n FROM counts ORDER BY n DESC, status
"""
print("chained:", rows(chained))

org = """
WITH RECURSIVE chain AS (
    SELECT id, name, manager_id, 0 AS depth FROM employees WHERE manager_id IS NULL
    UNION ALL
    SELECT e.id, e.name, e.manager_id, c.depth + 1
    FROM employees AS e JOIN chain AS c ON e.manager_id = c.id
)
SELECT name, depth FROM chain ORDER BY depth, name
"""
print("org chart:", rows(org))

try:
    rows("SELECT * FROM ranked")
except sqlite3.OperationalError as exc:
    print("after the statement:", exc)''',
        "line_notes": [
            "`ranked` is a named query: the outer WHERE filters on a window alias that SQL cannot filter in the same clause.",
            "The nested version returns the same rows - the CTE changed the shape of the text, not the result.",
            "In the chained query `recent` feeds `counts`: each CTE sees only the ones above it.",
            "The recursive CTE's anchor selects the root (manager_id IS NULL); the recursive term joins employees to the rows already found, so depth grows by one per level.",
            "ORDER BY depth, name is what makes the org list readable - without it the row order is engine-defined.",
            "The final try/except proves scope: `ranked` disappeared when its statement ended.",
        ],
        "expected_output": """latest per job: [(10, 'interview'), (11, 'applied'), (12, 'rejected')]
nested agrees: True
chained: [('applied', 2), ('interview', 1), ('rejected', 1)]
org chart: [('ada', 0), ('linus', 1), ('alan', 2), ('grace', 2)]
after the statement: no such table: ranked""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A recursive org-chart CTE runs forever after an import sets one employee's "
            "manager to a subordinate. The anchor is fine; the recursive term keeps finding "
            "the cycle and appending rows. Diagnose by running the anchor alone, then the "
            "recursive term with a depth column and LIMIT 20 - the same ids repeat at "
            "increasing depth. Do not just cancel the query: find the cycle in the data (a "
            "path column or the visiting/visited DFS used in app/coach/content/__init__.py's "
            "prerequisite check), fix the bad row, and add a depth guard to the CTE. Then test "
            "against a known-good hierarchy and a deliberately cyclic one."
        ),
        "followups": [
            {
                "q": "Is a CTE faster than a subquery?",
                "a": "Not as a rule. It is the same relational expression; the engine may inline it or materialise it. PostgreSQL 12+ inlines non-recursive CTEs by default; SQLite may materialise a CTE referenced more than once. Measure with EXPLAIN ANALYZE - use a CTE for clarity and a temp table when you need indexes or reuse across statements.",
            },
            {
                "q": "What does WITH RECURSIVE actually execute?",
                "a": "The anchor term produces the starting rows. The engine holds them in a working queue, runs the recursive term for each row, appends the new rows with UNION [ALL], and repeats until the recursive term returns nothing. UNION removes duplicates (and pays for a sort); UNION ALL keeps them - which is exactly where cycles become infinite rows.",
            },
            {
                "q": "When would a temp table beat a CTE?",
                "a": "When the intermediate result is reused by several statements, needs an index, or is expensive enough that you want to inspect it. A CTE lives for one statement and cannot be indexed; a temp table can. The cost is explicit cleanup and write overhead.",
            },
            {
                "q": "Can a CTE be indexed?",
                "a": "No. It is not a table with storage of its own - it is a named query. Indexes belong to base tables, and a materialised CTE is a transient result without your indexes. If you need an index on the intermediate, materialise it into a temp table.",
            },
            {
                "q": "How do you choose between a CTE and a view?",
                "a": "Scope and lifecycle: a CTE is per statement and can carry query-specific filters; a view is a persistent named query shared by every caller. Use a CTE for step-by-step composition inside one report, and a view when the same definition is reused across the codebase.",
            },
        ],
        "spoken_answer": (
            "A CTE is a named subquery scoped to one statement, written with WITH. I use it to "
            "turn a nested query into readable steps: stage, aggregate, rank, select - and each "
            "step can be run alone while debugging. A CTE can be referenced several times, but "
            "it is not a cached temp table: PostgreSQL 12+ inlines non-recursive CTEs by "
            "default, while SQLite may materialise one referenced more than once, so "
            "performance claims need EXPLAIN. WITH RECURSIVE handles hierarchies: an anchor "
            "plus a recursive term over UNION ALL, with an explicit termination condition "
            "because cycles are not detected for you. And the scope is the statement - after "
            "it, the name is gone."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/sql.py's sql-cte-readability question shows `recent` feeding `counts`. Why is that two-CTE shape easier to review than one nested query?",
                "a": "Each CTE has one job: filter by date, then aggregate by status. A reviewer can run `recent` alone and check the row set before trusting the counts. The authored answer also warns that a CTE is not a performance guarantee - old PostgreSQL treated it as an optimisation fence, and 12+ may inline it.",
            },
            {
                "q": "The sql-window-vs-group question wraps ROW_NUMBER in a CTE. Why can't the rn = 1 filter live in the same WHERE clause?",
                "a": "Window functions are evaluated after WHERE, so the alias does not exist yet when WHERE runs. A CTE or subquery is the portable fix. The same answer notes that ROW_NUMBER is unique while RANK leaves gaps after ties.",
            },
            {
                "q": "app/api/routes.py builds `stmt` and `count_stmt` from the same join predicate and conditions list. How is that reuse different from a CTE?",
                "a": "It is composition at the Python level: the same `join` expression and the same loop of conditions feed two statements, because the count query needs the filters but not the ORDER BY or LIMIT. A CTE would name the filtered set once inside one SQL statement. Both avoid copy-paste; only the CTE has materialisation semantics.",
            },
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key from discovered_jobs. If that were a CTE, which part would be the CTE and which the main query?",
                "a": "The CTE would be the narrow filtered projection over is_active jobs; the 'main query' is the Python aggregation over those three columns. The lesson is the same as with SQL: keep the intermediate set narrow and named. Loading whole rows would read and materialise far more than the report needs.",
            },
            {
                "q": "app/coach/content/__init__.py validates prerequisites with a `visiting` set. What does that set do that a naive recursive CTE would not?",
                "a": "It detects cycles: a node already on the current path makes visit() return False instead of recursing forever. A recursive CTE has no built-in cycle detection - without a depth guard or a path column it keeps producing rows. The org chart and the prerequisite graph are the same problem, solved in Python here.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change application 1's created_at to 2026-01-07 "
            "and predict the latest-status rows before re-running. Then add a cycle "
            "(UPDATE employees SET manager_id = 3 WHERE id = 1), rerun only the recursive "
            "query with a `WHERE depth < 10` guard, and explain why the guard is necessary."
        ),
        "common_errors": [
            "Assuming a CTE is a cached temp table",
            "Forgetting the termination condition in a recursive CTE",
            "Filtering a window alias in the same WHERE clause",
            "Naming CTEs by step number instead of content",
            "Expecting a CTE to persist beyond its statement",
        ],
        "modifications": [
            "Replace UNION ALL with UNION in the recursive CTE and explain the extra deduplication cost.",
            "Add a path column to detect cycles instead of relying on a depth guard.",
            "Rewrite the chained CTE as nested subqueries and compare the EXPLAIN QUERY PLAN output.",
        ],
        "challenge": (
            "Take the /jobs count + select pair in app/api/routes.py, express it as one SQL "
            "statement with CTEs, and prove the rows match the two-query version with EXCEPT "
            "in both directions."
        ),
        "interview": [
            {"q": "CTE vs subquery vs temp table - when do you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Write a recursive CTE for an org chart and explain termination.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is a CTE materialised? How do you know?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-normalization": {
        "depth": "full",
        "intro": (
            "In one sentence: normalization puts each fact in exactly one place so an update "
            "cannot disagree with itself - and denormalisation is the deliberate, documented "
            "trade of that safety for read speed. This topic covers 1NF to BCNF, the three "
            "anomaly classes, working SQLite, a duplicated-city bug and the follow-ups."
        ),
        "what": (
            "Normalization organises tables so each describes one kind of entity and each fact "
            "is stored once: 1NF atomic values, 2NF no partial dependency on part of a "
            "composite key, 3NF no transitive dependency from a non-key column, BCNF every "
            "determinant is a candidate key. Denormalisation is the reverse on purpose: "
            "duplicate data for reads, with an owner who refreshes it."
        ),
        "why": (
            "Redundancy is not just wasted space - it creates three anomaly classes. Update: "
            "the same city stored on three rows is edited on one. Insert: a company with no "
            "application has nowhere to live. Delete: removing the last application erases the "
            "only record of a job. A normalised schema plus constraints (FOREIGN KEY, UNIQUE, "
            "NOT NULL) makes those states unrepresentable; denormalisation is legitimate only "
            "when the read win is measured and the refresh is owned."
        ),
        "where": [
            "OLTP schemas: one table per entity",
            "Analytics star schemas: deliberate denormalisation",
            "JSON columns for flexible payloads",
            "Event logs, where the fact is the event",
        ],
        "how": [
            "Model entities and relationships first: a table per entity, a foreign key per relationship.",
            "1NF: one value per cell - no comma lists or repeating groups; a junction table for many-to-many.",
            "2NF: with a composite key, every non-key column depends on the whole key, not part of it.",
            "3NF: no non-key column determines another non-key column (city depends on company, not on application id).",
            "BCNF: check overlapping candidate keys; split when a non-superkey determines something.",
            "Enforce what you modelled: PRIMARY KEY, UNIQUE, NOT NULL, FOREIGN KEY - and PRAGMA foreign_keys = ON in SQLite.",
            "Denormalise only with a measured read reason and a refresh owner: materialised view, summary table or pipeline.",
            "Verify the split by joining back and comparing counts with the flat table before deleting it.",
        ],
        "tradeoffs": [
            "Normalised writes: one fact in one place - but more joins per read.",
            "Denormalised reads: fewer joins - but every writer must maintain the copy or it drifts.",
            "Constraints cost insert time but move correctness from application code into the database.",
            "JSON keeps flexible payloads without migrations but hides structure from the planner and the type checker.",
            "Over-normalisation: a table per attribute turns every query into a five-way join.",
            "A star schema is not a mistake: for BI, pre-joined dimensions are the right trade.",
        ],
        "architecture": [
            "conceptual model: entities, relationships, cardinality",
            "logical schema: tables + keys + functional dependencies -> normal-form check",
            "physical schema: constraints, indexes, foreign-key enforcement",
            "derived layer: materialised views and summary tables refreshed by the pipeline",
        ],
        "worked_example": (
            "The flat table stores Acme/Pune on three application rows and Globex/Berlin on "
            "one. After updating only application 1 to Bengaluru, GROUP BY company with "
            "COUNT(DISTINCT city) returns Acme 2, Globex 1 - one company, two cities. The "
            "normalised schema keeps the city once in companies: the same update touches one "
            "row and the join reports Acme 1, Globex 1. It also lets Initech exist with no "
            "jobs, and PRAGMA foreign_keys = ON rejects an application pointing at job 99 "
            "with FOREIGN KEY constraint failed."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE flat (app_id INTEGER PRIMARY KEY, candidate TEXT, job_title TEXT,
                       company TEXT, city TEXT, status TEXT);
    INSERT INTO flat VALUES (1, 'ada', 'Data Analyst', 'Acme', 'Pune', 'applied');
    INSERT INTO flat VALUES (2, 'linus', 'Data Analyst', 'Acme', 'Pune', 'interview');
    """
)

# TODO: update one row's city and detect the inconsistency with COUNT(DISTINCT city)
# TODO: split into companies, jobs and applications with PRIMARY/UNIQUE/FOREIGN KEY
# TODO: backfill from flat, join back and compare
# TODO: turn on foreign keys and try an application with a missing job id
# TODO: add a company with no jobs - something the flat table cannot do cleanly
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE flat (
        app_id INTEGER PRIMARY KEY, candidate TEXT, job_title TEXT,
        company TEXT, city TEXT, status TEXT
    );
    INSERT INTO flat VALUES
        (1, 'ada', 'Data Analyst', 'Acme', 'Pune', 'applied'),
        (2, 'linus', 'Data Analyst', 'Acme', 'Pune', 'interview'),
        (3, 'ada', 'ML Engineer', 'Acme', 'Pune', 'applied'),
        (4, 'grace', 'ML Engineer', 'Globex', 'Berlin', 'rejected');
    """
)


def rows(sql):
    return conn.execute(sql).fetchall()


print("flat:", rows("SELECT app_id, company, city FROM flat ORDER BY app_id"))
conn.execute("UPDATE flat SET city = 'Bengaluru' WHERE app_id = 1")
print("cities per company (count distinct):",
      rows("SELECT company, COUNT(DISTINCT city) FROM flat GROUP BY company ORDER BY company"))

conn.executescript(
    """
    CREATE TABLE companies (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, city TEXT NOT NULL);
    CREATE TABLE jobs (
        id INTEGER PRIMARY KEY,
        company_id INTEGER NOT NULL REFERENCES companies(id),
        title TEXT NOT NULL,
        UNIQUE (company_id, title)
    );
    CREATE TABLE applications (
        id INTEGER PRIMARY KEY,
        candidate TEXT NOT NULL,
        job_id INTEGER NOT NULL REFERENCES jobs(id),
        status TEXT NOT NULL
    );
    INSERT INTO companies VALUES (1, 'Acme', 'Pune'), (2, 'Globex', 'Berlin');
    INSERT INTO jobs VALUES (1, 1, 'Data Analyst'), (2, 1, 'ML Engineer'), (3, 2, 'ML Engineer');
    INSERT INTO applications VALUES
        (1, 'ada', 1, 'applied'), (2, 'linus', 1, 'interview'),
        (3, 'ada', 2, 'applied'), (4, 'grace', 3, 'rejected');
    """
)

joined = """
SELECT a.id, c.name, c.city, j.title
FROM applications AS a
JOIN jobs AS j ON j.id = a.job_id
JOIN companies AS c ON c.id = j.company_id
ORDER BY a.id
"""
print("normalized:", rows(joined))
conn.execute("UPDATE companies SET city = 'Bengaluru' WHERE name = 'Acme'")
conn.commit()
print("after one company update:",
      rows("SELECT c.name, COUNT(DISTINCT c.city) FROM jobs AS j JOIN companies AS c ON c.id = j.company_id GROUP BY c.name ORDER BY c.name"))

conn.execute("PRAGMA foreign_keys = ON")
print("foreign keys on:", rows("PRAGMA foreign_keys"))
try:
    conn.execute("INSERT INTO applications VALUES (5, 'alan', 99, 'applied')")
except sqlite3.IntegrityError as exc:
    print("bad job id:", exc)

conn.execute("INSERT INTO companies VALUES (3, 'Initech', 'Austin')")
print("company with no jobs yet:", rows("SELECT name FROM companies WHERE id NOT IN (SELECT company_id FROM jobs)"))''',
        "line_notes": [
            "The flat table repeats company and city on every application row - redundancy is visible in the first print.",
            "One UPDATE leaves Acme with two distinct cities: the update anomaly, detected by COUNT(DISTINCT city).",
            "jobs.company_id is a foreign key and companies.name is UNIQUE: a company cannot be duplicated by name.",
            "UNIQUE (company_id, title) prevents the same job twice at one company - a business rule in the schema.",
            "After updating companies once, every joined row agrees: the fact lives in one place.",
            "SQLite declares foreign keys but does not enforce them until PRAGMA foreign_keys = ON - the pragma is what makes the bad insert fail.",
        ],
        "expected_output": """flat: [(1, 'Acme', 'Pune'), (2, 'Acme', 'Pune'), (3, 'Acme', 'Pune'), (4, 'Globex', 'Berlin')]
cities per company (count distinct): [('Acme', 2), ('Globex', 1)]
normalized: [(1, 'Acme', 'Pune', 'Data Analyst'), (2, 'Acme', 'Pune', 'Data Analyst'), (3, 'Acme', 'Pune', 'ML Engineer'), (4, 'Globex', 'Berlin', 'ML Engineer')]
after one company update: [('Acme', 1), ('Globex', 1)]
foreign keys on: [(1,)]
bad job id: FOREIGN KEY constraint failed
company with no jobs yet: [('Initech',)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate's email is stored on every application row. After she changes it, "
            "support updates one row and reminder emails still go to the old address from the "
            "other two. Diagnose with `SELECT candidate, COUNT(DISTINCT email) FROM "
            "applications GROUP BY candidate HAVING COUNT(DISTINCT email) > 1` - the "
            "duplicates are the bug. Do not patch the remaining rows by hand: create a "
            "candidates table, backfill one row per candidate, add candidate_id to "
            "applications, update, and only then drop the old column. Add a UNIQUE constraint "
            "and a foreign key so the anomaly cannot return. The same recipe applies to "
            "company city, job title or any repeated attribute."
        ),
        "followups": [
            {
                "q": "Is normalization always the goal?",
                "a": "No. Normalise for integrity in OLTP; denormalise deliberately for read speed in analytics. A star schema is pre-joined dimensions on purpose. What must not happen is accidental redundancy with no owner - that is where update anomalies live.",
            },
            {
                "q": "What is the difference between 3NF and BCNF?",
                "a": "3NF tolerates a non-key determinant when the determined attribute is prime (part of a candidate key); BCNF requires every determinant to be a candidate key. The classic student-subject-teacher table can be 3NF yet violate BCNF. In practice, 3NF plus a review of overlapping keys is usually enough for application schemas.",
            },
            {
                "q": "Is a JSON column 1NF?",
                "a": "At the SQL level yes - one value per cell of a structured type. Relationally it hides a nested relation, so you cannot join or constrain its inner keys. It is a justified document store for unstable payloads; the moment you filter or group by an inner field, extract it into a real column.",
            },
            {
                "q": "How do you denormalise safely?",
                "a": "Prefer derived structures the pipeline rebuilds: a materialised view or summary table. If you must store the copy in a table, one writer owns it, a trigger or job refreshes it, and a reconciliation test compares it with the normalised source. Hand-edited copies drift.",
            },
            {
                "q": "Why does the demo need PRAGMA foreign_keys = ON?",
                "a": "SQLite parses FOREIGN KEY declarations but does not enforce them by default; the pragma is per connection. Other engines enforce them always. It is a good reminder that a constraint you declared is not a constraint you enabled.",
            },
        ],
        "spoken_answer": (
            "Normalization is about putting each fact in exactly one place. 1NF is atomic "
            "values, 2NF removes partial dependencies on a composite key, 3NF removes "
            "transitive dependencies, and BCNF tightens that for overlapping keys. The reason "
            "is not aesthetics: redundancy creates update, insert and delete anomalies. If a "
            "company city is repeated on every application row, one edit makes the table "
            "contradict itself; if a company has no application, it cannot exist. Splitting "
            "into companies, jobs and applications plus foreign keys and unique constraints "
            "makes those states impossible. But denormalisation is a real tool: analytics star "
            "schemas trade integrity for read speed, deliberately and with a refresh owner. "
            "The rule is that redundancy must be a documented decision, not an accident."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py keeps JobMatchScore in its own table with UniqueConstraint(job_id, profile_id, score_version). Why not score columns on DiscoveredJob?",
                "a": "Because a score is one fact about a (job, profile, score version) triple, not about a job. Storing it on the job would overwrite history and mix profiles; the unique constraint makes exactly one row per triple, and app/api/routes.py joins with score_version == SCORE_VERSION to read the current one. That is normalization applied to facts.",
            },
            {
                "q": "discovered_jobs.requirements is a JSON column. Is that a 1NF violation?",
                "a": "At the SQL level no - it is one value per row. Relationally it hides a nested document: the database cannot constrain or join its inner keys. The repo treats it as a flexible scraped payload and extracts structure in Python (app/coach/gaps.py reads required_skills from it). It is a deliberate denormalisation whose cost is the absence of database-level checks on the inner shape.",
            },
            {
                "q": "JobApplication has UniqueConstraint('job_id', 'profile_id'). What anomaly does it prevent?",
                "a": "Two application rows for the same job and profile - which would mean duplicate emails, two statuses and a doubled match score. The constraint encodes the business rule 'one application per job per profile' in the schema, where every writer must obey it, instead of in one code path that could forget.",
            },
            {
                "q": "DiscoveredJob stores company as a string plus company_domain and official_url rather than a companies table. What does that trade?",
                "a": "It avoids forcing a company entity onto messy scraped data - the same company can arrive with different spellings and merging wrongly is worse than not merging. The cost is redundancy and no canonical company id, mitigated by company_domain and official_url. It is the opposite trade from the SQL demo: here the source is unreliable, so the schema stays flexible.",
            },
            {
                "q": "app/coach/content/sql.py's sql-normalization-3nf answer uses customer_city in an orders table. Why is that a 3NF violation?",
                "a": "customer_id already determines customer_city, and customer_city is a non-key column determined by another non-key column - a transitive dependency. A city change would have to update many order rows. The authored answer also says when to denormalise deliberately: star schemas and precomputed dashboard statuses, with the redundancy documented and refreshed.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change only one Globex row in the flat table to "
            "another city and re-run the distinct-city report. Then delete application 4 from "
            "the flat table and from the normalized schema - which tables lose which facts? "
            "Finally, add a job for Initech and explain why no application row is required."
        ),
        "common_errors": [
            "Storing comma-separated lists in a column and calling it 1NF",
            "Repeating an attribute (city, email) on child rows",
            "Confusing normalization with indexing",
            "Declaring foreign keys but never enabling enforcement",
            "Denormalising without a refresh owner",
            "Believing normalized schemas are always faster",
        ],
        "modifications": [
            "Add a skills table and an application_skills junction to replace a comma list.",
            "Add a postal_code that determines city and decide whether it belongs in companies.",
            "Write a migration that backfills companies from the flat table and compare row counts.",
        ],
        "challenge": (
            "Take the flat applications table, migrate it to the normalised schema with a "
            "script, and prove equivalence by comparing the joined rows with EXCEPT in both "
            "directions - then argue where a JSON column is still the right call."
        ),
        "interview": [
            {"q": "Explain 1NF, 2NF and 3NF with one example each.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you deliberately denormalise, and how do you keep it correct?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do foreign keys and unique constraints relate to normalization?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-hypothesis-testing": {
        "depth": "full",
        "intro": (
            "In one sentence: a hypothesis test asks how surprising the data would be if the "
            "null were true, and the p-value is that surprise - not the probability that the "
            "null is true. This topic covers the logic, Type I and II errors, effect size and "
            "intervals, multiple testing, working code, a peeking bug and the follow-ups."
        ),
        "what": (
            "A test states H0 (no effect, or a specific value) and H1, picks a statistic with a "
            "known distribution under H0, and computes the p-value: P(statistic at least as "
            "extreme as observed | H0). Alpha, chosen before looking, controls Type I error (a "
            "false positive); power is 1 minus Type II error, the chance of detecting a real "
            "effect. Significance is not importance: the effect size and confidence interval "
            "answer 'how much, and how uncertain'."
        ),
        "why": (
            "It is the language of A/B tests, model comparisons and quality checks - and the "
            "most overclaimed result in interviews. Two failure modes are everywhere: reading "
            "p as the probability the null is true, and running many tests until one is "
            "significant. Both produce confident wrong decisions. Doing it correctly means "
            "pre-registering the metric and threshold, reporting an interval, and correcting "
            "for multiplicity."
        ),
        "where": [
            "A/B tests of onboarding, pricing and ranking",
            "Deciding whether a model change beats noise",
            "Data-quality checks: is this distribution different?",
            "Screening and alerting with a low base rate",
        ],
        "how": [
            "State H0 and H1 before looking at the data, and fix the metric.",
            "Choose the statistic and its null distribution: z for large-sample proportions, t for small means, Fisher's exact for small counts.",
            "Choose alpha (commonly 0.05) and the minimum detectable effect; power follows from n.",
            "Compute the observed statistic and the two-sided p-value.",
            "Report the effect size and a confidence interval, not just p.",
            "If many tests run, correct: Bonferroni controls the family-wise error rate, Benjamini-Hochberg the false discovery rate.",
            "Do not peek and stop at p < 0.05: fix the horizon or use a sequential design with alpha spending.",
            "Decide, then confirm with a fresh sample or a replication.",
        ],
        "tradeoffs": [
            "Alpha vs power: a stricter threshold lowers false positives but needs more data to detect the same effect.",
            "One-sided vs two-sided: one-sided has more power but only for a pre-declared direction; choosing it after looking is cheating.",
            "z/t tests are efficient but rely on the sampling approximation; Fisher's exact needs no approximation but only fits small tables.",
            "p-value vs interval: p is a compressed summary; the interval carries magnitude and uncertainty - report both.",
            "Bonferroni is simple and conservative; FDR keeps more discoveries but allows some false ones - choose by the cost of each error.",
            "Huge samples make tiny, useless effects significant, which is why the effect size and MDE matter.",
        ],
        "architecture": [
            "question -> H0/H1 + metric + alpha -> sample -> statistic -> null distribution -> p-value + CI -> decision -> correction if multiple",
            "errors: Type I (reject a true H0), Type II (keep a false H0), power = 1 - Type II",
            "small counts: exact hypergeometric (Fisher) instead of a normal approximation",
        ],
        "worked_example": (
            "A/B conversion 50/1000 (5.0%) vs 80/1000 (8.0%): the pooled z-test gives z = "
            "2.721 and a two-sided p = 0.00651, so reject at 5%. The unpooled 95% interval for "
            "the 3-point difference is [0.0084, 0.0516]. In the small table 8/100 vs 15/100 the "
            "exact Fisher two-sided p is 0.1827 - not significant, despite a 7-point raw "
            "difference, because small samples are noisy. With five metrics, Bonferroni says "
            "compare each p with 0.01; with 20 independent null tests there is a 64.2% chance "
            "of at least one p < 0.05 by luck."
        ),
        "skeleton": '''import math

def phi(z):
    # TODO: standard normal CDF from math.erf
    ...

def two_proportion_z(a_success, a_n, b_success, b_n):
    # TODO: pooled standard error, z, two-sided p
    ...

def fisher_two_sided(a_conv, a_n, b_conv, b_n):
    # TODO: hypergeometric probability per table, sum the tables at most as likely
    ...

p_a, p_b, z, p = two_proportion_z(50, 1000, 80, 1000)
# TODO: print rates, z, p, the CI and the Bonferroni threshold
''',
        "implementation": '''import math
from fractions import Fraction
from math import comb


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def two_proportion_z(a_success, a_n, b_success, b_n):
    p_a, p_b = a_success / a_n, b_success / b_n
    pooled = (a_success + b_success) / (a_n + b_n)
    se = math.sqrt(pooled * (1 - pooled) * (1 / a_n + 1 / b_n))
    z = (p_b - p_a) / se
    return p_a, p_b, z, 2 * (1 - phi(abs(z)))


p_a, p_b, z, p = two_proportion_z(50, 1000, 80, 1000)
se_diff = math.sqrt(p_a * (1 - p_a) / 1000 + p_b * (1 - p_b) / 1000)
diff = p_b - p_a
print("rates:", round(p_a, 3), round(p_b, 3))
print("difference:", round(diff, 3))
print("z:", round(z, 3))
print("two-sided p:", round(p, 5))
print("reject H0 at 5%:", p < 0.05)
print("95% CI for the difference:", round(diff - 1.96 * se_diff, 4), round(diff + 1.96 * se_diff, 4))
print("p is P(data | H0), not P(H0 | data):", round(p, 5))


def fisher_two_sided(a_conv, a_n, b_conv, b_n):
    total_conv, total = a_conv + b_conv, a_n + b_n

    def prob(k):
        return Fraction(comb(b_n, k) * comb(a_n, total_conv - k), comb(total, total_conv))

    observed = prob(b_conv)
    low, high = max(0, total_conv - a_n), min(b_n, total_conv)
    return observed, sum(prob(k) for k in range(low, high + 1) if prob(k) <= observed)


observed, exact_p = fisher_two_sided(8, 100, 15, 100)
print("small table, P(observed):", observed, "=", round(float(observed), 4))
print("small table, Fisher two-sided p:", exact_p, "=", round(float(exact_p), 4))

alpha = 0.05
print("Bonferroni alpha for 5 metrics:", alpha / 5)
print("family-wise error over 20 null tests:", round(1 - (1 - alpha) ** 20, 3))''',
        "line_notes": [
            "The pooled standard error is the right one for the test: under H0 both groups share one rate.",
            "The CI uses the unpooled SE because it does not assume the rates are equal - that is why the test and the interval can disagree slightly.",
            "phi() is the normal CDF via erf; the two-sided p doubles the upper tail.",
            "Fisher sums the hypergeometric probability of every table at most as likely as the observed one - exact, with no normal approximation.",
            "Fractions keep the exact p-value: 0.1827 is a decimal rendering, not the definition.",
            "The last two lines make multiplicity concrete: with 20 attempts, 5% each stops being 5%.",
        ],
        "expected_output": """rates: 0.05 0.08
difference: 0.03
z: 2.721
two-sided p: 0.00651
reject H0 at 5%: True
95% CI for the difference: 0.0084 0.0516
p is P(data | H0), not P(H0 | data): 0.00651
small table, P(observed): 74364804090094980/1373777806590262151 = 0.0541
small table, Fisher two-sided p: 752805641296621433/4121333419770786453 = 0.1827
Bonferroni alpha for 5 metrics: 0.01
family-wise error over 20 null tests: 0.642""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A growth team checks an A/B test every morning and ships the first day p < 0.05. "
            "The dashboard shows p = 0.03 on day four, they launch, and the effect vanishes. "
            "Diagnose by counting the looks and by simulating A/A tests - random splits with "
            "no real change - under the same stop rule: far more than 5% cross 0.05 at some "
            "point. The p-value is valid for one pre-planned look, not for repeated ones. Fix "
            "the horizon from a power calculation, or use a sequential test with alpha "
            "spending; always report the interval and the effect size. Then check the unit of "
            "randomisation and how many metrics were tested."
        ),
        "followups": [
            {
                "q": "What exactly does p = 0.03 mean?",
                "a": "If H0 were true, about 3% of experiments would produce data this extreme or more. It is not a 97% chance that H1 is true, and not P(H0 | data) - that would need a prior. It is a compatibility measure between the data and the null.",
            },
            {
                "q": "What is power, and why decide it before the test?",
                "a": "Power is 1 - P(Type II), the chance of detecting a real effect of a given size. It depends on alpha, the effect and n. An underpowered test both misses real effects and, when it does reach significance, tends to overestimate them - the winner's curse. So compute the sample size first.",
            },
            {
                "q": "Why does multiple testing matter, and what do Bonferroni and FDR each control?",
                "a": "Each test at alpha has a 5% false-positive chance; across many tests the chance that at least one is a false positive grows quickly. Bonferroni divides alpha by the number of tests, controlling the family-wise error rate (strict, low power). Benjamini-Hochberg controls the false discovery rate - the expected share of false positives among rejections - which is better when you will follow up on hits.",
            },
            {
                "q": "When would you use a t-test instead of z?",
                "a": "When the sample is small and the variance is estimated from the data: the t distribution has heavier tails to account for that extra uncertainty. For large n the two agree. For proportions the analogous choice is the pooled z-test versus Fisher's exact test on small counts.",
            },
            {
                "q": "What is the difference between statistical and practical significance?",
                "a": "Statistical significance says the effect is unlikely under the null; practical significance says it is big enough to matter. With a huge n, a 0.1% conversion lift is significant and worthless. Decide the minimum detectable effect and the cost before the test, and report the interval.",
            },
        ],
        "spoken_answer": (
            "A hypothesis test compares data with a null: I state H0 and H1, choose a "
            "statistic, and compute the p-value - the chance of data this extreme if H0 were "
            "true. It is not the chance that H0 is true. Alpha controls false positives; power "
            "controls false negatives, and both depend on the effect size and n. I always "
            "report the effect and a confidence interval, because significance is not "
            "importance. When many metrics or many peeks are involved, I correct or use a "
            "sequential design: with 20 null tests the family-wise error at 5% each is 64%. "
            "And I pre-register the metric and the stopping rule, because the fastest way to a "
            "significant result is to keep looking."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/data_science.py's ds-p-value answer stresses that p = 0.03 does not prove the alternative. Why does it also ask for the CI and the actual difference?",
                "a": "Because the p-value only measures compatibility with H0; it carries no magnitude. The same p could come from a tiny effect in a huge sample or a large effect in a small one. The interval and the difference say how big and how uncertain, which is what a decision needs.",
            },
            {
                "q": "The math-hypothesis snippet in app/coach/content/mentor_code_core.py uses the pooled proportion for the standard error. Why pooled there, and unpooled for the interval in this lesson?",
                "a": "The test assumes H0 - both proportions equal - so one pooled estimate is the best rate under that assumption and makes the statistic match its null distribution. The interval estimates the difference without assuming equality, so it uses each group's own variance.",
            },
            {
                "q": "app/coach/content/data_science.py lists 'Multiple testing needs correction (Bonferroni, FDR)'. Why does FDR matter more than Bonferroni on a dashboard with hundreds of metrics?",
                "a": "Bonferroni divides alpha by the number of tests, so with 200 metrics almost nothing can be significant - it controls the chance of any false positive, which is very conservative. FDR controls the expected share of false positives among the metrics you flag, which is the right error if you will investigate the hits. The lesson prints both the Bonferroni threshold and the family-wise error to make the difference concrete.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py's pass condition is that every correct answer scores above every wrong one. Why is that an ordering claim rather than a mean comparison?",
                "a": "It requires separation, not an average difference: one wrong answer scoring above a correct one fails the set even if the means are far apart. A mean comparison with a p-value could pass while individual answers overlap - the same reason an interval is more informative than a p-value.",
            },
            {
                "q": "app/coach/progress.py exposes avg_score next to scored and coverage_pct. Why is an average without n the same mistake as a p-value without n?",
                "a": "Both hide how much data stands behind the number. A track average over one scored topic is not comparable to one over fifty, just as a p-value from 10 observations is far noisier than from 10,000. The file exposes the count and coverage precisely so the average can be read with its denominator.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change 80 conversions to 65 and predict the p-value "
            "and the CI before running - the interval should now include 0. Then apply "
            "Bonferroni for 10 metrics and say which result survives."
        ),
        "common_errors": [
            "Saying p is the probability the null is true",
            "Treating p = 0.06 as proof of no effect",
            "Reporting significance without an effect size or interval",
            "Testing many metrics and reporting the smallest p",
            "Peeking and stopping when p < 0.05",
            "Confusing statistical with practical significance",
        ],
        "modifications": [
            "Switch to a one-sided test and explain when that is legitimate.",
            "Replace the normal approximation with a permutation test and compare the p-values.",
            "Compute the power for the observed effect and explain the winner's curse.",
        ],
        "challenge": (
            "Design an A/B test end to end - metric, MDE, power, sample size, stopping rule, "
            "multiplicity correction and the final report - then argue what would make you "
            "not ship a significant result."
        ),
        "interview": [
            {"q": "What is a p-value, and what is it not?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Type I vs Type II error - how do they relate to alpha and power?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle multiple comparisons across many metrics?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-correlation": {
        "depth": "full",
        "intro": (
            "In one sentence: correlation measures how two variables move together - linear "
            "(Pearson) or monotonic (Spearman) - and says nothing about which one causes the "
            "other. This topic covers the formulas, what r hides, confounders and colliders, "
            "working code, a dashboard correlation bug and the follow-ups."
        ),
        "what": (
            "Pearson r is the covariance divided by the product of standard deviations: a "
            "number in [-1, 1] measuring linear association. Spearman is Pearson on ranks, so "
            "it measures monotonic association and survives monotonic transforms and outliers. "
            "r = 0 means no linear association - not no relationship. Causation needs a "
            "design: randomisation, or an explicit causal model with stated assumptions. A "
            "confounder causes both variables; a collider is caused by both, and adjusting for "
            "it creates bias."
        ),
        "why": (
            "Correlation is the first number anyone computes and the most abused. It is "
            "sensitive to outliers, blind to curves, and trivially confounded by a third "
            "variable or a time trend. Reporting it without a plot, a rank check and a "
            "confounder argument is how dashboards end up recommending nonsense. The same "
            "machinery is right for feature screening in ML - and for spotting leakage."
        ),
        "where": [
            "EDA and feature screening",
            "Dashboard metric relationships",
            "Model diagnostics: residual correlation",
            "Observational studies and A/B test readouts",
        ],
        "how": [
            "Plot first: a scatter, then bin means. Anscombe's quartet has the same r for four different shapes.",
            "Compute Pearson for linear association; compute Spearman for monotonic or outlier-prone data.",
            "Check the outliers: recompute with and without the top points and see how far r moves.",
            "For non-linear relations, correlate a transform or |x|, or fit a model and inspect residuals.",
            "For a third variable, stratify or compute partial correlation by regressing both on it.",
            "Use a DAG before adjusting: confounding says adjust, collider says do not.",
            "For causal claims, ask for temporal order, mechanism, dose-response and ideally an experiment.",
        ],
        "tradeoffs": [
            "Pearson uses all magnitudes and is efficient for linear data, but one outlier can change the story.",
            "Spearman is robust and catches monotonic curves, but discards magnitudes and misses non-monotonic shapes.",
            "Stratifying controls confounding but shrinks n per group and can open collider bias if the stratifier is downstream of both.",
            "Removing outliers cleans r but may delete a real failure - inspect, do not apply a rule.",
            "Correlation screening is fast but selects redundant features and misses interactions; regularised models often do better.",
            "Partial correlation assumes linear adjustment; for non-linear confounders use matching or a model.",
        ],
        "architecture": [
            "raw pairs -> plot and missingness -> Pearson + Spearman -> outlier sensitivity -> subgroup/partial analysis -> causal decision",
            "causal graph: confounder -> adjust; collider -> do not adjust; mediator -> depends on the estimand",
        ],
        "worked_example": (
            "The U shape y = x^2 has Pearson 0.0 and Spearman 0.0 - yet corr(|x|, y) is 0.961: "
            "both measures are blind to a non-monotonic relationship. The exponential y = 2^x "
            "has Pearson 0.933 but Spearman 1.0 - perfectly monotonic, badly linear. One "
            "outlier moves Pearson from 0.951 to 0.683 while Spearman stays 0.94. Ice-cream "
            "sales and drowning correlate at 0.99; temperature correlates with each at 0.997 "
            "and 0.993; after removing the temperature trend the partial correlation is 0.0."
        ),
        "skeleton": '''import math
from statistics import mean

def pearson(xs, ys):
    # TODO: covariance over the product of standard deviations
    ...

def ranks(values):
    # TODO: average ranks for ties
    ...

def spearman(xs, ys):
    # TODO: pearson on ranks
    ...

def residuals_on(xs, ys):
    # TODO: least-squares line, return the residuals
    ...

# TODO: U shape, exponential, an outlier, and ice cream vs drowning controlling temperature
''',
        "implementation": '''import math
from statistics import mean


def pearson(xs, ys):
    mx, my = mean(xs), mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    return cov / math.sqrt(vx * vy)


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            result[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return result


def spearman(xs, ys):
    return pearson(ranks(xs), ranks(ys))


def residuals_on(xs, ys):
    mx, my = mean(xs), mean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return [y - (my + slope * (x - mx)) for x, y in zip(xs, ys)]


curve_x = [-3, -2, -1, 0, 1, 2, 3]
curve_y = [9, 4, 1, 0, 1, 4, 9]
print("U-shape pearson:", round(pearson(curve_x, curve_y), 3), "spearman:", round(spearman(curve_x, curve_y), 3))
print("U-shape |x| vs y:", round(pearson([abs(x) for x in curve_x], curve_y), 3))

exp_x = [1, 2, 3, 4, 5]
exp_y = [2, 4, 8, 16, 32]
print("exponential pearson:", round(pearson(exp_x, exp_y), 3), "spearman:", round(spearman(exp_x, exp_y), 3))

out_x = [1, 2, 3, 4, 5, 6, 7, 8]
out_y = [2, 4, 5, 4, 5, 7, 8, 9]
print("clean pearson:", round(pearson(out_x, out_y), 3), "spearman:", round(spearman(out_x, out_y), 3))
out_y[-1] = 40
print("with outlier pearson:", round(pearson(out_x, out_y), 3), "spearman:", round(spearman(out_x, out_y), 3))

temp = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
ice_cream = [20.8, 22.3, 23.9, 25.6, 27.5, 29.5, 31.6, 33.9, 36.3, 38.8]
drowning = [31, 32, 37, 38, 43, 44, 49, 50, 55, 56]
print("raw corr(ice cream, drowning):", round(pearson(ice_cream, drowning), 3))
print("temperature vs each:", round(pearson(temp, ice_cream), 3), round(pearson(temp, drowning), 3))
partial = pearson(residuals_on(temp, ice_cream), residuals_on(temp, drowning))
print("partial corr controlling temperature:", round(partial, 3))''',
        "line_notes": [
            "ranks() averages tied ranks - that is why Spearman is exactly Pearson on ranks, ties included.",
            "The U-shape pair prints 0.0 twice: a strong relationship with a zero linear and monotonic summary.",
            "|x| recovers the U shape because it turns the symmetric curve into a monotone one - the transform is the analysis.",
            "The exponential is a perfect rank relationship (1.0) even though Pearson lags at 0.933: monotonic is not linear.",
            "Replacing one value with 40 moves Pearson by 0.27 and Spearman not at all - the outlier demonstration.",
            "Partial correlation is the correlation of residuals after regressing both variables on temperature: the shared driver is removed.",
        ],
        "expected_output": """U-shape pearson: 0.0 spearman: 0.0
U-shape |x| vs y: 0.961
exponential pearson: 0.933 spearman: 1.0
clean pearson: 0.951 spearman: 0.94
with outlier pearson: 0.683 spearman: 0.94
raw corr(ice cream, drowning): 0.99
temperature vs each: 0.997 0.993
partial corr controlling temperature: 0.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard shows a 0.9 correlation between weekly active users and support "
            "tickets, and someone proposes hiring agents per user. Both series simply grow "
            "over time. Diagnose: plot both against the week, detrend (difference or regress "
            "on time), and recompute - the correlation often collapses. Also check the outlier "
            "week (an incident) because Pearson may be riding it. Fix: report the detrended or "
            "partial correlation, state the window and n, and only then discuss mechanism. If "
            "a real relationship remains, look for a confounder such as releases or marketing "
            "before proposing a causal story."
        ),
        "followups": [
            {
                "q": "Pearson or Spearman - how do you choose?",
                "a": "Pearson when the relationship is linear and magnitudes matter; Spearman when it is monotonic, the data is ordinal, or outliers would dominate. Compute both: a large gap between them is itself a diagnostic that the shape is not linear.",
            },
            {
                "q": "Does r = 0 mean the variables are independent?",
                "a": "No. It means no linear association. y = x^2 has r = 0 and a perfect relationship - the lesson shows 0.0 for both Pearson and Spearman, while corr(|x|, y) is 0.961. Always plot.",
            },
            {
                "q": "How does one outlier change r?",
                "a": "It has leverage: Pearson squares deviations, so a far point can dominate both covariance and variance. In the demo one value moves r from 0.951 to 0.683 while Spearman is unchanged. Report the value with and without the point and explain which is the real data.",
            },
            {
                "q": "What is the difference between a confounder and a collider?",
                "a": "A confounder causes both variables - adjust for it. A collider is caused by both - adjusting for it creates a spurious association (Berkson's paradox: among hospital patients, two unrelated diseases look negatively correlated). A DAG decides which is which; the correlation number cannot.",
            },
            {
                "q": "How is correlation used in feature selection, and what is the risk?",
                "a": "It finds redundant features (high pairwise r) and candidate leakage (a feature correlated with the target in a way that would not be available at prediction time). The risk is that r only sees linear pairs, misses interactions, and - for leakage - a high correlation may be a warning rather than a gift.",
            },
        ],
        "spoken_answer": (
            "Correlation measures co-movement, not causation. Pearson is the normalised "
            "covariance and only sees linear association; Spearman is Pearson on ranks and "
            "sees monotonic association while surviving outliers. Both can be zero for a "
            "strong U-shaped relationship - my lesson shows exactly that, and corr(|x|, y) "
            "recovers it at 0.961. So I plot first, then compute both, then check the "
            "outliers. If a third variable drives both - ice cream and drowning are both "
            "driven by temperature - the raw correlation is 0.99 and the partial correlation "
            "after removing temperature is 0.0. And before saying any of it means one thing "
            "causes another, I want temporal order, a mechanism and ideally an experiment."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/data_science.py's ds-correlation topic says r = 0 does not rule out a non-linear relationship. How does the lesson's U shape demonstrate it?",
                "a": "Pearson and Spearman both return 0.0 for y = x^2, yet |x| vs y returns 0.961 - a perfect symmetric relationship with zero linear and zero monotonic summary. It is the cheapest possible argument for plotting before trusting a coefficient.",
            },
            {
                "q": "The ds-correlation-causation question lists four explanations for an observed association and says 'more data fixes confounding' is wrong. Why?",
                "a": "More data shrinks variance but does not remove bias: if a third variable drives both metrics, the correlation stays just as strong with a million rows - now with a tiny p-value. Only design (randomisation, adjustment, a plausible DAG) addresses confounding. The authored answer also warns that adjusting for a collider can create bias.",
            },
            {
                "q": "app/coach/content/data_science.py's ds-eda topic lists 'ignoring missingness patterns that correlate with the target' as a mistake. Why is that correlation worth investigating?",
                "a": "If missingness correlates with the target, the missing data is not missing at random - the mechanism carries information and can bias both training and evaluation. Check the missing rate per target class before imputing, and consider an explicit missing indicator rather than silently filling with the mean.",
            },
            {
                "q": "app/coach/progress.py reports a track's avg_score together with scored and coverage_pct. Why can a track with a high average have low coverage, and why report both?",
                "a": "The average is computed only over scored topics, so one lucky scored topic out of fifty gives a high average with 2% coverage. The count and coverage say how much the average represents - the same denominator argument as n next to a correlation.",
            },
            {
                "q": "app/coach/gaps.py counts how many jobs require each skill. Why is the raw count not comparable across skills without the report's totals?",
                "a": "The count is an exposure: a skill appearing in 30 jobs out of 30 scanned is common; 30 out of 3,000 is noise. The report returns jobs_scanned and missing_total alongside the counts so a rate can be computed. Correlating raw counts across skills would just reproduce how often each skill is mentioned, not how important it is.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then replace the U-shape data with y = x^3 and predict "
            "Pearson and Spearman before running. Then add one point (10, 1000) to the "
            "exponential data and watch Pearson change while Spearman stays 1.0."
        ),
        "common_errors": [
            "Saying correlation proves causation",
            "Treating r = 0 as independence",
            "Trusting Pearson without a scatter plot",
            "Ignoring a time trend or confounder",
            "Adjusting for a collider",
            "Dropping outliers to make the story work",
        ],
        "modifications": [
            "Add Anscombe's quartet and show four different shapes with the same r.",
            "Replace Pearson with bin means (or a distance-correlation sketch) for the U shape.",
            "Add a collider example and show that the partial correlation appears after adjusting.",
        ],
        "challenge": (
            "Take two metrics from a real dashboard (or the progress data in this repo), test "
            "whether their correlation survives detrending and stratification, and write the "
            "three-sentence causal caveat you would attach to the chart."
        ),
        "interview": [
            {"q": "Pearson vs Spearman - and when is r misleading?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you decide whether a correlation is causal?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Confounder vs collider - give an example of each.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-calculus": {
        "depth": "full",
        "intro": (
            "In one sentence: the derivative is the local slope of a function, the gradient "
            "collects one slope per input, and the chain rule is the arithmetic that backprop "
            "implements. This topic covers the definition, the rules, critical points and their "
            "classification, numerical differentiation, working code, a gradient-check bug and "
            "the follow-ups."
        ),
        "what": (
            "The derivative f'(x) is the limit of (f(x+h) - f(x))/h as h tends to zero: the "
            "instantaneous rate of change. The gradient is the vector of partial derivatives; "
            "it points in the direction of steepest increase, so -gradient is steepest descent. "
            "The chain rule composes: (f o g)'(x) = f'(g(x)) g'(x). A critical point has zero "
            "gradient and can be a minimum, a maximum or a saddle - the second derivative (or "
            "the Hessian's eigenvalues in several dimensions) classifies it. Numerically we "
            "approximate the derivative with finite differences."
        ),
        "why": (
            "Every training loop is this: compute a loss, compute its gradient by the chain "
            "rule, step the opposite way. The failure modes live here too - a zero gradient "
            "mistaken for a minimum, a step too large, a numeric gradient check with a bad h. "
            "Being able to derive a gradient by hand and check it numerically is what lets you "
            "debug an optimiser instead of trusting it."
        ),
        "where": [
            "Neural network training: backprop is the chain rule",
            "Least-squares regression",
            "Sensitivity analysis: how the output moves with an input",
            "Gradient-checking a hand-written layer",
        ],
        "how": [
            "Differentiate term by term with the power, product, quotient and chain rules.",
            "For a composition, differentiate the outside and multiply by the inside derivative.",
            "Collect the partial derivatives into the gradient vector.",
            "Set the gradient to zero to find critical points.",
            "Classify with the second derivative: positive -> minimum, negative -> maximum, zero -> inconclusive (check the sign change or higher derivatives).",
            "In several dimensions inspect the Hessian's eigenvalues - a saddle has mixed signs.",
            "Check a numeric gradient with a central difference at a sensible h and compare with the analytic value.",
            "Scale h with the variable magnitude and use float64: too small amplifies cancellation, too large adds truncation error.",
        ],
        "tradeoffs": [
            "Symbolic differentiation is exact but can explode in expression size; numeric is simple but approximate; autodiff is exact and cheap for compositions - which is why frameworks use it.",
            "Forward difference has O(h) error; central difference has O(h^2) at two evaluations per coordinate.",
            "Too small h suffers floating-point cancellation, too large h suffers truncation - the total error is U-shaped in h.",
            "Second derivatives are noisier numerically, and a full Hessian costs O(n^2) storage.",
            "A zero gradient is cheap to test but insufficient for a minimum; the second-order check costs more.",
        ],
        "architecture": [
            "function -> derivative rules (sum, product, chain) -> gradient vector -> Hessian -> classification",
            "numeric check: central difference per coordinate -> compare with analytic -> relative error",
            "backprop: computational graph -> forward values -> backward chain rule -> parameter gradients",
        ],
        "worked_example": (
            "f(x) = x^3 - 3x at x = 2: numeric 9.0, exact 3*4 - 3 = 9. g(x, y) = x^2 + 3xy at "
            "(1, 2): gradient [8.0, 3.0], exact [2 + 6, 3]. h(x) = f(x^2) at x = 2: numeric "
            "180.0, exact f'(4) * 4 = 45 * 4 = 180. Critical points of f: at x = -1 and x = +1 the "
            "gradient rounds to 0, but f'' is -6 and +6 - a maximum and a minimum. For the "
            "saddle x^2 - y^2 at (0, 0) the gradient is [0, 0] and the second derivatives are "
            "+2 and -2: mixed signs, so not a minimum."
        ),
        "skeleton": '''def derivative(f, x, h=1e-6):
    # TODO: central difference
    ...

def gradient(f, point, h=1e-6):
    # TODO: perturb one coordinate at a time
    ...

def second_derivative(f, x, h=1e-4):
    # TODO: central second difference
    ...

f = lambda x: x ** 3 - 3 * x
# TODO: compare numeric and exact derivatives, then classify x = -1 and x = 1
''',
        "implementation": '''def derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)


def gradient(f, point, h=1e-6):
    return [
        (f(*[p + (h if i == j else 0) for j, p in enumerate(point)])
         - f(*[p - (h if i == j else 0) for j, p in enumerate(point)])) / (2 * h)
        for i in range(len(point))
    ]


def second_derivative(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


f = lambda x: x ** 3 - 3 * x
g = lambda x, y: x ** 2 + 3 * x * y
composed = lambda x: f(x ** 2)

print("f'(2) numeric:", round(derivative(f, 2), 3), "exact:", 3 * 2 ** 2 - 3)
print("grad g(1,2):", [round(v, 2) for v in gradient(g, [1, 2])], "exact:", [2 * 1 + 3 * 2, 3 * 1])
print("chain rule h'(2):", round(derivative(composed, 2), 3), "exact:", round(derivative(f, 4) * 2 * 2, 3))

for x in (-1.0, 1.0):
    print(f"critical point x={x:+.0f}:", "f'=", round(derivative(f, x), 6), "f''=", round(second_derivative(f, x), 2))

saddle = lambda x, y: x ** 2 - y ** 2
print("saddle grad at (0,0):", [round(v, 6) for v in gradient(saddle, [0.0, 0.0])])
print("saddle second derivatives:",
      round(second_derivative(lambda t: saddle(t, 0.0), 0.0), 2),
      round(second_derivative(lambda t: saddle(0.0, t), 0.0), 2))''',
        "line_notes": [
            "The central difference evaluates f on both sides, cancelling the first-order error term - that is why it is O(h^2).",
            "round(..., 3) hides the numerical error; the exact value printed next to it is the check.",
            "gradient() perturbs one coordinate at a time and leaves the others fixed - the definition of a partial derivative.",
            "The composed function h(x) = f(x^2) is differentiated numerically and compared with f'(x^2) * 2x - the chain rule.",
            "At both critical points f' rounds to 0.0, but f'' is -6 at -1 and +6 at 1: the sign classifies maximum vs minimum.",
            "The saddle also has a zero gradient, with second derivatives of mixed sign - zero gradient is not enough.",
        ],
        "expected_output": """f'(2) numeric: 9.0 exact: 9
grad g(1,2): [8.0, 3.0] exact: [8, 3]
chain rule h'(2): 180.0 exact: 180.0
critical point x=-1: f'= 0.0 f''= -6.0
critical point x=+1: f'= 0.0 f''= 6.0
saddle grad at (0,0): [0.0, 0.0]
saddle second derivatives: 2.0 -2.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A hand-written layer passes a gradient check at h = 1e-3 but fails in training. "
            "Diagnose: print the relative error per parameter and sweep h from 1e-2 down to "
            "1e-12. If the best error is around 1e-5 and the error at 1e-12 is huge, the check's "
            "h was the problem (cancellation), not the layer. If one parameter has a large "
            "error at every h, the analytic gradient is wrong - often a missing chain-rule "
            "factor or a reused variable. Also check the function is smooth where you check (a "
            "ReLU at 0 has no derivative), run in float64, and use the same fixed inputs and "
            "seed for both sides."
        ),
        "followups": [
            {
                "q": "Why does the gradient point uphill?",
                "a": "The first-order Taylor expansion is f(x + d) ~ f(x) + grad . d. Among unit directions d, the dot product is largest when d is parallel to the gradient (Cauchy-Schwarz), so the gradient is steepest ascent - and its negative is steepest descent.",
            },
            {
                "q": "What is the chain rule, and where does backprop use it?",
                "a": "For a composition, the derivative is the product of the outer derivative evaluated at the inner value and the inner derivative. Backprop applies it from the loss backwards, multiplying each layer's local derivative by the upstream gradient - the same factor repeated, which is why small derivatives vanish with depth.",
            },
            {
                "q": "Is a zero gradient a minimum?",
                "a": "No. It is a stationary point: a minimum, a maximum or a saddle. The second derivative (or Hessian eigenvalues) classifies it; the saddle x^2 - y^2 has mixed signs. In high-dimensional deep learning most stationary points are saddles or plateaus, which is why training stalls without being at a minimum.",
            },
            {
                "q": "Why is the central difference better than the forward difference?",
                "a": "Its truncation error is O(h^2) instead of O(h) because the first-order terms cancel. It costs two function evaluations per coordinate instead of one, which is why it is the default for gradient checks.",
            },
            {
                "q": "Why does h matter, and what is a good choice?",
                "a": "Too large gives truncation error, too small gives floating-point cancellation. For central differences with float64 the sweet spot is around eps^(1/3) times the scale of x - roughly 1e-5 to 1e-6 - which is why the repo snippet uses h = 1e-6.",
            },
        ],
        "spoken_answer": (
            "The derivative is the instantaneous slope, and the gradient is its vector "
            "version - one partial derivative per input, pointing uphill. In training we move "
            "against it, which is why every update is x minus lr times the gradient. The chain "
            "rule is the whole engine: a composition differentiates as outside times inside, "
            "and backprop is exactly that applied layer by layer from the loss. A zero "
            "gradient only means stationary - it can be a maximum or a saddle, so I check the "
            "second derivative or the Hessian before claiming a minimum. And because I do not "
            "trust hand-derived gradients, I check them against a central difference with a "
            "sensible h - too small and floating-point cancellation dominates, too large and "
            "the approximation is just wrong."
        ),
        "project_drill": [
            {
                "q": "The math-calculus snippet in app/coach/content/mentor_code_core.py uses a central difference with h = 1e-6. Why is that a sensible h, and what happens at 1e-12?",
                "a": "For float64 the optimal central-difference step is around eps^(1/3) times the scale of x - about 6e-6 - because truncation error falls with h^2 while rounding error grows as eps/h. At 1e-12 the subtraction f(x+h) - f(x-h) loses almost all significant digits and the result is noise. The snippet prints the exact value next to the numeric one so the error is visible.",
            },
            {
                "q": "app/coach/content/coding.py's ml-logistic-step solution uses gradient (p - y) * x. Where did the sigmoid's derivative go?",
                "a": "It cancels. For binary cross-entropy with a sigmoid output, dL/dz is exactly p - y, so the sigma'(z) factor is absorbed into the clean expression. The exercise's own explanation says this is one step, not training - a second drill in the difference between an update rule and a loop.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's federated local_train does `w -= lr * Xb.T @ (Xb @ w - y) / len(y)`. Which gradient is that?",
                "a": "It is X^T (Xw - y) / n - the gradient of (1/(2n)) ||Xw - y||^2, mean squared error with the factor 2 folded into the learning rate. Reading it as 'the MSE gradient' and then wondering why lr behaves differently from another implementation is a classic off-by-a-factor-2 confusion.",
            },
            {
                "q": "The dl-finetuning snippet in app/coach/content/mentor_code_ml.py calls optimizer.zero_grad() before loss.backward(). Why?",
                "a": "PyTorch accumulates gradients into .grad by default, so without zeroing each step adds to the previous batch's gradient - effectively a growing, stale step. It is the same state-management issue as momentum's velocity: the optimiser carries state between steps, and you must decide when to reset it.",
            },
            {
                "q": "app/coach/content/math_stats.py gives math-optimization the prerequisite math-calculus. Why is calculus required?",
                "a": "Because gradient descent is defined by the gradient, and classifying what it converges to needs second derivatives: positive curvature is a minimum, mixed signs a saddle. Without the calculus you can run the loop but cannot explain divergence, plateaus or why a zero gradient is not success.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change h to 1e-2 and 1e-12 and predict which "
            "derivative prints are wrong before running. Then replace f with cos and verify "
            "the derivative at 0 and at pi against the exact -sin."
        ),
        "common_errors": [
            "Assuming a zero gradient means a minimum",
            "Confusing the average slope over a step with the derivative",
            "Forgetting the inside derivative in the chain rule",
            "Using an h that is too small and trusting the noisy result",
            "Checking a gradient where the function is not differentiable",
            "Dropping the factor of 2 in a squared-error derivative without folding it into the lr",
        ],
        "modifications": [
            "Use a forward difference and compare its error with the central one at the same h.",
            "Add a Hessian for a two-variable function and classify a saddle by eigenvalues.",
            "Implement a tiny autodiff Value class and check it against the numeric gradient.",
        ],
        "challenge": (
            "Implement reverse-mode autodiff for +, * and ** on a small Value class, then "
            "verify every gradient against a central difference and explain where the two "
            "disagree."
        ),
        "interview": [
            {"q": "Why does gradient descent use the negative gradient?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain the chain rule and how backprop uses it.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Zero gradient - is that a minimum? How do you check?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-optimization": {
        "depth": "full",
        "intro": (
            "In one sentence: optimisation searches for the input that minimises an "
            "objective, and gradient descent does it by repeatedly stepping downhill - so "
            "the learning rate decides whether you crawl, converge or diverge. This topic "
            "covers convexity, local minima and saddles, momentum and adaptive methods, "
            "working code, an exploding-loss bug and the follow-ups."
        ),
        "what": (
            "An optimisation problem is min f(x) over x. Gradient descent iterates x_{t+1} = "
            "x_t - lr * grad f(x_t). With a convex f and a suitable lr it converges to the "
            "global minimum; with a non-convex f it converges to some stationary point - a "
            "local minimum, a saddle or a flat region. Momentum accumulates a velocity, Adam "
            "scales the step per parameter using running estimates of the gradient moments, "
            "and regularisation adds a penalty to the objective."
        ),
        "why": (
            "Every trained model is an optimisation result, and most training failures are "
            "optimisation failures: lr too large (the loss explodes or turns NaN), too small "
            "(it crawls or looks stuck), bad conditioning (it oscillates in one direction and "
            "crawls in another), or a saddle mistaken for a minimum. Understanding the "
            "dynamics is how you read a loss curve and fix it instead of tuning blindly."
        ),
        "where": [
            "Training every neural network",
            "Fitting logistic and linear regression",
            "Hyperparameter tuning and schedules",
            "Resource allocation and scheduling objectives",
        ],
        "how": [
            "Define the objective and, if possible, its gradient analytically.",
            "Choose a start and a learning rate; for a quadratic the stable range depends on the largest curvature (lr < 2/L).",
            "Iterate x <- x - lr * grad(x), tracking the loss.",
            "Read the loss curve: smooth decrease, oscillation, plateau and explosion each have a different cause.",
            "For ill-conditioned problems add momentum, normalise features or use an adaptive method such as Adam.",
            "For non-convex problems try several restarts and keep the best validation checkpoint.",
            "Add regularisation if training loss falls while validation rises.",
            "Stop on a validation criterion, not only a small gradient - a plateau can be a saddle.",
        ],
        "tradeoffs": [
            "Large lr: fast progress, oscillation or divergence; small lr: stable but slow and easily mistaken for stuck.",
            "Momentum smooths zigzag at the cost of overshoot and one more hyperparameter.",
            "Adam adapts per parameter and needs little tuning, but carries state and may generalise worse than well-tuned SGD in some settings.",
            "Batch GD uses the exact gradient and is slow per step; SGD is noisy and cheap - and the noise can help escape saddles.",
            "Convexity gives global guarantees but excludes most models; non-convex reality needs restarts and validation.",
            "Regularisation reduces overfitting but adds bias - another optimisation-vs-generalisation trade.",
        ],
        "architecture": [
            "objective + gradient -> update rule -> iterate -> stopping rule -> best checkpoint by validation",
            "update families: GD, SGD/minibatch, momentum, AdaGrad/RMSProp/Adam",
            "diagnostics: loss curve, gradient norm, per-parameter update size, validation gap",
        ],
        "worked_example": (
            "On f(x, y) = (x-3)^2 + 2(y+1)^2 from (0, 0), after 10 steps: lr 0.01 leaves loss "
            "6.8925 (a crawl), lr 0.1 reaches 0.1038 near the minimum (2.678, -0.994), and lr "
            "1.01 explodes to 9.09e9 - one update rule, three regimes. On the non-convex "
            "f(x) = x^4 - 3x^2, lr 0.05 from -2 lands at -1.225 and from 2 at +1.225, the two "
            "symmetric global minima, while from 0.1 it climbs to +1.225. With lr 0.1 from 2 "
            "the iterate lands exactly on x = 0, a stationary point that is a local maximum: "
            "zero gradient is not a minimum."
        ),
        "skeleton": '''def quadratic(point):
    x, y = point
    return (x - 3) ** 2 + 2 * (y + 1) ** 2

def quadratic_grad(point):
    x, y = point
    return [2 * (x - 3), 4 * (y + 1)]

def descent(fn, grad_fn, start, lr, steps):
    # TODO: iterate x <- x - lr * grad, return the point and the loss
    ...

# TODO: compare lr 0.01, 0.1 and 1.01
# TODO: minimise x^4 - 3x^2 from several starts and discuss the basins
''',
        "implementation": '''def quadratic(point):
    x, y = point
    return (x - 3) ** 2 + 2 * (y + 1) ** 2


def quadratic_grad(point):
    x, y = point
    return [2 * (x - 3), 4 * (y + 1)]


def descent(fn, grad_fn, start, lr, steps):
    point = list(start)
    for _ in range(steps):
        g = grad_fn(point)
        point = [p - lr * gi for p, gi in zip(point, g)]
    return point, fn(point)


for lr in (0.01, 0.1, 1.01):
    point, loss = descent(quadratic, quadratic_grad, [0.0, 0.0], lr, 10)
    print(f"lr={lr}: point={[round(p, 3) for p in point]} loss={round(loss, 4)}")


def bumpy(x):
    return x ** 4 - 3 * x ** 2


def bumpy_grad(point):
    x = point[0]
    return [4 * x ** 3 - 6 * x]


for start in (-2.0, 0.1, 2.0):
    point, loss = descent(lambda p: bumpy(p[0]), bumpy_grad, [start], 0.05, 50)
    print(f"start={start}: x={round(point[0], 3)} loss={round(loss, 3)}")

point, loss = descent(lambda p: bumpy(p[0]), bumpy_grad, [2.0], 0.1, 20)
print("lr=0.1 from 2.0: x=", round(point[0], 3), "loss=", round(loss, 3), "(stationary, not a minimum)")''',
        "line_notes": [
            "descent() returns the point and the loss, so the same loop is reused for any objective.",
            "lr=0.01 moves but is far from the minimum after 10 steps; lr=0.1 almost converges; lr=1.01 amplifies the error instead of shrinking it.",
            "For this quadratic each coordinate's error is multiplied by (1 - lr * curvature); at lr 1.01 the y factor is about -3, so the error grows and alternates sign.",
            "The bumpy function has two symmetric global minima - the start decides the basin, not the optimiser.",
            "Starting at 0.1 still reaches +1.225 in 50 steps, slowly, because the gradient is tiny near the top.",
            "The last line is the trap: lr 0.1 from 2 lands on x = 0, the local maximum - stationary, not optimal.",
        ],
        "expected_output": """lr=0.01: point=[0.549, -0.335] loss=6.8925
lr=0.1: point=[2.678, -0.994] loss=0.1038
lr=1.01: point=[-0.657, 67410.786] loss=9088697907.6647
start=-2.0: x=-1.225 loss=-2.25
start=0.1: x=1.225 loss=-2.25
start=2.0: x=1.225 loss=-2.25
lr=0.1 from 2.0: x= 0.0 loss= 0.0 (stationary, not a minimum)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A training run prints loss 2.3, 2.1, 4.8, 31.7, nan after someone raised the "
            "learning rate from 0.001 to 0.1. Diagnose before touching the model: print the "
            "loss and gradient norm per step, and the largest parameter update. If the loss "
            "oscillates then explodes, the lr is above the stability threshold in the sharpest "
            "direction. Fixes in order: lower the lr (or sweep it), normalise the inputs, clip "
            "the gradients, add warmup. If instead the loss plateaus at a non-zero value with "
            "a tiny gradient norm, you may be on a saddle or have dead units - check per-layer "
            "gradient norms and restart or add momentum. Never conclude 'the model is broken' "
            "from the loss alone: separate optimisation failure (training loss) from "
            "generalisation failure (the validation gap)."
        ),
        "followups": [
            {
                "q": "Why does gradient descent need a learning rate?",
                "a": "It sets the step length. A full line search would pick the optimal step along the gradient direction but is expensive; a fixed lr is cheap but must be tuned. Too large overshoots and can diverge, too small converges slowly - the quadratic demo shows all three.",
            },
            {
                "q": "What does momentum change?",
                "a": "It accumulates a velocity: v = beta v + grad, x -= lr v. Consistent directions build up speed, while oscillating directions cancel, so an ill-conditioned valley is traversed faster. The costs are an extra hyperparameter and possible overshoot.",
            },
            {
                "q": "Why is a zero gradient not enough to stop?",
                "a": "It marks any stationary point - a minimum, a maximum, a saddle or a flat plateau. In high dimensions saddles are far more common than local minima. Check the Hessian or the validation loss, and perturb to see whether the loss can decrease.",
            },
            {
                "q": "Convex vs non-convex - what actually changes?",
                "a": "For a convex function any local minimum is global, so gradient descent's guarantee is meaningful. For non-convex functions you get a stationary point whose quality depends on initialisation - hence restarts, better initialisation and checkpointing by validation.",
            },
            {
                "q": "Adam or SGD with momentum?",
                "a": "Adam adapts the step per parameter from running moments, needs little tuning and handles sparse or badly scaled gradients. SGD with momentum can generalise better when tuned, and uses less state. In practice: Adam to get a baseline, a schedule and validation to compare - not a preference stated as a fact.",
            },
        ],
        "spoken_answer": (
            "Optimisation is finding the input that minimises an objective, and gradient "
            "descent is the simplest algorithm: step against the gradient. The learning rate "
            "is the whole game - in the demo, the same 10 steps crawl at 0.01, nearly "
            "converge at 0.1, and explode at 1.01. For a quadratic the error is multiplied "
            "each step by one minus lr times the curvature, which explains oscillation and "
            "divergence exactly. Non-convex problems add local minima and saddles: from "
            "different starts on x^4 - 3x^2 we reach symmetric minima, and a large step can "
            "land exactly on a stationary maximum. So I read the loss curve, check gradient "
            "norms, use momentum or Adam when conditioning is bad, and choose the final model "
            "by validation, not by training loss."
        ),
        "project_drill": [
            {
                "q": "The math-optimization snippet in app/coach/content/mentor_code_core.py prints the point every 10 steps instead of only the final one. Why?",
                "a": "The trajectory is the lesson: you see the loss fall and where the iterate is, so oscillation or slow progress is visible. For that quadratic (curvatures 2 and 4) lr = 0.1 is comfortably stable - the sharp direction needs lr < 2/4 = 0.5 - and the final print alone would hide how it got there.",
            },
            {
                "q": "app/coach/content/coding.py's ml-logistic-step asks for one gradient step. Why is that not 'training'?",
                "a": "There is no data loop, no accumulated loss and no convergence check - it isolates the update rule (p - y) * x. The exercise's own note says exactly that, and the expected cases make it a unit test of the step rather than of a model.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's local_train uses `w -= lr * Xb.T @ (Xb @ w - y) / len(y)`. If you doubled lr expecting the same trajectory as another implementation, why might you be surprised?",
                "a": "This is the gradient of (1/(2n)) ||Xw - y||^2 - the factor 2 of the MSE derivative is folded into lr. An implementation that keeps the 2, or averages over a different n, has a different effective step size for the same nominal lr.",
            },
            {
                "q": "The dl-finetuning snippet calls optimizer.zero_grad() before loss.backward(). What optimisation state is being managed?",
                "a": "PyTorch accumulates gradients into .grad by default, so without zeroing each step adds to the previous batch's gradient. It is the same idea as momentum's velocity: the optimiser carries state between steps, and resetting it is a decision, not a formality.",
            },
            {
                "q": "app/coach/content/math_stats.py lists math-calculus as a prerequisite of math-optimization. Why?",
                "a": "Because the update is the gradient, and understanding convergence needs the second derivative: positive curvature is a minimum, mixed signs a saddle. The calculus is what turns 'the loss stopped changing' into a diagnosis.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then set lr = 0.5 on the quadratic and predict the "
            "trajectory before running - the y coordinate has curvature 4, so its error factor "
            "is 1 - 4*0.5 = -1: it oscillates forever without shrinking. Then try lr = 0.24 "
            "and explain the difference."
        ),
        "common_errors": [
            "Treating a lower training loss as a better model",
            "Assuming gradient descent finds the global minimum",
            "Raising the lr when the loss oscillates",
            "Stopping at a zero gradient without a second-order check",
            "Forgetting to zero gradients between steps",
            "Comparing learning rates with different step counts",
        ],
        "modifications": [
            "Add momentum and find a beta that beats plain GD on an ill-conditioned quadratic.",
            "Add gradient clipping and show its effect on the diverging run.",
            "Add a validation split to the bumpy example and keep the best checkpoint.",
        ],
        "challenge": (
            "Implement Adam from its update formulas, compare it with plain gradient descent "
            "on an ill-conditioned quadratic at a fixed budget, and explain the difference "
            "with the per-parameter step sizes."
        ),
        "interview": [
            {"q": "Why can gradient descent diverge, and how do you fix it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Momentum vs Adam - what problem does each solve?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Convex vs non-convex: what guarantees do you lose?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
