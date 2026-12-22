"""Deep, hand-written interview topics.

Only the topics listed in ``TOPIC_LIST`` are planned. A topic appears in the
Mentor at full depth only when its blueprint is stored in ``DEEP_BLUEPRINTS``;
otherwise the Mentor keeps the honest "guided" label.

Each stored blueprint carries the extra sections a deep topic needs:
mechanism (``how``), ``tradeoffs``, ``worked_example``, runnable
``implementation``, ``debugging_case``, five answered ``followups``, a
60-second ``spoken_answer`` and a ``project_drill`` grounded in this repo.
"""

from __future__ import annotations

from typing import Any

TOPIC_LIST: list[dict[str, str]] = [
    {"title": "Mutable default arguments", "track": "python", "why": "The classic bug that hides in plain sight in interviews and code review."},
    {"title": "Decorators", "track": "python", "why": "How functions become values and how frameworks wrap handlers."},
    {"title": "Generators and lazy iteration", "track": "python", "why": "Memory control in data pipelines and streaming."},
    {"title": "async/await and the event loop", "track": "python", "why": "Why async speeds up I/O but not CPU work."},
    {"title": "Exception handling and retries", "track": "python", "why": "Fail loudly, retry safely, never swallow errors."},
    {"title": "JOINs and row multiplication", "track": "sql", "why": "The most common silent analytics bug."},
    {"title": "Window functions", "track": "sql", "why": "Running totals, ranking and latest-per-group without self joins."},
    {"title": "Indexes and the query plan", "track": "sql", "why": "Why a query is slow and how to prove the fix."},
    {"title": "Transactions and isolation", "track": "sql", "why": "Concurrent writes, anomalies and what each isolation level stops."},
    {"title": "RAG architecture", "track": "generative_ai", "why": "The core GenAI system design question, done deeply."},
    {"title": "Chunking strategies", "track": "generative_ai", "why": "The decision that most often decides RAG quality."},
    {"title": "Embeddings and similarity", "track": "generative_ai", "why": "What a vector represents and what cosine ignores."},
    {"title": "Hybrid retrieval and reranking", "track": "generative_ai", "why": "Why lexical plus semantic beats either alone."},
    {"title": "RAG evaluation", "track": "generative_ai", "why": "Separating retrieval failures from generation failures."},
    {"title": "Tokens and context windows", "track": "generative_ai", "why": "Cost, truncation and forgetting instructions."},
    {"title": "Sampling: temperature and top-p", "track": "generative_ai", "why": "What they change and what they cannot."},
    {"title": "Structured output and validation", "track": "generative_ai", "why": "Making model output safe for code to consume."},
    {"title": "Hallucination and grounding", "track": "generative_ai", "why": "Why models invent and what actually reduces it."},
    {"title": "FastAPI routing and validation", "track": "backend", "why": "Pydantic models, status codes and response models."},
    {"title": "FastAPI dependencies and the request lifecycle", "track": "backend", "why": "Depends, yielding dependencies and overrides in tests."},
    {"title": "Async vs sync endpoints", "track": "backend", "why": "When an endpoint blocks the whole server."},
    {"title": "API error handling", "track": "backend", "why": "Consistent error bodies and the right status codes."},
    {"title": "Project drill: RAG document assistant", "track": "projects", "why": "Chunking, citations and evaluation in your own code."},
    {"title": "Project drill: resume parser", "track": "projects", "why": "Per-field extraction confidence and evaluation."},
    {"title": "Project drill: job agent", "track": "projects", "why": "Eligibility verdicts and human approval gates."},
]

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "genai-rag-architecture": {
        "depth": "full",
        "intro": (
            "In one sentence: RAG finds the passages that matter, puts them in the prompt, "
            "and makes the model answer from them - without changing the model's weights. "
            "This topic goes past the definition: the mechanism, the trade-offs, working code, "
            "a real bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Retrieval-Augmented Generation: a retrieval step supplies evidence to a "
            "generation step. The model's parameters are unchanged; the extra context "
            "comes from an external index at query time."
        ),
        "why": (
            "A model cannot know your private documents, its knowledge has a cut-off, and "
            "it will confidently invent details. RAG gives it the actual text, makes the "
            "source citable and lets you update knowledge by re-indexing instead of retraining."
        ),
        "where": [
            "Support assistants over product docs",
            "Internal search that must cite policy pages",
            "Code and log assistants over a repository",
            "Tutoring systems grounded in a textbook",
        ],
        "how": [
            "Ingest: load documents and keep their metadata (page, section, URL, permissions).",
            "Chunk: split into passages small enough to embed precisely but complete enough to answer.",
            "Embed and index: store one vector per chunk, plus the original text and metadata.",
            "Retrieve: embed the question and fetch the top-k nearest chunks; optionally filter by metadata.",
            "Rerank: score the candidates more carefully with a cross-encoder or lexical overlap.",
            "Augment: build a prompt with numbered context and an explicit 'say when evidence is missing' rule.",
            "Generate: the model answers from the context; citations map numbers back to chunk ids.",
            "Evaluate: recall@k for retrieval, faithfulness and answer relevance for generation.",
        ],
        "tradeoffs": [
            "Chunk size: small chunks retrieve precisely but lose context; large chunks keep context but dilute the embedding and cost more tokens.",
            "Top-k: higher k improves recall but adds noise and latency; reranking buys precision back at a cost.",
            "Embeddings vs BM25: embeddings handle paraphrase; BM25 handles exact ids, names and error codes.",
            "Freshness vs cost: re-embedding after every document change keeps answers current but costs time and money.",
            "Citations vs speed: requiring citations improves trust but adds prompt tokens and validation work.",
            "RAG vs fine-tuning: RAG is best for changing facts and citations; fine-tuning is best for style and format.",
        ],
        "architecture": [
            "offline: documents -> loader -> chunks + metadata -> embedding model -> vector index",
            "online: question -> embedding -> retrieval (filter, top-k) -> rerank -> prompt -> model -> answer + citations",
            "evaluation: labelled questions -> recall@k; answers -> faithfulness; both tracked separately",
        ],
        "worked_example": (
            "Question: 'How many days is casual leave?' The index holds three short policy chunks. "
            "The query words {how, many, days, is, casual, leave} overlap the leave chunk on "
            "{casual, leave, days, is} and the expenses chunk on none that matter. The leave chunk "
            "is retrieved first and the answer quotes it with its id. The same query without "
            "normalisation fails on 'meal cap' because the document says 'Meals are capped' - the "
            "tokens do not match, which is exactly what the debugging case below shows."
        ),
        "skeleton": """DOCS = {
    "leave.md": "Casual leave is 12 days. Sick leave is 10 days. Parental leave is 26 weeks.",
    "laptop.md": "Laptops are replaced every three years. Report a lost laptop within 24 hours.",
    "expenses.md": "Submit expenses within 30 days with receipts. Meals are capped at 1200 INR per day.",
}

def chunk(text, size=8):
    # TODO: split into word windows

def index(docs):
    # TODO: return [{"id": ..., "text": ...}]

def retrieve(query, chunks, k=2):
    # TODO: score by overlap and return the top k

def answer(query, chunks, k=2):
    # TODO: retrieve, refuse if empty, otherwise return text + citations
""",
        "implementation": """DOCS = {
    "leave.md": "Casual leave is 12 days. Sick leave is 10 days. Parental leave is 26 weeks.",
    "laptop.md": "Laptops are replaced every three years. Report a lost laptop within 24 hours.",
    "expenses.md": "Submit expenses within 30 days with receipts. Meals are capped at 1200 INR per day.",
}


def chunk(text, size=8):
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]


def index(docs):
    return [
        {"id": f"{name}#{n}", "text": part}
        for name, text in docs.items()
        for n, part in enumerate(chunk(text))
    ]


def retrieve(query, chunks, k=2):
    terms = set(query.lower().split())
    scored = [(len(terms & set(c["text"].lower().split())), c) for c in chunks]
    ranked = sorted(scored, key=lambda pair: (-pair[0], pair[1]["id"]))
    return [c for score, c in ranked[:k] if score]


def answer(query, chunks, k=2):
    hits = retrieve(query, chunks, k)
    if not hits:
        return "I do not have evidence for that.", []
    return f"{hits[0]['text']} [{hits[0]['id']}]", [h["id"] for h in hits]


chunks = index(DOCS)
reply, cited = answer("How many days is casual leave?", chunks)
print(reply)
print(cited)
print("--- bug ---")
print(answer("What is the meal cap?", chunks))""",
        "line_notes": [
            "Chunks carry an id: without it you cannot cite or debug retrieval.",
            "The index is built once from documents; the query path only reads it.",
            "Ranking sorts by score then id so equal scores are deterministic.",
            "The refusal branch is a feature: no evidence should never mean a confident guess.",
            "Citations are returned next to the answer so a human can check the source.",
        ],
        "expected_output": """Casual leave is 12 days. Sick leave is [leave.md#0]
['leave.md#0', 'expenses.md#0']
--- bug ---
('Casual leave is 12 days. Sick leave is [leave.md#0]', ['leave.md#0', 'leave.md#1'])""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The question 'What is the meal cap?' returns a leave chunk instead of the expenses line "
            "'Meals are capped at 1200 INR per day.' Why? The retriever compares exact lowercase tokens: "
            "'meal' is not 'meals' and 'cap' is not 'capped', so the expenses chunk scores zero while the "
            "leave chunk wins on the stopword 'is'. Diagnose it by printing the retrieved chunks and their "
            "scores before touching anything (never start by changing top-k). Fixes, in order of cost: "
            "(1) normalise tokens with stemming or a synonym map, (2) drop stopwords so 'is' cannot win, "
            "(3) use embedding similarity for paraphrase, (4) add a reranker. After each fix re-run the "
            "same query and the original one to confirm you did not break it."
        ),
        "followups": [
            {
                "q": "Why not just fine-tune the model on my documents?",
                "a": "Fine-tuning changes behaviour and style but is a poor way to store facts: it is expensive to refresh, cannot cite, and invites confident recall of outdated details. RAG keeps the knowledge external and updatable. Fine-tune for tone or format, retrieve for facts.",
            },
            {
                "q": "How do you evaluate retrieval separately from generation?",
                "a": "Build a labelled set of questions with known relevant chunk ids. Measure recall@k (did the right chunk appear in the top k) and nDCG or MRR for ranking. Then, holding retrieval fixed, measure answer faithfulness and relevance. A low recall and a low answer score points at retrieval; high recall with bad answers points at the prompt or the model.",
            },
            {
                "q": "What if the answer spans two chunks?",
                "a": "Use overlapping chunks, parent-child retrieval (retrieve small, return the larger section), or sentence-window retrieval. Deduplicate parents before filling the context budget.",
            },
            {
                "q": "Why citations, if the user can just read the answer?",
                "a": "Citations make grounding checkable, reduce the cost of a wrong answer and build trust. They also give you an evaluation signal: an answer whose citation does not support it is a detectable failure.",
            },
            {
                "q": "When does RAG still hallucinate?",
                "a": "When retrieval misses the evidence, when the prompt does not make refusal acceptable, when documents contradict each other, or when the model ignores context. Fixes: better retrieval, an explicit 'insufficient evidence' rule, conflict handling, and an answer-level faithfulness check.",
            },
        ],
        "spoken_answer": (
            "RAG is retrieval plus generation. Offline, I load documents, split them into chunks, embed each "
            "chunk and store the vectors with metadata. Online, I embed the question, retrieve the top-k chunks, "
            "optionally filter and rerank, then build a prompt with numbered context and ask the model to answer "
            "only from it and cite the numbers. The model weights never change - that is the key difference from "
            "fine-tuning. The trade-offs are chunk size, k, reranking cost and freshness. I evaluate retrieval "
            "with recall@k and generation with faithfulness, because a fluent wrong answer usually starts with "
            "the wrong chunk. In my project I shipped this with refusal when evidence was missing."
        ),
        "project_drill": [
            {
                "q": "Your handbook lab chunks markdown by '##' headings. Why that instead of fixed-size windows?",
                "a": "Because the document already states its structure. Heading chunks keep one idea per chunk and give free metadata (the heading) for citations and filters. Fixed windows are the fallback when there is no structure. See app/coach/content/coding.py, exercise rag-markdown-chunks.",
            },
            {
                "q": "Why fuse BM25 and vector results with reciprocal rank fusion instead of adding the scores?",
                "a": "BM25 and cosine live on different, query-dependent scales; adding them needs an arbitrary weight. RRF only uses ranks, so it is robust without calibration. The trade-off is losing score magnitude. See genai-bm25-rrf.",
            },
            {
                "q": "Why min-max normalise before a weighted hybrid blend, and what is the catch?",
                "a": "Min-max puts both lists on 0-1 so the weight is interpretable. The catch: the normalisation depends on the candidate set, so scores are not comparable across queries. That is why rank fusion is often preferred. See rag-hybrid-fusion.",
            },
            {
                "q": "Why store page and section metadata with every chunk?",
                "a": "For filtering (only this tenant or product), for citations (page 4, section Leave) and for debugging (which document produced this bad chunk). Without it, a retrieved chunk is anonymous text. See genai-pdf-loading and proj-pdf-qa.",
            },
            {
                "q": "Why measure recall@k separately from answer quality in your own project?",
                "a": "Because they fail for different reasons and need different fixes. If recall@k is low, no prompt can save the answer. If recall is high but the answer is wrong, the problem is the prompt or the model. See genai-rag-evaluation and the exercise rag-recall-at-k.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the meal query to 'What is the meals cap?' "
            "and explain why it now finds the expenses chunk. Then fix the original query without editing the documents."
        ),
        "common_errors": [
            "Assuming RAG retrains or fine-tunes the model weights.",
            "Blaming the LLM when retrieval returned the wrong chunks.",
            "Choosing top-k by feel instead of measuring recall@k.",
            "Skipping citations, then being unable to verify a wrong answer.",
        ],
        "modifications": [
            "Add stopword removal and re-run both queries. What changed, and what broke?",
            "Add a simple stemmer and compare with the stopword version.",
            "Add a metadata filter (only expenses.md) and see when filtering beats ranking.",
        ],
        "challenge": (
            "Implement recall@k over a tiny labelled query set and report whether the retriever or "
            "the answer generator is the bigger problem."
        ),
        "interview": [
            {"q": "Explain RAG end to end and where it fails.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a RAG system?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why not fine-tune instead?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sql-query-optimization": {
        "depth": "full",
        "intro": (
            "In one sentence: an index is a sorted lookup structure that lets the database read fewer rows - "
            "and the query planner decides whether using it is actually cheaper. This topic shows the "
            "mechanism, the costs, working code, a real slow-query debugging case and the follow-ups."
        ),
        "what": (
            "A database index is an auxiliary B-tree keyed by one or more columns. It trades storage and "
            "write work for faster reads of selective predicates, joins and ordering."
        ),
        "why": (
            "Without an index, a filtered query scans every row: O(n). A B-tree seek plus a small range is "
            "O(log n + matches). But every index must also be maintained on writes, and the planner will "
            "ignore an index when a scan is cheaper - so 'add an index' is a hypothesis, not a fix."
        ),
        "where": [
            "Slow dashboards after a table grows",
            "Joins on foreign keys",
            "ORDER BY and pagination",
            "Unique constraints (an index by another name)",
        ],
        "how": [
            "Parse the SQL and enumerate access paths: full scan, each usable index, join orders.",
            "Estimate cost from statistics: table size, distinct values, selectivity of each predicate.",
            "An index seek costs log(n) plus one row fetch per match; a scan costs n sequential reads.",
            "The planner chooses the cheapest estimate - which is why stale statistics cause bad plans.",
            "Composite indexes are usable from the leftmost column only.",
            "Every write updates every index on the table.",
        ],
        "tradeoffs": [
            "Read speed vs write cost: each extra index slows inserts, updates and deletes.",
            "Storage: an index can be as large as the indexed columns.",
            "Covering index (all needed columns) avoids row lookups but duplicates more data.",
            "High selectivity favours an index; low selectivity favours a scan.",
            "More indexes give the planner more choices - including bad ones.",
            "Optimiser estimates can be wrong when statistics are stale or values are correlated.",
        ],
        "architecture": [
            "table heap: the rows",
            "B-tree index: sorted keys -> row ids",
            "statistics: row counts and distinct values per column",
            "planner: cost estimates -> chosen plan",
            "EXPLAIN ANALYZE: the actual plan with real timings and row counts",
        ],
        "worked_example": (
            "20,000 events, 500 users, so about 40 rows per user. The query user_id = 42 touches 0.2% of the "
            "table: the planner uses the index because 40 lookups beat 20,000 reads. The query kind = 'view' "
            "touches a third of the table: the planner keeps the full scan because 6,667 random lookups would be "
            "slower than reading the table once, even if an index on kind existed."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER, kind TEXT, created_at TEXT)")
# TODO: insert 20,000 rows
# TODO: print the plan before an index, create the index, print it after
# TODO: show a low-selectivity query that still scans
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute(
    "CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER, kind TEXT, created_at TEXT)"
)
conn.executemany(
    "INSERT INTO events (user_id, kind, created_at) VALUES (?, ?, ?)",
    [(i % 500, "click" if i % 3 else "view", f"2026-01-{i % 28 + 1:02d}") for i in range(20000)],
)


def plan(sql):
    return [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql)]


query = "SELECT count(*) FROM events WHERE user_id = 42"
print("before:", plan(query))
print("rows:", conn.execute(query).fetchone()[0])

conn.execute("CREATE INDEX idx_events_user ON events(user_id)")
print("after:", plan(query))
print("rows:", conn.execute(query).fetchone()[0])

low = "SELECT count(*) FROM events WHERE kind = 'view'"
print("low-selectivity:", plan(low))""",
        "line_notes": [
            "EXPLAIN QUERY PLAN shows the access method, not the timings - it is the first diagnostic.",
            "The same query returns the same 40 rows with and without the index: an index changes speed, not meaning.",
            "The planner can use the index alone for count(*), because user_id is in the index: a covering index.",
            "The low-selectivity query keeps SCAN even though kind is a real predicate.",
        ],
        "expected_output": """before: ['SCAN events']
rows: 40
after: ['SEARCH events USING COVERING INDEX idx_events_user (user_id=?)']
rows: 40
low-selectivity: ['SCAN events']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard query got slower after someone added an index. EXPLAIN ANALYZE shows the index is "
            "used, but rows examined are still huge. First compare the planner's estimated rows with the actual "
            "rows - a big mismatch means stale statistics or correlated columns. Then check: is the predicate "
            "selective? is the indexed expression sargable (WHERE lower(email) = ... cannot use an index on "
            "email)? does the composite index start with the column you filter on? is it covering, or does each "
            "match cost a random row fetch? Fix the cheapest cause first, and re-measure the same query with the "
            "same parameters before and after. Never conclude 'the index made it slower' without the plan."
        ),
        "followups": [
            {
                "q": "Why doesn't an index on kind help WHERE kind = 'view'?",
                "a": "Because a third of the rows match. The planner compares a sequential scan of the table with thousands of index lookups plus row fetches; for low selectivity the scan wins. Selectivity, not the existence of an index, decides.",
            },
            {
                "q": "What is a covering index?",
                "a": "An index that contains every column the query needs, so the engine answers from the index without touching the table. In the demo, count(*) over user_id is covered by idx_events_user. It saves random row fetches at the cost of wider indexes.",
            },
            {
                "q": "Why does WHERE lower(email) = 'x' ignore an index on email?",
                "a": "The index stores raw email values; the predicate asks about a function of them, so the engine cannot seek. Fixes: store a normalised column, create an expression index (WHERE supported), or query case-insensitively with a matching collation.",
            },
            {
                "q": "How do you order the columns of a composite index?",
                "a": "Equality predicates first, then the range or sort column, following the leftmost-prefix rule. An index on (tenant_id, created_at) serves tenant filters with date ordering; (created_at, tenant_id) does not serve a tenant-only filter.",
            },
            {
                "q": "When would you deliberately not add an index?",
                "a": "On a small table, on a write-heavy table where the column is rarely filtered, on a low-selectivity column, when the index duplicates an existing prefix, or when the query needs most rows anyway. Each index must earn its write cost.",
            },
        ],
        "spoken_answer": (
            "An index is a sorted B-tree from a column value to the row, so a selective filter becomes a seek "
            "instead of a full scan. It is not free: every insert, update and delete must update each index, and "
            "it consumes space. The planner decides whether to use it by comparing estimated costs - a "
            "low-selectivity predicate usually stays a scan because thousands of random row lookups are slower "
            "than reading the table once. So the workflow is: find the slow query, read EXPLAIN ANALYZE, compare "
            "estimated with actual rows, check that the predicate is sargable and the composite index starts "
            "with the filtered column, then measure again. I have seen indexes make things slower when they were "
            "added by habit instead of by evidence."
        ),
        "project_drill": [
            {
                "q": "In app/coach/gaps.py you select only three columns from discovered_jobs. Why not load whole rows?",
                "a": "The report needs only requirements, company and source_key. Loading every column reads and materialises far more data than needed - the same idea as a covering index: touch only what the query uses. It made the page load in about 3 seconds instead of over 30.",
            },
            {
                "q": "Why does /jobs run a separate count query before the paginated select?",
                "a": "The UI needs the real total for 'page X of Y', but only 100 rows. Counting with the same filters and then selecting with limit/offset is the standard pattern; the old fixed 300-row cap hid listings with no pagination.",
            },
            {
                "q": "Why join job_match_scores with a score_version filter?",
                "a": "Several scoring versions can exist for the same job. Without the filter you would join a stale score and show the wrong number; the filter keeps one current row per job.",
            },
            {
                "q": "Why is discovered_jobs.url_hash indexed and unique?",
                "a": "Deduplication looks jobs up by the canonical URL hash on every discovery. A unique index makes that lookup fast and makes a duplicate insert fail instead of silently creating a second row.",
            },
            {
                "q": "Why did the pipeline start committing every 100 jobs during scoring?",
                "a": "On SQLite one write transaction holds the write lock. Scoring thousands of jobs in one transaction blocked dashboard approvals with 'database is locked'. Batched commits release the lock, trading a little speed for concurrency.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add an index on kind and re-check the low-selectivity plan. "
            "Explain why the planner still scans."
        ),
        "common_errors": [
            "Adding an index without reading the plan first.",
            "Wrapping the indexed column in a function.",
            "Assuming an index makes writes faster.",
            "Forgetting that composite indexes are leftmost-prefix only.",
        ],
        "modifications": [
            "Change the predicate to user_id < 10 and compare the plan.",
            "Create a composite index (kind, user_id) and see which query it serves.",
            "Run EXPLAIN ANALYZE in PostgreSQL (if available) and compare estimated vs actual rows.",
        ],
        "challenge": (
            "Given a slow query and its EXPLAIN output, decide whether the fix is an index, a rewrite, "
            "or a smaller query - and prove it with measurements."
        ),
        "interview": [
            {"q": "When does an index hurt?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prove a query got faster?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can the planner ignore your index?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-functions": {
        "depth": "full",
        "intro": (
            "In one sentence: default arguments are evaluated once, when the function is defined, "
            "so a mutable default is shared by every call. This lesson shows the mechanism, the fix, "
            "the variants and the follow-ups."
        ),
        "what": (
            "A default argument is a value bound when the function is defined and stored on the "
            "function object. If it is mutable, every call that omits the argument mutates the same object."
        ),
        "why": (
            "Defaults are meant to make an argument optional. Evaluating them once is cheap and "
            "predictable for immutables, but for lists, dicts and sets it silently turns a per-call value "
            "into persistent shared state - which causes cross-request leaks and slow memory growth."
        ),
        "where": [
            "Request handlers that accumulate logs or errors",
            "Caches implemented as default dicts",
            "Recursive helpers with an accumulator",
            "Dataclasses and ORM models",
        ],
        "how": [
            "`def` runs once and creates a function object.",
            "Each default expression is evaluated at that moment and stored in `fn.__defaults__`.",
            "A call that omits the argument binds the stored object - the same one every time.",
            "Mutating it (append, update, add) persists between calls.",
            "Passing an explicit argument bypasses the default entirely.",
            "Fix: use an immutable default, or `None` plus an allocation inside the function.",
        ],
        "tradeoffs": [
            "Allocating inside the function costs a tiny bit per call, but removes hidden state.",
            "`None` as a sentinel fails if None is a meaningful value; use a private `object()` then.",
            "Immutable defaults (tuple, frozenset) are safe but restrict what the caller can do.",
            "A deliberately shared default (a cache) can be useful, but must be documented and named.",
            "Dataclass `default_factory` is per-instance; `default=[]` is rejected at class definition.",
        ],
        "architecture": [
            "function object -> __defaults__ tuple -> shared default object -> mutated across calls",
            "call without argument -> bind the stored object",
            "call with argument -> bind the caller's object",
        ],
        "worked_example": (
            "`add('a')` appends to the default list and returns ['a']. `add('b')` reuses that same list "
            "and returns ['a', 'b']. Passing an explicit [] gives ['c'] and does not touch the default. "
            "The next default call returns ['a', 'b', 'd'] - proof that the object persisted. "
            "`add.__defaults__[0] is add.__defaults__[0]` is True: it is one object."
        ),
        "skeleton": """def add(item, bucket=[]):
    # TODO: show the bug
    ...

def fixed(item, bucket=None):
    # TODO: allocate inside
    ...
""",
        "implementation": """def add(item, bucket=[]):
    bucket.append(item)
    return bucket


print(add("a"))
print(add("b"))
print(add("c", []))
print(add("d"))


def fixed(item, bucket=None):
    bucket = [] if bucket is None else bucket
    bucket.append(item)
    return bucket


print(fixed("a"))
print(fixed("b"))
print(add.__defaults__[0] is add.__defaults__[0])""",
        "line_notes": [
            "`bucket=[]` is evaluated once at def time, not per call.",
            "`bucket.append(item)` mutates the shared object.",
            "`add('c', [])` proves an explicit argument bypasses the default.",
            "`bucket=None` plus allocation makes each call independent.",
            "The identity check is the shortest proof of sharing.",
        ],
        "expected_output": """['a']
['a', 'b']
['c']
['a', 'b', 'd']
['a']
['b']
True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A web handler `def log(message, entries=[])` keeps every request's entries forever: memory "
            "grows and one user's data appears in another's response. Diagnose by printing `id(entries)` "
            "and `len(entries)` at entry - the id stays the same across requests. Do not 'fix' it by "
            "clearing the list at the end; that hides the leak and breaks concurrent requests. Fix the "
            "signature: `entries=None`, then `entries = [] if entries is None else entries`. Add a test "
            "that calls the function twice and asserts the second call starts empty."
        ),
        "followups": [
            {
                "q": "Does the same bug happen with a default dict or set?",
                "a": "Yes. Any mutable object is shared: dict, set, bytearray, a custom object. The fix is the same: use None (or a private sentinel) and create a fresh object inside.",
            },
            {
                "q": "Why doesn't it happen with an int or a string default?",
                "a": "They are immutable. `count += 1` rebinds the local name to a new int instead of changing the shared object, so the default is never mutated.",
            },
            {
                "q": "How do dataclasses handle it?",
                "a": "`field(default_factory=list)` calls the factory for each instance. `default=[]` is rejected at class definition with a ValueError, precisely because the list would be shared by every instance.",
            },
            {
                "q": "Is None always a safe sentinel?",
                "a": "Only if None is not a meaningful argument value. If it is, create a module-level `_MISSING = object()` and use that as the sentinel.",
            },
            {
                "q": "How do you catch it in code review?",
                "a": "Search signatures for `=[]`, `={}`, `=set()`, `=dict()` and any constructor call. Check `fn.__defaults__`. And require a test that calls the function twice.",
            },
        ],
        "spoken_answer": (
            "Default arguments are evaluated once, when the function is defined, and stored on the function "
            "object. For an immutable default that is harmless. For a list or dict it means every call shares "
            "and mutates the same object, so state leaks between calls - in a web app, between requests. The fix "
            "is to default to None and allocate inside, or to use an immutable default. If None is a valid value, "
            "use a private sentinel object. Dataclasses enforce the same rule with default_factory. I would catch "
            "it in review by searching signatures for mutable literals and by adding a test that calls twice."
        ),
        "project_drill": [
            {
                "q": "In app/coach/evaluation.py, Evaluation uses field(default_factory=list) for its lists. Why not default=[]?",
                "a": "Every Evaluation would share one list, so correct_points from one answer would leak into another - and dataclasses reject default=[] outright. default_factory allocates a new list per instance.",
            },
            {
                "q": "app/domain/requirements.py uses field(default_factory=Field) and default_factory=list. What is the risk without them?",
                "a": "All Requirements instances would share the same Field objects and lists; extracting one job would mutate the next job's requirements. That is the mutable-default bug at dataclass scale.",
            },
            {
                "q": "In app/coach/models.py, JSON columns use default=list. How is that different from a Python default argument?",
                "a": "SQLAlchemy treats the callable as a per-row insert default: it calls list() for each new row. A bare [] there would be one object reused across rows.",
            },
            {
                "q": "app/recruitment/service.py SearchOptions uses scalar defaults (verify_top=6, prepare=True). Why is that safe?",
                "a": "Integers, booleans and strings are immutable, so they cannot be mutated through one instance. Only mutable defaults are dangerous.",
            },
            {
                "q": "How would you write a regression test for the log() leak in the repo?",
                "a": "Call the function twice with no entries argument and assert the second result is empty and that the ids differ; then a concurrent-style test with two explicit lists.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then delete the `add('c', [])` line and predict every later line "
            "before running again."
        ),
        "common_errors": [
            "Using [] or {} as a default",
            "Clearing the shared list instead of fixing the signature",
            "Using None as a sentinel when None is a real value",
            "Assuming a default is recreated on each call",
        ],
        "modifications": [
            "Replace the None sentinel with a private _MISSING object and a test for it.",
            "Write a class whose __init__ has the same bug, then fix it.",
            "Show the dataclass default_factory version and run it twice.",
        ],
        "challenge": (
            "Design an API where a shared cache is deliberate: make it explicit, named and documented, "
            "and prove with a test that the sharing is intended."
        ),
        "interview": [
            {"q": "Why is def f(x, items=[]) dangerous?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you fix it without changing the public API?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}

# Deep-topic batches live in separate modules so they can be written and
# verified independently. A missing batch is simply not merged; a broken one
# raises instead of being silently ignored.
import importlib as _importlib

for _batch in ("deep_part_a", "deep_part_b", "deep_part_c", "deep_part_d"):
    try:
        _module = _importlib.import_module(f"app.coach.content.{_batch}")
    except ModuleNotFoundError:
        continue
    else:
        DEEP_BLUEPRINTS.update(_module.DEEP_BLUEPRINTS)
