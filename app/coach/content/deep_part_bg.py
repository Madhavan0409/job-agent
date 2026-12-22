"""Deep blueprints for applied ML, deep learning, NLP, vision and RL topics.

Each blueprint is merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when this
module is imported, so this file imports nothing from the app at import time.
The implementations are stdlib-only and their stored expected output was
captured from an actual run.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ml-deployment": {
        "depth": "full",
        "intro": (
            "In one sentence: deployment ships the whole prediction path - preprocessing, model, "
            "version and validation - as a service, and monitoring watches inputs, outputs, latency "
            "and delayed outcomes so a silent failure is caught before users report it. This lesson "
            "shows the artifact bundle, the request contract, drift measured with PSI and latency "
            "percentiles, and then the failure modes that actually happen."
        ),
        "what": (
            "Model deployment packages a trained model together with the preprocessing that produced "
            "its features, exposes it behind a validated interface, and records what it received and "
            "returned. Monitoring compares live traffic with the training reference: input "
            "distributions (data drift), prediction distributions, latency and error rates "
            "immediately, and accuracy only when labels arrive later."
        ),
        "why": (
            "A model in a notebook helps nobody, and a model in production degrades quietly: the "
            "world shifts, an upstream field changes units, a dependency upgrade changes the "
            "preprocessing, or the service starts timing out. Without the preprocessing stored "
            "beside the model you get training-serving skew - the model was trained on scaled "
            "features and is served raw ones. Without monitoring you learn about all of this from "
            "a user complaint. Deployment and monitoring are what turn a model into a product."
        ),
        "where": [
            "A FastAPI /predict endpoint that loads a saved pipeline",
            "Batch scoring that writes versioned scores into a database",
            "A job-matching service that ranks listings for a candidate",
            "Document or resume extraction behind a review UI",
            "Any dashboard whose numbers are consumed without the model being visible",
        ],
        "how": [
            "Persist one artifact: preprocessing, model, version and expected schema together (joblib, MLflow, a registry).",
            "Validate the request: required fields, types and ranges; reject with a clear error instead of predicting on garbage.",
            "Version the artifact and the API contract so a stored prediction can be traced to the model that made it.",
            "Log one record per request: timestamp, version, raw inputs, processed features, output, latency - with PII redacted or sampled.",
            "Compare live input distributions with the training reference using a statistic such as PSI; alert for investigation, not proof.",
            "Track operational signals now - error rate, p50/p95 latency, timeouts - because they need no labels.",
            "Track model quality when labels arrive: join delayed outcomes to predictions per version and per slice.",
            "Roll out with shadow (log only) then canary (small traffic), and keep a rollback path and a retraining trigger.",
        ],
        "tradeoffs": [
            "Latency vs validation: more checks per request catch more bad inputs but add time; validate cheaply at the edge and deeply asynchronously.",
            "Logging vs privacy: raw inputs are the best debugging evidence and the biggest liability; redact, hash and sample.",
            "Drift sensitivity: a low PSI threshold catches real shifts early but pages on harmless seasonality; a high one misses the incident.",
            "Drift is not degradation: input shift may not hurt accuracy, and accuracy may fall without input drift (label noise). Monitor both.",
            "Canary vs shadow: shadow affects no user but cannot reveal interaction effects; canary is real but risky for a small slice.",
            "Retraining cadence: scheduled retraining is predictable but wasteful; trigger-based is efficient but can bake in the drift it reacted to.",
            "Fail open vs closed: an optional enrichment model should fail open to a deterministic path; a safety-critical one should fail closed.",
        ],
        "architecture": [
            "training: data -> preprocessing -> model -> evaluation -> artifact bundle (preprocess + weights + version + schema)",
            "serving: request -> schema/range validation -> load bundle -> preprocess -> predict -> response + log",
            "observability: logs -> input histogram vs reference (PSI), prediction distribution, latency percentiles, error rate",
            "quality: delayed labels -> join by prediction id -> accuracy per version and per slice -> alert",
            "release: shadow -> canary -> full, with rollback and a retraining trigger",
        ],
        "worked_example": (
            "The bundle is version v3 with scaler mean 0.5 and std 0.2 and weights w=2, b=-1. A request "
            "x=0.7 scales to 1.0 and scores 2*1.0-1 = 1.0. x=1.7 is rejected by the range check and a "
            "payload with the wrong field is rejected by the schema check - both return the version, "
            "because an error is also a deployment event. On the reference sample PSI is 0.0 (same "
            "batch), while the batch shifted by +0.18 gives PSI 4.805, far above the 0.25 rule of thumb, "
            "so the alert fires. The latency samples p50=19.5 ms and p95=68.4 ms exceed the 50 ms "
            "budget, so alerts() reports both 'data drift' and 'latency'. Notice what has no label yet: "
            "nothing here proves accuracy fell - that is why drift is a trigger for investigation, "
            "not a verdict."
        ),
        "skeleton": """import math

BUNDLE = {
    "version": "v3",
    "scaler": {"mean": 0.5, "std": 0.2},
    "weights": {"w": 2.0, "b": -1.0},
}
REFERENCE = [...]  # training-time sample of the input
SHIFTED = [...]    # live batch
LATENCIES_MS = [...]
BINS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]

def serve(payload):
    # TODO: validate schema and range, then scale and predict

def histogram(values):
    # TODO: counts per bin, normalised to proportions

def psi(reference, current):
    # TODO: sum (actual - expected) * ln(actual / expected)

def percentile(values, fraction):
    # TODO: interpolate the sorted values

def alerts(drift, p95):
    # TODO: threshold checks
""",
        "implementation": """import math

# The artifact bundle: preprocessing is stored WITH the model and version.
BUNDLE = {
    "version": "v3",
    "scaler": {"mean": 0.5, "std": 0.2},
    "weights": {"w": 2.0, "b": -1.0},
}

REFERENCE = [
    0.12, 0.18, 0.22, 0.25, 0.27, 0.29, 0.31, 0.33, 0.35, 0.38,
    0.40, 0.42, 0.44, 0.46, 0.48, 0.50, 0.52, 0.54, 0.56, 0.58,
    0.60, 0.62, 0.64, 0.66, 0.68, 0.70, 0.72, 0.74, 0.76, 0.78,
]
SHIFTED = [min(1.0, value + 0.18) for value in REFERENCE]
LATENCIES_MS = [12, 14, 15, 17, 18, 21, 25, 31, 42, 90]
BINS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]


def serve(payload):
    # One request: validate the schema, then predict with the bundle.
    if set(payload) != {"x"}:
        return {"error": "schema", "version": BUNDLE["version"]}
    x = payload["x"]
    if not isinstance(x, (int, float)) or not 0.0 <= x <= 1.0:
        return {"error": "range", "version": BUNDLE["version"]}
    scaled = (x - BUNDLE["scaler"]["mean"]) / BUNDLE["scaler"]["std"]
    score = BUNDLE["weights"]["w"] * scaled + BUNDLE["weights"]["b"]
    return {"score": round(score, 3), "version": BUNDLE["version"]}


def histogram(values):
    counts = [0] * (len(BINS) - 1)
    for value in values:
        for i in range(len(counts)):
            if BINS[i] <= value < BINS[i + 1] or (i == len(counts) - 1 and value == BINS[-1]):
                counts[i] += 1
                break
    return [count / len(values) for count in counts]


def psi(reference, current):
    # Population Stability Index: > 0.25 is the usual 'shifted' alert.
    total = 0.0
    for expected, actual in zip(histogram(reference), histogram(current)):
        expected, actual = max(expected, 1e-6), max(actual, 1e-6)
        total += (actual - expected) * math.log(actual / expected)
    return round(total, 3)


def percentile(values, fraction):
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    gap = position - low
    return round(ordered[low] + (ordered[high] - ordered[low]) * gap, 1)


def alerts(drift, p95):
    found = []
    if drift > 0.25:
        found.append("data drift")
    if p95 > 50:
        found.append("latency")
    return found or ["healthy"]


print("serve", serve({"x": 0.7}))
print("serve", serve({"x": 1.7}))
print("serve", serve({"y": 0.7}))
print("psi same batch:", psi(REFERENCE, REFERENCE))
print("psi shifted batch:", psi(REFERENCE, SHIFTED))
p95 = percentile(LATENCIES_MS, 0.95)
print("latency p50/p95:", percentile(LATENCIES_MS, 0.5), p95)
print("alerts:", alerts(psi(REFERENCE, SHIFTED), p95))""",
        "line_notes": [
            "Preprocessing and weights live in one bundle: if the scaler changes without the model, every prediction is wrong in a way no model metric shows.",
            "serve() validates before predicting; an error response still carries the version, so a spike of schema errors is traceable to a release.",
            "histogram() normalises counts to proportions, which is what makes PSI comparable across batch sizes.",
            "The epsilon floor avoids log(0); a bin that is empty in the reference but populated live is exactly the signal you care about.",
            "Percentiles interpolate instead of taking the nearest sample: with ten latencies the 95th is between the 9th and 10th values.",
            "alerts() separates drift from latency: they have different owners and different fixes.",
        ],
        "expected_output": """serve {'score': 1.0, 'version': 'v3'}
