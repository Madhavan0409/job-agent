"""Deep interview blueprints, batch J.

Six hand-written topics: GROUP BY, NULL semantics, descriptive statistics,
Bayes' theorem, idempotency and slowly changing dimensions.
``deep_topics`` imports this module and merges ``DEEP_BLUEPRINTS`` into its
registry, so this file imports nothing from the app and can be verified on
its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-group-by": {
        "depth": "full",
        "intro": (
            "In one sentence: GROUP BY turns many rows into one row per group, and every "
            "aggregate is computed inside a group - so the first question is always what a "
            "group is and which rows reached it. This topic covers the logical order of a "
            "query, the three COUNTs, the NULL rules that change averages, working SQL, a real "
            "denominator bug and the follow-ups."
        ),
        "what": (
            "GROUP BY partitions rows by the grouping expressions and computes each aggregate "
            "once per partition. WHERE filters rows before grouping; HAVING filters groups "
            "after aggregation. COUNT(*) counts rows, COUNT(column) counts non-NULL values, "
            "COUNT(DISTINCT column) counts distinct non-NULL values. AVG ignores NULLs, so its "
            "denominator is the non-NULL count, not the row count."
        ),
        "why": (
            "Most analytics answers are per-group: applications per status, average score per "
            "track, revenue per region. Getting the grain wrong silently changes every number "
            "downstream, and the NULL rules mean two queries that look equivalent return "
            "different counts. Understanding the logical order explains why an aggregate in "
            "WHERE fails while the same aggregate in HAVING works."
        ),
        "where": [
            "Per-status dashboard counters",
            "Average score per topic or track",
            "Revenue per region and month",
            "Data-quality checks: row count vs non-null count per column",
        ],
        "how": [
            "Define the group first: one row per region, per status, per day - say it out loud before writing SQL.",
            "Logical order: FROM, WHERE, GROUP BY, aggregates, HAVING, SELECT, ORDER BY. Every rule below follows from it.",
            "Every selected column must be an aggregate or a grouping expression. SQLite lets a bare column through, most engines reject it, and the value would be arbitrary anyway.",
            "COUNT(*) counts rows in the group; COUNT(col) counts non-NULL values; COUNT(DISTINCT col) counts distinct non-NULL values.",
            "SUM and AVG ignore NULLs: AVG = SUM(col) / COUNT(col), not SUM(col) / COUNT(*).",
            "WHERE cannot see aggregates because grouping has not happened yet; HAVING runs after grouping and can.",
            "GROUP BY several columns creates one group per combination - the grain is the tuple.",
            "A group with no rows simply does not appear; after a LEFT JOIN each left row still forms a group, which is why outer join + GROUP BY gives one row per left entity.",
        ],
        "tradeoffs": [
            "Aggregate in SQL vs in Python: SQL returns less data and can use indexes, but is harder to unit test; Python is easier to inspect but loads every row.",
            "COUNT(*) vs COUNT(col): the first counts rows, the second measures completeness - choosing the wrong one hides missing data.",
            "AVG ignoring NULLs vs COALESCE to zero: excluding answers 'average of known values', zeroing answers 'total divided by all rows'. Both are legitimate, but they answer different questions.",
            "One wide GROUP BY vs several small queries: one query is consistent and scans once; small queries are reusable and cacheable.",
            "HAVING vs a subquery: HAVING is one pass and readable; a subquery can be reused and sometimes optimises better.",
            "Grouping by a unique id vs by name: id is stable, name may collide or change.",
        ],
        "architecture": [
            "row source (table or join) -> WHERE filter -> groups formed by the GROUP BY key -> aggregates per group -> HAVING filter -> SELECT expressions -> ORDER BY",
            "aggregate state per group: COUNT, SUM, MIN/MAX, or AVG as (sum, count)",
            "result grain = distinct grouping-key combinations; verify with GROUP BY key HAVING COUNT(*) > 1",
        ],
        "worked_example": (
            "The sales table has north with rows 100, 50 and NULL. COUNT(*) is 3 but "
            "COUNT(amount) is 2, so SUM is 150 and AVG is 75.0 (150/2), not 50.0 (150/3). "
            "South has two priced rows: sum 100, average 50. East has one row with a NULL "
            "amount: COUNT(*) is 1, COUNT(amount) is 0, SUM and AVG are NULL - an aggregate "
            "over no values is NULL, not 0. HAVING SUM(amount) > 120 keeps only north. "
            "WHERE amount > 60 keeps one row each in north and south and drops east entirely; "
            "HAVING SUM(amount) > 60 keeps the whole north and south groups with counts 3 and 2. "
            "The final query puts SUM in WHERE and is rejected before it can run."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE sales (region TEXT, product TEXT, amount REAL);
    INSERT INTO sales VALUES
        ('north', 'widget', 100.0), ('north', 'gadget', 50.0),
        ('south', 'widget', 80.0);
    """
)
# TODO: per region, print COUNT(*), COUNT(amount), SUM(amount), AVG(amount)
# TODO: add HAVING SUM(amount) > 120
# TODO: compare WHERE amount > 60 with HAVING SUM(amount) > 60
# TODO: try WHERE SUM(amount) > 100 and read the error
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE sales (region TEXT, product TEXT, amount REAL);
    INSERT INTO sales VALUES
        ('north', 'widget', 100.0),
        ('north', 'gadget', 50.0),
        ('north', 'widget', NULL),
        ('south', 'widget', 80.0),
        ('south', 'widget', 20.0),
        ('east',  'gadget', NULL);
    """
)

print("per region:")
for row in conn.execute(
    """
    SELECT region,
           COUNT(*)                AS rows,
           COUNT(amount)           AS priced,
           SUM(amount)             AS total,
           ROUND(AVG(amount), 2)    AS avg,
           COUNT(DISTINCT product) AS products
    FROM sales
    GROUP BY region
    ORDER BY region
    """
):
    print(" ", row)

print("having total > 120:")
for row in conn.execute(
    "SELECT region, SUM(amount) FROM sales GROUP BY region HAVING SUM(amount) > 120 ORDER BY region"
):
    print(" ", row)

print("where amount > 60:")
for row in conn.execute(
    "SELECT region, COUNT(*), SUM(amount) FROM sales WHERE amount > 60 GROUP BY region ORDER BY region"
):
    print(" ", row)

print("having amount > 60:")
for row in conn.execute(
    "SELECT region, COUNT(*), SUM(amount) FROM sales GROUP BY region HAVING SUM(amount) > 60 ORDER BY region"
):
    print(" ", row)

try:
    conn.execute("SELECT region FROM sales WHERE SUM(amount) > 100")
except sqlite3.OperationalError:
    print("aggregate in where: rejected with OperationalError")''',
        "line_notes": [
            "COUNT(*) counts every row in the group, including north's NULL amount; COUNT(amount) skips it, which is how the pair exposes missing data.",
            "AVG(amount) is 75.0 for north, not 50.0: the NULL row is excluded from the denominator, so the average is over two values.",
            "East still appears as a group with COUNT(*)=1, but SUM and AVG are NULL - an aggregate over no values returns NULL, not 0.",
            "WHERE filters rows before grouping, so east disappears and north keeps only its 100 row; HAVING filters whole groups, so north keeps all three rows in its count.",
            "SUM() in WHERE is rejected with OperationalError: the aggregate does not exist yet when WHERE runs.",
        ],
        "expected_output": """per region:
  ('east', 1, 0, None, None, 1)
  ('north', 3, 2, 150.0, 75.0, 2)
  ('south', 2, 2, 100.0, 50.0, 1)
having total > 120:
  ('north', 150.0)
where amount > 60:
  ('north', 1, 100.0)
  ('south', 1, 80.0)
having amount > 60:
  ('north', 3, 150.0)
  ('south', 2, 100.0)
