"""Deep-topic blueprints, batch AC.

Six hand-written blueprints for the generative_ai and ai_agents tracks:
LLM fundamentals, the transformer block, fine-tuning versus RAG, planning,
orchestration and cost/latency control.

Nothing here imports the application at module import time. Each entry follows
the hand-written format: mechanism, trade-offs, a runnable example with its
exact output, a debugging case, five answered follow-ups, a spoken answer and a
project drill grounded in this repository.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "genai-llm-fundamentals": {
        "depth": "full",
        "intro": (
            "In one sentence: an LLM is a next-token predictor, and every capability you see - "
            "chat, code, reasoning - is that one conditional distribution applied again and again. "
            "This lesson shows the mechanism honestly, including what the model cannot do, with "
            "working code, a real failure case and the follow-ups interviewers ask."
        ),
        "what": (
            "A large language model is a neural network with many parameters trained to assign a "
            "probability to the next token given the tokens before it. At inference you feed a "
            "sequence, read the distribution over the vocabulary, pick one token, append it, and "
            "repeat. The model has no database and no memory of its own: the only knowledge "
            "available is what training baked into the weights plus whatever context the caller "
            "sends in this request."
        ),
        "why": (
            "This is the mental model everything else hangs on. RAG, tool calling, agents and "
            "memory all exist because the next-token objective gives you fluent text, not a "
            "fact-checker or a store. Once you see the model as a conditional distribution, you "
            "stop asking it to remember things it was never given, and you start building the "
            "retrieval, validation and state around it. It also explains the failure mode: a "
            "confident wrong answer is just a high-probability continuation."
        ),
        "where": [
            "Chat assistants and support bots over a knowledge base",
            "Code completion and code review assistants",
            "Classification, extraction and rewriting behind an API",
            "Agents that call tools and decide the next step",
            "Local models on your own machine, where privacy matters more than peak quality",
        ],
        "how": [
            "Tokenize the text into token IDs from a fixed vocabulary.",
            "Embed each token and add positional information, then pass the sequence through many transformer blocks.",
            "The final hidden state per position is projected to a logit per vocabulary token; softmax turns logits into probabilities.",
            "Training compares that distribution with the actual next token using cross-entropy and nudges the weights to raise its probability.",
            "Pre-training does this on raw text at scale; instruction tuning does it on demonstrations of requests and good responses; preference optimisation shifts the model toward responses people prefer.",
            "At inference the model is frozen: one forward pass gives one distribution, you choose a token, append it and run again.",
            "Greedy decoding takes the argmax; sampling draws from the distribution and is shaped by temperature and top-p.",
            "The conversation appears continuous only because the application resends the history as context on every call.",
            "Anything the weights do not contain - fresh facts, private documents, exact arithmetic - must come from context, tools or verification.",
        ],
        "tradeoffs": [
            "Model size: larger models handle more subtle language, but cost more per token, run slower and need more memory.",
            "Temperature: low is reproducible and good for extraction; high is diverse and good for brainstorming, but less reliable.",
            "Context length: more history helps continuity, but every token costs money and attention, and irrelevant context can distract the model.",
            "Pre-training vs fine-tuning vs RAG: pre-training teaches language, fine-tuning teaches behaviour and format, RAG supplies facts. Using the wrong one wastes money.",
            "Local vs hosted: local keeps data private and has no per-token bill, but quality, speed and RAM are your problem.",
            "Fluency vs factuality: the objective rewards plausible text; correctness needs grounding, tools or a verifier, which adds latency and complexity.",
        ],
        "architecture": [
            "offline training: raw text -> tokenizer -> next-token objective -> weights (pre-training)",
            "behaviour training: demonstrations -> supervised fine-tuning; preferences -> alignment",
            "inference: context tokens -> transformer blocks -> logits -> softmax -> sample -> append -> repeat",
            "context assembly: system prompt + conversation history + retrieved documents + tool results",
            "external layers: retrieval, tools, memory store and validators supply what the weights cannot",
        ],
        "worked_example": (
            "The code below trains a bigram model on three sentences. After 'the cat' the next-word "
            "distribution is {'ate': 0.5, 'sat': 0.5}, because both continuations occur once; after "
            "'the dog' it is {'sat': 1.0}. Ask about 'capital of france' and the last word was never "
            "seen, so the model returns {'<unknown>': 1.0} - there is no database to fall back on. "
            "Greedy decoding from 'the cat' walks the highest-probability edge each time and produces "
            "'the cat sat on the cat'; seeded sampling produces a different but reproducible path. "
            "The final line proves the function is stateless: the same prompt returns the same "
            "distribution because nothing is remembered between calls. A real LLM is this same "
            "shape with a vastly richer context and parameterised statistics instead of a table."
        ),
        "skeleton": """from collections import Counter

CORPUS = "the cat sat on the mat . the cat ate the fish .".split()
BIGRAMS = Counter(zip(CORPUS, CORPUS[1:]))


def next_distribution(context):
    # TODO: keep the pairs whose first word is the last context word,
    # then normalise the counts into probabilities
    ...


def generate(prompt, steps):
    # TODO: greedily append the most likely next word, 'steps' times
    ...


print(next_distribution("the cat"))
print(generate("the cat", 4))
""",
        "implementation": """from collections import Counter

CORPUS = (
    "the cat sat on the mat . "
    "the cat ate the fish . "
    "the dog sat on the log ."
).split()

BIGRAMS = Counter(zip(CORPUS, CORPUS[1:]))


def next_distribution(context):
    # P(next word | last word) learned from counts. No database, no memory.
    last = context.split()[-1]
    counts = Counter({word: n for (a, word), n in BIGRAMS.items() if a == last})
    total = sum(counts.values())
    if not total:
        return {"<unknown>": 1.0}
    return {word: counts[word] / total for word in sorted(counts)}


def generate(prompt, steps, temperature=0.0, seed=0):
    import random

    rng = random.Random(seed)
    text = prompt
    for _ in range(steps):
        dist = next_distribution(text)
        if temperature == 0:
            word = max(dist, key=lambda w: (dist[w], w))
        else:
            words = list(dist)
            word = rng.choices(words, weights=[dist[w] for w in words], k=1)[0]
        text += " " + word
    return text


print("vocabulary:", sorted(set(CORPUS)))
for prompt in ["the cat", "the dog", "the mat", "capital of france"]:
    dist = next_distribution(prompt)
    print(prompt, "->", {w: round(p, 2) for w, p in dist.items()})
print("greedy from 'the cat':", generate("the cat", 4))
print("sampled from 'the cat' (seed 3):", generate("the cat", 4, temperature=1.0, seed=3))
print("same prompt twice is identical:", next_distribution("the cat") == next_distribution("the cat"))""",
        "line_notes": [
            "CORPUS is the training data and BIGRAMS is everything the model learned: a count table, like a very small set of weights.",
            "next_distribution conditions only on the last word - that is the whole context the toy model uses.",
            "The empty-count branch returns <unknown> instead of raising: the model has no external lookup, so it can only admit ignorance.",
            "Greedy decoding picks the highest-probability word, with a deterministic tie-break; it is reproducible and can be dull or loop.",
            "Sampling draws from the same distribution with a seeded RNG: more varied, still reproducible for a fixed seed.",
            "The final comparison is True because the function keeps no state; chat 'memory' lives in the caller resending history.",
        ],
        "expected_output": """vocabulary: ['.', 'ate', 'cat', 'dog', 'fish', 'log', 'mat', 'on', 'sat', 'the']
