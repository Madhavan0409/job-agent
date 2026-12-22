"""Deep-topic blueprints, batch AP: LLM app frameworks, production serving,
vector database selection, PDF ingestion, agentic RAG and Mixture of Experts.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "genai-langchain": {
        "depth": "full",
        "intro": (
            "In one sentence: LangChain is plumbing - it gives models, prompts, retrievers and "
            "parsers a common Runnable interface and lets you compose them with ``|``. This "
            "lesson covers what that abstraction buys, what it costs, working code for a mini "
            "chain, a real prompt-contract bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A Python framework of composable abstractions for LLM applications: chat models, "
            "embeddings and vector stores behind common interfaces, prompt templates, output "
            "parsers, retrievers and the Runnable protocol (invoke, batch, stream, ainvoke). "
            "The ``|`` operator composes Runnables into a new Runnable."
        ),
        "why": (
            "Every LLM app repeats the same pieces: call a provider, render a prompt, parse the "
            "reply, retrieve context. Common interfaces let you swap providers and reuse "
            "components, and composition makes a pipeline a first-class object you can test, "
            "batch and trace. The cost is an extra layer between you and the provider - and "
            "layers hide things when they break."
        ),
        "where": [
            "RAG prototypes that need to move fast",
            "Provider-agnostic products that may switch models",
            "Multi-step pipelines with retrieval, parsing and fallbacks",
            "Evaluation harnesses that run the same chain over many inputs",
        ],
        "how": [
            "Wrap a provider in a chat-model object so the rest of the code sees one interface.",
            "Render variables through a prompt template instead of hand-built f-strings.",
            "Turn model text into typed data with an output parser.",
            "Make every component a Runnable: invoke one value, batch many, stream partial output.",
            "Compose with ``|``: the left output becomes the right input, and the result is itself a Runnable.",
            "Treat a retriever as a Runnable too, so retrieval and generation live in one chain.",
            "Use dict inputs to run branches on the same value in parallel, and a passthrough to keep the original around.",
            "Attach callbacks or tracing so you can see each intermediate value, not just the final answer.",
        ],
        "tradeoffs": [
            "Abstraction speed vs debugging depth: fewer lines now, more layers to inspect later.",
            "Provider portability vs provider-specific features: the common interface exposes the intersection, not the edge.",
            "Framework convenience vs version churn: integrations move and pinned versions matter.",
            "Declarative chains vs direct SDK calls: for one small stable call, the SDK is simpler.",
            "Implicit conveniences (dict branches, coercion) vs explicitness: magic is fast until it silently does the wrong thing.",
            "Agents vs deterministic chains: an agent adds flexibility, latency, cost and new failure modes.",
        ],
        "architecture": [
            "core: prompt template -> chat model -> output parser, each a Runnable",
            "composition: ``a | b`` returns a Runnable whose invoke runs a then b",
            "retrieval: retriever is a Runnable; a dict input runs each value on the same input and returns a dict",
            "provider adapters: one interface over OpenAI, Anthropic, local models and embeddings",
            "observability: callbacks and tracing record inputs, outputs and timings per step",
        ],
        "worked_example": (
            "The chain in the code below is retriever -> prompt -> model -> parser. For "
            "'How many casual leave days?' the retriever sees the key 'leave' in the question, "
            "so it returns the leave paragraph; the prompt embeds it; the fake model sees "
            "'12 days' and returns an answer tagged [leave]; the parser splits the tag into a "
            "citation list. The batch call reuses the same chain object for two inputs. For "
            "'What is the meal cap?' the retriever returns no context - the word 'expenses' is "
            "not in the query and 'meal' does not equal 'meals' - so the model has nothing to "
            "quote and answers 'no evidence'. The chain is working exactly as written; the "
            "retrieval step is what failed."
        ),
        "skeleton": '''class Runnable:
    def __init__(self, func, name):
        self.func = func
        self.name = name

    def invoke(self, value):
        # TODO: call the wrapped function
        ...

    def batch(self, values):
        # TODO: invoke on every value
        ...

    def __or__(self, other):
        # TODO: return a Runnable that runs self, then other
        ...

# TODO: retriever -> prompt -> fake model -> citation parser
# TODO: print the chain name, one invoke and one batch
''',
        "implementation": r'''class Runnable:
    def __init__(self, func, name):
        self.func = func
        self.name = name

    def invoke(self, value):
        return self.func(value)

    def batch(self, values):
        return [self.invoke(value) for value in values]

    def __or__(self, other):
        return Runnable(lambda value: other.invoke(self.invoke(value)),
                        f"{self.name} | {other.name}")


DOCS = {
    "leave": "Casual leave is 12 days. Sick leave is 10 days.",
    "laptop": "Laptops are replaced every three years.",
    "expenses": "Meals are capped at 1200 INR per day.",
}

retriever = Runnable(
    lambda question: {
        "question": question,
        "context": [text for key, text in DOCS.items() if key in question.lower()],
    },
    "retriever",
)
prompt = Runnable(
    lambda state: (
        "Answer only from context; say 'no evidence' otherwise.\n"
        f"Context: {' '.join(state['context']) or '(none)'}\n"
        f"Question: {state['question']}"
    ),
    "prompt",
)

def fake_model(text):
    if "12 days" in text:
        return "Casual leave is 12 days [leave]"
    if "1200 INR" in text:
        return "Meals are capped at 1200 INR per day [expenses]"
    return "no evidence"

model = Runnable(fake_model, "model")
parser = Runnable(
    lambda answer: {
        "answer": answer.split(" [")[0],
        "citations": [tag.rstrip("]") for tag in answer.split("[")[1:]],
    },
    "parser",
)

chain = retriever | prompt | model | parser
print(chain.name)
print(chain.invoke("How many casual leave days?"))
print(chain.batch(["casual leave", "meal expenses"]))
print(chain.invoke("What is the meal cap?"))''',
        "line_notes": [
            "``__or__`` is the whole trick: it returns a new Runnable, so ``|`` is composition, not method chaining.",
            "The chain's name is built from its parts - cheap observability while debugging.",
            "The retriever returns a dict, and the prompt is written against that dict: the step contract is the interface.",
            "``batch`` is just a loop here; real Runnables parallelise it, but the semantics are the same.",
            "The last line is a deliberate retrieval miss: the pipeline is correct and the answer is still useless.",
        ],
        "expected_output": """retriever | prompt | model | parser
{'answer': 'Casual leave is 12 days', 'citations': ['leave']}
[{'answer': 'Casual leave is 12 days', 'citations': ['leave']}, {'answer': 'Meals are capped at 1200 INR per day', 'citations': ['expenses']}]
{'answer': 'no evidence', 'citations': []}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A chain returns an answer with no context. The usual cause is a broken step "
            "contract: the prompt expects a dict with a ``question`` key but receives a plain "
            "string, or the retriever was left out of the composition and the model is answering "
            "from the raw question. Diagnose by invoking each step individually - "
            "``retriever.invoke(q)``, then ``prompt.invoke(state)``, then the full chain - and by "
            "printing the exact prompt the model receives. Never start by editing the prompt. "
            "Fix the contract, not the symptom: name the input shape, assert it at the boundary, "
            "and re-run both a query that worked and the failing one. LangChain's tracing exists "
            "because this class of bug is so common: the final answer looks plausible while an "
            "intermediate value is wrong."
        ),
        "followups": [
            {
                "q": "What does ``|`` actually return in LCEL?",
                "a": "A Runnable: the composition of the two operands. It supports the same protocol as its parts (invoke, batch, stream, ainvoke), which is why you can keep composing, wrap it in a retry, or reuse it as a step in a bigger chain.",
            },
            {
                "q": "Does using LangChain make a RAG system better?",
                "a": "No. It is plumbing. Retrieval quality comes from chunking, embeddings, filtering and reranking; answer quality comes from the prompt and the model. LangChain makes those pieces easier to wire and swap, but it adds no retrieval or reasoning of its own.",
            },
            {
                "q": "When would you skip LangChain?",
                "a": "When the pipeline is small and stable: one provider, one prompt, no complex branching. A direct SDK call plus a few functions is easier to read, debug and pin. Reach for a framework when you actually need composition, provider swapping or tracing.",
            },
            {
                "q": "How do you debug a chain that gives a wrong answer?",
                "a": "Bisect it. Invoke each Runnable separately on the real intermediate value, print the final prompt, and check the retriever's output before blaming the model. Tracing or callbacks give the same information without editing code. Only after each step is verified do you change anything.",
            },
            {
                "q": "What is RunnablePassthrough for?",
                "a": "It forwards its input unchanged. In a dict branch it keeps the original question available while another branch retrieves context, and RunnablePassthrough.assign adds new keys without dropping existing ones. Without it you have to restructure the input by hand.",
            },
        ],
        "spoken_answer": (
            "LangChain gives me one interface for models, embeddings, vector stores and retrievers, "
            "and composes them with the pipe operator into Runnables that support invoke, batch and "
            "stream. The win is speed and provider portability. The cost is abstraction depth: when "
            "a chain returns something odd I have to inspect each step, and the framework can hide "
            "the exact prompt from me. In my own work I use it for prototypes and for pipelines with "
            "many steps, and I drop to the provider SDK when the chain is one call. The key point is "
            "that LangChain is plumbing - it does not make retrieval better or answers truthful."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py stores a LangChain sample as a tiny Runnable with ``__or__``. Why does that capture the essence of LCEL?",
                "a": "Because ``a | b`` returns a new Runnable whose run applies b to a's output, and the result is itself a Runnable. That is composition: chains are values that can be reused, batched and wrapped. It is not method chaining, where the object mutates in place. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/generative_ai.py defines genai-langchain and the question genai-langchain-role. What downside does the authored explanation expect you to name?",
                "a": "Abstraction depth: debugging can require understanding what the chain does underneath, version changes can break integrations, and for small stable pipelines direct SDK calls are often simpler. See app/coach/content/generative_ai.py.",
            },
            {
                "q": "app/coach/content/extended.py explains LCEL for agent-lcel-chains. Why does a dict input create parallel branches?",
                "a": "Each value in the dict is a Runnable, and all of them receive the same input; the dict collects their outputs under their keys. RunnablePassthrough forwards the original input so the question is still available while another branch retrieves context. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/skills.py maps 'LangChain' to the keyword ['langchain']. Why require a literal mention before crediting the skill?",
                "a": "The coach only credits skills it can find evidence for in the text. A mapping from a display name to search terms lets it recognise the tool without inventing experience that was never written down. No mention, no claim. See app/coach/skills.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a ``stream`` method that yields the parser's output "
            "one key at a time, and a ``retry`` wrapper Runnable that calls a flaky step twice "
            "before giving up. Confirm that the chain still composes with ``|`` after both changes."
        ),
        "common_errors": [
            "Assuming LangChain is required to build RAG.",
            "Assuming the framework improves retrieval or truthfulness by itself.",
            "Using an agent where a deterministic chain would do.",
            "Debugging the final answer instead of inspecting the intermediate values.",
        ],
        "modifications": [
            "Replace the fake model with a rule that also matches 'meals' so the last query succeeds - then explain what you really changed.",
            "Add a ``RunnablePassthrough`` so the parser can return the original question next to the answer.",
            "Wrap the model step in a fallback Runnable and force the first one to raise.",
        ],
        "challenge": (
            "Implement ``RunnableParallel`` (a dict of Runnables taking the same input) and rewrite "
            "the chain as ``{'context': retriever, 'question': passthrough} | prompt | model | parser``. "
            "Prove with a test that both branches saw the same input."
        ),
        "interview": [
            {"q": "What problem does LangChain solve, and what does it cost?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug an LCEL chain?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is LangChain not required for RAG?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-deployment": {
        "depth": "full",
        "intro": (
            "In one sentence: deploying an LLM app means treating a remote, slow, rate-limited, "
            "occasionally wrong dependency as a production dependency - with a latency budget, "
            "timeouts, bounded retries, a fallback, caching, monitoring and pinned versions. This "
            "lesson shows the request path in code, the arithmetic of retry budgets, a real "
            "retry-storm debugging case and the follow-ups."
        ),
        "what": (
            "The engineering around serving a model-backed feature: per-request timeouts, retries "
            "with backoff, circuit breaking and fallbacks, caching, streaming, rate limiting, "
            "token and cost accounting, privacy-aware logging, model version pinning and "
            "continuous quality evaluation."
        ),
        "why": (
            "The model provider is a network service you do not control. It can be slow, return "
            "5xx, rate-limit you or change a model version. Token usage is money and latency is "
            "user experience. Without a budget and a degraded path, one provider hiccup takes "
            "down the whole feature - and without logs and evals you cannot tell a slow week "
            "from a quality regression."
        ),
        "where": [
            "A FastAPI chat endpoint with streaming",
            "Batch enrichment jobs that must resume after failures",
            "Embedding pipelines where re-computation is expensive",
            "Internal tools where the LLM is optional and the deterministic path must survive",
        ],
        "how": [
            "Set a latency budget for the whole request, then give each attempt a timeout below it.",
            "Retry only transient failures (timeouts, 429, 5xx) with exponential backoff and jitter, and cap attempts.",
            "Add a circuit breaker so a failing provider stops receiving traffic for a while.",
            "Define a fallback: a cached answer, a smaller model, or an honest deterministic message.",
            "Cache embeddings by content hash and answers where freshness and privacy allow it.",
            "Stream tokens to improve perceived latency, and decide what happens if the stream breaks midway.",
            "Log latency, token counts, cost, error class and model version - never raw personal data.",
            "Pin model versions and run a regression evaluation before upgrading.",
            "Rate-limit and queue at your own boundary so you fail predictably instead of exhausting the provider quota.",
        ],
        "tradeoffs": [
            "More retries vs a longer tail: retries multiply the worst-case latency and the load on a struggling provider.",
            "Caching vs freshness and privacy: a cached answer is cheap and stale, and a shared cache can leak across users.",
            "Streaming vs recovery: once tokens are sent you cannot switch to a fallback cleanly.",
            "Bigger model vs cost and latency: quality per token is not free.",
            "Pinning versions vs improvements: pinning is reproducible, but you must schedule re-evaluation to move.",
            "Detailed logging vs privacy: logs are how you debug, and prompts often contain personal data.",
        ],
        "architecture": [
            "client -> API service -> input validation -> cache lookup",
            "cache miss -> rate limiter -> provider call with timeout -> retry policy -> circuit breaker",
            "final failure -> fallback path -> honest response",
            "all paths -> metrics (latency, tokens, cost, errors) and traces",
            "offline: golden set -> regression evaluation -> model upgrade decision",
        ],
        "worked_example": (
            "Two calls at 2 seconds each with a 1s then 2s backoff already cost 7 seconds of "
            "waiting; a third attempt with a 4s backoff reaches 13 seconds before the last call "
            "finishes. If the product budget is 8 seconds, three attempts do not fit. Options: "
            "one retry, a shorter per-attempt timeout, or a fast fallback. The code below makes "
            "the arithmetic visible: the recorded delays are [1, 2], and the cached second call "
            "costs nothing. Retries are not free reliability - they are borrowed latency."
        ),
        "skeleton": '''class ProviderError(RuntimeError):
    pass

_cache = {}

def ask(prompt, attempts=3):
    # TODO: return a cached answer immediately
    # TODO: call the provider inside a timeout
    # TODO: retry only transient errors, with exponential backoff
    # TODO: fall back after the last attempt
    ...

# TODO: call ask twice with the same prompt, then once with a prompt that always fails
# TODO: print the delays and the attempt log
''',
        "implementation": r'''class ProviderError(RuntimeError):
    pass

_calls = {}
_log = []

def flaky_provider(prompt):
    _calls[prompt] = _calls.get(prompt, 0) + 1
    if prompt == "sum 2+2":
        raise ProviderError("timeout")
    if _calls[prompt] < 3:
        raise ProviderError("503 service unavailable")
    return f"Answer to {prompt!r}"

_cache = {}

def ask(prompt, attempts=3):
    if prompt in _cache:
        return _cache[prompt], "cache", []
    delays = []
    for attempt in range(1, attempts + 1):
        try:
            answer = flaky_provider(prompt)
            _cache[prompt] = answer
            return answer, f"provider on attempt {attempt}", delays
        except ProviderError as exc:
            delay = 2 ** (attempt - 1)
            delays.append(delay)
            _log.append(f"attempt {attempt} failed: {exc}; retry in {delay}s")
    return "Service unavailable - try again later.", "fallback", delays

for prompt, attempts in [("capital of France", 3), ("capital of France", 3), ("sum 2+2", 2)]:
    answer, source, delays = ask(prompt, attempts)
    print(f"{source}: {answer} (delays={delays})")
print("--- log ---")
print("\n".join(_log))''',
        "line_notes": [
            "The cache is checked before any provider work: a hit costs nothing and cannot fail.",
            "Only attempts that raised are retried; a successful call returns immediately.",
            "The delay doubles per attempt (1, 2, 4...) - in production add jitter so clients do not retry in lockstep.",
            "The delays are recorded rather than slept so the lesson is deterministic; the arithmetic is the point.",
            "The fallback is a plain sentence, not an exception: the feature degrades instead of disappearing.",
            "The log line per failure is the seed of observability - without it you cannot see a retry storm.",
        ],
        "expected_output": """provider on attempt 3: Answer to 'capital of France' (delays=[1, 2])
cache: Answer to 'capital of France' (delays=[])
fallback: Service unavailable - try again later. (delays=[1, 2])
--- log ---
attempt 1 failed: 503 service unavailable; retry in 1s
attempt 2 failed: 503 service unavailable; retry in 2s
attempt 1 failed: timeout; retry in 1s
attempt 2 failed: timeout; retry in 2s""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Your p99 latency triples and the provider dashboard shows a request spike after an "
            "incident. The logs show each user request making three attempts, and each attempt "
            "itself calling a helper that retries three times: nine provider calls per request, "
            "with no jitter, so every client retries at the same instant. Diagnose from the "
            "attempt log, not from the code: count calls per request, look at the error class "
            "(a 400 validation error should never be retried), and compute the worst-case delay. "
            "Fixes: retry in exactly one layer, retry only transient errors, add jitter, cap the "
            "total attempts, and put a circuit breaker in front. Re-measure p99 and provider "
            "calls per request after each change."
        ),
        "followups": [
            {
                "q": "Which errors should you retry?",
                "a": "Transient ones: timeouts, connection resets, 429 and most 5xx. Never retry a 400, 401, 403 or 404 - the request will fail the same way - and never blindly retry a non-idempotent side effect such as a payment without an idempotency key.",
            },
            {
                "q": "How do you choose a retry budget?",
                "a": "Start from the product latency budget, subtract the fallback cost, and divide by the per-attempt timeout. That gives the maximum attempts. Fewer attempts with a fast fallback usually beats many attempts that all time out.",
            },
            {
                "q": "What exactly should the cache key contain?",
                "a": "Everything that changes the answer: the normalised prompt, the model version, the sampling settings and any tenant or permission scope. Keying on the prompt alone serves stale or cross-user answers after an upgrade.",
            },
            {
                "q": "Why stream if you also need a fallback?",
                "a": "Streaming improves perceived latency but commits you once bytes are sent. A common design streams from the primary, and on an early error (before any token) switches to the fallback; after the first token it can only end the stream with an error marker.",
            },
            {
                "q": "How do you safely upgrade a model version?",
                "a": "Pin the current version, keep a golden evaluation set with expected behaviour, run the new version side by side, compare quality, latency and cost, then roll out gradually with a kill switch. Never let a silent provider alias change move you.",
            },
        ],
        "spoken_answer": (
            "Deploying an LLM feature is normal production engineering around an unreliable remote "
            "dependency. I set a latency budget, give each provider attempt a timeout, retry only "
            "transient errors with exponential backoff and jitter, and cap the attempts so retries "
            "cannot blow the budget. I add a circuit breaker and an explicit fallback, cache "
            "embeddings by content hash and answers where safe, stream to hide latency, and log "
            "latency, tokens, cost, error class and model version without personal data. I pin the "
            "model and re-evaluate before upgrading. The main risks are retry storms, stale or "
            "leaky caches, and silent quality regressions - each is prevented by a budget, a key "
            "with the model version in it, and a regression set."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py says the agent must work fully without an LLM and everything there is optional enrichment. Why is that the right deployment posture?",
                "a": "Because the deterministic path is the product and the LLM is an enhancement. If Ollama is missing, slow or low on RAM, callers fall back to the deterministic path instead of failing. That is the fallback principle in real code, not a slide. See app/domain/llm.py.",
            },
            {
                "q": "app/domain/llm.py checks free RAM before using a local model. Why is that a deployment concern rather than a model concern?",
                "a": "A local model that does not fit in memory is slow or crashes the host. Checking free_ram_mb() lets the caller skip the model and keep serving. Capacity is an operational property of the deployment, not of the prompt. See app/domain/llm.py.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py stores the deployment sample as a retry function that records delays instead of sleeping. Why record?",
                "a": "So the lesson is deterministic and testable: no wall-clock wait, and the delay arithmetic ([1, 2]) is visible in the output. In production the same loop would sleep with jitter inside a total budget. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/generative_ai.py lists timeouts, backoff, fallbacks, streaming, caching and monitoring as the key points for genai-deployment. Why is monitoring listed next to reliability?",
                "a": "Because you cannot operate what you cannot see: latency, cost, error rate and quality are the signals that tell you whether the retries, cache and fallback are working. Reliability without observability is guesswork. See app/coach/content/generative_ai.py.",
            },
        ],
        "exercise": (
            "Run the code. Then add jitter (a deterministic pseudo-random offset is fine), a "
            "circuit breaker that opens after two consecutive failures, and a total-delay budget "
            "that stops retrying when the next delay would exceed it. Show the log for each change."
        ),
        "common_errors": [
            "Retrying every exception, including validation errors.",
            "Retrying without a cap, so the worst case blows the latency budget.",
            "No jitter, so all clients retry in lockstep.",
            "Caching without the model version in the key.",
            "Logging full prompts containing personal data.",
            "Silently upgrading a model alias without a regression test.",
        ],
        "modifications": [
            "Make the fallback return the last cached answer for the same prompt family and print which path served it.",
            "Add a per-attempt timeout check that aborts the loop when the accumulated delay exceeds 4 seconds.",
            "Retry a non-idempotent 'charge' operation and explain why the version without an idempotency key is a bug.",
        ],
        "challenge": (
            "Implement a small provider client with a circuit breaker: closed -> open after N "
            "consecutive failures -> half-open after a cooldown -> closed on success. Drive it "
            "with a scripted provider and print the state transition for every call."
        ),
        "interview": [
            {"q": "How do you make an LLM endpoint reliable and cheap?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide how many times to retry?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What do you log from a production LLM app?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-vector-db-choices": {
        "depth": "full",
        "intro": (
            "In one sentence: a vector database is an embeddings store plus a nearest-neighbour "
            "index plus metadata filtering plus operations - and you choose it from your access "
            "pattern, not from a benchmark table. This lesson covers exact versus approximate "
            "search with measured recall, the real trade-offs between a library, an embedded "
            "store, a server and a Postgres extension, and a recall-regression debugging case."
        ),
        "what": (
            "A system that stores embedding vectors with their payload metadata, maintains an "
            "index (flat, IVF, HNSW and friends) for fast nearest-neighbour search, supports "
            "filtering and updates, and exposes a query API. FAISS is a library, ChromaDB is an "
            "embedded database, Qdrant is a server, and pgvector is a Postgres extension."
        ),
        "why": (
            "Brute-force similarity is O(n*d) per query: fine for thousands of vectors, painful "
            "for millions. An approximate index trades a little recall for a lot of speed. But "
            "the index is only half the decision - filtering, persistence, multi-tenancy, update "
            "rate and where the rest of your data lives decide far more than the benchmark."
        ),
        "where": [
            "RAG retrieval over a document corpus",
            "Semantic search in a product catalogue",
            "Near-duplicate detection and deduplication",
            "Candidate generation before a ranking model",
            "Multi-tenant assistants that must filter by customer",
        ],
        "how": [
            "List the requirements first: dataset size, query rate, filter fields, update rate, persistence, tenancy, operational budget.",
            "Pick an index family: flat for exactness and small data, IVF for coarse buckets and tunable probes, HNSW for low-latency high-recall graphs.",
            "Decide how filtering interacts with ANN: pre-filter, post-filter or inline - post-filtering can return fewer than k results.",
            "Decide where vectors live: beside relational data (pgvector) or in a separate service.",
            "Measure recall against exact search on a sample before trusting speed numbers.",
            "Tune the search parameters (nprobe, ef) against the latency budget, then re-measure.",
            "Operate it: backups, reindexing after model upgrades, tenant isolation and monitoring.",
        ],
        "tradeoffs": [
            "FAISS: fastest local experiments, but no server, no persistence layer and no metadata filtering - you build those.",
            "ChromaDB: embedded and simple for small-to-medium apps, but not the choice for horizontal scale.",
            "Qdrant: rich payload filtering and a real server, at the cost of another service to operate.",
            "pgvector: vectors next to relational data, one transaction and joins - but ANN tuning and very large scale are constrained by Postgres.",
            "Recall vs latency: more probes or a larger search beam finds more neighbours and costs more time.",
            "Memory vs disk: an in-memory graph is fast and expensive; disk-backed indexes are cheaper and slower.",
            "Managed vs self-hosted: someone else operates it, and you pay for that and lose some control.",
        ],
        "architecture": [
            "write path: documents -> embedding model -> vectors + metadata -> index and payload store",
            "read path: query -> embedding -> optional filter -> ANN search -> rerank -> ids + payloads",
            "index families: flat (exact), IVF (buckets + nprobe), HNSW (graph + ef)",
            "storage: vector index, metadata/payload store, and the original documents",
            "operations: snapshots, reindex on embedding-model change, tenant filters, recall monitoring",
        ],
        "worked_example": (
            "Forty 2-D vectors split into four IVF cells by their first coordinate. For query "
            "[0.55, 0.5] the nearest cell already contains the true top-3, so nprobe=1 gets recall "
            "1.00 after only 12 distance checks. For query [0.5, 0.9] the query sits on a cell "
            "boundary: nprobe=1 probes one cell, returns the wrong neighbours and scores recall "
            "0.33 with 8 checks; nprobe=2 checks 20 vectors and recovers recall 1.00. The speed was "
            "never free - the first query was lucky, and only the second exposed the "
            "recall/latency trade-off you must measure."
        ),
        "skeleton": '''import random

random.seed(7)
VECTORS = {i: [random.random(), random.random()] for i in range(40)}

def distance(a, b):
    # TODO: squared Euclidean distance
    ...

def exact(query, k=3):
    # TODO: rank every vector
    ...

def build_ivf(cells=4):
    # TODO: group ids by bucket of the first coordinate
    ...

def ivf(query, buckets, k=3, nprobe=1):
    # TODO: probe the nearest nprobe cells, rank candidates, count checks
    ...

# TODO: compare exact vs ivf on one easy and one boundary query
''',
        "implementation": '''import random

random.seed(7)
VECTORS = {i: [random.random(), random.random()] for i in range(40)}

def distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))

def exact(query, k=3):
    return sorted(VECTORS, key=lambda i: (distance(query, VECTORS[i]), i))[:k]

def build_ivf(cells=4):
    buckets = {}
    for i, vector in VECTORS.items():
        buckets.setdefault(int(vector[0] * cells), []).append(i)
    return buckets

def ivf(query, buckets, k=3, nprobe=1):
    probes = sorted(buckets, key=lambda cell: (abs((cell + 0.5) / 4 - query[0]), cell))[:nprobe]
    candidates = [i for cell in probes for i in buckets[cell]]
    return sorted(candidates, key=lambda i: (distance(query, VECTORS[i]), i))[:k], len(candidates)

buckets = build_ivf()
for query in ([0.55, 0.5], [0.5, 0.9]):
    truth = exact(query)
    print("query:", query, "exact:", truth)
    for nprobe in (1, 2):
        found, checked = ivf(query, buckets, nprobe=nprobe)
        recall = len(set(found) & set(truth)) / len(truth)
        print(f"  nprobe={nprobe}: {found} recall={recall:.2f} distance_checks={checked}")
print("bucket sizes:", {cell: len(ids) for cell, ids in sorted(buckets.items())})''',
        "line_notes": [
            "The seed makes the vectors and therefore the whole comparison reproducible.",
            "``exact`` is the ground truth: it ranks every vector, so it is the recall reference.",
            "IVF groups by a coarse cell of the first coordinate - a real system learns these centroids with k-means.",
            "``nprobe`` is the recall/latency dial: more cells means more candidates and more distance checks.",
            "Ties are broken by id so results are deterministic and experiments are comparable.",
            "The bucket sizes show the skew: a hot cell costs more to probe than an empty one.",
        ],
        "expected_output": """query: [0.55, 0.5] exact: [32, 9, 2]
  nprobe=1: [32, 9, 2] recall=1.00 distance_checks=12
  nprobe=2: [32, 9, 2] recall=1.00 distance_checks=20
query: [0.5, 0.9] exact: [23, 6, 8]
  nprobe=1: [6, 26, 13] recall=0.33 distance_checks=8
  nprobe=2: [23, 6, 8] recall=1.00 distance_checks=20
bucket sizes: {0: 12, 1: 8, 2: 12, 3: 8}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "You migrate from a local Chroma prototype to a Qdrant service and recall drops for "
            "one tenant. The vectors moved fine; the filter did not. With post-filtering, the "
            "ANN search returns the global top-k and the tenant filter removes most of them, so "
            "the caller receives fewer than k results - or the wrong ones after a top-up. "
            "Diagnose by comparing exact search with ANN search on the same filtered subset, "
            "and by logging how many candidates survive the filter. Fixes: use a filtered "
            "search (pre-filter or inline filtering), raise the candidate count, or partition by "
            "tenant. Then re-check recall and latency, not just result count."
        ),
        "followups": [
            {
                "q": "When is FAISS the right choice?",
                "a": "For local experiments, batch jobs and research where you control the process and do not need a server. You get excellent indexes and speed, but persistence, mutation, metadata filtering and concurrency are yours to build.",
            },
            {
                "q": "Why is pgvector often the pragmatic default?",
                "a": "If your business data is already in Postgres, vectors beside it mean one system: one transaction, joins with permissions and metadata, one backup and one auth model. You give up some specialised ANN tuning, which matters only at larger scale.",
            },
            {
                "q": "What is the difference between pre-filtering and post-filtering?",
                "a": "Pre-filtering restricts the search space before ANN - correct but can be slow if the filter is unselective. Post-filtering searches first and removes non-matching results after - fast but can return fewer than k. Inline filtering inside the index is the usual compromise.",
            },
            {
                "q": "How do you evaluate a vector store beyond benchmarks?",
                "a": "Measure recall against exact search on your own data, latency at your k and filter selectivity, update and reindex time, isolation between tenants, and how much operational work it adds. A benchmark on someone else's corpus answers none of those.",
            },
            {
                "q": "What breaks when you change the embedding model?",
                "a": "Everything stored: old and new vectors are not comparable, so the index must be rebuilt. Keep the model name and version in the collection metadata, and re-run retrieval evaluation after the rebuild.",
            },
        ],
        "spoken_answer": (
            "A vector database stores embeddings with metadata and answers nearest-neighbour "
            "queries through an index. I choose it from requirements, not benchmarks: dataset "
            "size, filter fields, update rate, tenancy and whether I already run Postgres. FAISS "
            "is a library for experiments, Chroma is an embedded store, Qdrant is a server with "
            "strong payload filtering, and pgvector keeps vectors next to relational data. The "
            "core trade-off is recall against latency: ANN is approximate, so I always measure "
            "recall against exact search on a sample and tune nprobe or ef to the latency budget. "
            "The migration bug I watch for is post-filtering silently shrinking the result set."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py compares exact search with a one-bucket IVF search. Why does IVF check fewer vectors?",
                "a": "Because it only scans the probed cell instead of the whole set. That is the speed win and the recall risk: a neighbour across a cell boundary is invisible unless you raise nprobe. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/extended.py says FAISS is a library, not a database. What does a database add?",
                "a": "A server process, durable storage, mutation and deletion, metadata filtering, concurrency and access control. FAISS gives you indexes; you must build everything around them yourself. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/content/coding.py has the rag-top-k exercise: sort by (-similarity, doc_id). Why is the id tie-break there?",
                "a": "Equal similarities would otherwise come back in arbitrary order, so two runs of the same experiment could differ. Deterministic ordering is what makes retrieval results comparable. See app/coach/content/coding.py, exercise rag-top-k.",
            },
            {
                "q": "app/coach/content/coding.py also notes that normalised vectors make dot product equal cosine. Why does that matter when choosing a metric?",
                "a": "It means the metric choice can be a storage decision: normalise once, then use the cheaper dot product. But query and documents must come from the same embedding model, or the comparison is meaningless. See exercise rag-cosine.",
            },
            {
                "q": "app/coach/content/extended.py argues pgvector avoids a second system. What operational costs does that remove?",
                "a": "A second service to deploy, back up, secure, monitor and keep consistent with the relational data. With pgvector, a transaction can write a row and its embedding together, and a join can filter by business columns. See app/coach/content/extended.py.",
            },
        ],
        "exercise": (
            "Run the code. Then raise the number of IVF cells to eight and re-run: which query "
            "loses more recall at nprobe=1? Finally, simulate post-filtering by keeping only ids "
            "whose second coordinate exceeds 0.5 and show how many results survive at k=3."
        ),
        "common_errors": [
            "Choosing by benchmark instead of access pattern.",
            "Assuming every vector store supports the same metadata filters.",
            "Forgetting to normalise vectors when using cosine-style scores.",
            "Comparing results across embedding model versions.",
            "Post-filtering and returning fewer than k results without noticing.",
            "Never measuring recall against exact search.",
        ],
        "modifications": [
            "Swap squared Euclidean for cosine similarity and explain which ids change and why.",
            "Add a metadata filter (second coordinate > 0.5) before ranking and compare recall.",
            "Build the IVF cells from the second coordinate instead and see when probing breaks.",
        ],
        "challenge": (
            "Implement a tiny HNSW-like layered search or, more simply, compare IVF with two "
            "different cell counts over 20 random queries and plot recall against distance "
            "checks. State which configuration you would ship for a 10 ms budget."
        ),
        "interview": [
            {"q": "How would you choose a vector database for a new product?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can ANN search return worse results than exact search?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When is pgvector the wrong choice?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-pdf-loading": {
        "depth": "full",
        "intro": (
            "In one sentence: a PDF stores positioned glyphs, not paragraphs, so extracting text "
            "means reconstructing reading order and then cleaning up the damage - ligatures, "
            "headers, footers and hyphenated line breaks. This lesson shows the reconstruction in "
            "code, the trade-offs between libraries, and a two-column interleaving debugging case."
        ),
        "what": (
            "The ingestion step that turns a PDF into text plus metadata that a RAG pipeline can "
            "chunk. Tools differ: pypdf handles simple text layers, pdfplumber adds layout and "
            "tables, and OCR (Tesseract or a cloud service) is required when the page is an image."
        ),
        "why": (
            "Garbage in, garbage out. If extraction interleaves columns or keeps the running "
            "header on every page, the chunks retrieve badly and the answers quote nonsense. "
            "Extraction quality bounds the ceiling of everything downstream, and it is much "
            "cheaper to inspect here than to debug a hallucination later."
        ),
        "where": [
            "Handbook and policy ingestion",
            "Invoice and receipt extraction",
            "Research papers with two columns and footnotes",
            "Scanned archives that need OCR",
        ],
        "how": [
            "Detect whether the page has a text layer or is a scanned image.",
            "Extract per page, keeping page numbers as metadata.",
            "Reconstruct reading order from positions: sort by page, column and line, not by drawing order.",
            "Normalise Unicode (NFKC) so ligatures and compatibility characters become ordinary letters.",
            "Join hyphenated line breaks and collapse whitespace.",
            "Remove repeated headers and footers, or keep them only as metadata.",
            "Use a layout-aware parser for tables; fall back to OCR when there is no text layer.",
            "Spot-check random pages before indexing, and keep the raw extraction for comparison.",
        ],
        "tradeoffs": [
            "Speed vs layout accuracy: pypdf is fast and simple; pdfplumber is slower and sees positions and tables.",
            "Text layer vs OCR: OCR is expensive and error-prone, but it is the only option for scans.",
            "Aggressive cleaning vs fidelity: removing headers helps retrieval and can delete a real title.",
            "Tables: plain extraction garbles them; table-aware extraction costs complexity.",
            "Chunking after extraction: page-level metadata improves citations but creates many small chunks.",
        ],
        "architecture": [
            "PDF -> page objects -> text layer or rendered image",
            "text layer -> layout-aware extraction -> lines with positions",
            "scanned page -> OCR -> lines (with confidence)",
            "clean: order, NFKC, de-hyphenate, drop headers/footers",
            "page text + metadata -> chunker -> embedding index",
            "validation: random pages compared by a human against the rendered page",
        ],
        "worked_example": (
            "The raw stream below is in drawing order, so the left-column header appears between "
            "the right-column lines. Sorting by (page, column, line) restores page 1 as "
            "['ACME Handbook', 'Page 1', 'Leave policy', 'Casual leave is 12', 'days per year.']. "
            "The 'Eﬃcient' ligature is one codepoint (0xfb03), which NFKC expands to 'ffi', and "
            "'por- tal' is joined to 'portal'. The cleaned text then reads as one coherent policy "
            "paragraph instead of a shuffled pile of lines."
        ),
        "skeleton": '''RAW = [
    (1, 1, 1, "ACME Handbook"),
    (1, 2, 1, "Leave policy"),
    # TODO: more lines in drawing order, not reading order
]

def order(raw, page):
    # TODO: sort by page, column, line
    ...

def clean(raw):
    # TODO: drop headers and footers, NFKC, fix hyphenation
    ...

print("page 1 order:", order(RAW, 1))
print("clean:", clean(RAW))''',
        "implementation": r'''import re
import unicodedata

RAW = [
    (1, 1, 1, "ACME Handbook"),
    (1, 2, 1, "Leave policy"),
    (1, 2, 2, "Casual leave is 12"),
    (1, 2, 3, "days per year."),
    (1, 1, 2, "Page 1"),
    (2, 1, 1, "ACME Handbook"),
    (2, 2, 1, "Expenses"),
    (2, 2, 2, "Meals are capped at"),
    (2, 2, 3, "1200 INR per day."),
    (2, 1, 2, "Page 2"),
    (3, 1, 1, "ACME Handbook"),
    (3, 2, 1, "E\uFB03cient travel"),
    (3, 2, 2, "is booked in the por-"),
    (3, 2, 3, "tal, not by email."),
    (3, 1, 2, "Page 3"),
]

def order(raw, page):
    rows = sorted(raw, key=lambda row: (row[0], row[1], row[2]))
    return [text for p, _, _, text in rows if p == page]

def clean(raw):
    ordered = sorted(raw, key=lambda row: (row[0], row[1], row[2]))
    by_page = {}
    for page, column, line, text in ordered:
        by_page.setdefault(page, []).append(text)
    header = "ACME Handbook"
    kept = []
    for page, lines in by_page.items():
        for text in lines:
            if text == header or re.fullmatch(r"Page \d+", text):
                continue
            kept.append(text)
    text = unicodedata.normalize("NFKC", " ".join(kept))
    return re.sub(r"(\w)- (\w)", r"\1\2", text)

print("page 1 order:", order(RAW, 1))
raw_text = next(text for _, _, _, text in RAW if "cient" in text)
print("ligature codepoint:", hex(ord(raw_text[1])))
print("clean:", clean(RAW))''',
        "line_notes": [
            "Each tuple is (page, column, line, text): positions are what the PDF actually stores.",
            "Sorting by page, then column, then line reconstructs reading order for a two-column page.",
            "The header is dropped by exact match; the footer by a pattern, because its number changes.",
            "NFKC turns the 'ffi' ligature into three ordinary letters - search for 'efficient' only works afterwards.",
            "The hyphen rule joins a word split across lines; it must run after joining, on the text.",
            "Only page 1 is printed for order, because printing the raw ligature would break a cp1252 console.",
        ],
        "expected_output": """page 1 order: ['ACME Handbook', 'Page 1', 'Leave policy', 'Casual leave is 12', 'days per year.']
ligature codepoint: 0xfb03
clean: Leave policy Casual leave is 12 days per year. Expenses Meals are capped at 1200 INR per day. Efficient travel is booked in the portal, not by email.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A two-column policy PDF produces chunks like 'Casual leave is 12 Expenses days.' "
            "The extractor read the content stream in drawing order: the left column's lines "
            "interleave with the right column's. Diagnose by printing the extracted lines with "
            "their positions for one page and comparing with the rendered page - do not tune the "
            "chunker yet. Fixes, in order of cost: sort by (page, column, y) using the positions "
            "you already have; use a layout-aware library; or run OCR with layout analysis. After "
            "the fix, re-check a normal page, a table page and a scanned page, because extraction "
            "fixes break other page types."
        ),
        "followups": [
            {
                "q": "Why can't a PDF library just return the text?",
                "a": "Because a PDF has no text in the semantic sense - it has glyphs placed at coordinates. The 'text' is whatever order the producer wrote the drawing commands in, which often differs from reading order. Any library is reconstructing, and reconstruction is lossy.",
            },
            {
                "q": "When do you need OCR?",
                "a": "When the page has no text layer, i.e. it is an image of text - common for scans and some exports. Detect it by extracting and finding almost no characters while the page renders visibly. OCR then costs time and introduces recognition errors, so keep the page image for verification.",
            },
            {
                "q": "Why keep page numbers if you strip headers?",
                "a": "For citations and debugging. The footer 'Page 4' is noise inside the text, but page 4 as metadata lets you point a user at the source and lets you compare extraction with the rendered page. Strip the noise, keep the metadata.",
            },
            {
                "q": "How do you handle tables?",
                "a": "Plain extraction flattens them into unreadable lines. Use a table-aware parser (pdfplumber or a library with table detection), or reconstruct rows from x/y positions, and consider serialising to Markdown so the structure survives chunking. Always eyeball one extracted table.",
            },
            {
                "q": "What do you do with a 300-page PDF whose extraction looks fine on page 1?",
                "a": "Sample, don't assume: check random pages, a page with a table, the last page, and a page with figures. Automated signals help too - character count per page, ratio of weird Unicode, repeated lines - and they can flag the pages that need a human look.",
            },
        ],
        "spoken_answer": (
            "A PDF is layout, not text: glyphs at coordinates, drawn in an order that is not "
            "reading order. So I extract per page, reconstruct reading order from positions, "
            "normalise Unicode with NFKC, join hyphenated line breaks, and drop recurring headers "
            "and footers while keeping page numbers as metadata. Scanned pages need OCR because "
            "there is no text layer. For tables I use a layout-aware parser or rebuild rows from "
            "positions. I always spot-check extraction against the rendered page before indexing, "
            "because bad extraction silently caps retrieval quality."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py has the PDF sample dropping {'acme handbook'} and 'page N' before joining lines. Why remove them first?",
                "a": "Because headers and footers repeat on every page: they add noise to every chunk, waste context tokens, and make unrelated pages look similar to the retriever. Removing them is a retrieval-quality fix, not cosmetics. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/extended.py says 'PDF is layout, not text'. What consequence does it draw for a two-column page?",
                "a": "That extraction must reconstruct reading order, because the stored drawing order can interleave columns. A plain extractor returns lines in stream order; a layout-aware one uses positions. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/content/deep_topics.py's RAG project drill asks why page and section metadata are stored with every chunk, citing genai-pdf-loading. What is the answer?",
                "a": "For filtering (only this tenant or product), for citations (page 4, section Leave) and for debugging (which document produced this bad chunk). Without metadata a retrieved chunk is anonymous text. See app/coach/content/deep_topics.py.",
            },
            {
                "q": "app/coach/content/extended.py says scanned pages need OCR. Why can't a text-layer extractor fix a scanned PDF?",
                "a": "Because there is no text layer - the page is an image. pypdf and pdfplumber can only read the characters the PDF already contains; OCR must recognise the image first. See app/coach/content/extended.py.",
            },
        ],
        "exercise": (
            "Run the code. Then add a table-like line 'Level 1  Level 2  Level 3' split across "
            "three raw lines and show how column sorting changes it. Finally, comment out the "
            "header filter and explain why retrieval over the result would get worse."
        ),
        "common_errors": [
            "Assuming any PDF library returns clean text.",
            "Indexing before inspecting the extraction.",
            "Reading content-stream order as reading order.",
            "Forgetting NFKC, so 'efficient' never matches 'eﬃcient'.",
            "Expecting tables to survive plain extraction.",
            "Dropping headers but also losing page metadata.",
        ],
        "modifications": [
            "Keep the header in the metadata instead of the text and show the citation it enables.",
            "Add a repeated-line detector that drops any line appearing on more than one page, instead of a hard-coded header.",
            "Feed the cleaned text to a word-window chunker and print the chunks - which ones cross a policy boundary?",
        ],
        "challenge": (
            "Build a validation report over a multi-page PDF: characters per page, count of "
            "non-ASCII codepoints, repeated lines, and pages whose extraction is suspiciously "
            "short. Use it to choose which pages a human should inspect."
        ),
        "interview": [
            {"q": "Why is PDF extraction lossy, and what do you do about it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a scanned document in a RAG pipeline?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you validate ingestion before indexing?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-rag-agent": {
        "depth": "full",
        "intro": (
            "In one sentence: an agentic RAG system treats retrieval as a tool the agent can call, "
            "judge and repeat - so it can rewrite a weak query before answering, and refuse when "
            "the evidence never arrives. This lesson shows the loop in code with a step budget, "
            "the retrieval-versus-generation split for evaluation, and a query-drift debugging case."
        ),
        "what": (
            "RAG inside an agent: the model is given a search tool (and often a fetch tool), decides "
            "when to retrieve, inspects the evidence, optionally rewrites or issues another query, "
            "and finally answers with citations or refuses. 'Agentic RAG' means the retrieval step "
            "is part of a loop rather than a single fixed pre-processing call."
        ),
        "why": (
            "One-shot retrieval fails on vague questions ('How much PTO?'), on vocabulary mismatch "
            "('meal cap' vs 'meals are capped'), and on multi-hop questions that need two searches. "
            "An agent can reformulate, choose a source and verify. The price is latency, cost and a "
            "new failure mode: looping. So the loop needs a step budget, an evidence threshold and "
            "an honest refusal."
        ),
        "where": [
            "Support assistants over policy documents",
            "Research agents across many PDFs",
            "Codebase Q&A where the first search is rarely the right one",
            "Internal tools that must cite the source or say they cannot"
        ],
        "how": [
            "Expose retrieval as a tool with a clear schema: query, optional filters, k.",
            "Let the agent decide whether to retrieve at all - some questions need no documents.",
            "Inspect the retrieved evidence: are the hits relevant and sufficient?",
            "If not, rewrite (expand synonyms, keep the original terms) and retrieve again.",
            "Cap the number of steps and the total tokens so the loop cannot run away.",
            "Answer only from the collected evidence, with citations back to chunk ids.",
            "Refuse explicitly when the evidence threshold is never met.",
            "Log the trace - every query, hit and decision - for debugging and evaluation.",
            "Evaluate retrieval (recall@k) separately from generation (faithfulness, relevance).",
        ],
        "tradeoffs": [
            "More retrieval steps vs latency and cost: each rewrite is another model call and search.",
            "Autonomy vs control: a fixed pipeline is predictable; an agent adapts but can drift.",
            "Query rewriting vs drift: expansion helps vocabulary mismatch and can walk away from the original intent.",
            "Evidence threshold vs coverage: strict refusal is honest and can frustrate users who know the document exists.",
            "Citations vs speed: they add prompt tokens and validation, and they make the answer checkable.",
            "Agent memory vs statelessness: remembering earlier evidence saves searches and risks staleness.",
        ],
        "architecture": [
            "tools: search(query, k), fetch(doc_id), maybe a calculator",
            "loop: observe question -> decide (search / rewrite / answer / refuse) -> act -> observe results",
            "controller: step budget, token budget, evidence threshold",
            "answerer: prompt with numbered evidence -> answer + citations, or refusal",
            "trace: queries, hits, scores and decisions per step",
            "evaluation: labelled questions -> recall@k for retrieval; rubric or judge for answers",
        ],
        "worked_example": (
            "Question 'How much PTO do I get?'. Step 1 searches the literal words: no document "
            "contains 'PTO', so the hit list is empty. The agent rewrites, mapping 'pto' to "
            "'leave' and appending 'policy': 'how much leave do i get? policy'. Step 2 retrieves "
            "the leave section and the answer cites it. The same loop fixes 'meal cap' by mapping "
            "'meal' to 'meals' and 'cap' to 'capped'. 'What is the dress code?' survives both "
            "rewrites with no hits, and the agent refuses rather than inventing an answer - the "
            "refusal is the correct output."
        ),
        "skeleton": '''HANDBOOK = {
    "leave": "Casual leave is 12 days. Sick leave is 10 days.",
    "reimbursement": "Submit expenses within 30 days with receipts.",
    "laptop": "Laptops are replaced every three years.",
}

def retrieve(query, k=2):
    # TODO: score documents by term overlap
    ...

def rewrite(query):
    # TODO: expand synonyms, keep the original intent
    ...

def answer(query, max_steps=2):
    # TODO: loop: retrieve, check score, rewrite, give up
    ...

for question in ["How much PTO do I get?", "What is the dress code?"]:
    reply, trace = answer(question)
    print(question, "->", reply)
    print(trace)
''',
        "implementation": '''HANDBOOK = {
    "leave": "Casual leave is 12 days. Sick leave is 10 days.",
    "reimbursement": "Submit expenses within 30 days with receipts. Meals are capped at 1200 INR per day.",
    "laptop": "Laptops are replaced every three years.",
}
STOP = {"a", "an", "do", "get", "how", "i", "is", "much", "the", "what"}
SYNONYMS = {"pto": "leave", "vacation": "leave", "meal": "meals", "cap": "capped", "expense": "expenses"}

def retrieve(query, k=2):
    terms = set(query.lower().split()) - STOP
    scored = []
    for key, text in HANDBOOK.items():
        score = len(terms & set(text.lower().split())) + (2 if key in terms else 0)
        if score:
            scored.append((score, key))
    return sorted(scored, key=lambda pair: (-pair[0], pair[1]))[:k]

def rewrite(query):
    words = [SYNONYMS.get(word.strip("?"), word) for word in query.lower().split()]
    return " ".join(words + ["policy"])

def answer(query, max_steps=2):
    trace = []
    current = query
    for step in range(1, max_steps + 1):
        hits = retrieve(current)
        trace.append((step, current, [key for _, key in hits]))
        if hits and hits[0][0] >= 2:
            key = hits[0][1]
            return f"{HANDBOOK[key]} [{key}]", trace
        current = rewrite(current)
    return "I do not have enough evidence; point me at the document.", trace

for question in ["How much PTO do I get?", "What is the meal cap?", "What is the dress code?"]:
    reply, trace = answer(question)
    print(f"Q: {question}")
    for step, query, keys in trace:
        print(f"  step {step}: {query!r} -> {keys}")
    print(f"  A: {reply}")''',
        "line_notes": [
            "The retriever returns scored keys, not a blob of text: the loop needs a signal to judge.",
            "Stopwords are removed so a common word cannot make an irrelevant chunk look relevant.",
            "The key bonus rewards a query that names the section directly.",
            "``rewrite`` expands synonyms and appends 'policy' - a cheap stand-in for an LLM rewrite, and deterministic.",
            "The threshold ``>= 2`` is the evidence gate: below it, answer or refuse, never guess.",
            "``max_steps`` bounds the loop; the trace is what makes a failure debuggable.",
            "The final refusal is an output, not an exception - the agent knows what it does not know.",
        ],
        "expected_output": """Q: How much PTO do I get?
  step 1: 'How much PTO do I get?' -> []
  step 2: 'how much leave do i get? policy' -> ['leave']
  A: Casual leave is 12 days. Sick leave is 10 days. [leave]
Q: What is the meal cap?
  step 1: 'What is the meal cap?' -> []
  step 2: 'what is the meals capped policy' -> ['reimbursement']
  A: Submit expenses within 30 days with receipts. Meals are capped at 1200 INR per day. [reimbursement]
Q: What is the dress code?
  step 1: 'What is the dress code?' -> []
  step 2: 'what is the dress code? policy' -> []
  A: I do not have enough evidence; point me at the document.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The agent answers a question about parental leave with the casual-leave policy. The "
            "trace shows the first query missed, the rewrite added 'policy' and dropped the "
            "original word 'parental', and the second search matched the generic leave section. "
            "That is query drift: rewriting replaced intent instead of expanding it. Diagnose "
            "from the trace, not the answer - compare the original and rewritten queries and the "
            "scores. Fixes: always keep the original terms in the rewrite, expand rather than "
            "replace, require the rewritten hit to beat the original score, and cap the number "
            "of rewrites. Then add the failing question to the evaluation set."
        ),
        "followups": [
            {
                "q": "Why is agentic RAG better than one-shot RAG?",
                "a": "For vague, multi-hop or vocabulary-mismatched questions, the first retrieval is often wrong. An agent can judge the evidence, reformulate and search again, or pick a different source. It is worse when the question is simple: the loop adds latency and cost for no gain, so start with one-shot and add the loop only where evaluation shows it helps.",
            },
            {
                "q": "How do you stop the agent from looping forever?",
                "a": "Cap steps, tokens and wall time; keep a record of queries already tried and refuse to repeat them; stop when the evidence threshold is met or when the rewrite stops changing the query. The budget is a product decision, not a default.",
            },
            {
                "q": "How do you evaluate an agentic RAG system?",
                "a": "Separate the layers: retrieval recall@k on labelled questions, answer faithfulness against the retrieved chunks, answer relevance, and task success. Track steps and cost per question too. A low recall points at retrieval or rewriting; high recall with bad answers points at the prompt or the model.",
            },
            {
                "q": "What makes a good rewrite?",
                "a": "One that adds vocabulary without losing intent: keep the original terms, add synonyms, resolve pronouns from the conversation, and stay in the same language. It must be measurable - compare retrieval before and after - otherwise it is just another model call.",
            },
            {
                "q": "Why refuse instead of answering with low confidence?",
                "a": "A confident wrong answer is worse than an honest miss in support and policy settings: the user cannot tell the difference without checking. Refusal plus a pointer to the source is actionable. Add confidence and citations when you do answer.",
            },
        ],
        "spoken_answer": (
            "Agentic RAG makes retrieval a tool the agent can call, inspect and repeat. I expose "
            "search with a clear schema, let the agent decide when to retrieve, judge the hits, "
            "rewrite if the evidence is weak, and answer with citations or refuse. The loop has "
            "a step and token budget, an evidence threshold and a full trace. The trade-off is "
            "latency and cost against handling vague or multi-hop questions. I evaluate retrieval "
            "with recall@k and answers with faithfulness and relevance, because they fail for "
            "different reasons. My main debugging signal is the trace - especially query drift, "
            "where a rewrite loses the original intent."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py's ag-rag-agent sample returns ['No match.'] when search finds nothing. Why is that risky for an agent?",
                "a": "It turns a non-answer into apparent evidence: the model may treat 'No match.' as a retrieved fact. An empty list plus an explicit refusal path is honest and lets the loop decide to rewrite. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/extended.py says to evaluate retrieval separately from generation and to iterate queries when evidence is weak. Why does iteration belong in the agent loop rather than in the chunker?",
                "a": "Because the problem is the query, not the chunks: a vague question needs reformulation before another search. Chunking changes the index for everyone; rewriting changes one query and is measurable per attempt. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/content/coding.py's rag-recall-at-k exercise calls recall@k a retrieval metric, not a generation metric. Why does that distinction matter here?",
                "a": "An agent can produce a fluent answer from the wrong chunk. Recall@k checks only whether the relevant ids are in the ranked list, so it isolates retrieval; faithfulness checks the answer against the evidence. If recall is low, no prompt fixes the answer. See app/coach/content/coding.py, exercise rag-recall-at-k.",
            },
            {
                "q": "app/coach/content/deep_topics.py's RAG architecture drill asks why citations matter. How does that apply to an agent?",
                "a": "Citations make grounding checkable and give an evaluation signal: an answer whose citation does not support it is a detectable failure. In an agent the citation also ties the final answer to the specific search step that produced it. See app/coach/content/deep_topics.py.",
            },
        ],
        "exercise": (
            "Run the code. Then change ``rewrite`` to replace instead of expand (drop the "
            "original words) and find a question that now answers wrongly. Add it to the loop's "
            "refusal set and explain what evidence would have been needed."
        ),
        "common_errors": [
            "Assuming RAG eliminates hallucination.",
            "Letting the rewrite replace the original intent.",
            "No step or token budget.",
            "Answering without an evidence threshold.",
            "Evaluating only the final answer and not the retrieval.",
            "Returning a placeholder like 'No match.' as if it were evidence.",
        ],
        "modifications": [
            "Add a third step and a 'different source' tool that searches only the laptop section.",
            "Make the threshold stricter (>= 3) and show which questions start refusing.",
            "Keep every previous query and refuse to repeat one - then show the trace for a question that needs a second rewrite.",
        ],
        "challenge": (
            "Implement a two-tool agent: search(query) and fetch(doc_id), where search returns ids "
            "and scores and fetch returns text. Add a step budget, an evidence threshold and a "
            "trace. Compare its answers on ten questions with the one-shot retriever."
        ),
        "interview": [
            {"q": "How would you design RAG inside an agent?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate retrieval separately from generation?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When does the agent loop hurt more than it helps?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-moe": {
        "depth": "full",
        "intro": (
            "In one sentence: a Mixture of Experts layer keeps many expert feed-forward networks but runs only the top-k chosen by a router for each token, so parameters grow while per-token compute stays roughly constant. This lesson covers the routing arithmetic, load balancing and capacity, working top-k code, and the expert-collapse debugging case."
        ),
        "what": (
            "A sparse layer that replaces one feed-forward network with N expert FFNs plus a router. "
            "For each token the router produces a score per expert, the top-k are selected, and "
            "their outputs are combined with normalised weights. The rest of the experts are not "
            "computed for that token."
        ),
        "why": (
            "Dense scaling raises compute per token proportionally to parameters. MoE decouples the "
            "two: total parameters (capacity, memory) grow with N, while FLOPs per token grow with "
            "k. That is why huge models can serve at a fraction of the dense compute - and why they "
            "are memory-heavy and hard to train."
        ),
        "where": [
            "Large language models with sparse feed-forward layers",
            "Multi-task models that benefit from specialised experts",
            "Distributed training with expert parallelism",
            "Inference serving where memory is cheaper than FLOPs"
        ],
        "how": [
            "Compute router logits for each token: a small linear layer over the hidden state.",
            "Apply softmax over the experts to get routing probabilities.",
            "Take the top-k experts per token.",
            "Normalise the selected weights so they sum to one.",
            "Compute each selected expert on the token and combine the outputs with those weights.",
            "Enforce a capacity per expert (capacity factor) and handle overflow tokens by dropping or rerouting them.",
            "Add an auxiliary load-balancing loss so the router does not collapse onto a few experts.",
            "In distributed training, exchange tokens between devices (all-to-all) and keep experts sharded.",
        ],
        "tradeoffs": [
            "Total parameters vs active compute: capacity grows while FLOPs stay bounded by k.",
            "Memory vs speed: all experts must be resident at inference even though few are used per token.",
            "Specialisation vs load balance: letting experts specialise improves quality; collapsing onto one wastes capacity.",
            "Capacity factor vs token loss: a tight capacity is efficient and drops tokens; a loose one wastes compute.",
            "Top-k vs top-1: k=2 is smoother but doubles the expert compute and communication.",
            "Communication overhead vs model capacity in distributed training.",
        ],
        "architecture": [
            "input hidden state x -> router linear layer -> logits per expert",
            "softmax -> top-k selection -> normalised weights",
            "selected expert FFNs -> weighted sum -> output",
            "capacity controller: tokens per expert limit, overflow policy",
            "auxiliary loss: encourage a balanced routing distribution",
            "distributed: experts sharded across devices, all-to-all token exchange",
        ],
        "worked_example": (
            "Four 2-D tokens routed with top-2 over four experts whose router rows point in the four "
            "coordinate directions. Token [1, 0] prefers e0 (0.534) and e1 (0.197); [0, 1] "
            "prefers e1 and e0; [1, 1] ties e0 and e1; [-1, 0.5] prefers e2 and e1. Count the "
            "assignments: e0 gets 3, e1 gets 4, e2 gets 1, e3 gets 0 - visibly unbalanced. With "
            "capacity 3, one of e1's assignments is dropped. The auxiliary loss is 1.625 against "
            "1.0 for a perfectly balanced router, so the number alone tells you to investigate."
        ),
        "skeleton": '''import math

def softmax(xs):
    # TODO: numerically stable softmax
    ...

EXPERTS = {"e0": lambda x: x + 1.0, "e1": lambda x: x * 2.0}
ROUTER = {"e0": [1.0, 0.0], "e1": [0.0, 1.0]}

def route(x, top_k=2):
    # TODO: logits, softmax, top-k, normalise, weighted expert output
    ...

# TODO: route four tokens, count assignments, apply a capacity limit
''',
        "implementation": '''import math

def softmax(xs):
    top = max(xs)
    exps = [math.exp(x - top) for x in xs]
    return [x / sum(exps) for x in exps]

EXPERTS = {
    "e0": lambda x: x + 1.0,
    "e1": lambda x: x * 2.0,
    "e2": lambda x: -x,
    "e3": lambda x: x ** 2,
}
ROUTER = {
    "e0": [1.0, 0.0],
    "e1": [0.0, 1.0],
    "e2": [-1.0, 0.0],
    "e3": [0.0, -1.0],
}

def route(x, top_k=2):
    logits = {name: sum(w * xi for w, xi in zip(weights, x)) for name, weights in ROUTER.items()}
    names = list(logits)
    probs = softmax([logits[name] for name in names])
    ranked = sorted(zip(names, probs), key=lambda pair: (-pair[1], pair[0]))
    chosen = ranked[:top_k]
    total = sum(p for _, p in chosen)
    out = sum((p / total) * EXPERTS[name](x[0]) for name, p in chosen)
    return round(out, 4), [(name, round(p, 4)) for name, p in chosen]

tokens = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [-1.0, 0.5]]
counts = {name: 0 for name in EXPERTS}
for token in tokens:
    out, chosen = route(token)
    for name, _ in chosen:
        counts[name] += 1
    print(token, "->", chosen, "out:", out)

capacity = math.ceil(1.25 * len(tokens) * 2 / len(EXPERTS))
print("capacity per expert:", capacity)
print("load counts:", counts)
dropped = sum(max(0, count - capacity) for count in counts.values())
print("dropped assignments:", dropped)
load = [count / (len(tokens) * 2) for count in counts.values()]
aux = len(EXPERTS) * sum(p ** 2 for p in load)
print("aux loss:", round(aux, 4))''',
        "line_notes": [
            "Softmax subtracts the max before exp for numerical stability - the same distribution, no overflow.",
            "Experts here are scalar functions of x[0] to keep the arithmetic visible; a real expert is a full FFN over the hidden vector.",
            "Router rows are directions in the same 2-D space as the tokens, so routing is easy to reason about.",
            "Top-k is sorted by (-probability, name): ties resolve deterministically.",
            "Renormalising the chosen weights makes them sum to one, so the output scale does not depend on k.",
            "Capacity is ceil(capacity_factor * tokens * top_k / experts) - a standard rule of thumb.",
            "Dropped assignments are tokens whose expert was over capacity: their expert output is lost.",
            "The aux loss here is a simplified squared-load penalty; a balanced router scores 1.0.",
        ],
        "expected_output": """[1.0, 0.0] -> [('e0', 0.5344), ('e1', 0.1966)] out: 2.0
[0.0, 1.0] -> [('e1', 0.5344), ('e0', 0.1966)] out: 0.2689
[1.0, 1.0] -> [('e0', 0.4404), ('e1', 0.4404)] out: 2.0
[-1.0, 0.5] -> [('e2', 0.5089), ('e1', 0.3087)] out: -0.1326
capacity per expert: 3
load counts: {'e0': 3, 'e1': 4, 'e2': 1, 'e3': 0}
dropped assignments: 1
aux loss: 1.625""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Training loss stalls and the router sends almost every token to e1; e3 never receives "
            "gradient. The load counts show the collapse, and the aux loss is far above its "
            "balanced value. Diagnose by logging the fraction of tokens per expert and the routing "
            "entropy over a batch - never by staring at the total loss. Fixes, in order: increase "
            "the auxiliary loss weight, add router jitter or dropout during training, check the "
            "router initialisation and learning rate, and make sure capacity is not systematically "
            "dropping the minority experts. After each change, watch the load distribution recover "
            "before comparing loss, because a collapsed router can still show a falling loss."
        ),
        "followups": [
            {
                "q": "Does MoE reduce the number of parameters?",
                "a": "No - it increases total parameters. What it reduces is the compute per token: only the top-k experts run. Memory must still hold every expert, which is why MoE inference is memory-heavy even when it is FLOP-light.",
            },
            {
                "q": "Why is load balancing essential?",
                "a": "The router is trained by the same loss as everything else, so it can collapse onto a few experts: the others get no gradient, capacity is wasted, and effective compute falls. An auxiliary loss penalises imbalance, and capacity handling limits the damage when it still happens.",
            },
            {
                "q": "What is the capacity factor?",
                "a": "A multiplier on the average number of tokens per expert that sets a hard limit on how many a single expert processes. Too tight and many tokens are dropped (losing their expert contribution); too loose and the sparse layer behaves like a dense one, wasting compute.",
            },
            {
                "q": "Why is MoE communication-heavy in distributed training?",
                "a": "Tokens must travel to the devices that hold their chosen experts and the results must come back - an all-to-all exchange. It is a bandwidth and latency cost that dense models do not pay, and it grows with k and the number of devices.",
            },
            {
                "q": "Would you use MoE for a small model?",
                "a": "Usually not: the routing, balancing and communication overhead is hard to justify at small scale, and every expert must be resident. MoE pays off when you want large capacity under a compute budget, which is a large-model problem first.",
            },
        ],
        "spoken_answer": (
            "MoE is a sparse layer: many expert feed-forward networks, and a router that picks the "
            "top-k experts for each token. The outputs are weighted and summed, so total parameters "
            "grow with the number of experts while compute per token grows with k. That is the key "
            "distinction - more capacity, similar FLOPs - and why it is memory-heavy at inference: "
            "all experts must be resident even though few run. Training needs a load-balancing "
            "auxiliary loss, or the router collapses onto a few experts, plus a capacity limit for "
            "overflow. In distributed training the all-to-all token exchange is the cost."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py's adv-moe sample renormalises the chosen gate weights by their total. Why?",
                "a": "So the combined output is a convex combination of the selected experts: the weights sum to one and the output scale does not depend on how many experts were selected. Without it, top-2 outputs would be roughly twice as large as top-1. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/extended.py says MoE grows parameters while keeping per-token compute limited. Explain with the load counts from this lesson.",
                "a": "Four experts are stored, but each token runs only two of them: 8 assignments for 4 tokens. Total capacity is 4 experts; compute is 2 per token. The imbalance (e1 gets 4, e3 gets 0) is exactly why capacity and balancing exist. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/content/extended.py lists dl-transformer as a prerequisite. Why is the feed-forward block the natural place for MoE?",
                "a": "In a transformer the FFN is applied to each token independently, so replacing it with a per-token routed set of experts is a local change; attention mixes tokens and is not routed the same way. You need the transformer's block structure to see where the swap fits. See app/coach/content/extended.py.",
            },
            {
                "q": "The mentor sample fixes the gate logits at {'math': 1.0, 'code': 0.5}. What happens if one logit becomes 100?",
                "a": "Softmax saturates: that expert's weight goes to essentially 1 and the others to 0, so the others receive no gradient and the router collapses. That is the same failure the load-balancing loss is designed to prevent. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/extended.py's trace shows an overflowing token being dropped at the capacity limit. Why is dropping a token worse in training than at inference?",
                "a": "At inference you only lose that token's expert contribution for one forward pass. In training the dropped assignment gets no gradient, so the expert and router never learn from it - repeated drops can starve a whole expert. Capacity factor and the auxiliary loss are the controls. See app/coach/content/extended.py.",
            },
        ],
        "exercise": (
            "Run the code. Then change ``top_k`` to 1 and to 3 and record the load counts and aux "
            "loss for each. Which setting is most balanced, and what does it cost in expert compute?"
        ),
        "common_errors": [
            "Thinking MoE reduces total parameters.",
            "Forgetting that all experts must fit in memory at inference.",
            "Ignoring load imbalance because the total loss still falls.",
            "Setting capacity too tight and silently dropping many tokens.",
            "Forgetting the all-to-all communication cost in distributed training.",
            "Assuming routing is stable without a balancing mechanism.",
        ],
        "modifications": [
            "Add router noise (a deterministic offset) and show how the load counts change.",
            "Replace the squared-load aux loss with the fraction-routed times mean-probability form and compare values.",
            "Increase capacity to 4 and show that no assignments are dropped - and that compute rises.",
        ],
        "challenge": (
            "Implement a two-layer MoE where the router is a tiny linear model trained by gradient "
            "descent on a toy task, and show the load distribution with and without the auxiliary "
            "loss. Report when an expert dies."
        ),
        "interview": [
            {"q": "Explain MoE and why it is cheaper per token.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is MoE memory-heavy at inference?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep experts balanced?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
