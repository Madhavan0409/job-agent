"""Deep-topic batch BQ: six project-track drills.

Written and verified independently of the other batches; ``deep_topics``
merges this module when it is present. Every ``implementation`` is
standard-library Python whose exact stdout is stored in ``expected_output``.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "proj-storytelling": {
        "depth": "full",
        "intro": (
            "In one sentence: a project story is an evidence chain - problem, constraint, "
            "decision, result, limitation - and the interviewer is grading how you think, not "
            "how many tools you can name. This lesson turns a feature list into that chain, "
            "scores both versions with runnable code, and shows the failure modes an "
            "interviewer will probe."
        ),
        "what": (
            "A 90-second answer with five stages: the problem and who had it, the approach and "
            "the one or two decisions that mattered, the implementation evidence (what you "
            "personally built), the measured result, and the limitation plus next step. Use 'I' "
            "for your own work, 'we' only for shared work, and never claim a metric you did not "
            "measure."
        ),
        "why": (
            "Interviewers meet dozens of candidates with the same stack. What differentiates is "
            "whether you can state a problem, defend a decision and be honest about evidence. A "
            "feature list is unfalsifiable; a story with a number and a limitation is checkable. "
            "The structure also protects you: if you cannot fill the result stage, you know "
            "exactly what is missing before the interview."
        ),
        "where": [
            "HR and screening rounds",
            "Hiring-manager project deep dive",
            "Portfolio README and demo",
            "Performance reviews and promotion cases",
        ],
        "how": [
            "Open with the problem and who had it - one sentence, no technology.",
            "State the constraint that made it non-trivial: time, data, cost, policy.",
            "Name one or two decisions and the alternative you rejected, with the reason.",
            "Give implementation evidence: what you built, and one bug with how you diagnosed it.",
            "Report the measured result with its method, or say 'not measured' explicitly.",
            "End with the limitation and a concrete next step.",
            "Use 'I' for your contribution and 'we' only when the work was genuinely shared.",
            "Stop at about 90 seconds and invite questions; depth belongs in the follow-ups.",
        ],
        "tradeoffs": [
            "Breadth vs depth: ten features skim; one decision explained deeply is remembered.",
            "Confidence vs honesty: an impressive metric vs 'not measured' - the latter survives follow-up questions.",
            "Technical detail vs accessibility: enough mechanism for an engineer, not a lecture for HR.",
            "Prepared skeleton vs spontaneity: structure keeps it tight, but it must not sound recited.",
            "'I' vs 'we': ownership vs credit-sharing - overclaiming is the usual failure, not modesty.",
            "One bug vs the whole journey: a single diagnostic story proves method better than a timeline.",
        ],
        "architecture": [
            "hook: one sentence of problem and user",
            "constraint: what made it non-trivial",
            "decision: one or two choices and the rejected alternative",
            "evidence: what you built and one bug you diagnosed",
            "result: a measured number, or an explicit 'not measured'",
            "limitation: what it does not do and the next step",
            "invitation: stop and let them ask",
        ],
        "worked_example": (
            "The runnable scorer gives the feature-list answer 15/100: one stage present "
            "(implementation), no numeric result, no limitation. The structured answer gets "
            "100/100: all five stages, a result containing real numbers, and a limitation. The "
            "one-liner collapses the same story to problem -> result, which is what you say when "
            "someone asks 'what was it?' before the interview starts. Notice that the scorer "
            "cannot tell whether the numbers are true - it only rewards their presence. Honesty "
            "is still your job."
        ),
        "skeleton": """STAGES = ["problem", "approach", "implementation", "result", "limitation"]

STORY = {
    "problem": "Global job feeds buried a Bengaluru fresher under senior and irrelevant roles.",
    "approach": "I scored every listing deterministically and kept hard eligibility blockers ahead of the score.",
    # TODO: add implementation, result and limitation
}


def score(story):
    # TODO: 15 points per stage, +15 for a numeric result, +10 for a limitation
    ...


def one_liner(story):
    # TODO: problem -> result in one sentence
    ...


print(score(STORY))
print(one_liner(STORY))
""",
        "implementation": """STAGES = ["problem", "approach", "implementation", "result", "limitation"]

FEATURE_LIST = {
    "implementation": "I used FastAPI, SQLite, Playwright and Ollama.",
}

STORY = {
    "problem": "Global job feeds buried a Bengaluru fresher under senior and irrelevant roles.",
    "approach": "I scored every listing deterministically and kept hard eligibility blockers ahead of the score.",
    "implementation": "Regex rules extract requirements with evidence; SQLite stores each score with its reasons.",
    "result": "On 375 live listings, 285 were hard-rejected and 0 were prepared instead of 25 irrelevant ones.",
    "limitation": "Free feeds are mostly global, so India coverage depends on key-gated sources.",
}


def score(story):
    present = [stage for stage in STAGES if story.get(stage, "").strip()]
    points = 15 * len(present)
    if story.get("result") and any(ch.isdigit() for ch in story["result"]):
        points += 15
    if story.get("limitation"):
        points += 10
    return min(100, points), present


def one_liner(story):
    return f"{story['problem'].rstrip('.')} -> {story['result'].rstrip('.')}"


for name, story in (("feature list", FEATURE_LIST), ("structured", STORY)):
    points, present = score(story)
    print(f"{name}: {points} ({len(present)}/5 stages)")
    print("  present:", present)
    print("  missing:", [stage for stage in STAGES if stage not in present])

print("one-liner:", one_liner(STORY))
""",
        "line_notes": [
            "STAGES is the contract: it is also the checklist you can rehearse against.",
            "The feature list has only 'implementation', so it cannot score above 15 - tools are not a story.",
            "The numeric-result bonus rewards evidence, not adjectives; the scorer cannot verify truth.",
            "The limitation bonus is deliberate: an honest boundary is part of understanding the system.",
            "present/missing are printed so the feedback names the missing stage instead of just a number.",
            "The one-liner is problem -> result, the shortest version that still has both ends of the story.",
        ],
        "expected_output": """feature list: 15 (1/5 stages)
  present: ['implementation']
  missing: ['problem', 'approach', 'result', 'limitation']
structured: 100 (5/5 stages)
  present: ['problem', 'approach', 'implementation', 'result', 'limitation']
  missing: []
