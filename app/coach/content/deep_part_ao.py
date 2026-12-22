"""Deep-topic blueprints, batch AO: backup and recovery, data cleaning,
hypothesis testing, and the dbt, Kafka and Airflow data-engineering topics.

Six full-depth entries in the hand-written format: the mechanism, real
trade-offs, a runnable example with its exact output, a debugging case, five
answered follow-ups, a spoken answer and a project drill grounded in this
repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-backup-recovery": {
        "depth": "full",
        "intro": (
            "In one sentence: a backup is a copy of the data plus a restore procedure you have "
            "actually run - and it is measured by RPO (how much data you can lose) and RTO (how "
            "long you can be down). This lesson shows the mechanism, the trade-offs, working "
            "backup and restore code, a real hang that taught the first rule, and the follow-ups."
        ),
        "what": (
            "Backup and recovery is the discipline of keeping independent copies of a database "
            "and being able to rebuild a working one from them. A logical backup is a sequence of "
            "statements (a dump); a physical backup is a copy of the data files, pages or "
            "snapshot. Full backups capture everything, incremental ones capture what changed "
            "since the last baseline, and continuous write-ahead-log (WAL) archiving makes "
            "point-in-time recovery (PITR) possible: replay logs up to a chosen instant. The "
            "non-negotiable part is the restore path - retention, encryption, offsite copies and "
            "a drill that proves the copy can be turned back into a working database."
        ),
        "why": (
            "Disks fail, but far more often a human commits a DELETE, a migration corrupts a "
            "column, or ransomware encrypts the machine. RAID and replication do not save you "
            "from those: they faithfully copy the mistake. RPO bounds the damage (how far back "
            "you can go), RTO bounds the outage (how fast you can come back), and only a tested "
            "restore proves both. The topic's summary is the whole point: a backup is proven by "
            "a restore you have tested, not by a job that exited zero."
        ),
        "where": [
            "Database operations and disaster recovery",
            "Before a destructive migration or a bulk update",
            "A single-file SQLite app that stores user state in one directory",
            "Compliance and audit retention",
        ],
        "how": [
            "Write down the RPO and RTO first: they decide frequency, storage and budget.",
            "Take a full baseline (physical copy or logical dump) and record its timestamp and checksum.",
            "Archive WAL/redo logs continuously so the baseline plus logs reach any point in time.",
            "Encrypt, compress and copy offsite (the 3-2-1 rule: three copies, two media, one offsite).",
            "Define retention and expiry: keep enough history to cover a slow discovery, not just one night.",
            "Restore into a scratch environment on a schedule - never over the only copy.",
            "Verify: integrity check, row counts, a business invariant and the restored checksum.",
            "Time the drill; that measured time is your real RTO, and the backup age at the restore point is your real RPO.",
        ],
        "tradeoffs": [
            "Full backups are simple to restore but slow and large; incrementals are fast to take but need the whole chain to restore.",
            "Logical dumps are portable across versions but slow to restore; physical copies are exact and fast but tied to the engine and platform.",
            "Frequent backups shrink RPO but cost I/O and storage; WAL archiving shrinks it further at the price of operational complexity.",
            "Encryption protects stolen media but adds a key that can itself be lost - keep the key separate and recoverable.",
            "Hot backups keep the service running but need engine-aware consistency (WAL, snapshot, backup API); a cold copy is simple but needs downtime.",
            "Long retention helps after a slow discovery but grows storage and widens the blast radius if the backup account is compromised.",
            "Snapshots are instant but often depend on the same storage system; an independent copy is slower and safer.",
        ],
        "architecture": [
            "production database -> continuous WAL/redo archive",
            "periodic base backup (physical or logical) -> checksum -> encrypted offsite store",
            "retention policy -> old backups expire, at least one is kept outside the failure domain",
            "restore drill: scratch instance -> restore base + replay logs -> integrity check -> invariant check -> measured RTO",
            "incident: choose a PITR target -> restore to scratch -> verify -> promote, never restore over the live copy first",
        ],
        "worked_example": (
            "The demo holds three applications and backs them up to a second in-memory connection. "
            "A committed DELETE leaves two rows in the live database, but the snapshot still has "
            "three; copying it back restores all three and Globex returns as 'interview'. The last "
            "block is a different guarantee: an uncommitted UPDATE is rolled back by the "
            "connection's transaction handling, while the earlier DELETE - already committed - "
            "is not. RPO in this demo is zero only because the snapshot was taken immediately "
            "before the accident; with a nightly backup it would be up to a day."
        ),
        "skeleton": '''import sqlite3

live = sqlite3.connect(":memory:")
live.execute("CREATE TABLE applications (id INTEGER PRIMARY KEY, company TEXT, status TEXT)")
# TODO: insert rows and commit
# TODO: take a consistent snapshot with live.backup(snapshot)
# TODO: delete a row, commit, and compare the live row count with the snapshot
# TODO: restore from the snapshot and prove the deleted row is back
# TODO: show that a rollback cannot undo an already committed delete
''',
        "implementation": '''import sqlite3

live = sqlite3.connect(":memory:")
live.execute("CREATE TABLE applications (id INTEGER PRIMARY KEY, company TEXT, status TEXT)")
live.executemany(
    "INSERT INTO applications (company, status) VALUES (?, ?)",
    [("Acme", "applied"), ("Globex", "interview"), ("Initech", "offer")],
)

# A consistent snapshot while the live database stays open.
live.commit()  # a pending write transaction would block the backup
snapshot = sqlite3.connect(":memory:")
live.backup(snapshot)
print("snapshot rows:", snapshot.execute("SELECT count(*) FROM applications").fetchone()[0])

# The accident: a bad delete that was committed.
live.execute("DELETE FROM applications WHERE company = 'Globex'")
live.commit()
print("live rows after delete:", live.execute("SELECT count(*) FROM applications").fetchone()[0])

# Restore: copy the snapshot back over the live connection.
snapshot.backup(live)
print("live rows after restore:", live.execute("SELECT count(*) FROM applications").fetchone()[0])
print("Globex:", live.execute("SELECT status FROM applications WHERE company = 'Globex'").fetchone()[0])

# A transaction is not a backup: rollback only works before COMMIT.
try:
    with live:
        live.execute("UPDATE applications SET status = 'rejected'")
        raise RuntimeError("validation failed after the update")
except RuntimeError:
    pass
print("Acme after rollback:", live.execute("SELECT status FROM applications WHERE company = 'Acme'").fetchone()[0])''',
        "line_notes": [
            "The commit before backup is not decoration: an open write transaction on the source makes sqlite3's backup wait for a lock.",
            "live.backup(snapshot) copies the database while live stays open - the online-backup API, not a file copy.",
            "The committed DELETE is the disaster: the live connection has no undo log for it.",
            "snapshot.backup(live) restores in the other direction; the snapshot is independent of the live connection.",
            "The final block shows the limit of transactions: rollback undoes the uncommitted UPDATE, not the committed DELETE.",
        ],
        "expected_output": """snapshot rows: 3
