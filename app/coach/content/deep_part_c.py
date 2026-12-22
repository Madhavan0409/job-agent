"""Deep-topic blueprints, batch C.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
this module is importable. Each entry follows the hand-written format: the
mechanism, real trade-offs, a runnable example with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "genai-rag-evaluation": {
        "depth": "full",
        "intro": (
            "In one sentence: RAG evaluation scores retrieval and generation separately on a "
            "labelled set, because a wrong answer is either a missing chunk or a model that "
            "ignored the chunk it got - and those need different fixes. This lesson covers the "
            "metrics, a runnable evaluator, the trade-offs, a regression story and the follow-ups."
        ),
        "what": (
            "RAG evaluation is the practice of measuring each stage of a retrieval-augmented "
            "pipeline against labelled examples: did retrieval return the evidence (recall@k, "
            "MRR, nDCG), and did the answer stay supported by that evidence (faithfulness), "
            "address the question (answer relevance) and cover the reference answer "
            "(completeness)? One end-to-end number cannot tell you which stage failed."
        ),
        "why": (
            "A fluent wrong answer has two very different causes. If the right chunk was never "
            "retrieved, no prompt can fix it. If it was retrieved and the model ignored or "
            "misread it, better retrieval will not help either. Separate metrics localise the "
            "failure, make regressions visible after a chunking or model change, and stop a "
            "team from tuning prompts to fix a retrieval bug."
        ),
        "where": [
            "Regression tests after changing chunk size, embedding model or reranker",
            "Comparing two retrievers or two prompts on the same golden set",
            "Monitoring production with sampled human review",
            "Calibrating an LLM judge before trusting its scores",
            "Deciding whether to invest in retrieval or generation quality",
        ],
        "how": [
            "Build a golden set: real questions, the chunk ids that genuinely answer each, and optionally a reference answer split into claims.",
            "Separate answerable from unanswerable questions; an unanswerable one tests abstention, not recall.",
            "Measure retrieval alone: recall@k (did a relevant chunk appear in the top k), precision@k, MRR (1/rank of the first relevant) and nDCG for graded relevance.",
            "Generate answers with retrieval held fixed, then measure faithfulness: split the answer into claims and check each claim against the chunk it cites.",
            "Measure answer relevance and completeness against the reference; a faithful answer can still be off-topic.",
            "Use an LLM judge with a rubric at temperature 0, calibrate it against human labels, and pin its version.",
            "Slice the results by question type and document type; a good average can hide a broken slice.",
            "Change one component at a time and re-run the same set before and after, keeping the baseline numbers.",
        ],
        "tradeoffs": [
            "Binary relevance labels are cheap but miss that a second chunk also answers the question; graded labels are honest but cost annotator time.",
            "An LLM judge scales to thousands of answers but has position and verbosity bias and must be calibrated; human review is trustworthy but too slow for every change.",
            "Large k flatters recall and hides noise; pair recall@k with precision or MRR so clutter is penalised.",
            "Faithfulness alone rewards a terse 'I do not know'; pair it with completeness and answer relevance.",
            "A large unlabelled set measures nothing: 50 carefully labelled questions beat 5,000 unlabelled ones for regression testing.",
            "End-to-end scoring is what users feel, but component metrics are what tell you what to fix; track both.",
        ],
        "architecture": [
            "offline: golden questions + relevant chunk ids -> retriever -> retrieved ids -> recall@k, MRR, nDCG",
            "online generation: question + retrieved context -> answer with citations -> claim split -> support check per claim -> faithfulness",
            "judge: rubric prompt -> JSON verdicts -> normalise_judgement() -> score, calibrated on a human-labelled sample",
            "regression gate: per-slice baseline scores -> compare after each change -> fail on a drop beyond a threshold",
        ],
        "worked_example": (
            "Three questions, k=2. q1 retrieves [leave#0, laptop#0] with leave#0 relevant: recall 1.0, "
            "reciprocal rank 1.0. q2 retrieves [expense#0, leave#1] with leave#1 relevant: recall 1.0, "
            "reciprocal rank 0.5. q3 retrieves [laptop#0, leave#0] while expense#0 was relevant: recall 0.0, "
            "reciprocal rank 0.0. Retrieval: recall@2 = 2/3 = 0.67, MRR = 0.5. Generation: q2's answer "
            "claims 'never needs a note' while the cited chunk says a note is needed after 3 days, so only "
            "1 of its 2 claims is supported. q3's answer is fully supported by the laptop chunk it cites - "
            "but it does not answer the meal question. Faithfulness is 0.83 on average, and q3 shows why "
            "faithfulness without relevance is not enough."
        ),
        "skeleton": """CORPUS = {
    "leave#0": "Casual leave is 12 days per year.",
    "leave#1": "Sick leave is 10 days and needs a note after 3 days.",
}

GOLDEN = [
    {
        "question": "...",
        "relevant": {"leave#0"},
        "retrieved": ["leave#0", "laptop#0"],
        "claims": [("Casual leave is 12 days", "leave#0")],
    },
]


def terms(text):
    # TODO: lowercase words minus stopwords
    ...


def recall_at_k(item, k=2):
    # TODO: fraction of relevant ids found in the top k
    ...


def reciprocal_rank(item):
    # TODO: 1 / rank of the first relevant id
    ...


def supported(claim, chunk_id):
    # TODO: is every content word of the claim in the cited chunk?
    ...


# TODO: print per-question metrics and the macro averages
""",
        "implementation": """import re

CORPUS = {
    "leave#0": "Casual leave is 12 days per year.",
    "leave#1": "Sick leave is 10 days and needs a note after 3 days.",
    "laptop#0": "Laptops are replaced every three years.",
    "expense#0": "Meals are capped at 1200 INR per day.",
}

GOLDEN = [
    {
        "question": "How many casual leave days?",
        "relevant": {"leave#0"},
        "retrieved": ["leave#0", "laptop#0"],
        "claims": [("Casual leave is 12 days", "leave#0")],
    },
    {
        "question": "Do I need a note for sick leave?",
        "relevant": {"leave#1"},
        "retrieved": ["expense#0", "leave#1"],
        "claims": [("Sick leave is 10 days", "leave#1"), ("never needs a note", "leave#1")],
    },
    {
        "question": "What is the meal cap?",
        "relevant": {"expense#0"},
        "retrieved": ["laptop#0", "leave#0"],
        "claims": [("Laptops are replaced every three years", "laptop#0")],
    },
]

STOP = {
    "a", "an", "the", "is", "are", "and", "or", "to", "of", "for", "in", "on", "at",
    "do", "i", "my", "how", "many", "what", "after", "per", "day", "days", "need",
}


def terms(text):
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP}


def recall_at_k(item, k=2):
    return len(set(item["retrieved"][:k]) & item["relevant"]) / len(item["relevant"])


def reciprocal_rank(item):
    for rank, doc_id in enumerate(item["retrieved"], 1):
        if doc_id in item["relevant"]:
            return 1 / rank
    return 0.0


def supported(claim, chunk_id):
    return terms(claim) <= terms(CORPUS[chunk_id])


for number, item in enumerate(GOLDEN, 1):
    claim_scores = [supported(claim, cited) for claim, cited in item["claims"]]
    faithful = sum(claim_scores) / len(claim_scores)
    print(
        f"q{number} recall={recall_at_k(item):.2f} rr={reciprocal_rank(item):.2f} "
        f"faithful={faithful:.2f}"
    )
    for (claim, cited), ok in zip(item["claims"], claim_scores):
        if not ok:
            print(f"  unsupported: {claim!r} cited {cited}")

recall = sum(recall_at_k(item) for item in GOLDEN) / len(GOLDEN)
mrr = sum(reciprocal_rank(item) for item in GOLDEN) / len(GOLDEN)
faithfulness = sum(
    sum(supported(claim, cited) for claim, cited in item["claims"]) / len(item["claims"])
    for item in GOLDEN
) / len(GOLDEN)
print(f"retrieval: recall@2={recall:.2f} mrr={mrr:.2f}")
print(f"generation: faithfulness={faithfulness:.2f}")
print("q3 is faithful but does not answer the question: faithfulness is not relevance")""",
        "line_notes": [
            "Retrieval metrics read only the ranked id list, so they can be computed without generating a single answer.",
            "Recall is computed per question and then averaged, so a question with two relevant chunks does not count double.",
            "MRR rewards putting the first relevant chunk high; it ignores the rest of the ranking, which nDCG does not.",
            "supported() is a lexical proxy: it checks that the claim's content words appear in the cited chunk, not that the chunk entails the claim.",
            "The q2 failure is a negation: 'never needs a note' contains the chunk's words but reverses its meaning - the exact limit of lexical support.",
            "The summary prints retrieval and generation separately so a low score points at a stage, not at 'the model'.",
        ],
        "expected_output": """q1 recall=1.00 rr=1.00 faithful=1.00
q2 recall=1.00 rr=0.50 faithful=0.50
  unsupported: 'never needs a note' cited leave#1
