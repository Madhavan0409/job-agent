"""Deep-topic batch CA: six project-track drills.

Written and verified independently of the other batches; ``deep_topics``
merges this module when it is present. Every ``implementation`` is
standard-library Python whose exact stdout is stored in ``expected_output``.

Topics: the Jolly Mady knowledge assistant, the Power BI dashboards, the
applied data-analysis projects, the real-time voice assistant, the AI data
analyst and the "tell me about yourself" answer. Project drills cite real
files from this repository.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "proj-jolly-mady": {
        "depth": "full",
        "intro": (
            "In one sentence: a knowledge assistant is only as good as the chunk it retrieved, "
            "so the interview is about measured chunking and retrieval, not the framework list. "
            "This drill rebuilds the two weakest choices - chunk size/overlap and the refusal "
            "threshold - with runnable code and exact output."
        ),
        "what": (
            "A document knowledge platform: files are ingested, split into chunks, embedded and "
            "indexed; a question is embedded and the nearest chunks are retrieved; the answer is "
            "generated from those chunks with source grounding; a chat interface wraps it. The "
            "defensible parts are the chunking policy, the retrieval strategy, the grounding "
            "prompt and the evaluation - not the framework names."
        ),
        "why": (
            "Retrieval decides what the model can possibly say. If the answer is not in the "
            "retrieved set, no prompt can save it; if the chunk is diluted or cut mid-idea, the "
            "embedding and the answer both degrade. Chunk size and overlap are therefore measured "
            "decisions with a visible cost - more chunks, more index, more prompt tokens - and "
            "refusal is the behaviour that keeps a miss honest instead of letting the model "
            "answer from memory."
        ),
        "where": [
            "Personal knowledge base over study notes and technical documents",
            "Internal handbook search with citations",
            "Support assistants over product documentation",
            "A chat interface over a private document set",
        ],
        "how": [
            "Ingest documents and keep their metadata: source, section, page.",
            "Normalise the text, then chunk with a chosen size and overlap.",
            "Embed each chunk and store the vector next to the text and metadata.",
            "Embed the question and retrieve top-k by similarity, with a minimum score.",
            "If nothing passes the threshold, refuse - do not call the generator.",
            "Build a prompt with numbered chunks and an explicit ground-only rule.",
            "Answer with citations that map back to chunk ids.",
            "Evaluate retrieval (recall@k, covered@k) and answers (faithfulness) separately.",
        ],
        "tradeoffs": [
            "Chunk size: small chunks match precisely but lose context; large chunks keep context but dilute the match and cost more tokens.",
            "Overlap: better boundary coverage, but duplicated text means more chunks to embed, store and search.",
            "Top-k: higher k improves recall but adds noise and latency; a reranker buys precision back at a cost.",
            "Lexical vs embedding retrieval: exact stems are cheap and explainable; embeddings handle paraphrase but need a model and re-indexing.",
            "Minimum score: a high threshold refuses answerable paraphrases; a low one admits noise. It is a tuned decision, not a constant.",
            "Refusal vs always answering: refusal is honest and measurable; a guessed answer is neither.",
        ],
        "architecture": [
            "offline: documents -> normalise -> chunks + metadata -> embedding model -> index",
            "online: question -> embedding -> top-k retrieval -> score gate -> prompt -> answer + citations",
            "evaluation: labelled questions -> covered@k for retrieval; answers -> faithfulness separately",
        ],
        "worked_example": (
            "The runnable table measures covered@k: a query counts only when one retrieved chunk "
            "contains every query term. At size 6 with no overlap, 5 of 7 answerable queries are "
            "covered at rank 1 - the other two straddle a chunk boundary. Overlap 2 covers all 7, "
            "but indexes 75 words instead of 55 across 15 chunks instead of 10. Size 10 with no "
            "overlap also covers all 7 with only 9 chunks, which is the counter-argument to "
            "overlap: bigger chunks may buy the same recall more cheaply. What the table cannot "
            "tell you is answer quality - that needs a separate faithfulness check. The "
            "off-corpus query scores zero and is refused."
        ),
        "skeleton": """DOCS = {"leave": "Casual leave is 12 days per year. Sick leave is 10 days."}

def terms(text):
    # TODO: lowercase, drop stopwords, light stem
    ...

def build(size, overlap):
    # TODO: sliding word windows that keep the doc id
    ...

def covered_at(index, k):
    # TODO: a hit only when one chunk holds every query term
    ...

for size, overlap in [(6, 0), (6, 2), (10, 0)]:
    print(size, overlap, covered_at(build(size, overlap), 1))
""",
        "implementation": """import re

DOCS = {
    "leave": "Casual leave is 12 days per year. Sick leave is 10 days. Leave must be approved by your manager.",
    "laptop": "Laptops are replaced every three years. Report a lost laptop to IT within 24 hours.",
    "expenses": "Submit expenses within 30 days with receipts. Meals are capped at 1200 INR per day.",
    "vpn": "Reset your VPN password every 90 days. Report a phishing email to security immediately.",
    "travel": "Book travel through the portal. Submit receipts within 30 days for reimbursement.",
}

QUERIES = [
    ("how many casual leave days", "leave"),
    ("laptops replaced every three years", "laptop"),
    ("submit expenses with receipts", "expenses"),
    ("report a lost laptop", "laptop"),
    ("reset vpn password", "vpn"),
    ("submit receipts for reimbursement", "travel"),
    ("report a phishing email", "vpn"),
    ("parking policy", None),
]

STOP = {
    "a", "an", "and", "are", "at", "be", "by", "for", "how", "in", "is", "it",
    "many", "must", "of", "on", "or", "per", "the", "to", "what", "with", "your",
}


def stem(word):
    for suffix in ("ing", "ped", "ed", "es", "s"):
        if len(word) - len(suffix) >= 3 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def terms(text):
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def build(size, overlap):
    step = max(1, size - overlap)
    index = []
    for doc, text in DOCS.items():
        words = terms(text)
        for start in range(0, len(words), step):
            part = words[start : start + size]
            if part:
                index.append({"id": f"{doc}#{start}", "doc": doc, "text": " ".join(part)})
    return index


def score(query, chunk_text):
    return len(set(terms(query)) & set(chunk_text.split()))


def recall_at(index, k):
    checked = [(q, doc) for q, doc in QUERIES if doc]
    hits = 0
    for query, expected in checked:
        wanted = set(terms(query))
        ranked = sorted(index, key=lambda c: (-score(query, c["text"]), c["id"]))[:k]
        hits += any(c["doc"] == expected and wanted <= set(c["text"].split()) for c in ranked)
    return hits / len(checked)


for size, overlap in [(6, 0), (6, 2), (10, 0), (10, 3)]:
    index = build(size, overlap)
    indexed = sum(len(c["text"].split()) for c in index)
    print(
        f"size={size:2} overlap={overlap} chunks={len(index):2} indexed={indexed:3} "
        f"covered@1={recall_at(index, 1):.2f} covered@3={recall_at(index, 3):.2f}"
    )

index = build(6, 2)
for query in ("parking policy", "meal cap per day"):
    best = max(score(query, c["text"]) for c in index)
    reply = "I do not have evidence for that." if best == 0 else "answered from context"
    print(f"off-corpus: {query!r} best score={best} -> {reply}")""",
        "line_notes": [
            "Overlap duplicates words at the boundary: 75 indexed words instead of 55 - the cost side of the table.",
            "covered@k is stricter than recall@k: the right document is not enough, one chunk must hold every query term.",
            "The stemmer is a toy (suffix stripping), not linguistics; it exists so 'meals'/'meal' and 'capped'/'cap' can match at all.",
            "Ranking breaks ties by chunk id, so the output is deterministic.",
            "The off-corpus query refuses at score 0 while the meal query is answered: refusal is not 'no exact word'.",
            "Nothing here measures answer quality - that is a separate evaluation layer.",
        ],
        "expected_output": """size= 6 overlap=0 chunks=10 indexed= 55 covered@1=0.71 covered@3=0.71