serve {'error': 'range', 'version': 'v3'}
serve {'error': 'schema', 'version': 'v3'}
psi same batch: 0.0
psi shifted batch: 4.805
latency p50/p95: 19.5 68.4
alerts: ['data drift', 'latency']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fraud-style scorer was fine in the notebook and wrong in production: the same input "
            "returned a different score. The API had loaded the model weights but re-implemented the "
            "scaler with the wrong mean, because preprocessing was not part of the artifact. The "
            "diagnosis order that works: (1) log the raw input, the processed features and the "
            "version for one request; (2) run the training pipeline on that same raw input and "
            "compare feature by feature - the first divergence is the bug; (3) compare the live "
            "feature distribution with the training reference, not just one row; (4) check the unit "
            "or dtype change upstream (0-100 vs 0-1 is the classic). Fix by storing preprocessing "
            "with the model, asserting the schema at the boundary, and adding a golden test: a fixed "
            "request must produce a fixed score. Never start by retraining - a serving bug is "
            "invisible to retraining and will survive it."
        ),
        "followups": [
            {
                "q": "Why monitor input drift if you can monitor accuracy?",
                "a": "Because labels arrive late or never - you may know the answer only days later, while drift is measurable immediately. Drift is an early proxy, not proof: a shifted input distribution may still be handled fine, and accuracy can fall with no input shift at all (label noise, upstream bug). Use drift to decide where to look, and delayed-label accuracy to decide whether it actually hurt.",
            },
            {
                "q": "Is the 0.25 PSI threshold universal?",
                "a": "No - it is a rule of thumb (roughly: below 0.1 no shift, 0.1-0.25 moderate, above 0.25 major), not a law. PSI depends on the binning, on the reference sample size and on how many bins have tiny counts. With small samples it is noisy; with coarse bins it is insensitive. Calibrate it on your own history: what did PSI look like in known-good and known-bad periods?",
            },
            {
                "q": "Canary versus shadow deployment - which do you choose?",
                "a": "Shadow duplicates live traffic to the new model and only logs its output, so you can compare predictions and latency with zero user risk - good for correctness checks before release. Canary serves a small slice of real users, so it also exposes interactions (the new model changes a downstream action) but carries real risk. Do shadow first, canary second, and roll back on a pre-declared metric, not on vibes.",
            },
            {
                "q": "What do you log per request, and what must you not log?",
                "a": "Log a request id, timestamp, model version, raw features (or a hash), processed features, output, latency and error code. Do not log full resumes, emails, phone numbers or API keys; redact or hash PII, sample aggressively, and set retention. The debugging value of raw inputs is high, which is exactly why the default must be redaction rather than 'log everything'.",
            },
            {
                "q": "When do you retrain?",
                "a": "Three triggers, used together: a schedule (the world moves), drift or error alerts (something changed), and a measured accuracy drop on delayed labels (it already hurt). Retraining on the drifted data can bake in the drift, so always evaluate the new model on a held-out current slice and on the old distribution before promoting it, and keep the old version for rollback.",
            },
        ],
        "spoken_answer": (
            "Deployment is shipping the entire prediction path, not just the weights: preprocessing, "
            "model, version and input schema in one artifact, behind a validated endpoint. Monitoring "
            "has three layers. Operational signals - errors, timeouts, p50 and p95 latency - need no "
            "labels and catch outages. Input drift compares live features with the training reference, "
            "for example with PSI, and tells you where to investigate, but it does not prove quality "
            "changed. Delayed-label monitoring joins real outcomes back to predictions per version and "
            "per slice, which is the only direct measure of accuracy. I release with shadow then "
            "canary, log enough to debug with PII redacted, and keep rollback and a retraining trigger. "
            "The failure I fear most is training-serving skew: it produces plausible wrong numbers "
            "that no model metric can see."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py sets SCORE_VERSION = 'v3' and as_dict() includes it. Why version a score?",
                "a": "A score is a model output: when weights, thresholds or extraction rules change, old and new rows are not comparable. app/domain/matching.py looks up the existing row by job_id + profile_id + score_version before persisting, and app/db/models.py has a UniqueConstraint on exactly those three columns. Without the version a rescore would either overwrite history or collide with the unique constraint; with it you can compare v2 and v3 on the same jobs and roll back.",
            },
            {
                "q": "In app/domain/llm.py, OllamaClient.generate_json catches every exception and returns None. Why is failing open correct here, and what must you add?",
                "a": "The module docstring is explicit: the LLM is optional enrichment and the agent must work fully without it, so an Ollama outage must degrade quality, not availability. But it must be visible: the client increments failures and logs a warning, and callers fall back to the deterministic path. Silently returning None forever is how you believe the model is working when it is not - the counters and logs are the monitoring half of the decision.",
            },
            {
                "q": "OllamaClient.status() checks that the configured model is installed and that free RAM is above a guard before calling. Why check at all?",
                "a": "Because a call that is going to fail costs a timeout and can thrash memory. status() turns an expensive, opaque failure into a fast, explained fallback ('model not installed', 'free RAM below guard'). Note the limit: it compares model base names, so a different tag with the same base can still pass - exactly the kind of partial check that monitoring should not mistake for a guarantee. The settings come from app/config.py (ollama_model, ollama_timeout, ollama_min_free_ram_mb).",
            },
            {
                "q": "app/pipeline.py passes commit_every=100 when scoring jobs. Why does that operational detail belong in a deployment lesson?",
                "a": "Because a deployed service must stay usable while a long job runs. On SQLite one write transaction holds the write lock, so scoring thousands of jobs in a single transaction starves the dashboard and approval writes; committing every 100 rows releases the lock and also makes the run resumable. Deployment is not only the model endpoint - it is the write pattern, the lock contention and the ability to stop and restart. The trade-off is throughput versus concurrency.",
            },
            {
                "q": "app/domain/requirements.py returns Field(status=not_disclosed) rather than a default value. Why is that a deployment property too?",
                "a": "Serving sees missing fields constantly, and an explicit status forces every caller to handle missingness instead of silently consuming an invented default. If training pretended a missing CGPA was 8.0 and serving leaves it out, you have skew; if both invent it, you have a lie. The evidence snippet on each Field is also the debugging trail: when a downstream verdict looks wrong, you can see exactly which text produced the value.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the shift in SHIFTED from +0.18 to +0.05 "
            "and predict the new PSI before running. Finally make one live bin empty in the reference "
            "sample and explain why the epsilon floor matters."
        ),
        "common_errors": [
            "Deploying only the estimator and re-implementing preprocessing in the API",
            "Monitoring uptime but not input data quality",
            "Treating a drift alert as proof that accuracy dropped",
            "Logging raw PII because it is convenient to debug",
            "Retraining to 'fix' a serving bug",
            "No rollback path and no version on stored predictions",
        ],
        "modifications": [
            "Add a prediction-distribution check alongside the input PSI - does the output shift too?",
            "Compute PSI per feature in a multi-feature payload and report which feature moved.",
            "Add a golden test: serve({'x': 0.7}) must always return score 1.0 for version v3.",
        ],
        "challenge": (
            "Implement delayed-label monitoring: simulate predictions with ids, outcomes that arrive "
            "later with a lag, and a per-version accuracy report. Alarm only when a version's accuracy "
            "on the current slice is below the previous version's confidence interval."
        ),
        "interview": [
            {"q": "How would you deploy and monitor this model?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is training-serving skew and how do you prevent it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "A drift alert fired - what do you do next?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-finetuning": {
        "depth": "full",
        "intro": (
            "In one sentence: fine-tuning continues training a pretrained model on your data with a "
            "small learning rate, and the risk is that the new objective overwrites what the model "
            "already knew. This lesson measures that forgetting on a toy model, shows why early "
            "stopping does not undo it, and why replaying old data only trades one loss for another."
        ),
        "what": (
            "Fine-tuning takes a checkpoint trained on a broad objective and keeps optimising it on a "
            "narrower dataset. Full fine-tuning updates every weight; parameter-efficient methods "
            "(LoRA, adapters, prefix tuning) freeze the base and train a small addition. The knobs are "
            "the learning rate (much smaller than pretraining), the number of epochs, which layers are "
            "frozen, and how target data is mixed with replay or general data."
        ),
        "why": (
            "A pretrained model already encodes useful features, so a small amount of target data can "
            "adapt it far more cheaply than training from scratch. But the same gradient step that "
            "fits the new task moves shared weights away from the old one: catastrophic forgetting. "
            "It is easy to miss because the target metric improves while everything else silently "
            "regresses - which is why fine-tuning without an evaluation on the old distribution is a "
            "deployment hazard, not just a modelling choice."
        ),
        "where": [
            "Adapting a vision backbone to a new image domain",
            "Instruction tuning and supervised fine-tuning of language models",
            "A classifier head on a pretrained encoder",
            "Style, tone or format adaptation where prompting is not enough",
            "Domain adaptation of speech or document models",
        ],
        "how": [
            "Load the pretrained checkpoint and record its baseline metrics on both the old and the new evaluation sets.",
            "Decide full fine-tuning versus PEFT: how much data, how much compute, how important is retaining the old behaviour?",
            "Start frozen (train the head), then unfreeze gradually with a lower learning rate per layer if needed.",
            "Use a small learning rate, warmup and early stopping; watch the target validation loss, not the training loss.",
            "Mix target data with replay from the old distribution or general instruction data when forgetting matters.",
            "Evaluate on the target task and on the old task, per slice, against the pretrained baseline.",
            "Only then promote: version the artifact, and keep the baseline for rollback.",
        ],
        "tradeoffs": [
            "Capacity vs retention: full fine-tuning adapts best and forgets most; frozen features retain most and adapt least.",
            "LoRA vs full: far fewer trainable parameters, cheaper and easier to swap, but rank and target modules limit what can be learned.",
            "Learning rate: high adapts fast and destroys more; low preserves more and may never fit the target.",
            "Epochs: more epochs fit the target better and overfit or forget more; early stopping helps only if the target loss is the right signal.",
            "Replay mix: more old data reduces forgetting but dilutes the target distribution and can leave both tasks mediocre.",
            "Task-specific heads preserve the old task by construction but multiply parameters and complicate serving.",
            "Data quality beats data quantity: noisy target labels are learned as confidently as clean ones.",
        ],
        "architecture": [
            "pretrained checkpoint -> frozen base or trainable subset -> target data (+ replay) -> small-lr optimiser",
            "evaluation: target validation + old-task validation + per-slice error analysis",
            "release: artifact version + baseline comparison + rollback",
        ],
        "worked_example": (
            "The toy model is one line, y = w*x + b, pretrained on task A (y = 2x + 1): w=2.00, b=1.00, "
            "so A loss is 0.0 and B loss is 73.501 - it knows nothing about B. Fine-tuning on B "
            "(y = -3x + 2) reaches B=0.0 but drives A to 73.455: the exact mirror image, which is "
            "catastrophic forgetting measured rather than asserted. Stopping as soon as B is below 0.5 "
            "(epoch 71) still leaves A at 71.668 - the damage happens early, so early stopping is not a "
            "cure. Replaying A alongside B finds a compromise: A 18.255 and B 18.506, roughly four "
            "times less forgetting at the cost of target quality. A single line cannot represent both "
            "tasks; the lesson is that the conflict is structural, not a tuning mistake."
        ),
        "skeleton": """TASK_A = [(x, 2 * x + 1) for x in (0.0, 1.0, 2.0, 3.0)]
TASK_B = [(x, -3 * x + 2) for x in (0.0, 1.0, 2.0, 3.0)]

def train(w, b, data, epochs=400, lr=0.02, stop_below=None):
    # TODO: gradient descent on mean squared error, optional early stop
    ...

def loss(w, b, data):
    # TODO: mean squared error
    ...

def show(label, w, b):
    # TODO: print weights and both task losses
    ...

# TODO: pretrain on A, then compare full fine-tune on B,
# early-stopped fine-tune and replay (B + A)""",
        "implementation": """TASK_A = [(x, 2 * x + 1) for x in (0.0, 1.0, 2.0, 3.0)]
TASK_B = [(x, -3 * x + 2) for x in (0.0, 1.0, 2.0, 3.0)]


def train(w, b, data, epochs=400, lr=0.02, stop_below=None):
    n = len(data)
    stopped = epochs
    for epoch in range(epochs):
        dw = db = 0.0
        for x, y in data:
            error = w * x + b - y
            dw += 2 * error * x / n
            db += 2 * error / n
        w -= lr * dw
        b -= lr * db
        if stop_below is not None and loss(w, b, data) < stop_below:
            stopped = epoch + 1
            break
    return w, b, stopped


def loss(w, b, data):
    return round(sum((w * x + b - y) ** 2 for x, y in data) / len(data), 3)


def show(label, w, b):
    print(f"{label}: w={w:.2f} b={b:.2f} A={loss(w, b, TASK_A)} B={loss(w, b, TASK_B)}")


w, b, _ = train(0.0, 0.0, TASK_A)
show("pre-trained on A", w, b)

w_full, b_full, _ = train(w, b, TASK_B)
show("fine-tuned on B", w_full, b_full)

w_es, b_es, epochs = train(w, b, TASK_B, stop_below=0.5)
show(f"B with early stop (epoch {epochs})", w_es, b_es)

w_mix, b_mix, _ = train(w, b, TASK_B + TASK_A, lr=0.01)
show("B + replay A", w_mix, b_mix)""",
        "line_notes": [
            "The pretrained (w, b) is the starting point of every fine-tune: the baseline is not zero, it is the checkpoint.",
            "The gradient is the ordinary least-squares one; what matters is the data it is computed on.",
            "Fine-tuning on TASK_B alone is the pure new objective - and the A column shows what it costs.",
            "stop_below stops when the target is good enough, which is what a validation-loss early stop does.",
            "Replay concatenates the old data with the new, so each step is pulled in two directions.",
            "show() prints both losses every time: a fine-tuning report with only the target metric is unreadable.",
        ],
        "expected_output": """pre-trained on A: w=2.00 b=1.00 A=0.0 B=73.501
fine-tuned on B: w=-2.99 b=1.98 A=73.455 B=0.0
B with early stop (epoch 71): w=-2.45 b=0.83 A=71.668 B=0.498
B + replay A: w=-0.44 b=1.37 A=18.255 B=18.506""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fine-tuned support classifier gained 6 points on the target queue and lost 9 on general "
            "traffic; the aggregate looked flat. Diagnose in this order: (1) slice the evaluation - "
            "target, old distribution, and the overlap - because an aggregate average hides exactly "
            "this pattern; (2) compare against the pretrained baseline, not the previous fine-tune; "
            "(3) inspect errors on the old slice - invented entities, collapsed classes, or a changed "
            "label order are common; (4) check that preprocessing and tokenizer did not change with "
            "the checkpoint. Fixes, cheapest first: lower the learning rate and stop earlier; mix in "
            "replay or general data; train a LoRA adapter and compare; if the old behaviour is "
            "essential, keep a task-specific head so the base is untouched. Then re-run both slices "
            "before promoting. The classic mistake is retraining harder on the target data - it makes "
            "the target metric better and the regression worse."
        ),
        "followups": [
            {
                "q": "LoRA versus full fine-tuning - when do you choose which?",
                "a": "LoRA freezes the base weights and trains a low-rank update on selected layers, so it is cheaper in memory, easy to swap per task, and usually forgets less because the base stays intact. Full fine-tuning has more capacity and can adapt more deeply. Choose LoRA when you need many variants, limited memory, or retention; choose full when the domain gap is large and you have the data, compute and an evaluation that can prove retention. The rank and target modules are real hyperparameters, not details.",
            },
            {
                "q": "When is fine-tuning the wrong tool?",
                "a": "When the problem is missing facts (use retrieval), when you have only a handful of examples (use prompting or few-shot), when the base model already does the task and you have not measured that, or when you cannot evaluate on the old behaviour. Fine-tuning changes behaviour broadly; it is a poor database and an expensive way to fix a prompt bug.",
            },
            {
                "q": "How do you choose the learning rate?",
                "a": "Start one to two orders of magnitude below the pretraining rate - typically a small value such as 1e-5 to 1e-4 for a transformer, higher for a new head - and sweep it on a validation split of the target task while watching the old-task metric. A rate that is too high shows as a fast target gain followed by a collapse on the old slice; too low shows as flat loss. Use warmup and a decay schedule, and do not tune the rate on the test set.",
            },
            {
                "q": "How do you detect catastrophic forgetting in practice?",
                "a": "Keep a held-out evaluation set for every behaviour you care about - the old task, general capability, safety slices - and run it before and after fine-tuning, per slice. Compare against the pretrained checkpoint, not the previous fine-tuned one. The aggregate target metric is never enough: forgetting can hide inside a small slice. If you cannot afford the evaluation, you cannot afford the fine-tune.",
            },
            {
                "q": "What data do you mix into a fine-tune?",
                "a": "In-domain target data (clean, deduplicated, correctly labelled), replay from the old distribution, and general instruction data if you need to preserve broad behaviour. Balance them deliberately: a small amount of high-quality target data can dominate a large amount of replayed data. Deduplicate against the evaluation sets to avoid leakage, and keep a held-out target split to detect overfitting.",
            },
        ],
        "spoken_answer": (
            "Fine-tuning continues training a pretrained model on a narrower dataset with a small "
            "learning rate. It is the right tool when the base model is close but the domain or the "
            "output format differs, and you have data and an evaluation. The main risk is "
            "catastrophic forgetting: the target metric improves while the old behaviour degrades, and "
            "an aggregate number hides it. So I always evaluate on the target task and on the old "
            "distribution, per slice, against the pretrained baseline. To control cost and forgetting I "
            "prefer parameter-efficient methods like LoRA, or start frozen and unfreeze gradually, "
            "using warmup, a small learning rate and early stopping. If retention still matters I mix "
            "in replay data. The toy demo shows the structural point: with shared capacity, fitting the "
            "new task necessarily trades away some of the old one - mitigation is a trade-off, not a "
            "cure."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py calls a local Ollama model instead of fine-tuning one. Why is that the right first choice for this repo?",
                "a": "Because there is no labelled training set, no GPU budget and no need to change the model's style - the job is extracting structured facts from a listing. The module docstring makes the model optional enrichment with a deterministic fallback, so the system does not depend on model quality at all. Fine-tuning would add a serving artifact, an evaluation burden and a forgetting risk to solve a problem that a prompt plus JSON validation already handles. Fine-tune when prompting measurably fails, not before.",
            },
            {
                "q": "app/domain/requirements.py says an LLM may add to the extractor 'but it must never override these values'. What is that rule in fine-tuning terms?",
                "a": "It is the replay/retention constraint: the deterministic regex facts are the old capability that must survive adaptation. The LLM can add skills or a minimum-years hint when a field is missing, but it cannot overwrite a disclosed value. In fine-tuning terms: the new objective is allowed to propose, not to overwrite the frozen facts - which is exactly what a bounded adapter or a task-specific head does.",
            },
            {
                "q": "app/coach/evaluation.py lets the LLM nudge dimension scores by at most 12 points and recomputes the final score from the weights. Why is that like a parameter-efficient update rather than a full fine-tune?",
                "a": "Because the deterministic rubric stays in control and the learned component is bounded: the LLM cannot rescue a thin answer, and the final score is recomputed from the weighted dimensions (WEIGHTS in that file). That is the same idea as LoRA or a small head - adapt without being able to overwrite the base behaviour - and it is a deliberate design against reward hacking of the evaluator.",
            },
            {
                "q": "app/materials/truthfulness.py checks generated documents for invented experience, unverifiable metrics and unknown emails. Why is this the evaluation half of fine-tuning?",
                "a": "Fine-tuning a generator on your own materials makes it fluent in your style and also likely to invent plausible details - the classic forgetting symptom. The truth report is the old-behaviour test: it fails a claim of more years than the profile declares, warns on unmeasured percentages, and fails an email that is not the profile's. Without it you would only notice the regression after sending the document.",
            },
            {
                "q": "app/config.py makes the Ollama model a setting (OLLAMA_MODEL) rather than a constant. What does that imply for fine-tuning and evaluation?",
                "a": "That the checkpoint is part of deployment configuration, so every change of model is a release that must be re-evaluated - switching from qwen2.5:3b to another model changes extraction quality, JSON reliability and latency. It is convenient, and it is exactly how a mismatched model reaches production: the prompt was tuned for one checkpoint and the environment points at another. Version the model name with the evaluation results.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the replay mix to TASK_B + TASK_B + TASK_A and "
            "predict which column improves before running. Finally set epochs=40 on the full "
            "fine-tune and explain why A is already damaged."
        ),
        "common_errors": [
            "Reporting only the target metric and calling it improvement",
            "Forgetting to compare against the pretrained baseline",
            "Using the pretraining learning rate for fine-tuning",
            "Training on the evaluation split or a leaked duplicate",
            "Assuming replay fully prevents forgetting",
            "Fine-tuning to teach facts that retrieval should supply",
        ],
        "modifications": [
            "Add a third task and show how replay scales with the number of old tasks.",
            "Replace the linear model with a quadratic y = a*x^2 + b*x + c and show that capacity changes the compromise.",
            "Implement early stopping on a held-out slice of B instead of a fixed loss threshold.",
        ],
        "challenge": (
            "Build a two-head model - one shared frozen feature layer and a separate head per task - "
            "and show that task A is preserved exactly while B is learned. Then explain what the "
            "second head costs at serving time."
        ),
        "interview": [
            {"q": "What is catastrophic forgetting and how do you detect it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "LoRA versus full fine-tuning - trade-offs?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you fine-tune and evaluate a model for a new domain?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-sequence-labeling": {
        "depth": "full",
        "intro": (
            "In one sentence: sequence labelling predicts one tag per token, and the real task is the "
            "span you reconstruct from those tags - which is why token accuracy flatters a model that "
            "span F1 exposes. This lesson builds span grouping, a transition repair and both metrics, "
            "then shows the number that lies."
        ),
        "what": (
            "Sequence labelling assigns a label to each element of a sequence: part-of-speech tags, "
            "BIO/BIOES entity tags, chunk tags, or any per-token decision. For extraction the labels "
            "encode boundaries - B-PER starts a person, I-PER continues it, O is outside - so the "
            "downstream object is a span (type, start, end), not a tag list."
        ),
        "why": (
            "Most NLP errors are boundary or type errors, and a tag list hides them: one wrong tag can "
            "split or merge an entity while nine tokens stay correct. Token accuracy is dominated by "
            "the O class, so it can look excellent while every entity is wrong. Span-level "
            "precision/recall/F1 measures what the consumer actually gets, and constrained decoding "
            "prevents sequences that can never be a valid span."
        ),
        "where": [
            "Named entity recognition in resumes and job listings",
            "Skill extraction from a job description",
            "Part-of-speech tagging and chunking",
            "Aspect or slot labelling in support tickets",
            "Any token-level classifier whose output is grouped into fields",
        ],
        "how": [
            "Define the label inventory and the encoding: BIO is enough, BIOES removes end ambiguity.",
            "Tokenise, align labels with tokens (subwords inherit the word's label), and ignore special tokens.",
            "A model emits per-token scores - a CRF adds transition scores between labels.",
            "Decode with constraints: I-X may only follow B-X or I-X; otherwise use Viterbi or repair greedily.",
            "Group tags into spans by walking the sequence and closing a span on O, B, or a type change.",
            "Score spans by exact match per type: precision, recall, F1, and support per type.",
            "Inspect errors by category - boundary, type confusion, missed, spurious - before changing the model.",
        ],
        "tradeoffs": [
            "Token accuracy vs span F1: the first is easy and misleading, the second is what users feel.",
            "BIO vs BIOES: BIOES removes the ambiguity of adjacent same-type entities and adds labels and sparsity.",
            "Greedy vs Viterbi: greedy is simple and can produce illegal sequences; Viterbi is exact but slower and needs transitions.",
            "Independent classifier vs CRF: the CRF models label dependencies and costs decoding time and implementation complexity.",
            "Micro vs macro averaging: micro is dominated by frequent types, macro exposes rare ones with few examples.",
            "Rules vs learned tagger: rules are auditable and brittle, learned models generalise and need data and evaluation.",
            "Exact match vs partial overlap: exact is strict and honest, partial credits boundaries but can hide type errors.",
        ],
        "architecture": [
            "text -> tokenizer + label alignment -> encoder -> emissions (per token, per label)",
            "emissions (+ transitions) -> constrained decode -> tag sequence -> span grouping",
            "spans -> exact-match comparison per type -> precision/recall/F1 + error categories",
        ],
        "worked_example": (
            "Six tokens: Priya Sharma joined PySpiders in Bengaluru, tagged PER PER O ORG O LOC. The "
            "prediction gets all of that right except the last token, which it types as PER. Token "
            "accuracy is 5/6 = 0.833 - one mistake. Span F1 is 0.667: the PER span is a true positive, "
            "the ORG span is a true positive, the LOC span is missed and the spurious PER span at the "
            "end is a false positive, so precision and recall are both 2/3. Then pad the example with "
            "20 O tokens: token accuracy rises to 0.962 while span F1 stays 0.667. The model did not "
            "improve; the O class did. Finally the illegal tag sequence I-ORG, I-ORG, O, B-PER is "
            "repaired to B-ORG, I-ORG, O, B-PER - the second I-ORG is legal only because the first was "
            "converted to B-ORG."
        ),
        "skeleton": """TOKENS = "Priya Sharma joined PySpiders in Bengaluru".split()
GOLD = ["B-PER", "I-PER", "O", "B-ORG", "O", "B-LOC"]
PRED = ["B-PER", "I-PER", "O", "B-ORG", "O", "B-PER"]

def spans(tags):
    # TODO: walk the tags, close a span on O, B or a type change
    ...

def legalize(tags):
    # TODO: I-X after O or another type becomes B-X
    ...

def prf(gold, pred):
    # TODO: exact span match -> precision, recall, f1
    ...

def token_accuracy(gold, pred):
    # TODO: fraction of equal tags
    ...

# TODO: print spans, token accuracy, span F1, a legalized sequence,
# and the same scores after padding with 20 O tokens""",
        "implementation": """TOKENS = "Priya Sharma joined PySpiders in Bengaluru".split()
GOLD = ["B-PER", "I-PER", "O", "B-ORG", "O", "B-LOC"]
PRED = ["B-PER", "I-PER", "O", "B-ORG", "O", "B-PER"]


def spans(tags):
    # Group BIO tags into (type, start, end) spans.
    out = []
    kind, start = None, None
    for i, tag in enumerate(tags):
        prefix, _, label = tag.partition("-")
        if prefix == "B" or (prefix == "I" and label != kind):
            if kind is not None:
                out.append((kind, start, i))
            kind, start = label, i
        elif prefix == "O":
            if kind is not None:
                out.append((kind, start, i))
            kind, start = None, None
    if kind is not None:
        out.append((kind, start, len(tags)))
    return out


def legalize(tags):
    # I-X after O or after a different type is impossible: make it B-X.
    fixed = []
    previous = "O"
    for tag in tags:
        if tag.startswith("I-") and (previous == "O" or not previous.endswith(tag[2:])):
            fixed.append("B-" + tag[2:])
        else:
            fixed.append(tag)
        previous = fixed[-1]
    return fixed


def prf(gold, pred):
    gold, pred = set(gold), set(pred)
    tp = len(gold & pred)
    precision = tp / len(pred) if pred else 0.0
    recall = tp / len(gold) if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return round(precision, 3), round(recall, 3), round(f1, 3)


def token_accuracy(gold, pred):
    return round(sum(g == p for g, p in zip(gold, pred)) / len(gold), 3)


print("gold spans:", spans(GOLD))
print("pred spans:", spans(PRED))
print("token accuracy:", token_accuracy(GOLD, PRED))
print("span P/R/F1:", prf(spans(GOLD), spans(PRED)))

ILLEGAL = ["I-ORG", "I-ORG", "O", "B-PER"]
print("illegal:", ILLEGAL)
print("legalized:", legalize(ILLEGAL))

PADDED_GOLD = GOLD + ["O"] * 20
PADDED_PRED = PRED + ["O"] * 20
print(
    "with 20 O tokens: token accuracy",
    token_accuracy(PADDED_GOLD, PADDED_PRED),
    "span F1",
    prf(spans(PADDED_GOLD), spans(PADDED_PRED))[2],
)""",
        "line_notes": [
            "spans() treats an I-X at the start as a span start: the grouping is lenient, the legalizer is the strict half.",
            "A type change closes the current span even without an O - B-PER after I-ORG is a new span.",
            "legalize() only rewrites impossible transitions; it never deletes a prediction, so it cannot hide a miss.",
            "prf() compares sets of spans: one wrong boundary produces both a false positive and a false negative.",
            "token_accuracy() is the flattering metric - keep it for comparison, never for the decision.",
            "The last block changes nothing about the tags, only the number of O tokens: the accuracy moves, the F1 does not.",
        ],
        "expected_output": """gold spans: [('PER', 0, 2), ('ORG', 3, 4), ('LOC', 5, 6)]
pred spans: [('PER', 0, 2), ('ORG', 3, 4), ('PER', 5, 6)]
token accuracy: 0.833
span P/R/F1: (0.667, 0.667, 0.667)
illegal: ['I-ORG', 'I-ORG', 'O', 'B-PER']
legalized: ['B-ORG', 'I-ORG', 'O', 'B-PER']
with 20 O tokens: token accuracy 0.962 span F1 0.667""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An NER model reports 97% token accuracy, but users say organisation names are missing. "
            "Diagnose before touching the model: (1) compute per-type span F1 with support - a rare "
            "type with 20 examples is invisible in the micro average; (2) print a confusion matrix of "
            "gold versus predicted span types - confusion between ORG and PER is a different bug from "
            "missed ORG; (3) look at boundary errors - B vs I mistakes split one entity into two; "
            "(4) check the label scheme and the tokenizer alignment - subword pieces that inherit the "
            "wrong label poison both training and evaluation; (5) check whether the legalizer is "
            "repairing the model's output before you see it, hiding how often it is illegal. Fixes in "
            "order: fix alignment and scheme, add transition constraints, then add data for the weak "
            "type. Never conclude 'the model is bad at ORG' from an aggregate number."
        ),
        "followups": [
            {
                "q": "Why is token accuracy misleading for sequence labelling?",
                "a": "Because O usually dominates. In the demo, one wrong token out of six is 0.833, and padding with 20 O tokens raises it to 0.962 without changing a single entity decision. Token accuracy also gives partial credit for a broken boundary: B-PER, I-PER predicted as B-PER, O still scores one correct token. Span-level exact match gives no partial credit, which is closer to how a downstream consumer uses the entity.",
            },
            {
                "q": "BIO or BIOES?",
                "a": "BIO is simpler: B starts, I continues, O outside. It is ambiguous for two adjacent entities of the same type (I-X followed by I-X could be one span or two), so grouping has to guess. BIOES adds E (end) and S (single), which makes every span unambiguous and removes that guess. The cost is more labels, sparser per-label data and a scheme that must match at training and evaluation time. Use BIOES when adjacent same-type entities are common or when boundary errors matter.",
            },
            {
                "q": "What does a CRF add over an independent softmax?",
                "a": "A CRF scores the whole label sequence with transition scores between labels, so impossible sequences (I-ORG after O) are penalised during training and cannot win at inference with Viterbi. The independent classifier treats each token separately and only constraints in post-processing can repair it. The cost is slower decoding, more code, and transitions that can be learned from data rather than hand-written. If your label set is small and illegal transitions are rare, a legalizer may be enough - measure how often it fires.",
            },
            {
                "q": "How do you align labels with subword tokenisation?",
                "a": "Label the first subword of each word and either mark the rest as ignore (-100 in PyTorch) or propagate the label only for I- pieces. Special tokens are always ignored. Misalignment is silent: the model trains on the wrong tokens and the evaluation disagrees with the loss. Test it by decoding ids back to text and printing the labelled pairs for a few examples.",
            },
            {
                "q": "How do you evaluate per type and decide what to fix?",
                "a": "Report precision, recall and F1 per type with support counts, plus a type-confusion matrix and boundary-error counts. Then decide by the cost of each error: a missed required skill in a job parser is worse than a spurious one if a human reviews positives, and vice versa if it is automatic. Fix the most frequent, most costly category first, and re-run the same evaluation set after every change so the comparison is honest.",
            },
        ],
        "spoken_answer": (
            "Sequence labelling predicts a tag per token, but the useful output is a span, so I evaluate "
            "spans. I use BIO or BIOES, align labels through the tokenizer, let the model emit scores and "
            "decode with constraints - Viterbi with a CRF, or a greedy repair if the label set is small - "
            "then group the tags and score exact matches per type with precision, recall and F1. Token "
            "accuracy is dominated by O and gives partial credit for a broken boundary, so it can look "
            "great while every entity is wrong; in the demo padding with O tokens raises it from 0.833 "
            "to 0.962 with identical span F1. When a model underperforms I look at per-type support, "
            "type confusion, boundary errors and tokenizer alignment before changing anything."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py _extract_branches returns Field(status=AMBIGUOUS) unless the text says 'only', 'must', 'eligible' and similar. Why?",
                "a": "Because a branch mention is not a branch restriction - the same token sequence carries a different label depending on context, exactly like an entity type. A listing that says 'CS/IT students welcome' mentions computer science; one that says 'CS/IT branch only' restricts. Marking the first as a restriction would wrongly block the candidate, so the code keeps the mention but flags it ambiguous until the surrounding words justify 'disclosed'. That is a hand-written transition constraint.",
            },
            {
                "q": "In the same file, _extract_degree_only matches 'B.Tech only' and 'must have B.Tech', while _extract_degrees simply records that a degree is mentioned. Why two fields?",
                "a": "They answer different questions: 'which degrees does the listing name?' versus 'is the listing closed to other degrees?'. A bare B.Tech mention is weak evidence of a restriction; 'B.Tech only' is strong evidence. Mixing them would either over-reject or miss a hard gate. The same distinction appears in NER between a span type and its role in the sentence - the label is not the meaning.",
            },
            {
                "q": "app/coach/skills.py maps canonical skills to surface forms, and app/domain/text.py _term_pattern uses word-boundary lookarounds. Why is that pairing important after tagging?",
                "a": "Tagging gives you a surface span; linking decides which canonical entity it is. DEFAULT_SYNONYMS in app/coach/skills.py maps e.g. 'SQL' to sql, postgres, mysql, sqlite, so the same concept has many strings. _term_pattern adds (?<![a-z0-9]) ... (?![a-z0-9]) boundaries so a short term like 'ai' does not match inside 'email' and 'R' does not match inside 'React'. Without those boundaries, entity linking silently produces false positives that look like tagging errors.",
            },
            {
                "q": "app/materials/truthfulness.py uses regex spans for year claims and percentages, with fail for some and warn for others. Why different severity?",
                "a": "Because precision and recall have different costs for each pattern. A claimed number of years above the profile is a hard fail: it is a factual lie about the candidate. A percentage or a big number is a warn: it may be measured, but it is unverifiable from the profile, so a human should check it. An email that is not the profile's is a fail again - it is definitely wrong. That is span-level error analysis with a cost matrix, not just an F1.",
            },
            {
                "q": "Every Field in app/domain/requirements.py carries an evidence snippet. Why is that valuable beyond debugging?",
                "a": "It turns each extracted span into an auditable claim: value, status and the exact text it came from. That supports human review, evaluation of the extractor per field, and a later model that can be checked against the same evidence. In labelling terms it stores the span alongside the label instead of only the label - so a disagreement can be resolved by looking at the boundary, not by guessing.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the last prediction from B-PER to B-LOC and predict "
            "both metrics before running. Next change the first prediction to O (a boundary error) and "
            "explain why token accuracy falls by one token while span F1 falls much more."
        ),
        "common_errors": [
            "Reporting token accuracy as the entity metric",
            "Comparing tag lists instead of grouped spans",
            "Letting illegal transitions reach the consumer",
            "Training with one label scheme and evaluating with another",
            "Misaligning labels through subword tokenisation",
            "Counting partial span overlaps as correct",
        ],
        "modifications": [
            "Add a per-type precision/recall report with support counts.",
            "Switch the encoding to BIOES and see how spans() simplifies.",
            "Add a Viterbi decoder with a transition matrix that forbids I-X after O.",
        ],
        "challenge": (
            "Implement constrained Viterbi decoding with a transition matrix that forbids I-X after O "
            "and after a different type. Compare its output with the greedy legalizer on a sequence "
            "where the greedy repair changes a token that Viterbi would have relabelled differently."
        ),
        "interview": [
            {"q": "Why is token F1 misleading for NER?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain BIO tagging and how you group spans.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you use a CRF instead of a softmax tagger?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-huggingface-workflow": {
        "depth": "full",
        "intro": (
            "In one sentence: a Hugging Face checkpoint is weights plus config plus tokenizer, and the Auto classes only work when all three come from the same checkpoint - the tokenizer decides what the weights see. This lesson models that pipeline with a toy registry, then shows how a mismatched tokenizer or a short max_length silently flips a prediction."
        ),
        "what": (
            "The Hugging Face ecosystem is a set of pretrained checkpoints with a unified API: "
            "AutoTokenizer and AutoModel load the right classes from a checkpoint name, tokenizers "
            "turn text into input_ids plus an attention mask, and pipeline() wraps preprocessing, "
            "inference and postprocessing. Trainer covers the fine-tuning loop with an evaluation "
            "split. A checkpoint is not just weights - its tokenizer, config and revision are part of "
            "the model."
        ),
        "why": (
            "Reimplementing an architecture and its preprocessing for every task is wasteful, and a "
            "pretrained checkpoint gives a strong baseline in a few lines. The danger is that the API "
            "makes mismatches easy: any tokenizer object will accept any text and any model will "
            "accept any integer tensor, so a tokenizer from a different checkpoint produces confident "
            "garbage instead of an error. Understanding what the pipeline does - ids, mask, "
            "truncation, label mapping - is what separates a demo from a service."
        ),
        "where": [
            "Sentiment or intent classification with an encoder",
            "Named entity recognition with a token-classification head",
            "Question answering and summarisation",
            "Sentence embeddings for retrieval",
            "A quick baseline before committing to a custom model",
        ],
        "how": [
            "Choose a checkpoint that matches the task and the domain, and record its exact revision.",
            "Load the tokenizer and the model from the same checkpoint name - never mix two.",
            "Tokenize with padding and truncation to the model's max length; keep the attention mask.",
            "Run the model on input_ids plus attention_mask; map logits through the task head.",
            "Use pipeline() for a baseline, and explicit classes when you need batching, logits or custom preprocessing.",
            "Fine-tune with Trainer and a real evaluation split, not the training data.",
            "Cache the checkpoint locally and pin the revision and library version for reproducible results.",
        ],
        "tradeoffs": [
            "pipeline() speed vs control: one line to a baseline, but it hides truncation, batching and label mapping.",
            "Model size vs latency: a large checkpoint improves quality and costs time and memory on every request.",
            "max_length vs coverage: longer inputs keep evidence and cost quadratic attention; truncation is silent.",
            "Generic checkpoint vs domain checkpoint: a generic model transfers well and misses jargon; a domain one may have a narrow tokenizer.",
            "Online download vs local cache: convenience vs reproducibility and offline deployment.",
            "Padding to the longest batch vs a fixed length: efficiency vs a stable tensor shape.",
        ],
        "architecture": [
            "checkpoint = config.json + weights + tokenizer files (+ generation config), identified by a revision",
            "text -> tokenizer -> input_ids + attention_mask -> model -> logits -> task head -> label",
            "pipeline = tokenizer + model + postprocessing; Trainer = model + data collator + optimiser + evaluation",
        ],
        "worked_example": (
            "The toy registry has two sentiment checkpoints with the same weights but a different "
            "vocabulary order: in checkpoint-a, 'good' is id 4 and 'bad' is 5; in checkpoint-b the ids "
            "are swapped. With tokenizer-a and model-a, 'the movie was good' becomes [1, 2, 3, 4], the "
            "weighted mean is (2.0)/4 = 0.5, and the label is positive. Loading tokenizer-b with the "
            "same model turns the same sentence into [1, 2, 3, 5] - which the model reads as 'bad' - "
            "giving -0.5 and negative. No exception, no warning: the prediction simply flips. "
            "Truncating to two tokens keeps [1, 2] with mask [1, 1, 0, 0] and drops the sentiment word "
            "entirely, so the logit is 0.0 and the label falls to negative by the > 0 rule. Padding is "
            "only harmless because the mask excludes it."
        ),
        "skeleton": """CHECKPOINTS = {
    "toy/sentiment-a": {"vocab": {"<pad>": 0, "the": 1, "movie": 2, "was": 3, "good": 4, "bad": 5},
                        "weights": {4: 2.0, 5: -2.0}},
    "toy/sentiment-b": {"vocab": {"<pad>": 0, "the": 1, "movie": 2, "was": 3, "bad": 4, "good": 5},
                        "weights": {4: 2.0, 5: -2.0}},
}

class Tokenizer:
    def encode(self, text, limit=None):
        # TODO: ids, truncation, padding, attention mask

class Model:
    def forward(self, batch):
        # TODO: mask-aware mean of token weights

def pipeline(text, tokenizer, model, limit=None):
    # TODO: encode, forward, postprocess

# TODO: matched, mismatched and truncated comparisons
""",
        "implementation": """CHECKPOINTS = {
    "toy/sentiment-a": {
        "vocab": {"<pad>": 0, "the": 1, "movie": 2, "was": 3, "good": 4, "bad": 5},
        "weights": {4: 2.0, 5: -2.0},
    },
    "toy/sentiment-b": {
        "vocab": {"<pad>": 0, "the": 1, "movie": 2, "was": 3, "bad": 4, "good": 5},
        "weights": {4: 2.0, 5: -2.0},
    },
}


class Tokenizer:
    def __init__(self, vocab, max_length=4):
        self.vocab = vocab
        self.max_length = max_length

    def encode(self, text, limit=None):
        limit = self.max_length if limit is None else limit
        ids = [self.vocab.get(word, 0) for word in text.lower().split()][:limit]
        mask = [1] * len(ids) + [0] * (self.max_length - len(ids))
        return {"input_ids": ids + [0] * (self.max_length - len(ids)), "attention_mask": mask}


class Model:
    def __init__(self, weights, bias=0.0):
        self.weights = weights
        self.bias = bias

    def forward(self, batch):
        total = 0.0
        for token_id, mask in zip(batch["input_ids"], batch["attention_mask"]):
            total += mask * self.weights.get(token_id, 0.0)
        return total / max(1, sum(batch["attention_mask"])) + self.bias


def auto_tokenizer(checkpoint):
    return Tokenizer(CHECKPOINTS[checkpoint]["vocab"])


def auto_model(checkpoint):
    return Model(CHECKPOINTS[checkpoint]["weights"])


def pipeline(text, tokenizer, model, limit=None):
    batch = tokenizer.encode(text, limit)
    logit = model.forward(batch)
    return batch, round(logit, 2), "positive" if logit > 0 else "negative"


matched_tokenizer = auto_tokenizer("toy/sentiment-a")
model = auto_model("toy/sentiment-a")
print("matched:", pipeline("the movie was good", matched_tokenizer, model))

wrong_tokenizer = auto_tokenizer("toy/sentiment-b")
print("mismatched:", pipeline("the movie was good", wrong_tokenizer, model))

print("truncated:", pipeline("the movie was good", matched_tokenizer, model, limit=2))""",
        "line_notes": [
            "The checkpoint name is the only key: loading the tokenizer and the model from it is the whole contract.",
            "encode() truncates first, then pads to max_length - the order matters for the mask.",
            "The attention mask is 1 for real tokens and 0 for padding, exactly what the model needs.",
            "forward() multiplies by the mask: padding contributes nothing, and the mean divides by the real token count.",
            "Swapping only the tokenizer changes input_ids, not shapes - which is why nothing raises.",
            "limit=2 simulates a too-small max_length: the sentiment word is cut and the logit collapses to 0.",
        ],
        "expected_output": """matched: ({'input_ids': [1, 2, 3, 4], 'attention_mask': [1, 1, 1, 1]}, 0.5, 'positive')
mismatched: ({'input_ids': [1, 2, 3, 5], 'attention_mask': [1, 1, 1, 1]}, -0.5, 'negative')
truncated: ({'input_ids': [1, 2, 0, 0], 'attention_mask': [1, 1, 0, 0]}, 0.0, 'negative')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A sentiment pipeline is excellent in a notebook and wrong in the service. Diagnose in "
            "order: (1) print the checkpoint name, revision and tokenizer name on both sides - the "
            "classic bug is a tokenizer from the base model and weights from the fine-tuned one, or a "
            "different revision downloaded in the container; (2) log the decoded input_ids and the "
            "attention mask for one request - truncation or a missing mask shows up here; (3) check "
            "max_length and how long real inputs are: a 512-token limit on 2000-token documents drops "
            "the end, where the conclusion usually is; (4) check the label mapping (id2label) - logits "
            "ordered by a default config produce labels that are confidently permuted; (5) check text "
            "preprocessing - HTML entities, unicode and whitespace differ between notebook and "
            "service. Fix by pinning the checkpoint and revision in config, asserting that tokenizer "
            "and model names match, and adding golden inputs with expected labels as tests."
        ),
        "followups": [
            {
                "q": "What does AutoModel choose for you, and what does it not do?",
                "a": "It reads the checkpoint's config and instantiates the matching architecture class (BertModel, GPT2Model and so on) with pretrained weights. It does not choose or load the tokenizer, does not add a task head, and does not check that the tokenizer you already have belongs to the same checkpoint. AutoModelForSequenceClassification and its siblings add the head; the tokenizer is always your responsibility.",
            },
            {
                "q": "Why is truncation so dangerous if it is just a max_length setting?",
                "a": "Because it is silent and selective: it keeps the beginning of the text, and many tasks put the evidence at the end (a conclusion, a final requirement, the answer sentence). The model still returns a confident label. Measure the fraction of inputs that hit the limit, log it, and decide: chunk with overlap, use a longer-context model, or retrieve the relevant part first. Never leave truncation at a default without knowing how often it fires.",
            },
            {
                "q": "What is the attention mask actually for?",
                "a": "It tells the model which positions are real tokens and which are padding, so padding is excluded from attention and from pooling. Without it, a padded batch behaves differently from single examples - the classic 'batch size changes the result' bug - and mean pooling divides by the wrong count. In the toy, the mask is what makes padding harmless; the masked mean is 0.5, while counting the padding would change it.",
            },
            {
                "q": "pipeline() or explicit Auto classes?",
                "a": "Use pipeline() to get a baseline in one line and to sanity-check the checkpoint. Use explicit tokenizer and model for anything real: you need batching, logits instead of labels, custom preprocessing, truncation statistics, device placement, and control over the label mapping. The pipeline is a demo of the same components - when it disagrees with your explicit code, the difference is usually tokenization or postprocessing, and that is worth knowing.",
            },
            {
                "q": "How do you make a Hugging Face workflow reproducible and offline?",
                "a": "Pin the checkpoint and the revision (a commit hash, not 'main'), pin the library versions, and cache the files locally so the service can run offline. Otherwise a container rebuild can silently download a newer revision with retrained weights or a changed tokenizer, and your evaluation no longer describes what you deployed. Record the checkpoint, revision and max_length in the same config as the model settings, and assert them at startup.",
            },
        ],
        "spoken_answer": (
            "A Hugging Face checkpoint is a package: config, weights and tokenizer, at a specific "
            "revision. The Auto classes load the architecture from the checkpoint name, but they do not "
            "pair your tokenizer with it - that is on me. My workflow is: pick the checkpoint, load "
            "tokenizer and model from the same name, tokenize with padding, truncation and an "
            "attention mask, run the model, map logits through the task head. I use pipeline for a "
            "baseline and explicit classes for production, because I need logits, batching and "
            "truncation statistics. The failure mode I watch for is silent: a tokenizer from another "
            "checkpoint produces valid-looking ids and confident wrong labels, and truncation drops the "
            "exact sentence that mattered. So I pin the revision, assert the checkpoint at startup, and "
            "keep golden inputs with expected labels."
        ),
        "project_drill": [
            {
                "q": "In app/domain/llm.py, OllamaClient.status() compares the configured model name with the installed models. How is that the checkpoint-matching rule?",
                "a": "It is the same contract as tokenizer/model pairing: the thing that produces the input (the prompt template) and the thing that produces the output (the weights) must agree on their identity. status() checks m.split(':')[0] == settings.ollama_model.split(':')[0] before calling, so a missing model becomes a fast fallback instead of a timeout. Note the limit: it compares base names, so qwen2.5:3b and qwen2.5:7b both pass - a partial check, not a guarantee.",
            },
            {
                "q": "app/config.py reads OLLAMA_MODEL from the environment. What does that mean for reproducibility?",
                "a": "That the checkpoint is deployment configuration: the same code can run against different weights, and a rebuild can change behaviour without a code change. That is convenient for local setups and dangerous for evaluation - the prompt was tested against one model and production points at another. The fix is the same as pinning a HF revision: record the model name with the evaluation results and assert it at startup.",
            },
            {
                "q": "app/coach/skills.py maps canonical skills to surface forms, while app/domain/text.py match_synonyms applies them. How is this a tokenizer?",
                "a": "It is the same text-to-id step: raw strings are normalised and mapped to a canonical vocabulary ('postgres', 'mysql', 'sqlite' all become SQL). Anything not in the synonym table is out-of-vocabulary and silently unmatched, exactly like a tokenizer mapping an unknown word to unk or dropping it. _term_pattern's word-boundary lookarounds are the tokenisation rules that decide whether 'R' matches inside 'React' - the boundary decision happens before the model sees anything.",
            },
            {
                "q": "app/domain/llm.py generate_json sets temperature 0, num_ctx 4096 and num_predict 320, then extract_json parses the response. Why do those settings belong to the 'workflow' rather than the model?",
                "a": "Because they are inference-time configuration that changes the output without changing the weights: num_ctx is the context window (truncation of the prompt), num_predict is the output limit (truncation of the answer), temperature controls sampling. extract_json is the postprocessing step that tolerates code fences and surrounding text. The similarity to the HF pipeline is exact: ids in, logits out, decode and postprocess - and every limit is a place where evidence can be silently cut.",
            },
            {
                "q": "app/coach/evaluation.py calls llm.generate_json with num_predict=420 and bounds the nudge to 12 points. What would go wrong with no bound?",
                "a": "The evaluator would be trusting the model's own score adjustment without an anchor - the same failure as a pipeline whose tokenizer silently disagrees: plausible output, no error. The bound keeps the deterministic rubric in charge, just as the attention mask keeps padding from influencing the mean. It is a small, checkable contract around a component that is otherwise opaque.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a word that is not in the vocabulary and predict its "
            "id. Then set max_length=6 on the tokenizer and explain why the output for the same "
            "sentence changes (or does not)."
        ),
        "common_errors": [
            "Mixing a tokenizer and a model from different checkpoints",
            "Leaving truncation at a default without measuring how often it fires",
            "Ignoring the attention mask when pooling",
            "Treating pipeline() output as production behaviour",
            "Assuming a downloaded revision is the one you evaluated",
            "Forgetting to align label ids with the config's id2label",
        ],
        "modifications": [
            "Return the top-2 labels instead of the argmax.",
            "Batch three sentences with padding and show that each result is identical to running alone.",
            "Add an unknown word and show how <pad> swallows it in this toy vocabulary.",
        ],
        "challenge": (
            "Write a startup check that fails loudly when the tokenizer vocabulary and the model's "
            "embedding size disagree, and a golden-input test that pins three expected labels for a "
            "checkpoint revision."
        ),
        "interview": [
            {"q": "What does AutoModel choose for you?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you deploy a Hugging Face model reproducibly?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can a tokenizer mismatch be worse than a crash?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-yolo": {
        "depth": "full",
        "intro": (
            "In one sentence: a one-stage detector like YOLO predicts many boxes and scores in one pass, and the final output is decided by post-processing - a confidence threshold and non-maximum suppression - not by the network alone. This lesson implements IoU, NMS, one-to-one matching and a threshold sweep, then shows NMS failing on a crowd."
        ),
        "what": (
            "YOLO is a family of real-time object detectors that predict box coordinates, an "
            "objectness score and class scores densely over the image in a single forward pass. "
            "Decoding turns those raw predictions into boxes in image coordinates; a confidence "
            "threshold drops weak ones; non-maximum suppression (NMS) removes duplicates that cover "
            "the same object. Evaluation matches predictions to ground truth by IoU and integrates "
            "precision over recall into average precision (AP), averaged over classes into mAP."
        ),
        "why": (
            "The network proposes, the post-processing disposes: the same model can look excellent or "
            "terrible depending on thresholds, and most 'the detector is broken' reports are "
            "actually NMS or coordinate-mapping bugs. Knowing IoU, NMS and matching by hand is also "
            "the only way to read a PR curve, choose an operating point for a product, and explain "
            "why mAP improved while the app got worse."
        ),
        "where": [
            "Counting objects in retail or manufacturing images",
            "Defect detection on a production line",
            "Person and vehicle detection for safety or analytics",
            "Document layout: detecting tables, stamps and text regions",
            "Pre-labelling data for a human annotator to correct",
        ],
        "how": [
            "Resize or letterbox the image to the network's input size and remember the scale and offset.",
            "Run the backbone, neck and detection head; decode raw offsets into (x1, y1, x2, y2, score, class).",
            "Drop predictions below the confidence threshold.",
            "Apply NMS per class: sort by score, keep a box, suppress later boxes with IoU above the threshold.",
            "Map boxes back to the original image coordinates and clip.",
            "Evaluate: match predictions to ground truth greedily by IoU, count TP/FP/FN, build the PR curve and AP per class.",
            "Tune thresholds on a validation set for the product's cost of false positives versus misses - never on the test set.",
        ],
        "tradeoffs": [
            "Confidence threshold: higher precision, lower recall; the right point depends on whether a miss or a false box costs more.",
            "NMS IoU threshold: lower suppresses more duplicates but merges nearby real objects; higher keeps both at the cost of duplicates.",
            "Input resolution: small objects become detectable and latency grows quadratically.",
            "One-stage vs two-stage: faster end to end versus a proposal step that can be more accurate on small objects.",
            "Anchor-based vs anchor-free: anchors encode size priors and add hyperparameters; anchor-free is simpler but can struggle with extreme aspect ratios.",
            "mAP vs a chosen operating point: mAP summarises ranking, the product runs at one threshold.",
            "Per-class vs micro: a rare class with low AP disappears in the average.",
        ],
        "architecture": [
            "image -> letterbox -> backbone (features) -> neck (multi-scale fusion) -> detection head (boxes, objectness, classes)",
            "raw predictions -> decode -> confidence filter -> per-class NMS -> boxes in original coordinates",
            "evaluation: predictions ranked by score -> greedy IoU matching -> TP/FP -> PR curve -> AP per class -> mAP",
        ],
        "worked_example": (
            "Three ground-truth objects (two people, one car) and five predictions. With NMS at 0.5, "
            "the duplicate person box (IoU 0.79 with the higher-scored one) is suppressed: 4 boxes "
            "remain, 3 match, 1 is a false positive, so precision is 0.75 and recall 1.00. Raising the "
            "NMS threshold to 0.8 keeps the duplicate - kept 5, precision 0.60, recall unchanged: the "
            "duplicate is pure precision loss. Now sweep the confidence threshold instead, with NMS "
            "fixed at 0.5: at 0.5 the same 0.75/1.00; at 0.7 two predictions remain, both correct, so "
            "precision 1.00 and recall 0.67; at 0.9 only one remains: precision 1.00, recall 0.33. "
            "Finally a crowd: two real people whose boxes overlap with IoU 0.6. NMS at 0.5 keeps one "
            "(recall 0.5 for that pair), NMS at 0.7 keeps both. There is no threshold that is right for "
            "both the duplicate and the crowd - which is why NMS is a heuristic."
        ),
        "skeleton": """GT = [
    ("person", (10, 10, 50, 50)),
    ("person", (60, 10, 100, 50)),
    ("car", (200, 100, 260, 160)),
]
PRED = [
    ("person", (12, 12, 48, 48), 0.92),
    ("person", (14, 14, 46, 46), 0.81),
    ("person", (62, 12, 98, 48), 0.74),
    ("car", (198, 98, 262, 162), 0.66),
    ("car", (300, 300, 340, 340), 0.55),
]

def iou(a, b):
    # TODO: intersection over union of two boxes
    ...

def nms(predictions, threshold=0.5):
    # TODO: per class, sort by score, suppress overlaps
    ...

def match(kept, ground_truth, threshold=0.5):
    # TODO: greedy one-to-one matching -> tp, fp, fn
    ...

# TODO: report precision/recall for NMS thresholds and confidence thresholds
# TODO: show the crowd case where NMS merges two real people
""",
        "implementation": """GT = [
    ("person", (10, 10, 50, 50)),
    ("person", (60, 10, 100, 50)),
    ("car", (200, 100, 260, 160)),
]
PRED = [
    ("person", (12, 12, 48, 48), 0.92),
    ("person", (14, 14, 46, 46), 0.81),
    ("person", (62, 12, 98, 48), 0.74),
    ("car", (198, 98, 262, 162), 0.66),
    ("car", (300, 300, 340, 340), 0.55),
]


def iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    intersection = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - intersection
    return intersection / union


def nms(predictions, threshold=0.5):
    kept = []
    for label in sorted({p[0] for p in predictions}):
        boxes = sorted((p for p in predictions if p[0] == label), key=lambda p: -p[2])
        for box in boxes:
            if all(iou(box[1], other[1]) < threshold for other in kept if other[0] == label):
                kept.append(box)
    return kept


def match(kept, ground_truth, threshold=0.5):
    used = set()
    tp = 0
    for label, box, _score in sorted(kept, key=lambda p: -p[2]):
        for i, (gt_label, gt_box) in enumerate(ground_truth):
            if i not in used and gt_label == label and iou(box, gt_box) >= threshold:
                used.add(i)
                tp += 1
                break
    return tp, len(kept) - tp, len(ground_truth) - tp


def report(label, kept):
    tp, fp, fn = match(kept, GT)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    print(
        f"{label}: kept {len(kept)} tp {tp} fp {fp} fn {fn} "
        f"precision {precision:.2f} recall {recall:.2f}"
    )


report("NMS 0.5", nms(PRED, 0.5))
report("NMS 0.8", nms(PRED, 0.8))
for confidence in (0.5, 0.7, 0.9):
    report(f"conf {confidence}", [p for p in nms(PRED, 0.5) if p[2] >= confidence])

CROWD_GT = [("person", (0, 0, 40, 80)), ("person", (10, 0, 50, 80))]
CROWD_PRED = [("person", (0, 0, 40, 80), 0.9), ("person", (10, 0, 50, 80), 0.8)]
print("crowd IoU:", round(iou(CROWD_PRED[0][1], CROWD_PRED[1][1]), 3))
print("crowd kept at 0.5:", len(nms(CROWD_PRED, 0.5)))
print("crowd kept at 0.7:", len(nms(CROWD_PRED, 0.7)))""",
        "line_notes": [
            "iou() is the single geometric primitive: matching, NMS and AP all use it.",
            "nms() runs per class: a car box should never suppress a person box, even with high overlap.",
            "Sorting by score is what makes the highest-confidence box win - NMS is greedy, not optimal.",
            "match() is one-to-one: a second box on the same object counts as a false positive, not a second true positive.",
            "report() recomputes precision and recall from counts, so every threshold is comparable in the same units.",
            "The crowd block changes only the NMS threshold: the same boxes are one object or two depending on it.",
        ],
        "expected_output": """NMS 0.5: kept 4 tp 3 fp 1 fn 0 precision 0.75 recall 1.00
NMS 0.8: kept 5 tp 3 fp 2 fn 0 precision 0.60 recall 1.00
conf 0.5: kept 4 tp 3 fp 1 fn 0 precision 0.75 recall 1.00
conf 0.7: kept 2 tp 2 fp 0 fn 1 precision 1.00 recall 0.67
conf 0.9: kept 1 tp 1 fp 0 fn 2 precision 1.00 recall 0.33
crowd IoU: 0.6
crowd kept at 0.5: 1
crowd kept at 0.7: 2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "mAP on the validation set improved, but the app now misses objects and draws duplicates. "
            "Diagnose: (1) evaluate per class and per size bucket - the average can improve while a rare "
            "class collapses; (2) check the coordinate mapping - letterbox padding not undone shifts "
            "every box, and a resize without clipping produces boxes outside the image; (3) check the "
            "class-id mapping between the dataset and the model's label list; (4) sweep the confidence "
            "and NMS thresholds and plot precision/recall - the operating point may be wrong even with "
            "a good model; (5) look at the crowded images specifically, where NMS suppresses real "
            "neighbours. Fixes: correct the mapping, tune thresholds on validation for the product's "
            "cost, use class-aware or soft-NMS for crowds, raise input resolution for small objects. "
            "Never tune on the test set to make the demo look better."
        ),
        "followups": [
            {
                "q": "Explain NMS and when it fails.",
                "a": "Sort boxes by score; keep the best; suppress every remaining box of the same class with IoU above a threshold; repeat. It fails when two real objects overlap more than the threshold - people in a crowd, stacked products, a person hugging someone - because the geometric criterion cannot distinguish a duplicate from a neighbour. Soft-NMS decays scores instead of deleting, and learned NMS or set-based detectors avoid the heuristic; all of them still need a threshold for the product.",
            },
            {
                "q": "What do the confidence and IoU thresholds each change?",
                "a": "Confidence filters how many predictions enter matching: higher means fewer boxes, higher precision, lower recall. The IoU threshold decides both what counts as a correct match and what NMS suppresses: higher means looser matching (more TPs) but more duplicates survive. They interact - mAP is computed across all confidence thresholds with a fixed matching IoU (0.5 for mAP@0.5, averaged 0.5:0.95 for COCO-style mAP), while the app runs at one point.",
            },
            {
                "q": "Why mAP instead of accuracy?",
                "a": "Detection has no clean negative class and the number of predictions varies per image, so accuracy is undefined. AP uses the ranking: sort predictions by score, walk down the list counting TP and FP, and integrate precision over recall. It rewards ranking correct boxes above wrong ones, independent of one threshold. mAP averages AP over classes - and per-class AP is where the bugs hide.",
            },
            {
                "q": "Anchor-based versus anchor-free detection?",
                "a": "Anchor-based heads predict offsets relative to predefined boxes of various sizes and aspect ratios, which encode priors about object shapes and add anchor hyperparameters and assignment rules. Anchor-free heads predict centres or corners directly, with fewer hyperparameters and simpler assignment, but can struggle with extreme aspect ratios and need careful feature-level assignment. Both decode to the same boxes and go through the same NMS - the difference is in the training signal, not the interface.",
            },
            {
                "q": "How do you handle small objects?",
                "a": "Increase input resolution, use a feature pyramid with high-resolution levels, tile large images into overlapping crops (SAHI-style), or train on crops rather than the full frame. Every option costs compute or introduces duplicates at tile borders that need merging. Measure AP per size bucket first - 'small objects' is a hypothesis until the bucket says so.",
            },
        ],
        "spoken_answer": (
            "A one-stage detector predicts boxes, objectness and class scores densely in one pass. "
            "Post-processing decides the output: decode to image coordinates, filter by confidence, "
            "then per-class NMS. NMS is greedy - sort by score, keep the best, suppress same-class "
            "boxes with high IoU - and it fails exactly when real objects overlap like a crowd. "
            "Evaluation matches predictions to ground truth one-to-one at an IoU threshold and builds a "
            "PR curve per class; mAP summarises the ranking, while the product runs at one operating "
            "point, so both matter. In the demo the same model gives precision 0.75 at NMS 0.5, 0.60 at "
            "0.8, and a confidence sweep trades recall from 1.0 down to 0.33. When mAP improves and "
            "the app worsens I check coordinate mapping, class mapping, per-class AP and thresholds "
            "before blaming the network."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py band_for uses fixed thresholds (85 high, 70 approval by default). How is that the same problem as a confidence threshold?",
                "a": "A threshold converts a continuous score into a decision, and the right cut depends on the cost of each error. In detection a miss and a false box cost differently; here an auto-prepared application versus one needing review cost differently. The thresholds are configurable (min_score_to_autosubmit, min_score_to_prepare) precisely because they are policy, not fact - and they must be tuned on evidence, like NMS and confidence.",
            },
            {
                "q": "app/domain/matching.py persists the band and app/pipeline.py branches on it (auto, approval, manual). Why is the band stored rather than recomputed at read time?",
                "a": "Because the decision must be reproducible and auditable: the band that drove an action is part of the record, and a later threshold change must not silently rewrite history. It is the same reason a detector's operating point should be logged with its predictions - the boxes without the threshold cannot be explained. The stored band also lets the approval workflow query pending items without re-scoring everything.",
            },
            {
                "q": "app/coach/skills.py TOPIC_KEYWORDS maps 'computer_vision' to words like image, convolution, detection, segmentation, ocr. This is a keyword detector - what are its false positives and false negatives?",
                "a": "A false positive is a listing that mentions 'image' or 'detection' without being a vision role (an image-processing library mention in a web job, say); a false negative is a genuine vision role described with words not in the list ('multimodal perception', 'LiDAR'). The list trades recall for precision, and the same trade-off appears in YOLO's confidence threshold. The honest fix is the same: measure on labelled examples, inspect the errors, and extend or weight the vocabulary rather than adding every synonym you can think of.",
            },
            {
                "q": "app/discovery/verification.py marks a listing expired on marker text and unverified on anti-bot markers. Why not treat both as failure?",
                "a": "Because the consequences differ. A false 'expired' discards a real job; a false 'unverified' only asks a human to check. The code encodes that asymmetry in the statuses: expired for HTTP 404/410 or explicit 'no longer accepting' text, unverified for 401/403/429, server errors and CAPTCHA pages. That is a cost-sensitive detector design - the same reason a medical screen and a spam filter choose different operating points.",
            },
            {
                "q": "app/coach/coverage.py lists YOLO and OpenCV as computer-vision skills, yet this repo has no detector. What should that tell you about the project drill?",
                "a": "That the repo is a job-and-interview agent, not a vision system: the vision content is curriculum, and this lesson's runnable code is the detector. The honest framing is to say so rather than invent a repo file that does not exist. The connections that are real are the decision-threshold ones above - bands, keyword matching, verification statuses - and the lesson's NMS demo carries the detection mechanics.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then lower the NMS threshold to 0.3 and predict which row "
            "changes. Finally change the last car prediction to a person box and explain the precision "
            "and recall you expect before running."
        ),
        "common_errors": [
            "Evaluating with a different IoU threshold than you report",
            "Forgetting to undo letterbox padding when mapping boxes back",
            "Running NMS across classes instead of per class",
            "Tuning confidence and NMS thresholds on the test set",
            "Reporting mAP without per-class AP and support",
            "Counting a duplicate box on the same object as a second true positive",
        ],
        "modifications": [
            "Add a soft-NMS variant that decays instead of deleting overlapping boxes.",
            "Implement AP for one class from the ranked predictions and show how one score swap changes it.",
            "Add a per-class precision/recall report and a size-bucket split.",
        ],
        "challenge": (
            "Implement all-point average precision for the car class from the ranked predictions. "
            "Then move one false positive above a true positive in the ranking and show exactly how "
            "AP changes - the effect mAP hides in a single number."
        ),
        "interview": [
            {"q": "Explain NMS and its failure with crowded objects.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do confidence and IoU thresholds affect precision and recall?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is mAP and why is it preferred over accuracy?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "rl-rlhf": {
        "depth": "full",
        "intro": (
            "In one sentence: RLHF turns human comparisons into a learned reward model and then optimises a policy against it with a KL leash to a reference model - and the leash is the only thing standing between you and reward hacking. This lesson trains a tiny Bradley-Terry reward on one preference, shows it latching onto length, and measures what beta does to true quality."
        ),
        "what": (
            "Reinforcement learning from human feedback: collect pairwise comparisons ('A is "
            "better than B'), fit a reward model with a Bradley-Terry objective, then optimise a "
            "language policy with RL (usually PPO) to maximise reward minus a KL penalty against a "
            "frozen reference policy. The reward model is a proxy for human preference; the KL term "
            "keeps the policy near the distribution the reward was trained on. DPO later replaced the "
            "explicit RL loop with a direct preference loss."
        ),
        "why": (
            "Some qualities - helpfulness, tone, safety - are easier to compare than to write as a "
            "loss function. A reward model turns comparisons into a scalar signal that RL can "
            "optimise, and the KL anchor prevents the policy from exploiting regions of the reward "
            "model's error, where reward is high but humans disagree. Without the anchor you optimise "
            "the proxy, not the preference: that is reward hacking, and it is measurable - reward "
            "rises while human ratings fall."
        ),
        "where": [
            "Assistant alignment: helpfulness, tone and safety preferences",
            "Summarisation tuned to human quality judgements",
            "Style and format adaptation where comparisons are cheap",
            "Recommendation and ranking from implicit feedback",
            "Any system where the objective is easier to demonstrate than to specify",
        ],
        "how": [
            "Collect comparisons from diverse annotators on representative prompts; keep a held-out pair set.",
            "Train the reward model with the Bradley-Terry loss: -log sigmoid(r(chosen) - r(rejected)).",
            "Check reward accuracy on held-out pairs and inspect what features the reward correlates with (length, formatting).",
            "Initialise the policy from a supervised fine-tune and freeze a reference copy.",
            "Sample responses, score them, and update with PPO on reward - beta * KL(policy || reference).",
            "Monitor KL, response length, reward and - most importantly - human ratings on fresh samples.",
            "Tune beta and stop when human ratings stop improving, not when reward stops improving.",
            "Evaluate on held-out preferences, side-by-side human win rates, and slices (safety, factuality, length).",
        ],
        "tradeoffs": [
            "Beta: a strong leash prevents hacking but limits improvement; a weak one improves the proxy fast and drifts.",
            "Reward model capacity: a simple model is stable but misses preferences; a large one fits noise and is easier to hack.",
            "Human labels: more annotators reduce variance and add disagreement; a single annotator encodes one taste.",
            "PPO complexity vs DPO: PPO needs a reward model, sampling and many moving parts; DPO is simpler but offline and cannot explore.",
            "Online vs offline preferences: fresh samples target current policy errors but cost annotation; fixed data is cheaper and stale.",
            "Length and style biases: the reward learns them because annotators are influenced by them - control them or the policy optimises them.",
            "Compute: RLHF is expensive; LoRA on the policy and a small reward model make it tractable.",
        ],
        "architecture": [
            "prompts -> policy -> candidate responses -> human comparisons -> preference dataset",
            "preferences -> Bradley-Terry reward model -> scalar reward",
            "policy + frozen reference -> PPO: maximise reward - beta * KL -> updated policy",
            "evaluation: held-out preference accuracy + human win rate + safety and length slices",
        ],
        "worked_example": (
            "One comparison says A (quality 0.8, length 10) beats B (quality 0.6, length 6). The "
            "Bradley-Terry gradient is proportional to the feature difference, (0.2, 4), so after "
            "training the weights are quality 0.10 and length 1.95 - the length weight is about twenty "
            "times larger, and the reward model mostly learned 'longer is better'. The resulting "
            "rewards are A 19.55, B 11.74 and C 38.97, where C is a low-quality but very long response "
            "(quality 0.2, length 20). With beta 0.1 the optimal policy puts all mass on C: proxy "
            "reward is maximal and true quality is 0.1, versus 0.571 for the reference. Beta 1.0 "
            "gives a mixed policy with true quality 0.269; beta 5.0 stays close to the reference "
            "(KL 0.021) and reaches 0.512. That is the whole argument for the KL term in three lines."
        ),
        "skeleton": """import math

FEATURES = {"A": (0.8, 10.0), "B": (0.6, 6.0), "C": (0.2, 20.0)}  # (quality, length)
TRUE_QUALITY = {"A": 1.0, "B": 0.6, "C": 0.1}
REFERENCE = {"A": 0.34, "B": 0.33, "C": 0.33}

w = [0.0, 0.0]
# TODO: Bradley-Terry updates on the preference A > B

reward = {...}
# TODO: standardise rewards

def policy(beta):
    # TODO: pi(a) proportional to reference(a) * exp(r(a) / beta)
    ...

def kl(p):
    # TODO: sum p * log(p / reference)
    ...

# TODO: print the weights and the policy at beta 0.1, 1.0, 5.0
""",
        "implementation": """import math

# Features (quality, length) and the TRUE quality a human would judge.
FEATURES = {"A": (0.8, 10.0), "B": (0.6, 6.0), "C": (0.2, 20.0)}
TRUE_QUALITY = {"A": 1.0, "B": 0.6, "C": 0.1}
REFERENCE = {"A": 0.34, "B": 0.33, "C": 0.33}

# One human comparison: A was preferred over B. Bradley-Terry reward model.
w = [0.0, 0.0]
winner, loser = FEATURES["A"], FEATURES["B"]
for _ in range(300):
    diff = [a - b for a, b in zip(winner, loser)]
    margin = w[0] * diff[0] + w[1] * diff[1]
    probability = 1 / (1 + math.exp(-margin))
    for i in range(2):
        w[i] += 0.5 * (1 - probability) * diff[i]

reward = {name: w[0] * q + w[1] * length for name, (q, length) in FEATURES.items()}
mean = sum(reward.values()) / len(reward)
spread = (sum((value - mean) ** 2 for value in reward.values()) / len(reward)) ** 0.5
standard = {name: (value - mean) / spread for name, value in reward.items()}

print(f"reward weights: quality={w[0]:.2f} length={w[1]:.2f}")
print("rewards:", {k: round(v, 2) for k, v in reward.items()})


def policy(beta):
    scores = {name: math.log(REFERENCE[name]) + standard[name] / beta for name in REFERENCE}
    top = max(scores.values())
    total = sum(math.exp(value - top) for value in scores.values())
    return {name: math.exp(value - top) / total for name, value in scores.items()}


def kl(p):
    return round(sum(p[n] * math.log(p[n] / REFERENCE[n]) for n in p), 3)


def true_quality(p):
    return round(sum(p[n] * TRUE_QUALITY[n] for n in p), 3)


for beta in (0.1, 1.0, 5.0):
    p = policy(beta)
    shown = {name: round(value, 3) for name, value in p.items()}
    print(f"beta {beta}: policy {shown} kl {kl(p)} true quality {true_quality(p)}")""",
        "line_notes": [
            "The reward model has two features, so the weight ratio is all that matters for ranking - and the ratio is the feature-difference ratio.",
            "The Bradley-Terry update pushes the margin between the chosen and rejected response up; it never sees C.",
            "Standardising the reward keeps beta interpretable across reward scales - only differences over beta matter.",
            "policy(beta) is the exact optimum of reward - beta*KL, so no PPO loop is needed to show the trade-off.",
            "kl(p) measures how far the policy moved from the reference - the quantity the leash controls.",
            "true_quality(p) is the human check the reward model cannot see; it is what decides whether the optimisation was good.",
        ],
        "expected_output": """reward weights: quality=0.10 length=1.95
rewards: {'A': 19.55, 'B': 11.74, 'C': 38.97}
beta 0.1: policy {'A': 0.0, 'B': 0.0, 'C': 1.0} kl 1.109 true quality 0.1
beta 1.0: policy {'A': 0.147, 'B': 0.072, 'C': 0.78} kl 0.438 true quality 0.269
beta 5.0: policy {'A': 0.312, 'B': 0.264, 'C': 0.425} kl 0.021 true quality 0.512""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Reward climbs every PPO step while human ratings in a weekly side-by-side fall. That is "
            "reward hacking, and the first move is to prove it: plot reward against held-out human "
            "preference, inspect the correlation between reward and response length or formatting, "
            "and measure reward-model accuracy on fresh pairs. Diagnose in order: (1) is the reward "
            "model wrong (held-out accuracy low, length correlation high)? (2) is the policy exploiting "
            "it (KL exploding, responses longer and more formulaic)? (3) is the evaluation stale or the "
            "annotators unrepresentative? Fixes: retrain the reward model with more diverse comparisons "
            "and length control, raise beta or stop earlier, add a length penalty, and re-evaluate on "
            "fresh human pairs before claiming improvement. Never tune PPO until reward stops rising - "
            "that is the definition of over-optimising the proxy."
        ),
        "followups": [
            {
                "q": "Why the KL penalty?",
                "a": "The reward model is accurate near the data it was trained on and arbitrary elsewhere. Without a leash, the policy searches for the reward model's errors - it finds inputs that score high but that humans never saw or would dislike. KL(policy || reference) penalises moving far from the reference distribution, keeping the policy in the region where the reward is trustworthy. Beta sets how much proxy improvement you trade for staying honest; too large and you barely move, too small and you hack.",
            },
            {
                "q": "Why not just optimise the reward model to convergence?",
                "a": "Because the reward model is not the objective - human preference is. Optimising a proxy to convergence finds its worst errors, by construction. In the demo, the reward model gives C the highest score although it has the lowest true quality, because it learned length; with beta 0.1 the policy puts all mass on C and true quality falls to 0.1 from the reference's 0.571. The convergence point of the proxy is the failure point of the real objective.",
            },
            {
                "q": "RLHF versus DPO?",
                "a": "DPO reparameterises the KL-constrained reward objective so that the optimal policy can be expressed directly from the preference data, and trains with a classification-style loss - no separate reward model, no sampling loop, more stable and cheaper. RLHF with PPO can sample fresh responses from the current policy and get new comparisons (online), which can explore beyond the fixed dataset; DPO is offline and limited to the pairs you collected. In practice DPO is often the first choice, and PPO when you need online data or a reusable reward model.",
            },
            {
                "q": "How do you evaluate an RLHF model?",
                "a": "On held-out human preferences (win rate against the reference and the SFT baseline), not on proxy reward. Add side-by-side human review on fresh prompts, slices for safety and factuality, and a length check - a model can win preferences by being longer. Track KL and reward during training as diagnostics, not as goals. If the annotators are the same ones who produced the training data, hold out some of them too.",
            },
            {
                "q": "What biases does a reward model learn?",
                "a": "Whatever correlates with the comparisons: length, confident formatting, politeness, sycophancy, the annotator's dialect or taste, position bias in how pairs are shown. In the demo a single comparison with a length difference twenty times the quality difference produces a reward model dominated by length. Mitigations: swap pair order, control for length, collect diverse annotators, audit reward on controlled pairs, and keep a human evaluation that the policy cannot optimise.",
            },
        ],
        "spoken_answer": (
            "RLHF has three stages: collect human comparisons, fit a reward model with a "
            "Bradley-Terry loss, then optimise a policy against that reward with a KL penalty to a "
            "reference model. The reward is a proxy, so the KL term is not a detail - it keeps the "
            "policy where the reward is trustworthy and prevents reward hacking. In the toy demo, one "
            "preference A over B yields a reward model that weights length twenty times more than "
            "quality; with beta 0.1 the policy collapses onto a long, low-quality response and true "
            "quality drops to 0.1, while beta 5 keeps it near the reference and quality at 0.512. So I "
            "monitor reward, KL and length during training, but I decide with held-out human "
            "preferences and slices. If reward rises and human ratings fall, the reward model is the "
            "problem, not the optimiser."
        ),
        "project_drill": [
            {
                "q": "app/tracking/service.py records approvals (status pending, approved or rejected, decided_by, note) for prepared applications. Is that RLHF?",
                "a": "No, and the distinction is the lesson. It is preference data: a human looked at an artifact and decided. But no reward model is trained from it and no policy is updated - the approval is a hard gate that blocks or allows an action. RLHF would take many such decisions, fit a reward, and change the system's behaviour with a KL leash. The approvals table is exactly the dataset you would start from, which is why calling it 'RLHF' would be sloppy rather than completely wrong.",
            },
            {
                "q": "app/domain/scoring.py computes a weighted score (skills 30%, education 15%, experience 15%, projects 20%, location 10%, opportunity 10%). Is that a reward model?",
                "a": "It is a hand-specified reward: a scalar objective with explicit weights, not one learned from preferences. That makes it transparent and stable, and also encodes the author's assumptions - salary disclosure earns points in the opportunity component, for instance. If you replaced the weights with a model trained on recruiter decisions, you would have a learned reward with all the hacking risk of this lesson: the policy (here, the ranking) would start optimising the proxy features rather than the outcome.",
            },
            {
                "q": "app/pipeline.py routes scores in the 70-84 approval band to a human. How does that relate to the KL anchor?",
                "a": "It is a deployment-level leash: where the proxy is uncertain, a human decides instead of the score. The band is the region between 'confident enough to automate' (85+) and 'not worth it' (<70), and the human is the reference policy that the system is not allowed to drift from without review. In RLHF terms it bounds how much the automated decision can exploit the reward's blind spots; operationally it also produces the preference data you would need to improve the reward later.",
            },
            {
                "q": "app/coach/evaluation.py bounds the LLM's dimension nudge to 12 points and recomputes the final score from WEIGHTS. Why is that a leash rather than a reward model?",
                "a": "Because the learned component (the LLM) cannot set the objective - it can only adjust within a band around the rubric, and the final score is recomputed deterministically from the weighted dimensions. That is structurally like beta: the proxy is allowed to improve the answer but not to drag the system into a region the reference (the rubric) would rate as gaming. The code's comment says the LLM cannot rescue a thin answer, which is the same statement as 'the KL anchor prevents exploitation'.",
            },
            {
                "q": "app/materials/truthfulness.py fails invented experience and unknown emails in generated documents. How is that an anti-reward-hacking guard?",
                "a": "The document generator is optimising for a plausible, persuasive artifact, and the easiest way to improve that proxy is to invent impressive numbers or a contact detail. The truth check is the human-side evaluation that the generator cannot optimise: it compares claims against the profile and fails the ones that exceed it. It is the same pattern as held-out human ratings in RLHF - a check outside the optimised objective that catches the proxy being gamed.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then set beta to 0.01 and to 20 and predict both the policy and "
            "the true quality before running. Finally change TRUE_QUALITY for C to 1.0 - does the "
            "policy change? Explain why the reward model cannot know."
        ),
        "common_errors": [
            "Treating the reward model as the true objective",
            "Running PPO without a frozen reference policy",
            "Judging progress by proxy reward instead of human evaluation",
            "Ignoring length or formatting bias in the reward",
            "Using the same preference pairs for training and evaluation",
            "Blaming PPO instability when the reward model is the problem",
        ],
        "modifications": [
            "Add a second comparison B > C and re-run: how do the weights and the beta-0.1 policy change?",
            "Add a length penalty to the reward and show the effect on true quality at beta 0.1.",
            "Implement the DPO-style loss for the same preference pair and compare the implied policy.",
        ],
        "challenge": (
            "Implement length-controlled reward: residualise length out of the features (or add an "
            "explicit length penalty), retrain on the same preference, and show that the beta-0.1 "
            "policy's true quality improves while the proxy reward drops. Explain the trade-off."
        ),
        "interview": [
            {"q": "Why the KL penalty in RLHF?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate an aligned model?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "RLHF versus DPO - when would you use each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
