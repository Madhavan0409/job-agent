"""Deep-topic blueprints: SQL, data science, maths and data engineering.

Six hand-written topics in the shared deep format. Code is standard library
plus pandas/NumPy, runs offline, and the exact printed output is stored in
``expected_output`` so it can be verified mechanically.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-subqueries": {
        "depth": "full",
        "intro": (
            "In one sentence: a subquery lets one statement consume the result of another - as a value, "
            "a set or an existence test - and the shape of that result, especially NULLs, decides whether "
            "the outer query filters correctly. This topic covers the three shapes, the correlated case, "
            "working code with the classic NULL trap, and the follow-ups interviewers ask."
        ),
        "what": (
            "A subquery is a SELECT nested inside another statement. By shape it is scalar (one value), "
            "row (one row) or table (a relation). By dependency it is uncorrelated (the database can run "
            "it once) or correlated (it references an outer row, so it may run per row). It can appear in "
            "WHERE, SELECT, FROM, HAVING or as an operand of IN, EXISTS, ANY and ALL."
        ),
        "why": (
            "Subqueries let a filter depend on data instead of a constant: jobs above the average score, "
            "employees in departments that pay above a threshold, rows that have or lack a related row. "
            "Existence checks express 'has a project' without duplicating rows the way a join can. They "
            "also compose - each layer can be tested alone. The cost is that correlation can turn one "
            "query into many, and NOT IN over a nullable column silently returns nothing."
        ),
        "where": [
            "Jobs above the average match score",
            "Candidates who have never been rejected",
            "Employees in departments whose average salary passes a threshold",
            "Keeping the latest row per group by id",
            "Guarding an insert with NOT EXISTS",
        ],
        "how": [
            "Write the inner query first and run it alone: confirm its shape (one value, one row, a set).",
            "Scalar subquery in WHERE or SELECT: it must return at most one row and exactly one column.",
            "IN compares one value with a set; NOT IN is UNKNOWN when the set contains NULL, so no row passes.",
            "EXISTS (SELECT 1 ...) only asks whether a row exists, and can stop at the first match.",
            "A correlated subquery references an outer alias (e.manager_id), so conceptually it runs per outer row.",
            "Read the plan before assuming the optimiser flattened it into a join.",
            "Prefer a join or CTE when a correlated subquery over a big table does a lot of repeated work.",
        ],
        "tradeoffs": [
            "Readability: a named CTE is often clearer than three nested levels; a scalar subquery in SELECT is shorter.",
            "Existence vs join: EXISTS does not duplicate outer rows, but a join can return the matching data too.",
            "IN can be hashed into a semi-join; EXISTS can stop early; which is faster depends on the engine and data.",
            "Correlated subqueries are expressive but can be O(outer rows x inner work); a join is set-based.",
            "NOT IN reads naturally but is NULL-fragile; NOT EXISTS is null-safe and usually as fast.",
            "Optimisers may rewrite both forms, so the plan is the truth, not the syntax.",
        ],
        "architecture": [
            "outer query -> subquery block -> scalar value / row set / existence bit",
            "uncorrelated: evaluate once and reuse",
            "correlated: evaluate per outer row unless the optimiser pulls it up",
            "optimiser: flatten to a semi-join or anti-join, or keep it as a filter",
        ],
        "worked_example": (
            "The employees table has five rows and an average salary of 102. The scalar subquery returns "
            "102 once, so salary > 102 keeps ada (120) and grace (130). The IN subquery groups by "
            "department: eng averages 103.33 and ops averages 100, so only eng qualifies and ada, linus "
            "and mary pass. EXISTS finds ada and grace because they own projects. Then the NULL trap: "
            "manager_id contains NULLs, so id NOT IN (SELECT manager_id ...) is never TRUE and returns no "
            "rows; NOT EXISTS on the same anti-join (m.manager_id = e.id) returns the three employees "
            "nobody manages: alan, linus and mary."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(\"\"\"
CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, salary REAL, dept TEXT, manager_id INTEGER);
INSERT INTO employees (name, salary, dept, manager_id) VALUES
    ('ada', 120, 'eng', NULL), ('linus', 90, 'eng', 1),
    ('grace', 130, 'ops', NULL), ('alan', 70, 'ops', 3), ('mary', 100, 'eng', 1);
CREATE TABLE projects (id INTEGER PRIMARY KEY, owner_id INTEGER, title TEXT);
INSERT INTO projects (owner_id, title) VALUES (1, 'compiler'), (1, 'indexer'), (3, 'dashboard');
\"\"\")

# TODO: scalar subquery - employees earning above the average
# TODO: IN subquery - employees in departments whose average salary is > 100
# TODO: EXISTS - employees who own at least one project
# TODO: show the NOT IN NULL trap and the NOT EXISTS fix
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(\"\"\"
CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, salary REAL, dept TEXT, manager_id INTEGER);
INSERT INTO employees (name, salary, dept, manager_id) VALUES
    ('ada', 120, 'eng', NULL),
    ('linus', 90, 'eng', 1),
    ('grace', 130, 'ops', NULL),
    ('alan', 70, 'ops', 3),
    ('mary', 100, 'eng', 1);
CREATE TABLE projects (id INTEGER PRIMARY KEY, owner_id INTEGER, title TEXT);
INSERT INTO projects (owner_id, title) VALUES (1, 'compiler'), (1, 'indexer'), (3, 'dashboard');
\"\"\")


def rows(sql):
    return conn.execute(sql).fetchall()


print("avg salary:", rows("SELECT avg(salary) FROM employees")[0][0])
print("above average:", rows(
    "SELECT name FROM employees WHERE salary > (SELECT avg(salary) FROM employees) ORDER BY name"
))
print("departments paying > 100:", rows(
    "SELECT name FROM employees WHERE dept IN "
    "(SELECT dept FROM employees GROUP BY dept HAVING avg(salary) > 100) ORDER BY name"
))
print("owns a project:", rows(
    "SELECT name FROM employees AS e WHERE EXISTS "
    "(SELECT 1 FROM projects AS p WHERE p.owner_id = e.id) ORDER BY name"
))
print("not a manager (NOT IN):", rows(
    "SELECT name FROM employees WHERE id NOT IN (SELECT manager_id FROM employees)"
))
print("not a manager (NOT EXISTS):", rows(
    "SELECT name FROM employees AS e WHERE NOT EXISTS "
    "(SELECT 1 FROM employees AS m WHERE m.manager_id = e.id) ORDER BY name"
))""",
        "line_notes": [
            "The scalar subquery does not reference the outer row, so it runs once and returns 102.0.",
            "The IN subquery must return one column; HAVING filters departments, not employees.",
            "EXISTS selects 1 because only existence matters, never the value.",
            "manager_id has NULLs, so NOT IN is UNKNOWN for every row - the empty list is the lesson.",
            "NOT EXISTS is the anti-join: it tests m.manager_id = e.id and is TRUE when no report row matches.",
            "ORDER BY inside each query keeps the printed output deterministic and comparable.",
        ],
        "expected_output": """avg salary: 102.0
above average: [('ada',), ('grace',)]
departments paying > 100: [('ada',), ('linus',), ('mary',)]
owns a project: [('ada',), ('grace',)]
not a manager (NOT IN): []
not a manager (NOT EXISTS): [('alan',), ('linus',), ('mary',)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A query that lists employees who manage nobody returns nothing, but three employees have no "
            "reports. Do not touch the outer query first. Run the inner query alone: SELECT manager_id FROM "
            "employees returns NULL for the two top-level managers. In SQL, id NOT IN (1, 3, NULL) means "
            "id <> 1 AND id <> 3 AND id <> NULL; the last comparison is UNKNOWN, so no row is ever TRUE. "
            "Confirm with SELECT NULL IN (1, 3) (NULL) versus SELECT 2 IN (1, 3) (false). Fix with NOT "
            "EXISTS correlated on m.manager_id = e.id - the equivalent anti-join - or filter the inner "
            "list with WHERE manager_id IS NOT NULL if that is really the intended semantics. Then re-run "
            "both the failing query and the original manager query to check the fix did not change the "
            "intended rows. The same diagnosis applies to 'customers with no orders'."
        ),
        "followups": [
            {
                "q": "When should I use EXISTS instead of IN?",
                "a": "EXISTS is a pure existence test: it is null-safe, can stop at the first match, and does not require a single-column list. IN is shorter when you compare one value against a small, non-null set. For a nullable subquery column, EXISTS (or NOT EXISTS) is the safe default; for a large set, check the plan, because engines rewrite the two forms into semi-joins differently.",
            },
            {
                "q": "Why does NOT IN return no rows when a NULL is present?",
                "a": "A comparison with NULL is UNKNOWN, and WHERE keeps only TRUE rows. id NOT IN (1, NULL) is id <> 1 AND id <> NULL: the second conjunct is UNKNOWN, so the whole condition can never be TRUE. NOT EXISTS asks whether any matching row exists; a NULL never equals the outer id, so no match is found and the row passes.",
            },
            {
                "q": "Are correlated subqueries always slow?",
                "a": "No. With an index on the correlated column each lookup is cheap, and some engines rewrite them into joins. They are dangerous when the inner side is scanned per outer row: O(n*m). Measure with EXPLAIN ANALYZE, compare with the join rewrite, and decide on the plan and timings, not on the syntax.",
            },
            {
                "q": "What happens if a scalar subquery returns two rows?",
                "a": "It is a run-time error: 'more than one row returned by a subquery used as an expression' in PostgreSQL, 'sub-select returns 2 rows - expected 1' in SQLite. Aggregate inside (MAX, AVG), add LIMIT 1 with a deterministic ORDER BY, or use a join if you actually want multiple rows.",
            },
            {
                "q": "When is a join better than a subquery?",
                "a": "When you need columns from both sides, when the subquery would be correlated over a large outer table, or when the optimiser can hash-join once instead of probing per row. A semi-join (EXISTS) keeps the outer rows when the inner side has duplicates; a plain join multiplies rows - choose deliberately and verify the counts.",
            },
        ],
        "spoken_answer": (
            "A subquery is a SELECT used inside another statement. I classify it by shape - scalar, row, "
            "table - and by dependency: uncorrelated runs once, correlated references the outer row and may "
            "run per row. Scalar subqueries let a filter compare with an aggregate; IN compares against a "
            "set; EXISTS checks whether any related row exists and stops at the first match. The two traps I "
            "always check are NULLs and cost: NOT IN over a column with NULLs returns nothing because every "
            "comparison becomes UNKNOWN, so I prefer NOT EXISTS; and a correlated subquery without an index "
            "can be quadratic, so I read the plan and compare with a join. I run the inner query alone first, "
            "because that is where both bugs are visible."
        ),
        "project_drill": [
            {
                "q": "app/tracking/reports.py filters with `.where(JobApplication.id.in_(app_ids))` and guards it with `if app_ids:`. Why the guard?",
                "a": "app_ids comes from the pipeline run and can be empty. The guard skips a query that cannot match anything - and avoids depending on how each dialect renders an empty IN - so the report section is simply omitted. It is the same discipline as testing a set-membership filter with an empty set: the result must be empty, not an error or a full scan.",
            },
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key from discovered_jobs. How does that relate to subquery discipline?",
                "a": "It narrows the row shape to exactly what the report consumes - three columns instead of whole rows - so nothing downstream carries data nobody uses. A subquery should follow the same rule: return exactly the columns and rows the outer query needs, never SELECT * out of habit.",
            },
            {
                "q": "The exercise sql-second-highest in app/coach/content/coding.py solves 'second highest salary' with `WHERE salary < (SELECT MAX(salary) FROM employees)`. Why is that better than LIMIT/OFFSET?",
                "a": "The scalar subquery finds the maximum, and the outer MAX finds the maximum below it. It handles duplicate salaries (80000 twice still gives 60000), returns NULL when there is no second value, and does not depend on ordering ties the way LIMIT 1 OFFSET 1 does. The exercise's setup has salaries 50000, 80000, 80000, 60000 and expects 60000.",
            },
            {
                "q": "app/coach/coding.py `_run_sql` rejects write statements and more than one statement. Why does that make a subquery exercise safe?",
                "a": "Because a subquery is still one SELECT. The runner strips comments, requires exactly one statement, executes against an in-memory SQLite database seeded with the exercise's setup_sql, and enforces a timeout with a progress handler. That is what makes the sql-second-highest exercise read-only, reproducible and bounded.",
            },
            {
                "q": "app/tracking/service.py counts applications with `select(JobApplication.status, func.count()).group_by(...)`. How would you filter to statuses with more than 10?",
                "a": "Add HAVING count(*) > 10, or wrap the grouped query as a table subquery in FROM and filter in the outer WHERE. The grouped result is the same relation whether it is inline, in a CTE or in FROM; HAVING is the short form when the filter is on the aggregate, while the outer WHERE is needed when you also want the count as a column in a further join.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the NOT IN line to exclude NULL managers "
            "explicitly (WHERE manager_id IS NOT NULL) and confirm it matches NOT EXISTS. Finally, explain "
            "why the two results differ from the original NOT IN."
        ),
        "common_errors": [
            "NOT IN over a column that can be NULL",
            "A scalar subquery that can return several rows",
            "SELECT * inside EXISTS instead of a constant",
            "Assuming the optimiser always flattens a correlated subquery",
        ],
        "modifications": [
            "Rewrite the IN query as a join and compare rows and plan.",
            "Add an index on employees(manager_id) and compare the NOT EXISTS plan.",
            "Replace the scalar average with the window function avg(salary) OVER () and confirm the same rows.",
        ],
        "challenge": (
            "Take a real query that uses NOT IN and rewrite it with NOT EXISTS; build a small case with a "
            "NULL where they disagree and prove which answer the business question actually wants."
        ),
        "interview": [
            {"q": "NOT IN returns nothing - why, and how do you fix it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "IN vs EXISTS vs JOIN - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does a correlated subquery do to the query plan?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-transactions": {
        "depth": "full",
        "intro": (
            "In one sentence: a transaction is a unit of work the database makes atomic, consistent, "
            "isolated and durable - so a multi-step change either fully happens or fully does not. This "
            "topic covers commit and rollback mechanics, savepoints, isolation anomalies, and the "
            "concurrency bug behind 'database is locked'."
        ),
        "what": (
            "A transaction groups statements so they succeed or fail as one unit. BEGIN opens it, "
            "COMMIT makes the changes permanent, ROLLBACK discards them. ACID names the guarantees: "
            "Atomicity (all or nothing), Consistency (constraints hold), Isolation (concurrent "
            "transactions do not observe each other's half-work beyond the chosen level), Durability "
            "(a committed change survives a crash)."
        ),
        "why": (
            "Real invariants span rows: a transfer debits one account and credits another; an approval "
            "updates a status and writes an audit row. Without a transaction, a crash in between leaves "
            "money missing or an approval unaudited. Isolation is the other half: concurrent readers and "
            "writers need a defined answer to 'what do you see?', and the level you choose decides which "
            "anomalies are possible."
        ),
        "where": [
            "Approving an application and writing the audit log together",
            "Transferring money between two accounts",
            "Applying a schema migration once, all or nothing",
            "A job status transition guarded by a state check",
            "A pipeline stage that must be retried from a clean state",
        ],
        "how": [
            "BEGIN starts the unit; statements stage their changes.",
            "COMMIT persists them atomically; ROLLBACK discards them.",
            "SQLite serialises writers: one write transaction at a time, and others wait (busy_timeout).",
            "PostgreSQL uses MVCC: readers see a snapshot and do not block writers; writers conflict per row.",
            "Isolation levels trade concurrency for fewer anomalies: dirty read, non-repeatable read, phantom.",
            "SAVEPOINT name plus ROLLBACK TO name undoes part of a transaction without losing the rest.",
            "Constraints (CHECK, UNIQUE, FOREIGN KEY) abort the statement; the application decides whether to roll back the whole unit.",
        ],
        "tradeoffs": [
            "Isolation vs concurrency: SERIALIZABLE is safest and serialises more work or forces retries.",
            "Long transactions hold locks and grow the undo/WAL; short ones commit sooner but lose the unit-of-work guarantee.",
            "Retries make failures robust only if writes are idempotent.",
            "External side effects (an email, an API call) cannot be rolled back, so the commit boundary must be chosen around them.",
            "SQLite's single-writer model is simple and correct but caps write concurrency.",
            "Explicit BEGIN/COMMIT gives control; driver autocommit modes make the boundary easy to forget.",
        ],
        "architecture": [
            "application -> session/unit of work -> connection -> transaction -> journal/WAL -> database",
            "commit boundary: one business action, not one HTTP request by habit",
            "crash recovery: journal replay of committed transactions only",
            "concurrency: lock (SQLite) or MVCC snapshots (PostgreSQL)",
        ],
        "worked_example": (
            "Transfer 30: the credit to linus and the debit from ada both succeed and COMMIT makes them "
            "permanent - 70 and 80. Transfer 500: the credit runs first, then the debit violates CHECK "
            "(balance >= 0), so the exception path ROLLBACKs and both accounts are back at 70 and 80. An "
            "explicit BEGIN/UPDATE/ROLLBACK shows the same thing. A savepoint after +1, then +10, then "
            "ROLLBACK TO bonus, keeps the +1 and discards the +10 before the final COMMIT."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(\"\"\"
CREATE TABLE accounts (id INTEGER PRIMARY KEY, owner TEXT, balance REAL NOT NULL CHECK (balance >= 0));
INSERT INTO accounts VALUES (1, 'ada', 100), (2, 'linus', 50);
\"\"\")

# TODO: transfer() with BEGIN, two UPDATEs, COMMIT, and ROLLBACK on error
# TODO: show a failed transfer leaving both balances unchanged
# TODO: show an explicit ROLLBACK
# TODO: show a SAVEPOINT and ROLLBACK TO
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.isolation_level = None  # explicit BEGIN/COMMIT, like a real driver
conn.executescript(\"\"\"
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    owner TEXT NOT NULL,
    balance REAL NOT NULL CHECK (balance >= 0)
);
INSERT INTO accounts VALUES (1, 'ada', 100), (2, 'linus', 50);
\"\"\")


def balances():
    return conn.execute("SELECT id, owner, balance FROM accounts ORDER BY id").fetchall()


def transfer(src, dst, amount):
    conn.execute("BEGIN")
    try:
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, dst))
        conn.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, src))
        conn.execute("COMMIT")
        return "committed"
    except sqlite3.IntegrityError as exc:
        conn.execute("ROLLBACK")
        return f"rolled back ({type(exc).__name__})"


print(transfer(1, 2, 30))
print(balances())
print(transfer(1, 2, 500))  # the credit runs first, then the debit fails
print(balances())

conn.execute("BEGIN")
conn.execute("UPDATE accounts SET balance = 0 WHERE id = 2")
conn.execute("ROLLBACK")
print(balances())

conn.execute("BEGIN")
conn.execute("UPDATE accounts SET balance = balance + 1 WHERE id = 1")
conn.execute("SAVEPOINT bonus")
conn.execute("UPDATE accounts SET balance = balance + 10 WHERE id = 1")
conn.execute("ROLLBACK TO bonus")
conn.execute("COMMIT")
print(balances())""",
        "line_notes": [
            "isolation_level = None turns off the driver's implicit transactions so BEGIN/COMMIT are explicit.",
            "The credit runs before the debit: without a rollback the failed transfer would keep the credit.",
            "The CHECK constraint aborts the debit statement; the except block decides to undo the whole unit.",
            "ROLLBACK restores both rows - the two updates were one unit, not two.",
            "The savepoint keeps the +1 but discards the +10: partial undo inside a transaction.",
            "balances() always reads from the connection, so each print shows the committed (or visible) state.",
        ],
        "expected_output": """committed
[(1, 'ada', 70.0), (2, 'linus', 80.0)]
rolled back (IntegrityError)
[(1, 'ada', 70.0), (2, 'linus', 80.0)]
[(1, 'ada', 70.0), (2, 'linus', 80.0)]
[(1, 'ada', 71.0), (2, 'linus', 80.0)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The app fails with 'database is locked' under load. Do not add a blind retry loop first. Find "
            "who holds the write lock: one long transaction (a pipeline scoring thousands of jobs, or a "
            "request that opened a transaction and then called a slow external API) blocks every other "
            "writer. Check busy_timeout (this repo sets 30000 ms), then shorten the transaction, commit "
            "in batches, or move the external call outside the transaction. If you do retry, the write must be "
            "idempotent, because the first attempt may have committed before the error was reported. A "
            "second classic: a handler updates two tables without a transaction and a failure leaves a "
            "status changed but no audit row - diagnose by looking for half-written invariants, not by "
            "reading the error alone."
        ),
        "followups": [
            {
                "q": "Walk through ACID with the transfer example.",
                "a": "Atomicity: the debit and the credit are one unit, so a failure undoes both. Consistency: the CHECK constraint and the balance invariant hold before and after. Isolation: another reader sees either the old pair of balances or the new pair, not the debit alone. Durability: after COMMIT, a crash does not lose the transfer - it is in the journal/WAL and replayed.",
            },
            {
                "q": "Dirty read, non-repeatable read, phantom - what is the difference?",
                "a": "A dirty read sees another transaction's uncommitted data. A non-repeatable read sees the same row change between two reads inside your transaction. A phantom sees new rows that match your predicate appear between two reads. They are progressively harder to prevent, which is why isolation levels are named after the anomalies they forbid.",
            },
            {
                "q": "Which isolation level would you use and why?",
                "a": "For ordinary web requests, READ COMMITTED is the usual default and is fine when each statement is independent. When a business decision reads then writes based on what it read (an approval, a balance check), use a stronger level or an explicit row lock / compare-and-set, and be ready to retry serialization failures. SERIALIZABLE everywhere is safest but costs concurrency and needs retry handling.",
            },
            {
                "q": "Why can't a rollback unsend an email?",
                "a": "Because the email is outside the database's transaction. The database can undo its own writes; it cannot undo an external side effect. The standard fix is to write an outbox row inside the transaction and have a worker send from it with retries and deduplication - the external action happens after the commit, driven by durable state.",
            },
            {
                "q": "How do you make a retried write safe?",
                "a": "Make it idempotent: an upsert keyed by a unique business key, or a state transition guarded by a WHERE clause on the current state (UPDATE ... WHERE status = 'pending'), or a deduplication table of processed request ids. Then retrying after a timeout cannot double-apply, because the second attempt either matches the same final state or is rejected.",
            },
        ],
        "spoken_answer": (
            "A transaction is a unit of work with ACID guarantees: all statements commit together or roll "
            "back together, constraints hold, concurrent work is isolated to the level I choose, and a "
            "committed change survives a crash. I use BEGIN, COMMIT and ROLLBACK, and savepoints for partial "
            "undo. Isolation is the interesting trade-off: READ COMMITTED is a normal default, but a "
            "read-then-write decision needs a stronger level, a row lock or a compare-and-set with retries. "
            "Long transactions hold locks - in SQLite they block every other writer - so I keep the unit of "
            "work short, commit in batches, and never put an external side effect inside the transaction; an "
            "outbox row plus a worker is the reliable pattern."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py defines session_scope: yield, commit, except rollback, finally close. Why is that the right shape?",
                "a": "It makes the transaction boundary a context: the body runs inside the unit of work, success commits, any exception rolls back and re-raises, and the session is always closed. Callers cannot forget the rollback, and they still see the exception. It is the unit-of-work pattern in nine lines.",
            },
            {
                "q": "get_session in app/db/base.py does the same as a FastAPI dependency. What does that mean for a request?",
                "a": "Each request gets a session whose transaction commits when the handler returns and rolls back when it raises. The handler's writes are one unit per request; an HTTPException raised halfway discards the earlier writes. That is why route code sometimes calls session.commit() explicitly mid-handler: it deliberately splits the unit.",
            },
            {
                "q": "app/api/routes.py catches a TransitionError in the interview route, rolls back, then commits. Why both?",
                "a": "The failed transition may have already staged changes (or left the session in a failed state), so rollback discards them; the commit after the redirect path then persists nothing but closes the unit cleanly. Without the rollback, the next statement in the same session could commit half of the failed transition.",
            },
            {
                "q": "app/pipeline.py commits after each stage and passes commit_every=100 to matching. Why not one transaction for the whole run?",
                "a": "One long write transaction on SQLite holds the single write lock for the whole run and blocks the dashboard with 'database is locked'. Committing per stage and per 100 jobs releases the lock, trading a little throughput for concurrency. It also means a late failure does not discard hours of completed work - each committed batch stands on its own.",
            },
            {
                "q": "app/db/base.py sets PRAGMA busy_timeout=30000 and foreign_keys=ON. What do those do for transactions?",
                "a": "busy_timeout makes a writer wait up to 30 seconds for the lock instead of failing immediately - a retry policy inside the driver. foreign_keys=ON makes the foreign-key constraints actually enforced (SQLite defaults them off), so a transaction cannot commit an orphan row. Both are transaction-level guarantees configured at connection level.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then move the debit before the credit in transfer() and predict what "
            "changes. Then remove the ROLLBACK line and explain why the balances are wrong even though the "
            "exception was caught."
        ),
        "common_errors": [
            "Assuming each statement is automatically atomic across multiple operations",
            "Putting a slow external call inside the transaction",
            "Retrying a non-idempotent write after a timeout",
            "Believing a rollback can undo an email or an API call",
        ],
        "modifications": [
            "Add a transfer that debits a missing account id and check that no row changed.",
            "Open two connections (a shared file database) and show a write lock with busy_timeout=0.",
            "Replace the CHECK constraint failure with an explicit ValueError and keep the rollback.",
        ],
        "challenge": (
            "Implement the outbox pattern in miniature: inside one transaction write a status change and an "
            "outbox row; outside it, 'send' the message and mark it done, so a crash between the two is "
            "recoverable and never double-sends."
        ),
        "interview": [
            {"q": "Explain ACID with a concrete example.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which isolation level would you pick for a payment flow?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a retry after a commit timeout?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-pandas-numpy": {
        "depth": "full",
        "intro": (
            "In one sentence: NumPy gives you fast homogeneous arrays and pandas adds labels on top - "
            "indexes, columns, groupby and joins - so the same data can be selected, aligned and "
            "aggregated without a Python loop. This topic covers the mental model, working code, the two "
            "classic traps (index alignment and chained assignment) and the follow-ups."
        ),
        "what": (
            "A NumPy ndarray is a homogeneous block of memory with a dtype, a shape and strides, operated "
            "on by vectorised C loops and broadcasting. A pandas Series is an array plus an index; a "
            "DataFrame is a set of aligned Series with column names. Pandas builds labelled selection, "
            "missing-data handling, split-apply-combine and SQL-like joins on top of the array engine."
        ),
        "why": (
            "Almost every analysis step is elementwise arithmetic or split-apply-combine. Vectorised code "
            "is much faster than Python loops and shorter to read. But labels introduce two failure modes "
            "a plain list does not have: arithmetic aligns on labels and silently produces NaN when they "
            "differ, and a slice may be a view or a copy, so an assignment can silently do nothing. "
            "Knowing both is the difference between a fast analysis and a wrong one."
        ),
        "where": [
            "Cleaning a CSV: dtypes, duplicates, missing values",
            "Groupby metrics: mean score per company",
            "Joining jobs with applications on job_id",
            "Feature preparation before a model",
            "Quick profiling before choosing a model",
        ],
        "how": [
            "Array first: np.array gives a shape and dtype; operations are vectorised and broadcast from the right.",
            "Series = values + index; DataFrame = columns of Series sharing one row index.",
            "Select with loc (labels) or iloc (positions); never assign through chained indexing.",
            "groupby splits, agg (or named aggregation) applies, and the results are combined per group.",
            "merge joins like SQL: choose how='inner'/'left' deliberately and compare row counts before and after.",
            "Check dtypes with info(): an object column hides numbers-as-strings and mixed None/NaN.",
            "Drop to .to_numpy() for fast array maths and .tolist() when you need plain Python values.",
        ],
        "tradeoffs": [
            "Vectorised speed vs readability: a groupby is fast, a clever one-liner can be unreadable.",
            "Convenience vs memory: pandas carries indexes and objects; huge data belongs in a columnar store or a database.",
            "In-place mutation saves memory but creates hidden coupling; copies are safer and cost memory.",
            "NaN (float), pd.NA and None have different semantics per dtype - choose one deliberately.",
            "MultiIndex results are expressive but easy to flatten wrongly; reset_index is your friend.",
            "A DataFrame is great until it does not fit; past that, SQL/Spark is the right tool.",
        ],
        "architecture": [
            "ndarray: contiguous buffer + dtype + shape + strides",
            "Series: ndarray + index",
            "DataFrame: column name -> Series, sharing a row index",
            "operation: align indexes -> compute -> return a new object (copy-on-write in recent pandas)",
            "groupby: split by keys -> apply per group -> combine into a new index",
        ],
        "worked_example": (
            "Five applications with scores 82, 61, 90, 75, 55: the NumPy mean is 72.6 and the population "
            "std is 12.97, so the z-scores are [0.72, -0.89, 1.34, 0.19, -1.36]. groupby('company') gives "
            "A: 2 applications, mean 71.5, 1 interview; B: 2, 82.5, 2; C: 1, 55.0, 0. Merging with a jobs "
            "table attaches the title by job_id. Adding two Series indexed a/b and b/a aligns on the "
            "labels and gives a: 21, b: 12; adding a Series indexed only c gives NaN everywhere - the "
            "labels, not the positions, decide."
        ),
        "skeleton": """import numpy as np
