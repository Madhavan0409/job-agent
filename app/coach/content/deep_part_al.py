"""Deep-topic blueprints, batch AL: contextual retrieval, parent-child
retrieval, multi-query, query expansion, LangGraph and task decomposition.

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
    "genai-contextual-retrieval": {
        "depth": "full",
        "intro": (
            "In one sentence: contextual retrieval prepends a short, chunk-specific context - "
            "document title, section path or a model-written summary - to each chunk before it is "
            "indexed, so an ambiguous fragment can be found by the words around it. This topic goes "
            "past the definition: the mechanism, the trade-offs, working code, a real retrieval bug "
            "and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Contextual retrieval enriches each chunk at index time with context drawn from its "
            "parent document: the title, the heading path, or one or two model-written sentences "
            "that situate the chunk ('From the travel section of the expense policy, about "
            "reimbursement limits'). The enriched text is what gets embedded and tokenised for "
            "lexical search; the original text stays available for the prompt and for citations."
        ),
        "why": (
            "A chunk like 'The limit is 30 days' is meaningless on its own: it could be leave "
            "carry-over, expense reimbursement or a refund window. Embedding the bare chunk puts "
            "all of those meanings in nearly the same vector, and BM25 cannot match 'expense' "
            "because the word never appears in the chunk. Context restores the terms a user would "
            "actually search with. The cost is paid once at indexing; the benefit is paid on "
            "every query."
        ),
        "where": [
            "Policy documents with cross-references between sections",
            "Legal or medical text where a paragraph depends on its chapter",
            "Long manuals and handbooks split into small chunks",
            "Code documentation where the function name lives in a heading",
        ],
        "how": [
            "Split the document as usual, keeping document id, title and heading path as metadata.",
            "For each chunk, build a context string: title and heading path first; a model-written summary when the cheap version is not enough.",
            "Generate the summary with the whole document (or the surrounding section) in view and ask for one or two sentences that situate this chunk.",
            "Prepend the context to the chunk to form embed_text; keep the original text separately.",
            "Embed embed_text and index it; feed the same enriched text to the lexical index if BM25 matters.",
            "Retrieve with the enriched index exactly as before; reranking and prompting are unchanged.",
            "Evaluate with labelled queries: recall@k for the bare index versus the contextual index.",
            "Re-generate context only when the document changes, and cache it per chunk hash.",
        ],
        "tradeoffs": [
            "Index-time cost: one generation pass per chunk versus a one-time heuristic prefix; the benefit is per query.",
            "Token bloat: a long prefix dilutes the embedding and inflates BM25 length, so a 30-word context can hurt a 50-word chunk.",
            "A generated context can be wrong: a model that misreads the section attributes the chunk to the wrong topic and makes retrieval confidently worse.",
            "Storage and re-index cost: enriched text must be regenerated when the document changes, and cached when it does not.",
            "Structure versus generation: headings and titles are free and honest; model-written context is richer but costs money and needs spot checks.",
            "Contextual retrieval does not replace chunking: bad boundaries still cut answers in half, and overlap still matters.",
        ],
        "architecture": [
            "offline: document -> split -> chunk + metadata -> context builder (title/heading, or model) -> embed_text -> embedding index and lexical index",
            "online: question -> same embedder -> top-k retrieval -> rerank -> prompt with original chunk text and citations",
            "evaluation: labelled questions -> recall@k on the bare index and the contextual index -> compare with index cost",
        ],
        "worked_example": (
            "Query: 'What is the expense limit?' The corpus has two chunks that say 'The limit is "
            "30 days': one under Leave policy > Annual leave (carry-over) and one under Expense "
            "policy > Travel (reimbursement). Without context both score 1 on the word 'limit', "
            "and the leave chunk wins on corpus order - a wrong answer with a confident tone. With "
            "'Expense policy > Travel.' prepended, the travel chunk matches both 'expense' and "
            "'limit' (score 2) and ranks first. The query never changed; only the indexed text did."
        ),
        "skeleton": """import re

STOP = {"what", "is", "the", "a", "an", "of", "for", "to", "i", "my", "can", "do", "how", "many", "in", "on", "does", "it"}

DOCS = [
    ("Leave policy", "Annual leave", "The limit is 30 days for carry-over. Casual leave is 12 days."),
    ("Leave policy", "Sick leave", "Sick leave is 10 days. A medical note is required beyond 3 days."),
    ("Expense policy", "Travel", "The limit is 30 days for reimbursement. Book travel through the portal."),
    ("Expense policy", "Meals", "Meals are capped at 1200 INR per day. Submit receipts within 30 days."),
]


def terms(text):
    # TODO: lowercase, tokenise, drop stopwords
    return set()


def build(contextual):
    # TODO: return [{"id": ..., "text": ...}], prefixing title and section when contextual
    return []


def retrieve(query, chunks, k=2):
    # TODO: score by term overlap, return [(score, id)] for the top k
    return []


query = "What is the expense limit?"
for label, contextual in (("raw       ", False), ("contextual", True)):
    print(label, retrieve(query, build(contextual)))
""",
        "implementation": """import re

STOP = {"what", "is", "the", "a", "an", "of", "for", "to", "i", "my", "can", "do", "how", "many", "in", "on", "does", "it"}

DOCS = [
    ("Leave policy", "Annual leave", "The limit is 30 days for carry-over. Casual leave is 12 days."),
    ("Leave policy", "Sick leave", "Sick leave is 10 days. A medical note is required beyond 3 days."),
    ("Expense policy", "Travel", "The limit is 30 days for reimbursement. Book travel through the portal."),
    ("Expense policy", "Meals", "Meals are capped at 1200 INR per day. Submit receipts within 30 days."),
]


