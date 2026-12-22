"""Deep-topic blueprints, batch CD: NLP, computer vision, blockchain, game dev and embedded.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "nlp-machine-translation": {
        "depth": "full",
        "intro": (
            "In one sentence: machine translation turns a source sentence into a target sentence, and the "
            "honest way to judge it is not one overlap number but a split between fluency, adequacy and entity "
            "preservation. This lesson covers the encoder-decoder mechanism, a phrase-based decoder small "
            "enough to run, the metric caveats and the failure modes an interviewer will probe."
        ),
        "what": (
            "Machine translation (MT) is the task of generating a target-language sequence conditioned on a "
            "source-language sequence. Statistical systems used phrase tables; modern systems use "
            "encoder-decoder transformers with attention, or decoder-only models prompted for translation. "
            "The source is tokenised into subwords, encoded, and the decoder generates the target token by "
            "token while attending to the source. Training needs parallel corpora; quality is bounded by data "
            "domain, language pair and terminology. A translation system is not just a model: it is "
            "tokenisation, decoding constraints, detokenisation and evaluation."
        ),
        "why": (
            "Translation makes documentation, UI and support usable across languages, and it is a clean "
            "example of a sequence-to-sequence problem: variable-length input, variable-length output, "
            "alignment, and no single correct answer. It is also a lesson in evaluation humility: a fluent "
            "output can drop a negation or change a number, and n-gram overlap may barely notice. Learning "
            "where BLEU fails makes you better at every generation task."
        ),
        "where": [
            "Translating product documentation while keeping terminology consistent",
            "Localising UI strings where length and placeholders are constrained",
            "Subtitles: short segments, timing limits and spoken-language ambiguity",
            "Support replies and multilingual search over the same knowledge base",
            "Low-resource languages, where parallel data is scarce and human evaluation matters more",
        ],
        "how": [
            "Tokenise the source into subwords so rare words and morphology are representable.",
            "Encode the source sequence; each source token becomes a contextual vector.",
            "Decode one target token at a time with attention over the source vectors.",
            "Search with beam search, then apply length and terminology constraints.",
            "Detokenise and restore protected entities (numbers, names, placeholders).",
            "Evaluate with overlap metrics, entity/omission checks and human adequacy/fluency ratings.",
            "Inspect the worst segments, not just the corpus average - a good average can hide a broken date.",
        ],
        "tradeoffs": [
            "Adequacy vs fluency: a literal translation keeps meaning but may read badly; a fluent one may invent.",
            "BLEU is cheap and reproducible but correlates weakly with human judgement; COMET tracks meaning better but needs a model; human evaluation is the gold standard and the most expensive.",
            "Beam width: wider beams improve the score up to a point, cost latency and can favour bland, high-probability output.",
            "Omission vs hallucination: a dropped clause is easy to miss; an invented one is fluent and confident. Both need checks.",
            "Domain adaptation: in-domain fine-tuning improves terminology but risks catastrophic forgetting of general text.",
            "Phrase tables and glossaries constrain output and improve consistency, at the cost of memory and maintenance.",
        ],
        "architecture": [
            "offline: parallel corpus -> subword tokeniser -> encoder-decoder training -> checkpoint",
            "offline: terminology glossary and protected-entity rules -> decoding constraints",
            "online: source -> tokenise -> encode -> beam-search decode -> detokenise -> target",
            "evaluation: references -> BLEU/COMET; source entities -> exact-match checklist; humans -> adequacy and fluency",
            "regression: a per-domain test set that must not get worse when the model changes",
        ],
        "worked_example": (
            "Source: 'the cat sat on the mat'. The phrase table knows 'the cat', 'sat' and 'on the mat'. Greedy "
            "longest match at position 0 tries 3 words, then 2 ('the cat'), emits 'le chat' and jumps two words; "
            "'sat' emits \"s'est assis\"; 'on the mat' emits 'sur le tapis'. Every source word is covered, so "
            "coverage is 1.00. For 'the dog sat on a mat' the table knows 'the dog' and 'sat' but not 'on a mat', "
            "so 'on', 'a' and 'mat' fall back untranslated - coverage 0.50 - and the output is visibly incomplete "
            "rather than silently wrong. The metric demo is the sting: a candidate that drops content scores "
            "lower than one that keeps the length but swaps a word ('tapis' -> 'canape'), which is exactly the "
            "wrong ranking for a product where a wrong entity is worse than a missing phrase."
        ),
        "skeleton": """PHRASES = {"the cat": "le chat", "sat": "s'est assis", "on the mat": "sur le tapis"}

def translate(sentence, phrases):
    # TODO: longest phrase match first, then fall back to the word
    ...

def coverage(sentence, hits):
    # TODO: fraction of source words consumed by matched phrases
    ...

def bleu1(candidate, reference):
    # TODO: clipped unigram precision x brevity penalty
    ...

print(translate("the cat sat on the mat", PHRASES))
print(coverage("the cat sat on the mat", ["the cat", "sat", "on the mat"]))
print(bleu1("le chat s'est assis", "le chat s'est assis sur le tapis"))""",
        "implementation": """PHRASES = {
    "the cat": "le chat",
    "the dog": "le chien",
    "sat": "s'est assis",
    "on the mat": "sur le tapis",
    "the mat": "le tapis",
}


def translate(sentence, phrases):
    words = sentence.split()
    out, hits, unknown = [], [], []
    i = 0
    while i < len(words):
        for length in (3, 2, 1):                  # longest phrase first
            chunk = " ".join(words[i:i + length])
            if chunk in phrases:
                out.append(phrases[chunk])
                hits.append(chunk)
                i += length
                break
        else:
            out.append(words[i])                 # keep unknown words visible
            unknown.append(words[i])
            i += 1
    return " ".join(out), hits, unknown


def coverage(sentence, hits):
    covered = sum(len(hit.split()) for hit in hits)
    return covered / max(1, len(sentence.split()))


def bleu1(candidate, reference):
    cand = candidate.split()
    ref_counts = {}
    for word in reference.split():
        ref_counts[word] = ref_counts.get(word, 0) + 1
    overlap = 0
    for word in cand:
        if ref_counts.get(word, 0):
            overlap += 1
            ref_counts[word] -= 1
    precision = overlap / max(1, len(cand))
    brevity = min(1.0, len(cand) / max(1, len(reference.split())))
    return precision * brevity


for sentence in ("the cat sat on the mat", "the dog sat on a mat"):
    target, hits, unknown = translate(sentence, PHRASES)
    print(sentence)
    print(" ->", target)
    print(" hits:", hits, "unknown:", unknown)
    print(f" coverage: {coverage(sentence, hits):.2f}")

reference = "le chat s'est assis sur le tapis"
dropped = "le chat s'est assis"
wrong = "le chat s'est assis sur le canape"
print("BLEU-1 style scores against the reference:")
print(f" correct translation: {bleu1(reference, reference):.2f}")
print(f" dropped content:     {bleu1(dropped, reference):.2f}")
print(f" wrong entity:        {bleu1(wrong, reference):.2f}")""",
        "line_notes": [
            "The decoder tries three-word phrases before two before one: longest match is what stops 'the cat' being translated as 'the' + 'cat'.",
            "The fallback keeps the source word and records it, so an unknown word is visible instead of silently dropped.",
            "Coverage counts source words consumed by matched phrases, which is an omission check, not a quality score.",
            "bleu1 clips each candidate word to its count in the reference: repeating 'le' cannot inflate precision.",
            "The brevity penalty is what stops a short, safe candidate from winning on precision alone.",
            "A wrong entity can still beat a dropped phrase - the printout ranks them that way, and that is the metric's weakness, not a bug in the code.",
        ],
        "expected_output": """the cat sat on the mat
 -> le chat s'est assis sur le tapis
 hits: ['the cat', 'sat', 'on the mat'] unknown: []
 coverage: 1.00
the dog sat on a mat
 -> le chien s'est assis on a mat
 hits: ['the dog', 'sat'] unknown: ['on', 'a', 'mat']
 coverage: 0.50
