"""Deep interview blueprints, batch B.

Six hand-written topics: joins and row multiplication, window functions,
transactions and isolation, chunking, embeddings, and hybrid retrieval with
reranking. ``deep_topics`` imports this module and merges
``DEEP_BLUEPRINTS`` into its registry, so this file imports nothing from the
app and can be verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "sql-joins": {
        "depth": "full",
        "intro": (
            "In one sentence: a join emits one row per matching pair, so a key that is not unique "
            "on either side multiplies rows and silently inflates every aggregate downstream. This "
            "topic shows the mechanism, the outer-join filter trap, working SQL, a real fan-out bug "
            "and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A join combines rows from two relations on a matching condition. The output grain is "
            "the pair, not either input: if one left row matches three right rows, it appears three "
            "times. INNER JOIN keeps matches only; LEFT JOIN keeps every left row and fills NULLs "
            "when there is none; CROSS JOIN is the full product."
        ),
        "why": (
            "Aggregates run after the join, so duplicated rows are counted and summed multiple times "
            "- a revenue report can double without a single error message. The same mechanism decides "
            "whether a LEFT JOIN still behaves like an outer join once a WHERE filter touches the "
            "right table. Understanding cardinality turns 'the numbers look wrong' into a checkable "
            "hypothesis you can prove with two counts."
        ),
        "where": [
            "Revenue or application totals after adding a detail table",
            "Job listings joined to score versions and applications",
            "Dashboards that combine fact and dimension tables",
            "Deduplicating feeds before loading a warehouse",
        ],
        "how": [
            "Start from the grain you want (one row per job, per application, per day) and write the FROM clause for that entity.",
            "For each join key ask whether it is unique on the other side. A primary key or unique constraint says yes; an ordinary foreign key says no.",
            "Conceptually the engine emits every pair whose ON condition is true: k matches for one left row means k output rows.",
            "WHERE runs after the join. On a LEFT JOIN, a predicate on the right table evaluates NULL as UNKNOWN, so unmatched left rows disappear - the outer join silently becomes an inner one. Put that predicate in ON to keep them.",
            "GROUP BY sees the multiplied rows. COUNT(*) counts pairs, COUNT(DISTINCT left_key) counts left entities, SUM adds each matched value once per pair.",
            "Diagnose fan-out by comparing the row count before and after the join, and by grouping on the supposed key with HAVING COUNT(*) > 1.",
            "Fix it by reducing the many side first - pre-aggregate, or keep one row per key with ROW_NUMBER or a correlated MAX - then join. DISTINCT is a last resort, not a diagnosis.",
        ],
        "tradeoffs": [
            "Join then aggregate is one readable query, but it multiplies before it aggregates; aggregate then join is more steps but keeps the grain honest.",
            "A denormalised wide table removes joins at read time but duplicates data and drifts on update.",
            "LEFT JOIN preserves unmatched rows, but a WHERE on the right side silently turns it back into an INNER JOIN - convenient and dangerous.",
            "DISTINCT removes the visible duplicates but hides the cause and costs a sort or hash; it can also collapse rows that were genuinely distinct.",
            "Semi-joins (EXISTS) and anti-joins (NOT EXISTS) answer existence questions without duplicating the left side.",
            "Each additional join gives the planner more orders to consider; the cheapest plan can still return the wrong grain.",
        ],
        "architecture": [
            "left relation (grain: one row per job) -> join key -> right relation (grain: one row per score version)",
            "join output grain = pair; a non-unique key on either side multiplies rows",
            "WHERE filter -> GROUP BY / aggregate: the aggregate now sees the multiplied rows",
            "anti-join (LEFT JOIN ... WHERE right.id IS NULL) answers 'which left rows have no match'",
            "pre-aggregate the many side to one row per key, then join: the grain is preserved",
        ],
        "worked_example": (
            "Job 1 has three score versions (55, 72, 60) and job 2 has two (80, 85). The naive join "
            "returns five rows, so job 1 reports COUNT 3 and SUM 187 while its latest score is 60 with "
            "COUNT 1. Job 2 reports COUNT 2 and SUM 165 instead of 85. The distortion is unequal "
            "because the jobs have different numbers of versions - an average would be weighted by "
            "version count too. Joining only the row whose version equals the per-job MAX restores "
            "one row per job and the totals become 60 and 85."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    "CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT); "
    "CREATE TABLE scores (job_id INTEGER, version TEXT, score INTEGER);"
)
# TODO: insert two jobs, with several score versions for the first
# TODO: naive join + GROUP BY - print COUNT(*) and SUM(score)
# TODO: join only the latest version per job and compare
# TODO: LEFT JOIN with a filter in WHERE, then the same filter in ON
""",
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT);
    CREATE TABLE scores (id INTEGER PRIMARY KEY, job_id INTEGER, version TEXT, score INTEGER);
    INSERT INTO jobs VALUES (1, 'Data Analyst'), (2, 'ML Engineer'), (3, 'BI Developer');
    INSERT INTO scores VALUES
        (1, 1, 'v1', 55), (2, 1, 'v2', 72), (3, 1, 'v3', 60),
        (4, 2, 'v1', 80), (5, 2, 'v2', 85);
    """
)

naive = conn.execute(
    "SELECT j.id, COUNT(*), SUM(s.score) FROM jobs j "
    "JOIN scores s ON s.job_id = j.id GROUP BY j.id ORDER BY j.id"
).fetchall()
print("naive:", naive)

latest = conn.execute(
    """
    SELECT j.id, COUNT(*), SUM(s.score)
    FROM jobs j
    JOIN scores s ON s.job_id = j.id
     AND s.version = (SELECT MAX(version) FROM scores WHERE job_id = j.id)
    GROUP BY j.id ORDER BY j.id
    """
).fetchall()
print("latest:", latest)

strict = conn.execute(
    """
    SELECT j.id, s.score FROM jobs j
    LEFT JOIN scores s ON s.job_id = j.id
    WHERE s.score >= 80 ORDER BY j.id
    """
).fetchall()
print("left + where:", strict)

kept = conn.execute(
    """
    SELECT j.id, s.score FROM jobs j
    LEFT JOIN scores s ON s.job_id = j.id AND s.score >= 80
    ORDER BY j.id
    """
).fetchall()
print("left + on:", kept)''',
        "line_notes": [
            "The naive query has no version predicate, so each job row pairs with every score row: three rows for job 1, two for job 2.",
            "SUM over the pairs adds each score once per matching pair; COUNT(*) counts pairs, not jobs.",
            "The correlated subquery `(SELECT MAX(version) ... WHERE job_id = j.id)` keeps one score row per job before aggregating.",
            "`MAX(version)` is lexicographic: v10 sorts below v2. A numeric version or computed_at avoids that trap.",
            "In `LEFT JOIN ... WHERE s.score >= 80` the NULL score of an unmatched row fails the predicate, so job 3 disappears; in ON it survives with NULL.",
            "Job 3 has no scores at all: the inner join drops it, which is right for 'score per job' and wrong for 'all jobs'.",
        ],
        "expected_output": """naive: [(1, 3, 187), (2, 2, 165)]