def terms(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def build(contextual):
    chunks = []
    for doc, section, text in DOCS:
        body = f"{doc} > {section}. {text}" if contextual else text
        chunks.append({"id": f"{doc}/{section}", "text": body})
    return chunks


def retrieve(query, chunks, k=2):
    q = terms(query)
    scored = [(len(q & terms(c["text"])), c) for c in chunks]
    ranked = sorted(scored, key=lambda pair: -pair[0])
    return [(score, c["id"]) for score, c in ranked[:k]]


query = "What is the expense limit?"
for label, contextual in (("raw       ", False), ("contextual", True)):
    print(label, retrieve(query, build(contextual)))

print("--- one-time index cost ---")
for chunk in build(True)[:2]:
    print(chunk["id"], "->", chunk["text"])""",
        "line_notes": [
            "The chunk id stays the citation key: the prefix is index material, not answer text.",
            "build() is the only difference between the two runs, which isolates the effect being measured.",
            "Overlap scoring is a stand-in for an embedding or BM25 score; the ranking logic is the same.",
            "The prefix turns a shared word ('limit') into a discriminating one ('expense').",
            "Prefixes are computed once per chunk and would be cached, not regenerated per query.",
        ],
        "expected_output": """raw        [(1, 'Leave policy/Annual leave'), (1, 'Expense policy/Travel')]
contextual [(2, 'Expense policy/Travel'), (1, 'Leave policy/Annual leave')]
--- one-time index cost ---
Leave policy/Annual leave -> Leave policy > Annual leave. The limit is 30 days for carry-over. Casual leave is 12 days.
Leave policy/Sick leave -> Leave policy > Sick leave. Sick leave is 10 days. A medical note is required beyond 3 days.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After adding contextual retrieval, recall improves but answers start citing the wrong "
            "section, and some prompts contain 'Expense policy > Travel.' above leave text. The "
            "usual cause is storing the enriched text as the chunk text: the prefix is then both "
            "returned to the model and used in the citation. A related cause is a context builder "
            "that misattributes a chunk because overlapping windows were summarised together. "
            "Diagnose by printing, for the top hit, the chunk id, the stored text and the prefix "
            "separately, then check that the prefix names the same section as the id. Fix by "
            "keeping two fields - text for the prompt and embed_text for the index - and by "
            "spot-checking generated context on a sample before re-indexing everything."
        ),
        "followups": [
            {
                "q": "Why prepend context before embedding instead of only before the prompt?",
                "a": "Because retrieval is where the ambiguity hurts. If the bare chunk never matches the query, the prompt never sees it, no matter how good the generation prompt is. Enriching the indexed text fixes the match; enriching only the prompt cannot.",
            },
            {
                "q": "How do you generate context cheaply at scale?",
                "a": "Start with free structure: document title and heading path. Cache per chunk hash so unchanged chunks are never regenerated. Batch generation, keep the prompt short, and reserve model-written context for chunks that are actually ambiguous - pronouns, bare numbers, cross-references - or for documents where evaluation shows the cheap prefix is insufficient.",
            },
            {
                "q": "Does contextual retrieval change the answer model?",
                "a": "No. It changes the index. The answer model and the prompt are untouched; only the text that was embedded and indexed changes. That is why it composes with reranking, hybrid retrieval and any generator.",
            },
            {
                "q": "How do you evaluate whether it was worth it?",
                "a": "Hold chunking, k and the retriever fixed and compare recall@k or nDCG on a labelled query set, bare versus contextual. Then compare index cost and index size. If recall does not move, the generation pass is not justified. If it moves, check answer quality separately, because a better retrieved chunk can still be misused by the generator.",
            },
            {
                "q": "When is contextual retrieval a bad idea?",
                "a": "When chunks are already self-contained (short FAQs, one-topic documents), when documents change constantly so the context is always stale, when the embedding model's input limit leaves no room, or when the prefix would be longer than the chunk. In those cases better chunking or a reranker is the cheaper fix.",
            },
        ],
        "spoken_answer": (
            "Contextual retrieval is an index-time fix for a chunking problem. When I split a "
            "document, each chunk loses the surrounding context, so a sentence like 'the limit is "
            "30 days' is ambiguous and retrieves badly. The fix is to prepend a short context - the "
            "document title, the heading path, or a model-written sentence situating the chunk - to "
            "each chunk before embedding and indexing it. I keep the original text separate for the "
            "prompt and the citation. The trade-off is one generation pass per chunk at index time "
            "and a longer indexed text, against better recall on every query. I would evaluate it by "
            "holding everything else fixed and comparing recall@k with and without the context, then "
            "weighing the gain against the indexing cost."
        ),
        "project_drill": [
            {
                "q": "Your chunking exercises live in app/coach/content/coding.py. Why does rag-markdown-chunks split on headings instead of fixed windows?",
                "a": "Because a markdown heading already states the context: one idea per chunk, and the heading is free metadata for citations and filters. Contextual retrieval is the other trade-off - keep small chunks and add the context back at index time. If the structure is already there, use it before paying for a generation pass. See app/coach/content/coding.py, exercise rag-markdown-chunks.",
            },
            {
                "q": "rag-chunk overlaps consecutive word windows. How does overlap interact with contextual retrieval?",
                "a": "Overlap reduces the chance that an answer is cut at a boundary, but duplicated words mean duplicated chunks and duplicated context generation. With a context prefix you can often shrink the overlap because the prefix restores part of what overlap was compensating for. Change one knob at a time and measure recall and index size. See app/coach/content/coding.py, exercise rag-chunk.",
            },
            {
                "q": "Why measure with rag-recall-at-k before and after adding context?",
                "a": "Because contextual retrieval makes a retrieval claim, not a generation claim. A labelled query set with known chunk ids gives recall@k for the bare index and the contextual index; if recall does not move, the extra index cost buys nothing. Answer quality can move for unrelated reasons, so keep the two measurements separate. See app/coach/content/coding.py, exercise rag-recall-at-k.",
            },
            {
                "q": "When is the title alone enough, without a model pass?",
                "a": "When documents are short, well titled and single-topic, title plus heading path is already the context. Generate context only for chunks that are ambiguous - pronouns, bare numbers, cross-references - or when evaluation shows the cheap prefix is not enough.",
            },
            {
                "q": "Where does the extra context belong: in the stored text or only in the embedding input?",
                "a": "Keep them separate. Store the original text for the prompt and citations, and build a separate embed_text = context + original for the index. If the prefix becomes the chunk text, it leaks into the answer and the citation - that is exactly the bug in the debugging case.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then drop the section name from the prefix "
            "('Expense policy. ...') and re-run: which chunk wins now? Then add a fifth document "
            "whose chunk is self-contained and explain why its prefix does not change its rank."
        ),
        "common_errors": [
            "Embedding the prefix but also returning it as the answer text.",
            "Assuming bigger chunks are the only fix for lost context.",
            "Thinking contextual retrieval changes or retrains the answer model.",
            "Regenerating context for unchanged documents on every re-index.",
            "Judging the change by answer quality instead of retrieval recall.",
        ],
        "modifications": [
            "Add a stopword list and re-run: the raw tie is made of common words, so see which ranking changes.",
            "Weight the section name twice and observe which queries move.",
            "Measure prefix length in characters for every chunk and compare it with the chunk length: when does context dominate the embedding?",
        ],
        "challenge": (
            "Build recall@k over five labelled queries and compare three indexes: bare chunks, "
            "title+heading prefixes, and a generated-style context prefix. Report both the recall "
            "change and the extra characters indexed, then decide with numbers whether the model "
            "pass is justified."
        ),
        "interview": [
            {"q": "What is contextual retrieval and why does it help?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you measure the gain and the cost?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep context generation cheap at scale?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-parent-child-retrieval": {
        "depth": "full",
        "intro": (
            "In one sentence: parent-child retrieval searches small child chunks for precision but "
            "hands the model the larger parent section they came from, so matching and answering use "
            "different granularities. This topic covers why one chunk size cannot do both jobs, the "
            "deduplication step everyone forgets, working code and the follow-ups."
        ),
        "what": (
            "A two-level index. Parents are sections (or whole documents); children are sentences or "
            "short windows inside them. Children are embedded and searched; every child carries a "
            "parent_id. On a hit the system looks up the parent, deduplicates parents across hits, and "
            "sends parent text to the generator."
        ),
        "why": (
            "Retrieval and generation want opposite chunk sizes. A small chunk has a focused vector "
            "and matches a specific question, but it may not contain the sentence that answers it. A "
            "large chunk answers well, but its embedding averages several topics and matches poorly. "
            "Decoupling the two removes the compromise, and the only extra structure is a "
            "child-to-parent map."
        ),
        "where": [
            "Long manuals where one section answers a question",
            "Code documentation with function-level sections",
            "Legal contracts where a clause depends on its article",
            "FAQ sets where the child question is short but the answer needs the whole entry",
        ],
        "how": [
            "Split documents into parents using their structure: headings, articles, functions.",
            "Split each parent into children - sentences or small windows - and store parent_id with every child.",
            "Embed and index the children; keep parent text in a separate store keyed by parent_id.",
            "Retrieve the top-k children for the query.",
            "Map each child hit to its parent.",
            "Deduplicate parents while preserving the best rank; a parent hit twice is still one prompt section.",
            "Order parents by their best child score (or a chosen aggregation) and cap them by the token budget.",
            "Generate from parent text, citing both the parent and the child that matched.",
        ],
        "tradeoffs": [
            "Parent size versus context budget: a bigger parent answers better but costs tokens and can bury the relevant sentence.",
            "Index size: children multiply the number of vectors, though each is short.",
            "Aggregation choice: max child score is the usual default; sum rewards long parents with many mediocre hits.",
            "Deduplication is mandatory: without it, three hits from one section triple the prompt cost.",
            "Child boundaries can still cut the answer sentence; overlap or sentence-aware splitting mitigates it.",
            "More moving parts than a single index: two stores, a map and a budget policy to keep consistent.",
        ],
        "architecture": [
            "offline: documents -> parents -> children + parent_id -> child embedding index; parents -> key-value store",
            "online: query -> child search -> parent lookup -> dedupe -> rank parents -> token budget -> prompt with parent text",
            "evaluation: labelled child ids -> child recall@k; answers -> faithfulness; both tracked separately",
        ],
        "worked_example": (
            "Query: 'How long do refunds take?' Three children match: the card-refund sentence, the "
            "bank-transfer sentence (both in the refund parent p1) and a returns sentence from p3. "
            "Naively sending all three parents costs 570 characters because p1 is sent twice. "
            "Deduplicating by parent id gives p1 and p3 for 373 characters - 197 saved, with no "
            "information lost. The parent also restores the answer context: the bank child alone "
            "does not mention card refunds, but p1 does."
        ),
        "skeleton": """import re

STOP = set()
PARENTS = {
    "p1": "Refunds: ...",
    "p2": "Shipping: ...",
    "p3": "Returns: ...",
}
CHILDREN = [
    ("c1", "p1", "Card refunds take 5-7 business days."),
    # TODO: more children, each with its parent id
]
PARENT_OF = {}


def terms(text):
    # TODO: lowercase, tokenise, drop stopwords
    return set()


def search(query, k=3):
    # TODO: rank children by overlap, return the top k ids
    return []


hits = search("How long do refunds take?")
# TODO: print naive parents and characters, then deduplicated parents and characters
""",
        "implementation": """import re

STOP = {"how", "long", "does", "do", "a", "an", "the", "is", "for", "my", "i", "of", "to", "in", "on", "what"}

PARENTS = {
    "p1": "Refunds: a refund is issued to the original payment method. Card refunds take 5-7 business days. Bank transfers can take up to 10 business days. Contact support if it has not arrived after 10 days.",
    "p2": "Shipping: standard delivery takes 3-5 business days. Express delivery takes 1-2 business days. We do not ship on weekends. Tracking is emailed when the parcel leaves the warehouse.",
    "p3": "Returns: items can be returned within 30 days of delivery. The item must be unused and in its original packaging. Refunds for returns follow the refund policy after inspection.",
}

CHILDREN = [
    ("c1", "p1", "Card refunds take 5-7 business days."),
    ("c2", "p1", "Bank transfers can take up to 10 business days."),
    ("c3", "p2", "Standard delivery takes 3-5 business days."),
    ("c4", "p2", "Express delivery takes 1-2 business days."),
    ("c5", "p3", "Items can be returned within 30 days of delivery."),
    ("c6", "p3", "Refunds for returns follow the refund policy after inspection."),
]
PARENT_OF = {child: parent for child, parent, _ in CHILDREN}


def terms(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def search(query, k=3):
    q = terms(query)
    scored = [(len(q & terms(text)), child) for child, _, text in CHILDREN]
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [child for score, child in scored[:k] if score]


query = "How long do refunds take?"
hits = search(query)
print("query:", query)
print("children:", hits)
print("naive parents:", [PARENT_OF[c] for c in hits])
print("naive chars:", sum(len(PARENTS[PARENT_OF[c]]) for c in hits))

seen = []
for child in hits:
    if PARENT_OF[child] not in seen:
        seen.append(PARENT_OF[child])
print("deduped parents:", seen)
print("deduped chars:", sum(len(PARENTS[p]) for p in seen))
print("--- child vs parent ---")
print("child :", CHILDREN[1][2])
print("parent:", PARENTS["p1"])""",
        "line_notes": [
            "Every child carries its parent id; that map is the whole trick.",
            "Dedupe keeps the first occurrence, so the best-ranked child decides the parent's position.",
            "Characters are a proxy for prompt tokens - the budget is what actually matters.",
            "The parent text, not the child, is what the generator reads.",
            "The child id is still useful for citations and for debugging a bad answer.",
        ],
        "expected_output": """query: How long do refunds take?
children: ['c1', 'c2', 'c6']
naive parents: ['p1', 'p1', 'p3']
naive chars: 570
deduped parents: ['p1', 'p3']
deduped chars: 373
--- child vs parent ---
child : Bank transfers can take up to 10 business days.
parent: Refunds: a refund is issued to the original payment method. Card refunds take 5-7 business days. Bank transfers can take up to 10 business days. Contact support if it has not arrived after 10 days.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After switching to parent-child retrieval, queries about refunds return the shipping "
            "section, and the prompt is much larger than expected. Two bugs usually hide together. "
            "First, child ids were generated per parent (chunk-0, chunk-1, ...) and then used as keys "
            "in the child-to-parent map, so later parents overwrote earlier entries: print "
            "len(CHILDREN) against len(PARENT_OF) and the map is short. Second, parents were "
            "deduplicated after the prompt was built, so the same section was sent several times. "
            "Diagnose by printing the top child ids, their mapped parents and the total characters "
            "before and after dedupe. Fix with globally unique child ids (or key by "
            "(parent_id, index)) and dedupe before the budget check."
        ),
        "followups": [
            {
                "q": "How do you choose the parent and child sizes?",
                "a": "Child chunks should be one fact or one sentence - small enough that the vector is focused. Parents should be the smallest section that actually answers a question, usually a few paragraphs. Tune both against the context budget: if the parent is too large, the model gets the answer plus noise; if it is too small, it is just a child with extra steps.",
            },
            {
                "q": "How should a parent be scored from its children?",
                "a": "Max is the standard default: a parent is as relevant as its best child. Sum rewards long parents with many mediocre matches, and count is even worse. Whatever the choice, keep it consistent between evaluation and production, because changing the aggregation changes the ranking.",
            },
            {
                "q": "When is parent-child the wrong tool?",
                "a": "When medium, self-contained chunks already work; when the parent is so big it blows the context budget; or when reranking the retrieved children would fix the ranking more cheaply. Parent-child buys answer context, not better matching - if matching is the problem, fix retrieval first.",
            },
            {
                "q": "How does it interact with reranking?",
                "a": "Retrieve children, dedupe to parents, then rerank. You can rerank children (cheap, precise) or parents (expensive, but scores exactly what the model will read). A common pipeline is child retrieval, parent dedupe, rerank the parent list, then truncate to the budget.",
            },
            {
                "q": "How do you evaluate parent-child retrieval?",
                "a": "At two levels: child recall@k with labelled child ids tells you whether matching works, and end-to-end answer quality plus faithfulness tells you whether the parent supplied enough context. High child recall with bad answers points at parent size or truncation; low child recall means no parent policy can save it.",
            },
        ],
        "spoken_answer": (
            "Parent-child retrieval decouples search from answering. I index small child chunks - "
            "sentences or short windows - because a focused vector matches a specific question "
            "well, and each child stores its parent section id. At query time I search children, "
            "map the hits to parents, deduplicate, rank the parents, and send the parent text to the "
            "model. That gives precise matching and enough context to answer, at the cost of a "
            "second store, a map, and a parent-size decision. The classic mistakes are reusing child "
            "ids across parents and forgetting to deduplicate before building the prompt, which is "
            "why I measure characters or tokens sent, not just the top-k ids."
        ),
        "project_drill": [
            {
                "q": "Your chunking exercise rag-chunk takes one size and one overlap. Why does parent-child need two sizes?",
                "a": "Because rag-chunk optimises one job - producing chunks - while parent-child assigns different chunks to different jobs: small children for matching, larger parents for answering. The exercise is still the right place to learn the mechanics of splitting and overlap, which you reuse at both levels. See app/coach/content/coding.py, exercise rag-chunk.",
            },
            {
                "q": "rag-top-k returns the top k by cosine. Where does it stop being enough in a parent-child pipeline?",
                "a": "Top-k children is only the first half: you still have to map to parents, dedupe and cap by tokens. If you pass the children straight through, you lose the answering context; if you map and forget to dedupe, k hits from one section multiply the prompt. The exercise is the right primitive, not the whole pipeline. See app/coach/content/coding.py, exercise rag-top-k.",
            },
            {
                "q": "How does rag-recall-at-k apply to the child index?",
                "a": "Label which child chunks contain the answer and compute recall@k on the child ranking. That isolates matching quality from parent selection. If child recall is high but the final answer is wrong, the bug is in dedupe, parent ranking or truncation - not in the retriever. See app/coach/content/coding.py, exercise rag-recall-at-k.",
            },
            {
                "q": "Why keep the child id after switching to parent text?",
                "a": "For citations and for debugging. When an answer is wrong you want to know which child matched, which parent it mapped to and whether the parent actually contained the answer. Without the child id the trail stops at the section.",
            },
            {
                "q": "What would you measure before shipping this?",
                "a": "Child recall@k, deduped prompt tokens per query, answer faithfulness and latency. The prompt-token number is the one people forget: dedupe usually cuts it by a third or more on multi-hit queries, and the budget cap decides whether that matters.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then query 'card refund time' and compare the naive and "
            "deduped character counts - the gap should grow because more hits share p1. Finally, "
            "truncate every parent to 60 characters and describe what the answer loses."
        ),
        "common_errors": [
            "Using one chunk size for both matching and answering.",
            "Returning every parent without deduplication.",
            "Keying the child-to-parent map by text instead of child id.",
            "Ranking parents by the number of matching children.",
            "Forgetting to cap parents by the token budget.",
        ],
        "modifications": [
            "Score parents by the sum of their child scores instead of the best child and compare the order.",
            "Return the top two parents instead of three and see which information disappears.",
            "Truncate each parent to 80 characters and check whether the fetched child text is still present.",
        ],
        "challenge": (
            "Extend the demo to two child granularities - single sentences and 20-word windows - "
            "and measure deduped characters plus whether the answer sentence survives in the parent "
            "for five queries. Report which granularity wins and why."
        ),
        "interview": [
            {"q": "Why would you index small chunks but return large ones?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you aggregate child scores into a parent score?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you not use parent-child retrieval?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-multi-query": {
        "depth": "full",
        "intro": (
            "In one sentence: multi-query retrieval asks a model to phrase one question several "
            "ways, retrieves for each phrasing and fuses the ranked lists, so a document that only "
            "one phrasing matches can still reach the top. This topic covers RRF, the cost curve, "
            "working code and the failure mode where a bad paraphrase poisons the fusion."
        ),
        "what": (
            "Multi-query retrieval generates several variants of a question - paraphrases, "
            "sub-questions or a more specific version - retrieves for each, and fuses the rankings. "
            "Fusion is usually reciprocal rank fusion (RRF): a document earns 1/(k + rank) from "
            "every list it appears in, with k around 60 damping the top ranks. Results are "
            "deduplicated by document id before reranking or prompting."
        ),
        "why": (
            "A single phrasing is a single bet on vocabulary. The user's words may miss the document "
            "that uses different words for the same idea. Several variants cover more vocabulary, "
            "and fusing by rank avoids calibrating incomparable scores across variants. Recall "
            "improves and the fused list is more stable than any one variant - at a linear cost in "
            "retrievals."
        ),
        "where": [
            "Vague user questions in a chat over documents",
            "Multi-part questions that one phrasing cannot cover",
            "Enterprise search where document vocabulary differs from user vocabulary",
            "Agent sub-queries where the goal is known but the search terms are not",
        ],
        "how": [
            "Keep the original query; it is the least likely variant to drift.",
            "Generate 3-5 variants with a cheap model: paraphrases, a keyword version, sub-questions.",
            "Deduplicate identical variants before spending retrievals on them.",
            "Retrieve top-k for each variant independently.",
            "Fuse with RRF: for each list, add 1/(k + rank) to each document's score.",
            "Sort by fused score, take the top n, then rerank if precision matters.",
            "Evaluate recall@k against the number of variants to find the plateau.",
            "Cache variants per question and cap N to control latency and cost.",
        ],
        "tradeoffs": [
            "Recall versus cost: each variant is another retrieval, and the gain flattens after a handful.",
            "A bad variant can dominate: RRF gives rank 1 full weight regardless of how badly the variant misread the question.",
            "RRF throws away score magnitude: a confident hit and a weak hit at the same rank contribute equally.",
            "Redundant variants double-count the same evidence unless deduplicated.",
            "Latency grows with N, even when retrievals run in parallel.",
            "Multi-query improves recall, not precision; a reranker is still needed for the latter.",
        ],
        "architecture": [
            "query -> variant generator (original + paraphrases + sub-questions) -> dedupe variants",
            "each variant -> retriever -> ranked list of document ids",
            "ranked lists -> RRF -> fused ranking -> top n -> rerank -> prompt",
            "evaluation: labelled queries -> recall@k per variant count -> choose N with the cost curve",
        ],
        "worked_example": (
            "The user asks 'why does my deploy fail with timeout'. The literal words rank d3 first - "
            "the browser-timeout document - because it shares both 'timeout' and 'deploy'. The "
            "paraphrase 'health check timeout during deployment' ranks d1 first, and 'deploy health "
            "check error' also puts d1 on top. RRF accumulates all three lists and promotes d1 to "
            "the top even though it was only second for the original query. The fused scores are "
            "close - 0.048916 for d1 against 0.047891 for d3 - because RRF sees ranks, not "
            "confidence, which is exactly why a reranker follows fusion."
        ),
        "skeleton": """import re

STOP = set()
DOCS = {"d1": "...", "d2": "...", "d3": "...", "d4": "..."}
VARIANTS = [
    "why does my deploy fail with timeout",
    # TODO: two more phrasings
]


def terms(text):
    # TODO: lowercase, tokenise, drop stopwords
    return set()


def rank(query):
    # TODO: score documents by term overlap, return ids in order
    return []


def rrf(rankings, k=60):
    # TODO: score = sum of 1/(k + rank) over every list
    return []


rankings = [rank(v) for v in VARIANTS]
# TODO: print each ranking, the single-query top and the fused ranking
""",
        "implementation": """import re

STOP = {"why", "does", "my", "with", "the", "a", "an", "is", "during", "how", "i", "do", "of", "to", "in", "on", "what"}

DOCS = {
    "d1": "Deployments time out when the health check never turns healthy. Increase the start period before raising the timeout.",
    "d2": "A failed migration blocks the deploy. Check the migration log first.",
    "d3": "A browser timeout is usually a slow API call, not the deploy itself.",
    "d4": "Health checks hit /health. If that route is slow, the deploy is marked unhealthy.",
}

VARIANTS = [
    "why does my deploy fail with timeout",
    "deploy health check error",
    "health check timeout during deployment",
]


def terms(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def rank(query):
    q = terms(query)
    scored = [(len(q & terms(text)), doc) for doc, text in DOCS.items()]
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [doc for score, doc in scored if score]


def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for position, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (k + position)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


rankings = [rank(variant) for variant in VARIANTS]
for number, ranking in enumerate(rankings, start=1):
    print(f"variant {number}: {ranking}")

print("single-query top:", rankings[0][0])
fused = rrf(rankings)
print("fused:")
for doc, score in fused:
    print(f"  {doc} {score:.6f}")
print("fused top:", fused[0][0])""",
        "line_notes": [
            "The original query stays first: it is the least likely variant to drift.",
            "RRF consumes ranks only, so no score normalisation between variants is needed.",
            "k=60 damps the gap between rank 1 and rank 2; with few documents the fused scores sit close together.",
            "Deduplication is implicit: a document's contributions accumulate under one id.",
            "Each extra variant costs a retrieval plus its share of the generation, so N is a budget decision.",
        ],
        "expected_output": """variant 1: ['d3', 'd1', 'd2', 'd4']
variant 2: ['d1', 'd2', 'd4', 'd3']
variant 3: ['d1', 'd2', 'd3', 'd4']
single-query top: d3
fused:
  d1 0.048916
  d2 0.048131
  d3 0.047891
  d4 0.047123
fused top: d1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Multi-query made results worse: the fused list is dominated by a document that only "
            "one paraphrase liked. RRF gives rank 1 the maximum contribution and has no notion of "
            "variant quality, so a variant that misread the question ('deploy' turned into "
            "'migration') can outvote two good variants. Diagnose by printing every variant's "
            "ranking and its per-document contribution to the fused score - the bad variant is "
            "visible as the only source for the winner. Fixes: keep the original query, weight the "
            "variants, drop variants with low agreement with the others, cap N, or rerank after "
            "fusion. Also check that variants are actually distinct."
        ),
        "followups": [
            {
                "q": "RRF or weighted score fusion?",
                "a": "RRF when scores are incomparable - different retrievers, different queries, or no calibration data. It only needs ranks. Weighted score fusion can use confidence but needs normalisation and a weight you can defend. With several variants of one query and one retriever, RRF is the safe default; if you have labelled data, test whether weights beat it.",
            },
            {
                "q": "How many variants should you generate?",
                "a": "Three to five is the usual range. Measure recall@k as a function of N on your own labelled queries: the curve usually flattens quickly, while cost and latency stay linear. More variants is not automatically better - each one adds noise and a chance to drift.",
            },
            {
                "q": "How do you generate the variants?",
                "a": "A cheap model with a constrained prompt: keep the intent, change the wording, include a keyword version and split multi-part questions into sub-questions. Always keep the original. Hypothetical-document embeddings (write an answer, embed it) are a related trick, but they drift more, so evaluate before adopting.",
            },
            {
                "q": "Does multi-query improve precision?",
                "a": "Mostly no: it improves recall by covering more vocabulary, and it can lower precision by pulling in documents that only a sloppy variant liked. The usual pipeline is retrieve wide with multi-query, then rerank to restore precision.",
            },
            {
                "q": "How do you control the cost?",
                "a": "Cap N, generate variants with the smallest adequate model, cache variants per question, skip multi-query for short unambiguous queries, run the retrievals in parallel, and fuse before reranking so the reranker sees one list instead of N.",
            },
        ],
        "spoken_answer": (
            "Multi-query retrieval is a recall technique. I take the user's question, keep it, and "
            "ask a cheap model for a few paraphrases or sub-questions. I retrieve for each variant "
            "and fuse the ranked lists with reciprocal rank fusion, where each document scores the "
            "sum of 1 over 60 plus its rank in every list it appears in. RRF needs no score "
            "calibration and naturally deduplicates by document id. The trade-offs are linear "
            "retrieval cost and the risk that one bad variant dominates the fusion, so I keep the "
            "original query, cap the number of variants and rerank afterwards. I evaluate it by "
            "plotting recall@k against the number of variants and stopping where the curve flattens."
        ),
        "project_drill": [
            {
                "q": "Your coding exercise rag-rrf fuses two ranked lists. How is that the same mechanism as multi-query?",
                "a": "It is the same formula with a different source of lists: rag-rrf fuses two retrievers, multi-query fuses several phrasings of one query. The rank-based scoring, the k damping and the dedupe-by-id behaviour are identical, which is why the exercise transfers directly. See app/coach/content/coding.py, exercise rag-rrf.",
            },
            {
                "q": "Why is multi-query cheap over rag-bm25 but more expensive over embeddings?",
                "a": "BM25 is a deterministic, fast lexical scan, so running it N times is usually affordable; embedding each variant adds a model call per variant plus vector search. That changes the optimal N. The ranking logic is the same, but the cost curve is not. See app/coach/content/coding.py, exercise rag-bm25.",
            },
            {
                "q": "rag-hybrid-fusion fuses lexical and vector results. How is fusing variants different?",
                "a": "Hybrid fusion combines different retrievers that see the same query; multi-query combines one retriever across different queries. RRF works for both, but the failure modes differ: hybrid fusion fights score-scale mismatch, multi-query fights query drift. If you normalise scores before blending, remember the normalisation depends on the candidate set. See app/coach/content/coding.py, exercise rag-hybrid-fusion.",
            },
            {
                "q": "What would you measure to decide N?",
                "a": "Recall@k against N on labelled queries, plus latency and tokens per query. Pick the smallest N where recall stops improving meaningfully. Report the curve, not a single number, because the plateau depends on the corpus.",
            },
            {
                "q": "Why keep the original query in the variant list?",
                "a": "It is the only variant guaranteed to preserve the user's intent. Variants are generated and can drift; the original anchors the fusion and makes a bad paraphrase less able to dominate.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the original query from VARIANTS and re-run: does "
            "the fused top change? Finally add a deliberately bad variant ('database migration "
            "failed') and watch its rank-1 document climb in the fused list."
        ),
        "common_errors": [
            "Concatenating variant results instead of fusing rankings.",
            "Forgetting to deduplicate by document id.",
            "Dropping the original query.",
            "Treating RRF scores as calibrated confidence.",
            "Generating variants that change the intent of the question.",
        ],
        "modifications": [
            "Change k in rrf from 60 to 1 and compare the fused order.",
            "Repeat variant 2 as a fourth entry and confirm RRF double-counts it.",
            "Weight the first variant twice by adding its ranking to the list twice.",
        ],
        "challenge": (
            "Implement weighted RRF, evaluate it on five labelled queries with recall@3 for 1, 3 "
            "and 5 variants, and report where the curve plateaus. Then decide whether the extra "
            "variants are worth their latency."
        ),
        "interview": [
            {"q": "How does multi-query retrieval work and when does it help?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why RRF instead of adding scores?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate and cost-limit it?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-query-expansion": {
        "depth": "full",
        "intro": (
            "In one sentence: query expansion adds related terms - synonyms, acronyms, morphology, "
            "domain vocabulary - to a query so a lexical retriever can match documents that use "
            "different words. This topic covers where expansions come from, how weighting keeps "
            "precision, working code that measures the trade-off per query, and the follow-ups."
        ),
        "what": (
            "Expansion rewrites a query into a weighted bag of terms: the original terms plus extra "
            "ones drawn from a synonym table, a thesaurus, acronym lists, embedding neighbours, "
            "pseudo-relevance feedback or an LLM. The retriever scores documents with the expanded "
            "set; original terms usually keep a higher weight so the query cannot drift away from "
            "what the user asked."
        ),
        "why": (
            "Lexical retrieval matches tokens exactly. If the user writes 'RAG' and the document "
            "says 'retrieval augmented generation', the document is invisible. Expansion bridges "
            "that vocabulary gap and raises recall without changing the index. The risk is the "
            "mirror image: extra terms pull in documents that match the expansion but not the "
            "intent, so precision falls unless expansions are weighted and reranked."
        ),
        "where": [
            "Acronym-heavy domains (RAG, k8s, HIPAA)",
            "Multilingual and cross-vocabulary search",
            "Medical, legal and support text with synonyms",
            "Search over code where an identifier has several names",
        ],
        "how": [
            "Analyse the query: lowercase, tokenise, optionally stem, drop stopwords.",
            "Look up each term in an expansion source: a curated synonym map, a glossary, an acronym list or an LLM.",
            "Assign weights: original terms 1.0, expansions lower (for example 0.5).",
            "Score each document with the weighted terms; keep the original term match as a tie-breaker.",
            "Return the top k, then rerank if precision matters.",
            "Evaluate per query: recall@k and precision@k before and after, not just the averages.",
            "Inspect regressions: an expansion that helps one query can hurt another.",
            "Cap the number of expansions per term to keep the query interpretable.",
        ],
        "tradeoffs": [
            "Recall versus precision: every extra term can only add candidate matches, not remove them.",
            "Expansion source quality: a generic thesaurus drifts; a domain glossary is better but needs maintenance.",
            "Weighting: too low and expansion does nothing, too high and it overrides the original intent.",
            "Cost: an LLM-generated expansion adds a call and latency; a static map is free but stale.",
            "Averages hide regressions: one query can get much worse while the mean improves.",
            "Expansion is a lexical patch: embeddings already handle paraphrase, so do not duplicate the mechanism blindly.",
        ],
        "architecture": [
            "query -> analyser (tokens, stopwords, stems) -> expansion source -> weighted term set",
            "weighted terms -> lexical retriever (BM25 or overlap) -> top k -> optional reranker -> results",
            "evaluation: labelled queries -> per-query precision@k and recall@k -> compare raw versus expanded",
        ],
        "worked_example": (
            "Three labelled queries. 'How does RAG work?' finds nothing raw because no document "
            "contains 'RAG'; expanding to retrieval/augmented/generation retrieves d1. 'How do I "
            "reduce latency?' already finds d5 raw, but the expansion adds 'slow' and pulls in d4, "
            "the slow test suite - precision for that query drops from 1.0 to 0.5. 'Why is my pod "
            "crashing?' is unchanged. Averaged over the three, recall rises 0.67 -> 1.0 and "
            "precision 0.67 -> 0.83, which hides the one regression: always read the per-query rows."
        ),
        "skeleton": """import re

STOP = set()
DOCS = {"d1": "...", "d2": "...", "d3": "...", "d4": "...", "d5": "..."}
SYNONYMS = {"rag": ["retrieval", "augmented", "generation"]}


def terms(text):
    # TODO: lowercase, tokenise, drop stopwords
    return set()


def retrieve(query, k=3, expand=False):
    # TODO: build weighted terms; original 1.0, expansion 0.5
    return []


LABELS = [("How does RAG work?", {"d1"})]
# TODO: print raw and expanded results per query, then recall and precision averages
""",
        "implementation": """import re

STOP = {"how", "do", "i", "the", "a", "an", "is", "my", "does", "work", "why", "what", "of", "to", "in", "on", "it"}

DOCS = {
    "d1": "Retrieval augmented generation combines a retriever with a language model.",
    "d2": "A token is a unit of text from the tokenizer. The context window is measured in tokens.",
    "d3": "A Kubernetes pod crashes when its liveness probe fails. Check the restart count.",
    "d4": "The test suite is slow because it starts a database for every test.",
    "d5": "Latency is the response time; measure it at p95, not the mean.",
}

SYNONYMS = {
    "rag": ["retrieval", "augmented", "generation"],
    "k8s": ["kubernetes"],
    "latency": ["response", "time", "slow"],
}


def terms(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def retrieve(query, k=3, expand=False):
    weights = {}
    for term in terms(query):
        weights[term] = 1.0
        if expand:
            for extra in SYNONYMS.get(term, []):
                weights[extra] = 0.5
    scored = []
    for doc, text in DOCS.items():
        doc_terms = terms(text)
        score = sum(weight for term, weight in weights.items() if term in doc_terms)
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [doc for _, doc in scored[:k]]


LABELS = [
    ("How does RAG work?", {"d1"}),
    ("How do I reduce latency?", {"d5"}),
    ("Why is my pod crashing?", {"d3"}),
]

for query, _ in LABELS:
    print("query:", query)
    print("  raw     ", retrieve(query))
    print("  expanded", retrieve(query, expand=True))

for expand in (False, True):
    recall = precision = 0.0
    for query, relevant in LABELS:
        hits = retrieve(query, expand=expand)
        found = len(relevant & set(hits))
        recall += found / len(relevant)
        precision += found / len(hits) if hits else 0.0
    label = "expanded" if expand else "raw     "
    print(label, "recall", round(recall / len(LABELS), 2), "precision", round(precision / len(LABELS), 2))""",
        "line_notes": [
            "Original terms keep weight 1.0; expansions get 0.5 so intent still dominates.",
            "The synonym map is a stand-in for a glossary, an LLM or pseudo-relevance feedback.",
            "Scoring only counts documents with a positive score, so expansion can only add candidates.",
            "Per-query rows are printed before the averages because the averages hide regressions.",
            "The precision average rises here only because two queries had no hits at all raw.",
        ],
        "expected_output": """query: How does RAG work?
  raw      []
  expanded ['d1']
query: How do I reduce latency?
  raw      ['d5']
  expanded ['d5', 'd4']
query: Why is my pod crashing?
  raw      ['d3']
  expanded ['d3']
raw      recall 0.67 precision 0.67
expanded recall 1.0 precision 0.83""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Expansion looked like a win on average, but one query got worse: 'How do I reduce "
            "latency?' returned the slow-test document next to the latency document. The average "
            "precision rose because two other queries went from zero hits to one, hiding the "
            "regression. Diagnose by printing hits for every query, raw versus expanded, and the "
            "per-query precision - never only the mean. Fixes: lower the expansion weight, require "
            "at least one original term to match, cap the expansion list, or rerank the expanded "
            "candidates. The general lesson is that expansion is a recall lever, and precision has "
            "to be measured query by query."
        ),
        "followups": [
            {
                "q": "Expansion, rewriting or multi-query - what is the difference?",
                "a": "Expansion adds terms to one query. Rewriting replaces the query with a better one ('how do i fix deploy' -> 'deployment health check timeout'). Multi-query runs several full queries and fuses their rankings. Expansion is the cheapest and least controllable, rewriting needs a good model, multi-query is the most expensive but the most robust to one bad phrasing.",
            },
            {
                "q": "Where do good synonyms come from?",
                "a": "A domain glossary beats a generic thesaurus. Acronym lists, product names, query logs (queries that led to the same clicked document) and embedding neighbours all work. Keep the list small and owned: every synonym is a claim about your domain and should be reviewable.",
            },
            {
                "q": "What is pseudo-relevance feedback and when does it hurt?",
                "a": "Run the query once, assume the top k results are relevant, extract their frequent terms and re-run with those terms. It can help when the first pass is right, but it amplifies first-pass errors: if the initial results are wrong, the expanded query is even more wrong. That is query drift, and it is the reason feedback needs a guard and an evaluation.",
            },
            {
                "q": "How do you evaluate expansion honestly?",
                "a": "Use a labelled query set, compute recall@k and precision@k per query, and report the distribution plus the mean. Track how many queries improve versus regress. A mean that improves while a quarter of the queries regress is not a win you can ship without a reranker.",
            },
            {
                "q": "Does expansion replace embeddings or hybrid retrieval?",
                "a": "No. Expansion is a lexical patch for vocabulary mismatch; embeddings handle paraphrase natively. Hybrid retrieval combines both. The right comparison is expansion versus hybrid on your data, not expansion versus nothing.",
            },
        ],
        "spoken_answer": (
            "Query expansion widens a query with related terms - synonyms, acronyms, domain "
            "vocabulary - so a lexical retriever can match documents phrased differently. I keep "
            "the original terms at full weight and add expansions at a lower weight, then score and "
            "optionally rerank. It is a recall lever: the extra terms can only add candidates, so "
            "precision can fall. I evaluate per query with recall@k and precision@k, not just the "
            "average, because one query can regress while the mean improves. The cheapest source is "
            "a curated domain glossary; the richest is an LLM or pseudo-relevance feedback, which "
            "needs a guard against query drift."
        ),
        "project_drill": [
            {
                "q": "rag-bm25 matches exact tokens. Why does that make expansion attractive?",
                "a": "BM25 has no notion of meaning: 'RAG' and 'retrieval augmented generation' are different tokens, so the document is invisible. Expansion manually bridges that gap by adding the document's vocabulary to the query. It is the cheapest fix before moving to embeddings. See app/coach/content/coding.py, exercise rag-bm25.",
            },
            {
                "q": "Why measure with rag-recall-at-k rather than eyeballing results?",
                "a": "Expansion is supposed to raise recall; recall@k is the direct measurement. It also keeps you honest about the cost: a larger candidate set can raise recall while lowering precision, and the labelled set shows both. See app/coach/content/coding.py, exercise rag-recall-at-k.",
            },
            {
                "q": "How does expansion interact with rag-hybrid-fusion?",
                "a": "They attack vocabulary mismatch from two directions: expansion widens the lexical query, embeddings cover paraphrase. Fusing them with RRF usually beats either alone, but do not also inflate the lexical side with too many expansion terms - you end up double-counting the same guess. See app/coach/content/coding.py, exercise rag-hybrid-fusion.",
            },
            {
                "q": "Would you expand the query before or after chunking decisions?",
                "a": "After. Chunking determines what can be retrieved at all; expansion only changes the query. If the answer is split across chunks, no synonym fixes that - that is a parent-child or overlap problem.",
            },
            {
                "q": "What is the production guard against a bad synonym map?",
                "a": "Weighted expansions, a cap per term, a reviewable map, and per-query evaluation in CI. A synonym is a domain claim; it should be owned and tested like code, not tuned silently until the demo looks better.",
            },
        ],
        "exercise": (
            "Run the code unchanged and read the per-query rows before the averages. Then remove "
            "'slow' from the latency expansion and re-run: which query changes, and what does that "
            "say about the precision trade-off? Finally add a synonym for 'token' and check whether "
            "the token query gains anything."
        ),
        "common_errors": [
            "Judging expansion by the average and missing a per-query regression.",
            "Giving expansion terms the same weight as the original query.",
            "Using a generic thesaurus in a domain where the words have specific meanings.",
            "Forgetting that expansion can only add candidates, never remove them.",
            "Assuming expansion replaces embeddings or hybrid retrieval.",
        ],
        "modifications": [
            "Set the expansion weight to 1.0 and compare precision per query.",
            "Add two more synonyms for latency and watch the slow-test document climb.",
            "Require an original term to match before a document is returned and re-measure.",
        ],
        "challenge": (
            "Implement pseudo-relevance feedback on top of the demo: take the top two raw hits, "
            "extract their frequent terms and re-run. Compare per-query precision and recall with "
            "the static synonym map and explain which query drifted."
        ),
        "interview": [
            {"q": "What is query expansion and what does it trade away?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep expansion from hurting precision?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Expansion or embeddings - how do you choose?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-langgraph": {
        "depth": "full",
        "intro": (
            "In one sentence: LangGraph models an agent as a graph over shared state - nodes act, "
            "edges route, reducers merge and checkpoints persist - so a loop becomes explicit, "
            "bounded and resumable. This topic covers the mechanism, the trade-offs against a plain "
            "loop, a runnable mini-graph and the reducer bug that makes agents run forever."
        ),
        "what": (
            "A graph-based orchestration model for agents. The state is a shared object, usually a "
            "typed dictionary. Nodes are ordinary functions or model calls that read state and "
            "return a partial update. Normal edges fix the next node; conditional edges choose it "
            "from state. Reducers decide how an update merges into an existing key - append messages "
            "versus replace a status. A checkpointer snapshots state after each step, which makes a "
            "run inspectable, resumable and pausable for human approval. Cycles are allowed, so the "
            "agent loop is a cycle bounded by your own conditions."
        ),
        "why": (
            "A while loop hides state in local variables and transitions in branches. The graph "
            "makes both explicit: you can draw it, unit-test a node, replay from a checkpoint and "
            "pause for a human. That matters for multi-step workflows where a failure halfway is "
            "expensive and for agents whose loops must be bounded. The price is ceremony and a "
            "state schema you have to design deliberately."
        ),
        "where": [
            "Bounded agent loops with tool calls",
            "Human approval between steps",
            "Long-running workflows that must resume after a crash",
            "Multi-agent routing where each node is a specialist",
            "Stateful chat with persisted history",
        ],
        "how": [
            "Define the state schema: messages plus task-specific fields such as evidence, looked_up and done.",
            "Declare a reducer for every accumulating key; plain keys are replaced by default.",
            "Add nodes: each reads state and returns only the fields it changes.",
            "Wire normal edges for fixed transitions and conditional edges for decisions.",
            "Compile with a checkpointer: in-memory for tests, a database for production.",
            "Invoke with an initial state; the runner executes a node, merges the update, checkpoints and routes.",
            "Guard every cycle with a step cap and an explicit terminal condition.",
            "For human-in-the-loop, interrupt before a sensitive node and resume from its checkpoint.",
        ],
        "tradeoffs": [
            "Explicitness versus ceremony: more code than a loop, but the state and transitions are inspectable.",
            "Messages-only state is easy but hides decisions inside text; typed fields are clearer but must be maintained.",
            "Reducers are powerful and can hide bugs: append versus replace silently changes loop behaviour.",
            "Checkpointing costs storage and raises privacy questions because state holds user data.",
            "Cycles are legitimate but need a guard; without a step cap a routing bug runs forever.",
            "Overkill for a single model call; worth it when steps, approvals or persistence exist.",
        ],
        "architecture": [
            "state: typed dictionary plus per-key reducers",
            "nodes: functions or model calls returning partial updates",
            "edges: normal transitions plus conditional routers",
            "checkpointer: snapshot store written after each node",
            "runner: node -> merge -> checkpoint -> route -> repeat until terminal or step cap",
        ],
        "worked_example": (
            "The question mentions price and limit. plan routes to tool for pricing; the tool "
            "appends a message, an evidence entry and a looked_up entry; plan sees pricing done and "
            "routes to tool for limits; then plan finds nothing left and routes to answer. The trace "
            "is plan, tool, plan, tool, plan, answer - six nodes and six checkpoints. Without the "
            "reducer on looked_up, the second plan would not see the first lookup and the graph "
            "would call the pricing tool until the step cap stopped it."
        ),
        "skeleton": """import copy

DOCS = {"pricing": "The Pro plan costs 20 USD per month.", "limits": "The free plan allows 100 requests per day."}


def add_items(left, right):
    return left + right


class StateGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.conditions = {}
        self.reducers = {}

    def add_node(self, name, fn):
        self.nodes[name] = fn

    # TODO: add_edge, add_conditional_edges, add_reducer, compile


class CompiledGraph:
    # TODO: invoke: run node, merge with reducers, checkpoint, route, stop at max_steps
    pass


def plan(state):
    # TODO: choose a tool for each keyword not yet looked up, else answer
    return {}


def tool(state):
    # TODO: append the document, the evidence and the looked-up key
    return {}


def answer(state):
    # TODO: join the evidence into a final message
    return {}


# TODO: build the graph, compile it with a checkpointer and print the trace
""",
        "implementation": """import copy

DOCS = {
    "pricing": "The Pro plan costs 20 USD per month.",
    "limits": "The free plan allows 100 requests per day.",
}
KEYWORDS = {"price": "pricing", "cost": "pricing", "limit": "limits", "requests": "limits"}


def add_messages(left, right):
    return left + right


def add_items(left, right):
    return left + right


class StateGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.conditions = {}
        self.reducers = {}

    def add_node(self, name, fn):
        self.nodes[name] = fn

    def add_edge(self, source, target):
        self.edges[source] = target

    def add_conditional_edges(self, source, router, mapping):
        self.conditions[source] = (router, mapping)

    def add_reducer(self, key, fn):
        self.reducers[key] = fn

    def compile(self, entry, checkpointer=None):
        return CompiledGraph(self, entry, checkpointer)


class CompiledGraph:
    def __init__(self, graph, entry, checkpointer):
        self.graph = graph
        self.entry = entry
        self.checkpointer = checkpointer

    def invoke(self, state, max_steps=10):
        state = copy.deepcopy(state)
        current = self.entry
        trace = []
        for _ in range(max_steps):
            update = self.graph.nodes[current](state)
            for key, value in update.items():
                reducer = self.graph.reducers.get(key)
                state[key] = reducer(state.get(key, []), value) if reducer else value
            if self.checkpointer is not None:
                self.checkpointer.append(copy.deepcopy(state))
            trace.append(current)
            if current in self.graph.conditions:
                router, mapping = self.graph.conditions[current]
                current = mapping[router(state)]
            elif current in self.graph.edges:
                current = self.graph.edges[current]
            else:
                break
        return state, trace


def plan(state):
    question = state["question"].lower()
    for word, key in KEYWORDS.items():
        if word in question and key not in state["looked_up"]:
            return {"next": "tool", "pending": key}
    return {"next": "answer"}


def tool(state):
    key = state["pending"]
    return {
        "messages": [f"tool {key}: {DOCS[key]}"],
        "evidence": [DOCS[key]],
        "looked_up": [key],
    }


def answer(state):
    return {"messages": ["answer: " + " ".join(state["evidence"])], "done": True}


graph = StateGraph()
graph.add_node("plan", plan)
graph.add_node("tool", tool)
graph.add_node("answer", answer)
graph.add_reducer("messages", add_messages)
graph.add_reducer("evidence", add_items)
graph.add_reducer("looked_up", add_items)
graph.add_edge("tool", "plan")
graph.add_conditional_edges("plan", lambda state: state["next"], {"tool": "tool", "answer": "answer"})

checkpoints = []
app = graph.compile(entry="plan", checkpointer=checkpoints)
final, trace = app.invoke(
    {"question": "What is the price and the daily limit?", "messages": [], "evidence": [], "looked_up": []}
)
print("trace:", trace)
for message in final["messages"]:
    print(message)
print("checkpoints:", len(checkpoints))
print("checkpoint 1 messages:", checkpoints[1]["messages"])""",
        "line_notes": [
            "The router is a pure function of state: it decides, the nodes act.",
            "Reducers apply per key - messages, evidence and looked_up append; next and pending replace.",
            "A checkpoint is taken after every node, so a run can be replayed or resumed.",
            "max_steps is the last line of defence against a routing bug.",
            "invoke deep-copies the input so the caller's state is not mutated.",
        ],
        "expected_output": """trace: ['plan', 'tool', 'plan', 'tool', 'plan', 'answer']
tool pricing: The Pro plan costs 20 USD per month.
tool limits: The free plan allows 100 requests per day.
answer: The Pro plan costs 20 USD per month. The free plan allows 100 requests per day.
checkpoints: 6
checkpoint 1 messages: ['tool pricing: The Pro plan costs 20 USD per month.']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The agent never stops: plan keeps calling the same tool. The usual cause is that "
            "looked_up is replaced instead of appended - a missing reducer, or a node that returns "
            "only the newest key - so 'key not in state[looked_up]' stays true and the conditional "
            "edge keeps choosing tool. The run ends only at max_steps, with ten near-identical "
            "messages. Diagnose by printing, from each checkpoint, pending, looked_up and the "
            "message count. Fix by registering a reducer for looked_up or by returning the full "
            "accumulated list from the node. Add a terminal condition and assert on the step count "
            "in a test so the bug cannot come back silently."
        ),
        "followups": [
            {
                "q": "When is LangGraph better than a plain while loop?",
                "a": "Use the loop when one process handles one request with no persistence, no approval and no branching worth inspecting. Use the graph when state must survive a crash, a human must approve a step, transitions must be tested individually, or the flow branches enough that a drawing is clearer than nested ifs.",
            },
            {
                "q": "How do checkpoints enable human-in-the-loop?",
                "a": "Interrupt before a sensitive node; the checkpoint holds the complete state. A human reviews and approves, and the run resumes from that checkpoint instead of replaying from the start. The graph must be deterministic from the checkpoint, or the resumed run diverges from what the human approved.",
            },
            {
                "q": "What is the classic reducer bug?",
                "a": "Append versus replace. A messages field with an append reducer keeps history; the same update with a replace reducer silently drops it. The same applies to counters and lists: the node returns a delta, and the reducer decides whether it is a delta or a whole new value.",
            },
            {
                "q": "How do you test a graph?",
                "a": "Unit-test each node as a plain function first. Then invoke the compiled graph on small states and assert on the final state and the trace, snapshot the routing decisions, and property-test the step cap so no cycle can run forever.",
            },
            {
                "q": "How do you bound cost in a graph?",
                "a": "A step cap, per-node token budgets, conditional edges that terminate on done or on no progress, and checkpoint inspection in tests. The graph makes the loop explicit; it does not make it safe by itself.",
            },
        ],
        "spoken_answer": (
            "LangGraph is a way to model an agent as a graph over shared state. State is a typed "
            "object, nodes are functions or model calls that return partial updates, edges route, "
            "conditional edges decide, and reducers define how updates merge - append messages "
            "versus replace a status. A checkpointer saves state after every step, which gives "
            "inspectability, resumability and human-in-the-loop: pause, review, resume. Compared "
            "with a while loop the benefit is explicit state and transitions you can test; the cost "
            "is ceremony and a schema to maintain. Cycles are allowed but you own the bound, so I "
            "always add a step cap. The classic bug is a missing reducer, which turns an append into "
            "a replace and makes the agent loop forever."
        ),
        "project_drill": [
            {
                "q": "app/coach/mentor.py keeps a lesson's stage in meta['stage'] and advances it with _advance(). How is that a graph state?",
                "a": "It is the minimal version: one state key, a fixed sequence of stages and explicit transitions. The difference from a graph is that the transition is linear - index + 1 - rather than conditional. Add branches on review outcomes and persist the whole meta, and it is the same model with a smaller draw.",
            },
            {
                "q": "Why does start_or_resume return an existing LearningSession instead of starting fresh?",
                "a": "Because state is persisted, the session row is the checkpoint. Stage and history live in meta, so a returning user resumes exactly where they stopped - the same resumability property a checkpointer provides, implemented with a database row.",
            },
            {
                "q": "mentor.py _record appends to meta['history'] and cuts it at MAX_HISTORY. How is that a reducer?",
                "a": "It is an append reducer with truncation. The truncation is the part most graph demos forget: unbounded message state grows cost and latency on every step, so a production reducer needs a cap, not just concatenation.",
            },
            {
                "q": "app/coach/content/coding.py agent-budget-stop returns the index of the first step over budget. Where does that fit in a graph?",
                "a": "It is the guard on the cycle: the conditional edge should refuse to route back when the next step would exceed the budget. Returning the index lets the runner stop and ask for approval instead of silently paying. See app/coach/content/coding.py, exercise agent-budget-stop.",
            },
            {
                "q": "agent-tool-result-summary truncates a tool observation. Why bound it before it enters state?",
                "a": "Because state is the context window: a huge observation is stored in every later checkpoint and re-sent to the model. Bound it at the boundary, keep head and tail, and label the truncation so the model knows something is missing. See app/coach/content/coding.py, exercise agent-tool-result-summary.",
            },
        ],
        "exercise": (
            "Run the code unchanged, then set max_steps=3 and see what the final answer is missing. "
            "Reorder KEYWORDS so limits is looked up first. Finally add a 'refund' keyword mapped to "
            "pricing and explain why the loop terminates anyway."
        ),
        "common_errors": [
            "Treating the message list as the only state.",
            "Forgetting a reducer for a key that accumulates.",
            "Assuming a graph must be acyclic.",
            "Mutating state in place inside a node instead of returning an update.",
            "Shipping a cycle without a step cap.",
        ],
        "modifications": [
            "Add a review node between tool and plan that rejects empty evidence.",
            "Keep only the last three checkpoints and explain what resume loses.",
            "Add a conditional edge from answer back to plan when done is false.",
        ],
        "challenge": (
            "Add a human approval node: before answering, if the evidence list is empty or the "
            "question mentions 'refund', route to an approval node where a scripted human rejects. "
            "Route back to plan with the rejection recorded in state, and assert that the run "
            "terminates with an explanation instead of a silent answer."
        ),
        "interview": [
            {"q": "Why model an agent as a graph instead of a loop?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do checkpoints enable human-in-the-loop?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What bugs do reducers cause and how do you test for them?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-task-decomposition": {
        "depth": "full",
        "intro": (
            "In one sentence: task decomposition turns a vague goal into a plan of small steps, "
            "each with dependencies and a checkable output, so an executor can run them in order "
            "and replan only the step that failed. This topic covers granularity, verification, "
            "working code with a real replan and the failure mode where a plan reports success "
            "anyway."
        ),
        "what": (
            "Decomposition turns a goal into a plan: steps with inputs, outputs, dependencies and a "
            "check each. A good step is small enough to verify independently and ordered by "
            "dependency. The plan is data, not prose - an executor can run ready steps, a verifier "
            "can accept or reject each output, and a failure triggers a replan of that step instead "
            "of pushing ahead."
        ),
        "why": (
            "A vague goal is not executable. Small steps localise failure, allow retries and "
            "parallelism, and make progress visible. Dependencies prevent wasted work - running "
            "tests before the fix. Per-step verification stops a wrong output from silently feeding "
            "the next step, which is exactly how agents produce confident garbage."
        ),
        "where": [
            "Research tasks with several independent sources",
            "Multi-file code changes",
            "Data pipelines with staged transformations",
            "Agent planning before tool use",
            "Onboarding or release checklists",
        ],
        "how": [
            "Restate the goal and write the success criteria.",
            "Identify the concrete outputs, not the activities.",
            "Split until each step has one checkable output.",
            "Order by dependency - a DAG - and mark independent steps as parallelisable.",
            "Run a step only when all of its dependencies are done.",
            "Verify each output with an explicit check.",
            "On failure, replan that step into smaller ones with a bounded retry count, or stop.",
            "Aggregate only verified outputs and re-check the original goal.",
        ],
        "tradeoffs": [
            "Granularity: too coarse is uncheckable; too fine adds coordination cost, tokens and context loss.",
            "Static versus dynamic: a fixed plan is cheap and predictable but brittle; replanning adapts but can loop.",
            "Sequential versus parallel: dependencies force order; parallel steps need a merge policy.",
            "Verification cost: a check can be as expensive as the step it checks.",
            "Replanning can mask a doomed goal: splitting a wrong step forever never succeeds.",
            "Decomposition does not fix bad tools or a wrong success criterion.",
        ],
        "architecture": [
            "goal -> planner -> plan: steps with needs, run and check",
            "executor: ready set = steps whose dependencies are done -> run -> verify",
            "verifier: pass -> mark done; fail -> replan (bounded) or stop",
            "aggregator: verified outputs -> final report against the success criteria",
        ],
        "worked_example": (
            "The goal is to fix a failing test and update the changelog. The fix step fails because "
            "it patched line 40 while locate pointed at line 12. The executor does not mark it done; "
            "it replaces it with fix-read and a narrower fix. The test step stays blocked until fix "
            "is done - dependency order - and the changelog runs only after the tests pass. Seven "
            "step executions, one replan, six verified outputs."
        ),
        "skeleton": """PLAN = [
    {"id": "reproduce", "needs": [], "run": reproduce, "check": lambda out, done: out.startswith("1 failed")},
    # TODO: locate, fix, test, changelog
]


def replan(step, done):
    # TODO: split a failed step into smaller ones
    return []


plan = [dict(step) for step in PLAN]
done = {}
replans = 0
# TODO: loop - pick a ready step, run it, verify, mark done or replan
# TODO: print the trace, the step count and the replan count
""",
        "implementation": """def reproduce(done):
    return "1 failed: test_total"


def locate(done):
    return "app/calc.py:12"


def fix_first(done):
    return "patched line 40"


def fix_read(done):
    return "total() ignores the discount"


def fix_second(done):
    return "patched app/calc.py:12"


def run_tests(done):
    return "12 passed"


def changelog(done):
    return "CHANGELOG: fixed total()"


PLAN = [
    {"id": "reproduce", "needs": [], "run": reproduce, "check": lambda out, done: out.startswith("1 failed")},
    {"id": "locate", "needs": ["reproduce"], "run": locate, "check": lambda out, done: ":" in out},
    {"id": "fix", "needs": ["locate"], "run": fix_first, "check": lambda out, done: done["locate"] in out},
    {"id": "test", "needs": ["fix"], "run": run_tests, "check": lambda out, done: "failed" not in out},
    {"id": "changelog", "needs": ["test"], "run": changelog, "check": lambda out, done: "CHANGELOG" in out},
]


def replan(step, done):
    if step["id"] != "fix":
        return []
    return [
        {"id": "fix-read", "needs": ["locate"], "run": fix_read, "check": lambda out, done: "discount" in out},
        {"id": "fix", "needs": ["fix-read"], "run": fix_second, "check": lambda out, done: done["locate"] in out},
    ]


plan = [dict(step) for step in PLAN]
done = {}
trace = []
replans = 0

while True:
    ready = next((s for s in plan if s["id"] not in done and all(n in done for n in s["needs"])), None)
    if ready is None:
        break
    output = ready["run"](done)
    ok = ready["check"](output, done)
    trace.append((ready["id"], output, ok))
    if ok:
        done[ready["id"]] = output
        continue
    if replans:
        done[ready["id"]] = "GAVE UP"
        continue
    replans += 1
    plan = [s for s in plan if s["id"] != ready["id"]] + replan(ready, done)

for step, output, ok in trace:
    print(f"{step:9} {'ok  ' if ok else 'FAIL'} {output}")
print("steps:", len(trace), "replans:", replans)
print("done:", sorted(done))""",
        "line_notes": [
            "A step owns its check: an output without a check is not a step.",
            "Ready means every dependency is in done - the plan is a DAG, not a list.",
            "A failed step is not done, so its dependents stay blocked.",
            "Replanning replaces the failed step and is bounded by a retry counter.",
            "Aggregation reads verified outputs only, never the trace.",
        ],
        "expected_output": """reproduce ok   1 failed: test_total
locate    ok   app/calc.py:12
fix       FAIL patched line 40
fix-read  ok   total() ignores the discount
fix       ok   patched app/calc.py:12
test      ok   12 passed
changelog ok   CHANGELOG: fixed total()
steps: 7 replans: 1
done: ['changelog', 'fix', 'fix-read', 'locate', 'reproduce', 'test']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The plan reports success even though the fix failed. The executor stored the failed "
            "output in done regardless of the check, so the test ran against the unfixed code and "
            "the changelog claimed a fix. Diagnose by printing the (step, ok) trace and the final "
            "done map - a step with ok=False that is present in done is the bug. Fix by separating "
            "status from output, blocking dependents on failure, and requiring every planned step to "
            "pass before the final report. Then test the failure path: a plan that only works on "
            "the happy path is untested."
        ),
        "followups": [
            {
                "q": "How fine-grained should steps be?",
                "a": "One checkable output per step. Split while a step can fail in ways you cannot verify in one check, and stop when coordination costs more than the work - every extra step adds tokens, context and a chance to lose the goal. The test is whether the step's output can be accepted or rejected independently.",
            },
            {
                "q": "Static plan or replanning?",
                "a": "A static plan for known workflows, replanning for open-ended ones, and a hybrid in practice: plan up front, replan only the failed step with a bounded retry. Wholesale replanning after every hiccup is expensive and loses progress.",
            },
            {
                "q": "How do you verify a step?",
                "a": "The cheapest independent check available: a unit test for code, a schema for structured output, a metric for data, an LLM judge for fuzzy text, a human gate for irreversible actions. The check must not simply trust the step's own claim.",
            },
            {
                "q": "How do you prevent replanning loops?",
                "a": "Cap retries, require each replan to shrink the scope, and stop when the new plan is not smaller than the failed step. A loop that keeps producing the same sub-steps is a signal that the goal or the tool is wrong.",
            },
            {
                "q": "When does decomposition hurt?",
                "a": "Trivial tasks, tightly coupled steps where splitting loses context, and tasks whose goal is unclear - decompose the goal first. More steps is not automatically better; the coordination overhead is real.",
            },
        ],
        "spoken_answer": (
            "Task decomposition turns a goal into a plan of small steps, each with dependencies "
            "and a check. I restate the goal and its success criteria, identify the outputs, split "
            "until each step is independently checkable, and order by dependency. The executor runs "
            "only ready steps - all dependencies done - verifies each output and marks it done. On "
            "failure it replans that step into smaller ones with a retry cap instead of continuing. "
            "The two failure modes I watch for are over-decomposition, which burns tokens and loses "
            "context, and marking a failed step done anyway, which makes the final report lie. A "
            "plan is only as good as the checks attached to its steps."
        ),
        "project_drill": [
            {
                "q": "app/coach/mentor_routing.py parse() maps free text to a fixed INTENTS list. Why is that decomposition deterministic?",
                "a": "It is the routing step of a plan: parse the request into an intent and a subject, then dispatch. The closed INTENTS list means the router cannot invent a new action - the same discipline as a step whose output is checkable. An LLM is not needed here, and it could not add an action the system does not have.",
            },
            {
                "q": "find_topics returns ranked dicts with slug, title, track, level and score. Why does that shape matter?",
                "a": "Because it is a concrete artifact the next step can consume and a test can assert on: the output is structured, ordered and explainable. A step that returned prose would leave nothing to route on and nothing to verify.",
            },
            {
                "q": "mentor.py has a fixed STAGES order and advances with _advance(). Why is that a plan?",
                "a": "The stages are dependencies: review before done. The sequence encodes the plan and _advance is the executor moving to the next ready step. It is linear, so the interesting question is where a branch belongs - for example when a review fails and the stage should go back instead of forward.",
            },
            {
                "q": "app/coach/content/coding.py agent-budget-stop returns the first step over budget. How does that relate to decomposition?",
                "a": "Every step costs, so a plan with a budget must check the next step before running it. The exercise returns the index that would exceed the budget, letting the executor stop and replan instead of overspending. See app/coach/content/coding.py, exercise agent-budget-stop.",
            },
            {
                "q": "mentor.py _record appends history and cuts it at MAX_HISTORY. Why bound a plan's history?",
                "a": "Because each step's output becomes context for later steps, and unbounded history is unbounded cost. MAX_HISTORY is a truncation policy - the same trade-off as parent text or tool observations: keep what later steps need, drop the rest.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make fix_first patch the right line and confirm no replan "
            "happens. Finally make run_tests return '1 failed' and explain why the changelog never "
            "runs - the failed test is not done, and the changelog depends on it."
        ),
        "common_errors": [
            "Marking a failed step as done.",
            "Over-decomposing a trivial task.",
            "Running steps out of dependency order.",
            "A check that always passes.",
            "Replanning forever instead of capping retries.",
        ],
        "modifications": [
            "Make replan return one merged step instead of two and compare the trace.",
            "Add a docs step that is independent of test and show that it can run before the tests.",
            "Cap the executor at two replans and observe what the final report contains.",
        ],
        "challenge": (
            "Add a second failure - the test fails after the fix - give the executor a retry cap of "
            "two, and make the final status 'success' only when every planned step has a passing "
            "check. Explain what the changelog should do when the test fails."
        ),
        "interview": [
            {"q": "How do you decompose a vague task into checkable steps?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you replan instead of following the plan?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you stop an agent from claiming success after a failed step?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
