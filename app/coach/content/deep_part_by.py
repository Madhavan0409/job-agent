"""Deep-topic batch BY: the remaining deep-learning, NLP, vision, blockchain, game and embedded topics.

Each blueprint follows the schema in ``deep_topics``: prose, a runnable
standard-library implementation, the exact output it produces, a
debugging case, exactly five follow-ups and a project drill grounded in
real files from this repository. The code simulates the systems it
teaches; nothing here touches the network or the filesystem, and this
module imports nothing from ``app`` at import time.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "dl-tensorflow": {
        "depth": "full",
        "intro": (
            "In one sentence: TensorFlow is a tensor-and-graph framework whose Keras API turns "
            "'layers, compile, fit' into a training loop, while tf.data feeds it. This topic covers "
            "that loop's mechanism, what eager execution versus a traced graph changes, the "
            "trade-offs, working code that models the same loop in pure Python (TensorFlow is not "
            "installed in this environment), a loss-goes-NaN debugging case and the follow-ups."
        ),
        "what": (
            "TensorFlow is an open-source numerical framework built around tensors and "
            "differentiable operations. Keras (tf.keras) is its high-level model API: compose "
            "layers, compile with an optimizer, loss and metrics, then fit on arrays or a "
            "tf.data.Dataset. Eager execution runs each operation immediately; tf.function traces "
            "Python into a graph for speed and portability. A trained model exports as a "
            "SavedModel or converts to TensorFlow Lite for mobile and embedded deployment."
        ),
        "why": (
            "The framework is not the model. It supplies automatic differentiation, hardware "
            "acceleration, an input pipeline and a deployment path - and knowing which layer does "
            "what is what explains a training run that is slow or wrong: an input-bound pipeline, a "
            "mis-specified loss, eager overhead, or a graph that retraces on every step. Interviews "
            "probe exactly that boundary: when fit is enough, when you need a custom loop, and what "
            "tf.data actually buys."
        ),
        "where": [
            "Production serving through TF Serving or a FastAPI wrapper",
            "Mobile and embedded inference with TensorFlow Lite",
            "Research training on GPUs and TPUs",
            "Keras models ported across TensorFlow, JAX and PyTorch backends",
            "This repository's dl-tensorflow topic, which stays unrunnable because TensorFlow is not installed",
        ],
        "how": [
            "Tensors are typed n-dimensional arrays; every operation records its inputs and outputs.",
            "Layers own variables - a kernel W and a bias b - and a call: y = activation(xW + b).",
            "GradientTape records operations on watched tensors and differentiates a target with respect to them.",
            "compile attaches optimizer, loss and metrics to the model; fit implements the loop: batch -> forward -> loss -> gradients -> update.",
            "tf.data defines the input pipeline (shuffle, map, batch, prefetch); the model only consumes batches.",
            "Eager execution runs op by op for debugging; tf.function traces a graph and reuses it, retracing when shapes or Python values change.",
            "evaluate and predict reuse the same graph without weight updates.",
            "Export repeats the exact preprocessing: SavedModel for servers, TFLite for devices.",
        ],
        "tradeoffs": [
            "Eager vs graph: eager is debuggable, graph is fast and deployable; tf.function gives both at the price of tracing gotchas.",
            "fit vs a custom loop: fit is short and rich in callbacks; a custom loop is flexible (GANs, several optimizers) but you own metrics, checkpoints and distribution.",
            "Batch size: larger batches improve throughput and can hurt generalisation; the learning rate must be tuned with the batch size, and memory limits it.",
            "tf.data complexity vs raw arrays: prefetch and cache overlap I/O with compute, but a mis-ordered pipeline is a silent bug.",
            "High-level Keras vs raw ops: speed of development vs control over the step.",
            "TensorFlow vs PyTorch: deployment and ecosystem breadth vs research ergonomics; this repository runs PyTorch exercises because torch is installed.",
        ],
        "architecture": [
            "input pipeline: tf.data -> shuffle/map/batch/prefetch -> batches",
            "model: layers -> variables -> forward graph",
            "training: GradientTape -> gradients -> optimizer -> updated variables",
            "metrics/history: per-batch values -> epoch aggregates",
            "deployment: SavedModel or TFLite -> serving or device",
        ],
        "worked_example": (
            "The data is y = 2x + 1 over x = 0..0.9, shuffled with seed 3 and batched by 4, so there "
            "are 3 batches per epoch. After 40 epochs the mean squared error falls from 2.2137 to "
            "0.0003 and evaluate returns 0.0002. The learned weight 1.95 and bias 1.027 are close to "
            "the true 2 and 1; predicting x = 2 gives 4.93 instead of 5.0, because training fits the "
            "seen range and does not guarantee exact extrapolation. The shape check fires when a "
            "Dense(2, 1) receives one feature: 'expected 2 features, got 1' - Keras raises the same "
            "class of error when the first batch does not match the input shape."
        ),
        "skeleton": '''import random

class Dense:
    def __init__(self, units_in, units_out):
        # TODO: initialise W (units_in x units_out) and b
        ...

    def call(self, x):
        # TODO: y = x @ W + b, cache x and z for the backward pass
        ...

    def backward(self, grad):
        # TODO: return dW, db and dx
        ...

class Dataset:
    # TODO: shuffle(seed) and batch(size)
    ...

def mse(pred, true):
    # TODO: return the loss and its gradient
    ...

model = [Dense(1, 1)]
# TODO: 40 epochs of forward, loss, backward and SGD update
''',
        "implementation": '''import random

random.seed(7)


class Dense:
    # Keras-like Dense: y = x @ W + b, with an optional ReLU.

    def __init__(self, units_in, units_out, activation=None):
        self.w = [[random.uniform(-0.5, 0.5) for _ in range(units_out)] for _ in range(units_in)]
        self.b = [0.0] * units_out
        self.activation = activation
        self.x = self.z = None

    def call(self, x):
        assert x and len(x[0]) == len(self.w), f"expected {len(self.w)} features, got {len(x[0]) if x else 0}"
        self.x = x
        self.z = [[sum(row[k] * self.w[k][j] for k in range(len(row))) + self.b[j]
                   for j in range(len(self.w[0]))] for row in x]
        if self.activation == "relu":
            return [[max(0.0, v) for v in row] for row in self.z]
        return self.z

    def backward(self, grad):
        if self.activation == "relu":
            grad = [[g if z > 0 else 0.0 for g, z in zip(grow, zrow)]
                    for grow, zrow in zip(grad, self.z)]
        gw = [[sum(self.x[i][k] * grad[i][j] for i in range(len(grad)))
               for j in range(len(self.w[0]))] for k in range(len(self.w))]
        gb = [sum(grad[i][j] for i in range(len(grad))) for j in range(len(self.w[0]))]
        gx = [[sum(grad[i][j] * self.w[k][j] for j in range(len(self.w[0])))
               for k in range(len(self.w))] for i in range(len(grad))]
        return gw, gb, gx

    def update(self, gw, gb, lr):
        self.w = [[w - lr * g for w, g in zip(row, grow)] for row, grow in zip(self.w, gw)]
        self.b = [b - lr * g for b, g in zip(self.b, gb)]


class Dataset:
    # tf.data stand-in: shuffle and batch.

    def __init__(self, rows):
        self.rows = list(rows)

    def shuffle(self, seed):
        rows = list(self.rows)
        random.Random(seed).shuffle(rows)
        return Dataset(rows)

    def batch(self, size):
        return [self.rows[i:i + size] for i in range(0, len(self.rows), size)]


def mse(pred, true):
    n = len(pred) * len(pred[0])
    diff = [[p - t for p, t in zip(prow, trow)] for prow, trow in zip(pred, true)]
    loss = sum(d * d for row in diff for d in row) / n
    return loss, [[2 * d / n for d in row] for row in diff]


class Sequential:
    def __init__(self, layers):
        self.layers = layers

    def call(self, x):
        for layer in self.layers:
            x = layer.call(x)
        return x

    def compile(self, optimizer, loss):
        self.optimizer, self.loss = optimizer, loss

    def fit(self, data, epochs=1):
        history = []
        for _ in range(epochs):
            total = 0.0
            for batch in data:
                pred = self.call([[row[0]] for row in batch])
                loss, grad = self.loss(pred, [[row[1]] for row in batch])
                for layer in reversed(self.layers):
                    gw, gb, grad = layer.backward(grad)
                    layer.update(gw, gb, self.optimizer["lr"])
                total += loss * len(batch)
            history.append(total / sum(len(b) for b in data))
        return history

    def evaluate(self, data):
        errors = []
        for batch in data:
            pred = self.call([[row[0]] for row in batch])
            errors.extend(p - row[1] for prow, row in zip(pred, batch) for p in prow)
        return sum(e * e for e in errors) / len(errors)


rows = [(x / 10, 2 * x / 10 + 1) for x in range(10)]
data = Dataset(rows).shuffle(seed=3).batch(4)
model = Sequential([Dense(1, 1)])
model.compile(optimizer={"name": "sgd", "lr": 0.2}, loss=mse)
history = model.fit(data, epochs=40)
print("batches per epoch:", len(data))
print("first loss:", round(history[0], 4))
print("last loss:", round(history[-1], 4))
print("evaluate:", round(model.evaluate(data), 4))
print("weight, bias:", round(model.layers[0].w[0][0], 3), round(model.layers[0].b[0], 3))
print("predict x=2.0:", round(model.call([[2.0]])[0][0], 2))

try:
    Dense(2, 1).call([[1.0]])
except AssertionError as error:
    print("shape error:", error)''',
        "line_notes": [
            "Dense stores W and b; call is the forward pass and caches x and z because backward needs both.",
            "The assert mirrors Keras's input-shape check at the first call, before any silent broadcasting.",
            "backward applies ReLU's local gradient (zero where z <= 0), then dW = x^T grad, db = sum(grad), dx = grad W^T - the chain rule in matrix form.",
            "update is plain SGD: W -= lr * dW, b -= lr * db.",
            "Dataset.shuffle and batch mirror tf.data; each yielded batch is one train_step.",
            "fit records the epoch mean loss weighted by batch size; evaluate is the same squared error over the full set.",
            "The final weight 1.95 and bias 1.027 are near the true 2 and 1: training reduces the loss, it does not recover the exact parameters in 40 epochs.",
        ],
        "expected_output": """batches per epoch: 3
