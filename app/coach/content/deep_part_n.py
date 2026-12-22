"""Deep blueprints, part N: nlp, multimodal and computer vision."""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "nlp-tokenization": {
        "depth": "full",
        "intro": (
            "In one sentence: tokenisation turns text into the discrete units a model can embed - "
            "and the unit is not the word. This topic goes past the definition: the BPE mechanism, "
            "the trade-offs, working code, a real bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Tokenisation maps a string to a sequence of token ids from a fixed vocabulary. "
            "Word-level tokenisers split on whitespace and punctuation; subword tokenisers "
            "(BPE, WordPiece, SentencePiece) start from characters or bytes and learn the most "
            "frequent merges, so common words become one token while rare words stay decomposable."
        ),
        "why": (
            "Models never see text, only ids. The tokenizer fixes the vocabulary, the sequence "
            "length, the cost and the context budget, and it decides how typos, code, other "
            "languages and unseen words are represented. A mismatch between the tokenizer used in "
            "training and the one used at serving is a silent quality bug: the same id maps to a "
            "different embedding."
        ),
        "where": [
            "LLM APIs: billing and context limits are counted in tokens",
            "RAG: chunk sizes should be measured in tokens, not characters",
            "Fine-tuning: padding and truncation happen at token boundaries",
            "Multilingual and code models: the same text costs very different token counts",
            "Classical NLP: whitespace tokens feeding BM25 or a classifier",
        ],
        "how": [
            "Normalise: Unicode NFKC and a casing policy (lowercase for classic NLP, cased for many LLMs).",
            "Pre-tokenise with a regex or rule that splits whitespace and punctuation; keep the scheme identical in training and inference.",
            "Start from a base alphabet: characters, or all 256 bytes for byte-level BPE, which can represent any text.",
            "Count adjacent pairs across the corpus, weighted by word frequency.",
            "Merge the most frequent pair into a new symbol, record the merge, and repeat until the vocabulary budget is reached.",
            "Encode by replaying the learned merges in rank order - never by re-counting pairs on the new text.",
            "Map tokens to ids and add special tokens (BOS, EOS, PAD, UNK when the scheme has one).",
            "Round-trip before trusting it: decode(encode(text)) must return the original text modulo normalisation.",
        ],
        "tradeoffs": [
            "Vocabulary size vs sequence length: a bigger vocabulary shortens sequences but grows the embedding matrix and trains each token less.",
            "Word-level is interpretable and short but has OOV holes and an enormous vocabulary.",
            "Character-level has no OOV but long sequences and weak long-range signal.",
            "Byte-level BPE never has OOV, but non-English text and code can cost several tokens per character.",
            "BPE vs WordPiece vs unigram: frequency merges vs likelihood gains vs probabilistic pruning; SentencePiece keeps whitespace as a symbol and works on raw text.",
            "Aggressive normalisation helps matching but destroys case, accents and formatting that some tasks need.",
            "Padding every batch to the longest sequence wastes compute; dynamic batching trades it back.",
        ],
        "architecture": [
            "offline: corpus -> normaliser -> pre-tokenizer -> BPE trainer -> merges + vocabulary -> tokenizer file",
            "online: text -> the same normaliser/pre-tokenizer -> merge by rank -> ids -> embedding lookup",
            "serving contract: vocabulary size, special-token ids and normalisation must match the trained model exactly",
        ],
        "worked_example": (
            "The code learns six merges over five words. Merge 1 is ('w', 'e') with count 3: it occurs "
            "once in 'lower' and once in each of the two 'newest' entries. Merge 3 is ('st', '</w>') "
            "because 's','t' had just been merged and 'newest' and 'widest' both end that way. "
            "Encoding is a replay: 'lowest' starts as l o w e s t </w> and becomes ['lo', 'we', "
            "'st</w>'] - 3 tokens instead of 7 symbols. But 'newer' becomes ['newe', 'r', '</w>']: "
            "merges learned from 'newest' fire inside a different word, because BPE follows frequency, "
            "not morphology. That is the honest weakness of subwords, and the reason a tokenizer is "
            "evaluated by downstream loss, not by how pretty the splits look."
        ),
        "skeleton": """from collections import Counter

CORPUS = ["low", "lower", "newest", "widest", "newest"]

def initial_vocab(corpus):
    # TODO: each word as a tuple of characters plus an end-of-word marker

def pair_counts(vocab):
    # TODO: count adjacent pairs weighted by word frequency

def merge_pair(vocab, pair):
    # TODO: replace every occurrence of pair with its concatenation

def train(corpus, n_merges=6):
    # TODO: repeat (count the most common pair, merge, record)

def encode(word, merges):
    # TODO: apply the learned merges in order
""",
        "implementation": """from collections import Counter

CORPUS = ["low", "lower", "newest", "widest", "newest"]


def initial_vocab(corpus):
    return Counter(tuple(word) + ("</w>",) for word in corpus)


def pair_counts(vocab):
    pairs = Counter()
    for tokens, freq in vocab.items():
        for left, right in zip(tokens, tokens[1:]):
            pairs[(left, right)] += freq
    return pairs


def merge_pair(vocab, pair):
    left, right = pair
    merged = Counter()
    for tokens, freq in vocab.items():
        out, i = [], 0
        while i < len(tokens):
            if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) == pair:
                out.append(left + right)
                i += 2
            else:
                out.append(tokens[i])
                i += 1
        merged[tuple(out)] += freq
    return merged


def train(corpus, n_merges=6):
    vocab = initial_vocab(corpus)
    merges = []
    for _ in range(n_merges):
        pair, freq = pair_counts(vocab).most_common(1)[0]
        merges.append(pair)
        vocab = merge_pair(vocab, pair)
        print("merge", len(merges), pair, "freq", freq)
    return merges


def encode(word, merges):
    tokens = list(word) + ["</w>"]
    for left, right in merges:
        out, i = [], 0
        while i < len(tokens):
            if i + 1 < len(tokens) and tokens[i] == left and tokens[i + 1] == right:
                out.append(left + right)
                i += 2
            else:
                out.append(tokens[i])
                i += 1
        tokens = out
    return tokens


merges = train(CORPUS)
for word in ("lowest", "newer", "widest"):
    print(word, "->", encode(word, merges))
print("characters vs tokens for 'lowest':", len("lowest") + 1, "->", len(encode("lowest", merges)))""",
        "line_notes": [
            "initial_vocab appends an end-of-word marker so the model can learn word endings; without it 'low' and 'lower' share no boundary signal.",
            "pair_counts weights by frequency: the corpus is a multiset, so a pair in 'newest' counts twice.",
            "merge_pair rewrites every word, not just the pair's source word - that is why a merge learned in 'newest' shows up in 'newer'.",
            "train records pairs in order; encoding must replay that order because later merges assume earlier ones already happened.",
            "encode loops over merges by rank and never re-counts pairs on the new word - the classic mistake that makes training and inference disagree.",
            "The final 7 -> 3 is the only real win: fewer positions for the model to attend over, at the cost of a vocabulary.",
        ],
        "expected_output": """merge 1 ('w', 'e') freq 3
merge 2 ('s', 't') freq 3
merge 3 ('st', '</w>') freq 3
merge 4 ('l', 'o') freq 2
merge 5 ('n', 'e') freq 2
merge 6 ('ne', 'we') freq 2
lowest -> ['lo', 'we', 'st</w>']
newer -> ['newe', 'r', '</w>']
widest -> ['w', 'i', 'd', 'e', 'st</w>']
characters vs tokens for 'lowest': 7 -> 3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a fine-tuned model is good on short prompts but degrades when served on the "
            "same text, and the token ids still look plausible. Cause: the serving tokenizer was "
            "rebuilt from the corpus with a different normalisation, lowercasing rule or merge "
            "order, so ids shift and every embedding is wrong. Diagnose by encoding one fixed "
            "sentence with both tokenizers and printing tokens, ids, vocabulary size and "
            "special-token ids; also check the decode round-trip. Fix: ship the tokenizer file with "
            "the weights, load it from the model directory, and add a test asserting that a known "
            "sentence encodes to known ids. Never rebuild a tokenizer at serve time."
        ),
        "followups": [
            {
                "q": "Why subwords instead of whole words?",
                "a": "Whole words give a huge vocabulary and an OOV hole: a typo or a new product name is unrepresentable. Characters have no OOV but long sequences and weak tokens. Subwords sit between: frequent words are one token, rare words decompose into pieces, the vocabulary stays bounded, and byte-level variants can represent any string at all.",
            },
            {
                "q": "BPE vs WordPiece vs SentencePiece?",
                "a": "All three are subword schemes with different objectives. BPE merges the most frequent adjacent pair. WordPiece merges the pair that most improves corpus likelihood and marks continuations with ##. SentencePiece treats raw Unicode with a whitespace symbol, needs no language-specific pre-tokenisation, and supports unigram-LM training. The family matters less than consistency: the model's vocabulary and the tokenizer must match.",
            },
            {
                "q": "Why does byte-level BPE never produce an unknown token?",
                "a": "Its base alphabet is all 256 byte values, so any UTF-8 string is a sequence of known symbols and merges only combine them. The cost is length: a Devanagari character or an emoji is several bytes, so the same meaning can cost three or four times more tokens than English.",
            },
            {
                "q": "How does tokenisation affect cost and context?",
                "a": "Every bill, context limit and chunk size is in tokens. English averages roughly 0.75 words per token, but code, numbers, URLs and non-Latin scripts are much denser. That is why you measure with the model's own tokenizer instead of len(text)/4, and why truncating a retrieved chunk at a token boundary can silently drop the end of the evidence.",
            },
            {
                "q": "What breaks if you swap the tokenizer after training?",
                "a": "The id-to-embedding mapping. Id 1234 meant one subword during training and something else afterwards, so the model reads noise. Either keep the original tokenizer, or resize and retrain the embedding matrix and output head, then validate on held-out data. A mismatched tokenizer can look like a data bug for days.",
            },
        ],
        "spoken_answer": (
            "Tokenisation converts text into ids from a fixed vocabulary. Word-level splitting is "
            "simple but has OOV words and a huge vocabulary, so modern models use subwords: start "
            "from characters or bytes, repeatedly merge the most frequent pair, and store the merge "
            "list. Encoding replays those merges in rank order. The trade-off is vocabulary size "
            "against sequence length, and the failure mode that matters is inconsistency - a "
            "different normalisation or merge order at serving time silently feeds the model the "
            "wrong embeddings. I verify by round-tripping text and asserting known sentence-to-id "
            "mappings, and I count cost with the model's own tokenizer rather than estimating from "
            "characters."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code.py, key nlp-tokenization, uses re.findall(r\"[a-z0-9']+\", text.lower()). What does it keep and what does it drop?",
                "a": "It keeps apostrophes, so \"isn't\" stays one token, and it lowercases everything. It drops ':' ',' '.' and any other punctuation, and it splits hyphenated words. That is a reasonable bag-of-words choice, but it is a choice: the dropped punctuation is information for tasks like intent detection or code.",
            },
            {
                "q": "app/coach/content/coding.py, exercise nlp-tfidf, tokenises with re.findall(r'[a-z0-9]+', d.lower()). What changes for the same sentence?",
                "a": "The apostrophe is not in the character class, so \"isn't\" becomes [\"isn\", \"t\"] - two tokens instead of one. Same text, different df and idf. That is exactly why the tokenizer has to be fixed before you compare retrieval scores across a project.",
            },
            {
                "q": "app/coach/content/coding.py, exercise rag-bm25, tokenises on whitespace and lowercases. Why is that the weakest of the three?",
                "a": "Punctuation stays glued to the word: \"magic:\" is not \"magic\", so it will not match a query for \"magic\". Whitespace splitting also keeps empty strings for repeated spaces. The exercise's scoring is correct for its contract, but a real retrieval system should normalise punctuation first - and then keep that same tokenizer for queries and documents.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py, key nlp-tfidf, computes math.log(len(docs) / df[w]) with raw counts. What happens for a term in every document, and what happens for an unseen query term?",
                "a": "A term in every document gets idf 0, so it contributes nothing - that is the classic formula's way of neutralising stopwords. An unseen query term has df 0 and the formula divides by zero. The smoothed form log((1 + N) / (1 + df)) + 1 avoids both: ubiquitous terms keep weight 1.0 and unseen terms stay finite. That is why production vectorisers smooth.",
            },
            {
                "q": "app/coach/content/coding.py, exercise nlp-edit-distance: how is WER the same dynamic program?",
                "a": "WER is Levenshtein over word sequences instead of characters, with substitutions, deletions and insertions each costing one, divided by the reference length. The exercise's two-row DP is exactly the recurrence a speech evaluator uses; the only changes are the unit (words) and the normalisation of the final distance.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then raise n_merges to 10 and re-run: which words become one "
            "token, and what happened to 'lowest'? Finally encode a word that never appeared in the "
            "corpus, such as 'slowest', and explain why it still produces a token sequence."
        ),
        "common_errors": [
            "Treating a token as a word when counting cost or context.",
            "Rebuilding the tokenizer at serve time instead of loading the trained one.",
            "Lowercasing during training but not at inference, or the reverse.",
            "Estimating tokens with len(text) // 4 for code or non-English text.",
            "Forgetting special tokens when computing sequence length.",
            "Evaluating a model with a different normalisation than it trained on.",
        ],
        "modifications": [
            "Add a byte fallback: any character missing from the vocabulary becomes its UTF-8 bytes.",
            "Compare token counts for an English paragraph, a Hindi sentence and a Python snippet.",
            "Train without the end-of-word marker and compare 'low' vs 'lower'.",
            "Add a decode function and assert the round-trip over the whole corpus.",
        ],
        "challenge": (
            "Add decode(), then measure the compression ratio (characters per token) on a mixed "
            "corpus of English, code and Hindi. Which input pays the most tokens, and what would "
            "you change in the vocabulary to fix it?"
        ),
        "interview": [
            {"q": "Explain BPE and why LLMs use subwords.", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug a tokenizer mismatch in production?", "company": "OpenAI", "evidence": "COMMON PATTERN"},
            {"q": "Why does the same sentence cost different token counts in different models?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-tfidf": {
        "depth": "full",
        "intro": (
            "In one sentence: TF-IDF scores a term by how often it appears in a document, discounted "
            "by how common it is across the corpus. It is the cheapest strong baseline for retrieval "
            "and text classification - and the direct ancestor of BM25 and hybrid search."
        ),
        "what": (
            "Term frequency (TF) measures how often a term occurs in one document; inverse document "
            "frequency (IDF) measures how rare that term is across the corpus. Their product gives a "
            "weight per term, and each document becomes a sparse vector of those weights. Cosine "
            "similarity then ranks documents against a query."
        ),
        "why": (
            "It needs no training, is interpretable, runs in milliseconds, and is surprisingly hard "
            "to beat on exact-name queries. It also teaches the ideas every modern retrieval stack "
            "reuses: term weighting, length normalisation, and rank fusion with embeddings."
        ),
        "where": [
            "Keyword extraction and tagging",
            "A retrieval baseline before adding embeddings",
            "Logistic regression or SVM on text",
            "Near-duplicate document detection",
            "Ranking sections inside a RAG pipeline",
            "Log analysis where error codes are exact tokens",
        ],
        "how": [
            "Tokenise and normalise consistently for documents and queries.",
            "Count term frequency per document; optionally damp it with 1 + log(count).",
            "Compute document frequency df(t): how many documents contain t.",
            "Compute idf(t) = log((1 + N) / (1 + df(t))) + 1 (smoothed, always positive) or log(N / df(t)) (classic, zero for ubiquitous terms).",
            "Multiply tf by idf for every term.",
            "L2-normalise each vector so cosine becomes a plain dot product.",
            "At query time transform the query with the stored vocabulary and idf, then rank by cosine.",
            "Evaluate with recall@k or nDCG on labelled queries instead of eyeballing the top result.",
        ],
        "tradeoffs": [
            "Raw tf vs sublinear: raw rewards repetition without bound; 1 + log compresses it.",
            "Smoothed vs classic idf: smoothing avoids zero or negative weights and division by zero; the classic form is easier to explain.",
            "L2 normalisation makes cosine length-invariant but loses how much a document matched; some tasks want the raw score.",
            "Lexical vs semantic: exact names, ids and codes favour TF-IDF/BM25; paraphrase favours embeddings.",
            "Sparse vs dense: TF-IDF is interpretable and cheap; embeddings capture synonyms but need a model.",
            "Stopword removal reduces noise but destroys phrases like 'to be or not to be'.",
        ],
        "architecture": [
            "fit (offline): corpus -> tokenizer -> vocabulary + df -> idf table",
            "transform: document -> token counts -> tf-idf weights -> L2 normalise -> sparse vector",
            "query: same transform -> cosine against the document matrix -> top-k",
            "persist: vocabulary, idf and the normalisation choice travel with the index",
        ],
        "worked_example": (
            "The corpus has three documents. 'the' appears in all three, so its smoothed idf is "
            "log(4/4) + 1 = 1.0; 'cat' appears in two, so log(4/3) + 1 = 1.288. The query 'cat mat' "
            "scores d1 highest (0.65) because d1 contains both terms, d3 next (0.269) because it has "
            "'cat', and d2 last (0.0) because it shares nothing. Every document vector has L2 norm "
            "1.0 by construction. Note that 'the' is not removed: idf 1.0 is the baseline weight, so "
            "it still occupies part of the vector and dilutes the informative terms."
        ),
        "skeleton": """import math
import re
from collections import Counter

DOCS = {
    "d1": "the cat sat on the mat",
    "d2": "the dog sat on the log",
    "d3": "the cat ran fast",
}

def tokenize(text):
    # TODO: lowercase and split into alphanumeric runs
    pass

def idf(term, document_frequency, n_docs):
    # TODO: smoothed inverse document frequency
    pass

def tfidf(tokens, document_frequency, n_docs):
    # TODO: sublinear tf * idf, then L2 normalise
    pass

def cosine(a, b):
    # TODO: dot product over the sparse vectors
    pass
""",
        "implementation": """import math
import re
from collections import Counter

DOCS = {
    "d1": "the cat sat on the mat",
    "d2": "the dog sat on the log",
    "d3": "the cat ran fast",
}


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


tokenized = {name: tokenize(text) for name, text in DOCS.items()}
n_docs = len(tokenized)
document_frequency = Counter(term for tokens in tokenized.values() for term in set(tokens))


def idf(term):
    return math.log((1 + n_docs) / (1 + document_frequency[term])) + 1


def tfidf(tokens):
    counts = Counter(tokens)
    weights = {term: (1 + math.log(count)) * idf(term) for term, count in counts.items()}
    norm = math.sqrt(sum(w * w for w in weights.values()))
    return {term: w / norm for term, w in weights.items()}


vectors = {name: tfidf(tokens) for name, tokens in tokenized.items()}


def cosine(a, b):
    return sum(w * b.get(term, 0.0) for term, w in a.items())


query = tfidf(tokenize("cat mat"))
ranking = sorted(vectors, key=lambda name: -cosine(query, vectors[name]))
print("idf('the'):", round(idf("the"), 3))
print("idf('cat'):", round(idf("cat"), 3))
print("norm(d1):", round(math.sqrt(sum(w * w for w in vectors["d1"].values())), 3))
print("ranking:", [(name, round(cosine(query, vectors[name]), 3)) for name in ranking])""",
        "line_notes": [
            "document_frequency counts set(tokens) per document, not every occurrence - df is document-level by definition.",
            "The smoothed idf keeps a term that appears everywhere at weight 1.0 instead of deleting it.",
            "Sublinear tf (1 + log(count)) stops one repeated word from dominating the vector.",
            "Dividing by the L2 norm makes cosine a dot product and stops long documents from winning on length alone.",
            "The query is transformed with the corpus idf, never re-fit - otherwise df changes with every query.",
            "Sorted is stable, so equal scores keep insertion order; sorting ties by document id would be explicit.",
        ],
        "expected_output": """idf('the'): 1.0
idf('cat'): 1.288
norm(d1): 1.0
ranking: [('d1', 0.65), ('d3', 0.269), ('d2', 0.0)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a query for a rare error code returns an unrelated long document. Cause: the "
            "vectorizer was re-fit on the query, so every query term has df 1 and identical idf; "
            "ranking degenerates to term frequency and long documents win. Diagnose by printing df "
            "and idf for the query terms with and without refitting. Fix: fit once on the corpus, "
            "persist vocabulary and idf, and only transform the query. A cousin of this bug is "
            "fitting on train+test: the document frequencies leak and offline scores look better "
            "than production."
        ),
        "followups": [
            {
                "q": "Why L2-normalise the vectors?",
                "a": "Because cosine is the dot product divided by both lengths. Normalising removes length from the comparison, so a short precise document is not buried under a long one that repeats terms. It also makes scores comparable across queries. The cost is losing absolute magnitude - if you care how strongly a document matched, keep the raw norm separately.",
            },
            {
                "q": "TF-IDF vs BM25?",
                "a": "BM25 replaces unbounded term frequency with a saturating function controlled by k1 and normalises by document length with b. TF-IDF is the simpler ancestor: linear or sublinear tf, no length term beyond the cosine. BM25 usually wins on retrieval; TF-IDF is easier to explain and to implement in a few lines.",
            },
            {
                "q": "Why sublinear term frequency?",
                "a": "Ten occurrences are not ten times as informative as one. 1 + log(count) keeps the ordering while compressing the scale, so one noisy repeated word cannot dominate the vector. Raw counts are still fine for classification where the downstream model can learn the non-linearity itself.",
            },
            {
                "q": "When does TF-IDF beat embeddings?",
                "a": "On exact matches: product codes, error strings, names, legal citations, and any domain where the vocabulary is rare and literal. It also wins when there is no training data, when latency is tiny, and when you must explain why a document was returned. Hybrid retrieval uses both because their failure modes are complementary.",
            },
            {
                "q": "What about query terms that never occurred in the corpus?",
                "a": "Classic idf = log(N / df) divides by zero when df is 0, so you must guard it. The smoothed form log((1 + N) / (1 + df)) + 1 gives an unseen term the largest finite weight, which is reasonable: it cannot match anything, but it does not crash or distort the others. The term simply contributes nothing to the dot product because no document contains it.",
            },
        ],
        "spoken_answer": (
            "TF-IDF represents each document as a sparse vector: term frequency times inverse "
            "document frequency, usually with sublinear tf and L2 normalisation. IDF is what makes "
            "it interesting - a term that appears everywhere carries no information, a rare term "
            "carries a lot. At query time I transform the query with the same vocabulary and idf and "
            "rank by cosine. Its limits are lexical: no synonyms, no word order, no context. It is "
            "still the baseline I always run first, it is the engine behind BM25, and in a hybrid "
            "system it covers exactly the exact-match cases embeddings miss. The bug I watch for is "
            "re-fitting the idf at query time or on test data."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py, exercise nlp-tfidf, sets tf = count / total and rounds to 6 decimals. Why divide by document length, and how is that different from L2 normalisation?",
                "a": "Dividing by total tokens makes tf a proportion, so a long document does not get larger weights just by having more words. L2 normalisation instead divides the whole weighted vector by its Euclidean norm. The two differ: length-normalised tf still leaves the vector's magnitude dependent on which terms are present, while L2 puts every document on the unit sphere. Cosine needs the second; some classifiers prefer the first.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py, key nlp-tfidf, uses math.log(len(docs) / df[w]) with raw counts. What happens for 'the', and can idf be negative?",
                "a": "'the' appears in every document, so log(3/3) = 0 and it contributes nothing. A term appearing in more than half the documents gets log(N/df) < 0, a negative weight - mathematically legal, but strange to explain and it can flip the sign of a similarity. The smoothed form used in the implementation never goes below 1.0, which is why production vectorisers smooth.",
            },
            {
                "q": "app/coach/content/coding.py, exercise rag-bm25: BM25 keeps the same idf idea but changes tf. Which TF-IDF weakness does each BM25 term fix?",
                "a": "The k1 term saturates term frequency so the tenth occurrence adds little; the b term normalises by document length relative to the average, so long documents are penalised explicitly instead of implicitly through cosine. That is the whole upgrade: same lexical matching, better weighting.",
            },
            {
                "q": "app/coach/content/coding.py has both rag-cosine and rag-normalize-embeddings. Why are they separate exercises?",
                "a": "Because cosine is dot product over magnitudes, and normalising first is the optimisation that removes the denominator. The cosine exercise guards zero vectors and mismatched lengths; the normalisation exercise shows the invariant. In a real index you normalise once at write time, then use a plain dot product at query time - much faster.",
            },
            {
                "q": "app/coach/content/generative_ai.py, topic genai-bm25-rrf: why fuse BM25 and embedding results by rank instead of adding their scores?",
                "a": "The scores live on different, query-dependent scales: BM25 is unbounded and depends on term counts, cosine is bounded but has its own distribution. Adding them requires an arbitrary weight and calibration. Reciprocal rank fusion only uses positions, so it is robust without tuning - the trade-off is discarding score magnitude, which can matter when one retriever is far more confident.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the L2 normalisation and re-run: do the rankings "
            "change? Now add a fifth document that repeats 'the' fifty times and re-run with and "
            "without normalisation - explain the difference."
        ),
        "common_errors": [
            "Re-fitting idf on the query or on the test set.",
            "Lowercasing documents but not queries.",
            "Calling unnormalised dot products cosine similarity.",
            "Using classic idf where df can be 0 (division by zero) or above N/2 (negative weights).",
            "Trusting TF-IDF to match synonyms - it is purely lexical.",
            "Reporting one query's top result instead of recall@k over labelled queries.",
        ],
        "modifications": [
            "Switch to sublinear TF and compare the ranking.",
            "Drop stopwords using the idf table and see what changes.",
            "Add a bigram feature ('cat mat') and see whether ranking improves.",
            "Replace idf with BM25 weights and compare on the same queries.",
        ],
        "challenge": (
            "Build recall@k for five labelled queries over this tiny corpus. Which failure is more "
            "common: missing the right document entirely, or ranking it below noise?"
        ),
        "interview": [
            {"q": "Explain TF-IDF and its limits.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "TF-IDF vs BM25 - when do you choose each?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a retrieval baseline?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-images": {
        "depth": "full",
        "intro": (
            "In one sentence: an image is just a height x width x channel array of numbers, and most "
            "vision bugs are preprocessing bugs - channel order, dtype, scale or layout. This topic "
            "makes those bugs visible in a few lines of numpy."
        ),
        "what": (
            "A digital image is a 3D array: H rows, W columns, C channels (3 for RGB, 1 for "
            "grayscale, 4 with alpha). Values are usually uint8 in 0-255 or float in 0-1 or "
            "standardised. A batch adds a leading dimension: N x H x W x C in TensorFlow, N x C x H "
            "x W in PyTorch."
        ),
        "why": (
            "A model only sees the tensor you built. If OpenCV handed you BGR and the model was "
            "trained on RGB, if you divided by 255 twice, or if a uint8 subtraction wrapped around, "
            "the architecture is irrelevant - the input is already wrong. Shape, dtype, range and "
            "channel order are the four things to assert at the batch boundary."
        ),
        "where": [
            "Classification and detection pipelines",
            "Augmentation before training",
            "Serving: JPEG decode to tensor",
            "Medical and industrial images (16-bit, single channel)",
            "Video: a stack of frames as a 4D tensor",
        ],
        "how": [
            "Decode to an array: PIL or OpenCV give HWC uint8, and OpenCV is BGR by default.",
            "Convert colour space explicitly: BGR to RGB when the model was trained on RGB.",
            "Resize or letterbox to the model's input size; choose interpolation by content (bilinear for images, nearest for masks).",
            "Convert to float and scale consistently: /255 for [0, 1], or per-channel (x - mean) / std for pretrained models.",
            "Reorder axes to the framework layout (HWC to CHW) and add the batch dimension.",
            "Run the model, then invert the transform (denormalise, RGB, clip) before visualising predictions.",
            "Assert dtype, shape, min/max and channel means at the batch boundary.",
        ],
        "tradeoffs": [
            "Resize vs crop vs letterbox: distortion vs lost content vs padded compute.",
            "uint8 vs float32: four times less memory vs arithmetic safety and precision.",
            "Per-channel standardisation helps pretrained models but makes images unviewable without inversion.",
            "Nearest vs bilinear: masks and labels must be nearest; photographs look better bilinear.",
            "HWC vs CHW: HWC is how cameras store data, CHW is what PyTorch convolutions want; the transpose is cheap but easy to forget.",
            "Augment on CPU vs GPU: flexibility vs throughput.",
        ],
        "architecture": [
            "forward: bytes -> decoder -> HWC uint8 -> colour conversion -> geometry (resize/crop/pad) -> dtype and scale -> normalise -> CHW -> batch -> model",
            "inverse for visualisation: batch -> CHW to HWC -> denormalise -> clip -> uint8 -> save",
            "contract: training and serving must share the exact same transform chain",
        ],
        "worked_example": (
            "The 4 x 5 x 3 image has a red ramp across columns, constant green and a blue ramp down "
            "rows, so the channel means are [80, 100, 75]. Adding a batch axis and transposing gives "
            "NCHW (1, 3, 4, 5), and dividing by 255 gives means [0.314, 0.392, 0.294]. Reversing the "
            "channel axis - what happens when BGR is fed to an RGB model - turns the 'red' mean into "
            "75, the blue channel. Grayscale contracts the channel axis with the luma weights and "
            "returns H x W. Slicing [::2, ::2] is nearest-neighbour downsampling: it drops pixels "
            "instead of averaging them, which aliases textures and thin structures."
        ),
        "skeleton": """import numpy as np

# TODO: build a small H x W x 3 uint8 image
image = None

# TODO: print its shape and per-channel means

# TODO: convert to a float batch in NCHW order, scaled to [0, 1]

# TODO: show what a BGR/RGB swap does to the channel means

# TODO: convert to grayscale with the luma weights

# TODO: downsample by slicing and explain what interpolation is missing
""",
        "implementation": """import numpy as np

image = np.zeros((4, 5, 3), dtype=np.uint8)
image[..., 0] = np.arange(5) * 40                  # red ramp across columns
image[..., 1] = 100                                 # constant green
image[..., 2] = np.arange(4)[:, None] * 50           # blue ramp down rows
print("HWC shape:", image.shape)
print("pixel (0, 0) RGB:", image[0, 0].tolist())
print("channel means:", image.reshape(-1, 3).mean(axis=0).round(1).tolist())

batch = image[None].transpose(0, 3, 1, 2).astype(np.float64) / 255.0
print("NCHW shape:", batch.shape)
print("normalised means:", batch.mean(axis=(0, 2, 3)).round(3).tolist())

# OpenCV reads BGR; a model trained on RGB needs an explicit swap.
bgr = image[..., ::-1]
print("first channel of BGR is blue:", int(bgr[0, 0, 0]))
print("red mean if BGR is fed as RGB:", round(float(bgr.reshape(-1, 3).mean(axis=0)[0]), 1))

gray = image @ np.array([0.299, 0.587, 0.114])
print("gray shape:", gray.shape,
      "range:", (round(float(gray.min()), 1), round(float(gray.max()), 1)))

sliced = image[::2, ::2]
print("nearest-neighbour slice shape:", sliced.shape)""",
        "line_notes": [
            "The array is HWC: rows, columns, channels - the last axis is what the luma weights contract over.",
            "np.arange(5) broadcasts across rows while np.arange(4)[:, None] has shape (4, 1) to broadcast down rows; the None is the whole trick.",
            "transpose(0, 3, 1, 2) moves channels in front for PyTorch; TensorFlow keeps NHWC.",
            "Dividing by 255 maps uint8 to [0, 1]; if the pretrained model expects ImageNet mean/std this is only step one.",
            "The slice [..., ::-1] reverses the last axis - cheap, and the most common silent colour bug.",
            "[::2, ::2] is nearest-neighbour: it keeps every other pixel, so fine detail aliases instead of being averaged.",
        ],
        "expected_output": """HWC shape: (4, 5, 3)
pixel (0, 0) RGB: [0, 100, 0]
channel means: [80.0, 100.0, 75.0]
NCHW shape: (1, 3, 4, 5)
normalised means: [0.314, 0.392, 0.294]
first channel of BGR is blue: 0
red mean if BGR is fed as RGB: 75.0
gray shape: (4, 5) range: (58.7, 123.6)
nearest-neighbour slice shape: (2, 3, 3)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a pretrained classifier is confident but wrong on images that look fine in "
            "matplotlib, and the channel means at the batch boundary are [75, 100, 80] instead of "
            "[80, 100, 75]. Cause: OpenCV decoded BGR and the pipeline never swapped to RGB, so red "
            "and blue are exchanged. Diagnose by printing channel means, comparing with a reference "
            "image processed by the training pipeline, and visualising the tensor after "
            "denormalising. Fix: convert once at decode (cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), "
            "assert the channel order in a test, and keep a golden image with known means."
        ),
        "followups": [
            {
                "q": "Why is uint8 arithmetic dangerous?",
                "a": "It wraps: 250 + 10 becomes 4, and negative values become large positives. Augmentations and normalisation must convert to float first, or a bright image silently becomes dark. Integer division also truncates, so scaling by 255 // 2 loses half the range. Convert once at the start of the transform chain and keep float32 until saving.",
            },
            {
                "q": "Why do OpenCV and matplotlib disagree about colours?",
                "a": "OpenCV represents colour as BGR by convention while matplotlib expects RGB. The array has no colour space attached - the library decides how to interpret the last axis. That is why the same PNG looks blue in one and red in the other, and why the swap must happen exactly once, at decode.",
            },
            {
                "q": "Why normalise with ImageNet mean and std?",
                "a": "A pretrained network's filters were learned on inputs with roughly zero mean and unit variance per channel. Feeding [0, 1] instead shifts every activation and usually drops accuracy. The exact constants must match the model's training preprocessing; using the wrong ones is a common silent regression.",
            },
            {
                "q": "NCHW or NHWC?",
                "a": "PyTorch uses NCHW, TensorFlow defaults to NHWC, and some GPU kernels are much faster in channels-last. The data is the same, only the strides change. Pick the layout the framework expects at the model boundary, and do the transpose once rather than scattering it through the pipeline.",
            },
            {
                "q": "Why letterbox instead of plain resize?",
                "a": "Resizing to a square distorts aspect ratio, which hurts thin objects and face geometry. Letterboxing scales uniformly and pads the remainder, preserving shapes - at the cost of wasted pixels. You must record the scale and padding to map predicted boxes back to the original coordinates.",
            },
        ],
        "spoken_answer": (
            "An image is an HWC array of numbers, and a batch is NCHW or NHWC depending on the "
            "framework. The four properties that matter are shape, dtype, value range and channel "
            "order. I always assert them at the batch boundary because the model cannot recover from "
            "a BGR image, a uint8 overflow or a double normalisation. The pipeline is decode, convert "
            "colour, resize or letterbox, convert to float, scale or standardise, transpose, batch - "
            "and for visualisation the exact inverse. Augmentation and mask resizing have their own "
            "rules: nearest for labels, bilinear for photographs. In practice this discipline "
            "prevents more bugs than any architecture change."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py, key cv-images, assigns image[1:3, 1:3] = [255, 0, 0]. What colour does that actually show in OpenCV, and why?",
                "a": "OpenCV treats the last axis as BGR when it displays or writes, so [255, 0, 0] is blue there while matplotlib shows red. The array itself carries no colour space - only the library does. That is the cleanest demonstration that channel order is a convention, not a property of the data.",
            },
            {
                "q": "The same snippet computes gray = image @ np.array([0.299, 0.587, 0.114]). Why does the result have shape H x W, and what does it assume about channel order?",
                "a": "The matrix product contracts the last axis of length 3, leaving H x W. The coefficients are Rec. 601 luma weights for RGB, so applying them to a BGR array weights blue as if it were red - wrong luminance, not an error. The shape stays correct, which is exactly the kind of bug that survives a shape assertion.",
            },
            {
                "q": "app/coach/content/deep_part_g.py, key dl-cnn, prints image.shape and feature_maps.shape before the values. Why is that ordering deliberate?",
                "a": "Because spatial-shape mistakes are the dominant CNN failure, and a wrong shape often raises only much later in a matmul. Printing the shape at each step localises the error immediately. It also forces you to say the layout out loud - H x W vs C x H x W - which is where channel-order confusion starts.",
            },
            {
                "q": "app/coach/content/coding.py, exercise dl-max-pool, operates on a square nested list without any channel axis. What must you add before it is a real image operation?",
                "a": "Batch and channel dimensions, and the pooling must run independently per channel - pooling across channels would mix colour information. The exercise also assumes the size divides the matrix; for odd sizes you must crop or pad first, or the reshape-based versions misgroup pixels. It is a good teaching example precisely because it isolates the spatial idea.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py, key cv-augmentation, uses np.rot90 for rotate and im[:, ::-1] for flip. Why are these exact, and why is a 30-degree rotation a different problem?",
                "a": "90-degree rotations and flips are permutations of the grid: every source pixel maps exactly to a destination pixel, no new values needed. An arbitrary angle lands between pixels, so you must resample - bilinear for images, nearest for masks and boxes - and decide how to fill the border. The distinction between exact grid operations and interpolating ones is the core of augmentation correctness.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the image to dtype uint8 and add 250 to every pixel "
            "before normalising - explain the wrap-around you get. Finally, swap the channel order "
            "twice and prove the result is identical to the original."
        ),
        "common_errors": [
            "Feeding BGR to an RGB model (or the reverse).",
            "Normalising twice, or forgetting that a pretrained transform already normalises.",
            "Doing augmentation arithmetic in uint8 and wrapping around.",
            "Resizing masks with bilinear interpolation, creating labels that never existed.",
            "Assuming the framework accepts any input size.",
            "Visualising a standardised tensor without denormalising it.",
        ],
        "modifications": [
            "Standardise with ImageNet mean/std and print the new channel means.",
            "Implement bilinear downsampling by hand and compare it with the [::2, ::2] slice.",
            "Add a letterbox function that records the scale and padding.",
            "Convert to grayscale with the wrong weights on purpose and measure the difference.",
        ],
        "challenge": (
            "Write a transform chain and its exact inverse, then assert that for 100 random images "
            "the round-trip returns the original within uint8 rounding. Which step is hardest to "
            "invert, and why?"
        ),
        "interview": [
            {"q": "What is an image tensor, and what are the common preprocessing bugs?", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
            {"q": "Why is BGR vs RGB such a frequent bug?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug a model that is accurate offline and wrong in production?", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-convolution": {
        "depth": "full",
        "intro": (
            "In one sentence: a convolution slides one small learned kernel over the input, reusing "
            "the same weights at every position - which encodes locality and translation "
            "equivariance, and makes the output size arithmetic the thing you debug most. This topic "
            "covers the mechanism, the shape formula, receptive fields and parameter counts."
        ),
        "what": (
            "A convolutional layer applies K learned kernels of size k x k across all positions of "
            "the input. Each output position is the elementwise product of the kernel with its local "
            "window, summed, plus a bias. In deep learning the operation is technically "
            "cross-correlation (the kernel is not flipped), but since kernels are learned the "
            "distinction is only a reparameterisation."
        ),
        "why": (
            "Images have local structure and the same feature can appear anywhere. Weight sharing "
            "encodes both priors, giving sample efficiency and far fewer parameters than a dense "
            "layer. Understanding padding, stride, dilation and receptive field is what lets you "
            "reason about what the network can see - and fix shape errors in minutes instead of hours."
        ),
        "where": [
            "Edge and texture detection",
            "CNNs for classification, detection and segmentation",
            "1D convolutions over audio, text and time series",
            "Feature extractors inside vision transformers and diffusion U-Nets",
            "Depthwise-separable blocks on mobile devices",
        ],
        "how": [
            "Choose kernel size k, padding p, stride s and dilation d.",
            "Compute the output size: (n + 2p - d*(k-1) - 1) // s + 1, for every spatial dimension.",
            "Slide the kernel, take the elementwise product with the window, sum, add the bias.",
            "Stack layers: the receptive field grows by (k-1) * jump per layer, where jump is the product of previous strides.",
            "Add a non-linearity between convolutions - two stacked linear convs collapse into one linear map.",
            "Downsample with stride or pooling to trade resolution for channels and compute.",
            "Count parameters: C_in * k * k * C_out + C_out, and compare with the dense alternative.",
        ],
        "tradeoffs": [
            "Stride vs pooling: learnable and cheap vs parameter-free and somewhat invariant.",
            "Small kernels stacked vs one large kernel: same receptive field, fewer parameters but more sequential operations.",
            "Dilation grows the field with no extra parameters but introduces gridding artifacts.",
            "Depthwise-separable cuts multiply-adds by roughly k^2, but mixes channels only in the 1x1 step.",
            "Translation equivariance is a prior, not invariance: a classifier still needs global pooling.",
            "Convolution's locality bias vs attention's content-based global routing: data efficiency vs flexibility.",
        ],
        "architecture": [
            "forward: NCHW input -> [conv -> norm -> activation] x L -> downsample -> ... -> global average pool -> linear -> logits",
            "bookkeeping: track output shape, jump and receptive field after every layer",
            "separable block: depthwise conv (one kernel per channel) -> pointwise 1x1 conv (channel mixing)",
        ],
        "worked_example": (
            "A 7 x 7 input with a 3 x 3 kernel gives valid output 5 x 5; pad 1 restores 7 x 7; stride 2 "
            "gives 3 x 3; dilation 2 also gives 3 x 3 but each output sees a 5 x 5 span with holes. "
            "Three 3 x 3 layers with stride 2 have a receptive field of 15: 1 -> 3 -> 7 -> 15, because "
            "the jump doubles each time. A 3-in, 8-out 3 x 3 conv has 3*3*3*8 + 8 = 224 parameters, "
            "while a dense layer connecting the same 32 x 32 x 3 input to a 32 x 32 x 8 output needs "
            "25,174,016 - about 112,000 times more. That ratio is weight sharing."
        ),
        "skeleton": """import numpy as np

def out_size(n, k, stride=1, pad=0, dilation=1):
    # TODO: the shape formula
    pass

def conv2d(x, kernel, stride=1, pad=0, dilation=1):
    # TODO: pad, compute output shape, slide the window, sum
    pass

image = np.arange(49, dtype=float).reshape(7, 7)
edge = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=float)

# TODO: print shapes for valid, pad=1, stride=2 and dilation=2

# TODO: compute the receptive field of three stride-2 3x3 layers

# TODO: compare conv parameter count with a dense layer
""",
        "implementation": """import numpy as np


def out_size(n, k, stride=1, pad=0, dilation=1):
    return (n + 2 * pad - dilation * (k - 1) - 1) // stride + 1


def conv2d(x, kernel, stride=1, pad=0, dilation=1):
    if pad:
        x = np.pad(x, pad)
    kh, kw = kernel.shape
    oh = out_size(x.shape[0], kh, stride, 0, dilation)
    ow = out_size(x.shape[1], kw, stride, 0, dilation)
    out = np.zeros((oh, ow))
    for i in range(oh):
        for j in range(ow):
            window = x[i * stride:i * stride + dilation * (kh - 1) + 1:dilation,
                       j * stride:j * stride + dilation * (kw - 1) + 1:dilation]
            out[i, j] = float((window * kernel).sum())
    return out


image = np.arange(49, dtype=float).reshape(7, 7)
edge = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=float)
print("valid:", conv2d(image, edge).shape)
print("same (pad=1):", conv2d(image, edge, pad=1).shape)
print("stride=2:", conv2d(image, edge, stride=2).shape)
print("dilation=2:", conv2d(image, edge, dilation=2).shape)
print("out_size(32, 3, stride=2):", out_size(32, 3, stride=2))

rf, jump = 1, 1
for _ in range(3):
    rf += (3 - 1) * jump
    jump *= 2
print("three 3x3 stride-2 layers -> receptive field", rf)

conv_params = 3 * 3 * 3 * 8 + 8
dense_params = (32 * 32 * 3) * (32 * 32 * 8) + (32 * 32 * 8)
print("conv params:", conv_params)
print("dense params:", dense_params)
print("dense / conv:", dense_params // conv_params)""",
        "line_notes": [
            "out_size is the formula every shape bug comes from: (n + 2p - d*(k-1) - 1)//s + 1.",
            "Zero padding keeps the spatial size but adds border effects: edge pixels see fewer real inputs.",
            "The slice step of dilation selects every d-th pixel - a bigger field with no extra parameters.",
            "The window product is cross-correlation, not mathematical convolution; frameworks do the same because kernels are learned.",
            "Receptive field update: rf += (k - 1) * jump; jump *= stride, where jump is the product of all previous strides.",
            "Parameter sharing is the story: the same 3 x 3 kernel is applied at all 25 positions of the 7 x 7 input.",
        ],
        "expected_output": """valid: (5, 5)
same (pad=1): (7, 7)
stride=2: (3, 3)
dilation=2: (3, 3)
out_size(32, 3, stride=2): 15
three 3x3 stride-2 layers -> receptive field 15
conv params: 224
dense params: 25174016
dense / conv: 112384""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: RuntimeError: mat1 and mat2 shapes cannot be multiplied in the classifier "
            "after a few conv and pool layers - or worse, a silent reshape that groups the wrong "
            "pixels. Cause: a missing padding or an odd input size, so the spatial size after "
            "pooling is 6 x 6 instead of the expected 7 x 7. Diagnose by printing shapes after "
            "every layer and checking each with out_size(n, k, s, p, d); verify pooling divides the "
            "size. Fix with padding=1 for 'same', adaptive average pooling before the head, or "
            "pad/crop the input - never by flattening blindly."
        ),
        "followups": [
            {
                "q": "Why does a convolution have fewer parameters than a dense layer - and is it always cheaper in compute?",
                "a": "Parameters are shared across positions, so the count is C_in*k*k*C_out instead of the product of all inputs and outputs. Compute is a different question: the same kernel is applied at every position, so FLOPs scale with the number of positions. For a small input a dense layer can be cheaper in total multiplications; for large images the sharing wins on both memory and sample efficiency.",
            },
            {
                "q": "Why do frameworks call cross-correlation convolution?",
                "a": "Because kernels are learned: flipping or not flipping is just a reparameterisation of the weights. It matters only when mixing in a true mathematical convolution (signal processing) or when deriving the backward pass, where the flip reappears in the gradient formula. PyTorch, TensorFlow and JAX all implement cross-correlation.",
            },
            {
                "q": "What does a 1x1 convolution do?",
                "a": "It mixes channels at each position independently - a per-pixel linear layer. It changes channel count cheaply, adds non-linearity between channel projections, and is the pointwise half of a depthwise-separable block. It does nothing spatially: the receptive field stays 1 x 1.",
            },
            {
                "q": "How does dilation grow the receptive field, and what is the catch?",
                "a": "Dilation spaces the kernel taps d pixels apart, so a 3 x 3 kernel with d=2 covers 5 x 5 with the same nine weights. The catch is gridding: the field has holes, and stacking the same dilation can miss thin structures. Hybrid dilation schedules or dilated-plus-pointwise combinations mitigate it.",
            },
            {
                "q": "Convolution or attention?",
                "a": "Convolution bakes in locality and translation equivariance: strong data efficiency, linear cost in pixels. Attention routes information by content across the whole input: more flexible, quadratic cost, needs more data. Most vision systems use both - a convolutional stem for local features, attention for global mixing - and the choice is really about data size and latency budget.",
            },
        ],
        "spoken_answer": (
            "A convolution applies the same small kernel at every spatial position, so it has "
            "weight sharing, locality and translation equivariance built in. The mechanics are "
            "simple - windowed product and sum - but the arithmetic is what matters: output size is "
            "(n + 2p - d*(k-1) - 1)//s + 1, parameters are C_in*k*k*C_out, and receptive field "
            "compounds as (k-1)*jump with jump multiplying by stride. That explains why stacking "
            "small kernels is usually better than one large one, and why dilation buys a bigger "
            "field for free. I debug CNNs by printing shapes layer by layer, never by guessing. The "
            "main limitation is that the field is fixed by architecture, which is exactly what "
            "attention fixes."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/deep_part_g.py, key dl-cnn, counts dense_params = image.size * feature_maps[0].size + feature_maps[0].size. Why is that comparison fair to convolution?",
                "a": "It compares the same input and the same output grid. A dense layer connecting every input pixel to every output unit needs that product of sizes; the convolution reuses one 3 x 3 kernel at all positions. Holding input and output fixed is what isolates weight sharing as the difference, rather than conflating it with output size.",
            },
            {
                "q": "app/coach/content/deep_part_g.py, key dl-cnn, notes that the reshape-based pooling assumes both spatial sizes are divisible by 2. What happens when they are not?",
                "a": "The reshape either raises a ValueError or, worse, silently groups rows from different channels or different spatial rows into the same window - so the max is taken over the wrong pixels and the output still has a plausible shape. Fix by trimming to an even size, using an explicit loop, or adaptive pooling. This is the archetypal 'shape is right, values are wrong' bug.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py, key cv-convolution, applies a Sobel kernel to a 5 x 5 binary image with valid convolution and gets 3 x 3. Why does it shrink by two, and what would pad=1 give?",
                "a": "A valid k x k convolution loses k - 1 rows at the bottom and k - 1 columns at the right: 5 - 3 + 1 = 3. Padding with one ring of zeros gives 5 - 3 + 2 + 1 = 5, the same size. The border values are then computed partly from fake zeros, which is the border effect every padded CNN has.",
            },
            {
                "q": "app/coach/content/coding.py, exercise dl-max-pool, uses stride equal to the pool size. What does it omit compared with real pooling layers?",
                "a": "Channels and batches: real max pooling runs per channel, never across channels, and the exercise's flat matrix has no channel axis at all. It also assumes the size divides the matrix. Overlapping pooling (stride smaller than size) is another variant the exercise does not cover. The spatial idea is correct, the tensor discipline is missing.",
            },
            {
                "q": "app/coach/content/deep_part_g.py also has dl-attention. What does attention fix about the convolutional receptive field, and what does it cost?",
                "a": "A convolution's field is fixed by depth, stride and kernel size; attention can route from any position to any other in one layer, using content rather than distance. The cost is quadratic in sequence length and the loss of the locality prior, so attention typically needs more data or a convolutional stem to be efficient in vision.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then replace the edge kernel with a 5 x 5 average kernel and "
            "recompute every output shape by hand before running. Finally, remove the pad in the "
            "'same' case: which print changes, and by how much?"
        ),
        "common_errors": [
            "Forgetting padding and expecting the input size to survive.",
            "Using stride and pooling together without recomputing the shape.",
            "Confusing parameters with FLOPs when claiming a conv is 'cheaper'.",
            "Stacking linear convolutions with no non-linearity between them.",
            "Assuming the receptive field equals the kernel size in a deep network.",
            "Flattening a feature map without checking channels-first order.",
        ],
        "modifications": [
            "Add a bias term and see how the output changes.",
            "Implement depthwise separable convolution and compare parameter counts.",
            "Add stride to the pooling loop and verify against out_size.",
            "Try dilation 1, 2, 3 on a line image and visualise the holes.",
        ],
        "challenge": (
            "Implement a small CNN forward pass with two conv layers, ReLU and global average "
            "pooling, and compute its receptive field and parameter count before running it. Then "
            "check both by experiment."
        ),
        "interview": [
            {"q": "Explain convolution, padding, stride and dilation.", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
            {"q": "How do you compute the receptive field of a deep CNN?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "Why use 3x3 kernels instead of 7x7?", "company": "Samsung", "evidence": "COMMON PATTERN"},
        ],
    },
    "mm-clip": {
        "depth": "full",
        "intro": (
            "In one sentence: CLIP trains an image encoder and a text encoder to put matching pairs "
            "close in one shared embedding space, which turns captions into a zero-shot classifier. "
            "This topic covers the contrastive loss, the temperature, what the model can and cannot "
            "do, and the bugs that make the loss look fine while the embeddings collapse."
        ),
        "what": (
            "A dual encoder trained with a symmetric contrastive objective. For a batch of B "
            "image-caption pairs, the B x B matrix of cosine similarities is computed; the diagonal "
            "holds positives and every off-diagonal entry is a negative. Cross-entropy in both "
            "directions trains image-to-text and text-to-image retrieval at once. It produces "
            "alignment, not generation."
        ),
        "why": (
            "It learns from cheap image-caption pairs instead of expensive labels, and after "
            "training the text encoder acts as a zero-shot classifier: embed class prompts, compare "
            "with the image embedding. It also powers text-to-image search, dataset filtering, and "
            "serves as the vision tower of many multimodal LLMs."
        ),
        "where": [
            "Image search by text",
            "Zero-shot and few-shot image classification",
            "Dataset filtering and deduplication",
            "Guiding diffusion models as a conditioning encoder",
            "Vision encoder inside multimodal LLMs",
            "Content moderation and auto-tagging",
        ],
        "how": [
            "Encode a batch of images with the image encoder and the paired captions with the text encoder.",
            "Project both to the same dimension and L2-normalise.",
            "Compute the B x B similarity matrix - a dot product is cosine after normalisation.",
            "Cross-entropy on each row (each image picks its caption) and each column (each caption picks its image), then average.",
            "Backpropagate through both encoders; the temperature is a learned parameter, usually near 0.07.",
            "At inference, embed prompts like 'a photo of a {class}' and choose the class with the highest cosine.",
            "When labels exist, prefer a linear probe on frozen features over hand-tuned prompts.",
        ],
        "tradeoffs": [
            "Batch size: more negatives per step improve the signal, but the similarity matrix grows as B^2 in memory.",
            "Temperature: low sharpens and penalises hard negatives; high is softer but gives weak gradients for easy ones.",
            "Frozen vs fine-tuned encoders: frozen is cheap and general, fine-tuning adapts but forgets and needs data.",
            "Prompt templates vs linear probe: zero-shot is free but brittle; a probe needs labels but usually wins.",
            "Alignment vs generation: CLIP ranks captions, it cannot produce one.",
            "Web-scale data gives coverage but inherits bias and noisy captions.",
        ],
        "architecture": [
            "image -> image encoder (ResNet or ViT) -> projection -> normalise -> image embedding",
            "text -> text encoder (transformer) -> projection -> normalise -> text embedding",
            "loss: logits = image @ text.T / temperature; labels = arange(B); CE(logits) + CE(logits.T)",
            "zero-shot: class-prompt embeddings form the weight matrix of a nearest-cosine classifier",
        ],
        "worked_example": (
            "With four pairs, matched loss is 4.555 at temperature 0.07 and 7.171 when the captions "
            "are shuffled - the diagonal labels stay, so every pair is now wrong. At temperature "
            "1.0 the same comparison is 1.303 vs 1.486: lower temperature multiplies the logits, "
            "which sharpens the softmax and makes wrong pairs much more expensive, while correct "
            "pairs barely change. Zero-shot: an image embedding [0.9, 0.1, 0.2, 0.0] against three "
            "caption embeddings gives similarities [0.97, 0.108, 0.216], so 'cat' wins. Scaling a "
            "caption vector by 5 changes nothing after normalisation - which is exactly why the "
            "normalisation is not optional."
        ),
        "skeleton": """import numpy as np

def l2norm(x):
    # TODO: unit-length rows

def softmax(x):
    # TODO: stable softmax over the last axis

def clip_loss(image_emb, text_emb, temperature=0.07):
    # TODO: normalise, similarity matrix, symmetric cross-entropy

# TODO: build correlated image/text embeddings
# TODO: print matched vs shuffled loss at two temperatures
# TODO: zero-shot classify one image against three captions
""",
        "implementation": """import numpy as np


def l2norm(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def softmax(x):
    e = np.exp(x - x.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def cross_entropy(logits):
    probs = softmax(logits)
    labels = np.arange(len(logits))
    return float(-np.mean(np.log(probs[labels, labels] + 1e-12)))


def clip_loss(image_emb, text_emb, temperature=0.07):
    logits = l2norm(image_emb) @ l2norm(text_emb).T / temperature
    return (cross_entropy(logits) + cross_entropy(logits.T)) / 2


rng = np.random.default_rng(0)
concepts = rng.normal(size=(4, 8))
image_proj = rng.normal(size=(8, 8)) * 0.5
text_proj = rng.normal(size=(8, 8)) * 0.5
images = concepts @ image_proj + 0.3 * rng.normal(size=(4, 8))
texts = concepts @ text_proj + 0.3 * rng.normal(size=(4, 8))
print("matched, T=0.07:", round(clip_loss(images, texts), 3))
print("shuffled, T=0.07:", round(clip_loss(images, texts[[1, 0, 3, 2]]), 3))
print("matched, T=1.0:", round(clip_loss(images, texts, 1.0), 3))
print("shuffled, T=1.0:", round(clip_loss(images, texts[[1, 0, 3, 2]], 1.0), 3))

# Zero-shot classification: pick the caption with the highest cosine.
image = np.array([0.9, 0.1, 0.2, 0.0])
captions = np.array([[1.0, 0.0, 0.0, 0.0],
                     [0.0, 1.0, 0.0, 0.0],
                     [0.0, 0.0, 1.0, 0.0]])
names = ["cat", "dog", "car"]
similarities = l2norm(image[None])[0] @ l2norm(captions).T
print("zero-shot similarities:", similarities.round(3).tolist())
print("predicted:", names[int(similarities.argmax())])
print("scale-invariant:", bool(np.allclose(l2norm(captions), l2norm(captions * 5))))""",
        "line_notes": [
            "l2norm is not optional: the dot product equals cosine only on the unit sphere, and the temperature is otherwise unidentifiable.",
            "softmax subtracts the row maximum for numerical stability; without it exp over large logits overflows.",
            "cross_entropy uses the diagonal as labels: row i must pick column i.",
            "Averaging row and column losses makes the objective symmetric, training both retrieval directions.",
            "The similarity matrix is B x B, so every pair is a negative for every other pair - batch size is part of the model.",
            "Zero-shot compares a normalised image with normalised prompt embeddings; the prompt text matters as much as the image.",
        ],
        "expected_output": """matched, T=0.07: 4.555
shuffled, T=0.07: 7.171
matched, T=1.0: 1.303
shuffled, T=1.0: 1.486
zero-shot similarities: [0.97, 0.108, 0.216]
predicted: cat
scale-invariant: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the loss oscillates or turns NaN after a few steps and the similarity matrix "
            "contains huge values. Cause: embeddings were not normalised - or only one side was - "
            "so dot products scale with encoder output norms, which are unbounded and change "
            "during training; the effective temperature then becomes a random variable. Diagnose "
            "by printing the norms before normalisation, the logit min/max, and checking that the "
            "diagonal is the largest entry per row. Fix: normalise both sides before the matrix, "
            "keep temperature as a learned parameter with an exp() so it stays positive, and clamp "
            "only as a last resort. A related bug: duplicate captions in a batch act as false "
            "negatives."
        ),
        "followups": [
            {
                "q": "Why normalise before the dot product?",
                "a": "So the similarity is cosine, bounded in [-1, 1], and the temperature has a consistent meaning across pairs. Without it, a vector with a large norm dominates the logits regardless of direction, and the contrastive signal becomes about magnitude instead of alignment. Normalising both sides also makes zero-shot comparison fair between prompts of different lengths.",
            },
            {
                "q": "Why is the loss symmetric?",
                "a": "Because both retrieval directions are used at inference: image to text (search) and text to image (zero-shot classification). Averaging the row and column cross-entropies trains both. Using only rows lets captions become ambiguous - two images can map to the same caption without penalty from the caption side.",
            },
            {
                "q": "How does zero-shot classification work?",
                "a": "Embed prompts such as 'a photo of a cat' for every class, normalise, and compare each with the image embedding. The class whose prompt is closest wins - effectively a nearest-centroid classifier whose weights come from the text encoder. Prompt wording and ensembling several templates matter a lot in practice.",
            },
            {
                "q": "Why does batch size matter so much?",
                "a": "Every other pair in the batch is a negative, so a batch of B gives B-1 negatives per positive. Small batches give a weak contrastive signal and often collapse; large batches need distributed training and memory because the similarity matrix is B x B. This is why CLIP was trained with very large batches.",
            },
            {
                "q": "What can CLIP not do?",
                "a": "It cannot generate. It is also weak at counting, spatial relations, attribute binding ('red cube on blue sphere'), and fine OCR, because a single global embedding loses composition. It inherits the biases of web captions, and its prompt sensitivity means zero-shot accuracy is partly a prompt-engineering result.",
            },
        ],
        "spoken_answer": (
            "CLIP is two encoders - one for images, one for text - trained so matching pairs land "
            "close in a shared space. For a batch I normalise both embeddings, build the B x B "
            "similarity matrix, and apply cross-entropy in both directions with the diagonal as the "
            "positive label, divided by a learned temperature around 0.07. After training, the text "
            "encoder doubles as a classifier: embed class prompts, compare, take the argmax. The "
            "things I emphasise in interviews are that the batch is part of the objective, that "
            "normalisation is what makes temperature meaningful, and that the model aligns rather "
            "than generates - so it is bad at counting, relations and binding. In the repo, the "
            "clip_loss snippet is exactly this symmetric loss in PyTorch."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py, key mm-clip, passes temperature=0.07 instead of 1.0. What does the temperature change, and why is it learned in real CLIP?",
                "a": "It divides the logits, so 0.07 multiplies them by about 14 and makes the softmax focus on the hardest negatives. At 1.0 the distribution is flat and the gradient is small. Real CLIP learns the log scale as a parameter because the best sharpness depends on the batch size and the encoder's output scale - fixing it by hand is a hyperparameter you would otherwise tune blindly.",
            },
            {
                "q": "The same snippet builds texts = images + 0.1 * torch.randn(...). What does that simulate, and why is the shuffled loss higher?",
                "a": "It simulates captions that are correlated with their images but noisy. Shuffling breaks the correspondence while keeping the diagonal labels, so every positive becomes a mismatch - the loss must rise. It is a sanity check that the implementation actually depends on pairing rather than just on the embedding magnitudes.",
            },
            {
                "q": "app/coach/content/coding.py, exercise rag-cosine, guards zero-magnitude vectors and mismatched lengths. Why does CLIP rarely hit the zero case, and why keep the guard?",
                "a": "Random embeddings are almost surely non-zero, but a dead ReLU or a masked-out modality can produce an all-zero vector, and then the division is undefined. The guard costs nothing and turns a NaN into a defined 0.0. Mismatched lengths are a real CLIP bug: image and text projections must have the same dimension.",
            },
            {
                "q": "app/coach/content/coding.py also has rag-normalize-embeddings. How is L2 normalisation different from min-max scaling?",
                "a": "L2 divides by the Euclidean norm, preserving direction and putting vectors on the unit sphere - that is what cosine and CLIP need. Min-max subtracts a minimum and divides by a range, which changes direction and depends on the batch or dataset. For embeddings, L2 is the right invariant; min-max is for pixel values.",
            },
            {
                "q": "app/coach/content/generative_ai.py, topic genai-embeddings-similarity: why must the query and the documents use the same embedding model?",
                "a": "Because the embedding space is only meaningful relative to the model that produced it. Two models can both output 768 dimensions while their axes mean completely different things, so cosine across models is noise with a plausible score. The same applies to CLIP's image and text encoders: they are trained jointly, which is what makes cross-modal comparison valid.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set temperature to 0.01 and 10 and explain both changes in "
            "the matched and shuffled losses. Finally, add a fifth pair whose caption is a duplicate "
            "of an existing one and describe what happens to the loss and why it is a false "
            "negative."
        ),
        "common_errors": [
            "Forgetting to normalise one or both embedding sets.",
            "Using only one direction of the cross-entropy.",
            "Treating temperature as a cosmetic constant.",
            "Evaluating zero-shot with a single prompt and reporting it as the model's accuracy.",
            "Assuming CLIP can caption or generate images.",
            "Ignoring duplicate pairs in a batch, which act as false negatives.",
        ],
        "modifications": [
            "Remove the normalisation and watch the loss scale change.",
            "Use only the row-wise loss and compare matched vs shuffled separation.",
            "Ensemble three prompt templates for the zero-shot prediction.",
            "Add a hard negative: a caption from a similar class.",
        ],
        "challenge": (
            "Implement a tiny linear probe on top of frozen random embeddings for ten labelled "
            "examples, and compare it with the zero-shot nearest-caption baseline. Which wins with "
            "so little data, and why?"
        ),
        "interview": [
            {"q": "Explain CLIP's training objective and the role of temperature.", "company": "OpenAI", "evidence": "COMMON PATTERN"},
            {"q": "How would you use CLIP for zero-shot classification?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Why is batch size part of the contrastive objective?", "company": "Meta", "evidence": "COMMON PATTERN"},
        ],
    },
    "mm-whisper": {
        "depth": "full",
        "intro": (
            "In one sentence: Whisper turns 16 kHz mono audio into a log-Mel spectrogram, encodes it "
            "and decodes text autoregressively with special tokens for language, task and "
            "timestamps. This topic covers that pipeline, the preprocessing bugs that wreck it, "
            "and how WER really behaves."
        ),
        "what": (
            "Whisper is an encoder-decoder transformer for speech recognition. Audio is resampled to "
            "16 kHz mono, framed into a log-Mel spectrogram (80 channels; 128 for large-v3), encoded, "
            "then decoded token by token into text. Control tokens select language, transcription "
            "vs translation, and timestamp prediction. It was trained on hundreds of thousands of "
            "hours of weakly supervised web audio."
        ),
        "why": (
            "One model replaces the classic pipeline of acoustic model, pronunciation lexicon and "
            "language model, and covers transcription, translation and language identification "
            "across many languages. It made strong ASR available without task-specific training - "
            "and understanding its preprocessing explains most of the 'the model is bad' reports."
        ),
        "where": [
            "Meeting and lecture transcription",
            "Subtitle generation",
            "Voice interfaces and dictation",
            "Call-centre analytics",
            "Speech translation",
            "Labelling speech datasets",
        ],
        "how": [
            "Decode to a mono float waveform and resample to 16 kHz.",
            "Frame: 25 ms window, 10 ms hop (400 and 160 samples at 16 kHz), apply a Hann window.",
            "FFT each frame and take the power spectrum.",
            "Apply a Mel filterbank (triangular filters on the perceptual scale).",
            "Take the log and stack frames - 30 seconds become 3000 frames for the encoder.",
            "Encoder: transformer over the spectrogram; decoder: autoregressive tokens conditioned on it via cross-attention.",
            "Control tokens: language, transcribe vs translate, timestamps; stop at end-of-text.",
            "Evaluate: normalise case, punctuation and numbers, then WER = (S + D + I) / N over words.",
        ],
        "tradeoffs": [
            "Model size vs latency and accuracy: tiny through large, plus distilled variants.",
            "30-second windows: fixed cost and padding for short clips; long audio needs chunking, overlap and stitching.",
            "Autoregressive decoding is accurate but can loop or hallucinate; CTC is faster but needs alignment and often an external language model.",
            "Open weights vs hosted API: cost and privacy vs maintenance.",
            "WER vs human judgement: it penalises a named entity exactly like a filler word.",
            "VAD segmentation reduces silence hallucinations but can cut words at the boundary.",
        ],
        "architecture": [
            "waveform -> resample mono 16 kHz -> STFT frames -> Mel filterbank -> log -> 80 x 3000 -> encoder",
            "encoder -> decoder with cross-attention -> tokens -> detokenise -> text and timestamps",
            "evaluation: normalise text -> word-level edit distance / reference length",
        ],
        "worked_example": (
            "One second of a 1 kHz tone at 16 kHz becomes 98 frames of 20 Mel bands. The Mel scale is "
            "perceptual, so the tone lands in band 6 of 20 spanning 0-8 kHz. If the same tone was "
            "generated at 44.1 kHz and fed in without resampling, the model still assumes 16 kHz: "
            "time is stretched by 2.76x and the apparent frequency drops to about 363 Hz, so the "
            "energy moves to band 3 - exactly the failure you would hear as slowed, garbled speech. "
            "On evaluation, a perfect transcript scores WER 0.0, one substitution scores 1/3 = "
            "0.333 and a dropped word also scores 0.333: WER counts substitutions and deletions the "
            "same, which is why you should report the breakdown, not just the number."
        ),
        "skeleton": """import numpy as np

SAMPLE_RATE = 16000

def mel_filterbank(n_mels=20, n_fft=512, sample_rate=SAMPLE_RATE):
    # TODO: mel points, FFT bins, triangular filters
    pass

def log_mel(signal, sample_rate=SAMPLE_RATE):
    # TODO: frame, window, rfft, power, mel, log
    pass

# TODO: synthesise a 1 kHz tone and print the strongest mel band

# TODO: feed 44.1 kHz audio without resampling and compare

def edit_distance(ref, hyp):
    # TODO: two-row Levenshtein over words
    pass

def wer(ref, hyp):
    # TODO: distance / reference length
    pass
""",
        "implementation": """import numpy as np

SAMPLE_RATE = 16000


def hz_to_mel(hz):
    return 2595 * np.log10(1 + hz / 700)


def mel_to_hz(mel):
    return 700 * (10 ** (mel / 2595) - 1)


def mel_filterbank(n_mels=20, n_fft=512, sample_rate=SAMPLE_RATE):
    points = mel_to_hz(np.linspace(hz_to_mel(0), hz_to_mel(sample_rate / 2), n_mels + 2))
    bins = np.floor((n_fft + 1) * points / sample_rate).astype(int)
    filters = np.zeros((n_mels, n_fft // 2 + 1))
    for m in range(1, n_mels + 1):
        left, centre, right = bins[m - 1], bins[m], bins[m + 1]
        for k in range(left, centre):
            filters[m - 1, k] = (k - left) / max(1, centre - left)
        for k in range(centre, right):
            filters[m - 1, k] = (right - k) / max(1, right - centre)
    return filters


def log_mel(signal, sample_rate=SAMPLE_RATE, frame_len=400, hop=160, n_fft=512, n_mels=20):
    window = np.hanning(frame_len)
    starts = range(0, len(signal) - frame_len + 1, hop)
    frames = np.stack([signal[s:s + frame_len] * window for s in starts])
    power = np.abs(np.fft.rfft(frames, n=n_fft, axis=1)) ** 2
    return np.log(power @ mel_filterbank(n_mels, n_fft, sample_rate).T + 1e-6)


t = np.arange(SAMPLE_RATE) / SAMPLE_RATE
tone = np.sin(2 * np.pi * 1000 * t)
spectrogram = log_mel(tone)
print("frames x mels:", spectrogram.shape)
print("strongest mel band:", int(spectrogram.mean(axis=0).argmax()))

# The classic bug: 44.1 kHz audio fed in without resampling.
t44 = np.arange(44100) / 44100
tone44 = np.sin(2 * np.pi * 1000 * t44)
wrong = log_mel(tone44)
print("strongest band if not resampled:", int(wrong.mean(axis=0).argmax()))


def edit_distance(ref, hyp):
    previous = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, start=1):
        current = [i]
        for j, h in enumerate(hyp, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (r != h)))
        previous = current
    return previous[-1]


def wer(ref, hyp):
    return edit_distance(ref.split(), hyp.split()) / len(ref.split())


print("WER perfect:", round(wer("the cat sat", "the cat sat"), 3))
print("WER one substitution:", round(wer("the cat sat", "the hat sat"), 3))
print("WER dropped word:", round(wer("the cat sat", "the cat"), 3))""",
        "line_notes": [
            "16 kHz mono is a hard requirement: the Mel filterbank and the model were trained at that rate, so resampling is not optional.",
            "The Mel filters are triangular: each FFT bin contributes to at most two filters, which keeps the matrix sparse and fast.",
            "np.floor((n_fft + 1) * points / sample_rate) maps Hz to FFT bins; the +1 is the standard bin-centre convention.",
            "Power spectrum (|rfft|^2) before Mel, then log: the log compresses dynamic range and makes energy roughly additive.",
            "25 ms windows with a 10 ms hop overlap, so one second at 16 kHz gives 98 frames.",
            "WER is word-level edit distance divided by reference length; substitutions, deletions and insertions all cost one.",
        ],
        "expected_output": """frames x mels: (98, 20)
strongest mel band: 6
strongest band if not resampled: 3
WER perfect: 0.0
WER one substitution: 0.333
WER dropped word: 0.333""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the transcript of a 10 s clip is half a sentence, slowed, with wrong words "
            "and WER near 0.9. Cause: 44.1 kHz audio was passed into a 16 kHz pipeline without "
            "resampling. The model sees 44,100 samples where it expects 16,000 per second, so time "
            "stretches by 2.76x and pitch drops - the tone demo moves the strongest band from 6 to "
            "3. Diagnose by printing len(audio), the sample rate and duration = len/rate before the "
            "Mel step, and asserting rate == 16000. Fix: resample once at ingest, downmix to mono by "
            "averaging channels, and add a test that a known 1 kHz tone lands in the expected band."
        ),
        "followups": [
            {
                "q": "Why log-Mel instead of the raw waveform?",
                "a": "The Mel scale compresses frequency perceptually, the log compresses energy, and the result is a small fixed-size image the encoder can treat like a spectrogram. Raw waveforms are long and high-frequency detail is mostly irrelevant for speech. The cost is losing phase and fine timing, which is why ASR outputs need separate alignment for precise word boundaries.",
            },
            {
                "q": "Why 16 kHz mono?",
                "a": "The model was trained on it, and speech energy above 8 kHz contributes little while doubling compute. Feeding 44.1 kHz without resampling does not just cost more - it changes the meaning of every frame, stretching time and shifting the Mel bands. Stereo must be averaged to mono, never interleaved blindly.",
            },
            {
                "q": "What does WER hide?",
                "a": "The error type - substitutions, deletions and insertions all cost one - and which words matter. A wrong named entity and a missing filler score the same. Normalisation choices (case, punctuation, numbers) can move WER several points, so report them, and slice by accent, domain and audio quality instead of trusting one aggregate.",
            },
            {
                "q": "Whisper vs CTC models such as wav2vec2?",
                "a": "Whisper is autoregressive seq2seq: it can emit task and language tokens, timestamps and free-form text, but decoding is slower and can loop or hallucinate. CTC is non-autoregressive and fast, with blank symbols and a monotonic alignment assumption, often paired with an external language model. Whisper's flexibility is why it is the default; CTC's speed is why it still matters in streaming.",
            },
            {
                "q": "How would you transcribe a two-hour recording?",
                "a": "Split on voice activity rather than fixed cuts, use overlapping 30-second windows, transcribe each, then stitch using timestamps and deduplicate the overlap. Keep a global time offset, drop low-confidence no-speech segments, and never cut mid-word. Then evaluate on a manually transcribed slice, because errors compound across chunks.",
            },
        ],
        "spoken_answer": (
            "Whisper is a speech encoder-decoder. The front end is the part that matters most in "
            "practice: mono audio resampled to 16 kHz, 25 ms frames every 10 ms, Hann window, FFT, "
            "Mel filterbank, log - producing the spectrogram the encoder consumes. The decoder is "
            "autoregressive with tokens for language, transcription or translation, and timestamps. "
            "Evaluation is WER after text normalisation, and WER counts substitutions, deletions and "
            "insertions equally, so I always report the breakdown. The bug I see most is a "
            "sample-rate mismatch: 44.1 kHz audio fed into a 16 kHz front end stretches time and "
            "shifts the Mel bands, and the transcript degrades without any error being raised. I "
            "guard with an assert on the sample rate and a known-tone test."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py, key mm-whisper, builds the triangular Mel filterbank by hand. Why the max(1, centre - left) in the denominator?",
                "a": "Because two neighbouring Mel points can map to the same FFT bin, giving a zero-width triangle. Without the guard that loop divides by zero or silently skips the filter. It is a small but real numerical detail - exactly the kind of edge case that separates a toy filterbank from a usable one.",
            },
            {
                "q": "The same snippet computes mel = mel_filterbank() @ np.abs(np.fft.rfft(frame)). What changes if you forget the Hann window?",
                "a": "The FFT assumes the frame is periodic; a rectangular window leaves a discontinuity at the edges, so energy leaks into neighbouring bins and the Mel bands smear. The Hann window tapers the edges and concentrates the tone. Magnitude vs power is a separate choice - power is magnitude squared, and the log turns a factor of two into an additive offset.",
            },
            {
                "q": "The same snippet also defines ctc_greedy. Whisper is not a CTC model - why is that function there, and when would it be wrong to apply it to Whisper's output?",
                "a": "It is a generic ASR helper for CTC models: collapse repeated tokens, then remove blanks. Whisper decodes autoregressively and emits ordinary text tokens with timestamps, so collapsing repeats would mangle legitimate doubled letters or words ('ll', 'the the'). Applying CTC decoding to Whisper output is a category error - useful to catch in an interview.",
            },
            {
                "q": "app/coach/content/coding.py, exercise nlp-edit-distance, implements Levenshtein over strings. How does WER reuse it, and why is the denominator the reference length?",
                "a": "WER runs the same recurrence with words as units, each operation costing one, then divides by the number of reference words. The reference is the truth, so the score is bounded below by 0 and grows with insertions too - a hypothesis that adds words is penalised even though it is longer. Dividing by hypothesis length would reward over-generation.",
            },
            {
                "q": "app/coach/content/extended.py lists nlp-tokenization as a prerequisite of mm-whisper. Why does an audio model need a tokenizer?",
                "a": "Because its output is text: the decoder generates tokens from a vocabulary, and special tokens control language, task and timestamps. The same tokenizer issues from NLP apply - normalisation, multilingual coverage, cost - and the WER normalisation at evaluation time is yet another text-processing decision that changes the score.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the tone to 3000 Hz and predict the strongest band "
            "before running. Finally, add an insertion error to the WER example and explain why the "
            "score can exceed 1.0."
        ),
        "common_errors": [
            "Feeding audio at the wrong sample rate or with interleaved stereo.",
            "Forgetting to downmix to mono.",
            "Comparing transcripts without normalising case, punctuation or numbers.",
            "Reporting one WER number without the substitution/deletion/insertion breakdown.",
            "Assuming Whisper is streaming or real-time on CPU.",
            "Trusting timestamps without checking alignment on a sample.",
        ],
        "modifications": [
            "Add a VAD-style energy threshold and drop silent frames.",
            "Compare log10 with natural log for the Mel spectrogram.",
            "Use a longer frame (50 ms) and see how the band resolution changes.",
            "Compute WER on characters as well as words and compare.",
        ],
        "challenge": (
            "Implement a tiny keyword spotter: average the Mel bands over time and classify a tone "
            "by its strongest band. Then describe what a real Whisper decoder adds that this cannot "
            "do."
        ),
        "interview": [
            {"q": "Walk through the Whisper preprocessing pipeline.", "company": "OpenAI", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate an ASR system beyond WER?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Why does a sample-rate mismatch ruin a transcript?", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
        ],
    },
}