BLEU-1 style scores against the reference:
 correct translation: 1.00
 dropped content:     0.57
 wrong entity:        0.86""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A UI string translates as 'Supprimer le fichier' (delete the file) where the source says 'Do not "
            "delete the file' - the negation vanished. First reproduce it on the single segment and align source "
            "and output token by token; do not start by lowering beam width. Check, in order: (1) tokenisation - "
            "did 'not' get attached to a token that the phrase table swallowed? (2) the phrase table - is there a "
            "long phrase that covers 'do not delete' with a bad entry? (3) decoding - was a terminology "
            "constraint or placeholder mis-restored? (4) the model - is this a known hallucination pattern on "
            "short imperatives? Fix the narrowest cause (add the correct phrase or protect the negation as an "
            "entity), then re-run the whole regression set, because a fix for one segment often breaks another. "
            "Never judge the fix by BLEU alone: add 'negation preserved' as an explicit check."
        ),
        "followups": [
            {
                "q": "Why is BLEU a weak proxy for translation quality?",
                "a": "BLEU counts clipped n-gram overlap with one or more references and adds a brevity penalty. It cannot tell a paraphrase from a wrong translation, it treats all words as equally important, it has no notion of meaning or entailment, and it is corpus-level: a fluent sentence with one swapped entity can score well while a correct but differently worded sentence scores badly. It is still useful as a cheap regression signal when references and tokenisation are fixed - just never as the only gate.",
            },
            {
                "q": "Encoder-decoder with attention, or a decoder-only model?",
                "a": "Encoder-decoder matches translation's shape: the whole source is read before generation, and cross-attention can align each target token to source positions. Decoder-only models can translate when prompted or fine-tuned and share one stack, but they mix source and target in one context and can be harder to constrain. For a controlled product with a glossary, an encoder-decoder plus constrained decoding is the classic choice; for a general assistant, a decoder-only model with a strong prompt is often enough.",
            },
            {
                "q": "How do you handle words the model has never seen?",
                "a": "Subword tokenisation is the first answer: rare words become pieces the model has seen. Beyond that, copy mechanisms let the decoder copy a source span, and back-translation or domain data adds coverage. For names, numbers and product codes, protect the span with a placeholder before translation and restore it after - that is more reliable than hoping the model copies it.",
            },
            {
                "q": "What causes hallucination in machine translation?",
                "a": "The model is also a language model, so it can prefer a fluent continuation over the source; noisy or out-of-domain training data, very wide beams, long sentences and domain shift all make it worse. Mitigate with constrained decoding, entity protection, shorter segments, in-domain data and an adequacy check - a number and name checklist - before shipping.",
            },
            {
                "q": "How would you evaluate an MT system for a product?",
                "a": "Build a stratified test set by domain, length and entity density. Report BLEU or chrF as a regression signal, COMET for meaning, and exact checks for numbers, names and glossary terms. Add a small human adequacy/fluency review on the worst-scoring and highest-traffic segments. Track latency and cost too, because translating a 40-page manual and a chat message have different budgets.",
            },
        ],
        "spoken_answer": (
            "Machine translation is sequence-to-sequence: tokenise the source, encode it, decode the target with "
            "attention, and detokenise. Modern systems are encoder-decoder transformers, but the classic "
            "phrase-based idea is still a good mental model - longest phrase match first, fall back to words. "
            "The hard part is evaluation: BLEU counts n-gram overlap and correlates weakly with human judgement, "
            "so I also check entities and omissions explicitly and use COMET or humans for meaning. Typical "
            "failures are dropped negation, changed numbers and invented content. In a product I would protect "
            "entities with placeholders, constrain terminology, and keep a per-domain regression set. The "
            "trade-offs are adequacy versus fluency, beam width versus latency, and in-domain tuning versus "
            "general quality."
        ),
        "project_drill": [
            {
                "q": "The 'nlp-machine-translation' snippet in app/coach/content/mentor_code_ml.py tries phrase lengths (3, 2, 1) and falls back to the source word. Why longest match first, and why keep the untranslated word?",
                "a": "Longest match first means 'the cat' is translated as one phrase instead of 'the' + 'cat', which is the point of a phrase table: context-sensitive units beat smaller ones. The fallback keeps the source token, so an unknown word stays visible and debuggable - silently dropping it would look fluent and lose meaning. Both choices are the toy version of constrained decoding.",
            },
            {
                "q": "app/domain/text.py's contains_any() uses word-boundary patterns, with a comment that short tokens like 'ai' must not match 'email'. How does that matter for translation?",
                "a": "Tokenisation decides what can be matched at all. Substring matching would translate 'cat' inside 'category' or 'ai' inside 'email'; boundaries force a whole token. MT systems have the same problem with subword pieces and phrase tables, which is why the tokeniser and the matching rule must agree.",
            },
            {
                "q": "app/coach/skills.py's extract_skills() scans the synonym table and then sorts found skills by their earliest position in the text. Why is position-based ordering useful, and what does it lose?",
                "a": "Position preserves the source order, an alignment-like signal: the output follows the text rather than the dictionary. It loses multi-occurrence information - only the earliest position is kept - and any sense distinction: 'RAG' and 'retrieval augmented' both map to one canonical skill. A translation phrase table has the same shape: many surface forms collapse to one canonical output.",
            },
            {
                "q": "app/materials/truthfulness.py's check_material() flags year claims above the profile, unverifiable percentages and unknown emails. Which MT failures does this correspond to?",
                "a": "Dropped or invented entities: a number of years, a percentage, a contact detail. The check is a source-versus-output audit, the same role as an entity checklist in MT evaluation - it catches exactly what overlap metrics miss. It also shows the right posture: warn or fail per claim instead of trusting one aggregate score.",
            },
            {
                "q": "app/materials/generator.py's build_context() assembles a summary from profile fields rather than letting a model write freely. How is that like a phrase table, and what is the cost?",
                "a": "Both constrain generation to known content: the template can only say what the profile contains, just as the phrase table can only emit known translations. The benefit is factual control; the cost is fluency and variety - templates repeat, and a phrase table cannot translate what it has never seen. Production MT sits between the extremes: a fluent model plus hard constraints on the parts that must not change.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add 'a mat': 'un tapis' to PHRASES and explain why the "
            "second sentence's coverage rises while the first sentence's output does not change. Finally, add a "
            "fourth sentence with a number and a name and show that the phrase table leaves them intact by "
            "falling back."
        ),
        "common_errors": [
            "Believing the topic's myth: a BLEU score above 30 means human quality. It does not; BLEU is a weak proxy.",
            "Checking only n-gram overlap and never the entities: numbers, names and negations are exactly what overlap misses.",
            "Assuming a fluent translation is faithful - fluency and adequacy are different axes.",
            "Comparing BLEU across different tokenisers or reference sets, where the numbers are not comparable.",
            "Dropping unknown words silently instead of keeping them visible for review.",
        ],
        "modifications": [
            "Add a second reference translation and show how the overlap score changes while the entity check does not.",
            "Protect numbers with placeholders before translating and restore them after; run a sentence where the model would otherwise merge two numbers.",
            "Swap longest match for shortest match and explain the output difference on 'the cat sat'.",
        ],
        "challenge": (
            "Add an entity-preservation check to the code: collect numbers, capitalised names and placeholders "
            "from the source, verify each one survives in the target, and construct a case where the BLEU-1 "
            "score prefers a translation that the check rejects."
        ),
        "interview": [
            {"q": "How does machine translation work, and where does it fail?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is BLEU not enough to evaluate translation?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you handle names, numbers and a product glossary?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-summarization": {
        "depth": "full",
        "intro": (
            "In one sentence: a summary is a short claim about a long document, so the hard part is not "
            "shortening - it is staying faithful. This lesson covers extractive versus abstractive methods, the "
            "ROUGE trap, a runnable baseline and the failure modes that separate a demo from a usable feature."
        ),
        "what": (
            "Summarisation produces a shorter text that preserves the important content of a source. Extractive "
            "methods select existing sentences; abstractive methods rewrite them, usually with a "
            "sequence-to-sequence or decoder-only model. Both have to decide what 'important' means - frequency, "
            "position, query relevance or learned salience - and both have a length budget. Evaluation needs "
            "overlap metrics for content, factuality checks for faithfulness, and human review for the cases "
            "that matter."
        ),
        "why": (
            "Long documents are the normal case, not the exception: meeting notes, tickets, contracts, release "
            "notes. A summary saves time only if it can be trusted; a fluent summary with one wrong date is "
            "worse than no summary because it is confidently wrong. Summarisation also concentrates every "
            "generation problem in one place - omission, hallucination, length bias, evaluation - which makes it "
            "excellent interview material."
        ),
        "where": [
            "Meeting notes into decisions and owners",
            "Release notes into a customer-facing changelog",
            "Support threads into a one-paragraph issue",
            "Long contracts into obligations and dates",
            "Code review threads into a change summary",
        ],
        "how": [
            "Split the document into sentences or sections and keep offsets for citations.",
            "Score units: word frequency, position, embeddings or a learned saliency model.",
            "Select the top units (extractive) or condition a generator on them (abstractive).",
            "Enforce a length budget and avoid duplicate or near-duplicate content.",
            "Check faithfulness: numbers, names and negations against the source.",
            "Evaluate with ROUGE for overlap, a factuality check, and human review on samples.",
            "Inspect failures by category: omission, hallucination, redundancy, order.",
        ],
        "tradeoffs": [
            "Extractive summaries are faithful by construction but can be incoherent, redundant and long-winded.",
            "Abstractive summaries are fluent and compact but can hallucinate, omit and drift from the source.",
            "ROUGE rewards overlap with references and ignores faithfulness; a copied wrong number can score well.",
            "Lead bias: news summaries often start with the answer, so a model that copies the first sentences scores high without summarising.",
            "Longer context windows reduce chunking but cost more and can dilute attention.",
            "Human evaluation is the gold standard and does not scale; automated metrics are cheap and gameable.",
        ],
        "architecture": [
            "offline: documents + reference summaries -> sentence splitter -> model or scorer -> summary policy -> evaluation set",
            "online: document -> clean and split -> score/select or generate -> deduplicate -> length control -> faithfulness check -> summary + citations",
            "evaluation: ROUGE for overlap; entity/number and entailment checks for faithfulness; human sample for usefulness",
            "monitoring: summary length, refusal rate, unsupported-claim rate, and user edits as a signal",
        ],
        "worked_example": (
            "Five release-note sentences, one reference summary. The frequency scorer picks 'The release ships "
            "on 12 March.' - the most repeated content words per sentence - and ROUGE-1 recall against the "
            "reference is 0.60 because the reference also says 'with no breaking changes'. A fluent candidate, "
            "'The release ships on 21 March with no breaking changes.', scores 0.90: it overlaps almost every "
            "reference word while stating a date the source never says. The number check flags ['21'] "
            "immediately. The lesson is the ordering: overlap ranked the wrong summary higher, and a cheap "
            "source-versus-candidate check fixed it. Extractive is not automatically better - it was simply "
            "faithful but incomplete - but the metric cannot tell the difference."
        ),
        "skeleton": """import re
from collections import Counter
from heapq import nlargest

TEXT = ("The release ships on 12 March. The parser now handles Unicode input. "
        "Two known bugs remain open. The team will publish a migration guide. "
        "The release ships with no breaking changes.")
REFERENCE = "The release ships on 12 March with no breaking changes."

def sentences(text):
    # TODO: split on sentence boundaries
    ...

def extractive(text, k=1):
    # TODO: score sentences by word frequency, keep document order
    ...

def rouge1(candidate, reference):
    # TODO: clipped unigram recall
    ...

def unsupported_numbers(candidate, source):
    # TODO: numbers in the candidate that never appear in the source
    ...

print(extractive(TEXT))
print(rouge1(extractive(TEXT), REFERENCE))
print(unsupported_numbers("The release ships on 21 March.", TEXT))""",
        "implementation": """import re
from collections import Counter
from heapq import nlargest

TEXT = (
    "The release ships on 12 March. "
    "The parser now handles Unicode input. "
    "Two known bugs remain open. "
    "The team will publish a migration guide. "
    "The release ships with no breaking changes."
)
REFERENCE = "The release ships on 12 March with no breaking changes."

WORDS = re.compile(r"[A-Za-z0-9']+")


def sentences(text):
    return re.split(r"(?<=[.!?])\\s+", text.strip())


def tokens(text):
    return [word.lower() for word in WORDS.findall(text)]


def extractive(text, k=1):
    sents = sentences(text)
    freq = Counter(tokens(text))
    scored = [
        (sum(freq[word] for word in tokens(s)) / len(tokens(s)), index, s)
        for index, s in enumerate(sents)
    ]
    chosen = sorted(index for _, index, _ in nlargest(k, scored))
    return " ".join(sents[index] for index in chosen)


def rouge1(candidate, reference):
    cand, ref = Counter(tokens(candidate)), Counter(tokens(reference))
    overlap = sum(min(count, ref[word]) for word, count in cand.items())
    return overlap / max(1, sum(ref.values()))


def unsupported_numbers(candidate, source):
    known = set(re.findall(r"\\d+", source))
    return sorted(set(re.findall(r"\\d+", candidate)) - known)


summary = extractive(TEXT)
fluent = "The release ships on 21 March with no breaking changes."
print("sentences:", len(sentences(TEXT)))
print("extractive (1 sentence):", summary)
print(f"ROUGE-1 extractive:  {rouge1(summary, REFERENCE):.2f}")
print("fluent but wrong:", fluent)
print(f"ROUGE-1 wrong date:  {rouge1(fluent, REFERENCE):.2f}")
print("unsupported numbers in wrong summary:", unsupported_numbers(fluent, TEXT))
print("unsupported numbers in extractive:  ", unsupported_numbers(summary, TEXT))""",
        "line_notes": [
            "Word frequency is the cheapest saliency signal: repeated content words tend to name the topic.",
            "Dividing by sentence length stops one long sentence from winning just because it is long.",
            "nlargest returns the highest scores, then sorting their indices restores document order - a summary out of order reads badly.",
            "ROUGE-1 is clipped unigram recall: each reference word can be matched once.",
            "The number check compares the candidate with the source, not with the reference - faithfulness is about the source.",
            "The wrong-date candidate wins on ROUGE and loses on the number check: print both or the demo teaches the wrong lesson.",
        ],
        "expected_output": """sentences: 5
extractive (1 sentence): The release ships on 12 March.
ROUGE-1 extractive:  0.60
fluent but wrong: The release ships on 21 March with no breaking changes.
ROUGE-1 wrong date:  0.90
unsupported numbers in wrong summary: ['21']
unsupported numbers in extractive:   []""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that a summary of a policy document says 'employees get 21 days of leave' while the "
            "document says 12. Reproduce with that document, print the summary, then diff every number and "
            "proper noun in the summary against the source - not against a reference summary, which may itself "
            "be wrong. If the pipeline is extractive, the bug is upstream: the selected sentence is wrong or the "
            "document was truncated; check the selection scores and the length budget. If it is abstractive, the "
            "model invented or mis-copied the number: add a number-consistency check, lower the temperature, and "
            "consider extract-then-rewrite so the facts stay anchored. Then re-run the whole evaluation set and "
            "count unsupported claims before and after. Do not tune ROUGE while fixing a faithfulness bug - they "
            "can move in opposite directions."
        ),
        "followups": [
            {
                "q": "When would you choose extractive over abstractive?",
                "a": "When faithfulness matters more than fluency - legal, medical, compliance - or when there is no labelled data to fine-tune a generator and no budget to check one. Extractive is fast, cheap and auditable: every sentence has a source offset. Choose abstractive when the source is verbose, the style must change, or the reader needs a short answer rather than a set of quotes - and then invest in faithfulness checks.",
            },
            {
                "q": "Why is ROUGE not a faithfulness metric?",
                "a": "ROUGE measures n-gram overlap with one or more references. It knows nothing about whether the summary's claims are supported by the source: it can reward a copied wrong number, punish a correct paraphrase, and is sensitive to length and tokenisation. It is useful for tracking content overlap across versions, not for deciding whether a summary can be trusted.",
            },
            {
                "q": "How do you evaluate summarisation properly?",
                "a": "Layer the metrics. ROUGE or BERTScore for content overlap, a source-grounded factuality check (numbers, names, negation, entailment) for faithfulness, and a human sample for usefulness and readability. Stratify by document length and domain, and report per-slice results - an average hides that the model fails on long documents.",
            },
            {
                "q": "What is lead bias and why does it inflate scores?",
                "a": "News articles often put the key facts first, and reference summaries often copy the lead. A model that simply outputs the first sentences can therefore score well on ROUGE without learning to summarise. Fix the evaluation with shuffled or position-controlled documents, or check summaries of documents where the key fact is not first.",
            },
            {
                "q": "How would you summarise a document longer than the context window?",
                "a": "Split by structure (sections, headings), summarise chunks, then summarise the summaries with deduplication - map-reduce. Better, retrieve the chunks most relevant to the summary's purpose before reducing, and keep offsets so each line can be traced. Check that the final summary still cites the source, because errors compound at every level.",
            },
        ],
        "spoken_answer": (
            "Summarisation is compression with a faithfulness obligation. Extractive methods pick sentences, so "
            "they are faithful but can be redundant and incoherent; abstractive methods rewrite, so they are "
            "fluent but can hallucinate or drop the one clause that mattered. My baseline scores sentences by "
            "word frequency, restores document order, and measures ROUGE-1 against a reference - then I "
            "deliberately show a fluent summary with a wrong date beating it on ROUGE, and a number check "
            "catching it. That is the core lesson: overlap is not faithfulness. In production I would add entity "
            "and entailment checks, stratify evaluation by length and domain, and watch for lead bias. For long "
            "documents, hierarchical map-reduce with citations is the practical route."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py's skill_gap_report() counts required skills across jobs and returns the top items with the companies that asked for them, and it never invents a requirement. How is that a summarisation design?",
                "a": "It is extractive aggregation over a corpus: count, rank, keep provenance. Each item can be traced to the jobs that produced it, which is the citation property a generated summary lacks. The docstring's rule - a job that discloses nothing contributes nothing - is the anti-hallucination rule: no evidence, no claim.",
            },
            {
                "q": "app/domain/text.py's compact() truncates to a limit and appends an ellipsis. What are the failure modes of using it as a summary?",
                "a": "It has no notion of salience: it keeps the beginning, drops the end, and can cut mid-sentence or mid-claim. It is deterministic and cheap, which is why it appears in logging and previews, but it is not a summary - it is a preview. The number check would be meaningless on it because the dropped part is exactly where the important detail often lives.",
            },
            {
                "q": "app/materials/truthfulness.py's check_material() warns about percentages and big numbers that the profile cannot support. Why must a summariser run that kind of check after generation?",
                "a": "Because ROUGE and fluency cannot detect an unsupported number, and a summary is read as trustworthy. The check compares the output with the profile (the source of truth), marks unverifiable metrics, and fails on invented contact details. In summarisation the same check compares the summary with the document.",
            },
            {
                "q": "app/tracking/reports.py's daily_report() writes a funnel table and an explicit 'Honest shortfall' line instead of padding the numbers. What does that teach about summaries that hide bad news?",
                "a": "A summary that only reports the good stage is a misleading summary. The report states the target, the prepared count and the shortfall, so the reader can act. The same discipline applies to evaluation: report the failing slice, not just the average.",
            },
            {
                "q": "The 'nlp-summarization' snippet in app/coach/content/mentor_code_ml.py joins nlargest(2, scores). What readability bug can that produce, and how would you fix it?",
                "a": "nlargest returns sentences in descending score order, so the summary can reorder the document and read backwards. Fix it by keeping the selected indices, sorting them, then joining in document order - exactly what the lesson implementation does. It is a small bug that shows why 'top-k' is not the same as 'summary'.",
            },
        ],
        "exercise": (
            "Small step: run it unchanged. Then change REFERENCE to a paraphrase and watch ROUGE drop while the "
            "number check stays the same - explain which metric moved and why. Finally, add a second candidate "
            "with a dropped negation and show that ROUGE barely notices while a negation check does."
        ),
        "common_errors": [
            "Treating a high ROUGE as proof of a trustworthy summary - the topic's myth.",
            "Comparing summaries of different lengths without a length-aware metric.",
            "Evaluating against one reference written in a different style.",
            "Forgetting that extractive summaries can still be unfaithful by omission.",
            "Checking numbers against the reference instead of the source.",
        ],
        "modifications": [
            "Add a duplicate-sentence filter and see which summary changes.",
            "Increase k to 2 and compare the ROUGE gain with the number-check result.",
            "Add a negation check: a summary that drops 'not' should fail even if every word overlaps.",
        ],
        "challenge": (
            "Implement a faithfulness check that combines number matching, name matching and a simple negation "
            "check, then build a small table of candidates where ROUGE and the check disagree. Explain which "
            "metric you would gate a release on and why."
        ),
        "interview": [
            {"q": "Extractive or abstractive summarisation - how do you choose?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can a summary score well on ROUGE and still be wrong?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate and monitor a summarisation feature?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-transfer": {
        "depth": "full",
        "intro": (
            "In one sentence: transfer learning reuses features learned on a large dataset and trains only a "
            "small head on your small one - and it works only while your preprocessing still looks like the "
            "pretraining data. This lesson covers freezing and unfreezing, the domain gap, a runnable "
            "nearest-centroid demonstration and the debugging order when transfer does worse than training from "
            "scratch."
        ),
        "what": (
            "Transfer learning for vision means taking a backbone pretrained on a large source task (ImageNet "
            "classification, CLIP image-text pairs) and adapting it to a target task with less data. The usual "
            "recipe: replace the classifier head, freeze the backbone, train the head, then optionally unfreeze "
            "some layers with a much smaller learning rate. The backbone is a feature extractor; the head is the "
            "task. Success depends on how close the target domain is to the source and on whether the input "
            "pipeline reproduces the preprocessing the backbone was trained with."
        ),
        "why": (
            "Labels are expensive and small datasets overfit quickly. Pretrained features already encode edges, "
            "textures, shapes and object parts, so a small head can reach good accuracy with a fraction of the "
            "data and compute. But transfer is not automatic: a medical X-ray, a satellite tile and a scanned "
            "receipt are far from ImageNet, and a colour-order or normalisation mistake can silently destroy the "
            "benefit. Knowing why transfer fails is more valuable than knowing the recipe."
        ),
        "where": [
            "X-ray or histology classification with a few hundred labelled images",
            "Receipt and document extraction using a document-pretrained backbone",
            "Defect detection on a production line",
            "Fine-grained product or species recognition",
            "Few-shot prototyping when there is no time to train from scratch",
        ],
        "how": [
            "Choose a backbone whose pretraining domain is as close as possible to the target.",
            "Reproduce its preprocessing exactly: colour order, resize/crop, value range, mean and standard deviation.",
            "Replace the head with the right output shape and loss (softmax for exclusive classes, sigmoid for multi-label).",
            "Freeze the backbone and train the head; this is the cheap, stable baseline.",
            "Evaluate per class and inspect the errors before tuning anything.",
            "Unfreeze the top blocks with a small learning rate and early stopping if data allows.",
            "Re-check preprocessing and train/eval mode whenever accuracy looks suspiciously low.",
        ],
        "tradeoffs": [
            "Frozen backbone: fast, stable, less overfitting; limited adaptation to a distant domain.",
            "Full fine-tuning: best ceiling with enough data, but expensive and easy to overfit or forget.",
            "Bigger backbone: better features, slower inference; the deployment budget decides.",
            "ImageNet vs CLIP vs domain-specific pretraining: domain match beats raw size for specialised images.",
            "More augmentation helps a frozen head less than it helps full fine-tuning, and can hurt if it destroys pretrained invariances.",
            "Accuracy vs calibration: a transferred model can be accurate and badly calibrated, which matters for triage thresholds.",
        ],
        "architecture": [
            "data: images + labels -> split -> augmentation (train only)",
            "preprocessing: resize -> colour order -> scale -> normalise with the backbone's statistics",
            "model: frozen backbone -> pooled feature vector -> task head",
            "training stage 1: head only; stage 2 (optional): unfreeze top blocks at a low learning rate",
            "evaluation: per-class precision/recall, confusion pairs, calibration, and a domain-shift holdout",
        ],
        "worked_example": (
            "A toy two-dimensional problem with an XOR layout: class 0 sits in the (+,+) and (-,-) quadrants, "
            "class 1 in (+,-) and (-,+). A nearest-centroid head on raw coordinates scores 0.50, because both "
            "class means are (0, 0) - no centroid rule can separate XOR. A fixed 'pretrained' feature map, "
            "[tanh(x*y), tanh(x^2-y^2)], makes class 0's mean about (0.88, 0) and class 1's about (-0.88, 0), so "
            "the same head scores 1.00. Then shift the inputs by +10 without subtracting the pretraining mean: "
            "x*y jumps by about 100 for both classes, tanh saturates to 1.0, both centroids collapse to "
            "(1.0, 0.0) and accuracy falls back to 0.50. The head never changed - only the preprocessing did. "
            "That is the transfer-learning failure mode in miniature."
        ),
        "skeleton": """import math

def backbone(point):
    # TODO: a fixed "pretrained" feature map (two tanh features)
    ...

def centroid_predict(feature_fn, train, query):
    # TODO: nearest centroid over feature_fn(point)
    ...

def accuracy(feature_fn, train, test):
    # TODO: fraction correct
    ...

# TODO: compare raw, backbone and wrongly shifted inputs
""",
        "implementation": """import math


def backbone(point):
    x, y = point
    return [math.tanh(x * y), math.tanh(x * x - y * y)]


TRAIN = [
    ((1.0, 1.0), 0), ((2.0, 2.0), 0), ((-1.0, -1.0), 0), ((-2.0, -2.0), 0),
    ((1.0, -1.0), 1), ((-1.0, 1.0), 1), ((2.0, -2.0), 1), ((-2.0, 2.0), 1),
]
TEST = [
    ((1.5, 1.5), 0), ((-1.5, -1.5), 0), ((1.5, -1.5), 1), ((-1.5, 1.5), 1),
]


def centroid_predict(feature_fn, train, query):
    groups = {}
    for point, label in train:
        groups.setdefault(label, []).append(feature_fn(point))
    centroids = {
        label: [sum(column) / len(rows) for column in zip(*rows)]
        for label, rows in groups.items()
    }

    def distance(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    return min(centroids, key=lambda label: distance(feature_fn(query), centroids[label]))


def accuracy(feature_fn, train, test):
    correct = sum(centroid_predict(feature_fn, train, point) == label for point, label in test)
    return correct / len(test)


def raw(point):
    return list(point)


def shifted(point):
    return backbone((point[0] + 10, point[1] + 10))


print(f"raw pixels, nearest centroid:      {accuracy(raw, TRAIN, TEST):.2f}")
print(f"frozen pretrained features:        {accuracy(backbone, TRAIN, TEST):.2f}")
print(f"same backbone, inputs shifted +10: {accuracy(shifted, TRAIN, TEST):.2f}")
print("head values (trainable):", 4)
print("backbone values updated: 0 (frozen)")
print("mismatched feature vector:", backbone((11.5, 11.5)))""",
        "line_notes": [
            "The backbone is fixed by hand here - it stands in for pretrained weights you would freeze.",
            "tanh is the saturation: large inputs push every feature to 1 and destroy the differences the head needs.",
            "The head is nearest centroid, four stored numbers for two classes and two features - a stand-in for a linear layer.",
            "Centroids are computed from training features only; the test points are never used to fit them.",
            "The only change between the 1.00 and 0.50 runs is the +10 input shift: preprocessing, not capacity.",
            "Counting trainable values reminds you where the capacity and the overfitting risk actually sit.",
        ],
        "expected_output": """raw pixels, nearest centroid:      0.50
frozen pretrained features:        1.00
same backbone, inputs shifted +10: 0.50
head values (trainable): 4
backbone values updated: 0 (frozen)
mismatched feature vector: [1.0, 0.0]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Transfer accuracy comes out below training from scratch. Do not start by unfreezing more layers. "
            "Check in this order: (1) preprocessing - RGB vs BGR, 0-1 vs 0-255, the exact mean/std of the backbone, "
            "the resize/crop; (2) the label mapping - class ids can be permuted by the dataset; (3) freezing - "
            "print sum(p.numel() for p in model.parameters() if p.requires_grad) and confirm only the head is "
            "trainable; (4) train/eval mode - dropout and batchnorm behave differently; (5) the head's learning "
            "rate and whether the loss is dropping at all; (6) data leakage or a broken split. Visualise a batch "
            "after preprocessing and compare it with an ImageNet-style picture: if it looks wrong, it is wrong. "
            "Only after those are clean is it time to blame the domain gap."
        ),
        "followups": [
            {
                "q": "Freeze the backbone or fine-tune it?",
                "a": "Start frozen: train the head, get a baseline, and see whether it overfits. If the domain is close and the data is plentiful, unfreeze the top blocks with a learning rate an order of magnitude smaller than the head's, and use early stopping. Full fine-tuning is the last step, not the first - it costs compute and can destroy useful features on small data.",
            },
            {
                "q": "Why must preprocessing match the backbone's pretraining?",
                "a": "The weights encode expectations about the input distribution: channel order, scale and per-channel mean/std. Feed 0-255 where the model expects 0-1, or BGR where it expects RGB, and the activations shift or saturate. The features are still 'valid' mathematically but no longer the ones that made the backbone useful. This is the most common silent transfer bug.",
            },
            {
                "q": "What do you do when the domain gap is large?",
                "a": "Prefer a backbone pretrained on the target domain (medical, documents, satellite), or self-supervised pretraining on unlabelled target images. Add domain-appropriate augmentation, unfreeze more layers, and evaluate on a domain-shift holdout instead of a random split. If labels are tiny, a linear probe plus a simple classifier is often more honest than a deep fine-tune.",
            },
            {
                "q": "How do you detect overfitting when only the head trains?",
                "a": "Compare train and validation loss per epoch, watch per-class recall, and stop when validation turns. The head has few parameters, so overfitting usually comes from class imbalance or a noisy validation set rather than capacity. Augmentation, class weights and early stopping are the first levers.",
            },
            {
                "q": "How would you choose between two backbones?",
                "a": "Fix the preprocessing and the head, then compare on the same split with the same budget: accuracy and per-class F1, calibration, latency and memory. A larger backbone that is 2 points better but 5x slower may lose in production. Also check the failure cases - domain-specific backbones often win exactly where ImageNet ones fail.",
            },
        ],
        "spoken_answer": (
            "Transfer learning reuses a backbone pretrained on a large source task and trains a small head on "
            "the target. I freeze first, train the head, and only unfreeze later with a smaller learning rate if "
            "the data supports it. The two things that decide success are domain match and preprocessing match: "
            "the input pipeline has to reproduce the colour order, scale and normalisation the backbone was "
            "trained with. My toy demo makes it concrete: a fixed feature map turns an XOR problem from 50% to "
            "100%, and a forgotten mean shift saturates the features and drops it back to 50% without changing "
            "the head at all. So when transfer underperforms, I debug preprocessing and labels before I blame "
            "the model."
        ),
        "project_drill": [
            {
                "q": "The 'cv-transfer' snippet in app/coach/content/mentor_code_ml.py freezes the backbone, adds a new Linear head and prints sum(p.numel() for p in model.parameters() if p.requires_grad). Why count trainable rather than total parameters?",
                "a": "Because the optimiser only updates parameters with requires_grad=True. The trainable count is the capacity you are risking on the small target dataset; the frozen count is the prior you get for free. Printing both tells you whether the freeze actually worked - a common bug is forgetting that the head's input dimension must match the backbone output.",
            },
            {
                "q": "app/coach/content/extended.py's cv-transfer entry lists 'match preprocessing to the backbone', 'freeze then unfreeze' and 'domain gap matters'. Which would you check first when accuracy is bad, and why?",
                "a": "Preprocessing, because it is cheap to inspect, deterministic to fix, and can silently invalidate everything else. Domain gap is a modelling decision you can only estimate after the pipeline is correct; unfreezing more layers on a broken pipeline just overfits faster.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's cv-augmentation entry says horizontal flip is invalid for text or asymmetric classes. How does augmentation interact with a pretrained backbone?",
                "a": "Pretrained features encode the invariances of their training distribution. Augmentation that preserves labels and matches deployment helps a frozen head generalise; augmentation that destroys the label or the domain statistics can push inputs off the backbone's distribution and hurt. Flip is safe for cats and wrong for text - the label contract decides.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's cv-metrics entry prefers per-class F1, mAP and IoU over plain accuracy. Why does that matter more after transfer on a small, imbalanced dataset?",
                "a": "Accuracy is dominated by the majority class, and a transferred model can look good by predicting it. Per-class recall shows which classes actually transferred; mAP and IoU evaluate the detection and segmentation variants of the same backbone. The metric must match the task and the cost of each error.",
            },
            {
                "q": "app/coach/content/extended.py's cv-transfer entry lists dl-transfer-learning as a related topic. What does that imply about the skills being tested?",
                "a": "The mechanics - freezing, learning-rate tiers, domain shift, catastrophic forgetting - are general transfer-learning ideas, and vision is one application. An interviewer can move from X-rays to text classification and expect the same reasoning. That is why the preprocessing point generalises: tokenisation must match the pretrained language model just as normalisation must match the vision backbone.",
            },
        ],
        "exercise": (
            "Small step: run it unchanged. Then change the shift from +10 to 0 and confirm the accuracy returns "
            "to 1.00; then try a shift of +1 and explain why it may still work while +10 does not. Finally, "
            "replace the centroid head with a 1-nearest-neighbour head and see whether the conclusions change."
        ),
        "common_errors": [
            "Assuming any pretrained model fits any image type - the domain gap is real.",
            "Forgetting to match colour order and normalisation statistics.",
            "Unfreezing everything on a tiny dataset and calling the overfit result 'better'.",
            "Judging by accuracy on an imbalanced validation set.",
            "Training the head while the backbone is still in train mode (dropout, batchnorm updates).",
        ],
        "modifications": [
            "Add a third class and check whether the centroids remain separable.",
            "Change the backbone to [tanh(x), tanh(y)] and explain why XOR drops back to chance.",
            "Scale the inputs by 100 instead of shifting; explain why the sign structure survives but the shift case does not.",
        ],
        "challenge": (
            "Implement a linear probe trained by gradient descent on the backbone features, compare it with "
            "nearest centroid on a held-out set, and report which one is more robust to the +10 preprocessing "
            "shift. Then write the two-line preprocessing guard you would add to the pipeline."
        ),
        "interview": [
            {"q": "When do you freeze a backbone, and when do you fine-tune it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does preprocessing have to match the pretrained model?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a large domain gap with few labels?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "bc-scaling": {
        "depth": "full",
        "intro": (
            "In one sentence: a rollup executes transactions off the main chain, posts a commitment back to it, "
            "and inherits security only for the parts the main chain can actually verify. This lesson separates "
            "execution from settlement, compares optimistic and zk rollups, and makes the trust assumptions of "
            "bridges concrete with runnable code."
        ),
        "what": (
            "Layer 2 scaling moves execution off L1 while keeping data and settlement on L1. A rollup batches "
            "transactions, executes them, and posts the resulting state root (plus data, or a data-availability "
            "commitment) to L1. Optimistic rollups assume the batch is valid and allow anyone to challenge it "
            "with a fraud proof during a challenge window. zk-rollups attach a validity proof that L1 verifies. "
            "A bridge is the contract that locks assets on one side and releases them on the other, and it is a "
            "separate trust boundary."
        ),
        "why": (
            "L1 throughput is limited and every node repeats every transaction, so fees spike. Batching "
            "amortises L1 cost across many users. But 'L2' does not automatically mean 'as secure as L1': data "
            "availability, the sequencer, the proof system and the bridge each add assumptions. Interviewers "
            "want to see that you can separate execution, settlement and data availability, and that you know "
            "where the trust actually lives."
        ),
        "where": [
            "Cheaper transfers and swaps",
            "Exchange deposits and withdrawals across chains",
            "Games and NFT mints where L1 gas would dominate",
            "Payment channels and micro-payments",
            "Cross-chain bridging, where most of the risk is",
        ],
        "how": [
            "Users submit transactions to the L2 sequencer, which orders and executes them.",
            "The batch is compressed and posted to L1 with the new state root (and data or a DA commitment).",
            "Optimistic rollup: assume valid; during the challenge window an honest watcher can submit a fraud proof.",
            "zk-rollup: the prover produces a validity proof; the L1 verifier contract checks it before the state is accepted.",
            "After finality, a user proves their withdrawal on L1 and the bridge releases the corresponding asset.",
            "Cost per transaction = L1 batch cost / transactions + L2 execution + proving + DA costs.",
        ],
        "tradeoffs": [
            "Optimistic: simpler, EVM-equivalent, but withdrawal waits out the challenge window and safety needs an honest watcher.",
            "zk: fast finality and cryptographic validity, but proving is expensive and the complexity is itself a risk.",
            "On-chain data is the strongest availability guarantee; blobs or external DA reduce cost and add an assumption.",
            "Centralised sequencer: fast and cheap, but liveness, ordering and censorship depend on one operator; force-inclusion mitigates it.",
            "Bridges: convenient, but locked funds and admin keys are a separate attack surface - most large losses happen there.",
            "Finality: L2 soft confirmation is instant; L1 finality and withdrawal are much slower - the UI must not conflate them.",
        ],
        "architecture": [
            "wallet -> L2 RPC -> sequencer -> execute -> batch (tx data + state root)",
            "batch -> L1 inbox / commitment -> challenge window (optimistic) or validity proof (zk) -> accepted state",
            "data availability: L1 calldata/blobs, or an external DA layer with its own guarantees",
            "bridge: deposits on L1 -> mint/credit on L2; burn on L2 -> withdrawal proof -> release on L1",
            "monitoring: sequencer liveness, batch posting delay, proof time, bridge balances and admin keys",
        ],
        "worked_example": (
            "A batch of 200 transfers - 100 rounds of alice -> bob -> carol - costs one L1 transaction. If that "
            "L1 transaction costs 0.01 ETH, the cost per transfer is 0.00005 ETH; the demo prints exactly that. "
            "The state root is a hash over sorted (name, balance) pairs, so two nodes with the same state must "
            "agree on the root. A tampered balance changes the root, and recomputing from the transaction list "
            "exposes the mismatch - the data behind an optimistic fraud proof. The bridge demo is the "
            "uncomfortable part: a withdrawal with no burn is rejected, a withdrawal with a burn is paid, and an "
            "admin override pays without a burn. That override is the bridge's trust assumption, and no amount "
            "of L1 security removes it."
        ),
        "skeleton": """import hashlib

def state_root(balances):
    # TODO: canonical serialisation, then sha256
    ...

def apply_transactions(balances, transactions):
    # TODO: check balances, update senders and receivers
    ...

# TODO: build a batch, print the root and the per-tx cost
# TODO: tamper with one balance and show the fraud-proof mismatch
# TODO: model a bridge withdrawal with and without a burn
""",
        "implementation": """import hashlib


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def state_root(balances):
    return digest("|".join(f"{name}:{amount}" for name, amount in sorted(balances.items())))


def apply_transactions(balances, transactions):
    result = dict(balances)
    for tx in transactions:
        sender, receiver, amount = tx.split(":")
        amount = int(amount)
        if result.get(sender, 0) < amount:
            raise ValueError(f"insufficient balance: {tx}")
        result[sender] -= amount
        result[receiver] = result.get(receiver, 0) + amount
    return result


GENESIS = {"alice": 100, "bob": 0, "carol": 0}
BATCH = []
for _ in range(100):
    BATCH += ["alice:bob:1", "bob:carol:1"]

after = apply_transactions(GENESIS, BATCH)
root = state_root(after)
l1_cost = 0.01

print("transactions in batch:", len(BATCH))
print("state root:", root)
print(f"L1 cost: {l1_cost} ETH, cost per tx: {l1_cost / len(BATCH):.8f} ETH")

tampered = dict(after)
tampered["bob"] += 1000
claimed = state_root(tampered)
recomputed = state_root(apply_transactions(GENESIS, BATCH))
print("optimistic claim:", claimed)
print("recomputed root: ", recomputed)
print("fraud proof finds a mismatch:", claimed != recomputed)
print("validity check passes:", recomputed == root)

bridge = {"locked": 50, "paid_out": 0}


def withdraw(bridge, amount, burned_on_l2, admin_override=False):
    if not (burned_on_l2 or admin_override):
        return "rejected"
    bridge["locked"] -= amount
    bridge["paid_out"] += amount
    return "paid"


print("withdraw without burn:", withdraw(bridge, 10, burned_on_l2=False))
print("withdraw with burn:   ", withdraw(bridge, 10, burned_on_l2=True))
print("admin override:       ", withdraw(bridge, 10, burned_on_l2=False, admin_override=True))
print("bridge state:", bridge)""",
        "line_notes": [
            "state_root sorts before hashing: a dict's iteration order must not leak into a consensus value.",
            "The sender balance check is what stops a batch from minting money; a rollup's execution rules live here.",
            "The L1 cost is amortised over the whole batch - that is the entire economic argument for a rollup.",
            "The fraud proof is just recomputation here; a real one is interactive or succinct and proves the state transition, not only the data.",
            "The validity check stands in for a zk verifier: it re-executes rather than verifying a proof, so it shows the idea, not the cost.",
            "The admin override makes the bridge's trust assumption visible: L1 finality does not protect funds held by a contract with an admin key.",
        ],
        "expected_output": """transactions in batch: 200
state root: 0666181f05c1
L1 cost: 0.01 ETH, cost per tx: 0.00005000 ETH
optimistic claim: 4f8e2dc98f29
recomputed root:  0666181f05c1
fraud proof finds a mismatch: True
validity check passes: True
withdraw without burn: rejected
withdraw with burn:    paid
admin override:        paid
bridge state: {'locked': 30, 'paid_out': 20}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user's L2 transaction shows 'confirmed' but their L1 withdrawal never arrives. Separate the "
            "layers: L2 soft confirmation means the sequencer accepted it; it does not mean the batch is on L1, "
            "that the challenge window has passed, or that the withdrawal proof is valid. Check, in order: is "
            "the transaction included in a posted batch (batch number and index)? is the state root accepted on "
            "L1? has the challenge period elapsed? does the withdrawal proof reference the right root and "
            "recipient? is the bridge solvent and unpaused? A second classic: two nodes compute different state "
            "roots because the state was serialised from an unsorted dict - the root is a consensus value, so "
            "the serialisation must be canonical. Print both roots and the serialised strings before touching "
            "the proof code."
        ),
        "followups": [
            {
                "q": "Optimistic or zk rollup - how do you choose?",
                "a": "Optimistic is simpler and usually EVM-equivalent, but withdrawal waits out the challenge window and safety depends on honest watchers. zk gives cryptographic validity and faster finality, at the cost of proving infrastructure and complexity. Choose by what the product needs: fast withdrawals and strong finality favour zk; cheap EVM compatibility and maturity favour optimistic. Both inherit data-availability and sequencer assumptions.",
            },
            {
                "q": "Why is there a challenge period?",
                "a": "Because the optimistic rollup posts a claim, not a proof. Honest watchers need time to detect an invalid batch and submit a fraud proof before the state is final. The window is a trade-off: longer is safer but delays withdrawals; shorter is faster but raises the cost of watching.",
            },
            {
                "q": "What is data availability and why does it matter?",
                "a": "It is the guarantee that the transaction data needed to reconstruct state is published and retrievable. Without it, nobody can verify a fraud proof or recover funds if the sequencer disappears. Posting data to L1 is the strongest guarantee; blobs and external DA layers are cheaper but add assumptions about what those layers retain.",
            },
            {
                "q": "Is a bridge as secure as L1?",
                "a": "No. A bridge is a contract (or a set of contracts plus an operator) holding locked funds, so its code, admin keys and message verification are an additional trust boundary. L2 security and bridge security are separate questions, and bridge exploits are one of the largest sources of losses.",
            },
            {
                "q": "What is the sequencer, and what if it goes down?",
                "a": "It is the node that orders and executes L2 transactions and posts batches. A centralised sequencer is fast but is a single point of liveness failure and can censor or reorder. Force-inclusion mechanisms let users submit through L1 if the sequencer stops, and decentralised sequencing is an active design area.",
            },
        ],
        "spoken_answer": (
            "A rollup moves execution off L1 but keeps settlement there: it executes a batch, posts a state "
            "root and data, and L1 accepts it. Optimistic rollups assume validity and rely on a challenge "
            "period plus fraud proofs; zk rollups attach a validity proof that L1 verifies, which gives faster "
            "finality but costs proving. Either way the trust assumptions are layered: data availability, the "
            "sequencer, the prover or watcher, and the bridge. The bridge is the one I would stress most, "
            "because it holds the funds and often has admin keys - L2 security does not automatically secure "
            "it. The economics are simple amortisation: one L1 transaction spread over thousands of L2 "
            "transactions. I would keep soft L2 confirmation and L1 finality separate in the UX, and I would "
            "never call a dict order canonical in a state root."
        ),
        "project_drill": [
            {
                "q": "The 'bc-scaling' snippet in app/coach/content/mentor_code_cs.py builds commitment = sha256('|'.join(transactions)). Why does the separator matter for a batch commitment?",
                "a": "Without a separator, ['ab', 'c'] and ['a', 'bc'] concatenate to the same string and produce the same commitment - the batch is ambiguous. A canonical serialisation (separator, ordering, encoding) is not cosmetic: the commitment is what L1 stores, so two nodes that serialise differently disagree about reality. It is the same class of bug as hashing an unsorted dict.",
            },
            {
                "q": "The same snippet prints cost per tx in rollup = l1_cost / len(transactions). Which costs does that ignore?",
                "a": "L2 execution, proving (zk) or watcher costs (optimistic), data-availability posting, withdrawal costs and the capital locked in the bridge. It is the L1 amortisation only - the number that makes the pitch, not the full unit economics.",
            },
            {
                "q": "The snippet's 'fraud proof' line is commitment(transactions[:-1]) == batch, which prints False. What does that stand in for, and what does a real fraud proof add?",
                "a": "It stands in for a challenger recomputing the commitment from the published data and showing the sequencer's claim is wrong. A real fraud proof also proves the state transition (or pinpoints the disputed step), is interactive or succinct, and is enforced by the L1 contract - recomputation here is just the conceptual core.",
            },
            {
                "q": "app/coach/content/extended.py's bc-scaling entry says optimistic rollups 'assume validity' with a challenge period while zk-rollups 'prove validity cryptographically'. Which has faster finality, and what does each assume?",
                "a": "zk-rollups finalise faster because L1 verifies the proof immediately; optimistic withdrawals wait out the challenge window. Optimistic assumes at least one honest watcher is alive and can get the data; zk assumes the proof system and verifier are sound. Both assume data availability and a functioning sequencer.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's bc-security entry shows a re-entrant withdraw that pays before updating the balance. Why is that relevant to bridges?",
                "a": "A bridge is a contract holding funds, so classic contract bugs (reentrancy, unchecked external calls, oracle manipulation, access control) are exactly the bridge attack surface. The safe version applies checks-effects-interactions; the bridge adds message verification and admin-key risk on top. 'Layer 2' does not remove smart-contract security - it relocates it.",
            },
        ],
        "exercise": (
            "Small step: run it unchanged. Then add a second invalid transaction (a sender with insufficient "
            "balance) and explain which layer should reject it - execution, not consensus. Finally, change "
            "state_root to iterate the dict without sorting and show that the root changes when insertion order "
            "changes, even though the balances are equal."
        ),
        "common_errors": [
            "Saying 'Layer 2 is as secure as Layer 1 by default' - the topic's myth.",
            "Confusing L2 soft confirmation with L1 finality.",
            "Hashing a dict or list without a canonical serialisation.",
            "Treating the bridge as part of L1's security model.",
            "Quoting L1 amortisation as the full cost per transaction.",
        ],
        "modifications": [
            "Add a withdrawal delay to the bridge and show how the challenge period maps to it.",
            "Sort the transactions before committing and explain why that would reject a valid reordering.",
            "Add a second batch and chain the roots (include the previous root) so history cannot be reordered.",
        ],
        "challenge": (
            "Implement a two-node consistency check: build the same final state by applying the batch in two "
            "different orders (where allowed) and show whether the canonical root agrees. Then write the "
            "one-line rule that makes the serialisation canonical."
        ),
        "interview": [
            {"q": "Explain optimistic versus zk rollups and their trust assumptions.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a bridge a separate security boundary?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does data availability mean for an L2?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "gd-rendering": {
        "depth": "full",
        "intro": (
            "In one sentence: the frame is a queue of draw commands, and its order decides what covers what "
            "while its batching decides how much work the GPU is asked to do. This lesson covers z-order and "
            "layers, texture batching, the camera transform, a runnable render queue and the profiling mindset "
            "the topic asks for."
        ),
        "what": (
            "Rendering is the step that turns the scene into pixels: for each visible drawable, bind its state "
            "(texture, shader, uniforms), issue geometry, and let the GPU rasterise it. In 2D the crucial "
            "decisions are draw order (what occludes what) and batching (how many draw calls share state). A "
            "camera transform maps world coordinates to screen coordinates, while UI is usually drawn in screen "
            "space. The renderer is a pipeline of cull -> sort -> batch -> submit, repeated every frame."
        ),
        "why": (
            "Two sprites in the wrong order is a visible bug - a HUD behind a tree, a foreground tile hidden - "
            "and hundreds of tiny draw calls is a frame-rate bug. Both are cheap to reason about and expensive "
            "to discover late. Understanding the queue also tells you what not to optimise: a shader "
            "micro-optimisation is noise if the frame is bound by draw calls or overdraw."
        ),
        "where": [
            "A UI overlay above the world",
            "Sprite batching in a 2D game",
            "Particle systems with transparency",
            "Minimaps and screen-space HUDs",
            "Tile maps with foreground and background layers",
        ],
        "how": [
            "Collect visible drawables and cull those outside the camera or a layer mask.",
            "Assign a layer (background, world, UI) and a z within it.",
            "Sort by layer then z, using a stable sort so equal keys keep insertion order.",
            "Group consecutive drawables that share texture/shader state into batches.",
            "Transform world positions by the camera; leave UI in screen space.",
            "Submit the queue, then present the frame.",
            "Profile draw calls, overdraw and p99 frame time before touching shaders.",
        ],
        "tradeoffs": [
            "Sorting by z gives correct occlusion but may break batching; sorting by texture batches well but can break layering.",
            "One big atlas reduces state changes but costs memory and can waste space; many small textures are flexible but slow to bind.",
            "Transparency needs back-to-front order; depth testing alone is not enough for alpha.",
            "More layers give control but complicate ordering; too few and unrelated objects fight over z values.",
            "Overdraw (drawing then covering) costs fill rate; culling and front-to-back opaque drawing reduce it.",
            "Profile first: shader work may be irrelevant if the frame is CPU-bound on draw calls.",
        ],
        "architecture": [
            "scene: entities with sprite, layer, z and texture",
            "render queue: cull -> sort by (layer, z) -> batch by texture -> camera transform",
            "submit: one draw call per batch, UI pass in screen space",
            "present: swap buffers",
            "profiling: draw-call count, overdraw, GPU/CPU frame time, p99 not average",
        ],
        "worked_example": (
            "Eight sprites across four textures. Painter's order by z puts the HUD near the end but needs five "
            "draw calls, because the world texture reappears after the player. Sorting by texture gives four "
            "draw calls - the "
            "minimum for four distinct textures - but draws the foreground world sprite after the HUD, so the "
            "foreground would cover the UI. The equal-z pair (tree, rock) keeps insertion order because "
            "Python's sort is stable. The camera maps world (140, 90) to screen (40, 40) with a camera at "
            "(100, 50). The lesson: batching and layering conflict, so engines batch within a layer and keep the "
            "UI pass separate."
        ),
        "skeleton": """sprites = [
    {"name": "sky", "z": 0, "texture": "bg"},
    {"name": "tree", "z": 5, "texture": "world"},
    {"name": "player", "z": 10, "texture": "hero"},
    {"name": "hud", "z": 100, "texture": "ui"},
]

def draw_calls(order):
    # TODO: count texture changes
    ...

def names(order):
    ...

print(names(sorted(sprites, key=lambda s: s["z"])))
print(draw_calls(sorted(sprites, key=lambda s: s["z"])))""",
        "implementation": """sprites = [
    {"name": "sky", "z": 0, "texture": "bg"},
    {"name": "cloud", "z": 2, "texture": "bg"},
    {"name": "tree", "z": 5, "texture": "world"},
    {"name": "rock", "z": 5, "texture": "world"},
    {"name": "player", "z": 10, "texture": "hero"},
    {"name": "foreground", "z": 50, "texture": "world"},
    {"name": "hud", "z": 100, "texture": "ui"},
    {"name": "button", "z": 101, "texture": "ui"},
]


def draw_calls(order):
    calls, last = 0, None
    for sprite in order:
        if sprite["texture"] != last:
            calls += 1
            last = sprite["texture"]
    return calls


def names(order):
    return [sprite["name"] for sprite in order]


by_z = sorted(sprites, key=lambda sprite: sprite["z"])
by_texture = sorted(sprites, key=lambda sprite: (sprite["texture"], sprite["z"]))

print("painter's order:", names(by_z))
print("draw calls:", draw_calls(by_z))
print("texture order: ", names(by_texture))
print("draw calls:", draw_calls(by_texture))
print(
    "texture batching draws the foreground after the HUD:",
    names(by_texture).index("foreground") > names(by_texture).index("hud"),
)
print("equal z keeps insertion order:", names([s for s in by_z if s["z"] == 5]))

camera = {"x": 100, "y": 50}


def to_screen(point, camera):
    return (point[0] - camera["x"], point[1] - camera["y"])


print("world (140, 90) -> screen", to_screen((140, 90), camera))
print("HUD stays in screen space: no camera transform")""",
        "line_notes": [
            "Sorting by z is the painter's algorithm: later draws cover earlier ones.",
            "The texture sort is the batching view: consecutive sprites sharing a texture need one state change.",
            "draw_calls counts texture changes, not sprites - that is why the number is small.",
            "Stable sort keeps equal z in insertion order, so the draw order is deterministic.",
            "The camera subtracts its position; the HUD deliberately skips that transform.",
            "The two orders expose the trade-off: fewer calls can mean worse layering.",
        ],
        "expected_output": """painter's order: ['sky', 'cloud', 'tree', 'rock', 'player', 'foreground', 'hud', 'button']
draw calls: 5
texture order:  ['sky', 'cloud', 'player', 'hud', 'button', 'tree', 'rock', 'foreground']
draw calls: 4
texture batching draws the foreground after the HUD: True
equal z keeps insertion order: ['tree', 'rock']
world (140, 90) -> screen (40, 40)
HUD stays in screen space: no camera transform""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The HUD disappears behind a tree, but only sometimes. Reproduce with the exact camera position "
            "and entity ids, then print the render queue - name, layer, z, texture - in draw order. Look for: a "
            "missing layer field so the HUD competes on z with the world; a sort key that uses (texture, z) "
            "instead of (layer, z); a batcher that merges across layers; the camera transform applied twice to "
            "UI; or a transparent sprite sorted front-to-back. Change one thing, re-print, and compare with the "
            "expected order. If the bug is frame rate instead, count draw calls per frame and check for a "
            "per-frame texture bind or allocation before blaming the shader."
        ),
        "followups": [
            {
                "q": "How do you decide draw order?",
                "a": "Coarse first: layers (background, world, UI) because they encode intent. Within a layer, z or y-sort. For ties, keep insertion order deterministic. Transparency gets its own back-to-front pass.",
            },
            {
                "q": "What is a draw call, and why does batching reduce it?",
                "a": "A draw call is one command to the GPU with a state set-up (shader, texture, uniforms) and a draw. Batching groups many sprites that share state into one call, so CPU overhead and state changes drop. The GPU still processes the same vertices; the win is usually on the CPU and driver side.",
            },
            {
                "q": "How do transparency and depth sorting interact?",
                "a": "Alpha blending needs back-to-front order to look right; a depth buffer alone discards fragments that should have blended. So transparent objects are sorted by distance from the camera, often in a separate pass, while opaque objects can go front-to-back for early-z.",
            },
            {
                "q": "How would you profile a frame?",
                "a": "Measure CPU and GPU time separately, count draw calls and state changes, visualise overdraw, and look at the 99th percentile rather than the average - a hitch is what players notice. Tools: the engine profiler, a GPU capture, and a simple per-frame counter.",
            },
            {
                "q": "How do you handle the camera and the UI?",
                "a": "World sprites go through the camera transform; UI is drawn in screen space after the world, with its own orthographic projection or none at all. Mixing them is a classic source of 'the HUD moved with the world' bugs.",
            },
        ],
        "spoken_answer": (
            "Rendering is a per-frame queue: cull, sort, batch, submit. In 2D the sort decides occlusion - "
            "layers first, z within them, stable order for ties - while batching decides how many draw calls "
            "share texture and shader state. Those goals conflict: sorting by texture batches best but can draw "
            "the foreground over the HUD, so engines keep layers and batch within each. The camera maps world to "
            "screen, and UI deliberately skips it. My demo shows eight sprites where z order needs five calls "
            "and texture order needs four but breaks the HUD - that trade-off is the lesson. I profile draw "
            "calls and p99 frame time before optimising shaders."
        ),
        "project_drill": [
            {
                "q": "The 'gd-rendering' snippet in app/coach/content/mentor_code_ui.py sorts sprites by z and prints the draw order. Why does Python's stable sort matter when two sprites share a z?",
                "a": "Stable sort keeps their insertion order, so the result is deterministic and reproducible. If the order flipped arbitrarily, a foreground and a background sprite at the same z could swap between runs - a bug that is impossible to reproduce. Determinism is a rendering feature.",
            },
            {
                "q": "How would you extend that snippet to count draw calls, and what would the count tell you?",
                "a": "Walk the sorted list and count how often the texture changes - the same approach as the lesson's draw_calls(). It tells you how many state changes the frame costs, the first number to check when the frame is CPU-bound. The z-sorted count is often larger than the texture-sorted one.",
            },
            {
                "q": "app/coach/content/extended.py's gd-rendering entry says 'draw order controls occlusion', 'batching reduces calls' and 'profile before optimising'. Which myth does it warn against?",
                "a": "'More shaders always look better and run fine.' Visual quality and frame cost are separate claims: measure draw calls and frame time before adding effects, and keep the profiler honest about the worst frame.",
            },
            {
                "q": "app/coach/content/mentor_code_ui.py's gd-optimization entry talks about pooling and per-frame allocations. How does that connect to rendering?",
                "a": "Both fight per-frame overhead: a new list or sprite object each frame creates GC pressure, and a new texture bind each sprite creates driver state changes. Pooling objects and batching draws both trade memory for predictable frame time. Optimise the worst frame, not the average.",
            },
            {
                "q": "In app/coach/templates/mentor_lesson.html the lesson sections are laid out in a fixed order. What does that have to do with a render queue?",
                "a": "It is the same idea one level up: a display order encodes importance and occlusion - introduction, mechanism, trade-offs, code, practice, follow-ups, interview material. A stable, explicit order is easier to reason about than letting elements compete with z-index. The lesson template is effectively a painter's order for the page.",
            },
        ],
        "exercise": (
            "Small step: run it unchanged. Then give the foreground sprite z=5 and explain what changes in both "
            "orders. Finally, add a fourth texture and find an arrangement where batching and layering can both "
            "be satisfied by splitting the queue into two layers."
        ),
        "common_errors": [
            "Assuming more shaders always look better and run fine - the topic's myth.",
            "Sorting by texture globally and breaking UI layering.",
            "Using an unstable sort and getting flicker on equal z.",
            "Applying the camera transform to the HUD.",
            "Optimising shaders before counting draw calls.",
        ],
        "modifications": [
            "Add a layer field and sort by (layer, z) instead of z.",
            "Batch within each layer and count calls per layer.",
            "Add a transparent particle layer and sort it back-to-front.",
        ],
        "challenge": (
            "Build a small render queue with layers, z and textures, then measure draw calls and layer "
            "violations for three strategies: z only, texture only, and layer then texture. Report which "
            "strategy is correct and which is fastest, and explain why the answer can differ."
        ),
        "interview": [
            {"q": "How do you order and batch draws in a 2D renderer?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does batching sometimes break layering, and how do you fix it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you profile and fix a frame-rate drop?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "emb-gpio": {
        "depth": "full",
        "intro": (
            "In one sentence: a GPIO pin is a configurable wire with a direction, a level and a weak resistor - "
            "and most of the bugs are electrical, not logical. This lesson covers input and output modes, "
            "pull-up and pull-down, debouncing, and the voltage and current limits that decide whether the "
            "circuit survives."
        ),
        "what": (
            "General-purpose input/output: a pin whose direction and level are set by registers. As an output it "
            "drives high or low (subject to current limits); as an input it reads a level and can enable an "
            "internal pull-up or pull-down so a floating wire does not read noise. Buttons are mechanical and "
            "bounce; LEDs need series resistors; loads beyond the pin's current need a transistor or driver. "
            "The register view: direction register (DDR), output register (PORT), input register (PIN)."
        ),
        "why": (
            "It is the first embedded interface and the one where software meets physics. A floating input reads "
            "random values, a bouncing button fires an interrupt five times, and an LED without a resistor can "
            "exceed the pin's current and damage it. Interviewers use GPIO to check whether you think in "
            "voltage, current and time, not only in code."
        ),
        "where": [
            "A button with a pull-up resistor",
            "Driving an LED with a series resistor",
            "Reading a sensor's digital output",
            "Relays and motors through a transistor driver",
            "Wake-on-interrupt from a key press",
        ],
        "how": [
            "Set the direction: input for sensing, output for driving.",
            "For inputs, enable a pull-up or pull-down so the idle level is defined.",
            "Read the input register; for buttons, sample over time and debounce.",
            "For outputs, write the level register; respect the pin's voltage and current limits.",
            "Use a series resistor for LEDs and a transistor/driver for larger loads.",
            "Measure with a meter or logic analyser when behaviour disagrees with the code.",
        ],
        "tradeoffs": [
            "Software debounce: cheap, tunable, adds latency; hardware RC filter: no CPU cost, but component tolerances and cost.",
            "Pull-up vs pull-down: active-low buttons are conventional because a pull-up idles high and the button shorts to ground; active-high is equally valid but changes the logic.",
            "Polling vs interrupt: polling is simple and debounce-friendly; interrupts wake a sleeping chip but need short ISRs.",
            "Internal pull resistor vs external: internal saves parts but is weak and only defines the level; external gives control over current and noise immunity.",
            "Driving a load from the pin vs a transistor: the pin is limited; a transistor costs a part but protects the chip.",
        ],
        "architecture": [
            "pin pad -> input buffer (Schmitt trigger) -> input register bit",
            "output register bit -> driver -> pin pad",
            "pull-up/pull-down resistor -> pad level when nothing drives it",
            "external circuit: button to ground, LED + series resistor, transistor for loads",
            "software: direction setup -> read/debounce or write -> state machine",
        ],
        "worked_example": (
            "A 24-sample button trace idles high (pull-up), bounces on press, stays low while held, bounces on "
            "release and idles high again. Raw edges: six. A five-sample majority-vote debounce collapses the "
            "bounce clusters and leaves two edges - press and release - while a single-sample glitch never "
            "survives a five-sample window. The pressed check is active-low: clean[10] == 0. The electrical "
            "demo: a 5 V supply, a 2 V LED forward voltage and 10 mA gives R = (5-2)/0.01 = 300 ohm and "
            "P = 3 V * 10 mA = 30 mW; for a 20 mA pin limit the minimum resistor is 150 ohm. The pin never "
            "drives the LED without that resistor."
        ),
        "skeleton": """SAMPLES = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1]

def debounce(levels, window=5):
    # TODO: majority vote over each window
    ...

def edges(levels):
    # TODO: count transitions
    ...

print(debounce(SAMPLES))
print("raw edges:", edges(SAMPLES))
print("clean edges:", edges(debounce(SAMPLES)))
# TODO: LED resistor and power
""",
        "implementation": """SAMPLES = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1]


def edges(levels):
    return sum(1 for before, after in zip(levels, levels[1:]) if before != after)


def debounce(levels, window=5):
    stable = []
    for start in range(len(levels) - window + 1):
        chunk = levels[start:start + window]
        stable.append(1 if sum(chunk) > window / 2 else 0)
    return stable


clean = debounce(SAMPLES)
print("raw samples:      ", SAMPLES)
print("raw edges:        ", edges(SAMPLES))
print("debounced samples:", clean)
print("debounced edges:  ", edges(clean))
print("pressed at sample 10 (active low):", clean[10] == 0)

supply, forward, current = 5.0, 2.0, 0.010
resistor = (supply - forward) / current
power = (supply - forward) * current
print(f"LED resistor for 10 mA: {resistor:.0f} ohm")
print(f"resistor power:        {power * 1000:.0f} mW")
print("10 mA within a 20 mA pin limit:", current <= 0.020)
print(f"minimum resistor for 20 mA: {(supply - forward) / 0.020:.0f} ohm")""",
        "line_notes": [
            "The pull-up defines the idle level: without it the input floats and reads noise.",
            "Active low means pressed is 0, so every consumer of the level must invert it consistently.",
            "The majority vote needs more than half the window to change state - a single bounce cannot flip it.",
            "edges() counts transitions, which is the honest measure of bounce; a stable signal has two.",
            "R = (Vsupply - Vforward) / I is Ohm's law; the resistor drops the difference, not the supply.",
            "Power in the resistor is the voltage across it times the current - the reason a small resistor gets hot.",
        ],
        "expected_output": """raw samples:       [1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1]
raw edges:         6
debounced samples: [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1]
debounced edges:   2
pressed at sample 10 (active low): True
LED resistor for 10 mA: 300 ohm
resistor power:        30 mW
10 mA within a 20 mA pin limit: True
minimum resistor for 20 mA: 150 ohm""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A button press registers three times. Log the raw samples with timestamps first - do not change the "
            "debounce window yet. Check: is the pull resistor actually enabled (a floating pin reads randomly)? "
            "Is the button wired active-low and the code assuming active-high? Is the debounce applied before "
            "edge detection, and is the window shorter than the bounce? Is the ISR triggered on both edges? Fix "
            "by enabling the pull, normalising the polarity once, debouncing by majority vote, and detecting "
            "only the press edge. If instead the LED is dim or the board browns out, measure the pin current "
            "with the resistor you actually used and check it against the datasheet - the code may be fine and "
            "the circuit wrong."
        ),
        "followups": [
            {
                "q": "Why does an input need a pull-up or pull-down?",
                "a": "A CMOS input must not float: with nothing driving it, the voltage can sit in the undefined region and the pin reads noise. A pull resistor defines the idle level and the button or sensor overrides it when active. Without one, the same code reads different values on different days.",
            },
            {
                "q": "How do you debounce a button?",
                "a": "Sample the pin over a window and accept a change only when a majority (or a run of consecutive samples) agrees, or use a timer that restarts on every change and fires after stability. Hardware RC filters do it in analog, at the cost of components and a slower edge. Always debounce before edge detection.",
            },
            {
                "q": "Why not drive an LED directly from a pin?",
                "a": "The pin has a current limit and the LED has almost no resistance; without a series resistor the current is limited only by the driver, which can exceed the pin's rating and damage it or the LED. The resistor sets the current: R = (Vsupply - Vforward) / I. Larger loads need a transistor.",
            },
            {
                "q": "Polling or interrupt for a button?",
                "a": "Polling is simple, pairs naturally with debouncing, and is fine when the main loop is fast. An interrupt can wake a sleeping chip and react immediately, but the ISR must be short and still debounce - a bouncing button can fire it many times. Often the best design is an interrupt that wakes, then polling that debounces.",
            },
            {
                "q": "What happens if you feed 5 V into a 3.3 V input?",
                "a": "The input's protection structures may conduct, stressing or damaging the pin, and the logic may misread. Use a level shifter or a resistor divider, and check the datasheet's absolute maximum ratings. Voltage limits are as real as current limits.",
            },
        ],
        "spoken_answer": (
            "GPIO is the software-physics boundary. A pin is an input or an output; an input needs a pull-up or "
            "pull-down so it never floats, and an output drives a level subject to current limits. Buttons "
            "bounce, so I debounce by majority vote or a timer before edge detection, and I normalise active-low "
            "logic once. LEDs need a series resistor - R equals supply minus forward voltage over the desired "
            "current - and bigger loads need a transistor. My demo shows a bouncing trace collapsing from six "
            "raw edges to two after a five-sample majority vote, and computes 300 ohms and 30 milliwatts for a "
            "10 mA LED at 5 V. When something misbehaves I measure the electrical side before I rewrite the "
            "code."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-gpio snippet sets self.inputs = {'BUTTON': 1} with the comment 'pull-up: 0 means pressed'. Why is active-low the conventional wiring?",
                "a": "A pull-up idles the line high; the button connects it to ground when pressed, so the pressed level is 0. That is the simplest circuit - one resistor, one switch - and it is why the code must invert. Active-high with a pull-down is equally valid; the bug is mixing the two assumptions.",
            },
            {
                "q": "The same snippet's debounce() samples five times and returns sum(readings) > samples / 2. Why majority vote rather than 'take the last reading'?",
                "a": "A single bounce sample cannot flip a majority, while the last reading can be exactly the bounce. The vote trades latency (the window) for stability. A longer window is more stable but delays a real press; it must stay shorter than the shortest event.",
            },
            {
                "q": "The snippet sets gpio.outputs['LED'] = 0 if stable else 1. What two inversions must you keep straight?",
                "a": "The button is active-low (pressed = 0), and the LED may be active-high or active-low depending on whether it is wired to the pin or to ground. Mixing them gives 'LED on when the button is released'. Name the polarity once, in one place, and test both states.",
            },
            {
                "q": "app/coach/content/extended.py's emb-gpio entry says to respect voltage and current limits. The mentor snippet has no resistor or current at all - what does the simulation leave out?",
                "a": "Everything electrical: the pin current limit, the LED forward voltage, the series resistor, and the voltage level of the input. It is a logic model only. That is fine for debounce reasoning and dangerous as a wiring guide - the resistor calculation is the missing half.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-microcontroller snippet uses DDRB and PORTB bit masks. How do those registers relate to GPIO?",
                "a": "DDR is the direction register: a 1 makes the pin an output, 0 an input. On an input, PORT selects the internal pull-up; on an output, it sets the driven level. That is why setting DDRB bit 5 then PORTB bit 5 drives pin 5 high - the two registers together define the pin, and reading PIN gives the actual level.",
            },
        ],
        "exercise": (
            "Small step: run it unchanged. Then change the debounce window from 5 to 2 and explain how the edges "
            "change - which bounce survives? Finally, recompute the resistor for a 3.3 V supply and compare the "
            "power dissipated."
        ),
        "common_errors": [
            "Assuming a pin can drive any load - the topic's myth.",
            "Leaving an input floating with no pull resistor.",
            "Reading the last sample instead of debouncing.",
            "Forgetting that the button is active-low.",
            "Connecting an LED with no series resistor.",
        ],
        "modifications": [
            "Model an external pull-down and an active-high button; update the pressed check.",
            "Add a timer-based debounce and compare its latency with the majority vote.",
            "Add a transistor stage for a 200 mA load and explain why the pin drives the base, not the load.",
        ],
        "challenge": (
            "Write a small pin simulator with direction, pull and an external circuit, then run a bouncing trace "
            "through both a majority-vote and a timer debounce. Report the latency and the number of false "
            "edges for each, and pick one for a wake-on-interrupt button with a justification."
        ),
        "interview": [
            {"q": "How do you configure and read a GPIO pin?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why do buttons need debouncing, and how do you do it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you drive an LED safely from a pin?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
