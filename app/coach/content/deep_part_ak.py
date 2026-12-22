"""Deep-topic blueprints, batch AK.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
this module is importable. Each entry follows the hand-written format: the
mechanism, real trade-offs, a runnable example with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-ddl-dml-dql": {
        "depth": "full",
        "intro": (
            "In one sentence: every SQL statement belongs to a family - DDL changes the schema, "
            "DML changes rows, DQL reads rows and TCL ends or undoes a transaction - and the family "
            "tells you what can be rolled back, what takes locks and what a read-only role should be "
            "allowed to run. This lesson shows each family on a real in-memory database, including "
            "the engine-specific part most people get wrong: whether DDL is transactional."
        ),
        "what": (
            "SQL statements are grouped by what they change. DDL (data definition language) defines "
            "or alters objects: CREATE TABLE, ALTER TABLE, DROP TABLE, CREATE INDEX. DML (data "
            "manipulation language) changes rows: INSERT, UPDATE, DELETE, MERGE. DQL (data query "
            "language) reads rows: SELECT. TCL (transaction control) groups statements: BEGIN, "
            "COMMIT, ROLLBACK, SAVEPOINT. Some engines also call GRANT/REVOKE DCL. The grouping is "
            "not academic: each family has different locking, logging and rollback behaviour."
        ),
        "why": (
            "The category predicts the operational risk. A DELETE can usually be undone inside a "
            "transaction; a TRUNCATE in MySQL cannot, because it is DDL and implicitly commits. "
            "Adding a column in PostgreSQL takes a lock and is transactional, while MySQL commits it "
            "immediately - so a failed migration behaves differently per engine. Permissions follow "
            "the families too: a reporting user should hold SELECT on the warehouse tables and "
            "nothing that writes. If you know the family, you know whether the statement can be "
            "wrapped in a transaction, whether a rollback plan exists, and which role should run it."
        ),
        "where": [
            "Migrations: a DDL change to the schema followed by a DML backfill",
            "Application repositories: INSERT/UPDATE from request handlers, SELECT for reads",
            "Reporting: read-only DQL against replicas or a warehouse",
            "Incident response: rolling back a bad DELETE or a half-applied ALTER",
            "Permissions: separate read-only and write roles",
        ],
        "how": [
            "Classify the statement first: DDL, DML, DQL or TCL.",
            "DDL changes objects, not rows: CREATE, ALTER, DROP, and in many engines TRUNCATE.",
            "DML changes rows and can be filtered: INSERT, UPDATE, DELETE, MERGE.",
            "DQL reads rows: SELECT (and VALUES); it never changes data.",
            "TCL decides when changes become visible: BEGIN, COMMIT, ROLLBACK, SAVEPOINT.",
            "Constraints validate DML per statement; the transaction decides what survives.",
            "Check the engine: SQLite and PostgreSQL make DDL transactional, MySQL and Oracle implicitly commit around it.",
        ],
        "tradeoffs": [
            "DDL locks: a fast ALTER can still block every query on a busy table; online strategies trade complexity for availability.",
            "DELETE vs TRUNCATE: DELETE is row-by-row, logged, filterable and rollback-able; TRUNCATE is fast but often non-transactional and resets identity.",
            "Autocommit: fewer forgotten commits, but also no implicit grouping - a half-done batch stays half-done.",
            "Broad DML grants make mistakes and injections destructive; a read-only role limits the blast radius.",
            "Explicit transactions hold locks and the write-ahead log until the end; long transactions block vacuum and other writers.",
            "Savepoints allow partial rollback at the cost of bookkeeping and deeper undo state.",
        ],
        "architecture": [
            "client -> parser -> statement family -> planner/executor -> storage engine",
            "transaction log: BEGIN -> statements -> SAVEPOINT/ROLLBACK -> COMMIT",
            "schema catalogue (DDL) vs table rows (DML) vs result sets (DQL)",
            "constraints sit between DML and storage: a bad row never lands",
        ],
        "worked_example": (
            "Three students are inserted and linus is updated from 72 to 77. The read returns "
            "[('ada', 95), ('linus', 77), ('grace', 88)]. Deleting scores below 80 removes linus and "
            "leaves 2 rows; ROLLBACK TO the savepoint restores all 3. A NULL name insert raises "
            "IntegrityError and the table still holds 3 rows: the failed statement is undone, not the "
            "earlier ones. Finally a CREATE TABLE inside an explicit transaction is rolled back in "
            "SQLite - 0 scratch tables remain - while the same sequence in MySQL would leave the "
            "table because MySQL commits DDL implicitly."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.isolation_level = None

# DDL
conn.execute("CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL, score INTEGER)")
# TODO: INSERT three rows, UPDATE one, SELECT them
# TODO: DELETE inside a savepoint, then ROLLBACK TO it
# TODO: try a NOT NULL violation and count the rows
# TODO: create a table inside BEGIN ... ROLLBACK
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.isolation_level = None  # autocommit; transactions are explicit below

# DDL: define the structure
conn.execute("CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL, score INTEGER)")

# DML: insert and change rows
conn.executemany(
    "INSERT INTO students (name, score) VALUES (?, ?)",
    [("ada", 95), ("linus", 72), ("grace", 88)],
)
conn.execute("UPDATE students SET score = score + 5 WHERE name = 'linus'")

# DQL: read rows, never change them
print("read:", conn.execute("SELECT name, score FROM students ORDER BY id").fetchall())

# DML inside a transaction can be undone
conn.execute("SAVEPOINT before_delete")
conn.execute("DELETE FROM students WHERE score < 80")
print("rows after delete:", conn.execute("SELECT count(*) FROM students").fetchone()[0])
conn.execute("ROLLBACK TO before_delete")
conn.execute("RELEASE before_delete")
print("rows after rollback:", conn.execute("SELECT count(*) FROM students").fetchone()[0])

# A constraint rejects bad DML, but earlier rows survive
try:
    conn.execute("INSERT INTO students (name, score) VALUES (NULL, 99)")
except sqlite3.IntegrityError as error:
    print("rejected:", type(error).__name__)
print("rows after rejected insert:", conn.execute("SELECT count(*) FROM students").fetchone()[0])

# DDL is transactional in SQLite (MySQL would auto-commit here)
conn.execute("BEGIN")
conn.execute("CREATE TABLE scratch (x INTEGER)")
conn.execute("ROLLBACK")
print("scratch tables:", conn.execute("SELECT count(*) FROM sqlite_master WHERE name = 'scratch'").fetchone()[0])""",
        "line_notes": [
            "isolation_level = None puts the connection in autocommit; the transaction boundaries below are explicit, which makes the demo deterministic.",
            "CREATE TABLE is DDL: it changes the schema, not the rows.",
            "executemany and UPDATE are DML; nothing is visible elsewhere until committed (or saved).",
            "The SELECT is DQL - it must return the same rows no matter how often it runs.",
            "SAVEPOINT marks a point; ROLLBACK TO undoes the DELETE but keeps the savepoint open, so RELEASE closes it.",
            "The rejected insert shows statement-level undo: IntegrityError, and the 3 earlier rows survive.",
            "In SQLite, CREATE TABLE joins the open transaction, so ROLLBACK removes it; MySQL would have committed already.",
        ],
        "expected_output": """read: [('ada', 95), ('linus', 77), ('grace', 88)]
rows after delete: 2
rows after rollback: 3
rejected: IntegrityError
rows after rejected insert: 3
scratch tables: 0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard shows yesterday's jobs twice and someone runs a DELETE to clean up, then "
            "asks why more rows vanished than expected. Diagnose before deleting anything else: open "
            "a transaction and run SELECT count(*) with the exact WHERE clause; check autocommit (a "
            "delete outside a transaction cannot be rolled back); check whether the id column is "
            "unique and whether the WHERE matched a non-unique field such as company. If the "
            "transaction is still open, ROLLBACK. If it is committed, stop writing: restore from the "
            "backup or point-in-time log, and replay only the missing rows. Prevention: run "
            "destructive DML inside BEGIN, verify the count with the same predicate, use LIMIT on "
            "the delete, and give the application a role that cannot DELETE from the warehouse. "
            "Never test the recovery on the production database."
        ),
        "followups": [
            {
                "q": "Is SELECT a DML statement?",
                "a": "No. SELECT is DQL: it reads and returns rows without changing them. INSERT, UPDATE, DELETE and MERGE are DML. The distinction matters for permissions and for whether a statement needs a transaction.",
            },
            {
                "q": "Is DDL transactional?",
                "a": "It depends on the engine. SQLite and PostgreSQL roll DDL back with the transaction (the demo leaves 0 scratch tables). MySQL and Oracle implicitly commit before and after DDL, so a failed migration can leave the schema half changed. Always know which engine you are migrating.",
            },
            {
                "q": "DELETE or TRUNCATE to empty a table?",
                "a": "DELETE is row-by-row, logged, filterable, fires triggers and rolls back. TRUNCATE is much faster but is DDL in many engines: in MySQL it commits implicitly and cannot be rolled back, and it resets identity counters. Use TRUNCATE for a disposable staging table, DELETE (in a transaction) when you need precision or recovery.",
            },
            {
                "q": "Why did the failed INSERT not undo the earlier rows?",
                "a": "The constraint aborts one statement, not the transaction. SQLite rolls the statement back and the transaction continues, so the earlier rows remain. PostgreSQL behaves differently: after an error the whole transaction is aborted until you ROLLBACK or roll back to a savepoint. Application code must handle both.",
            },
            {
                "q": "How do you make a reporting connection read-only?",
                "a": "Grant only SELECT (and no DML/DDL) to the reporting role, point it at a read replica or warehouse, and, in SQLite, open the connection with PRAGMA query_only = ON. Then an accidental UPDATE fails at the database instead of relying on code review.",
            },
        ],
        "spoken_answer": (
            "SQL statements come in families. DDL defines structure - CREATE, ALTER, DROP. DML changes "
            "rows - INSERT, UPDATE, DELETE. DQL reads - SELECT. TCL groups them - BEGIN, COMMIT, "
            "ROLLBACK. The family predicts the risk: DML can be rolled back inside a transaction, and "
            "DDL can be rolled back in SQLite and PostgreSQL but not in MySQL, which commits it "
            "implicitly. That is why a migration must be tested on the actual engine. Constraints "
            "validate each DML statement, but a failed statement does not necessarily undo the "
            "transaction: SQLite continues, PostgreSQL aborts it until you roll back. In the lesson I "
            "show a delete and rollback, a rejected insert that leaves the earlier rows, and a DDL "
            "rollback that only works because SQLite is transactional. Operationally I keep reporting "
            "roles read-only and never run destructive DML without a transaction and a checked WHERE."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py records migration versions in a schema_migrations table. Why is that DML rather than DDL?",
                "a": "The table is created once by DDL (CREATE TABLE IF NOT EXISTS); each applied migration is then an INSERT into it - DML. That row is what makes init_db idempotent: the next start reads the versions and skips them.",
            },
            {
                "q": "Why does _apply_column_migrations run ALTER TABLE ADD COLUMN instead of dropping and recreating tables?",
                "a": "ADD COLUMN is additive DDL: old code keeps working because it ignores the new column, and SQLite can do it without rebuilding the table. Dropping or renaming in the same deploy would break the old code still serving requests during the rollout.",
            },
            {
                "q": "app/db/base.py session_scope commits on success and rolls back on exception. Why does that matter for DML?",
                "a": "It defines the transaction boundary: a handler that raises leaves no partial writes, and a successful one persists all of them. Without it, a half-finished UPDATE could be committed by the next unrelated statement.",
            },
            {
                "q": "app/coach/gaps.py only issues SELECT statements. What does that buy?",
                "a": "The gap report cannot mutate discovered_jobs, so it is safe to run on a replica or with a read-only role, and it holds no write locks while it scans.",
            },
            {
                "q": "Why does app/db/base.py set PRAGMA foreign_keys=ON per connection?",
                "a": "SQLite enforces foreign keys only when the pragma is on for that connection - it defaults to off. Without it, DML can insert an order that references a missing job, and the constraint the DDL declared is silently ignored.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then move the DELETE outside the savepoint (no "
            "rollback) and re-run: which rows are left? Then add a CHECK (score BETWEEN 0 AND 100) "
            "constraint and try to insert 150 - note that the constraint is DDL and the failing "
            "insert is DML."
        ),
        "common_errors": [
            "Calling SELECT a DML statement.",
            "Assuming DDL rolls back on every engine.",
            "Treating DELETE and TRUNCATE as interchangeable.",
            "Running UPDATE or DELETE without a WHERE, or without checking the count first.",
            "Leaving a transaction open and holding locks.",
        ],
        "modifications": [
            "Add a CHECK constraint and a violating insert; explain which statement failed and what survived.",
            "Replace the savepoint with BEGIN ... COMMIT and then BEGIN ... ROLLBACK; compare.",
            "Add an index (DDL) and confirm EXPLAIN QUERY PLAN changes while the query results do not.",
            "Run the DDL transaction part on PostgreSQL or MySQL if available and compare.",
        ],
        "challenge": (
            "Write a small script that plays an incident: seed an orders table, run an accidental "
            "DELETE, then recover it from a backup table inside a transaction - and prove with "
            "counts that the recovery is exact and repeatable."
        ),
        "interview": [
            {"q": "Categorise CREATE, INSERT, SELECT and COMMIT, and say what each can do.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "When is DDL transactional, and why does it matter for deployments?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "DELETE or TRUNCATE - which is safe to roll back?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "db-migrations": {
        "depth": "full",
        "intro": (
            "In one sentence: a migration is a versioned, ordered change to the schema that you can "
            "run forward, test on a copy, and roll back - and the safe ones are additive, "
            "backwards-compatible steps rather than one brave rename. This lesson shows the "
            "expand/migrate/contract cycle, an idempotent runner, and why a NOT NULL column on a "
            "populated table needs three steps."
        ),
        "what": (
            "A migration is a script with an identity (version), an upgrade and usually a downgrade, "
            "applied in order and recorded in a version table. Together with the application code it "
            "forms a deployment: the schema and the code must both work during the window when old "
            "and new instances run at once."
        ),
        "why": (
            "Schemas and code deploy separately. If the new code expects a column the old database "
            "does not have, it crashes; if the old code writes to a table the new code dropped, it "
            "crashes too. Versioned migrations make changes repeatable across dev, test, staging and "
            "production, auditable, and reversible when a release goes wrong. Doing it ad hoc means "
            "environments drift and nobody can rebuild the database from scratch."
        ),
        "where": [
            "Application databases (Alembic, Django migrations, Rails Active Record, Flyway, Liquibase)",
            "Data warehouses (warehouse DDL, dbt snapshots and model changes)",
            "Multi-environment releases: dev -> staging -> production",
            "Backfilling a new column on a large table",
        ],
        "how": [
            "Version the schema: every change has an ordered id recorded in a version table.",
            "Write the forward migration; write a downgrade only when it is genuinely reversible.",
            "Back up, and run it on a copy with production-like volume.",
            "Expand: add the new structure without removing the old (nullable column, new table, dual write).",
            "Deploy code that tolerates both shapes.",
            "Backfill in batches, committing per batch so locks stay short.",
            "Switch reads to the new shape, verify, then remove the old one in a later release.",
            "Record the version in the same transaction as the change when the engine allows it.",
        ],
        "tradeoffs": [
            "Additive changes are slower to roll out (several deploys) but keep old and new code working; a big-bang rename is faster and riskier.",
            "Downgrades are nice to have, but a dropped column cannot be restored by a downgrade script - backups are the real rollback.",
            "Batch size: small batches keep locks short but take longer; large ones finish faster but block writers.",
            "One transaction per migration is atomic on PostgreSQL/SQLite; MySQL's implicit DDL commits make partial states possible.",
            "Online schema-change tooling (gh-ost, pt-online-schema-change, pg_repack) buys availability with operational complexity.",
            "A NOT NULL constraint improves data quality but needs a validated scan; adding it in one step can lock a big table.",
        ],
        "architecture": [
            "migration tool -> version table -> ordered scripts -> target database",
            "release window: old code + new schema, then new code + new schema, then cleanup",
            "backup/point-in-time recovery is the outer rollback layer; the downgrade script is the inner one",
        ],
        "worked_example": (
            "The lesson starts with users(id, name) and three rows. Migration 1 adds a nullable email "
            "- old code still works. Migration 2 backfills it from the name. Re-running the runner "
            "prints 'skip' for both because the version table already records them. A naive ALTER "
            "TABLE ADD COLUMN phone TEXT NOT NULL is rejected on the populated table (SQLite cannot "
            "add a NOT NULL column without a default), and the pragma confirms no column was added. "
            "Finally a table rebuild inside one transaction creates users_new with email NOT NULL, "
            "copies the rows, drops the old table and renames - the contract step."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.isolation_level = None
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
conn.executemany("INSERT INTO users (name) VALUES (?)", [("ada",), ("linus",), ("grace",)])
conn.execute("CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL)")

MIGRATIONS = [
    (1, "add_email_nullable", "ALTER TABLE users ADD COLUMN email TEXT"),
    # TODO: backfill in a second migration
]


def migrate(conn, migrations):
    # TODO: read applied versions, skip them, run each one in a transaction
    ...


migrate(conn, MIGRATIONS)
# TODO: run it twice and show idempotency
# TODO: try the naive NOT NULL column, then the transactional rebuild
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.isolation_level = None
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
conn.executemany("INSERT INTO users (name) VALUES (?)", [("ada",), ("linus",), ("grace",)])
conn.execute("CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL)")

MIGRATIONS = [
    (1, "add_email_nullable", "ALTER TABLE users ADD COLUMN email TEXT"),
    (2, "backfill_email", "UPDATE users SET email = lower(name) || '@example.com' WHERE email IS NULL"),
]


def migrate(conn, migrations):
    applied = {row[0] for row in conn.execute("SELECT version FROM schema_migrations")}
    for version, name, sql in migrations:
        if version in applied:
            print("skip", version, name)
            continue
        conn.execute("BEGIN")
        try:
            conn.execute(sql)
            conn.execute("INSERT INTO schema_migrations (version, name) VALUES (?, ?)", (version, name))
        except Exception:
            conn.execute("ROLLBACK")
            raise
        conn.execute("COMMIT")
        print("applied", version, name)


migrate(conn, MIGRATIONS)
migrate(conn, MIGRATIONS)  # a second run is a no-op
print("rows:", conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall())

# The naive version: a NOT NULL column on a populated table
try:
    conn.execute("ALTER TABLE users ADD COLUMN phone TEXT NOT NULL")
except sqlite3.OperationalError:
    print("naive NOT NULL column rejected")
columns = [row[1] for row in conn.execute("PRAGMA table_info(users)")]
print("phone present:", "phone" in columns)

# Expand, migrate, contract: the rebuild happens inside one transaction
conn.execute("BEGIN")
conn.execute("CREATE TABLE users_new (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL)")
conn.execute("INSERT INTO users_new SELECT id, name, email FROM users")
conn.execute("DROP TABLE users")
conn.execute("ALTER TABLE users_new RENAME TO users")
conn.execute("COMMIT")
print("final:", conn.execute("SELECT * FROM users ORDER BY id").fetchall())""",
        "line_notes": [
            "isolation_level = None means autocommit; the runner opens BEGIN/COMMIT explicitly so a failed migration cannot leave half a step.",
            "The version table is the source of truth for what has run - not the schema shape.",
            "Migration 1 is additive and nullable: old code keeps inserting without email.",
            "Migration 2 is a backfill: DML, batched in production, idempotent thanks to WHERE email IS NULL.",
            "The second run prints skip: applying the same migration twice is a no-op.",
            "ADD COLUMN ... NOT NULL without a default is rejected by SQLite on a populated table - the safe way is nullable, backfill, then rebuild.",
            "The rebuild copies data, drops and renames inside one transaction: on SQLite it is atomic; on MySQL each DDL statement would commit separately.",
        ],
        "expected_output": """applied 1 add_email_nullable
applied 2 backfill_email
skip 1 add_email_nullable
skip 2 backfill_email
rows: [(1, 'ada', 'ada@example.com'), (2, 'linus', 'linus@example.com'), (3, 'grace', 'grace@example.com')]
naive NOT NULL column rejected
phone present: False
final: [(1, 'ada', 'ada@example.com'), (2, 'linus', 'linus@example.com'), (3, 'grace', 'grace@example.com')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A migration ran for twenty minutes in staging and then failed on a NOT NULL "
            "constraint; production is waiting. Diagnose in this order: (1) read the error and the "
            "migration's last statement; (2) check the version table - did the version get "
            "recorded? (3) inspect the actual schema with PRAGMA table_info or information_schema, "
            "because on MySQL the DDL before the failure is already committed; (4) compare with a "
            "copy restored from backup. Decide roll forward or back: if the change is additive and "
            "the new column is populated for most rows, fix the remaining rows and re-run an "
            "idempotent script; blindly running the downgrade on MySQL may not restore dropped data. "
            "For the lock: check pg_stat_activity or SHOW PROCESSLIST for blocked queries and long "
            "transactions. Prevention: run on a production-sized copy, keep migrations small and "
            "additive, backfill in batches, and make every script re-runnable."
        ),
        "followups": [
            {
                "q": "Why add-deploy-backfill-switch-remove instead of one rename?",
                "a": "During a rolling deploy both old and new code run. A rename breaks old code instantly. Add the new column, write both, backfill, switch reads, then drop the old column after the old code is gone.",
            },
            {
                "q": "Do you always need a downgrade script?",
                "a": "No. Write one when it is honest - adding a table or an index is reversible. Dropping a column or shrinking a type destroys data, so the real rollback is a backup or point-in-time recovery. Many teams prefer roll-forward.",
            },
            {
                "q": "How do you backfill millions of rows without an outage?",
                "a": "Batches by an indexed key range, one commit per batch, short transactions, throttling, and a resumable WHERE clause. Monitor replication lag and locks. Never run one UPDATE over the whole table in production.",
            },
            {
                "q": "How do you add a NOT NULL column to a huge table?",
                "a": "Add it nullable (or with a constant default where the engine supports it cheaply), backfill in batches, then add the constraint. On PostgreSQL, validate a CHECK ... NOT VALID in a separate step or add NOT NULL after the backfill; on SQLite, rebuild the table. Test the lock behaviour on a copy.",
            },
            {
                "q": "How do you keep code and schema compatible during a rolling deploy?",
                "a": "Make code tolerate both shapes: read the new column if present and fall back, write both during the transition. Deploy schema first, code second, cleanup last. Feature flags help gate the read switch.",
            },
        ],
        "spoken_answer": (
            "A migration is a versioned, ordered schema change with a forward step and, when honest, "
            "a rollback. The reason it matters is that code and schema deploy separately: during a "
            "rolling deploy old and new instances run against the same database, so every change "
            "must be backwards compatible. The safe pattern is expand, migrate, contract: add the "
            "new structure, deploy code that tolerates both, backfill in batches, switch reads, and "
            "only later remove the old structure. A version table makes the run idempotent. The "
            "engine decides the atomicity - SQLite and PostgreSQL can roll DDL back, MySQL commits "
            "each DDL statement - so I test on a copy with production volume, take a backup, and "
            "treat point-in-time recovery as the real rollback for destructive changes. In this repo "
            "init_db follows exactly that: additive column migrations, guarded so re-running is safe."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py keeps MIGRATIONS as an ordered list of (version, name, description) and records applied versions in schema_migrations. Why a version table instead of checking the schema?",
                "a": "Because the schema shape is ambiguous - a column may exist because a migration ran or because someone added it by hand. The version table is the audit trail and makes init_db idempotent on every start.",
            },
            {
                "q": "COLUMN_MIGRATIONS in app/db/base.py only ever adds columns, and _apply_column_migrations skips columns that already exist. Why does that design matter?",
                "a": "It is the expand step: additive ALTER TABLE keeps old code running, and re-running is safe. Each entry is guarded by PRAGMA table_info, so a second start applies nothing.",
            },
            {
                "q": "Why does init_db call Base.metadata.create_all before applying column migrations?",
                "a": "Fresh databases get the full current schema from the models; column migrations only need to patch databases created by an older version. That is why _apply_column_migrations skips tables that do not exist yet - create_all handled them.",
            },
            {
                "q": "app/db/base.py sets PRAGMA busy_timeout=30000 and WAL mode. How does that relate to migrations?",
                "a": "A migration needs the write lock. WAL lets readers continue while it writes, and busy_timeout makes a concurrent writer wait instead of failing immediately with 'database is locked'. Without them a migration can fail purely because the app was serving traffic.",
            },
            {
                "q": "MIGRATIONS is a Python list, not a directory of SQL files. What trade-offs does that carry?",
                "a": "It is easy to import, order and test, and it ships with the code. The cost is that it is less standard than Alembic or Flyway: no automatic downgrade generation, no file-level checksums, and long migrations live in Python strings. The principle is the same: ordered, versioned, idempotent.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then delete the second migrate() call and instead add a third "
            "migration that creates an index; run twice and confirm it is applied once. Then change "
            "the backfill to run before the column exists and explain the failure."
        ),
        "common_errors": [
            "Running a migration in production without a backup or a tested restore.",
            "Dropping or renaming a column in the same deploy that stops using it.",
            "Assuming the downgrade restores dropped data.",
            "One huge UPDATE instead of batched backfills.",
            "Not recording the version in the same transaction as the change.",
            "Testing only on an empty database.",
        ],
        "modifications": [
            "Add a third migration with a unique index and a duplicate row; watch it fail and decide what to do.",
            "Make the runner print the version table at the end.",
            "Add a deliberately failing migration and show the rollback on SQLite.",
            "Move the backfill to batches of two rows with a loop and a commit per batch.",
        ],
        "challenge": (
            "Design and implement a zero-downtime rename of users.email to users.contact_email on "
            "SQLite: expand, dual write, batched backfill, switch reads, contract - with a "
            "verification query after each step and a written rollback plan."
        ),
        "interview": [
            {"q": "How do you add a NOT NULL column to a huge table?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you deploy a schema change that old and new code both use?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is your rollback plan for a destructive migration?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-regression": {
        "depth": "full",
        "intro": (
            "In one sentence: linear regression chooses the coefficients that minimise squared "
            "error, so each coefficient is the expected change in the target for a one-unit change "
            "in a feature holding the others fixed - an association, not a causal claim. This "
            "lesson goes from the normal equations to R², adjusted R², multicollinearity and "
            "residual patterns."
        ),
        "what": (
            "Ordinary least squares fits y = b0 + b1*x1 + ... + bp*xp by minimising the sum of "
            "squared residuals. For one feature the slope is cov(x, y) / var(x). R² = 1 - SSE/SST is "
            "the fraction of the target's variance explained in the sample; adjusted R² charges a "
            "penalty per extra feature. Predictions are the fitted plane; residuals are what it "
            "missed."
        ),
        "why": (
            "It is the baseline every more complex model must beat, it is interpretable, and its "
            "diagnostics teach you what any model is doing. Many 'advanced' models are regression "
            "plus a link function or a transformation. Interviewers use it to check whether you "
            "understand in-sample vs out-of-sample, overfitting, collinearity and causation."
        ),
        "where": [
            "Estimating price from area and location (association, not cause)",
            "Explaining which factors relate to delivery delay",
            "Feature screening before a larger model",
            "Estimating a treatment effect - only with a designed experiment or a credible identification strategy",
            "A baseline for time-series and ML models",
        ],
        "how": [
            "State the target, the features and the units; decide whether the question is prediction or explanation.",
            "Split before you touch anything; never fit preprocessing on the test set.",
            "Fit the coefficients by least squares.",
            "Interpret each coefficient as a conditional association, with its scale in mind.",
            "Report R² and adjusted R², but judge prediction with held-out RMSE or MAE.",
            "Plot residuals against fitted values: curvature means the form is wrong, a funnel means heteroscedasticity.",
            "Check multicollinearity (correlation, VIF): it inflates coefficient variance without lowering R².",
            "Never turn an observational coefficient into a causal sentence.",
        ],
        "tradeoffs": [
            "R² is scale-free and comparable within a target, but always rises with features and says nothing about out-of-sample accuracy.",
            "Adjusted R² penalises parameters, but still assumes the model form is right.",
            "RMSE punishes large errors and is in target units; MAE is robust to outliers but less sensitive to big misses.",
            "Squared error has a closed form and a probabilistic story (Gaussian noise), but is dominated by outliers.",
            "Standardised coefficients let you compare importance; raw coefficients keep the units interpretable.",
            "More features reduce bias but add variance; regularisation (ridge/lasso) trades some bias for stability.",
        ],
        "architecture": [
            "data -> split -> fit (normal equations) -> coefficients -> predictions -> residuals -> metrics/diagnostics",
            "in-sample: R², adjusted R²; out-of-sample: RMSE/MAE on the holdout or cross-validation",
            "assumption checks: residual vs fitted, QQ, scale-location, leverage",
        ],
        "worked_example": (
            "On the first six points the fit is y = 1.7 + 1.886x: train R² 0.996, but the two "
            "held-out points give R² 0.842 - high in-sample R² is not predictive accuracy. Adding an "
            "unrelated feature raises R² from 0.9957 to 0.9959 while adjusted R² falls from 0.995 "
            "to 0.993: the penalty works. Adding a near-copy of x makes the coefficients unstable: x "
            "alone has slope 1.949, but together the pair is [1.58, 2.93] with intercept -1.0 - the "
            "same fit is split between collinear columns. Fitting a line to y = x^2 leaves residuals "
            "[2.0, -1.0, -2.0, -1.0, 2.0]: a curved pattern, not random noise."
        ),
        "skeleton": """from statistics import mean


