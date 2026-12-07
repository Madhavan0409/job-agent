"""SQL curriculum and interview questions."""

from __future__ import annotations

from typing import Any

from app.coach.content.python import Q, T  # reuse the same record shape


def topic(**kw: Any) -> dict[str, Any]:
    return T(**kw) | {"track": "sql"}


TOPICS: list[dict[str, Any]] = [
    topic(
        slug="sql-database-fundamentals",
        title="Database fundamentals",
        level="beginner",
        summary="Relational databases store data in tables with rows, columns, keys and constraints.",
        explanation="A relational database organises data into tables. Each row is a record and each "
        "column has a type. A primary key uniquely identifies a row; a foreign key references a row in "
        "another table. Constraints (NOT NULL, UNIQUE, CHECK, FOREIGN KEY) enforce rules at the storage "
        "layer so bad data cannot enter. SQLite is a file-based relational engine; PostgreSQL is a "
        "client-server engine with richer types and concurrency.",
        key_points=[
            "Primary key: unique and not null.",
            "Foreign key: referential integrity between tables.",
            "Constraints are cheaper than fixing bad data later.",
            "SQLite is embedded; PostgreSQL runs as a server.",
        ],
        misconceptions=[
            "Thinking a database is just a file of rows with no rules.",
            "Assuming every table needs a surrogate integer id.",
            "Believing SQLite and PostgreSQL behave identically.",
        ],
        expectations=[
            "Explain keys and constraints in business terms.",
            "Know why referential integrity prevents orphan records.",
        ],
        real_world=[
            "An orders table referencing a customers table by customer_id.",
            "A job tracker storing applications with a foreign key to jobs.",
        ],
    ),
    topic(
        slug="sql-ddl-dml-dql",
        title="DDL, DML and DQL",
        level="beginner",
        summary="DDL defines structure, DML changes data, DQL reads data.",
        explanation="DDL (CREATE, ALTER, DROP) changes schema. DML (INSERT, UPDATE, DELETE) changes rows. "
        "DQL (SELECT) reads rows. TCL (COMMIT, ROLLBACK) controls transactions. Knowing which category a "
        "statement belongs to helps you reason about locking, reversibility and permissions.",
        key_points=[
            "CREATE/ALTER/DROP are DDL and usually auto-commit in many engines.",
            "INSERT/UPDATE/DELETE are DML and can be rolled back inside a transaction.",
            "SELECT is DQL; it does not modify data.",
            "TRUNCATE removes all rows quickly but is not standard SQL in every engine.",
        ],
        misconceptions=[
            "Calling SELECT a DML statement.",
            "Assuming DDL is always transactional across engines.",
            "Thinking DELETE and TRUNCATE are interchangeable.",
        ],
        expectations=[
            "Categorise statements correctly.",
            "Know that schema changes need care in production.",
        ],
        real_world=[
            "A migration adds a column (DDL) before a backfill (DML).",
            "Reporting queries are DQL and should be read-only.",
        ],
    ),
    topic(
        slug="sql-select-where",
        title="SELECT, WHERE and filtering",
        level="beginner",
        summary="SELECT chooses columns; WHERE filters rows before grouping.",
        explanation="A query is evaluated logically in the order FROM → WHERE → GROUP BY → HAVING → "
        "SELECT → ORDER BY → LIMIT. WHERE filters individual rows, so it cannot use aggregate results. "
        "Use AND/OR with parentheses, IN for lists, BETWEEN for ranges, LIKE for patterns and IS NULL "
        "for null checks. `NULL = NULL` is unknown, not true.",
        key_points=[
            "Logical evaluation order explains why aliases are not available in WHERE.",
            "WHERE runs before aggregation; HAVING runs after.",
            "`IS NULL` is the only reliable null test.",
            "LIKE '%x%' cannot use a normal B-tree index efficiently.",
        ],
        misconceptions=[
            "Writing `column = NULL` and expecting rows.",
            "Using a SELECT alias inside WHERE in engines that disallow it.",
            "Forgetting operator precedence between AND and OR.",
        ],
        expectations=[
            "Write a filtered query without syntax errors.",
            "Explain the difference between filtering rows and filtering groups.",
        ],
        real_world=[
            "Filtering active jobs posted in the last 30 days.",
            "Excluding rows with a missing salary before computing an average.",
        ],
    ),
    topic(
        slug="sql-group-by",
        title="GROUP BY, aggregates and HAVING",
        level="beginner",
        summary="GROUP BY collapses rows into groups; aggregates compute one value per group.",
        explanation="COUNT, SUM, AVG, MIN and MAX operate on groups. Every non-aggregated selected "
        "column must appear in GROUP BY (or be functionally dependent in some engines). HAVING filters "
        "groups after aggregation. COUNT(*) counts rows; COUNT(column) ignores NULLs; COUNT(DISTINCT "
        "column) counts unique non-null values.",
        key_points=[
            "WHERE filters rows; HAVING filters groups.",
            "COUNT(*) vs COUNT(col) vs COUNT(DISTINCT col).",
            "AVG ignores NULLs, which can change the denominator.",
            "GROUP BY can group by multiple columns.",
        ],
        misconceptions=[
            "Selecting a non-grouped column and expecting an arbitrary value.",
            "Using COUNT(column) to count all rows.",
            "Putting an aggregate in WHERE.",
        ],
        expectations=[
            "Produce per-group metrics correctly.",
            "Explain how NULLs affect aggregates.",
        ],
        real_world=[
            "Applications per status per week.",
            "Average interview score per topic.",
        ],
    ),
    topic(
        slug="sql-joins",
        title="Joins",
        level="beginner",
        summary="Joins combine rows from tables using a matching condition.",
        explanation="INNER JOIN returns only matches. LEFT JOIN keeps all left rows and fills NULLs when "
        "there is no match. RIGHT JOIN is the mirror. FULL OUTER JOIN keeps unmatched rows from both "
        "sides (not supported by older SQLite). CROSS JOIN produces the Cartesian product. A join "
        "condition belongs in ON; a filter on the preserved side belongs in WHERE, while a filter on the "
        "optional side usually belongs in ON to preserve the outer-join semantics.",
        key_points=[
            "INNER keeps matches; LEFT keeps all left rows.",
            "Put right-table filters in ON for LEFT JOINs.",
            "Joining on a non-unique key multiplies rows.",
            "Use table aliases and qualify ambiguous columns.",
        ],
        misconceptions=[
            "Thinking LEFT JOIN plus a WHERE filter on the right table is still an outer join.",
            "Forgetting that duplicate keys inflate aggregates.",
            "Using comma joins with the condition in WHERE and mixing outer joins.",
        ],
        expectations=[
            "Choose the correct join type for a business question.",
            "Explain how filters change outer-join results.",
        ],
        real_world=[
            "Customers with no orders: LEFT JOIN plus IS NULL.",
            "Jobs and their latest application status.",
        ],
    ),
    topic(
        slug="sql-subqueries",
        title="Subqueries",
        level="intermediate",
        summary="A subquery is a query nested inside another query.",
        explanation="Scalar subqueries return one value, row subqueries return one row, and table "
        "subqueries return a relation. `IN`, `EXISTS`, `ANY` and `ALL` compare against a set. Correlated "
        "subqueries reference the outer query and may run per row, which can be slow. A join or a CTE is "
        "often clearer and faster.",
        key_points=[
            "EXISTS stops at the first match and is good for existence checks.",
            "NOT IN with NULLs returns no rows; use NOT EXISTS instead.",
            "Correlated subqueries can be expensive.",
            "Scalar subqueries must return at most one row.",
        ],
        misconceptions=[
            "Using NOT IN on a nullable column.",
            "Assuming the optimiser always flattens subqueries.",
            "Returning multiple columns from a scalar subquery.",
        ],
        expectations=[
            "Solve a problem with both a subquery and a join, then compare.",
            "Know the NULL trap in NOT IN.",
        ],
        real_world=[
            "Jobs above the average match score.",
            "Candidates who have never been rejected.",
        ],
    ),
    topic(
        slug="sql-ctes",
        title="Common table expressions",
        level="intermediate",
        summary="WITH names a subquery so a complex query can be read top to bottom.",
        explanation="A CTE is a named temporary result scoped to one statement. Multiple CTEs can be "
        "chained for readability. Recursive CTEs use `WITH RECURSIVE` and a base case plus a recursive "
        "step, useful for hierarchies. In PostgreSQL 12+ CTEs may be inlined; older versions treated "
        "them as optimisation fences.",
        key_points=[
            "CTEs improve readability and can be referenced multiple times.",
            "Recursive CTEs need a base case and a termination condition.",
            "A CTE is not automatically materialised or indexed.",
            "Name CTEs by what they contain, not by step number.",
        ],
        misconceptions=[
            "Believing a CTE is always faster than a subquery.",
            "Forgetting the termination condition in a recursive CTE.",
            "Thinking a CTE persists beyond the statement.",
        ],
        expectations=[
            "Break a multi-step query into readable CTEs.",
            "Know when a temp table is a better fit.",
        ],
        real_world=[
            "Stage filtered applications, then aggregate, then rank.",
            "Walking an org chart with a recursive CTE.",
        ],
    ),
    topic(
        slug="sql-window-functions",
        title="Window functions",
        level="advanced",
        summary="Window functions compute across related rows without collapsing them.",
        explanation="A window function uses OVER (PARTITION BY ... ORDER BY ...). It keeps every row "
        "while computing aggregates, rankings or offsets. ROW_NUMBER, RANK and DENSE_RANK differ in how "
        "ties are handled. LAG and LEAD access neighbouring rows. A frame clause such as ROWS BETWEEN "
        "UNBOUNDED PRECEDING AND CURRENT ROW controls running totals. GROUP BY collapses rows; a window "
        "function does not.",
        key_points=[
            "PARTITION BY defines the group, ORDER BY defines the sequence.",
            "ROW_NUMBER is unique; RANK leaves gaps; DENSE_RANK does not.",
            "LAG/LEAD compare a row with its neighbours.",
            "Windows are evaluated after WHERE and GROUP BY.",
        ],
        misconceptions=[
            "Trying to filter directly on a window function in WHERE.",
            "Confusing RANK with ROW_NUMBER when ties exist.",
            "Forgetting ORDER BY inside the window and getting an arbitrary sequence.",
        ],
        expectations=[
            "Write a top-N-per-group query.",
            "Explain the difference between GROUP BY and PARTITION BY.",
        ],
        real_world=[
            "Latest application per job.",
            "Running total of applications by day.",
        ],
    ),
    topic(
        slug="sql-indexes",
        title="Indexes",
        level="intermediate",
        summary="An index speeds reads by maintaining a sorted lookup structure, at the cost of writes and space.",
        explanation="A B-tree index lets the engine find rows without a full scan. It helps equality and "
        "range predicates and ORDER BY on the indexed column. Composite indexes follow the leftmost "
        "prefix rule. Writes become slower because every index must be updated. Low-cardinality columns "
        "such as a boolean often do not benefit. `EXPLAIN QUERY PLAN` (SQLite) or `EXPLAIN ANALYZE` "
        "(PostgreSQL) shows whether an index is used.",
        key_points=[
            "Indexes accelerate reads but slow INSERT/UPDATE/DELETE.",
            "Leftmost prefix rule for composite indexes.",
            "Functions on an indexed column can prevent index use.",
            "Measure with EXPLAIN before and after.",
        ],
        misconceptions=[
            "Indexing every column for safety.",
            "Assuming an index is used because it exists.",
            "Thinking a leading wildcard LIKE uses a B-tree index.",
        ],
        expectations=[
            "Justify an index from a query pattern.",
            "Read a query plan at a high level.",
        ],
        real_world=[
            "Index on (profile_id, due_at) for a revision queue.",
            "Index on a foreign key used by joins.",
        ],
    ),
    topic(
        slug="sql-normalization",
        title="Normalization",
        level="intermediate",
        summary="Normalization removes redundancy and update anomalies by organising tables around facts.",
        explanation="1NF requires atomic values. 2NF removes partial dependencies on a composite key. "
        "3NF removes transitive dependencies between non-key attributes. BCNF is a stricter form. "
        "Normalised schemas protect integrity but may need joins; denormalisation trades redundancy for "
        "read speed in analytics. The right choice depends on the workload.",
        key_points=[
            "Each table should describe one kind of entity.",
            "1NF: no repeating groups or multi-valued cells.",
            "2NF/3NF: no partial or transitive dependencies.",
            "Analytics warehouses often denormalise deliberately.",
        ],
        misconceptions=[
            "Thinking normalization is always the goal.",
            "Storing comma-separated lists in a column and calling it 1NF.",
            "Confusing normalization with indexing.",
        ],
        expectations=[
            "Identify a redundancy problem and propose a schema split.",
            "Explain the trade-off with read performance.",
        ],
        real_world=[
            "Separating customers from orders instead of repeating customer data per order.",
            "A star schema in Power BI is deliberate denormalisation.",
        ],
    ),
    topic(
        slug="sql-transactions",
        title="Transactions and ACID",
        level="intermediate",
        summary="A transaction groups statements so they succeed or fail as one unit.",
        explanation="ACID stands for Atomicity, Consistency, Isolation and Durability. BEGIN starts a "
        "transaction; COMMIT makes it permanent; ROLLBACK undoes it. Isolation levels trade consistency "
        "against concurrency and control anomalies such as dirty reads, non-repeatable reads and phantom "
        "reads. SQLite serialises writes; PostgreSQL uses MVCC.",
        key_points=[
            "Atomicity: all or nothing.",
            "Isolation levels control which anomalies are possible.",
            "Long transactions hold locks and block others.",
            "Idempotent writes make retries safe.",
        ],
        misconceptions=[
            "Thinking every statement is automatically atomic across multiple operations.",
            "Assuming higher isolation is free.",
            "Believing a rollback can undo external side effects such as an email.",
        ],
        expectations=[
            "Explain why a multi-step update needs a transaction.",
            "Know that external side effects cannot be rolled back.",
        ],
        real_world=[
            "Approving an application and writing an audit log together.",
            "Transferring money between two accounts.",
        ],
    ),
    topic(
        slug="sql-query-optimization",
        title="Query optimization",
        level="advanced",
        summary="Make queries faster by reducing scanned data, using indexes and avoiding needless work.",
        explanation="Start with the plan: EXPLAIN ANALYZE shows row estimates, scan types and time. "
        "Filter early, select only needed columns, avoid functions on indexed columns, and be careful "
        "with leading wildcards. Watch for N+1 query patterns in application code. Joins on indexed keys "
        "are usually cheap; sorting large result sets is not. Add indexes for real query patterns, then "
        "re-measure. Caching is a valid optimisation once the query is correct.",
        key_points=[
            "Measure before optimising.",
            "Reduce rows and columns as early as possible.",
            "Index the columns used in filters, joins and ORDER BY.",
            "N+1 queries often dominate application latency.",
        ],
        misconceptions=[
            "Adding indexes without measuring the write cost.",
            "Assuming DISTINCT is free.",
            "Optimising a query that is not the bottleneck.",
        ],
        expectations=[
            "Describe a measurement-first approach.",
            "Recognise common anti-patterns.",
        ],
        real_world=[
            "A dashboard query scanning 300 rows is fine; one scanning 30 million is not.",
            "Replacing per-job queries with one grouped query.",
        ],
    ),
    topic(
        slug="sql-null-semantics",
        title="NULL semantics and data quality",
        level="intermediate",
        summary="NULL means unknown, which makes comparisons and aggregates behave differently.",
        explanation="NULL is not equal to anything, including itself. Use IS NULL / IS NOT NULL. "
        "Arithmetic with NULL yields NULL. Aggregates ignore NULLs, so AVG divides by the non-null "
        "count. `NOT IN` with a NULL in the list returns no rows. COALESCE supplies a fallback. In "
        "analysis, decide explicitly whether missing means zero, unknown or not applicable.",
        key_points=[
            "NULL = NULL is unknown, not true.",
            "COUNT(col) skips NULLs; COUNT(*) does not.",
            "COALESCE returns the first non-null value.",
            "NOT IN with NULLs is a classic bug.",
        ],
        misconceptions=[
            "Treating NULL as zero in averages.",
            "Using `!= NULL` to find missing values.",
            "Assuming an empty string and NULL are the same.",
        ],
        expectations=[
            "Handle missing data deliberately.",
            "Explain how NULL changes a metric.",
        ],
        real_world=[
            "Average salary excluding undisclosed salaries changes the denominator.",
            "Interview dates that are not scheduled yet.",
        ],
    ),
    topic(
        slug="sql-practical-database",
        title="Practical database design exercise",
        level="intermediate",
        summary="Design and query a small schema end to end: tables, keys, seed data and reports.",
        explanation="A realistic exercise is a job tracker: companies, jobs, applications and interview "
        "rounds. Define primary keys, foreign keys and useful indexes. Seed representative rows. Then "
        "answer business questions: applications per company, conversion rate by status, latest "
        "application per job, and average days between application and interview. This is the same shape "
        "as the coach's own schema, so the practice transfers directly.",
        key_points=[
            "Model entities first, then relationships, then indexes.",
            "Every report should trace back to a business question.",
            "Use window functions for latest-per-group.",
            "Test with rows that include NULLs and duplicates.",
        ],
        misconceptions=[
            "Designing tables around a single report.",
            "Forgetting timestamps and status history.",
            "Ignoring duplicate and null cases in seed data.",
        ],
        expectations=[
            "Sketch a schema and defend the keys.",
            "Write a query that answers a stated business question.",
        ],
        real_world=[
            "The coach's own job_preparation_plans and revision_schedule tables.",
            "An ATS reporting on funnel conversion.",
        ],
    ),
]


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "sql-join-types",
        "sql-joins",
        "Explain INNER JOIN, LEFT JOIN and FULL OUTER JOIN with an example.",
        "beginner",
        "INNER JOIN returns only matching rows. LEFT JOIN returns every row from the left table, with "
        "NULLs where the right side has no match. FULL OUTER JOIN returns unmatched rows from both sides.",
        "A join combines rows from two tables on a condition. INNER JOIN keeps only pairs that satisfy "
        "it. LEFT JOIN keeps every row from the left table and fills right-side columns with NULL when "
        "there is no match, which is how you find customers with no orders. RIGHT JOIN is the mirror. "
        "FULL OUTER JOIN keeps unmatched rows from both sides. One subtlety: if I add a WHERE condition "
        "on the right table after a LEFT JOIN, I usually turn it back into an inner join, so the filter "
        "belongs in the ON clause when I need to preserve the outer rows.",
        "The join type expresses which rows must survive. INNER is a set intersection on the join key. "
        "LEFT is the left set plus matches, with NULL extension. FULL OUTER is the union of both "
        "unmatched sets. Semantics change with filter placement: `LEFT JOIN b ON ... AND b.active` "
        "preserves left rows, while `WHERE b.active` removes them. Performance depends on indexes on the "
        "join keys and on cardinality; a join on a non-unique key multiplies rows, which silently "
        "inflates SUM and COUNT. In analytics I check row counts before and after a join to catch that.",
        "Whether you can choose the join type from the business question and avoid the filter trap.",
        ["inner", "left", "full outer", "null", "on clause", "unmatched"],
        ["inner", "left", "null"],
        ["left join is always faster", "where and on are interchangeable"],
        [
            "Putting a right-table filter in WHERE and calling it a LEFT JOIN.",
            "Saying LEFT JOIN returns only matching rows.",
        ],
        "SELECT c.name FROM customers c LEFT JOIN orders o ON o.customer_id = c.id WHERE o.id IS NULL;",
        ["How would you find jobs with no applications?", "What happens if the join key is duplicated?"],
    ),
    Q(
        "sql-where-vs-having",
        "sql-group-by",
        "What is the difference between WHERE and HAVING?",
        "beginner",
        "WHERE filters rows before grouping. HAVING filters groups after aggregation.",
        "WHERE runs before GROUP BY, so it removes individual rows and cannot reference aggregate "
        "functions. HAVING runs after grouping, so it can filter on COUNT, SUM or AVG. A useful rule is: "
        "filter raw rows in WHERE, then filter aggregated groups in HAVING. Filtering early in WHERE is "
        "usually cheaper because fewer rows reach the aggregation step. For example, to find topics with "
        "more than three attempts in the last week, the date filter goes in WHERE and COUNT(*) > 3 goes "
        "in HAVING.",
        "The logical evaluation order is FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. That "
        "order explains why SELECT aliases are not visible in WHERE but are often visible in ORDER BY. "
        "HAVING operates on the grouped relation, so it can use aggregates, and some engines allow "
        "aliases there. Performance-wise, pushing predicates into WHERE reduces the input to the "
        "aggregation; a HAVING predicate on a non-aggregate can sometimes be rewritten into WHERE by the "
        "optimiser, but not always. I write the semantically correct version and check the plan if it "
        "matters.",
        "Whether you understand query evaluation order rather than memorising two keywords.",
        ["rows", "groups", "before", "after", "aggregate"],
        ["before grouping", "after grouping", "aggregate"],
        ["they are interchangeable", "HAVING is faster"],
        [
            "Saying HAVING runs before GROUP BY.",
            "Trying to use COUNT(*) in WHERE.",
        ],
        "SELECT topic_id, COUNT(*) FROM answers WHERE created_at >= '2026-01-01' GROUP BY topic_id HAVING COUNT(*) > 3;",
        ["Can you use a SELECT alias in HAVING?", "Why is filtering early usually cheaper?"],
    ),
    Q(
        "sql-index-tradeoff",
        "sql-indexes",
        "Why not index every column?",
        "intermediate",
        "Every index speeds up some reads but slows down writes and uses disk. Low-selectivity or unused "
        "indexes cost more than they help.",
        "An index is a separate structure the database must maintain. Every INSERT, UPDATE and DELETE "
        "has to update each affected index, so indexing everything makes writes slower and the database "
        "larger. Indexes help most when they match real query patterns: equality and range filters, join "
        "keys, and ORDER BY. They help least on low-cardinality columns such as a boolean, because "
        "scanning the index may be no better than scanning the table. Unused indexes are pure overhead, "
        "so I add them from observed slow queries and verify with EXPLAIN.",
        "The B-tree index turns a lookup into O(log n) page reads for selective predicates. The cost "
        "model matters: a query returning 40% of rows is usually cheaper as a sequential scan than as "
        "random index lookups. Composite indexes follow the leftmost-prefix rule, so (profile_id, "
        "due_at) serves filters on profile_id and on profile_id plus due_at, but not due_at alone. "
        "Covering indexes can avoid table access entirely. Write amplification, vacuum/bloat and cache "
        "pressure are the real costs. The disciplined workflow is: find the slow query, read the plan, "
        "add the smallest useful index, re-measure, and remove it if it is not used.",
        "Whether you think in trade-offs and measurements rather than 'more indexes equals faster'.",
        ["write cost", "selectivity", "query pattern", "explain", "leftmost prefix", "unused"],
        ["write", "selectivity", "measure"],
        ["indexes make everything faster", "index every foreign key blindly"],
        [
            "Saying indexes only help and never hurt.",
            "Ignoring low-cardinality columns.",
        ],
        "CREATE INDEX ix_revision_due ON revision_schedule(profile_id, status, due_at);",
        ["What is a covering index?", "How would you find unused indexes?"],
    ),
    Q(
        "sql-window-vs-group",
        "sql-window-functions",
        "What is the difference between GROUP BY and a window function? Write a top-1-per-group query.",
        "advanced",
        "GROUP BY collapses rows into one row per group. A window function computes across a group but "
        "keeps every row. For top-1-per-group, rank rows inside each partition and filter on rank 1.",
        "GROUP BY reduces each group to a single output row, so you lose the individual rows. A window "
        "function with OVER (PARTITION BY ... ORDER BY ...) computes a value for each row while keeping "
        "it. To get the latest application per job, I use ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY "
        "created_at DESC) as rn in a CTE, then filter WHERE rn = 1. ROW_NUMBER gives a unique sequence, "
        "RANK leaves gaps after ties and DENSE_RANK does not. The filter cannot go in WHERE directly "
        "because window functions are evaluated after WHERE, so the CTE or a subquery is required.",
        "Window functions operate on a frame of related rows. The default frame with ORDER BY is "
        "RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, which is why a running SUM works. PARTITION "
        "BY restarts the computation per group without collapsing rows. The execution order is FROM, "
        "WHERE, GROUP BY, HAVING, window functions, SELECT, ORDER BY, LIMIT, which explains the need for "
        "a subquery when filtering on a window result. For top-N-per-group, an index on (job_id, "
        "created_at DESC) lets the engine avoid a full sort per partition in many cases. DISTINCT ON in "
        "PostgreSQL is a concise alternative, but ROW_NUMBER is portable.",
        "Whether you can keep row-level detail while computing group-level ranks.",
        ["partition by", "row_number", "rank", "dense_rank", "cte", "filter after"],
        ["partition", "row_number", "cte"],
        ["filter a window function in WHERE", "group by keeps all rows"],
        [
            "Putting ROW_NUMBER() in WHERE directly.",
            "Using RANK when ties should not share a position, or vice versa.",
        ],
        "WITH ranked AS (\n  SELECT a.*, ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY created_at DESC) rn\n  FROM applications a\n)\nSELECT * FROM ranked WHERE rn = 1;",
        ["When would you use RANK instead?", "How do you compute a running total?"],
        "sql",
    ),
    Q(
        "sql-cte-readability",
        "sql-ctes",
        "Why use a CTE instead of a nested subquery?",
        "intermediate",
        "A CTE names an intermediate result, so a long query reads top to bottom and each step can be "
        "tested. It can also be referenced more than once.",
        "A CTE, written with WITH, gives a name to a subquery. That turns a deeply nested query into a "
        "sequence of readable steps: filter, aggregate, rank, then select. Readability matters in review "
        "and debugging, because I can run each CTE independently. A CTE can also be referenced multiple "
        "times in the same statement, which avoids repeating a complex expression. It is not a "
        "performance guarantee: in some engines a CTE is inlined, and in older PostgreSQL versions it "
        "acted as an optimisation fence. If a CTE is reused heavily or scanned repeatedly, a temporary "
        "table may be better.",
        "CTEs are syntactic sugar over a named subquery, with engine-specific materialisation rules. "
        "PostgreSQL 12+ can inline non-recursive CTEs unless MATERIALIZED is specified. Recursive CTEs "
        "use a base term and a recursive term with UNION ALL and must terminate. The main risk is "
        "assuming a CTE is a cached temp table; repeated references may re-execute the underlying plan. "
        "For a multi-step analytics query I prefer CTEs for clarity, then check EXPLAIN ANALYZE if the "
        "query is slow, and promote a step to a temp table only when measurement justifies it.",
        "Whether you optimise for human review without making false performance claims.",
        ["named", "readability", "reuse", "not materialised", "recursive", "explain"],
        ["readability", "named", "reuse"],
        ["CTEs are always faster", "a CTE is a temp table"],
        [
            "Claiming a CTE is always materialised.",
            "Being unable to explain why readability matters.",
        ],
        "WITH recent AS (SELECT * FROM applications WHERE created_at >= '2026-01-01'),\ncounts AS (SELECT status, COUNT(*) n FROM recent GROUP BY status)\nSELECT * FROM counts;",
        ["When would a temp table beat a CTE?", "How does a recursive CTE terminate?"],
    ),
    Q(
        "sql-null-trap",
        "sql-null-semantics",
        "Why does `WHERE salary != 50000` exclude rows with NULL salary, and how do you include them?",
        "intermediate",
        "NULL means unknown, so any comparison with NULL yields unknown, which is not true. The row is "
        "filtered out. Use COALESCE or an explicit IS NULL branch if missing values should be included.",
        "In SQL, NULL is not a value; it represents an unknown. `salary != 50000` evaluates to unknown "
        "when salary is NULL, and WHERE only keeps rows where the condition is true. So those rows "
        "disappear. The same trap affects `NOT IN`: if the list contains a NULL, the result is unknown "
        "for every row and the query can return nothing; NOT EXISTS is safer. To include missing "
        "salaries, write `WHERE salary IS NULL OR salary != 50000`, or `WHERE COALESCE(salary, -1) != "
        "50000`. I always decide explicitly whether missing data means zero, unknown or not applicable, "
        "because that decision changes the metric.",
        "SQL uses three-valued logic: true, false and unknown. AND, OR and NOT follow Kleene logic, so "
        "`unknown OR true` is true and `unknown AND false` is false. Aggregates ignore NULLs, so "
        "AVG(salary) divides by the non-null count, which may not be the population you intended. "
        "`COUNT(*)` versus `COUNT(salary)` is a quick way to measure missingness. For analysis, "
        "COALESCE makes the policy explicit; for correctness, NOT EXISTS avoids the NOT IN null trap. "
        "Indexes treat NULLs as indexable in B-tree but with engine-specific ordering, so `IS NULL` can "
        "still use an index.",
        "Whether you understand three-valued logic and can state a data-quality policy.",
        ["unknown", "three-valued", "coalesce", "not in", "not exists", "aggregates"],
        ["unknown", "coalesce"],
        ["NULL equals NULL", "NULL is zero"],
        [
            "Saying NULL = NULL is true.",
            "Using NOT IN with a nullable subquery result.",
        ],
        "SELECT AVG(COALESCE(salary, 0)) AS avg_including_missing FROM jobs; -- changes the meaning",
        ["How does NULL affect AVG?", "Why is NOT EXISTS safer than NOT IN?"],
    ),
    Q(
        "sql-normalization-3nf",
        "sql-normalization",
        "What is third normal form, and when would you deliberately denormalise?",
        "intermediate",
        "3NF removes transitive dependencies: non-key columns should depend only on the key. You "
        "denormalise deliberately when read performance or reporting simplicity matters more than "
        "redundancy.",
        "Normalization reduces redundancy and update anomalies. 1NF requires atomic values, 2NF removes "
        "partial dependencies on part of a composite key, and 3NF removes transitive dependencies, so a "
        "non-key column cannot determine another non-key column. For example, storing customer_city in "
        "an orders table when customer_id already determines it violates 3NF; a city change would have "
        "to be updated in many rows. I denormalise when the read pattern justifies it: analytics "
        "warehouses use star schemas with pre-joined dimensions for fast aggregation, and dashboards "
        "often store a computed status to avoid expensive joins. The key is that the redundancy is "
        "intentional, documented and refreshed consistently.",
        "3NF is about functional dependencies: every non-prime attribute depends on the key, the whole "
        "key and nothing but the key. BCNF strengthens this for overlapping candidate keys. "
        "Denormalisation trades write complexity and anomaly risk for read speed. In OLTP, normalized "
        "schemas protect integrity; in OLAP, star and snowflake schemas reduce join depth for "
        "aggregation. Materialised views and summary tables are a middle path: the source stays "
        "normalised, and derived data is rebuilt on a schedule. That is usually better than writing "
        "redundant columns by hand in application code.",
        "Whether you can name the anomaly and justify denormalisation as a deliberate trade-off.",
        ["transitive dependency", "redundancy", "update anomaly", "star schema", "read performance"],
        ["transitive", "redundancy", "deliberate"],
        ["normalization is always better", "denormalization is a mistake"],
        [
            "Describing 3NF as 'no duplicate data' without the dependency idea.",
            "Denormalising with no refresh strategy.",
        ],
        "orders(order_id, customer_id, customer_city) violates 3NF; split city into customers.",
        ["When would BCNF matter?", "How do materialised views change the trade-off?"],
    ),
]
