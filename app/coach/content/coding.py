"""Runnable coding exercises.

Each exercise declares how it is evaluated:

* ``python``  – the submitted module exposes ``entrypoint``; the harness
  calls it with each case's args and compares JSON values.
* ``sql``     – the submitted query runs against a seeded in-memory
  SQLite database and its rows are compared.
* ``static``  – no execution; a rubric reviews the code for required
  constructs and anti-patterns. Used for framework configuration.
"""

from __future__ import annotations

from typing import Any


def E(
    slug: str,
    title: str,
    track: str,
    difficulty: str,
    prompt: str,
    starter: str,
    solution: str,
    explanation: str,
    complexity: str,
    narrative: str,
    cases: list[dict[str, Any]] | None = None,
    harness: str = "python",
    entrypoint: str = "solve",
    setup_sql: str = "",
    tags: list[str] | None = None,
    est: int = 20,
) -> dict[str, Any]:
    return {
        "slug": slug,
        "title": title,
        "track": track,
        "difficulty": difficulty,
        "prompt": prompt,
        "starter_code": starter,
        "solution_code": solution,
        "explanation": explanation,
        "complexity": complexity,
        "interview_narrative": narrative,
        "cases": cases or [],
        "harness": harness,
        "entrypoint": entrypoint,
        "setup_sql": setup_sql,
        "tags": tags or [],
        "est_minutes": est,
    }