latest: [(1, 1, 60), (2, 1, 85)]
left + where: [(2, 80), (2, 85)]
left + on: [(1, None), (2, 80), (2, 85), (3, None)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard's total applications doubled after a join to an interviews table was added. "
            "First count rows before and after the join, then GROUP BY application_id HAVING COUNT(*) > 1: "
            "one application with three interviews appears three times. Do not add DISTINCT to the SUM - it "
            "hides the cause and still fails when two different rows share a value. Decide the grain (one row "
            "per application), pre-aggregate the interview side to a count per application, then join. "
            "Re-check the total and a per-application sample, and leave a regression query that asserts the "
            "row count equals the application count."
        ),
        "followups": [
            {
                "q": "Why does COUNT(*) change after a join while COUNT(DISTINCT id) does not?",
                "a": "COUNT(*) counts output rows, and the join produced one row per matching pair. COUNT(DISTINCT id) collapses them back to the left entity. That makes DISTINCT a useful diagnostic, not a fix: it hides the fan-out and can also merge rows that were genuinely different.",
            },
            {
                "q": "How do you find which join multiplied the rows?",
                "a": "Bisect. Compare the row count at each step, then group by the supposed key and count - any group above one is a fan-out. Check each join key's uniqueness with COUNT(*) vs COUNT(DISTINCT key) or read the constraints. Remove joins one at a time instead of guessing.",
            },
            {
                "q": "What is a semi-join and an anti-join?",
                "a": "A semi-join keeps left rows that have at least one match (EXISTS or IN) without duplicating them. An anti-join keeps left rows with no match (NOT EXISTS or LEFT JOIN plus IS NULL). They answer existence questions without the row multiplication of a normal join.",
            },
            {
                "q": "Why is LEFT JOIN followed by WHERE right.col = x no longer an outer join?",
                "a": "Because NULL = x evaluates to UNKNOWN, not TRUE, so unmatched rows are filtered out. Moving the predicate into ON keeps the left rows and gives them NULL right columns. If you actually want a default match, COALESCE the right column before filtering.",
            },
            {
                "q": "When is a correlated subquery better than a join?",
                "a": "When you need exactly one value per left row - the latest score, the max date - and want no fan-out at all. The cost is per-row execution unless the planner decorrelates it. A window function in a CTE is usually the clearest alternative, and a pre-aggregated join is often the fastest.",
            },
        ],
        "spoken_answer": (
            "A join pairs rows, so its output grain is the pair, not either input. If the right key is "
            "not unique, one left row becomes many and every later aggregate is inflated - the classic "
            "silent double-count. I always ask two questions: what is the grain I want, and is the join "
            "key unique on the other side? I check with row counts before and after, and with GROUP BY "
            "key HAVING COUNT(*) > 1. LEFT JOIN has a second trap: a WHERE on the right table removes the "
            "NULL unmatched rows, turning it into an inner join, so that filter belongs in ON. I fix "
            "fan-out by pre-aggregating or deduplicating the many side, not by sprinkling DISTINCT."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py _candidates joins DiscoveredJob to JobMatchScore and outer-joins JobApplication. Why is the outer join safe while the score join is not automatically safe?",
                "a": "app/db/models.py gives JobApplication a UniqueConstraint on (job_id, profile_id), so at most one application row can match each job. JobMatchScore is unique only on (job_id, profile_id, score_version), so several score versions can legally exist per job and the join can repeat a job. In practice only the current SCORE_VERSION is written, but the query relies on that practice rather than on the schema.",
            },
            {
                "q": "Why does app/coach/integration.py take the latest JobMatchScore with ORDER BY computed_at DESC instead of joining all score rows?",
                "a": "Because the score table keeps history across score versions. Joining all of them would return stale versions and duplicate the job in the gap analysis. The scalar select picks one row per job (integration.py, gap_analysis). For many jobs at once, ROW_NUMBER in a CTE would do it in one query.",
            },
            {
                "q": "JobMatchScore's unique constraint is (job_id, profile_id, score_version). What does that say about its grain?",
                "a": "One row per job, per profile, per version - so 'one row per job' is false unless you also pin the version. Any aggregate that assumes one score row per job must filter the version or rank the rows first.",
            },
            {
                "q": "app/domain/matching.py persist_score looks up the row by (job_id, profile_id, score_version) before updating. How does that prevent row multiplication?",
                "a": "It updates the existing version row instead of inserting another, and the unique constraint makes a duplicate impossible even under a race. The join later sees one row per version rather than an ever-growing pile.",
            },
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key from discovered_jobs and aggregates in Python. Why does that avoid the join-multiplication problem?",
                "a": "There is no join at all: one row per active job, then counters per skill. It also loads three columns instead of whole rows - the same 'touch only what you need' idea as a covering index.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a fourth score version for job 1 with score 90 "
            "and predict the naive SUM, COUNT and the latest value before running. Finally rewrite the "
            "latest query with a window function and confirm it returns the same rows."
        ),
        "common_errors": [
            "Aggregating after a join without checking the join's cardinality.",
            "Putting a right-table filter in WHERE when the LEFT JOIN was intentional.",
            "Calling DISTINCT a fix for duplicated rows.",
            "Assuming a foreign key is unique on the referenced side.",
            "Comparing NULL with = instead of IS NULL.",
        ],
        "modifications": [
            "Add a second profile's scores and re-run: the unique constraint now allows two rows per job and version.",
            "Replace the latest-version subquery with ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY version DESC) and filter outside.",
            "Change the left+where query to use NOT EXISTS and compare the result with the LEFT JOIN version.",
        ],
        "challenge": (
            "Take a business question - total score per active job - and write it three ways: naive join, "
            "pre-aggregated join, and correlated subquery. Prove with counts which ones preserve the grain "
            "and compare their plans."
        ),
        "interview": [
            {"q": "Why did my revenue number double after a join?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "LEFT JOIN vs INNER JOIN - and what does a WHERE on the right table do?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you deduplicate a one-to-many join before aggregating?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-window-functions": {
        "depth": "full",
        "intro": (
            "In one sentence: a window function computes for each row using the other rows of its "
            "partition, without collapsing them - and the frame decides exactly which rows it sees. "
            "This topic covers ranking, running totals, latest-per-group, LAG, and the two rules that "
            "cause most window bugs."
        ),
        "what": (
            "A window function is an expression over the set of rows related to the current row. "
            "PARTITION BY resets that set, ORDER BY sequences it, and a frame clause such as ROWS "
            "BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW defines which rows of the partition each "
            "output row can see. It runs after WHERE and GROUP BY, before ORDER BY and LIMIT."
        ),
        "why": (
            "Windows replace self-joins and correlated subqueries for running totals, ranking, "
            "latest-per-group and neighbour comparisons - usually in one pass and much clearer. They "
            "also explain a whole family of bugs: filtering a window in WHERE (not allowed), expecting "
            "RANK to behave like ROW_NUMBER, or getting a peer-inclusive default frame when you meant "
            "physical rows."
        ),
        "where": [
            "Running totals and moving averages",
            "Latest application per job, top-N per group",
            "Deduplicating rows by keeping rank 1",
            "Day-over-day deltas with LAG/LEAD",
            "Gaps and islands, percentiles and cohort ranks",
        ],
        "how": [
            "Remember the logical order: FROM and joins, WHERE, GROUP BY, HAVING, window functions, ORDER BY, LIMIT.",
            "PARTITION BY splits rows into independent groups; numbering and frames restart in each partition.",
            "ORDER BY inside OVER defines the sequence. Without it, order-dependent functions (ROW_NUMBER, LAG) have no defined answer.",
            "The frame: with ORDER BY the default is RANGE UNBOUNDED PRECEDING TO CURRENT ROW, which includes all peers with equal sort keys. ROWS counts physical rows; write the frame explicitly when ties exist.",
            "Ranking: ROW_NUMBER is always 1..n; RANK gives ties the same number and then skips; DENSE_RANK gives ties the same number without gaps.",
            "LAG and LEAD read a neighbour row without a self join; the first row has NULL for LAG.",
            "You cannot reference a window alias in WHERE or reuse it in the same SELECT - wrap it in a CTE and filter outside.",
            "Windows can consume aggregate results: SUM(COUNT(*)) OVER (ORDER BY day) works because GROUP BY runs first.",
        ],
        "tradeoffs": [
            "Window vs GROUP BY: windows keep the detail rows, GROUP BY collapses them; combining both is powerful but the logical order confuses people.",
            "ROW_NUMBER is unique but arbitrary on ties unless you add tie-breakers; RANK and DENSE_RANK are honest about ties but return more rows per rank.",
            "A window sorts each partition: O(n log n), and an index matching (partition, order) can help but the planner may still sort.",
            "The default RANGE frame is right for 'running total including peers' and wrong for 'one row at a time'; explicit ROWS removes the ambiguity.",
            "LAG/LEAD avoid self joins but only for a fixed offset; variable offsets need recursion or a range join.",
            "A window over a huge partition can spill to disk; an indexed top-1 subquery is sometimes cheaper.",
        ],
        "architecture": [
            "input rows -> WHERE / GROUP BY -> window computation (partition, order, frame) -> projected rows -> ORDER BY / LIMIT",
            "ranking functions assign ordinals; aggregate windows compute over the frame; offset functions fetch neighbours",
            "CTE with the window -> outer query filters on the rank (filter after the window)",
        ],
        "worked_example": (
            "Applications 1 and 2 both scored 90 for job 101. ROW_NUMBER, ordered by score then id, "
            "returns 1 and 2; RANK returns 1 and 1; DENSE_RANK returns 1 and 1. The next score, 80, "
            "gets RANK 3 but DENSE_RANK 2 - the gap is the whole difference. The running total for job "
            "101 goes 90, 180, 260 with an explicit ROWS frame. For job 102, LAG returns NULL on the "
            "first row and 4 days on the second, because the dates are 2026-01-05 and 2026-01-09."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    "CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, applied_on TEXT, score INTEGER);"
)
# TODO: insert rows with tied scores and a repeated date
# TODO: print ROW_NUMBER, RANK and DENSE_RANK side by side
# TODO: running total with an explicit ROWS frame
# TODO: latest row per job in a CTE, filter rn = 1 outside
# TODO: LAG for days since the previous application
""",
        "implementation": '''import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, applied_on TEXT, score INTEGER);
    INSERT INTO applications VALUES
        (1, 101, '2026-01-02', 90),
        (2, 101, '2026-01-05', 90),
        (3, 101, '2026-01-08', 80),
        (4, 102, '2026-01-05', 70),
        (5, 102, '2026-01-09', 95);
    """
)

print("ties: id score row_number rank dense_rank")
for row in conn.execute(
    """
    SELECT id, score,
           ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY score DESC, id) AS rn,
           RANK()       OVER (PARTITION BY job_id ORDER BY score DESC) AS rk,
           DENSE_RANK() OVER (PARTITION BY job_id ORDER BY score DESC) AS dr
    FROM applications ORDER BY job_id, id
    """
):
    print(row)

print("running total")
for row in conn.execute(
    """
    SELECT id, job_id, SUM(score) OVER (
        PARTITION BY job_id ORDER BY applied_on
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running
    FROM applications ORDER BY job_id, applied_on
    """
):
    print(row)

print("latest per job")
for row in conn.execute(
    """
    WITH ranked AS (
        SELECT job_id, applied_on, score,
               ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY applied_on DESC, id DESC) AS rn
        FROM applications
    )
    SELECT job_id, applied_on, score FROM ranked WHERE rn = 1 ORDER BY job_id
    """
):
    print(row)

print("gap days")
for row in conn.execute(
    """
    SELECT job_id, applied_on,
           CAST(julianday(applied_on) - julianday(
               LAG(applied_on) OVER (PARTITION BY job_id ORDER BY applied_on)
           ) AS INTEGER) AS gap_days
    FROM applications ORDER BY job_id, applied_on
    """
):
    print(row)''',
        "line_notes": [
            "PARTITION BY job_id restarts numbering for each job; without it the ranks would span jobs.",
            "ROW_NUMBER with DESC, id is the only one of the three guaranteed unique; RANK and DENSE_RANK tie on equal scores.",
            "The explicit ROWS frame makes the running total count physical rows; the default RANGE frame would add every row sharing an applied_on value at once.",
            "The CTE computes rn first; `WHERE rn = 1` must stay outside because WHERE runs before window functions.",
            "ORDER BY applied_on DESC, id DESC makes 'latest' deterministic when dates repeat.",
            "LAG returns NULL on the first row, so the gap is NULL rather than 0 - a subtle difference when you sum gaps.",
        ],
        "expected_output": """ties: id score row_number rank dense_rank
(1, 90, 1, 1, 1)
(2, 90, 2, 1, 1)
(3, 80, 3, 3, 2)
(4, 70, 2, 2, 2)
(5, 95, 1, 1, 1)
running total
(1, 101, 90)
(2, 101, 180)
(3, 101, 260)
(4, 102, 70)
(5, 102, 165)
latest per job
(101, '2026-01-08', 80)
(102, '2026-01-09', 95)
gap days
(101, '2026-01-02', None)
(101, '2026-01-05', 3)
(101, '2026-01-08', 3)
(102, '2026-01-05', None)
(102, '2026-01-09', 4)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A 'latest application per job' dashboard shows two rows for one job. The query used RANK() "
            "instead of ROW_NUMBER() and two applications shared the latest date, so both received rank 1. "
            "Diagnose by selecting the ranking columns next to the ids and looking for duplicated rn values. "
            "Fix it with ROW_NUMBER() plus a deterministic tie-breaker (id DESC), keep the filter outside the "
            "window, and add a check asserting one row per job. If the source really has several rows per date, "
            "decide which one wins - don't let the database decide."
        ),
        "followups": [
            {
                "q": "Why can't I put ROW_NUMBER() in WHERE?",
                "a": "Because WHERE is evaluated before window functions in the logical order; the window doesn't exist yet. Engines reject it - SQLite says 'misuse of window function'. Wrap the query in a CTE or subquery and filter on the alias outside, or use QUALIFY where the engine supports it.",
            },
            {
                "q": "ROW_NUMBER vs RANK vs DENSE_RANK?",
                "a": "With ties: ROW_NUMBER gives every row a distinct number (arbitrary unless you order by a tie-breaker), RANK gives ties the same number and skips the following ones (1,1,3), DENSE_RANK gives ties the same number without gaps (1,1,2). Use ROW_NUMBER for deduplication, RANK/DENSE_RANK for honest standings.",
            },
            {
                "q": "What is the default frame and when does it bite?",
                "a": "With ORDER BY, the default is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, which includes all rows with the same sort key as the current row. A running total over duplicate dates jumps by the whole peer group at once; over unique dates it looks identical to ROWS. Write ROWS explicitly when you mean physical rows.",
            },
            {
                "q": "How do you get the latest row per group without a window function?",
                "a": "A correlated subquery on MAX(date), DISTINCT ON (Postgres), or an indexed ORDER BY ... LIMIT 1 per group. Each works, but the window version is one query for all groups and usually the clearest.",
            },
            {
                "q": "Why window an aggregate like SUM(COUNT(*))?",
                "a": "GROUP BY runs first and produces one row per day with its count; the window then sees those grouped rows and accumulates the counts. It is a running total over daily totals, not over raw applications - which is exactly what a chart wants.",
            },
        ],
        "spoken_answer": (
            "A window function computes across related rows without collapsing them. PARTITION BY defines "
            "the group, ORDER BY defines the sequence, and the frame defines which rows each output row can "
            "see. That frame is the subtle part: with ORDER BY the default is a RANGE frame that includes "
            "peers, so a running total over tied dates jumps all at once unless I write ROWS explicitly. "
            "ROW_NUMBER is unique, RANK skips after ties, DENSE_RANK does not. I use windows for running "
            "totals, top-N per group and deduplication, and I always filter the rank in an outer query, "
            "because WHERE runs before the window exists."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/coding.py, exercise sql-running-total uses SUM(COUNT(*)) OVER (ORDER BY applied_on). Why is that legal?",
                "a": "Because the window is evaluated after GROUP BY: the grouped daily counts are the rows the window accumulates. It is a running total of daily totals, not of raw applications - the distinction the exercise's explanation asks you to make.",
            },
            {
                "q": "Exercise sql-latest-per-job puts ROW_NUMBER in a CTE and filters rn = 1 outside. Why not filter directly?",
                "a": "WHERE runs before window functions, so the rn alias does not exist yet. The CTE materialises the ranking; the outer query is then a plain filter. The exercise also orders by created_at DESC, id DESC so the choice is deterministic when two applications share a timestamp.",
            },
            {
                "q": "app/coach/content/mentor_code.py has a SQL window sample over orders: SUM(amount) OVER (PARTITION BY customer ORDER BY created_at) and RANK() OVER (PARTITION BY customer ORDER BY amount DESC). What would differ between customers?",
                "a": "Each customer's running total restarts, and each customer's amount rank restarts. RANK means two equal amounts from one customer share a rank and the next rank skips - ROW_NUMBER would have given them distinct numbers instead.",
            },
            {
                "q": "app/coach/integration.py picks one score per job with ORDER BY computed_at DESC. When would you replace that with a window?",
                "a": "When you need the latest score for many jobs in one query instead of one scalar per job. ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY computed_at DESC) filtered to rn = 1 does all of them in one pass; the scalar version runs per job.",
            },
            {
                "q": "app/coach/content/sql.py lists 'trying to filter directly on a window function in WHERE' as a misconception for sql-window-functions. How would you fix such a query in this repo's SQLite exercises?",
                "a": "Wrap the SELECT with the window in a CTE and apply the predicate on its alias in the outer SELECT, exactly like sql-latest-per-job. SQLite has no QUALIFY, so the CTE is the portable fix.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then insert one more application with the same "
            "applied_on date as row 2 and compare the running total with the explicit ROWS frame vs the "
            "default frame. Explain the difference before moving on."
        ),
        "common_errors": [
            "Filtering a window function in WHERE instead of an outer query.",
            "Using RANK when deduplication needs ROW_NUMBER.",
            "Forgetting ORDER BY inside OVER for order-dependent functions.",
            "Relying on the default RANGE frame when rows can tie.",
            "Reusing a window alias in the same SELECT.",
        ],
        "modifications": [
            "Replace ROWS with the default frame and re-run after adding a duplicate date.",
            "Add a moving average with ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING.",
            "Compute each application's share of its job's total score with SUM(score) OVER (PARTITION BY job_id).",
        ],
        "challenge": (
            "Given one table of events, produce per user: the latest event, the running count by day, the "
            "gap since the previous event and the rank of each day's count - in one query, and prove the "
            "grain is still one row per event."
        ),
        "interview": [
            {"q": "ROW_NUMBER vs RANK vs DENSE_RANK - give a case for each.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you get the latest row per group?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does my running total jump on tied dates?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-dbms-transactions": {
        "depth": "full",
        "intro": (
            "In one sentence: a transaction is a unit of recovery and visibility - the database sees all "
            "of its writes or none of them, and isolation decides what concurrent work may observe while "
            "it runs. This topic shows atomicity, savepoints, the lost update, and which anomaly each "
            "isolation level actually stops."
        ),
        "what": (
            "A transaction groups statements so they commit or roll back together. ACID: Atomicity (all "
            "or nothing), Consistency (constraints hold), Isolation (concurrent transactions do not see "
            "each other's partial work, to a chosen degree) and Durability (a committed transaction "
            "survives a crash). Isolation is a spectrum, not a boolean."
        ),
        "why": (
            "Without transactions a crash between a debit and a credit loses money; without isolation "
            "two read-modify-write cycles overwrite each other. Every request that touches more than one "
            "row is a transaction whether or not you type BEGIN - and the default isolation level is a "
            "choice you inherit, not one you made."
        ),
        "where": [
            "Money transfer or inventory decrement",
            "Approving an application and writing the audit log together",
            "Batch imports that must resume after one bad row",
            "Schema migrations that must record their version atomically",
            "Booking a seat exactly once under concurrency",
        ],
        "how": [
            "BEGIN starts a transaction; changes go to a log or to new versions, not yet visible to other transactions.",
            "Statements acquire locks or read a snapshot depending on the engine - SQLite locks the database for writes, PostgreSQL uses MVCC.",
            "COMMIT makes every change durable and visible atomically. ROLLBACK discards them.",
            "A constraint violation aborts the statement, but in SQLite the transaction stays open until you roll back - a common surprise in except blocks.",
            "SAVEPOINT names a point inside a transaction; ROLLBACK TO undoes only later work, RELEASE merges it back into the enclosing transaction.",
            "Isolation levels: READ UNCOMMITTED allows dirty reads; READ COMMITTED allows non-repeatable reads and phantoms; REPEATABLE READ takes a stable snapshot (phantom rules differ by engine); SERIALIZABLE makes the outcome equal to some serial order, using locks or abort-on-conflict.",
            "MVCC: readers see a snapshot and do not block writers, writers create new versions, and a long transaction keeps old versions alive (bloat).",
            "Write skew: two transactions read a condition and write disjoint rows; row locks do not cover the predicate, so only SERIALIZABLE or explicit locking prevents it.",
        ],
        "tradeoffs": [
            "Higher isolation prevents more anomalies but increases aborts, lock waits or old-version retention.",
            "Long transactions are convenient but hold locks or snapshots and block vacuum, checkpointing or other writers.",
            "Optimistic concurrency (abort on conflict) avoids waiting but pushes retries into the application; pessimistic locking waits instead.",
            "SQLite serialises writers - WAL lets readers proceed, but there is still one writer at a time.",
            "Savepoints give partial rollback at the cost of nesting complexity and subtle RELEASE semantics.",
            "Batching commits improves throughput and concurrency, but a crash loses the uncommitted batch.",
        ],
        "architecture": [
            "client -> session -> transaction -> write-ahead log or MVCC versions -> commit point -> visibility",
            "isolation level -> anomalies allowed -> mechanism (locks, snapshot, serializable validation, abort)",
            "savepoint -> nested rollback boundary inside the outer transaction",
        ],
        "worked_example": (
            "Account A has 100 and B has 0. A transfer of 150 subtracts from A first; the CHECK "
            "(balance >= 0) fails on the second statement, so the transaction rolls back and the "
            "balances stay 100 and 0 - the credit to B never survives without its debit. In the "
            "lost-update demo both connections read B = 0; the first writes 50 and the second writes 30, "
            "so the final value is 30 instead of the 80 both intended. The atomic UPDATE ... balance + 30 "
            "computes from the current row under the write lock and yields 60."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE accounts (name TEXT PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
conn.execute("INSERT INTO accounts VALUES ('A', 100), ('B', 0)")
# TODO: a transfer that fails halfway and rolls back
# TODO: a savepoint around one bad insert
# TODO: two read-modify-write cycles that lose an update
# TODO: fix it with UPDATE ... balance + ?
""",
        "implementation": '''import sqlite3

URI = "file:txdemo?mode=memory&cache=shared"
keeper = sqlite3.connect(URI, uri=True)
conn = sqlite3.connect(URI, uri=True)
conn.executescript(
    """
    CREATE TABLE accounts (name TEXT PRIMARY KEY, balance INTEGER NOT NULL CHECK (balance >= 0));
    INSERT INTO accounts VALUES ('A', 100), ('B', 0);
    """
)

# 1. Atomicity: one failing statement rolls back the whole transfer.
try:
    with conn:
        conn.execute("UPDATE accounts SET balance = balance - 150 WHERE name = 'A'")
        conn.execute("UPDATE accounts SET balance = balance + 150 WHERE name = 'B'")
except sqlite3.IntegrityError as exc:
    print("rolled back:", exc)
print("balances:", conn.execute("SELECT name, balance FROM accounts ORDER BY name").fetchall())

# 2. Savepoint: keep the good rows, skip the bad one.
conn.execute("CREATE TABLE audit (id INTEGER PRIMARY KEY, note TEXT CHECK (length(note) > 3))")
conn.execute("BEGIN")
for note in ("ok one", "x", "ok two"):
    conn.execute("SAVEPOINT item")
    try:
        conn.execute("INSERT INTO audit (note) VALUES (?)", (note,))
    except sqlite3.IntegrityError:
        conn.execute("ROLLBACK TO item")
        print("skipped:", note)
    conn.execute("RELEASE item")
conn.commit()
print("audit:", conn.execute("SELECT note FROM audit ORDER BY id").fetchall())

# 3. Lost update: two read-modify-write cycles based on the same stale read.
other = sqlite3.connect(URI, uri=True)
mine = conn.execute("SELECT balance FROM accounts WHERE name = 'B'").fetchone()[0]
theirs = other.execute("SELECT balance FROM accounts WHERE name = 'B'").fetchone()[0]
conn.execute("UPDATE accounts SET balance = ? WHERE name = 'B'", (mine + 50,))
conn.commit()
other.execute("UPDATE accounts SET balance = ? WHERE name = 'B'", (theirs + 30,))
other.commit()
print("lost update:", conn.execute("SELECT balance FROM accounts WHERE name = 'B'").fetchone()[0])

# 4. Atomic increment: the database does the arithmetic under its write lock.
conn.execute("UPDATE accounts SET balance = balance + 30 WHERE name = 'B'")
conn.commit()
print("atomic increment:", conn.execute("SELECT balance FROM accounts WHERE name = 'B'").fetchone()[0])

other.close()
conn.close()
keeper.close()''',
        "line_notes": [
            "`with conn:` commits on success, rolls back on an exception and then re-raises - no partial transfer survives.",
            "The CHECK constraint is what fails; the first statement's effect disappears with the rollback.",
            "SAVEPOINT item / ROLLBACK TO item isolates one bad insert, and RELEASE keeps the good ones.",
            "Both read-modify-write cycles read 0 before either writes, so the second write overwrites the first: a lost update.",
            "`balance = balance + 30` is atomic because the engine reads and writes under the same write lock; the client never carries a stale value.",
            "The two connections share one in-memory database; SQLite allows many readers but a single writer at a time.",
        ],
        "expected_output": """rolled back: CHECK constraint failed: balance >= 0
balances: [('A', 100), ('B', 0)]
skipped: x
audit: [('ok one',), ('ok two',)]
lost update: 30
atomic increment: 60""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A payment endpoint double-charges or loses a credit under load. First check the transaction "
            "boundary: are the read and the write in the same transaction, and is the isolation level what "
            "you assume? Reproduce with two connections: read the same row in both, write in both, watch the "
            "lost update. Do not 'fix' it with a sleep or a blind retry. Fixes in order of cost: compute in "
            "one UPDATE, add an idempotency key so retries cannot double-apply, use a conditional "
            "UPDATE ... WHERE version = ? (compare-and-set) or SELECT ... FOR UPDATE, and only then raise "
            "the isolation level and handle serialization failures with an explicit retry."
        ),
        "followups": [
            {
                "q": "What is the difference between a dirty read and a non-repeatable read?",
                "a": "A dirty read sees another transaction's uncommitted data - it may still roll back, so you acted on a value that never existed. A non-repeatable read sees committed data change between two reads in the same transaction: the first read was real, the second differs. READ COMMITTED stops the first, not the second.",
            },
            {
                "q": "Does REPEATABLE READ prevent phantoms?",
                "a": "It depends on the engine. The standard allows phantoms at REPEATABLE READ. PostgreSQL implements it as snapshot isolation, so a repeated range query sees the same rows. MySQL InnoDB adds next-key locks for some statements. SERIALIZABLE is the only level where you can stop reasoning about the engine's quirks.",
            },
            {
                "q": "Why is SERIALIZABLE correct even though it aborts transactions?",
                "a": "It allows only outcomes equivalent to some serial order. When it detects a cycle it aborts one transaction instead of committing an impossible interleaving. Correctness moves to the application only in that you must retry the aborted one - the retried transaction still sees a consistent database.",
            },
            {
                "q": "What is write skew?",
                "a": "Two transactions each read a condition, then write disjoint rows such that both writes together violate it. Classic example: two doctors each check 'two are on call', each goes off call, and one doctor is left. Row locks don't conflict because the rows differ. SERIALIZABLE or a materialised conflict (a row both must update) prevents it.",
            },
            {
                "q": "Why not wrap everything in one big transaction?",
                "a": "It holds locks or a snapshot for the whole time, blocks other writers, keeps old versions alive, and one failure discards all the work. Keep transactions short, and use savepoints or idempotent batch commits when you need partial progress.",
            },
        ],
        "spoken_answer": (
            "A transaction is all-or-nothing recovery plus a visibility rule. Atomicity means a failed "
            "statement cannot leave half a transfer; isolation means concurrent work sees a controlled "
            "view. Isolation is a spectrum: READ COMMITTED stops dirty reads but allows non-repeatable "
            "reads and phantoms; REPEATABLE READ gives a snapshot; SERIALIZABLE is equivalent to some "
            "serial order and pays with aborts. The bug I see most is the lost update: two clients read "
            "the same value and both write back read-plus-delta. The fix is to let the database do the "
            "arithmetic in one UPDATE, or compare-and-set on a version. Long transactions are the other "
            "trap - they block writers and retain old versions."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope commits after the yield and rolls back on an exception. Why a context manager instead of commit calls everywhere?",
                "a": "It makes the transaction boundary structural: every caller gets commit-on-success, rollback-on-error and close in one place. A forgotten rollback in an except block is exactly how half-committed state happens.",
            },
            {
                "q": "app/pipeline.py wraps each job preparation in `with session.begin_nested():`. What does that map to in SQL?",
                "a": "A SAVEPOINT. If one job raises, only the work since the savepoint is rolled back; the outer run keeps its earlier jobs and continues with the next one. The surrounding try/except logs the failure - the same pattern as the savepoint demo.",
            },
            {
                "q": "app/db/base.py sets journal_mode=WAL, foreign_keys=ON and busy_timeout=30000 on every SQLite connection. What does each buy?",
                "a": "WAL lets readers proceed while a writer works instead of blocking each other; foreign_keys=ON enforces the declared relations (SQLite defaults to off); busy_timeout makes a writer wait up to 30 seconds for the lock instead of failing with 'database is locked' immediately.",
            },
            {
                "q": "app/pipeline.py scores jobs with commit_every=100. Why not one transaction for the whole run?",
                "a": "SQLite has one writer, so a long write transaction blocks dashboard approvals and other requests. Batched commits release the lock periodically and cap what a crash can lose - the classic durability/throughput trade-off.",
            },
            {
                "q": "app/db/base.py init_db runs create_all and the migration inserts inside `with engine.begin() as conn:`. Why?",
                "a": "One transaction covers the schema changes and the schema_migrations rows, so a failure cannot leave a version recorded for a migration that did not apply. DDL transactionality depends on the engine, but the recorded state and the statements are grouped deliberately.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then make the atomic increment run twice in parallel-ish "
            "fashion from both connections and explain why it still cannot lose an update. Finally remove "
            "the CHECK constraint and describe what the first transfer would do instead of rolling back."
        ),
        "common_errors": [
            "Assuming every statement is atomic across a multi-step operation.",
            "Leaving a transaction open after a caught constraint error.",
            "Doing read-modify-write in Python when the database can do it in one UPDATE.",
            "Using a higher isolation level without retrying serialization failures.",
            "Holding a transaction open while calling an external API or sending email.",
        ],
        "modifications": [
            "Add a second bad row to the savepoint loop and confirm both are skipped.",
            "Replace the lost-update write with a conditional UPDATE ... WHERE balance = ? and observe the 0-row result.",
            "Set busy_timeout=0 in both connections and force overlapping write transactions to see the lock error.",
        ],
        "challenge": (
            "Implement a transfer endpoint that is correct under retries: idempotency key, one UPDATE per "
            "leg or a stored procedure, explicit serialization retry, and a test that runs two transfers "
            "concurrently without losing either."
        ),
        "interview": [
            {"q": "Explain the isolation levels and the anomalies they stop.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a lost update?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is write skew and how do you prevent it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-chunking": {
        "depth": "full",
        "intro": (
            "In one sentence: chunking chooses the unit of retrieval, and every choice trades precise "
            "matching against enough context to answer. This lesson measures the trade on a real "
            "handbook: a needle split by a fixed window, an overlap that repairs it for a price, and "
            "structure-aware chunks that keep both meaning and metadata."
        ),
        "what": (
            "A chunk is the text unit that gets embedded, indexed and returned. Its size and boundaries "
            "decide what can be retrieved at all: if the answer is split across two chunks, neither "
            "embedding contains it. Chunking is a retrieval design decision, not a preprocessing detail."
        ),
        "why": (
            "RAG quality is bounded by retrieval. Small chunks match precisely but lose context; large "
            "chunks carry context but dilute the vector and waste prompt tokens. Overlap repairs boundary "
            "cuts by duplicating text. Structure - headings, tables, code - is free metadata and usually "
            "the best boundary. Every choice must be measured with retrieval metrics, not judged by how "
            "the chunks look."
        ),
        "where": [
            "Handbook and PDF ingestion",
            "Code documentation and API references",
            "Chat transcripts and support tickets",
            "Contracts and policies where a clause must stay whole",
            "Tables and logs that lose meaning when split blindly",
        ],
        "how": [
            "Normalise first: strip HTML, collapse whitespace, keep paragraph breaks (app/domain/text.py clean_text).",
            "Pick a unit: characters, words or tokens. Token counts are what the model and the embedding limit charge, so production sizes are in tokens.",
            "Split: fixed windows slide by size - overlap; recursive splitting tries paragraph, sentence, word in that order; structure-aware splitting uses headings, tables and code fences.",
            "Attach metadata: source, section, page, position and parent id. It costs nothing at chunk time and enables filters, citations and debugging.",
            "Choose overlap smaller than the size, or the step is zero and the loop never advances - the rag-chunk exercise validates 0 <= overlap < size.",
            "Measure: build a small labelled set, compute recall@k, and check whether the chunk containing the answer is retrieved at all.",
            "Iterate: match chunk size to question granularity. A question about one policy line wants a small chunk; a question about a whole procedure wants the parent section.",
        ],
        "tradeoffs": [
            "Small vs large chunks: precision vs context; small-to-big (retrieve small, return the parent) is the usual compromise.",
            "Overlap repairs boundary cuts but duplicates text: a bigger index, near-duplicate results and more prompt tokens.",
            "Structure-aware splitting is best when structure exists; fixed windows are the fallback for plain prose.",
            "Semantic chunking groups by embedding shift, but costs an embedding call per sentence and its boundaries are harder to explain.",
            "One global size is simple; per-document-type sizes work better but add configuration and drift.",
            "Storing the full document next to the chunks duplicates storage but allows parent expansion and re-chunking without re-ingestion.",
        ],
        "architecture": [
            "document -> normalise -> splitter (size, overlap, boundaries) -> chunks with metadata -> embedding model -> index",
            "query -> embedding -> top-k chunks -> optional parent expansion -> prompt",
            "evaluation: labelled (question, relevant chunk ids) -> recall@k, MRR, nDCG",
        ],
        "worked_example": (
            "The handbook has 37 words. With size 8 and no overlap it becomes 5 chunks and the phrase "
            "'capped at 1200' falls across a boundary - no chunk contains it. With overlap 2 it becomes "
            "7 chunks and 48 emitted words (11 duplicated), and the phrase is intact in chunk 3. "
            "Heading-aware splitting gives 3 chunks keyed Leave, Expenses and Laptops, with no duplicated "
            "words, and the phrase sits inside the Expenses chunk; the heading is metadata for free."
        ),
        "skeleton": """DOC = "# Handbook\\n## Leave\\nCasual leave is 12 days.\\n## Expenses\\nMeals are capped at 1200 INR per day."

# TODO: fixed windows with size and overlap
# TODO: heading-aware split that keeps the heading as metadata
# TODO: search a needle across chunks and report where it lands
""",
        "implementation": '''DOC = """# Handbook
## Leave
Casual leave is 12 days. Sick leave is 10 days.
## Expenses
Submit expenses within 30 days. Meals are capped at 1200 INR per day.
## Laptops
Laptops are replaced every three years."""

NEEDLE = "capped at 1200"


def fixed(text, size, overlap):
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step)]