size= 6 overlap=2 chunks=15 indexed= 75 covered@1=1.00 covered@3=1.00
size=10 overlap=0 chunks= 9 indexed= 55 covered@1=1.00 covered@3=1.00
size=10 overlap=3 chunks=10 indexed= 70 covered@1=1.00 covered@3=1.00
off-corpus: 'parking policy' best score=0 -> I do not have evidence for that.
off-corpus: 'meal cap per day' best score=3 -> answered from context""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user says a question about meals returns a leave chunk. Do not raise k yet. Print the "
            "query stems, every chunk id with its score, and whether the full query set fits inside "
            "one chunk. Check tokenisation first: 'meal' vs 'meals' and 'cap' vs 'capped' only match "
            "because of the stemmer. Then check the boundary: does the evidence span two chunks? Then "
            "check the threshold: is a low score being accepted? Fix in order of cost - normalise "
            "tokens, add overlap, add a reranker, switch to embeddings - and after each fix re-run "
            "every query, not just the reported one, so a fix for one query does not break another."
        ),
        "followups": [
            {
                "q": "Why does overlap improve covered@1 here?",
                "a": "At size 6 with no overlap, a query whose terms straddle a chunk boundary has no single chunk containing all of them, so it cannot be covered even when the right document is retrieved. Overlap 2 repeats the boundary words in the next chunk, which recovers all seven queries - at the cost of 75 indexed words instead of 55 and 15 chunks instead of 10. The measurement, not intuition, decides whether that cost is worth it.",
            },
            {
                "q": "Why is covered@k stricter than recall@k?",
                "a": "Recall@k only asks whether a chunk from the expected document is in the top k; covered@k asks whether one chunk contains every query term. The first can pass while the generator still lacks the evidence, which is exactly the failure a user experiences. Use recall@k to debug retrieval and covered@k to predict answerability.",
            },
            {
                "q": "You have no labelled evaluation set. How do you build one cheaply?",
                "a": "Take 20-30 real questions from your own notes or usage, write the document and section that answers each, and mark the unanswerable ones. One hour of labelling is enough to compare chunk sizes and k. Keep the set fixed, version it, and add a case every time a user reports a miss.",
            },
            {
                "q": "Why keep a minimum score instead of always returning top-k?",
                "a": "Top-k always returns something, so the generator always gets context and is tempted to answer. A minimum score creates an explicit no-evidence branch. The threshold is a trade-off: too high refuses answerable paraphrase, too low admits noise. Tune it on labelled answerable and unanswerable questions, not by feel.",
            },
            {
                "q": "What changes if you swap token overlap for embeddings, and what does not?",
                "a": "The scorer changes from exact stems to semantic similarity, so paraphrase and synonyms start matching and the recall table likely improves at small chunk sizes. What does not change: you still need chunk ids and metadata, a refusal threshold, a labelled set, and a separate answer-quality check. The failure modes move rather than disappear - embeddings also retrieve topically similar but wrong chunks.",
            },
        ],
        "spoken_answer": (
            "My knowledge assistant is an ingestion and retrieval pipeline with grounding. I load "
            "documents, normalise them, chunk with a size and overlap, embed each chunk, and store the "
            "text and metadata next to the vector. At query time I embed the question, retrieve top-k, "
            "apply a minimum score, and refuse if nothing passes - the generator never sees an empty "
            "context and is never invited to answer from memory. In the lesson I measured covered@k "
            "for four chunking configurations: size 6 with no overlap covered 5 of 7 queries, "
            "overlap 2 covered all 7 but indexed 75 words instead of 55, and size 10 covered all 7 "
            "with 9 chunks. That is the trade-off I would present: overlap buys boundary coverage, "
            "bigger chunks buy fewer pieces but dilute the match. The honest gap is answer quality "
            "and scale - I have not measured either."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_proj_a.py, proj-jolly-mady, chunks with size=6 and overlap=2. What does the overlap buy, and what does it cost?",
                "a": "Boundary coverage: a phrase split across two windows still appears whole in one of them. It costs duplicated text - more chunks and a larger index - which is exactly what the covered@k table measures. Note the edge case: the repo version computes step = size - overlap with no clamp, so an overlap equal to the size gives a zero step and a ValueError rather than a valid index.",
            },
            {
                "q": "The same file sets min_score=0.35 and returns \"I don't have enough evidence to answer.\" Why is that branch part of the design?",
                "a": "Because without it the best-scoring chunk is always returned, even for an off-topic question. It is the retrieval-side counterpart of a citation check: no evidence, no answer. The threshold is a tunable trade-off between refusing paraphrases and admitting noise, so it belongs on a labelled set rather than in a magic constant.",
            },
            {
                "q": "app/coach/content/projects.py, proj-jolly-mady, says not to claim user counts or accuracy figures unless measured. Why does that note exist in a coaching app?",
                "a": "Because the topic describes a candidate project, and an interviewer will ask 'how accurate is it?'. An invented number is the fastest way to lose credibility. The content therefore names the unmeasured parts - evaluation and scale - as things to state honestly, which is also why the deep entries carry a limitation in the answer rather than a fake metric.",
            },
            {
                "q": "app/coach/evaluation.py lists 'embedding', 'chunk', 'retriev', 'citation' and 'ground' as practical markers. What does that tell you about what the rubric rewards?",
                "a": "That naming the mechanism earns practical-knowledge credit: not just 'I used RAG' but what was embedded, how it was chunked, how it was retrieved and how grounding was checked. The markers are a proxy, not proof - a wrong answer can contain all of them - which is why the rubric is deterministic first and a judge only refines it.",
            },
            {
                "q": "Where are chunking and RAG evaluation taught in this repo?",
                "a": "app/coach/content/generative_ai.py, topics genai-chunking, genai-embeddings and genai-rag-evaluation, plus the full RAG blueprint for proj-rag-qa in deep_part_bq.py. This drill connects them: chunking is measured with recall/covered@k, and evaluation is split into retrieval and answer quality.",
            },
        ],
        "exercise": (
            "Run the code unchanged, then add (6, 4) and (14, 0) to the loop. Predict the indexed "
            "count before running: overlap 4 at size 6 duplicates more than overlap 2, while size 14 "
            "should still cover everything with fewer chunks. Then add a query whose answer spans two "
            "sentences and explain what breaks."
        ),
        "common_errors": [
            "Reporting a retrieval accuracy number that was never measured.",
            "Raising k to hide a chunking bug.",
            "Comparing chunk sizes on different query sets.",
            "Treating refusal as a failure instead of a designed branch.",
            "Presenting the project as fine-tuning.",
        ],
        "modifications": [
            "Replace the stemmer with exact matching and re-run the table.",
            "Add a metadata filter (only the expenses document) and see when filtering beats ranking.",
            "Swap token overlap for a TF-IDF score and compare the same queries.",
        ],
        "challenge": (
            "Build a 15-question labelled set from your own notes, choose the chunk size, overlap "
            "and k from the table, and write the one-paragraph trade-off you would say in an interview."
        ),
        "interview": [
            {"q": "Walk me through the pipeline of your knowledge assistant.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How did you choose chunk size and top-k?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What happens when retrieval finds nothing?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-powerbi": {
        "depth": "full",
        "intro": (
            "In one sentence: a dashboard is a data model plus measures plus filter context, and "
            "the chart is the last ten percent. This drill models a small hospital star schema in "
            "SQLite, computes an occupancy measure, breaks it with a slicer, and reconciles the "
            "visual against the source."
        ),
        "what": (
            "Two Power BI dashboards: a hospital operations dashboard (admissions, occupancy and "
            "department performance) modelled as a star schema with DAX measures, and a mobile shop "
            "sales dashboard (revenue, product mix and trend) with brand, model and period filters. "
            "Excel is the source, Power Query cleans, the model has one fact table and dimension "
            "tables, and DAX defines the measures."
        ),
        "why": (
            "A visual is only as trustworthy as its grain and its denominator. A measure that "
            "averages percentages can disagree with the ratio of sums; a denominator hardcoded to "
            "two days silently halves when the user slices one day. Interviewers probe the model "
            "and the measure because that is where a dashboard is right or wrong - not in the "
            "colour palette."
        ),
        "where": [
            "Hospital occupancy for capacity planning",
            "Department performance review",
            "Retail brand and model mix",
            "Monthly revenue trend with period filters",
        ],
        "how": [
            "State the fact grain: one row per bed-day, because occupancy is bed-days over capacity.",
            "Clean in Power Query: types, dates, missing keys, duplicate rows.",
            "Split into dimensions (date, department, product, brand) and one fact table with keys.",
            "Create many-to-one relationships from fact to each dimension; filters then flow to the fact.",
            "Write measures as aggregations over the filter context, never as stored per-row percentages.",
            "For a ratio, divide SUM(numerator) by SUM(denominator) so a slicer changes both.",
            "Put one question on each visual and label the units.",
            "Validate the card total against the source query under the same filter before publishing.",
        ],
        "tradeoffs": [
            "Star schema vs one flat table: cleaner filters and faster reads vs a beginner-friendly but redundant sheet.",
            "Measure vs calculated column: measures respect the slicer and cost at query time; columns are computed per row and filtered like data.",
            "Precomputed percentage vs DAX ratio: the column is fast but wrong under slicing; the measure is correct but does more work.",
            "Average of ratios vs ratio of sums: the average treats each department equally; the ratio weights by beds and days.",
            "Many visuals vs one decision per page: dashboards are read under time pressure.",
            "Rounded visual vs exact reconciliation: a rounded percentage can fail to add back to the source.",
        ],
        "architecture": [
            "source: Excel workbooks -> Power Query (types, cleaning, keys)",
            "model: fact_bed_days -> dim_date, dim_dept (many-to-one)",
            "measures: DAX over the filter context (SUM, DISTINCTCOUNT, DIVIDE)",
            "presentation: visuals plus slicers, one question each",
            "validation: source total vs measure total under the same filter",
        ],
        "worked_example": (
            "In the runnable code Cardiology is 12 bed-days over 8 beds x 2 days = 75.0%, "
            "Orthopaedics is 8 over 12 = 66.7%, and the overall measure is 20/28 = 71.4%. The naive "
            "average of the two department percentages is 70.8% - close, but wrong in principle "
            "because it weights a 6-bed department like an 8-bed one. Slicing to 2026-01-01 and "
            "Cardiology gives 75.0% when the denominator counts the dates in context; a hardcoded "
            "two days gives 37.5%. Same data, half the answer."
        ),
        "skeleton": """import sqlite3

conn = sqlite3.connect(":memory:")
# TODO: dim_dept, dim_date, fact_bed_days
# TODO: insert two departments and two days

MEASURE = '''
SELECT d.name, d.beds, SUM(f.bed_days)
FROM fact_bed_days f JOIN dim_dept d USING (dept_id)
GROUP BY d.dept_id
'''
# TODO: print occupancy with the dates in context
# TODO: print the naive average and the hardcoded-day bug
""",
        "implementation": """import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript('''
CREATE TABLE dim_dept (dept_id TEXT PRIMARY KEY, name TEXT, beds INTEGER);
CREATE TABLE dim_date (date_id TEXT PRIMARY KEY);
CREATE TABLE fact_bed_days (date_id TEXT, dept_id TEXT, patient_id INTEGER, bed_days INTEGER);
INSERT INTO dim_dept VALUES ('cardio', 'Cardiology', 8), ('ortho', 'Orthopaedics', 6);
INSERT INTO dim_date VALUES ('2026-01-01'), ('2026-01-02');
INSERT INTO fact_bed_days VALUES
  ('2026-01-01', 'cardio', 1, 6), ('2026-01-02', 'cardio', 1, 6),
  ('2026-01-01', 'ortho',  2, 3), ('2026-01-02', 'ortho',  2, 5);
''')

BY_DEPT = '''
SELECT d.name, d.beds, SUM(f.bed_days) AS bed_days,
       100.0 * SUM(f.bed_days) / (d.beds * (SELECT COUNT(*) FROM dim_date)) AS occupancy
FROM fact_bed_days f
JOIN dim_dept d USING (dept_id)
GROUP BY d.dept_id
ORDER BY occupancy DESC
'''

print(f"{'dept':<14}{'beds':>5}{'bed_days':>10}{'occupancy':>11}")
rows = conn.execute(BY_DEPT).fetchall()
for name, beds, bed_days, occupancy in rows:
    print(f"{name:<14}{beds:>5}{bed_days:>10}{occupancy:>10.1f}%")

total_bed_days = conn.execute("SELECT SUM(bed_days) FROM fact_bed_days").fetchone()[0]
total_beds = conn.execute("SELECT SUM(beds) FROM dim_dept").fetchone()[0]
days = conn.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0]
overall = 100.0 * total_bed_days / (total_beds * days)
naive = sum(row[3] for row in rows) / len(rows)
print(f"{'ALL':<14}{total_beds:>5}{total_bed_days:>10}{overall:>10.1f}%")
print(f"naive average of dept %: {naive:.1f}%  <- averages ratios, not the right measure")

day = "2026-01-01"
sliced = conn.execute(
    "SELECT SUM(bed_days) FROM fact_bed_days WHERE dept_id = 'cardio' AND date_id = ?", (day,)
).fetchone()[0]
dates = conn.execute("SELECT COUNT(*) FROM dim_date WHERE date_id = ?", (day,)).fetchone()[0]
print(f"slicer {day}, Cardiology:")
print(f"  measure with DISTINCTCOUNT(dates): {100.0 * sliced / (8 * dates):.1f}%")
print(f"  measure with a hardcoded 2 days:    {100.0 * sliced / (8 * 2):.1f}%")

model_total = sum(round(occ / 100 * beds * days) for _, beds, _, occ in rows)
print(f"display check: source {total_bed_days} vs reconstructed {model_total} -> {total_bed_days == model_total}")""",
        "line_notes": [
            "The fact table stores bed-days, not a percentage: a percentage can be recomputed from the grain, but not the other way round.",
            "GROUP BY dept_id while selecting the name is accepted by SQLite; stricter engines want every non-aggregated column grouped.",
            "The measure's denominator uses the date count, so a slicer changes numerator and denominator together.",
            "The naive average of department percentages is a different measure: it answers 'average department', not 'hospital occupancy'.",
            "The hardcoded 2 is the classic bug: correct on the full page, exactly half under a one-day slicer.",
            "The display check can fail on rounding alone, which is why reconciliation uses exact numbers and the visual uses rounded ones.",
        ],
        "expected_output": """dept           beds  bed_days  occupancy
Cardiology        8        12      75.0%
Orthopaedics      6         8      66.7%
ALL              14        20      71.4%
naive average of dept %: 70.8%  <- averages ratios, not the right measure
slicer 2026-01-01, Cardiology:
  measure with DISTINCTCOUNT(dates): 75.0%
  measure with a hardcoded 2 days:    37.5%
display check: source 20 vs reconstructed 20 -> True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The dashboard total does not match the source Excel. Do not touch the visual. First check "
            "the grain: is one fact row one bed-day, or one admission? A duplicated key inflates SUM. "
            "Then check the relationship: a many-to-many link or a filter direction pointing the wrong "
            "way multiplies rows. Then check the measure under the exact slicer the user had: a "
            "hardcoded days constant produces a plausible number on the default page and a wrong one "
            "under a filter (37.5% vs 75.0% above). Finally compare exact totals, not the rounded "
            "card. Fix the earliest wrong stage and re-check every visual that shares the measure."
        ),
        "followups": [
            {
                "q": "Why a star schema instead of one flat Excel table?",
                "a": "The flat table repeats department attributes on every row, so a typo creates two departments and a rename must touch every row. A star schema stores each entity once in a dimension and the events in the fact, which makes filters correct and cheap. The cost is joins - which the engine handles - and more upfront modelling.",
            },
            {
                "q": "Measure or calculated column for occupancy?",
                "a": "Measure. A calculated column computes a percentage per row, and averaging it under a filter gives the average-of-ratios problem. A measure recomputes SUM(bed_days) / (SUM(beds) x dates in context) for whatever the slicer selects. Columns are for row-level attributes; measures are for aggregations.",
            },
            {
                "q": "Why does the slicer change the denominator?",
                "a": "Because the filter context flows from dim_date into the fact table, so both bed-days and the number of days shrink. If the denominator is a constant, only the numerator shrinks and the percentage halves. The measure must derive capacity from the same context: SUM(beds) x DISTINCTCOUNT(dates).",
            },
            {
                "q": "How do you validate a dashboard?",
                "a": "Pick a few filter combinations, run the equivalent SQL against the source, and compare exact totals - not the rounded card. Check row counts as well as sums, because a duplicated fact row can cancel out. Record the check so a later model change can repeat it.",
            },
            {
                "q": "What is the most misleading visual you could make from this data?",
                "a": "A truncated y-axis on a bar chart exaggerates small differences, and a pie with many departments hides the long tail. An occupancy line without a capacity reference line invites a wrong conclusion. The fix is a zero baseline for bars, a reference line for capacity, and the measure definition visible next to the number.",
            },
        ],
        "spoken_answer": (
            "My Power BI work is two dashboards: hospital operations and mobile shop sales. The "
            "hospital one is the deeper story. I modelled it as a star schema - a bed-days fact table "
            "with date and department dimensions - and wrote DAX measures instead of storing "
            "percentages. The measure is SUM(bed-days) divided by SUM(beds) times the dates in "
            "context. In the lesson I show why that matters: Cardiology is 75.0% and Orthopaedics "
            "66.7%, the overall is 71.4%, but the naive average of the two is 70.8% because it "
            "weights a small department like a big one. Slicing to one day while keeping a hardcoded "
            "two-day denominator gives 37.5% instead of 75.0% - the same data, half the answer. That "
            "is the bug an interviewer wants to hear you catch. The second dashboard covers revenue, "
            "product mix and trends with brand, model and period filters. What I have not done is "
            "measure dashboard usage or business impact, so I would not claim it."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_proj_a.py, proj-powerbi, computes occupancy as bed_days / (beds * DAYS) and then rebuilds the source total from the rounded percentage. Why is that reconstruction check useful even though it looks circular?",
                "a": "It proves the displayed numbers, after rounding, still add up to the source - which is exactly what a viewer does when they check a dashboard. If a percentage rounds too far, the check fails and you know the visual is misleading even when the model is right. The example prints match: True for this data, plus a decision line naming the bottleneck department.",
            },
            {
                "q": "app/coach/content/sql.py, sql-normalization, says a star schema in Power BI is deliberate denormalisation. How do you reconcile that with 'normalize your data'?",
                "a": "Operational databases normalise to protect integrity on writes; analytics models denormalise dimensions for read speed and simple filters. The star schema is controlled redundancy: one dimension row per department, repeated keys in the fact. The mistake is neither normalising nor denormalising - it is not knowing which workload you are serving.",
            },
            {
                "q": "app/coach/content/data_science.py, ds-visualization, says to design for the decision the viewer must make, not decoration. What decision does the occupancy visual support?",
                "a": "Whether to add a bed or staff to a department. That decision needs occupancy compared against capacity, sorted, with the active day filter visible - not a rainbow of charts. The bottleneck line in the mentor example states the decision in words, which is the test of whether the visual did its job.",
            },
            {
                "q": "Why is GROUP BY dept_id the right grain for the department table, and what would grouping by date add?",
                "a": "Grouping by department answers 'which department is full overall'; grouping by date and department answers 'when does it peak'. Both are valid measures with different filter context. The mistake is grouping by a column that is not in the visual and then wondering why the totals differ.",
            },
            {
                "q": "How would EDA change what you put on the dashboard?",
                "a": "EDA finds missing keys, duplicated dates and outliers before they reach DAX. If a department has no rows on a day, an inner join silently drops the day from the denominator; if a patient is discharged twice, bed-days inflate. Cleaning decisions made in EDA are part of the dashboard's correctness, not a separate notebook.",
            },
        ],
        "exercise": (
            "Run the code, then add a third department with 4 beds and one row. Predict the overall "
            "occupancy and the naive average before running, and explain which one moved more. Then "
            "replace the hardcoded 2 with a count query and confirm the slicer output."
        ),
        "common_errors": [
            "Saying Power BI is just charts.",
            "Confusing a calculated column with a measure.",
            "Averaging a percentage column instead of dividing sums.",
            "A hardcoded denominator that breaks under a slicer.",
            "Publishing without reconciling against the source.",
        ],
        "modifications": [
            "Add dim_product and a mobile shop fact table, then re-run the same ratio-of-sums pattern.",
            "Add a second date and show how the overall occupancy changes.",
            "Write the DAX equivalent: DIVIDE(SUM(fact[bed_days]), SUM(dim_dept[beds]) * DISTINCTCOUNT(dim_date[date_id])).",
        ],
        "challenge": (
            "Design one page for the hospital director: three visuals, one measure each, and a written "
            "statement of the decision each visual supports. Defend why you excluded everything else."
        ),
        "interview": [
            {"q": "Explain your data model and one DAX measure.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How did you validate the dashboard numbers?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between a measure and a calculated column?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-data-analysis": {
        "depth": "full",
        "intro": (
            "In one sentence: an analysis is a question, a baseline, a metric that matches the cost "
            "of being wrong, and an honest limitation - 'I did EDA' is none of those. This drill runs "
            "a small churn-like evaluation with runnable code and shows why the best accuracy can "
            "be the worst choice."
        ),
        "what": (
            "Cleaning, feature preparation and classical model evaluation on tabular data, reported "
            "in notebooks. The defensible unit is one dataset, one question, one cleaning decision, "
            "one model compared with a baseline, one metric with a reason, and one stated limitation."
        ),
        "why": (
            "An interviewer cannot verify 'I explored the data', but they can probe a decision: why "
            "these rows were dropped, why this metric, what the baseline scored. On imbalanced data "
            "accuracy rewards the majority class, so a model with zero recall can look better than "
            "a real one. A baseline and a cost-aware metric turn an opinion into an argument."
        ),
        "where": [
            "Churn and conversion prediction",
            "Price prediction with a skewed target",
            "An EDA that changed the modelling decision",
            "Public-dataset exercises reported in a notebook",
        ],
        "how": [
            "State the question and the unit of a row.",
            "Profile: shape, types, missing values, duplicates, target rate.",
            "Make one cleaning decision at a time and record why.",
            "Split train/test before fitting any transformation.",
            "Fit a simple baseline first (majority class or mean).",
            "Choose the metric from the cost of each error type.",
            "Compare the model at several thresholds, not one default.",
            "Report the limitation: sample, leakage, unmeasured cost.",
        ],
        "tradeoffs": [
            "Accuracy vs recall: accuracy hides imbalance; recall is bought with false positives.",
            "Default threshold vs tuned threshold: 0.5 is a convention, not a decision.",
            "Drop vs impute missing values: dropping loses rows and can bias; imputing invents data.",
            "More features vs interpretability: each feature needs a reason and a leakage check.",
            "Cross-validation vs one split: more reliable, more compute.",
            "F1 vs a cost model: F1 weighs false positives and negatives equally; a cost model does not.",
        ],
        "architecture": [
            "question -> data profile -> recorded cleaning decisions -> train/test split",
            "baseline -> model -> threshold sweep -> metric plus cost",
            "report: metric table, chosen threshold, limitation",
        ],
        "worked_example": (
            "Twenty rows, four positives. At threshold 0.30 recall is 1.00 but precision 0.33 and "
            "accuracy 0.60; at 0.80 accuracy 0.85 and precision 0.67 but recall 0.50. The "
            "all-negative baseline scores 0.80 accuracy with zero recall - better accuracy than the "
            "0.50 threshold model. With a missed churner costing 500 and a wasted retention call "
            "costing 20, the expected costs are 160, 600 and 1020, so 0.30 wins despite the worst "
            "accuracy. The metric follows the cost, not the other way round."
        ),
        "skeleton": """ROWS = [(0.90, 1), (0.40, 1), (0.70, 0), (0.20, 0)]

def metrics(threshold):
    # TODO: tp, fp, fn, tn; accuracy, precision, recall, f1
    ...

for threshold in (0.30, 0.50, 0.80):
    print(threshold, metrics(threshold))

# TODO: print the majority baseline
# TODO: assume a cost per error type and pick a threshold
""",
        "implementation": """ROWS = [
    (0.90, 1), (0.80, 1), (0.60, 1), (0.40, 1),
    (0.70, 0), (0.65, 0), (0.55, 0), (0.50, 0), (0.45, 0), (0.35, 0),
    (0.30, 0), (0.25, 0), (0.20, 0), (0.15, 0), (0.10, 0), (0.05, 0),
    (0.02, 0), (0.01, 0), (0.00, 0), (0.95, 0),
]
POSITIVES = sum(label for _, label in ROWS)
COST_FN, COST_FP = 500, 20  # assume: a missed churner costs 25 wasted calls


def metrics(threshold):
    tp = sum(1 for score, label in ROWS if score >= threshold and label)
    fp = sum(1 for score, label in ROWS if score >= threshold and not label)
    fn = sum(1 for score, label in ROWS if score < threshold and label)
    tn = len(ROWS) - tp - fp - fn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    accuracy = (tp + tn) / len(ROWS)
    cost = fn * COST_FN + fp * COST_FP
    return tp, fp, fn, tn, accuracy, precision, recall, f1, cost


print(f"rows={len(ROWS)} positives={POSITIVES} ({POSITIVES / len(ROWS):.0%})")
print(f"{'threshold':<10}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'acc':>7}{'prec':>7}{'rec':>7}{'f1':>7}")
results = {}
for threshold in (0.30, 0.50, 0.80):
    results[threshold] = metrics(threshold)
    tp, fp, fn, tn, acc, prec, rec, f1, _ = results[threshold]
    print(f"{threshold:<10.2f}{tp:>4}{fp:>4}{fn:>4}{tn:>4}{acc:>7.2f}{prec:>7.2f}{rec:>7.2f}{f1:>7.2f}")

baseline_acc = 1 - POSITIVES / len(ROWS)
print(f"majority baseline: acc={baseline_acc:.2f} recall=0.00  <- higher accuracy than 0.50!")
print(f"assume: missed churner = {COST_FN}, wasted retention call = {COST_FP}")
for threshold, result in results.items():
    print(f"expected cost at {threshold:.2f}: {result[-1]}")
best = min(results, key=lambda t: results[t][-1])
print(f"choice: {best:.2f} (lowest cost), even though 0.80 has the best accuracy")""",
        "line_notes": [
            "The positive rate is printed first: with 20% positives, accuracy already has an 80% free baseline.",
            "The threshold is a decision variable, not a property of the model.",
            "The cost is an assumption, printed so it can be challenged; the metric follows from it.",
            "F1 ties at 0.30 and 0.50 here, which is why F1 alone would not decide.",
            "The 0.95 row is labelled negative: a hard case or a label error, and both are worth inspecting.",
            "The choice line names the accuracy paradox explicitly instead of hiding it.",
        ],
        "expected_output": """rows=20 positives=4 (20%)
threshold   TP  FP  FN  TN    acc   prec    rec     f1
0.30         4   8   0   8   0.60   0.33   1.00   0.50
0.50         3   5   1  11   0.70   0.38   0.75   0.50
0.80         2   1   2  15   0.85   0.67   0.50   0.57
majority baseline: acc=0.80 recall=0.00  <- higher accuracy than 0.50!
assume: missed churner = 500, wasted retention call = 20
expected cost at 0.30: 160
expected cost at 0.50: 600
expected cost at 0.80: 1020
choice: 0.30 (lowest cost), even though 0.80 has the best accuracy""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A teammate reports 95% accuracy and says the churn model works. Ask three questions: "
            "what is the positive rate, what does the majority baseline score, and what is recall at "
            "the chosen threshold? If the baseline is 95%, the model adds nothing. Then check leakage: "
            "was scaling or imputation fitted before the split? Was a post-churn field such as "
            "'cancellation reason' used as a feature? Finally re-check the label definition - a "
            "churner who returned is not a churner. Fix the data and the evaluation before tuning "
            "anything."
        ),
        "followups": [
            {
                "q": "Why not just report accuracy?",
                "a": "Because on imbalanced data the majority class dominates it. Here the all-negative baseline scores 0.80, higher than the 0.30-threshold model at 0.60, yet the baseline never finds a churner. Accuracy answers 'how often right', not 'how often useful'.",
            },
            {
                "q": "Why is F1 not the final answer either?",
                "a": "F1 assumes precision and recall matter equally and it ignores true negatives. When a missed churner costs 25 times a wasted call, equal weighting is wrong - the cost model is the honest objective. F1 is a good sanity check, not a decision rule.",
            },
            {
                "q": "What would you check before trusting the 0.95 score row?",
                "a": "Whether it is a label error or a genuinely hard negative, and whether the same row appears in training. A suspicious score deserves inspection, not deletion: if it is hard, keep it and explain; if it is mislabelled, fix the label and re-run.",
            },
            {
                "q": "How do you choose between dropping and imputing missing values?",
                "a": "Count them, check whether missingness correlates with the target, and consider why they are missing. Dropping is honest when they are few and random; imputing with the median plus a missing-indicator is better when the fact of missingness carries signal. Never impute with the target.",
            },
            {
                "q": "What is the limitation you would state in the interview?",
                "a": "The dataset is small and public, the cost numbers are assumptions, there is no temporal split, and nothing was deployed. I would say which number I trust (the ranking of thresholds) and which I do not (the absolute cost).",
            },
        ],
        "spoken_answer": (
            "I treat a data-analysis project as an argument, not a notebook tour. I start with the "
            "question and the unit of a row, profile the data, and record each cleaning decision with "
            "a reason. Then I split before transforming anything, fit a baseline, and choose the "
            "metric from the cost of the two error types. In the lesson the dataset is imbalanced - "
            "four positives in twenty rows - so the all-negative baseline already scores 0.80 "
            "accuracy with zero recall. Raising the threshold to 0.80 gives the best accuracy and "
            "the best precision, but cuts recall to 0.50. With a missed churner costing five hundred "
            "and a wasted call costing twenty, the expected cost picks 0.30, the threshold with the "
            "worst accuracy. That is the answer I would give: the metric follows the decision, and "
            "the limitation is that the costs are assumptions and the sample is small."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_proj_a.py, proj-data-analysis, prints the mean and median and then concludes 'impute the missing price with the median, not the mean'. Why does the skew check justify that?",
                "a": "Because the max price is several times the median, so the mean is pulled up by one large value; imputing the mean would invent expensive houses for missing rows. The median is robust to that skew. The code computes the max/median ratio precisely to make the skew visible instead of asserting it.",
            },
            {
                "q": "app/coach/content/data_science.py, ds-data-cleaning: what would you record so a notebook's cleaning is reproducible?",
                "a": "Each decision as a row: what was dropped or changed, how many rows, and why - duplicates, impossible values, missing target. A reader must be able to re-run the same decision. A notebook that silently drops rows is not reproducible even when the final chart looks right.",
            },
            {
                "q": "app/coach/content/data_science.py, ds-feature-engineering, warns about fitting preprocessing before the split. What does that do to the reported metric?",
                "a": "It leaks validation information into training - the scaler or imputer has seen the test distribution - so the score is optimistic and collapses in production. The fix is a pipeline fitted on train only. The interview answer is to name the leak, not just the library call.",
            },
            {
                "q": "app/coach/content/machine_learning.py, ml-evaluation-metrics: why compare at several thresholds instead of the default 0.5?",
                "a": "0.5 is a convention, not a property of the problem. The sweep shows the whole trade-off curve and the cost model picks a point on it. It also shows whether the model ranks at all: if no threshold gives a decent precision-recall combination, tuning the threshold is wasted.",
            },
            {
                "q": "app/coach/content/data_science.py, ds-eda: what EDA finding would change the modelling decision in this lesson?",
                "a": "The 0.95 negative. If many high scores are negative, the features or labels are wrong - a data problem, not a threshold problem. EDA that only plots distributions misses it; looking at errors by score band finds it.",
            },
        ],
        "exercise": (
            "Run the code, then change COST_FN to 100 and predict the best threshold before running. "
            "Then add one row with score 0.55 and label 1 and explain how precision at 0.50 changes."
        ),
        "common_errors": [
            "Reporting accuracy on an imbalanced dataset.",
            "Comparing a model to nothing instead of a baseline.",
            "Describing a tutorial as original work.",
            "Tuning the threshold before checking the labels.",
            "Explaining preprocessing as 'standard stuff'.",
        ],
        "modifications": [
            "Add a cost for true negatives and see whether 0.80 becomes competitive under a screening budget.",
            "Replace the cost model with F1 and print where the choice differs.",
            "Add a missing score and decide drop vs impute in code.",
        ],
        "challenge": (
            "Take one public dataset and write the one-page analysis: question, baseline, metric, "
            "result, limitation. Then defend why a different metric would change the conclusion."
        ),
        "interview": [
            {"q": "Walk me through one analysis end to end.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why this metric and not accuracy?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is a limitation of your result?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-voice-assistant": {
        "depth": "full",
        "intro": (
            "In one sentence: a voice assistant is four stages with a latency budget, and the "
            "interview is about where the milliseconds go, not about the model names. This drill "
            "simulates a turn pipeline, computes p50/p95, and shows why you optimise the largest "
            "stage first and how barge-in changes the experience."
        ),
        "what": (
            "Speech in, language reasoning, speech out: VAD detects speech, ASR transcribes "
            "(ideally incrementally), the LLM decides and generates, TTS synthesises. Streaming and "
            "cancellation are part of the architecture, and barge-in cancels TTS when the user "
            "starts speaking."
        ),
        "why": (
            "Users judge the assistant by the slowest visible stage and by whether they can "
            "interrupt. Offline transcript quality does not predict real-time quality: a perfect "
            "transcript that arrives after two seconds is a bad assistant. Per-stage measurement "
            "turns 'it feels slow' into 'LLM first token is 450 ms and the p95 total is 1330 ms'."
        ),
        "where": [
            "Voice support lines",
            "Accessibility interfaces",
            "Hands-free device control",
            "Spoken tutoring and language practice",
        ],
        "how": [
            "VAD segments the stream; set a threshold with hangover so a pause does not cut the utterance.",
            "ASR emits partial transcripts; the LLM can start on a stable prefix.",
            "The LLM streams tokens; TTS starts on the first sentence, not the full answer.",
            "TTS streams audio chunks; first-audio latency is the metric, not total synthesis.",
            "Measure each stage and the end-to-end total; report p50 and p95, not just the mean.",
            "Handle errors per stage: re-ask on low ASR confidence, fall back to text if TTS fails.",
            "Barge-in: detect user speech during playback and cancel the remaining TTS.",
        ],
        "tradeoffs": [
            "Early LLM start vs a wrong partial transcript: faster, but it may answer a misheard prefix.",
            "Bigger model vs latency: quality up, first token later.",
            "Streaming TTS vs natural prosody: chunks are fast but can sound choppy.",
            "Aggressive VAD vs false cuts: lower latency, more truncated utterances.",
            "Barge-in vs accidental interruption: responsive, but noise can cancel a good answer.",
            "Optimising the mean vs the p95: the tail is what users remember.",
        ],
        "architecture": [
            "audio in -> VAD -> ASR (partials) -> LLM (streamed) -> TTS (streamed) -> audio out",
            "cancellation path: user speech during playback -> stop TTS and generation",
            "measurement: timestamps per stage -> p50/p95 and stage shares",
        ],
        "worked_example": (
            "Five turns total 1070, 900, 1200, 970 and 1330 ms against a 1000 ms budget, so three "
            "of five are over. p50 is 1070 and p95 is 1330. Stage totals are VAD 580 (11%), ASR "
            "1500 (27%), LLM 2360 (43%) and TTS 1030 (19%). A 40% cut in the LLM brings four of "
            "five turns under budget; the same cut in VAD brings only two of five, because it is "
            "the smallest stage. On turn 3, barge-in after 80 ms of a 220 ms TTS saves 140 ms."
        ),
        "skeleton": """TURNS = [{"id": "t1", "vad": 120, "asr": 300, "llm": 450, "tts": 200}]
BUDGET = 1000

def total(turn):
    # TODO: sum the stages
    ...

def percentile(values, p):
    # TODO: nearest-rank
    ...

# TODO: print the table, p50/p95, stage shares
# TODO: show a 40% cut per stage
# TODO: show barge-in savings
""",
        "implementation": """import math

TURNS = [
    {"id": "t1", "vad": 120, "asr": 300, "llm": 450, "tts": 200},
    {"id": "t2", "vad": 100, "asr": 240, "llm": 380, "tts": 180},
    {"id": "t3", "vad": 140, "asr": 320, "llm": 520, "tts": 220},
    {"id": "t4", "vad": 90, "asr": 280, "llm": 410, "tts": 190},
    {"id": "t5", "vad": 130, "asr": 360, "llm": 600, "tts": 240},
]
STAGES = ("vad", "asr", "llm", "tts")
BUDGET = 1000  # ms to first audio


def total(turn):
    return sum(turn[stage] for stage in STAGES)


def percentile(values, p):
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


print(f"{'turn':<5}{'vad':>5}{'asr':>5}{'llm':>5}{'tts':>5}{'total':>7}  budget")
for turn in TURNS:
    verdict = "ok" if total(turn) <= BUDGET else f"OVER +{total(turn) - BUDGET}"
    print(f"{turn['id']:<5}{turn['vad']:>5}{turn['asr']:>5}{turn['llm']:>5}{turn['tts']:>5}{total(turn):>7}  {verdict}")

totals = [total(turn) for turn in TURNS]
print(f"end-to-end p50={percentile(totals, 50)} ms p95={percentile(totals, 95)} ms (nearest-rank)")

stage_totals = {stage: sum(turn[stage] for turn in TURNS) for stage in STAGES}
grand = sum(stage_totals.values())
print("stage totals:", " ".join(f"{s}={stage_totals[s]} ({100 * stage_totals[s] / grand:.0f}%)" for s in STAGES))

biggest = max(STAGES, key=stage_totals.get)
cut = 0.4
counts = {stage: sum(total(turn) - cut * turn[stage] <= BUDGET for turn in TURNS) for stage in STAGES}
print("a 40% cut by stage ->", " ".join(f"{s}:{counts[s]}/{len(TURNS)} under" for s in STAGES))
print(f"fix first: {biggest} (largest total), not the smallest stage")

barge = next(turn for turn in TURNS if turn["id"] == "t3")
played = 80
print(f"barge-in {barge['id']}: tts cancelled after {played} ms, saved {barge['tts'] - played} ms")""",
        "line_notes": [
            "Stage times are additive only because this is a sequential first-audio path; real streaming overlaps them.",
            "p95 with five values is just the maximum - say that instead of pretending it is robust.",
            "Nearest-rank is one percentile definition; the method matters as much as the number.",
            "The 40% cut per stage compares like with like: same relative effort, different payoff.",
            "Barge-in is a cancellation path, so its saving is audio that was not played, not a speedup.",
            "The 1000 ms budget is an assumption for conversational feel, not a universal law.",
        ],
        "expected_output": """turn   vad  asr  llm  tts  total  budget
t1     120  300  450  200   1070  OVER +70
t2     100  240  380  180    900  ok
t3     140  320  520  220   1200  OVER +200
t4      90  280  410  190    970  ok
t5     130  360  600  240   1330  OVER +330
end-to-end p50=1070 ms p95=1330 ms (nearest-rank)
stage totals: vad=580 (11%) asr=1500 (27%) llm=2360 (43%) tts=1030 (19%)
a 40% cut by stage -> vad:2/5 under asr:3/5 under llm:4/5 under tts:3/5 under
fix first: llm (largest total), not the smallest stage
barge-in t3: tts cancelled after 80 ms, saved 140 ms""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user says the assistant 'takes forever'. Do not optimise yet: log the timestamp of "
            "speech start, VAD end, first ASR partial, first LLM token, first TTS audio and audio end "
            "for one turn. If VAD-to-ASR is large, the endpointing hangover is too long; if LLM first "
            "token is large, it is prompt length or model choice; if TTS first audio is large, "
            "synthesis is not streaming. If the total is fine but it feels slow, check barge-in: an "
            "assistant that ignores interruption feels slower than it is. Optimise the stage with the "
            "largest share, then re-measure the same turn."
        ),
        "followups": [
            {
                "q": "Why optimise the LLM before VAD when both are slow?",
                "a": "Because the total is the sum, so a 40% cut of 2360 ms saves much more than 40% of 580 ms. The simulation shows four of five turns under budget after the LLM cut versus two of five after the VAD cut. Optimise by contribution, not by annoyance.",
            },
            {
                "q": "What does barge-in actually require?",
                "a": "Continuous VAD during playback, a cancellation token that stops TTS and the LLM, and a state machine that discards the rest of the answer. The saving above is just the unplayed audio; the experience gain is that the user does not have to wait.",
            },
            {
                "q": "Why separate word error rate from end-to-end latency?",
                "a": "They fail independently. A low WER with high latency is unusable in conversation; a fast answer built on a wrong transcript is worse. Measure ASR quality on labelled audio and latency on the same turns, then decide which to fix.",
            },
            {
                "q": "How would you make the assistant robust to noise?",
                "a": "Improve VAD with noise-robust features and hangover, use ASR confidence to re-ask, and keep a text fallback. Evaluate on noisy samples, not only clean studio audio - the failure is distribution shift.",
            },
            {
                "q": "What is the p95 telling you with only five turns?",
                "a": "Nothing statistically: it equals the maximum. It is still useful as a worst-case trace, but I would say so instead of quoting it as a percentile. With more turns it becomes the tail metric that matters for user perception.",
            },
        ],
        "spoken_answer": (
            "A voice assistant is a pipeline: VAD, ASR, the LLM and TTS, with a latency budget to "
            "first audio. I measure each stage separately because the sum hides which one is slow. "
            "In the lesson, five turns against a one-second budget give a p50 of 1070 and a p95 of "
            "1330 milliseconds, and the LLM is 43% of the total stage time. A 40% cut in the LLM puts "
            "four of five turns under budget, while the same cut in VAD puts only two - so you "
            "optimise by contribution, not by which stage annoys you. Streaming matters twice: ASR "
            "partials let the LLM start early, and TTS chunks let audio start before the answer is "
            "finished. Barge-in is a cancellation path: when the user speaks, you stop TTS and "
            "generation, which saves the unplayed audio and, more importantly, the wait. I also keep "
            "WER and end-to-end latency separate, because a good transcript does not make a good "
            "assistant."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_proj_b.py, proj-voice-assistant, runs vad -> asr -> route -> tts as separate functions. Why is that decomposition the main lesson?",
                "a": "Because each stage has its own failure and its own latency: VAD can cut speech, ASR can mishear, route can pick the wrong action, TTS can be slow. Separate functions let you test and measure each one; a single 'assistant' function hides where the time and the errors go.",
            },
            {
                "q": "app/coach/content/extended.py, proj-voice-assistant, traces VAD 120 ms, ASR partial 300 ms, LLM first token 450 ms and TTS first audio 200 ms. Why is first token/audio the number to track?",
                "a": "Because the user starts hearing the answer at first audio, not at the end of synthesis. Streaming lets later stages overlap with playback, so perceived latency is the sum to first audio. Final duration matters for completeness, not for responsiveness.",
            },
            {
                "q": "app/coach/content/extended.py, speech-vad: why does VAD need hangover and a minimum speech duration instead of a raw frame threshold?",
                "a": "A raw threshold chops on every pause and on noise spikes, producing fragments that ASR transcribes badly. Hangover keeps the segment open through short pauses; a minimum duration drops clicks. The threshold is the knob, but the smoothing is what makes it usable.",
            },
            {
                "q": "app/coach/content/extended.py, speech-asr, says word error rate hides the errors that matter. Which ones, for this assistant?",
                "a": "Names, numbers and negation. 'Book room 2' vs 'Book room 12', or 'do not cancel' vs 'cancel', change the action while barely moving WER. For a voice assistant, intent-critical entities deserve their own evaluation slice.",
            },
            {
                "q": "app/coach/content/extended.py, speech-tts: why does it care about first-audio latency and text normalisation?",
                "a": "First audio is when the user hears anything, so it dominates perceived speed; normalising numbers, units and abbreviations prevents '1200 INR' being read badly or skipped. Both are product bugs more than model bugs, which is why they belong in the pipeline design.",
            },
        ],
        "exercise": (
            "Run the code, then change BUDGET to 900 and list which turns fail and which stage you "
            "would fix first. Then add a turn with ASR 800 ms and explain why the LLM is still the "
            "first fix if you can cut only one stage by 40%."
        ),
        "common_errors": [
            "A good transcript means a good assistant.",
            "Optimising the mean and ignoring the tail.",
            "Measuring the whole turn instead of per stage.",
            "Forgetting that barge-in cancels work.",
            "Reporting offline quality as real-time quality.",
        ],
        "modifications": [
            "Add a streaming overlap: let the LLM start after 60% of ASR, and compute the saved time.",
            "Add an ASR failure branch that re-asks and count the extra turn's latency.",
            "Report the median stage share and see which stage moves.",
        ],
        "challenge": (
            "Instrument a real voice loop (or a recorded one) with five timestamps per turn, compute "
            "p50/p95 per stage, and write the one-paragraph latency budget you would defend."
        ),
        "interview": [
            {"q": "Where would you cut latency first?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a voice assistant?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle barge-in?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-ai-data-analyst": {
        "depth": "full",
        "intro": (
            "In one sentence: an AI data analyst is a SQL generator wrapped in a safety gate, a "
            "chart chooser and an honest narrator - and the gate is the part that must not fail. "
            "This drill builds the full path in SQLite: generate, validate, execute with a limit, "
            "chart, summarise, and refuse or clarify."
        ),
        "what": (
            "Natural language to SQL over a known schema, with a read-only execution gate (single "
            "SELECT, allowlisted tables, row limit), chart selection, and a plain-language summary. "
            "Ambiguity is handled by asking, correctness by validating, and trust by showing the SQL "
            "and the rows."
        ),
        "why": (
            "A fluent chart over a destructive or wrong query is worse than no answer. The model "
            "does not know the schema by magic - it must be given it - and a chart makes a wrong "
            "number look authoritative. The gate is cheap, deterministic and testable, so it belongs "
            "outside the model."
        ),
        "where": [
            "BI copilots",
            "Ad-hoc analytics for non-SQL users",
            "Internal data questions",
            "Teaching SQL by example"
        ],
        "how": [
            "Describe the schema, the grain and a few example rows in the prompt.",
            "Ask for one SELECT and nothing else; return a clarification when the question is ambiguous.",
            "Validate: single statement, starts with SELECT, no write keywords, only allowlisted tables.",
            "Execute with a row limit and a timeout on a read-only connection.",
            "Choose the chart from the result shape: category+measure -> bar, time+measure -> line, scalar -> number.",
            "Summarise the finding, not the SQL; show the SQL and rows next to it.",
            "Log the question, the SQL and the result for review.",
        ],
        "tradeoffs": [
            "Model-generated SQL vs a constrained DSL: free-form is flexible but harder to gate.",
            "Keyword blacklist vs table allowlist: the blacklist misses obfuscation; the allowlist fails closed.",
            "Showing the SQL vs only the chart: more trust, more cognitive load.",
            "Asking a clarifying question vs guessing: slower, but a wrong guess is worse.",
            "Row limit vs complete results: protects the database, can hide the tail.",
            "Caching results vs freshness: speed vs stale numbers.",
        ],
        "architecture": [
            "question -> schema context -> SQL generator -> validator -> read-only execution -> rows",
            "rows -> shape-based chart + summary -> answer with SQL visible",
            "audit log: question, SQL, guard verdict, row count, latency",
        ],
        "worked_example": (
            "'revenue by region' generates GROUP BY SQL, passes the gate, executes to west 300, "
            "south 250, north 120, gets a bar chart and a summary naming west. 'how many orders' "
            "returns one row and a table, not a chart. 'drop the orders table' is rejected before "
            "execution. 'sales' is not understood, so the system asks instead of guessing. Three "
            "adversarial queries are also rejected: stacked statements, sqlite_master, and a CTE "
            "that hides a DELETE."
        ),
        "skeleton": """import re
import sqlite3

SCHEMA = "..."
ALLOWED = {"orders"}

def generate(question):
    # TODO: rules or a model prompt; return None when ambiguous
    ...

def validate(sql):
    # TODO: single SELECT, allowlisted tables, no writes, add LIMIT
    ...

# TODO: execute, choose a chart, summarise
""",
        "implementation": r"""import re
import sqlite3

SCHEMA = '''
CREATE TABLE orders (id INTEGER PRIMARY KEY, region TEXT, amount REAL, status TEXT, created_at TEXT);
INSERT INTO orders VALUES
  (1, 'north', 120.0, 'paid',     '2026-01-05'),
  (2, 'north',  80.0, 'refunded', '2026-01-06'),
  (3, 'south', 200.0, 'paid',     '2026-01-07'),
  (4, 'south',  50.0, 'paid',     '2026-02-01'),
  (5, 'west',  300.0, 'paid',     '2026-02-03');
'''

ALLOWED = {"orders"}
BLOCKED = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|pragma|vacuum)\b", re.I)

conn = sqlite3.connect(":memory:")
conn.executescript(SCHEMA)


def generate(question):
    q = question.lower()
    if "revenue" in q and "region" in q:
        return ("SELECT region, SUM(amount) AS revenue FROM orders "
                "WHERE status = 'paid' GROUP BY region ORDER BY revenue DESC")
    if "how many" in q and "order" in q:
        return "SELECT COUNT(*) AS orders FROM orders"
    if "drop" in q:
        return "DROP TABLE orders"
    return None


def validate(sql):
    if not sql:
        return False, "not understood - ask a clarifying question", None
    query = sql.strip().rstrip(";")
    if ";" in query:
        return False, "reject: multiple statements", None
    if not query.upper().startswith("SELECT"):
        return False, "reject: read-only SELECT only", None
    if BLOCKED.search(query):
        return False, "reject: write keyword", None
    tables = {name.lower() for pair in re.findall(r"\bfrom\s+(\w+)|\bjoin\s+(\w+)", query, re.I)
              for name in pair if name}
    if not tables <= ALLOWED:
        return False, f"reject: table not allowed {sorted(tables - ALLOWED)}", None
    if " limit " not in query.lower():
        query += " LIMIT 100"
    return True, "ok", query


def chart(rows):
    if len(rows[0]) == 2 and isinstance(rows[0][0], str):
        return "bar (category + measure)"
    return "table"


for question in ["revenue by region", "how many orders", "drop the orders table", "sales"]:
    sql = generate(question)
    ok, reason, safe = validate(sql)
    print(f"Q: {question}")
    print(f"  guard: {reason}")
    if not ok:
        print("  not executed; shown to the user")
        continue
    rows = conn.execute(safe).fetchall()
    print(f"  SQL: {safe}")
    print(f"  rows: {rows}")
    print(f"  chart: {chart(rows)}")
    if len(rows) == 1:
        summary = f"one row: {rows[0][0]}"
    else:
        top = rows[0]
        summary = f"{top[0]} is highest at {top[1]}; {len(rows)} groups returned"
    print(f"  summary: {summary}")

print("adversarial SQL, validated directly:")
for sneaky in ["SELECT * FROM orders; DROP TABLE orders",
               "SELECT * FROM sqlite_master",
               "WITH x AS (DELETE FROM orders RETURNING *) SELECT * FROM x"]:
    print(f"  {sneaky!r} -> {validate(sneaky)[1]}")""",
        "line_notes": [
            "The guard runs before execute, and the caller never executes when it returns False.",
            "The allowlist is checked on FROM/JOIN names, not on the whole string.",
            "A keyword blacklist alone would miss a CTE that hides a DELETE - the SELECT check catches it first.",
            "The LIMIT is added by the gate, not trusted from the model.",
            "The chart is chosen from the shape of the result, not from the wording of the question.",
            "The summary states a finding; the SQL and rows stay visible so it can be checked.",
        ],
        "expected_output": """Q: revenue by region
  guard: ok
  SQL: SELECT region, SUM(amount) AS revenue FROM orders WHERE status = 'paid' GROUP BY region ORDER BY revenue DESC LIMIT 100
  rows: [('west', 300.0), ('south', 250.0), ('north', 120.0)]
  chart: bar (category + measure)
  summary: west is highest at 300.0; 3 groups returned
Q: how many orders
  guard: ok
  SQL: SELECT COUNT(*) AS orders FROM orders LIMIT 100
  rows: [(5,)]
  chart: table
  summary: one row: 5
Q: drop the orders table
  guard: reject: read-only SELECT only
  not executed; shown to the user
Q: sales
  guard: not understood - ask a clarifying question
  not executed; shown to the user
adversarial SQL, validated directly:
  'SELECT * FROM orders; DROP TABLE orders' -> reject: multiple statements
  'SELECT * FROM sqlite_master' -> reject: table not allowed ['sqlite_master']
  'WITH x AS (DELETE FROM orders RETURNING *) SELECT * FROM x' -> reject: read-only SELECT only""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user says the analyst 'lies'. Reproduce with the exact question, then print the "
            "generated SQL, the guard verdict, the rows and the summary - in that order. If the SQL "
            "is wrong, the bug is the schema context or the generator; if the guard passed something "
            "bad, the bug is the gate (add the case to the adversarial list); if the rows are right "
            "but the summary is wrong, the bug is the narration. Never fix a wrong number by changing "
            "the chart. In the lesson 'sales' is ambiguous and must ask, while the CTE with DELETE is "
            "rejected because it does not start with SELECT - two different defences."
        ),
        "followups": [
            {
                "q": "Why is an allowlist better than a blacklist?",
                "a": "A blacklist has to anticipate every dangerous construct - stacked statements, CTEs, functions, pragma - and fails open on the one it missed. An allowlist of tables plus a single-SELECT rule fails closed: anything not explicitly permitted is rejected. The adversarial lines show both layers.",
            },
            {
                "q": "Why show the SQL if the user cannot read it?",
                "a": "Because trust is the product and the SQL is the audit trail: a colleague or a log can check it even if the asker cannot. It also makes debugging possible and keeps the model honest - an unshowable query is a red flag.",
            },
            {
                "q": "How do you handle ambiguity?",
                "a": "Ask one clarifying question with the plausible interpretations: 'Do you mean revenue by region, or order count?' Guessing produces a confident wrong answer; asking costs one turn. In the code, generate() returns None instead of a default query.",
            },
            {
                "q": "What is the chart-selection rule here, and its limit?",
                "a": "Shape-based: category+measure -> bar, time+measure -> line, scalar -> table or number. The limit is that shape does not know intent - a bar of averages may be the wrong statistic even with the right shape. Chart choice is a hint, not validation.",
            },
            {
                "q": "What would you log, and why?",
                "a": "Question, generated SQL, guard verdict, row count, latency and summary. That lets you audit what ran, reproduce a bad answer, and build an evaluation set from real failures. Logging the rows themselves needs care with sensitive data.",
            },
        ],
        "spoken_answer": (
            "An AI data analyst answers a data question with a query, a result, a chart and an "
            "explanation - and the safety gate is the most important part. The model is given the "
            "schema and asked for one SELECT. Before that the validator: the statement must be a "
            "single SELECT, it must touch only allowlisted tables, it must contain no write keywords, "
            "and the gate adds a row limit rather than trusting the model to. Only then does it run, "
            "on a read-only connection. The chart is chosen from the shape of the rows - category and "
            "measure becomes a bar, time becomes a line, a scalar becomes a number - and the summary "
            "states the finding while the SQL and rows stay visible. If the question is ambiguous, "
            "the system asks instead of guessing. In the lesson, 'drop the orders table' never "
            "executes, 'sales' triggers a clarifying question, and three adversarial strings are "
            "rejected by three different layers."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_proj_b.py, proj-ai-data-analyst, checks that the SQL starts with SELECT before executing. What does that block that a keyword check would not?",
                "a": "It blocks anything that is not a SELECT at statement level - a CTE that hides a DELETE, a PRAGMA, a stacked statement - even when no blacklisted word appears. The keyword check is a second layer for writes hidden inside a SELECT-shaped string, and the table allowlist is a third.",
            },
            {
                "q": "app/coach/content/sql.py, sql-select-where: why does the generated revenue query filter status = 'paid'?",
                "a": "Because revenue means collected money; including refunded rows would overstate it. That is a semantic decision the model must make from the question and the schema, and it is exactly what the user should see in the SQL. 'Revenue' is ambiguous - gross vs net - so showing the filter is the honest move.",
            },
            {
                "q": "app/coach/content/sql.py, sql-group-by: what does GROUP BY region do to the result shape, and why does the chart follow?",
                "a": "It collapses to one row per region with an aggregate, which is a category+measure shape - the bar-chart case. Without GROUP BY, SUM returns a scalar and the right visual is a number, not a bar. Shape follows the query, not the wording of the question.",
            },
            {
                "q": "app/coach/content/sql.py, sql-null-semantics: how can NULL change the revenue total?",
                "a": "SUM ignores NULLs, so a missing amount is silently excluded - which may be right (unknown) or wrong (should be zero). COUNT(*) counts the row, COUNT(amount) does not. For a money measure, decide explicitly and say which you used.",
            },
            {
                "q": "app/coach/content/generative_ai.py, genai-structured-outputs: how would you make the generator return SQL you can validate?",
                "a": "Ask for a structured object with a sql field and a clarification field, validate the schema, then run the same guard. Structured output makes 'I am not sure' representable, so the model can ask instead of inventing. The gate still does not trust the model's output.",
            },
        ],
        "exercise": (
            "Run the code, then add the question 'average order amount by region' and implement it. "
            "Then add an adversarial query that starts with SELECT and writes through a function - "
            "explain which guard layer catches it, or what you would add."
        ),
        "common_errors": [
            "Executing generated SQL without a gate.",
            "Trusting a LIMIT written by the model.",
            "Letting the chart imply a statistic that was not computed.",
            "Guessing when the question is ambiguous.",
            "Hiding the SQL from the user.",
        ],
        "modifications": [
            "Add a read-only connection (file:...?mode=ro) and explain why the gate is still needed.",
            "Add a time-series question and switch the chart by shape.",
            "Add a clarification object to generate() and print it.",
        ],
        "challenge": (
            "Write ten adversarial SQL strings against your gate, fix every hole you find, and "
            "document the one you cannot fix."
        ),
        "interview": [
            {"q": "How do you prevent a destructive generated query?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle an ambiguous question?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you build trust in the answer?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-tell-me-about-yourself": {
        "depth": "full",
        "intro": (
            "In one sentence: the answer is a 60-90 second evidence chain - who you are, what you "
            "built, where you are going - not a biography, and it is scored like one. This drill "
            "runs three sample answers through a stage and claim checker with exact output."
        ),
        "what": (
            "A spoken self-introduction with three stages: present (BCA graduate, MCA by distance, "
            "Data Science and Generative AI training at PySpiders), proof (two RAG projects and two "
            "Power BI dashboards, with one concrete detail), and direction (first paid role in Data "
            "Science, AI/ML, Generative AI or Python development in Bengaluru or remote India). "
            "Fresher status is explicit."
        ),
        "why": (
            "It is usually the first question and it sets the frame for everything after. Reciting "
            "years of school wastes the frame; claiming experience you do not have destroys trust in "
            "the rest of the interview; omitting proof leaves nothing to follow up on. A structured "
            "answer is short, checkable and invites the questions you want."
        ),
        "where": [
            "HR and screening rounds",
            "The first minute of any fresher interview",
            "Career fairs and introductions",
            "A LinkedIn summary or portfolio about section",
        ],
        "how": [
            "Open with the present: what you studied and where you trained.",
            "Give proof: name one or two projects and one concrete decision from each.",
            "State the direction: role, domain, location preference.",
            "Be explicit that you are a fresher; do not imply employment.",
            "Keep it to 60-90 seconds, about 145-215 words at a normal pace.",
            "End with why this role fits, then stop and let them ask.",
            "Rehearse aloud, record once, and cut anything you would not defend.",
        ],
        "tradeoffs": [
            "Breadth vs depth: listing five projects vs one with a decision.",
            "Polished vs specific: a smooth generic answer is forgettable.",
            "Ambition vs honesty: 'senior role' sounds better and is not credible for a fresher.",
            "Location preference vs flexibility: stating it helps matching but narrows options.",
            "Script vs structure: a script sounds recited; structure flexes under follow-up.",
        ],
        "architecture": [
            "answer: present (who/studied/trained) + proof (projects, one decision) + direction (role, domain, place)",
            "checker: word count -> seconds -> stage markers -> claim scan -> verdict",
            "rehearsal: record -> transcribe -> cut -> re-record at 30/60/90 seconds",
        ],
        "worked_example": (
            "The strong answer is 154 words, about 64 seconds, hits present, proof and direction, "
            "and makes no experience claim - accepted. The biography is 48 words, about 20 seconds, "
            "hits only present - revise: too short and missing proof and direction. The overclaim is "
            "55 words, about 23 seconds, hits all three stages but contains 'years of experience', "
            "'my company', 'professional experience' and 'led a team' - rejected regardless of the "
            "stages."
        ),
        "skeleton": """ANSWERS = {"strong": "..."}

STAGES = {"present": [...], "proof": [...], "direction": [...]}
OVERCLAIM = ["years of experience", "my company"]

def check(text):
    # TODO: word count, seconds at 2.4 wps, stages, claims, verdict
    ...

for name, text in ANSWERS.items():
    print(name, check(text))
""",
        "implementation": """import re

ANSWERS = {
    "strong": (
        "I am a BCA graduate and I am completing an MCA by distance, with Data Science and "
        "Generative AI training at PySpiders. I have built two RAG projects: one answers questions "
        "over PDFs with citations, and one is a knowledge assistant with chunking, embeddings and "
        "grounded answers. I also built two Power BI dashboards, one for hospital operations and one "
        "for mobile shop sales, with a star-schema model and DAX measures. My strongest project "
        "decision was keeping refusal in the RAG pipeline: when retrieval returns nothing relevant, "
        "the assistant says so instead of guessing. That is the part I would defend in a technical "
        "round. I am a fresher and I am looking for my first paid role in Data Science, AI/ML, "
        "Generative AI or Python development, in Bengaluru or remote within India. I want a team "
        "where I can own a small pipeline end to end and learn from code review."
    ),
    "biography": (
        "I completed my schooling and then my BCA, and after that I joined an MCA by distance. "
        "I have always been interested in computers and I like learning new things. In my free time "
        "I read about technology and try small programs. I am hard-working and curious."
    ),
    "overclaim": (
        "With my three years of experience in the industry, I led a team of data analysts at my "
        "company. I am a BCA graduate and I trained in Data Science, and I built RAG projects and "
        "Power BI dashboards. I am looking for a senior role in Bengaluru where I can use my "
        "professional experience."
    ),
}

STAGES = {
    "present": ["graduate", "training", "fresher", "bca", "mca"],
    "proof": ["rag", "power bi", "dashboard", "embedding", "citation", "chunk", "sql"],
    "direction": ["looking for", "role", "bengaluru", "remote", "data science", "python development"],
}
OVERCLAIM = ["years of experience", "worked at", "my company", "professional experience", "led a team"]
WPS = 2.4  # assumption: 144 words per minute


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


for name, text in ANSWERS.items():
    tokens = words(text)
    lower = " ".join(tokens)
    seconds = round(len(tokens) / WPS)
    stages = [stage for stage, markers in STAGES.items() if any(m in lower for m in markers)]
    claims = [claim for claim in OVERCLAIM if claim in lower]
    issues = []
    if claims:
        issues.append("claims experience")
    if not 60 <= seconds <= 90:
        issues.append("too long" if seconds > 90 else "too short")
    missing = [stage for stage in STAGES if stage not in stages]
    if missing:
        issues.append("missing " + ",".join(missing))
    prefix = "reject: " if claims else "revise: " if issues else ""
    verdict = prefix + "; ".join(issues) if issues else "accept"
    print(f"{name}: words={len(tokens)} ~{seconds}s stages={','.join(stages) or '-'} claims={claims}")
    print(f"  -> {verdict}")""",
        "line_notes": [
            "The 2.4 words-per-second rate (144 wpm) is an assumption; state it rather than pretending the seconds are exact.",
            "Stage detection is marker-based, a proxy - a sentence can name a project without proving you built it.",
            "Claims are a hard reject before length or stages: credibility is not a scoring dimension.",
            "The biography fails twice - too short and missing two stages - which is the common real failure.",
            "The overclaim passes every stage and is still rejected, which is the point of the order.",
        ],
        "expected_output": """strong: words=154 ~64s stages=present,proof,direction claims=[]
  -> accept
biography: words=48 ~20s stages=present claims=[]
  -> revise: too short; missing proof,direction
overclaim: words=55 ~23s stages=present,proof,direction claims=['years of experience', 'my company', 'professional experience', 'led a team']
  -> reject: claims experience; too short""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An answer sounds great in rehearsal and gets no follow-up question. Check length and "
            "stages first: a 20-second answer with no proof gives the interviewer nothing to ask "
            "about. Then check specificity: 'I built a RAG project' vs 'I kept refusal in the RAG "
            "pipeline because retrieval can miss'. Then check claims: one 'at my company' makes the "
            "rest suspect. Fix by adding one concrete decision and one direction sentence, not by "
            "adding adjectives. Re-record and count words."
        ),
        "followups": [
            {
                "q": "Why is 60-90 seconds the target?",
                "a": "It is long enough for three stages and short enough that the interviewer can steer. Below 60 seconds you have not given proof; above 90 you are reciting and they stop listening. The exact length matters less than the structure - but rehearsing to the range is how you learn what to cut.",
            },
            {
                "q": "What if they ask a project follow-up you cannot answer?",
                "a": "Say what you know, say what you would check, and do not invent. 'I did not measure that, but I would compute recall@k on labelled questions' is a strong answer. The failure mode is a confident guess that collapses on the next question.",
            },
            {
                "q": "How do you mention a weakness in the intro?",
                "a": "Briefly and with a plan, or not at all - the intro is for the frame, not the confession. 'I am a fresher, so I am strongest in projects and still learning production operations' is honest and opens a good conversation. Save the detailed weakness story for the dedicated question.",
            },
            {
                "q": "Should the answer change for an HR round vs a technical round?",
                "a": "The structure stays; the proof changes. HR wants the direction and the fit; a technical panel wants one project decision they can drill. Keep the same 60-90 second spine and swap the depth of the proof.",
            },
            {
                "q": "How do you rehearse without sounding scripted?",
                "a": "Memorise the three stages and two concrete details, not the words. Record once, transcribe, cut a third, and re-record. If you can deliver it from bullet points at 30, 60 and 90 seconds, it is a structure, not a script.",
            },
        ],
        "spoken_answer": (
            "I am a BCA graduate and I am completing an MCA by distance, with Data Science and "
            "Generative AI training at PySpiders. I have built two RAG projects: one answers "
            "questions over PDFs with citations, and one is a knowledge assistant with chunking, "
            "embeddings and grounded answers. I also built two Power BI dashboards, one for hospital "
            "operations and one for mobile shop sales, with a star-schema model and DAX measures. My "
            "strongest project decision was keeping refusal in the RAG pipeline: when retrieval "
            "returns nothing relevant, the assistant says so instead of guessing. That is the part I "
            "would defend in a technical round. I am a fresher and I am looking for my first paid "
            "role in Data Science, AI/ML, Generative AI or Python development, in Bengaluru or remote "
            "within India. I want a team where I can own a small pipeline end to end and learn from "
            "code review."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/projects.py, proj-storytelling, says to use 'I' for your contribution and 'we' only for shared work. Why does the checker not measure pronouns?",
                "a": "Because pronoun counting is a weak proxy - 'I built' can be empty and 'we' can be honest. The checker measures stages and claims instead. The storytelling rule still matters to the human listener, who notices when a candidate cannot say what they personally did.",
            },
            {
                "q": "app/coach/content/projects.py, hr-tell-me-about-yourself, says present, proof, direction. How does the code encode that, and what does it miss?",
                "a": "It encodes it as marker lists and reports which stages appeared. It misses whether the proof is any good: 'I used RAG' and 'I kept refusal because retrieval can miss' both hit the proof markers. That is why the lesson pairs the checker with the specificity advice.",
            },
            {
                "q": "app/coach/evaluation.py defines STAR_MARKERS including situation, task, action, result and 'my role'. How does that map to the intro?",
                "a": "The intro is a compressed STAR without the situation: proof is action plus result, and direction is what you want next. 'My role' is the honest-I part. The rubric's presence markers explain why a vague answer scores low even when it is fluent.",
            },
            {
                "q": "app/coach/evaluation.py also lists FILLERS such as 'basically' and ABSOLUTES such as 'always'. Why do those hurt an otherwise good answer?",
                "a": "'Basically' hides the mechanism and 'always' invites a counterexample. The rubric lists both because they are cheap signals of vagueness and overclaim - the same reason the intro checker rejects 'years of experience'.",
            },
            {
                "q": "app/coach/content/projects.py, hr-strengths-weaknesses, treats the weakness question separately. How is it a continuation of the intro?",
                "a": "The intro names fresher status and direction; the weakness question asks you to price the gap honestly and show a plan. A strength needs the same evidence as the intro's proof: one example, one decision, one outcome. The two answers must not contradict each other.",
            },
        ],
        "exercise": (
            "Run the code, then rewrite the biography in 60-90 seconds with all three stages and "
            "re-run. Then add one more overclaim phrase you have heard in real interviews and check "
            "that it is caught."
        ),
        "common_errors": [
            "Starting from school and listing every year.",
            "Claiming years of professional experience.",
            "A generic answer with no evidence.",
            "A three-minute answer that never stops.",
            "Ending with no direction or fit.",
        ],
        "modifications": [
            "Add a 'fit' stage marker for a specific role description and re-score.",
            "Print the sentences so you can see which one carries proof.",
            "Change WPS to 2.0 (a slower speaker) and see which answers change verdict.",
        ],
        "challenge": (
            "Write three versions of your intro - 30, 60 and 90 seconds - record all three, and "
            "defend which one you would use in an HR round and which in a technical round."
        ),
        "interview": [
            {"q": "Tell me about yourself.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why should we hire you as a fresher?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Where do you see yourself in three years?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