aggregate in where: rejected with OperationalError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard reports average order value 50 for the north region, but the team "
            "expects about 75. The report computes SUM(amount) / COUNT(*) by hand, so the row "
            "with a NULL amount sits in the denominator. Diagnose before editing: run "
            "SELECT COUNT(*), COUNT(amount), SUM(amount), AVG(amount) ... GROUP BY region and "
            "compare - COUNT(*) greater than COUNT(amount) means missing values are inflating "
            "the divisor. Then decide what missing means: let AVG ignore it, COALESCE it to 0 "
            "if missing really means zero, or filter amount IS NOT NULL if the row should not "
            "be in the population. Do not silently switch to the median; that changes the "
            "question. Finally add a test with a NULL row so the two definitions stay pinned."
        ),
        "followups": [
            {
                "q": "Why does AVG differ from SUM(amount) / COUNT(*)?",
                "a": "AVG divides by COUNT(amount), which skips NULLs; COUNT(*) includes them. With missing values the denominators differ, so the averages differ. Decide what missing means before choosing which one to report.",
            },
            {
                "q": "Can I select a column that is not in GROUP BY?",
                "a": "Only if it is functionally dependent on the group in an engine that allows it (PostgreSQL accepts a primary key of the grouped table), or if you accept an arbitrary value - SQLite returns one row's value, most engines reject the query. If you need the column, aggregate it explicitly with MIN/MAX or add it to GROUP BY.",
            },
            {
                "q": "WHERE vs HAVING - how do you choose?",
                "a": "Filter individual rows in WHERE (it runs before grouping and can use indexes), filter groups in HAVING (it runs after aggregation). A predicate that only mentions row columns belongs in WHERE; one that mentions an aggregate must be HAVING.",
            },
            {
                "q": "How do you count distinct users per day who did an event?",
                "a": "COUNT(DISTINCT user_id) per day. For several event types, one grouped query with conditional aggregates - SUM(CASE WHEN kind = 'click' THEN 1 ELSE 0 END) - beats several scans. For exact distinct counts at huge scale, HyperLogLog is the usual approximate trade-off.",
            },
            {
                "q": "What does GROUP BY do with a NULL group key?",
                "a": "NULLs form one group together: grouping treats NULL as equal to NULL even though `=` does not. All rows with a missing region aggregate into a single NULL group, which is often a data-quality signal to surface rather than hide.",
            },
        ],
        "spoken_answer": (
            "GROUP BY collapses rows into groups and computes aggregates per group. The "
            "logical order is FROM, WHERE, GROUP BY, aggregates, HAVING, SELECT, ORDER BY, and "
            "that order explains the rules: WHERE filters rows before grouping so it cannot use "
            "an aggregate, HAVING filters groups after. COUNT(*) counts rows, COUNT(col) counts "
            "non-null values, COUNT(DISTINCT col) counts distinct non-null values, and AVG "
            "divides by the non-null count - so a NULL amount changes the average without "
            "raising an error. I always check the grain first and verify it with a HAVING "
            "COUNT(*) guard, because a wrong grain silently changes every downstream number."
        ),
        "project_drill": [
            {
                "q": "app/tracking/service.py builds by_status with one grouped query. Why group in SQL instead of loading applications and counting in Python?",
                "a": "One aggregate query returns a single row per status, and the dashboard derives submitted_total and applications_total from that dict. Loading every application row would move the same work into Python and grow with the table. Grouping is exactly what the database is good at.",
            },
            {
                "q": "In dashboard_stats, why use by_status.get('submitted', 0) instead of by_status['submitted']?",
                "a": "A status with no rows never appears in the GROUP BY result - absence is the zero. The default makes that explicit; indexing would raise KeyError exactly when the pipeline has no submitted applications yet.",
            },
            {
                "q": "app/coach/progress.py track_progress groups by track after an outer join. Why is func.count(KnowledgeScore.id) used for scored instead of func.count()?",
                "a": "After the outer join every topic produces a row, but topics with no score have NULL in the KnowledgeScore columns. COUNT(*) would count topics; COUNT(KnowledgeScore.id) counts only matched scores, which is the real denominator behind coverage_pct.",
            },
            {
                "q": "track_progress wraps the average in float(avg or 0.0). What is the aggregate returning for an unscored track?",
                "a": "AVG over zero non-NULL values returns NULL, not 0. The `or 0.0` chooses an explicit display policy for that NULL, and coverage_pct next to it shows nothing was scored, so the zero is not mistaken for a real low score.",
            },
            {
                "q": "app/api/routes.py counts with func.distinct(DiscoveredJob.id) after outer-joining scores. Why distinct?",
                "a": "The count feeds pagination. If the join can match more than one score row per job, a plain COUNT(*) inflates the total and the page count. COUNT(DISTINCT id) counts jobs. The score join is filtered to one score_version today, but distinct keeps the count correct if that assumption ever changes.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a second east row with amount 10 and "
            "predict COUNT(*), COUNT(amount), SUM and AVG for east before re-running. Finally "
            "remove the ORDER BY and explain why the result order is not guaranteed."
        ),
        "common_errors": [
            "Using COUNT(column) when you mean 'how many rows'",
            "Putting an aggregate in WHERE",
            "Assuming AVG divides by the row count",
            "Selecting a non-grouped column and trusting the value",
        ],
        "modifications": [
            "Replace AVG(amount) with SUM(amount) * 1.0 / COUNT(*) and explain the new number.",
            "Add a priced-only filter (amount IS NOT NULL) and compare every column.",
            "Group by region and product and check the grain with a HAVING COUNT(*) > 1 guard.",
        ],
        "challenge": (
            "Write one query that returns, per region: rows, priced rows, total, average of "
            "priced rows and the share of rows that are priced - then explain which of those "
            "numbers changes if a NULL amount is later filled with 0."
        ),
        "interview": [
            {"q": "COUNT(*) vs COUNT(col) vs COUNT(DISTINCT col) - when does each change the answer?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can't you use an aggregate in WHERE, and what do you do instead?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do NULLs affect SUM and AVG, and how would you report it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-null-semantics": {
        "depth": "full",
        "intro": (
            "In one sentence: NULL means unknown, so SQL compares with three-valued logic and "
            "WHERE keeps only TRUE - which is why `= NULL` finds nothing, averages change "
            "denominator, and NOT IN can return zero rows. This topic shows the rules, working "
            "SQL, the anti-join bug and the follow-ups."
        ),
        "what": (
            "NULL is the marker for 'no value': unknown, missing or not applicable. A comparison "
            "with NULL is UNKNOWN, not TRUE or FALSE. IS NULL and IS NOT NULL are the only "
            "reliable tests. Arithmetic with NULL is NULL. Aggregates skip NULLs. NOT IN over a "
            "list containing NULL is UNKNOWN for every non-matching row."
        ),
        "why": (
            "A missing salary is not zero, and an unscheduled interview date is not today. If "
            "NULL is treated as a value, averages change denominator, filters silently drop "
            "rows, and anti-joins return nothing. Most of these bugs raise no error at all - "
            "they just produce a wrong number that looks plausible."
        ),
        "where": [
            "Average salary where some salaries are undisclosed",
            "Interview dates that are not scheduled yet",
            "Optional foreign keys and outer joins",
            "Anti-joins: jobs without an application",
            "JSON fields that may be absent",
        ],
        "how": [
            "Think of every predicate as TRUE, FALSE or UNKNOWN; WHERE and HAVING keep only TRUE.",
            "`= NULL` is never TRUE - use IS NULL / IS NOT NULL.",
            "AND/OR follow Kleene logic: UNKNOWN OR TRUE = TRUE, UNKNOWN AND FALSE = FALSE, UNKNOWN AND TRUE = UNKNOWN.",
            "Aggregates skip NULLs: SUM/AVG/MIN/MAX over only NULLs return NULL; COUNT(col) counts non-NULLs; COUNT(*) counts rows.",
            "NOT IN (subquery containing NULL) is UNKNOWN for every non-matching row - use NOT EXISTS, which is a per-row existence test.",
            "COALESCE supplies a fallback, but choosing 0 vs 'unknown' is a business decision, not a SQL detail.",
            "In an outer join, unmatched right-side columns are NULL - so a WHERE on them turns the outer join into an inner one unless you test IS NULL or move the predicate to ON.",
        ],
        "tradeoffs": [
            "COALESCE to 0 keeps every row and makes sums complete, but hides missingness and drags averages down.",
            "Excluding NULLs keeps the average honest about known values but changes the population being described.",
            "NOT EXISTS is NULL-safe and usually optimises well; NOT IN reads shorter but has the NULL trap.",
            "A NOT NULL column with a default prevents missing data but forces a decision at write time; a nullable column is honest but pushes the decision to every reader.",
            "Empty string vs NULL: '' is a known empty value, NULL is unknown - conflating them makes counts lie.",
            "COALESCE in a WHERE clause can disable an index on that column; an IS NULL OR predicate may still use it.",
        ],
        "architecture": [
            "value layer: NULL means unknown or not applicable, never zero",
            "predicate layer: three-valued logic (TRUE, FALSE, UNKNOWN) -> WHERE keeps TRUE",
            "aggregate layer: COUNT(*) rows, COUNT(col) non-null, SUM/AVG ignore NULL",
            "reporting layer: explicit policy (exclude, zero-fill, bucket as unknown) documented next to the metric",
        ],
        "worked_example": (
            "Staff: ada and grace have no manager, linus reports to ada. `manager = NULL` returns "
            "no rows; `manager IS NULL` returns ada and grace. COUNT(*) is 3 but "
            "COUNT(manager) is 1. Salaries 100000, 200000, NULL: AVG is 150000 over the two known "
            "values, while AVG(COALESCE(salary, 0)) is 100000 over three rows. The blocked table "
            "holds 'ada' and NULL: `name NOT IN (SELECT name FROM blocked)` returns 0 rows "
            "because every comparison is at best UNKNOWN, but NOT EXISTS returns linus and "
            "grace (2 rows). Finally `NULL = NULL` is NULL and `100 + NULL` is NULL."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    "CREATE TABLE staff (id INTEGER PRIMARY KEY, name TEXT, manager TEXT);"
    "INSERT INTO staff VALUES (1, 'ada', NULL), (2, 'linus', 'ada');"
)
# TODO: compare WHERE manager = NULL with WHERE manager IS NULL
# TODO: print COUNT(*) and COUNT(manager)
# TODO: add salaries including NULL and compare AVG with AVG(COALESCE(...))
# TODO: build a NOT IN vs NOT EXISTS example where the subquery contains a NULL
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE staff (id INTEGER PRIMARY KEY, name TEXT, manager TEXT);
    INSERT INTO staff VALUES (1, 'ada', NULL), (2, 'linus', 'ada'), (3, 'grace', NULL);
    CREATE TABLE blocked (name TEXT);
    INSERT INTO blocked VALUES ('ada'), (NULL);
    CREATE TABLE jobs (title TEXT, salary REAL);
    INSERT INTO jobs VALUES ('analyst', 100000), ('engineer', 200000), ('intern', NULL);
    """
)

one = lambda sql: conn.execute(sql).fetchone()

print("NULL = NULL:", one("SELECT NULL = NULL")[0])
print("100 + NULL:", one("SELECT 100 + NULL")[0])
print("manager = NULL:", conn.execute("SELECT name FROM staff WHERE manager = NULL").fetchall())
print("manager IS NULL:", [r[0] for r in conn.execute("SELECT name FROM staff WHERE manager IS NULL")])
print("counts (rows, with manager):", one("SELECT COUNT(*), COUNT(manager) FROM staff"))
print("avg salary:", one("SELECT ROUND(AVG(salary), 2) FROM jobs")[0])
print("avg coalesced:", one("SELECT ROUND(AVG(COALESCE(salary, 0)), 2) FROM jobs")[0])
print("not in:", one("SELECT COUNT(*) FROM staff WHERE name NOT IN (SELECT name FROM blocked)")[0])
print(
    "not exists:",
    one(
        "SELECT COUNT(*) FROM staff AS s "
        "WHERE NOT EXISTS (SELECT 1 FROM blocked AS b WHERE b.name = s.name)"
    )[0],
)
print("coalesce:", conn.execute("SELECT name, COALESCE(manager, 'none') FROM staff ORDER BY id").fetchall())''',
        "line_notes": [
            "`NULL = NULL` prints None: even NULL compared with itself is UNKNOWN, which is why `= NULL` can never select anything.",
            "`100 + NULL` is NULL - arithmetic propagates unknown rather than treating it as zero.",
            "COUNT(*) is 3 but COUNT(manager) is 1: the aggregate pair is the cheapest missingness check you have.",
            "AVG(salary) is 150000 over two known values; COALESCE to zero gives 100000 over three rows. Both are correct - for different questions.",
            "NOT IN returns 0 because the NULL in blocked makes every non-match UNKNOWN; NOT EXISTS asks per row and returns 2.",
        ],
        "expected_output": """NULL = NULL: None
100 + NULL: None
manager = NULL: []
manager IS NULL: ['ada', 'grace']
counts (rows, with manager): (3, 1)
avg salary: 150000.0
avg coalesced: 100000.0
not in: 0
not exists: 2
coalesce: [('ada', 'none'), ('linus', 'ada'), ('grace', 'none')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An anti-join 'customers who have not ordered' suddenly returns nothing after a "
            "new customer with a NULL id is imported. The query is `WHERE customer_id NOT IN "
            "(SELECT id FROM orders)`. Because the orders subquery now contains a NULL, every "
            "comparison is UNKNOWN and NOT IN is never TRUE. Diagnose by running the subquery "
            "alone and checking `SELECT COUNT(*) FROM orders WHERE id IS NULL` - one NULL row "
            "is enough. Fix with NOT EXISTS (or `NOT IN (...) AND subquery.id IS NOT NULL` if "
            "you must keep the shape), add a test with a NULL in the inner query, and decide "
            "whether that NULL row is valid data at all."
        ),
        "followups": [
            {
                "q": "Why does `salary != 50000` drop rows with NULL salary?",
                "a": "NULL != 50000 is UNKNOWN, and WHERE keeps only TRUE. Add `salary IS NULL OR salary != 50000`, or COALESCE if missing should be treated as some value - but decide deliberately which one.",
            },
            {
                "q": "Why is NOT IN dangerous with a nullable subquery?",
                "a": "`x NOT IN (a, NULL)` expands to x != a AND x != NULL. The second term is UNKNOWN, so the whole predicate is never TRUE for any x that is not a. NOT EXISTS has no such trap because it tests existence row by row.",
            },
            {
                "q": "How does NULL change an average?",
                "a": "AVG ignores NULLs, so it divides by the non-null count. If the missing values are systematically different, the average describes only the observed subset. Report COUNT(*) vs COUNT(col) alongside it, or state the policy (exclude, zero-fill, unknown bucket).",
            },
            {
                "q": "Is an empty string the same as NULL?",
                "a": "No. '' is a known value of length zero; NULL is unknown. Oracle treats '' as NULL, which is a classic portability trap; SQLite and PostgreSQL keep them distinct. Conflating them makes counts and filters lie.",
            },
            {
                "q": "How do you handle NULL in a LEFT JOIN filter?",
                "a": "A WHERE predicate on the right table makes unmatched rows fail (UNKNOWN), so the outer join behaves like an inner one. Put the predicate in ON to keep the unmatched rows, or test `right.id IS NULL` if you actually want the non-matches.",
            },
        ],
        "spoken_answer": (
            "NULL means unknown, and SQL uses three-valued logic: a comparison is TRUE, FALSE "
            "or UNKNOWN, and WHERE keeps only TRUE. So `= NULL` finds nothing, `NULL = NULL` is "
            "not true, and arithmetic with NULL is NULL. Aggregates skip NULLs, which means "
            "AVG divides by the non-null count and COUNT(col) differs from COUNT(*) - both are "
            "useful, as long as you know which you are reporting. The subtle bug is NOT IN over "
            "a subquery containing NULL: every row becomes UNKNOWN and you get nothing back; "
            "NOT EXISTS is the safe shape. In analysis I decide explicitly whether missing "
            "means zero, unknown or not applicable, and I write that policy next to the metric."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py selects candidates with `JobApplication.id.is_(None)` after an outer join. Why that idiom?",
                "a": "The outer join preserves every discovered job and leaves the application columns NULL when none exists, so `id IS NULL` selects exactly the untracked ones. It also avoids the NOT IN NULL trap and reads as an anti-join the planner understands.",
            },
            {
                "q": "app/api/routes.py filters the low band with `or_(JobMatchScore.total_score < 70, JobMatchScore.id.is_(None))`. Why the second branch?",
                "a": "After the outer join an unscored job has a NULL score, and `NULL < 70` is UNKNOWN - so without the second branch the low filter would silently hide every unscored job. The IS NULL branch makes 'no score' an explicit member of the band.",
            },
            {
                "q": "app/coach/progress.py writes `float(avg or 0.0)`. What is being handled?",
                "a": "AVG over no scored topics is NULL, not 0. The `or 0.0` chooses a display value, and the same row exposes scored and coverage_pct so the zero is not mistaken for a measured average.",
            },
            {
                "q": "app/coach/gaps.py starts from `requirements or {}`. Why?",
                "a": "A stored JSON value can be NULL, and iterating None would crash the report. `or {}` treats it as 'nothing disclosed', which matches the module's rule that a job disclosing nothing contributes nothing - a policy, not just a guard.",
            },
            {
                "q": "Many columns in app/db/models.py are nullable - posted_at, deadline, submitted_at, interview_at. What does that encode?",
                "a": "Not known yet or not applicable: an absent deadline is not the epoch, and an unscheduled interview is not a zero date. Every consumer of those columns has to decide what missing means before comparing them.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change COALESCE(salary, 0) to COALESCE(salary, 100000) "
            "and explain how the average moves. Then delete the NULL row from blocked and re-run "
            "NOT IN - it should now return the same rows as NOT EXISTS."
        ),
        "common_errors": [
            "Writing `!= NULL` or `= NULL`",
            "Treating NULL as 0 in an average",
            "Using NOT IN against a nullable subquery",
            "Assuming COUNT(column) counts rows",
            "Filtering an outer join's right table in WHERE",
        ],
        "modifications": [
            "Replace COALESCE(salary, 0) with AVG(salary) FILTER (WHERE salary IS NOT NULL) where supported, and compare.",
            "Rewrite the NOT IN as NOT EXISTS and confirm the counts match.",
            "Add a row with an empty-string manager and decide whether it is missing or a real value.",
        ],
        "challenge": (
            "For the metric 'average time to first interview', write the query twice - once "
            "excluding unscheduled interviews and once treating them as zero - then explain to "
            "a stakeholder why the two numbers differ and which one answers their question."
        ),
        "interview": [
            {"q": "Why does `salary != 50000` drop NULL salaries, and how do you include them?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is NOT IN dangerous with a nullable subquery?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do NULLs change an average, and what would you report instead?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-descriptive-statistics": {
        "depth": "full",
        "intro": (
            "In one sentence: descriptive statistics compress a dataset into centre, spread and "
            "shape - and every one of those numbers is meaningless without n, missingness and "
            "units. This topic covers the formulas, the robust alternatives, working code, a "
            "mean-vs-median report bug and the follow-ups."
        ),
        "what": (
            "Descriptive statistics summarise a dataset without a model: centre (mean, median, "
            "mode), spread (variance, standard deviation, IQR, range), shape (skew, tails, "
            "outliers) and count (n, missing, duplicates). They are the first look at any data "
            "and the vocabulary every later comparison uses."
        ),
        "why": (
            "A bad summary spreads: the mean of a skewed distribution describes nobody, a "
            "standard deviation in the wrong units invites false comparisons, and an IQR "
            "computed with a different percentile rule changes the outlier list. Reporting n, "
            "missingness and units alongside centre and spread is what makes a number honest - "
            "and it is exactly what an interviewer probes."
        ),
        "where": [
            "First look at any new dataset",
            "Salary, price and latency distributions",
            "Before/after comparisons of model scores",
            "Data-quality checks and outlier detection",
        ],
        "how": [
            "Count first: n, missing, duplicates. A mean over 7 of 100 rows is not the dataset's mean.",
            "Centre: the mean minimises squared error, the median minimises absolute error, the mode is the most frequent value. Pick by distribution and by the decision the number supports.",
            "Spread: variance is the average squared deviation; standard deviation is its square root in the original units. Sample statistics divide by n-1 (the mean was estimated), population statistics by n.",
            "Robust spread: quartiles and IQR. Percentiles need a rule - linear interpolation between order statistics, nearest rank, etc. State which one.",
            "Outliers: the 1.5 x IQR fence is a convention, not a law. A point outside it is a candidate to inspect, not a value to delete.",
            "Shape: compare mean and median to see skew; a positive gap suggests a right tail. Kurtosis describes tails, not just 'peakedness'.",
            "Report as centre + spread + n + units, and prefer p50/p95 for heavy-tailed latency.",
        ],
        "tradeoffs": [
            "Mean vs median: the mean uses every value and is unstable with outliers; the median is robust but ignores magnitudes and moves coarsely between samples.",
            "Standard deviation vs IQR: sd is efficient for roughly normal data; IQR survives tails but discards information.",
            "A trimmed mean is a middle ground, but adds a parameter (how much to trim) that must be justified.",
            "More summary statistics describe better but invite selective reporting; descriptive statistics should not quietly become hypothesis tests.",
            "Dropping outliers cleans a chart but can delete real failures - the 900 ms request may be the signal.",
            "Per-group summaries are honest but shrink each n; a grand average can hide Simpson's paradox.",
        ],
        "architecture": [
            "raw values -> missingness check -> centre and spread (robust and non-robust) -> outlier candidates -> shape -> one summary with n and units",
            "sample vs population: decide whether the data is the whole population or a sample (ddof 0 vs 1)",
            "percentile method: sort -> rank index -> interpolate or take nearest rank -> document the rule",
        ],
        "worked_example": (
            "Response times [120, 125, 130, 135, 135, 140, 150, 900] ms. n = 8. The mean is "
            "229.38 but the median is 135: one 900 ms request moves the mean by about 94 ms. The "
            "sample standard deviation is 271.13 - larger than the median itself - because the "
            "outlier dominates it. Q1 = 128.75, Q3 = 142.5, so IQR = 13.75 and the upper fence is "
            "163.125; 900 is an outlier. Without it the mean is 133.57 and the median 135, which "
            "now agree. The median skewness 1.04 confirms the right tail. The honest report is "
            "'median 135 ms, tail up to 900 ms, n = 8', not 'average 229 ms'."
        ),
        "skeleton": '''from statistics import mean, median, stdev

response_ms = [120, 125, 130, 135, 135, 140, 150, 900]
# TODO: print n, mean, median
# TODO: print sample and population standard deviation
# TODO: compute Q1 and Q3 with linear interpolation, then IQR and the 1.5 x IQR fence
# TODO: list outliers and recompute mean and median without them
''',
        "implementation": '''from statistics import mean, median, mode, pstdev, stdev

response_ms = [120, 125, 130, 135, 135, 140, 150, 900]


def percentile(values, p):
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(ordered) - 1)
    weight = index - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


mean_ms = mean(response_ms)
median_ms = median(response_ms)
q1, q3 = percentile(response_ms, 0.25), percentile(response_ms, 0.75)
iqr = q3 - q1
upper_fence = q3 + 1.5 * iqr
outliers = [x for x in response_ms if x > upper_fence]
cleaned = [x for x in response_ms if x not in outliers]

print("n:", len(response_ms))
print("mean:", round(mean_ms, 2))
print("median:", median_ms)
print("mode:", mode(response_ms))
print("std (sample):", round(stdev(response_ms), 2))
print("std (population):", round(pstdev(response_ms), 2))
print("Q1:", q1, "Q3:", q3, "IQR:", iqr)
print("upper fence:", upper_fence)
print("outliers:", outliers)
print("mean without outliers:", round(mean(cleaned), 2))
print("median without outliers:", median(cleaned))
print("median skew:", round(3 * (mean_ms - median_ms) / stdev(response_ms), 2))''',
        "line_notes": [
            "The percentile helper interpolates at (n-1)*p - one legitimate rule; statistics.quantiles uses another, so Q1 is not comparable across methods unless the rule is named.",
            "stdev and pstdev differ only in the denominator (n-1 vs n); with n = 8 the gap is visible, and with large n it is negligible.",
            "The mean and median disagree by 94 ms because the mean is pulled by the 900 ms outlier while the median only counts position.",
            "The fence is Q3 + 1.5*IQR: a convention for flagging candidates, not a definition of an error.",
            "Removing the outlier makes the mean 133.57 and the median 135 - they nearly agree, which is evidence the tail was the whole story.",
            "Median skew is a simple Pearson-style measure 3*(mean-median)/sd; it is a sign and magnitude hint, not a formal test.",
        ],
        "expected_output": """n: 8
mean: 229.38
median: 135.0
mode: 135
std (sample): 271.13
std (population): 253.62
Q1: 128.75 Q3: 142.5 IQR: 13.75
upper fence: 163.125
outliers: [900]
mean without outliers: 133.57
median without outliers: 135
median skew: 1.04""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A latency report says 'average response time 229 ms' and the team argues that the "
            "service is slow, while the on-call engineer says most requests finish in 135 ms. "
            "Both are right: one 900 ms request moves the mean by ~94 ms and the standard "
            "deviation above the median. Diagnose by printing n, mean, median, p95 and the top "
            "five values - never by deleting the slow request first. Then decide: is the tail a "
            "real failure mode (keep it and report p95) or a measurement artefact (fix the "
            "instrument)? Report median and p95 with n, and if you exclude anything, say so "
            "next to the number."
        ),
        "followups": [
            {
                "q": "When do you report median instead of mean, and what do you lose?",
                "a": "Use the median for skewed or outlier-heavy data - salaries, house prices, latency - because it describes the typical item. You lose the contribution of every value's magnitude and the clean additive algebra of the mean; for totals you still need the sum.",
            },
            {
                "q": "Explain sample vs population standard deviation.",
                "a": "Population sd divides the squared deviations by n; sample sd divides by n-1 because the mean was estimated from the same sample, which costs one degree of freedom and makes the estimate unbiased. Use n for a complete population, n-1 when the data is a sample used to estimate.",
            },
            {
                "q": "How do you detect outliers, and when should you not remove them?",
                "a": "The 1.5 x IQR fence or a z-score are conventions. Do not remove a point just because it is flagged: check whether it is a data error, a rare but real event (outage, fraud) or a legitimate heavy tail. For latency, the outlier is often the most important observation.",
            },
            {
                "q": "Why does the percentile method matter?",
                "a": "Different definitions (linear interpolation, nearest rank, exclusive vs inclusive) return different Q1/Q3 on small samples, which moves the IQR and the outlier fence. Tools default differently, so when you compare numbers across tools you must compare the method too.",
            },
            {
                "q": "Mean and median agree - does that mean the data is normal?",
                "a": "No. It is consistent with symmetry, but it says nothing about tails or multi-modality. Check a histogram or the quartiles; a bimodal distribution can have mean = median and be nothing like normal.",
            },
        ],
        "spoken_answer": (
            "Descriptive statistics summarise centre, spread and shape, and I always start with "
            "n and missingness because every later number depends on them. For centre I choose "
            "the mean when squared error is the loss, the median when the data is skewed or has "
            "outliers - the mean of response times is dominated by one slow request. For spread "
            "I report standard deviation for roughly normal data and IQR for heavy tails, and I "
            "am explicit that sd is sample (n-1) or population (n). I flag outliers with the "
            "1.5 IQR fence but do not delete them without a reason. Finally I report centre with "
            "spread, n and units, because an average alone hides risk."
        ),
        "project_drill": [
            {
                "q": "The ds-descriptive-statistics snippet in app/coach/content/mentor_code_core.py prints both stdev and pstdev. Why?",
                "a": "They differ only in the denominator - n-1 for a sample, n for the population. Printing both makes the choice visible instead of hiding it in a library default, and the gap shows how much the correction matters at that n.",
            },
            {
                "q": "app/coach/content/data_science.py has exercise ds-mean-vs-median. What is the precise argument for the median there?",
                "a": "It frames the choice as a loss function: the mean minimises squared error, the median minimises absolute error. For skewed salaries the median is the typical employee; saying 'median is more accurate' would be wrong without that framing.",
            },
            {
                "q": "app/coach/content/coding.py exercise pd-missing-values imputes per-department medians. Why not the mean?",
                "a": "A few executives would drag a mean imputation up, while the median stays typical within the department. It also leaves a fully-missing department as None, because there is nothing to estimate from - an honest gap beats a fabricated value.",
            },
            {
                "q": "app/coach/progress.py track_progress reports avg_score next to scored and coverage_pct. Why all three?",
                "a": "The average alone would let a track with one scored topic look complete. The count and coverage say how many topics the average is based on, which is the n-with-centre rule applied to a real dashboard.",
            },
            {
                "q": "The math-descriptive-stats snippet in app/coach/content/mentor_code_core.py uses its own percentile helper. What is the catch?",
                "a": "It interpolates at (n-1)*p, which is one convention among several - statistics.quantiles defaults to a different method. Q1, IQR and the outlier fence all inherit that choice, so numbers from different tools are not directly comparable.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then replace 900 with 160 and predict the mean, standard "
            "deviation and outlier list before re-running. Finally compute Q1 with "
            "statistics.quantiles and explain why it differs from the helper's value."
        ),
        "common_errors": [
            "Reporting the mean alone for skewed data",
            "Using population sd when the data is a sample",
            "Calling standard deviation 'bias' or 'error'",
            "Deleting outliers without a reason",
            "Comparing groups with very different n without uncertainty",
        ],
        "modifications": [
            "Add a trimmed mean (drop the top and bottom value) and compare it with the mean.",
            "Add a 'service' column and compute the summaries per group.",
            "Change the fence constant from 1.5 to 3.0 and see how the outlier list changes.",
        ],
        "challenge": (
            "Take one real column from this repo's data (or any CSV you have) and write a "
            "one-screen summary reporting n, missingness, centre, spread, outlier candidates and "
            "a one-line business interpretation - then defend each mean-vs-median choice."
        ),
        "interview": [
            {"q": "When do you report median instead of mean, and what do you lose?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain sample vs population standard deviation.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you detect outliers, and when should you not remove them?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-bayes": {
        "depth": "full",
        "intro": (
            "In one sentence: Bayes' theorem turns P(evidence | hypothesis) into "
            "P(hypothesis | evidence) by weighting with the prior - and the base rate is the term "
            "everyone forgets. This topic covers the derivation, a 2x2 count table, working code, "
            "the base-rate fallacy and the follow-ups."
        ),
        "what": (
            "Conditional probability P(A|B) restricts the sample space to outcomes where B "
            "happened. Bayes' theorem rewrites P(A|B) using the reverse conditional: "
            "P(A|B) = P(B|A)P(A) / P(B), where P(B) expands by total probability over A and its "
            "complement. Prior x likelihood = unnormalised posterior; the evidence normalises it."
        ),
        "why": (
            "It is the correct way to update a belief with evidence, and the base-rate fallacy is "
            "the most common quantitative mistake in interviews and in production: a 99% accurate "
            "test for a 1% condition is wrong half the time when it says positive. The precision "
            "of any classifier is exactly this calculation, so it connects probability to metrics."
        ),
        "where": [
            "Medical screening and test interpretation",
            "Classifier precision and alerting thresholds",
            "Fraud and anomaly alerts",
            "Reading A/B tests: P(effect | data) is not P(data | no effect)",
            "RAG relevance and evaluation",
        ],
        "how": [
            "Write the sample space as counts, not percentages: 10,000 people beats 0.99 x 0.01 for intuition.",
            "P(A|B) = P(A and B) / P(B): condition on B, then ask what fraction is also A.",
            "P(B) = P(B|A)P(A) + P(B|not A)P(not A): total probability over a partition.",
            "Substitute: posterior = likelihood x prior / evidence.",
            "The posterior is proportional to prior x likelihood; the evidence is a constant for a given observation, so it only rescales.",
            "Check with counts and with the complement: P(sick|+) + P(healthy|+) = 1.",
            "Rare conditions make the false-positive mass large even at a low false-positive rate - that is the base-rate effect.",
        ],
        "tradeoffs": [
            "Percentages are compact but hide the base; counts are intuitive but scale-dependent - use both.",
            "A more sensitive test catches more disease but may add false positives; a more specific test does the reverse. Which matters depends on the cost of each error.",
            "A strong prior is useful when data is scarce and dangerous when it is wrong - enough evidence should be able to move it.",
            "Reporting the posterior P(sick|+) is not the same as reporting sensitivity P(+|sick); both are useful and often confused.",
            "Bayesian updating is sequential and interpretable but needs a prior; a p-value avoids the prior but answers a different, easily misread question.",
        ],
        "architecture": [
            "prior P(A) -> likelihood P(B|A) -> evidence P(B) by total probability -> posterior P(A|B)",
            "count form: true positives / (true positives + false positives) - that is precision",
            "decision layer: posterior x cost of each error -> threshold, not a fixed 50%",
        ],
        "worked_example": (
            "Prevalence 1%, sensitivity 99%, false-positive rate 1%. Out of 10,000 people: 100 "
            "are sick and 99 of them test positive; 9,900 are healthy and 99 of them test "
            "positive too. That is 198 positives, half of them false, so P(sick|+) = 1/2. The "
            "sensitivity is 99%, but P(+|sick) is not P(sick|+). Raise the prevalence to 10% and "
            "the same test gives 11/12 = 0.9167 - the prior did the work. Raise the "
            "false-positive rate to 5% and the posterior drops to 1/6 = 0.1667."
        ),
        "skeleton": '''from fractions import Fraction

prevalence = Fraction(1, 100)
sensitivity = Fraction(99, 100)
false_positive = Fraction(1, 100)
# TODO: P(positive) by total probability
# TODO: posterior = sensitivity * prevalence / P(positive)
# TODO: repeat with a 2x2 table of 10,000 people and compare
# TODO: change prevalence to 10% and false_positive to 5%
''',
        "implementation": '''from fractions import Fraction

prevalence = Fraction(1, 100)      # prior: P(sick)
sensitivity = Fraction(99, 100)    # P(positive | sick)
false_positive = Fraction(1, 100)  # P(positive | healthy)

p_positive = sensitivity * prevalence + false_positive * (1 - prevalence)
posterior = sensitivity * prevalence / p_positive

print("P(positive):", p_positive, "=", float(p_positive))
print("P(positive | sick):", sensitivity, "=", float(sensitivity))
print("P(sick | positive):", posterior, "=", round(float(posterior), 4))

people = 10000
sick = people * prevalence
true_positives = sick * sensitivity
false_positives = (people - sick) * false_positive
print(
    "10,000 people -> sick:", int(sick),
    "true positives:", int(true_positives),
    "false positives:", int(false_positives),
)
print("share of positives that are sick:", float(true_positives / (true_positives + false_positives)))

same_test_higher_prior = sensitivity * Fraction(1, 10) / (
    sensitivity * Fraction(1, 10) + false_positive * Fraction(9, 10)
)
print("same test, 10% prevalence:", same_test_higher_prior, "=", round(float(same_test_higher_prior), 4))

five_percent = sensitivity * prevalence / (
    sensitivity * prevalence + Fraction(5, 100) * (1 - prevalence)
)
print("with 5% false positives:", five_percent, "=", round(float(five_percent), 4))''',
        "line_notes": [
            "Fractions keep the arithmetic exact: the posterior is exactly 1/2, not 0.4999999.",
            "The denominator is total probability: positives from the sick plus positives from the healthy.",
            "P(positive | sick) is 0.99 while P(sick | positive) is 0.5 - printing both side by side is the whole lesson.",
            "The count table makes the same point without formulas: 99 true positives vs 99 false positives.",
            "Changing only the prior to 10% moves the posterior to 11/12; the test did not improve, the population did.",
        ],
        "expected_output": """P(positive): 99/5000 = 0.0198
P(positive | sick): 99/100 = 0.99
P(sick | positive): 1/2 = 0.5
10,000 people -> sick: 100 true positives: 99 false positives: 99
share of positives that are sick: 0.5
same test, 10% prevalence: 11/12 = 0.9167
with 5% false positives: 1/6 = 0.1667""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fraud team celebrates a new rule: '90% of flagged transactions are fraud', but "
            "the rule flags almost everything and fraud is 0.5% of traffic. The claim is a "
            "posterior with the prior accidentally left out. Diagnose by building the confusion "
            "matrix: count flagged and not flagged against the labelled set, then compute "
            "precision = TP/(TP+FP) and compare it with the base rate. If precision is barely "
            "above prevalence, the rule adds little. Fix by reporting precision and recall "
            "together, re-tightening the threshold, and testing on a sample that preserves the "
            "real prevalence - a balanced test set inflates the posterior."
        ),
        "followups": [
            {
                "q": "A test is 99% accurate for a condition with 1% prevalence. What is P(sick | positive)?",
                "a": "About 50%. With 1% false positives and 99% sensitivity, the 99 true positives are matched by 99 false positives out of 9,900 healthy people. '99% accurate' is ambiguous between sensitivity and overall accuracy - ask which one before computing.",
            },
            {
                "q": "Why is a 90% accurate model useless at a 5% base rate?",
                "a": "Accuracy hides the class balance. At 5% prevalence, a model that always predicts negative is already 95% accurate. If it catches 90% of positives but also flags 10% of the 95% negatives, precision is about 0.32 - most alarms are false. Precision, recall and the confusion matrix tell the real story.",
            },
            {
                "q": "How is Bayes related to precision and recall?",
                "a": "Precision = TP/(TP+FP) is exactly P(actual positive | predicted positive) - the posterior. Recall = TP/(TP+FN) is P(predicted positive | actual positive) - the likelihood. Bayes connects them using the prevalence as the prior, which is why precision depends on the base rate while recall does not.",
            },
            {
                "q": "What is the difference between P(A|B) and P(B|A)?",
                "a": "They condition on different things. P(positive | sick) is a property of the test; P(sick | positive) is what a patient wants to know, and it also depends on how common the disease is. Confusing them is the prosecutor's fallacy.",
            },
            {
                "q": "How does a second independent test update the belief?",
                "a": "The posterior of the first test becomes the prior of the second: P(sick | +, +) is proportional to the first posterior times the second likelihood. Independence is the key assumption - two tests that share the same failure mode are not two independent pieces of evidence.",
            },
        ],
        "spoken_answer": (
            "Bayes' theorem says the posterior is the likelihood times the prior divided by the "
            "evidence, and the evidence is the total probability of what I observed. Concretely: "
            "1% prevalence, 99% sensitivity, 1% false positives - out of 10,000 people, 99 sick "
            "test positive and 99 healthy also do, so a positive is 50% likely to be sick. The "
            "sensitivity is 99%, but that is P(positive | sick), not P(sick | positive). The same "
            "test at 10% prevalence gives 92%. That is why precision of a classifier depends on "
            "the base rate while recall does not, and why I always write the count table before "
            "trusting a percentage."
        ),
        "project_drill": [
            {
                "q": "The math-bayes snippet in app/coach/content/mentor_code_core.py uses 1% prevalence, 99% sensitivity and 5% false positives. What does it show?",
                "a": "The posterior is about 16.7% - most positives are false even though the test looks excellent. Its closing comment, 'most positives come from the large healthy group', is the base-rate intuition in one line.",
            },
            {
                "q": "app/coach/content/data_science.py states that a 90%-accurate model at a 5% base rate has poor precision. Why?",
                "a": "Accuracy is P(correct) while precision is P(true | predicted positive), and Bayes explains the gap: at 5% prevalence the large healthy group supplies many false positives. The same model can look great on accuracy and be weak on the positive class you care about.",
            },
            {
                "q": "app/coach/content/coding.py exercise sk-metrics asks for precision, recall and F1. How does it connect?",
                "a": "Precision = TP/(TP+FP) is the posterior P(actual positive | predicted positive); recall = TP/(TP+FN) is the likelihood P(predicted positive | actual positive). Bayes relates exactly those two through the prevalence, which is why the exercise warns that accuracy is misleading with imbalance.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py marks 'precision is the fraction of actual positives found' as a common wrong answer. Why?",
                "a": "That definition is recall. Precision is the fraction of predicted positives that are correct. The eval set is enforcing the P(A|B) vs P(B|A) distinction - the same confusion the disease example makes famous.",
            },
            {
                "q": "app/domain/scoring.py produces a weighted match score and a band. Is that a probability?",
                "a": "No - it is a weighted heuristic (skills 30%, education 15%, experience 15%, projects 20%, location 10%, opportunity 10%), and the bands are policy thresholds, not calibrated posteriors. A high score is evidence about a job; interpreting it as P(hire) would ignore the prior entirely.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change prevalence to 50% and predict the posterior "
            "before running - with an even prior it should be close to the sensitivity. Then set "
            "false_positive to 0 and explain the limit case."
        ),
        "common_errors": [
            "Confusing P(A|B) with P(B|A)",
            "Reading a positive test as 99% likely to be sick",
            "Ignoring the base rate when the condition is rare",
            "Using percentages without a population size",
            "Forgetting that the evidence sums over every way B can happen",
        ],
        "modifications": [
            "Use a 2x2 table of integers instead of Fractions and reproduce the same posterior.",
            "Add a second independent test and update twice; compare with one test.",
            "Compute the posterior for prevalence from 0.1% to 50% and describe the curve."
        ],
        "challenge": (
            "A hiring classifier flags 10% of applicants and 60% of flagged candidates are "
            "actually qualified. Estimate the precision-recall trade-off you would accept if a "
            "missed good candidate costs 3x a wasted interview - and state the prior you assumed."
        ),
        "interview": [
            {"q": "A test is 99% accurate for a condition with 1% prevalence. What is P(sick | positive)?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a 90% accurate model useless at a 5% base rate?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How is Bayes related to precision and recall?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-idempotency": {
        "depth": "full",
        "intro": (
            "In one sentence: an idempotent pipeline produces the same target state whether it "
            "runs once or five times, which is what makes retries, replays and backfills safe. "
            "This topic covers the key/constraint/upsert mechanism, working code, the "
            "duplicate-sum bug and the follow-ups."
        ),
        "what": (
            "An operation is idempotent when applying it twice has the same effect as applying "
            "it once. In data pipelines that means a retried or replayed run leaves the target "
            "with the same row count and the same values - no duplicates, no double-counted "
            "sums, no half-written state."
        ),
        "why": (
            "Distributed jobs fail mid-run and get retried; orchestrators re-run tasks; "
            "backfills replay ranges. If a task appends, every retry corrupts the number. "
            "Idempotency turns a retry from a risk into a routine, and it is the precondition "
            "for safe backfills and for exactly-once effects on top of at-least-once delivery."
        ),
        "where": [
            "Nightly loads retried after a timeout",
            "Kafka consumers replaying offsets",
            "Backfills over a date range",
            "Webhooks and payment events delivered twice",
            "Seeding reference data on every startup",
        ],
        "how": [
            "Pick a natural key that identifies the row's identity, not its arrival: event_id, url_hash, (job_id, profile_id, score_version).",
            "Make the key enforced by the database - primary key or unique constraint - so a duplicate cannot exist even if application logic is wrong.",
            "Use an upsert/merge: insert, and on conflict update the mutable columns (or do nothing for immutable events).",
            "Or overwrite a partition atomically: delete the window and insert it in the same transaction, so a replay replaces instead of appending.",
            "Track high-water marks or offsets so a re-run can skip what is done - an optimisation, not the guarantee.",
            "Test the invariant: run twice, snapshot count + sum + checksum after each run, assert equal. Include a crash between read and write.",
            "Beware non-deterministic inputs (now(), random ids): a replay that computes different values is not idempotent even if it does not duplicate rows.",
        ],
        "tradeoffs": [
            "Upsert vs append-only: upsert keeps one current truth but loses the event log; append-only preserves history but needs dedupe on read.",
            "Natural keys vs surrogate keys: natural keys dedupe across sources but can change; surrogates are stable but do not prevent duplicates without an extra unique index.",
            "Partition overwrite is simple and fast for bounded windows but expensive for large partitions, and dangerous if the window is wrong.",
            "Exactly-once effects need idempotency plus transactional writes; 'exactly-once delivery' is mostly a marketing phrase - at-least-once plus idempotent processing is the honest design.",
            "High-water marks speed up retries but can skip late data if the watermark advances too early.",
            "Dedupe at write time costs a lookup or constraint per row; dedupe at read time costs every query.",
        ],
        "architecture": [
            "source events -> stable key extraction -> keyed target with a unique constraint -> upsert/merge or partition overwrite -> committed offset/watermark",
            "retry path: same input, same key, same deterministic transform -> same target state",
            "verification: run twice -> compare COUNT, SUM, checksum and a sample of rows",
        ],
        "worked_example": (
            "A batch [e1:10, e2:20, e1:15] appended twice produces 6 rows and total 90 instead "
            "of 3 rows and 35. With a primary key on event_id and ON CONFLICT DO UPDATE, the "
            "first load is 2 rows / 35 and the retry is 2 rows / 35 - identical. Note the "
            "within-batch correction: the keyed table deterministically keeps e1 = 15 (the last "
            "write wins), while the append table keeps both values and double-counts them."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE raw_events (event_id TEXT, amount REAL);          -- no key
    CREATE TABLE facts (event_id TEXT PRIMARY KEY, amount REAL);   -- natural key
    """
)

batch = [("e1", 10.0), ("e2", 20.0), ("e1", 15.0)]
# TODO: append the batch twice, then print COUNT and SUM
# TODO: upsert the batch twice into facts with ON CONFLICT DO UPDATE
# TODO: assert the snapshot after the first and second load is equal
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE raw_events (event_id TEXT, amount REAL);          -- no key
    CREATE TABLE facts (event_id TEXT PRIMARY KEY, amount REAL);   -- natural key
    """
)

batch = [("e1", 10.0), ("e2", 20.0), ("e1", 15.0)]  # e1 corrected inside the batch


def append(rows):
    conn.executemany("INSERT INTO raw_events VALUES (?, ?)", rows)


append(batch)
append(batch)  # a retry after a timeout
print("append-only rows:", conn.execute("SELECT COUNT(*) FROM raw_events").fetchone()[0])
print("append-only total:", conn.execute("SELECT SUM(amount) FROM raw_events").fetchone()[0])


def upsert(rows):
    conn.executemany(
        "INSERT INTO facts (event_id, amount) VALUES (?, ?) "
        "ON CONFLICT(event_id) DO UPDATE SET amount = excluded.amount",
        rows,
    )


upsert(batch)
first = conn.execute("SELECT COUNT(*), SUM(amount) FROM facts").fetchone()
upsert(batch)
second = conn.execute("SELECT COUNT(*), SUM(amount) FROM facts").fetchone()
print("after first load:", first)
print("after retry:", second)
print("same:", first == second)''',
        "line_notes": [
            "The append table has no key, so a retry is indistinguishable from new data: 6 rows and 90 instead of 3 and 35.",
            "The facts table declares event_id as PRIMARY KEY - the database, not the application, enforces uniqueness.",
            "ON CONFLICT DO UPDATE makes the write a merge: the same event id updates its amount instead of inserting again.",
            "The snapshot (COUNT, SUM) before and after the retry is the simplest executable invariant.",
            "The within-batch duplicate e1 is also handled: last write wins deterministically.",
        ],
        "expected_output": """append-only rows: 6
append-only total: 90.0
after first load: (2, 35.0)
after retry: (2, 35.0)
same: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After a timeout the orchestrator retries the nightly revenue load, and the "
            "dashboard total jumps by the whole day's revenue. Diagnose: compare the target "
            "count and sum with the source for that partition - exactly double means the task "
            "appended instead of replacing. Check whether the target has a unique key at all, "
            "and whether the retry reused the same run id. Fix by loading the partition into a "
            "staging table and swapping/merging it inside one transaction (or deleting the "
            "window first), then re-run twice in a test and assert the snapshot is unchanged. "
            "Do not just delete the duplicates by hand: the next retry will recreate them."
        ),
        "followups": [
            {
                "q": "How do you make a nightly load safe to retry?",
                "a": "Load into a staging table keyed by the natural key, then MERGE/upsert into the target or atomically replace the partition inside one transaction. Record the committed offset. The test is run-twice-and-compare, not 'it usually works'.",
            },
            {
                "q": "What is the difference between idempotent and exactly-once?",
                "a": "Idempotent means a replay has no additional effect; exactly-once means each event affects the result exactly once. At-least-once delivery plus idempotent processing gives exactly-once effects. Exactly-once delivery alone is rarely achievable end to end.",
            },
            {
                "q": "How would you test that a pipeline is idempotent?",
                "a": "Seed a small source fixture, run the job, snapshot the target (count, sum, checksum, sample rows), run again on the same input, assert the snapshots are equal. Add a crash injection between the read and the write, and a run with a duplicate event in the batch.",
            },
            {
                "q": "When is partition overwrite better than upsert?",
                "a": "When one run owns a whole bounded partition (a day, an hour) and the source is a full snapshot of it: delete + insert is simple, fast and self-healing. Upsert wins when the load is incremental or several writers touch overlapping keys.",
            },
            {
                "q": "What makes an idempotent job non-idempotent in practice?",
                "a": "Non-deterministic values - now(), random ids, row order - plus a key that changes between runs (an email edit), or a side effect outside the transaction (an email sent, an API call). The database write may replay cleanly while the side effect does not.",
            },
        ],
        "spoken_answer": (
            "Idempotency means re-running a job leaves the same state as running it once. I get "
            "it by choosing a stable natural key, enforcing it with a primary key or unique "
            "constraint, and writing with an upsert or an atomic partition overwrite - so the "
            "database, not just my Python, prevents duplicates. Offsets and watermarks make "
            "retries cheaper but they are not the guarantee. I test it by running twice and "
            "comparing count, sum and checksum, including a crash between read and write, "
            "because a retry that double-counts is worse than a failure that stops. And I watch "
            "for non-determinism and external side effects, which can break idempotency even "
            "when the row count looks right."
        ),
        "project_drill": [
            {
                "q": "app/discovery/service.py upsert_job looks a listing up by url_hash and refreshes it. What does that buy on a retry?",
                "a": "A re-run updates last_seen_at and the description instead of inserting a second copy of the same listing, and it returns (row, False) so the caller knows nothing new was created.",
            },
            {
                "q": "app/db/models.py makes DiscoveredJob.url_hash unique and indexed. Why is the constraint the real guarantee?",
                "a": "The SELECT-then-INSERT in upsert_job has a race: two workers can both see no row. The unique constraint makes the second insert fail rather than create a duplicate - correctness enforced by the database, not by timing.",
            },
            {
                "q": "app/pipeline.py calls tracking.get_or_create_application and returns 'skipped' when created is False. Why?",
                "a": "The job_applications table has a unique (job_id, profile_id) constraint, so a job can be tracked once. Re-running the pipeline must not prepare the same application twice; the early return makes the no-op explicit.",
            },
            {
                "q": "app/db/base.py records applied migration versions in schema_migrations. How is that idempotent?",
                "a": "Each migration runs only if its version is not already recorded, so re-running the initialiser applies nothing. It is the same 'check the key, then act' pattern, applied to schema changes.",
            },
            {
                "q": "tests/test_coach_progress.py has test_seed_is_idempotent. What does it assert?",
                "a": "The second seed_all creates zero topics, questions and exercises while updating the existing ones - idempotency as an executable invariant, not a comment in a docstring.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the batch to [('e1', 10.0), ('e1', 12.0)] and "
            "explain what each table stores. Finally add a unique index to raw_events and re-run: "
            "the retry should fail loudly instead of duplicating."
        ),
        "common_errors": [
            "Assuming a transaction makes a retry safe - it prevents partial writes, not duplicates",
            "Deduping only in Python when two workers can run concurrently",
            "Using a mutable key (email, title) that changes between runs",
            "Appending to a table with no unique constraint",
            "Testing only the happy path, never run-twice",
        ],
        "modifications": [
            "Replace ON CONFLICT DO UPDATE with DO NOTHING and compare the stored amount.",
            "Simulate a crash: insert only the first row, then replay the full batch.",
            "Add a processed_offsets table and skip a batch whose offset is already committed.",
        ],
        "challenge": (
            "Design webhook ingestion that is safe under duplicate delivery and out-of-order "
            "events: choose the key, the conflict policy and the test that proves the invariant "
            "under replay."
        ),
        "interview": [
            {"q": "How do you make a nightly load safe to retry?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between idempotent and exactly-once?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you test that a pipeline is idempotent?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-scd": {
        "depth": "full",
        "intro": (
            "In one sentence: a slowly changing dimension keeps the context that facts were "
            "created under, and type 2 does it by adding a versioned row instead of overwriting. "
            "This topic covers the SCD types, the as-of join, working code, the double-count bug "
            "and the follow-ups."
        ),
        "what": (
            "Slowly changing dimensions describe how a dimension - customer, product, employee - "
            "records attribute changes over time. Type 1 overwrites the value, type 2 appends a "
            "new row with validity dates and a current flag, type 3 keeps a previous-value "
            "column. Type 2 is the standard when history matters."
        ),
        "why": (
            "Facts record what happened; dimensions record the context. If a customer's city is "
            "overwritten, yesterday's order is re-attributed to the new city and every historical "
            "report changes. SCD2 preserves the as-of state so past facts join to the dimension "
            "as it was - and current dashboards must explicitly filter to the current row or they "
            "fan out and double-count."
        ),
        "where": [
            "Customer or candidate profile changes",
            "Product price and version history",
            "Application status history",
            "Score versions that must remain reproducible",
        ],
        "how": [
            "Define the grain and the natural key of the dimension: one row per entity per validity period.",
            "Add a surrogate key as the primary key and the natural key as a non-unique index - the surrogate identifies a version, the natural key identifies the entity.",
            "Type 2 columns: valid_from, valid_to (NULL = open), is_current. A partial unique index on the natural key WHERE is_current = 1 enforces at most one open row.",
            "On a change: close the current row (valid_to = change date, is_current = 0) and insert the new version (valid_from = change date), in one transaction.",
            "Make the load idempotent: if the current row already has the incoming values, do nothing - a replay must not create a second version.",
            "Joins: facts join on the natural key and the as-of predicate fact_date >= valid_from AND (valid_to IS NULL OR fact_date < valid_to); current-state queries filter is_current = 1.",
            "Decide how changes are detected: attribute comparison, a hash, or updated_at from the source.",
        ],
        "tradeoffs": [
            "Type 2 gives full history at the cost of more rows, more complex joins and a load that must be transactional.",
            "Type 1 is simple and keeps one row per entity but destroys history; it is right for corrections, not for real changes.",
            "Type 3 keeps only one prior value - cheap and query-friendly, but it is not a history.",
            "Current-flag joins are fast but give wrong history; as-of joins are correct but need an index on (natural_key, valid_from) and range predicates.",
            "Surrogate keys isolate the warehouse from source key changes but require a lookup at load time.",
            "Closing rows with NULL valid_to vs a sentinel date: NULL is honest, but every join must handle it.",
        ],
        "architecture": [
            "source snapshot -> detect changes (natural key + attributes) -> close current row -> insert new version -> update current flag",
            "dimension table: sk (PK), natural_key, attributes, valid_from, valid_to, is_current",
            "fact join: as-of date predicate for history; is_current filter for the present",
            "audit: one row per version, never updated after it is closed",
        ],
        "worked_example": (
            "Customer c1 is in Pune from 2025-01-01. On 2026-01-01 the city becomes Mumbai: the "
            "Pune row gets valid_to 2026-01-01 and is_current 0, and a Mumbai row starts. "
            "Replaying the same change is a no-op - the current city already matches - so the "
            "table stays at two rows. An order from 2025-06-01 joined to the current row "
            "incorrectly says Mumbai; the as-of join says Pune. An order from 2026-02-01 gets "
            "Mumbai under both. That is the SCD2 join pitfall in one table."
        ),
        "skeleton": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE customer_dim (sk INTEGER PRIMARY KEY, customer_id TEXT, city TEXT,
                               valid_from TEXT, valid_to TEXT, is_current INTEGER);
    INSERT INTO customer_dim VALUES (1, 'c1', 'Pune', '2025-01-01', NULL, 1);
    CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id TEXT, order_date TEXT);
    INSERT INTO orders VALUES (1, 'c1', '2025-06-01'), (2, 'c1', '2026-02-01');
    """
)
# TODO: apply_change(customer_id, city, changed_on): close current, insert new version
# TODO: return False when the current row already has the city (idempotent replay)
# TODO: print the current-state join and the as-of join for both orders
''',
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE customer_dim (
        sk INTEGER PRIMARY KEY,
        customer_id TEXT NOT NULL,
        city TEXT NOT NULL,
        valid_from TEXT NOT NULL,
        valid_to TEXT,
        is_current INTEGER NOT NULL
    );
    CREATE UNIQUE INDEX one_current ON customer_dim(customer_id) WHERE is_current = 1;
    INSERT INTO customer_dim VALUES (1, 'c1', 'Pune', '2025-01-01', NULL, 1);
    CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id TEXT, order_date TEXT);
    INSERT INTO orders VALUES (1, 'c1', '2025-06-01'), (2, 'c1', '2026-02-01');
    """
)


def apply_change(customer_id, city, changed_on):
    current = conn.execute(
        "SELECT sk, city FROM customer_dim WHERE customer_id = ? AND is_current = 1",
        (customer_id,),
    ).fetchone()
    if current and current[1] == city:
        return False
    if current:
        conn.execute(
            "UPDATE customer_dim SET valid_to = ?, is_current = 0 WHERE sk = ?",
            (changed_on, current[0]),
        )
    conn.execute(
        "INSERT INTO customer_dim (customer_id, city, valid_from, valid_to, is_current) "
        "VALUES (?, ?, ?, NULL, 1)",
        (customer_id, city, changed_on),
    )
    return True


print("applied:", apply_change("c1", "Mumbai", "2026-01-01"))
print("replayed:", apply_change("c1", "Mumbai", "2026-01-01"))

print("dimension:")
for row in conn.execute(
    "SELECT sk, customer_id, city, valid_from, valid_to, is_current FROM customer_dim ORDER BY sk"
):
    print(" ", row)

print("join to the current row:")
for row in conn.execute(
    "SELECT o.order_id, o.order_date, d.city FROM orders o "
    "JOIN customer_dim d ON d.customer_id = o.customer_id AND d.is_current = 1 "
    "ORDER BY o.order_id"
):
    print(" ", row)

print("as-of join:")
for row in conn.execute(
    "SELECT o.order_id, o.order_date, d.city FROM orders o "
    "JOIN customer_dim d ON d.customer_id = o.customer_id "
    " AND o.order_date >= d.valid_from "
    " AND (d.valid_to IS NULL OR o.order_date < d.valid_to) "
    "ORDER BY o.order_id"
):
    print(" ", row)''',
        "line_notes": [
            "The surrogate key sk identifies a version; customer_id identifies the entity - that separation is what makes history joinable.",
            "The partial unique index allows many versions but at most one is_current row per customer, enforced by the database.",
            "apply_change compares the incoming city with the current row first, so a replay returns False and writes nothing.",
            "Closing the old row and inserting the new one must be one transaction in a real warehouse; here both writes share sqlite3's implicit transaction.",
            "The current-state join gives Mumbai for the 2025 order - fast, simple and historically wrong.",
            "The as-of join uses the half-open interval [valid_from, valid_to), so an order exactly on the change date belongs to the new version.",
        ],
        "expected_output": """applied: True
replayed: False
dimension:
  (1, 'c1', 'Pune', '2025-01-01', '2026-01-01', 0)
  (2, 'c1', 'Mumbai', '2026-01-01', None, 1)
join to the current row:
  (1, '2025-06-01', 'Mumbai')
  (2, '2026-02-01', 'Mumbai')
as-of join:
  (1, '2025-06-01', 'Pune')
  (2, '2026-02-01', 'Mumbai')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A monthly revenue report doubles the month a customer moved city. The join is "
            "`facts JOIN customer_dim ON customer_dim.customer_id = facts.customer_id` with no "
            "version predicate, so every fact matches both the closed and the current version. "
            "Diagnose by counting dimension rows per customer - more than one - and by checking "
            "whether the fact total is exactly the sum of duplicates. Fix by adding either "
            "`d.is_current = 1` for a current-state report or, for history, the as-of predicate "
            "`fact_date >= valid_from AND (valid_to IS NULL OR fact_date < valid_to)`. Then add "
            "a test that moves a customer and asserts one row per fact in both queries."
        ),
        "followups": [
            {
                "q": "Explain SCD types 1, 2 and 3, and when you would use each.",
                "a": "Type 1 overwrites: use it for corrections and attributes with no history value. Type 2 versions rows with validity dates: use it when reports must reproduce the past. Type 3 keeps one previous value in a column: use it when you only need 'before vs after' for a single attribute and want a simple join.",
            },
            {
                "q": "Why does a report double after adding a dimension join?",
                "a": "The dimension is no longer one row per natural key - it has a version per change - so the join multiplies each fact. Fix with the is_current filter for current reports or the as-of predicate for historical ones, and verify with a row count before and after.",
            },
            {
                "q": "How do you make an SCD2 load idempotent?",
                "a": "Compare the incoming attributes with the current row and do nothing if they match; otherwise close and insert in one transaction. Enforce one current row per entity with a partial unique index. A replay then leaves the same version set.",
            },
            {
                "q": "What is the boundary convention for validity dates?",
                "a": "Use half-open intervals [valid_from, valid_to): an event exactly at the change instant belongs to the new version. Closed intervals double-match on the boundary and open ones miss it - the convention must be the same in the loader and every join.",
            },
            {
                "q": "Surrogate key or natural key in the fact table?",
                "a": "The fact should carry the surrogate key of the dimension version it happened under - that pins the exact context and is efficient to join. Natural keys are kept in the dimension for loading and lookups, but a fact that stores only the natural key has to resolve the version with a date predicate every time.",
            },
        ],
        "spoken_answer": (
            "A slowly changing dimension tracks how attributes of an entity change. Type 1 "
            "overwrites, type 2 adds a version row with valid_from, valid_to and is_current, "
            "type 3 keeps one previous column. Type 2 is the default when history matters: if a "
            "customer moves city, yesterday's order must still join to the old city. The load "
            "closes the current row and inserts a new one in a transaction, and it is idempotent "
            "because an unchanged replay does nothing. The classic bug is joining facts to the "
            "whole dimension and fanning out - current reports filter is_current, historical "
            "reports use the as-of predicate on the fact date. I enforce one current row per "
            "entity with a partial unique index rather than trusting the loader."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py keys JobMatchScore by (job_id, profile_id, score_version), and persist_score looks up that exact version. What is the SCD connection?",
                "a": "Each version is a separate row instead of an overwrite, so old scores remain reproducible - history by version key. persist_score updates the row for the current version only, so a re-score does not append a duplicate version.",
            },
            {
                "q": "app/api/routes.py joins scores with score_version == SCORE_VERSION. What happens without it?",
                "a": "A job could match several historical score rows and the listing would fan out, exactly like a dimension join without is_current. The version predicate is the 'filter the current row deliberately' rule expressed as a version instead of a flag.",
            },
            {
                "q": "app/domain/scoring.py defines SCORE_VERSION = 'v3'. Why a version instead of updating in place?",
                "a": "Bumping the version invalidates every old score without deleting it: new rows are written under v3 while v1/v2 stay for audit and comparison. It is a type 2 dimension keyed by version rather than date.",
            },
            {
                "q": "app/db/models.py stores JobApplication.status_history as JSON, and tests/test_tracking.py checks the sequence. How does this relate to SCD?",
                "a": "Each transition appends {status, from, ...} instead of losing the old status, and the test asserts ['matched', 'prepared'] with the from field. It is history-in-a-row (closer to type 3 than a normalised type 2), but the same principle: do not overwrite state you may need to explain later.",
            },
            {
                "q": "app/discovery/service.py _refresh updates a listing in place but never touches first_seen_at. What does that show?",
                "a": "Real systems mix SCD types deliberately: mutable fields are type 1 overwrites, while first_seen_at keeps the original identity date. Knowing which attribute is a correction and which is history is the design decision.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add an order dated 2026-01-15 and decide which city it "
            "should show before running. Finally make apply_change always insert a new row and "
            "explain what the partial unique index prevents."
        ),
        "common_errors": [
            "Joining facts to the current dimension row for historical reports",
            "Forgetting the valid_to upper bound and double-matching boundary dates",
            "Inserting a new version on every run instead of comparing attributes",
            "Overwriting a dimension row and losing history",
            "Two current rows for one entity because nothing enforces it",
        ],
        "modifications": [
            "Add a second customer with no change and confirm the as-of join still returns one row.",
            "Use a half-open interval [valid_from, valid_to) and check the boundary order on 2026-01-01.",
            "Add a hash column for change detection and compare it with the city comparison.",
        ],
        "challenge": (
            "Given an orders fact table and a customer dimension with three versions, write both "
            "the current-state and as-of queries and prove with row counts that the as-of join "
            "returns exactly one dimension row per order."
        ),
        "interview": [
            {"q": "Explain SCD types 1, 2 and 3, and when you would use each.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a report double after adding a dimension join?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you make an SCD2 load idempotent?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