def by_heading(text):
    chunks = []
    heading, body = None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if heading:
                chunks.append({"heading": heading, "text": " ".join(body)})
            heading, body = line[3:].strip(), []
        elif heading:
            body.append(line.strip())
    if heading:
        chunks.append({"heading": heading, "text": " ".join(body)})
    return chunks


for size, overlap in ((8, 0), (8, 2)):
    chunks = fixed(DOC, size, overlap)
    found = [i for i, c in enumerate(chunks) if NEEDLE in c.lower()]
    emitted = sum(len(c.split()) for c in chunks)
    print(f"fixed size={size} overlap={overlap}: {len(chunks)} chunks, {emitted} words emitted, needle at {found}")

structured = by_heading(DOC)
print("heading chunks:", [(c["heading"], len(c["text"].split())) for c in structured])
print("needle in heading:", [c["heading"] for c in structured if NEEDLE in c["text"].lower()])''',
        "line_notes": [
            "`step = size - overlap` is the invariant: overlap must be strictly smaller than size or the loop never advances.",
            "The fixed splitter counts words only; it has no idea that 'capped at 1200' is one idea.",
            "The needle search is a crude recall@k proxy: can any retrieved chunk even contain the answer?",
            "Overlap 2 duplicates 11 words - index size and near-duplicate hits grow with it.",
            "by_heading keeps the heading as metadata instead of repeating it in every chunk's text.",
            "Heading chunks have no overlap cost, but a section longer than the embedding limit still needs a second split.",
        ],
        "expected_output": """fixed size=8 overlap=0: 5 chunks, 37 words emitted, needle at []
fixed size=8 overlap=2: 7 chunks, 48 words emitted, needle at [3]
heading chunks: [('Leave', 10), ('Expenses', 13), ('Laptops', 6)]
needle in heading: ['Expenses']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A question about the meal cap returns the leave section. First print the retrieved chunks with "
            "ids and scores: either the answer chunk exists but is not retrieved, or it does not exist "
            "because the sentence was split. Search the raw document for the needle, then search every "
            "chunk. If no chunk contains it, chunking is the bug, not the embedding. Fix with structure-aware "
            "boundaries or overlap, re-index, and re-run both the failing question and a control question. "
            "Do not raise top-k to hide a missing chunk."
        ),
        "followups": [
            {
                "q": "How do you choose chunk size?",
                "a": "Match the granularity of the questions, then measure. A common starting range is a few hundred tokens with 10-20% overlap, but the only defensible answer is a labelled query set and recall@k across a few sizes. One global size is a default, not a decision.",
            },
            {
                "q": "Why not just embed the whole document?",
                "a": "One vector averages many ideas, so retrieval cannot point at the passage that answers the question, and the context budget is wasted on irrelevant text. Chunking exists to make retrieval precise; parent-child retrieval then restores the surrounding context.",
            },
            {
                "q": "What is semantic chunking and when is it worth it?",
                "a": "Split where consecutive sentences' embeddings diverge, so each chunk stays on one topic. It costs an embedding call per sentence and its boundaries are harder to explain than headings, so it is worth it for unstructured prose without reliable structure.",
            },
            {
                "q": "How do tables and code need different handling?",
                "a": "Never split a table row from its header; serialise tables as markdown or records, one row per record. Split code by function or class, not by bytes. Both have structure that a fixed word window destroys.",
            },
            {
                "q": "How does overlap interact with deduplication?",
                "a": "Overlapping chunks are near-duplicates: the same passage can occupy several top-k slots. Deduplicate by parent or section before filling the prompt, or apply MMR to diversify. Overlap should be tuned with that cost visible, not maximised.",
            },
        ],
        "spoken_answer": (
            "Chunking decides the retrieval unit, so it decides what can ever be found. I normalise the "
            "text first, then choose boundaries: headings and tables where structure exists, fixed windows "
            "with overlap when it does not. Small chunks retrieve precisely but may lack context; large "
            "chunks carry context but dilute the vector - small-to-big is the usual compromise. Overlap "
            "repairs sentences cut at a boundary, at the price of duplicated text and near-duplicate hits. "
            "Every chunk carries source, section and position metadata for citations and filters. And I "
            "judge the strategy with recall@k on labelled questions, not by eyeballing chunks: if the "
            "answer is split, no embedding can retrieve it."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py exercise rag-chunk validates 0 <= overlap < size and steps by size - overlap. Why enforce that?",
                "a": "If overlap equals size the step is zero and the loop never advances; a negative step or negative overlap is nonsense. The validation turns an infinite loop into a ValueError. The exercise's own note says production chunking should use tokens and document structure rather than words.",
            },
            {
                "q": "Exercise rag-markdown-chunks splits on '## ' and returns {'heading', 'body'} dicts. What does that buy over a fixed window?",
                "a": "One idea per chunk plus free metadata: the heading is the section title, usable for citations and filters. Sections longer than the embedding limit still need a secondary split, which is exactly the precision-context trade-off.",
            },
            {
                "q": "app/domain/text.py clean_text strips HTML, unescapes entities and collapses whitespace. Why does that matter before chunking?",
                "a": "Word counts, overlap and boundaries are computed on whatever you feed the splitter. HTML tags and runs of spaces inflate the count and split mid-sentence. Normalising first makes size and overlap mean what they say - the same three lines of text without tags.",
            },
            {
                "q": "app/domain/text.py compact(limit=400) truncates with an ellipsis. Why is that not chunking?",
                "a": "Truncation discards the tail: there is nothing to retrieve it from later. Chunking keeps every part, just in smaller units. compact is a display helper, and confusing it with chunking is how content silently disappears from an index.",
            },
            {
                "q": "app/coach/content/python.py, topic python-file-handling, lists 'streaming a PDF-derived text file into chunks for embedding' as a real use. Why stream instead of reading it all?",
                "a": "A PDF's text can be large and the chunks are independent, so reading line by line bounds peak memory. The same generator pattern feeds the embedding step in batches - chunking and streaming are the same pipeline decision about how much text is in memory at once.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set overlap to 8 with size 8 and explain the failure "
            "before fixing it. Finally change the needle to a phrase near the start of the Expenses section "
            "and compare fixed vs heading chunks."
        ),
        "common_errors": [
            "Chunking by characters when the limit is measured in tokens.",
            "Splitting tables and code blocks blindly.",
            "Overlap equal to or larger than the chunk size.",
            "No metadata, so citations and filters are impossible later.",
            "Tuning chunk size by reading a few chunks instead of measuring retrieval.",
        ],
        "modifications": [
            "Add a sentence-boundary splitter and compare its chunk count with the fixed windows.",
            "Attach source and position metadata to each heading chunk and print it.",
            "Double the document and re-check which strategy keeps the needle retrievable.",
        ],
        "challenge": (
            "Take this handbook, a labelled set of five questions, and three chunking strategies. Compute "
            "recall@2 for each, explain which failure is a chunking failure and which is an embedding "
            "failure, and propose the smallest change that fixes the worst case."
        ),
        "interview": [
            {"q": "How do you choose chunk size and overlap?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can RAG miss an answer that is in the document?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What metadata would you store with each chunk?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-embeddings": {
        "depth": "full",
        "intro": (
            "In one sentence: an embedding maps an item to a vector so that similarity of meaning becomes "
            "geometry - and the metric you choose decides what 'close' means. This lesson shows cosine "
            "against dot product and Euclidean distance, why normalisation matters, what a zero vector "
            "does, and how ranking changes with the metric."
        ),
        "what": (
            "An embedding is a fixed-length vector produced by a model trained so related inputs land near "
            "each other. Retrieval compares a query vector with document vectors using cosine, dot product "
            "or Euclidean distance. The vector is a lossy summary: it keeps what the model was trained to "
            "encode and drops the rest - exact ids, negation and numbers often survive poorly."
        ),
        "why": (
            "Every vector database, semantic search feature and RAG pipeline rests on this. The common "
            "bugs are mixing models, forgetting to normalise, comparing vectors of different dimensions "
            "and treating a similarity as a probability. Knowing the geometry makes those bugs visible "
            "instead of mysterious."
        ),
        "where": [
            "Semantic search and RAG retrieval",
            "Near-duplicate detection and deduplication",
            "Recommendation and clustering",
            "Text classification and zero-shot labelling",
            "Anomaly detection over embedded records",
        ],
        "how": [
            "The model tokenises the input, encodes it, and pools (CLS or mean) to one vector of dimension d.",
            "Training shapes the space: contrastive objectives pull paraphrases together and push unrelated pairs apart.",
            "Cosine is the angle: dot(a, b) / (|a| |b|), range [-1, 1], magnitude-invariant.",
            "Dot product includes magnitude: a longer vector can win on length alone. If both are unit-normalised, dot equals cosine.",
            "Euclidean distance is ||a - b||; for unit vectors it is monotonically related to cosine (d^2 = 2 - 2 cos).",
            "Ranking scores every candidate, sorts descending and breaks ties deterministically; top-k is the retrieval result.",
            "The query must use the same model, preprocessing and dimension as the documents; zip() silently truncates mismatched lengths, so validate first.",
        ],
        "tradeoffs": [
            "Cosine ignores magnitude - good for text length, bad if magnitude carries confidence.",
            "Dot product is cheaper (no norms) and can learn magnitude if trained for it, but needs normalisation to behave like cosine.",
            "Euclidean is intuitive and standard for clustering, but is scale-sensitive.",
            "Higher dimension captures more but costs storage and d comparisons per candidate.",
            "Approximate nearest neighbours trade recall for speed; exact search is O(n * d).",
            "One vector per document is cheap but cannot represent several aspects - hence chunked or multi-vector embeddings.",
        ],
        "architecture": [
            "text -> tokenizer -> encoder -> pooling -> vector (d dimensions) -> normalise -> index",
            "query -> same pipeline -> similarity (cosine, dot or L2) -> top-k -> optional rerank",
            "storage: n vectors * d floats, plus an ANN index for speed",
        ],
        "worked_example": (
            "[1,0] vs [10,0] has cosine 1.0 but dot product 10; [1,1] vs [2,2] behaves the same way. "
            "The query [1,0] ranks a=[1,0] and b=[10,0] tied by cosine, but Euclidean puts a first and "
            "b last. The vector [0,0] has no direction, so its cosine is defined as 0 instead of dividing "
            "by zero. And cosine([1,0,0], [1,0]) returns 1.0 only because zip drops the third dimension - "
            "a silent bug, not a real match."
        ),
        "skeleton": """import math

def cosine(a, b):
    # TODO: guard the zero vector, then divide the dot by both norms
    ...

def top_k(query, docs, k):
    # TODO: score, sort with a deterministic tie-break, slice
    ...

print(cosine([1, 0], [0, 1]))
""",
        "implementation": """import math


def norm(v):
    return math.sqrt(sum(x * x for x in v))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cosine(a, b):
    na, nb = norm(a), norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return dot(a, b) / (na * nb)


print("cosine ignores magnitude, dot does not")
for a, b in (([1, 0], [1, 0]), ([1, 0], [10, 0]), ([1, 1], [2, 2]),
             ([1, 0], [0, 1]), ([1, 0], [-1, 0]), ([0, 0], [1, 1])):
    print(f"{a} vs {b}: cosine={round(cosine(a, b), 3)} dot={dot(a, b)}")

a, b = [3, 4], [4, 3]
unit_a = [x / norm(a) for x in a]
unit_b = [x / norm(b) for x in b]
print("normalised dot == cosine:", round(dot(unit_a, unit_b), 6), round(cosine(a, b), 6))

print("ranking depends on the metric")
query = [1, 0]
docs = {"a": [1, 0], "b": [10, 0], "c": [1, 1], "d": [0, 1]}
by_cosine = sorted(docs, key=lambda k: (-cosine(query, docs[k]), k))
by_euclid = sorted(docs, key=lambda k: (math.dist(query, docs[k]), k))
print("cosine:", by_cosine)
print("euclid:", by_euclid)

print("dimension mismatch is silent:", round(cosine([1, 0, 0], [1, 0]), 3))""",
        "line_notes": [
            "The zero-vector guard is not cosmetic: dividing by a zero norm raises or returns NaN.",
            "Scaling a vector leaves cosine unchanged but scales the dot product - the [1,0] vs [10,0] line proves it.",
            "Normalising first turns cosine into a plain dot product, which is why vector databases ask for unit vectors.",
            "The two rankings differ only because Euclidean is magnitude-sensitive; cosine ties a and b.",
            "The last line is a bug demo: zip stops at the shorter vector, so a dimension mismatch is silently accepted.",
        ],
        "expected_output": """cosine ignores magnitude, dot does not
[1, 0] vs [1, 0]: cosine=1.0 dot=1
[1, 0] vs [10, 0]: cosine=1.0 dot=10
[1, 1] vs [2, 2]: cosine=1.0 dot=4
[1, 0] vs [0, 1]: cosine=0.0 dot=0
[1, 0] vs [-1, 0]: cosine=-1.0 dot=-1
[0, 0] vs [1, 1]: cosine=0.0 dot=0
normalised dot == cosine: 0.96 0.96
ranking depends on the metric
cosine: ['a', 'b', 'c', 'd']
euclid: ['a', 'c', 'd', 'b']
dimension mismatch is silent: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Semantic search returns nonsense after an embedding model upgrade. First check that query and "
            "documents were embedded with the same model and dimension - compare len(vector) and a stored "
            "model name. Then check normalisation: if the index stores unit vectors but the query is not "
            "normalised, dot product is no longer cosine. Then check the zero vector (empty or stopword-only "
            "document) and whether it dominates. Reproduce with a fixed query and a handful of documents, "
            "print scores for the known-relevant one, and only then change the model or metric. Keep a small "
            "golden set so the next upgrade is measurable."
        ),
        "followups": [
            {
                "q": "Cosine vs dot product - when do they differ?",
                "a": "They differ exactly when magnitudes differ: cosine divides them out. They rank identically if all vectors are normalised. Otherwise dot product rewards long vectors, which may or may not be what you want - never assume the two are interchangeable.",
            },
            {
                "q": "Why must the query and document embedding model match?",
                "a": "Each model defines its own space and dimension. A query from model B compared with documents from model A is geometrically meaningless even if the dimensions happen to match. Same model, same version, same preprocessing - store the model name with the index.",
            },
            {
                "q": "Is cosine similarity a probability?",
                "a": "No. It ranges from -1 to 1, is not calibrated and does not sum to one over candidates. A threshold on cosine is a ranking cutoff you tuned, not a confidence. If you need a probability, calibrate on labelled data.",
            },
            {
                "q": "What does a negative cosine mean?",
                "a": "The vectors point in opposite directions - more dissimilar than orthogonal. Many text embedding models rarely produce it, but it is legal and should not be clamped silently: clamping changes the ranking.",
            },
            {
                "q": "How would you choose an embedding model or dimension?",
                "a": "Evaluate on your own labelled retrieval set with recall@k and nDCG, then weigh storage, latency and cost per dimension. Domain and language matter more than leaderboard position; a smaller model that is fine-tuned for your data can beat a bigger general one.",
            },
        ],
        "spoken_answer": (
            "An embedding is a vector where meaning becomes geometry, and the metric defines what close "
            "means. Cosine measures the angle and ignores magnitude; dot product includes magnitude, so it "
            "equals cosine only after normalisation; Euclidean is scale-sensitive. I always normalise when "
            "the index expects unit vectors, guard the zero vector, and validate dimensions - zip silently "
            "truncates, so a mismatch looks like a perfect match. The vector is lossy: exact ids, negation "
            "and numbers survive poorly, which is why hybrid search exists. And a similarity is a ranking "
            "score, not a probability. I evaluate a model on my own labelled queries rather than trusting "
            "a leaderboard."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py exercise rag-cosine raises on a length mismatch and returns 0.0 for zero vectors. Why both?",
                "a": "The length check turns a silent zip truncation into an error - the bug demonstrated at the end of the lesson. The zero guard avoids division by zero; a zero vector has no direction, so 0.0 is an honest 'no similarity' rather than NaN.",
            },
            {
                "q": "Exercise rag-normalize-embeddings scales each vector to unit length, keeps zero vectors zero and rounds to 6 decimals. Why is rounding only for display?",
                "a": "It says so explicitly: rounding is for test stability, not for stored values. Unit length makes dot product equal cosine; rounding the stored vector introduces a small error in every future comparison.",
            },
            {
                "q": "Exercise rag-top-k sorts by (-similarity, doc_id). Why the doc_id tie-break?",
                "a": "Equal scores otherwise come back in arbitrary order, so two runs of the same experiment disagree. A deterministic tie-break makes evaluation reproducible - and its test cases include tied vectors exactly to force that decision.",
            },
            {
                "q": "app/coach/skills.py DEFAULT_SYNONYMS maps 'SQL' to postgres/mysql/sqlite and 'Vector search' to faiss/chromadb/pgvector. What does that achieve, and what does an embedding add?",
                "a": "The synonym table is lexical recall: it knows the aliases a human listed. An embedding generalises to paraphrases nobody listed, but it can miss exact ids and needs a model, index and drift monitoring. That is the hybrid argument: keep the exact map, add the vector for the rest.",
            },
            {
                "q": "app/domain/text.py _term_pattern adds word boundaries for short tokens like 'ai' so it does not match 'email'. What does that say about naive token matching?",
                "a": "Substring matching has false positives that exact-token matching removes. Embeddings have the opposite profile - fuzzy by design - which is why lexical matching is still used for short, high-precision terms such as skills and codes.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a fifth document [2, 2] and predict both rankings "
            "before running. Finally normalise every vector and show that the cosine ranking is unchanged "
            "while the Euclidean one may move."
        ),
        "common_errors": [
            "Mixing embeddings from two different models.",
            "Comparing unnormalised vectors with a dot-product index.",
            "Treating cosine as a probability or a fixed threshold.",
            "Forgetting the zero vector.",
            "Assuming a cosine tie means equally relevant documents.",
        ],
        "modifications": [
            "Add a length check to cosine that raises ValueError like rag-cosine does.",
            "Implement top_k(query, docs, k) with a deterministic tie-break and print the ranking.",
            "Replace cosine with Euclidean on unit vectors and show the order is identical.",
        ],
        "challenge": (
            "Build a tiny semantic search over a dozen sentences with a hand-made embedding, then show one "
            "query where cosine and dot product disagree and explain exactly which document length caused it."
        ),
        "interview": [
            {"q": "Cosine vs dot product - which does your vector index use and why?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why must the embedding model for queries and documents be the same?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When do embeddings fail and what do you do about it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-semantic-search": {
        "depth": "full",
        "intro": (
            "In one sentence: hybrid retrieval runs a lexical and a semantic retriever, fuses their "
            "rankings, and spends a reranker on the shortlist where precision matters. This lesson builds "
            "BM25, a dense stand-in, reciprocal rank fusion and a cross-encoder-style reranker on a small "
            "corpus, and shows one query where each stage wins."
        ),
        "what": (
            "Hybrid retrieval combines sparse lexical scoring (BM25: exact terms, ids, codes) with dense "
            "semantic scoring (embedding cosine: paraphrase). Fusion merges the ranked lists - usually "
            "with reciprocal rank fusion, which uses ranks only - and a reranker rescores the top "
            "candidates jointly with the query before the final k reach the prompt."
        ),
        "why": (
            "Lexical and dense retrievers fail differently: BM25 misses paraphrase and synonyms, "
            "embeddings miss rare codes, numbers and names. Fusing is more robust than picking one, and "
            "reranking fixes the top of the list where the answer lives. This is the standard production "
            "shape for search and RAG, and each stage has its own failure mode to measure."
        ),
        "where": [
            "Support ticket search",
            "Product search with brand names and intent",
            "Code and error-message search",
            "Enterprise knowledge bases",
            "RAG over technical documentation",
        ],
        "how": [
            "First stage, lexical: BM25 over an inverted index; score = sum of idf * tf(k1+1) / (tf + k1(1 - b + b * dl/avgdl)). k1 saturates term frequency, b normalises length.",
            "First stage, dense: embed the query and documents, take cosine top-n. Here a synonym-expanded bag of words stands in for a trained model.",
            "Fuse: RRF adds 1/(k + rank) for every list; k = 60 damps the top; no score calibration is needed.",
            "Alternative fusion: min-max normalise each list and blend with a weight - interpretable, but the normalisation depends on the candidate set.",
            "Rerank: a cross-encoder reads (query, document) together and scores relevance. It is expensive per pair, so only the top 20-50 are reranked.",
            "Cut to the final k for the prompt, keeping ids so citations point at the right chunk.",
            "Evaluate each stage: recall@k of the first stage, nDCG after reranking. A reranker cannot recover a document the first stage never retrieved.",
        ],
        "tradeoffs": [
            "Latency budget: BM25 and ANN are milliseconds, reranking is tens of milliseconds per candidate - rerank fewer when the budget is tight.",
            "RRF is robust but discards score magnitude; weighted fusion keeps magnitude but needs calibration data.",
            "Dense-only is simpler but fails on ids and codes; lexical-only fails on paraphrase.",
            "Reranker accuracy vs cost: cross-encoders are strong but cannot pre-filter the corpus.",
            "More candidates raise recall and rerank cost - measure the curve instead of guessing.",
            "Metadata filters before retrieval shrink the candidate set but can exclude the answer when the filter is wrong.",
        ],
        "architecture": [
            "offline: documents -> tokens -> inverted index (BM25) and vectors -> ANN index",
            "online: query -> [BM25 list, dense list] -> fusion (RRF) -> shortlist -> reranker -> top-k -> prompt",
            "evaluation: labelled queries -> recall@k per retriever, nDCG@k after fusion and after rerank",
        ],
        "worked_example": (
            "Query ERR_429: BM25 returns d1 because the code is one token; the dense side returns nothing "
            "because its toy vocabulary has no code tokens. Query 'forgot signin': BM25 returns nothing - "
            "neither word appears in the corpus - while the dense side returns d6, d5, d2 through synonym "
            "expansion. Query 'password policy': both retrievers put d5 first because it repeats "
            "'password' three times, RRF agrees, but the reranker sees that d3 contains the exact phrase "
            "and promotes it to first - a first-stage ranking error that only the joint query-document "
            "score can fix."
        ),
        "skeleton": """DOCS = {"d1": "Rate limiting returns ERR_429.", "d2": "Reset your password."}

# TODO: BM25 with k1 and b over DOCS
# TODO: a dense cosine score as the second retriever
# TODO: reciprocal rank fusion of the two rankings
# TODO: rerank the fused shortlist
""",
        "implementation": """import math
from collections import Counter

DOCS = {
    "d1": "Rate limiting returns ERR_429 when the quota is exhausted.",
    "d2": "To reset your password open settings and choose security.",
    "d3": "The password policy requires twelve characters.",
    "d4": "Quota errors: the API answers 429 with a Retry-After header.",
    "d5": "Password rules: password length, password history, policy links.",
    "d6": "A 429 on login means too many password attempts.",
}


def tokens(text):
    return [t.strip(".,:;!?()").lower() for t in text.split()]


TOKENIZED = {doc_id: tokens(text) for doc_id, text in DOCS.items()}
N = len(DOCS)
AVG_LEN = sum(len(t) for t in TOKENIZED.values()) / N
DF = Counter(term for toks in TOKENIZED.values() for term in set(toks))


def bm25(query, doc_id, k1=1.5, b=0.75):
    toks = TOKENIZED[doc_id]
    score = 0.0
    for term in tokens(query):
        tf = toks.count(term)
        if not tf:
            continue
        idf = math.log(1 + (N - DF[term] + 0.5) / (DF[term] + 0.5))
        score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(toks) / AVG_LEN))
    return score


SYNONYMS = {
    "login": ["password", "account", "signin"],
    "signin": ["login", "password"],
    "forgot": ["reset", "change"],
    "quota": ["limit", "rate"],
}
VOCAB = sorted(
    {t for toks in TOKENIZED.values() for t in toks if t.isalpha()}
    | {s for syns in SYNONYMS.values() for s in syns}
)


def vector(text):
    counts = Counter()
    for term in tokens(text):
        for t in [term, *SYNONYMS.get(term, [])]:
            if t in VOCAB:
                counts[t] += 1
    vec = [counts[t] for t in VOCAB]
    length = math.sqrt(sum(x * x for x in vec))
    return [x / length for x in vec] if length else vec


DOC_VECS = {doc_id: vector(text) for doc_id, text in DOCS.items()}


def ranked(scores):
    return [doc for doc, score in sorted(scores, key=lambda pair: (-pair[1], pair[0])) if score > 0]


def bm25_ranking(query):
    return ranked([(doc, bm25(query, doc)) for doc in DOCS])


def dense_ranking(query):
    q = vector(query)
    return ranked([(doc, sum(x * y for x, y in zip(q, DOC_VECS[doc]))) for doc in DOCS])


def rrf(*rankings, k=60):
    total = Counter()
    for ranking in rankings:
        for position, doc in enumerate(ranking, 1):
            total[doc] += 1 / (k + position)
    return [doc for doc, _ in sorted(total.items(), key=lambda pair: (-pair[1], pair[0]))]


def rerank(query, candidates):
    phrase = " ".join(tokens(query))
    terms = set(tokens(query))

    def score(doc):
        text = DOCS[doc].lower()
        return 2 * len(terms & set(tokens(text))) + (3 if phrase in text else 0)

    scored = [(doc, score(doc)) for doc in candidates]
    return [doc for doc, _ in sorted(scored, key=lambda pair: -pair[1])]


for query in ("ERR_429", "forgot signin", "password policy"):
    lexical = bm25_ranking(query)
    dense = dense_ranking(query)
    fused = rrf(lexical, dense)
    print(f"query: {query}")
    print(f"  bm25  : {lexical[:3]}")
    print(f"  dense : {dense[:3]}")
    print(f"  rrf   : {fused[:3]}")
    print(f"  rerank: {rerank(query, fused[:3])}")""",
        "line_notes": [
            "BM25's idf is positive only because of the +1 inside the log; without it, very common terms get negative weights.",
            "The dense side ignores non-alphabetic tokens, which is exactly why error codes need the lexical side.",
            "Vectors are L2-normalised, so the dot product is the cosine; a zero vector stays zero and scores 0.",
            "`ranked` drops zero scores: a retriever with no opinion should not contribute a fake ranking.",
            "RRF uses positions only, so a BM25 score of 12 and a cosine of 0.8 can be fused without a shared scale.",
            "The reranker sees query and document together - here term coverage plus an exact-phrase bonus - and only reorders the fused shortlist.",
        ],
        "expected_output": """query: ERR_429
  bm25  : ['d1']
  dense : []
  rrf   : ['d1']
  rerank: ['d1']
query: forgot signin
  bm25  : []
  dense : ['d6', 'd5', 'd2']
  rrf   : ['d6', 'd5', 'd2']
  rerank: ['d6', 'd5', 'd2']
query: password policy
  bm25  : ['d5', 'd3', 'd2']
  dense : ['d5', 'd3', 'd6']
  rrf   : ['d5', 'd3', 'd2']
  rerank: ['d3', 'd5', 'd2']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report that searching an error code stopped working after a switch to pure embeddings. "
            "Reproduce with the exact code: the dense retriever may tokenise ERR_429 into pieces that match "
            "nothing. Check the retrieved list for the known answer document; if it is absent, the failure "
            "is in the first stage, not the reranker. Fix by keeping or adding a lexical retriever and fusing "
            "with RRF, then verify the code query, a paraphrase query and a mixed query - the three failure "
            "modes differ. Add all three to the evaluation set so the next model swap is measured, not guessed."
        ),
        "followups": [
            {
                "q": "Why does RRF work without score calibration?",
                "a": "It only consumes ranks. A rank is comparable across retrievers even when one returns BM25 scores in the tens and the other cosines in [-1, 1]. 1/(k + rank) is bounded and monotone, and k = 60 keeps the top few ranks from dominating completely.",
            },
            {
                "q": "When would you use weighted score fusion instead?",
                "a": "When you have labelled queries to tune the weight and the scores are meaningful within each retriever. Min-max normalisation makes the weight interpretable per query, but the normalisation depends on the candidate set, so the fused score is not comparable across queries. RRF avoids that by throwing away magnitude.",
            },
            {
                "q": "Why rerank only the top 20-50?",
                "a": "A cross-encoder scores every (query, document) pair, so cost grows linearly with candidates and each pair is a full forward pass. After the first stage, recall is already the bottleneck; the reranker only needs to fix precision among the few that could reach the prompt.",
            },
            {
                "q": "Can reranking make results worse?",
                "a": "Yes. A weak, mismatched or overfitting reranker can demote a relevant document. Measure nDCG before and after on labelled queries, and keep the first-stage order as a fallback. Reranking is a precision tool, not a guarantee.",
            },
            {
                "q": "How do you evaluate hybrid retrieval?",
                "a": "Per stage and per query type. Recall@k for BM25 alone, dense alone and the fusion; nDCG or MRR after reranking; segment by code, paraphrase and mixed queries. A single average hides exactly the failures hybrid search exists to fix.",
            },
        ],
        "spoken_answer": (
            "Hybrid retrieval runs two retrievers that fail differently: BM25 matches exact terms, ids and "
            "codes; dense embeddings match paraphrase. I fuse their ranked lists with reciprocal rank "
            "fusion, which uses only ranks, so I never have to calibrate incompatible scores. Then I "
            "rerank the top twenty to fifty with a cross-encoder, because joint query-document scoring is "
            "more accurate but too expensive for the whole corpus, and keep the top few for the prompt. "
            "The key discipline is per-stage evaluation: recall@k tells me whether the first stage found "
            "the answer at all, and nDCG after rerank tells me whether the order improved. A reranker "
            "cannot recover a document that was never retrieved."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py exercise rag-hybrid-fusion min-max normalises BM25 and vector scores before blending. What is the catch the exercise itself names?",
                "a": "Min-max is computed on the candidate set, so the same raw score maps differently depending on what else was retrieved - fused scores are not comparable across queries. It also defines a constant list as all zeros, because hi == lo would divide by zero. RRF is the rank-based alternative.",
            },
            {
                "q": "Exercise rag-recall-at-k deduplicates both sides with sets before intersecting. Why does that matter for a retrieval metric?",
                "a": "A retriever can return the same id twice; counting duplicates would inflate recall. The metric is 'how much of the relevant set is in the top k', computed per query and averaged - the exercise's note stresses that it is a retrieval metric, not a generation metric.",
            },
            {
                "q": "app/coach/content/scenarios.py has an anchor scenario about search over two million support tickets. Which stages does its model answer name?",
                "a": "Index both BM25 and embeddings, run both retrievers, fuse with reciprocal rank fusion, rerank the top 50 with a cross-encoder if latency allows, return snippets and filters, and evaluate with recall@k and nDCG on a labelled query set. That is the same pipeline as this lesson, at production scale.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py implements genai-bm25-rrf with k1=1.5, b=0.75 and RRF k=60. Why those defaults?",
                "a": "k1 and b are the standard BM25 defaults: k1 controls term-frequency saturation, b controls length normalisation. RRF's k=60 damps the contribution of individual ranks so no single list dominates. Tune them only with labelled queries - otherwise the defaults are the honest choice.",
            },
            {
                "q": "app/coach/content/generative_ai.py topic genai-reranking says 'retrieve 30 by embedding, rerank to 5'. Why not rerank all documents?",
                "a": "Because the reranker is a per-pair model: 30 forward passes versus thousands. The first stage optimises recall cheaply over the whole corpus; the reranker optimises precision over a shortlist. Its other note is that a better reranker cannot compensate for bad chunking - the pipeline is only as good as its earliest stage.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a query where the lexical and dense lists disagree "
            "and trace the RRF arithmetic by hand for the top three documents. Finally remove the reranker "
            "and note which query's top-1 changes."
        ),
        "common_errors": [
            "Adding raw BM25 and cosine scores without normalisation.",
            "Reranking the whole corpus instead of a shortlist.",
            "Evaluating only end-to-end answers, so a retriever regression is invisible.",
            "Assuming embeddings replace keyword search entirely.",
            "Tuning fusion weights without a labelled query set.",
        ],
        "modifications": [
            "Replace RRF with a min-max weighted blend and compare the top-3 per query.",
            "Add a metadata filter and show when it helps and when it hides the answer.",
            "Compute recall@3 for BM25 alone, dense alone and the fusion on these three queries.",
        ],
        "challenge": (
            "Build a ten-query labelled set for this corpus, compute recall@3 per retriever and nDCG after "
            "rerank, and decide with numbers which stage deserves the next improvement."
        ),
        "interview": [
            {"q": "Why hybrid instead of pure embeddings?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does reciprocal rank fusion work and why not add the scores?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a reranker?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