def ols(features, target):
    # TODO: build the normal equations with an intercept, then solve them
    ...


def r2_score(features, target, coefficients):
    # TODO: 1 - SSE/SST
    ...


x = [[1], [2], [3], [4], [5], [6], [7], [8]]
y = [3.5, 5.8, 7.1, 9.3, 10.9, 13.2, 15.1, 17.4]
# TODO: fit on the first 6, compare train and test R^2
# TODO: add a noise feature and compare adjusted R^2
# TODO: show collinearity and a residual pattern
""",
        "implementation": """from statistics import mean


def ols(features, target):
    # Least squares by the normal equations, with a tiny Gaussian solver.
    rows = [[1.0, *row] for row in features]  # add the intercept
    k = len(rows[0])
    xtx = [[sum(r[i] * r[j] for r in rows) for j in range(k)] for i in range(k)]
    xty = [sum(r[i] * y for r, y in zip(rows, target)) for i in range(k)]
    a = [xtx[i][:] + [xty[i]] for i in range(k)]
    for col in range(k):
        pivot = max(range(col, k), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        for row in range(k):
            if row != col:
                factor = a[row][col] / a[col][col]
                for c in range(col, k + 1):
                    a[row][c] -= factor * a[col][c]
    return [a[i][k] / a[i][i] for i in range(k)]


def r2_score(features, target, coefficients):
    predictions = [coefficients[0] + sum(c * x for c, x in zip(coefficients[1:], row)) for row in features]
    ss_res = sum((y - p) ** 2 for y, p in zip(target, predictions))
    ss_tot = sum((y - mean(target)) ** 2 for y in target)
    return 1 - ss_res / ss_tot


def adjusted_r2(r2, n, p):
    return 1 - (1 - r2) * (n - 1) / (n - p - 1)


x = [[1], [2], [3], [4], [5], [6], [7], [8]]
y = [3.5, 5.8, 7.1, 9.3, 10.9, 13.2, 15.1, 17.4]

train_x, train_y = x[:6], y[:6]
test_x, test_y = x[6:], y[6:]
train = ols(train_x, train_y)
train_r2 = r2_score(train_x, train_y, train)
print("slope:", round(train[1], 3), "intercept:", round(train[0], 3))
print("train R^2:", round(train_r2, 3), "test R^2:", round(r2_score(test_x, test_y, train), 3))
print("predict x=9:", round(train[0] + train[1] * 9, 2))

# Adding a feature cannot lower R^2; adjusted R^2 charges for it.
noise = [1, 0, 0, 1, 0, 1]
both = [[a, b] for (a,), b in zip(train_x, noise)]
two = ols(both, train_y)
r2_two = r2_score(both, train_y, two)
print("extra feature: R^2:", round(r2_two, 4), "adjusted:", round(adjusted_r2(r2_two, 6, 2), 3),
      "| simple R^2:", round(train_r2, 4), "adjusted:", round(adjusted_r2(train_r2, 6, 1), 3))

# Multicollinearity: a near-copy of x makes both coefficients unstable.
x2 = [[a, a + j] for (a,), j in zip(x, [0.1, -0.1, 0.2, -0.2, 0.1, -0.1, 0.2, -0.2])]
collinear = ols(x2, y)
print("alone slope:", round(ols(x, y)[1], 3),
      "together:", [round(c, 2) for c in collinear])

# Residuals: a pattern means the model is missing shape.
curve_x = [[1], [2], [3], [4], [5]]
curve_y = [1, 4, 9, 16, 25]
curve = ols(curve_x, curve_y)
residuals = [round(y - (curve[0] + curve[1] * x[0]), 2) for x, y in zip(curve_x, curve_y)]
print("line on a curve, residuals:", residuals)""",
        "line_notes": [
            "The intercept is a column of 1.0: without it the plane is forced through the origin.",
            "The normal equations solve (X^T X) b = X^T y; Gaussian elimination is enough for a lesson-sized problem.",
            "r2_score uses the target's own variance as the baseline: 1 means no residual variance, 0 means as good as the mean.",
            "train R^2 0.996 vs test R^2 0.842 is the overfitting gap in one line.",
            "adjusted_r2 multiplies the unexplained fraction by (n-1)/(n-p-1): each extra feature must earn its degree of freedom.",
            "The near-copy feature changes the x coefficient from 1.949 to 1.58: collinearity splits one effect across columns.",
            "The residuals [2.0, -1.0, -2.0, -1.0, 2.0] form a U-shape: the line is the wrong form, and no amount of R² fixes that.",
        ],
        "expected_output": """slope: 1.886 intercept: 1.7
train R^2: 0.996 test R^2: 0.842
predict x=9: 18.67
extra feature: R^2: 0.9959 adjusted: 0.993 | simple R^2: 0.9957 adjusted: 0.995
alone slope: 1.949 together: [1.58, 2.93, -1.0]
line on a curve, residuals: [2.0, -1.0, -2.0, -1.0, 2.0]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A model reports R² 0.98 in a notebook and performs badly in production. Diagnose in "
            "order: (1) reproduce the split - random rows from a time series leak the future; (2) "
            "compare train and holdout error, not R² alone; (3) inspect residuals for curvature or "
            "a funnel; (4) check each feature's provenance for target leakage (a column computed "
            "after the outcome); (5) check coefficient signs against domain sense and the "
            "correlation matrix for collinearity; (6) compare production feature distributions with "
            "training - a shifted unit or a missing category silently degrades the fit. Fix the "
            "leakage or the form first, re-evaluate on a time-ordered holdout, and only then "
            "consider a more complex model. Adding features until the holdout improves is how you "
            "fool yourself."
        ),
        "followups": [
            {
                "q": "Why can R² be negative on a test set?",
                "a": "The test formula uses the test target's variance as the baseline while the predictions come from the training model. If the model is worse than always predicting the test mean, SSE exceeds SST and R² goes negative. That is a useful alarm, not a bug.",
            },
            {
                "q": "MAE or RMSE?",
                "a": "RMSE squares the errors, so it punishes large misses and stays in target units; MAE is the average absolute error and is robust to outliers. Choose by the cost of being wrong: if one big miss is much worse than several small ones, RMSE; if outliers are noise, MAE.",
            },
            {
                "q": "What exactly does a coefficient mean?",
                "a": "The expected change in the target for a one-unit change in that feature, holding the other included features constant - under the model's linear form. It is an association unless the data came from a designed experiment or a credible causal design. Scale matters: compare standardised coefficients, not raw ones, across features.",
            },
            {
                "q": "How do you detect multicollinearity, and what do you do about it?",
                "a": "Correlation among features, VIF above roughly 5-10, and coefficients that swing between samples or change sign. It inflates standard errors without hurting predictions much. Drop or merge redundant features, combine them into one score, use PCA, or use ridge regression if prediction is the goal.",
            },
            {
                "q": "What are the assumptions, and how do you check them?",
                "a": "Linearity (residuals vs fitted), independence (the data-generating design, not a plot), homoscedasticity (a funnel in residuals), no severe multicollinearity (VIF), and for inference normality of residuals (QQ plot). For prediction the holdout error matters more than the assumptions; for explanation each assumption matters.",
            },
        ],
        "spoken_answer": (
            "Linear regression fits the coefficients that minimise squared error, which for one "
            "feature means slope equals covariance over variance. The coefficient is the expected "
            "change in the target for a one-unit change in that feature, holding the others fixed - "
            "an association unless the data is experimental. R² is the share of variance explained "
            "in the sample: it always rises when you add features, even useless ones, so I also look "
            "at adjusted R² and, more importantly, held-out RMSE or MAE. In the lesson, train R² is "
            "0.996 while the two held-out points give 0.842; a noise feature nudges R² up but lowers "
            "adjusted R²; a near-copy feature splits the slope between two columns; and fitting a "
            "line to a curve leaves residuals with an obvious U-shape. Those diagnostics - not the "
            "headline R² - tell me whether to trust the model."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/data_science.py stores the ds-r-squared question with tags ['variance', 'out-of-sample', 'not causal']. Why those three?",
                "a": "They are the three limits of the metric: it explains in-sample variance, it must be checked against out-of-sample error, and it says nothing about causation. The answer explicitly notes that R² rises with useless features and that RMSE/MAE on held-out data is the predictive measure.",
            },
            {
                "q": "app/coach/content/coding.py has the exercise ml-logistic-step ('One logistic-regression gradient step'). Why is the logistic gradient (p - y) * x so clean?",
                "a": "Because the logistic loss is the negative log-likelihood of a Bernoulli and its derivative cancels the sigmoid's denominator: the gradient of binary cross-entropy with a sigmoid simplifies to (p - y) * x. With squared error and a sigmoid you would carry the sigmoid derivative instead and learn more slowly.",
            },
            {
                "q": "app/coach/content/mentor_code_core.py computes R² from ss_res and ss_tot instead of calling a library. What does that expose?",
                "a": "The definition: 1 - SSE/SST. You can see that it is relative to the target's variance, that it is sample-dependent, and why it can go negative on a holdout. A library call hides exactly the parts an interviewer asks about.",
            },
            {
                "q": "app/coach/content/data_science.py 'ds-feature-engineering' insists preprocessing is fit on training data only. How does that connect to regression R²?",
                "a": "Imputing or scaling with statistics from the full data leaks the test set into training, so the holdout R² looks better than it is. Fit the scaler on the training fold and transform the holdout with the same parameters.",
            },
            {
                "q": "app/coach/coverage.py lists 'Linear regression' among the ML topics. Why does the curriculum expect it before the fancier models?",
                "a": "Because it makes the shared vocabulary concrete - coefficients, residuals, overfitting, holdout error - and gives a baseline. Every later model is judged against it, and its diagnostics transfer.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the test split to the first two points "
            "(predicting backwards) and explain the R². Then remove the second feature and confirm "
            "the adjusted R² order flips back."
        ),
        "common_errors": [
            "Claiming a high R² means the model is good.",
            "Interpreting a coefficient causally from observational data.",
            "Comparing raw coefficients across features with different scales.",
            "Ignoring residual patterns because R² is high.",
            "Fitting preprocessing on the full dataset before splitting.",
        ],
        "modifications": [
            "Add a quadratic feature to the curved example and watch the residuals flatten.",
            "Standardise x and y and compare the coefficient with the raw one.",
            "Add an outlier to y and compare RMSE with MAE.",
            "Replace the noise feature with a copy of x plus 0.01 jitter and watch the coefficients explode.",
        ],
        "challenge": (
            "Take the eight points, fit a model with x and x^2 on a training split, and compare "
            "train R², adjusted R² and held-out RMSE with the linear model. Write three sentences "
            "saying which model you would ship and why."
        ),
        "interview": [
            {"q": "What does R² tell you, and what does it not tell you?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would MAE be better than RMSE?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can R² be negative on test data?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-distributions": {
        "depth": "full",
        "intro": (
            "In one sentence: a distribution is the shape of an outcome, and you choose the family "
            "from the support - binary, count, wait, measurement or proportion - then check that its "
            "mean and variance match the data. This lesson computes the families by hand, shows the "
            "68-95-99.7 rule, and explains why the family decides the loss."
        ),
        "what": (
            "A probability distribution assigns probabilities (discrete) or density (continuous) to "
            "outcomes: Bernoulli (one yes/no trial), Binomial (successes in n trials), Poisson "
            "(counts of rare events in a fixed window), Uniform (bounded ignorance), Normal "
            "(symmetric noise and sums), Exponential (waiting time between events), Beta "
            "(proportions). Each has a support, parameters, a mean, a variance, a pmf/pdf and a cdf."
        ),
        "why": (
            "The outcome type determines the likelihood, and the likelihood determines the loss: a "
            "normal target pairs with squared error, a Bernoulli with binary cross-entropy, a count "
            "with Poisson deviance. Choosing the wrong family gives wrong confidence intervals, "
            "impossible predictions (negative latency) and a loss that optimises the wrong thing. It "
            "also gives you the language for tests, simulation and anomaly thresholds."
        ),
        "where": [
            "Latency and waiting times (lognormal, exponential)",
            "Clicks and counts (Bernoulli, Binomial, Poisson)",
            "Measurement noise (Normal, via the central limit theorem)",
            "Rates and proportions (Beta)",
            "A/B testing and simulation",
        ],
        "how": [
            "Identify the support: {0,1}, 0..n, non-negative counts, positive continuous, [0,1].",
            "Pick the family: Bernoulli/Binomial, Poisson, Exponential/Gamma/lognormal, Normal, Beta.",
            "Estimate the parameters and check mean vs variance.",
            "Compute probabilities with the pmf/pdf or the cdf.",
            "Use the central limit theorem for sums and averages - not for maxima or products.",
            "Validate with a histogram or QQ plot, and a held-out check.",
            "Match the loss to the family when you model.",
        ],
        "tradeoffs": [
            "Normal is convenient and CLT-backed for averages, but it puts mass on impossible values (negative latency) and underestimates tails.",
            "Poisson is simple but assumes variance = mean; real counts are often overdispersed, where negative binomial is better.",
            "Exponential is memoryless and easy, but latency is usually better modelled by lognormal or gamma.",
            "Binomial needs independent trials with the same p; clustered data violates that.",
            "Beta is flexible for proportions and conjugate to the binomial, but needs parameters you must explain.",
            "A richer family fits better but costs interpretability and data.",
        ],
        "architecture": [
            "outcome -> support -> family -> parameters -> pmf/pdf -> likelihood -> loss/metric",
            "sums/averages -> central limit theorem -> normal approximation; counts -> Poisson limit of binomial",
        ],
        "worked_example": (
            "In the lesson: Binomial P(3 of 10, p=.3) = 0.2668 with mean 3.0 and variance 2.1. The "
            "normal covers 0.6827, 0.9545 and 0.9973 within 1, 2 and 3 sigma - the 68-95-99.7 rule - "
            "and its density at 0 is 0.3989. Poisson with lambda=3 gives P(2) = 0.224 and 0.9997 of "
            "the mass for k=0..10. Exponential with rate 0.5 gives P(wait > 2) = 0.3679. For a binary "
            "label with predicted p=0.9, the Bernoulli log loss is 0.1054 while squared error is "
            "0.01: squared error almost ignores confident near-misses, log loss does not."
        ),
        "skeleton": """from math import comb, exp, erf, factorial, log, pi, sqrt


def binomial(k, n, p):
    # TODO: C(n,k) p^k (1-p)^(n-k)
    ...


def normal_pdf(x, mu=0.0, sigma=1.0):
    # TODO
    ...


# TODO: print the 68-95-99.7 checks with erf
# TODO: Poisson mass and an exponential tail
# TODO: compare log loss with squared error for a binary label
""",
        "implementation": """from math import comb, exp, erf, factorial, log, pi, sqrt


def binomial(k, n, p):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def normal_pdf(x, mu=0.0, sigma=1.0):
    z = (x - mu) / sigma
    return exp(-z * z / 2) / (sigma * sqrt(2 * pi))


def normal_cdf(x, mu=0.0, sigma=1.0):
    return 0.5 * (1 + erf((x - mu) / (sigma * sqrt(2))))


def poisson(k, lam):
    return exp(-lam) * lam ** k / factorial(k)


print("binomial P(3 of 10, p=.3):", round(binomial(3, 10, 0.3), 4))
print("binomial mean:", 10 * 0.3, "variance:", round(10 * 0.3 * 0.7, 2))
for sigma in (1, 2, 3):
    print(f"normal within {sigma} sigma:", round(normal_cdf(sigma) - normal_cdf(-sigma), 4))
print("normal pdf(0):", round(normal_pdf(0), 4))
print("poisson P(2, lambda=3):", round(poisson(2, 3), 4))
print("poisson mass 0..10:", round(sum(poisson(k, 3) for k in range(11)), 4))
print("exponential P(wait > 2, rate=.5):", round(exp(-0.5 * 2), 4))

# The family decides the loss: a binary target with p = 0.9
p, y = 0.9, 1
print("bernoulli log loss:", round(-log(p), 4))
print("squared error:", round((y - p) ** 2, 4))""",
        "line_notes": [
            "comb(n, k) is the binomial coefficient: the number of ways to choose which trials succeed.",
            "The mean and variance follow from the parameters: n*p and n*p*(1-p); if the data disagrees, the family is suspect.",
            "erf turns the normal density into a cdf, so sigma intervals become exact numbers instead of a table.",
            "Poisson mass sums to 0.9997 over 0..10 - the missing 0.0003 is the tail, which is why truncation must be explicit.",
            "exp(-rate * t) is the exponential survival function: P(wait > t).",
            "Log loss punishes confident errors far more than squared error; the family is the reason.",
        ],
        "expected_output": """binomial P(3 of 10, p=.3): 0.2668
binomial mean: 3.0 variance: 2.1
normal within 1 sigma: 0.6827
normal within 2 sigma: 0.9545
normal within 3 sigma: 0.9973
normal pdf(0): 0.3989
poisson P(2, lambda=3): 0.224
poisson mass 0..10: 0.9997
exponential P(wait > 2, rate=.5): 0.3679
bernoulli log loss: 0.1054
squared error: 0.01""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team models API latency with a Normal distribution, forecasts a 5-second SLA, and "
            "gets negative lower bounds and too few tail violations. Diagnose: plot the histogram "
            "and a QQ plot against the normal - latency is positive and right-skewed. Check mean vs "
            "variance: if variance is much larger than the mean for counts, the process is "
            "overdispersed and Poisson is wrong. Fit a lognormal (log the data, check normality on "
            "the log scale) or a gamma, compare predicted quantiles (p50, p95, p99) with the "
            "empirical ones, and validate on a holdout period. Also check for a mixture - two "
            "traffic types - which no single family will fit. Fix the family and the loss, then "
            "re-check the SLA numbers."
        ),
        "followups": [
            {
                "q": "Why is the normal everywhere?",
                "a": "The central limit theorem: sums and averages of many independent-ish contributions converge to a normal, so measurement noise and sample means look normal. It does not apply to maxima, products or heavy-tailed waits - those need other families.",
            },
            {
                "q": "Poisson or binomial for counts?",
                "a": "Binomial when there is a fixed number of trials with a success probability (clicks per 100 impressions); Poisson when you count events in a window with no fixed n and mean roughly equal to variance (clicks per day, arrivals). The Poisson is the limit of the binomial when n is large and p small.",
            },
            {
                "q": "When is Poisson the wrong choice?",
                "a": "When variance exceeds the mean (overdispersion), when there are too many zeros (zero-inflated), or when events cluster. Then use negative binomial, a hurdle or zero-inflated model, or a mixed model.",
            },
            {
                "q": "Why Beta for proportions?",
                "a": "It lives on [0,1], can be skewed or symmetric through its two parameters, is conjugate to the binomial (a Beta prior plus binomial data gives a Beta posterior) and is the natural model for rates like conversion.",
            },
            {
                "q": "Which loss matches a count target?",
                "a": "A Poisson likelihood gives Poisson deviance (or negative log-likelihood); squared error corresponds to a Gaussian likelihood. Use the deviance for counts, and check overdispersion first.",
            },
        ],
        "spoken_answer": (
            "A distribution is the shape of an outcome, and I choose it from the support: binary is "
            "Bernoulli, a fixed number of trials is binomial, unbounded counts are Poisson, a "
            "positive wait is exponential or lognormal, a proportion is beta, and sums and averages "
            "drift to normal by the central limit theorem. The family is not cosmetic - it fixes the "
            "likelihood, and the likelihood fixes the loss. A binary target with log loss charges "
            "0.105 for predicting 0.9 on a positive, while squared error charges only 0.01; the "
            "wrong loss barely notices confident near-misses. I validate a family by comparing its "
            "mean and variance with the data and by checking a histogram or QQ plot: Poisson assumes "
            "variance equals mean, and latency is never normal because it cannot be negative. When "
            "the family is wrong, the confidence intervals and the SLA numbers are wrong with it."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/math_stats.py defines math-distributions with formulas ['Binomial: C(n,k)p^k(1-p)^(n-k)', 'Poisson: e^-L L^k/k!', 'Normal N(mu, sigma^2)']. Why store the formulas with the topic?",
                "a": "So the explanation, the mnemonic and the interview question all point at the same definition: support first, family second. Formulas make the parameters and their effect checkable - mean and variance follow directly.",
            },
            {
                "q": "app/coach/content/mentor_code_core.py implements the binomial and normal density by hand instead of importing scipy. What does that show?",
                "a": "The mechanics: comb(n, k) for the number of arrangements, p^k (1-p)^(n-k) for one arrangement, and the normalisation constants. It also keeps the lesson dependency-free so it runs anywhere.",
            },
            {
                "q": "app/coach/content/data_science.py 'ds-distributions' warns that everything is not normal. Which family would you pick for latency and for click counts?",
                "a": "Lognormal (or gamma/exponential for waits) for positive skewed latency; Poisson for counts if mean is about variance, negative binomial if overdispersed.",
            },
            {
                "q": "app/coach/content/data_science.py 'ds-hypothesis-testing' chooses a permutation test instead of a t-test. Why does that connect to distributions?",
                "a": "A permutation test needs no distributional assumption - it reshuffles labels and builds the null distribution empirically. A t-test assumes the statistic is normal-ish; when the outcome is skewed or the sample is small, that assumption is the weak link.",
            },
            {
                "q": "app/coach/content/math_stats.py math-hypothesis says p = P(data | H0), not P(H0 | data). Why is that a distribution question?",
                "a": "Because the p-value is a tail probability of the null distribution of the test statistic. Confusing it with the posterior flips the conditioning - Bayes' theorem is exactly the difference between the two.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then compute P(within 1.96 sigma) and compare it with the 95% "
            "you see in the 2-sigma line; explain the difference. Then change the Bernoulli p to 0.5 "
            "and compare log loss with squared error."
        ),
        "common_errors": [
            "Assuming everything is normal.",
            "Using Poisson for overdispersed counts.",
            "Mixing up the pmf and the cdf.",
            "Confusing P(data | H0) with P(H0 | data).",
            "Using squared error for a binary target.",
        ],
        "modifications": [
            "Add the geometric distribution (wait for the first success) and check its mean 1/p by summing the pmf.",
            "Compute the Poisson cdf and compare it with the binomial limit.",
            "Try a Beta(2, 5) density and compare its shape with Beta(5, 2).",
            "Plot a lognormal density and explain why latency uses it.",
        ],
        "challenge": (
            "Simulate 10,000 draws from a Poisson with a chosen lambda, then compare the empirical "
            "mean and variance with the theoretical ones and explain what overdispersion would look "
            "like if you mixed two lambdas."
        ),
        "interview": [
            {"q": "Which loss matches a count target?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does the normal distribution appear so often?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Poisson or binomial for clicks?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-star-schema": {
        "depth": "full",
        "intro": (
            "In one sentence: a star schema puts each measured event in a fact table and each "
            "descriptive context in a dimension table, with the grain declared before anything else "
            "- and a snowflake is the same model with dimensions normalised into more tables. This "
            "lesson builds both in SQLite, then shows the row-multiplication bug that makes a "
            "dashboard lie."
        ),
        "what": (
            "A dimensional model. The fact table holds one row per event at a declared grain (for "
            "example one order line), foreign keys to dimensions, and numeric measures. Dimensions "
            "hold descriptive attributes (customer, product, date) and usually a surrogate integer "
            "key plus the natural key. A star has denormalised dimensions (one join from the fact); "
            "a snowflake normalises dimensions further (category in its own table), saving "
            "duplication at the price of extra joins. Slowly changing dimensions keep history in "
            "the dimension."
        ),
        "why": (
            "Analytics queries are mostly 'group a measure by an attribute'. A star makes that a "
            "single join per dimension, keeps BI tools simple, and gives consistent, conformed "
            "dimensions across facts. Declaring the grain is what prevents double counting. SCD "
            "history lets you ask 'what did revenue look like by the customer's city at the time?'. "
            "OLTP normalisation optimises writes and integrity; a star optimises reads and "
            "comprehension."
        ),
        "where": [
            "Sales and orders marts",
            "Web event analytics (page views, sessions)",
            "Job-application funnels",
            "Finance reporting and planning",
            "Any BI layer on top of an OLTP database",
        ],
        "how": [
            "Declare the grain: one fact row = exactly one thing (an order line, a session, a score event).",
            "Identify the measures (additive, semi-additive, non-additive) and the foreign keys.",
            "Design conformed dimensions with surrogate keys, keeping the natural key for traceability.",
            "Decide the SCD policy per attribute: overwrite (type 1), history rows (type 2), previous column (type 3).",
            "Load dimensions first, then facts, and enforce uniqueness on each dimension key.",
            "Validate: fact row count, sums against the source, and every fact key resolves.",
            "Publish marts for known questions; keep the star for ad hoc ones.",
        ],
        "tradeoffs": [
            "Star (denormalised dimensions) vs snowflake (normalised): fewer joins and simpler BI vs less duplication and cleaner governance.",
            "Surrogate keys vs natural keys: stability across sources and SCD history vs extra lookup joins.",
            "SCD2 history vs overwrite: accurate as-of reporting vs a bigger dimension and the 'forgot the current filter' bug.",
            "One wide fact vs several facts at different grains: one table is simpler but graining up is dangerous; separate facts are safer but need conformed dimensions.",
            "Pre-aggregated marts vs the raw star: speed vs flexibility and double maintenance.",
            "Wide dimensions vs junk dimensions: readability vs join count.",
        ],
        "architecture": [
            "sources -> staging -> dimensions (keys, SCD) -> fact load (resolve keys, enforce grain) -> marts -> BI",
            "fact: grain key + dimension foreign keys + measures; dimension: surrogate key + natural key + attributes + validity",
            "validation: counts, sums, orphan keys, duplicate dimension keys",
        ],
        "worked_example": (
            "The lesson has three orders. Joining the fact to dim_product gives monitor 200.0, ide "
            "60.0 and keyboard 50.0. Adding the category dimension (a snowflake step) gives hardware "
            "250.0 and software 60.0 - the same totals with one extra join. The customer dimension "
            "has two rows for customer 1 (Pune history, Mumbai current). Summing revenue with a "
            "plain join on customer_id returns 570.0 because each of customer 1's facts matches both "
            "rows; adding AND is_current = 1 returns the true 310.0."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(\"\"\"
    CREATE TABLE dim_category (category_key INTEGER PRIMARY KEY, category TEXT);
    CREATE TABLE dim_product (product_key INTEGER PRIMARY KEY, name TEXT, category_key INTEGER);
    CREATE TABLE dim_customer (customer_key INTEGER PRIMARY KEY, customer_id INTEGER, city TEXT, is_current INTEGER);
    CREATE TABLE fact_sales (order_id INTEGER PRIMARY KEY, customer_id INTEGER, product_key INTEGER,
                             quantity INTEGER, unit_price REAL);
    -- TODO: insert categories, products, customer history and facts
\"\"\")

# TODO: star query: revenue by product
# TODO: snowflake query: revenue by category (one more join)
# TODO: join on the customer natural key with and without is_current
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    \"\"\"
    CREATE TABLE dim_category (category_key INTEGER PRIMARY KEY, category TEXT);
    CREATE TABLE dim_product (
        product_key INTEGER PRIMARY KEY,
        name TEXT,
        category_key INTEGER REFERENCES dim_category(category_key)
    );
    CREATE TABLE dim_customer (
        customer_key INTEGER PRIMARY KEY,
        customer_id INTEGER,
        city TEXT,
        is_current INTEGER
    );
    CREATE TABLE fact_sales (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_key INTEGER REFERENCES dim_product(product_key),
        quantity INTEGER,
        unit_price REAL
    );

    INSERT INTO dim_category VALUES (1, 'hardware'), (2, 'software');
    INSERT INTO dim_product VALUES (10, 'monitor', 1), (11, 'keyboard', 1), (12, 'ide', 2);
    -- customer 1 changed city: history plus one current row
    INSERT INTO dim_customer VALUES (101, 1, 'Pune', 0), (102, 1, 'Mumbai', 1), (103, 2, 'Delhi', 1);
    INSERT INTO fact_sales VALUES (1, 1, 10, 2, 100.0), (2, 2, 11, 1, 50.0), (3, 1, 12, 3, 20.0);
    \"\"\"
)

star = \"\"\"
SELECT p.name, SUM(f.quantity * f.unit_price) AS revenue
FROM fact_sales AS f
JOIN dim_product AS p ON p.product_key = f.product_key
GROUP BY p.name
ORDER BY revenue DESC, p.name;
\"\"\"
print("star (fact + one dimension):")
for row in conn.execute(star):
    print(" ", row)

snowflake = \"\"\"
SELECT c.category, SUM(f.quantity * f.unit_price) AS revenue
FROM fact_sales AS f
JOIN dim_product AS p ON p.product_key = f.product_key
JOIN dim_category AS c ON c.category_key = p.category_key
GROUP BY c.category
ORDER BY revenue DESC;
\"\"\"
print("snowflake (normalised dimension, one more join):")
for row in conn.execute(snowflake):
    print(" ", row)

naive = "SELECT SUM(f.quantity * f.unit_price) FROM fact_sales AS f JOIN dim_customer AS c ON c.customer_id = f.customer_id;"
current = "SELECT SUM(f.quantity * f.unit_price) FROM fact_sales AS f JOIN dim_customer AS c ON c.customer_id = f.customer_id AND c.is_current = 1;"
print("join without the current filter:", conn.execute(naive).fetchone()[0])
print("join with is_current = 1:", conn.execute(current).fetchone()[0])""",
        "line_notes": [
            "The fact's primary key declares the grain: one row per order.",
            "Dimensions carry a surrogate key plus the natural key, so history and source changes do not disturb the fact.",
            "dim_customer has two rows for customer_id 1: one historical, one current.",
            "The star query joins the fact to one dimension; the snowflake query adds dim_category.",
            "GROUP BY on the dimension attribute, not on the fact key: that is the question.",
            "The naive customer join multiplies each fact by the number of matching history rows: 570 instead of 310.",
            "is_current = 1 (or an as-of date range) restores one row per fact.",
        ],
        "expected_output": """star (fact + one dimension):
  ('monitor', 200.0)
  ('ide', 60.0)
  ('keyboard', 50.0)
snowflake (normalised dimension, one more join):
  ('hardware', 250.0)
  ('software', 60.0)
join without the current filter: 570.0
join with is_current = 1: 310.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A revenue dashboard jumps from 310 to 570 after a dimension reload. Diagnose: run the "
            "fact total alone (310), then count rows before and after each join - a join that "
            "increases the row count is a fan-out. Group the dimension by its join key with HAVING "
            "count(*) > 1 to find duplicates; check whether the fact stores a surrogate key or a "
            "natural key, and whether the query filters the current SCD row. Also check the grain: "
            "two facts at different grains (order and order line) in one query multiply each other. "
            "Fix by joining on the unique surrogate key, filtering is_current (or as-of dates), or "
            "pre-aggregating the fact to the dimension's grain. Add a test that asserts the joined "
            "sum equals the fact sum."
        ),
        "followups": [
            {
                "q": "Star or snowflake?",
                "a": "Star by default for BI: fewer joins, clearer queries, and denormalised attributes compress well in columnar warehouses. Snowflake when a dimension is large and shared, when governance wants one copy of the hierarchy, or when the extra joins are cheap. The logical model is the same; the difference is physical.",
            },
            {
                "q": "What is the grain, and why declare it first?",
                "a": "The grain is what one fact row represents. Every measure and every join must respect it. If you declare 'one row per order line' but load one row per order, sums double or miss lines. Write it down, enforce it with a key, and test the count.",
            },
            {
                "q": "What are the SCD types?",
                "a": "Type 1 overwrites (no history), type 2 adds a row with validity dates and a current flag (full history), type 3 keeps a previous-value column (one step back). Type 2 is the standard for as-of analysis and the one that creates the join-filter pitfall.",
            },
            {
                "q": "Surrogate key or natural key?",
                "a": "Surrogate (integer or hash) for the fact foreign key: stable even when the source changes, and it distinguishes history rows. Keep the natural key in the dimension for conformance and debugging. Joining facts on natural keys is what breaks with SCD2.",
            },
            {
                "q": "Why can a LEFT JOIN inflate a SUM?",
                "a": "Each matching dimension row duplicates the fact row. With a one-to-many join, SUM counts the measure once per match. Aggregate the dimension to one row per key first, or join on a unique surrogate key, and compare the total with and without the join.",
            },
        ],
        "spoken_answer": (
            "A star schema separates events from context: the fact table holds one row per event at a "
            "declared grain, with foreign keys to dimensions and the numeric measures; dimensions "
            "hold the descriptive attributes. A snowflake normalises dimensions further - one more "
            "join, less duplication. The grain is the first decision, because every sum and every "
            "join must respect it. I use surrogate keys in the fact and keep the natural key in the "
            "dimension, and I decide per attribute whether to overwrite or keep history. The classic "
            "bug is row multiplication: in the lesson a customer with two history rows turns 310 of "
            "revenue into 570 when the query forgets is_current = 1. So I always reconcile the "
            "joined total with the fact total, and I enforce uniqueness on the dimension key."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py declares job_match_scores with UniqueConstraint('job_id', 'profile_id', 'score_version'). What is the grain of that table?",
                "a": "One row per job, profile and score version - the constraint is the grain made enforceable. Any sum over it must pin score_version, or a job with two versions is counted twice.",
            },
            {
                "q": "In a scoring mart, which is the fact and which is the dimension: discovered_jobs or job_match_scores?",
                "a": "job_match_scores is the fact: one event per score with measures (score, verdict, reasons). discovered_jobs is a dimension: it describes the job (company, requirements, eligibility attributes). Joining fact to dimension on job_id gives 'score by company'.",
            },
            {
                "q": "app/db/models.py gives discovered_jobs an integer primary key and a unique indexed url_hash. Why both?",
                "a": "The integer is the surrogate key that the fact references; url_hash is the natural key that deduplicates discovery. Keeping the natural key unique means a re-discovered URL fails the insert instead of creating a second row - the same idea as an SCD2 dimension.",
            },
            {
                "q": "app/db/base.py COLUMN_MIGRATIONS adds eligibility columns to discovered_jobs. Is that a dimension change or a fact change?",
                "a": "A dimension change: it adds descriptive attributes to the job. Old facts are unaffected and old code ignores the columns. If you needed the history of verdicts, you would add rows to the fact (or a new SCD2 dimension), not overwrite the column.",
            },
            {
                "q": "app/coach/gaps.py selects requirements, company and source_key and aggregates in Python. How does that avoid a fan-out?",
                "a": "It reads one row per job and aggregates with Counter, never joining a second table that could multiply rows. If it joined scores, it would have to aggregate scores per job first, or filter the score version, to keep the job count honest.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then remove the is_current filter and the surrogate-key join "
            "one at a time and explain each total. Then add a second fact row for an order and "
            "confirm the star query still returns one row per product."
        ),
        "common_errors": [
            "Joining a fact to a dimension on a non-unique key.",
            "Forgetting the current-row filter on an SCD2 dimension.",
            "Mixing grains in one fact table.",
            "Normalising every dimension and calling it a star.",
            "Trusting a dashboard total without reconciling it to the source.",
        ],
        "modifications": [
            "Add a second category and re-run the snowflake query.",
            "Make the customer dimension a Type 1 overwrite and compare the naive total.",
            "Add a date dimension and group revenue by month.",
            "Add a duplicate product row and watch the star total inflate.",
        ],
        "challenge": (
            "Model job applications as a star: declare the grain, design the dimensions (job, "
            "company, date, status), write the SQL to load it from a normalised source, and prove "
            "that the fact total equals the source total."
        ),
        "interview": [
            {"q": "Star or snowflake - and when does it matter?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a dimension that changes over time?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your dashboard total doubled after a join - what happened?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-file-formats": {
        "depth": "full",
        "intro": (
            "In one sentence: a file format is a promise about layout - row or column, text or "
            "binary, schema embedded or inferred - and that promise decides how fast you can scan, "
            "how well you compress, and whether an old reader survives a new field. This lesson "
            "measures the same rows as a row store, a column store, JSON and CSV, and shows a "
            "positional reader misreading an evolved schema."
        ),
        "what": (
            "Serialisation formats for tabular data. Row-oriented (CSV, JSON, Avro) keep a whole "
            "record together, which suits streaming and record-at-a-time writes. Columnar (Parquet, "
            "ORC) group each field, which suits analytical scans, compression and column pruning. "
            "Text formats are human-readable but untyped; binary formats carry types and usually a "
            "schema. Some embed the schema in the file (Parquet footer, Avro header), others leave "
            "it to the consumer (CSV)."
        ),
        "why": (
            "The format is part of the query's cost. A columnar file lets an engine read three of "
            "fifty columns and skip the rest; a row file reads everything. Compression works better "
            "when similar values sit together. Schema evolution decides whether adding a field "
            "breaks yesterday's consumer. And a human-readable file is sometimes the difference "
            "between debugging in a minute and provisioning a cluster."
        ),
        "where": [
            "Kafka topics: Avro or JSON with a schema registry",
            "Data lake and warehouse tables: Parquet/ORC",
            "APIs and logs: JSON",
            "Exports and small data: CSV",
            "Archival: compressed columnar",
        ],
        "how": [
            "Identify the workload: whole-record streaming vs analytical scans vs human interchange.",
            "Choose row or columnar: row for record-at-a-time, columnar for aggregations.",
            "Choose text or binary: text for debugging and interchange, binary for size and types.",
            "Check schema evolution: does the reader get a default for a new field?",
            "Compress: snappy/zstd for speed, gzip for size, and measure.",
            "At read time, push down projections and predicates when the format supports it.",
            "Validate the round trip and the old-reader/new-writer combination.",
        ],
        "tradeoffs": [
            "CSV: universal and readable, but untyped, quoting is ambiguous, no schema, no column pruning.",
            "JSON: flexible and self-describing per record, but verbose - keys repeat on every row - and slow to parse at scale.",
            "Parquet: great compression and scans, but not append-friendly for single rows, needs tooling, and small files hurt.",
            "Avro: compact rows and real schema evolution for streaming, but you must read the whole record.",
            "Compression: more CPU for less I/O; snappy is fast, gzip is small, zstd balances.",
            "Embedded schema: self-describing files vs extra metadata and write cost.",
        ],
        "architecture": [
            "producer -> serialiser (schema) -> file/object store (row groups or column chunks + footer) -> reader (projection, predicate pushdown) -> query engine",
            "row file: header, records, trailer; columnar file: magic, column chunks, footer (schema, statistics), magic",
        ],
        "worked_example": (
            "The lesson stores three rows as dicts and as columns. Summing score touches all 9 "
            "values in the row store but only 3 in the column store - column pruning in miniature. "
            "The same data serialises to 104 bytes of JSON but 47 bytes of CSV: keys repeat per "
            "record. A positional reader that expects id,name,score maps '1,ada,active,10' to "
            "score='active' - adding a field in the middle silently corrupts old consumers. "
            "Dictionary encoding turns ['hardware', 'hardware', 'software', 'hardware'] into "
            "[0, 0, 1, 0] plus a two-entry dictionary."
        ),
        "skeleton": """import csv
import json
from io import StringIO

rows = [
    {"id": 1, "name": "ada", "score": 10},
    {"id": 2, "name": "linus", "score": 20},
    {"id": 3, "name": "grace", "score": 30},
]

# TODO: build the column store
# TODO: count values touched for sum(score) in both layouts
# TODO: serialise to CSV and JSON and compare the sizes
# TODO: show the positional reader on an evolved row
# TODO: dictionary-encode a repeated column
""",
        "implementation": """import csv
import json
from io import StringIO

rows = [
    {"id": 1, "name": "ada", "score": 10},
    {"id": 2, "name": "linus", "score": 20},
    {"id": 3, "name": "grace", "score": 30},
]

# Row store (CSV/JSON): each record keeps all its fields together.
# Column store (Parquet): each field is a contiguous array.
column_store = {key: [row[key] for row in rows] for key in rows[0]}
print("row store:", rows[1])
print("column store:", column_store)

touched_rows = sum(len(row) for row in rows)
touched_columns = len(column_store["score"])
print("values touched for sum(score): row =", touched_rows, "column =", touched_columns)

buffer = StringIO()
writer = csv.writer(buffer)
writer.writerow(rows[0].keys())
for row in rows:
    writer.writerow(row.values())
csv_text = buffer.getvalue().strip()
json_text = json.dumps(rows, separators=(",", ":"))
print("json bytes:", len(json_text), "csv bytes:", len(csv_text))
print("json:", json_text)

# Schema evolution: a positional reader breaks when a column is inserted.
def old_reader(line):
    return dict(zip(["id", "name", "score"], line.split(",")))


print("old reader, old row:", old_reader("1,ada,10"))
print("old reader, new row:", old_reader("1,ada,active,10"))

# Dictionary encoding: repeated strings become small integers.
categories = ["hardware", "hardware", "software", "hardware"]
dictionary = {value: index for index, value in enumerate(dict.fromkeys(categories))}
print("dictionary:", dictionary)
print("encoded:", [dictionary[value] for value in categories])""",
        "line_notes": [
            "A row store keeps one record contiguous; a column store keeps one field contiguous.",
            "sum(score) touches 9 values in the row layout and 3 in the column layout: that is why columnar scans are cheaper.",
            "csv.writer handles quoting; hand-joining with commas breaks on a field containing a comma.",
            "json.dumps with separators removes whitespace - still 104 bytes because the keys repeat.",
            "The positional reader zips names with split fields: it has no schema, so a new field shifts every later one.",
            "Dictionary encoding replaces repeated strings with integers and keeps the mapping once.",
        ],
        "expected_output": """row store: {'id': 2, 'name': 'linus', 'score': 20}
column store: {'id': [1, 2, 3], 'name': ['ada', 'linus', 'grace'], 'score': [10, 20, 30]}
values touched for sum(score): row = 9 column = 3
json bytes: 104 csv bytes: 47
json: [{"id":1,"name":"ada","score":10},{"id":2,"name":"linus","score":20},{"id":3,"name":"grace","score":30}]
old reader, old row: {'id': '1', 'name': 'ada', 'score': '10'}
old reader, new row: {'id': '1', 'name': 'ada', 'score': 'active'}
dictionary: {'hardware': 0, 'software': 1}
encoded: [0, 0, 1, 0]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly pipeline writes one JSON file per event; storage grows tenfold and the "
            "dashboard times out. Diagnose: measure the file size and the bytes scanned per query, "
            "list the columns the query actually uses, and check the file count (small files are "
            "their own problem). JSON repeats keys per row and offers no column pruning, so the "
            "engine reads everything. Fix: write Parquet partitioned by date for the analytics "
            "copy, compact small files, and keep JSON only for the raw archive if required. Before "
            "switching, test schema evolution - add a nullable field and confirm old readers still "
            "work - and reconcile the row count and a checksum against the JSON source."
        ),
        "followups": [
            {
                "q": "Parquet or CSV for analytics?",
                "a": "Parquet: columnar layout means scanning only the needed columns, better compression, real types and per-column statistics for predicate pushdown. CSV remains the right choice for interchange, small exports and debugging by eye.",
            },
            {
                "q": "Parquet or Avro?",
                "a": "Parquet for batch analytics: columnar, compressed, great for wide tables scanned by a few columns. Avro for streaming and record-at-a-time: row-based, compact, with schema resolution for evolution. Kafka usually speaks Avro or JSON; the lake speaks Parquet.",
            },
            {
                "q": "Why does columnar compress better?",
                "a": "Values of one column share a type and often repeat or cluster - dictionary, run-length and delta encodings exploit that. A row mixes unrelated types and breaks the runs.",
            },
            {
                "q": "What is schema evolution, and which formats support it?",
                "a": "Reading old data with a new schema (or vice versa) without rewriting everything. Avro resolves writer vs reader schema with defaults; Parquet adds fields by name and the reader fills missing ones; CSV has no schema, so adding a column in the middle breaks positional readers.",
            },
            {
                "q": "Why is JSON not the best big-data format?",
                "a": "Every record repeats its keys, there is no column layout so nothing can be pruned, parsing is expensive, and types are weak. It is excellent for APIs and logs, where flexibility matters more than scan efficiency.",
            },
        ],
        "spoken_answer": (
            "A file format is a promise about layout, and the layout decides the cost of a scan. "
            "Row formats - CSV, JSON, Avro - keep each record together, which is right for "
            "streaming and record-at-a-time writes. Columnar formats - Parquet, ORC - keep each "
            "field together, so an analytical query reads only the columns it needs and compresses "
            "far better because similar values sit together. In the lesson, summing one column "
            "touches 9 values in the row layout and only 3 in the column layout, and JSON is 104 "
            "bytes where CSV is 47 because JSON repeats its keys. Formats also differ in schema "
            "handling: Avro resolves schemas for evolution, Parquet adds fields by name, and CSV has "
            "none - a positional reader silently maps a new middle column onto the wrong field. So I "
            "choose by workload: Avro on the stream, Parquet in the lake, JSON at the API, CSV for "
            "exports, and I validate the schema change before shipping it."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py stores several columns as JSON (requirements, eligibility_reasons, options). Why JSON there and Parquet elsewhere?",
                "a": "JSON in a transactional row is flexible, schema-free per record and easy to round-trip through SQLAlchemy - the fields change as extraction evolves. Parquet is for analytical scans of many rows. Different workloads, different formats.",
            },
            {
                "q": "app/demo.py loads its seed data with json.loads from a data file. What is the operational risk of that JSON file?",
                "a": "It is untyped until validated: a missing key or a string where a number belongs fails later, deep in the code. The fix is validating at the boundary (Pydantic or a checked schema) and treating the file as input, not as truth.",
            },
            {
                "q": "app/coach/coding.py writes exercise cases to a JSON file for the sandbox runner and reads the runner's JSON marker back. Why JSON for that hand-off?",
                "a": "It is a small, cross-process, language-agnostic payload with a clear marker; the runner prints structured results and the parent parses them. A binary format would buy nothing at this size.",
            },
            {
                "q": "app/db/base.py and app/coach/models.py store curriculum meta and question options as JSON columns in SQLite. What does SQLite actually store?",
                "a": "Text: JSON is a column type name in the ORM, not a native SQLite type. You keep flexibility but lose per-field indexing and type enforcement - querying inside the JSON is slower than a real column.",
            },
            {
                "q": "The repo keeps data/labs/dummy_handbook.md as Markdown. Why is that a good format for the RAG lab?",
                "a": "It is human-readable, keeps the heading structure that the chunker uses as metadata, and needs no schema. For text ingestion the structure is the value; for tabular analytics Markdown would be the wrong choice.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a row with a missing key and see which layout fails "
            "first. Then add a fourth column at the end of the CSV and check whether the positional "
            "reader still works."
        ),
        "common_errors": [
            "Using JSON for large analytical tables.",
            "Assuming a positional CSV reader survives a schema change.",
            "Comparing compressed with uncompressed sizes.",
            "Ignoring small files when switching to Parquet.",
            "Choosing a codec without measuring CPU and size.",
        ],
        "modifications": [
            "Dictionary-encode the name column too and compare the encoded size.",
            "Write the CSV with a field containing a comma and confirm the quoting round-trips.",
            "Add a nullable field to the rows and update the positional reader to a schema-based one.",
            "Compress the JSON with zlib and compare the byte counts.",
        ],
        "challenge": (
            "Design the storage for an event pipeline: raw JSON archive, Parquet analytics copy, "
            "Avro on the stream. Write down the schema-evolution policy for each and one validation "
            "check that catches a bad file before it reaches a dashboard."
        ),
        "interview": [
            {"q": "Parquet or CSV for a data lake - and why?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evolve a schema without breaking consumers?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is JSON a poor choice for big-data scans?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