import pandas as pd

apps = pd.DataFrame({
    "job_id": [10, 10, 11, 11, 12],
    "company": ["A", "A", "B", "B", "C"],
    "score": [82.0, 61.0, 90.0, 75.0, 55.0],
    "interviewed": [True, False, True, True, False],
})

# TODO: select row 0 by position and by label
# TODO: numpy mean/std of the score column, then z-scores
# TODO: groupby company with named aggregation
# TODO: merge a jobs table on job_id
# TODO: show index alignment producing NaN
""",
        "implementation": """import numpy as np
import pandas as pd

apps = pd.DataFrame({
    "job_id": [10, 10, 11, 11, 12],
    "company": ["A", "A", "B", "B", "C"],
    "score": [82.0, 61.0, 90.0, 75.0, 55.0],
    "interviewed": [True, False, True, True, False],
})

print("iloc row 0:", [int(apps.iloc[0]["job_id"]), apps.iloc[0]["company"],
                      float(apps.iloc[0]["score"]), bool(apps.iloc[0]["interviewed"])])
print("loc row 0:", [apps.loc[0, "company"], float(apps.loc[0, "score"])])

scores = apps["score"].to_numpy()
print("numpy mean/std:", round(float(scores.mean()), 2), round(float(scores.std()), 2))
print("z-scores:", ((scores - scores.mean()) / scores.std()).round(2).tolist())