live rows after delete: 2
live rows after restore: 3
Globex: interview
Acme after rollback: applied""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The first version of this lesson hung on live.backup(snapshot) instead of failing. "
            "The live connection still had an uncommitted INSERT transaction, and SQLite's backup "
            "API retries while the source is locked - so it waited forever. Diagnose it by checking "
            "live.in_transaction (True) and by observing that no error is raised, then commit or "
            "back up from a dedicated read connection. Never start by adding a timeout or killing "
            "the process. The second rule matters as much: restore into a scratch database first, "
            "count rows and check an invariant, and only then replace the live copy. A backup whose "
            "restore has never run is a hypothesis, not a recovery plan."
        ),
        "followups": [
            {
                "q": "Why is a replica not a backup?",
                "a": "A replica repeats every write, including a DELETE, a bad migration or corruption - it protects against losing a machine, not against losing data. A backup is an independent point-in-time copy you can restore without touching the replica, ideally with a delay or PITR so a mistake can be undone.",
            },
            {
                "q": "What does point-in-time recovery need?",
                "a": "A base backup plus a continuous archive of WAL/redo logs, and a restore procedure that replays them up to a target timestamp. That is what makes RPO minutes instead of a night: you can stop at 14:32, before the bad migration, not only at last night's dump.",
            },
            {
                "q": "How do you choose RPO and RTO?",
                "a": "From the cost of losing data and of being down. RPO is set by backup and log frequency (nightly dump = up to a day of loss; five-minute WAL archive = minutes). RTO is set by restore speed, which you only know by timing a drill. Then you pay for the gap you cannot tolerate instead of guessing.",
            },
            {
                "q": "How do you verify a backup?",
                "a": "Restore it into a scratch environment on a schedule: run an integrity check (PRAGMA integrity_check for SQLite, checksum verification for a physical copy), compare row counts and a business invariant with the source, and time the restore. An automated restore drill is the only real evidence; a successful backup job proves only that the copy step ran.",
            },
            {
                "q": "Logical dump or physical backup?",
                "a": "A logical dump (SQL text, pg_dump) is portable across versions and readable, but slow to restore and large. A physical copy is exact and fast but tied to the engine version and platform. Many teams keep physical backups plus WAL for recovery and a logical dump for portability and single-table restores.",
            },
        ],
        "spoken_answer": (
            "Backup and recovery starts with two numbers: RPO, how much data I can afford to lose, "
            "and RTO, how long I can be down. Those decide frequency and restore speed. I take a "
            "full baseline, archive WAL continuously for point-in-time recovery, encrypt and copy "
            "offsite with a retention policy. But the backup job succeeding is not evidence: the "
            "evidence is a scheduled restore into a scratch instance, an integrity check, a row "
            "count and a business invariant, and the measured time it took. RAID and replicas are "
            "not backups because they copy the mistake too. In the demo, a committed DELETE is "
            "recovered from a snapshot, while a rollback only saves the uncommitted transaction."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py sets PRAGMA journal_mode=WAL. What does that mean for copying the SQLite file?",
                "a": "In WAL mode recent commits may still live in the -wal file, so copying only the .db can miss them or be inconsistent. Use the backup API (or VACUUM INTO) for a hot copy, or stop the writers and checkpoint first. The same hook sets busy_timeout=30000, which is why a blocked writer waits instead of failing immediately.",
            },
            {
                "q": "tests/conftest.py creates a temp data directory and DATABASE_URL per test session, and drops all tables between tests. Why is that not a backup strategy?",
                "a": "It is a disposable fixture: the data is meant to be lost and the schema is recreated from the models. A backup must preserve data you cannot regenerate, restore into a different environment and have an RPO - none of which a test reset provides.",
            },
            {
                "q": "app/db/base.py keeps MIGRATIONS and COLUMN_MIGRATIONS. What should happen before a destructive migration?",
                "a": "A backup or PITR marker first. Adding a column is reversible, but dropping or narrowing one destroys data that a downgrade script cannot recreate. Migrations run in order at startup, so a failed ALTER can also leave a partially migrated database - restore rather than guess.",
            },
            {
                "q": "scripts/run_daily.ps1 writes a dated console log under the runtime data directory. Is that log a backup?",
                "a": "No - it is an operational trail of what the run did. The durable state is the SQLite database in the same data directory, so losing the disk loses both. The log helps you choose a point in time to restore to, which is exactly why it should also be kept off-machine.",
            },
            {
                "q": "This app stores its state in one SQLite file. What is the simplest honest backup?",
                "a": "A scheduled online backup of the database (backup API or VACUUM INTO), copied off the machine and encrypted, plus a periodic restore into a scratch directory with PRAGMA integrity_check and a row count. Copying just the .db while WAL is enabled is not honest.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then move live.backup(snapshot) to after the DELETE and its "
            "commit. What is the RPO now, and what does the restore prove?"
        ),
        "common_errors": [
            "Equating a successful backup job with a restorable backup",
            "Copying only the main database file while WAL holds recent commits",
            "Testing the restore for the first time during an incident",
            "Keeping the only backup on the same disk or account as the database",
            "Encrypting the backup but losing the key",
            "Treating RAID or a replica as a backup",
        ],
        "modifications": [
            "Take two snapshots at different points and restore each into a new connection; explain which one is the PITR target.",
            "Add a row-count and checksum assertion to the restore before declaring success.",
            "Simulate a failed restore (a corrupt snapshot) and design the fallback path.",
        ],
        "challenge": (
            "Write a restore drill that backs up the database, deliberately corrupts the live "
            "copy, restores it, verifies an integrity check and a business invariant, and prints "
            "the measured RTO."
        ),
        "interview": [
            {"q": "RPO vs RTO - give an example", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you prove a backup is usable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does WAL archiving buy you?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-data-cleaning": {
        "depth": "full",
        "intro": (
            "In one sentence: cleaning is a sequence of explicit, recorded transformations - "
            "normalise, type, canonicalise, deduplicate, treat missing values - so that every "
            "number downstream can be traced back to what changed and why. This lesson shows the "
            "pipeline mechanism, the trade-offs, working code with an audit trail, a real "
            "count-regression debugging case and the follow-ups."
        ),
        "what": (
            "Data cleaning turns raw records into typed, consistent, deduplicated data: trim and "
            "normalise text, parse dates and numbers, map aliases to canonical values, resolve "
            "duplicates on a business key, decide what to do with missing values and validate the "
            "result against expected ranges and category sets. Done properly it is a pipeline that "
            "keeps the raw input, emits an audit of every decision, and can be re-run "
            "deterministically - not a one-off edit of a spreadsheet."
        ),
        "why": (
            "Every analysis inherits the flaws of its input. 'Bangalore', 'BLR' and 'bengaluru' "
            "become three cities, a duplicate inflates a count, a zero-filled salary drags the "
            "mean down, a mis-parsed date moves a record into the wrong month. The authored topic's "
            "rule is to profile before transforming and to document every dropped row or filled "
            "value: without that record the cleaning itself becomes an unmeasured bias that nobody "
            "can review or reverse."
        ),
        "where": [
            "Job listings from many feeds with different formats (this repo)",
            "Survey and form exports with free-text answers",
            "Log and event data before aggregation",
            "ML feature tables where leakage or bad joins ruin a model",
            "The staging layer of a warehouse, before any dashboard reads it",
        ],
        "how": [
            "Profile first: shape, dtypes, distinct values, duplicates, ranges, missingness per column.",
            "Define the business key - what makes two records the same entity - before touching anything.",
            "Normalise text: strip, collapse whitespace, lower-case for matching, keep a display copy.",
            "Parse types explicitly: dates to ISO, numbers to float with failures recorded as missing, not zero.",
            "Canonicalise categories through an alias map; anything unmapped is reported, not silently kept.",
            "Deduplicate on the canonical key with an explicit keep policy (first, latest, coalesce fields).",
            "Treat missing values deliberately: drop with a reason, impute with a method, or keep an 'unknown' category - always with an indicator.",
            "Validate the output (ranges, allowed categories, row counts) and write the audit next to the data.",
        ],
        "tradeoffs": [
            "Dropping incomplete rows is simple but can bias the sample; imputing keeps rows but invents values - an indicator lets both be measured.",
            "Median imputation is robust to skew; mean imputation preserves the mean but not the shape; model-based imputation is better and much harder to explain.",
            "Canonicalising loses the original spelling - keep the raw column so the mapping can be audited.",
            "A loose dedupe key merges different entities; a strict one keeps duplicates. The key is a business decision, not a regex.",
            "Strict schema validation catches drift but fails the pipeline on a new legitimate category; permissive cleaning never fails and quietly poisons dashboards.",
            "Cleaning at ingest is fast for readers but expensive to replay; cleaning at query time keeps raw data but repeats the work.",
            "Automation scales but cannot judge ambiguous records; manual review is accurate but does not scale - route the uncertain rows.",
        ],
        "architecture": [
            "raw immutable table -> profile report (counts, ranges, missingness, duplicates)",
            "transform: text normalisation -> type parsing -> alias canonicalisation -> dedupe on business key -> missing-value policy",
            "audit log: every rule with its hit count and every dropped row with a reason",
            "validation gate: ranges, allowed categories, row-count delta threshold",
            "curated table -> analysis, dashboard or model; raw and audit retained for replay",
        ],
        "worked_example": (
            "Five raw rows contain two duplicates of the same Acme posting, four city spellings "
            "that canonicalise to two cities, two unusable salaries and two non-ISO dates. The "
            "pipeline reports 5 rows in, 3 out; merges the duplicates and keeps the 12.0 salary "
            "found in one copy; imputes the one remaining missing salary with the median of the "
            "known values, 10.0, and marks it imputed; and validates that the city set is exactly "
            "{Bengaluru, Pune}. The audit dict - 4 city fixes, 2 missing salaries, 2 reformatted "
            "dates, 2 merged duplicates - is as much a deliverable as the cleaned rows."
        ),
        "skeleton": '''RAW = [
    {"company": " Acme ", "city": "Bangalore", "salary_lpa": "12", "posted": "2026-01-04"},
    {"company": "Acme", "city": "bengaluru", "salary_lpa": "", "posted": "04/01/2026"},
    {"company": "Acme", "city": "BLR", "salary_lpa": "12.0", "posted": "2026-01-04"},
    {"company": "Globex", "city": "Pune", "salary_lpa": "n/a", "posted": "2026-01-05"},
    {"company": "Initech", "city": " pune ", "salary_lpa": "8", "posted": "05-01-2026"},
]

CITY_ALIASES = {"bangalore": "Bengaluru", "bengaluru": "Bengaluru", "blr": "Bengaluru", "pune": "Pune"}

def parse_date(text):
    # TODO: try several formats, return ISO or None

def clean():
    # TODO: normalise, parse, canonicalise, record audit counts
    # TODO: deduplicate on the business key
    # TODO: impute the missing salary and mark it
    # TODO: validate the output
''',
        "implementation": '''from datetime import datetime

RAW = [
    {"company": " Acme ", "city": "Bangalore", "salary_lpa": "12", "posted": "2026-01-04"},
    {"company": "Acme", "city": "bengaluru", "salary_lpa": "", "posted": "04/01/2026"},
    {"company": "Acme", "city": "BLR", "salary_lpa": "12.0", "posted": "2026-01-04"},
    {"company": "Globex", "city": "Pune", "salary_lpa": "n/a", "posted": "2026-01-05"},
    {"company": "Initech", "city": " pune ", "salary_lpa": "8", "posted": "05-01-2026"},
]

CITY_ALIASES = {"bangalore": "Bengaluru", "bengaluru": "Bengaluru", "blr": "Bengaluru", "pune": "Pune"}
audit = {"city_fixed": 0, "salary_missing": 0, "date_reformatted": 0, "duplicates_merged": 0}


def parse_date(text):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


rows = []
for raw in RAW:
    company = " ".join(raw["company"].split())
    city = CITY_ALIASES.get(raw["city"].strip().lower(), raw["city"].strip().title())
    audit["city_fixed"] += city != raw["city"]
    try:
        salary = float(raw["salary_lpa"])
    except ValueError:
        salary = None
        audit["salary_missing"] += 1
    posted = parse_date(raw["posted"])
    audit["date_reformatted"] += posted != raw["posted"]
    rows.append({"company": company, "city": city, "salary_lpa": salary, "posted": posted})

# Deduplicate on the business key; keep a salary if any copy has one.
merged = {}
for row in rows:
    key = (row["company"].lower(), row["city"], row["posted"])
    if key in merged:
        audit["duplicates_merged"] += 1
        if merged[key]["salary_lpa"] is None:
            merged[key]["salary_lpa"] = row["salary_lpa"]
    else:
        merged[key] = dict(row)

known = sorted(r["salary_lpa"] for r in merged.values() if r["salary_lpa"] is not None)
median = (known[len(known) // 2] if len(known) % 2 else
          (known[len(known) // 2 - 1] + known[len(known) // 2]) / 2)
for row in merged.values():
    row["salary_imputed"] = row["salary_lpa"] is None
    row["salary_lpa"] = row["salary_lpa"] if row["salary_lpa"] is not None else median

print("rows in:", len(RAW), "rows out:", len(merged))
print("audit:", audit)
for row in sorted(merged.values(), key=lambda r: (r["posted"], r["company"])):
    print(row)
print("city values:", sorted({r["city"] for r in merged.values()}))
print("imputed salaries:", sum(r["salary_imputed"] for r in merged.values()), "at", median)''',
        "line_notes": [
            "Profile counters live beside the transformations: the audit is updated by the same rule that changes the data.",
            "Alias lookup happens on the stripped, lower-cased key - the display value stays human-readable.",
            "A parse failure becomes None and is counted; it never becomes 0, which would silently change the mean.",
            "Deduplication runs after canonicalisation, or the same entity survives under two spellings.",
            "The merge keeps the first row but coalesces a missing salary from a duplicate.",
            "Imputation is flagged per row, and the median is computed from known values only.",
            "The final validation asserts the category set - cleaning that is not checked is not finished.",
        ],
        "expected_output": """rows in: 5 rows out: 3
audit: {'city_fixed': 4, 'salary_missing': 2, 'date_reformatted': 2, 'duplicates_merged': 2}
{'company': 'Acme', 'city': 'Bengaluru', 'salary_lpa': 12.0, 'posted': '2026-01-04', 'salary_imputed': False}
{'company': 'Globex', 'city': 'Pune', 'salary_lpa': 10.0, 'posted': '2026-01-05', 'salary_imputed': True}
{'company': 'Initech', 'city': 'Pune', 'salary_lpa': 8.0, 'posted': '2026-01-05', 'salary_imputed': False}
city values: ['Bengaluru', 'Pune']
imputed salaries: 1 at 10.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A daily job count dropped by 40% after a cleaning change. The rows were not removed "
            "by the obvious filter: the dedupe key used raw city text, so 'Bangalore' and 'BLR' "
            "had survived as separate duplicates before the change and were merged after it - the "
            "old count was inflated all along. Diagnose by comparing count(*), count(DISTINCT "
            "key) and the raw rows for a sample key before blaming the new filter, and keep the "
            "pre-cleaning table so both versions can be replayed. The fix is not to loosen the key "
            "back: accept the corrected number, document it, and fix the dashboards that depended "
            "on the inflated one."
        ),
        "followups": [
            {
                "q": "When is dropping rows acceptable?",
                "a": "When a row cannot be used and cannot be repaired: a malformed record with no key, an exact duplicate on the business key, a test or bot row. The rule is that each drop is logged with a reason and a count and the decision is reviewed - never silent. If dropping changes a distribution, report the bias.",
            },
            {
                "q": "Mean or median imputation?",
                "a": "Median for skewed data such as salary or latency, because it is robust to outliers; mean only when the distribution is roughly symmetric and the mean is the quantity you care about. Better than either: an explicit 'unknown' category or a model-based impute, plus a missing indicator so the imputation stays visible in the analysis.",
            },
            {
                "q": "How do you tell missing at random from informative missingness?",
                "a": "Compare the other columns for rows with and without the value - if salary is missing mostly for small companies, it is not random. Check whether the missingness itself predicts the target, and keep the indicator as a feature in a model. MCAR, MAR and MNAR are claims you test, not assumptions you declare.",
            },
            {
                "q": "Why keep an audit log if the cleaned table is correct?",
                "a": "Because 'correct' is a decision, not a fact. The next person must see how many rows were dropped, which values were filled and with what, and be able to re-run or reverse it. The log turns a regression into a diff instead of a mystery.",
            },
            {
                "q": "How would you test a cleaning pipeline?",
                "a": "Fixture rows that exercise each rule: an alias, a duplicate with a missing value in one copy, a bad date, an out-of-range salary. Assert the output rows and the audit counts exactly, assert idempotency (running twice changes nothing), and assert that validation raises on an unexpected category instead of passing silently.",
            },
        ],
        "spoken_answer": (
            "Cleaning is a recorded pipeline, not a one-off edit. I profile first - shape, types, "
            "distinct values, duplicates, missingness - then define the business key. I normalise "
            "text, parse dates and numbers with failures becoming missing rather than zero, map "
            "aliases to canonical categories, deduplicate on the key with an explicit keep policy, "
            "and decide missing values deliberately, always with an indicator. Every rule updates "
            "an audit count, and a validation gate checks ranges and categories before anything "
            "downstream reads the data. The raw table is never overwritten. In the example, five "
            "rows become three with two duplicates merged and one median-imputed salary, and the "
            "audit explains every change."
        ),
        "project_drill": [
            {
                "q": "app/domain/text.py has clean_text and normalize. Why two functions instead of one?",
                "a": "clean_text strips HTML and entities and collapses whitespace while keeping case and line structure - it is for display and extraction. normalize lower-cases and collapses whitespace for matching. Mixing them would either lose the readable text or make matching case-sensitive; the repo keeps the two concerns separate.",
            },
            {
                "q": "app/discovery/base.py canonicalize_url strips tracking parameters and www, forces https, then hash_url hashes the result. Why canonicalise before hashing?",
                "a": "Because the same listing arrives with utm parameters, a trailing slash or an http scheme; hashing the raw URL would store it several times. Canonicalise first, then hash, and the hash becomes a stable identity for dedupe - the same lesson as canonicalising the city before the dedupe key.",
            },
            {
                "q": "app/recruitment/query.py maps 'bangalore' and 'banglore' to 'Bengaluru'. What breaks without that alias map?",
                "a": "A location filter or group-by treats each spelling as a separate city, so counts split and searches miss results. It is exactly the CITY_ALIASES problem in the lesson: canonicalise the category once, keep the original if you need it for display.",
            },
            {
                "q": "app/domain/text.py parse_experience_years ignores 'preferred' clauses and the company's own experience. Why is that a cleaning decision, not just parsing?",
                "a": "Because the raw text mixes required experience, nice-to-have experience and the company's history. Without filtering, a fresher role mentioning '10+ years' about the team would be misclassified as senior - a cleaning error that changes eligibility downstream. The function encodes what counts as the required signal.",
            },
            {
                "q": "app/discovery/service.py has normalize_title and location_key before deduplicating. What failure do they prevent?",
                "a": "The same vacancy from two feeds with a location suffix, punctuation or case differences would otherwise be stored twice. Normalising the title and location into keys makes duplicates collide - and if the key is too aggressive it merges genuinely different roles, which is why dedupe decisions need review.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change ' pune ' to 'Pune' and predict which audit "
            "counter changes before running again - the city is already canonical, so city_fixed "
            "drops by one and nothing else moves."
        ),
        "common_errors": [
            "Filling numeric missing values with zero without a reason",
            "Dropping every row that has a missing value",
            "Deduplicating on raw text instead of the canonical business key",
            "Cleaning in place with no raw copy and no audit trail",
            "Leaving the imputation unflagged",
            "Assuming a date format instead of parsing explicitly and reporting failures",
        ],
        "modifications": [
            "Add a salary range check (0 < salary <= 100) that reports out-of-range rows instead of silently keeping them.",
            "Replace the global median with a per-city median and compare which rows change.",
            "Run the pipeline twice and assert the second run is a no-op (idempotency).",
            "Add an 'unknown' city bucket instead of title-casing unmapped values.",
        ],
        "challenge": (
            "Extend the pipeline with a per-company median, a missingness indicator and a "
            "validation report that fails when more than 20% of rows are dropped - then explain "
            "which decision you would defend to a reviewer."
        ),
        "interview": [
            {"q": "How do you decide whether to drop or impute missing values?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you deduplicate job listings from several feeds?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What would you log in a cleaning pipeline, and why?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-hypothesis": {
        "depth": "full",
        "intro": (
            "In one sentence: a hypothesis test asks how surprising the data would be if nothing "
            "were happening, and a p-value is that surprise - P(data at least this extreme | H0) - "
            "not the probability that H0 is true. This lesson shows the exact mechanism, the "
            "trade-offs, working exact-test code, a multiple-comparisons debugging case and the "
            "follow-ups."
        ),
        "what": (
            "A framework for deciding whether an observed difference is plausibly chance. You "
            "state a null hypothesis H0 (no effect) and an alternative H1, pick a test statistic, "
            "derive or simulate its distribution under H0, and compute the p-value: the probability "
            "of a statistic at least as extreme as the observed one, assuming H0. You compare it "
            "with a pre-set significance level alpha, and you report the effect size and a "
            "confidence interval, because a p-value alone says nothing about magnitude. Power is "
            "the probability of detecting a real effect, and when many metrics are tested the "
            "false-positive rate must be corrected."
        ),
        "why": (
            "Experiments produce differences constantly, and most of them are noise. Without a "
            "decision rule you ship noise; with too many tests you ship false discoveries. The "
            "precision that matters in interviews is the direction of the conditional: a p-value is "
            "P(data | H0), not P(H0 | data). The latter needs a prior and is what people actually "
            "want, which is why a significant result is not 'the effect is 95% likely' and a "
            "non-significant one is not 'no effect'."
        ),
        "where": [
            "A/B testing a product or ranking change",
            "Comparing model variants on an evaluation set",
            "Quality checks: is this batch different from the baseline?",
            "Feature experiments before a launch decision",
        ],
        "how": [
            "State H0, H1 and the metric before looking at the data; decide one- or two-sided from the question, not from the result.",
            "Choose a test: exact/permutation when the null distribution is computable, t-test for means, chi-square for counts.",
            "Set alpha and the power you want in advance; power drives the sample size.",
            "Compute the statistic and its p-value under H0.",
            "Report the effect size and a confidence interval next to the p-value.",
            "Decide: reject H0 or not - and remember failing to reject is not accepting.",
            "Correct for multiple comparisons when you tested several metrics (Bonferroni for strict family-wise control, Benjamini-Hochberg for false discovery rate).",
            "Write down the decision, the test, the number of tests and the interval so it can be audited.",
        ],
        "tradeoffs": [
            "One-sided tests have more power but only if the direction was pre-registered; choosing the side after seeing the data is cheating.",
            "Exact and permutation tests make fewer assumptions but are slower and tied to the design; t-tests are fast and approximate.",
            "A p-value compresses evidence into one number; the CI carries the magnitude and uncertainty that a decision needs.",
            "Strict alpha reduces false positives but lowers power; with small samples you may detect nothing real.",
            "Bonferroni controls the family-wise error rate and is conservative; Benjamini-Hochberg controls the false discovery rate and finds more true effects among many tests.",
            "With a huge n, trivial effects become significant - significance is not importance.",
            "Repeated peeking inflates the false-positive rate; a fixed horizon or sequential correction is required.",
        ],
        "architecture": [
            "question -> H0, H1, metric, alpha, sample size (power) fixed in advance",
            "data -> test statistic -> null distribution (exact, permuted or parametric) -> p-value",
            "decision = p < alpha; always accompanied by effect size and confidence interval",
            "many metrics -> multiplicity correction (Bonferroni or Benjamini-Hochberg) -> reported set",
            "report: estimate, interval, p, tests performed, decision - not just the smallest p",
        ],
        "worked_example": (
            "Two variants with 20 users each: A converts 8 (0.40), B converts 15 (0.75). The exact "
            "one-sided test - how often 22 total conversions would land 15 or more in B's 20 slots "
            "under H0 - gives p = 0.0268; the two-sided version is 0.0536. The absolute lift is "
            "0.35 (87% relative) with a normal-approximation 95% CI of [0.063, 0.637]. So at "
            "alpha=0.05 the one-sided test rejects but the two-sided does not: the direction must "
            "have been decided before the data, not after. With three metrics the Bonferroni "
            "threshold is 0.0167 and even the one-sided result fails - the honest conclusion for "
            "20 users per arm."
        ),
        "skeleton": '''from math import comb

a_conv, a_n = 8, 20
b_conv, b_n = 15, 20

def pmf(k):
    # TODO: P(k of the total conversions land in B) under H0 (hypergeometric)
    ...

# TODO: one-sided p = P(X >= observed)
# TODO: two-sided p = sum of outcomes at most as likely as the observed one
# TODO: effect size, relative lift and a confidence interval
# TODO: correct for three metrics
''',
        "implementation": '''from math import comb, sqrt

a_conv, a_n = 8, 20
b_conv, b_n = 15, 20
total_conv = a_conv + b_conv
total = a_n + b_n


def pmf(k):
    """P(k conversions land in group B) under H0: conversions are spread at random."""
    return comb(total_conv, k) * comb(total - total_conv, b_n - k) / comb(total, b_n)


observed = b_conv
p_one = sum(pmf(k) for k in range(observed, min(b_n, total_conv) + 1))
p_obs = pmf(observed)
support = range(max(0, total_conv - a_n), min(b_n, total_conv) + 1)
p_two = sum(pmf(k) for k in support if pmf(k) <= p_obs + 1e-12)

p_a, p_b = a_conv / a_n, b_conv / b_n
diff = p_b - p_a
se = sqrt(p_a * (1 - p_a) / a_n + p_b * (1 - p_b) / b_n)

print(f"A: {a_conv}/{a_n} = {p_a:.2f}   B: {b_conv}/{b_n} = {p_b:.2f}")
print(f"absolute lift: {diff:.3f}   relative lift: {diff / p_a:.0%}")
print(f"95% CI (normal approx): [{diff - 1.96 * se:.3f}, {diff + 1.96 * se:.3f}]")
print(f"one-sided exact p: {p_one:.4f}")
print(f"two-sided exact p: {p_two:.4f}")
print(f"significant at alpha=0.05: {p_one < 0.05}")
print(f"Bonferroni threshold for 3 metrics: {0.05 / 3:.4f}")
print(f"survives Bonferroni: {p_one < 0.05 / 3}")''',
        "line_notes": [
            "pmf is the null distribution: the total conversions are fixed and spread over the 40 slots at random.",
            "The one-sided p sums the probability of the observed count or anything more extreme in the pre-registered direction.",
            "The two-sided p sums every outcome at most as likely as the observed one - the standard exact definition, not simply 2x the one-sided p.",
            "The CI comes from the observed proportions and their standard errors; it shows the plausible magnitude, which the p-value hides.",
            "The Bonferroni line is the cheapest honest correction: alpha divided by the number of metrics tested.",
        ],
        "expected_output": """A: 8/20 = 0.40   B: 15/20 = 0.75
absolute lift: 0.350   relative lift: 87%
95% CI (normal approx): [0.063, 0.637]
one-sided exact p: 0.0268
two-sided exact p: 0.0536
significant at alpha=0.05: True
Bonferroni threshold for 3 metrics: 0.0167
survives Bonferroni: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team reports 'p = 0.03, ship it' after testing 20 metrics. One significant result at "
            "alpha=0.05 is exactly what chance produces when nothing is real (0.05 * 20 = 1 "
            "expected false positive), so the p-value alone is not the bug - the missing count of "
            "tests is. Diagnose by listing every metric tested, checking whether the analysis was "
            "pre-registered, recomputing with Bonferroni or Benjamini-Hochberg, and looking at the "
            "confidence interval for the winning metric. Also check for peeking: if the team "
            "stopped when the number first crossed 0.05, the nominal alpha is meaningless. Do not "
            "'fix' it by dropping the other 19 metrics after seeing the result."
        ),
        "followups": [
            {
                "q": "What exactly does a p-value mean?",
                "a": "It is the probability of observing data at least as extreme as yours, assuming H0 is true. It is not the probability that H0 is true, nor the probability the result is due to chance - both would require a prior over hypotheses. A small p means the data are unlikely under H0, which may also mean H0 is a bad model or the test assumptions are wrong.",
            },
            {
                "q": "What does a 95% confidence interval mean?",
                "a": "That the procedure which produced the interval covers the true value in 95% of repeated samples - not that this particular interval has a 95% probability of containing the truth. Practically, a CI that excludes zero agrees with a two-sided test at 0.05, and its width shows the precision that the p-value hides.",
            },
            {
                "q": "What is power and how do you increase it?",
                "a": "Power is P(reject H0 | H1 true) = 1 - beta. It grows with the effect size, the sample size, a lower variance or a better test design, and with a higher alpha. A low-power study can miss a real effect, so 'not significant' from n=20 is weak evidence for the null - which is why the 0.35 lift here still fails after correction.",
            },
            {
                "q": "Bonferroni or Benjamini-Hochberg?",
                "a": "Bonferroni (alpha/m) controls the probability of any false positive at all - strict, simple and conservative. Benjamini-Hochberg controls the expected proportion of false positives among the rejected hypotheses (FDR), so it rejects more when many tests are truly non-null. Use Bonferroni when any false claim is costly; use BH for exploratory screens with many metrics.",
            },
            {
                "q": "One-sided or two-sided?",
                "a": "Two-sided unless the direction was part of the question before the data. One-sided has more power but cannot report an unexpected effect in the other direction, and choosing the side after looking is a way to halve your p-value dishonestly. Here the one-sided p is 0.0268 and the two-sided 0.0536 - the choice changes the conclusion.",
            },
        ],
        "spoken_answer": (
            "Hypothesis testing compares an observed effect with what chance would produce. I "
            "state H0 and H1 and the metric in advance, choose a test, set alpha and a target "
            "power that determines the sample size, and compute the p-value as the probability of "
            "data at least this extreme under H0. I always report the effect size and a confidence "
            "interval, because p alone says nothing about magnitude, and I correct for the number "
            "of tests - Bonferroni for strict control, Benjamini-Hochberg for false discovery "
            "rate. Two traps I watch for: p is not the probability that H0 is true, and peeking or "
            "testing 20 metrics turns 0.05 into a false-positive machine."
        ),
        "project_drill": [
            {
                "q": "app/coach/progress.py updates a score with 0.65 * old + 0.35 * new. Is that a significance test?",
                "a": "No - it is an exponentially weighted moving average, a smoothing choice. It decides how fast a recent attempt moves the estimate, not whether an effect is real. Calling it 'confidence' would be a category error: the weights are a product decision, not a p-value.",
            },
            {
                "q": "The same file sets confidence = min(1.0, 0.2 + attempts * 0.12). What does that number actually measure?",
                "a": "It measures evidence volume - how many attempts have been seen - not accuracy or statistical confidence. More attempts always raise it, even if every answer was wrong, which is exactly the distinction between 'more data' and 'better supported'. A real confidence interval would depend on the scores and their variance.",
            },
            {
                "q": "app/coach/evaluation.py scores answers on five dimensions weighted 0.35, 0.20, 0.20, 0.15, 0.10. What does the weighting assume?",
                "a": "That technical correctness matters more than structure, and that the dimensions trade off linearly. The weights sum to 1 so the score stays 0-100, but changing a weight reorders answers - a decision that should be justified, not tuned until the demo looks good. It is an aggregate, not a test: it has no null distribution.",
            },
            {
                "q": "app/coach/coverage.py maps 'Inferential statistics' to math-hypothesis. Why does the repo need that mapping?",
                "a": "Coverage connects a skill named in job requirements to the curriculum topic that teaches it. Without the mapping, a job asking for inferential statistics would show a gap even though the topic exists - the same alias-to-canonical problem as cleaning a city name, applied to curriculum.",
            },
            {
                "q": "app/coach/content/data_science.py includes a ds-p-value question. What is its central claim?",
                "a": "That the p-value is computed assuming H0 and is P(data | H0), not P(H0 | data); a small p is evidence against H0, and significance is not importance. It also points to reporting the confidence interval and the actual difference - the same discipline this lesson's output follows.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change b_conv from 15 to 14 and explain why the exact "
            "p-value jumps from 0.0268 to 0.0555 - one conversion flips the conclusion, which is "
            "the fragility a confidence interval and a larger sample are meant to expose."
        ),
        "common_errors": [
            "Saying p is the probability that the null hypothesis is true",
            "Treating a non-significant result as proof of no effect",
            "Testing many metrics and reporting only the significant one",
            "Choosing one-sided after seeing the direction",
            "Peeking at the data repeatedly and stopping at significance",
            "Reporting p without the effect size or confidence interval",
            "Confusing statistical significance with practical importance",
        ],
        "modifications": [
            "Compute the two-sided exact p by doubling the one-sided value and compare with the sum-over-likely-outcomes definition - explain the difference.",
            "Apply Benjamini-Hochberg to a list of three made-up p-values and compare the rejected set with Bonferroni.",
            "Change the sample sizes to 200 per group with the same proportions and watch the p-value fall - what does that say about n vs effect?",
            "Replace the normal-approximation CI with a Wilson interval for each proportion and compare.",
        ],
        "challenge": (
            "Design an A/B test for a ranking change: state the metric, H0/H1, the minimum effect "
            "you care about, the sample size for 80% power, and the correction you will apply when "
            "you also check latency and revenue - then explain what you would report if only one of "
            "the three is significant."
        ),
        "interview": [
            {"q": "You test 20 metrics; one is significant. What now?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain a p-value without saying 'probability the null is true'.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide the sample size of an experiment?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-dbt": {
        "depth": "full",
        "intro": (
            "In one sentence: dbt turns SQL SELECT statements into versioned, dependency-ordered, "
            "tested models - ref() builds the DAG, materialisations decide view/table/incremental, "
            "and tests are part of the model, not an afterthought. This lesson shows the "
            "mechanism, the trade-offs, a runnable mini-project, an incremental late-data "
            "debugging case and the follow-ups."
        ),
        "what": (
            "dbt is a transformation framework for the warehouse: each model is a SELECT statement "
            "in a file, materialised as a view, a table or an incremental table. ref('other_model') "
            "declares a dependency, so dbt knows the DAG and the correct build order. Tests "
            "(unique, not_null, relationships, accepted_values) assert properties of the result and "
            "fail the run. Incremental models process only new or changed rows, which requires a "
            "correct unique key and a plan for late-arriving data. Docs and lineage are generated "
            "from the project itself."
        ),
        "why": (
            "Most warehouse work is transformation, not ingestion, and hand-written SQL in a scheduler "
            "has no dependency graph, no tests and no lineage. dbt gives transformations the same "
            "engineering discipline as application code: version control, review, a DAG instead of "
            "implicit ordering, assertions that run before consumers see bad data, and one place "
            "that defines what 'customer revenue' means. It is not an ingestion orchestrator - the "
            "authored topic's misconception - it is the T in ELT."
        ),
        "where": [
            "Staging -> intermediate -> mart layers in a warehouse",
            "Metric definitions shared by dashboards and ML features",
            "Backfilling a corrected transformation across history",
            "Testing uniqueness and referential integrity before a BI release",
        ],
        "how": [
            "Declare sources (raw tables) with freshness and tests.",
            "Staging models: rename, cast, deduplicate, one row per source entity.",
            "Intermediate models: joins and business logic, each with a single clear purpose.",
            "Mart models: wide tables and aggregates consumed by BI or ML.",
            "Use ref() everywhere so the DAG is explicit; dbt run builds in dependency order.",
            "Add tests to every model: unique key, not_null, relationships, accepted_values.",
            "For incremental models choose a unique key and a merge/delete+insert strategy; handle late data.",
            "Document models and columns; the lineage comes from the ref graph.",
        ],
        "tradeoffs": [
            "A view is always fresh but re-runs the query on every read; a table is fast to read but stale until the next run.",
            "Incremental models save scan time but add state: wrong key or late data double counts, and a full refresh is sometimes the only honest fix.",
            "Finer-grained models are reusable but more of them; one big mart is simple but couples every consumer.",
            "Tests catch bad data but slow the run; too many tests and nobody waits, too few and the dashboard breaks first.",
            "Materialising everything as tables costs storage; views push cost to query time.",
            "dbt owns transformation ordering, not scheduling or ingestion - an orchestrator is still needed around it.",
        ],
        "architecture": [
            "raw sources -> staging (clean, typed, deduplicated) -> intermediate (joins, logic) -> marts (aggregates, wide tables)",
            "ref() edges form the DAG; dbt run executes in topological order",
            "tests run against each materialisation; a failure blocks downstream consumers",
            "incremental model: unique key + filter on new/changed rows + merge; late data needs a lookback or a full refresh",
            "docs and lineage generated from the project metadata",
        ],
        "worked_example": (
            "raw_orders has five rows but only four distinct orders: order 3 appears twice, and "
            "one customer is spelled 'asha '. The staging model DISTINCTs and trims, so the unique "
            "test on order_id passes and dim_customers is two rows. The incremental mart starts "
            "with Asha 2 orders / 170 and Bilal 2 / 280. A late order for Asha arrives; because the "
            "mart merges on the customer key - delete the affected keys, insert fresh aggregates - "
            "Asha becomes 3 / 200 and there is still exactly one row per customer. An append-only "
            "mart would have kept both the stale and the new Asha row and double counted her."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript("""
    CREATE TABLE raw_orders (order_id INTEGER, customer TEXT, amount REAL, updated_at TEXT);
    INSERT INTO raw_orders VALUES (1, 'Asha', 120.0, '2026-01-01');
""")

MODELS = {
    "stg_orders": ("view", "SELECT ... FROM raw_orders"),
    "int_orders": ("table", "SELECT ... FROM stg_orders"),
    "dim_customers": ("table", "SELECT ... FROM int_orders GROUP BY customer"),
}

# TODO: materialise models in dependency order
# TODO: run unique, not_null and relationships tests
# TODO: build an incremental mart keyed by customer
# TODO: add a late-arriving order and merge only the affected key
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE raw_orders (order_id INTEGER, customer TEXT, amount REAL, updated_at TEXT);
    INSERT INTO raw_orders VALUES
        (1, 'Asha', 120.0, '2026-01-01'),
        (2, 'Bilal', 80.0, '2026-01-01'),
        (3, 'asha ', 50.0, '2026-01-02'),
        (3, 'asha ', 50.0, '2026-01-02'),
        (4, 'Bilal', 200.0, '2026-01-03');
    """
)

MODELS = {
    "stg_orders": ("view", """
        SELECT DISTINCT order_id, lower(trim(customer)) AS customer, amount, updated_at
        FROM raw_orders
    """),
    "int_orders": ("table", """
        SELECT order_id, customer, amount, amount >= 100 AS is_large, updated_at
        FROM stg_orders
    """),
    "dim_customers": ("table", """
        SELECT customer, count(*) AS orders, round(sum(amount), 2) AS revenue
        FROM int_orders GROUP BY customer
    """),
}


def run_models():
    for name, (kind, sql) in MODELS.items():
        conn.execute(f"DROP {kind.upper()} IF EXISTS {name}")
        conn.execute(f"CREATE {kind.upper()} {name} AS {sql}")


def test_unique(model, column):
    rows = conn.execute(
        f"SELECT {column}, count(*) FROM {model} GROUP BY {column} HAVING count(*) > 1"
    ).fetchall()
    return "PASS" if not rows else f"FAIL {rows}"


def test_not_null(model, column):
    (bad,) = conn.execute(f"SELECT count(*) FROM {model} WHERE {column} IS NULL").fetchone()
    return "PASS" if bad == 0 else f"FAIL {bad} nulls"


def test_relationships(child, column, parent, parent_key):
    (bad,) = conn.execute(
        f"SELECT count(*) FROM {child} c LEFT JOIN {parent} p ON c.{column} = p.{parent_key} "
        f"WHERE p.{parent_key} IS NULL"
    ).fetchone()
    return "PASS" if bad == 0 else f"FAIL {bad} orphans"


run_models()
print("model order:", list(MODELS))
print("unique stg_orders.order_id:", test_unique("stg_orders", "order_id"))
print("not_null stg_orders.customer:", test_not_null("stg_orders", "customer"))
print("relationships int_orders->dim_customers:", test_relationships(
    "int_orders", "customer", "dim_customers", "customer"))
print("dim_customers:", conn.execute("SELECT * FROM dim_customers ORDER BY customer").fetchall())

conn.execute("CREATE TABLE mart_customer_totals (customer TEXT PRIMARY KEY, orders INTEGER, revenue REAL)")


def incremental_mart(changed):
    # Merge on the unique key: delete the affected keys, then insert fresh aggregates.
    conn.executemany("DELETE FROM mart_customer_totals WHERE customer = ?", [(c,) for c in changed])
    rows = conn.execute(
        "SELECT customer, count(*), round(sum(amount), 2) FROM int_orders "
        f"WHERE customer IN ({','.join('?' * len(changed))}) GROUP BY customer",
        list(changed),
    ).fetchall()
    conn.executemany("INSERT INTO mart_customer_totals VALUES (?, ?, ?)", rows)


incremental_mart(["asha", "bilal"])
print("first incremental run:", conn.execute(
    "SELECT * FROM mart_customer_totals ORDER BY customer").fetchall())

# A late-arriving order for Asha: rebuild only her row.
conn.execute("INSERT INTO raw_orders VALUES (5, 'Asha', 30.0, '2026-01-04')")
run_models()
incremental_mart(["asha"])
print("after late row:", conn.execute(
    "SELECT * FROM mart_customer_totals ORDER BY customer").fetchall())
print("one row per customer:", conn.execute(
    "SELECT count(*) = count(DISTINCT customer) FROM mart_customer_totals").fetchone()[0])''',
        "line_notes": [
            "MODELS is the project: each entry is a SELECT plus its materialisation, and dict order is the dependency order in this mini version.",
            "Staging trims and lower-cases the customer and DISTINCTs the duplicate order before anything downstream sees it.",
            "Tests are functions over the materialised relations - the same assertions dbt runs as schema tests.",
            "The relationships test is a LEFT JOIN looking for orphans; it catches a customer that never reached the dimension.",
            "The incremental mart merges on the unique key instead of appending, which is what makes a rerun safe.",
            "The final assertion - count(*) equals count(DISTINCT customer) - is the invariant an append-only model breaks.",
        ],
        "expected_output": """model order: ['stg_orders', 'int_orders', 'dim_customers']
unique stg_orders.order_id: PASS
not_null stg_orders.customer: PASS
relationships int_orders->dim_customers: PASS
dim_customers: [('asha', 2, 170.0), ('bilal', 2, 280.0)]
first incremental run: [('asha', 2, 170.0), ('bilal', 2, 280.0)]
after late row: [('asha', 3, 200.0), ('bilal', 2, 280.0)]
one row per customer: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A revenue dashboard shows Asha twice after a backfill. The incremental model appended "
            "the recomputed row instead of replacing it, so the stale aggregate and the new one "
            "both exist. Diagnose with three queries: count(*) per customer in the mart (should be "
            "1), the same count in the source model, and a join between them showing the duplicate "
            "keys and their different amounts. Check the unique test - if it is missing, that is "
            "the root cause as much as the append. Fix by merging on the unique key (or configuring "
            "dbt's unique_key with the right incremental strategy), add a unique test, and run a "
            "full refresh once to rebuild the corrupted table. Then rerun twice to prove "
            "idempotency."
        ),
        "followups": [
            {
                "q": "When do you use a view, a table or an incremental model?",
                "a": "A view for cheap, always-fresh logic and light staging; a table for expensive transformations read many times; incremental for large fact tables where reprocessing everything is too slow. The cost is freshness vs read speed vs complexity - and an incremental model needs a correct unique key and late-data handling before it is trustworthy.",
            },
            {
                "q": "How does ref() build the DAG?",
                "a": "ref('model') both resolves the correct relation name (schema/database per environment) and records an edge from the current model to the referenced one. dbt collects the edges into a DAG and executes in topological order; it also enables lineage, selective runs (dbt run -s +model) and cycles detection. Hard-coded table names would lose all of that.",
            },
            {
                "q": "Which tests would you require on a mart?",
                "a": "Uniqueness and not-null on the grain key, relationships to each dimension, accepted_values for categorical fields, and a row-count/range check. Plus source freshness on raw inputs. Tests should encode the business invariants - one row per customer per day, revenue non-negative - not just column types.",
            },
            {
                "q": "How do you handle late-arriving data in an incremental model?",
                "a": "Use a merge on the unique key rather than an append, and a lookback window on the timestamp instead of strictly greater than the last max (a row can arrive with an older timestamp). For dimensions, rebuild the affected keys; for facts, deduplicate by event id. When the latency is unbounded, a periodic full refresh is the honest fallback.",
            },
            {
                "q": "Is dbt an orchestrator for ingestion?",
                "a": "No. dbt transforms data already in the warehouse; it does not extract from APIs or schedule itself (dbt Cloud scheduler or an external orchestrator does). The common misconception is treating dbt as the whole pipeline - ingestion, orchestration and transformation are separate concerns, and dbt owns the last one.",
            },
        ],
        "spoken_answer": (
            "dbt is the transformation layer of ELT: every model is a SELECT, ref() declares "
            "dependencies so dbt builds a DAG and materialises in order as a view, table or "
            "incremental model. That gives version control, lineage and tests - unique, not_null, "
            "relationships, accepted_values - that fail the build before a dashboard sees bad data. "
            "The hard parts are incremental models: they need a correct unique key and a plan for "
            "late-arriving rows, or a rerun double counts. In my demo, staging deduplicates orders, "
            "the dimension aggregates them, and the incremental mart merges on the customer key so "
            "a late order updates Asha to three orders instead of duplicating her. dbt is not an "
            "ingestion orchestrator; it is the T in ELT."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py applies MIGRATIONS in order and adds columns from COLUMN_MIGRATIONS. How is that different from dbt models?",
                "a": "Migrations are imperative DDL that change the schema's shape; dbt models are declarative SELECTs that recompute data inside an existing schema. Both need ordering and both can leave a half-applied state (a failed ALTER versus a failed model mid-DAG), which is why both are versioned and re-runnable.",
            },
            {
                "q": "app/db/models.py defines the SQLAlchemy models and init_db calls Base.metadata.create_all. What is the dbt equivalent of that role?",
                "a": "Sources and models: models.py defines the storage contract once, like dbt sources declare raw tables and models define the derived relations on top. In both cases one definition is the source of truth, and everything downstream references it instead of re-declaring table names.",
            },
            {
                "q": "app/coach/gaps.py counts required and preferred skills with Counter over requirements loaded from three columns. How would that look as dbt?",
                "a": "A staging model over discovered_jobs exposing the requirements JSON, an intermediate model that unnests each skill, and a mart that counts required vs preferred per skill with GROUP BY. The Counter logic would become SQL aggregation with tests on the grain - the same computation, but with lineage and assertions instead of a hand-rolled loop.",
            },
            {
                "q": "tests/conftest.py drops and recreates the schema for every test. What does that imply for incremental logic?",
                "a": "That tests always start from empty, so they never exercise the incremental path - a rerun over existing state is exactly where double counting appears. An incremental model needs an explicit test that runs it twice and asserts the row counts and the unique key, not just a fresh-build test.",
            },
            {
                "q": "init_db is idempotent: it skips migration versions already in schema_migrations and uses CREATE TABLE IF NOT EXISTS. How is that the same principle as an incremental dbt model?",
                "a": "Both are designed to be re-run safely: state records what has been applied, and the second run is a no-op instead of a duplicate. The failure mode is the same too - if the recorded state and the real state disagree, the rerun silently skips work, which is why a full refresh and a restore drill exist as escape hatches.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then insert another duplicate of order 3 into raw_orders "
            "without the DISTINCT in staging and watch the unique test fail - fix it in staging, "
            "not in the test."
        ),
        "common_errors": [
            "Appending to an incremental model instead of merging on a unique key",
            "Skipping the unique test on the grain of a mart",
            "Hard-coding table names instead of ref()",
            "Treating dbt as an ingestion orchestrator",
            "Assuming a late row always has a newer timestamp",
            "Testing only a fresh build and never a rerun",
        ],
        "modifications": [
            "Add an accepted_values test for a status column and a relationships test to your own model.",
            "Run the incremental mart twice with no new data and prove it is a no-op.",
            "Add a lookback window to the late-data filter and explain when it is not enough.",
            "Change dim_customers to a view and compare the cost of reading it repeatedly.",
        ],
        "challenge": (
            "Model this repo's discovered jobs in dbt: a staging model that deduplicates by "
            "url_hash, an intermediate model that resolves eligibility verdicts, and a mart per "
            "company with tests on the grain - then explain which model should be incremental and "
            "which unique key you would use."
        ),
        "interview": [
            {"q": "How does dbt build a DAG, and why does it matter?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep an incremental model correct with late data?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Which tests would you put on a revenue mart?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-kafka": {
        "depth": "full",
        "intro": (
            "In one sentence: Kafka is a partitioned, replicated append-only log - producers append "
            "records in order per partition, consumers read at their own offsets, and the "
            "partition key decides which order you get. This lesson shows the mechanism, the "
            "trade-offs, a runnable partition-and-offset simulation, a duplicate-processing "
            "debugging case and the follow-ups."
        ),
        "what": (
            "A distributed event log: each topic is split into partitions, each partition is an "
            "ordered, immutable sequence of records identified by an offset. Producers choose a "
            "partition (usually hash(key) % partitions) and append; brokers replicate each "
            "partition; consumers in a group are assigned partitions and track their committed "
            "offsets. Retention is time or size based, so old records expire but replay from any "
            "committed offset is possible. Ordering is guaranteed within a partition, never "
            "across the whole topic."
        ),
        "why": (
            "It decouples producers from consumers: a producer does not wait for a slow downstream, "
            "a consumer can be restarted or replayed, and the log buffers a spike instead of dropping "
            "events. Keying by entity puts all events for that entity in one partition, which is how "
            "per-key ordering survives parallelism. The delivery default is at-least-once - a "
            "consumer can process a record and crash before committing - so exactly-once effects "
            "need transactions or, more usually, an idempotent consumer."
        ),
        "where": [
            "Clickstream and product analytics ingestion",
            "Job or application status events feeding a dashboard",
            "Change data capture from a database into a warehouse",
            "Notification fan-out and audit trails",
            "Rebuilding a read model by replaying history",
        ],
        "how": [
            "A producer serialises the event and picks a partition from the key.",
            "The broker appends it at the next offset and replicates it to followers.",
            "The consumer group coordinator assigns partitions so each is owned by exactly one consumer.",
            "Each consumer polls, processes, and commits the offset it has finished.",
            "A crash before the commit means redelivery - at-least-once.",
            "An idempotent consumer deduplicates by event id or upserts by key, so redelivery is harmless.",
            "Replay is just resetting an offset (or a new consumer group with no committed offset).",
            "Retention eventually deletes old segments; replay is bounded by what is still on disk.",
        ],
        "tradeoffs": [
            "At-least-once is simple and default; exactly-once needs transactions or idempotent writes and more complexity.",
            "More partitions give more parallelism but also more files, longer rebalances and no ordering across them.",
            "A strong key preserves per-entity order but can create a hot partition if one key dominates.",
            "Longer retention enables replay and late consumers but costs disk; short retention forces faster consumers.",
            "Synchronous acks are safer but slower; asynchronous produce risks losing buffered events.",
            "Small batches reduce latency but hurt throughput; large batches do the reverse.",
            "More consumers than partitions leaves consumers idle - partition count is the upper bound on parallelism.",
        ],
        "architecture": [
            "producers -> topic (N partitions, each replicated) -> brokers with segment files and offsets",
            "consumer groups -> coordinator assigns partitions -> each consumer commits offsets",
            "downstream sinks (database, warehouse, alerting) must be idempotent or transactional",
            "retention policy deletes old segments; replay resets offsets within what is retained",
        ],
        "worked_example": (
            "Six events are produced into three partitions. All three job-1 events hash to "
            "partition 1 at offsets 0, 1 and 2, so their order is guaranteed; job-2 lands in "
            "partition 0 and job-3 in partition 2. Consumer-a owns partitions 0 and 1 and processes "
            "four records, then 'crashes' before committing. The replay returns the same four "
            "records, but the idempotent sink has already seen those (partition, offset) ids, so "
            "it adds zero new rows. Committing after processing is what makes the redelivery "
            "safe rather than a double charge."
        ),
        "skeleton": '''from collections import defaultdict
import hashlib

PARTITIONS = 3

class Broker:
    def __init__(self):
        self.log = defaultdict(list)

    def produce(self, key, value):
        # TODO: partition = hash(key) % PARTITIONS
        # TODO: append (offset, key, value) and return partition, offset
        ...

# TODO: produce several events and print each partition's log
# TODO: simulate a consumer group with committed offsets
# TODO: process a batch, "crash" before commit, replay, and deduplicate
''',
        "implementation": '''from collections import defaultdict
import hashlib

PARTITIONS = 3


class Broker:
    def __init__(self):
        self.log = defaultdict(list)

    def produce(self, key, value):
        partition = int(hashlib.sha256(key.encode()).hexdigest(), 16) % PARTITIONS
        offset = len(self.log[partition])
        self.log[partition].append((offset, key, value))
        return partition, offset


broker = Broker()
for key, value in [
    ("job-1", "created"), ("job-2", "created"), ("job-1", "scored"),
    ("job-3", "created"), ("job-1", "applied"), ("job-2", "scored"),
]:
    partition, offset = broker.produce(key, value)
    print(f"produced {key}:{value} -> partition {partition} offset {offset}")

for partition in range(PARTITIONS):
    print(f"partition {partition}:", broker.log[partition])

# One consumer group: each partition belongs to exactly one consumer.
assignment = {"consumer-a": [0, 1], "consumer-b": [2]}
committed = {partition: 0 for partition in range(PARTITIONS)}
seen = set()
sink = []


def poll(consumer, limit):
    records = []
    for partition in assignment[consumer]:
        start = committed[partition]
        records.extend((partition, *record) for record in broker.log[partition][start:start + limit])
    return records


def process(records):
    for partition, offset, key, value in records:
        if (partition, offset) in seen:      # idempotent consumer
            continue
        seen.add((partition, offset))
        sink.append((key, value))


def commit(records):
    for partition, offset, key, value in records:
        committed[partition] = max(committed[partition], offset + 1)


batch = poll("consumer-a", 2)
process(batch)
print("crashed after processing, before commit:", batch)

new_rows_before = len(sink)
process(batch)                            # redelivery of the same records
print("redelivered", len(batch), "records; new sink rows:", len(sink) - new_rows_before)
commit(batch)
print("committed offsets:", committed)
print("sink:", sink)
print("job-1 order preserved:", [
    (partition, offset, value)
    for partition in range(PARTITIONS)
    for offset, key, value in broker.log[partition] if key == "job-1"
])''',
        "line_notes": [
            "The partition is a deterministic function of the key - that is why every job-1 event lands together.",
            "Offsets are per partition and assigned by the broker, not by the producer.",
            "The consumer group assignment maps each partition to exactly one consumer.",
            "poll() slices the log from the committed offset - replay is just reading again.",
            "process() deduplicates on (partition, offset); a real sink would use an event id or an upsert.",
            "commit() records progress only after processing, which is the at-least-once contract.",
            "The job-1 line proves per-key ordering across partitions.",
        ],
        "expected_output": """produced job-1:created -> partition 1 offset 0
produced job-2:created -> partition 0 offset 0
produced job-1:scored -> partition 1 offset 1
produced job-3:created -> partition 2 offset 0
produced job-1:applied -> partition 1 offset 2
produced job-2:scored -> partition 0 offset 1
partition 0: [(0, 'job-2', 'created'), (1, 'job-2', 'scored')]
partition 1: [(0, 'job-1', 'created'), (1, 'job-1', 'scored'), (2, 'job-1', 'applied')]
partition 2: [(0, 'job-3', 'created')]
crashed after processing, before commit: [(0, 0, 'job-2', 'created'), (0, 1, 'job-2', 'scored'), (1, 0, 'job-1', 'created'), (1, 1, 'job-1', 'scored')]
redelivered 4 records; new sink rows: 0
committed offsets: {0: 2, 1: 2, 2: 0}
sink: [('job-2', 'created'), ('job-2', 'scored'), ('job-1', 'created'), ('job-1', 'scored')]
job-1 order preserved: [(1, 0, 'created'), (1, 1, 'scored'), (1, 2, 'applied')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A payment consumer charges some customers twice after a deploy. The log shows the "
            "same records processed twice and no error: the consumer committed offsets after a "
            "batch but the side effect happened per record before the commit, so a crash mid-batch "
            "replayed the first half. Diagnose by correlating the sink's event ids with the "
            "partition/offset log, and by checking whether commits happen before or after the "
            "effect. Fix in this order: make the sink idempotent on an event id (or an upsert on "
            "the business key), commit only after the effect, and add a duplicate-count metric. "
            "Never fix it by disabling retries or by committing earlier - that trades duplicates "
            "for lost events."
        ),
        "followups": [
            {
                "q": "Why is ordering only per partition?",
                "a": "Because partitions are the unit of parallelism and replication, and there is no global sequence across them. Order is preserved inside a partition by the append-only offset. If you need all events for an entity in order, key by that entity; if you need global order, you are limited to one partition - which caps throughput.",
            },
            {
                "q": "At-least-once or exactly-once?",
                "a": "At-least-once is the default: commit after processing, accept duplicates, make the consumer idempotent. Exactly-once needs either Kafka transactions spanning the consume and the produce (and a transactional sink) or idempotent writes with a dedupe key. Most systems choose at-least-once plus idempotency because it is simpler and survives external side effects better.",
            },
            {
                "q": "What happens when a consumer dies?",
                "a": "The group coordinator notices the missing heartbeat and rebalances: its partitions move to other consumers in the group, which resume from the last committed offsets. Uncommitted work is redelivered. That is why processing must be idempotent and why a long rebalance can pause the whole group.",
            },
            {
                "q": "How does replay work?",
                "a": "Reset the consumer group's offsets (or start a new group with no committed offsets) and read again from the earliest retained record. The log is immutable, so replay is safe for the source - but the sink will see the events again, so it must deduplicate or the replay must target a fresh sink.",
            },
            {
                "q": "Why key by entity?",
                "a": "To get per-entity ordering and locality: all events for job-1 go to one partition in order, and one consumer handles them sequentially. The cost is skew - a hot key can overload one partition while others idle - so the key should be high-cardinality enough to spread load.",
            },
        ],
        "spoken_answer": (
            "Kafka is a partitioned, replicated log. Producers append records, the key chooses the "
            "partition, and each record gets an offset inside it - so order is guaranteed per "
            "partition, not globally. Consumers belong to a group; the coordinator assigns each "
            "partition to one consumer, and consumers commit offsets. The default contract is "
            "at-least-once: if a consumer crashes after processing and before committing, the "
            "records come back. So the real design work is the sink - deduplicate on an event id "
            "or upsert on a business key - or use transactions for exactly-once. Retention bounds "
            "replay, and keying by entity is what preserves the ordering you actually need."
        ),
        "project_drill": [
            {
                "q": "app/notifications/telegram.py remembers sent keys in a state file, keeping only the last 300. How is that a Kafka concept?",
                "a": "It is an idempotent consumer: a retried notification checks already_sent(key) and is dropped instead of being sent twice. The bounded last-300 list is offset retention - old keys expire, so very old duplicates could slip through, exactly like a consumer that resets past the retained log.",
            },
            {
                "q": "app/api/routes.py guards the daily run with a threading.Lock and a running flag. What does that protect, and where does it stop working?",
                "a": "It stops two concurrent runs in one process. A threading.Lock is per process, so with several server processes each has its own flag - the same coordination problem a consumer group solves with a broker-side coordinator. It is a single-consumer assumption, not a distributed lock.",
            },
            {
                "q": "app/discovery/service.py deduplicates listings before persisting them. Which side of the Kafka contract is that?",
                "a": "Consumer-side idempotency: the delivery may be at-least-once, but the database write is guarded by a canonical key so a repeated fetch does not create a second row. It is the same dedupe-by-event-id idea as the lesson's seen set, implemented as a unique key instead of a Python set.",
            },
            {
                "q": "app/db/base.py configures SQLite with WAL and a busy timeout. Why does that limit how much a Kafka-style partition count would help this app?",
                "a": "SQLite serialises writers - WAL lets readers continue while one writer works, but there is still one writer at a time. Adding partitions or consumers does not add write parallelism; it just queues more writers against the same lock. The database, not the partition count, is the bottleneck.",
            },
            {
                "q": "scripts/run_daily.ps1 is dry-run unless -Live is passed. How does that relate to event processing?",
                "a": "At-least-once delivery means a side effect can happen twice; a dry-run default is the human equivalent of an idempotency guard for irreversible actions. The pipeline can process the same event repeatedly, but the live submission - like the sink in the lesson - is only allowed when explicitly authorised.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then move commit(batch) before process(batch) and simulate "
            "the crash again: the records are never redelivered, so the sink silently loses them. "
            "Explain which failure (duplicate or loss) you would rather debug."
        ),
        "common_errors": [
            "Assuming Kafka guarantees global ordering",
            "Committing offsets before the side effect is durable",
            "Non-idempotent consumers under at-least-once delivery",
            "Choosing a low-cardinality key and creating a hot partition",
            "Expecting more consumers than partitions to help",
            "Replaying into a sink that cannot deduplicate",
            "Treating retention as infinite and planning replay months later",
        ],
        "modifications": [
            "Add a second consumer group starting from offset 0 and show that replay does not touch the first group's progress.",
            "Change PARTITIONS to 4 and note which keys move - order is preserved per partition, not across the change.",
            "Add a poison-pill event and a dead-letter list instead of crashing the consumer.",
            "Commit per record instead of per batch and compare duplicate exposure.",
        ],
        "challenge": (
            "Design the event pipeline for job status changes in this repo: choose the key and "
            "partition count, define the event id, decide at-least-once versus exactly-once, and "
            "explain how a dashboard read model is rebuilt by replay without double counting."
        ),
        "interview": [
            {"q": "How does Kafka guarantee ordering?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "At-least-once vs exactly-once - what do you actually implement?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What happens on a consumer rebalance?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-airflow": {
        "depth": "full",
        "intro": (
            "In one sentence: Airflow is a scheduler for a DAG of tasks - it decides what should "
            "run and when, tracks state in a metadata database, and hands execution to workers; it "
            "is not the compute engine. This lesson shows the mechanism, the trade-offs, a "
            "runnable mini-scheduler, a backfill double-load debugging case and the follow-ups."
        ),
        "what": (
            "A workflow orchestrator. A DAG is a set of tasks with dependencies and a schedule; the "
            "scheduler creates a DagRun per logical date, turns tasks into TaskInstances in "
            "dependency order, and applies retries, timeouts and backfills. Operators wrap the real "
            "work (a Python function, a shell command, a warehouse query). Executors run tasks on "
            "workers, and the metadata database records every state transition so the UI can show "
            "what ran, failed or is queued. XCom carries small metadata between tasks, not data."
        ),
        "why": (
            "Cron runs a script; it does not know dependencies, does not retry intelligently, cannot "
            "show why yesterday failed, and cannot backfill a month without duplicating or missing "
            "data. Airflow gives explicit dependencies, per-task retries and logs, scheduled and "
            "manual triggers, and backfills as first-class runs. The price is that tasks must be "
            "idempotent - because retries and backfills will run them more than once - and that the "
            "scheduler is a control plane, not a place to do heavy compute."
        ),
        "where": [
            "Daily ingestion and transformation pipelines",
            "ML training and batch scoring",
            "Scheduled reports and notifications",
            "Backfilling a corrected metric across history",
            "A Windows desktop analogue: Task Scheduler plus a daily PowerShell runner (this repo)",
        ],
        "how": [
            "Define the DAG: tasks, dependencies, schedule, retries, catchup policy.",
            "Keep each task small and idempotent: same logical date, same result, no duplicates.",
            "The scheduler creates a DagRun for each logical date and queues tasks whose dependencies succeeded.",
            "An executor runs them on workers; failures are retried according to the policy.",
            "A failed task blocks downstream tasks for that run; other runs continue.",
            "Backfill creates runs for past dates - the same DAG, replayed over history.",
            "Sensors wait for external conditions; avoid long-blocking tasks that hold a worker slot.",
            "Use XCom for small metadata (a path, a count), never for the data itself.",
        ],
        "tradeoffs": [
            "Airflow brings dependencies, retries, logs and backfills but is heavy operationally; cron/Task Scheduler is one line but blind.",
            "Retries mask transient failures but can hide a deterministic bug and repeat non-idempotent side effects.",
            "Catchup fills history but can flood the scheduler after a pause; turning it off silently skips dates.",
            "More workers increase throughput but the scheduler and metadata database become the bottleneck.",
            "Dynamic DAGs generated at parse time are convenient but hide dependencies from the UI and slow parsing.",
            "XCom is convenient and tempts people to pass DataFrames through the metadata DB - use object storage instead.",
            "Small tasks give granular retries but add scheduling overhead; big tasks are efficient but retry everything.",
        ],
        "architecture": [
            "DAG files -> scheduler parses them -> metadata database (DagRuns, TaskInstances, states)",
            "executor -> workers run task code -> logs and state written back to the metadata DB",
            "triggers: schedule interval, manual run, backfill over a date range",
            "external systems are the actual compute and storage; Airflow only coordinates them",
        ],
        "worked_example": (
            "The mini-scheduler orders extract -> clean -> score -> notify. On 2026-01-01 score "
            "fails once with a model timeout and succeeds on attempt 2; notify then runs. The same "
            "happens for 2026-01-02. Each successful run loads three keyed rows, so the warehouse "
            "has six. Rerunning 2026-01-01 succeeds on the first attempt (the failure was charged to "
            "that date's attempt counter) and the warehouse still has six rows: the load is keyed "
            "by (date, job), so a rerun overwrites instead of appending. That idempotency is what "
            "makes retries and backfills safe."
        ),
        "skeleton": '''DAG = {
    "extract": [],
    "clean": ["extract"],
    "score": ["clean"],
    "notify": ["score"],
}

# TODO: topological order from the dependencies
# TODO: run each task with retries and log every attempt
# TODO: a task that fails once and then succeeds
# TODO: idempotent load keyed by (logical_date, job_id)
# TODO: backfill two dates and rerun one; prove the row count does not grow
''',
        "implementation": '''from collections import deque

DAG = {
    "extract": [],
    "clean": ["extract"],
    "score": ["clean"],
    "notify": ["score"],
}


def topological_order(dag):
    indegree = {task: len(deps) for task, deps in dag.items()}
    children = {task: [] for task in dag}
    for task, deps in dag.items():
        for dep in deps:
            children[dep].append(task)
    ready = deque(sorted(task for task, degree in indegree.items() if degree == 0))
    order = []
    while ready:
        task = ready.popleft()
        order.append(task)
        for child in sorted(children[task]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
    if len(order) != len(dag):
        raise ValueError("cycle in DAG")
    return order


attempts = {}


def run_task(task, logical_date):
    attempts[(task, logical_date)] = attempts.get((task, logical_date), 0) + 1
    if task == "score" and attempts[(task, logical_date)] == 1:
        raise RuntimeError("model timeout")
    return f"{task} ok"


WAREHOUSE = {}


def load(logical_date):
    # Idempotent: keyed by (date, job), so a rerun overwrites instead of appending.
    for job_id in range(1, 4):
        WAREHOUSE[(logical_date, job_id)] = f"scored-{logical_date}"


def run_dag(logical_date, retries=1):
    for task in topological_order(DAG):
        for attempt in range(retries + 1):
            try:
                run_task(task, logical_date)
            except RuntimeError as error:
                print(f"{logical_date} {task} failed (attempt {attempt + 1}): {error}")
                continue
            print(f"{logical_date} {task} ok (attempt {attempt + 1})")
            break
        else:
            print(f"{logical_date} {task} exhausted retries; downstream skipped")
            return "failed"
    load(logical_date)
    return "success"


print("order:", topological_order(DAG))
print("run 2026-01-01:", run_dag("2026-01-01"))
print("run 2026-01-02:", run_dag("2026-01-02"))
print("warehouse rows:", len(WAREHOUSE))
print("rerun 2026-01-01:", run_dag("2026-01-01"))
print("warehouse rows after rerun:", len(WAREHOUSE))''',
        "line_notes": [
            "Kahn's algorithm is the scheduler's dependency logic: a task is ready when its in-degree reaches zero.",
            "The cycle check matters: a DAG with a cycle would silently never run some tasks.",
            "Attempts are keyed by (task, logical date), so one date's retry does not consume another's.",
            "A failed task returns early - downstream tasks are skipped, which is the DAG contract.",
            "load() keys rows by (date, job): the rerun overwrites and the row count stays 6.",
            "The final count is the whole lesson: retries and reruns are safe only because the load is idempotent.",
        ],
        "expected_output": """order: ['extract', 'clean', 'score', 'notify']
2026-01-01 extract ok (attempt 1)
2026-01-01 clean ok (attempt 1)
2026-01-01 score failed (attempt 1): model timeout
2026-01-01 score ok (attempt 2)
2026-01-01 notify ok (attempt 1)
run 2026-01-01: success
2026-01-02 extract ok (attempt 1)
2026-01-02 clean ok (attempt 1)
2026-01-02 score failed (attempt 1): model timeout
2026-01-02 score ok (attempt 2)
2026-01-02 notify ok (attempt 1)
run 2026-01-02: success
warehouse rows: 6
2026-01-01 extract ok (attempt 1)
2026-01-01 clean ok (attempt 1)
2026-01-01 score ok (attempt 1)
2026-01-01 notify ok (attempt 1)
rerun 2026-01-01: success
warehouse rows after rerun: 6""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A backfill of the last 30 days doubles the row count in a daily table. The DAG is "
            "fine: the load task appends, and backfill re-ran dates that had already loaded. "
            "Diagnose by grouping the table by logical date and comparing with the expected one "
            "batch per date - the duplicated dates identify the rerun - and check the task logs for "
            "the same run id appearing twice. Fix the load to upsert on (logical_date, key) or to "
            "delete the date's partition before inserting, add a row-count assertion to the task, "
            "and only then re-run the backfill. A second failure to check for: a task that "
            "'succeeds' while writing nothing because it swallowed an exception - logs say success, "
            "the table says otherwise."
        ),
        "followups": [
            {
                "q": "Why Airflow instead of cron or Task Scheduler?",
                "a": "Cron runs a command on a schedule with no notion of dependencies, retries, history or backfills. Airflow models the DAG explicitly, retries individual tasks, records every run in a metadata database, shows failures in a UI and can replay a date range. If you have one script and no dependencies, cron is the better tool - Airflow earns its weight with many interdependent tasks.",
            },
            {
                "q": "What is a logical date, and why is it not the run time?",
                "a": "The logical date is the data interval the run represents (say, 2026-01-01), while the run time is when it executes (say, 02:00 on 2026-01-02). Separating them makes backfills meaningful: replaying 2026-01-01 uses the same logical date and therefore the same partition key, regardless of when it actually runs.",
            },
            {
                "q": "Why must tasks be idempotent?",
                "a": "Because the scheduler will run them more than once: retries after a failure, backfills, reruns after a code fix, and tasks killed mid-write. An idempotent task keyed by logical date produces the same state whether it runs once or five times. Without that, at-least-once execution turns into duplicated data - the exact bug in the debugging case.",
            },
            {
                "q": "What is XCom for, and what should never go through it?",
                "a": "XCom passes small metadata between tasks - a file path, a row count, a model id - through the metadata database. Large payloads (DataFrames, files) bloat the database and slow the scheduler; put the data in object storage and pass the path. It is also not a durable message queue.",
            },
            {
                "q": "How do retries and backfills interact?",
                "a": "A retry re-runs one failed task in the same DagRun; a backfill creates new DagRuns for past logical dates. Both multiply executions of your code, so both demand idempotency. Retries should be bounded and paired with alerting; a backfill should target a known date range and verify row counts per date afterwards.",
            },
        ],
        "spoken_answer": (
            "Airflow is an orchestrator, not a compute engine: a DAG declares tasks and their "
            "dependencies, the scheduler creates runs per logical date, the executor runs tasks on "
            "workers, and the metadata database records every state. It gives retries, logs, "
            "manual triggers and backfills that cron cannot. The two design rules are that tasks "
            "must be idempotent - because retries and backfills run them again - and that the "
            "logical date, not the wall clock, keys the data. XCom carries metadata only. In this "
            "repo the equivalent is Task Scheduler running run_daily.ps1, which logs a dated file "
            "and propagates the exit code; the pipeline itself must still be idempotent."
        ),
        "project_drill": [
            {
                "q": "scripts/install_schedule.ps1 registers a daily Task Scheduler trigger, optionally repeating every N hours, with StartWhenAvailable. Which Airflow concepts does that cover?",
                "a": "The scheduler and its schedule interval: a trigger decides when a run is due, and StartWhenAvailable is catchup - the missed run happens after the machine wakes. It is only the control plane; the script that does the work is separate, exactly like Airflow's scheduler versus its workers.",
            },
            {
                "q": "scripts/run_daily.ps1 calls app.cli run-daily, writes a dated console log and exits with the pipeline's code. Why does the exit code matter more than the log?",
                "a": "Because the scheduler records the exit code as success or failure and can retry or alert on it; a log is only read by a human. The dated log is the forensic trail, but a task that logs an error and exits 0 is reported as success - the classic swallowed-exception bug.",
            },
            {
                "q": "app/api/routes.py trigger_run checks is_running() and takes _run_lock before starting a background run. What does that mirror in Airflow?",
                "a": "Run-level concurrency control: do not start a second run of the same workflow while one is active. It is a per-process lock, so it coordinates threads in one server, not multiple processes - Airflow's equivalent is a database-backed max_active_runs, which works across workers.",
            },
            {
                "q": "app/cli.py exposes run-daily and scripts/run_daily.ps1 wraps it with parameters. What is the Airflow analogue of that split?",
                "a": "The DAG definition versus the task code: the DAG says what runs and with which parameters, while the callable does the work and can be tested on its own. Keeping the pipeline in a CLI means you can run it by hand, exactly as an Airflow task should be runnable outside the scheduler.",
            },
            {
                "q": "app/server.py runs the web server in a daemon thread. How does that relate to the orchestration model?",
                "a": "It shows the control plane and the serving path are separate concerns in one process. In Airflow they are separate services (scheduler, webserver, workers). The lesson is the same: a batch run must not depend on the UI staying up, and the UI must not be blocked by the batch - which is why the run is a background task, not a request handler.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then make score fail on every attempt (raise always) and "
            "observe which tasks are skipped and what run_dag returns; finally change load() to "
            "append tuples to a list and rerun a date twice to reproduce the duplicate rows."
        ),
        "common_errors": [
            "Non-idempotent tasks that duplicate data on retry or backfill",
            "Doing heavy compute inside the scheduler or holding worker slots with long tasks",
            "Passing large payloads through XCom",
            "Keying data by wall-clock time instead of the logical date",
            "Generating dynamic DAGs that hide dependencies",
            "Turning catchup off and silently skipping dates",
            "Treating a green task as proof it wrote the data - no row-count assertion"
        ],
        "modifications": [
            "Add a retry delay concept (a backoff table) without actually sleeping, and explain where the scheduler would wait.",
            "Add a third date and a per-date failure; show that other DagRuns still succeed",
            "Add a sensor-like task that waits for a flag file, with a timeout",
            "Replace the in-memory warehouse with a sqlite table and an upsert",
        ],
        "challenge": (
            "Design the production DAG for this repo: discover -> verify -> score -> prepare -> "
            "notify, with retries by error class, an idempotent load keyed by run date, a max active "
            "runs of one, and a backfill plan - then state exactly which task you would make "
            "non-retryable and why."
        ),
        "interview": [
            {"q": "How do you make a backfill safe?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between the scheduler and the executor?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is idempotency the core requirement of a task?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