one-liner: Global job feeds buried a Bengaluru fresher under senior and irrelevant roles -> On 375 live listings, 285 were hard-rejected and 0 were prepared instead of 25 irrelevant ones""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Thirty seconds into the answer the interviewer interrupts: 'so what did YOU do?' "
            "The story has been 'we' throughout and has no result. Diagnose by recording the "
            "answer, transcribing it and tagging every sentence with its stage and its owner. "
            "The tag table usually shows two real problems: stages 1-2 are missing (no problem, no "
            "constraint) and the ownership is false. Fix by rewriting with 'I' for your work, "
            "naming one decision and one number, and cutting everything that is not one of the "
            "five stages. A second failure is the opposite: a confident metric with no method - "
            "the follow-up 'how did you measure that?' is the diagnostic, and if you cannot "
            "answer it, remove the number rather than invent the method."
        ),
        "followups": [
            {
                "q": "How do you talk about a team project without overclaiming?",
                "a": "State the shared outcome once, then exactly what I owned: the module, the decision, the bug. I name teammates' work as theirs. An interviewer probes any 'we' that hides ownership, so precision is safer than either modesty or inflation.",
            },
            {
                "q": "What if the project has no measured result?",
                "a": "Say it plainly and give observed evidence instead: tests passing, a before/after latency I saw, a screenshot from the running app. Never convert 'it felt faster' into a percentage. A limitation plus a next measurement is a stronger ending than a made-up number.",
            },
            {
                "q": "How do you keep the answer to 90 seconds?",
                "a": "One sentence per stage, one bug, one number. I cut the stack list down to the two choices that mattered and move everything else to the follow-up. I rehearse out loud with a timer, because the written version is always shorter than the spoken one.",
            },
            {
                "q": "How do you reuse the same story for 'what was hardest'?",
                "a": "I zoom into the decision or bug stage and keep the rest as context: symptom, hypotheses, the evidence that eliminated them, the fix, the prevention. The 90-second version compresses that to one sentence; the follow-up expands it in the same order.",
            },
            {
                "q": "What changes for a non-technical interviewer?",
                "a": "Keep problem, decision, result and limitation; drop internals. I define the one technical term I keep, in one clause, and I connect the result to a decision someone could make. The HR round is testing communication and honesty, not the architecture.",
            },
        ],
        "spoken_answer": (
            "I would tell it as a chain. The problem: global job feeds buried a Bengaluru fresher "
            "under senior and irrelevant roles. The constraint: free feeds and no paid APIs. My "
            "approach was to score every listing deterministically, with hard eligibility blockers "
            "ahead of the score, so a senior or unpaid role cannot win on keywords. The implementation "
            "extracts requirements with evidence and stores each score with its reasons. On a live "
            "run of 375 listings, 285 were hard-rejected and I prepared zero rather than 25 irrelevant "
            "ones - the honest result, and the one I can defend. The limitation is that free feeds "
            "are mostly global, so India coverage depends on key-gated sources. Next I would add a "
            "labelled evaluation set for the scorer. That is the whole story in about a minute; the "
            "part I would most like to be asked about is the blocking rule."
        ),
        "project_drill": [
            {
                "q": "README.md's 'Why this exists' section starts with the problem and the trust issue, not the stack. Why is that the right opening for a project story?",
                "a": "It answers 'who had what problem' first, which is the only part an interviewer cannot get from your resume. The stack follows as a consequence of the approach. Leading with FastAPI/SQLite invites 'so what?'; leading with a problem invites 'how did you solve it?' - the story then has somewhere to go. See README.md.",
            },
            {
                "q": "The measured-results table reports 0 prepared applications on 375 scored listings. Why is that stronger than claiming 25?",
                "a": "Because it is measured and it matches the stated policy: the agent would rather report 0 than invent 25. It also shows the scoring hard-rejected 285 listings and prepared none below threshold. An interviewer trusts an unflattering number; a suspiciously perfect metric invites doubt. The limitation and next step follow naturally. See README.md, 'Measured results'.",
            },
            {
                "q": "app/materials/truthfulness.py flags unverifiable percentages and big user counts. How does that shape the way you tell the story?",
                "a": "It is the mechanical version of 'never claim a metric you did not measure'. If a document says 95% accuracy, the checker warns unless the profile backs it. In the story I say the same: name the measurement and its conditions, or say it was not measured. The guard exists because generated language drifts toward impressive numbers.",
            },
            {
                "q": "app/coach/evaluation.py weights structure at 10% and technical correctness at 35%. What does that say about a good project answer?",
                "a": "Structure helps but cannot carry an empty answer: the rubric caps thin answers even when the shape is right. The story framework is the 10%; the technical decision and the evidence are the 35%. That is why the story must contain a real mechanism and a real measurement, not just STAR labels.",
            },
            {
                "q": "README.md ends with a Limitations section before the roadmap. Why keep that in the public story?",
                "a": "A limitation you state yourself is a known boundary; one the interviewer discovers is a gap you hid. It also shows judgment: knowing what the system does not do is part of understanding it. The roadmap turns each limitation into a next step, which is exactly the ending a project story should have. See README.md, 'Limitations' and 'Roadmap'.",
            },
        ],
        "exercise": (
            "Run it. Then rewrite FEATURE_LIST into five one-line stages and rerun: predict the "
            "score before you run. Finally, cut the structured story to 90 seconds out loud and "
            "note which stage you dropped."
        ),
        "common_errors": [
            "Starting with the technology stack",
            "No measured result, or a result with no method",
            "Claiming a metric you never computed",
            "'We' for work you did alone",
            "Ending without a limitation or a next step",
            "Telling the whole five-minute story without pausing",
        ],
        "modifications": [
            "Add a 'bug' stage worth 10 points and rescore.",
            "Add a penalty for absolute words (always, never, 100%).",
            "Score a real paragraph from your resume and rewrite it to pass.",
            "Print the one-liner as a README bullet.",
        ],
        "challenge": (
            "Record a 90-second answer about one real project, transcribe it, tag every sentence "
            "with its stage and owner ('I'/'we'), then cut 30% and re-record. Compare both versions "
            "with the scorer and with a listener's one-sentence summary of what you built."
        ),
        "interview": [
            {"q": "Tell me about your most significant project.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What was the hardest technical decision you made?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why did you choose this stack?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-rag-qa": {
        "depth": "full",
        "intro": (
            "In one sentence: a document QA system is an extraction pipeline feeding a retrieval "
            "pipeline feeding a citation-checked answer, and the interview is won by knowing "
            "which stage failed. This drill builds the answer path - retrieve, cite, verify, "
            "refuse - with runnable code and exact output."
        ),
        "what": (
            "Grounded question answering over PDFs: per-page extraction that keeps page numbers, "
            "cleaning, structure-aware chunks with source metadata, retrieval, an answer that must "
            "cite the chunk it used, a post-generation check that the citation actually supports "
            "the claim, and refusal when nothing is retrieved. Evaluated with recall@k for "
            "retrieval and citation support for answers."
        ),
        "why": (
            "A fluent answer is not evidence of grounding. PDFs are layout, not text - columns, "
            "tables and scanned pages break naive extraction - and a model will happily answer "
            "from memory when retrieval fails. The project is valuable because every failure has a "
            "stage: extraction, chunking, retrieval, prompt or generation. The interviewer wants "
            "to see you measure the stage before changing the model."
        ),
        "where": [
            "Study notes over lecture PDFs",
            "Policy document Q&A with citations",
            "Contract review with page-level evidence",
            "Onboarding handbook search",
        ],
        "how": [
            "Extract text per page and keep the page number; log pages with zero text (scanned).",
            "Clean headers, footers and hyphenation; do not merge separate lines blindly.",
            "Chunk on headings or sentences; every chunk carries id, page and source.",
            "Retrieve top-k and keep the scores, so a miss is visible.",
            "Build a prompt with numbered chunks and an explicit refusal rule.",
            "Require a citation per claim and reject an answer whose citation was not retrieved.",
            "Verify support: does the cited chunk contain the claim's content? Entailment or a calibrated judge is the stronger check.",
            "Refuse when retrieval is empty or support is weak.",
            "Evaluate: labelled question -> relevant chunk id for recall@k; answers -> citation support rate.",
        ],
        "tradeoffs": [
            "Extractive answers are faithful by construction but read badly; generated answers are fluent but need citation checks.",
            "Small chunks retrieve precisely but lose context; large chunks keep context but dilute the match and cost tokens.",
            "Higher k raises recall and noise; a reranker buys precision back at latency.",
            "Lexical retrieval is exact and cheap but misses morphology; embeddings handle paraphrase but need a model and re-indexing.",
            "Page-level citations are checkable but coarse; sentence-level needs better chunk metadata.",
            "A token-overlap support check is cheap and deterministic but cannot detect a paraphrase that reverses meaning; entailment costs more and needs calibration.",
            "OCR covers scanned pages but adds cost and errors; skipping them silently is worse than either.",
        ],
        "architecture": [
            "offline: PDF -> per-page text -> clean -> chunks + (source, page) -> index",
            "online: question -> retrieve top-k -> evidence gate -> prompt -> answer + citation -> support check",
            "evaluation: labelled questions -> recall@k; answers -> citation validity and support rate",
        ],
        "worked_example": (
            "In the runnable code, 'meals capped' retrieves the expenses chunk but the model cites "
            "the laptop chunk, so the check rejects it even though the answer text is right. "
            "'password reset' retrieves and cites the VPN chunk, but the claim says 30 days while "
            "the chunk says 90, so support is 0% and it is rejected. 'where is the wifi code' "
            "retrieves nothing, so the system refuses instead of answering from memory. Three "
            "different failures, three different fixes: citation routing, claim faithfulness, and "
            "retrieval coverage."
        ),
        "skeleton": """CHUNKS = [{"id": "handbook.md#leave", "text": "Casual leave is 12 days a year."}]


def words(text):
    # TODO: lowercase tokens minus stopwords
    ...


def retrieve(query, k=2):
    # TODO: overlap score, rank by score then id, drop zero scores
    ...


def check(answer, cite, hits):
    # TODO: the cite must be in hits; measure claim support
    ...


print(check("Casual leave is 12 days a year.", "handbook.md#leave", retrieve("casual leave")))
""",
        "implementation": """import re

CHUNKS = [
    {"id": "handbook.md#leave", "text": "Casual leave is 12 days a year."},
    {"id": "handbook.md#laptop", "text": "Report a lost laptop within 24 hours."},
    {"id": "handbook.md#expenses", "text": "Meals are capped at 1200 INR per day."},
    {"id": "it.md#vpn", "text": "Reset your password every 90 days."},
]

STOP = {
    "a", "an", "are", "at", "day", "days", "every", "how", "in", "is", "many",
    "of", "per", "the", "to", "what", "within", "your",
}


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def retrieve(query, k=2):
    terms = set(words(query))
    scored = [(len(terms & set(words(chunk["text"]))), chunk) for chunk in CHUNKS]
    ranked = sorted((pair for pair in scored if pair[0]), key=lambda pair: (-pair[0], pair[1]["id"]))
    return [chunk for _, chunk in ranked[:k]]


CASES = [
    {"q": "how many casual leave days", "a": "Casual leave is 12 days a year.", "cite": "handbook.md#leave"},
    {"q": "lost laptop", "a": "Report a lost laptop within 24 hours.", "cite": "handbook.md#laptop"},
    {"q": "meals capped", "a": "Meals are capped at 1200 INR per day.", "cite": "handbook.md#laptop"},
    {"q": "password reset", "a": "Passwords expire after 30 days.", "cite": "it.md#vpn"},
    {"q": "where is the wifi code", "a": "Use the code on the router.", "cite": "it.md#vpn"},
]


def check(case):
    hits = retrieve(case["q"])
    ids = {chunk["id"]: chunk for chunk in hits}
    if not hits:
        return "refuse: no retrieved evidence"
    if case["cite"] not in ids:
        return f"reject: cited chunk not in top-{len(hits)}"
    claim = set(words(case["a"]))
    support = claim & set(words(ids[case["cite"]]["text"]))
    cover = len(support) / len(claim) if claim else 0.0
    if cover < 0.6:
        return f"reject: citation supports {cover:.0%} of the claim"
    return f"accept: citation supports {cover:.0%} of the claim"


for case in CASES:
    print(case["q"], "->", [c["id"] for c in retrieve(case["q"])])
    print(" ", check(case))
""",
        "line_notes": [
            "Ids are source#section: the citation and the debugging handle are the same string.",
            "Stopwords are removed so 'is' cannot win a match on its own.",
            "Ranking breaks ties by id, so the output is deterministic.",
            "The citation must come from the retrieved set: a model can cite a chunk it never received.",
            "Token overlap is a cheap support proxy, not entailment; it catches 30 vs 90 only because the numbers differ.",
            "The empty-retrieval branch refuses before any answer is generated.",
        ],
        "expected_output": """how many casual leave days -> ['handbook.md#leave']
  accept: citation supports 100% of the claim
lost laptop -> ['handbook.md#laptop']
  accept: citation supports 100% of the claim
meals capped -> ['handbook.md#expenses']
  reject: cited chunk not in top-1
password reset -> ['it.md#vpn']
  reject: citation supports 0% of the claim
where is the wifi code -> []
  refuse: no retrieved evidence""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports a wrong answer with a citation. Do not change k. Print, in this "
            "order: the query tokens, the retrieved ids with scores, the cited id, and the claim "
            "tokens that are absent from the cited chunk. If the cited id is not in the retrieved "
            "set, the model invented a pointer - force ids from the context and validate. If it is "
            "retrieved but support is low, the model ignored the context - tighten the instruction "
            "and add a support gate. If the right chunk was never retrieved, the bug is upstream: "
            "extraction, chunking or tokenisation. In the code above, 'meals capped' is a "
            "citation-routing bug, 'password reset' is a faithfulness bug, and 'wifi code' is a "
            "correct refusal. Fix the stage, then re-run every case and the labelled set."
        ),
        "followups": [
            {
                "q": "Why verify the citation after generation instead of trusting the prompt?",
                "a": "A prompt is a request, not a guarantee. Models cite plausible ids, cite chunks they never saw, or state a claim the chunk does not support. A post-check is deterministic and cheap for the pointer case, and it turns 'the model said so' into 'the model said so and the source contains it'. For the semantic case you need entailment or a judge, but the pointer check catches the most common failure first.",
            },
            {
                "q": "Why is refusal a required behaviour rather than a failure?",
                "a": "Because the alternative is a confident answer from parametric memory, which is indistinguishable from a grounded one to the user. Refusal keeps the failure visible and honest. The product metric is not 'answers everything' but 'answers correctly or escalates'. You tune the threshold on unanswerable questions, which is exactly why the evaluation set needs them.",
            },
            {
                "q": "How do you evaluate this system?",
                "a": "Two layers. Retrieval: labelled questions with expected chunk ids, measure recall@k and MRR. Generation: citation validity (the id exists and was retrieved), support (the chunk entails the claim) and answer relevance. Keep unanswerable questions in the set to test refusal. Report the layers separately: low answer score with high recall means the prompt or model; low recall means no prompt can help.",
            },
            {
                "q": "What breaks with scanned PDFs and tables?",
                "a": "Scanned pages yield no text, so they must be detected (empty page) and either OCR'd or excluded with a reason. Tables lose structure when flattened, so a row becomes a meaningless sentence; structure-aware extraction or a table-to-markdown step is needed. Both failures are upstream of retrieval and should be counted, not silently ignored.",
            },
            {
                "q": "Is 60% token overlap a good support threshold?",
                "a": "No - it is a cheap heuristic. It rejects contradictions only when the words differ (30 vs 90), and it accepts a paraphrase that shares vocabulary but reverses meaning ('not capped'). Calibrate any threshold against human labels, and prefer entailment or a judge for the real decision. The code uses overlap because it is deterministic and stdlib; the lesson is that the check's limits are part of the design.",
            },
        ],
        "spoken_answer": (
            "A document QA system is retrieval plus grounded generation, and I evaluate the two "
            "stages separately. Offline I extract text per page, clean it, chunk it with source and "
            "page metadata and index it. Online I retrieve the top-k chunks for the question, refuse "
            "if there is no evidence, otherwise answer only from the chunks and require a citation "
            "for every claim. Then I verify the citation: it must be one of the retrieved chunks, "
            "and the cited text must actually support the claim. In the lesson, one answer is "
            "rejected because it cites a chunk that was not retrieved, and another because the "
            "cited chunk says 90 days while the claim says 30. That is the point: the check catches "
            "what the prompt cannot guarantee. For evaluation I use recall@k on labelled questions "
            "for retrieval, and citation validity plus support for answers, with unanswerable "
            "questions to test refusal."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py returns a self-check with score=None when no judge model is available. How is that the same principle as refusing when retrieval is empty?",
                "a": "Both refuse to invent a number or an answer when the evidence is missing. A made-up score would look like progress; None plus a checklist is honest and actionable. In RAG the same rule says: no evidence, no answer, and show what was missing. See app/coach/evaluation.py, _self_check.",
            },
            {
                "q": "The rubric caps a thin answer at 25 even if it contains every keyword. What is the RAG analogue?",
                "a": "Citation presence is not support. A model can include the right chunk id and still say something the chunk does not support - high keyword coverage, low faithfulness. The cap is the same idea as the support check: a surface signal cannot rescue thin substance. See app/coach/evaluation.py, WEIGHTS and the caps in _legacy_rubric.",
            },
            {
                "q": "app/materials/truthfulness.py marks an unknown email as fail, not warn. Why so strict for a contact detail?",
                "a": "A wrong contact detail is not a style issue: the application goes to the wrong place or leaks someone else's address. Fail-closed is right when the cost is irreversible. Citation checking has the same shape: an unsupported high-stakes claim should block, while a missing optional detail can be a warning.",
            },
            {
                "q": "app/coach/coding.py runs submitted code in a child process with a 20s timeout and blocked imports. How does that change how you treat model output?",
                "a": "Model output is untrusted input: validate it, bound it, and run it where it cannot reach the system. In RAG the analogue is bounding the answer (max tokens), validating citations, and never executing what the model returns. The sandbox is best-effort isolation, not a proof, which is why the dangerous imports are blocked by policy as well. See app/coach/coding.py.",
            },
            {
                "q": "app/coach/coverage.py maps a skill like 'Retrieval recall' to the genai-rag-evaluation topic. Why keep that mapping explicit instead of embedding it in a prompt?",
                "a": "An explicit table is testable, auditable and cheap to update; a prompt instruction is opaque. The same reasoning applies to RAG metadata: keeping source and section on every chunk makes filtering and citation explicit instead of hoping the model remembers. Data structures beat prompt wishes. See app/coach/coverage.py.",
            },
        ],
        "exercise": (
            "Run it. Then change the fourth case's claim to 'Reset your password every 90 days' and "
            "explain why it is accepted. Then fix the third case by changing its citation, not its text."
        ),
        "common_errors": [
            "Blaming the LLM before checking retrieval",
            "Chunks without source metadata",
            "Treating a citation id as proof of support",
            "No unanswerable questions in the evaluation set",
            "Tuning k before looking at the scores",
            "Skipping scanned pages silently",
        ],
        "modifications": [
            "Add a page number to each chunk and print it in the citation.",
            "Add MRR next to recall@k.",
            "Add an unanswerable case and assert refusal.",
            "Replace token overlap with a number-agreement check and compare.",
        ],
        "challenge": (
            "Build a 20-question labelled set over three documents, measure recall@1/3 and citation "
            "support, then fix the weakest stage and prove the change with both metrics."
        ),
        "interview": [
            {"q": "How do you detect a retrieval failure vs a generation failure?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a RAG system?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is refusal important in a document assistant?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-production-saas": {
        "depth": "full",
        "intro": (
            "In one sentence: production readiness is a set of explicit failure policies - "
            "idempotency, bounded retries, shared quotas, tenant isolation, observability and a "
            "deploy gate - not a deployment step. This lesson makes the policies runnable and "
            "shows exactly which failure each one stops."
        ),
        "what": (
            "The non-model surface of an AI product: authentication and authorisation with tenant "
            "context, quotas and rate limits, idempotent writes, retry classification with "
            "backoff, timeouts, structured errors and logs, health checks, evaluation before "
            "rollout, backups and restore tests. The model is one dependency among many."
        ),
        "why": (
            "A demo has one user and no failures. A product has concurrent retries, duplicate "
            "submissions, one tenant seeing another's data, a 429 storm and a 3am page. These are "
            "not edge cases; they are the normal operating mode. Interviewers use 'make it "
            "production-ready' to see whether you think in failure modes and policies rather "
            "than features."
        ),
        "where": [
            "AI product engineering",
            "Platform work",
            "Internal tools with real users",
            "Any SaaS with a model call inside",
        ],
        "how": [
            "Give every request an id and every write an idempotency key derived from the payload.",
            "Classify errors: retry only transient ones (429, 503, timeout) with exponential backoff and jitter; never retry 400/401/403.",
            "Enforce quotas in a shared store; a per-process counter is a courtesy, not a limit.",
            "Put tenant_id on every row and filter it in every query; test cross-tenant access.",
            "Timeout every external call and fail with a typed error instead of hanging.",
            "Log events with ids, never secrets or full page bodies.",
            "Expose health and readiness; distinguish 'process up' from 'dependencies usable'.",
            "Gate model changes on an evaluation set; monitor quality, cost and latency.",
            "Back up, and actually restore once.",
        ],
        "tradeoffs": [
            "Idempotency vs exactly-once: a stored key and response is cheaper than a distributed transaction.",
            "Retry aggressiveness vs load: retries amplify an outage; jitter and a retry budget cap them.",
            "Strict quotas vs user experience: they protect cost and fairness, but a hard 429 at the wrong moment loses a user.",
            "Row-level tenant filter vs schema per tenant: cheaper vs a smaller blast radius.",
            "Fail open vs fail closed for the limiter: availability vs protection.",
            "Synchronous vs queued writes: latency vs durability.",
            "Build vs buy for auth and billing: control vs time to market.",
        ],
        "architecture": [
            "client -> authn -> tenant context -> quota -> endpoint",
            "endpoint -> validate -> idempotency store -> work -> persist -> respond",
            "external calls: timeout -> classify -> retry with backoff or fail typed",
            "observability: structured events -> metrics -> alerts",
            "release: evaluation set -> gate -> deploy -> monitor",
        ],
        "worked_example": (
            "The runnable gateway shows four policies. A 503 is retried once: 2 calls, 1 second "
            "waited. The same payload again is replayed from the idempotency store: 0 calls, the "
            "same response - so a double-click cannot create a second application. A 429 then a "
            "timeout is retried twice with 1s + 2s: 3 calls, 3 seconds. A 400 returns immediately: "
            "retrying a bad request only wastes load. Total calls = 6, and every number is "
            "deterministic."
        ),
        "skeleton": """RETRYABLE = {"429", "503", "timeout"}


class Gateway:
    def __init__(self):
        self.responses = {}
        self.calls = 0

    def send(self, payload, errors=()):
        # TODO: replay when this payload was already accepted
        # TODO: retry only RETRYABLE errors with exponential backoff
        ...


gateway = Gateway()
print(gateway.send({"job": 42}, ("503",)))
print(gateway.send({"job": 42}))
""",
        "implementation": """import hashlib
import json

RETRYABLE = {"429", "503", "timeout"}


def request_key(payload):
    body = json.dumps(payload, sort_keys=True).encode()
    return hashlib.sha256(body).hexdigest()[:8]


class Gateway:
    def __init__(self):
        self.responses = {}
        self.calls = 0

    def send(self, payload, errors=()):
        key = request_key(payload)
        if key in self.responses:
            return self.responses[key], 0, "replayed idempotency key"
        waited = 0
        for attempt, error in enumerate((*errors, None), start=1):
            self.calls += 1
            if error is None:
                self.responses[key] = f"accepted-{key}"
                return self.responses[key], attempt, f"waited {waited}s"
            if error not in RETRYABLE:
                return f"rejected-{error}", attempt, "not retryable"
            waited += 2 ** (attempt - 1)
        return "dead-letter", len(errors) + 1, f"waited {waited}s"


gateway = Gateway()
payload = {"job": 42, "resume": "v3"}
print("transient:", gateway.send(payload, ("503",)))
print("duplicate:", gateway.send(payload))
print("limited:", gateway.send({"job": 43}, ("429", "timeout")))
print("bad request:", gateway.send({"job": 44}, ("400",)))
print("calls:", gateway.calls)
""",
        "line_notes": [
            "The key is derived from the payload, not from the attempt: a retry of the same request must not create a new row.",
            "The response is stored with the key, so a replay returns the original result instead of redoing the work.",
            "Only transient errors consume an attempt; a 400 is a permanent answer.",
            "Backoff is 1s, 2s, 4s: exponential in the attempt number.",
            "calls counts real work, so the duplicate visibly costs zero.",
            "In a real service the store is a unique constraint in the database, not a dict, so concurrent duplicates are safe.",
        ],
        "expected_output": """transient: ('accepted-169a9848', 2, 'waited 1s')
duplicate: ('accepted-169a9848', 0, 'replayed idempotency key')
limited: ('accepted-07f70efd', 3, 'waited 3s')
bad request: ('rejected-400', 1, 'not retryable')
calls: 6""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports two identical applications. The logs show two requests with different "
            "idempotency keys because the client generated a fresh key per attempt, so the server "
            "saw them as different writes. Diagnose by hashing the request payload for both and "
            "comparing: same payload, different keys. Fix at the source - derive the key from the "
            "payload, or reuse a client key across retries - and make the store a unique "
            "constraint so a race cannot insert twice. Then check the retry policy: if the first "
            "request timed out after the write succeeded, the retry is exactly the expected "
            "duplicate, which is why idempotency is the fix and 'retry less' is not. Finally add a "
            "test that sends the same payload twice and asserts one row."
        ),
        "followups": [
            {
                "q": "Why is idempotency better than exactly-once delivery?",
                "a": "Exactly-once across a network is effectively impossible without distributed transactions; at-least-once plus an idempotent handler is achievable. The client may retry after a timeout even though the write succeeded, so the server must recognise the duplicate by key and return the stored response. That gives exactly-once semantics at the API boundary without a two-phase commit.",
            },
            {
                "q": "Which errors do you retry and which never?",
                "a": "Retry 429, 503, timeouts and connection resets - they are transient and the request is unchanged. Never retry 400, 401, 403, 404 or 422: the request or credentials are wrong, and retrying only adds load. 409 needs a decision, not a blind retry. Bound the attempts, add jitter, and honour Retry-After when the server sends it.",
            },
            {
                "q": "How do you isolate tenants?",
                "a": "Carry tenant_id in the authenticated context, set it on every row, filter every query, and test that tenant A cannot read tenant B's id - including through list endpoints, exports and background jobs. Schema-per-tenant reduces the blast radius but multiplies migrations. Row-level security is cheaper, but one missed filter is a breach, so it needs tests and a central query helper rather than discipline.",
            },
            {
                "q": "Why is a per-process token bucket not a quota?",
                "a": "Each worker has its own counter, so N workers allow N times the limit, and a restart resets it. It is politeness toward a target, useful for crawlers, but not a contract. A quota needs shared state - a database row or an atomic increment - and one enforcement point every instance goes through. The repo's crawler throttle is the politeness kind, not a global quota.",
            },
            {
                "q": "What would you monitor for this AI product?",
                "a": "Four layers: infrastructure (latency, error rate, saturation), product (runs started, applications prepared, approvals), model quality (score distribution, refusal rate, evaluation delta after a change) and cost (tokens per run, cost per successful outcome). Alert on symptoms users feel - error spikes, p95 latency, quality regression - not every log line. Keep an event trail with request ids so an alert leads to the exact request.",
            },
        ],
        "spoken_answer": (
            "Production readiness is a set of failure policies, not a deployment. The first is "
            "idempotency: every write carries a key derived from its payload, and the response is "
            "stored with the key, so a retry after a timeout returns the original result instead of "
            "creating a duplicate. The second is retry classification: only 429, 503 and timeouts "
            "are retried, with exponential backoff and jitter; a 400 is returned immediately. The "
            "third is shared quotas - a per-process bucket is politeness, not a limit. Then tenant "
            "isolation on every query, timeouts on every call, structured logs without secrets, "
            "health checks, an evaluation gate before a model change, and backups you have "
            "actually restored. In the lesson, four scenarios produce six calls: the duplicate "
            "costs zero, and the bad request is never retried. That is what 'production' means in "
            "a code review."
        ),
        "project_drill": [
            {
                "q": "app/apply/policy.py defaults to manual_only and requires every condition before automated submission. Why deny by default?",
                "a": "Because the dangerous action is irreversible and the safe default is cheap. Automated submission needs an authorised domain, live mode, a score threshold, verification and eligibility; if any input is missing the policy fails closed. Default-allow would mean a config mistake submits applications. The same logic applies to production feature flags. See app/apply/policy.py.",
            },
            {
                "q": "policy_for matches the longest domain suffix rather than an exact host. Why?",
                "a": "Policy is usually per platform, not per subdomain: in.indeed.com should inherit indeed.com's rule. Longest-suffix matching handles subdomains while letting a more specific entry override a broader one. Exact match would silently fall through to the default for every subdomain; a naive endswith would let evil-indeed.com match indeed.com, which is why the code checks host == candidate or host.endswith('.' + candidate).",
            },
            {
                "q": "policy.py lets localhost submit even when live submission is disabled. Is that a hole?",
                "a": "It is scoped to the local ATS harness: loopback cannot reach a third party, and the point is to test the browser mechanics end to end. The risk would be a misconfigured host or a redirect out of localhost, which is why the host is parsed from the URL rather than string-prefix checked. It is a deliberate, documented test affordance, not a bypass of the live policy.",
            },
            {
                "q": "app/server.py binds 127.0.0.1 by default and the README says non-loopback clients are refused unless ALLOW_REMOTE_UI is set. Why is that a production decision?",
                "a": "A local dashboard holds candidate PII and the approval queue; exposing it on 0.0.0.0 by default would leak both to the network. Loopback is the secure default, and remote access is opt-in with a token. It is the same principle as deny-by-default policy: the user must ask for the risky mode. See app/server.py and README.md.",
            },
            {
                "q": "app/discovery/base.py throttles each HttpClient to requests_per_second. Why is that politeness rather than a quota?",
                "a": "It is per process and per client: two workers double the rate, a restart resets it, and there is no shared counter or 429 handling. It protects the target from this crawler, which is good manners and part of robots.txt respect. A real quota is enforced where all callers meet - server side or in a shared store - and answers 429 with Retry-After. See app/discovery/base.py, _throttle.",
            },
        ],
        "exercise": (
            "Run it. Then add 400 to RETRYABLE and explain the output change. Then make the "
            "idempotency key depend on the attempt number and show how the duplicate becomes a "
            "second accepted write."
        ),
        "common_errors": [
            "Retrying non-transient errors",
            "Calling per-process limits quotas",
            "Generating the idempotency key per attempt",
            "Filtering tenants only in the UI",
            "Logging secrets or full request bodies",
            "No timeout on model calls",
            "Deploying a model change without an evaluation gate",
        ],
        "modifications": [
            "Add jitter to the backoff and print the delays.",
            "Add a circuit breaker that opens after three failures.",
            "Add a token bucket and show two workers exceeding the intended rate.",
            "Return a typed error object instead of a string.",
        ],
        "challenge": (
            "Design the failure policy for one endpoint of an AI product - idempotency, retries, "
            "quota, tenant isolation and the one alert - then implement the smallest version and "
            "test the duplicate and the retry storm."
        ),
        "interview": [
            {"q": "What makes an AI app production-ready?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle retries and idempotency?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you isolate tenants in a SaaS?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-resume-screening": {
        "depth": "full",
        "intro": (
            "In one sentence: a resume screener is per-field extraction with provenance and "
            "confidence, a requirement match with named reasons, and a verdict that routes "
            "uncertainty to a human instead of averaging it away. This lesson builds that "
            "pipeline and shows why one score is not an explanation."
        ),
        "what": (
            "Parse resumes into validated fields (email, phone, years, skills) with a confidence "
            "per field, match them against a job description split into required and preferred, "
            "produce a verdict with reasons, and rank only within a policy. Low confidence goes "
            "to review; a disclosed hard requirement that fails is a rejection; an unknown is "
            "'verify', not a guess."
        ),
        "why": (
            "Resumes are heterogeneous, noisy and personal. Different fields have different "
            "costs - a wrong email breaks contact, a missing skill loses a candidate - so one "
            "aggregate accuracy hides the failure that matters. Recruiters need explanations they "
            "can defend, candidates need a reason, and the data is PII. Fairness and privacy are "
            "requirements, not polish."
        ),
        "where": [
            "ATS intake",
            "Talent matching",
            "Internal mobility",
            "Screening support with human review",
        ],
        "how": [
            "Extract per field and keep the source snippet.",
            "Validate format and range, and cross-check fields (years vs dates, phone digits).",
            "Split the job description into required and preferred before matching.",
            "Match with a canonical skill dictionary and synonyms; keep the evidence.",
            "Score with named components and apply hard blockers separately.",
            "Route: reject only on a disclosed hard failure; verify on unknown; eligible when the required evidence is present.",
            "Evaluate per field (exact match, set precision/recall) and per ranking (precision@k, recall).",
            "Exclude protected attributes, keep PII local, and set a retention period.",
        ],
        "tradeoffs": [
            "Rules vs models: explainability and precision vs variety and recall.",
            "Recall vs precision: a false negative loses a candidate; a false positive costs review time. In hiring, lean recall.",
            "One threshold vs per-field thresholds: simplicity vs correctness.",
            "Verdict vs rank only: a verdict is actionable but encodes policy; a rank is neutral but hides it.",
            "Store raw text vs fields: re-parsing vs PII exposure.",
            "Strict hard requirements vs fairness: a real constraint can still be applied inconsistently.",
        ],
        "architecture": [
            "upload -> page-tagged text -> clean -> segmentation -> per-field extractors -> validators -> candidate record with confidence",
            "job description -> required/preferred split -> requirements",
            "match -> named scores -> blockers -> verdict + reasons",
            "review queue for low confidence and unknowns",
            "evaluation: per-field metrics + ranking metrics; privacy boundary",
        ],
        "worked_example": (
            "In the runnable code, Asha's four fields are all valid: 4/4 accuracy. Ravi's email "
            "lacks a TLD, so the validator drops its confidence to 0.18 and flags review; his "
            "phone does not match the pattern at all, so it is absent with 0.00 confidence; years "
            "and skills are correct, so field accuracy is 2/4. A single '50%' would hide that the "
            "email and phone - the two fields that break contact - are the failures. The review "
            "queue names them."
        ),
        "skeleton": """SKILLS = ["Python", "SQL", "Power BI"]


def extract(text):
    # TODO: regex email/phone/years, dictionary skills
    # TODO: return {field: {"value": ..., "confidence": ..., "review": ...}}
    ...


print(extract("Email: a@b.com\\nSkills: Python, SQL"))
""",
        "implementation": r"""import re

RESUMES = {
    "asha": '''Name: Asha Rao
Email: asha.rao@example.com
Phone: +91 98765 43210
Experience: 2 years
Skills: Python, SQL, Power BI''',
    "ravi": '''Name: Ravi K
Email: ravi.k@example
Phone: 98765
Experience: 12 years
Skills: Python, Excel''',
}

SKILLS = ["Python", "SQL", "Power BI", "Excel", "FastAPI"]
BASE = {"email": 0.9, "phone": 0.8, "years": 0.7, "skills": 0.6}


def valid_email(value):
    return bool(re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.]+", value))


def valid_phone(value):
    return len(re.sub(r"\D", "", value)) == 12


def valid_years(value):
    return 0 <= int(value) <= 40


def extract(text):
    email = re.search(r"[\w.+-]+@[\w.-]+", text)
    phone = re.search(r"\+?\d[\d\s-]{8,}\d", text)
    years = re.search(r"(\d+)\s+years?", text)
    found = [skill for skill in SKILLS if skill.lower() in text.lower()]
    raw = {
        "email": (email.group(0) if email else None, valid_email(email.group(0)) if email else False),
        "phone": (phone.group(0) if phone else None, valid_phone(phone.group(0)) if phone else False),
        "years": (years.group(1) if years else None, valid_years(years.group(1)) if years else False),
        "skills": (found, len(found) >= 2),
    }
    result = {}
    for name, (value, ok) in raw.items():
        if value is None:
            confidence = 0.0
        elif ok:
            confidence = BASE[name]
        else:
            confidence = BASE[name] * 0.2
        result[name] = {"value": value, "confidence": round(confidence, 2), "review": not ok}
    return result


TRUTH = {
    "asha": {"email": "asha.rao@example.com", "phone": "+91 98765 43210", "years": "2", "skills": ["Python", "SQL", "Power BI"]},
    "ravi": {"email": "ravi.k@example.com", "phone": "+91 98765 43210", "years": "12", "skills": ["Python", "Excel"]},
}

for name, text in RESUMES.items():
    print(name)
    fields = extract(text)
    for field, row in fields.items():
        flag = "review" if row["review"] else "ok"
        print(f"  {field}: {row['value']} ({row['confidence']:.2f}, {flag})")
    correct = sum(1 for field, row in fields.items() if row["value"] == TRUTH[name][field])
    print(f"  field accuracy: {correct}/{len(fields)}")
""",
        "line_notes": [
            "Each field has its own base confidence; validation multiplies it down, never up.",
            "An absent value has confidence 0.0, not a small number: absence is not weak evidence.",
            "Skills are a set, so evaluation needs set overlap, not string equality.",
            "The review flag is about confidence, not correctness: a correct value can still need a human.",
            "The truth table is what turns confidence into accuracy - otherwise the number is a feeling.",
        ],
        "expected_output": """asha
  email: asha.rao@example.com (0.90, ok)
  phone: +91 98765 43210 (0.80, ok)
  years: 2 (0.70, ok)
  skills: ['Python', 'SQL', 'Power BI'] (0.60, ok)
  field accuracy: 4/4
ravi
  email: ravi.k@example (0.18, review)
  phone: None (0.00, review)
  years: 12 (0.70, ok)
  skills: ['Python', 'Excel'] (0.60, ok)
  field accuracy: 2/4""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A strong candidate is ranked last. Do not lower the threshold. Print the extracted "
            "fields with confidence and the raw snippets. Common causes, in order: (1) two-column "
            "PDF text interleaves headings and content, so the skills section never matches - fix "
            "extraction, not scoring; (2) a skill is spelled 'PowerBI' and the dictionary only has "
            "'Power BI' - add the synonym; (3) the years regex reads a graduation year as "
            "experience - cross-check against date ranges; (4) a missing field is scored as zero "
            "instead of routed to review - a policy bug that silently rejects. Each cause has a "
            "different fix; the printed field table tells you which one you have."
        ),
        "followups": [
            {
                "q": "How do you evaluate a resume screener?",
                "a": "Two levels. Extraction: a labelled set with per-field truth - exact match for ids, set precision/recall for skills, tolerance for years - reported per field, not averaged. Ranking: for each job, does the top-k contain the candidates a human would shortlist? Precision@k and recall. Then sub-group checks to see whether errors concentrate on one resume format or background. The gap between the levels tells you whether to fix parsing or matching.",
            },
            {
                "q": "Why per-field confidence instead of one score?",
                "a": "Because the fields fail differently and the actions differ: a bad email needs review, a missing skill may need another source, a wrong year is a parsing bug. A single score averages a recoverable miss with an unrecoverable one. Per-field confidence also tells you where to spend review time and where to improve the extractor.",
            },
            {
                "q": "How do you avoid bias from protected attributes?",
                "a": "Do not extract them, and do not use proxies - name, gender, age, nationality, photo, marital status, or college prestige as a proxy. Match on job-relevant evidence only, test outcomes across groups, and keep a human decision with a written reason. Removing the attribute from the model is necessary but not sufficient if a proxy remains.",
            },
            {
                "q": "What do you do when a field is missing?",
                "a": "Mark it unknown and route to review, or make the verdict 'potentially eligible - verify'. Absence of evidence is not a failed requirement: a resume may simply not mention a skill. Only a disclosed hard requirement that the candidate explicitly fails justifies rejection. That is the eligibility design in app/domain/eligibility.py.",
            },
            {
                "q": "Why keep the raw resume text if you already store structured fields?",
                "a": "So you can re-parse with a better extractor and audit a decision. The cost is PII retention, so keep it local, encrypt it at rest if it leaves the machine, set a retention period, and log redacted. Store fields with provenance for the decision, raw text for the audit, and delete both on schedule.",
            },
        ],
        "spoken_answer": (
            "A resume screener has two jobs: extract trustworthy fields and rank with reasons. I "
            "extract email, phone, years and skills, validate each one, and keep a confidence per "
            "field. Validation only lowers confidence - a malformed email drops to 0.18 and goes to "
            "review; a missing phone is 0.00, not a guess. Then I split the job description into "
            "required and preferred, match with a canonical skill dictionary, and produce a verdict "
            "with named reasons: reject only on a disclosed hard failure, verify on unknown, "
            "eligible when the required evidence is present. I evaluate extraction per field and "
            "ranking separately. The demo shows why: the aggregate could look like 50%, but the "
            "failures are exactly the contact fields, which one number would have hidden. Privacy "
            "and fairness are part of the design: no protected attributes, local PII, a retention "
            "policy, and a human decision with a written reason."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py gives every extracted value a status (disclosed / not_disclosed / ambiguous) and an evidence snippet. Why is that better than defaulting a missing CGPA to 0?",
                "a": "Zero is a value that looks like a disclosed failure; not_disclosed says 'unknown' and keeps the evidence for the human. The difference changes the verdict: a missing CGPA should be 'verify', a disclosed 6.0 against a 7.0 requirement is a fail. The evidence snippet also makes the field debuggable without re-reading the PDF. See app/domain/requirements.py, Field.",
            },
            {
                "q": "split_required_preferred stops '3+ years preferred' from becoming a hard rejection. What is the screening analogue?",
                "a": "Classify every requirement before applying it: required, preferred, or unknown. Only required and disclosed failures block; preferred is a ranking note; unknown routes to verify. Without that split, a nice-to-have becomes a silent filter that rejects qualified candidates - the same bug at a different layer.",
            },
            {
                "q": "app/materials/truthfulness.py fails when a document contains an email that is not the profile's. How does that protect the candidate?",
                "a": "It makes an invented or leaked contact detail impossible to ship silently. A wrong email is not cosmetic: it sends the application to a stranger or loses it. Fail-closed on identity fields is the right default, and the same logic argues for validating the email you extract from a resume rather than trusting the regex.",
            },
            {
                "q": "config/profile.yaml is the single source of candidate facts and empty fields stay empty. Why not let the parser fill the gaps?",
                "a": "Because a parser's guess is not a fact. Empty means unknown and becomes an approval question; a filled guess becomes an invented phone number on an application. The profile is the boundary between extraction and invention, and the truthfulness checker enforces it. See config/profile.yaml and app/materials/truthfulness.py.",
            },
            {
                "q": "app/coach/evaluation.py reports five dimension scores and a weighted total instead of one number. How does that mirror per-field confidence?",
                "a": "Both expose where the result came from: a low total with one weak dimension tells you what to fix, while a single number only says 'bad'. The difference is that the rubric's dimensions are weighted by policy, while field confidences are per-extraction. In both cases the breakdown is the explanation. See app/coach/evaluation.py.",
            },
        ],
        "exercise": (
            "Run it. Then add a skills truth of ['Python', 'Excel', 'SQL'] for Ravi and compute "
            "set precision/recall instead of equality. Explain why the exact-match accuracy was "
            "misleading."
        ),
        "common_errors": [
            "One aggregate accuracy",
            "Rejecting on a missing (not disclosed) field",
            "Extracting protected attributes",
            "Storing resumes forever",
            "Treating a regex match as validated",
            "No explanation next to a rank",
        ],
        "modifications": [
            "Add a synonym map (PowerBI -> Power BI) and re-run.",
            "Add a review_queue list and print it.",
            "Add a disclosed hard requirement (B.Tech only) and a candidate who fails it.",
            "Compute precision@1 for a small ranking.",
        ],
        "challenge": (
            "Take three realistic resumes and a job description, define the truth per field, and "
            "report extraction accuracy, ranking precision@1 and one fairness check. Then fix the "
            "largest error and prove it."
        ),
        "interview": [
            {"q": "How would you build and evaluate a resume screener?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep a ranking explainable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What fairness and privacy concerns does this raise?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-chat-memory": {
        "depth": "full",
        "intro": (
            "In one sentence: memory is a budgeted policy - what to keep as slots, what to "
            "compress into a summary, what to retrieve, and what to forget - not an ever-growing "
            "list of turns. This lesson implements the layers, measures the token budget, and "
            "shows a stale summary contradicting a fresh fact."
        ),
        "what": (
            "Layered conversation memory: a recent-turn window, a rolling summary of older turns, "
            "explicit slots (facts that must survive), and retrieval of older details when a "
            "query needs them. Each layer has a write policy, a read priority and a budget."
        ),
        "why": (
            "Full history grows cost linearly and degrades instruction following: the model "
            "attends to stale or irrelevant text. Summaries lose details, slots can contradict "
            "the summary, and retrieval can bring back the wrong memory. Multi-turn behaviour is "
            "where these bugs live, so it has to be tested turn by turn - a single prompt test "
            "proves nothing."
        ),
        "where": [
            "Support assistant that remembers the customer's plan",
            "Personal tutor that remembers goals",
            "Job-search agent that remembers constraints",
            "Any chat product with more than one session",
        ],
        "how": [
            "Classify each turn: slot update, episode, or noise.",
            "Write slots explicitly with a timestamp and source; on conflict, decide (latest wins, or ask).",
            "Append episodes; when the window overflows, summarise the oldest turns and keep ids.",
            "Build the prompt in priority order: system, slots, summary, recent window, retrieved memories.",
            "Enforce a token budget by allocating to the head first, then recent turns, then retrieval.",
            "Retrieve old details by overlap only when the question needs them.",
            "Test correction, contradiction, recall after the window, deletion and budget overflow.",
        ],
        "tradeoffs": [
            "Summary fidelity vs tokens: a shorter summary costs less and loses the detail that mattered.",
            "Slots vs free text: slots are reliable but need a schema; free text is flexible but forgettable.",
            "Recency vs relevance: a recent turn may be small talk; an old one may be the constraint.",
            "Remember everything vs privacy and retention.",
            "Auto-update vs ask on conflict: smooth vs safe.",
            "Re-summarise (cost, drift) vs append-only (cheap, stale).",
        ],
        "architecture": [
            "turn -> classifier -> slot write or episode append",
            "window overflow -> summarise oldest -> summary",
            "question -> prompt builder: system + slots + summary + window + retrieved",
            "budget allocator -> final prompt",
            "storage: turns, slots, summary, embeddings; retention policy",
        ],
        "worked_example": (
            "In the runnable code, six turns leave a window of three and a summary of the first "
            "three. The city slot says Bengaluru after 'I moved', but the append-only summary still "
            "says 'I live in Chennai' - both appear in the prompt, so the model can follow either. "
            "The budget of 42 tokens keeps the system line, the two facts, the 24-token summary and "
            "only the latest turn (39 tokens); the earlier turns are dropped by recency, not by "
            "relevance. That is the whole memory problem in one printout: the layers disagree, and "
            "the budget decides what survives."
        ),
        "skeleton": """class ChatMemory:
    def __init__(self, window=3, budget=40):
        self.turns, self.summary, self.facts = [], "", {}

    def user(self, text):
        # TODO: extract slots, append the turn, trim and summarise
        ...

    def prompt(self):
        # TODO: system + facts + summary + recent turns, within budget
        ...


memory = ChatMemory()
memory.user("I live in Chennai.")
memory.user("I moved to Bengaluru.")
print(memory.facts, memory.prompt())
""",
        "implementation": r"""import re

SYSTEM = "You are a job-search assistant."
STOP = {"a", "an", "and", "at", "for", "i", "in", "is", "my", "of", "on", "the", "to", "with"}


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


class ChatMemory:
    def __init__(self, window=3, budget=42):
        self.window = window
        self.budget = budget
        self.turns = []
        self.summary = ""
        self.facts = {}

    def _remember(self, text):
        patterns = {
            "city": r"(?:i live in|i moved to|my city is)\s+([A-Za-z]+)",
            "target": r"(?:i want|my target is)\s+([A-Za-z ]+?)(?:\.|$)",
        }
        for slot, pattern in patterns.items():
            match = re.search(pattern, text, re.I)
            if match:
                self.facts[slot] = match.group(1).strip()

    def user(self, text):
        self._remember(text)
        self.turns.append("user: " + text)
        self._trim()

    def bot(self, text):
        self.turns.append("bot: " + text)
        self._trim()

    def _trim(self):
        while len(self.turns) > self.window:
            old = self.turns.pop(0)
            self.summary = (self.summary + " " + old.split(": ", 1)[1]).strip()

    def prompt(self):
        head = [f"system: {SYSTEM}"]
        head += [f"fact: {slot}={value}" for slot, value in self.facts.items()]
        if self.summary:
            head.append("summary: " + self.summary)
        used = sum(len(line.split()) for line in head)
        kept = []
        for line in reversed(self.turns):
            cost = len(line.split())
            if used + cost > self.budget:
                break
            kept.append(line)
            used += cost
        return head + list(reversed(kept)), used


memory = ChatMemory()
memory.user("I live in Chennai and I want GenAI roles.")
memory.bot("Noted. I will look for GenAI roles.")
memory.user("I moved to Bengaluru last month.")
memory.bot("Updated your city.")
memory.user("What should I study next?")
memory.bot("Start with retrieval evaluation.")

print("window:", memory.turns)
print("summary:", memory.summary)
print("facts:", memory.facts)
prompt, used = memory.prompt()
print(f"prompt ({used}/{memory.budget} tokens):")
for line in prompt:
    print(" ", line)
""",
        "line_notes": [
            "The window bounds recent turns; the summary is append-only, which is cheap and goes stale.",
            "Slots are overwritten on update - the latest value wins, with no history kept here.",
            "The prompt is assembled in priority order; the budget trims from the least important end.",
            "Counting words is a proxy for tokens; a real system uses the model's tokenizer.",
            "The stale summary is visible on purpose: it is the bug the debugging case fixes.",
        ],
        "expected_output": """window: ['bot: Updated your city.', 'user: What should I study next?', 'bot: Start with retrieval evaluation.']
summary: I live in Chennai and I want GenAI roles. Noted. I will look for GenAI roles. I moved to Bengaluru last month.
facts: {'city': 'Bengaluru', 'target': 'GenAI roles'}
prompt (39/42 tokens):
  system: You are a job-search assistant.
  fact: city=Bengaluru
  fact: target=GenAI roles
  summary: I live in Chennai and I want GenAI roles. Noted. I will look for GenAI roles. I moved to Bengaluru last month.
  bot: Start with retrieval evaluation.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After the user moves, the assistant answers 'You live in Chennai'. Print the full "
            "prompt and locate every occurrence: the slot says Bengaluru, the summary says "
            "Chennai. The summary is append-only and was never rewritten. Do not raise the budget "
            "or reorder at random. Fix the write policy: regenerate the summary from current "
            "slots, mark superseded lines, or filter summary sentences contradicted by a slot "
            "before building the prompt. Then add a regression test: update a slot, build the "
            "prompt, assert the old value is absent. A second bug to check is budget starvation - "
            "filling from the end can drop the system line and the facts entirely, so allocate to "
            "the head first."
        ),
        "followups": [
            {
                "q": "Why not just keep the full history?",
                "a": "Cost grows with every turn, latency grows, and long contexts degrade instruction following - the model attends to stale or irrelevant text. A bounded window plus summary plus slots keeps the prompt small and the important facts sharp. The full history can still live in storage and be retrieved when needed.",
            },
            {
                "q": "What do you store as slots versus summary?",
                "a": "Slots are facts that must survive exactly: name, city, goals, constraints, preferences - anything a later answer depends on being right. The summary is narrative context: what was asked, decided and tried. If a detail must never be wrong, make it a slot with a source; if it only helps the model follow the thread, summarise it.",
            },
            {
                "q": "How do you handle a contradiction between a slot and the summary?",
                "a": "The slot wins because it is explicit and current, but the summary must not silently disagree in the prompt. Either rewrite the summary from the slots, mark the old sentence as superseded, or filter contradicted sentences at build time. On a user conflict ('actually I still live in Chennai'), ask instead of guessing.",
            },
            {
                "q": "How do you evaluate memory?",
                "a": "Multi-turn scenarios with expected behaviour: a fact stated in turn 2 is used in turn 8; a correction replaces the old value; an irrelevant old turn is not dragged in; a deletion removes it from the prompt. Score fact recall, contradiction rate, prompt tokens and answer quality with and without memory. Single-prompt tests cannot catch any of this.",
            },
            {
                "q": "What about privacy and forgetting?",
                "a": "Memory is personal data: define retention per layer, support deletion by user and by fact, and keep PII out of summaries where possible. 'Remember everything' is a liability. The right default is to store what the product needs, with an expiry and an explicit delete path, and to log prompts without secrets.",
            },
        ],
        "spoken_answer": (
            "I treat memory as a budgeted policy with layers. The recent window keeps the last few "
            "turns verbatim. A rolling summary compresses older turns. Explicit slots hold facts "
            "that must stay exact - city, target role, constraints - and they are overwritten on "
            "update. When a question needs something old, I retrieve it rather than keeping "
            "everything. The prompt is built in priority order: system, slots, summary, recent "
            "turns, retrieval, and a token budget trims from the least important end. The lesson "
            "shows the classic bug: the slot says Bengaluru, but the append-only summary still says "
            "Chennai, so the prompt contains both and the model can pick the stale one. The fix is "
            "a write policy - rewrite or filter the summary against the slots - plus a regression "
            "test that asserts the old value is gone. And I test multi-turn scenarios, because a "
            "single prompt cannot show any of this."
        ),
        "project_drill": [
            {
                "q": "app/coach/progress.py implements an SM-2 variant with interval, ease and due_at per revision item. How is that a memory policy across sessions?",
                "a": "It decides what to bring back and when: a weak item resets to one day and loses ease, a strong one expands the interval up to 120 days. That is retrieval by schedule instead of similarity, and it keeps long-term state outside the prompt. The same design question applies to chat memory: what deserves to persist, and when should it resurface. See app/coach/progress.py, grade_revision.",
            },
            {
                "q": "app/coach/mentor.py start_or_resume returns the existing session for the same topic instead of creating a new one. What state is kept, and what would break without it?",
                "a": "The stage, passed checks and history live in LearningSession.meta, so the lesson resumes exactly where it stopped. Without it every visit restarts at task1 and the evidence of progress is lost. It is the simplest form of memory: durable state keyed by (profile, topic), read on entry and written on advance. See app/coach/mentor.py, start_or_resume and _record.",
            },
            {
                "q": "app/coach/workspace.py writes lesson files to disk and read_file allows only an allowlist of names. Why persist lessons instead of keeping them in the chat context?",
                "a": "Files survive the session, can be reopened and downloaded; context is temporary and expensive. The allowlist prevents path traversal, because persisted state is also an attack surface. Chat memory should follow the same split: durable storage with an explicit, validated read path, not one giant prompt. See app/coach/workspace.py, read_file.",
            },
            {
                "q": "app/coach/mentor.py _record keeps only the last MAX_HISTORY entries. Why cap the history?",
                "a": "Unbounded history grows the stored payload and any prompt that includes it, and old entries are rarely useful for the current stage. The cap is a retention policy: keep enough to debug and resume, drop the rest. The trade-off is that a very old failure is forgotten - acceptable only if the weak-topic and revision tables keep the durable signal.",
            },
            {
                "q": "app/db/models.py keeps coach state in sixteen tables rather than one JSON blob. What does that buy a memory system?",
                "a": "Queryable, typed, per-entity state: due revisions, weak topics, sessions, answers. A blob is simpler to write but impossible to query or update atomically per item. The cost is schema and migrations. For chat memory the same choice appears between one JSON transcript and separate slot, turn and summary tables.",
            },
        ],
        "exercise": (
            "Run it. Then set the budget to 30 and explain what disappears and why the system line "
            "should survive. Then change the city slot back to Chennai and see whether the prompt "
            "is consistent."
        ),
        "common_errors": [
            "Keeping every turn forever",
            "Summarising without keeping source ids",
            "Letting the summary contradict the slots",
            "Filling the budget from the end and dropping the system line",
            "Testing memory with one prompt",
            "No delete or retention path",
            "Counting characters and calling them tokens",
        ],
        "modifications": [
            "Allocate the budget head-first and print what is dropped.",
            "Add a 'superseded' flag to summary lines contradicted by a slot.",
            "Add retrieval of an old turn by keyword and show it in the prompt.",
            "Add a delete(fact) method and a test that it disappears.",
        ],
        "challenge": (
            "Design and implement a memory policy for a job-search assistant: slots for city, "
            "target role and constraints; a summary for the conversation; retrieval for old "
            "applications. Write three multi-turn tests - correction, recall, deletion - and "
            "measure prompt tokens before and after."
        ),
        "interview": [
            {"q": "How would you give a chatbot long-term memory?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep a prompt from growing forever?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you test multi-turn behaviour?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-multi-agent-research": {
        "depth": "full",
        "intro": (
            "In one sentence: a multi-agent research assistant is a decomposition with explicit "
            "shared state, budgets and a verifier - the agents help only if the handoffs are "
            "inspectable and the final report is checked against its sources. This lesson runs "
            "planner, searcher, verifier and writer over a tiny corpus and shows where trust is "
            "earned."
        ),
        "what": (
            "A research pipeline: a planner emits sub-questions, searchers fan out to sources, a "
            "reader extracts claims with quotes and source ids, a verifier checks corroboration "
            "and contradiction, and a writer reports only verified claims while listing open "
            "questions. Shared state, per-stage budgets and a fallback for failed sources."
        ),
        "why": (
            "More agents do not automatically mean better research - they mean more places to "
            "lose information. The value is specialisation plus separation: a claim is extracted "
            "once, verified once, and written only if it survives. The design is judged on "
            "coverage, citation validity and factual support, not fluency. It is also the "
            "architecture of this job agent: discovery, verification, scoring, preparation and "
            "report are specialised stages with explicit state."
        ),
        "where": [
            "Market research",
            "Literature review",
            "Due diligence",
            "Job search and company research (the agent in this repo)",
        ],
        "how": [
            "Planner: sub-questions with success criteria; stop when covered.",
            "Searcher: bounded fan-out per query; record source health - a failure is not an empty result.",
            "Normalise and dedupe by content, but keep every source URL for corroboration.",
            "Reader: extract a claim with a quote and a source id; no claim without a quote.",
            "Verifier: independent domains, recency, contradiction; mark single-source as an open question.",
            "Writer: verified claims with citations, open questions separately; never upgrade confidence in prose.",
            "Budget: max queries, max sources, max loops, wall clock; fall back to a partial report.",
            "Evaluate: coverage of sub-questions, citation validity, factual support, contradiction handling.",
        ],
        "tradeoffs": [
            "More agents vs coordination cost and latency.",
            "Parallel search vs rate limits and ordering.",
            "Dedupe by content vs corroboration: dedupe saves reading, but two domains agreeing is evidence.",
            "Strict verifier vs recall: too strict leaves an empty report.",
            "One writer vs per-section writers: consistency vs parallelism.",
            "Autonomy vs a human checkpoint before an action.",
            "Freshness vs caching.",
        ],
        "architecture": [
            "planner -> sub-questions",
            "searchers -> raw sources + health",
            "normaliser/deduper -> passages with all source urls",
            "reader -> claims + quotes",
            "verifier -> corroborated | single-source | contradicted",
            "writer -> report + open questions",
            "state: questions, sources, claims, verdicts, budget - every handoff serialisable",
        ],
        "worked_example": (
            "In the runnable code, three queries return four hits but only two unique passages: "
            "the two RAG URLs carry the same sentence. Grouping by text keeps both domains, so the "
            "verifier calls it corroborated. The vector-database claim has one domain, so it "
            "becomes an open question instead of a report line. 'quantum gpu' returns nothing and "
            "is recorded as a source failure, not as proof that nothing exists. The writer can "
            "only emit what the verifier passed - that gate is the architecture."
        ),
        "skeleton": """CORPUS = {"https://a.example/rag": "RAG retrieves passages and cites them."}
QUERIES = ["rag citations"]


def search(query):
    # TODO: token overlap over the corpus
    ...


def gather(queries):
    # TODO: group by passage text, keep every source url, record health
    ...


def verify(sources):
    # TODO: corroborated only with two independent domains
    ...


print(gather(QUERIES))
""",
        "implementation": """from urllib.parse import urlparse

CORPUS = {
    "https://a.example/rag": "RAG retrieves passages and cites them.",
    "https://b.example/notes": "RAG retrieves passages and cites them.",
    "https://c.example/vdb": "A vector database stores embeddings for similarity search.",
    "https://d.example/hiring": "Freshers need Python and SQL for data roles.",
}

QUERIES = ["rag citations", "vector database", "quantum gpu"]


def search(query):
    terms = set(query.lower().split())
    return [url for url, text in CORPUS.items() if terms & set(text.lower().split())]


def domain(url):
    return urlparse(url).netloc


def gather(queries):
    passages = {}
    health = []
    for query in queries:
        hits = search(query)
        health.append((query, len(hits)))
        for url in hits:
            passages.setdefault(CORPUS[url], []).append(url)
    return passages, health


def verify(sources):
    return "corroborated" if len({domain(url) for url in sources}) >= 2 else "single-source"


def write(passages):
    lines = []
    for text, sources in passages.items():
        if verify(sources) == "corroborated":
            lines.append(f"REPORT: {text} [{domain(sources[0])}]")
        else:
            lines.append(f"OPEN QUESTION: {text} (one source, needs verification)")
    return lines


passages, health = gather(QUERIES)
print("queries:", len(QUERIES), "passages:", len(passages))
for text, sources in passages.items():
    domains = sorted({domain(url) for url in sources})
    print(f"- {text}")
    print(f"  sources: {', '.join(domains)} -> {verify(sources)}")
for query, count in health:
    state = "no results (reported, not success)" if count == 0 else f"{count} hit" + ("s" if count != 1 else "")
    print(f"health: {query} -> {state}")
print("--- writer ---")
for line in write(passages):
    print(line)
""",
        "line_notes": [
            "Grouping by passage text dedupes reading without discarding the second URL - corroboration needs the URLs.",
            "The verifier counts distinct domains, not links: mirrors and syndication are one source.",
            "The writer cannot promote a single-source claim; it can only print an open question.",
            "A query with zero hits is recorded in health, so 'nothing found' and 'search failed' stay distinguishable.",
            "Every stage returns plain data, which is what makes the pipeline debuggable and testable.",
        ],
        "expected_output": """queries: 3 passages: 2
- RAG retrieves passages and cites them.
  sources: a.example, b.example -> corroborated
- A vector database stores embeddings for similarity search.
  sources: c.example -> single-source
health: rag citations -> 2 hits
health: vector database -> 1 hit
health: quantum gpu -> no results (reported, not success)
--- writer ---
REPORT: RAG retrieves passages and cites them. [a.example]
OPEN QUESTION: A vector database stores embeddings for similarity search. (one source, needs verification)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The report states a claim as fact, but it rests on one source. Print the claim's "
            "source list: if it has two URLs from the same domain, or two copies of the same text, "
            "the corroboration check counted links instead of independent sources. Fix by counting "
            "distinct domains and by deduping content while keeping all URLs. Second failure: a "
            "blocked query is stored as zero results, and the writer turns it into 'there is no "
            "evidence'. Record source health separately and never let a failure become a negative "
            "finding. Third: the planner keeps re-asking the same sub-question - cap loops and "
            "track which questions are answered."
        ),
        "followups": [
            {
                "q": "When do multiple agents actually help?",
                "a": "When the task decomposes into stages with different inputs or tools - search, read, verify, write - and the handoff is a well-defined data structure. They hurt when the work is a single reasoning step split into roles, because coordination, latency and error propagation outweigh the specialisation. Start with a pipeline, add agents only where a stage measurably needs its own loop.",
            },
            {
                "q": "How do you prevent infinite loops and runaway cost?",
                "a": "Budget every loop at every level: max sub-questions, max queries per question, max sources read, max revision rounds, and a wall-clock deadline. Track spend in the shared state, not in a prompt instruction. When the budget is exhausted, return a partial report with the unanswered questions listed - a bounded honest result beats an unbounded one.",
            },
            {
                "q": "How do you evaluate the final report?",
                "a": "Three checks: coverage (does it answer each sub-question?), citation validity (does each cited source exist and support the sentence?), and factual support (does an independent check agree?). Fluency is not a metric. Keep a small labelled set with expected claims and sources and score the report the same way every time. Also count open questions - a report that hides uncertainty should lose points.",
            },
            {
                "q": "How do you handle contradictory sources?",
                "a": "Surface the conflict instead of averaging it: present both claims with their sources, dates and confidence, and let the verifier decide whether one is newer or more authoritative. The writer must not silently pick one. A contradiction is a finding - it often means the topic is unsettled or a source is stale - and hiding it is the worst option.",
            },
            {
                "q": "What is the shared state between agents?",
                "a": "A serialisable record: the original request, sub-questions with status, sources with health, passages with URLs, claims with quotes and source ids, verdicts, the budget used, and the report sections. Every agent reads and writes that record rather than passing free text. It makes runs replayable, debuggable and resumable - exactly the 'explicit shared state' the topic expects.",
            },
        ],
        "spoken_answer": (
            "A multi-agent research assistant is a decomposition, not a crowd. I would have a "
            "planner that emits sub-questions with success criteria, searchers that fan out within "
            "a budget and record source health, a reader that extracts each claim with a quote and "
            "a source id, a verifier that only corroborates a claim when independent domains agree, "
            "and a writer that can only emit verified claims plus a list of open questions. The "
            "shared state is a serialisable record - questions, sources, passages, claims, "
            "verdicts, budget - so every handoff is inspectable and a run can be replayed. The "
            "lesson shows a passage found on two domains being corroborated, a single-source claim "
            "being demoted to an open question, and a query with zero hits being recorded as a "
            "failure rather than as proof that nothing exists. Evaluation is coverage, citation "
            "validity and factual support, not how fluent the report reads."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/service.py runs parse -> query -> discover -> dedupe -> verify -> score -> prepare -> report. Is that multi-agent, and what makes it a pipeline instead?",
                "a": "It is a pipeline of specialised stages over shared state, not autonomous agents: each stage has a fixed contract and the next consumes its data. That is usually the right architecture - deterministic, testable, resumable. 'Agent' adds a loop and a decision about what to do next; here the sequence is known. Most multi-agent systems are this pipeline plus a planner, and the pipeline is the part that must be reliable. See app/recruitment/service.py.",
            },
            {
                "q": "app/recruitment/service.py records FeedHealth per source with success, retrieved and errors. Why is a failed source not an empty success?",
                "a": "Because 'the source returned nothing' and 'we could not reach the source' are different facts with different actions: the first is evidence about the market, the second is a gap in the run. Conflating them lets a report claim there are no jobs when the network was down. The same rule applies to every research agent: record failure as failure. See FeedHealth in app/recruitment/service.py.",
            },
            {
                "q": "app/discovery/service.py expires stale jobs and passed deadlines before the report is built. Why is that a research-quality step?",
                "a": "A listing not seen for 45 days or whose deadline passed is not evidence of an open role. Expiring it prevents the report from citing dead data. Research agents need the same lifecycle: sources and claims have a freshness window, and stale ones are marked, not silently reused. See app/discovery/service.py, expire_stale and expire_deadlines.",
            },
            {
                "q": "app/recruitment/report.py groups results A-F with a reason per record. How does that compare to a single ranked list?",
                "a": "The groups encode a decision, not just an order: eligible, internship, verify, experience-required, upcoming, not eligible. A user can act on a group without reading every score, and a wrong grouping is visible. A single list hides the policy inside one number. The cost is that group boundaries need rules and can be argued with - which is exactly what an explainable ranking should allow. See app/recruitment/report.py, group_for.",
            },
            {
                "q": "app/coach/company.py labels company research VERIFIED, REPORTED or PREDICTED. How does that mirror a research agent's source confidence?",
                "a": "It separates where a statement came from: the company's own page, user-supplied material, or generation from the job description. A reader can weight them differently, and the system never presents a prediction as company-endorsed. A research report needs the same labels per claim - and the writer should be unable to upgrade a label in prose. See app/coach/company.py.",
            },
            {
                "q": "app/apply/policy.py puts a human approval before any live submission. Where should a research agent stop for a human?",
                "a": "Before an action with external side effects or irreversible cost: submitting, sending, purchasing, publishing. Research itself can run unattended within a budget, but any output that triggers an action needs a checkpoint. The deny-by-default policy is the model: the agent may prepare, the human decides. See app/apply/policy.py.",
            },
        ],
        "exercise": (
            "Run it. Then add a second URL on c.example with the same vector-database text and "
            "explain why the verdict is still single-source. Then add a conflicting passage and "
            "decide what the writer should print."
        ),
        "common_errors": [
            "Counting links as independent sources",
            "Treating a failed search as zero evidence",
            "Unbounded loops",
            "Passing free text between agents instead of state",
            "Judging the report by fluency",
            "Hiding contradictions",
            "Giving the writer more authority than the verifier",
        ],
        "modifications": [
            "Add a planner that splits a query into two sub-questions.",
            "Add a contradiction list and print it.",
            "Add a budget counter that stops after N searches.",
            "Add a second writer that cannot see unverified claims and compare outputs.",
        ],
        "challenge": (
            "Build a four-stage research pipeline over a small corpus with a shared state object, "
            "a per-stage budget and a verifier. Evaluate it on three questions with expected "
            "claims and sources, and report coverage, citation validity and open questions."
        ),
        "interview": [
            {"q": "How would you design a multi-agent research system?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you stop agents from looping or overspending?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate the final report?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