summary = apps.groupby("company").agg(
    applications=("score", "size"),
    avg_score=("score", "mean"),
    interviews=("interviewed", "sum"),
)
print("summary:", [(company, int(row.applications), round(float(row.avg_score), 2), int(row.interviews))
                   for company, row in summary.iterrows()])

jobs = pd.DataFrame({"job_id": [10, 11, 12], "title": ["engineer", "analyst", "scientist"]})
merged = apps.merge(jobs, on="job_id", how="left")
print("merged:", merged[["company", "title"]].drop_duplicates().values.tolist())

left = pd.Series([1.0, 2.0], index=["a", "b"])
right = pd.Series([10.0, 20.0], index=["b", "a"])
print("aligned:", {k: float(v) for k, v in (left + right).items()})
print("misaligned:", {k: float(v) for k, v in (left + pd.Series([10.0], index=["c"])).items()})""",
        "line_notes": [
            "iloc[0] is the first row by position; loc[0] is the row labelled 0 - they differ once the index is not 0..n.",
            "to_numpy() leaves pandas behind, so mean/std follow NumPy's population convention (ddof=0).",
            "The z-score expression is whole-array arithmetic: no loop, no per-row Python.",
            "Named aggregation keeps readable column names and avoids a MultiIndex.",
            "merge(..., how='left') keeps every application even when the job is missing.",
            "Series + Series aligns on the union of labels; a label present on one side becomes NaN.",
        ],
        "expected_output": """iloc row 0: [10, 'A', 82.0, True]