first loss: 2.2137
last loss: 0.0003
evaluate: 0.0002
weight, bias: 1.95 1.027
predict x=2.0: 4.93
shape error: expected 2 features, got 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A Keras run prints loss: nan after a few batches and the weights are NaN on the next "
            "step. Diagnose in order instead of randomly lowering the learning rate. Print the loss "
            "per batch to find the first bad one; check the inputs for NaN or inf (pandas "
            "isna().sum(), tf.debugging.check_numerics on the batch); check the loss maths - log(0) "
            "in a custom loss, sqrt of a negative, a division by a zero count, or a label outside the "
            "valid class range for sparse categorical cross-entropy; then check the learning rate and "
            "the gradient norm (clipnorm/clipvalue, or print the norm inside a GradientTape loop). In "
            "this lesson's pure-Python model the same failure appears at lr = 50: the update "
            "overshoots and the loss grows instead of shrinking. Fix the cause - a numerically stable "
            "loss (softmax plus cross-entropy from logits, an epsilon inside log), input "
            "normalisation, gradient clipping - and only then tune the learning rate. Reproduce on "
            "the smallest batch and keep a test that asserts the loss is finite."
        ),
        "followups": [
            {
                "q": "Why does Keras separate compile from fit?",
                "a": "compile declares the training configuration - optimizer, loss, metrics - while fit runs it against data. The model object is the layer graph; the configuration is swappable, so the same architecture can train with another optimizer or loss, and evaluate/predict reuse the model without training state. In the lesson, compile stores the loss function and the SGD settings, and fit is a plain loop over batches that calls them.",
            },
            {
                "q": "What does tf.data buy over feeding NumPy arrays?",
                "a": "A pipeline: shuffle, decode and augment in map, batch, and prefetch so input preparation overlaps with the accelerator instead of blocking it; cache keeps a repeated dataset in memory. With plain arrays you hold everything in RAM and preprocessing runs on the main thread, which makes training input-bound. The cost is complexity - a shuffle after batch, or a missing prefetch, is a silent performance bug.",
            },
            {
                "q": "When would you use a custom loop with GradientTape instead of fit?",
                "a": "When the update is not one forward-loss-backward: GANs with alternating optimizers, several losses, gradient penalties, per-layer learning rates, or research that needs the gradients themselves. fit gives callbacks, metrics, distribution and checkpointing for free; a custom loop makes you responsible for all of it, so use it only when fit cannot express the step.",
            },
            {
                "q": "Why is eager execution the default?",
                "a": "Because it is debuggable: ops run immediately, you can print a tensor, use a breakpoint and plain Python control flow. tf.function recovers graph performance by tracing the Python function once into a graph and reusing it. The price is tracing semantics: Python side effects run at trace time, and a new input shape or a Python value used inside the function can trigger a retrace. Eager is the development mode; graph is the deployment mode.",
            },
            {
                "q": "How do you deploy a TensorFlow model, and what goes wrong?",
                "a": "Export the model (SavedModel or Keras format) for a server, or convert to TensorFlow Lite with optional quantization for mobile and embedded; TF Serving or a FastAPI wrapper serves requests. The classic failure is train/serve skew: preprocessing done in the training pipeline - normalisation, tokenisation, image resize - is not inside the exported model, so the server feeds differently scaled inputs. Put preprocessing into the model or a shared function, and test the exported artifact against the training outputs.",
            },
        ],
        "spoken_answer": (
            "TensorFlow is a tensor framework with automatic differentiation, and Keras is its "
            "high-level API. I build a model from layers, compile it with an optimizer, loss and "
            "metrics, and fit it on arrays or a tf.data pipeline that shuffles, batches and "
            "prefetches. fit is just the loop: forward, loss, gradients, update. Eager execution is "
            "the default because it debugs like Python; tf.function traces a graph for speed and "
            "deployment, at the cost of tracing gotchas. The trade-offs I would name are fit versus "
            "a custom GradientTape loop, batch size versus learning rate and memory, and pipeline "
            "complexity versus being input-bound. Deployment is SavedModel for servers and TFLite "
            "for devices, and the subtle bug is train/serve skew when preprocessing is not exported "
            "with the model. In this repo TensorFlow is not installed, so the lesson is a pure-Python "
            "simulation of the same loop - layers, compile, fit, evaluate - rather than a fake import."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py lists dl-tensorflow among the concepts skipped because TensorFlow is not installed. Why is the lesson still written, and how?",
                "a": "Because the concept is in the curriculum and in interviews, but this environment cannot run it. The honest form is prose plus a pure-Python simulation of the Keras loop - layers, compile, fit, evaluate, tf.data batching - never a fake 'import tensorflow' that would crash. The module docstring states exactly which topics are skipped and why, and extended.py keeps the real tf.keras snippet marked as not runnable.",
            },
            {
                "q": "app/coach/content/extended.py stores the dl-tensorflow topic with a tf.keras snippet whose runs flag is False. Why keep an unrunnable snippet at all?",
                "a": "It shows the real API shape - Sequential, Dense, compile, fit, evaluate - which is what an interviewer asks about, while the runs flag tells the UI not to pretend it executes here. The learner reads it and runs the simulation instead. Removing it would hide the actual TensorFlow code; running it would fail.",
            },
            {
                "q": "app/coach/content/coding.py has a torch-linear-layer exercise but no TensorFlow equivalent. Is that a content gap?",
                "a": "It is an environment decision: the coding harness executes submissions, and torch is installed while TensorFlow is not. The concept - a linear layer y = xW^T + b - is identical; the PyTorch version teaches it with real tensors, and the TensorFlow topic teaches the Keras workflow in prose. A TF exercise would be added when the dependency exists.",
            },
            {
                "q": "app/coach/content/deep_part_n.py notes that TensorFlow defaults to NHWC while PyTorch uses NCHW. Why does that matter beyond aesthetics?",
                "a": "Because kernels and pretrained weights are laid out for one convention, and mixing frameworks - preprocess in TF, run a PyTorch backbone - silently transposes channels into the wrong axis: a shape-valid but semantically wrong tensor. Convert once at the boundary and assert the layout. It is also why channels-last kernels are faster on some GPUs.",
            },
            {
                "q": "Where does a new deep-topic blueprint become visible in the mentor?",
                "a": "app/coach/content/deep_topics.py imports every deep_part_*.py and merges its DEEP_BLUEPRINTS, and app/coach/mentor.py's blueprint_for looks the slug up there; only then is the topic labelled full instead of guided. tests/test_coach_labs.py asserts the merged blueprints are complete - which is why this batch is verified before merging.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set lr = 50, print the last loss and explain the "
            "divergence; restore 0.2 and add a hidden Dense(4, activation='relu') layer - what "
            "happens to the loss and why?"
        ),
        "common_errors": [
            "Treating fit as magic and never looking at the loss curve.",
            "Normalising inputs in training but not at serving time (train/serve skew).",
            "Passing one-hot labels to sparse categorical cross-entropy, or the reverse.",
            "Reporting accuracy on imbalanced data.",
            "Building the dataset pipeline last, then wondering why the GPU is idle.",
            "Assuming TensorFlow and PyTorch APIs are interchangeable.",
        ],
        "modifications": [
            "Set lr = 50 and print the final loss; explain the divergence from the update rule.",
            "Add a ReLU hidden layer of 4 units and compare the loss curve with the linear model.",
            "Reshuffle with a different seed every epoch and observe how the epoch loss changes.",
            "Add mean absolute error as a second metric and implement it in evaluate.",
        ],
        "challenge": (
            "Implement gradient clipping in the training loop and show that it rescues lr = 5. "
            "Then add early stopping on the epoch loss and explain what it trades away."
        ),
        "interview": [
            {"q": "Walk me through what happens inside model.fit.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you use tf.function or a custom training loop?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does a TensorFlow model train but give wrong predictions in serving?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-ner-practical": {
        "depth": "full",
        "intro": (
            "In one sentence: named entity recognition turns text into typed spans, and evaluating "
            "it honestly means matching whole spans per type, not counting tokens. This topic covers "
            "the BIO mechanism, the gazetteer-versus-model trade-off, working code with exact-match "
            "metrics, a '95% token accuracy but skills missing' debugging case and the follow-ups."
        ),
        "what": (
            "NER is sequence labelling: for each token predict a tag (B-PER, I-PER, O ...), then "
            "group consecutive tags into spans such as ('Madhavan C', PER). The entity types come "
            "from an ontology - person, organisation, location, skill, date, money. A tagger can be "
            "a gazetteer, a rule set, a classical CRF or a fine-tuned transformer; production "
            "systems usually combine them. The output is structured data: span text plus type plus "
            "confidence plus character offsets."
        ),
        "why": (
            "Because the useful unit is the entity, not the token: a resume parser needs skill "
            "names, recruiter search needs companies, and a privacy filter needs every person and "
            "email. Token accuracy hides the failures that matter - a boundary off by one token, a "
            "skill tagged as a person, a type missing entirely - so the metric has to be span-level "
            "and per type. Domain text makes it worse: a generic model has never seen your skill "
            "vocabulary or your company names."
        ),
        "where": [
            "Resume and job-description parsing",
            "PII detection before logging or sending text to a model",
            "Search indexing of companies, skills and locations",
            "Chatbot slot filling",
            "Medical coding and log/security entity extraction",
        ],
        "how": [
            "Define the ontology and the annotation rules - what exactly is a SKILL, and is 'C' part of a person's name?",
            "Tokenise and align labels to tokens; subword tokenizers need explicit label alignment.",
            "Tag with BIO or BIOES: B starts a span, I continues the same type, O is outside.",
            "Group tags into spans and repair invalid sequences such as I- without B-.",
            "Normalise each span (case, aliases) to a canonical id.",
            "Evaluate exact match per type - precision, recall, F1 - and report both macro and micro.",
            "Do error analysis: boundary, type confusion, missed, spurious.",
            "Improve with gazetteer, rules or model, and re-measure on a held-out set.",
        ],
        "tradeoffs": [
            "Gazetteer: high precision, explainable and cheap, but brittle to unseen entities and ambiguous words ('Apple').",
            "Model: generalises to unseen entities, but needs data, can be confidently wrong and is opaque.",
            "Exact match: strict and honest; partial or relaxed matching flatters boundary errors.",
            "Micro average: dominated by frequent types; macro gives a rare but critical type equal weight - report both.",
            "More entity types: richer output, more annotation confusion and less data per type.",
            "BIO vs BIOES: simpler vs unambiguous boundaries and adjacent same-type entities.",
            "Rules before the model: clean input but hides errors; rules after: fixes known patterns but masks model failures.",
        ],
        "architecture": [
            "raw text -> tokenizer -> tokens with character offsets",
            "tagger: gazetteer | rules | model -> BIO tags",
            "decoder: tags -> spans -> normalisation to canonical ids",
            "evaluator: gold spans vs predicted spans -> per-type precision/recall/F1",
            "error analysis -> ontology or data fixes -> retrain or extend rules",
        ],
        "worked_example": (
            "The rule tagger gets every token right on the sample (token accuracy 1.0) and produces "
            "four spans, with F1 1.00 for PER, ORG and SKILL. A tagger that splits 'Madhavan C' into "
            "two PER spans still has 0.9 token accuracy - one tag differs - yet zero exact PER "
            "matches, because exact match compares whole spans. On 'She used PySpark at Infosys' the "
            "same heuristic labels PySpark as PER: it is capitalised, but it is a skill the "
            "gazetteer does not know, which is the domain gap a generic model shares. The all-O "
            "baseline is 0.5 on this short sentence; on real text it is often above 0.9, which is "
            "exactly why token accuracy is useless on its own."
        ),
        "skeleton": '''TOKENS = ["Madhavan", "C", "worked", "at", "PySpiders", "on", "Python", "and", "TensorFlow", "."]
GOLD = [("Madhavan C", "PER"), ("PySpiders", "ORG"), ("Python", "SKILL"), ("TensorFlow", "SKILL")]

def tag(tokens):
    # TODO: emit BIO tags using a gazetteer plus a capitalisation rule
    ...

def spans(tokens, tags):
    # TODO: group tags into (text, type) spans
    ...

def report(gold, pred):
    # TODO: per-type exact-match precision, recall and F1
    ...

# TODO: print token accuracy versus the all-O baseline
# TODO: show a one-boundary error that destroys the entity
# TODO: run the tagger on a sentence with an unknown domain skill
''',
        "implementation": '''TOKENS = ["Madhavan", "C", "worked", "at", "PySpiders", "on", "Python", "and", "TensorFlow", "."]
GOLD = [("Madhavan C", "PER"), ("PySpiders", "ORG"), ("Python", "SKILL"), ("TensorFlow", "SKILL")]
SKILLS = {"python", "tensorflow", "sql", "opencv"}
ORGS = {"pyspiders", "infosys"}


def tag(tokens):
    tags = []
    for i, token in enumerate(tokens):
        low = token.lower().strip(".,")
        prev = tags[i - 1] if i else "O"
        if low in SKILLS:
            tags.append("I-SKILL" if prev.endswith("SKILL") else "B-SKILL")
        elif low in ORGS:
            tags.append("B-ORG")
        elif token[:1].isupper():
            tags.append("I-PER" if prev.endswith("PER") else "B-PER")
        else:
            tags.append("O")
    return tags


def spans(tokens, tags):
    out, current = [], None
    for token, tag in zip(tokens, tags):
        prefix, _, kind = tag.partition("-")
        if prefix == "B" or (prefix == "I" and current is None):
            if current:
                out.append((current[1], current[0]))
            current = [kind, token]
        elif prefix == "I" and current and current[0] == kind:
            current[1] += " " + token
        else:
            if current:
                out.append((current[1], current[0]))
            current = None
    if current:
        out.append((current[1], current[0]))
    return out


def report(gold, pred):
    for kind in sorted({k for _, k in gold} | {k for _, k in pred}):
        g = {s for s in gold if s[1] == kind}
        p = {s for s in pred if s[1] == kind}
        tp = len(g & p)
        precision = tp / len(p) if p else 0.0
        recall = tp / len(g) if g else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        print(f"{kind:5s} P={precision:.2f} R={recall:.2f} F1={f1:.2f}")


gold_tags = ["B-PER", "I-PER", "O", "O", "B-ORG", "O", "B-SKILL", "O", "B-SKILL", "O"]
pred_tags = tag(TOKENS)
predicted = spans(TOKENS, pred_tags)
print("BIO tags:", pred_tags)
print("entities:", predicted)
report(GOLD, predicted)

token_accuracy = sum(g == p for g, p in zip(gold_tags, pred_tags)) / len(gold_tags)
baseline = sum(g == "O" for g in gold_tags) / len(gold_tags)
print("token accuracy:", round(token_accuracy, 2), "| all-O baseline:", round(baseline, 2))

split_tags = ["B-PER", "B-PER", "O", "O", "B-ORG", "O", "B-SKILL", "O", "B-SKILL", "O"]
split = spans(TOKENS, split_tags)
print("split PER spans:", [s for s in split if s[1] == "PER"])
print("split token accuracy:", round(sum(g == p for g, p in zip(gold_tags, split_tags)) / len(gold_tags), 2),
      "| PER exact matches:", len({s for s in split if s[1] == "PER"} & {s for s in GOLD if s[1] == "PER"}))

text = "She used PySpark at Infosys"
print("domain miss:", spans(text.split(), tag(text.split())))''',
        "line_notes": [
            "tag emits BIO: B starts a span, I continues the same type, O is outside - the gazetteer wins over the capitalisation heuristic.",
            "spans converts tags to entities because evaluation happens on spans, not tokens.",
            "The set intersection in report is exact match: a wrong boundary is a miss, not a near hit.",
            "A type with no predictions gets precision 0 by convention; a type with no gold entities gets recall 0 - report the counts too.",
            "Token accuracy 1.0 is true here, and it is exactly the number that hides boundary and type errors.",
            "The split tagger scores 0.9 token accuracy yet zero PER matches: one boundary error destroys the entity.",
            "In the domain-miss line, 'PySpark' is capitalised, so the generic heuristic calls it a person - a gazetteer or model gap, not a decoding bug.",
        ],
        "expected_output": """BIO tags: ['B-PER', 'I-PER', 'O', 'O', 'B-ORG', 'O', 'B-SKILL', 'O', 'B-SKILL', 'O']
entities: [('Madhavan C', 'PER'), ('PySpiders', 'ORG'), ('Python', 'SKILL'), ('TensorFlow', 'SKILL')]
ORG   P=1.00 R=1.00 F1=1.00
PER   P=1.00 R=1.00 F1=1.00
SKILL P=1.00 R=1.00 F1=1.00
token accuracy: 1.0 | all-O baseline: 0.5
split PER spans: [('Madhavan', 'PER'), ('C', 'PER')]
split token accuracy: 0.9 | PER exact matches: 0
domain miss: [('She', 'PER'), ('PySpark', 'PER'), ('Infosys', 'ORG')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A resume parser reports 95% token accuracy, yet extracted profiles miss half the "
            "skills and sometimes store a company as a person. Diagnose by changing the metric "
            "first: per-type exact-match precision/recall/F1 on a labelled sample, plus a confusion "
            "count between types. Categorise the errors - boundary ('Node.js' split), type confusion "
            "(ORG vs PER), miss (skill absent from the gazetteer), spurious (any capitalised word). "
            "Check normalisation before blaming the model: 'C++' stripped to 'C', 'Power BI' versus "
            "'PowerBI'. Fix in order: a consistent ontology, a canonical alias table, a gazetteer "
            "for the closed vocabulary, a model for open classes, and a held-out set that includes "
            "companies you have never seen. Never 'fix' it with substring matching - 'Java' inside "
            "'JavaScript' is a false positive that looks like recall."
        ),
        "followups": [
            {
                "q": "Why is token accuracy a bad NER metric?",
                "a": "Because most tokens are O, so an all-O tagger already scores high, and the metric is blind to boundaries and types. A tagger with 0.9 token accuracy can have zero correct entities. Use span-level exact match per type for decisions; keep token-level scores only as a diagnostic.",
            },
            {
                "q": "A boundary error splits 'Madhavan C'. Is that the tagger's fault or the annotation's?",
                "a": "Adjudicate a sample against a written guideline and measure inter-annotator agreement. If two humans disagree on whether 'C' belongs to the name, the ontology is ambiguous and no model can be consistent. Fix the guideline first, then the model; report exact and partial matches separately while the ambiguity exists.",
            },
            {
                "q": "When is a gazetteer better than a model?",
                "a": "For a closed, known vocabulary where precision and explainability matter - skills, city lists, product ids - and when there is no training data. It fails on novel entities and ambiguous words, so the usual design is a hybrid: gazetteer for known terms, a model for open classes, and an explicit reconciliation rule when they disagree.",
            },
            {
                "q": "How do you adapt a generic NER model to resumes?",
                "a": "Define the domain ontology, label in-domain data, add rules for structured sections, use active learning on low-confidence spans, normalise to canonical ids, and evaluate per field on held-out resumes from unseen companies. A generic model is a starting point for people and organisations, not for skills or job titles.",
            },
            {
                "q": "What is the difference between BIO and BIOES, and does it change evaluation?",
                "a": "BIOES adds End and Single tags, so boundaries are unambiguous and two adjacent entities of the same type are representable without an artificial B. Evaluation is identical once tags are grouped into spans; the difference is in learnability and decoding, not in the metric.",
            },
        ],
        "spoken_answer": (
            "NER is sequence labelling: I tag tokens with BIO, group them into typed spans, and "
            "evaluate whole spans per type - exact match precision, recall and F1 - because token "
            "accuracy is dominated by O tokens and hides boundary and type errors. A tagger can be "
            "a gazetteer, rules, a CRF or a fine-tuned transformer; in practice it is a hybrid, "
            "because a gazetteer is precise and explainable for a closed vocabulary while a model "
            "generalises to unseen names. The hard parts are boundaries, left/right or type "
            "confusion and domain shift: my sample shows a 0.9-token-accuracy tagger with zero "
            "correct PER entities, and a capitalised 'PySpark' wrongly tagged as a person. I would "
            "debug by per-type metrics and an error taxonomy, then fix the ontology, aliases or "
            "data - not by substring matching."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py extracts degrees, branches, selection steps and documents with deterministic regex and phrase rules, and marks what is missing as not_disclosed instead of guessing. Why is that the right design for this repo?",
                "a": "Because requirements are high-stakes: an invented CGPA or deadline is worse than a missing one. It is precision-first tagging with an explicit unknown state - the same lesson as exact-match evaluation - and being deterministic makes it testable and auditable. An LLM may add to it later, but the docstring says it must never override these values.",
            },
            {
                "q": "app/coach/skills.py extract_skills maps aliases from DEFAULT_SYNONYMS to canonical skills. Which half of NER is that, and where does it fail?",
                "a": "It is the gazetteer plus normalisation half: known surface forms mapped to canonical ids. It fails on unseen aliases, on ambiguous words and on substring overlaps, which is why the surrounding code keeps matching explicit and treats a keyword hit as evidence rather than proof.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py skips nlp-ner-practical because it needs pretrained model downloads. What does the runnable lesson replace it with?",
                "a": "A rule tagger plus honest span-level evaluation. The concept being taught is not 'call a library' - it is how spans are formed and measured - and that runs with the standard library. The skipped module is listed in the docstring so the gap is visible instead of hidden.",
            },
            {
                "q": "app/coach/coverage.py maps 'NER' to nlp-ner-practical. Why does that mapping matter?",
                "a": "Because a job description that says NER should resolve to a curriculum topic, and coverage uses that to decide whether the prep plan has a lesson for it. A missing mapping makes the skill look uncovered even though the content exists.",
            },
            {
                "q": "app/coach/content/extended.py defines nlp-ner-practical with 'span boundaries matter' and 'evaluate per entity type'. How does the lesson prove those two claims rather than assert them?",
                "a": "The split tagger shows the boundary claim - 0.9 token accuracy, zero PER matches - and the per-type report shows why a single aggregate would hide the ORG and SKILL results. The domain-miss line adds the third claim from the topic's misconceptions: a generic model is not enough for domain text.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Add 'OpenCV' to the sentence and watch it tag as SKILL, then "
            "add 'Bangalore' with a LOC branch to the tagger and extend the report. Finally damage "
            "one boundary and compare exact with relaxed overlap matching."
        ),
        "common_errors": [
            "Reporting token accuracy for NER.",
            "Ignoring boundaries: 'New York' versus 'New' plus 'York'.",
            "Mixing micro and macro averages and presenting one as the other.",
            "Gazetteer substring matching - 'Java' inside 'JavaScript'.",
            "Evaluating on the same templates used to write the rules.",
            "Emitting invalid BIO sequences and silently decoding them.",
        ],
        "modifications": [
            "Add 'OpenCV' to the text and confirm the gazetteer tags it as SKILL.",
            "Add a LOC type and a city gazetteer, then extend report.",
            "Damage one boundary and print exact versus relaxed overlap.",
            "Replace the capitalisation heuristic with a small list of known people and compare F1.",
        ],
        "challenge": (
            "Build a per-type confusion matrix over a labelled sample and identify which type the "
            "tagger confuses most; propose the cheapest fix and measure it."
        ),
        "interview": [
            {"q": "Why is token F1 misleading for NER?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you handle a domain where a pretrained NER model misses most entities?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Design entity extraction for a resume parser end to end.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-pose": {
        "depth": "full",
        "intro": (
            "In one sentence: pose estimation locates a skeleton's keypoints and then has to decide "
            "which keypoints belong to which person - and its metric, OKS, is forgiving in ways that "
            "hide left/right and small-part errors. This topic covers top-down versus bottom-up, "
            "heatmap decoding, OKS, working code, a 'high OKS, broken demo' debugging case and the "
            "follow-ups."
        ),
        "what": (
            "Pose estimation predicts the location of anatomical keypoints - the COCO set is 17: "
            "nose, eyes, ears, shoulders, elbows, wrists, hips, knees, ankles - and optionally "
            "connects them into a skeleton. The two families are top-down (detect people, then run a "
            "keypoint model on each crop) and bottom-up (detect all keypoints in one pass, then group "
            "them into people). Modern models output heatmaps: one low-resolution probability map "
            "per keypoint, decoded with argmax and sub-pixel refinement, sometimes followed by a "
            "refinement head that predicts offsets."
        ),
        "why": (
            "Because a skeleton is only useful if the identity of each keypoint is right: a wrist at "
            "the correct pixel but labelled as the other wrist can make an exercise-form checker "
            "give the opposite advice. OKS averages per-keypoint errors with per-keypoint "
            "tolerances, so a perfect score on big parts can hide a catastrophic error on a small "
            "one. Understanding the metric is what tells you whether a model is actually good or "
            "merely good on average."
        ),
        "where": [
            "Exercise form feedback",
            "Gesture control and sign language",
            "Motion capture and animation",
            "Sports analytics",
            "AR try-on",
            "Robot imitation learning",
        ],
        "how": [
            "Detect people (top-down) or seed all keypoints (bottom-up).",
            "Crop and resize around each person, keeping the mapping back to image coordinates.",
            "Run the backbone and keypoint head; output one heatmap per keypoint.",
            "Decode each heatmap: argmax, sub-pixel offset, confidence.",
            "Group keypoints into people in bottom-up (associative embeddings, part affinity fields, greedy matching).",
            "Score against ground truth with OKS per keypoint, then average precision over thresholds.",
            "Post-process: flip left/right consistently, smooth over time in video, reject low-confidence points.",
        ],
        "tradeoffs": [
            "Top-down is accurate but its cost grows with the number of people, and a missed detection loses the person entirely.",
            "Bottom-up is a single pass with stable cost, but grouping fails in crowds and heavy occlusion.",
            "Heatmap resolution: high resolution is precise but expensive; low resolution needs a refinement head.",
            "Direct coordinate regression is compact but multimodal and less robust than heatmaps.",
            "OKS is the standard and tolerant, but it depends on scale and sigmas; PCK depends on a threshold.",
            "Left/right symmetry: models are good on average and can swap on symmetric poses.",
            "Temporal smoothing stabilises video results but adds latency.",
        ],
        "architecture": [
            "image -> person detector (top-down) -> crops",
            "crop -> backbone -> one heatmap per keypoint",
            "decode: argmax -> sub-pixel offset -> confidence",
            "grouping (bottom-up): embeddings or part affinity fields -> greedy match",
            "evaluation: per-keypoint distance -> OKS -> AP over thresholds",
            "application: skeleton -> joint angles -> rule or classifier",
        ],
        "worked_example": (
            "With five keypoints and a person scale of s = 20, a one-pixel error on the nose "
            "(k = 0.026) gives 2s^2k^2 = 0.5408, so that keypoint scores exp(-1/0.5408) = 0.157 and "
            "the mean falls from 1.0 to 0.8315. The same pixel error on a shoulder (k = 0.079) "
            "scores exp(-1/4.9928) = 0.819, because the tolerance is larger. Swapping both wrists "
            "puts each 6 px from the truth, where exp(-36/3.0752) is essentially zero - yet the "
            "mean is still 0.6, because the other three keypoints are perfect. The metric is an "
            "average, and the swap is exactly the error an exercise demo cannot tolerate."
        ),
        "skeleton": '''SIGMAS = {"nose": 0.026, "left_shoulder": 0.079, "left_wrist": 0.062}

def peak(grid):
    # TODO: argmax plus a parabolic sub-pixel offset
    ...

def oks(pred, truth, scale):
    # TODO: per-visible-keypoint exp(-d^2 / (2 s^2 k^2)), then average
    ...

def group(noses, shoulders, max_distance):
    # TODO: greedy nearest matching with a threshold
    ...

# TODO: decode the heatmaps and print the keypoints
# TODO: score a good, a sloppy and a left/right-swapped prediction
''',
        "implementation": '''import math

SIGMAS = {"nose": 0.026, "left_shoulder": 0.079, "right_shoulder": 0.079,
          "left_wrist": 0.062, "right_wrist": 0.062}


def heatmap(size, row, col, peak=0.9):
    grid = [[0.0] * size for _ in range(size)]
    grid[row][col] = peak
    for dr, dc, value in ((-1, 0, 0.5), (1, 0, 0.4), (0, -1, 0.45), (0, 1, 0.35)):
        if 0 <= row + dr < size and 0 <= col + dc < size:
            grid[row + dr][col + dc] = value
    return grid


def peak(grid):
    value, row, col = max((v, r, c) for r, line in enumerate(grid) for c, v in enumerate(line))

    def offset(prev, center, nxt):
        denom = prev - 2 * center + nxt
        return 0.0 if denom == 0 else 0.5 * (prev - nxt) / denom

    dr = offset(grid[row - 1][col], value, grid[row + 1][col]) if 0 < row < len(grid) - 1 else 0.0
    dc = offset(grid[row][col - 1], value, grid[row][col + 1]) if 0 < col < len(grid[0]) - 1 else 0.0
    return (round(row + dr, 3), round(col + dc, 3))


maps = {"nose": heatmap(9, 3, 4), "left_shoulder": heatmap(9, 5, 2), "right_shoulder": heatmap(9, 5, 6),
        "left_wrist": heatmap(9, 7, 1), "right_wrist": heatmap(9, 7, 7)}
points = {name: peak(grid) for name, grid in maps.items()}
print("keypoints (row, col):", points)

gt = {name: (point[0], point[1], 2) for name, point in points.items()}
good = dict(points)
swapped = {**points, "left_wrist": points["right_wrist"], "right_wrist": points["left_wrist"]}
sloppy = {**points, "nose": (points["nose"][0] + 1, points["nose"][1])}


def oks(pred, truth, scale):
    visible = [name for name, (_, _, flag) in truth.items() if flag]
    total = 0.0
    for name in visible:
        distance2 = (pred[name][0] - truth[name][0]) ** 2 + (pred[name][1] - truth[name][1]) ** 2
        total += math.exp(-distance2 / (2 * scale ** 2 * SIGMAS[name] ** 2))
    return total / len(visible)


print("OKS good   :", round(oks(good, gt, 20), 4))
print("OKS nose +1:", round(oks(sloppy, gt, 20), 4))
print("OKS swapped:", round(oks(swapped, gt, 20), 4))


def group(noses, shoulders, max_distance):
    pairs, unmatched = [], []
    for nose in noses:
        if shoulders:
            shoulder = min(shoulders, key=lambda point: math.dist(nose, point))
            if math.dist(nose, shoulder) <= max_distance:
                pairs.append((nose, shoulder))
                shoulders.remove(shoulder)
                continue
        unmatched.append(nose)
    return pairs, unmatched


pairs, unmatched = group([(2, 2), (8, 8)], [(3, 3), (2, 9)], max_distance=2)
print("grouped pairs:", pairs, "unmatched:", unmatched)''',
        "line_notes": [
            "heatmap writes a 0.9 peak with asymmetric neighbours, so argmax alone would only give integer coordinates.",
            "offset fits a parabola through prev/center/next and returns the vertex; it is valid only when both neighbours are inside the map.",
            "peak returns (row, col) while most APIs speak (x, y) - swapping them is a classic bug.",
            "OKS divides squared distance by 2 s^2 k^2: larger people (s) tolerate more pixels, stricter keypoints (small k) tolerate fewer.",
            "exp maps the score into 0..1 and the average uses visible keypoints only - never punish unlabelled ones.",
            "The swapped wrists still average 0.6 because three keypoints are perfect: never read OKS alone.",
            "group is greedy nearest matching with a threshold: an unmatched nose is better than a wrong pair.",
        ],
        "expected_output": """keypoints (row, col): {'nose': (2.944, 3.95), 'left_shoulder': (4.944, 1.95), 'right_shoulder': (4.944, 5.95), 'left_wrist': (6.944, 0.95), 'right_wrist': (6.944, 6.95)}
OKS good   : 1.0
OKS nose +1: 0.8315
OKS swapped: 0.6
grouped pairs: [((2, 2), (3, 3))] unmatched: [(8, 8)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A pose model reports a high OKS on the benchmark, but the exercise demo tells a user "
            "their left knee is the problem. Diagnose by visualising the heatmaps and the decoded "
            "keypoints, and check the coordinate convention first: (row, col) versus (x, y), and "
            "whether the crop offset was added back. Then check left/right: flip augmentation must "
            "swap left and right labels, or the model learns inverted anatomy; symmetric poses hide "
            "it in the aggregate OKS but break the joint-angle rules. Check which scale was used "
            "when comparing models (bbox area versus person height), and check threshold "
            "sensitivity - low-confidence points hallucinated at the frame edges. Fix the "
            "convention, the flip labels and the confidence filter, then evaluate per keypoint "
            "instead of trusting the mean."
        ),
        "followups": [
            {
                "q": "Top-down or bottom-up - how do you choose?",
                "a": "By crowd density and latency target. Top-down is usually more accurate per person but its cost grows with the number of people, and a missed detection loses that person entirely. Bottom-up is a single pass with stable cost, but grouping is hard in dense crowds. For one person in frame, top-down is simpler and better; for many, bottom-up or a tracked hybrid wins.",
            },
            {
                "q": "Why heatmaps instead of regressing the coordinates directly?",
                "a": "Heatmaps keep spatial locality and turn the task into dense classification, which handles occlusion and multimodal uncertainty far better: a keypoint can have two plausible modes without averaging them into a wrong midpoint. Direct regression is compact but brittle. The cost is quantisation and a decoder - argmax plus refinement.",
            },
            {
                "q": "How does OKS differ from PCK?",
                "a": "PCK is a hard threshold on distance normalised by a reference length, so it depends on both the threshold and the reference. OKS is a soft exponential per keypoint with COCO's per-keypoint sigmas, averaged over visible points, and AP integrates over thresholds. OKS is the COCO standard; PCK appears in older work and is easier to game with a lenient threshold.",
            },
            {
                "q": "Why can a left/right swap still score 0.6?",
                "a": "Because OKS is an average: only the swapped keypoints are penalised and the other three stay perfect. Left/right appearance is nearly symmetric, so the model can confuse them while the mean stays respectable. For form feedback or medical use, evaluate and display left and right separately - the average is not a safety guarantee.",
            },
            {
                "q": "How do you handle occlusion and low confidence?",
                "a": "Return visibility and confidence flags, track keypoints over time instead of trusting one frame, train with occlusion augmentation, and evaluate only on visible ground-truth points. Never hallucinate a joint from a weak peak: refuse or mark unknown, because a confident wrong keypoint is worse than a missing one for a downstream angle rule.",
            },
        ],
        "spoken_answer": (
            "Pose estimation finds anatomical keypoints and groups them into people. Top-down detects "
            "people first and runs a keypoint model per crop - accurate, but cost scales with the "
            "crowd; bottom-up finds all keypoints in one pass and groups them, which is faster in "
            "crowds but harder in occlusion. Models output heatmaps, decoded with argmax plus a "
            "sub-pixel offset, because resolution quantises the answer. Evaluation uses OKS: a soft, "
            "per-keypoint tolerance based on person scale and keypoint sigma, averaged over visible "
            "points. That averaging is exactly what I would interrogate - my demo shows a one-pixel "
            "nose error drops the score to 0.83, a swapped pair of wrists still scores 0.6. For an "
            "exercise app I would evaluate per keypoint and per side, check the (row, col) versus "
            "(x, y) convention, and never hallucinate an occluded joint."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py implements cv-pose with NumPy heatmaps, np.unravel_index(heatmap.argmax(), ...) and a bone length. Why is plain argmax enough there but not in production?",
                "a": "Because the lesson's heatmaps are tiny and hand-built with integer peaks, so argmax is exactly the answer. A real heatmap is strided - a 64x64 map over a 256 px crop is 4 px per cell - so argmax alone quantises every keypoint to 4 px; sub-pixel refinement or an offset head is needed for small parts like the nose. The lesson teaches the heatmap-to-keypoint mechanism, not production accuracy.",
            },
            {
                "q": "app/coach/skills.py maps computer_vision keywords to a list that includes 'pose'. Why does that matter?",
                "a": "Because a job description mentioning pose should resolve to the computer_vision track and then to the cv-pose topic; the keyword table is the bridge between free-text requirements and the curriculum. Without it the user would be told the skill is uncovered although the lesson exists.",
            },
            {
                "q": "app/coach/content/deep_part_n.py explains convolution and the receptive field. How does that bound what a keypoint head can know?",
                "a": "Each output cell sees only its receptive field, so a keypoint can use context from a limited neighbourhood - enough for a wrist, harder for a hip when the torso is occluded. Stacking layers or using dilated convolutions widens the field; that is why keypoint heads run at several scales.",
            },
            {
                "q": "app/coach/content/coding.py includes a dl-max-pool exercise. Where does pooling appear in a pose pipeline?",
                "a": "The backbone pools to build a feature pyramid and the decoder upsamples back to heatmap resolution. Pooling halves resolution, so information discarded in the encoder cannot be recovered exactly - the same precision trade-off as decoding a low-resolution heatmap.",
            },
            {
                "q": "app/coach/content/extended.py defines cv-pose with the misconception 'Pose is solved for all body types'. What in the lesson's numbers supports the caution?",
                "a": "The OKS average: a swapped left/right pair still scores 0.6 because the mean hides it, and the per-keypoint sigmas make small parts far less forgiving than large ones. A single benchmark mean is not evidence that every body type, pose and occlusion is handled - per-keypoint and per-group evaluation is.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then raise the person scale from 20 to 40 and explain why every "
            "OKS rises; drop the nose sigma to 0.01 and explain the fall. Finally make a prediction "
            "that groups the second nose correctly and see what threshold it needs."
        ),
        "common_errors": [
            "Swapping (x, y) with (row, col).",
            "Averaging OKS over unlabelled keypoints.",
            "Forgetting to swap left/right labels on flip augmentation.",
            "Comparing OKS across datasets that use different sigmas or scales.",
            "Trusting a mean OKS for form feedback where left/right matters.",
            "Reading integer heatmap coordinates as pixel-accurate.",
        ],
        "modifications": [
            "Change the scale to 40 and to 10; explain the difference with the 2 s^2 k^2 term.",
            "Add an ankle keypoint with a small sigma and see how it dominates the mean.",
            "Mark one keypoint invisible in the ground truth and confirm it is excluded.",
            "Replace the greedy grouping with an optimal assignment for two noses and two shoulders.",
        ],
        "challenge": (
            "Build a per-keypoint error report over several synthetic poses, then find a prediction "
            "that maximises the mean OKS while minimising the worst-keypoint OKS - and explain why "
            "the two objectives disagree."
        ),
        "interview": [
            {"q": "Compare top-down and bottom-up pose estimation.", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
            {"q": "What does OKS measure and how can it mislead?", "company": "Samsung", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug a left/right swap in a pose model?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
        ],
    },
    "bc-security": {
        "depth": "full",
        "intro": (
            "In one sentence: a smart contract is a program that holds money, so every bug is "
            "financial and often irreversible - reentrancy, access control and manipulable oracles "
            "are the classics. This topic covers the mechanism, the defence-in-depth trade-offs, "
            "working code that drains a toy bank, a 'the balance check was there and it was still "
            "drained' debugging case and the follow-ups."
        ),
        "what": (
            "A smart contract is code deployed to a blockchain, executed by every node, with state "
            "and value that cannot be quietly edited afterwards. Security is therefore adversarial "
            "engineering: an attacker can call public functions in any order, re-enter through "
            "external calls, read and manipulate on-chain prices, and front-run transactions. The "
            "standard defences are checks-effects-interactions, reentrancy guards, least-privilege "
            "access control, manipulation-resistant oracles, and testing with adversarial callers."
        ),
        "why": (
            "Because the cost of a bug is the contract's whole balance and there is no ops team to "
            "roll back a transaction. The EVM executes exactly what you wrote - including the "
            "external call that hands control to an attacker before you update the balance - and "
            "upgrades are themselves a risk. Most famous incidents are not exotic cryptography: "
            "they are ordinary application bugs (reentrancy in The DAO, access control, oracle "
            "manipulation) repeated in Solidity."
        ),
        "where": [
            "DeFi lending and automated market makers",
            "NFT marketplaces",
            "Token vesting and wallets",
            "Cross-chain bridges",
            "Governance contracts",
            "Any contract with an admin key",
        ],
        "how": [
            "Model the value flow: who can call what, which state changes, and where external calls happen.",
            "Check inputs and permissions (msg.sender, roles) before any state change.",
            "Apply effects to your own state before interacting with another contract.",
            "Add a reentrancy guard around the external call as defence in depth.",
            "Treat external data - prices, return values - as untrusted: check return values and use a robust oracle.",
            "Prefer pull payments (users withdraw) over pushing value to arbitrary recipients.",
            "Test with a malicious caller contract, fuzz invariants, and get an audit.",
            "Limit the blast radius: caps, pause, staged rollout, least-privilege admin keys.",
        ],
        "tradeoffs": [
            "Checks-effects-interactions is the structural fix but can be awkward when you must read state after a call; a guard is cheap but only covers same-contract re-entry.",
            "Pull payments are safer but shift gas and UX to the user.",
            "Oracles: spot price is fresh and manipulable; a TWAP is robust but laggy; a Chainlink feed adds an external trust assumption and needs staleness checks.",
            "Audits find classes of bugs but cannot prove absence; formal verification proves properties, but only the ones you specify.",
            "Upgradeability allows fixes but makes the admin key a single point of failure; immutability removes that risk but makes bugs permanent.",
            "More tests cost time; no tests cost the contract.",
        ],
        "architecture": [
            "attacker contract -> external call -> victim contract",
            "victim: checks -> effects -> interactions (safe order)",
            "guard: lock held around the external call",
            "oracle: price source -> consumer (spot vs TWAP vs feed)",
            "access: owner/roles -> privileged functions",
            "assurance: unit + adversarial + fuzz tests -> audit -> monitoring",
        ],
        "worked_example": (
            "The attacker starts with 10 and the bank's reserve is 25. The vulnerable path sends "
            "10, then 10, then 5 - the reserve is empty - while the ledger subtracts the same "
            "amounts and ends at -15: the attacker received 25 for a 10 deposit. The safe path "
            "subtracts first, so the re-entrant call sees zero and pays 10 once. The guarded path "
            "sets a lock, pays 10 and blocks the second entry. Separately, the AMM price falls from "
            "1000 to 250 after one 100 ETH sale, so 10 ETH of collateral is worth 2500 instead of "
            "10000 while the debt is unchanged - a spot oracle turns one trade into a 75% haircut."
        ),
        "skeleton": '''class Bank:
    def __init__(self, guarded=False):
        self.balance = {"attacker": 10}
        self.reserve = 25
        ...

    def withdraw(self):
        # TODO: version 1 - send before updating the balance
        # TODO: version 2 - update before sending
        # TODO: version 3 - a reentrancy guard around the send
        ...

# TODO: show the drained reserve and the negative attacker balance
# TODO: price collateral from an AMM spot price, then move the price with one swap
''',
        "implementation": '''class Bank:
    def __init__(self, mode="vulnerable"):
        self.mode = mode
        self.balance = {"attacker": 10}
        self.reserve = 25
        self.locked = False
        self.paid = 0

    def withdraw(self, depth=0):
        if self.mode == "guarded" and self.locked:
            print("  " * depth + "re-entry blocked by guard")
            return
        amount = min(self.balance["attacker"], self.reserve)
        if amount <= 0:
            return
        if self.mode == "safe":
            self.balance["attacker"] -= amount      # effects before interaction
            self.reserve -= amount
            self.paid += amount
            return
        if self.mode == "guarded":
            self.locked = True
        self.reserve -= amount                    # interaction: send money first
        self.paid += amount
        print("  " * depth + f"sent {amount}, reserve now {self.reserve}")
        if self.reserve > 0:
            self.withdraw(depth + 1)               # attacker re-enters
        self.balance["attacker"] -= amount        # effect after interaction
        if self.mode == "guarded":
            self.locked = False


for mode in ("vulnerable", "safe", "guarded"):
    print("---", mode, "---")
    bank = Bank(mode)
    bank.withdraw()
    print("paid:", bank.paid, "| attacker balance:", bank.balance["attacker"], "| reserve:", bank.reserve)


class AMM:
    def __init__(self):
        self.eth, self.usd = 100, 100_000

    def price(self):
        return self.usd // self.eth

    def swap_eth_for_usd(self, eth_in):
        constant = self.eth * self.usd
        self.eth += eth_in
        self.usd = constant // self.eth


class Lending:
    def __init__(self, amm):
        self.amm = amm

    def collateral_value(self, eth):
        return eth * self.amm.price()


print("--- oracle ---")
amm = AMM()
lending = Lending(amm)
print("spot price:", amm.price(), "| 10 ETH collateral worth:", lending.collateral_value(10))
amm.swap_eth_for_usd(100)
print("spot price:", amm.price(), "| 10 ETH collateral worth:", lending.collateral_value(10))

print("--- access control ---")
vault = {"owner": "deployer", "funds": 500}


def set_owner(caller, new_owner, checked):
    if checked and caller != vault["owner"]:
        return "revert: caller is not the owner"
    vault["owner"] = new_owner
    return "owner is now " + vault["owner"]


print(set_owner("attacker", "attacker", checked=False))
vault["owner"] = "deployer"
print(set_owner("attacker", "attacker", checked=True))''',
        "line_notes": [
            "withdraw reads the balance, sends value, then writes the balance: interaction before effect, the bug in one sentence.",
            "The recursive call re-runs the whole function while the first call's state update is still pending.",
            "reserve is the contract's money and balance is its ledger; they diverge at the end (-15).",
            "safe subtracts before sending, so the re-entrant call sees zero and stops.",
            "guarded sets a lock around the call: a second entry returns instead of paying twice. It is a patch; CEI is the design fix.",
            "The AMM price is usd/eth from reserves, so one big swap moves it: a spot oracle is manipulable by design.",
            "set_owner without a check lets any caller take the vault; the checked version reverts.",
        ],
        "expected_output": """--- vulnerable ---
sent 10, reserve now 15
  sent 10, reserve now 5
    sent 5, reserve now 0
paid: 25 | attacker balance: -15 | reserve: 0
--- safe ---
paid: 10 | attacker balance: 0 | reserve: 15
--- guarded ---
sent 10, reserve now 15
  re-entry blocked by guard
paid: 10 | attacker balance: 0 | reserve: 15
--- oracle ---
spot price: 1000 | 10 ETH collateral worth: 10000
spot price: 250 | 10 ETH collateral worth: 2500
--- access control ---
owner is now attacker
revert: caller is not the owner""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A lending contract is drained even though withdraw() checks the caller's balance. "
            "Diagnose by tracing the external call: find every call{value:}, transfer or low-level "
            "call to a user address, and check which state is written after it. Write a malicious "
            "caller contract in a test that re-enters withdraw from receive(), and watch the "
            "balance mapping in the trace - do not try to reproduce it by hand. Then check the "
            "oracle path: was the collateral price read from a spot AMM in the same transaction? "
            "Fix reentrancy with CEI plus a guard, and the oracle with a TWAP or a feed with "
            "staleness checks, then re-run the same attacker. Limit the blast radius while you "
            "investigate: pause, caps, and no upgrade without a timelock."
        ),
        "followups": [
            {
                "q": "What exactly makes reentrancy possible here?",
                "a": "An external call before the state update: control passes to attacker code while the first invocation is still mid-write. The attacker calls back, the balance has not been reduced yet, and the function pays again. Checks-effects-interactions, a reentrancy guard or pull payments fix the structure; a gas limit is not a fix.",
            },
            {
                "q": "Is checks-effects-interactions always enough?",
                "a": "No. Cross-contract and cross-function reentrancy can hit state you did not think of, and read-only reentrancy lets another protocol read an inconsistent view during your external call. Keep the guard for defence in depth, keep functions small, and audit the whole call graph, not just one function.",
            },
            {
                "q": "How do you design a manipulation-resistant oracle?",
                "a": "Never use a spot reserve price for collateral. Use a time-weighted average over a window, several independent sources with a median, or a Chainlink feed with staleness and deviation checks; add circuit breakers for extreme moves. Every oracle is a trust and latency decision - the point is to make one trade unable to move the price that values collateral.",
            },
            {
                "q": "tx.origin or msg.sender for access control?",
                "a": "msg.sender. tx.origin is the EOA that started the transaction and can be phished through an intermediate contract, while msg.sender is the immediate caller - a role contract or a multisig can then be the owner. Never authorise with tx.origin.",
            },
            {
                "q": "Where does an audit fit?",
                "a": "As one layer of assurance, not proof. Combine it with unit and adversarial tests, fuzzing and invariant tests, formal verification of the core invariants, a bug bounty, least-privilege admin keys, pause and caps, and a staged rollout. Audits find classes of bugs; they do not prove absence, and most drained contracts had one.",
            },
        ],
        "spoken_answer": (
            "A smart contract is money plus code plus an adversary who can call it however they like, "
            "so I design around checks-effects-interactions: permission and input checks first, "
            "my own state updates second, external calls last. Reentrancy is the canonical bug - the "
            "external call hands control to the attacker before the balance is written, so they "
            "call back and withdraw twice; my demo drains a 25 reserve from a 10 deposit and leaves "
            "the ledger at -15. A guard is defence in depth, not a substitute for the right order. "
            "Beyond reentrancy: least-privilege access control, never tx.origin, manipulation-resistant "
            "oracles instead of spot prices - one AMM trade moved my collateral from 10000 to 2500 - "
            "pull payments, checked external calls, caps and pause. And assurance is layered: "
            "adversarial tests, fuzzing, audits, monitoring. An audit is not a proof."
        ),
        "project_drill": [
            {
                "q": "app/apply/policy.py decides whether the agent may submit, defaults to manual_only, and requires every condition before automated submission. How is that the same discipline as checks-effects-interactions?",
                "a": "Because the submission is the irreversible external interaction, and policy is the check that must run before it. The module's docstring lists all the preconditions - domain policy, live mode, allow-list, score, eligibility, truthful answers - so the state is verified before value leaves. It fails closed by default, which is the on-chain equivalent of reverting instead of paying.",
            },
            {
                "q": "app/apply/runner.py records proposed_answer and confirmation references instead of submitting silently. Why is that a security property?",
                "a": "It is a human approval gate before an irreversible action: the agent may prepare, but a confirmed decision is required. On-chain that is the difference between a claimable pull payment and an automatic push to an arbitrary address - the recipient cannot force the state change. It also leaves an audit trail of what was proposed.",
            },
            {
                "q": "docs/SECURITY.md says the project is built to fail closed and needs two keys plus an allow-list for live submission. How does that map to smart-contract defence in depth?",
                "a": "It is the same layered posture: no single mistake should spend the account. A guard (manual_only), an allow-list (authorised domains), caps (score threshold), evidence (a submitted status requires proof), and separation of keys all limit the blast radius - exactly like a reentrancy guard plus CEI plus caps plus an oracle check in a contract.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py already ships a bc-security Bank demo comparing vulnerable and safe withdrawal. What does this lesson add over it?",
                "a": "The shipped demo shows the ordering fix. This lesson adds the guarded variant - the patch that is not a redesign - and the oracle-manipulation and access-control demos, because reentrancy is only one of the classic failure classes. It also evaluates the vulnerable path numerically: the reserve is drained and the ledger goes negative.",
            },
            {
                "q": "app/coach/models.py maps the blockchain track to a display label. Why does a job-agent repo carry a blockchain track at all?",
                "a": "Because the coach prepares for the user's target roles, and the curriculum is broader than this one application: the same repo holds deep topics for game dev and embedded as content. The track exists in the taxonomy so a job description mentioning Solidity resolves to lessons; the agent itself does not use blockchain.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the guard from the guarded bank and confirm it behaves "
            "like the vulnerable one; finally change the oracle to a two-trade average and show that "
            "the same manipulation moves the price much less."
        ),
        "common_errors": [
            "Updating state after an external call.",
            "Using tx.origin for authorisation.",
            "Trusting a spot price as an oracle.",
            "Ignoring the return value of a low-level call.",
            "Assuming an audit means safe.",
            "Unbounded loops over user-controlled arrays (denial of service).",
        ],
        "modifications": [
            "Remove the reentrancy guard and compare the guarded and vulnerable traces.",
            "Replace the spot oracle with the average of the last two prices and re-run the swap.",
            "Add a withdraw cap per transaction and see how it bounds the drain.",
            "Make the safe version read the balance after the send and explain why it is still unsafe.",
        ],
        "challenge": (
            "Write a property-based test for the bank: the reserve plus the sum of balances must be "
            "constant over any sequence of withdrawals and deposits. Then break it with the "
            "vulnerable version and fix it with CEI."
        ),
        "interview": [
            {"q": "Explain reentrancy and how you would prevent it.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you secure a price oracle in a lending protocol?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What would you check before shipping a smart contract?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "gd-physics": {
        "depth": "full",
        "intro": (
            "In one sentence: collision is a funnel - a cheap broad phase rejects most pairs, an "
            "exact narrow phase tests the survivors, and continuous detection catches what a fast "
            "object would tunnel through between frames. This topic covers the mechanism, the "
            "trade-offs, working code, a 'falls through the floor only at low FPS' debugging case "
            "and the follow-ups."
        ),
        "what": (
            "Collision detection answers two questions: do these shapes overlap, and when did they "
            "first overlap? Broad phase uses cheap conservative bounds - AABBs, sweep-and-prune, a "
            "spatial hash - to produce candidate pairs. Narrow phase runs exact geometry on those "
            "candidates: AABB, circle, OBB with SAT, or GJK/EPA. Resolution then pushes bodies apart "
            "and applies impulses. Continuous collision detection (CCD) handles fast motion by "
            "testing the swept path or substepping, so a bullet cannot pass through a thin wall "
            "between two frames."
        ),
        "why": (
            "Because all-pairs testing is O(n^2), and a fast object can miss a thin collider "
            "entirely between samples - both are bugs that appear only at scale or at low frame "
            "rates. The broad/narrow split is the same idea as a BVH in ray tracing: reject cheaply, "
            "then be exact. Fixed timesteps and stable ordering make the result reproducible, which "
            "is what lets you debug a physics bug instead of guessing."
        ),
        "where": [
            "Platformers: player versus tiles and slopes",
            "Bullets and projectiles that need CCD",
            "A spatial hash for hundreds of enemies",
            "Ragdolls and joint constraints",
            "Vehicle collision",
            "Picking and selection in an editor",
        ],
        "how": [
            "Collect bodies with AABBs and velocities.",
            "Broad phase: sort interval endpoints (sweep and prune) or bucket into a grid; emit candidate pairs.",
            "Narrow phase: exact test per pair; compute contact normal and penetration.",
            "Resolve: positional correction plus impulse; iterate for stacks and resting contacts.",
            "Step at a fixed dt; integrate velocity, then position.",
            "Detect tunneling: when displacement exceeds the thinnest obstacle, use CCD or substeps.",
            "Sleep resting bodies; filter by layers and masks.",
            "Measure candidate counts and timings before optimising anything.",
        ],
        "tradeoffs": [
            "Broad-phase structures: sweep and prune is simple and good for a sorted axis; a spatial hash suits a uniform spread; a BVH suits static and heterogeneous scenes.",
            "AABB is cheap but conservative for rotated shapes and produces false positives; OBB is exact but costlier.",
            "CCD prevents tunneling but costs extra tests and needs a careful time-of-impact response; substepping is simpler but more expensive.",
            "Fixed step is deterministic and stable but can lag real time; variable step follows time but changes results.",
            "More solver iterations give stable stacks at more CPU.",
            "Sleeping bodies save work but can miss a wake-up.",
            "Simple shapes are fast but approximate; mesh colliders are exact but expensive.",
        ],
        "architecture": [
            "input velocity -> integrate -> positions",
            "broad phase -> candidate pairs",
            "narrow phase -> contacts (normal, penetration)",
            "solver -> impulses and positional correction",
            "render -> interpolate between fixed states",
        ],
        "worked_example": (
            "With four bodies, brute force tests six pairs. The broad phase emits three candidates "
            "because the x intervals of player, wall and cloud overlap, and the narrow phase keeps "
            "only player-wall because the cloud is 50 units away in y: conservative filtering, then "
            "exact tests. The bullet moves 120 px per frame past a 10 px wall at x = 50, so the "
            "positions 0, 120 and 240 all miss it. The swept box 0..122 does overlap, and the time "
            "of impact is (50 - (0 + 2)) / 120 = 0.4, for an impact at x = 48. Discrete detection is "
            "only correct while the per-step displacement is smaller than the thinnest obstacle."
        ),
        "skeleton": '''def overlap(a, b):
    # TODO: exact AABB test
    ...

def broad_phase(bodies):
    # TODO: sweep x-interval endpoints and collect candidate pairs
    ...

bullet = {"x": 0, "y": 5, "w": 2, "h": 2, "vx": 120}
wall = {"x": 50, "y": 0, "w": 10, "h": 20}
# TODO: show that every discrete frame misses the wall
# TODO: compute the swept time of impact
''',
        "implementation": '''def overlap(a, b):
    return (a["x"] < b["x"] + b["w"] and a["x"] + a["w"] > b["x"] and
            a["y"] < b["y"] + b["h"] and a["y"] + a["h"] > b["y"])


def broad_phase(bodies):
    events = []
    for i, body in enumerate(bodies):
        events.append((body["x"], 0, i))
        events.append((body["x"] + body["w"], 1, i))
    events.sort()
    active, candidates = set(), set()
    for _, kind, i in events:
        if kind == 0:
            for j in active:
                candidates.add((min(i, j), max(i, j)))
            active.add(i)
        else:
            active.remove(i)
    return sorted(candidates)


def narrow_phase(bodies, pairs):
    return [(i, j) for i, j in pairs if overlap(bodies[i], bodies[j])]


bodies = [
    {"name": "player", "x": 0, "y": 0, "w": 10, "h": 10},
    {"name": "wall", "x": 8, "y": 0, "w": 10, "h": 10},
    {"name": "cloud", "x": 9, "y": 50, "w": 10, "h": 10},
    {"name": "coin", "x": 30, "y": 2, "w": 5, "h": 5},
]
pairs = broad_phase(bodies)
hits = narrow_phase(bodies, pairs)
print("brute-force checks:", len(bodies) * (len(bodies) - 1) // 2)
print("broad-phase candidates:", len(pairs))
print("narrow-phase hits:", [(bodies[i]["name"], bodies[j]["name"]) for i, j in hits])

bullet = {"x": 0, "y": 5, "w": 2, "h": 2, "vx": 120}
wall = {"x": 50, "y": 0, "w": 10, "h": 20}
positions = [bullet["x"] + bullet["vx"] * frame for frame in range(3)]
print("discrete positions:", positions)
print("discrete hits:", [overlap({**bullet, "x": x}, wall) for x in positions])


def swept_hit(bullet, wall):
    start, end = bullet["x"], bullet["x"] + bullet["vx"]
    swept = {**bullet, "x": min(start, end), "w": bullet["w"] + abs(end - start)}
    if not overlap(swept, wall):
        return None
    if bullet["vx"] > 0:
        time = (wall["x"] - (start + bullet["w"])) / bullet["vx"]
    else:
        time = (wall["x"] + wall["w"] - start) / bullet["vx"]
    return round(time, 3), round(start + bullet["vx"] * time, 3)


print("swept hit (t, x):", swept_hit(bullet, wall))''',
        "line_notes": [
            "overlap is the AABB test with strict inequalities: touching edges do not count as a hit.",
            "broad_phase turns x-interval overlaps into candidate pairs by sorting endpoint events; the active set holds boxes currently open.",
            "Sweep and prune is conservative: three candidates for one real hit - cheap filtering, exact test later.",
            "narrow_phase runs the exact test only on candidates; brute force would test all six pairs.",
            "The bullet moves 120 px per frame past a 10 px wall: every discrete sample misses it.",
            "swept_hit expands the box over the whole motion and computes the first time of impact; t = 0.4 is where the bullet's right edge meets the wall.",
        ],
        "expected_output": """brute-force checks: 6
broad-phase candidates: 3
narrow-phase hits: [('player', 'wall')]
discrete positions: [0, 120, 240]
discrete hits: [False, False, False]
swept hit (t, x): (0.4, 48.0)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The player falls through the floor at low FPS but not at high FPS. Diagnose by logging "
            "the per-frame displacement against the floor thickness - this is tunneling, not a "
            "wrong overlap test. Check whether the fixed step is used and whether dt is clamped, "
            "and whether the player's origin is at the feet or the centre. Fix with swept "
            "collision or substeps smaller than half the thinnest collider, and clamp velocity. "
            "Also check the resolution order: resolving x then y can push a body into a corner. Do "
            "not just make the floor thicker - that hides the bug until a faster object appears."
        ),
        "followups": [
            {
                "q": "Why two phases?",
                "a": "Because O(n^2) pair tests dominate. The broad phase rejects most pairs cheaply with sorted intervals or a grid, and the narrow phase does exact geometry on the few survivors. The same split appears in ray tracing with a BVH: cheap conservative rejection, then exact intersection.",
            },
            {
                "q": "When is an AABB not enough?",
                "a": "For rotated boxes, slopes and round shapes. An AABB around a rotated sprite is conservative, so it reports overlaps that are not there - fine for broad phase, wrong for response. Use OBB with SAT, circles or capsules in the narrow phase while keeping AABB for the broad phase.",
            },
            {
                "q": "How does CCD work and what does it cost?",
                "a": "Swept shapes test the whole motion for a first time of impact, or substeps split the motion into safe increments. It prevents tunneling at the cost of extra tests and a more careful response - you must resolve at the time of impact, not at the end of the frame. Speculative contacts are a middle ground that keeps the solver continuous.",
            },
            {
                "q": "Why a fixed timestep for physics?",
                "a": "Because the solver's behaviour depends on dt: penetration depth, impulse magnitudes and stack stability all change with the step, so variable dt makes results irreproducible and stacks jitter. Fixed steps give determinism and stable tuning; rendering interpolates between the last two states for smoothness.",
            },
            {
                "q": "How would you scale this to 10,000 bodies?",
                "a": "First measure: candidate count from the broad phase, then narrow-phase time. Use a spatial hash or sweep and prune, layer masks to skip irrelevant pairs, sleeping for resting bodies, and update only moving bodies. If that is not enough, consider a GPU broad phase - but the algorithm constants come before the hardware.",
            },
        ],
        "spoken_answer": (
            "Collision runs in two phases: a broad phase that cheaply rejects most pairs using AABBs "
            "or a spatial structure, and a narrow phase that does exact geometry on the survivors. "
            "Then a solver pushes bodies apart and applies impulses. The two bugs I always look for "
            "are scale - all-pairs is O(n^2) - and tunneling: a bullet moving 120 pixels per frame "
            "passes straight through a 10-pixel wall, so discrete testing says no hit at every "
            "sample. The fix is continuous collision detection or substepping smaller than the "
            "thinnest collider, plus a fixed timestep so the result is reproducible. For scaling I "
            "would measure candidate counts first, then add a spatial hash, sleeping and layer masks. "
            "On this repo's gd-physics exercise the AABB overlap is the narrow phase; the lesson adds "
            "the broad phase and the swept test it lacks."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py implements gd-physics with an overlap() AABB test and snaps the player back when it hits the wall. What would happen with vx = 120?",
                "a": "The player would tunnel: each frame moves 120 px, so the sampled position can jump from before the wall to after it, and overlap() is never true. That is exactly the discrete-versus-swept gap in this lesson. The exercise is correct for slow movement, which is why the debugging case is about speed and timestep, not about the AABB formula.",
            },
            {
                "q": "app/coach/content/deep_part_z.py's gd-loop lesson explains the accumulator and the spiral of death. Why does collision depend on that?",
                "a": "Because the solver is only stable and reproducible for a bounded dt. A lag spike integrated as one huge step produces deep penetration - or tunneling - and the resolution impulses explode. The fixed step plus a max-steps cap is the precondition for the physics pipeline being debuggable.",
            },
            {
                "q": "app/coach/content/mentor_code_ui.py's gd-optimization lesson pools short-lived objects. How does that connect to collision?",
                "a": "Collision generates many short-lived pairs, contacts and vectors per frame. Allocating them fresh every tick causes garbage-collection spikes that show up as frame-time jitter - which looks like a physics bug but is a memory bug. Pooling the objects keeps the frame budget predictable.",
            },
            {
                "q": "app/coach/content/extended.py defines gd-physics with the misconception 'Checking every pair is fine for large scenes'. How does the lesson answer it with numbers?",
                "a": "Four bodies already need six brute-force tests; the broad phase returns three candidates and the narrow phase one hit. The gap grows quadratically while the broad phase stays near-linear in events, so the misconception is disproved by counting, not by assertion.",
            },
            {
                "q": "tests/test_coach_labs.py asserts that every deep blueprint has exactly five follow-ups and non-empty project drills. Why does that matter for this file?",
                "a": "Because these lessons are data: a missing key or a sixth follow-up breaks the mentor page silently. The test is the contract that this batch has to satisfy before it merges, so content edits get the same verification as code edits.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move the wall to x = 121 and explain why the discrete test "
            "suddenly hits; set vx = 6 and compare discrete and swept results. Finally add a second "
            "wall and a y-velocity to see why sweeping one axis is not enough."
        ),
        "common_errors": [
            "Testing every pair on large scenes.",
            "Assuming an AABB is exact for rotated shapes.",
            "Using a variable dt in the solver.",
            "Resolving penetration on one axis without checking the other.",
            "Ignoring resting contacts and getting jitter.",
            "Making the wall thicker instead of adding CCD.",
        ],
        "modifications": [
            "Set vx = 6 and compare discrete with swept detection.",
            "Add a vertical velocity and extend swept_hit to both axes.",
            "Replace the AABB narrow phase with circles and compare the candidate counts.",
            "Add a spatial hash broad phase and measure candidates on a 10x10 grid.",
        ],
        "challenge": (
            "Implement substepping CCD and compare its cost and accuracy with the swept-AABB "
            "version on a bullet that grazes a wall corner."
        ),
        "interview": [
            {"q": "Why split collision into broad and narrow phases?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent tunneling in a fast projectile?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "The player falls through the floor only at low FPS - how do you debug it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "emb-rtos": {
        "depth": "full",
        "intro": (
            "In one sentence: an RTOS is a priority scheduler plus bounded primitives, and the hard "
            "part is not the scheduler - it is the blocking, inversion and stack budgets that decide "
            "whether a deadline is actually met. This topic covers tasks, queues and mutexes, "
            "priority inheritance, working code that delays a high-priority task from t4 to t8, a "
            "'UI glitches when the logger writes' debugging case and the follow-ups."
        ),
        "what": (
            "A real-time operating system schedules tasks by priority with preemption. It provides "
            "tasks (threads with priorities and stacks), queues (producer/consumer with blocking), "
            "semaphores (signalling), mutexes (ownership plus optional priority inheritance), timers "
            "and ISR integration. Determinism comes from bounded primitives and priority-based "
            "preemption, not from speed: a task's worst-case latency is the sum of scheduler "
            "overhead, ISR time, blocking on shared resources and its own execution time."
        ),
        "why": (
            "Because on a single core a high-priority task still waits for whatever holds a resource "
            "it needs - and a medium-priority task can make that wait unbounded. That is priority "
            "inversion, the failure class behind the 1997 Mars Pathfinder resets on vxWorks, fixed "
            "there with priority inheritance. An RTOS does not make a system real-time "
            "automatically: you must reason about worst-case blocking, stack sizes and "
            "critical-section lengths, then measure them."
        ),
        "where": [
            "A sensor task feeding a queue that a display task consumes",
            "Motor control with a hard deadline",
            "A UI task that must not be starved by logging",
            "ISR deferral to a worker task",
            "A shared I2C or SPI bus protected by a mutex",
        ],
        "how": [
            "Assign priorities from deadlines or importance - rate-monotonic or deadline-monotonic as a starting point.",
            "Create tasks with explicit stacks and measure high-water marks.",
            "Keep ISRs short: set a flag, push to a queue, wake a task.",
            "Protect shared resources with a mutex that supports priority inheritance, not a binary semaphore.",
            "Keep critical sections short and never block while holding a lock.",
            "Size queues and define the overflow policy: block, drop oldest, drop newest, count.",
            "Measure worst-case latency, not average: context switches, blocking time, ISR duration.",
            "Use tickless idle and power modes only after the timing budget is understood.",
        ],
        "tradeoffs": [
            "Higher priority for an event task improves latency but starves background work; priority assignment is a design decision.",
            "Priority inheritance bounds inversion but adds scheduler work and only covers mutex holders.",
            "Blocking queues give back-pressure but can deadlock if consumers also produce; non-blocking queues drop data.",
            "Bigger stacks are safer but waste RAM; smaller stacks risk corruption.",
            "Preemption gives responsiveness but makes shared state hard - more preemption means more locking.",
            "Shorter critical sections improve latency but may cost throughput.",
            "Tick-based delays are simple but quantise time; hardware timers are precise but more complex.",
        ],
        "architecture": [
            "ISR -> queue/flag -> task",
            "tasks by priority -> preemptive scheduler -> CPU",
            "mutex (priority inheritance) -> shared resource",
            "queue -> producer/consumer decoupling",
            "timer/tick -> timeouts and periodic work",
            "measurement: stack high-water, worst-case latency, context switches",
        ],
        "worked_example": (
            "Both runs start identically: low takes the mutex at t0, high arrives at t1 and blocks, "
            "and mid becomes ready. Without inheritance, mid (priority 2) preempts low (1) for four "
            "ticks, so low resumes at t5, releases at t6 and high completes at t8 - high waited for "
            "a task it does not even share a resource with. With inheritance, low runs at high's "
            "priority while it holds the mutex, finishes at t2 and high completes at t4. High's "
            "blocking time is bounded by low's critical section, not by anything mid does."
        ),
        "skeleton": '''def simulate(inheritance):
    low = {"name": "low", "priority": 1, "remaining": 3}
    mid = {"name": "mid", "priority": 2, "remaining": 4}
    high = {"name": "high", "priority": 3, "remaining": 2}
    owner = "low"
    # TODO: each tick choose the runnable task with the highest effective priority
    # TODO: high is blocked while low owns the mutex
    # TODO: with inheritance, boost low to high's priority while it owns the mutex
    ...

# TODO: print both schedules and when high finishes

class Queue:
    # TODO: bounded put/get
    ...
''',
        "implementation": '''def simulate(inheritance):
    low = {"name": "low", "priority": 1, "remaining": 3}
    mid = {"name": "mid", "priority": 2, "remaining": 4}
    high = {"name": "high", "priority": 3, "remaining": 2}
    owner = "low"
    log, high_done = [], None
    for tick in range(12):
        if low["remaining"] == 0 and owner == "low":
            owner = None
        runnable = []
        if low["remaining"] > 0:
            runnable.append(low)
        if tick >= 1 and mid["remaining"] > 0:
            runnable.append(mid)
        if tick >= 1 and high["remaining"] > 0 and owner != "low":
            runnable.append(high)
        if not runnable:
            break

        def effective(task):
            if inheritance and task is low and owner == "low" and tick >= 1:
                return max(task["priority"], high["priority"])
            return task["priority"]

        chosen = max(runnable, key=lambda task: (effective(task), task["name"]))
        chosen["remaining"] -= 1
        boosted = inheritance and chosen is low and effective(low) > low["priority"]
        log.append(f"t{tick}: {chosen['name']}" + (" (inherited priority 3)" if boosted else ""))
        if chosen is low and low["remaining"] == 0:
            owner = None
            log.append(f"t{tick}: low releases the mutex")
        if chosen is high and high["remaining"] == 0:
            high_done = tick
    return log, high_done


for label, inheritance in (("without inheritance", False), ("with inheritance", True)):
    log, done = simulate(inheritance)
    print("---", label, "---")
    for line in log:
        print(line)
    print("high-priority task finished at t" + str(done))

print("--- queue ---")


class Queue:
    def __init__(self, size):
        self.items, self.size = [], size

    def put(self, item):
        if len(self.items) == self.size:
            return False
        self.items.append(item)
        return True

    def get(self):
        return self.items.pop(0) if self.items else None


queue = Queue(2)
print("sensor puts:", [queue.put(value) for value in (10, 20, 30)])
print("display gets:", [queue.get(), queue.get(), queue.get()])''',
        "line_notes": [
            "One CPU, so exactly one task runs per tick: the scheduler picks by effective priority.",
            "The mutex owner blocks high: high is not runnable while low holds it.",
            "Without inheritance mid (2) beats low (1): four ticks of mid delay high by the same amount.",
            "effective boosts low to high's priority only while it owns the mutex: that is priority inheritance.",
            "The log prints low running at 'inherited priority 3' - the boost is visible, not a different task.",
            "With inheritance high finishes at t4 instead of t8: blocking is bounded.",
            "The bounded queue returns False when full: the producer must back off or drop - that is back-pressure.",
        ],
        "expected_output": """--- without inheritance ---
t0: low
t1: mid
t2: mid
t3: mid
t4: mid
t5: low
t6: low
t6: low releases the mutex
t7: high
t8: high
high-priority task finished at t8
--- with inheritance ---
t0: low
t1: low (inherited priority 3)
t2: low (inherited priority 3)
t2: low releases the mutex
t3: high
t4: high
t5: mid
t6: mid
t7: mid
t8: mid
high-priority task finished at t4
--- queue ---
sensor puts: [True, True, False]
display gets: [10, 20, None]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The display glitches whenever the logger writes to flash, and the highest-priority UI "
            "task misses its deadline. Diagnose by logging context switches and mutex ownership: the "
            "UI is blocked on a bus mutex held by a low-priority logger task while a medium-priority "
            "worker runs. Fix with the RTOS's priority-inheritance mutex, shorten the critical "
            "section (copy to a buffer, write flash in a worker), move work onto a queue, and "
            "measure worst-case latency rather than average. Check stack high-water marks too: a "
            "glitch can be an ISR overflow, not a scheduling problem. Do not raise the UI priority as "
            "the only fix - that does not bound the inversion."
        ),
        "followups": [
            {
                "q": "What is priority inversion and how does inheritance fix it?",
                "a": "A low-priority task holds a mutex that a high-priority task needs, and a medium-priority task preempts the holder - so high waits for medium, which shares nothing with it. Inheritance temporarily raises the holder to the highest waiter's priority, so it finishes the critical section quickly. In the demo high finishes at t4 instead of t8. It bounds the inversion to the critical section; it does not remove blocking.",
            },
            {
                "q": "Does an RTOS guarantee real-time behaviour?",
                "a": "No. It provides preemption and bounded primitives, but latency depends on ISR length, critical sections, priority assignment, caches and each task's worst-case execution time. Real-time is a property you analyse and measure - the demo's t8 is what an unbounded inversion looks like even with an RTOS.",
            },
            {
                "q": "Mutex or binary semaphore?",
                "a": "A mutex has an owner, and only the owner releases it; it usually supports priority inheritance. A binary semaphore is a signal: any task or ISR can give it. Use a mutex for mutual exclusion and a semaphore for signalling or ISR-to-task wake-ups - using a semaphore as a lock loses ownership and inheritance.",
            },
            {
                "q": "Why defer ISR work to a task?",
                "a": "Because an ISR runs with interrupts masked at a priority above every task, so a long ISR adds latency to everything. The ISR should do the minimum - clear the source, push data or a flag, wake a task - and the task does the work at a normal priority. A queue is the standard handoff, and a full queue needs an explicit policy.",
            },
            {
                "q": "How do you size task stacks?",
                "a": "Fill the stack with a pattern, exercise the worst-case path including ISRs and floating point, read the high-water mark, and add a margin. Too small corrupts memory in ways that look like random logic bugs; too large wastes RAM on a microcontroller. Verify under load, not just in the happy path.",
            },
        ],
        "spoken_answer": (
            "An RTOS gives me preemptive priority scheduling and bounded primitives: tasks, queues, "
            "semaphores and mutexes. The scheduler is the easy part. The hard part is blocking: a "
            "high-priority task can be delayed by a low-priority task holding a mutex while a "
            "medium-priority task runs - priority inversion. Priority inheritance fixes it by "
            "raising the holder to the highest waiter's priority while it holds the lock. My demo "
            "makes it concrete: the high task finishes at t8 without inheritance and t4 with it. I "
            "would also keep ISRs short by deferring to queues, use mutexes rather than semaphores "
            "for ownership, size stacks from measured high-water marks, and always report "
            "worst-case latency. And I would not say an RTOS makes a system real-time - it gives "
            "you the mechanisms; you still have to analyse and measure the deadlines."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-rtos lesson builds a heapq priority schedule and a Mutex with acquire/release. What does it model, and what does it leave out?",
                "a": "It models priority ordering, ownership and a waiter list - enough to see preemption and blocking. It leaves out priority inheritance, which is the interesting failure: this lesson's simulate() runs the same scenario with and without it and shows t8 versus t4. The shipped lesson is the mechanism; this one is the failure analysis.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-interrupts lesson has the ISR set a pending flag and the main loop service it by priority. How does that relate to an RTOS queue?",
                "a": "It is the same deferred-work pattern in miniature: the ISR does almost nothing and the work happens in a schedulable context. An RTOS queue adds blocking, priority-based wake-up and thread safety, but the design principle - keep the ISR short - is identical.",
            },
            {
                "q": "app/pipeline.py calls run_matching with commit_every=100. How is that an RTOS-style resource trade-off?",
                "a": "SQLite allows one writer, so its write lock behaves like a mutex. Committing every job would hold the lock briefly but pay transaction overhead; committing once at the end holds it for the whole run and starves other writers such as the dashboard. Committing every 100 balances throughput against blocking - exactly the critical-section length trade-off you reason about in an RTOS.",
            },
            {
                "q": "app/coach/schedule.py keeps the daily plan between 120 and 300 minutes. Is that a real-time deadline?",
                "a": "No - it is a budget, not a deadline. An RTOS deadline is a correctness property: missing it means wrong output or unsafe hardware. A study plan is soft: overrunning costs time, not correctness. The useful transfer is the habit of budgeting total time explicitly rather than discovering the overrun later.",
            },
            {
                "q": "app/coach/content/extended.py defines emb-rtos with the misconception 'An RTOS makes everything real-time automatically'. What in the demo disproves it?",
                "a": "The without-inheritance schedule: a real RTOS with a real mutex still lets the high-priority task finish at t8 because the system was configured with a plain mutex. The kernel is necessary but not sufficient - priority assignment, inheritance, critical-section length and measurement decide the latency.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then give the high task a longer critical section and watch both "
            "schedules shift; remove the mutex entirely and see what priority order does. Finally "
            "enlarge the queue to 3 and confirm the third put succeeds."
        ),
        "common_errors": [
            "Assuming an RTOS makes the system real-time by itself.",
            "Using a binary semaphore where a mutex is needed.",
            "Holding a mutex while blocking on I/O or another lock.",
            "Long ISRs that mask interrupts for every task.",
            "Undersized task stacks that corrupt memory.",
            "Measuring average latency instead of worst-case.",
            "No overflow policy on a full queue.",
        ],
        "modifications": [
            "Remove the mutex and re-run: what order does the scheduler choose?",
            "Add a second high-priority waiter and see whose priority low inherits.",
            "Increase the queue size to 3 and confirm the third put succeeds.",
            "Make mid arrive at t0 and re-run both schedules.",
        ],
        "challenge": (
            "Add a second shared resource and two tasks that acquire the two mutexes in opposite "
            "orders. Show the deadlock, then fix it with a global lock order and prove it by running "
            "the same schedule again."
        ),
        "interview": [
            {"q": "Explain priority inversion and how you would fix it.", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "Mutex versus semaphore - when do you use each?", "company": "Bosch", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure and improve worst-case latency in an RTOS application?", "company": "Samsung", "evidence": "COMMON PATTERN"},
        ],
    },
}