q3 recall=0.00 rr=0.00 faithful=1.00
retrieval: recall@2=0.67 mrr=0.50
generation: faithfulness=0.83
q3 is faithful but does not answer the question: faithfulness is not relevance""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team swaps the embedding model and the end-to-end answer score drops 12 points, so they "
            "start rewriting the prompt. Before touching the prompt, look at recall@k: it fell from 0.90 "
            "to 0.55. The corpus was never re-embedded with the new model, so query vectors and document "
            "vectors live in different spaces and retrieval is nearly random. The fix is to re-embed the "
            "corpus, rebuild the index and re-run the same golden set; only then look at generation. Two "
            "further traps in the same story: the judge model had also been upgraded, so part of the score "
            "difference was judge drift (pin the judge version and re-calibrate on human labels), and the "
            "golden set had been edited at the same time, so the comparison was against different "
            "questions. Change one thing at a time and keep the baseline output."
        ),
        "followups": [
            {
                "q": "Why not just measure the final answer with an LLM judge?",
                "a": "Because one number cannot localise the failure. A judge might say 'not faithful' when the real problem is that retrieval returned nothing useful, and you would waste a week on prompts. The end-to-end score is the user-facing metric; component metrics (recall@k, faithfulness) tell you which stage to fix. The judge is also noisy, so pairing it with deterministic retrieval metrics makes the signal easier to trust.",
            },
            {
                "q": "How do you build the golden set?",
                "a": "Sample real questions, not imagined ones, and stratify by question type and document type. For each, label the chunk ids that genuinely answer it - allow several - and add unanswerable questions. Thirty to a hundred items is enough to start; version the set in Git, grow it from production failures, and have a second annotator label a subset so you can measure agreement. A golden set that nobody maintains silently rots.",
            },
            {
                "q": "What is nDCG, and when is it better than recall?",
                "a": "nDCG sums graded relevance discounted by position, then divides by the ideal ranking's score. It rewards putting the most relevant chunk first, not merely inside the top k. Use it when you compare rankings - for example before and after a reranker - because recall@k cannot see order within the top k. It needs graded labels, which is its cost.",
            },
            {
                "q": "How do you calibrate an LLM judge?",
                "a": "Label a sample by hand, run the judge, and measure agreement - exact agreement and agreement within one point band - per category. Inspect the disagreements, tighten the rubric, and re-check. Use temperature 0, randomise the order of compared answers to counter position bias, hide which system produced which answer, and pin the judge model and prompt version. Re-calibrate whenever either changes.",
            },
            {
                "q": "Recall@k is high but faithfulness is low. What do you do?",
                "a": "Retrieval worked, so the problem is in the generation path: the prompt may not make refusal acceptable, too many noisy chunks may dilute the evidence, the best chunk may sit in the middle of a long context, or the model may be answering from memory. Tighten the prompt with an explicit evidence-only rule, drop or rerank context, require citations, and verify each claim against its cited chunk before accepting the answer.",
            },
        ],
        "spoken_answer": (
            "RAG evaluation separates retrieval from generation. For retrieval I build a golden set of "
            "questions with labelled relevant chunks and report recall@k, MRR and nDCG. For generation I "
            "hold retrieval fixed and check faithfulness - is every claim in the answer supported by the "
            "cited chunk - plus answer relevance and completeness. I use an LLM judge with a rubric at "
            "temperature zero, but only after calibrating it against human labels, because judges have "
            "position and verbosity bias. The diagnosis is the point: low recall means fix retrieval, high "
            "recall with low faithfulness means fix the prompt or the model. In my project the labelled "
            "answer set checks that every correct answer scores above every wrong, keyword-dump and "
            "too-short answer - a separation test rather than an average."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/answer_eval_set.py labels answers as correct, wrong, keyword_dump or too_short. Why is the pass condition min(correct) > max(negatives) instead of a higher mean?",
                "a": "A mean hides inversions: one fluent wrong answer scoring above a correct answer is exactly the failure that matters, and it can disappear in an average. The strict separation test in scripts/run_answer_set.py fails on any inversion, so it is a harder and more honest gate. It also needs no absolute threshold - only an ordering - which is why it survives a judge changing its scale.",
            },
            {
                "q": "scripts/run_answer_set.py prints per-category min, max and mean. What does a high max for keyword_dump tell you?",
                "a": "It tells you the judge is rewarding terms without explanation - the exact failure its prompt says not to reward. The overall PASS could still hold, but the per-category spread shows whether the gap is comfortable or one lucky answer away from failing. Fix the rubric or the answer structure before trusting the judge.",
            },
            {
                "q": "In app/coach/evaluation.py, evaluate_answer computes score = 100 * covered/(covered+missing) minus 30 per factual error and caps answers under 15 words at 25. Why weight errors so heavily?",
                "a": "Missing a point is an omission; a wrong claim is misinformation, which is worse in an interview and in production. The 30-point penalty makes one wrong claim cost more than several omissions, and the short-answer cap stops a terse lucky answer from scoring high. The final score is still clamped to 0-100.",
            },
            {
                "q": "When no judge is available, _self_check returns score=None with a checklist. Why not a neutral 50?",
                "a": "A made-up 50 would be indistinguishable from a real judged score and would pollute averages and progress tracking. None is explicit: the UI shows no score and gives the checklist instead. It is the same principle as never fabricating evidence - an absent measurement is information, a fake one is not.",
            },
            {
                "q": "app/coach/judge.py asks for one verdict per reference point and also includes KNOWN WRONG CLAIMS. Why include the wrong claims?",
                "a": "Reference points test coverage; known wrong claims test contradiction. Without them a judge can mark an answer 'correct' because it mentions the right words while asserting the opposite - for example that RAG retrains the weights. normalise_judgement then maps correct/wrong/missing verdicts to covered, factual_errors and missing, so a contradiction is penalised instead of averaged away.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move expense#0 to the front of q3's retrieved list and recompute "
            "recall@2 and MRR by hand before re-running. Finally change q2's claim to 'Sick leave needs a "
            "note after 3 days' and explain why faithfulness becomes 1.00 while the retrieval numbers do "
            "not move."
        ),
        "common_errors": [
            "Measuring only the final answer's fluency.",
            "Labelling one relevant chunk when three would legitimately answer the question.",
            "Changing chunking and prompting in the same experiment, then guessing what helped.",
            "Trusting an uncalibrated LLM judge.",
            "Averaging scores so an inverted ranking disappears.",
            "Calling recall@20 'retrieval quality' without checking what precision looks like.",
        ],
        "modifications": [
            "Add precision@k and compare how the two questions with noisy retrieved lists are punished.",
            "Add an unanswerable question and score abstention separately from recall.",
            "Replace the lexical support check with a stricter one that also requires numbers to match exactly.",
        ],
        "challenge": (
            "Build a ten-question golden set for one feature of this repository, then write a script that "
            "prints recall@3, MRR and per-claim faithfulness. From the numbers alone, decide whether the "
            "next hour should go to retrieval or generation, and justify the choice."
        ),
        "interview": [
            {"q": "How would you evaluate a RAG system end to end?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Recall@k is high but answers are wrong. Where do you look?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you trust an LLM judge?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What belongs in a golden set for retrieval?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-context-window": {
        "depth": "full",
        "intro": (
            "In one sentence: a context window is a hard token budget shared by the system prompt, "
            "conversation history, retrieved documents, the question and the answer - and everything "
            "that does not fit is truncated, ignored or rejected. This lesson covers how tokens are "
            "counted, why attention degrades with position, a runnable budget packer and a debugging "
            "case where the question silently disappeared."
        ),
        "what": (
            "A token is the unit a model reads and is billed for: a word, part of a word, punctuation "
            "or a byte sequence, produced by the model's tokenizer. The context window is the maximum "
            "number of tokens the model can attend to in one call, counting both the input it reads and "
            "the output it generates."
        ),
        "why": (
            "Overflow is not a soft failure: the request either errors or is silently truncated, and the "
            "part that gets cut is often the instruction or the question. Cost and latency grow with "
            "tokens, and attention quality degrades as the window fills with irrelevant text. Treating "
            "the window as a budget you allocate deliberately is what makes long-context and RAG systems "
            "reliable."
        ),
        "where": [
            "Chat history that grows every turn",
            "RAG prompt assembly: system + chunks + question",
            "Code assistants that paste whole files",
            "Agent loops where each tool result is appended",
            "Long-document summarisation with map-reduce",
        ],
        "how": [
            "Tokenize: text -> tokenizer -> ids. English averages roughly four characters per token, but code, JSON and non-Latin scripts differ; the exact count comes from the model's tokenizer.",
            "Know the limit: the window is a maximum position count. Input tokens plus generated tokens must fit inside it.",
            "Account for attention: prefill cost grows roughly quadratically with sequence length, and the KV cache grows linearly with context, so a bigger window costs memory and time.",
            "Budget: reserve the answer, pin the system prompt and the question, then allocate what remains to history and retrieved context.",
            "Pack by priority, not arrival order: newest turns first, best-ranked chunks first, drop or summarise the rest.",
            "Place content deliberately: instructions first, question last, best evidence near the edges - models use the middle least well.",
            "Measure and log: estimate before the call, log real prompt and completion tokens after it, and assert the total is under the window.",
        ],
        "tradeoffs": [
            "More context raises the chance of including the evidence, but adds cost and latency and dilutes attention.",
            "Truncation is free but silently loses information; summarisation costs a model call and can distort facts; selection costs ranking but keeps the budget for what matters.",
            "A larger configured window raises KV-cache memory; on a small machine it can slow the model or fail to load.",
            "Reserving output tokens shrinks the prompt space but prevents a mid-answer cutoff.",
            "Character heuristics are fast but wrong for code and non-Latin text; the exact tokenizer is accurate but model-specific.",
            "Keeping full history is faithful but expensive; a rolling summary is cheap but lossy.",
        ],
        "architecture": [
            "tokenizer -> token count per section",
            "budget planner: window - reserve = system + history + context + question",
            "packer: priority order, drop or compress until it fits",
            "model call with the configured context size",
            "telemetry: prompt tokens, completion tokens, dropped items",
        ],
        "worked_example": (
            "A 4096-token window with a 700-token system prompt, 1500 tokens of history, 3000 tokens of "
            "retrieved context, a 200-token question and a 500-token answer reserve needs 5900 tokens - "
            "1804 over the limit. Drop the three lowest-ranked chunks (1800 tokens) and keep the top two; "
            "if the history is still too long, keep the last four turns and summarise the rest into one "
            "line. Never drop the system prompt, the question or the reserve: those three are what make "
            "the answer possible."
        ),
        "skeleton": """WINDOW = 120
RESERVE = 40


def tokens(text):
    # TODO: a planning estimate (or the real tokenizer)
    ...


def pack(system, question, history, chunks, window, reserve):
    # TODO: subtract system, question and reserve
    # TODO: add newest history first, then best-ranked chunks
    # TODO: return what was kept and what was dropped
    ...


# TODO: print the kept/dropped sections and compare with naive truncation
""",
        "implementation": """def tokens(text):
    \"\"\"Planning estimate: about four characters per token, minimum one.\"\"\"
    return max(1, (len(text) + 3) // 4)


WINDOW = 120
RESERVE = 40

SYSTEM = "Answer only from the context and cite chunk ids."
QUESTION = "How many casual leave days do I get?"

HISTORY = [
    "user: hi",
    "assistant: hello, how can I help?",
    "user: I am in Pune",
    "assistant: noted, Pune.",
    "user: I have 2 years of experience",
    "assistant: thanks, that helps.",
]

CHUNKS = [
    "c1: Casual leave is 12 days per year.",
    "c2: Sick leave is 10 days.",
    "c3: Laptops are replaced every three years.",
    "c4: Meals are capped at 1200 INR.",
]


def pack(system, question, history, chunks, window, reserve):
    budget = window - reserve - tokens(system) - tokens(question)
    kept_history, kept_chunks, dropped = [], [], []
    for turn in reversed(history):          # newest turn first
        cost = tokens(turn)
        if cost > budget:
            dropped.append(turn)
            continue
        kept_history.insert(0, turn)
        budget -= cost
    for chunk in chunks:                    # best-ranked chunk first
        cost = tokens(chunk)
        if cost > budget:
            dropped.append(chunk)
            continue
        kept_chunks.append(chunk)
        budget -= cost
    used = (
        tokens(system)
        + tokens(question)
        + sum(tokens(item) for item in kept_history)
        + sum(tokens(item) for item in kept_chunks)
    )
    return {"history": kept_history, "chunks": kept_chunks, "dropped": dropped, "used": used}


packed = pack(SYSTEM, QUESTION, HISTORY, CHUNKS, WINDOW, RESERVE)
print("prompt budget:", WINDOW - RESERVE)
print("kept history:", len(packed["history"]), "of", len(HISTORY))
print("kept chunks:", len(packed["chunks"]), "of", len(CHUNKS))
print("used:", packed["used"], "(+", RESERVE, "reserved for the answer)")
print("slack:", WINDOW - RESERVE - packed["used"])
print("dropped:", packed["dropped"])

naive = (SYSTEM + " " + " ".join(HISTORY) + " " + " ".join(CHUNKS) + " " + QUESTION)[
    : (WINDOW - RESERVE) * 4
]
print("naive truncation keeps the question:", QUESTION in naive)

misranked = pack(SYSTEM, QUESTION, HISTORY, list(reversed(CHUNKS)), WINDOW, RESERVE)
print("misranked keeps the answer chunk:", CHUNKS[0] in misranked["chunks"])""",
        "line_notes": [
            "tokens() is a planning estimate, not the model's tokenizer: four characters per token is close for English prose and wrong for code.",
            "The answer reserve is subtracted first; without it the prompt can consume the whole window and the answer is cut off.",
            "History is walked newest-first so old small talk is dropped before the latest exchange.",
            "Chunks are taken in rank order - the packer trusts the retriever's ordering, which is why a bad ranking loses the answer chunk even with a correct budget.",
            "Naive truncation from the end keeps the beginning (system + old history) and cuts the question, the one thing that must survive.",
            "The misranked run shows the failure is a ranking problem, not a window problem: the same budget fits c1 when it comes first.",
        ],
        "expected_output": """prompt budget: 80
kept history: 6 of 6
kept chunks: 2 of 4
used: 77 (+ 40 reserved for the answer)
slack: 3
dropped: ['c3: Laptops are replaced every three years.', 'c4: Meals are capped at 1200 INR.']
naive truncation keeps the question: False
misranked keeps the answer chunk: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After five or six chat turns the assistant stops following 'reply in JSON' and sometimes "
            "answers the previous question. Diagnosis: log the exact assembled prompt and its per-section "
            "token counts before the model call. You find the packer concatenates system + history + "
            "chunks and slices from the end, so as history grows the question and then the system "
            "instruction fall off the end. It looked fine in testing because the tests used one turn. Fix "
            "in order: reserve output tokens, pin system and question outside the truncation, drop "
            "lowest-ranked context first, and add an assertion that the assembled prompt is under the "
            "window. A second bug hid behind the first: num_ctx was raised to 8192 on a model trained for "
            "4096, so even the 'fitting' prompts were past the positions the model handles well - the "
            "answers got vaguer before they got cut. Verify with a needle test: put a unique fact in the "
            "middle of the context and check whether the answer still finds it."
        ),
        "followups": [
            {
                "q": "How do you count tokens exactly?",
                "a": "Use the model's own tokenizer - tiktoken for OpenAI models, the Hugging Face tokenizer for an open model - or the runtime's count endpoint. Heuristics like len(text)/4 are only for planning. Count every section separately, because the same text in JSON or code costs noticeably more tokens than prose, and use the same counter for budgeting and for cost estimates.",
            },
            {
                "q": "Is the context window the same as memory?",
                "a": "No. It is per-call working state: nothing persists between calls unless you resend it. What people call 'memory' is your application deciding what to put back into the next prompt. The KV cache is runtime memory for the current sequence, not a store of past conversations.",
            },
            {
                "q": "What is 'lost in the middle'?",
                "a": "Retrieval accuracy over positions is roughly U-shaped: models use content at the start and end of a long prompt better than content buried in the middle. Put instructions first, the question last, and rerank so the best evidence sits near the edges. It is a reason to keep context small and ordered, not just large.",
            },
            {
                "q": "How do output tokens consume the budget?",
                "a": "Generation appends to the same sequence, so the answer occupies positions too. If the prompt fills the window and no output room is reserved, generation stops mid-sentence or the runtime errors. Reserve max output tokens before packing the prompt.",
            },
            {
                "q": "When would you summarise history instead of truncating it?",
                "a": "When old turns carry state that later turns assume - names, decisions, constraints. Truncating those silently breaks the conversation, so summarise them into a compact line and keep the summary plus the last few turns. For small talk, truncation is fine and cheaper.",
            },
        ],
        "spoken_answer": (
            "A context window is a token budget, not free memory. Everything - system prompt, history, "
            "retrieved chunks, question and the answer - shares the same limit, so I budget it "
            "deliberately: reserve the answer, pin the system prompt and the question, then spend what is "
            "left on the most recent history and the best-ranked chunks. I count tokens with the model's "
            "tokenizer, not characters, and I log per-section counts on every call. Overflow is dangerous "
            "because truncation is silent: I have seen a packer cut the question while keeping old "
            "chit-chat. And a bigger window is not automatically better - attention degrades in the "
            "middle, cost grows, and a model can be configured past what it was trained for. So I keep "
            "context small, ordered and measured."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py sends num_ctx 4096 and a per-call num_predict. Why set both?",
                "a": "num_ctx is the total window Ollama allocates; num_predict caps how many tokens the answer may generate inside it. A judge that asks for 700 tokens of JSON needs room for both the prompt and those 700, so the two settings are one budget, not independent knobs.",
            },
            {
                "q": "app/coach/judge.py truncates the candidate answer to 6000 characters while num_ctx is 4096 tokens. Why is 6000 characters not a token guarantee?",
                "a": "Characters per token vary - roughly four for prose, fewer for code, JSON and non-Latin text. 6000 characters of dense JSON can exceed 1500 tokens, and the prompt also carries the question, reference points, wrong claims and a model answer capped at 1500 characters. The slice is a guard against runaway input, not a budget; the real check is the token count.",
            },
            {
                "q": "app/coach/mentor.py caps follow-up answers at 700 characters and spoken answers at 900. Why cap display text that is not sent to a model?",
                "a": "The same strings are stored in the database and rendered in the lesson page, and some are fed back into prompts. Caps keep rows small, pages fast and any prompt that includes them bounded. It is the same context discipline applied at the source rather than at the call site.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py's genai-context-window pack() keeps the newest messages by word count. What breaks if one message is a long document?",
                "a": "Words are a proxy for tokens, and one long message can exceed the budget on its own. The loop breaks immediately and keeps nothing - not even the newest question. A real packer needs per-message token counts, a reserve, and a policy for an item that cannot fit: truncate or summarise it, do not silently drop everything after it.",
            },
            {
                "q": "app/coach/evaluation.py slices the answer to 4000 characters before asking the LLM to refine feedback. Why slice at all when the context is 4096 tokens?",
                "a": "Because the refinement prompt also contains the question, expected points and schema instructions, and the answer is the only part whose size is unbounded. Slicing the largest variable section is the cheapest way to keep the whole prompt under the window; a token-aware budget would be better, but the slice is a deliberate, conservative guard.",
            },
        ],
        "exercise": (
            "Run the code. Then set WINDOW to 110 and explain which chunk is dropped first and why. Then "
            "reorder CHUNKS so c4 is first and find the setting where the answer chunk no longer survives "
            "- fix it by ranking better, not by raising the window."
        ),
        "common_errors": [
            "Confusing words or characters with tokens.",
            "Forgetting that the answer consumes the same budget.",
            "Truncating from the end and losing the question.",
            "Assuming a model uses all of a long context equally well.",
            "Configuring a window larger than the model was trained for and expecting better answers.",
            "Not logging the assembled prompt and its token counts.",
        ],
        "modifications": [
            "Replace the character heuristic with a word-based estimator and compare the kept sets.",
            "Add a summary step that compresses dropped history into one line.",
            "Add a hard assert and find the configuration that fails.",
        ],
        "challenge": (
            "Instrument a prompt builder of your own: log system, history, context, question and reserve "
            "tokens on every call, refuse to send when the total exceeds the window, and write the needle "
            "test that proves the model still finds a fact in the middle of the context."
        ),
        "interview": [
            {"q": "How do you budget a prompt that must fit a context window?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is lost in the middle, and how do you mitigate it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is a bigger context window always better?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do output tokens interact with context size?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-temperature-sampling": {
        "depth": "full",
        "intro": (
            "In one sentence: temperature rescales the logits before softmax and top-p truncates "
            "the tail of the resulting distribution, so together they decide how adventurous the "
            "next-token choice is - not whether it is correct. This lesson covers the mechanism, "
            "the exact probabilities, a runnable sampler and the debugging story behind 'we set "
            "temperature to zero and it still changed'."
        ),
        "what": (
            "Sampling parameters control how a language model turns its next-token scores (logits) "
            "into a choice. Temperature divides the logits, sharpening or flattening the "
            "distribution. Top-p (nucleus) keeps the smallest set of tokens whose cumulative "
            "probability reaches p and renormalises. Top-k keeps a fixed number of the "
            "highest-scoring tokens."
        ),
        "why": (
            "The same model has to be near-deterministic for extraction, classification and judging, "
            "and diverse for brainstorming or generating several candidate answers. Knowing exactly "
            "what each knob does prevents two common mistakes: expecting lower temperature to fix "
            "wrong facts, and being surprised that temperature zero is not reproducible across "
            "machines. It also explains repetition and degeneration at temperature extremes."
        ),
        "where": [
            "JSON extraction and classification pipelines",
            "LLM-as-judge scoring, where stability matters",
            "Brainstorming and multiple-sample self-consistency",
            "Code generation, where low temperature is the norm",
            "Any API product that exposes a 'creativity' slider",
        ],
        "how": [
            "The model produces one logit per vocabulary token for the next position.",
            "Temperature divides every logit by T: T < 1 amplifies differences, T > 1 compresses them, and T approaching 0 approaches argmax.",
            "Optional top-k keeps the k largest logits and sets the rest to minus infinity.",
            "Top-p sorts tokens by probability, sums until the cumulative mass reaches p, keeps that prefix and discards the rest.",
            "The kept logits are renormalised by softmax, so the probabilities sum to one again.",
            "One token is sampled from that distribution (or taken greedily), appended, and the whole process repeats for the next position.",
            "Order matters: common stacks apply temperature first, then top-k, then top-p, because truncating before sharpening keeps tokens that temperature would have suppressed.",
        ],
        "tradeoffs": [
            "Low temperature: stable, good for extraction and code, but can be repetitive, overconfident and stuck in a loop.",
            "High temperature: diverse and creative, but more off-topic and factually wrong continuations.",
            "Top-p adapts to the distribution's shape - few candidates when the model is confident, many when it is flat; top-k is a fixed count regardless.",
            "Using both is common: temperature shapes the distribution and top-p bounds the tail; setting p too low with high T still keeps too many tokens.",
            "Greedy decoding is cheap and stable but not bit-reproducible across hardware, and it never explores.",
            "For self-consistency you want several samples at moderate temperature and a vote, not the single greedy answer.",
        ],
        "architecture": [
            "logits -> divide by temperature -> optional top-k mask -> top-p mask -> softmax -> sample -> append -> repeat",
            "evaluation angle: fix temperature per task; judge at 0; ideate at 0.7-1.0",
            "reproducibility: seed + temperature 0 + pinned model version; still not guaranteed across batching",
        ],
        "worked_example": (
            "With logits [2.0, 1.0, 0.5, -1.0], T=1 gives probabilities [0.6095, 0.2242, 0.1360, "
            "0.0303]. Halving the temperature to 0.5 squares the odds and gives [0.8420, 0.1140, "
            "0.0419, 0.0021] - the leader dominates. Doubling it to 2 flattens to [0.4344, 0.2635, "
            "0.2052, 0.0969]. At T=1 with top-p=0.8 the sorted cumulative mass is 0.6095 then 0.8337, "
            "so the first two tokens are kept and renormalised to [0.7311, 0.2689]; the other two are "
            "exactly zero. The argmax is token 0 in every case: temperature changes the odds, never "
            "the ranking."
        ),
        "skeleton": """import math


def softmax(logits):
    # TODO: subtract the max, exp, normalise
    ...


def sample_probs(logits, temperature=1.0, top_p=1.0):
    # TODO: scale by temperature, softmax, truncate to the nucleus, renormalise
    ...


logits = [2.0, 1.0, 0.5, -1.0]
# TODO: print the distributions for two temperatures and one top-p
""",
        "implementation": """import math


def softmax(logits):
    largest = max(logits)
    exps = [math.exp(value - largest) for value in logits]
    total = sum(exps)
    return [value / total for value in exps]


def sample_probs(logits, temperature=1.0, top_p=1.0):
    if temperature <= 0:
        return [1.0 if i == argmax(logits) else 0.0 for i in range(len(logits))]
    probs = softmax([value / temperature for value in logits])
    if top_p >= 1.0:
        return probs
    order = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)
    kept, cumulative = [], 0.0
    for index in order:
        kept.append(index)
        cumulative += probs[index]
        if cumulative >= top_p:
            break
    mask = set(kept)
    truncated = [prob if i in mask else 0.0 for i, prob in enumerate(probs)]
    total = sum(truncated)
    return [prob / total for prob in truncated]


def argmax(logits):
    return max(range(len(logits)), key=lambda i: logits[i])


logits = [2.0, 1.0, 0.5, -1.0]
print("greedy token:", argmax(logits))
for label, temperature, top_p in [
    ("T=1.0 p=1.0", 1.0, 1.0),
    ("T=0.5 p=1.0", 0.5, 1.0),
    ("T=2.0 p=1.0", 2.0, 1.0),
    ("T=1.0 p=0.8", 1.0, 0.8),
]:
    probs = sample_probs(logits, temperature, top_p)
    print(label, [round(prob, 4) for prob in probs], "sum", round(sum(probs), 4))

print(
    "temperature never changes the argmax:",
    all(argmax(sample_probs(logits, t)) == argmax(logits) for t in (0.1, 0.5, 1.0, 2.0)),
)
print("top-p keeps the smallest set whose mass reaches p:", sample_probs(logits, 1.0, 0.8).count(0.0), "tokens dropped")""",
        "line_notes": [
            "Subtracting the maximum before exp is numerical hygiene: exp(2.0) is fine here, but logits of 1000 would overflow.",
            "Temperature divides the logits, not the probabilities: dividing probabilities would not renormalise to the same family.",
            "top_p filters after softmax, because the nucleus is defined on probability mass.",
            "Renormalising the kept tokens is what makes the output a distribution again; skipping it is a classic bug.",
            "The argmax check proves temperature cannot change which token is most likely - only how often it is picked.",
            "The T<=0 branch returns a one-hot distribution, which is what greedy decoding means.",
        ],
        "expected_output": """greedy token: 0
T=1.0 p=1.0 [0.6095, 0.2242, 0.136, 0.0303] sum 1.0
T=0.5 p=1.0 [0.842, 0.114, 0.0419, 0.0021] sum 1.0
T=2.0 p=1.0 [0.4344, 0.2635, 0.2052, 0.0969] sum 1.0
T=1.0 p=0.8 [0.7311, 0.2689, 0.0, 0.0] sum 1.0
temperature never changes the argmax: True
top-p keeps the smallest set whose mass reaches p: 2 tokens dropped""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team sets temperature to 0 for JSON extraction and still gets different keys on different "
            "runs. First fact: temperature 0 selects the highest-probability token, but floating-point "
            "addition order differs across batch sizes, GPU kernels and hardware, so near-ties can flip; "
            "some APIs also clamp 0 to a small value. Second: the prompt itself was changing - a timestamp "
            "in the system message and a retrieved chunk whose order varied. Fixes, in order: make the "
            "prompt deterministic (sort retrieved chunks, remove timestamps), pin the model version, "
            "validate the JSON and retry on failure, and add a seed if the API supports one. Do not expect "
            "bit-identical text. A separate complaint - 'we lowered the temperature and it still makes "
            "things up' - is the same misunderstanding from the other side: sampling controls variance, "
            "not truth; grounding and validation do that."
        ),
        "followups": [
            {
                "q": "Does temperature affect correctness?",
                "a": "No: it changes the sampling distribution, not what the model knows. At temperature 0 you get the most likely continuation, which can be confidently wrong. Correctness comes from knowledge, grounding and verification; low temperature only makes errors more repeatable.",
            },
            {
                "q": "Top-p versus top-k?",
                "a": "Top-p is adaptive: it keeps however many tokens it takes to reach cumulative probability p, so few when the model is confident and many when it is uncertain. Top-k always keeps k, which is too many when confident and too few when uncertain. Many stacks expose both; p=1 disables nucleus sampling.",
            },
            {
                "q": "Why does the order of temperature and top-p matter?",
                "a": "Temperature changes the probabilities, so it changes which tokens are inside the nucleus. Applying top-p first and then sharpening keeps tokens the sharpened distribution would have discarded, and can make the result less focused than intended. Know your stack's order - Hugging Face-style pipelines warm the logits (temperature, top-k, top-p) before sampling.",
            },
            {
                "q": "What are min-p and typical sampling?",
                "a": "Alternative truncation rules: min-p keeps tokens whose probability is at least a fraction of the maximum token's, and typical sampling keeps tokens near the distribution's entropy. They adapt better at high temperature than a fixed nucleus, but they are still truncation - they change what is considered, not whether it is true.",
            },
            {
                "q": "How do you get reproducible output?",
                "a": "Use temperature 0, a fixed prompt, a pinned model version and a seed if the API supports one; send one request at a time. Accept that hardware and batching can still change near-ties. For production, prefer validation and caching over bit-exact reproduction.",
            },
        ],
        "spoken_answer": (
            "Temperature and top-p shape the next-token distribution. The model emits logits; "
            "temperature divides them before softmax, so below one sharpens the distribution and above "
            "one flattens it. Top-p then keeps the smallest set of tokens whose cumulative probability "
            "reaches p and renormalises - the nucleus. Top-k is the fixed-count version. Neither changes "
            "what the model knows: the argmax is identical at every temperature, so lowering temperature "
            "makes wrong answers repeatable, not correct. I use zero for extraction and judging, "
            "moderate values for ideation, and I never rely on temperature zero being bit-reproducible "
            "across machines. When someone reports flaky output, I first check the prompt and the model "
            "version, then validate the output, rather than turning knobs."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py sends temperature 0 and top_p 0.9 for JSON extraction. Why bother with top_p if temperature is already 0?",
                "a": "At true greedy decoding top-p is a no-op, which is exactly why it is a cheap guard rather than a fix: some runtimes still sample at a clamped low temperature, and the 0.9 nucleus removes the pathological tail tokens that produce malformed JSON. It does not make the output valid - extract_json and the callers' validation do that.",
            },
            {
                "q": "app/coach/judge.py sets temperature 0 for the OpenAI-compatible judge; the Ollama path inherits 0 from generate_json. Why should a judge be greedy?",
                "a": "A judge is a measurement instrument: the same answer should get the same verdict on a re-run, and score comparisons between systems assume the judge's own noise is small. Greedy decoding removes sampling variance (though not prompt or hardware variance). A judge at temperature 1 would add noise exactly where you are trying to detect small differences.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py's genai-temperature-sampling uses top_k, while this lesson uses top_p. Which is the better default?",
                "a": "Top-p, usually: the candidate set should be large when the model is uncertain and small when it is confident, and top-k cannot adapt. Top-k is simpler to reason about and cheaper, so it is fine for a lesson or a fixed-vocabulary task. The concept being taught - truncate, then renormalise - is the same.",
            },
            {
                "q": "generative_ai.py's temperature topic lists 'temperature 0 makes the model truthful' as a misconception. How does the repo's own evaluation avoid relying on that?",
                "a": "evaluate_answer scores correctness from a judge that reads the answer against reference points, and returns a checklist with score None when no judge exists; it never assumes a low-temperature answer is correct. The answer_eval_set includes fluent wrong answers precisely to catch a judge that confuses confidence with correctness.",
            },
            {
                "q": "The Ollama client sets top_p 0.9 for every generate_json call, including the judge. What is the practical risk of changing it to 0.5?",
                "a": "At temperature 0, little or none in theory; if the runtime samples, a tighter nucleus makes output more conservative and more repetitive, which can truncate the judge's list of verdicts or make it reuse the same phrase. Any change to sampling should be checked against the labelled answer set, not eyeballed.",
            },
        ],
        "exercise": (
            "Run the code. Before running, predict the top-p=0.8 result at T=0.5, then check it. Finally "
            "set top_p=0.99 and explain why the last token is still almost certainly not chosen even "
            "though it is inside the nucleus."
        ),
        "common_errors": [
            "Saying temperature controls truthfulness.",
            "Confusing top-p with top-k.",
            "Assuming temperature 0 is bit-reproducible.",
            "Raising temperature for 'creativity' and not re-checking facts.",
            "Applying top-p before temperature without knowing the stack's order.",
            "Forgetting to renormalise after truncation.",
        ],
        "modifications": [
            "Add top_k and compare it with top_p at the same effective candidate count.",
            "Add min-p and see how it behaves at T=2.",
            "Use random.Random(0) to sample ten tokens from the T=1 distribution and show the spread.",
        ],
        "challenge": (
            "Take a logits vector, predict by hand the token set kept by top-p=0.9 at T=0.7, then verify "
            "with code. Explain why lowering the temperature usually shrinks the nucleus, and when it "
            "would not."
        ),
        "interview": [
            {"q": "Explain temperature and top-p, and when you use each.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Does temperature 0 eliminate hallucinations?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you make LLM output reproducible?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between top-k and top-p?", "company": "Paytm", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-structured-outputs": {
        "depth": "full",
        "intro": (
            "In one sentence: structured output is a contract - ask for a schema, parse defensively, "
            "validate strictly, retry with the error, and fail closed - because a model that returns "
            "valid JSON can still return the wrong values. This lesson covers the full loop, a "
            "runnable validator and the extraction bug that only appeared in production."
        ),
        "what": (
            "Structured output means making a model's response machine-consumable against a declared "
            "schema: JSON with named fields and types, validated before any downstream code trusts it. "
            "It spans the prompt, the decoding mode (plain text, JSON mode or schema-constrained), the "
            "parser and the validator."
        ),
        "why": (
            "Downstream code needs typed values, not prose. Free-text parsing breaks on fences, prose "
            "preambles, missing keys, wrong types and invented enum values. Validation turns a silent "
            "wrong value into a loud, localised error, and feeding the error back often fixes the next "
            "attempt. JSON mode alone guarantees syntax at best - never that years is an int, that a "
            "date exists, or that the model did not invent a skill."
        ),
        "where": [
            "Extracting job requirements into a typed object",
            "Generating quiz questions with a validated schema",
            "Tool calling: arguments must match the function's schema",
            "Judge verdicts: per-point verdicts normalised into covered/wrong/missing",
            "Any LLM output that is stored in a database column",
        ],
        "how": [
            "Define a small schema: field names, types, required versus optional, bounds, enums and an explicit unknown/null option.",
            "Prompt with the schema, one example and the meaning of each field; ask for JSON only and say what to do when a value is unknown.",
            "Request JSON mode or constrained decoding if the provider supports it - it constrains syntax, not semantics.",
            "Parse leniently: strip code fences and prose, find the first balanced object, and fail without raising.",
            "Validate strictly: required keys, exact types (bool is not int), ranges, enum membership and cross-field rules; collect all errors, not just the first.",
            "On failure, retry once or twice with the validation errors and the offending output in the prompt; then give up.",
            "Fail closed: return a self-check or a default, never a half-parsed object.",
            "Log the raw output, parsed object, errors and attempt number; version the schema.",
        ],
        "tradeoffs": [
            "Strict schema plus constrained decoding gives high validity but can distort the model's preferred answer and hides uncertainty; grammars cannot express business rules.",
            "Lenient parsing plus repair is flexible, but repair code grows and can silently coerce a wrong value into a plausible one.",
            "Retries improve success rates but add latency and cost; cap them and count them.",
            "Allowing unknown/null is honest but pushes null handling downstream.",
            "Pydantic gives excellent errors and FastAPI integration, at the cost of a dependency and a learning curve.",
            "Validating syntax is cheap; validating semantics is where the actual bugs are.",
        ],
        "architecture": [
            "prompt + schema -> model -> raw text",
            "raw text -> extractor (fences, prose) -> parser -> validator",
            "validator errors -> retry prompt (capped) -> accept or fail closed",
            "accepted object -> typed consumer -> database / response model",
            "logs: raw, parsed, errors, attempt",
        ],
        "worked_example": (
            "The model returns \"Sure! {'name': 'Asha', 'years': '3', 'skills': ['python', 7]}\". The "
            "balanced extractor finds the object, but json.loads rejects single quotes: parse failure, "
            "retry. The second reply is valid JSON with years=300: the type is right, the range check "
            "fails, retry. The third reply passes every check and is accepted. Two retries, each driven "
            "by a specific error - and if the third had failed, the caller would get a self-check "
            "instead of a bad record."
        ),
        "skeleton": """import json
import re

SCHEMA = {"name": str, "years": int, "skills": list}


def extract_json(text):
    # TODO: strip fences, find the first balanced object, parse
    ...


def validate(data):
    # TODO: required keys, strict types, ranges
    ...


SCRIPTED = ["...bad reply...", "...bad reply...", "...good reply..."]

# TODO: retry loop with a cap, then fail closed
""",
        "implementation": r"""import json
import re

SCHEMA = {"name": str, "years": int, "skills": list}


def extract_json(text):
    # Find the first balanced {...} and parse it; fences and prose are ignored.
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    for index in range(start, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[start : index + 1])
                except json.JSONDecodeError:
                    return None
    return None


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["output is not an object"]
    for key, kind in SCHEMA.items():
        if key not in data:
            errors.append(f"{key}: missing")
            continue
        value = data[key]
        if kind is int and type(value) is not int:
            errors.append(f"{key}: expected int, got {type(value).__name__}")
        elif kind is list and (not isinstance(value, list) or not all(isinstance(item, str) for item in value)):
            errors.append(f"{key}: expected list[str]")
        elif kind is str and not isinstance(value, str):
            errors.append(f"{key}: expected str, got {type(value).__name__}")
    years = data.get("years")
    if type(years) is int and not 0 <= years <= 50:
        errors.append("years: must be between 0 and 50")
    return errors


SCRIPTED = [
    "Sure! {'name': 'Asha', 'years': '3', 'skills': ['python', 7]}",
    '{"name": "Asha", "years": 300, "skills": ["python", "sql"]}',
    '{"name": "Asha", "years": 3, "skills": ["python", "sql"]}',
]


def run():
    last_errors = []
    for attempt, reply in enumerate(SCRIPTED, 1):
        data = extract_json(reply)
        if data is None:
            last_errors = ["could not parse JSON"]
            print(f"attempt {attempt}: no object -> {last_errors}")
            continue
        last_errors = validate(data)
        print(f"attempt {attempt}: errors={last_errors}")
        if not last_errors:
            print("accepted:", data)
            return data
    print("gave up after", len(SCRIPTED), "attempts; last errors:", last_errors)
    return None


run()
print("isinstance(True, int):", isinstance(True, int), "| strict check type(True) is int:", type(True) is int)""",
        "line_notes": [
            "The extractor scans for balanced braces instead of using a greedy regex, so a second object later in the text cannot corrupt the first.",
            "json.loads is inside try/except: a model reply is untrusted input, not a Python literal.",
            "validate() collects every error in one pass so the retry prompt can list all of them.",
            "type(value) is int, not isinstance(value, int): bool is a subclass of int and would pass a naive check.",
            "The range check is semantic - JSON mode can never express it, which is why validation is a separate stage.",
            "The loop is capped by the length of SCRIPTED; a retry loop without a cap is an outage waiting for a bad model day.",
            "Failing closed returns None after printing the last errors; the caller must handle that, not assume a dict.",
        ],
        "expected_output": """attempt 1: no object -> ['could not parse JSON']
attempt 2: errors=['years: must be between 0 and 50']
attempt 3: errors=[]
accepted: {'name': 'Asha', 'years': 3, 'skills': ['python', 'sql']}
isinstance(True, int): True | strict check type(True) is int: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Extraction works on the dev sample and fails for one production document type. The raw log "
            "shows the model replying with an explanation followed by two JSON objects. The extractor "
            "used re.search(r'\\{.*\\}', text, re.S), which starts at the first brace and ends at the last, "
            "so it spans both objects and json.loads fails. It was 'fixed' by wrapping the parse in a "
            "retry, but the retry prompt embedded the entire previous output plus the error, so by "
            "attempt three the prompt overflowed the context window and the model truncated its own "
            "reply. Two bugs, one visible. Fix: a balanced-brace extractor, a cap on how much of the "
            "previous output goes into the retry prompt, and logging raw plus parsed plus errors. A third "
            "latent bug was found by the validator's strict type check: int('3-5') had been silently "
            "coerced to 3 by repair code - a wrong value that looked valid."
        ),
        "followups": [
            {
                "q": "Does JSON mode guarantee semantic correctness?",
                "a": "No. It guarantees (at best) syntactically valid JSON, not that required fields exist, that types are right, that an enum value is real or that a number is in range. Those are your schema's job, checked after parsing. A model can return perfectly formed JSON that is entirely invented.",
            },
            {
                "q": "Why is bool an int trap?",
                "a": "In Python bool subclasses int, so isinstance(True, int) is True and a validator would accept True for a count. Use type(value) is int, or Pydantic's StrictInt. The same class of bug appears when you coerce with int('3') before checking - the check then always passes.",
            },
            {
                "q": "When do you retry, and when do you fail?",
                "a": "Retry for parse errors and validation errors where the message can guide a fix, one or two times. Fail closed for repeated failures, for violations that indicate a wrong model, and for anything involving permissions or money. Never retry forever, and count retries as a metric - a high rate is a prompt bug.",
            },
            {
                "q": "How does FastAPI/Pydantic fit in?",
                "a": "It is the same contract at the HTTP boundary: a Pydantic model validates the request body and produces 422 with loc and msg, and a response_model validates and filters what goes out. You can reuse the LLM's schema as the request/response model so the prompt and the API cannot drift apart.",
            },
            {
                "q": "Why keep an 'unknown' option?",
                "a": "Because a model forced to fill every field will invent a value rather than leave it blank. An explicit null or unknown lets it abstain, and downstream code can route the record to a human. A fabricated value is worse than a missing one - missing is visible, fabricated looks valid.",
            },
        ],
        "spoken_answer": (
            "Structured output is a contract, not a prompt trick. I define a small schema with types, "
            "bounds and an unknown option, ask the model for JSON, and treat its reply as untrusted "
            "input. I strip fences, find the first balanced object, parse in a try, then validate "
            "strictly - required keys, exact types, ranges, enums. On failure I retry once or twice with "
            "the specific error, then fail closed to a self-check, never to a half-parsed object. JSON "
            "mode only helps with syntax; it cannot know that a year is 300 or that a skill was "
            "invented. I log raw output and errors, and I keep the schema versioned. In FastAPI the same "
            "Pydantic model can validate the HTTP request, so the LLM contract and the API contract stay "
            "one thing."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py's extract_json falls back to a greedy regex between the first and last brace after json.loads fails. Why is that fallback risky?",
                "a": "It spans from the first opening brace to the last closing brace, so when a reply contains two objects it produces one invalid string and returns None - or worse, silently merges fields from both. A balanced-brace scan returns the first complete object. The fallback is still useful for prose-wrapped single objects, but it should be the last resort, not the parser.",
            },
            {
                "q": "OllamaClient.generate_json sends format='json'. What does that actually guarantee?",
                "a": "It asks the runtime to constrain the output to valid JSON. It cannot guarantee your fields, types, ranges or that the values are real - Ollama has no knowledge of your schema. That is why judge.py normalises the result and evaluation.py re-checks types before using it.",
            },
            {
                "q": "app/coach/judge.py normalise_judgement accepts a string where a list was expected and drops non-dict entries. Why normalise instead of trusting the prompt?",
                "a": "The prompt asks for one shape; the model is free to return another. Normalisation is the contract boundary: a single string becomes a one-item list, non-dict entries are ignored, values are truncated. Without it a malformed reply would crash the caller or store junk in the database.",
            },
            {
                "q": "app/coach/evaluation.py's _refine_with_llm checks isinstance(data, dict) and isinstance(dims, dict) before using them. What would happen without those checks?",
                "a": "If the model returned a JSON list, data.get would raise AttributeError, and if dimensions were a string, dims.get would raise too. The checks turn a model formatting mistake into 'skip the refinement', which is the correct failure mode for optional enrichment. Its scores are also clamped to plus or minus 12 around the rubric and re-weighted afterwards, so the model cannot take over the score.",
            },
            {
                "q": "app/coach/content/coding.py's be-validate-endpoint exercise uses Pydantic Field(gt=0) and min_length=3. Why are those constraints better than if-statements in the endpoint?",
                "a": "They are declarative, appear in the OpenAPI schema, produce a consistent 422 with loc and msg before the handler runs, and are reused by tests and clients. Hand-written checks belong in the handler only for rules the schema cannot express - business rules that depend on the database, for example.",
            },
        ],
        "exercise": (
            "Run the code. Then delete the range check and watch attempt 2 be accepted - a valid type "
            "with an invalid value. Then add an enum for skills and see attempt 3 fail too, so the "
            "script gives up and returns None."
        ),
        "common_errors": [
            "Calling json.loads on model output with no error handling.",
            "Using a greedy regex to find JSON.",
            "Assuming JSON mode means the values are right.",
            "Silently coercing types during repair.",
            "Retrying without a cap.",
            "Sending a schema so large the model ignores half of it.",
            "Not logging the raw output.",
        ],
        "modifications": [
            "Add a cross-field rule: years must be at most 10 when skills is empty.",
            "Add an explicit unknown path for years and handle it downstream.",
            "Make the retry prompt include the previous errors and count its tokens.",
        ],
        "challenge": (
            "Write a validator for the judge verdict schema - points is a list of {point, verdict in "
            "correct|wrong|missing, note} - plus a retry policy, and test it against three malformed "
            "model replies you invent."
        ),
        "interview": [
            {"q": "How do you make LLM output safe for downstream code?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Does JSON mode guarantee valid semantics?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you design a retry loop for extraction?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Where do you validate: Pydantic or hand-written code?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-hallucination": {
        "depth": "full",
        "intro": (
            "In one sentence: a hallucination is a fluent statement that the evidence does not "
            "support, and grounding is the discipline of supplying evidence, allowing abstention, "
            "and checking support after generation. This lesson covers the causes, the layered "
            "mitigations, a runnable grounded answerer and the citation bug that passed every test."
        ),
        "what": (
            "Hallucination is model output that is false or unsupported by any provided evidence, "
            "stated with the same confidence as a correct answer. Grounding is constraining and "
            "checking generation against supplied sources: retrieval, explicit instructions, "
            "citations, support verification and abstention when the evidence is insufficient."
        ),
        "why": (
            "Models are trained to produce plausible continuations, not to verify claims. In a "
            "policy, medical or financial context a confident invented number is worse than an "
            "honest refusal, and users cannot tell the two apart from tone. Grounding changes the "
            "task from 'answer' to 'answer from this evidence or say you cannot', which is both "
            "more honest and checkable - and it gives you an evaluation signal: an unsupported "
            "citation is a detectable failure."
        ),
        "where": [
            "Policy and HR assistants over a handbook",
            "RAG chatbots that must cite documents",
            "Code assistants that must not invent an API",
            "Agents that report tool results",
            "Any extraction where a missing field must stay missing",
        ],
        "how": [
            "Name the causes: missing knowledge, an ambiguous question, no abstention option, contradictory sources, evidence buried in a long context, multi-hop reasoning where an intermediate fact is invented.",
            "Ground the input: retrieve evidence, number it, keep source ids, put the question after the evidence.",
            "Instruct explicitly: use only the context, say 'not found in the provided documents' when it is insufficient, cite the id for each claim.",
            "Constrain the shape: extractive-first answers, quote spans, or a schema with an evidence field per claim.",
            "Verify after generation: split the answer into claims and check each against its cited chunk with an entailment model, a judge, or a lexical support check.",
            "Abstain on a threshold: low retrieval overlap or failed support returns 'not found' plus the closest sources, not a guess.",
            "Evaluate with answerable and unanswerable questions; measure faithfulness, hallucination rate on unanswerable items, and abstention precision and recall.",
            "Accept residual risk: high-stakes output still needs human review.",
        ],
        "tradeoffs": [
            "Strict grounding lowers hallucinations but raises 'I do not know' rates; helpfulness and honesty must be measured together.",
            "Requiring citations improves checkability but costs tokens and invites citation theatre - a real-looking id that does not support the claim - so the citation itself must be checked.",
            "Higher recall@k supplies more evidence but also more distractors the model can blend.",
            "A verifier catches more errors at extra latency and with its own false positives.",
            "Temperature 0 reduces variance, not falsehood.",
            "Extractive answers are safer but less fluent and fail when the answer must be synthesised across chunks.",
        ],
        "architecture": [
            "question -> retrieve -> evidence with ids -> grounded prompt -> answer with citations",
            "answer -> claim split -> support check per claim -> accept | regenerate | abstain",
            "evaluation: labelled answerable + unanswerable set -> faithfulness, hallucination rate, abstention precision/recall",
            "logs: (claim, cited id, support verdict) for every answer",
        ],
        "worked_example": (
            "Evidence leave#0 says 'Casual leave is 12 days per year.' The model answers 'Casual leave "
            "is 12 days, and 5 days carry over.' Claim one is supported; claim two has no support in "
            "leave#0, so the answer is rejected or trimmed - one unsupported claim out of two is "
            "faithfulness 0.5. For 'How many days carry over?' retrieval still returns leave#0 (the word "
            "leave overlaps), but no claim about carry-over is supported, so the system abstains. For "
            "'What is the stock price?' retrieval overlap is zero, so it abstains before generating. In "
            "the code, the last case returns grounded=True with no citation: an abstention is a correct "
            "outcome, not a failure."
        ),
        "skeleton": """EVIDENCE = {
    "leave#0": "Casual leave is 12 days per year.",
    "leave#1": "Sick leave is 10 days and needs a note after 3 days.",
}


def terms(text):
    # TODO: content words
    ...


def retrieve(question):
    # TODO: best overlap
    ...


def supported(claim, chunk_id):
    # TODO: is every content word of the claim in the chunk?
    ...


def answer(question, claim, cited, threshold=2):
    # TODO: abstain when retrieval is weak, otherwise check support
    ...
""",
        "implementation": """import re

EVIDENCE = {
    "leave#0": "Casual leave is 12 days per year.",
    "leave#1": "Sick leave is 10 days and needs a note after 3 days.",
    "laptop#0": "Laptops are replaced every three years.",
}

STOP = {
    "a", "an", "the", "is", "are", "and", "or", "to", "of", "for", "in", "on", "at",
    "i", "my", "do", "does", "how", "many", "what", "it", "this", "that", "with",
}


def terms(text):
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP}


def retrieve(question):
    asked = terms(question)
    scored = sorted(
        ((len(asked & terms(text)), chunk_id) for chunk_id, text in EVIDENCE.items()),
        key=lambda pair: (-pair[0], pair[1]),
    )
    return scored[0]


def supported(claim, chunk_id):
    if chunk_id not in EVIDENCE:
        return False
    return terms(claim) <= terms(EVIDENCE[chunk_id])


def answer(question, claim, cited, threshold=2):
    overlap, best = retrieve(question)
    if overlap < threshold:
        return {"text": "Not found in the provided context.", "cited": None, "grounded": True}
    return {"text": claim, "cited": cited, "grounded": supported(claim, cited)}


CASES = [
    ("How many casual leave days?", "Casual leave is 12 days.", "leave#0"),
    ("How many casual leave days carry over?", "5 days carry over.", "leave#0"),
    ("Do I need a note for sick leave?", "Sick leave needs a note after 3 days.", "leave#1"),
    ("Do I need a note for sick leave?", "Sick leave needs a note after 3 days.", "leave#0"),
    ("What is the stock price?", "The stock price is 1200 INR.", "laptop#0"),
]

for question, claim, cited in CASES:
    result = answer(question, claim, cited)
    print(f"{question!r} -> {result}")""",
        "line_notes": [
            "retrieve() returns the overlap count and the best chunk, so the abstention decision and the citation come from the same ranking.",
            "The threshold is on lexical overlap - a crude proxy for 'is there evidence at all'.",
            "supported() compares content words of the claim with the cited chunk, not with all evidence: a claim must be supported by the source it cites.",
            "The carry-over answer is grounded=False because the claim's words (5, carry, over) are absent from leave#0, even though retrieval found the right topic.",
            "The wrong-citation case shows the check is per citation: the same sentence is grounded when cited to leave#1 and not when cited to leave#0.",
            "The stock-price case returns grounded=True with no citation: abstention is the honest, correct result.",
        ],
        "expected_output": """'How many casual leave days?' -> {'text': 'Casual leave is 12 days.', 'cited': 'leave#0', 'grounded': True}
'How many casual leave days carry over?' -> {'text': '5 days carry over.', 'cited': 'leave#0', 'grounded': False}
'Do I need a note for sick leave?' -> {'text': 'Sick leave needs a note after 3 days.', 'cited': 'leave#1', 'grounded': True}
'Do I need a note for sick leave?' -> {'text': 'Sick leave needs a note after 3 days.', 'cited': 'leave#0', 'grounded': False}
'What is the stock price?' -> {'text': 'Not found in the provided context.', 'cited': None, 'grounded': True}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A support bot passes its evals but users report invented policy numbers. Investigation shows "
            "the citation checker only verified that the cited chunk id exists, not that it supports the "
            "claim - the model cited the right document for the wrong sentence. A second cause: retrieval "
            "always returned its top chunk even when overlap was zero, because the abstain branch was "
            "placed after the sort but never reached when the list was non-empty. A third: the eval set "
            "contained only answerable questions, so abstention was never tested. Fixes: check each claim "
            "against the cited text, make the abstention threshold explicit, add unanswerable questions "
            "to the set, and log (claim, cited id, verdict). The lesson: a citation is a pointer, not "
            "proof - verify the support, and evaluate the cases where the right answer is 'I do not "
            "know'."
        ),
        "followups": [
            {
                "q": "Does temperature 0 eliminate hallucinations?",
                "a": "No. Greedy decoding picks the most likely token, and the most likely continuation can be an unsupported fact. Hallucinations come from missing or ignored evidence, ambiguous questions and training incentives, not from sampling noise. Lower temperature makes the same error repeatable, which helps debugging but not truthfulness.",
            },
            {
                "q": "Is RAG a guarantee against hallucination?",
                "a": "No. Retrieval can miss the answer, evidence can be contradictory, and the model can blend chunks or ignore context. RAG makes grounding possible and citations checkable; it does not verify that the answer used them. The verification step is what closes part of that gap.",
            },
            {
                "q": "How do you evaluate hallucination?",
                "a": "Use a labelled set with answerable and unanswerable questions. Measure faithfulness per claim (human or a calibrated judge), hallucination rate on unanswerable items, and abstention precision and recall. Compare against a baseline and slice by question type. Fluency is not a metric here.",
            },
            {
                "q": "Faithfulness versus factuality?",
                "a": "Faithfulness means the answer is supported by the provided context; factuality means it is true in the world. A faithful answer to an outdated document is still factually wrong. Measure faithfulness automatically, and factuality against trusted references or humans.",
            },
            {
                "q": "When is abstaining the wrong product decision?",
                "a": "When the evidence exists but retrieval is weak, or when the user needs a best-effort answer with uncertainty. In those cases return the closest sources with 'I could not confirm', ask a clarifying question, or route to a human - a bare refusal can be unhelpful. For low-stakes tasks, abstaining too often is a product failure.",
            },
        ],
        "spoken_answer": (
            "A hallucination is a fluent claim the evidence does not support. I treat it as a pipeline "
            "problem, not a model mood. First I ground the input: retrieve evidence, keep ids, put the "
            "question after it. Then I instruct the model to use only that context, cite ids, and say "
            "'not found' when evidence is missing. Then I verify: split the answer into claims and "
            "check each one against the chunk it cites, because a citation can point at the right "
            "document for the wrong sentence. If support fails, regenerate or abstain with the closest "
            "sources. I evaluate with answerable and unanswerable questions, measuring faithfulness and "
            "abstention, not fluency. Temperature zero does not help - it only makes the same mistake "
            "repeatable. High-stakes answers still get human review."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py's SYSTEM_RULES tells the judge to flag claims that contradict the reference and 'not invent requirements'. Why is that needed in the judge rather than only in the candidate prompt?",
                "a": "The judge is the measurement instrument. It needs to know the known wrong claims - judge_prompt includes them explicitly - or it will reward an answer that mentions the right words while asserting the opposite. The candidate prompt asks for a good answer; the judge prompt asks for a verdict on each reference point plus any extra wrong claim, which normalise_judgement then maps to factual_errors.",
            },
            {
                "q": "app/coach/evaluation.py's _negated_claim exists so that 'It does not eliminate hallucination' is not penalised as claiming it does. Why is that hard?",
                "a": "A phrase matcher sees the words 'eliminate hallucination' and fires regardless of the negation in front. The code looks at a window of text before each mention and only treats the claim as negated if every mention has a negation nearby. It is a heuristic, but without it the rubric punishes exactly the correct, careful answer an interviewer wants.",
            },
            {
                "q": "evaluation.py penalises absolutes such as 'always', 'never' and 'guarantees'. How is that connected to hallucination?",
                "a": "Overconfidence is the surface signal of an unsupported claim: a model that says 'this always works' is usually not checking the exceptions. The penalty is a cheap heuristic, not proof - a correct absolute is still penalised - but it nudges answers toward the qualified statements that interviews and production both prefer.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py includes two deliberately wrong RAG answers ('retrains the model weights'). Why put wrong answers in a judge calibration set?",
                "a": "A judge that only ever sees correct answers cannot be calibrated - you need to know it ranks a fluent wrong answer below a plain correct one. The wrong answers are the negative class, and the pass condition is separation: every correct answer above every wrong one. The 'retrains the weights' claim is a realistic, confident misconception, not a strawman.",
            },
            {
                "q": "deep_topics.py's genai-rag-architecture implementation returns 'I do not have evidence for that.' when retrieval finds nothing. Why is that branch part of the answer function rather than an error?",
                "a": "Because no evidence is a normal outcome, and a confident guess is the failure mode we are trying to prevent. Returning a refusal with an empty citation list keeps the contract the same shape - text plus citations - so the caller does not need a special case. The expected output demonstrates the refusal in the same run as the successful answer.",
            },
        ],
        "exercise": (
            "Run the code. Then set the threshold to 0 and watch the stock-price question produce an "
            "ungrounded answer - fix it by checking support, not by raising the threshold. Then change "
            "the fourth case's citation to leave#1 and confirm it becomes grounded."
        ),
        "common_errors": [
            "Lowering the temperature to 'fix' hallucination.",
            "Trusting a citation id without checking the cited text.",
            "No abstention path at all.",
            "Evaluating only fluency or user satisfaction.",
            "Assuming RAG guarantees truth.",
            "Hiding uncertainty behind confident prose.",
        ],
        "modifications": [
            "Split each answer into sentences and check each claim separately.",
            "Add a second support method based on token recall and compare the verdicts.",
            "Add a pair of contradictory evidence chunks and decide what the system should return.",
        ],
        "challenge": (
            "Take three unanswerable questions and decide the correct product behaviour for each - "
            "abstain, ask a clarifying question, or answer from general knowledge with an explicit "
            "label - then implement the router and justify each choice."
        ),
        "interview": [
            {"q": "Why do LLMs hallucinate, and what actually reduces it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate grounding in a RAG system?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Does temperature 0 remove hallucination?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How would you detect an unsupported citation automatically?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-fastapi-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: FastAPI matches a request to a decorated function, reads the function "
            "signature to extract and validate path, query, body and dependency inputs, and serialises "
            "what the function returns - so the type hints are the contract. This lesson traces the "
            "whole request lifecycle, shows a runnable pure-Python analogue of the router, and ends "
            "with a handler that skips validation and pays for it."
        ),
        "what": (
            "FastAPI is an ASGI web framework built on Starlette for routing and Pydantic for "
            "validation. Routes are declared with decorators; parameter types come from the signature; "
            "request bodies are Pydantic models; dependencies are declared with Depends; and the app "
            "generates OpenAPI documentation from all of it."
        ),
        "why": (
            "Validation at the boundary means handlers receive typed values instead of strings they "
            "must defensively parse, and failures become consistent 422 responses before any business "
            "code runs. But the guarantees stop at what you declare: a handler that takes a raw Request "
            "gets no validation, a route without response_model can leak fields, and route order can "
            "silently shadow a path. Understanding the mechanics separates 'it works in the demo' from "
            "a predictable API."
        ),
        "where": [
            "JSON APIs with typed request and response models",
            "HTML dashboards that post forms",
            "Webhooks that must validate payloads",
            "Health and metrics endpoints",
            "The coach and job-agent routes in this repository",
        ],
        "how": [
            "create_app() builds a FastAPI instance, includes routers (each with a prefix such as /coach), and mounts static files.",
            "Each decorator registers a route object in declaration order: path template, HTTP methods, endpoint, response model.",
            "An incoming request goes through middleware, then Starlette matches the path against routes in order; the first path match wins, and a method mismatch gives 405.",
            "FastAPI inspects the endpoint signature and classifies each parameter: a name in the path template is a path parameter; a scalar not in the path is a query parameter; a Pydantic model is the body; Form(...) reads the form; Depends runs a dependency; Request injects the raw request.",
            "Values are coerced and validated - '10' becomes 10 for int, constraints from Query/Path/Field are applied - and any error produces a 422 whose detail lists each failure with its loc.",
            "Dependencies are resolved first (and cached per request by default) and can yield for teardown after the response.",
            "The handler runs; HTTPException becomes {\"detail\": ...} with its status, and an unhandled exception becomes a 500.",
            "The return value is encoded to JSON; a declared response_model validates and filters it; the status code comes from the decorator or the handler.",
        ],
        "tradeoffs": [
            "Type hints give validation, docs and editor support, but the inferred contract can surprise: bool query parsing, unions, and int path params that reject 'seven'.",
            "response_model prevents leaking internal fields but costs a serialisation pass and silently drops fields you meant to return.",
            "The automatic 422 body is useful but not your product's error shape; add an exception handler if clients need a uniform envelope.",
            "Manual Request access is flexible but throws away validation, docs and types.",
            "Dependency injection is clean and testable via overrides, but hides what runs per request.",
            "Async endpoints scale on I/O, but a blocking call inside one stalls the event loop; sync endpoints are run in a threadpool.",
        ],
        "architecture": [
            "ASGI server (uvicorn) -> middleware -> Starlette router (path match, method check)",
            "FastAPI route: dependency solving -> parameter extraction -> validation -> endpoint call",
            "endpoint -> return value -> response_model validation/filtering -> JSON response",
            "errors: RequestValidationError -> 422; HTTPException -> its status + detail; unhandled -> 500",
        ],
        "worked_example": (
            "GET /coach/learn/genai-context-window?q=abc with q: int | None = None fails during "
            "validation: loc is ['query', 'q'], and the handler never runs. ?q=2 is accepted and reaches "
            "the handler as the integer 2. reveal: int = 0 accepts reveal=-5 because no bound was "
            "declared - FastAPI validates the type, not the range, unless Query(ge=0) says so. GET "
            "/coach/learn/not-a-real-slug passes validation (slug is a string) and then the handler raises "
            "HTTPException(404): a business error after validation, not a validation error. The same path "
            "with POST gives 405 because the path exists with another method."
        ),
        "skeleton": """import inspect
import re

ROUTES = []


def route(path, method="GET", response_model=None):
    # TODO: compile the template and register the function
    ...


class HTTPError(Exception):
    ...


def dispatch(method, path, query=None):
    # TODO: match in order, extract and coerce params, collect 422 errors
    ...


# TODO: register a dynamic route, a static route and a user route
""",
        "implementation": r"""import inspect
import re

ROUTES = []


def route(path, method="GET", response_model=None):
    pattern = "^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", path) + "$"

    def register(fn):
        ROUTES.append(
            {
                "path": path,
                "method": method,
                "fn": fn,
                "pattern": re.compile(pattern),
                "response_model": response_model,
            }
        )
        return fn

    return register


class HTTPError(Exception):
    def __init__(self, status, detail):
        self.status = status
        self.detail = detail


def dispatch(method, path, query=None):
    query = query or {}
    path_matched = False
    for row in ROUTES:
        match = row["pattern"].match(path)
        if not match:
            continue
        path_matched = True
        if row["method"] != method:
            continue
        kwargs, errors = {}, []
        for name, param in inspect.signature(row["fn"], eval_str=True).parameters.items():
            if name in match.groupdict():
                raw, where = match.group(name), "path"
            elif name in query:
                raw, where = query[name], "query"
            elif param.default is not inspect.Parameter.empty:
                kwargs[name] = param.default
                continue
            else:
                errors.append({"loc": ["query", name], "msg": "Field required"})
                continue
            if param.annotation in (int, float):
                try:
                    kwargs[name] = param.annotation(raw)
                except ValueError:
                    errors.append(
                        {"loc": [where, name], "msg": f"Input should be a valid {param.annotation.__name__}"}
                    )
            else:
                kwargs[name] = raw
        if errors:
            raise HTTPError(422, errors)
        data = row["fn"](**kwargs)
        if row["response_model"]:
            return {key: data[key] for key in row["response_model"] if key in data}
        return data
    if path_matched:
        raise HTTPError(405, "Method Not Allowed")
    raise HTTPError(404, "Not Found")


@route("/topics/{slug}")
def topic_detail(slug: str, limit: int = 10):
    return {"slug": slug, "limit": limit}


@route("/topics/latest")
def latest_topic():
    return {"slug": "latest", "cached": True}


@route("/users/{user_id}", response_model=("id", "name"))
def user(user_id: int):
    return {"id": user_id, "name": "Asha", "password_hash": "secret"}


def show(method, path, query=None):
    try:
        result = dispatch(method, path, query)
        print(f"{method:4} {path:16} {query or {}} -> 200 {result}")
    except HTTPError as exc:
        print(f"{method:4} {path:16} {query or {}} -> {exc.status} {exc.detail}")


show("GET", "/topics/latest")
show("GET", "/topics/rag-eval", {"limit": "2"})
show("GET", "/topics/rag-eval", {"limit": "abc"})
show("GET", "/topics/rag-eval", {"limit": "0"})
show("POST", "/topics/rag-eval")
show("GET", "/users/7")
show("GET", "/users/seven")
show("GET", "/nope")""",
        "line_notes": [
            "Routes are checked in registration order, so /topics/latest never reaches its own handler - the dynamic route above matches first.",
            "The path regex converts {slug} into a named group, the same idea as Starlette's path format.",
            "inspect.signature is the analogue of FastAPI's parameter classification: path name, query key, or default.",
            "eval_str=True resolves stringified annotations, which is what `from __future__ import annotations` produces; without it every annotation is the string 'int' and no coercion happens.",
            "Coercion is just int(raw); a ValueError becomes a 422 entry with loc and msg instead of a 500.",
            "limit=0 is accepted because no constraint was declared - types are checked, ranges only if you ask.",
            "A path that matched but with the wrong method gives 405; no match at all gives 404.",
            "response_model is applied after the handler: extra keys such as password_hash are silently dropped.",
        ],
        "expected_output": """GET  /topics/latest   {} -> 200 {'slug': 'latest', 'limit': 10}
GET  /topics/rag-eval {'limit': '2'} -> 200 {'slug': 'rag-eval', 'limit': 2}
GET  /topics/rag-eval {'limit': 'abc'} -> 422 [{'loc': ['query', 'limit'], 'msg': 'Input should be a valid int'}]
GET  /topics/rag-eval {'limit': '0'} -> 200 {'slug': 'rag-eval', 'limit': 0}
POST /topics/rag-eval {} -> 405 Method Not Allowed
GET  /users/7         {} -> 200 {'id': 7, 'name': 'Asha'}
GET  /users/seven     {} -> 422 [{'loc': ['path', 'user_id'], 'msg': 'Input should be a valid int'}]
GET  /nope            {} -> 404 Not Found""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "POST /coach/api/answer returns 500 for some clients. The handler takes Request, does "
            "payload = await request.json(), then int(payload.get('question_id')). Three ways it breaks: "
            "invalid JSON raises JSONDecodeError (500), a missing key is caught manually as 400, and a "
            "non-numeric id raises ValueError inside int() (500). Diagnosis starts from the traceback: "
            "the handler bypassed FastAPI's validation by accepting Request. Fix: define a Pydantic model "
            "AnswerIn with question_id: int and answer: str = '', declare it as the parameter, and let "
            "FastAPI return 422 for malformed bodies; keep 404 for a well-formed id that does not exist. "
            "Add a response_model so the evaluation dict is the documented contract. The general rule: "
            "if you find yourself calling int() on user input inside a handler, the validation belongs "
            "in the signature."
        ),
        "followups": [
            {
                "q": "Path, query or body parameter - how does FastAPI decide?",
                "a": "By the signature: a parameter whose name appears in the path template is a path parameter; a Pydantic model is the body; Form(...) reads the form; a scalar not in the path defaults to query. You can override with Path, Query or Body. The names matter, so renaming a path parameter silently changes where the value comes from.",
            },
            {
                "q": "What does response_model actually do?",
                "a": "It defines the OpenAPI schema and, at runtime, validates and filters the returned value: extra keys are dropped, missing required ones raise a response validation error (a 500 in dev). Without it, whatever dict you return is serialised as-is - which is how password hashes leak. Returning a Response directly (as many coach routes do with JSONResponse) bypasses it entirely.",
            },
            {
                "q": "Why 422 and not 400?",
                "a": "FastAPI reports RequestValidationError as 422 Unprocessable Entity: the request was syntactically understandable but its content failed validation. 400 is for malformed protocol-level input. Many teams add an exception handler to reshape 422 into their own envelope, but the data - loc, msg, type, input - is worth keeping.",
            },
            {
                "q": "How does Depends participate in validation?",
                "a": "Dependencies are resolved before the endpoint and can declare their own parameters, which go through the same extraction and validation. They are cached per request by default, can yield for teardown, and can be replaced in tests with app.dependency_overrides[get_session] = fake. In the coach routes, session: Session = Depends(get_session) is the canonical example.",
            },
            {
                "q": "Why does route order matter so much?",
                "a": "Starlette iterates routes in registration order and stops at the first path match; the method is checked only after a path match. A dynamic route registered before a static one swallows it - /topics/latest becomes slug='latest' - and a path that exists under another method produces 405 instead of falling through to a later route. Register specific routes first, or use distinct prefixes.",
            },
        ],
        "spoken_answer": (
            "FastAPI is Starlette for routing plus Pydantic for validation. A decorator registers a "
            "route in order; on a request the first path match wins, and a method mismatch is a 405. "
            "FastAPI then reads the endpoint signature: names from the path are path params, scalars are "
            "query params, Pydantic models are the body, Form reads forms, Depends resolves dependencies "
            "first, and Request injects the raw request. Values are coerced and checked before the "
            "handler runs; failures return 422 with a list of loc and msg. The handler's return is "
            "serialised, and a response_model validates and filters it. The guarantees stop at what you "
            "declare - a handler that takes Request gets no validation, and no response_model means no "
            "filtering. Route order and declaration are part of the contract."
        ),
        "project_drill": [
            {
                "q": "app/coach/routes.py declares @router.get('/learn/{slug}') with q: int | None = None and reveal: int = 0. What happens for ?q=abc, and for ?reveal=-5?",
                "a": "?q=abc is a 422: FastAPI tries int('abc'), fails during validation, and topic_detail never runs, with loc ['query', 'q']. ?reveal=-5 is accepted: the type is int but no range constraint was declared, so negative values pass. To reject them you would write reveal: int = Query(0, ge=0). A path slug is always a string, so a non-existent slug is a 404 from the handler, not a 422.",
            },
            {
                "q": "topic_answer declares question_id: int = Form(...) and answer: str = Form(''). Why Form and not a Pydantic body model?",
                "a": "The HTML form posts application/x-www-form-urlencoded fields, not a JSON body. Form(...) tells FastAPI where to read them and still validates the int, so 'question_id=abc' is a 422 before the handler. A body model would expect JSON and the form would fail. The same endpoint could accept both by choosing Form for the HTML route and a model for a JSON API - which is why there is a separate /api/answer route.",
            },
            {
                "q": "POST /coach/api/answer reads await request.json() and raises HTTPException(400) for a missing question_id. What does this lose compared with a Pydantic parameter?",
                "a": "It loses validation, docs and type safety: malformed JSON raises JSONDecodeError (500), int('abc') raises ValueError (500), and the manual check only covers the missing-key case. A model would produce a 422 with per-field locations and keep the handler to business logic. The 400 is not wrong, but it is inconsistent with FastAPI's own 422 convention.",
            },
            {
                "q": "Most coach handlers raise HTTPException(404, 'Topic not found') instead of returning a JSONResponse with 404. What is the difference?",
                "a": "HTTPException is integrated: FastAPI renders {'detail': 'Topic not found'} with the given status, and the route still appears in the docs with its possible error. A manually returned JSONResponse works too, but you must set the status yourself and you bypass response_model. Use the exception for errors, and JSONResponse for successful custom serialisation.",
            },
            {
                "q": "app/api/main.py applies access_guard as an HTTP middleware, not a Depends. Why?",
                "a": "Middleware wraps every request - pages, static files and API routes - before routing, which is what you want for a blanket local-only check. A dependency is per route and could be forgotten on a new endpoint. The middleware fails closed: remote access needs both ALLOW_REMOTE_UI=1 and a matching REMOTE_UI_TOKEN, and returns a JSON 403 otherwise.",
            },
        ],
        "exercise": (
            "Run the analogue. Then move the /topics/latest registration above /topics/{slug} and watch "
            "the output change. Then add a bound to limit (reject negatives) and explain why FastAPI "
            "would not do it for you without Query(ge=0)."
        ),
        "common_errors": [
            "Registering a dynamic route before a static one.",
            "Forgetting response_model and leaking internal fields.",
            "Assuming FastAPI validates responses without response_model.",
            "Taking Request and losing all validation.",
            "Blocking work in an async endpoint.",
            "Treating 422 as a server error.",
        ],
        "modifications": [
            "Add a Query-style bound to the analogue and watch limit=0 become a 422.",
            "Add a route that returns a list and a response_model that filters each item.",
            "Add a POST route with a body model and send a missing field.",
        ],
        "challenge": (
            "Rewrite /coach/api/answer with a Pydantic request model and a response_model, then list "
            "every status code it can return and the exact condition for each."
        ),
        "interview": [
            {"q": "Walk me through a FastAPI request from HTTP to handler.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does response_model do, and what happens without it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why 422 and not 400 for validation errors?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How does Depends work and how do you test it?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
}