EXERCISES: list[dict[str, Any]] = [
    E(
        "py-two-sum",
        "Two Sum",
        "python",
        "beginner",
        "Given a list of integers `nums` and an integer `target`, return the indices of the two numbers "
        "that add up to target. Exactly one solution exists, and you may not use the same element twice. "
        "Aim for O(n) time.",
        "def solve(nums, target):\n    # return [i, j]\n    pass\n",
        "def solve(nums, target):\n    seen = {}\n    for i, value in enumerate(nums):\n        need = target - value\n        if need in seen:\n            return [seen[need], i]\n        seen[value] = i\n    return []\n",
        "Store each value's index in a dictionary as you scan. For the current value, check whether "
        "`target - value` was seen earlier. That turns the nested-loop O(n²) search into O(n).",
        "Time O(n), space O(n) for the index map.",
        "Start by stating the brute force O(n²), then say you can trade memory for time with a hash map. "
        "Mention the single-pass variant and that it avoids returning the same index twice.",
        cases=[
            {"args": [[2, 7, 11, 15], 9], "expected": [0, 1]},
            {"args": [[3, 2, 4], 6], "expected": [1, 2]},
            {"args": [[3, 3], 6], "expected": [0, 1]},
            {"args": [[-1, -2, -3, -4, -5], -8], "expected": [2, 4]},
        ],
        tags=["hash map", "arrays"],
    ),
    E(
        "py-word-frequency",
        "Word frequency",
        "python",
        "beginner",
        "Given a string, return a dictionary mapping each lowercased word to its count. Words are "
        "separated by whitespace and punctuation should be stripped from the edges of each word.",
        "import re\n\ndef solve(text):\n    # return {word: count}\n    pass\n",
        "import re\n\ndef solve(text):\n    words = re.findall(r\"[a-z0-9']+\", text.lower())\n    counts = {}\n    for word in words:\n        counts[word] = counts.get(word, 0) + 1\n    return counts\n",
        "Normalise case, extract words with a regex, and count with a dictionary. This is the "
        "hand-written equivalent of `collections.Counter`. The regex avoids punctuation artefacts and "
        "keeps apostrophes inside words.",
        "Time O(n) in the length of the text, space O(k) for k distinct words.",
        "Mention that in real code you would use `Counter(re.findall(...))`. In an interview, clarify "
        "what counts as a word before writing code.",
        cases=[
            {"args": ["the cat and the dog"], "expected": {"the": 2, "cat": 1, "and": 1, "dog": 1}},
            {"args": ["Hello, hello! World."], "expected": {"hello": 2, "world": 1}},
            {"args": [""], "expected": {}},
        ],
        tags=["dict", "regex", "strings"],
    ),
    E(
        "py-flatten",
        "Flatten a nested list",
        "python",
        "intermediate",
        "Flatten an arbitrarily nested list of integers into a single list, preserving order. Do not use "
        "a built-in flatten helper.",
        "def solve(nested):\n    # return a flat list\n    pass\n",
        "def solve(nested):\n    out = []\n    for item in nested:\n        if isinstance(item, list):\n            out.extend(solve(item))\n        else:\n            out.append(item)\n    return out\n",
        "Recursion is natural here: if an element is a list, flatten it and extend the result; otherwise "
        "append it. An iterative stack avoids recursion depth limits for very deep nesting.",
        "Time O(n) over all elements, space O(d) recursion depth plus O(n) output.",
        "Explain the base case and the recursive case, then offer the iterative stack version as the "
        "production-safe alternative for deep input.",
        cases=[
            {"args": [[1, [2, [3, 4]], 5]], "expected": [1, 2, 3, 4, 5]},
            {"args": [[]], "expected": []},
            {"args": [[[1], [[2]], 3]], "expected": [1, 2, 3]},
            {"args": [[1, 2, 3]], "expected": [1, 2, 3]},
        ],
        tags=["recursion", "lists"],
    ),
    E(
        "py-anagram",
        "Valid anagram",
        "python",
        "beginner",
        "Return True if two strings are anagrams of each other, ignoring case and spaces. Otherwise "
        "return False.",
        "def solve(a, b):\n    pass\n",
        "def solve(a, b):\n    clean = lambda s: sorted(s.replace(' ', '').lower())\n    return clean(a) == clean(b)\n",
        "Two strings are anagrams if their character multisets are equal. Sorting normalises order; a "
        "Counter is the O(n) alternative. Handle case and spaces explicitly.",
        "Sorting is O(n log n); Counter is O(n). Space O(n).",
        "State the normalisation rules first, then compare the sorting solution with the counting "
        "solution and explain when each is preferable.",
        cases=[
            {"args": ["listen", "silent"], "expected": True},
            {"args": ["Dormitory", "dirty room"], "expected": True},
            {"args": ["abc", "abd"], "expected": False},
            {"args": ["", ""], "expected": True},
        ],
        tags=["strings", "sorting", "counter"],
    ),
    E(
        "py-group-anagrams",
        "Group anagrams",
        "python",
        "intermediate",
        "Given a list of strings, group the anagrams together. Return a list of groups; the order of "
        "groups and of items within a group does not matter.",
        "def solve(words):\n    # return list of lists\n    pass\n",
        "from collections import defaultdict\n\ndef solve(words):\n    groups = defaultdict(list)\n    for word in words:\n        key = tuple(sorted(word.lower()))\n        groups[key].append(word)\n    return list(groups.values())\n",
        "Use a canonical key for each anagram class — the sorted characters — and bucket words by that "
        "key in a dictionary of lists. This avoids comparing every pair, which would be O(n²).",
        "Time O(n · k log k) for n words of length k. Space O(n · k).",
        "Explain why sorting each word is cheaper than comparing all pairs, and how a character-count "
        "key avoids the log factor.",
        cases=[
            {"args": [["eat", "tea", "tan", "ate", "nat", "bat"]], "expected": [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]},
            {"args": [[""]], "expected": [[""]]},
            {"args": [["a"]], "expected": [["a"]]},
        ],
        tags=["dict", "sorting"],
    ),
    E(
        "py-batches",
        "Batch an iterable",
        "python",
        "intermediate",
        "Write a generator-free function `solve(items, size)` that splits a sequence into consecutive "
        "batches of at most `size`. The last batch may be shorter. Raise ValueError if size < 1.",
        "def solve(items, size):\n    # return a list of batches\n    pass\n",
        "def solve(items, size):\n    if size < 1:\n        raise ValueError('size must be positive')\n    return [list(items[i:i + size]) for i in range(0, len(items), size)]\n",
        "Use range with a step of `size` and slice. In production, a generator avoids materialising "
        "everything, which matters when embedding a large corpus.",
        "Time O(n), space O(n) because every item appears in the output.",
        "Mention the generator variant and why batching matters for API rate limits and memory.",
        cases=[
            {"args": [[1, 2, 3, 4, 5], 2], "expected": [[1, 2], [3, 4], [5]]},
            {"args": [[], 3], "expected": []},
            {"args": [[1, 2, 3], 3], "expected": [[1, 2, 3]]},
        ],
        tags=["slicing", "generators", "batching"],
    ),
    E(
        "py-merge-intervals",
        "Merge intervals",
        "python",
        "intermediate",
        "Given a list of [start, end] intervals, merge all overlapping intervals and return the result "
        "sorted by start.",
        "def solve(intervals):\n    pass\n",
        "def solve(intervals):\n    if not intervals:\n        return []\n    intervals = sorted(intervals)\n    merged = [list(intervals[0])]\n    for start, end in intervals[1:]:\n        if start <= merged[-1][1]:\n            merged[-1][1] = max(merged[-1][1], end)\n        else:\n            merged.append([start, end])\n    return merged\n",
        "Sort by start, then scan once. If the next interval starts before or at the current end, extend "
        "the current end with the maximum. Otherwise start a new interval.",
        "Time O(n log n) for sorting, space O(n) for the output.",
        "Talk through the sort-first insight, then the single scan. Confirm the boundary case where one "
        "interval contains another.",
        cases=[
            {"args": [[[1, 3], [2, 6], [8, 10], [15, 18]]], "expected": [[1, 6], [8, 10], [15, 18]]},
            {"args": [[[1, 4], [4, 5]]], "expected": [[1, 5]]},
            {"args": [[]], "expected": []},
            {"args": [[[5, 6], [1, 2]]], "expected": [[1, 2], [5, 6]]},
        ],
        tags=["sorting", "intervals"],
    ),
    E(
        "py-lru-cache",
        "LRU cache",
        "python",
        "advanced",
        "Implement an LRU cache class with `get(key)` and `put(key, value)` in O(1). Use an "
        "OrderedDict or a dictionary plus a doubly linked list. The harness calls `solve(operations, "
        "capacity)` where each operation is [\"put\", k, v] or [\"get\", k], and returns the list of get "
        "results.",
        "from collections import OrderedDict\n\nclass LRUCache:\n    def __init__(self, capacity):\n        pass\n\n    def get(self, key):\n        pass\n\n    def put(self, key, value):\n        pass\n\ndef solve(operations, capacity):\n    # return list of get() results, using None for misses\n    pass\n",
        "from collections import OrderedDict\n\nclass LRUCache:\n    def __init__(self, capacity):\n        self.capacity = capacity\n        self.data = OrderedDict()\n\n    def get(self, key):\n        if key not in self.data:\n            return None\n        self.data.move_to_end(key)\n        return self.data[key]\n\n    def put(self, key, value):\n        if key in self.data:\n            self.data.move_to_end(key)\n        self.data[key] = value\n        if len(self.data) > self.capacity:\n            self.data.popitem(last=False)\n\ndef solve(operations, capacity):\n    cache = LRUCache(capacity)\n    out = []\n    for op in operations:\n        if op[0] == 'put':\n            cache.put(op[1], op[2])\n        else:\n            out.append(cache.get(op[1]))\n    return out\n",
        "A hash map gives O(1) lookup, but eviction needs ordering. `OrderedDict.move_to_end` makes a key "
        "most-recent, and `popitem(last=False)` removes the least-recent. A hand-rolled doubly linked "
        "list plus map is the version interviewers often want to see.",
        "Time O(1) per operation, space O(capacity).",
        "Describe the two data structures and the invariant: map points to list nodes, list orders "
        "recency. Then mention the OrderedDict shortcut as Python-specific.",
        cases=[
            {"args": [[["put", 1, 1], ["put", 2, 2], ["get", 1], ["put", 3, 3], ["get", 2]], 2], "expected": [1, None]},
            {"args": [[["put", 1, 1], ["get", 1], ["get", 2]], 1], "expected": [1, None]},
            {"args": [[["put", 1, 1], ["put", 2, 2], ["put", 3, 3], ["get", 1]], 2], "expected": [None]},
        ],
        tags=["design", "hash map", "linked list"],
    ),
    E(
        "sql-top-customers",
        "Top customers by revenue",
        "sql",
        "beginner",
        "Given `customers(id, name)` and `orders(id, customer_id, amount)`, return each customer's name "
        "and total revenue, highest first, excluding customers with no orders. Use a join and GROUP BY.",
        "-- Write one SELECT query\n",
        "SELECT c.name, SUM(o.amount) AS total\nFROM customers c\nJOIN orders o ON o.customer_id = c.id\nGROUP BY c.id, c.name\nORDER BY total DESC;\n",
        "INNER JOIN drops customers without orders. Group by the customer key and name, sum the amounts, "
        "then order by the aggregate. Grouping by id keeps two customers with the same name separate.",
        "With an index on orders(customer_id), the join and grouping are roughly O(n log n) or better.",
        "Explain why the join type matters, and why grouping by the primary key is safer than by name.",
        cases=[
            {
                "sql": "SELECT c.name, SUM(o.amount) FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.id, c.name ORDER BY SUM(o.amount) DESC",
                "expected": [["Asha", 250], ["Ravi", 150], ["Meera", 90]],
                "ordered": True,
            }
        ],
        harness="sql",
        setup_sql="""
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
INSERT INTO customers VALUES (1, 'Asha'), (2, 'Ravi'), (3, 'Meera'), (4, 'NoOrders');
INSERT INTO orders VALUES (1, 1, 200), (2, 1, 50), (3, 2, 150), (4, 3, 90);
""",
        tags=["join", "group by"],
    ),
    E(
        "sql-second-highest",
        "Second highest salary",
        "sql",
        "intermediate",
        "Given `employees(id, name, salary)`, return the second highest distinct salary. Return NULL if "
        "it does not exist. Do not use LIMIT with an offset as your only tool; write a portable query.",
        "-- Write one SELECT query\n",
        "SELECT MAX(salary) AS second_highest\nFROM employees\nWHERE salary < (SELECT MAX(salary) FROM employees);\n",
        "The inner query finds the maximum; the outer query finds the maximum below it. Using MAX twice "
        "handles duplicates and returns NULL when there is no second value, without relying on LIMIT/OFFSET.",
        "Two scans, O(n) each, with an index on salary giving O(log n) lookups.",
        "Mention the LIMIT/OFFSET alternative and why the subquery version is more portable and safer "
        "with ties.",
        cases=[
            {
                "sql": "SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees)",
                "expected": [[60000]],
                "ordered": True,
            }
        ],
        harness="sql",
        setup_sql="""
CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, salary REAL);
INSERT INTO employees VALUES (1, 'A', 50000), (2, 'B', 80000), (3, 'C', 80000), (4, 'D', 60000);
""",
        tags=["subquery", "aggregate"],
    ),
    E(
        "sql-running-total",
        "Running total by day",
        "sql",
        "advanced",
        "Given `applications(id, applied_on, company)`, return each day with the number of applications "
        "that day and the running total ordered by day. Use a window function.",
        "-- Write one SELECT query\n",
        "SELECT applied_on,\n       COUNT(*) AS daily_count,\n       SUM(COUNT(*)) OVER (ORDER BY applied_on) AS running_total\nFROM applications\nGROUP BY applied_on\nORDER BY applied_on;\n",
        "GROUP BY collapses each day; the window SUM over the ordered daily counts accumulates them. "
        "You can window an aggregate result, which is why SUM(COUNT(*)) OVER (...) works.",
        "Sort plus a single pass after aggregation: O(n log n) for the group and sort.",
        "Explain the logical order: GROUP BY first, window second, ORDER BY last. Distinguish this from "
        "a window over raw rows.",
        cases=[
            {
                "sql": "SELECT applied_on, COUNT(*), SUM(COUNT(*)) OVER (ORDER BY applied_on) FROM applications GROUP BY applied_on ORDER BY applied_on",
                "expected": [["2026-01-01", 2, 2], ["2026-01-02", 1, 3], ["2026-01-03", 3, 6]],
                "ordered": True,
            }
        ],
        harness="sql",
        setup_sql="""
CREATE TABLE applications (id INTEGER PRIMARY KEY, applied_on TEXT, company TEXT);
INSERT INTO applications VALUES
 (1, '2026-01-01', 'A'), (2, '2026-01-01', 'B'),
 (3, '2026-01-02', 'C'),
 (4, '2026-01-03', 'A'), (5, '2026-01-03', 'D'), (6, '2026-01-03', 'E');
""",
        tags=["window function", "group by"],
    ),
    E(
        "sql-latest-per-job",
        "Latest application per job",
        "sql",
        "advanced",
        "Given `applications(id, job_id, status, created_at)`, return one row per job: the latest "
        "application's id, job_id and status. Use ROW_NUMBER in a CTE.",
        "-- Write one SELECT query\n",
        "WITH ranked AS (\n  SELECT id, job_id, status, created_at,\n         ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY created_at DESC, id DESC) AS rn\n  FROM applications\n)\nSELECT id, job_id, status\nFROM ranked\nWHERE rn = 1\nORDER BY job_id;\n",
        "Window functions are evaluated after WHERE, so the ranking must happen in a CTE or subquery "
        "and the filter on `rn` goes outside. The id tie-breaker makes the result deterministic.",
        "A sort per partition, O(n log n) overall; an index on (job_id, created_at DESC) helps.",
        "Mention the filter-after-window rule and the deterministic tie-breaker, both common follow-ups.",
        cases=[
            {
                "sql": "WITH ranked AS (SELECT id, job_id, status, ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY created_at DESC, id DESC) rn FROM applications) SELECT id, job_id, status FROM ranked WHERE rn = 1 ORDER BY job_id",
                "expected": [[2, 10, "interview"], [4, 11, "applied"]],
                "ordered": True,
            }
        ],
        harness="sql",
        setup_sql="""
CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, status TEXT, created_at TEXT);
INSERT INTO applications VALUES
 (1, 10, 'applied', '2026-01-01'),
 (2, 10, 'interview', '2026-01-05'),
 (3, 11, 'applied', '2026-01-02'),
 (4, 11, 'applied', '2026-01-04');
""",
        tags=["window function", "cte"],
    ),
    E(
        "pd-missing-values",
        "Fill missing values by group",
        "python",
        "intermediate",
        "Given a DataFrame with columns `department` and `salary`, fill missing salaries with the median "
        "salary of the same department, then return the salary column as a list. If a department is "
        "entirely missing, leave those values as None.",
        "import pandas as pd\n\ndef solve(df):\n    # return list of filled salaries\n    pass\n",
        "import pandas as pd\n\ndef solve(df):\n    filled = df.copy()\n    filled['salary'] = filled.groupby('department')['salary'].transform(\n        lambda s: s.fillna(s.median())\n    )\n    return [None if pd.isna(v) else float(v) for v in filled['salary']]\n",
        "`groupby().transform()` returns a series aligned to the original index, which lets you fill "
        "within each group without merging. A copy avoids mutating the caller's frame.",
        "Time O(n log n) due to per-group sorting for the median; space O(n).",
        "Explain transform versus apply, and why imputing within groups is better than a global median.",
        cases=[
            {
                "args": [{"department": ["A", "A", "A", "B", "B"], "salary": [10.0, None, 30.0, None, None]}],
                "expected": [10.0, 20.0, 30.0, None, None],
                "dataframe": True,
            }
        ],
        tags=["pandas", "groupby", "missing data"],
    ),
    E(
        "pd-groupby",
        "Group, aggregate and sort",
        "python",
        "intermediate",
        "Given a DataFrame with `company`, `status` and `score`, return a list of dicts with one row per "
        "company: company, count of applications and mean score rounded to 2 decimals, sorted by count "
        "descending then company ascending.",
        "import pandas as pd\n\ndef solve(df):\n    # return list of dicts\n    pass\n",
        "import pandas as pd\n\ndef solve(df):\n    out = (df.groupby('company')\n             .agg(applications=('status', 'size'), avg_score=('score', 'mean'))\n             .reset_index()\n             .sort_values(['applications', 'company'], ascending=[False, True]))\n    return [{'company': r.company, 'applications': int(r.applications), 'avg_score': round(float(r.avg_score), 2)} for r in out.itertuples()]\n",
        "Named aggregation gives readable output columns. reset_index turns the grouped index back into "
        "a column, and sort_values with two keys gives a deterministic order.",
        "Grouping is O(n); sorting is O(k log k) for k groups.",
        "Mention that this mirrors SQL GROUP BY / HAVING, and that named aggregation avoids MultiIndex "
        "confusion.",
        cases=[
            {
                "args": [{"company": ["A", "A", "B", "C"], "status": ["applied", "rejected", "applied", "applied"], "score": [80, 60, 90, 70]}],
                "expected": [{"company": "A", "applications": 2, "avg_score": 70.0}, {"company": "B", "applications": 1, "avg_score": 90.0}, {"company": "C", "applications": 1, "avg_score": 70.0}],
                "dataframe": True,
            }
        ],
        tags=["pandas", "groupby", "sorting"],
    ),
    E(
        "np-normalize",
        "Normalise rows with NumPy",
        "python",
        "beginner",
        "Given a 2D NumPy array, return a new array where each row is L2-normalised (unit length). Rows "
        "that are all zeros must stay zeros, not produce NaN.",
        "import numpy as np\n\ndef solve(matrix):\n    pass\n",
        "import numpy as np\n\ndef solve(matrix):\n    arr = np.asarray(matrix, dtype=float)\n    norms = np.linalg.norm(arr, axis=1, keepdims=True)\n    safe = np.where(norms == 0, 1.0, norms)\n    return arr / safe\n",
        "Compute row norms with keepdims so broadcasting aligns along columns. Replace zero norms with 1 "
        "before dividing to avoid division by zero; the zero row stays zero.",
        "Time O(n·m), space O(n·m) for the result.",
        "Explain broadcasting and the zero-norm edge case, then connect it to cosine similarity where "
        "normalised vectors make dot product equal cosine.",
        cases=[
            {"args": [[[3.0, 4.0], [0.0, 0.0]]], "expected": [[0.6, 0.8], [0.0, 0.0]]},
            {"args": [[[1.0, 0.0]]], "expected": [[1.0, 0.0]]},
        ],
        tags=["numpy", "broadcasting", "embeddings"],
    ),
    E(
        "sk-metrics",
        "Precision, recall and F1",
        "python",
        "intermediate",
        "Given true labels and predicted labels as lists of 0/1, compute precision, recall and F1 for "
        "the positive class without using scikit-learn. Return a dict with rounded-to-4-decimals values. "
        "Treat 0/0 as 0.0.",
        "def solve(y_true, y_pred):\n    pass\n",
        "def solve(y_true, y_pred):\n    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)\n    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)\n    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)\n    precision = tp / (tp + fp) if tp + fp else 0.0\n    recall = tp / (tp + fn) if tp + fn else 0.0\n    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0\n    return {'precision': round(precision, 4), 'recall': round(recall, 4), 'f1': round(f1, 4)}\n",
        "Count true positives, false positives and false negatives from the confusion matrix. "
        "Precision is TP/(TP+FP), recall is TP/(TP+FN), and F1 is their harmonic mean. Guard every "
        "division.",
        "Time O(n), space O(1).",
        "Draw the confusion matrix first, then derive each formula. Mention why accuracy is misleading "
        "with imbalance.",
        cases=[
            {"args": [[1, 1, 0, 0], [1, 0, 0, 1]], "expected": {"precision": 0.5, "recall": 0.5, "f1": 0.5}},
            {"args": [[1, 1, 1, 1], [0, 0, 0, 0]], "expected": {"precision": 0.0, "recall": 0.0, "f1": 0.0}},
            {"args": [[0, 0, 0, 0], [0, 0, 0, 0]], "expected": {"precision": 0.0, "recall": 0.0, "f1": 0.0}},
        ],
        tags=["ml", "metrics", "confusion matrix"],
    ),
    E(
        "rag-chunk",
        "Chunk text on word boundaries",
        "python",
        "intermediate",
        "Split `text` into chunks of at most `size` words, with `overlap` words shared between "
        "consecutive chunks. Join each chunk with single spaces. Return a list of non-empty strings. "
        "Validate that size > 0 and 0 <= overlap < size.",
        "def solve(text, size, overlap):\n    pass\n",
        "def solve(text, size, overlap):\n    if size <= 0 or not (0 <= overlap < size):\n        raise ValueError('invalid size/overlap')\n    words = text.split()\n    if not words:\n        return []\n    chunks = []\n    start = 0\n    step = size - overlap\n    while start < len(words):\n        chunks.append(' '.join(words[start:start + size]))\n        start += step\n    return chunks\n",
        "Split into words, then advance by `size - overlap` words per chunk. That overlap keeps "
        "cross-boundary context while the step guarantees progress. `size - overlap` must be positive, "
        "which the validation enforces.",
        "Time O(n) over n words; space O(n) for the output.",
        "Connect this to RAG: chunk size and overlap trade retrieval precision against context. Mention "
        "that production chunking should use tokens and document structure, and that overlap is tuned "
        "with retrieval evaluation.",
        cases=[
            {"args": ["one two three four five six", 3, 1], "expected": ["one two three", "three four five", "five six"]},
            {"args": ["hello", 10, 0], "expected": ["hello"]},
            {"args": ["", 3, 1], "expected": []},
            {"args": ["a b c d", 2, 0], "expected": ["a b", "c d"]},
        ],
        tags=["rag", "chunking", "strings"],
    ),
    E(
        "rag-cosine",
        "Cosine similarity",
        "python",
        "beginner",
        "Given two equal-length lists of floats, return their cosine similarity rounded to 6 decimals. "
        "Return 0.0 if either vector has zero magnitude.",
        "def solve(a, b):\n    pass\n",
        "import math\n\ndef solve(a, b):\n    if len(a) != len(b):\n        raise ValueError('dimension mismatch')\n    dot = sum(x * y for x, y in zip(a, b))\n    na = math.sqrt(sum(x * x for x in a))\n    nb = math.sqrt(sum(y * y for y in b))\n    if na == 0 or nb == 0:\n        return 0.0\n    return round(dot / (na * nb), 6)\n",
        "Cosine similarity is the dot product divided by the product of magnitudes. Guard zero vectors. "
        "For normalised embeddings, the denominator is 1 and cosine equals the dot product.",
        "Time O(d) for dimension d, space O(1).",
        "Explain the geometric meaning and the normalisation shortcut, then mention that embedding "
        "vectors must come from the same model.",
        cases=[
            {"args": [[1, 0], [1, 0]], "expected": 1.0},
            {"args": [[1, 0], [0, 1]], "expected": 0.0},
            {"args": [[0, 0], [1, 1]], "expected": 0.0},
            {"args": [[3, 4], [6, 8]], "expected": 1.0},
        ],
        tags=["rag", "embeddings", "similarity"],
    ),
    E(
        "be-validate-endpoint",
        "Validate a FastAPI request model",
        "python",
        "intermediate",
        "Write a Pydantic v2 model `AnswerRequest` with fields: question_id (int > 0), answer (str, "
        "3–5000 characters). Then write a FastAPI router with POST /answers that returns "
        "{'question_id': ..., 'length': len(answer), 'status': 'accepted'} for valid input. This is "
        "reviewed statically, not executed.",
        "from pydantic import BaseModel, Field\nfrom fastapi import APIRouter\n\nrouter = APIRouter()\n\n# define AnswerRequest and the endpoint\n",
        "from pydantic import BaseModel, Field\nfrom fastapi import APIRouter\n\nrouter = APIRouter()\n\nclass AnswerRequest(BaseModel):\n    question_id: int = Field(gt=0)\n    answer: str = Field(min_length=3, max_length=5000)\n\n@router.post('/answers')\ndef submit_answer(payload: AnswerRequest):\n    return {'question_id': payload.question_id, 'length': len(payload.answer), 'status': 'accepted'}\n# Invalid payloads are rejected by FastAPI with HTTP 422 before the function runs.\n",
        "Pydantic Field constraints validate at the boundary; FastAPI returns 422 automatically on "
        "failure. The endpoint stays small because validation is declarative.",
        "Validation is O(len(answer)); the endpoint is effectively O(1) beyond that.",
        "Explain that validation is not authorization, and that a response model prevents leaking "
        "internal fields.",
        harness="static",
        tags=["fastapi", "pydantic", "validation"],
    ),
    E(
        "rag-top-k",
        "Top-k retrieval by cosine similarity",
        "generative_ai",
        "advanced",
        "Given a `query` vector, a list of `[doc_id, vector]` documents and an integer `k`, return the "
        "ids of the top k documents by cosine similarity (highest first). Break ties by doc_id ascending. "
        "Zero-magnitude vectors have similarity 0.0. If k exceeds the number of documents, return all.",
        "def solve(query, docs, k):\n    # return a list of doc ids\n    pass\n",
        "import math\n\ndef solve(query, docs, k):\n    def cos(a, b):\n        dot = sum(x * y for x, y in zip(a, b))\n        na = math.sqrt(sum(x * x for x in a))\n        nb = math.sqrt(sum(y * y for y in b))\n        return dot / (na * nb) if na and nb else 0.0\n    scored = [(cos(query, vec), doc_id) for doc_id, vec in docs]\n    scored.sort(key=lambda item: (-item[0], item[1]))\n    return [doc_id for _, doc_id in scored[:k]]\n",
        "Score every document once, then sort by score descending and id ascending. The tie-break "
        "makes retrieval deterministic, which matters when you compare experiments.",
        "O(n * d) to score plus O(n log n) to sort, where d is the vector dimension.",
        "Interviewers like candidates who mention that embedding models must match between the query "
        "and the documents, and that ties need a stable order for reproducible evaluation.",
        cases=[
            {"args": [[1, 0], [["a", [1, 0]], ["b", [0, 1]], ["c", [1, 1]]], 2], "expected": ["a", "c"]},
            {"args": [[1, 0], [["a", [1, 0]], ["b", [0, 1]], ["c", [1, 1]]], 5], "expected": ["a", "c", "b"]},
            {"args": [[0, 0], [["a", [1, 0]], ["b", [0, 1]], ["c", [1, 1]]], 3], "expected": ["a", "b", "c"]},
            {"args": [[1, 0], [["z", [1, 0]], ["a", [1, 0]]], 2], "expected": ["a", "z"]},
        ],
        tags=["rag", "retrieval", "embeddings"],
    ),
    E(
        "rag-recall-at-k",
        "Recall@k for a retrieval system",
        "generative_ai",
        "intermediate",
        "Given a list of `relevant` document ids, a `ranked` list returned by a retriever and an integer "
        "`k`, return recall@k = unique relevant ids in the top k / unique relevant ids, rounded to 4 "
        "decimals. Return 0.0 when there are no relevant ids.",
        "def solve(relevant, ranked, k):\n    # return recall at k\n    pass\n",
        "def solve(relevant, ranked, k):\n    if not relevant:\n        return 0.0\n    rel = set(relevant)\n    found = rel & set(ranked[:k])\n    return round(len(found) / len(rel), 4)\n",
        "Deduplicate both sides with sets before intersecting. Recall@k measures how much of the "
        "relevant set made it into the top k, which is the metric that matters when a downstream "
        "reader can only see k passages.",
        "O(len(relevant) + k).",
        "Say clearly that recall@k is a retrieval metric, not a generation metric, and that it is "
        "computed per query then averaged.",
        cases=[
            {"args": [["a", "b"], ["a", "x", "b"], 2], "expected": 0.5},
            {"args": [["a", "b"], ["a", "x", "b"], 3], "expected": 1.0},
            {"args": [[], ["a"], 1], "expected": 0.0},
            {"args": [["a", "a", "b"], ["a", "b"], 1], "expected": 0.5},
            {"args": [["a"], ["a", "a"], 2], "expected": 1.0},
        ],
        tags=["rag", "evaluation", "retrieval"],
    ),
    E(
        "rag-normalize-embeddings",
        "Normalise embedding vectors",
        "generative_ai",
        "intermediate",
        "Given a list of vectors, return each vector scaled to unit L2 length, with components "
        "rounded to 6 decimals. A zero vector stays a zero vector.",
        "def solve(vectors):\n    # return the normalised vectors\n    pass\n",
        "import math\n\ndef solve(vectors):\n    out = []\n    for vec in vectors:\n        norm = math.sqrt(sum(x * x for x in vec))\n        out.append([round(x / norm, 6) if norm else 0.0 for x in vec])\n    return out\n",
        "Normalising before cosine similarity makes the dot product equal the cosine, which is "
        "faster for large indexes. Guard the zero vector: dividing by zero is the classic bug.",
        "O(n * d) time, O(n * d) output space.",
        "Mention that many vector databases expect unit vectors and that rounding is only for display "
        "or test stability, not for the stored values.",
        cases=[
            {"args": [[[3, 4]]], "expected": [[0.6, 0.8]]},
            {"args": [[[0, 0]]], "expected": [[0.0, 0.0]]},
            {"args": [[[1, 0], [0, 2]]], "expected": [[1.0, 0.0], [0.0, 1.0]]},
        ],
        tags=["rag", "embeddings", "vector search"],
    ),
    E(
        "dl-attention-weights",
        "Scaled dot-product attention weights",
        "generative_ai",
        "advanced",
        "Given one `query` vector and a list of `keys`, return the softmax of "
        "query·key / sqrt(d) for each key, rounded to 6 decimals, where d is the query dimension. "
        "Use the numerically stable form (subtract the maximum logit).",
        "import math\n\ndef solve(query, keys):\n    # return attention weights\n    pass\n",
        "import math\n\ndef solve(query, keys):\n    d = len(query)\n    logits = [sum(q * k for q, k in zip(query, key)) / math.sqrt(d) for key in keys]\n    top = max(logits)\n    exps = [math.exp(x - top) for x in logits]\n    total = sum(exps)\n    return [round(e / total, 6) for e in exps]\n",
        "Attention weights are a softmax over query-key scores. Scaling by sqrt(d) keeps the logits "
        "from growing with dimension, and subtracting the max prevents overflow in exp.",
        "O(n * d) time for n keys and dimension d.",
        "Connect it to the transformer: the same computation runs for every query in parallel, and "
        "masking sets disallowed logits to negative infinity before the softmax.",
        cases=[
            {"args": [[2], [[2], [0]]], "expected": [0.982014, 0.017986]},
            {"args": [[0], [[1], [2]]], "expected": [0.5, 0.5]},
            {"args": [[1], [[0], [0], [0]]], "expected": [0.333333, 0.333333, 0.333333]},
        ],
        tags=["deep learning", "attention", "transformers"],
    ),
    E(
        "genai-prompt-template",
        "Build a prompt under a context budget",
        "generative_ai",
        "beginner",
        "Given `system`, a list of `context` passages, `question` and `max_words`, build a prompt: "
        "a `SYSTEM: <system>` line, then a CONTEXT section with '- <passage>' lines for the passages "
        "that fit the word budget (whole passages only, in order), then `QUESTION: <question>`. Omit "
        "the CONTEXT section when no passage fits. Join lines with newlines.",
        "def solve(system, context, question, max_words):\n    # return the prompt string\n    pass\n",
        "def solve(system, context, question, max_words):\n    lines = [f'SYSTEM: {system}']\n    selected = []\n    used = 0\n    for passage in context:\n        words = len(passage.split())\n        if used + words <= max_words:\n            selected.append(passage)\n            used += words\n    if selected:\n        lines.append('CONTEXT:')\n        lines.extend(f'- {p}' for p in selected)\n    lines.append(f'QUESTION: {question}')\n    return '\\n'.join(lines)\n",
        "Budget the context in words, not characters, and never split a passage: a truncated "
        "passage is worse than an omitted one because it can change the meaning. Keep the system "
        "and question even when the budget is zero.",
        "O(number of passages * words per passage).",
        "Interviewers listen for whether you treat the context as an untrusted, budgeted resource. "
        "Mention that the budget should reserve room for the answer as well.",
        cases=[
            {"args": ["Be concise", ["alpha beta", "gamma delta"], "Why?", 4],
             "expected": "SYSTEM: Be concise\nCONTEXT:\n- alpha beta\n- gamma delta\nQUESTION: Why?"},
            {"args": ["Be concise", ["alpha beta", "gamma delta"], "Why?", 3],
             "expected": "SYSTEM: Be concise\nCONTEXT:\n- alpha beta\nQUESTION: Why?"},
            {"args": ["Be concise", ["alpha beta"], "Why?", 0],
             "expected": "SYSTEM: Be concise\nQUESTION: Why?"},
            {"args": ["S", [], "Q", 10], "expected": "SYSTEM: S\nQUESTION: Q"},
        ],
        tags=["genai", "prompting", "context"],
    ),
    E(
        "rag-bm25",
        "BM25 ranking",
        "generative_ai",
        "advanced",
        "Given `query` (a string) and `docs` (a list of strings), return the BM25 score of every doc "
        "with k1=1.5 and b=0.75, rounded to 6 decimals. Tokenise on whitespace and lowercase. If "
        "there are no docs, return []. If every doc is empty, return zeros.",
        "def solve(query, docs):\n    # return one BM25 score per document\n    pass\n",
        "import math\nfrom collections import Counter\n\ndef solve(query, docs):\n    terms = query.lower().split()\n    n = len(docs)\n    if not n:\n        return []\n    tokenised = [d.lower().split() for d in docs]\n    avgdl = sum(len(d) for d in tokenised) / n\n    if avgdl == 0:\n        return [0.0] * n\n    scores = []\n    for doc in tokenised:\n        dl = len(doc)\n        counts = Counter(doc)\n        score = 0.0\n        for term in terms:\n            df = sum(1 for d in tokenised if term in d)\n            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))\n            tf = counts.get(term, 0)\n            score += idf * (tf * 2.5) / (tf + 1.5 * (1 - 0.75 + 0.75 * dl / avgdl))\n        scores.append(round(score, 6))\n    return scores\n",
        "BM25 rewards term frequency with saturation and penalises long documents. The idf term "
        "downweights terms that appear everywhere. This is why it is a strong lexical baseline before "
        "adding embeddings.",
        "O(terms * docs * average doc length) with the simple df recomputation; index df to make it O(terms * total tokens).",
        "Say that hybrid retrieval (BM25 + vectors) usually beats either alone, and that the k1/b "
        "parameters control saturation and length normalisation.",
        cases=[
            {"args": ["cat", ["cat", "cat cat", "dog"]], "expected": [0.529582, 0.578466, 0.0]},
            {"args": ["the cat", ["the cat sat", "the dog sat"]], "expected": [0.875469, 0.182322]},
            {"args": ["cat", []], "expected": []},
            {"args": ["cat", ["", ""]], "expected": [0.0, 0.0]},
        ],
        tags=["rag", "retrieval", "bm25"],
    ),
    E(
        "rag-rrf",
        "Reciprocal rank fusion",
        "generative_ai",
        "intermediate",
        "Fuse two ranked lists of ids with reciprocal rank fusion: each list contributes "
        "1 / (60 + rank) with rank starting at 1. Return ids sorted by descending fused score, "
        "ties broken by id ascending. Include every id that appears in either list.",
        "def solve(first, second):\n    # return fused ids\n    pass\n",
        "def solve(first, second):\n    scores = {}\n    for ranking in (first, second):\n        for rank, doc_id in enumerate(ranking, start=1):\n            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (60 + rank)\n    return sorted(scores, key=lambda doc_id: (-scores[doc_id], doc_id))\n",
        "RRF combines rankings without needing comparable scores, which is exactly the problem when "
        "fusing BM25 with cosine similarity. Each retriever votes by rank.",
        "O((n + m) log(n + m)) for the sort.",
        "Mention why rank fusion is more robust than adding raw scores with an arbitrary weight.",
        cases=[
            {"args": [["a", "b"], ["b", "a"]], "expected": ["a", "b"]},
            {"args": [["a"], ["b", "c"]], "expected": ["a", "b", "c"]},
            {"args": [["x"], []], "expected": ["x"]},
            {"args": [[], []], "expected": []},
        ],
        tags=["rag", "retrieval", "hybrid search"],
    ),
    E(
        "genai-json-output",
        "Parse a JSON answer from an LLM",
        "generative_ai",
        "intermediate",
        "An LLM response may wrap JSON in prose or a code fence. Extract the first '{' to the last "
        "'}' and parse it. Return the parsed object. If there are no braces, return "
        "{\"error\": \"no_json\"}. If the braces contain invalid JSON, return "
        "{\"error\": \"invalid_json\"}.",
        "def solve(response):\n    # return the parsed object or an error object\n    pass\n",
        "import json\n\ndef solve(response):\n    start = response.find('{')\n    end = response.rfind('}')\n    if start == -1 or end == -1 or end < start:\n        return {'error': 'no_json'}\n    try:\n        return json.loads(response[start:end + 1])\n    except json.JSONDecodeError:\n        return {'error': 'invalid_json'}\n",
        "Models often add prose around JSON. Extracting the outermost braces and validating is more reliable than trusting the model to be clean, and returning a structured error keeps the pipeline honest.",
        "O(length of the response).",
        "Mention that schema validation should follow parsing: valid JSON is not necessarily the shape you asked for.",
        cases=[
            {"args": ["Sure: {\"answer\": 42}"], "expected": {"answer": 42}},
            {"args": ["no json here"], "expected": {"error": "no_json"}},
            {"args": ["{\"answer\": }"], "expected": {"error": "invalid_json"}},
            {"args": ["```json\n{\"a\": [1, 2]}\n```"], "expected": {"a": [1, 2]}},
        ],
        tags=["genai", "structured output", "parsing"],
    ),
    E(
        "genai-pii-redact",
        "Redact PII before logging",
        "generative_ai",
        "intermediate",
        "Replace every email address with '[EMAIL]' and every phone number with '[PHONE]'. A phone "
        "has at least 10 digits and may contain '+', spaces and dashes. Shorter digit runs (ids, "
        "dates) stay unchanged. Return the redacted text.",
        "def solve(text):\n    # return redacted text\n    pass\n",
        r"import re" + "\n\n" + r"EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')" + "\n" + r"PHONE = re.compile(r'(?<![\w])(?:\+?\d[\d\s-]{8,}\d)(?![\w])')" + "\n\n" + r"def solve(text):" + "\n" + r"    text = EMAIL.sub('[EMAIL]', text)" + "\n" + r"    def phone(match):" + "\n" + r"        digits = re.sub(r'\D', '', match.group(0))" + "\n" + r"        return '[PHONE]' if len(digits) >= 10 else match.group(0)" + "\n" + r"    return PHONE.sub(phone, text)" + "\n",
        "Redaction belongs before text reaches logs, memory or another model. The digit-count check prevents an over-broad phone regex from destroying dates and ids.",
        "O(length of text).",
        "Say that regex redaction is best-effort: names and addresses need a classifier or a dedicated PII service, and you should test with real-shaped samples.",
        cases=[
            {"args": ["Mail a@b.com or call +91 98765 43210"],
             "expected": "Mail [EMAIL] or call [PHONE]"},
            {"args": ["id 12345 on 2026-12-07"], "expected": "id 12345 on 2026-12-07"},
            {"args": ["a.b@c.co.in"], "expected": "[EMAIL]"},
            {"args": ["nothing here"], "expected": "nothing here"},
        ],
        tags=["genai", "privacy", "logging"],
    ),
    E(
        "genai-memory-trim",
        "Trim conversation memory",
        "generative_ai",
        "intermediate",
        "Given `messages` (each {'role': ..., 'content': ...}) and a word budget `max_words`, keep "
        "all leading system messages, then keep the most recent non-system messages that fit as whole "
        "messages. Drop the oldest first. Preserve the original order. Return the kept messages.",
        "def solve(messages, max_words):\n    # return the trimmed list\n    pass\n",
        "def solve(messages, max_words):\n    system = [m for m in messages if m['role'] == 'system']\n    rest = [m for m in messages if m['role'] != 'system']\n    kept = []\n    used = 0\n    for message in reversed(rest):\n        words = len(message['content'].split())\n        if used + words > max_words:\n            break\n        kept.append(message)\n        used += words\n    return system + list(reversed(kept))\n",
        "A context window is a budget. Keeping the system instructions and the newest turns is a simple policy; summarising older turns is the alternative when the oldest context still matters.",
        "O(number of messages).",
        "Mention that the policy is a product decision: dropping the oldest turn can lose a constraint the user stated earlier, so summaries or pinned facts help.",
        cases=[
            {"args": [[{"role": "system", "content": "Be brief"},
                       {"role": "user", "content": "one two"},
                       {"role": "assistant", "content": "three"},
                       {"role": "user", "content": "four five"}], 3],
             "expected": [{"role": "system", "content": "Be brief"},
                          {"role": "assistant", "content": "three"},
                          {"role": "user", "content": "four five"}]},
            {"args": [[{"role": "user", "content": "a b"}, {"role": "user", "content": "c"}], 1],
             "expected": [{"role": "user", "content": "c"}]},
            {"args": [[{"role": "system", "content": "s"}], 0],
             "expected": [{"role": "system", "content": "s"}]},
        ],
        tags=["genai", "memory", "context"],
    ),
    E(
        "dl-softmax",
        "Numerically stable softmax",
        "generative_ai",
        "beginner",
        "Return the softmax of a list of floats, rounded to 6 decimals. Subtract the maximum "
        "logit before exponentiating so large values do not overflow. An empty list returns [].",
        "def solve(values):\n    # return the probability list\n    pass\n",
        "import math\n\ndef solve(values):\n    if not values:\n        return []\n    top = max(values)\n    exps = [math.exp(v - top) for v in values]\n    total = sum(exps)\n    return [round(e / total, 6) for e in exps]\n",
        "Softmax turns logits into a distribution. The max subtraction is mathematically neutral and prevents overflow; forgetting it is the classic bug with large logits.",
        "O(n).",
        "Mention that cross-entropy is usually computed from logits directly (log-sum-exp) rather than from the softmax output, for the same stability reason.",
        cases=[
            {"args": [[1, 1]], "expected": [0.5, 0.5]},
            {"args": [[0, 1]], "expected": [0.268941, 0.731059]},
            {"args": [[1000, 1000]], "expected": [0.5, 0.5]},
            {"args": [[]], "expected": []},
        ],
        tags=["deep learning", "math", "classification"],
    ),
    E(
        "dl-cross-entropy",
        "Cross-entropy from logits",
        "generative_ai",
        "intermediate",
        "Given `logits` and the correct class `target` (0-based index), return the cross-entropy "
        "-log(softmax(logits)[target]) rounded to 6 decimals. Compute it stably with log-sum-exp.",
        "def solve(logits, target):\n    # return the loss\n    pass\n",
        "import math\n\ndef solve(logits, target):\n    top = max(logits)\n    log_sum_exp = top + math.log(sum(math.exp(v - top) for v in logits))\n    return round(log_sum_exp - logits[target], 6)\n",
        "The loss is -logit[target] + log(sum(exp(logits))). Using log-sum-exp avoids the underflow you get by taking the log of a softmax that already rounded to zero.",
        "O(n).",
        "Connect it to why frameworks expose `cross_entropy` over logits: it is the same maths with better numerical behaviour.",
        cases=[
            {"args": [[2, 0], 0], "expected": 0.126928},
            {"args": [[0, 0], 1], "expected": 0.693147},
            {"args": [[1, 1, 1], 2], "expected": 1.098612},
        ],
        tags=["deep learning", "loss", "classification"],
    ),
    E(
        "dl-mlp-forward",
        "One-hidden-layer MLP forward pass",
        "generative_ai",
        "intermediate",
        "Given `x`, `w1` (one weight list per hidden neuron), `b1`, `w2` and `b2`, compute "
        "hidden = ReLU(w1 @ x + b1) and output = w2 @ hidden + b2. Return the output list rounded "
        "to 6 decimals.",
        "def solve(x, w1, b1, w2, b2):\n    # return the output vector\n    pass\n",
        "def solve(x, w1, b1, w2, b2):\n    hidden = [max(0.0, sum(w * v for w, v in zip(weights, x)) + bias) for weights, bias in zip(w1, b1)]\n    return [round(sum(w * h for w, h in zip(weights, hidden)) + bias, 6) for weights, bias in zip(w2, b2)]\n",
        "Each layer is a matrix-vector product plus bias, with a non-linearity between them. Without ReLU the two layers would collapse into one linear map.",
        "O(hidden * input + output * hidden).",
        "Mention that this is the inference pass; training also stores activations for backpropagation.",
        cases=[
            {"args": [[1, 2], [[1, 0], [0, 1]], [0, 0], [[1, 1]], [0]], "expected": [3.0]},
            {"args": [[1, 1], [[1, 0]], [0], [[2]], [1]], "expected": [3.0]},
            {"args": [[1, 1], [[-1, -1]], [0], [[2]], [0]], "expected": [0.0]},
        ],
        tags=["deep learning", "neural networks", "forward pass"],
    ),
    E(
        "nlp-tfidf",
        "TF-IDF from scratch",
        "nlp",
        "intermediate",
        "Given a `corpus` of documents, tokenise each on lowercase alphanumeric runs. For each "
        "document compute tf = count / number of tokens and idf = ln((1 + N) / (1 + df)) + 1. Return "
        "one dict per document mapping term to round(tf * idf, 6).",
        "def solve(corpus):\n    # return one term-weight dict per document\n    pass\n",
        "import math\nimport re\nfrom collections import Counter\n\ndef solve(corpus):\n    tokenised = [re.findall(r'[a-z0-9]+', d.lower()) for d in corpus]\n    n = len(tokenised)\n    df = Counter()\n    for doc in tokenised:\n        for term in set(doc):\n            df[term] += 1\n    out = []\n    for doc in tokenised:\n        counts = Counter(doc)\n        total = len(doc) or 1\n        vector = {}\n        for term, count in counts.items():\n            idf = math.log((1 + n) / (1 + df[term])) + 1\n            vector[term] = round((count / total) * idf, 6)\n        out.append(dict(sorted(vector.items())))\n    return out\n",
        "TF-IDF rewards terms that are frequent in a document but rare in the corpus. Smoothing (+1) keeps idf finite for unseen or universal terms.",
        "O(total tokens + vocabulary).",
        "Mention that it is a lexical baseline: it cannot match synonyms, which is exactly the gap embeddings fill.",
        cases=[
            {"args": [["a b a", "b c"]],
             "expected": [{"a": 0.936977, "b": 0.333333},
                          {"b": 0.5, "c": 0.702733}]},
            {"args": [[]], "expected": []},
            {"args": [["Hello, world!", "world"]],
             "expected": [{"hello": 0.702733, "world": 0.5}, {"world": 1.0}]},
        ],
        tags=["nlp", "text representation", "tf-idf"],
    ),
    E(
        "nlp-bigram-prob",
        "Add-k smoothed bigram probability",
        "nlp",
        "intermediate",
        "Given `corpus` (a list of token lists), `prev` and `word`, return the add-1 smoothed "
        "probability P(word | prev) rounded to 6 decimals. Vocabulary is every unique token in the "
        "corpus; unseen pairs still get smoothing.",
        "def solve(corpus, prev, word):\n    # return the smoothed probability\n    pass\n",
        "from collections import Counter\n\ndef solve(corpus, prev, word):\n    vocab = {token for doc in corpus for token in doc}\n    bigrams = Counter()\n    prev_counts = Counter()\n    for doc in corpus:\n        for left, right in zip(doc, doc[1:]):\n            bigrams[(left, right)] += 1\n            prev_counts[left] += 1\n    return round((bigrams[(prev, word)] + 1) / (prev_counts[prev] + len(vocab)), 6)\n",
        "Smoothing assigns some probability to unseen pairs so the model never returns zero. The denominator uses the vocabulary size, which is why V matters.",
        "O(total tokens).",
        "Mention the trade-off: more smoothing lowers the probability of observed pairs; k is tuned on held-out data and evaluated with perplexity.",
        cases=[
            {"args": [[["a", "b"], ["a", "c"]], "a", "b"], "expected": 0.4},
            {"args": [[["a", "b"], ["a", "c"]], "a", "z"], "expected": 0.2},
            {"args": [[["a", "b"], ["a", "c"]], "x", "a"], "expected": 0.333333},
        ],
        tags=["nlp", "language models", "smoothing"],
    ),
    E(
        "nlp-edit-distance",
        "Levenshtein edit distance",
        "nlp",
        "intermediate",
        "Return the minimum number of single-character insertions, deletions or substitutions needed "
        "to turn `a` into `b`.",
        "def solve(a, b):\n    # return the edit distance\n    pass\n",
        "def solve(a, b):\n    previous = list(range(len(b) + 1))\n    for i, ca in enumerate(a, start=1):\n        current = [i]\n        for j, cb in enumerate(b, start=1):\n            cost = 0 if ca == cb else 1\n            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost))\n        previous = current\n    return previous[-1]\n",
        "The DP state is the distance between prefixes. Each cell takes the cheapest of delete, "
        "insert or substitute. Keeping only two rows reduces memory to O(len(b)).",
        "O(len(a) * len(b)) time, O(len(b)) space.",
        "Mention the use in spell correction, fuzzy matching and diffing, and that the cost model can be weighted.",
        cases=[
            {"args": ["kitten", "sitting"], "expected": 3},
            {"args": ["", "abc"], "expected": 3},
            {"args": ["abc", "abc"], "expected": 0},
            {"args": ["flaw", "lawn"], "expected": 2},
        ],
        tags=["nlp", "dynamic programming", "strings"],
    ),
    E(
        "rag-markdown-chunks",
        "Heading-aware markdown chunks",
        "generative_ai",
        "intermediate",
        "Split a markdown document into one chunk per level-2 heading. Return a list of "
        "{'heading': <text after '## '>, 'body': <text until the next '## ' or end, stripped>}. "
        "Ignore anything before the first '## '. Drop sections with an empty heading.",
        "def solve(text):\n    # return [{'heading': ..., 'body': ...}]\n    pass\n",
        "def solve(text):\n    chunks = []\n    heading = None\n    body = []\n    for line in text.splitlines():\n        if line.startswith('## '):\n            if heading is not None:\n                chunks.append({'heading': heading, 'body': '\\n'.join(body).strip()})\n            heading = line[3:].strip()\n            body = []\n        elif heading is not None:\n            body.append(line)\n    if heading is not None:\n        chunks.append({'heading': heading, 'body': '\\n'.join(body).strip()})\n    return [c for c in chunks if c['heading']]\n",
        "Splitting on structure (headings) keeps each chunk about one idea, which is usually better than fixed-size windows for handbooks and documentation. Metadata is free because the heading is the section title.",
        "O(total characters); one pass over the document.",
        "Say that heading-aware chunking is only one strategy: fixed windows with overlap help when the document has no structure, and you should evaluate retrieval quality rather than assume.",
        cases=[
            {"args": ["# Title\nintro\n## A\none\n## B\ntwo\n"],
             "expected": [{"heading": "A", "body": "one"}, {"heading": "B", "body": "two"}]},
            {"args": ["no headings here"], "expected": []},
            {"args": ["## Only\nline1\nline2"], "expected": [{"heading": "Only", "body": "line1\nline2"}]},
        ],
        tags=["rag", "chunking", "markdown"],
    ),
    E(
        "rag-citation-check",
        "Validate citations against retrieved context",
        "generative_ai",
        "intermediate",
        "Given `answer` with markers like [1] or [12] and `context_ids` (the ids actually retrieved), "
        "return the sorted list of unique cited ids that are not in the context. Return [] when every "
        "citation is valid.",
        "def solve(answer, context_ids):\n    # return sorted invalid citation ids\n    pass\n",
        "import re\n\ndef solve(answer, context_ids):\n    cited = {int(n) for n in re.findall(r'\\[(\\d+)\\]', answer)}\n    allowed = {int(i) for i in context_ids}\n    return sorted(cited - allowed)\n",
        "A citation is only trustworthy if the cited passage was actually retrieved. Checking this automatically catches the common 'looks grounded but cites nothing real' failure.",
        "O(length of answer + number of ids).",
        "Mention that citation validity is necessary but not sufficient: the cited passage must also support the claim, which needs a faithfulness check.",
        cases=[
            {"args": ["See [1] and [3].", ["1", "2"]], "expected": [3]},
            {"args": ["No citations", ["1"]], "expected": []},
            {"args": ["[12] and [2]", [2]], "expected": [12]},
        ],
        tags=["rag", "evaluation", "citations"],
    ),
    E(
        "rag-hybrid-fusion",
        "Fuse lexical and vector scores",
        "generative_ai",
        "intermediate",
        "Given `bm25` and `vector` score lists of equal length and a weight `alpha`, min-max "
        "normalise each list (a constant list normalises to zeros), then return "
        "round(alpha * bm25_norm + (1 - alpha) * vector_norm, 6) for each item.",
        "def solve(bm25, vector, alpha):\n    # return the fused scores\n    pass\n",
        "def solve(bm25, vector, alpha):\n    def norm(values):\n        lo, hi = min(values), max(values)\n        if hi == lo:\n            return [0.0] * len(values)\n        return [(v - lo) / (hi - lo) for v in values]\n    a, b = norm(bm25), norm(vector)\n    return [round(alpha * x + (1 - alpha) * y, 6) for x, y in zip(a, b)]\n",
        "Raw BM25 and cosine scores live on different scales, so adding them directly is meaningless. Min-max normalisation makes the weighted blend interpretable.",
        "O(n).",
        "Note the weakness: min-max depends on the candidate set, so scores are not comparable across queries. Rank fusion is the alternative.",
        cases=[
            {"args": [[1, 3], [4, 2], 0.5], "expected": [0.5, 0.5]},
            {"args": [[0, 10], [0, 10], 0.7], "expected": [0.0, 1.0]},
            {"args": [[5, 5], [1, 3], 0.5], "expected": [0.0, 0.5]},
        ],
        tags=["rag", "hybrid search", "ranking"],
    ),
    E(
        "rag-faithfulness",
        "Tiny faithfulness heuristic",
        "generative_ai",
        "advanced",
        "Estimate whether an answer is supported by `context`. Take the unique lowercase "
        "alphanumeric words of the answer longer than 3 characters, excluding the stopwords "
        "{'this', 'that', 'with', 'from', 'have', 'will', 'your', 'they', 'them', 'what', 'when'}. "
        "Return the fraction that also appear in the context, rounded to 2 decimals. An answer with "
        "no content words returns 1.0.",
        "def solve(answer, context):\n    # return the support fraction\n    pass\n",
        "import re\n\nSTOP = {'this', 'that', 'with', 'from', 'have', 'will', 'your', 'they', 'them', 'what', 'when'}\n\ndef solve(answer, context):\n    words = {w for w in re.findall(r'[a-z0-9]+', answer.lower()) if len(w) > 3 and w not in STOP}\n    if not words:\n        return 1.0\n    context_words = set(re.findall(r'[a-z0-9]+', context.lower()))\n    return round(len(words & context_words) / len(words), 2)\n",
        "This is a cheap overlap heuristic, not a proof of grounding. It catches answers that introduce lots of unsupported words, but it can be fooled by paraphrases and by copying context words into a wrong claim.",
        "O(length of answer + context).",
        "Be explicit that this is a heuristic. A stronger check uses an entailment model or an LLM judge, calibrated against human labels.",
        cases=[
            {"args": ["Python data analysis", "Python is used for data analysis"], "expected": 1.0},
            {"args": ["Python Java", "Python only"], "expected": 0.5},
            {"args": ["", "anything"], "expected": 1.0},
            {"args": ["the and", "nothing"], "expected": 1.0},
        ],
        tags=["rag", "evaluation", "faithfulness"],
    ),
    E(
        "agent-parse-tool-call",
        "Parse and validate a tool call",
        "ai_agents",
        "intermediate",
        "A model reply may contain a tool call as JSON, possibly surrounded by prose. Extract the first JSON object and validate it: 'tool' must be a non-empty string and 'arguments' must be an object. Return {'tool': ..., 'arguments': ...} on success, {'error': 'no_call'} when there is no JSON object, or {'error': 'invalid_call'} when it is malformed.",
        "def solve(reply):\n    # return the validated call or an error object\n    pass\n",
        "import json\n\ndef solve(reply):\n    start = reply.find('{')\n    if start == -1:\n        return {'error': 'no_call'}\n    try:\n        obj, _end = json.JSONDecoder().raw_decode(reply, start)\n    except json.JSONDecodeError:\n        return {'error': 'invalid_call'}\n    if not isinstance(obj, dict):\n        return {'error': 'invalid_call'}\n    tool, arguments = obj.get('tool'), obj.get('arguments')\n    if not isinstance(tool, str) or not tool.strip() or not isinstance(arguments, dict):\n        return {'error': 'invalid_call'}\n    return {'tool': tool, 'arguments': arguments}\n",
        "Never execute a tool call you have not parsed and validated: the arguments are untrusted model output. raw_decode reads one JSON value and ignores trailing prose, which is exactly the shape of a model reply.",
        "O(length of the reply).",
        "Mention schema validation for each argument (types, enums, required fields) and an allowlist of tools before execution.",
        cases=[
            {"args": ["Sure: {\"tool\": \"search\", \"arguments\": {\"q\": \"x\"}}"],
             "expected": {"tool": "search", "arguments": {"q": "x"}}},
            {"args": ["no call here"], "expected": {"error": "no_call"}},
            {"args": ["{\"arguments\": {}}"], "expected": {"error": "invalid_call"}},
            {"args": ["{\"tool\": \"search\", \"arguments\": []}"], "expected": {"error": "invalid_call"}},
            {"args": ["{\"tool\": \"\", \"arguments\": {}}"], "expected": {"error": "invalid_call"}},
        ],
        tags=["agents", "tool calling", "validation"],
    ),
    E(
        "agent-budget-stop",
        "Stop an agent at its budget",
        "ai_agents",
        "beginner",
        "Given a list of per-step `costs` and a `budget`, return the 0-based index of the first step that would push the total over the budget, or -1 if every step fits. A step that exactly reaches the budget is allowed.",
        "def solve(costs, budget):\n    # return the first blocked index or -1\n    pass\n",
        "def solve(costs, budget):\n    spent = 0\n    for index, cost in enumerate(costs):\n        if spent + cost > budget:\n            return index\n        spent += cost\n    return -1\n",
        "A budget is checked before executing the step, not after paying for it. Returning the index lets the loop stop and ask for approval instead of silently continuing.",
        "O(n).",
        "Mention that real agents need several budgets at once: steps, tokens, money and wall time.",
        cases=[
            {"args": [[1, 2, 3], 5], "expected": 2},
            {"args": [[1, 1], 5], "expected": -1},
            {"args": [[5], 5], "expected": -1},
            {"args": [[6], 5], "expected": 0},
            {"args": [[], 10], "expected": -1},
        ],
        tags=["agents", "safety", "budget"],
    ),
    E(
        "agent-tool-result-summary",
        "Bound a tool observation",
        "ai_agents",
        "intermediate",
        "Tool output can be huge. If `text` is at most `limit` characters, return it unchanged. Otherwise keep the first limit // 2 characters and the last limit - limit // 2 characters, joined by '\\n...[truncated N chars]...\\n' where N is the number of dropped characters.",
        "def solve(text, limit):\n    # return the bounded observation\n    pass\n",
        "def solve(text, limit):\n    if len(text) <= limit:\n        return text\n    head = limit // 2\n    tail = limit - head\n    dropped = len(text) - limit\n    return text[:head] + f'\\n...[truncated {dropped} chars]...\\n' + text[-tail:]\n",
        "Truncation protects the context window and the cost budget. Keeping head and tail preserves both the beginning and the error at the end, which a plain slice would lose.",
        "O(limit).",
        "Mention that a summary should be labelled as truncated, and that structured tool output is better compressed by selecting fields than by cutting characters.",
        cases=[
            {"args": ["short", 10], "expected": "short"},
            {"args": ["abcdefghij", 10], "expected": "abcdefghij"},
            {"args": ["abcdefghijklmnopqrstuvwxyz0123456789", 10],
             "expected": "abcde\n...[truncated 26 chars]...\n56789"},
        ],
        tags=["agents", "context", "tool output"],
    ),
    E(
        "ml-logistic-step",
        "One logistic-regression gradient step",
        "machine_learning",
        "intermediate",
        "Given `weights`, one input `x`, the true label `y` (0 or 1) and learning rate `lr`, return the weights after one gradient-descent step of logistic regression, rounded to 6 decimals. p = sigmoid(w·x); gradient = (p - y) * x.",
        "def solve(weights, x, y, lr):\n    # return the updated weights\n    pass\n",
        "import math\n\ndef solve(weights, x, y, lr):\n    z = sum(w * v for w, v in zip(weights, x))\n    p = 1 / (1 + math.exp(-z))\n    return [round(w - lr * (p - y) * v, 6) for w, v in zip(weights, x)]\n",
        "The gradient of binary cross-entropy with a sigmoid is (p - y) * x, which is why the update is so clean. This is one step, not training.",
        "O(d) for d features.",
        "Say that the full training loop repeats this over batches with regularisation and a convergence check.",
        cases=[
            {"args": [[0, 0], [1, 1], 1, 0.1], "expected": [0.05, 0.05]},
            {"args": [[1, -1], [2, 0], 0, 1.0], "expected": [-0.761594, -1.0]},
        ],
        tags=["machine learning", "gradient descent", "classification"],
    ),
    E(
        "ml-kmeans-step",
        "One k-means iteration",
        "machine_learning",
        "intermediate",
        "Given `points` and `centroids`, assign each point to its nearest centroid (ties go to the lower index), then return the new centroids as the mean of their assigned points, each coordinate rounded to 6 decimals. An empty cluster keeps its previous centroid.",
        "def solve(points, centroids):\n    # return one updated centroid per cluster\n    pass\n",
        "def solve(points, centroids):\n    k = len(centroids)\n    groups = [[] for _ in range(k)]\n    for point in points:\n        best = min(range(k), key=lambda i: (sum((a - b) ** 2 for a, b in zip(point, centroids[i])), i))\n        groups[best].append(point)\n    out = []\n    for old, group in zip(centroids, groups):\n        if not group:\n            out.append(list(old))\n            continue\n        out.append([round(sum(p[d] for p in group) / len(group), 6) for d in range(len(old))])\n    return out\n",
        "Assignment then update is one Lloyd iteration. Convergence is when assignments stop changing, not when centroids stop moving by an arbitrary epsilon.",
        "O(n * k * d) per iteration.",
        "Mention that k-means tends to find spherical clusters and depends on the initialisation (k-means++).",
        cases=[
            {"args": [[[0, 0], [10, 0], [1, 1]], [[0, 0], [9, 0]]],
             "expected": [[0.5, 0.5], [10.0, 0.0]]},
            {"args": [[], [[1, 1]]], "expected": [[1, 1]]},
        ],
        tags=["machine learning", "clustering", "k-means"],
    ),
    E(
        "ml-entropy",
        "Entropy of label counts",
        "machine_learning",
        "beginner",
        "Return the Shannon entropy (base 2) of the labels in `labels`, rounded to 6 decimals. An empty list returns 0.0.",
        "def solve(labels):\n    # return entropy in bits\n    pass\n",
        "import math\nfrom collections import Counter\n\ndef solve(labels):\n    if not labels:\n        return 0.0\n    counts = Counter(labels)\n    n = len(labels)\n    return round(-sum((c / n) * math.log2(c / n) for c in counts.values()), 6)\n",
        "Entropy measures impurity: 0 for a pure node and log2(k) for k equally likely classes. Decision trees choose the split that reduces it most.",
        "O(n).",
        "Mention information gain and the Gini alternative.",
        cases=[
            {"args": [["a", "a", "b", "b"]], "expected": 1.0},
            {"args": [["a", "a", "a", "a"]], "expected": 0.0},
            {"args": [["a", "a", "a", "b"]], "expected": 0.811278},
            {"args": [[]], "expected": 0.0},
        ],
        tags=["machine learning", "decision trees", "entropy"],
    ),
    E(
        "dl-max-pool",
        "2D max pooling",
        "deep_learning",
        "intermediate",
        "Given a square `matrix` and a `size`, return the max-pooled matrix with stride equal to `size` (the shape is assumed divisible), rounded to 6 decimals if the values are floats.",
        "def solve(matrix, size):\n    # return the pooled matrix\n    pass\n",
        "def solve(matrix, size):\n    n = len(matrix)\n    out = []\n    for r in range(0, n, size):\n        row = []\n        for c in range(0, n, size):\n            window = [matrix[i][j] for i in range(r, r + size) for j in range(c, c + size)]\n            value = max(window)\n            row.append(round(value, 6) if isinstance(value, float) else value)\n        out.append(row)\n    return out\n",
        "Pooling reduces spatial size and adds local translation invariance. Max pooling keeps the strongest activation; average pooling smooths.",
        "O(n^2) for an n x n input.",
        "Mention that pooling is not always used now; strided convolutions are an alternative.",
        cases=[
            {"args": [[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]], 2],
             "expected": [[6, 8], [14, 16]]},
            {"args": [[[1, 2], [3, 4]], 2], "expected": [[4]]},
            {"args": [[[1.5, 2.5], [3.5, 4.5]], 2], "expected": [[4.5]]},
        ],
        tags=["deep learning", "cnn", "pooling"],
    ),
    E(
        "dl-batch-norm-inference",
        "BatchNorm at inference",
        "deep_learning",
        "advanced",
        "At inference BatchNorm uses running statistics: out = gamma * (x - mean) / sqrt(var + eps) + beta, elementwise, rounded to 6 decimals.",
        "def solve(x, mean, var, gamma, beta, eps=0.00001):\n    # return the normalised values\n    pass\n",
        "import math\n\ndef solve(x, mean, var, gamma, beta, eps=0.00001):\n    return [round(g * (v - m) / math.sqrt(s + eps) + b, 6)\n            for v, m, s, g, b in zip(x, mean, var, gamma, beta)]\n",
        "Training normalises with batch statistics and updates running estimates; inference must use the running estimates so one example's output does not depend on the others.",
        "O(d).",
        "Mention the train/eval mode difference and why forgetting it is a classic bug.",
        cases=[
            {"args": [[1, 2], [0, 0], [1, 1], [2, 2], [1, 1], 0], "expected": [3.0, 5.0]},
            {"args": [[2], [2], [4], [1], [0], 0], "expected": [0.0]},
        ],
        tags=["deep learning", "normalisation", "inference"],
    ),
    E(
        "tf-positional-encoding",
        "Sinusoidal positional encoding",
        "deep_learning",
        "intermediate",
        "Return a `max_len` x `d` positional-encoding table: PE(pos, 2i) = sin(pos / 10000^(2i/d)), PE(pos, 2i+1) = cos(pos / 10000^(2i/d)). Round to 6 decimals. `d` is even.",
        "def solve(max_len, d):\n    # return the encoding table\n    pass\n",
        "import math\n\ndef solve(max_len, d):\n    table = []\n    for pos in range(max_len):\n        row = []\n        for i in range(d // 2):\n            angle = pos / (10000 ** (2 * i / d))\n            row.extend([round(math.sin(angle), 6), round(math.cos(angle), 6)])\n        table.append(row)\n    return table\n",
        "Attention is permutation-invariant, so position must be injected. Sinusoids give every position a unique pattern and relative offsets have a linear structure.",
        "O(max_len * d).",
        "Mention learned and rotary (RoPE) alternatives and the extrapolation problem.",
        cases=[
            {"args": [1, 4], "expected": [[0.0, 1.0, 0.0, 1.0]]},
            {"args": [2, 2], "expected": [[0.0, 1.0], [0.841471, 0.540302]]},
        ],
        tags=["transformers", "positional encoding", "deep learning"],
    ),
    E(
        "java-binary-search",
        "Binary search in Java",
        "java",
        "beginner",
        "Read an integer n, then n sorted integers, then a target. Print the 0-based index of the target or -1. Use binary search, not a linear scan.",
        "import java.util.Scanner;\n\npublic class Solution {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        int n = sc.nextInt();\n        int[] a = new int[n];\n        for (int i = 0; i < n; i++) a[i] = sc.nextInt();\n        int target = sc.nextInt();\n        System.out.println(-1);  // TODO: binary search\n    }\n}\n",
        "import java.util.Scanner;\n\npublic class Solution {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        int n = sc.nextInt();\n        int[] a = new int[n];\n        for (int i = 0; i < n; i++) a[i] = sc.nextInt();\n        int target = sc.nextInt();\n        int lo = 0, hi = n - 1, answer = -1;\n        while (lo <= hi) {\n            int mid = (lo + hi) >>> 1;\n            if (a[mid] == target) { answer = mid; break; }\n            if (a[mid] < target) lo = mid + 1; else hi = mid - 1;\n        }\n        System.out.println(answer);\n    }\n}\n",
        "The loop maintains that the answer, if it exists, is inside [lo, hi]. Using >>> 1 avoids overflow of lo + hi for large arrays.",
        "O(log n) time, O(1) space beyond the input array.",
        "Say out loud that the array must be sorted, and that returning mid immediately is safe because you found an exact match.",
        cases=[
            {"stdin": "5\n1 3 5 7 9\n7\n", "expected_stdout": "3"},
            {"stdin": "4\n1 2 3 4\n5\n", "expected_stdout": "-1"},
            {"stdin": "1\n10\n10\n", "expected_stdout": "0"},
        ],
        harness="java",
        entrypoint="Solution",
        tags=["java", "binary search", "dsa"],
    ),
    E(
        "java-reverse-words",
        "Reverse words in Java",
        "java",
        "beginner",
        "Read one line and print its words in reverse order, separated by single spaces. Extra spaces in the input should be ignored.",
        "import java.util.Scanner;\n\npublic class Solution {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        String line = sc.nextLine();\n        System.out.println(line);  // TODO\n    }\n}\n",
        "import java.util.Scanner;\n\npublic class Solution {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        String line = sc.nextLine().trim().replaceAll(\" +\", \" \");\n        if (line.isEmpty()) { System.out.println(); return; }\n        String[] words = line.split(\" \");\n        StringBuilder out = new StringBuilder();\n        for (int i = words.length - 1; i >= 0; i--) {\n            if (out.length() > 0) out.append(' ');\n            out.append(words[i]);\n        }\n        System.out.println(out);\n    }\n}\n",
        "Normalise whitespace first, then walk the array backwards into a StringBuilder to avoid O(n^2) string concatenation.",
        "O(n) time and O(n) space for the output.",
        "Mention that StringBuilder avoids repeated string copies, and that split on a single space is safe after normalisation.",
        cases=[
            {"stdin": "the quick brown fox\n", "expected_stdout": "fox brown quick the"},
            {"stdin": "hello\n", "expected_stdout": "hello"},
            {"stdin": "a  b   c\n", "expected_stdout": "c b a"},
        ],
        harness="java",
        entrypoint="Solution",
        tags=["java", "strings", "dsa"],
    ),
    E(
        "torch-linear-layer",
        "A linear layer with PyTorch tensors",
        "deep_learning",
        "intermediate",
        "Given `x` (list of input rows), `w` (list of output rows) and `b`, return `x @ w.T + b` as a nested list, rounded to 6 decimals. Use PyTorch tensors and convert back with `.tolist()`.",
        "import torch\n\ndef solve(x, w, b):\n    # return a nested list\n    pass\n",
        "import torch\n\ndef solve(x, w, b):\n    tx = torch.tensor(x, dtype=torch.float64)\n    tw = torch.tensor(w, dtype=torch.float64)\n    tb = torch.tensor(b, dtype=torch.float64)\n    out = tx @ tw.T + tb\n    return [[round(value, 6) for value in row] for row in out.tolist()]\n",
        "A linear layer is y = xW^T + b. The transpose aligns the inner dimensions: (n, in) @ (in, out) -> (n, out); the bias broadcasts across rows.",
        "O(batch * in * out) for the matrix multiplication.",
        "Mention shape alignment first, then broadcasting of the bias, and why float64 makes test comparisons stable.",
        cases=[
            {"args": [[[1, 2], [3, 4]], [[1, 0], [0, 1]], [1, 1]], "expected": [[2.0, 3.0], [4.0, 5.0]]},
            {"args": [[[1, 2], [3, 4]], [[2, 0], [0, 2]], [0, 0]], "expected": [[2.0, 4.0], [6.0, 8.0]]},
            {"args": [[[1, 2, 3]], [[1, 1, 1]], [10]], "expected": [[16.0]]},
        ],
        tags=["deep learning", "pytorch", "tensors"],
    ),
    E(
        "py-max-subarray",
        "Maximum subarray (Kadane)",
        "python",
        "beginner",
        "Return the largest sum of any non-empty contiguous subarray of `nums`.",
        "def solve(nums):\n    # return the maximum subarray sum\n    pass\n",
        "def solve(nums):\n    best = current = nums[0]\n    for value in nums[1:]:\n        current = max(value, current + value)\n        best = max(best, current)\n    return best\n",
        "At each index, either extend the previous subarray or start fresh. `current` is the best sum ending here; `best` is the best anywhere. O(n) time, O(1) space.",
        "O(n) time, O(1) space.",
        "State the brute force O(n^2), then explain why the best-ending-here state is enough to get O(n).",
        cases=[
            {"args": [[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "expected": 6},
            {"args": [[1]], "expected": 1},
            {"args": [[-5, -2, -9]], "expected": -2},
        ],
        tags=["arrays", "dynamic programming"],
    ),
    E(
        "py-valid-parentheses",
        "Valid parentheses",
        "python",
        "beginner",
        "Given a string containing only ()[]{}, return True if every bracket is closed in the correct order.",
        "def solve(text):\n    # return True or False\n    pass\n",
        "def solve(text):\n    pairs = {')': '(', ']': '[', '}': '{'}\n    stack = []\n    for char in text:\n        if char in '([{':\n            stack.append(char)\n        elif char in pairs:\n            if not stack or stack.pop() != pairs[char]:\n                return False\n    return not stack\n",
        "Push open brackets; on a close, the top must match. The final empty check rejects unclosed opens.",
        "O(n) time, O(n) space.",
        "Mention the three failure cases: wrong pair, close with empty stack, leftover opens.",
        cases=[
            {"args": ["()[]{}"], "expected": True},
            {"args": ["(]"], "expected": False},
            {"args": ["([)]"], "expected": False},
            {"args": ["("], "expected": False},
            {"args": [""], "expected": True},
        ],
        tags=["stack", "strings"],
    ),
    E(
        "py-climb-stairs",
        "Climbing stairs",
        "python",
        "beginner",
        "You can climb 1 or 2 steps at a time. Return the number of distinct ways to climb `n` steps.",
        "def solve(n):\n    # return the number of ways\n    pass\n",
        "def solve(n):\n    a, b = 1, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n",
        "The ways to reach step n equal the ways to n-1 plus n-2 (the last jump is 1 or 2). That is Fibonacci with two rolling variables.",
        "O(n) time, O(1) space.",
        "Write the recurrence, then say why two variables are enough.",
        cases=[
            {"args": [2], "expected": 2},
            {"args": [3], "expected": 3},
            {"args": [0], "expected": 1},
            {"args": [10], "expected": 89},
        ],
        tags=["dynamic programming", "fibonacci"],
    ),
    E(
        "py-coin-change",
        "Coin change (minimum coins)",
        "python",
        "intermediate",
        "Given coin denominations `coins` and an `amount`, return the fewest coins that make the amount, or -1 if impossible.",
        "def solve(coins, amount):\n    # return the minimum count or -1\n    pass\n",
        "def solve(coins, amount):\n    INF = float('inf')\n    dp = [0] + [INF] * amount\n    for value in range(1, amount + 1):\n        for coin in coins:\n            if coin <= value:\n                dp[value] = min(dp[value], dp[value - coin] + 1)\n    return -1 if dp[amount] == INF else dp[amount]\n",
        "dp[x] is the minimum coins for x. Try every coin as the last one: dp[x] = 1 + min(dp[x - coin]). Initialise unreachable to infinity.",
        "O(amount * len(coins)) time, O(amount) space.",
        "Explain why greedy fails for coins like [1, 3, 4] and amount 6.",
        cases=[
            {"args": [[1, 2, 5], 11], "expected": 3},
            {"args": [[2], 3], "expected": -1},
            {"args": [[1], 0], "expected": 0},
            {"args": [[1, 3, 4], 6], "expected": 2},
        ],
        tags=["dynamic programming", "greedy counterexample"],
    ),
    E(
        "py-lis",
        "Longest increasing subsequence",
        "python",
        "intermediate",
        "Return the length of the longest strictly increasing subsequence of `nums`.",
        "def solve(nums):\n    # return the length\n    pass\n",
        "def solve(nums):\n    dp = [1] * len(nums)\n    for i in range(len(nums)):\n        for j in range(i):\n            if nums[j] < nums[i]:\n                dp[i] = max(dp[i], dp[j] + 1)\n    return max(dp, default=0)\n",
        "dp[i] is the best increasing subsequence ending at i. For every earlier smaller value, extend it. O(n^2); a patience-sorting variant is O(n log n).",
        "O(n^2) time, O(n) space (O(n log n) with binary search).",
        "Give the O(n^2) recurrence first, then describe the tails array for O(n log n).",
        cases=[
            {"args": [[10, 9, 2, 5, 3, 7, 101, 18]], "expected": 4},
            {"args": [[0, 1, 0, 3, 2, 3]], "expected": 4},
            {"args": [[7, 7, 7]], "expected": 1},
            {"args": [[]], "expected": 0},
        ],
        tags=["dynamic programming", "binary search"],
    ),
    E(
        "py-word-break",
        "Word break",
        "python",
        "intermediate",
        "Return True if `text` can be segmented into one or more words from `words`.",
        "def solve(text, words):\n    # return True or False\n    pass\n",
        "def solve(text, words):\n    vocabulary = set(words)\n    dp = [True] + [False] * len(text)\n    for end in range(1, len(text) + 1):\n        dp[end] = any(\n            dp[start] and text[start:end] in vocabulary\n            for start in range(end)\n        )\n    return dp[-1]\n",
        "dp[i] means the prefix of length i can be segmented. Try every split point j: dp[j] and text[j:i] is a word. Using a set keeps each check O(1) average.",
        "O(n^2) time in the simple version, O(n) space.",
        "Mention the trie optimisation for many words and the substring cost.",
        cases=[
            {"args": ["leetcode", ["leet", "code"]], "expected": True},
            {"args": ["applepenapple", ["apple", "pen"]], "expected": True},
            {"args": ["catsandog", ["cats", "dog", "sand", "and", "cat"]], "expected": False},
            {"args": ["", ["a"]], "expected": True},
        ],
        tags=["dynamic programming", "strings"],
    ),
    E(
        "py-number-of-islands",
        "Number of islands",
        "python",
        "intermediate",
        "Given a grid of 1 (land) and 0 (water), return the number of connected land components (4-directional).",
        "def solve(grid):\n    # return the island count\n    pass\n",
        "def solve(grid):\n    if not grid:\n        return 0\n    rows, cols = len(grid), len(grid[0])\n    count = 0\n    for r in range(rows):\n        for c in range(cols):\n            if grid[r][c] != 1:\n                continue\n            count += 1\n            stack = [(r, c)]\n            grid[r][c] = 0\n            while stack:\n                x, y = stack.pop()\n                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n                    nx, ny = x + dx, y + dy\n                    if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == 1:\n                        grid[nx][ny] = 0\n                        stack.append((nx, ny))\n    return count\n",
        "Each unvisited land cell starts an island; flood fill with BFS/DFS and mark visited by zeroing. Mutating the input is fine here but copy it if the caller needs it.",
        "O(rows * cols) time and space in the worst case.",
        "Say that marking on push (not pop) prevents duplicate work, and mention union-find as an alternative.",
        cases=[
            {"args": [[[1, 1, 0], [0, 1, 0], [0, 0, 1]]], "expected": 2},
            {"args": [[[0, 0], [0, 0]]], "expected": 0},
            {"args": [[[1]]], "expected": 1},
        ],
        tags=["graphs", "bfs", "grid"],
    ),
    E(
        "py-course-schedule",
        "Course schedule (cycle detection)",
        "python",
        "advanced",
        "Given `num_courses` and `prerequisites` as [a, b] pairs (b must be taken before a), return True if all courses can be finished.",
        "def solve(num_courses, prerequisites):\n    # return True if there is no cycle\n    pass\n",
        "def solve(num_courses, prerequisites):\n    from collections import deque\n    graph = [[] for _ in range(num_courses)]\n    indegree = [0] * num_courses\n    for after, before in prerequisites:\n        graph[before].append(after)\n        indegree[after] += 1\n    queue = deque(i for i in range(num_courses) if indegree[i] == 0)\n    seen = 0\n    while queue:\n        node = queue.popleft()\n        seen += 1\n        for neighbour in graph[node]:\n            indegree[neighbour] -= 1\n            if indegree[neighbour] == 0:\n                queue.append(neighbour)\n    return seen == num_courses\n",
        "Kahn's algorithm: repeatedly take a course with no remaining prerequisites. If fewer than all courses are taken, a cycle remains, so it is impossible.",
        "O(V + E) time, O(V + E) space.",
        "Explain the cycle criterion: a leftover node has a prerequisite that depends on it.",
        cases=[
            {"args": [2, [[1, 0]]], "expected": True},
            {"args": [2, [[1, 0], [0, 1]]], "expected": False},
            {"args": [4, [[1, 0], [2, 0], [3, 1], [3, 2]]], "expected": True},
            {"args": [1, []], "expected": True},
        ],
        tags=["graphs", "topological sort"],
    ),
    E(
        "py-kth-largest",
        "Kth largest element",
        "python",
        "intermediate",
        "Return the k-th largest element in `nums` (1-based k, not the k-th distinct value).",
        "def solve(nums, k):\n    # return the kth largest\n    pass\n",
        "import heapq\n\ndef solve(nums, k):\n    return heapq.nlargest(k, nums)[-1]\n",
        "A size-k min-heap keeps the k largest seen so far; its root is the answer. Sorting is O(n log n), the heap is O(n log k). Quickselect gives O(n) average.",
        "O(n log k) time with the heap, O(k) space.",
        "Compare sorting, heap and quickselect, and mention worst-case O(n^2) for quickselect.",
        cases=[
            {"args": [[3, 2, 1, 5, 6, 4], 2], "expected": 5},
            {"args": [[3, 2, 3, 1, 2, 4, 5, 5, 6], 4], "expected": 4},
            {"args": [[1], 1], "expected": 1},
        ],
        tags=["heap", "selection"],
    ),
    E(
        "py-product-except-self",
        "Product of array except self",
        "python",
        "intermediate",
        "Return an array where out[i] is the product of all elements except nums[i]. Do not use division.",
        "def solve(nums):\n    # return the product array\n    pass\n",
        "def solve(nums):\n    out = [1] * len(nums)\n    prefix = 1\n    for i, value in enumerate(nums):\n        out[i] = prefix\n        prefix *= value\n    suffix = 1\n    for i in range(len(nums) - 1, -1, -1):\n        out[i] *= suffix\n        suffix *= nums[i]\n    return out\n",
        "Two passes: out[i] first holds the product of everything left of i, then multiply by the product of everything right. No division, O(1) extra space beyond the output.",
        "O(n) time, O(1) extra space (output excluded).",
        "Explain why division fails with zeros, which is exactly why the two-pass approach is asked.",
        cases=[
            {"args": [[1, 2, 3, 4]], "expected": [24, 12, 8, 6]},
            {"args": [[-1, 1, 0, -3, 3]], "expected": [0, 0, 9, 0, 0]},
            {"args": [[2, 3]], "expected": [3, 2]},
        ],
        tags=["arrays", "prefix products"],
    ),
    E(
        "py-longest-unique-substring",
        "Longest substring without repeats",
        "python",
        "intermediate",
        "Return the length of the longest substring of `text` with no repeated character.",
        "def solve(text):\n    # return the length\n    pass\n",
        "def solve(text):\n    last = {}\n    best = left = 0\n    for right, char in enumerate(text):\n        if char in last and last[char] >= left:\n            left = last[char] + 1\n        last[char] = right\n        best = max(best, right - left + 1)\n    return best\n",
        "A sliding window: when a repeat appears inside the window, move the left edge past its previous position. Each index enters and leaves once, so O(n).",
        "O(n) time, O(min(n, alphabet)) space.",
        "Contrast with the brute-force O(n^2) check and explain why left never moves backwards.",
        cases=[
            {"args": ["abcabcbb"], "expected": 3},
            {"args": ["bbbbb"], "expected": 1},
            {"args": ["pwwkew"], "expected": 3},
            {"args": [""], "expected": 0},
        ],
        tags=["sliding window", "strings"],
    ),
    E(
        "py-sliding-window-max",
        "Sliding window maximum",
        "python",
        "advanced",
        "Given `nums` and window size `k`, return the maximum of every window.",
        "def solve(nums, k):\n    # return one maximum per window\n    pass\n",
        "from collections import deque\n\ndef solve(nums, k):\n    queue, out = deque(), []\n    for i, value in enumerate(nums):\n        while queue and queue[0] <= i - k:\n            queue.popleft()\n        while queue and nums[queue[-1]] <= value:\n            queue.pop()\n        queue.append(i)\n        if i >= k - 1:\n            out.append(nums[queue[0]])\n    return out\n",
        "The deque holds indices with decreasing values. The front is the current maximum; expired indices are removed from the front and dominated ones from the back. Each index enters and leaves once: O(n).",
        "O(n) time, O(k) space.",
        "Explain why a heap is O(n log k) and the deque is O(n), and what 'dominated' means.",
        cases=[
            {"args": [[1, 3, -1, -3, 5, 3, 6, 7], 3], "expected": [3, 3, 5, 5, 6, 7]},
            {"args": [[1], 1], "expected": [1]},
            {"args": [[9, 8, 7], 2], "expected": [9, 8]},
        ],
        tags=["deque", "sliding window"],
    ),
    E(
        "py-top-k-frequent",
        "Top k frequent elements",
        "python",
        "intermediate",
        "Return the `k` most frequent values in `nums`, most frequent first, ties by smaller value.",
        "def solve(nums, k):\n    # return k values\n    pass\n",
        "from collections import Counter\n\ndef solve(nums, k):\n    counts = Counter(nums)\n    ordered = sorted(counts, key=lambda value: (-counts[value], value))\n    return ordered[:k]\n",
        "Count with a hash map, then sort by (-count, value). A heap of size k gives O(n log k) for large inputs; the tie-break makes the output deterministic.",
        "O(n log n) here; O(n log k) with a heap.",
        "Mention the bucket-sort O(n) variant when frequencies are bounded by n.",
        cases=[
            {"args": [[1, 1, 1, 2, 2, 3], 2], "expected": [1, 2]},
            {"args": [[1], 1], "expected": [1]},
            {"args": [[4, 4, 5, 5, 6], 2], "expected": [4, 5]},
        ],
        tags=["hash map", "heap", "counting"],
    ),
    E(
        "py-trapping-rain-water",
        "Trapping rain water",
        "python",
        "advanced",
        "Given elevation heights, return how much water is trapped after rain.",
        "def solve(height):\n    # return trapped units\n    pass\n",
        "def solve(height):\n    left, right = 0, len(height) - 1\n    left_max = right_max = total = 0\n    while left < right:\n        if height[left] < height[right]:\n            left_max = max(left_max, height[left])\n            total += left_max - height[left]\n            left += 1\n        else:\n            right_max = max(right_max, height[right])\n            total += right_max - height[right]\n            right -= 1\n    return total\n",
        "Water above a bar is min(max left, max right) - height. Moving the shorter side inward is safe because the shorter side already bounds the water. O(n) time, O(1) space.",
        "O(n) time, O(1) space (vs O(n) space with prefix maxima).",
        "Start with the prefix/suffix max explanation, then show why two pointers remove the arrays.",
        cases=[
            {"args": [[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]], "expected": 6},
            {"args": [[4, 2, 0, 3, 2, 5]], "expected": 9},
            {"args": [[]], "expected": 0},
        ],
        tags=["two pointers", "arrays"],
    ),
    E(
        "py-jump-game",
        "Jump game",
        "python",
        "intermediate",
        "Given jump lengths, return True if you can reach the last index from index 0.",
        "def solve(nums):\n    # return True or False\n    pass\n",
        "def solve(nums):\n    reach = 0\n    for i, jump in enumerate(nums):\n        if i > reach:\n            return False\n        reach = max(reach, i + jump)\n    return True\n",
        "Track the farthest reachable index. If the current index is beyond it, you are stuck. Greedy is correct because reaching farther can only help.",
        "O(n) time, O(1) space.",
        "Explain why greedy works here but not for every jump variant (for example minimum jumps needs more state).",
        cases=[
            {"args": [[2, 3, 1, 1, 4]], "expected": True},
            {"args": [[3, 2, 1, 0, 4]], "expected": False},
            {"args": [[0]], "expected": True},
        ],
        tags=["greedy", "arrays"],
    ),
    E(
        "py-house-robber",
        "House robber",
        "python",
        "intermediate",
        "Return the maximum sum you can rob without taking two adjacent houses.",
        "def solve(nums):\n    # return the best total\n    pass\n",
        "def solve(nums):\n    take = skip = 0\n    for value in nums:\n        take, skip = skip + value, max(take, skip)\n    return max(take, skip)\n",
        "For each house, either take it (plus the best that skipped the previous) or skip it (keep the best so far). Two rolling variables replace the DP array.",
        "O(n) time, O(1) space.",
        "Write dp[i] = max(dp[i-1], dp[i-2] + value) first, then reduce it.",
        cases=[
            {"args": [[2, 7, 9, 3, 1]], "expected": 12},
            {"args": [[2, 1, 1, 2]], "expected": 4},
            {"args": [[]], "expected": 0},
        ],
        tags=["dynamic programming"],
    ),
    E(
        "py-unique-paths",
        "Unique paths",
        "python",
        "intermediate",
        "Count paths from the top-left to the bottom-right of an `m x n` grid moving only right or down.",
        "def solve(m, n):\n    # return the number of paths\n    pass\n",
        "def solve(m, n):\n    row = [1] * n\n    for _ in range(1, m):\n        for col in range(1, n):\n            row[col] += row[col - 1]\n    return row[-1]\n",
        "Each cell is reachable from above or from the left, so dp[r][c] = dp[r-1][c] + dp[r][c-1]. One row is enough if updated left to right.",
        "O(m * n) time, O(n) space.",
        "Mention the combinatorial closed form C(m+n-2, m-1) and why DP is still used for obstacles.",
        cases=[
            {"args": [3, 7], "expected": 28},
            {"args": [3, 2], "expected": 3},
            {"args": [1, 1], "expected": 1},
        ],
        tags=["dynamic programming", "grid"],
    ),
    E(
        "py-decode-ways",
        "Decode ways",
        "python",
        "advanced",
        "Letters A-Z map to 1-26. Return how many ways a digit string can be decoded.",
        "def solve(text):\n    # return the number of decodings\n    pass\n",
        "def solve(text):\n    if not text or text[0] == '0':\n        return 0\n    prev, current = 1, 1\n    for i in range(1, len(text)):\n        ways = 0\n        if text[i] != '0':\n            ways += current\n        if 10 <= int(text[i-1:i+1]) <= 26:\n            ways += prev\n        prev, current = current, ways\n    return current\n",
        "A single digit decodes unless it is 0; a pair decodes if it is 10-26. Rolling two previous values is the Fibonacci-style DP. Leading zeros kill the answer.",
        "O(n) time, O(1) space.",
        "Walk through '226' and '06' by hand; the zero handling is the whole difficulty.",
        cases=[
            {"args": ["12"], "expected": 2},
            {"args": ["226"], "expected": 3},
            {"args": ["06"], "expected": 0},
            {"args": ["10"], "expected": 1},
            {"args": ["0"], "expected": 0},
        ],
        tags=["dynamic programming", "strings"],
    ),
    E(
        "py-combination-sum",
        "Combination sum",
        "python",
        "advanced",
        "Return all unique combinations of `candidates` that sum to `target`, in sorted order (each combination sorted ascending, the list sorted lexicographically). A candidate may be reused.",
        "def solve(candidates, target):\n    # return the combinations\n    pass\n",
        "def solve(candidates, target):\n    out = []\n    def walk(start, remaining, path):\n        if remaining == 0:\n            out.append(list(path))\n            return\n        for index in range(start, len(candidates)):\n            value = candidates[index]\n            if value > remaining:\n                break\n            path.append(value)\n            walk(index, remaining - value, path)\n            path.pop()\n    walk(0, target, [])\n    return sorted(sorted(c) for c in out)\n",
        "Backtracking over a sorted candidate list: choose a value, recurse with the same index (reuse), then unchoose. Breaking when value > remaining prunes the branch. Sorting makes the output deterministic.",
        "Exponential in the worst case; O(target / min(candidate)) depth.",
        "Explain the prune and why starting at `index` prevents duplicates while allowing reuse.",
        cases=[
            {"args": [[2, 3, 6, 7], 7], "expected": [[2, 2, 3], [7]]},
            {"args": [[2, 3, 5], 8], "expected": [[2, 2, 2, 2], [2, 3, 3], [3, 5]]},
            {"args": [[2], 1], "expected": []},
        ],
        tags=["backtracking", "recursion"],
    ),
]


def required_constructs(exercise: Any) -> list[str]:
    """Static checks used by the 'static' harness, keyed by exercise slug."""
    slug = exercise.get("slug", "") if isinstance(exercise, dict) else getattr(exercise, "slug", "")
    checks = {
        "be-validate-endpoint": [
            "class AnswerRequest",
            "BaseModel",
            "Field(",
            "question_id",
            "answer",
            "@router.post",
            "422",
        ]
    }
    return checks.get(slug, [])
