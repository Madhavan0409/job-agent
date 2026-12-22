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
}