loc row 0: ['A', 82.0]
numpy mean/std: 72.6 12.97
z-scores: [0.72, -0.89, 1.34, 0.19, -1.36]
summary: [('A', 2, 71.5, 1), ('B', 2, 82.5, 2), ('C', 1, 55.0, 0)]
merged: [['A', 'engineer'], ['B', 'analyst'], ['C', 'scientist']]
aligned: {'a': 21.0, 'b': 12.0}
misaligned: {'a': nan, 'b': nan, 'c': nan}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A cleaning script sets a flag with df[df['score'] > 80]['flagged'] = True and the column "
            "never appears. That is chained indexing: the first [] returns a new object and the "
            "assignment writes into a temporary that is thrown away. Diagnose by checking df.columns after "
            "the line and by heeding the SettingWithCopy warning; with copy-on-write the failure is "
            "silent and consistent. Fix it with one .loc call: df.loc[df['score'] > 80, 'flagged'] = True. "
            "A second classic: after concat or merge, numbers turn into NaN because the indexes do not "
            "match - check df.index.is_unique and reset_index before arithmetic. And when a column is "
            "object dtype, .mean() fails or is slow: convert with pd.to_numeric(errors='coerce') and "
            "inspect what became NaN."
        ),
        "followups": [
            {
                "q": "loc vs iloc?",
                "a": "loc selects by label, iloc by integer position. On a default RangeIndex they look identical, but after a filter or sort the labels are no longer 0..n-1, so df.loc[0] can be a different row than df.iloc[0]. Use loc for assignment to real rows and iloc for 'the first row'.",
            },
            {
                "q": "View or copy - and why does it matter?",
                "a": "It depends on the operation and the pandas version, which is exactly why you should not depend on it. Slices were often views, fancy indexing copies. With copy-on-write, mutating a derived object never touches the parent. The safe rule: assign through .loc on the original, or use .copy() when you intend to mutate independently.",
            },
            {
                "q": "merge vs join vs concat?",
                "a": "merge joins on columns like a SQL JOIN, join is a convenience on the index, concat stacks rows or columns. For relational joins use merge and always check the row count before and after: a many-to-many join multiplies rows, which is the pandas version of the row-multiplication bug.",
            },
            {
                "q": "Why does my average differ from Excel's?",
                "a": "NumPy's std and pandas' Series.std use different defaults: NumPy is population (ddof=0), pandas is sample (ddof=1). Also check NaN handling (skipna is True by default) and whether the column is object dtype - a string like '12' is silently excluded or errors.",
            },
            {
                "q": "When do you leave pandas?",
                "a": "When the data no longer fits in memory, when the work is a join or aggregation a database does better, or when the hot path is per-row Python. Then push down to SQL/Spark or reduce to a NumPy array - the API is convenient, not a storage engine.",
            },
        ],
        "spoken_answer": (
            "NumPy is the engine: a homogeneous ndarray with a shape and dtype, where operations run as "
            "vectorised C loops and broadcasting aligns shapes from the right. Pandas adds labels: a Series "
            "is an array plus an index, a DataFrame is aligned Series with column names, which gives loc and "
            "iloc selection, groupby split-apply-combine, SQL-like merges and missing-data handling. I use "
            "vectorised arithmetic instead of row loops and named aggregation instead of manual dicts, and I "
            "check dtypes and row counts after every merge. The two traps I look for are index misalignment, "
            "which silently produces NaN, and chained assignment on a copy, which silently does nothing - the "
            "fix is .loc and .copy() where a mutation is intended."
        ),
        "project_drill": [
            {
                "q": "The exercise pd-groupby in app/coach/content/coding.py aggregates per company with named aggregation and a two-key sort. What do those choices buy?",
                "a": "Named aggregation produces readable columns (applications, avg_score) instead of a MultiIndex, and sorting by [applications, company] with ascending [False, True] makes ties deterministic. Determinism matters: the same input must produce the same row order for tests and for anything downstream that compares results.",
            },
            {
                "q": "pd-missing-values fills a group's missing salaries with that group's median via transform. Why transform, and why copy first?",
                "a": "groupby(...).transform(...) returns a Series aligned to the original index, so the filled values land back on the right rows without a merge. The copy protects the caller's frame: a function that repairs data should not quietly mutate its input. If a department is entirely missing, the median is NaN, so those values stay None - an explicit choice rather than a global fallback.",
            },
            {
                "q": "np-normalize normalises rows with np.linalg.norm(arr, axis=1, keepdims=True). Why keepdims?",
                "a": "Without it the norm is a 1-D array of length n, and dividing an (n, m) array by it aligns along the last axis - the wrong one. With keepdims the norm is (n, 1), which broadcasts across each row's m columns. The exercise also guards zero norms with np.where so an all-zero row stays zero instead of becoming NaN.",
            },
            {
                "q": "app/coach/coding.py HARNESS safe() converts DataFrame to records, Series to list, numpy scalars to item() and NaN/inf to None. Why?",
                "a": "Because the result crosses a JSON boundary to the grader. numpy int64 or a DataFrame is not JSON-serialisable, and NaN is not valid JSON - the conversion makes the comparison faithful and the payload valid. It is a reminder that pandas objects are in-memory types, not interchange formats; to_dict/tolist are the boundary.",
            },
            {
                "q": "The same HARNESS compares floats with math.isclose(rel_tol=1e-6). Why not ==?",
                "a": "Floating-point arithmetic accumulates representation error: 0.1 + 0.2 != 0.3 exactly. For a group mean or a normalised vector, exact equality would reject correct answers. isclose with a relative and absolute tolerance compares meaning instead of bits - and the same rule should be used in your own tests of numeric code.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the misaligned example to use fill_value=0 and explain "
            "what the NaN meant. Finally, rewrite the z-score line with a Python loop and time both with "
            "timeit on a 100k-row array."
        ),
        "common_errors": [
            "Iterating over DataFrame rows for everything",
            "Chained indexing assignment that mutates a temporary",
            "Assuming NaN and None behave identically in every dtype",
            "Forgetting that arithmetic aligns on labels, not positions",
        ],
        "modifications": [
            "Add a job with no applications (how='right') and describe the NaN row.",
            "Replace named aggregation with a manual loop and compare the output.",
            "Convert score to int and watch how the mean changes (integer vs float division).",
        ],
        "challenge": (
            "Reimplement groupby('company').agg(size, mean) with a plain Python loop over records, then "
            "compare the results and the timings on ten thousand rows, and explain where the speed comes from."
        ),
        "interview": [
            {"q": "What is the difference between a view and a copy in pandas?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you write a groupby aggregation?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When does a merge produce more rows than either input?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-feature-engineering": {
        "depth": "full",
        "intro": (
            "In one sentence: feature engineering turns raw columns into model inputs - and the rules that "
            "keep them honest: fit on train only, never look into the future, and make every step "
            "reproducible. This topic shows the mechanism, a leakage demo you can run, and how to debug a "
            "model that is too good offline and bad in production."
        ),
        "what": (
            "Feature engineering is the set of transformations between raw data and a model: encodings for "
            "categoricals, scaling for numerics, date parts, ratios, interactions and history aggregates. "
            "It also names the discipline around them: every transform is fit on training data only, every "
            "time-based feature uses only the past, and every step is applied identically at training and "
            "serving time."
        ),
        "why": (
            "A model can only learn from what the features expose. Good features add signal the model cannot "
            "easily construct itself (a ratio, days since an event, past spend); bad features add leakage, "
            "which looks like skill in validation and disappears in production. The gap between offline and "
            "online performance is usually a feature problem - a statistic computed with future data, or an "
            "encoder fit on the test set."
        ),
        "where": [
            "Churn: days since last login, prior orders, support tickets in the last 30 days",
            "Job matching: skill overlap, years of experience, location flags",
            "Credit: debt-to-income, utilisation, days past due",
            "Demand: lags, rolling averages, day-of-week and holiday flags",
        ],
        "how": [
            "Start from the prediction moment: what is known when the prediction is made? Anything later is off limits.",
            "Split first (by time when the data has time), then fit encoders and scalers on the training part only.",
            "One-hot encode low-cardinality categoricals; frequency or out-of-fold target encoding for high-cardinality ones.",
            "Scale numerics for distance-based and linear models; trees do not need it.",
            "Aggregate history with shift and expanding windows so a row never sees itself or the future.",
            "Keep every step in a pipeline (or a feature function) so training and serving transform identically.",
            "Evaluate on the same split you engineered against, and re-check any suspiciously good metric for leakage.",
        ],
        "tradeoffs": [
            "Expressiveness vs leakage risk: every aggregate over history is a chance to include the future.",
            "More features vs overfitting: wide one-hot encodings add noise and memory.",
            "One-hot vs target encoding: the first is safe but wide, the second is compact but leaks without out-of-fold fitting.",
            "Offline batch features vs online features: a feature that is cheap in a notebook may be impossible to serve in milliseconds.",
            "Imputation: dropping rows loses data, mean imputation shrinks variance, group medians are better but need the group at serving time.",
            "Reproducibility costs structure (a pipeline, a feature registry) and pays back in debuggability.",
        ],
        "architecture": [
            "raw data -> split -> fit transforms on train -> transform all splits -> model -> evaluate",
            "history features: event table -> group by entity -> shift -> expanding aggregate -> join on (entity, time)",
            "serving: the same feature functions run online, or offline/online skew becomes a bug",
            "monitoring: feature drift and a timestamp assertion per feature",
        ],
        "worked_example": (
            "For customer a with amounts 100, 50, 80 on days 1, 5, 9: prior_orders is 0, 1, 2 and prior_spend "
            "is 0, 100, 150 - each row sees only earlier rows. The leaky group mean is 76.67 on all three "
            "rows because it includes the row itself and the future; the honest expanding mean is NaN, 100, "
            "75. That difference is exactly what a model exploits when it looks brilliant in validation. "
            "For scaling, fitting on train+test turns a test value of 1000 into z = 1.5, while fitting on "
            "train alone gives 98.0: the leaked scaler has already seen the test data and shrinks the "
            "distance it is supposed to measure."
        ),
        "skeleton": """import pandas as pd

orders = pd.DataFrame({
    "customer": ["a", "a", "a", "b", "b", "c"],
    "day": [1, 5, 9, 2, 6, 3],
    "amount": [100.0, 50.0, 80.0, 200.0, 20.0, 70.0],
}).sort_values(["customer", "day"]).reset_index(drop=True)

# TODO: prior_orders - how many earlier orders each customer had
# TODO: prior_spend - sum of earlier amounts, never the current row
# TODO: a leaky mean that includes the row, and an honest expanding mean
# TODO: scale a test value with statistics from train only vs from train+test
""",
        "implementation": """import pandas as pd

orders = pd.DataFrame({
    "customer": ["a", "a", "a", "b", "b", "c"],
    "day": [1, 5, 9, 2, 6, 3],
    "amount": [100.0, 50.0, 80.0, 200.0, 20.0, 70.0],
}).sort_values(["customer", "day"]).reset_index(drop=True)

# Only the past may be used for a row's features: shift before aggregating.
orders["prior_orders"] = orders.groupby("customer").cumcount()
orders["prior_spend"] = orders.groupby("customer")["amount"].transform(
    lambda s: s.shift().cumsum().fillna(0)
)
orders["leaky_mean"] = orders.groupby("customer")["amount"].transform("mean")
orders["honest_mean"] = orders.groupby("customer")["amount"].transform(
    lambda s: s.shift().expanding().mean()
)

print([(c, int(d), int(o), float(p))
       for c, d, o, p in orders[["customer", "day", "prior_orders", "prior_spend"]]
       .itertuples(index=False, name=None)])
print("leaky mean:", orders["leaky_mean"].round(2).tolist())
print("honest mean:", orders["honest_mean"].round(2).tolist())

train = pd.Series([10.0, 20.0, 30.0])
test = pd.Series([1000.0])
all_values = pd.concat([train, test])
print("scaled with all:", ((test - all_values.mean()) / all_values.std()).round(2).tolist())
print("scaled with train:", ((test - train.mean()) / train.std()).round(2).tolist())""",
        "line_notes": [
            "sort_values then reset_index: features are computed in event order per customer.",
            "cumcount is the number of earlier rows - a past-only counter with no leakage.",
            "shift before cumsum moves the current row out of its own history.",
            "transform('mean') is the leaky version: it sees the whole group, including the row and the future.",
            "shift().expanding().mean() is the honest version: earlier rows only, NaN until there is history.",
            "The scaler fitted on concat(train, test) has seen the test value; the train-only scaler has not.",
        ],
        "expected_output": """[('a', 1, 0, 0.0), ('a', 5, 1, 100.0), ('a', 9, 2, 150.0), ('b', 2, 0, 0.0), ('b', 6, 1, 200.0), ('c', 3, 0, 0.0)]
leaky mean: [76.67, 76.67, 76.67, 110.0, 110.0, 70.0]
honest mean: [nan, 100.0, 75.0, nan, 200.0, nan]
scaled with all: [1.5]
scaled with train: [98.0]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A churn model reports 0.99 ROC AUC in validation and 0.58 in production. The first check is "
            "not the model: list the features and ask, for each, whether it could be known at prediction "
            "time. Here total_orders was computed over the customer's whole history, including orders "
            "after the churn label - a feature that encodes the answer. Diagnose by (1) sorting feature "
            "importance and checking the top features for time leaks, (2) recomputing each feature with a "
            "point-in-time cutoff and comparing validation AUC, (3) switching the suspect feature off and "
            "watching the score collapse to the honest level. Fix with a point-in-time join (only events "
            "before the label timestamp), re-fit encoders on train only, and add a test asserting that "
            "every feature's max timestamp is below the label timestamp."
        ),
        "followups": [
            {
                "q": "Why split before scaling?",
                "a": "Because a scaler learns parameters - mean, std, min, max - from the data it sees. Fit on the full dataset and the test rows influence the transformation, so the validation score is optimistic: the model has indirectly seen the test distribution. Split first, fit on train, transform validation and test with the train parameters, and keep the scaler in the pipeline so serving repeats the same numbers.",
            },
            {
                "q": "Target encoding looks powerful - what is the catch?",
                "a": "The target is exactly what you predict, so encoding a category with its mean target leaks the label, especially for rare categories. The fix is out-of-fold encoding: for each fold, compute the encoding from the other folds only, with smoothing toward the global mean for small counts. Otherwise the model memorises the encoding and validation AUC is meaningless.",
            },
            {
                "q": "How do you build a time feature without leaking?",
                "a": "For each row, aggregate only events with a timestamp strictly before the row's timestamp: sort by entity and time, shift, then cumsum or expanding. Never use transform('mean') or a full-table groupby. At serving time the cutoff is 'now', so the offline and online code should be the same function.",
            },
            {
                "q": "Do trees need scaled features?",
                "a": "No: a split threshold is invariant to monotone scaling, so trees and forests do not care. Scaling matters for distance-based models (kNN, clustering), regularised linear models and neural networks. It is still worth doing for consistent pipelines, but it is not where tree performance comes from.",
            },
            {
                "q": "How do you know a feature is actually useful?",
                "a": "Compare validation performance with and without it on the same split, check permutation importance (shuffle one column, measure the drop), and check stability across time folds. A feature that helps only in one fold or only before a leak fix is suspect. Business sense is the final gate: if you cannot explain why it should predict, investigate before shipping.",
            },
        ],
        "spoken_answer": (
            "Feature engineering is turning raw data into model inputs - encodings, scalers, ratios, date "
            "parts, past-only aggregates - under three rules: fit on train only, never look into the future, "
            "and make the pipeline reproducible. Leakage is the failure mode that matters: if an encoder "
            "sees the test set or an aggregate includes the row itself, validation looks great and "
            "production does not. I demonstrate it with a shifted expanding mean versus a full-group mean, "
            "and a scaler fit on train+test versus train only. I would verify with a time-based split and a "
            "timestamp assertion per feature."
        ),
        "project_drill": [
            {
                "q": "The exercise pd-missing-values in app/coach/content/coding.py fills missing salaries with the department median via transform. Why transform, and why copy first?",
                "a": "groupby('department')['salary'].transform(...) returns a Series aligned to the original index, so the filled values land on the right rows without a merge. The copy matters because the DataFrame belongs to the caller: mutating it in place is a side effect. A feature transform should return new data, not quietly rewrite its input.",
            },
            {
                "q": "pd-missing-values leaves an entirely missing department as None. What does that teach about feature engineering?",
                "a": "That imputation needs a fallback and an explicit rule. A group median is undefined for an all-missing group; filling with a global median would pretend to know more than the data does. In a pipeline you decide deliberately: drop the group, use a global fallback, or add a was_missing indicator - and document it. Silent mean imputation hides the decision.",
            },
            {
                "q": "np-normalize asks for row-wise L2 normalisation with zero rows staying zero. Why is that a feature-engineering lesson, not just NumPy?",
                "a": "Because scaling is a feature transform with edge cases. norms with axis=1 and keepdims=True is a column vector that broadcasts across each row; np.where(norms == 0, 1.0, norms) avoids division by zero so an all-zero row stays zero instead of becoming NaN. That is exactly what you want before cosine similarity, and exactly the guard a naive scaler forgets.",
            },
            {
                "q": "app/domain/scoring.py weights six components (skills 0.30, education 0.15, experience 0.15, projects 0.20, location 0.10, opportunity 0.10) and divides by total_weight. What is the feature-engineering idea?",
                "a": "Each raw signal is mapped to a comparable component, then combined as a weighted sum - a hand-built linear model. Dividing by total_weight keeps the score interpretable when configured weights do not sum to one. And total * (0.6 + 0.4 * relevance) is an interaction term: relevance modulates every component instead of being a seventh additive feature.",
            },
            {
                "q": "The pd-groupby exercise aggregates per company and sorts deterministically. Why does determinism matter for features?",
                "a": "Because a feature table that changes order between runs makes comparisons and tests flaky. Sorting by [applications, company] with ascending=[False, True] breaks ties by company, so the same input always produces the same output. In a pipeline that feeds a model, stable order is part of reproducibility.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then replace shift().expanding().mean() with expanding().mean() and "
            "explain why the first row is no longer NaN. Then fill the honest mean with min_periods=1 and "
            "describe what that changes for a brand-new customer."
        ),
        "common_errors": [
            "Scaling or encoding before the train/test split",
            "Building a feature from the target and evaluating on the same rows",
            "Using a full-history aggregate for a row that must not see the future",
            "Assuming more features always help",
        ],
        "modifications": [
            "Add a day-of-week column and a days-since-previous-order column.",
            "Replace the leaky mean with an out-of-fold target encoding and compare.",
            "Add a 'was_missing' indicator to the imputation example and reason about it.",
        ],
        "challenge": (
            "Build a point-in-time feature set for churn: for each customer and cutoff date, compute only "
            "features available at that date, then prove with a timestamp assertion that no feature is "
            "after the cutoff."
        ),
        "interview": [
            {"q": "How do you prevent leakage in feature engineering?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain target encoding and its pitfalls.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your model is 0.99 offline and 0.6 online - what do you check?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-matrices": {
        "depth": "full",
        "intro": (
            "In one sentence: a matrix is a linear map written as a grid, and multiplying matrices "
            "composes those maps - so the shape rule and the non-commutativity are not trivia, they are "
            "the meaning. This topic covers the mechanism, runnable code, the transpose identity and the "
            "shape bugs that show up in every neural network."
        ),
        "what": (
            "A matrix is a rectangular array of numbers that represents a linear map: it takes a vector "
            "in one space and returns a vector in another. Multiplication composes maps: (AB)x means apply "
            "B, then A. Entry C[i][j] is the dot product of row i of A with column j of B."
        ),
        "why": (
            "Every neural layer is y = Wx + b, a batch is Y = XW^T, and attention is "
            "softmax(QK^T / sqrt(d))V - all matrix products. Shapes are the first thing to check in any "
            "deep-learning bug, and the transpose identity explains half of them. The determinant and "
            "rank explain invertibility and information loss in a way a formula alone does not."
        ),
        "where": [
            "Dense layers and batches",
            "Attention scores QK^T",
            "Least squares and regression (X^T X)",
            "Rotations, projections and image transforms",
        ],
        "how": [
            "Shapes: (m x k) @ (k x n) = (m x n); the inner dimensions must agree.",
            "Entry C_ij is row i of A dot column j of B.",
            "Columns of B are where the basis vectors go: the matrix is the map.",
            "Identity is the do-nothing map: A I = I A = A.",
            "(AB)^T = B^T A^T - the transpose reverses the order.",
            "Matrix-vector is the special case n = 1: a weighted sum of the columns.",
            "The 2x2 determinant ad - bc is the signed area scale; zero means the map collapses and cannot be inverted.",
        ],
        "tradeoffs": [
            "Dense matmul is O(m n k) work; sparsity, low rank or blocking trade generality for speed.",
            "Row-major storage makes row operations fast; column access strides through memory.",
            "Associativity holds in maths, not in floats: the order of multiplications affects rounding error.",
            "Composition is compact but hides the steps; keeping the factors is easier to debug.",
            "Batching amortises overhead but multiplies memory use.",
        ],
        "architecture": [
            "basis vectors -> matrix columns are their images",
            "vector -> matvec -> linear combination of columns",
            "matrices -> matmul -> composition of maps (right to left)",
            "det/rank -> invertibility and information preserved",
        ],
        "worked_example": (
            "A = [[1, 2], [3, 4]] and B = [[5, 6], [7, 8]]. AB = [[19, 22], [43, 50]] because 1*5 + 2*7 = 19 "
            "for entry (0,0); BA = [[23, 34], [31, 46]], so AB != BA - composition order matters. The "
            "transpose identity holds: (AB)^T = B^T A^T. Applying A to the point (2, 3) gives [[8], [18]]: "
            "2*(1,3) + 3*(2,4). det(A) = 1*4 - 2*3 = -2, so A flips orientation and doubles area."
        ),
        "skeleton": """def shape(a):
    return len(a), len(a[0])

def matmul(a, b):
    # TODO: check the inner dimensions, then C[i][j] = row i dot column j
    ...

def transpose(a):
    # TODO: swap rows and columns
    ...

a = [[1, 2], [3, 4]]
b = [[5, 6], [7, 8]]
# TODO: print A@B, B@A, whether they are equal
# TODO: verify (AB)^T == B^T A^T
# TODO: apply A to the point (2, 3)
# TODO: show the error for mismatched shapes and the determinant
""",
        "implementation": """def shape(a):
    return len(a), len(a[0])


def matmul(a, b):
    m, k = shape(a)
    k2, n = shape(b)
    if k != k2:
        raise ValueError(f"inner dimensions differ: {k} vs {k2}")
    return [[sum(a[i][t] * b[t][j] for t in range(k)) for j in range(n)] for i in range(m)]


def transpose(a):
    return [list(row) for row in zip(*a)]


a = [[1, 2], [3, 4]]
b = [[5, 6], [7, 8]]

print("A@B:", matmul(a, b))
print("B@A:", matmul(b, a))
print("equal:", matmul(a, b) == matmul(b, a))
print("(AB)^T == B^T A^T:", transpose(matmul(a, b)) == matmul(transpose(b), transpose(a)))
print("A@point:", matmul(a, [[2], [3]]))
print("A@I == A:", matmul(a, [[1, 0], [0, 1]]) == a)

try:
    matmul(a, [[1, 2, 3]])
except ValueError as exc:
    print("error:", exc)

print("det:", a[0][0] * a[1][1] - a[0][1] * a[1][0])""",
        "line_notes": [
            "shape() reads the first row: the demo assumes a non-empty rectangular matrix.",
            "matmul checks the inner dimensions and raises with both numbers - the error message is the lesson.",
            "The nested comprehension is the definition C_ij = sum_t A_it B_tj.",
            "matmul(a, b) == matmul(b, a) compares whole results: False is the point.",
            "The transpose identity is checked by code, not asserted on faith.",
            "matmul(a, [[2], [3]]) is the map applied to a point: (2x2) @ (2x1).",
        ],
        "expected_output": """A@B: [[19, 22], [43, 50]]
B@A: [[23, 34], [31, 46]]
equal: False
(AB)^T == B^T A^T: True
A@point: [[8], [18]]
A@I == A: True
error: inner dimensions differ: 2 vs 1
det: -2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A layer crashes with 'mat1 and mat2 shapes cannot be multiplied (32x64 and 128x10)'. Do not "
            "guess: write the shapes next to every tensor. The input batch is (32, 64) and the weight "
            "expects 128 inputs, so either the previous layer outputs 64 instead of 128 or the batch is fed "
            "transposed. The inner numbers (64 vs 128) must match; the outer (32, 10) is the result. The same "
            "procedure fixes attention: Q is (batch, heads, seq, d_k), K^T must be (batch, heads, d_k, seq), "
            "so transpose the last two axes, not the first. A silent version of the same bug is "
            "broadcasting: a (n,) vector added to an (n, m) matrix does not do what you meant - check shapes "
            "before trusting the numbers."
        ),
        "followups": [
            {
                "q": "Why is AB not BA?",
                "a": "Because they are compositions in different orders: AB means B then A. Even for square matrices the maps differ - a rotation then a stretch is not the same as a stretch then a rotation. Shapes may also differ, which is why the error often surfaces early.",
            },
            {
                "q": "What does the determinant mean beyond the formula?",
                "a": "It is the signed volume scale factor of the map: a 2x2 with det 2 doubles area, det -2 doubles it and flips orientation. det 0 means the map squashes space into a lower dimension - the columns are linearly dependent - so it cannot be inverted and information is lost.",
            },
            {
                "q": "What is the rank of a matrix, intuitively?",
                "a": "The dimension of the output space: how many independent directions survive the map. Rank-deficient matrices collapse some inputs to zero, which is why they cause singular systems and why X^T X in regression can be non-invertible when features are collinear.",
            },
            {
                "q": "Why does attention cost O(n^2 d)?",
                "a": "Because QK^T multiplies (n x d) by (d x n): n^2 scores, each a dot product of length d, and the softmax plus the V product are the same order. Doubling the context quadruples the score matrix - memory as much as compute.",
            },
            {
                "q": "Why normalise rows before cosine similarity?",
                "a": "Cosine already divides by both norms, so it ignores magnitude. But if you normalise once, a plain dot product (a fast BLAS call) gives the cosine for every pair - the same reason embeddings are stored unit-length.",
            },
        ],
        "spoken_answer": (
            "A matrix is a linear map written as a grid, and matrix multiplication composes maps: (AB)x "
            "applies B then A. The shape rule (m x k) @ (k x n) = (m x n) falls out of that, and each output "
            "entry is a row dot column. Composition is not commutative, which is why AB and BA differ, and "
            "the transpose identity (AB)^T = B^T A^T explains many shape bugs. I check shapes before "
            "trusting any numbers: in a neural layer y = Wx + b, a batch is XW^T, and attention is QK^T, so "
            "the inner dimension is where bugs live. The determinant is the signed area scale - zero means "
            "the map is not invertible - and rank is how much information survives."
        ),
        "project_drill": [
            {
                "q": "The np-normalize exercise in app/coach/content/coding.py normalises rows with np.linalg.norm(axis=1, keepdims=True). What is the matrix idea?",
                "a": "Each row is a vector, and the norm is computed per row; keepdims makes it an (n, 1) column so broadcasting divides every entry of row i by its own norm. It is the matrix version of dividing a vector by its length, and the zero-norm guard keeps an all-zero row at zero instead of NaN.",
            },
            {
                "q": "app/domain/scoring.py computes total = sum(components[k] * w[k] for k in components) / total_weight * 100. How is that a matrix product?",
                "a": "It is the dot product of a six-element component vector with a six-element weight vector - equivalently a (1 x 6) matrix times a (6 x 1) matrix. The weighted sum is the linear map, and dividing by total_weight renormalises it. The later total * (0.6 + 0.4 * relevance) is a multiplicative interaction on top of that dot product.",
            },
            {
                "q": "app/coach/coding.py HARNESS safe() converts ndarray to list and numpy scalars to item() before comparing. Why does that matter for matrix exercises?",
                "a": "Because the grader compares JSON-like structures: a matrix result must cross the boundary as nested lists, not as an ndarray, and a numpy scalar must become a Python number. The conversion preserves the shape (rows stay rows), which is exactly what a matrix answer is judged on.",
            },
            {
                "q": "The attention discussion in the math-matrices topic mentions QK^T. Why transpose K rather than multiply K by Q?",
                "a": "Q is (n, d) and K is (n, d); QK^T is (n, n) - one score per query-key pair, each a dot product over d. K Q^T is also (n, n) but scores key-query, i.e. the transpose, and with more than one head the batch axes make the wrong order a shape error. The transpose is what makes the inner dimension d agree.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a third matrix C and check (AB)C == A(BC) - associativity - "
            "and explain why the order inside each product still matters. Then compute the determinant of a "
            "matrix with equal rows and interpret the zero."
        ),
        "common_errors": [
            "Assuming matrix multiplication is commutative",
            "Multiplying matrices whose inner dimensions differ",
            "Transposing the wrong axes in a batched tensor",
            "Confusing elementwise product with matrix product",
        ],
        "modifications": [
            "Add a 3x3 example and compute a 3x3 determinant by cofactor expansion.",
            "Implement matvec separately and check it equals matmul with an (n x 1) matrix.",
            "Show a singular matrix: det 0 and a non-zero vector that maps to zero.",
        ],
        "challenge": (
            "Implement batched matrix multiplication: input shape (batch, m, k) and (batch, k, n), output "
            "(batch, m, n), and prove the shapes with an assertion rather than hoping."
        ),
        "interview": [
            {"q": "Why is attention O(n^2 d)?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does the determinant tell you geometrically?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A layer shape error - how do you debug it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-batch-stream": {
        "depth": "full",
        "intro": (
            "In one sentence: batch processes bounded chunks on a schedule; streaming processes unbounded "
            "events continuously with state - and the choice is a latency requirement, not a fashion. This "
            "topic covers the mechanics, the trade-offs, runnable code showing a late event, and how to "
            "debug a stream that disagrees with a batch report."
        ),
        "what": (
            "Batch processing runs over a bounded input on a schedule (every night, every hour) and writes "
            "results; streaming processes an unbounded sequence of events as they arrive, keeping state "
            "and producing results with low latency. Both compute aggregates - they differ in latency, "
            "state and failure handling."
        ),
        "why": (
            "If a report is read the next morning, batch is simpler, cheaper and easier to reprocess. If a "
            "fraud alert must fire in seconds or a dashboard must be live, streaming is required - and it "
            "brings event time, out-of-order data, watermarks, state and exactly-once concerns. Many real "
            "systems are hybrids: micro-batches, or a stream for latency plus a nightly batch for "
            "correctness."
        ),
        "where": [
            "Nightly sales and pipeline reports (batch)",
            "Fraud and anomaly alerts (stream)",
            "Live dashboards and CDC replication (stream)",
            "Backfills and model training (batch)",
            "Micro-batch scoring inside a pipeline (hybrid)",
        ],
        "how": [
            "Batch: read a bounded window, transform, write, schedule; retry the whole job if it fails.",
            "Stream: consume events one by one (or in micro-batches), update keyed state, window by event time.",
            "Watermark = max event time seen minus allowed lateness; it decides when a window is complete.",
            "Late events either update the window, are dropped, or go to a side output for reprocessing.",
            "Exactly-once effect = at-least-once delivery plus an idempotent/upsert sink or transactional writes.",
            "Event time is when it happened; processing time is when the system handled it.",
            "Replay is the stream's backfill: a durable log lets you reprocess from an offset.",
        ],
        "tradeoffs": [
            "Latency vs cost and complexity: streaming needs always-on infrastructure, state stores and checkpointing.",
            "Batch is easy to reason about and rerun; a stream with state and late data is hard to reason about after the fact.",
            "Exactly-once costs coordination; at-least-once plus an idempotent sink is often cheaper and just as correct.",
            "Ordering: a stream may see events out of order; batch sorts naturally.",
            "State size vs lateness: keeping more history handles late events but grows memory and disk.",
            "Operational maturity decides more than the architecture diagram.",
        ],
        "architecture": [
            "batch: scheduler -> bounded extract -> transform -> warehouse/table -> report",
            "stream: source -> durable log -> processor (state + window + watermark) -> sink (idempotent upsert)",
            "hybrid: stream for the fast path, batch for the authoritative recomputation",
            "recovery: checkpoint/offset -> replay -> deduplicate at the sink",
        ],
        "worked_example": (
            "Events for a and b arrive in order t = 1, 2, 3, 5, then a late t = 2 event with amount 100. "
            "Batch sorts by time and totals a = 119, b = 5 - complete. The stream keeps running totals and "
            "emits snapshots after each arrival; its watermark is 5 when the late event arrives, and with "
            "allowed lateness 2 the event is dropped, so the final stream total is a = 19. Same events, "
            "different answers: the batch has the truth but no latency; the stream has latency but needs "
            "reprocessing or retraction to stay correct."
        ),
        "skeleton": """events = [
    {"id": 1, "t": 1, "user": "a", "amount": 10},
    {"id": 2, "t": 2, "user": "b", "amount": 5},
    {"id": 3, "t": 3, "user": "a", "amount": 7},
    {"id": 4, "t": 5, "user": "a", "amount": 2},
    {"id": 5, "t": 2, "user": "a", "amount": 100},  # arrives late
]

# TODO: batch() - sort by event time, aggregate everything
# TODO: stream() - process arrival order, keep a watermark, emit snapshots, drop too-late events
# TODO: compare the stream's final total with the batch total
# TODO: reprocess() with an idempotent key and show it matches batch
""",
        "implementation": """events = [
    {"id": 1, "t": 1, "user": "a", "amount": 10},
    {"id": 2, "t": 2, "user": "b", "amount": 5},
    {"id": 3, "t": 3, "user": "a", "amount": 7},
    {"id": 4, "t": 5, "user": "a", "amount": 2},
    {"id": 5, "t": 2, "user": "a", "amount": 100},  # arrives late
]


def batch(events):
    totals = {}
    for event in sorted(events, key=lambda e: e["t"]):
        totals[event["user"]] = totals.get(event["user"], 0) + event["amount"]
    return totals


def stream(events, allowed_lateness=2):
    watermark, totals, snapshots, dropped = 0, {}, [], []
    for event in events:  # arrival order, not event time
        if event["t"] < watermark - allowed_lateness:
            dropped.append(event["id"])
            continue
        totals[event["user"]] = totals.get(event["user"], 0) + event["amount"]
        watermark = max(watermark, event["t"])
        snapshots.append((watermark, dict(totals)))
    return snapshots, dropped, totals


def reprocess(events):
    totals, seen = {}, set()
    for event in events:
        if event["id"] in seen:  # exactly-once needs this key
            continue
        seen.add(event["id"])
        totals[event["user"]] = totals.get(event["user"], 0) + event["amount"]
    return totals


snapshots, dropped, final = stream(events)
print("batch:", batch(events))
print("stream snapshots:", snapshots)
print("dropped late ids:", dropped)
print("stream final:", final)
print("reprocessed:", reprocess(events), "matches batch:", reprocess(events) == batch(events))""",
        "line_notes": [
            "batch sorts by event time: order is free when the input is bounded.",
            "stream consumes arrival order, which is the real world - the late event is last even though t = 2.",
            "watermark = max(t) seen; it only moves forward.",
            "event['t'] < watermark - allowed_lateness is the drop rule: explicit and testable.",
            "reprocess keys on the event id: replay plus dedupe gives exactly-once effects.",
            "The final comparison shows the fix is not 'never stream' but replay plus an idempotent sink.",
        ],
        "expected_output": """batch: {'a': 119, 'b': 5}
stream snapshots: [(1, {'a': 10}), (2, {'a': 10, 'b': 5}), (3, {'a': 17, 'b': 5}), (5, {'a': 19, 'b': 5})]
dropped late ids: [5]
stream final: {'a': 19, 'b': 5}
reprocessed: {'a': 119, 'b': 5} matches batch: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A live dashboard undercounts revenue by 3% compared with the nightly report. The stream is not "
            "wrong by accident: a late payment arrived after its hour window closed, the watermark dropped "
            "it, and the dashboard has no retraction. Diagnose by comparing the stream output with a batch "
            "recomputation of the same window - the difference is exactly the late events - logging the "
            "watermark and allowed lateness, and checking the sink for duplicates after restarts "
            "(at-least-once). Fixes in order: allow more lateness if the state budget permits; emit "
            "retractions or updates with an idempotent upsert keyed by (window, key); keep a batch "
            "reconciliation job that repairs the table and alerts on divergence."
        ),
        "followups": [
            {
                "q": "When is streaming actually worth it?",
                "a": "When the decision needs the answer in seconds or minutes - fraud, alerts, live operations - or when the data is naturally continuous and you want to avoid repeated large batch scans. If an hourly or nightly batch meets the requirement, it is cheaper and easier to operate. Choose by the latency the product needs, not by what is fashionable.",
            },
            {
                "q": "What does exactly-once really mean?",
                "a": "That the effect on the sink happens once, not that the event is processed once. With at-least-once delivery (the practical default), you get exactly-once effects by making the write idempotent - an upsert keyed by a stable id - or by a transactional sink that commits the offset and the output together. Failures between processing and committing are why the distinction matters.",
            },
            {
                "q": "Event time vs processing time?",
                "a": "Event time is when it happened; processing time is when the system handles it. Windowed aggregation should usually use event time, because a delayed event belongs to its original window; processing time is simpler but the answer depends on when the data arrived. Watermarks live on event time.",
            },
            {
                "q": "What is a micro-batch, and why is it common?",
                "a": "A stream implemented as very small batches (say, every second). It reuses batch engines and gives decent latency with simpler fault handling, at the cost of latency granularity and some state overhead. Spark Structured Streaming is the classic example.",
            },
            {
                "q": "How do you backfill a stream?",
                "a": "Replay from a durable log at an earlier offset, with the same code, and write idempotently so reprocessing does not duplicate. That is the stream version of rerunning a batch job; without a replayable source and an idempotent sink, backfilling means rebuilding the table.",
            },
        ],
        "spoken_answer": (
            "Batch and streaming compute the same aggregates but under different constraints. Batch has a "
            "bounded input, runs on a schedule, is easy to rerun and was the only option for decades. "
            "Streaming has an unbounded input, so it needs state, event-time windows, watermarks for late "
            "events, and a story for exactly-once - which in practice means at-least-once delivery plus an "
            "idempotent sink. I choose by latency requirement and operational maturity: a nightly report does "
            "not need Kafka, and a fraud alert cannot wait for midnight. Many systems are hybrids, and the "
            "honest failure mode is a stream that silently drops late data, so I always reconcile against a "
            "batch recomputation."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py runs its stages in order and commits after each one. What makes that a batch design?",
                "a": "The run is a bounded unit: load the profile, discover, expire, score, verify, prepare - each stage completes before the next, and the session commits at the boundary. It is easy to reason about and to rerun, and a failure can be retried from the start. The cost is latency: nothing is available until the stage finishes.",
            },
            {
                "q": "app/pipeline.py passes commit_every=100 to matching. How is that a micro-batch?",
                "a": "The scoring stage processes jobs in bounded chunks and commits each chunk, releasing the SQLite write lock instead of holding it for the whole run. It is the hybrid pattern in miniature: batch semantics (process everything) with a streaming-style commit cadence (small, frequent units) to keep the system responsive.",
            },
            {
                "q": "app/db/base.py sets PRAGMA busy_timeout=30000. Why does a streaming mindset matter here?",
                "a": "Because writes arrive concurrently and SQLite allows one writer: a second writer waits. The timeout is a bounded wait instead of an immediate failure - the operational reality behind 'streaming adds state/ordering complexity'. You either serialise, batch, or move to a database with more write concurrency.",
            },
            {
                "q": "app/discovery/service.py catches an exception per upserted job, rolls back and records the error, then continues with the next job. What is the batch failure-handling lesson?",
                "a": "A single bad record should not poison the whole run. The rollback discards the failed partial write, the error is recorded with its source, and the loop continues - so the run is mostly-atomic per record, not all-or-nothing. That is a deliberate trade-off: you accept partial success for progress, and the stats/errors list is the audit trail that makes it honest.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change allowed_lateness to 3 and re-run: which snapshot changes "
            "and why? Then remove the id check from reprocess and show that replay double-counts - the "
            "at-least-once failure."
        ),
        "common_errors": [
            "Assuming streaming is always better than batch",
            "Ignoring event time and windowing by processing time by accident",
            "Forgetting that at-least-once delivery duplicates without an idempotent sink",
            "Keeping unbounded state for late events",
        ],
        "modifications": [
            "Add a windowed total (per t // 2) with a watermark and print each window once.",
            "Emit retractions for late events and apply them to a dictionary sink.",
            "Add a duplicate event id and show that reprocess deduplicates it.",
        ],
        "challenge": (
            "Implement event-time tumbling windows with allowed lateness: emit a window when the watermark "
            "passes its end, update it for late events, and prove that the final sink equals the batch "
            "result for the same events."
        ),
        "interview": [
            {"q": "Batch or streaming - how do you decide?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does exactly-once mean in practice?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle late-arriving events?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