the cat -> {'ate': 0.5, 'sat': 0.5}
the dog -> {'sat': 1.0}
the mat -> {'.': 1.0}
capital of france -> {'<unknown>': 1.0}
greedy from 'the cat': the cat sat on the cat
sampled from 'the cat' (seed 3): the cat ate the dog sat
same prompt twice is identical: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that a chatbot 'remembers' another user's name across sessions. The "
            "model itself is stateless, so the memory must be in the application. Diagnose before "
            "editing: log the exact prompt sent to the model and the id of the history object. If "
            "the same id appears for different users, you have a shared mutable default, a "
            "module-level list or a singleton cache - the classic leak. If the prompt contains "
            "another user's turns, fix the request-scoped state, not the model. A second, different "
            "bug looks similar: the bot 'forgets' earlier turns because the context was silently "
            "truncated to fit the window - count tokens and log what was dropped. A third case is "
            "not memory at all: the model invents a plausible name; check whether the answer is "
            "grounded in the context before blaming state. Fix each cause separately and add a "
            "regression test that runs two requests with different histories."
        ),
        "followups": [
            {
                "q": "Does the model remember our previous conversation?",
                "a": "No. The weights are frozen during inference and nothing is stored between calls. The application resends the conversation as context on each request, which is why clearing the chat or trimming the history changes the behaviour. Any real persistence is a database or memory layer the app built around the model.",
            },
            {
                "q": "Why can an LLM be fluent and wrong at the same time?",
                "a": "The training objective rewards the most plausible continuation, not the true one. Fluent text is exactly what the model is optimised to produce; factual correctness is a separate property that has to be supplied by grounding, tools, retrieval or a verifier. That is why confidence in the wording tells you nothing about truth.",
            },
            {
                "q": "What is the difference between pre-training and instruction tuning?",
                "a": "Pre-training learns language and world structure from raw text with the next-token objective. Instruction tuning trains on demonstrations of a request and an ideal response, which teaches the model to follow instructions and adopt an assistant style. Alignment then shifts preferences. Capability mostly comes from pre-training; behaviour comes from the later stages.",
            },
            {
                "q": "Why is temperature 0 not a guarantee of the same answer in production?",
                "a": "Conceptually it is greedy decoding, but floating-point arithmetic, batching, hardware kernels and server-side changes can flip near-ties, and any change to the prompt or context changes the distribution. Treat it as 'as deterministic as the stack allows', and validate structured output rather than assuming reproducibility.",
            },
            {
                "q": "How does RAG change the system without changing the model?",
                "a": "It changes the context. The retrieval step finds relevant text, the prompt includes it, and the model conditions on it. The weights are untouched, so knowledge can be updated, scoped per user and cited. The cost is an extra system to build and evaluate, and retrieval failures become answer failures.",
            },
        ],
        "spoken_answer": (
            "An LLM is a next-token predictor: a big neural network that turns a sequence of tokens "
            "into a probability for every token in the vocabulary, trained by cross-entropy on text, "
            "then shaped by instruction tuning and preference alignment. At inference the weights are "
            "frozen: you send context, get a distribution, pick a token, append and repeat. The two "
            "consequences I care about are that it has no memory of its own - the app resends history - "
            "and that fluency is not factuality, because the objective rewards plausible continuations. "
            "So I build retrieval, tools and validation around it instead of trusting recall. In a "
            "toy bigram model you can see the same shape: 'the cat' gives a 50/50 distribution over "
            "'sat' and 'ate', an unseen prompt gives '<unknown>', and the function is stateless."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py calls generate_json with temperature 0, top_p 0.9 and num_predict 320. Why temperature 0 for structured extraction?",
                "a": "Extraction wants the most likely valid token at each position, not diversity; low temperature sharpens the distribution toward that mode. top_p still bounds the tail and num_predict caps the answer length. It is not a correctness guarantee - the caller still parses and validates the JSON, because a peaked distribution can still pick a wrong field.",
            },
            {
                "q": "OllamaClient.status checks that the model is installed and that free RAM is above a guard before any call. Why is that check part of an LLM client?",
                "a": "A local model is a heavyweight optional dependency: without the model or with too little RAM the call would be slow or would thrash the machine. Checking first turns that into a fast, explicit 'unavailable' with a reason, so callers can fall back to deterministic scoring. It is the same principle as checking a database connection before running a query.",
            },
            {
                "q": "extract_json strips a ```json fence and, failing json.loads, searches for the first {...} block. Why so defensive?",
                "a": "The model returns text, not a typed object: it may wrap JSON in prose or fences, or emit a trailing sentence. The parser tries the strict path first, then a bounded recovery, and returns None if nothing parses. Returning None is important - it lets the caller fall back instead of crashing on a malformed completion.",
            },
            {
                "q": "The enrich_job prompt says 'Do not invent facts. If a field is unknown, use null', and the code then coerces and truncates every field. Why both?",
                "a": "Instructions are probabilistic and validation is not. The prompt lowers the chance of invented skills or years, and the code bounds the damage: skills must be a list of strings, capped at 25; min_years is coerced to float or None; summary is truncated. Never rely on the model to enforce a schema you can enforce in code.",
            },
            {
                "q": "app/coach/mentor.py serves the curriculum from authored Python modules and deep_topics rather than asking a model to explain a topic each time. Why is 'no LLM' a feature here?",
                "a": "Curriculum content must be accurate, reviewed, testable and free to serve repeatedly. Authored modules give deterministic output, version control and no per-request cost or latency; a model-generated lesson would vary between runs and could state something false. The LLM is a tool for some jobs, not a requirement for every job.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add one sentence to CORPUS - 'the cat ran .' - "
            "and predict the 'the cat' distribution before running. Is it still 50/50? Finally, "
            "explain why the 'capital of france' line cannot be fixed by increasing the number of "
            "sampling steps."
        ),
        "common_errors": [
            "Anthropomorphising: saying the model 'knows' or 'remembers' instead of describing the distribution and the context.",
            "Treating training data as a searchable database.",
            "Assuming a larger model is automatically more factual.",
            "Forgetting that the application resends the history on every call.",
            "Taking fluent output as verified output.",
            "Confusing parameters (weights) with tokens (context).",
        ],
        "modifications": [
            "Extend the model to trigrams with backoff to bigrams and compare a prompt where the extra context helps.",
            "Sample with temperature 0.5 and three seeds; explain which output you would ship and why.",
            "Remove the <unknown> branch and show the exception it causes on an unseen word.",
            "Add a 'fact' sentence to the corpus and show it is reproduced verbatim: memorisation is a very peaked distribution, not a database.",
        ],
        "challenge": (
            "Build a tiny trigram generator with backoff, then write three prompts: one where the "
            "trigram is more specific, one where backoff rescues it, and one where no model of this "
            "size can answer. Explain what a real LLM would need to get the third one right."
        ),
        "interview": [
            {"q": "Walk me through how an LLM turns a prompt into an answer.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can a fluent model be factually wrong, and what do you do about it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What are pre-training, instruction tuning and alignment?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-transformers": {
        "depth": "full",
        "intro": (
            "In one sentence: a transformer block is attention plus a feed-forward network, each "
            "wrapped in a residual connection and layer normalisation, stacked many times. This "
            "lesson makes the block concrete with small matrices, exact numbers and the causal mask, "
            "then connects it to the repo's model settings."
        ),
        "what": (
            "A transformer is a sequence model built from blocks. Each block mixes information "
            "across positions with multi-head self-attention, then transforms each position with a "
            "feed-forward network. Residual connections carry the input around each sublayer and "
            "layer normalisation keeps activations well scaled. Positional information is added "
            "because attention on its own is permutation-invariant. In a decoder, a causal mask "
            "prevents a position from attending to the future."
        ),
        "why": (
            "Attention lets every token read every other token in parallel, so long-range "
            "dependencies do not have to travel through a recurrence step by step, and training can "
            "process all positions of a sequence at once. The causal mask is what makes next-token "
            "training honest: position i may only see positions up to i. Almost every modern LLM is "
            "a decoder-only stack of these blocks, so understanding the block explains the context "
            "window, the quadratic cost and why KV caching speeds generation up."
        ),
        "where": [
            "Chat and code models (decoder-only, causal)",
            "Embedding and classification models (encoder-only, bidirectional)",
            "Translation and summarisation (encoder-decoder)",
            "Vision transformers over image patches",
            "Any stack where context length and attention cost are design constraints",
        ],
        "how": [
            "Tokenize and embed the input; add positional information.",
            "For each block: normalise, run multi-head self-attention, add the residual.",
            "Project each position to a query, a key and a value vector.",
            "Score every query against every key with a dot product, scaled by the square root of the key dimension.",
            "In a decoder, set scores for future positions to negative infinity before the softmax.",
            "Softmax the scores into weights and combine the values with them.",
            "Concatenate the heads, project back, add the residual.",
            "Normalise again, run the position-wise feed-forward network, add the residual.",
            "After N blocks: final normalisation and a linear head to the vocabulary.",
            "Generation is autoregressive: one token per forward pass, with a KV cache reusing past keys and values.",
        ],
        "tradeoffs": [
            "Depth and width: more capacity and better language ability, but more latency, memory and cost per token.",
            "Full attention is O(n^2) in sequence length; efficient or local attention variants trade some quality for speed and memory.",
            "More heads share the same total width, so each head is narrower; heads can specialise but the gain is empirical.",
            "Causal (decoder) vs bidirectional (encoder): generation vs understanding, and the mask decides which.",
            "KV cache: makes generation much faster but memory grows with context length and batch size.",
            "Long context: convenient, but expensive and not automatically well used - retrieval and chunking often win.",
            "Pre-norm vs post-norm: pre-norm trains more stably deep; post-norm was the original recipe.",
        ],
        "architecture": [
            "tokens -> token embedding + positional information",
            "block x N: [norm -> multi-head attention -> residual] then [norm -> feed-forward -> residual]",
            "final norm -> linear head to vocabulary (often tied to the embedding matrix)",
            "decoder: causal mask on scores; generation with a KV cache",
            "encoder-only: no mask, bidirectional context, useful for embeddings and classification",
        ],
        "worked_example": (
            "The code runs one head over three 2-D tokens. The attention matrix is lower-triangular: "
            "token 0 has weights [1.0, 0.0, 0.0] because the mask leaves it only itself; token 1 splits "
            "[0.33, 0.67, 0.0]; token 2 spreads [0.248, 0.248, 0.503]. Every row sums to 1.0 because "
            "softmax over the allowed positions is a distribution. The output for token 2 is "
            "[0.752, 0.752]. After adding the residual and applying layer norm, the first two tokens "
            "become [1.0, -1.0] and [-1.0, 1.0], while token 2 becomes [0.0, 0.0] - its two components "
            "are equal, so subtracting the mean cancels them; that is a property of layer norm, not a "
            "bug. Swapping the key projection changes token 1's weights from [0.33, 0.67, 0.0] to "
            "[0.67, 0.33, 0.0]: different heads look at different relationships."
        ),
        "skeleton": """import math


def softmax(values):
    # TODO: subtract the max for stability, exponentiate, normalise
    ...


def attention(x, wk, wv, causal=True):
    # TODO: scores = q . k / sqrt(dim), mask the future, softmax, mix v
    ...


X = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
weights, out = attention(X, [[1.0, 0.0], [0.0, 1.0]], [[1.0, 0.0], [0.0, 1.0]])
print(weights)
""",
        "implementation": """import math


def softmax(values):
    top = max(values)
    exps = [math.exp(v - top) for v in values]
    return [e / sum(exps) for e in exps]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def project(matrix, vector):
    return [dot(row, vector) for row in matrix]


def attention(x, wk, wv, causal=True):
    # One head: scores = QK^T / sqrt(d), mask the future, then mix V.
    q = [project([[1.0, 0.0], [0.0, 1.0]], row) for row in x]
    k = [project(wk, row) for row in x]
    v = [project(wv, row) for row in x]
    weights = []
    for i, query in enumerate(q):
        scores = [dot(query, key) / math.sqrt(len(query)) for key in k]
        if causal:
            scores = [s if j <= i else float("-inf") for j, s in enumerate(scores)]
        weights.append(softmax(scores))
    out = [
        [sum(w * value[d] for w, value in zip(row, v)) for d in range(len(v[0]))]
        for row in weights
    ]
    return weights, out


def layer_norm(vector):
    mean = sum(vector) / len(vector)
    variance = sum((v - mean) ** 2 for v in vector) / len(vector)
    return [(v - mean) / math.sqrt(variance + 1e-6) for v in vector]


def ffn(vector):
    hidden = [max(0.0, v) for v in project([[1.0, -1.0], [0.5, 2.0]], vector)]
    return project([[1.0, 0.0], [0.0, 1.0]], hidden)


X = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
IDENTITY = [[1.0, 0.0], [0.0, 1.0]]

weights, out = attention(X, IDENTITY, IDENTITY)
print("attention weights (causal):")
for row in weights:
    print([round(w, 3) for w in row])
print("row sums:", [round(sum(row), 3) for row in weights])
print("token 0 can attend to:", [j for j, w in enumerate(weights[0]) if w > 0])
print("output:", [[round(v, 3) for v in row] for row in out])

residual = [[a + b for a, b in zip(x_row, out_row)] for x_row, out_row in zip(X, out)]
print("residual + layer norm:", [[round(v, 3) for v in layer_norm(row)] for row in residual])
print("feed-forward on token 0:", [round(v, 3) for v in ffn(out[0])])

swapped = [[0.0, 1.0], [1.0, 0.0]]
weights2, _ = attention(X, swapped, IDENTITY)
print("second head, token 1 weights:", [round(w, 3) for w in weights2[1]])
print("first head,  token 1 weights:", [round(w, 3) for w in weights[1]])""",
        "line_notes": [
            "The queries here are the identity projection to keep the arithmetic readable; the key and value projections are what the caller varies.",
            "Scores are divided by sqrt(dim): without it, dot products grow with dimension and softmax saturates.",
            "float('-inf') before softmax is the mask: exp(-inf) is exactly 0, so the future gets no weight.",
            "Every row sums to 1 because each row is a softmax over the positions it is allowed to see.",
            "Token 0 has exactly one legal position, which is why its row is [1.0, 0.0, 0.0].",
            "The residual adds the block input back; layer norm then rescales each row.",
            "Token 2 normalises to [0.0, 0.0] because its two components are equal - layer norm subtracts the mean, and equal components have zero deviation.",
            "The two heads differ only in the key projection, and token 1's attention flips: that is head specialisation in miniature.",
        ],
        "expected_output": """attention weights (causal):
[1.0, 0.0, 0.0]
[0.33, 0.67, 0.0]
[0.248, 0.248, 0.503]
row sums: [1.0, 1.0, 1.0]
token 0 can attend to: [0]
output: [[1.0, 0.0], [0.33, 0.67], [0.752, 0.752]]
residual + layer norm: [[1.0, -1.0], [-1.0, 1.0], [0.0, 0.0]]
feed-forward on token 0: [1.0, 0.5]
second head, token 1 weights: [0.67, 0.33, 0.0]
first head,  token 1 weights: [0.33, 0.67, 0.0]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A decoder trained for next-token prediction shows a suspiciously low training loss, but "
            "samples at inference are garbage. The classic cause is a broken causal mask: if scores "
            "for future positions are not set to -inf before the softmax, each position can copy the "
            "token it is supposed to predict, the loss collapses and the model learns nothing useful. "
            "Diagnose by feeding a batch, changing one future token, and confirming that the earlier "
            "positions' logits do not change; print the attention matrix and check the upper triangle "
            "is exactly zero. Also check the mask direction (j <= i, not j >= i), that padding tokens "
            "are masked too, and that positional information is present - without it attention is "
            "permutation-invariant and word order is invisible. Fix the mask, retrain, and compare "
            "loss and samples against the broken run."
        ),
        "followups": [
            {
                "q": "Why divide attention scores by sqrt(d)?",
                "a": "The dot product of two independent d-dimensional vectors has variance growing with d, so raw scores get large as width grows. Large scores push softmax into saturation, where one weight is near 1 and the gradients through it are tiny. Dividing by sqrt(d) keeps the variance roughly constant and the softmax in its well-behaved range.",
            },
            {
                "q": "Why use multiple heads instead of one wide attention?",
                "a": "Each head projects into its own subspace with its own learned key/query/value, so different heads can specialise - one tracking syntax, another coreference, another local position. A single head would average those relationships together. The total width is usually kept constant, so the cost is the same; the gain is representational diversity, shown in the demo where swapping the key projection flips token 1's weights.",
            },
            {
                "q": "Why are residual connections essential in a deep transformer?",
                "a": "They give information and gradients an identity path around each sublayer. Without them, very deep stacks suffer vanishing gradients and training instability; with them, a block only has to learn a small adjustment on top of the input. The residual stream is also where information from different layers accumulates.",
            },
            {
                "q": "Encoder-only vs decoder-only vs encoder-decoder - when do you use each?",
                "a": "Encoder-only (bidirectional) is for understanding: classification, tagging and embeddings, where every token may see every other. Decoder-only (causal) is for generation and few-shot prompting, and can do understanding by reading an answer. Encoder-decoder is for sequence-to-sequence where the input is fully available, such as translation or summarisation. The mask and where attention reads from are the difference.",
            },
            {
                "q": "Why does attention cost grow quadratically with context length?",
                "a": "Every position scores against every position, so the score matrix is n by n per head per layer. Doubling the context quadruples that work (and the memory if you materialise it). That is why long-context inference is expensive, why KV caching matters for generation, and why chunking, retrieval and efficient attention variants exist.",
            },
        ],
        "spoken_answer": (
            "A transformer is a stack of blocks, each with two sublayers: multi-head self-attention "
            "and a feed-forward network, both wrapped in residuals and layer norm. Attention projects "
            "each token to a query, key and value, scores every query against every key scaled by "
            "sqrt(d), applies a causal mask in a decoder, softmaxes to weights and mixes the values. "
            "Heads run in parallel with different projections and are concatenated. The mask is the "
            "critical detail: it lets training score all positions in one pass without letting them "
            "see the future. The cost is quadratic in context, which is why chunking and KV caching "
            "matter. In the demo, rows sum to one, token 0 attends only to itself, and two heads give "
            "different weight patterns for the same token."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py implements genai-transformers with causal_attention: it sets a score to float('-inf') for j > i before softmax. Why -inf rather than 0?",
                "a": "Because the mask is applied before the softmax: a score of 0 would become exp(0) = 1, giving future tokens real weight. -inf becomes exp(-inf) = 0, so the future is excluded exactly. This is the smallest correct causal mask, and getting it wrong is the classic leak that makes training loss look great and samples look broken.",
            },
            {
                "q": "app/domain/llm.py sends num_ctx=4096 to Ollama. What does that number mean for a decoder-only transformer, and what happens past it?",
                "a": "It is the maximum context length, in tokens, that attention operates over. Past it, the prompt is truncated (usually from the front), so early instructions or retrieved evidence silently disappear - and because attention is quadratic, a larger window also costs more time and memory. That is why the client also truncates the job snippet to 3500 characters before building the prompt.",
            },
            {
                "q": "The same client sets num_predict=320. How does that relate to autoregressive decoding?",
                "a": "Generation is one forward pass per token, so output length directly drives latency and cost. num_predict caps how many tokens the decoder may produce, which bounds the worst case. It can truncate a long answer mid-structure, so callers that need complete JSON keep the schema small and validate what comes back.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py implements genai-attention as softmax(QK^T/sqrt(d))V with the scaling explicit. Why is that scaling not cosmetic?",
                "a": "As the key dimension grows, dot products grow in variance; unscaled scores saturate the softmax into a near one-hot vector, and gradients become tiny. The sqrt(d) factor keeps the logits at a stable scale so training stays well-conditioned. It is a one-line change with a large effect on deep attention stacks.",
            },
            {
                "q": "In the same file, genai-transformers prints only rounded attention weights, while genai-attention prints the weighted output. What does each make visible, and why print both in a lesson?",
                "a": "The weights show the routing - who looks at whom, the mask and the row sums - while the output shows the consequence: a weighted mixture of values. Weights can look sensible while the output is wrong if the value projection or the combination is wrong, so a lesson (and a debugger) should check both stages rather than infer one from the other.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the second head's value projection to "
            "[[2.0, 0.0], [0.0, 1.0]] and predict what changes and what does not: the weights should "
            "stay identical while the outputs scale. Finally remove the causal mask and explain why "
            "token 0's row is no longer [1.0, 0.0, 0.0]."
        ),
        "common_errors": [
            "Applying the mask after the softmax instead of before it",
            "Masking in the wrong direction (hiding the past instead of the future)",
            "Forgetting positional information, which makes attention permutation-invariant",
            "Leaving the sqrt(d) scaling out and blaming the optimiser for instability",
            "Confusing parameters with training data size",
            "Assuming attention weights are a faithful explanation of the model's reasoning",
        ],
        "modifications": [
            "Add a second attention head properly and concatenate the outputs before the residual.",
            "Insert a layer-norm before attention (pre-norm) and compare the residual values with the post-norm version.",
            "Pad the third token with a zero vector and mask padding as well as the future.",
            "Replace the toy FFN with a two-layer ReLU network and check the output by hand for one token.",
        ],
        "challenge": (
            "Implement a full single-block decoder in about 60 lines: multi-head attention, "
            "causal mask, residual, layer norm, feed-forward, and a final linear head that maps the "
            "output to next-token scores. Verify that position 0's logits depend only on token 0."
        ),
        "interview": [
            {"q": "Describe a transformer block and the role of each part.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does attention need the sqrt(d) scaling?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why do decoder-only models dominate chat models?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-fine-tuning-vs-rag": {
        "depth": "full",
        "intro": (
            "In one sentence: RAG changes the context, fine-tuning changes the weights - and most "
            "real systems need one for knowledge and the other for behaviour. This lesson shows both "
            "with running code, then the trade-offs, the debugging story and the follow-ups."
        ),
        "what": (
            "Two ways to make a model do something it did not do out of the box. Retrieval-augmented "
            "generation fetches relevant text at inference time and puts it in the prompt, leaving "
            "the weights untouched. Fine-tuning continues training on examples, changing the "
            "weights so the model's behaviour, format or style shifts. RAG supplies knowledge; "
            "fine-tuning shapes behaviour. They are complementary, not competing."
        ),
        "why": (
            "Choosing wrong is expensive. Fine-tuning to memorise a policy corpus gives you stale, "
            "uncitable answers and a retraining bill every time a document changes; RAG for a strict "
            "output format gives you an expensive, slow prompt that still drifts. Knowing which "
            "problem you have - knowledge that changes, or behaviour that must be reliable - decides "
            "the architecture, the evaluation and the operating cost."
        ),
        "where": [
            "Policy and support bots over documents that change monthly (RAG)",
            "Extraction into a strict JSON schema or a house tone (fine-tuning)",
            "Classification and routing into fixed labels (fine-tuning)",
            "Per-user document Q&A with permissions and citations (RAG)",
            "Tool-calling conventions and agent formats (fine-tuning), with facts retrieved at runtime",
            "Personalisation: style from fine-tuning, facts from memory or retrieval",
        ],
        "how": [
            "State the requirement: does the answer have to cite? does the knowledge change? is the gap facts or behaviour?",
            "For RAG: ingest documents, chunk with metadata, embed and index them, retrieve top-k, build a prompt with numbered context and an insufficient-evidence rule, generate with citations.",
            "Update RAG by re-indexing the changed documents - no model training.",
            "For fine-tuning: collect input/output pairs, clean and deduplicate them, hold out a test split, train (full weights or a PEFT adapter such as LoRA), evaluate on the held-out set and on regressions.",
            "Version the adapter and keep a rollback path; behaviour changes are releases.",
            "Combine: fine-tune the format or tool schema, retrieve the facts, validate the output in code.",
            "Evaluate differently: RAG needs recall@k and faithfulness; fine-tuning needs task accuracy, format compliance and checks for forgetting.",
            "Operate: RAG has an index freshness job; fine-tuning has an artifact registry and a retraining trigger.",
        ],
        "tradeoffs": [
            "Freshness: RAG updates in minutes by re-indexing; fine-tuning needs a new dataset, a training run and a deployment.",
            "Auditability: RAG can show the source text; weights cannot explain where an answer came from.",
            "Latency and cost: RAG pays retrieval plus a longer prompt per query; fine-tuning pays training up front and nothing extra at inference.",
            "Failure modes: RAG fails on retrieval misses; fine-tuning fails by confidently reproducing stale or wrong patterns.",
            "Data: RAG needs documents and an embedding pipeline; fine-tuning needs hundreds to thousands of clean labelled examples.",
            "Privacy and deletion: RAG can filter per user and delete a document; deleting a fact from weights is hard.",
            "Effort: a decent RAG baseline is a day; a fine-tuning loop with evaluation is weeks.",
        ],
        "architecture": [
            "RAG: documents -> chunks + metadata -> index; question -> retrieve -> prompt -> model -> answer + citation; update = reindex",
            "fine-tuning: dataset -> training -> adapter/weights -> evaluation -> serve; update = retrain and redeploy",
            "hybrid: fine-tuned behaviour + retrieved knowledge + code validation",
            "evaluation: RAG on retrieval and faithfulness; fine-tuning on held-out task metrics and regressions",
        ],
        "worked_example": (
            "In the code, the leave policy starts at 12 days and both assistants answer 12. The policy "
            "changes to 15: the RAG assistant answers 15 immediately and cites 'leave', while the "
            "fine-tuned assistant still says 12 - its weights are stale until retrained. After one "
            "retrain it says 15, but it can never cite a source: the tuple's second element is None. "
            "Finally, a question about parental leave: RAG refuses because no document clears its "
            "score threshold, while the fine-tuned model confidently returns the casual-leave text. "
            "That is the hallucination risk in one line - no refusal path, no evidence, just the "
            "closest memorised pattern. The counters at the end show the maintenance cost: one RAG "
            "update versus one retrain for the same change."
        ),
        "skeleton": """POLICY = {"leave": "Casual leave is 12 days per year."}


def keywords(text):
    # TODO: lowercase content words longer than three characters
    ...


class RagAssistant:
    def ask(self, question):
        # TODO: retrieve by keyword overlap, cite the source,
        # refuse when the best score is below a threshold
        ...


class FineTunedAssistant:
    def ask(self, question):
        # TODO: answer from the memorised weights, never refuse
        ...
""",
        "implementation": """POLICY = {
    "leave": "Casual leave is 12 days per year.",
    "laptop": "Laptops are replaced every four years.",
}


def keywords(text):
    return {word.strip(".,").lower() for word in text.split() if len(word) > 3}


class RagAssistant:
    # Knowledge stays outside the model: update the store, answer, cite the source.
    def __init__(self, documents, min_score=2):
        self.documents = dict(documents)
        self.min_score = min_score
        self.updates = 0

    def update(self, key, text):
        self.documents[key] = text
        self.updates += 1

    def ask(self, question):
        asked = keywords(question)
        best_key, best_score = None, 0
        for key, text in self.documents.items():
            score = len(asked & keywords(text))
            if score > best_score:
                best_key, best_score = key, score
        if best_score < self.min_score:
            return "I do not know from the policy.", None
        return self.documents[best_key], best_key


class FineTunedAssistant:
    # Knowledge is baked into the weights: no citation, no cheap update, no refusal.
    def __init__(self, documents):
        self.weights = dict(documents)
        self.retrains = 0

    def retrain(self, documents):
        self.weights = dict(documents)
        self.retrains += 1

    def ask(self, question):
        asked = keywords(question)
        best_key = max(self.weights, key=lambda key: len(asked & keywords(self.weights[key])))
        # There is no "refuse" output: whatever it memorised, it answers.
        return self.weights[best_key], None


rag = RagAssistant(POLICY)
tuned = FineTunedAssistant(POLICY)

print("before the policy changes")
print("rag:       ", rag.ask("How many casual leave days?"))
print("fine-tuned:", tuned.ask("How many casual leave days?"))

rag.update("leave", "Casual leave is 15 days per year.")
print("policy changed: 12 -> 15 days")
print("rag:       ", rag.ask("How many casual leave days?"))
print("fine-tuned:", tuned.ask("How many casual leave days?"), "<- stale")

tuned.retrain(rag.documents)
print("after one retrain")
print("fine-tuned:", tuned.ask("How many casual leave days?"))

print("question with no evidence: parental leave")
print("rag:       ", rag.ask("How many parental leave weeks?"))
print("fine-tuned:", tuned.ask("How many parental leave weeks?"), "<- confident, wrong")
print("rag updates:", rag.updates, "| fine-tune retrains:", tuned.retrains)""",
        "line_notes": [
            "keywords() is the whole retriever and the whole 'understanding' of the fine-tuned model: lowercase content words.",
            "RagAssistant keeps documents in a store, so update() is an immediate knowledge change with no training.",
            "The min_score threshold is what gives RAG a refusal path; without it, any shared word counts as evidence.",
            "FineTunedAssistant keeps the same knowledge in weights, and there is no method to inspect or cite them.",
            "ask() on the fine-tuned model always returns its closest memorised answer - it has no 'I do not know' output.",
            "The two counters make the operational difference measurable: one update versus one retrain for the same policy change.",
        ],
        "expected_output": """before the policy changes
rag:        ('Casual leave is 12 days per year.', 'leave')
fine-tuned: ('Casual leave is 12 days per year.', None)
policy changed: 12 -> 15 days
rag:        ('Casual leave is 15 days per year.', 'leave')
fine-tuned: ('Casual leave is 12 days per year.', None) <- stale
after one retrain
fine-tuned: ('Casual leave is 15 days per year.', None)
question with no evidence: parental leave
rag:        ('I do not know from the policy.', None)
fine-tuned: ('Casual leave is 15 days per year.', None) <- confident, wrong
rag updates: 1 | fine-tune retrains: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A policy bot gives an outdated leave number. First classify the failure: print the "
            "retrieved chunks and the final prompt. If the correct chunk is present and the answer is "
            "still wrong, it is a generation or prompt problem; if it is absent, it is retrieval or "
            "index freshness. Check the index timestamp against the document, the metadata filters, "
            "and top-k before touching the prompt. If the system is fine-tuned instead, the stale fact "
            "lives in the weights: no prompt change will reliably fix it - retrain or move that fact to "
            "retrieval. A third trap: 'fixing' it by hardcoding the fact in the system prompt, which "
            "works today and drifts silently tomorrow. After the fix, re-run the original question and "
            "a no-evidence question to confirm the refusal path still works."
        ),
        "followups": [
            {
                "q": "When would you fine-tune instead of using RAG?",
                "a": "When the gap is behaviour rather than knowledge: a strict output format, a house tone, a fixed label set, reliable tool-call syntax, or a narrow task where a smaller fine-tuned model matches a large prompted one at lower latency. Fine-tuning is also good when the prompt has grown into a long list of examples that could be baked into the weights. It is a poor choice for frequently changing facts.",
            },
            {
                "q": "Can you fine-tune a model to memorise a corpus?",
                "a": "You can, and it is usually a mistake. It is expensive to refresh, impossible to cite or selectively delete, unreliable at exact recall, and invites confident answers about documents that changed. RAG gives exact text, provenance and cheap updates. Fine-tune the behaviour you want around the corpus, and retrieve the corpus itself.",
            },
            {
                "q": "How do the costs of the two approaches differ?",
                "a": "RAG has per-query cost: retrieval plus extra prompt tokens, and an indexing pipeline to run. Fine-tuning has an up-front training cost plus evaluation and deployment, and no extra inference cost beyond the adapter. The decisive term is usually maintenance: if knowledge changes weekly, RAG's marginal cost is a reindex; fine-tuning's is a full retraining cycle.",
            },
            {
                "q": "What data do you need before fine-tuning?",
                "a": "A few hundred to a few thousand high-quality input/output pairs that match the real distribution, cleaned and deduplicated, with a held-out split and a task metric. Quality beats quantity: inconsistent labels teach inconsistency. Also keep a regression set of things the base model already does well, or you will silently lose them.",
            },
            {
                "q": "Why is RAG easier to audit than fine-tuning?",
                "a": "The evidence and the citation are inspectable at answer time: you can check that the passage exists and supports the claim. Weights have no such trace - you can probe behaviour, but you cannot point to the training example responsible. For regulated or customer-facing answers, that auditability is often the deciding requirement.",
            },
        ],
        "spoken_answer": (
            "RAG and fine-tuning solve different problems. RAG keeps knowledge outside the model: "
            "retrieve the relevant chunks, put them in the prompt, answer with citations, and update "
            "the index when documents change. Fine-tuning changes the weights on examples, which is "
            "great for format, tone, classification and tool syntax, but a bad place to store facts: "
            "it is stale, uncitable, hard to delete and expensive to refresh. My decision rule is to "
            "ask whether the gap is knowledge that changes or behaviour that must be reliable. Most "
            "production systems want both: fine-tune the format, retrieve the facts, validate in code. "
            "And evaluate them differently - retrieval and faithfulness for RAG, held-out task metrics "
            "and regressions for fine-tuning."
        ),
        "project_drill": [
            {
                "q": "app/materials/generator.py says every sentence is assembled from config/profile.yaml and the job description only decides ordering and emphasis. Why is that retrieval-style grounding rather than fine-tuning?",
                "a": "Because the profile is injected at generation time and the model is never trained on it: change the profile and the next document changes, with no training run. It is the same principle as RAG - keep the source of truth external, select what is relevant, and assemble the output from it. The template is the generator, the profile is the retrieved context.",
            },
            {
                "q": "app/materials/truthfulness.py re-checks the generated text against the profile: years of experience, percentages, big numbers, unknown emails. Why validate after generation if the generator only uses the profile?",
                "a": "Because assembly code drifts and templates invite embellishment: a hardcoded metric or an old email can slip in and look plausible. The checker is the faithfulness evaluation - it fails a claim that exceeds the profile and warns on unverifiable numbers. RAG systems need exactly the same post-generation check, because grounding in the prompt is not a guarantee that the output stayed grounded.",
            },
            {
                "q": "app/domain/llm.py makes the local model optional enrichment: enrich_job only feeds text matching and cannot add skills the candidate does not have, and callers fall back to deterministic scoring. How does that design reduce the need for fine-tuning?",
                "a": "The guarantees live in deterministic code, not in the model's weights: scoring is reproducible and the LLM only enriches the text it matches against. There is no behaviour that must be trained in, so there is no fine-tuning loop to maintain. When the model is unavailable the system still works - which is the strongest argument against putting critical behaviour in an opaque model.",
            },
            {
                "q": "app/config.py exposes ollama_model, ollama_host and the RAM guard as settings. What is the RAG-versus-fine-tuning analogue of that choice?",
                "a": "Configuration is cheap to change; weights are an artifact. Swapping the model or host is configuration, like re-pointing a RAG index or changing an embedding model. Fine-tuning produces a new artifact that needs versioning, evaluation and rollback - the same discipline as an index, but heavier. Keeping the model behind configuration means the system can degrade or switch without a release.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py implements genai-fine-tuning-vs-rag with a knowledge dict and a fine_tuned function that returns a hardcoded '12 days'. What does the five-line demo prove?",
                "a": "That the update path is the difference: mutating the dict changes the RAG answer instantly, while the fine-tuned answer is a constant until someone retrains it. It also shows the audit gap - only the RAG path can say where the answer came from. It is deliberately small, but it is the whole maintenance argument in miniature.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then lower RagAssistant's min_score to 1 and re-run "
            "the parental-leave question: it now returns the casual-leave text. Explain why that is "
            "the same failure the fine-tuned model already has, and decide which threshold you would "
            "ship."
        ),
        "common_errors": [
            "Fine-tuning to store facts that change often",
            "Assuming RAG and fine-tuning are mutually exclusive",
            "Underestimating the data cleaning and evaluation work for fine-tuning",
            "Skipping citations, then being unable to verify an answer",
            "Adding a retrieval score threshold with no evaluation of what it rejects",
            "Forgetting that a fine-tuned model has no built-in refusal path",
        ],
        "modifications": [
            "Add a third document to POLICY and a question that matches two documents; inspect which one wins and why.",
            "Replace keyword overlap with character trigram similarity and compare the parental-leave outcome.",
            "Add a style requirement (answers must be one sentence) and decide whether to solve it with a prompt or with fine-tuning.",
            "Make the fine-tuned model return a confidence and refuse below it; explain why that is a behaviour change, not knowledge.",
        ],
        "challenge": (
            "Design the evaluation for a policy assistant that must both cite sources and follow a "
            "strict answer format. Split the metric into retrieval recall, faithfulness, format "
            "compliance and refusal correctness, and say which part you would fine-tune and which "
            "you would retrieve."
        ),
        "interview": [
            {"q": "RAG or fine-tuning for a policy bot - how do you decide?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is fine-tuning a bad way to store facts?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate each approach?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-planning": {
        "depth": "full",
        "intro": (
            "In one sentence: planning is turning a goal into steps you can execute and check, and "
            "re-planning when a check fails. This lesson makes the loop concrete - checks, repairs, a "
            "budget - with runnable code and the failure story behind it."
        ),
        "what": (
            "A plan is an ordered set of steps toward a goal, each with an action and a way to tell whether it worked. Plans can be implicit - the model reasons step by step inside one answer - or explicit, a todo list of structured steps the executor updates. Explicit plans are inspectable, resumable and testable; implicit ones are cheap but opaque. Good planning includes verification steps: after drafting an answer, check it against the evidence."
        ),
        "why": (
            "A single-shot answer on a multi-step task has no recovery path: if one step is wrong, the whole answer is wrong and nothing notices. An explicit plan gives you checkpoints, lets you re-plan from the first failed check instead of restarting, and makes budgets enforceable. It also changes the failure mode from 'confident wrong answer' to 'visible failed step', which a human can act on."
        ),
        "where": [
            "Debugging a failing test: reproduce, read traceback, patch, re-run",
            "Building a data report: query, validate, summarise, verify numbers",
            "Job-application preparation: score, generate, check truthfulness, route for approval",
            "Research agents: search, read, decide whether evidence is enough",
            "Multi-step extraction where later steps depend on earlier output",
        ],
        "how": [
            "Represent the goal and the current state explicitly - facts, evidence, completed steps.",
            "Decompose the goal into steps, each with an action and a check that defines 'done'.",
            "Order by dependency and notice which steps are independent enough to run together.",
            "Execute one step, observe the result and record it.",
            "Run the check. If it passes, continue; if it fails, decide: retry differently, insert repair steps, or escalate.",
            "Keep a budget - steps, tokens, wall time - and stop when it is spent.",
            "Verify the final answer against evidence, not against the plan's own optimism.",
            "For simple tasks, plan less: over-planning wastes tokens and adds failure points."
        ],
        "tradeoffs": [
            "More planning finds wrong turns earlier but costs tokens and latency, and on easy tasks it is pure overhead.",
            "A fixed plan is predictable and testable but brittle when reality differs; re-planning is robust but can thrash or loop.",
            "Verification steps cost extra calls but catch silent failures - usually the best trade on high-stakes answers.",
            "Plan-then-execute is coherent; react-step-by-step adapts. Hybrids plan milestones and react inside them.",
            "Parallel steps cut wall time but complicate state sharing; serial steps are simpler and slower.",
            "Human escalation is slow but honest; an agent that never escalates will eventually guess.",
        ],
        "architecture": [
            "goal -> planner -> todo list: steps with actions, dependencies and checks",
            "executor -> run one step -> observation -> update state",
            "controller: check passed -> next; failed -> retry / repair / escalate",
            "budget guard: max steps, max retries, max cost",
            "verifier: final answer against evidence",
            "trace: every step, observation and decision, for debugging and evaluation",
        ],
        "worked_example": (
            "In the code, the goal 'leave' needs three steps: search, draft, verify - all pass. The goal "
            "'parental leave' has no matching handbook entry: the search fails, so the plan is repaired "
            "with an index search and a section read; the section read fails, the draft has no number "
            "and fails, and the plan is repaired again with an escalation. The final answer says a "
            "human is needed, and verification accepts that explicit non-answer. Six steps in total. "
            "Run the same goal with a budget of four and the escalation is planned but never executed: "
            "the answer stays 'unknown'. That is the important distinction - the budget ended the run, "
            "not the goal."
        ),
        "skeleton": """def plan_for(goal):
    # TODO: return steps as {"name", "run", "check", "repair"}
    ...


def execute(goal, budget=6):
    # TODO: run steps, prepend repair steps on a failed check,
    # and stop when the budget is spent
    ...
""",
        "implementation": """HANDBOOK = {
    "leave": "Casual leave is 12 days. Sick leave is 10 days.",
    "policy index": "The leave section covers casual, sick and parental leave.",
}


def search(query):
    return HANDBOOK.get(query, "")


def answer_state(state):
    state = dict(state)
    numbers = [word for word in state["evidence"].split() if word.isdigit()]
    state["answer"] = f"{numbers[0]} days" if numbers else "unknown"
    return state


def escalate(state):
    state = dict(state)
    state["answer"] = f"Needs a human: no handbook detail for {state['goal']}"
    return state


def grounded(state):
    if state["answer"].startswith("Needs a human"):
        return True
    return state["answer"] != "unknown" and state["answer"].split()[0] in state["evidence"]


def search_step(query):
    def run(state):
        state = dict(state)
        state["evidence"] = search(query)
        return state

    return run


def plan_for(goal):
    return [
        {
            "name": f"search {goal}",
            "run": search_step(goal),
            "check": lambda state: bool(state["evidence"]),
            "repair": lambda state: [
                {"name": "search policy index", "run": search_step("policy index"),
                 "check": lambda s: bool(s["evidence"]), "repair": None},
                {"name": f"read {goal} section", "run": search_step(goal),
                 "check": lambda s: bool(s["evidence"]), "repair": None},
            ],
        },
        {
            "name": "draft answer",
            "run": answer_state,
            "check": lambda state: state["answer"] != "unknown",
            "repair": lambda state: [
                {"name": "escalate to human", "run": escalate,
                 "check": lambda s: s["answer"].startswith("Needs a human"), "repair": None},
            ],
        },
        {"name": "verify grounding", "run": lambda state: state, "check": grounded, "repair": None},
    ]


def execute(goal, budget=6):
    state = {"goal": goal, "evidence": "", "answer": ""}
    queue = plan_for(goal)
    trace, spent = [], 0
    while queue and spent < budget:
        step = queue.pop(0)
        spent += 1
        state = step["run"](state)
        ok = step["check"](state)
        trace.append(f"{step['name']}: {'ok' if ok else 'FAILED'}")
        if not ok and step["repair"]:
            extra = step["repair"](state)
            trace.append("re-plan -> " + ", ".join(item["name"] for item in extra))
            queue = extra + queue
    stopped = "queue empty" if not queue else "budget"
    return state, trace, spent, stopped


for goal, budget in [("leave", 6), ("parental leave", 6), ("parental leave", 4)]:
    state, trace, spent, stopped = execute(goal, budget)
    print(f"goal: {goal} (budget {budget})")
    for line in trace:
        print("  " + line)
    print("  answer:", state["answer"])
    print(f"  {spent} steps, stopped by: {stopped}")""",
        "line_notes": [
            "Each step carries its own check: 'done' is a predicate over state, not a feeling.",
            "A failed check with a repair prepends new steps to the queue - that is re-planning in one line.",
            "The executor counts executed steps, not log lines, so the budget is spent on work.",
            "The section read deliberately searches the same missing query, so the failure path is honest.",
            "Escalation is a terminal answer: grounded() accepts an explicit 'needs a human' but not 'unknown'.",
            "With budget 4 the escalation is planned and printed, but never executed: the answer stays unknown.",
        ],
        "expected_output": """goal: leave (budget 6)
  search leave: ok
  draft answer: ok
  verify grounding: ok
  answer: 12 days
  3 steps, stopped by: queue empty
goal: parental leave (budget 6)
  search parental leave: FAILED
  re-plan -> search policy index, read parental leave section
  search policy index: ok
  read parental leave section: FAILED
  draft answer: FAILED
  re-plan -> escalate to human
  escalate to human: ok
  verify grounding: ok
  answer: Needs a human: no handbook detail for parental leave
  6 steps, stopped by: queue empty
goal: parental leave (budget 4)
  search parental leave: FAILED
  re-plan -> search policy index, read parental leave section
  search policy index: ok
  read parental leave section: FAILED
  draft answer: FAILED
  re-plan -> escalate to human
  answer: unknown
  4 steps, stopped by: budget""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An agent 'keeps going in circles' on one task. Diagnose with the trace before changing "
            "the prompt: print the todo list, each observation and each decision. Three patterns "
            "explain most loops. First, the check is always true, so failures are invisible and the "
            "same broken step is marked done. Second, the retry repeats the identical action - same "
            "query, same tool, same arguments - so the observation cannot change; retries must vary "
            "the approach. Third, the repair step re-adds the failing step without a cap, so the queue "
            "never shrinks. Fixes, cheapest first: make checks meaningful, change the query on retry, "
            "cap retries per step, and escalate after the cap. Also verify the budget is enforced by the "
            "executor and not only requested in the prompt."
        ),
        "followups": [
            {
                "q": "When do you plan up front versus reacting step by step?",
                "a": "Plan up front when the structure is known and steps have dependencies - a pipeline, a report, a debugging checklist. React when the path depends on what you find. The usual production answer is a hybrid: fixed milestones, with an agent choosing inside each milestone, so the plan bounds the autonomy.",
            },
            {
                "q": "How do you know a plan is good?",
                "a": "Every step has a check that could fail, the dependencies are correct, the budget is bounded, and there is a final verification against the goal - not against the plan's own progress. A plan whose checks are always true is decoration.",
            },
            {
                "q": "Why does verification belong inside the plan?",
                "a": "Because a model can produce a plausible wrong answer, and the plan is the only place that knows what evidence the answer must match. A verification step turns a silent failure into a visible one and gives the controller something to re-plan from.",
            },
            {
                "q": "What do you do when a step fails twice?",
                "a": "Change the approach, do not retry the same call: a different query, tool or decomposition. If that also fails, escalate to a human with the evidence collected so far. Repeating an identical failing action is the definition of a loop.",
            },
            {
                "q": "How does planning interact with cost?",
                "a": "Plans live in the context and are re-read every step, so a long todo list is a per-step cost. Over-planning easy tasks burns tokens and adds failure points; under-planning hard tasks causes thrash. Keep plans short, summarise completed steps, and put a hard budget in the executor.",
            },
        ],
        "spoken_answer": (
            "Planning is decomposition with checks. I represent the goal and state, break it into "
            "steps where each step has an action and a test for success, execute one at a time, and "
            "re-plan from the first failed check - either retry differently, insert repair steps, or "
            "escalate. Two things matter most: verification is part of the plan, because otherwise "
            "you cannot tell progress from motion, and the budget is enforced by the executor, "
            "because an agent with no cap will keep trying. In the demo, a missing handbook entry "
            "triggers two re-plans and ends in an honest human escalation; with a smaller budget the "
            "same plan stops half-way and the answer stays unknown. That is the failure I want: "
            "visible, not confident."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py run_daily logs 'Step 1/6' through 'Step 6/6' and runs a fixed sequence. Why is an explicit fixed plan right here, and where does it adapt?",
                "a": "The stages of a daily job run are known and ordered - discover, expire, score, verify, prepare, report - so a fixed plan is cheaper and testable. Adaptation happens inside the plan: each candidate job is prepared in a nested transaction with its own try/except, so one failure is logged and the run continues. The pipeline does not re-plan its stages; it re-plans per job.",
            },
            {
                "q": "In the same function, each job runs inside session.begin_nested() and its exception is caught per job. How does that bound a failed step?",
                "a": "The nested transaction is a savepoint: a failure rolls back that job's writes without discarding the rest of the run. The except block records the failure in stats and the event log, then moves to the next candidate. That is the plan-survives-a-failed-step pattern - isolation plus a recorded observation instead of a crash.",
            },
            {
                "q": "app/apply/runner.py branches on result.status - submitted, blocked_captcha, blocked_login, closed, unknown_fields, dry_run, error - and requests a different follow-up for each. How is that observation-driven planning?",
                "a": "The next action is chosen from what the environment reported, not from the original plan: a captcha leads to a human-verification request and a paused state; a closed listing deactivates the job; unknown fields create one approval per field. Each branch updates state and hands control to a human or the next run. It is a decision tree over observations, which is planning without pretending to autonomy.",
            },
            {
                "q": "app/apply/policy.py decide_workflow returns a workflow, a can_submit flag, a reason and requires_approval. Why compute that before acting instead of letting the model decide?",
                "a": "Because the decision is a policy, not a judgement call: automation requires an automated platform policy, live submission enabled, an authorised domain, a verified listing, a passing eligibility check and a score above the threshold. Encoding it as deterministic rules makes it auditable and testable, and the reason string explains every outcome. A model could propose, but policy must dispose.",
            },
            {
                "q": "app/coach/mentor.py defines STAGES = ('task1', 'task2', 'challenge', 'assessment', 'done'). Why an explicit tuple?",
                "a": "It is a small state machine: the allowed sequence is data, so progress can be stored, resumed and tested, and an invalid jump is detectable. That is the explicit-plan alternative to letting a session wander. It also documents the intended path for the UI.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the budget for 'parental leave' from 6 to "
            "5 and predict which line disappears before running. Finally add a repair to the section "
            "read that searches a different query, and see whether the escalation still happens."
        ),
        "common_errors": [
            "Planning without checks, so every step is assumed to have succeeded",
            "Repeating an identical failed action instead of changing the approach",
            "No budget, so a loop runs until it times out or costs too much",
            "Over-planning a simple task and spending the context on the todo list",
            "Treating a partial observation as success",
            "Never escalating when the plan cannot finish",
        ],
        "modifications": [
            "Add a per-step retry cap and a 'gave up' state; print which step exhausted it.",
            "Make the repair search a broader query so the second attempt succeeds, and compare step counts.",
            "Add a parallel branch: run two independent searches and merge their evidence.",
            "Log the plan as a list of statuses (pending, done, failed, skipped) and print it at the end.",
        ],
        "challenge": (
            "Extend the executor with cycle detection and a per-step retry cap, then design a plan for "
            "'answer a question about a document that may not exist' that ends in an honest refusal "
            "instead of a guess."
        ),
        "interview": [
            {"q": "How does your agent plan a multi-step task?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you know a step succeeded, and what happens when it fails?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why cap the number of steps?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-orchestration": {
        "depth": "full",
        "intro": (
            "In one sentence: orchestration decides who chooses the next step - a fixed workflow or "
            "an agent loop - and owns the retries, timeouts, fallbacks and budgets around every step. "
            "This lesson compares the two with runnable code, then covers the trade-offs and the "
            "debugging story."
        ),
        "what": (
            "Orchestration is the control layer of an AI system: it sequences steps, routes work, "
            "retries transient failures, falls back when a service is down, enforces budgets, pauses "
            "for humans and records what happened. The design spectrum runs from a fully "
            "deterministic workflow, where the developer knows every step in advance, to an "
            "autonomous agent loop, where the model picks each next action from observations. Most "
            "production systems are hybrids: a fixed skeleton with a few bounded model decisions "
            "inside it."
        ),
        "why": (
            "Autonomy is a cost, not a default. A workflow is cheap, testable and predictable; an "
            "agent is flexible but nondeterministic, harder to test, can loop and costs a model call "
            "per decision. Putting retries, timeouts and fallbacks in the orchestrator instead of in "
            "the model is what makes the difference between a demo and a system: the runtime can "
            "observe a clock and enforce a limit, the model cannot."
        ),
        "where": [
            "A daily job pipeline: discover, score, prepare, report",
            "Document intake with one extraction step and deterministic validation",
            "Customer-support triage that routes to a queue or a human",
            "Apply-and-submit automation with approval gates",
            "Research agents whose path depends on what the sources say",
            "Any LLM feature that must degrade gracefully when the model is unavailable",
        ],
        "how": [
            "Decompose the task, then ask whether the path is known in advance.",
            "If it is known: write an explicit workflow - steps, dependencies, order - and test it end to end.",
            "If it is not: write an agent loop with explicit state, a decision policy, tools and observations.",
            "Hybrid: keep the workflow skeleton and make one bounded step agentic.",
            "For every step define a timeout, a retry policy by error class, a fallback and an idempotency key.",
            "Define stop conditions: goal reached, step/token/time budget, repeated action, no progress, human needed.",
            "Route irreversible or high-risk actions through a human approval gate with the evidence attached.",
            "Trace every attempt with inputs, outputs, latency, tokens and errors.",
            "Test the failure paths with fake flaky tools, not just the happy path.",
        ],
        "tradeoffs": [
            "Workflow: predictable, testable, cheap, but brittle when the path depends on intermediate results.",
            "Agent: flexible on unknown paths, but nondeterministic, harder to test, can loop and costs model calls.",
            "Retries hide transient failures but can duplicate non-idempotent side effects.",
            "Fallbacks keep the run alive but can mask a real outage - log why the fallback fired.",
            "A max-step budget prevents runaway cost but can end a task that was almost done.",
            "More model decisions improve adaptation but add latency and reduce reproducibility.",
            "More autonomy reduces human toil but reduces auditability and increases blast radius.",
        ],
        "architecture": [
            "entry -> policy/router -> workflow or agent loop",
            "tools wrapped with timeout, retry and fallback",
            "state store + trace of every decision",
            "budget guard: steps, tokens, wall time",
            "human approval gate for irreversible actions",
            "report / outcome recorded for the next run",
        ],
        "worked_example": (
            "In the code, a search tool fails on its first two calls: run_step retries once and then "
            "falls back to cached-search, returning cached-search(leave policy). An email tool with "
            "no fallback records the timeout and returns None - the orchestrator gave up on purpose. "
            "Then the agent loop: on the easy task it searches, reads and answers, stopping at step "
            "4; on the retry task the first search is empty, so it searches again, then reads and "
            "answers; on the hard task the observation never changes and it searches until the "
            "five-step budget ends the run with no answer. The workflow's path is fixed by the "
            "developer, the agent's path is fixed by the observations, and the retry policy is fixed "
            "by the orchestrator."
        ),
        "skeleton": """def run_step(step, value, trace, retries=1, fallback=None):
    # TODO: retry on failure, then fall back, recording every attempt
    ...


def agent(task, max_steps=5):
    # TODO: loop observe -> decide -> act with a hard step budget
    ...
""",
        "implementation": """class Tool:
    # A deterministic stand-in for a flaky external service.
    def __init__(self, name, failures=0):
        self.name = name
        self.failures = failures
        self.calls = 0

    def __call__(self, value):
        self.calls += 1
        if self.calls <= self.failures:
            raise TimeoutError(f"{self.name}: call {self.calls} timed out")
        return f"{self.name}({value})"


def run_step(step, value, trace, retries=1, fallback=None):
    # Retries and fallbacks belong to the orchestrator, not to the model.
    for attempt in range(1, retries + 2):
        try:
            result = step(value)
            trace.append(f"{step.name}: attempt {attempt} ok")
            return result
        except TimeoutError as exc:
            trace.append(str(exc))
    if fallback is not None:
        trace.append(f"fallback -> {fallback.name}")
        return fallback(value)
    trace.append(f"{step.name}: giving up")
    return None


trace = []
print(run_step(Tool("search", failures=2), "leave policy", trace, retries=1, fallback=Tool("cached-search")))
for line in trace:
    print(" ", line)

trace = []
print(run_step(Tool("email", failures=5), "send", trace, retries=0))
for line in trace:
    print(" ", line)

# ---- the agent loop: same idea, but the path depends on observations --------
TASKS = {
    "easy": ["Casual leave is 12 days."],
    "retry": ["", "Sick leave is 10 days."],
    "hard": ["", ""],
}


def search_action(state):
    state = dict(state)
    results = TASKS[state["task"]]
    state["evidence"] = results[min(state["attempts"], len(results) - 1)]
    state["attempts"] += 1
    state["last"] = "search"
    return state


def read_action(state):
    state = dict(state)
    state["last"] = "read"
    return state


def answer_action(state):
    state = dict(state)
    state["answer"] = state["evidence"] or "unknown"
    state["last"] = "answer"
    return state


def decide(state):
    # The policy stands in for the model: it chooses from observations only.
    if state["answer"]:
        return None
    if state["last"] == "search" and state["evidence"]:
        return read_action
    if state["last"] == "read" and state["evidence"]:
        return answer_action
    return search_action


def agent(task, max_steps=5):
    state = {"task": task, "evidence": "", "answer": "", "attempts": 0, "last": "start"}
    trace = []
    for step in range(1, max_steps + 1):
        action = decide(state)
        if action is None:
            trace.append(f"step {step}: stop (goal reached)")
            break
        state = action(state)
        trace.append(f"step {step}: {state['last']}")
    else:
        trace.append(f"after {max_steps} steps: answer={state['answer']!r} (budget ended the run)")
    return state, trace


for task in ["easy", "retry", "hard"]:
    state, trace = agent(task)
    print(f"agent on {task}: {trace} -> answer={state['answer']!r}")""",
        "line_notes": [
            "Tool is a callable with a deterministic failure count - a fake flaky service you can test against.",
            "run_step retries first, then falls back: the model never decides how many times to retry.",
            "The trace records every attempt, because debugging an orchestration bug without the trail is guesswork.",
            "The email case has no fallback: returning None and logging 'giving up' is a deliberate outcome, not a crash.",
            "decide() reads only the state - that is the whole interface a model would need in a real loop.",
            "The hard task repeats the same action because the observation never changes; the step budget is the guard.",
        ],
        "expected_output": """cached-search(leave policy)
  search: call 1 timed out
  search: call 2 timed out
  fallback -> cached-search
None
  email: call 1 timed out
  email: giving up
agent on easy: ['step 1: search', 'step 2: read', 'step 3: answer', 'step 4: stop (goal reached)'] -> answer='Casual leave is 12 days.'
agent on retry: ['step 1: search', 'step 2: search', 'step 3: read', 'step 4: answer', 'step 5: stop (goal reached)'] -> answer='Sick leave is 10 days.'
agent on hard: ['step 1: search', 'step 2: search', 'step 3: search', 'step 4: search', 'step 5: search', "after 5 steps: answer='' (budget ended the run)"] -> answer=''""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly pipeline either hangs or submits an application twice. Diagnose from the "
            "trace, not the logs' last line. For a hang: find the step with no timeout, or a retry "
            "loop with no cap, or a tool waiting on a human who was never asked. For a duplicate: find "
            "the retry around the non-idempotent action - a submit that timed out on the client may "
            "have succeeded on the server, and the retry repeats it. Fixes: per-step timeouts, retry "
            "only transient errors, idempotency keys or a check-before-write for side effects, a "
            "confirmation step for irreversible actions, and a human approval gate. Then re-run the "
            "failure path with a fake tool that times out after succeeding, and assert there is one "
            "submission, not two."
        ),
        "followups": [
            {
                "q": "Workflow or agent - how do you choose?",
                "a": "If the steps are known and only the data varies, use a workflow: it is cheaper, testable and predictable. If the next step depends on what the previous step found, use an agent loop. Most real systems are hybrids: a fixed pipeline with a bounded agentic step. Start with the workflow and add autonomy only where the evidence says the path is genuinely unknown.",
            },
            {
                "q": "Where should retries live?",
                "a": "In the orchestrator or the tool wrapper, not in the model. Retries need a clock, an attempt counter, an error classification and idempotency awareness - the runtime has those, a language model does not. The model can propose 'try another query', but the policy that decides whether to retry a timed-out call belongs in code.",
            },
            {
                "q": "How do you stop a runaway agent?",
                "a": "Layer the guards: a max-step count, a token or cost budget, a wall-clock timeout, repeated-action detection, a no-progress check, and a human-escalation path. The executor enforces them; the prompt only asks politely. In the demo the hard task keeps searching because the observation never changes - the step cap is what ends it.",
            },
            {
                "q": "What makes a step idempotent?",
                "a": "Running it twice has the same effect as running it once: same input, same result, no duplicate side effects. Achieve it with idempotency keys, upserts, or check-before-write. It matters because retries are inevitable, and the dangerous case is a timeout after the server already committed the action.",
            },
            {
                "q": "Why is the model a bad place to enforce timeouts?",
                "a": "It cannot reliably observe wall time, it may rationalise that a slow call is fine, and its decisions are probabilistic. Enforcement belongs to the runtime that owns the clock and the process. The model can decide what to do after a timeout is reported; it should not decide whether the timeout happened.",
            },
        ],
        "spoken_answer": (
            "Orchestration is the control layer. I draw the line between a workflow, where I know the "
            "steps, and an agent, where the path depends on observations. Workflow first: it is "
            "cheaper, testable and predictable. I add an agent loop only where the next step truly "
            "depends on intermediate results, and I keep it inside a bounded step. Around every tool "
            "call I put timeouts, retries by error class, fallbacks and idempotency, and I enforce a "
            "step and cost budget in the executor - the model does not get to police itself. "
            "Irreversible actions go through a human approval gate. Then I trace every attempt, "
            "because the failure I care about is the one that is invisible in the final status."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py run_daily is a fixed six-stage sequence, records stats on an AgentRun row and marks it failed on an exception. Why is this orchestration rather than an agent?",
                "a": "Because the developer fixed the path: discover, expire, score, verify, prepare, report. There is no model deciding what runs next - the model is only an optional tool inside scoring. The AgentRun row is the trace and the failure record. It is a workflow, and that is a feature: predictable, testable and cheap.",
            },
            {
                "q": "app/apply/policy.py decide_workflow requires an automated platform policy, live submission enabled, an authorised domain, a verified listing, passing eligibility and a score threshold. Why must this be a deterministic policy and not a model judgement?",
                "a": "Because submitting an application is an irreversible external action. The rules are auditable, testable and explain themselves through the reason string; a model could be argued out of them by injected text. The model may prepare and propose, but policy decides. That is the human-approval principle expressed as code.",
            },
            {
                "q": "app/apply/runner.py stops on blocked_captcha or blocked_login, stores a paused_state with the screenshot and filled fields, and requests human verification instead of retrying. Why is that the right stop condition?",
                "a": "Because retrying cannot succeed: the environment needs a person to solve a captcha or sign in. The runner preserves the state needed to resume, asks a specific question with evidence, and lets a human continue. Retrying would burn attempts and could look like an attack. A good orchestrator distinguishes 'transient' from 'needs a human'.",
            },
            {
                "q": "app/domain/llm.py makes the local model optional: status is checked, failures return None, and callers fall back to deterministic scoring. How does that shape the orchestration?",
                "a": "It makes the model a bounded, optional step rather than a dependency. Every caller must handle None, so the workflow has a deterministic path by construction. The LLM adds enrichment when available and costs nothing when not. That is the hybrid pattern: fixed skeleton, model inside, graceful degradation.",
            },
            {
                "q": "app/coach/mentor_routing.py parses free text into fixed intents with no LLM, and its docstring says an LLM 'can never invent a new action'. Why is that workflow-first principle valuable?",
                "a": "Because the set of actions is small and known, so rule-based routing is exact, free and testable - an LLM would add cost and a new failure mode without adding capability. Keeping the model out of the control path also means user text cannot invent an action. Use the model where open-ended language understanding is actually needed, not for routing between eight prefixes.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set retries=2 for the search tool and predict the "
            "trace before running: does the fallback still fire? Finally give the email tool a fallback "
            "and decide which outcome you would prefer to see in production."
        ),
        "common_errors": [
            "Calling a fixed pipeline an 'agent' and adding model calls where none are needed",
            "Retrying non-idempotent actions after a timeout",
            "Retrying forever instead of classifying the error",
            "No timeout on a tool call",
            "A fallback that hides an outage without logging it",
            "No step or cost budget in the executor",
            "Letting the model decide whether an irreversible action is safe",
        ],
        "modifications": [
            "Add an exponential backoff counter to run_step and print the attempt delays (logical, not real sleeps).",
            "Add an idempotency key to the email tool and show the duplicate suppressed across a retry.",
            "Replace the agent's decide() with a version that gives up after two failed searches and compare outcomes.",
            "Add a wall-clock budget to the agent loop using a fake clock that advances one tick per step.",
        ],
        "challenge": (
            "Design the orchestration for an application-submission agent: a fixed workflow, one "
            "bounded extraction step, retries that never duplicate a submission, an approval gate and "
            "a trace. Then argue which parts you would let a model decide and which you would not."
        ),
        "interview": [
            {"q": "When would you use an agent instead of a workflow?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Where do retries and timeouts belong in an LLM system?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent an agent from running forever?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-cost-latency": {
        "depth": "full",
        "intro": (
            "In one sentence: in an LLM system, cost is dominated by tokens and latency by the tail, so "
            "you shorten context, cap output, cache, batch and measure percentiles. This lesson "
            "quantifies each lever with runnable code rather than intuition."
        ),
        "what": (
            "Every LLM call has a token bill - input tokens plus output tokens at different prices - "
            "and a latency made of queueing, prefill over the input, and one decode step per output "
            "token. Agent loops multiply both: five calls cost five times one call. The levers are "
            "context length, output length, model choice, caching, batching or concurrency, and the "
            "number of calls. p50 describes the typical request; p95 is what users remember."
        ),
        "why": (
            "A demo that works at one request per minute can be unusable at scale, and the biggest cost driver is usually something boring: a long conversation resent on every turn, uncached repeated prompts, or a big model doing classification. Measuring cost per success and p95 latency turns optimisation from guesswork into arithmetic - and often shows that a smaller model with better retrieval beats a bigger one."
        ),
        "where": [
            "Long support conversations where history grows every turn",
            "Batch enrichment of thousands of job descriptions",
            "Agent loops with many model calls per task",
            "RAG where retrieved context dominates the prompt",
            "Chat UX where time-to-first-token matters more than total time",
            "Local models where RAM and wall time replace dollars",
        ],
        "how": [
            "Count tokens in and out per call; multiply by the model's per-million prices (cached input is cheaper).",
            "Shorten the input: retrieve instead of dumping, summarise history, trim tool outputs, drop duplicated instructions.",
            "Cap the output: max tokens, concise formats, and stop sequences where appropriate.",
            "Cache deterministic work: exact prompt cache, retrieval cache, embedding cache - keyed on everything that affects the result.",
            "Batch independent calls or run them concurrently: the wall time approaches the slowest call, not the sum.",
            "Route by difficulty: a small model for classification and extraction, a big one only where it measurably helps.",
            "Reduce the number of calls: one well-designed call often beats three vague ones.",
            "Stream when perceived latency matters; measure time to first token separately.",
            "Measure p50, p95 and p99 latency, cost per request and cost per successful task, plus cache hit rate.",
        ],
        "tradeoffs": [
            "Cheaper model vs answer quality - decide with an evaluation set, not by feel.",
            "Caching vs freshness - a stale cache is fast and wrong.",
            "Batching vs tail latency - one slow item delays the whole batch.",
            "Streaming vs total time - better perceived latency, same total work.",
            "Shorter context vs recall - truncation can silently drop the evidence.",
            "Output cap vs completeness - a truncated answer can be worse than no answer.",
            "More agent calls vs fewer workflow steps - adaptation costs tokens.",
        ],
        "architecture": [
            "request -> tokenizer -> prompt assembly (system, history, retrieved, tools) -> model -> parser -> post-processing",
            "cache layers: exact prompt, retrieval, embeddings; each with its own key and TTL",
            "scheduler: queue, concurrency limit, batch where independent",
            "routing: small model / big model / deterministic path",
            "metrics: tokens, cost, p50/p95/p99 latency, time to first token, cache hit rate, success rate",
        ],
        "worked_example": (
            "The same five requests priced two ways. With the big model and no cache: $0.027750 and "
            "p95 950 ms. Turning on the prompt cache removes the two duplicate calls: cost falls to "
            "$0.017250, but p95 stays 950 ms because the slowest call is still there - caching helps "
            "the average, not the tail. The small model with cache costs $0.001536 with p95 530 ms. "
            "Capping output at 120 tokens cuts both output cost and decode time: $0.001164 and p95 "
            "300 ms. Four independent tools take 420 ms sequentially but 170 ms batched (the slowest "
            "plus overhead). And trimming a 5000-token context to 1500 cuts that call's cost from "
            "$0.00174 to $0.00069 with the same output."
        ),
        "skeleton": """MODELS = {"big": {"input": 3.0, "output": 15.0}, "small": {"input": 0.3, "output": 1.2}}


def cost(model, input_tokens, output_tokens):
    # TODO: price per 1M tokens, input and output separately
    ...


def percentile(values, p):
    # TODO: nearest-rank percentile
    ...


print(cost("big", 1200, 200))
print(percentile([800, 680, 950], 95))
""",
        "implementation": """import math

MODELS = {
    "big": {"input": 3.0, "output": 15.0, "base_ms": 600},
    "small": {"input": 0.3, "output": 1.2, "base_ms": 180},
}

REQUESTS = [
    {"prompt": "summarise leave policy", "input": 1200, "output": 200},
    {"prompt": "summarise leave policy", "input": 1200, "output": 200},
    {"prompt": "extract skills from JD", "input": 900, "output": 80},
    {"prompt": "extract skills from JD", "input": 900, "output": 80},
    {"prompt": "draft cover letter", "input": 500, "output": 350},
]


def percentile(values, p):
    ordered = sorted(values)
    rank = math.ceil(p / 100 * len(ordered)) - 1
    return ordered[max(0, rank)]


def run(model, requests, cache=True, max_output=None):
    seen = set()
    dollars = 0.0
    latencies = []
    for request in requests:
        output = min(request["output"], max_output or request["output"])
        if cache and request["prompt"] in seen:
            latencies.append(10)
            continue
        seen.add(request["prompt"])
        price = MODELS[model]
        dollars += (request["input"] * price["input"] + output * price["output"]) / 1_000_000
        latencies.append(price["base_ms"] + output)
    return round(dollars, 6), latencies


CASES = [
    ("big, no cache", "big", False, None),
    ("big, cache", "big", True, None),
    ("small, cache", "small", True, None),
    ("small, cache, output capped at 120", "small", True, 120),
]
for label, model, cache, cap in CASES:
    cost, latencies = run(model, REQUESTS, cache=cache, max_output=cap)
    print(f"{label:35} cost=${cost:.6f}  p50={percentile(latencies, 50)}ms  p95={percentile(latencies, 95)}ms")

TOOL_MS = [120, 90, 150, 60]
print("four tools, sequential:", sum(TOOL_MS), "ms")
print("four tools, batched:   ", max(TOOL_MS) + 20, "ms")


def cost_of(input_tokens, output_tokens, model="small"):
    price = MODELS[model]
    return round((input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000, 5)


print("5000-token context:", cost_of(5000, 200))
print("1500-token context:", cost_of(1500, 200))""",
        "line_notes": [
            "Prices are per 1M tokens, input and output separately; output is five times the input price for the big model.",
            "The cache is keyed by the exact prompt: a hit skips the model entirely and costs a token lookup, simulated as 10 ms.",
            "Capping output reduces both the output bill and the decode time, because each output token is one decode step.",
            "percentile uses the nearest-rank definition - small n makes p95 sensitive, which is exactly why you report it.",
            "Sequential tool time is the sum; batched is the slowest plus overhead. Concurrency changes wall time, not total work.",
            "The context comparison holds the output fixed: same answer, a third of the input cost."
        ],
        "expected_output": """big, no cache                       cost=$0.027750  p50=800ms  p95=950ms
big, cache                          cost=$0.017250  p50=680ms  p95=950ms
small, cache                        cost=$0.001536  p50=260ms  p95=530ms
small, cache, output capped at 120  cost=$0.001164  p50=260ms  p95=300ms
four tools, sequential: 420 ms
four tools, batched:    170 ms
5000-token context: 0.00174
1500-token context: 0.00069""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A feature is slow and expensive and nobody agrees why. Instrument before changing "
            "anything: log tokens in, tokens out, model, cache hit, and per-step latency for one "
            "representative request. The biggest term is usually obvious - a long history resent "
            "every turn, the same prompt repeated without a cache, an uncapped output, or a big model "
            "doing a small job. Check each suspect: is the prompt duplicated across calls? is the "
            "output unbounded? are independent tools run in sequence? is the context carrying "
            "irrelevant documents? Then change one lever and re-measure p50 and p95 and cost per "
            "successful task - not a single lucky run. If quality drops, the cheaper configuration "
            "is not cheaper; revert and try another lever."
        ),
        "followups": [
            {
                "q": "How do you reduce cost without hurting quality?",
                "a": "Measure first, then attack the biggest term: trim context, cap output, cache repeated work, route easy requests to a smaller model, and batch independent calls. After each change run the evaluation set - if quality holds, keep it; if not, revert. The order matters because the cheapest change is often not the one you assumed.",
            },
            {
                "q": "Why report p95 instead of the average?",
                "a": "Averages hide the tail. A few very slow requests can make users unhappy while the mean looks fine. p95 (and p99) shows what the slowest real experiences look like, and SLAs are usually written in percentiles. For chat, time to first token deserves the same treatment separately.",
            },
            {
                "q": "When is caching the wrong optimisation?",
                "a": "When the answer depends on something that changed and the cache key does not include it - stale data with a fast response. Also when content is user-specific or sensitive and the cache is shared, or when a cache miss costs more than the work saved (rare, but possible with expensive key computation). Every cache needs a key, a TTL and an invalidation story.",
            },
            {
                "q": "Does concurrency reduce cost?",
                "a": "No - it reduces wall time. The same number of tokens are processed, just overlapped. Cost is unchanged and may rise slightly from overhead. It is still worth doing when latency matters, but do not confuse the two metrics: batch to go faster, shorten to go cheaper.",
            },
            {
                "q": "Why can a smaller model be the better choice?",
                "a": "On a narrow task with good retrieval and a clear schema, a smaller model often matches a big one while being faster and an order of magnitude cheaper. The right question is not 'which model is best' but 'which model passes my evaluation at the lowest cost and p95'. Model choice is one lever among several, and retrieval quality often matters more.",
            },
        ],
        "spoken_answer": (
            "Cost and latency in LLM systems come from tokens and calls. Cost is input tokens times "
            "input price plus output tokens times output price, and output is usually the expensive "
            "part; latency is prefill over the input plus one decode step per output token. So the "
            "levers are: shorten context, cap output, cache repeated work, batch independent calls, "
            "route to a smaller model, and make fewer calls. I measure p50 and p95, plus cost per "
            "successful task, because averages hide the tail that users feel. In the demo, caching "
            "cut cost but not p95, capping output cut both, and batching four tools took wall time "
            "from 420 to about 170 milliseconds. The discipline is to change one lever and re-measure."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py sends num_ctx=4096, num_predict=320 and temperature=0. How does each setting affect cost and latency?",
                "a": "num_ctx bounds the input attention window, so it caps prefill work and memory; num_predict caps decode steps, which is the cheapest way to bound output cost and latency; temperature 0 does not change cost but removes sampling variance, which makes measurements comparable. All three are budget controls as much as quality controls.",
            },
            {
                "q": "The same file compresses whitespace and truncates the job description to 3500 characters before prompting. Why truncate, and what does it lose?",
                "a": "The prompt must fit the context with room for the schema and the answer, and input tokens are billed. Truncation keeps the head of the description, which usually holds the role and requirements, but it silently drops anything later - a skill listed at the end is never seen. A summary or chunked extraction would be more faithful; truncation is the cheap version, and the code is honest about being a bounded enrichment.",
            },
            {
                "q": "OllamaClient.status caches its result in self._checked. Why is that a latency optimisation, and when is it stale?",
                "a": "The status check can make an HTTP call with a 5-second timeout; doing it per generation would dominate short prompts. Caching it means one check per client instance. It is stale if the model is installed, RAM frees up, or Ollama restarts mid-process - which is why the method accepts refresh=True. Caching a slow probe is right; forgetting the invalidation path is the bug."
            },
            {
                "q": "app/pipeline.py RunOptions defaults use_llm to False, and the stats line reports 'disabled for this run (deterministic scoring)'. Why is the cheap path the default?",
                "a": "Deterministic scoring always works, costs no tokens and is reproducible; the LLM is optional enrichment that can be slow or unavailable. Making the expensive, non-deterministic path opt-in is the right default for a pipeline that must run unattended. It also means cost is an explicit decision per run, not a surprise on the bill."
            },
            {
                "q": "RunOptions.verify_top defaults to 6, and matching commits every 100 jobs. What resource is each limit protecting?",
                "a": "verify_top bounds deep verification to the strongest candidates, protecting network politeness and run time against fetching every listing; commit_every releases the SQLite write lock regularly so the dashboard can read and approve while scoring continues. Neither is a correctness limit - they are throughput and concurrency budgets, which is what most orchestration knobs really are."
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then remove the two duplicate prompts from REQUESTS "
            "and compare the no-cache cost with the previous cached cost - they should be close, and "
            "the exercise is to explain why. Finally, cap output at 80 and decide whether the p95 "
            "improvement is worth the truncated answers."
        ),
        "common_errors": [
            "Optimising by feel instead of measuring tokens, cost and percentiles",
            "Reporting only the average latency",
            "Caching user-specific content in a shared cache",
            "Forgetting that output tokens cost more than input tokens",
            "Batching independent calls and then waiting on the slowest one anyway without noticing",
            "Trimming context without checking that the answer still has its evidence",
            "Choosing the biggest model for every task",
        ],
        "modifications": [
            "Add a per-model routing rule: classify requests shorter than N tokens to the small model and compare total cost.",
            "Add a cache that stores the response, not just the hit, and show that a second identical request is free.",
            "Compute p99 as well and explain why it is unstable with five samples.",
            "Simulate streaming: report time to first token separately from total latency.",
        ],
        "challenge": (
            "Given a fixed evaluation set and a quality threshold, find the cheapest configuration of "
            "model, context length, output cap and caching that still passes. Report cost per "
            "successful task and p95, and justify each choice with a measurement."
        ),
        "interview": [
            {"q": "How would you reduce the cost of an LLM feature by half?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why do you report p95 latency?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When does a smaller model beat a bigger one?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
