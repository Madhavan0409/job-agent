"""Deep-topic blueprints, batch BN: evaluation, precision and limits in ML systems.

Six full-depth entries from the deep-learning, NLP and computer-vision
tracks: deep-learning evaluation, mixed-precision training, extractive
question answering, transformer variants, OCR/document understanding and
privacy/fairness in vision. Each follows the hand-written format: the
mechanism, real trade-offs, a runnable lesson with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "dl-evaluation": {
        "depth": "full",
        "intro": (
            "In one sentence: a model is only as good as the metric and the slice you report, "
            "and accuracy alone hides both. This lesson computes a confusion matrix by hand, "
            "shows why 0.58 accuracy can sit below a 0.67 do-nothing baseline while the ranking "
            "is still useful, and separates per-class F1, PR-AUC, calibration and per-slice "
            "recall on the same twelve predictions."
        ),
        "what": (
            "Model evaluation is estimating how a trained model will behave on data it has not "
            "seen: choosing a split, choosing a metric that matches the cost of errors, and "
            "inspecting the errors rather than only the aggregate. The metric is a summary of a "
            "confusion matrix at a threshold; a probability model also has a ranking and a "
            "calibration, which are different things from its accuracy."
        ),
        "why": (
            "A single accuracy number is easy to optimise and easy to fool. With imbalanced "
            "classes the majority class dominates: predicting nothing positive can beat a real "
            "model. Accuracy also hides which class fails and at what threshold. Interviewers and "
            "production both care about the failure mode: a missed positive (recall) costs more "
            "than a false alarm in some domains and less in others. Evaluating per class, per "
            "slice and per threshold is what turns 'the model is worse' into a decision."
        ),
        "where": [
            "Model selection: comparing two checkpoints on the same held-out set",
            "Release gates: a per-slice regression check before shipping",
            "Triage: choosing a threshold from the cost of false negatives vs false positives",
            "Monitoring: calibration drift after the input distribution changes",
            "Error analysis: reading the misclassified examples to find label noise or leakage",
        ],
        "how": [
            "Split once into train, validation and test; never tune on test.",
            "Get predictions - labels at a threshold, or scores/probabilities for ranking.",
            "Build the confusion matrix: TP, FP, FN, TN per class.",
            "Derive precision (of the flagged, how many were right), recall (of the true ones, how many were found) and F1.",
            "Average deliberately: macro treats classes equally, micro pools counts, weighted follows support.",
            "Measure ranking separately from the threshold with a precision-recall curve and average precision.",
            "Check calibration: when the model says 0.7, how often is it right?",
            "Slice by group, length, source or any field that could hide a failure.",
            "Read the actual errors before changing the model; pick the threshold from costs.",
        ],
        "tradeoffs": [
            "Accuracy vs F1: accuracy is readable but dominated by the majority class; F1 focuses on the positive class.",
            "Macro vs micro: macro exposes a rare class, micro is dominated by frequent classes (and equals accuracy for single-label).",
            "PR-AUC vs ROC-AUC: PR is pessimistic and informative when positives are rare; ROC is optimistic under the same imbalance.",
            "Ranking vs calibration: a model can order correctly and still be badly calibrated; triage needs calibration, search needs ranking.",
            "Held-out test vs cross-validation: a single split is cheap but noisy on small data; k-fold is stable but k times the compute.",
            "More slices give more insight but smaller groups, so each estimate is noisier and multiple comparisons produce false alarms.",
        ],
        "architecture": [
            "data: train / validation / test, split before any preprocessing that learns from data",
            "predictions: scores from the model, labels after applying a threshold",
            "metric layer: confusion matrix -> per-class P/R/F1 -> macro/micro -> PR curve and AP -> calibration bins",
            "slice layer: the same metrics recomputed per group, with support counts",
            "decision layer: threshold chosen from validation costs, then one final read on test",
            "error layer: the misclassified rows, sorted by confidence, read by a human",
        ],
        "worked_example": (
            "Twelve examples, four positive. At threshold 0.5 the model flags five, of which two "
            "are right: precision 0.40, recall 0.50, F1 0.44, accuracy 0.58. The all-negative "
            "baseline scores 0.67, so accuracy says the model is worse than doing nothing - yet "
            "average precision is 0.65, because the positives are ranked near the top. Slice B "
            "holds one positive and the model misses it: recall 0.00, invisible in the aggregate "
            "0.50. The 0.5-plus score bucket averages 0.71 confidence but only 40% are positive, "
            "so the high-confidence answers are overconfident. Lowering the threshold to 0.30 "
            "raises recall to 1.00 at precision 0.44."
        ),
        "skeleton": """truth = [1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0]
score = [0.9, 0.8, 0.7, 0.6, 0.55, 0.45, 0.4, 0.35, 0.3, 0.2, 0.1, 0.05]
group = ["A"] * 6 + ["B"] * 6

def prf(truth, pred, label=1):
    # TODO: count tp, fp, fn and return precision, recall, f1
    ...

def average_precision(truth, score):
    # TODO: sort by score, accumulate precision at each hit, divide by positives
    ...

def calibration(truth, score, edges=(0.0, 0.5, 1.01)):
    # TODO: per bin, print count, mean confidence and actual positive rate
    ...

pred = [int(s >= 0.5) for s in score]
# TODO: print accuracy, majority baseline, per-class metrics, macro F1,
#       average precision, calibration, per-slice metrics, two thresholds
""",
        "implementation": """truth = [1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0]
score = [0.9, 0.8, 0.7, 0.6, 0.55, 0.45, 0.4, 0.35, 0.3, 0.2, 0.1, 0.05]
group = ["A"] * 6 + ["B"] * 6


def prf(truth, pred, label=1):
    tp = sum(t == label and p == label for t, p in zip(truth, pred))
    fp = sum(t != label and p == label for t, p in zip(truth, pred))
    fn = sum(t == label and p != label for t, p in zip(truth, pred))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def average_precision(truth, score):
    order = sorted(range(len(score)), key=lambda i: -score[i])
    hits, total = 0, 0.0
    for rank, i in enumerate(order, 1):
        if truth[i]:
            hits += 1
            total += hits / rank
    return total / sum(truth)


def calibration(truth, score, edges=(0.0, 0.5, 1.01)):
    rows = []
    for low, high in zip(edges, edges[1:]):
        idx = [i for i, s in enumerate(score) if low <= s < high]
        if idx:
            confidence = sum(score[i] for i in idx) / len(idx)
            accuracy = sum(truth[i] for i in idx) / len(idx)
            rows.append((len(idx), confidence, accuracy))
    return rows


pred = [int(s >= 0.5) for s in score]
precision, recall, f1 = prf(truth, pred)
neg_precision, neg_recall, neg_f1 = prf(truth, pred, label=0)
accuracy = sum(t == p for t, p in zip(truth, pred)) / len(truth)
print(f"accuracy: {accuracy:.2f}")
print(f"majority baseline: {max(sum(truth), len(truth) - sum(truth)) / len(truth):.2f}")
print(f"precision: {precision:.2f} recall: {recall:.2f} f1: {f1:.2f}")
print(f"macro f1: {(f1 + neg_f1) / 2:.2f}")
print(f"average precision: {average_precision(truth, score):.2f}")
for n, confidence, acc in calibration(truth, score):
    print(f"calibration n={n}: confidence={confidence:.2f} accuracy={acc:.2f}")
for name in ("A", "B"):
    idx = [i for i, g in enumerate(group) if g == name]
    p, r, _ = prf([truth[i] for i in idx], [pred[i] for i in idx])
    print(f"slice {name}: precision={p:.2f} recall={r:.2f}")
for threshold in (0.5, 0.3):
    p, r, _ = prf(truth, [int(s >= threshold) for s in score])
    print(f"threshold {threshold:.2f}: precision={p:.2f} recall={r:.2f}")
""",
        "line_notes": [
            "The threshold (0.5) is a decision, not part of the model: every metric below changes when it moves.",
            "`prf` is written once and reused for the positive class, the negative class and each slice - the same arithmetic everywhere.",
            "Average precision walks the ranking and rewards each positive found early; it never looks at a threshold.",
            "The calibration bins compare mean confidence with the actual positive rate: the gap is the miscalibration.",
            "The slice loop recomputes the same metrics on a subset - that is the whole idea of slice-based evaluation.",
            "The final loop re-runs the metrics at two thresholds, which is why a single number should never be reported without its operating point.",
        ],
        "expected_output": """accuracy: 0.58
majority baseline: 0.67
precision: 0.40 recall: 0.50 f1: 0.44
macro f1: 0.56
average precision: 0.65
calibration n=7: confidence=0.26 accuracy=0.29
calibration n=5: confidence=0.71 accuracy=0.40
slice A: precision=0.40 recall=0.67
slice B: precision=0.00 recall=0.00
threshold 0.50: precision=0.40 recall=0.50
threshold 0.30: precision=0.44 recall=1.00""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A teammate reports that the new model is worse: accuracy fell from 0.67 to 0.58, and "
            "wants to roll back. First check that both numbers come from the same test set and the "
            "same threshold - a comparison across different splits is meaningless. Then print the "
            "confusion matrix and the class balance: 0.58 against a 0.67 majority baseline says the "
            "threshold is bad, not necessarily the model. Look at the ranking (average precision "
            "0.65) and the slices (B recall is zero) before touching anything. Check calibration: "
            "the high-confidence bucket is only 40% positive. Only then decide: if the old model "
            "was tuned on this test set, the comparison is contaminated; if not, pick a threshold "
            "on validation and re-measure. Never 'fix' the number by tuning the threshold on test."
        ),
        "followups": [
            {
                "q": "Why is accuracy misleading when the classes are imbalanced?",
                "a": "Because the majority class dominates the count. In the lesson the all-negative baseline already scores 0.67, and the model's 0.58 is worse - while its ranking is clearly informative (AP 0.65). Accuracy at one threshold mixes two questions, ranking and operating point, and answers neither well. Report per-class precision and recall, PR-AUC, and the threshold you used.",
            },
            {
                "q": "When would you prefer PR-AUC over ROC-AUC?",
                "a": "When the positive class is rare and expensive to miss, because precision-recall focuses on the positives: it is pessimistic exactly where it should be. ROC-AUC stays optimistic under heavy imbalance because the huge negative class keeps the false-positive rate low. Fraud, disease screening and shortlisting are PR cases; balanced classes or when both errors matter equally favour ROC.",
            },
            {
                "q": "What is the difference between macro, micro and weighted F1?",
                "a": "Macro averages the per-class F1 with equal weight, so a rare class counts as much as the majority - it exposes the rare class. Micro pools the counts before dividing, which for single-label multiclass equals accuracy. Weighted averages by class support, so it sits between the two and follows the majority. Choose by which failure you care about, and say which one you reported.",
            },
            {
                "q": "How do you choose the decision threshold?",
                "a": "From costs, on validation data: write down what a false negative costs relative to a false positive (a missed fraud can be 5x a false alarm), sweep the threshold on the precision-recall curve, and pick the point that minimises expected cost. Report the full curve, not just the chosen point, and never tune it on the test set - that is leakage and the final number becomes optimistic.",
            },
            {
                "q": "Why per-slice metrics, and what can go wrong with them?",
                "a": "An aggregate can improve while a subgroup gets worse - slice B has recall 0.00 while the overall recall is 0.50. The risks: slices are small, so estimates are noisy; testing many slices produces false alarms; and the slice attribute may be sensitive or unlawful to collect. So report support counts and confidence intervals, decide in advance which slices are actionable, and keep sensitive attributes out of the decision path.",
            },
        ],
        "spoken_answer": (
            "I evaluate a model at three levels. First the operating point: a confusion matrix, then "
            "per-class precision, recall and F1, and always the majority baseline next to accuracy, "
            "because on imbalanced data accuracy is dominated by the negative class. Second the "
            "ranking: average precision from the precision-recall curve, which is threshold-free, and "
            "calibration bins to see whether a 0.7 score really means 70 percent. Third the slices: I "
            "recompute the same metrics per group and read the actual errors. In this lesson the "
            "model has 0.58 accuracy, below the 0.67 baseline, but AP 0.65 and a bad threshold - so "
            "the fix is the operating point and slice B, not a rollback. I pick the threshold from "
            "costs on validation and never tune on test."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py scores answers with five weighted dimensions (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10). Why a weighted average instead of a flat mean?",
                "a": "The weights encode the product's judgement of what matters: technical correctness dominates, but clarity and structure still move the score. A flat mean would let good formatting compensate for a technically wrong answer. It is the same choice as macro vs weighted F1 - the average is a policy, not a neutral fact - so it should be explicit and documented.",
            },
            {
                "q": "evaluate_answer computes the weighted sum and then applies caps: under 15 words caps at 25, under 35 at 55, missing expected concepts at 60, keyword-stuffing at 65, no example under 80 words at 75. Why cap instead of subtracting points?",
                "a": "A weighted average can hide a fatal flaw: a fluent, well-structured answer with no mechanism or example still collects clarity and structure points. A cap is a hard gate that says 'cannot be trusted above this', like a minimum-recall constraint on a classifier. It also keeps the score interpretable: 55 means the answer was thin, not that five small penalties happened to add up.",
            },
            {
                "q": "app/coach/judge.py asks the model for one verdict per reference point (correct, wrong or missing) instead of one overall score. Why?",
                "a": "Per-point verdicts are checkable: each one names the claim it judges, so a human can agree or disagree locally, and the missing points become the follow-up. One aggregate number is unverifiable and rewards fluency. It is the evaluation equivalent of reporting per-class metrics instead of accuracy - the aggregate hides which part failed.",
            },
            {
                "q": "In _refine_with_llm the LLM can move each dimension by at most 12 points, and the result is 0.6 rubric + 0.4 bounded LLM value; the final score is always recomputed from the dimensions. Why bound the model?",
                "a": "LLM scores are noisy, position-sensitive and can be talked up by a confident answer. Bounding the change keeps the deterministic rubric in control: the model can polish wording and nudge a score, but it cannot rescue an answer the rubric found thin. Recomputing the final score from the dimensions means there is exactly one scoring formula no matter who contributed.",
            },
            {
                "q": "app/coach/coverage.py matches topic names with _token_match (exact, or prefix match when both words are at least four characters) rather than exact equality. What is the evaluation trade-off?",
                "a": "Prefix matching raises recall for morphology - 'cluster' matches 'clustering', 'normalise' matches 'normalisation' - at the risk of false positives on short or unrelated words, which is why the length guard exists and GENERIC words are ignored. It is still a lexical metric: a correct paraphrase with different vocabulary is missed. Knowing that limit is why coverage is used for curriculum mapping, not as the only judge of answer quality.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then move the threshold from 0.5 to 0.3 in the "
            "`pred` line only, predict every metric that will change, and re-run. Then add a third "
            "slice of two examples and explain why its recall is noisy."
        ),
        "common_errors": [
            "Reporting one accuracy number on imbalanced data",
            "Tuning the threshold on the test set",
            "Comparing two models on different splits or different thresholds",
            "Letting the average hide a regression in one slice",
            "Treating a probability as a decision without choosing a threshold",
            "Using macro and micro F1 interchangeably without saying which",
        ],
        "modifications": [
            "Change the threshold to 0.3 and re-read precision/recall - which metric moves most?",
            "Flip one label and see which of accuracy, F1 and average precision changes.",
            "Add a third slice with one positive and observe how unstable its recall is.",
            "Compute ROC-AUC and compare its optimism with average precision on the same data.",
        ],
        "challenge": (
            "Build a small evaluation report for a binary classifier: per-class metrics, average "
            "precision, calibration bins and a slice table with support counts. Then choose a "
            "release threshold from a stated cost ratio (a missed positive costs five times a false "
            "alarm), justify it from validation data, and write one paragraph on what would make "
            "you distrust the result."
        ),
        "interview": [
            {"q": "How do you evaluate an imbalanced classifier?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you choose between precision and recall?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What would make you distrust a 99% accuracy result?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-gpu-training": {
        "depth": "full",
        "intro": (
            "In one sentence: a GPU is a throughput machine, and mixed precision buys that "
            "throughput by doing the forward and backward passes in half precision while keeping "
            "the master weights, the loss and the optimizer state in fp32 - with loss scaling to "
            "stop small gradients from underflowing to zero. This lesson shows the fp16 range "
            "limits, the underflow, the overflow that dynamic scaling catches, and a tiny training "
            "loop that skips three overflowed steps before converging."
        ),
        "what": (
            "GPU training is running the model's matrix operations on a device with thousands of "
            "parallel lanes and high memory bandwidth, in batches large enough to keep it busy. "
            "Mixed precision is the practice of using fp16 (or bf16) for the cheap, parallel parts "
            "and fp32 where range or accumulation matters: the master weights, the loss, the "
            "optimizer state and the final reduction."
        ),
        "why": (
            "fp16 halves memory traffic and activates tensor cores that multiply fp16 inputs and "
            "accumulate in fp32, often giving a large speedup and letting a bigger batch fit. The "
            "catch is range: fp16 tops out at 65504 and its smallest normal is about 6.1e-5, so a "
            "gradient of 1e-8 becomes zero and a large one becomes inf. Loss scaling and fp32 "
            "master weights are the mechanisms that make half precision safe. Without them you "
            "get silently dead gradients or NaN weights; with them the same code trains."
        ),
        "where": [
            "Fine-tuning a model on one consumer GPU",
            "Training with tensor cores and large batches",
            "Batched inference where memory, not latency, is the limit",
            "Debugging NaN losses after enabling automatic mixed precision",
            "Profiling a GPU that is underutilised because the data loader cannot keep up",
        ],
        "how": [
            "The GPU executes thousands of threads at once; a matmul becomes many parallel multiply-adds, so utilisation comes from large, regular batches.",
            "Tensor cores take fp16 inputs and accumulate in fp32: half the memory, much higher throughput, no change to the math being approximated.",
            "Keep a fp32 master copy of the weights; cast a copy to fp16 for forward and backward, and apply the update to the master.",
            "Compute the loss in fp32, multiply it by a scale before backward, and divide the gradients by that scale before the optimizer step.",
            "Watch the scaled gradients: on inf or NaN, skip the step and halve the scale; after many clean steps, double it (dynamic loss scaling).",
            "Gradient accumulation sums micro-batch gradients before one step: same effective batch, same memory per micro-batch, more wall time.",
            "Activation checkpointing stores a few activations and recomputes the rest during backward: less memory, more compute.",
            "Measure utilisation and end-to-end time, not just the GPU kernel time: the fastest kernel is useless if the GPU waits for data.",
        ],
        "tradeoffs": [
            "fp16 vs fp32: 2x memory and tensor-core speed vs reduced range and precision plus the scaling machinery.",
            "fp16 vs bf16: fp16 has 10 mantissa bits but a narrow exponent; bf16 has fp32's range with 7 mantissa bits, so it rarely needs loss scaling but is coarser.",
            "Larger batch vs memory: better utilisation and stabler gradients, but more memory and a different learning-rate regime.",
            "Gradient accumulation vs a real large batch: same update in expectation, but BatchNorm statistics, dropout masks and step count differ, and it is slower.",
            "Checkpointing vs speed: memory savings are paid for in recomputation, often 20-40% more time.",
            "A bigger GPU vs end-to-end speed: only helps if the workload is GPU-bound; data loading, host-device copies and small kernels dominate otherwise.",
        ],
        "architecture": [
            "data pipeline: CPU decode/augment -> pinned memory -> GPU batches (the first bottleneck when the GPU idles)",
            "forward: weights cast fp16, activations fp16, matmuls accumulate in fp32",
            "loss: computed in fp32, multiplied by the current scale",
            "backward: scaled gradients in fp16",
            "scaler: check finite -> skip and halve, or unscale and step; grow after a clean streak",
            "optimizer: fp32 master weights and fp32 state, update, then cast back for the next forward",
            "memory controls around all of it: batch size, accumulation steps, checkpointing",
        ],
        "worked_example": (
            "fp16 tops out at 65504 and its smallest normal is 6.1e-5. A gradient of 1e-8 casts to "
            "0.0, so it would never move the weight; multiplied by 1024 it becomes 1.025e-05, and "
            "unscaling in fp32 recovers 1.001e-08 (fp16 kept only about three digits). In the "
            "training loop the initial scaled gradients overflow at 65536, so the scale halves three "
            "times to 8192 before the first accepted step; the loss then falls from 5.739 to 0.213 "
            "over nine steps and the weights move from zero toward the true [2.0, -1.0, 0.5]. A "
            "skipped step costs one iteration; a NaN in the weights costs the run."
        ),
        "skeleton": """import numpy as np

fp16 = np.float16
# TODO: print the fp16 max, smallest normal and spacing at 1.0
# TODO: show a tiny gradient underflowing, then surviving after scaling

rng = np.random.default_rng(0)
X = rng.normal(size=(8, 3)).astype(np.float32)
true_w = np.array([[2.0], [-1.0], [0.5]], dtype=np.float32)
target = X @ true_w + np.float32(0.1)
weights = np.zeros((3, 1), dtype=np.float32)
scale = 65536.0

for step in range(12):
    # TODO: forward in fp16, loss in fp32, scaled gradient in fp16
    # TODO: on overflow, skip and halve; otherwise unscale, update, print
    ...
# TODO: print learned and true weights
""",
        "implementation": """import numpy as np

fp16 = np.float16
print("fp16 max:", float(np.finfo(fp16).max))
print("fp16 smallest normal:", float(np.finfo(fp16).tiny))
print("spacing at 1.0:", float(np.spacing(fp16(1.0))))

with np.errstate(over="ignore", under="ignore"):
    tiny = np.float32(1e-8)
    print("tiny grad in fp16:", fp16(tiny))
    scaled = fp16(tiny * 1024)
    print("tiny grad scaled by 1024:", scaled)
    print("unscaled back in fp32: %.3e" % (float(np.float32(scaled)) / 1024))
    print("70000 in fp16:", fp16(70000))
    print("1.0 + 0.0001 in fp16:", fp16(1.0) + fp16(0.0001))

rng = np.random.default_rng(0)
X = rng.normal(size=(8, 3)).astype(np.float32)
true_w = np.array([[2.0], [-1.0], [0.5]], dtype=np.float32)
target = X @ true_w + np.float32(0.1)
weights = np.zeros((3, 1), dtype=np.float32)   # fp32 master copy
scale = 65536.0

for step in range(12):
    with np.errstate(over="ignore", under="ignore"):
        x16 = X.astype(fp16)
        error = (x16 @ weights.astype(fp16)).astype(np.float32) - target
        loss = float(np.mean(error ** 2))
        grad = (2 * (x16.T @ error.astype(fp16)) / len(X)).astype(fp16)
        scaled_grad = (grad * fp16(scale)).astype(fp16)
    if not np.all(np.isfinite(scaled_grad)):
        print(f"step {step}: overflow at scale {scale:.0f}, skipped, halving")
        scale /= 2
        continue
    weights -= (scaled_grad.astype(np.float32) / scale) * 0.1
    print(f"step {step}: loss {loss:.3f}, scale {scale:.0f}")
print("learned weights:", [round(float(v), 2) for v in weights.ravel()])
print("true weights:", [float(v) for v in true_w.ravel()])
""",
        "line_notes": [
            "`np.finfo(fp16).max` is 65504: anything larger becomes inf, which is why scaled gradients must be checked.",
            "`tiny` is the smallest normal fp16; subnormals go lower, and below them a value rounds to zero.",
            "`np.spacing(fp16(1.0))` is about 0.000977: adding 0.0001 to 1.0 changes nothing in fp16.",
            "A 1e-8 gradient casts to 0.0 - the underflow that loss scaling exists to prevent.",
            "Multiplying by 1024 moves it into the representable range; the divide happens in fp32, after the cast.",
            "`weights` stays fp32: the forward casts a copy to fp16, so the update is never rounded to fp16.",
            "`scaled_grad` is computed in fp16, so the scale must be applied before that cast and undone before the update.",
            "`np.isfinite` is the overflow gate: skip the step (weights stay valid) and halve the scale.",
            "The loss keeps falling after three skipped steps - a skipped step is cheap, a NaN weight is not.",
        ],
        "expected_output": """fp16 max: 65504.0
fp16 smallest normal: 6.103515625e-05
spacing at 1.0: 0.0009765625
tiny grad in fp16: 0.0
tiny grad scaled by 1024: 1.025e-05
unscaled back in fp32: 1.001e-08
70000 in fp16: inf
1.0 + 0.0001 in fp16: 1.0
step 0: overflow at scale 65536, skipped, halving
step 1: overflow at scale 32768, skipped, halving
step 2: overflow at scale 16384, skipped, halving
step 3: loss 5.739, scale 8192
step 4: loss 2.982, scale 8192
step 5: loss 1.640, scale 8192
step 6: loss 0.969, scale 8192
step 7: loss 0.625, scale 8192
step 8: loss 0.436, scale 8192
step 9: loss 0.328, scale 8192
step 10: loss 0.260, scale 8192
step 11: loss 0.213, scale 8192
learned weights: [1.7, -0.28, 0.72]
true weights: [2.0, -1.0, 0.5]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Training with automatic mixed precision produces NaN weights after a few hundred steps. "
            "Do not clamp the loss or lower the learning rate blindly. First find the first non-finite "
            "value: print the loss, the scale and the max absolute gradient every step, and check "
            "whether the loss became inf before the gradient did. If the scale keeps halving to 1 and "
            "still overflows, the gradients themselves are exploding - clip them in fp32 before the "
            "step and look for a bad batch or an unstable op. If overflow happens only occasionally "
            "and recovers, dynamic scaling is working as intended. Then check the usual fp16 traps: a "
            "division by a near-zero value, log(0), a softmax computed entirely in fp16, or an "
            "optimizer state that was silently cast to fp16. Fix the cause, keep the finite check, and "
            "re-run with the same seed to confirm."
        ),
        "followups": [
            {
                "q": "Why does fp16 training need loss scaling?",
                "a": "Because gradients smaller than the fp16 subnormal range round to zero, so those weights never update. Multiplying the loss by a constant multiplies every gradient by the same constant; after backward you divide by it before the optimizer step. The value is kept in fp16 long enough to be accumulated, then the fp32 unscale restores the true magnitude. Dynamic scaling chooses the constant: halve on overflow, grow after a clean streak.",
            },
            {
                "q": "Why keep fp32 master weights instead of updating in fp16?",
                "a": "Because the update is usually much smaller than the weight. fp16 near 1.0 has a spacing of about 0.000977, so a learning-rate-sized update of 1e-4 would round away entirely. The fp32 master keeps the running value precise; each step casts a copy to fp16 for the forward pass, applies the fp32 update to the master, and repeats. It costs 2x weight memory and saves the training from silently stalling.",
            },
            {
                "q": "How is bf16 different from fp16?",
                "a": "bf16 keeps fp32's 8 exponent bits and drops the mantissa to 7 bits; fp16 has 5 exponent bits and 10 mantissa bits. So bf16 has the same range as fp32 - no overflow at 65504, and loss scaling is usually unnecessary - but it resolves fewer significant digits. fp16 is more precise when values stay in range. Modern accelerators support both; the choice depends on hardware support and on how range-sensitive the model is.",
            },
            {
                "q": "Is gradient accumulation the same as a larger batch?",
                "a": "For the update, approximately: the gradients of several micro-batches are summed before one step, so the effective batch is larger and the learning rate should be scaled accordingly. It is not identical: BatchNorm statistics are computed per micro-batch, dropout masks differ, and the step count is lower, which changes the optimisation trajectory. Without BatchNorm and with the same seed it is very close; with BatchNorm it is a different algorithm.",
            },
            {
                "q": "Why can a bigger GPU be slower end to end?",
                "a": "Because end-to-end time is the sum of the bottlenecks, not the GPU alone. If the data loader, host-to-device copies or small kernel launches dominate, a faster GPU just waits more - utilisation goes down while wall time stays flat. The same applies to a larger batch: more work per step, but if it exceeds memory you spill or shrink somewhere else. Profile first, then buy.",
            },
        ],
        "spoken_answer": (
            "Mixed precision runs the forward and backward passes in fp16 to halve memory traffic "
            "and use tensor cores, while keeping fp32 master weights, the loss and the optimizer "
            "state. fp16 has a narrow range - max 65504, smallest normal about 6e-5 - so tiny "
            "gradients underflow to zero and large ones overflow to inf. Loss scaling multiplies the "
            "loss before backward and divides the gradients back in fp32; dynamic scaling halves on "
            "overflow and grows after clean steps. In the lesson, a 1e-8 gradient is zero in fp16 "
            "but survives scaling, and the loop skips three overflowing steps before training. "
            "Around this, batch size drives utilisation, gradient accumulation emulates a bigger "
            "batch at the same memory, and checkpointing trades compute for memory. I measure "
            "end-to-end time and utilisation, because a bigger GPU that waits on data is slower."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py checks free RAM against ollama_min_free_ram_mb before asking Ollama for a model. Why check before the allocation instead of catching the failure?",
                "a": "Because the failure is not clean: a model that does not fit can thrash the machine or take minutes to fail, and the app is supposed to degrade to its deterministic path. Checking free_ram_mb() first is the same discipline as checking whether a batch fits in GPU memory before launching it: measure the budget, then decide. It is a guard, not a guarantee - RAM can change - but it turns a crash into a fallback.",
            },
            {
                "q": "app/domain/llm.py sets num_ctx to 4096 and num_predict per call. Why are both needed if the context window is 4096?",
                "a": "Because the window is shared: prompt plus generated tokens must fit, so an output cap protects the prompt from being pushed out. It is the same accounting as memory per step - activations plus gradients plus optimizer state must fit in the device - you bound every consumer, not just the biggest one. num_predict also bounds latency and cost per call.",
            },
            {
                "q": "app/domain/matching.py commits every commit_every scored jobs during a long run. How is that the same trade-off as gradient accumulation?",
                "a": "Both trade peak resource use against throughput. Committing less often is faster but holds the SQLite write lock longer and risks losing a whole run's work; committing every N bounds the transaction and lets the dashboard write in between. Accumulation holds gradients across micro-batches to get a larger effective update, paying latency and memory for it. In both cases the batch size is a knob with two costs, not one.",
            },
            {
                "q": "app/domain/matching.py caps LLM enrichment with max_llm_calls_per_run (default 30). Why a budget rather than using the LLM on every job?",
                "a": "Because compute is finite and shared: each call costs time and money, and the deterministic scorer is the product. The budget is the same idea as a mixed-precision memory budget - spend the expensive resource where it changes the outcome, and fall back otherwise. It also makes the run time predictable, which matters more than the enrichment of the last job.",
            },
            {
                "q": "app/coach/judge.py truncates the candidate answer to 6000 characters and keeps at most 20 points. Why is a hard cap acceptable there?",
                "a": "Because the input is untrusted and unbounded, while the context and the response budget are finite. A cap keeps the request inside the model's window and the latency predictable; the cost is that the tail of a very long answer is invisible, so a correct point at the end is judged missing. That is exactly the fp16 trade-off in another form: a bounded resource forces a choice, and the honest response is to document the limit and design around it - here, by asking for concise answers.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set the initial scale to 1024 and predict "
            "which steps will be skipped before running. Finally remove `weights.astype(fp16)` "
            "from the forward pass and explain why the loss now decreases differently."
        ),
        "common_errors": [
            "Enabling mixed precision without loss scaling",
            "Updating fp16 weights directly instead of an fp32 master copy",
            "Clamping an infinite loss instead of finding the overflow",
            "Assuming a bigger GPU always shortens training",
            "Forgetting that gradient accumulation changes BatchNorm statistics",
            "Comparing step loss across different scales without unscaling",
        ],
        "modifications": [
            "Start with scale 1024 and compare the loss trajectory with the original run.",
            "Replace fp16 with bf16-like rounding (keep the exponent) and see which steps still overflow.",
            "Add gradient clipping in fp32 before the update and check that it changes nothing on this run.",
            "Print the max absolute gradient per step and correlate it with the overflow events.",
        ],
        "challenge": (
            "Add dynamic scale growth to the loop: after five finite steps, double the scale; on "
            "overflow, skip and halve. Show that the scale settles at a stable value, and explain "
            "what would happen if it grew without a ceiling."
        ),
        "interview": [
            {"q": "What is mixed precision and why does it need loss scaling?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug NaN losses after enabling AMP?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When does a larger batch or GPU not help?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-question-answering": {
        "depth": "full",
        "intro": (
            "In one sentence: question answering is retrieval plus a span decision - find the "
            "evidence, pick a start and an end inside it, and refuse when there is none - and its "
            "quality is judged by exact match and token F1, not by how fluent the answer looks. "
            "This lesson decodes a best span from start/end scores with a length cap and an "
            "answerability threshold, then shows a perfect answer, a boundary error and a "
            "correct refusal."
        ),
        "what": (
            "Question answering maps a question and a context to an answer. Extractive QA returns "
            "a span copied from the context: two scores per token, one for the start and one for "
            "the end, decoded under constraints (start before end, a maximum length, a no-answer "
            "option). Generative QA writes the answer instead, usually on top of retrieval. Both "
            "depend on the context containing the evidence, and both need an explicit answerability "
            "decision."
        ),
        "why": (
            "The model can only be as right as the evidence it sees: retrieval quality bounds the "
            "whole system. Inside the reader, most errors are boundary errors - the answer is "
            "roughly there but starts or ends one token off - which is why exact match is harsh and "
            "token F1 is reported beside it. And every real system faces questions it cannot "
            "answer: without a no-answer path it will return the least-bad span with full "
            "confidence. Handling unanswerable questions and citing the supporting span are what "
            "separate a demo from a usable system."
        ),
        "where": [
            "Document QA over PDFs and internal wikis",
            "Support-ticket answering grounded in a knowledge base",
            "Reading comprehension benchmarks (SQuAD-style)",
            "Form and contract extraction where the field is a span",
            "RAG assistants that must cite the sentence they used",
        ],
        "how": [
            "Tokenise context and question, keeping character offsets so a span can be mapped back to text.",
            "Encode both, then predict one start score and one end score per context token.",
            "Decode jointly: choose (start, end) maximising start + end subject to start <= end and end - start <= max_len.",
            "Optionally add structural hints - a sentence boundary is a likely end - as the lesson does.",
            "Compare the best score with a no-answer threshold; if it is below, return no answer.",
            "Post-process: map token indices back to character offsets and trim whitespace.",
            "Evaluate with exact match and token-level F1 after normalisation (lowercase, strip articles and punctuation).",
            "Handle no-answer separately: a correct refusal counts as correct, an empty answer to an answerable question does not.",
        ],
        "tradeoffs": [
            "Extractive vs generative: spans are citable and cannot invent text, but are limited to the context and can be awkward; generation is fluent but hallucinates and needs grounding.",
            "Longer max answer length: fewer truncated answers but more chances to include the wrong end boundary.",
            "Higher no-answer threshold: fewer confident wrong answers, more refusals on answerable questions.",
            "Exact match vs F1: EM is crisp and human-checkable for short answers; F1 credits partial overlap and correlates better with human judgement on long answers.",
            "Top-k retrieval vs context budget: more passages improve recall but dilute attention and cost tokens.",
            "Token-level vs span-level evaluation: tokens are lenient, spans are exact; report both when boundaries matter.",
        ],
        "architecture": [
            "retriever: question -> top-k passages (recall@k is the ceiling on the whole system)",
            "reader: question + passage -> start/end logits per token",
            "decoder: constraints (start <= end, max length) + no-answer threshold -> span",
            "post-processing: token indices -> character offsets -> trimmed answer + citation",
            "evaluation: normalisation -> exact match, token F1, no-answer accuracy, per-question error analysis",
        ],
        "worked_example": (
            "The context names a source key and the question asks which key stores each listing. "
            "The span scorer picks 'Each listing is stored with a source key': it starts on the "
            "question word 'Each' and stops at the sentence end, so it covers the evidence but is "
            "much longer than the gold answer 'source key'. Exact match is 0 - the boundaries are "
            "wrong - while token F1 is 0.44 because the two gold tokens are inside the prediction. "
            "A question with no matching term falls below the no-answer threshold and returns the "
            "empty string, which scores EM 1.0 and F1 1.00 against an empty gold answer. The same "
            "metric code gives 1.00 for a perfectly matched span: 'company sites'."
        ),
        "skeleton": """import re

context = ("The job agent scans company sites every day. Each listing is stored with a source key. "
           "Before anything is submitted, the user approves the application.")
tokens = [(m.group(0).lower(), m.start(), m.end()) for m in re.finditer(r"\\w+", context)]

def best_span(question, max_len=8, threshold=1.0):
    # TODO: score start and end tokens by question overlap
    # TODO: search all (start, end) pairs under the constraints
    # TODO: return ("", None) below the no-answer threshold
    ...

def exact_match(pred, gold):
    # TODO: normalise and compare
    ...

def token_f1(pred, gold):
    # TODO: token overlap -> precision, recall, harmonic mean
    ...

# TODO: run three cases - a perfect answer, a boundary error, an unanswerable question
""",
        "implementation": """import re
import string
from collections import Counter

context = (
    "The job agent scans company sites every day. Each listing is stored with a source key. "
    "Before anything is submitted, the user approves the application."
)
tokens = [(m.group(0).lower(), m.start(), m.end()) for m in re.finditer(r"\\w+", context)]


def start_end_logits(question):
    terms = set(re.findall(r"\\w+", question.lower())) - {"a", "an", "the", "is", "does", "it", "with"}
    start = [2.0 if word in terms else 0.0 for word, _, _ in tokens]
    end = [1.0 if word in terms else 0.0 for word, _, _ in tokens]
    for i in range(len(tokens) - 1):
        if context[tokens[i][2]:tokens[i + 1][1]].strip().endswith("."):
            end[i] += 0.25      # a sentence boundary is a likely answer end
    end[-1] += 0.25
    return terms, start, end


def best_span(terms, start, end, max_len=8, threshold=1.0):
    best = (-1.0, 0, 0)
    for i in range(len(tokens)):
        for j in range(i, min(i + max_len, len(tokens))):
            covered = len(terms & {tokens[k][0] for k in range(i, j + 1)})
            score = start[i] + end[j] + 0.5 * covered
            if score > best[0]:
                best = (score, i, j)
    total, i, j = best
    if total < threshold:
        return "", None
    return context[tokens[i][1]:tokens[j][2]], (tokens[i][1], tokens[j][2])


def normalise(text):
    text = text.lower()
    text = re.sub(r"\\b(a|an|the)\\b", " ", text)
    text = "".join(ch for ch in text if ch not in string.punctuation)
    return " ".join(text.split())


def exact_match(pred, gold):
    return float(normalise(pred) == normalise(gold))


def token_f1(pred, gold):
    p, g = normalise(pred).split(), normalise(gold).split()
    if not p and not g:
        return 1.0
    same = sum((Counter(p) & Counter(g)).values())
    if not same:
        return 0.0
    precision, recall = same / len(p), same / len(g)
    return 2 * precision * recall / (precision + recall)


cases = [
    ("Where are company sites scanned?", "company sites"),
    ("Which key is each listing stored with?", "source key"),
    ("How much does it cost?", ""),
]
for question, gold in cases:
    terms, start, end = start_end_logits(question)
    answer, span = best_span(terms, start, end)
    print(f"Q: {question}")
    print(f"  answer: {answer!r} span={span}")
    print(f"  EM: {exact_match(answer, gold):.1f} F1: {token_f1(answer, gold):.2f}")
""",
        "line_notes": [
            "Tokens keep character offsets, so a decoded span can be mapped back to the original text and cited.",
            "The question's stopwords are removed before scoring; otherwise 'the' would make every position look relevant.",
            "`start` and `end` are stand-ins for a trained reader's two output heads: the decoding logic is the real part.",
            "The sentence-boundary bonus encodes a prior about where answers end; a model learns this, the lesson states it.",
            "Decoding searches all legal (i, j) pairs - not argmax(start) then argmax(end) - because the best pair need not contain the best individual positions.",
            "The coverage term breaks ties toward spans that actually contain the question's terms.",
            "`threshold` is the no-answer path: below it the system refuses instead of returning the least-bad span.",
            "Normalisation (lowercase, drop articles and punctuation) is part of the metric definition, not a detail.",
            "F1 special-cases two empty answers as 1.0: a correct refusal is a correct answer.",
        ],
        "expected_output": """Q: Where are company sites scanned?
  answer: 'company sites' span=(20, 33)
  EM: 1.0 F1: 1.00
Q: Which key is each listing stored with?
  answer: 'Each listing is stored with a source key' span=(45, 85)
  EM: 0.0 F1: 0.44
Q: How much does it cost?
  answer: '' span=None
  EM: 1.0 F1: 1.00""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A QA service answers 'source key' correctly in a demo but returns a long sentence in "
            "production, and the exact-match score collapses. Do not retrain first. Print the "
            "decoded (start, end) scores and the top five candidate spans for one failing example: "
            "if the gold tokens are inside the chosen span, it is a boundary/decoding problem (no "
            "length preference, no end-of-answer signal, max length too generous); if they are not, "
            "it is a scoring problem (tokenisation mismatch, question terms not normalised, or the "
            "passage was truncated). Check the no-answer threshold separately on unanswerable "
            "questions - lowering it to improve recall will also make it answer questions that "
            "have no answer. Fix one thing, then re-run the same examples and report EM and F1 "
            "together: EM alone hides that you were close, F1 alone hides that you were wrong."
        ),
        "followups": [
            {
                "q": "What is the difference between extractive and generative QA?",
                "a": "Extractive QA selects a contiguous span from the context, so every answer is traceable to a source and cannot invent facts - but it is limited to what the context says and may return an awkward boundary. Generative QA produces text, which is more natural and can synthesise across passages, at the cost of hallucination and a weaker citation story. Most production RAG systems combine them: retrieve, extract or generate with the retrieved text, and refuse when the evidence is absent.",
            },
            {
                "q": "How do you handle unanswerable questions?",
                "a": "Make the no-answer option explicit. During training include examples with no answer; at inference compare the best span score with a threshold (calibrated on validation data) and return nothing if it is below. Evaluate refusals separately from answers: a system that refuses everything scores perfectly on unanswerable questions and terribly on the rest, so report no-answer accuracy next to answer EM/F1. In the lesson the threshold is what turns a meaningless best span into an honest empty answer.",
            },
            {
                "q": "Why is exact match so harsh, and when is F1 better?",
                "a": "Exact match requires the prediction to equal the gold after normalisation - one wrong token or boundary gives zero even when the answer is semantically correct. F1 over tokens gives partial credit for the overlap and correlates better with human judgement on longer answers. EM is still useful because it is crisp, impossible to game and easy to audit for short factoid answers. Report both, and read a few errors: a high F1 with low EM usually means boundary problems.",
            },
            {
                "q": "Why does retrieval bound QA?",
                "a": "Because the reader can only select from what it is given. If the supporting sentence is not in the context, the best possible reader either refuses or hallucinates; a bigger generator does not fix a missing passage, it only makes the failure more fluent. Measure retrieval recall@k first, then reader quality on passages known to contain the answer. The lesson's second case is a reader error - the evidence is present - which is exactly the distinction you need before changing anything.",
            },
            {
                "q": "How do you evaluate the supporting span, not just the answer?",
                "a": "Check whether the cited span contains the gold answer span (or overlaps it above a threshold), and whether the answer is entailed by that span. For extractive systems the answer is the span, so EM/F1 cover it; for generative systems keep a separate citation precision/recall - an answer can be right for the wrong reason. This is also how you catch a model that memorised the answer from the question without reading the context.",
            },
        ],
        "spoken_answer": (
            "QA is a pipeline: retrieval supplies evidence, a reader scores start and end positions "
            "for every token, and decoding picks the best legal span under a length cap and a "
            "no-answer threshold. The retrieval step sets the ceiling - if the evidence is not in "
            "the context, the reader cannot answer it honestly. I evaluate with exact match and "
            "token F1 after normalisation, and treat unanswerable questions as their own class, "
            "because an empty answer can be exactly right or exactly wrong. In the lesson, one "
            "question gives a perfect span, one gives a boundary error where EM is 0 but F1 is "
            "0.44, and an unanswerable one correctly returns nothing. Debugging goes in that order: "
            "is the evidence there, is the span scored near the gold tokens, is the threshold right."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py asks for one verdict per reference point instead of one overall answer score. How does that change the evaluation?",
                "a": "It turns a holistic judgement into a set of local, checkable claims: each reference point is marked correct, wrong or missing, so you can see exactly which fact the answer omitted or contradicted. A single score cannot distinguish a fluent answer that missed the key point from a clumsy answer that covered everything. The same logic applies to QA: answer-level EM/F1 tells you how good the final string is, point-level evidence tells you why.",
            },
            {
                "q": "The judge prompt truncates the candidate answer to 6000 characters and the model answer to 1500. What evaluation error does that create?",
                "a": "A silent one: a correct point made after the cut is judged missing, so the score depends on where the answer was cut rather than on its content. This is the QA context-window problem in miniature - evidence outside the window does not exist for the model. The honest mitigations are to state the limit, keep the important content early, or summarise before judging; and to log when truncation actually happened so the score can be interpreted.",
            },
            {
                "q": "app/coach/evaluation.py has _negated_claim so 'it does not eliminate hallucination' is not penalised as claiming that it does. Why is negation so hard for span-based evaluation?",
                "a": "Because a span metric sees the tokens 'eliminate hallucination' and credits or penalises them regardless of the 'does not' before them. Negation flips the meaning while adding no answer-bearing token. _negated_claim searches a window before each mention for negation words, which is a heuristic - double negation and long clauses still fool it. In QA, a no-answer or contradiction class is the structural fix; in generation evaluation, entailment models handle it better than token overlap.",
            },
            {
                "q": "app/coach/evaluation.py matches expected concepts with _phrase_present and a simple _stem. What does that get right, and what does it miss?",
                "a": "It gets morphology and formatting for free: 'clusters' matches 'cluster', case and punctuation are normalised, so the same concept is not penalised for a plural. It misses paraphrase and synonymy - 'shared default' does not match 'mutable default argument' - and it can be fooled by a keyword mentioned in the wrong context. It is a cheap recall-oriented signal, which is why it feeds a rubric with caps rather than being the final judge.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py pairs each prompt with must_mention points and common_wrong claims. Why keep the wrong claims in the test set?",
                "a": "Because a test set that only lists correct points cannot detect a confident wrong answer - it just sees fewer matches. The common_wrong list lets the judge mark a contradiction explicitly, and it documents the misconception the question is designed to expose. In QA terms it is a negative example: the answer may be well-formed and still wrong, so evaluation needs both the gold and the known-bad.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then lower the no-answer threshold to 0.4 and "
            "explain what the unanswerable question returns and why that is worse. Finally, change "
            "the second gold answer to the full predicted sentence and watch EM jump to 1.0 - what "
            "did you just measure?"
        ),
        "common_errors": [
            "Reporting only EM and concluding the model is useless when boundaries are off",
            "Forcing a span for unanswerable questions",
            "Comparing EM across different normalisation rules",
            "Blaming the reader when retrieval never supplied the evidence",
            "Scoring the answer without checking the cited span supports it",
            "Tuning max answer length or threshold on the test set",
        ],
        "modifications": [
            "Set max_len to 2 and see which spans become impossible.",
            "Remove the sentence-boundary bonus and compare the chosen spans.",
            "Add a fourth case where the gold answer is a paraphrase not present in the context.",
            "Print the top three spans per question to see how close the runner-up is.",
        ],
        "challenge": (
            "Extend the decoder to return the top three non-overlapping spans per question, then "
            "compute EM and F1 for top-1 and for 'any of top-3'. Explain what the gap measures and "
            "why it matters for a human-in-the-loop system."
        ),
        "interview": [
            {"q": "How would you build and evaluate a document QA system?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is exact match not enough for QA?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What do you do when the context has no answer?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-transformers": {
        "depth": "full",
        "intro": (
            "In one sentence: encoder-only, decoder-only and encoder-decoder transformers differ "
            "mainly in which tokens each position may attend to - everything for an encoder, only "
            "the past for a decoder, and the encoder's output for the decoder's cross-attention - "
            "and the masks that enforce those rules are where the bugs live. This lesson computes "
            "the same attention scores four ways: bidirectional, causal, padded and cross."
        ),
        "what": (
            "A transformer layer is attention plus a feed-forward network, with residual "
            "connections and normalisation. Self-attention lets each position build a weighted "
            "average over other positions: queries dot keys, the scores are softmaxed, and the "
            "weights mix the values. The variant is defined by the mask: an encoder sees both "
            "directions, a decoder sees only the past, and an encoder-decoder adds cross-attention "
            "from decoder positions to encoder outputs."
        ),
        "why": (
            "The mask is the difference between a model that can look at the whole sentence and one "
            "that must predict the next token honestly. Get it wrong during training and the model "
            "peeks at the answer, so the loss looks great and generation fails. Get the padding mask "
            "wrong and a padded position - a fake token - absorbs attention and changes results with "
            "batch composition. And every context length is a hard limit, because attention cost "
            "grows with the square of the sequence length and the model was trained on a maximum."
        ),
        "where": [
            "Classification and NER with an encoder-only model",
            "Chat and code generation with a decoder-only model",
            "Translation and summarisation with an encoder-decoder",
            "Embeddings for retrieval, using an encoder's pooled output",
            "Any system that must respect a context window: prompts, documents, tool output",
        ],
        "how": [
            "Embed tokens and add positional information; a transformer has no recurrence, so order must be injected.",
            "Project each position into a query, a key and a value.",
            "Score every query against every key: Q K^T / sqrt(d), an n x n matrix.",
            "Apply the mask before softmax: set forbidden positions to -infinity so their weight is exactly zero.",
            "Softmax each row, then mix the values: the output is a weighted average over allowed positions.",
            "Encoder: no mask except padding - every position sees every real token in both directions.",
            "Decoder: a causal mask hides the future; cross-attention lets decoder queries read encoder keys with the encoder's padding mask.",
            "Stack layers with a feed-forward network after attention; the context length caps n, and attention cost grows as n squared.",
        ],
        "tradeoffs": [
            "Encoder-only vs decoder-only vs encoder-decoder: bidirectional understanding vs simple generation vs a parallel source read plus generated target.",
            "Full attention vs sparse or windowed: exact mixing over all positions vs O(n) cost for long inputs.",
            "Longer context vs cost: quadratic compute and linear KV-cache memory, plus attention dilution over many tokens.",
            "Pre-training vs fine-tuning: broad general capability vs task-specific behaviour with far less labelled data.",
            "Padding to the longest sequence vs bucketing: simpler batching vs wasted compute and more padded positions.",
            "Masking bugs are silent: a wrong mask trains a model that looks good on the loss and fails at generation.",
        ],
        "architecture": [
            "input: token ids -> embedding + position",
            "encoder block: self-attention (bidirectional, padding mask) -> add+norm -> FFN -> add+norm",
            "decoder block: masked self-attention -> cross-attention over encoder outputs -> FFN, each with residual and norm",
            "masks: padding (keys), causal (future), cross (encoder padding)",
            "heads: pooled vector for classification, token vectors for tagging/spans, vocabulary projection for generation",
            "serving: prefill the prompt in parallel, then decode one token at a time with a KV cache",
        ],
        "worked_example": (
            "Four tokens of dimension two. In the bidirectional encoder, row 0 spreads "
            "[0.31, 0.15, 0.31, 0.22]: it attends to a future token as freely as a past one. The causal "
            "decoder's row 0 is [1, 0, 0, 0] - only itself - while row 2 spreads [0.25, 0.25, 0.50] "
            "over the first three and puts zero on the fourth. Marking the last two tokens as padding "
            "changes row 0 to [0.67, 0.33, 0, 0]: without the mask, more than half of its attention "
            "mass (0.53) was landing on fake tokens. Cross-attention row 1 becomes [0.33, 0.67, 0, 0] "
            "because the decoder query reads the encoder keys under the same padding mask."
        ),
        "skeleton": """import numpy as np

def softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)

tokens = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [0.5, 0.5]])
scores = tokens @ tokens.T / np.sqrt(2.0)

# TODO: bidirectional softmax
# TODO: causal mask (upper triangle) and softmax
# TODO: padding mask on the keys and softmax
# TODO: cross-attention from two decoder queries
# TODO: print the attention matrix size for 128 and 1024 tokens
""",
        "implementation": """import numpy as np


def softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)


tokens = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [0.5, 0.5]])
scores = tokens @ tokens.T / np.sqrt(2.0)

encoder = softmax(scores)
causal = np.triu(np.ones((4, 4), dtype=bool), k=1)
decoder = softmax(np.where(causal, -np.inf, scores))
real = np.array([True, True, False, False])          # last two are padding
padded = softmax(np.where(real[None, :], scores, -np.inf))

print("encoder row 0:", encoder[0].round(2))
print("decoder row 0:", decoder[0].round(2))
print("decoder row 2:", decoder[2].round(2))
print("row 0 with padding ignored:", padded[0].round(2))
print("row sums with padding:", padded.sum(axis=1).round(2))

queries = np.array([[1.0, 1.0], [0.0, 1.0]])
cross_scores = queries @ tokens.T / np.sqrt(2.0)
cross = softmax(np.where(real[None, :], cross_scores, -np.inf))
print("cross-attention row 1:", cross[1].round(2))

for n in (128, 1024):
    print(f"{n} tokens -> {n * n} attention entries")
""",
        "line_notes": [
            "`scores` is the raw Q K^T / sqrt(d): one number per query-key pair, before any mask.",
            "`encoder` is plain softmax over all four keys - bidirectional by construction.",
            "The causal mask is the strict upper triangle: position i may attend to j only when j <= i.",
            "`np.where(causal, -np.inf, scores)` sets the future to -inf, so softmax gives it exactly zero, not a small number.",
            "`real` is True for genuine tokens: the padding mask is applied to the keys, so fake positions get no weight.",
            "Row sums stay 1 with padding - the mask redistributes mass, it does not remove it.",
            "Cross-attention uses decoder queries against encoder keys, so the causal mask does not apply; the encoder's padding mask does.",
            "The final loop shows the cost: doubling the sequence quadruples the attention matrix.",
        ],
        "expected_output": """encoder row 0: [0.31 0.15 0.31 0.22]
decoder row 0: [1. 0. 0. 0.]
decoder row 2: [0.25 0.25 0.5  0.  ]
row 0 with padding ignored: [0.67 0.33 0.   0.  ]
row sums with padding: [1. 1. 1. 1.]
cross-attention row 1: [0.33 0.67 0.   0.  ]
128 tokens -> 16384 attention entries
1024 tokens -> 1048576 attention entries""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A decoder-only model trained from scratch has a suspiciously low loss but generates "
            "garbage, and the loss does not match the generation quality. First check the mask: if "
            "the causal mask is missing or transposed, every position can see the token it is "
            "supposed to predict, so the training loss collapses while inference - which has no "
            "future - has nothing to copy. Print one attention row during training and assert that "
            "it is upper-triangular after softmax (zero mass on j > i). Then check the padding: if "
            "padded positions are not masked as keys, the loss on real tokens depends on how much "
            "padding the batch happened to have, and the model attends to the pad embedding. Also "
            "check that the loss ignores padded targets. Fix the mask, not the learning rate, and "
            "compare the loss to a single-batch overfit test before and after."
        ),
        "followups": [
            {
                "q": "When would you use encoder-only, decoder-only or encoder-decoder?",
                "a": "Encoder-only when the task is understanding: classification, NER, retrieval embeddings - bidirectional context is best when the whole input exists. Decoder-only when the task is open-ended generation or a unified chat interface, because next-token prediction is simple and scales. Encoder-decoder when there is a full source sequence and a target sequence: translation, summarisation, speech. The rule of thumb is what must be read entirely before what is written.",
            },
            {
                "q": "Why is causal masking necessary during training?",
                "a": "Because the training objective is next-token prediction: at position i the target is token i+1. Without a causal mask, position i can attend to i+1 and simply copy the answer, so the loss becomes tiny while the model learns nothing useful. At inference the future does not exist, so training must match that constraint. A decoder trained without the mask looks excellent on the loss and fails the moment it must generate.",
            },
            {
                "q": "What does the padding mask do, and what breaks without it?",
                "a": "It removes fake tokens from attention: padded keys get -infinity before softmax, so their weight is exactly zero, and padded targets are ignored by the loss. Without it, real positions spend attention on padding - in the lesson 0.53 of row 0 - so the representation depends on how much padding the batch happened to contain, and padded positions pollute the values. Results become batch-composition-dependent, which is a very confusing bug to chase.",
            },
            {
                "q": "Why is attention O(n squared), and what do you do about it?",
                "a": "Every token queries every other token, so the score matrix has n squared entries; compute and memory grow quadratically (128 tokens is 16,384 entries, 1024 is 1,048,576). Options: keep n small and retrieve instead of stuffing; chunk or slide a window; use sparse or linear approximations; and for generation, cache keys and values so each new token costs O(n) instead of recomputing the prefix. The model's trained maximum length is also a hard limit - positions beyond it are out of distribution.",
            },
            {
                "q": "Why does a decoder layer have more parameters than an encoder layer?",
                "a": "Because it has three sublayers instead of two: masked self-attention, cross-attention over the encoder output, and the feed-forward network (each with its projections). Cross-attention alone adds query, key, value and output matrices. That is also why encoder-decoder models read the source once in parallel and generate the target step by step - the encoder cost is paid once, the decoder cost per token.",
            },
        ],
        "spoken_answer": (
            "A transformer layer is attention plus a feed-forward network with residuals and "
            "normalisation. Every variant is the same math with a different mask: an encoder is "
            "bidirectional with only padding masked, a decoder masks the future so it can be trained "
            "to predict the next token, and an encoder-decoder adds cross-attention where decoder "
            "queries read encoder keys. In the lesson I show the same score matrix four ways: the "
            "encoder's row 0 spreads over future tokens, the decoder's row 0 is itself only, padding "
            "takes more than half of row 0 without a mask, and cross-attention row 1 splits 0.33/0.67 "
            "over the two real encoder tokens. The mask is where the silent bugs are: a missing "
            "causal mask gives a great loss and broken generation. And the context window is hard - "
            "attention is n squared, so 1024 tokens is a million entries."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py sends num_ctx: 4096 to Ollama. Why is the context length a hard limit rather than a suggestion?",
                "a": "Because the model was trained with a maximum position and its attention cost grows with n squared, while serving keeps a KV cache that grows linearly with n. Tokens beyond num_ctx are silently dropped or the request fails - either way the model cannot attend to them. It is also shared: prompt plus generated tokens must fit, which is why num_predict is set as well. Treating the window as infinite is the classic RAG bug: the retrieved evidence is there in your code and gone by the time the model sees it.",
            },
            {
                "q": "app/coach/judge.py truncates the candidate answer to 6000 characters before the judge sees it. What does that mean for a long answer?",
                "a": "The tail is invisible: a correct point made after the cut is judged missing, and the score depends on where the cut fell. This is exactly the context-window failure - evidence outside the window does not exist for the model - except it happens silently in application code rather than in the model. The fix is to make truncation visible (log it, mark it in the prompt), keep the important content early, or summarise before judging rather than cutting.",
            },
            {
                "q": "The agent-tool-result-summary exercise in app/coach/content/coding.py keeps the first half and the last half of a long tool output instead of slicing the front. Why?",
                "a": "Because both ends carry information: the beginning states what the tool did, and the end usually holds the error or the final result. A plain front slice keeps context and loses the failure. It is a context-window design decision: when you must drop tokens, drop the middle and label the gap, so the model knows something was removed. The exercise's expected output shows the truncation marker with the exact number of dropped characters.",
            },
            {
                "q": "app/coach/coverage.py tokenises with a regex, removes stopwords and matches prefixes when both tokens are at least four characters. How is that different from a transformer's tokenizer?",
                "a": "It approximates word-level matching: no subword units, no vocabulary, no special tokens - just lowercase alphanumeric runs and a prefix heuristic for morphology. A real model's tokenizer may split 'normalisation' into pieces, so the same text yields different units and a different attention pattern. That gap matters when you compare counts or match phrases: the coverage code is a lexical tool for curriculum mapping, not a model input, and it should not be assumed to agree with the model's own tokenisation.",
            },
            {
                "q": "app/domain/llm.py sets temperature 0, top_p 0.9 and format json for extraction. Why these sampling settings for a decoder-only model?",
                "a": "Extraction wants the most likely structured output, not variety: temperature 0 removes sampling randomness, the JSON format constrains the decoder, and top_p is almost irrelevant at temperature 0 but documents the intent. It is the opposite of creative generation, where temperature and top-p shape diversity. The decoder-only architecture is the same; only the decoding policy changes - which is why 'the model' and 'the system' are different things when you evaluate.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set `real = [True, True, True, True]` and "
            "explain why row 0 returns to the unmasked values. Finally, transpose the causal mask "
            "and describe what a decoder would be able to see."
        ),
        "common_errors": [
            "Forgetting the causal mask in a decoder, or transposing it",
            "Masking queries instead of keys for padding",
            "Applying the causal mask to cross-attention",
            "Using -1e9 instead of -inf and getting a small non-zero leak",
            "Assuming every transformer variant is interchangeable",
            "Ignoring the context limit when assembling a prompt",
        ],
        "modifications": [
            "Change the padding mask to [True, False, True, False] and re-read the row sums and values.",
            "Add a second decoder query and print the full cross-attention matrix.",
            "Use -1e9 instead of -np.inf and print the masked weights - they are small but not zero.",
            "Compute the encoder and decoder layers' parameter counts for d=8 and compare.",
        ],
        "challenge": (
            "Implement a single decoder block forward pass for one token with a KV cache: given "
            "cached keys and values, show that the cost per new token is O(n) rather than O(n "
            "squared), and measure the difference on a sequence of 1024 tokens."
        ),
        "interview": [
            {"q": "Explain the difference between encoder-only, decoder-only and encoder-decoder transformers.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a decoder need a causal mask?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does attention cost scale with context length?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-ocr": {
        "depth": "full",
        "intro": (
            "In one sentence: OCR is three stages - find the text, read the characters, then rebuild the "
            "layout - and its errors are only visible when you measure them: a merged glyph becomes "
            "'?' with zero confidence, and a single lost space costs 0.14 CER but a full 1.0 WER. This "
            "lesson runs a tiny document through row/column segmentation, template recognition and "
            "confidence-gated review, then scores the result with edit distance."
        ),
        "what": (
            "Optical character recognition turns an image of text into text. Detection finds text "
            "regions (lines, words, boxes), recognition maps each region to characters, and layout "
            "analysis turns the flat output back into structure: reading order, columns, key-value "
            "pairs and tables. Document understanding extends that to fields and decisions, which is "
            "where confidence and human review enter."
        ),
        "why": (
            "The output is not clean text: skew, low resolution, touching characters, handwriting, "
            "stamps and mixed languages all corrupt it, and a plausible-looking string can be wrong "
            "in one character - a digit in an invoice total, a letter in an ID. Downstream systems "
            "trust it blindly, so the pipeline must carry confidence, measure error rates with CER "
            "and WER, and route uncertain regions to a human instead of guessing. Layout matters too: "
            "the same words in a different column mean something else."
        ),
        "where": [
            "Invoice and receipt extraction",
            "ID card and passport parsing",
            "Resume and contract intake",
            "Digitising scanned archives and books",
            "Assistive reading and accessibility tools",
            "Form automation where a person verifies low-confidence fields",
        ],
        "how": [
            "Preprocess: grayscale, denoise, binarise, deskew, upscale small text.",
            "Detect text regions - lines or word boxes - on the page image.",
            "Segment each region into glyphs (connected ink columns) or feed it to a sequence recogniser.",
            "Recognise: template match, a CNN/CRNN, or a modern attention-based model; produce text plus a confidence per region.",
            "Reassemble by layout: sort regions into reading order, group into lines, columns and fields.",
            "Validate: dictionaries, checksums, field formats; reject impossible values.",
            "Route by confidence: auto-accept high, send low-confidence regions to human review.",
            "Measure: CER and WER against a labelled sample, sliced by document type and quality.",
        ],
        "tradeoffs": [
            "Character accuracy vs speed: a heavier recogniser reads more but costs latency per page.",
            "Confidence threshold: a high bar means more human review; a low bar means more silent errors.",
            "Detection granularity: line boxes are simple but mix columns; word boxes are precise but need grouping.",
            "Template matching vs learned recognition: templates are tiny and explainable but fold under font, scale or noise changes.",
            "Cleaning vs information loss: aggressive binarisation helps clean scans and destroys faint strokes.",
            "Layout reconstruction vs raw text: structure enables fields but adds its own failure modes.",
        ],
        "architecture": [
            "image -> preprocessing -> text detection -> region crops",
            "region crop -> recogniser -> text + confidence",
            "regions + geometry -> layout analysis -> reading order, lines, fields",
            "fields -> validation -> accept / review / reject",
            "labelled sample -> CER/WER per slice -> threshold and model decisions",
        ],
        "worked_example": (
            "A synthetic page has two lines, 'HIRE' and 'HI'. Row bands separate them, column bands "
            "split each glyph, and every glyph matches its template exactly, so both lines come back "
            "with confidence 1.00 and a character error rate of 0.0. Now render 'HI' with no gap: the "
            "two glyphs touch, the segment is ten columns wide instead of five, no template matches, "
            "and the reader returns '?' with confidence 0.00 - flagged for review, with CER 1.0 "
            "against 'HI'. Finally a lost space: 'HIREHI' against 'HIRE HI' costs one character edit "
            "(CER 0.14) but two word edits (WER 1.0), which is why word-level error can explode while "
            "character-level error looks fine."
        ),
        "skeleton": """import numpy as np

FONT = {
    "H": ["10001", "10001", "11111", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "11111"],
}
TEMPLATES = {ch: np.array([[int(c) for c in row] for row in rows]) for ch, rows in FONT.items()}

def render(text, gap=1):
    # TODO: join glyph templates with a blank column between them
    ...

def bands(image, axis):
    # TODO: return (start, end) runs of ink along the given axis
    ...

def read_glyph(glyph):
    # TODO: compare against templates, return (character, confidence)
    ...

def read_document(image):
    # TODO: row bands -> lines; column bands -> glyphs
    ...

def edit_distance(a, b):
    # TODO: classic dynamic-programming Levenshtein
    ...

# TODO: read a clean page, a page with touching glyphs, and compute CER/WER
""",
        "implementation": """import numpy as np

FONT = {
    "H": ["10001", "10001", "11111", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "11111"],
    "R": ["11110", "10001", "11110", "10100", "10011"],
    "E": ["11111", "10000", "11110", "10000", "11111"],
}
TEMPLATES = {ch: np.array([[int(c) for c in row] for row in rows]) for ch, rows in FONT.items()}


def render(text, gap=1):
    blocks = []
    for ch in text:
        if blocks:
            blocks.append(np.zeros((5, gap), dtype=int))
        blocks.append(TEMPLATES[ch])
    return np.hstack(blocks)


def bands(image, axis):
    spans, start = [], None
    ink = image.any(axis=axis)
    for i, value in enumerate(list(ink) + [False]):
        if value and start is None:
            start = i
        elif not value and start is not None:
            spans.append((start, i))
            start = None
    return spans


def read_glyph(glyph):
    if glyph.shape != (5, 5):
        return "?", 0.0
    scores = {ch: float((template == glyph).mean()) for ch, template in TEMPLATES.items()}
    best = max(scores, key=scores.get)
    return best, scores[best]


def read_document(image):
    lines = []
    for top, bottom in bands(image, axis=1):
        text, confidence = "", []
        for start, end in bands(image[top:bottom], axis=0):
            ch, score = read_glyph(image[top:bottom, start:end])
            text += ch
            confidence.append(score)
        lines.append((text, min(confidence) if confidence else 0.0))
    return lines


top = render("HIRE")
bottom = np.pad(render("HI"), ((0, 0), (0, top.shape[1] - render("HI").shape[1])))
page = np.vstack([top, np.zeros((1, top.shape[1]), dtype=int), bottom])
lines = read_document(page)
for text, confidence in lines:
    print(f"line: {text!r} confidence: {confidence:.2f}")


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def cer(prediction, truth):
    return edit_distance(prediction, truth) / max(1, len(truth))


def wer(prediction, truth):
    return edit_distance(prediction.split(), truth.split()) / max(1, len(truth.split()))


merged = render("HI", gap=0)
text, confidence = read_document(merged)[0]
print(f"touching glyphs: {text!r} confidence: {confidence:.2f}")
print("CER clean line:", round(cer(lines[0][0], "HIRE"), 2))
print("CER merged line:", round(cer(text, "HI"), 2))
print("CER with a lost space:", round(cer("HIREHI", "HIRE HI"), 2))
print("WER with a lost space:", round(wer("HIREHI", "HIRE HI"), 2))
print("review needed:", confidence < 0.9)
""",
        "line_notes": [
            "Templates are 5x5 bitmaps: recognition here is a nearest-template classifier, not a neural network.",
            "`bands` is the whole detection stage in miniature: runs of ink along an axis give rows, then glyphs.",
            "Row bands give reading order top to bottom; column bands give left to right within a line - that is layout.",
            "`read_glyph` returns a confidence with the character; the pair is what lets a caller decide to trust it.",
            "A glyph of the wrong width cannot match any template, so it returns '?' with 0.0 rather than a wrong letter.",
            "`min(confidence)` per line is a conservative aggregate: one bad glyph flags the whole line for review.",
            "`edit_distance` is Levenshtein: insertion, deletion and substitution each cost one.",
            "CER divides by reference characters, WER by reference words - the same distance, different unit.",
            "The lost-space line shows the point: one character edit is two word edits.",
        ],
        "expected_output": """line: 'HIRE' confidence: 1.00
line: 'HI' confidence: 1.00
touching glyphs: '?' confidence: 0.00
CER clean line: 0.0
CER merged line: 1.0
CER with a lost space: 0.14
WER with a lost space: 1.0
review needed: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An invoice pipeline starts returning a wrong total for one supplier, with no error and no "
            "review flag. Reproduce on one document and look at each stage. Detection: is the total "
            "region even found, or is it merged with the stamp? Recognition: print the crop and the "
            "per-character confidence - 'O' vs '0' and 'l' vs '1' are the classic confusions, and a "
            "low-confidence digit should have been routed to review. Layout: is the total read from "
            "the right column, or did reading order take a line from the address block? Validation: "
            "does the total equal the sum of line items - a cheap checksum that would have caught it. "
            "Only after that decide whether the fix is a better crop, a dictionary/format constraint, "
            "a confidence threshold or human review. Never patch the number downstream."
        ),
        "followups": [
            {
                "q": "Why detect text regions before recognising characters?",
                "a": "Because recognition works best on a tight, correctly oriented crop, and detection is what produces it: it finds lines and words, separates columns and supplies geometry for reading order. It also localises errors - a bad box vs a bad recogniser - and gives a confidence per region. End-to-end models can learn detection and recognition jointly, but the decomposition still explains where a failure came from.",
            },
            {
                "q": "What are CER and WER, and when do you use each?",
                "a": "Both are edit distance normalised by the reference length: CER over characters, WER over words. CER is the OCR-native metric and works for languages without spaces; WER reflects what a downstream word-level task experiences. They disagree exactly when errors cross word boundaries - a lost space is one character edit but two word edits. Report both, plus exact-match rate for structured fields, and slice by document quality.",
            },
            {
                "q": "Why is confidence central to an OCR product?",
                "a": "Because accuracy is never uniform, and the product needs a decision per field: auto-accept, review, or reject. A confidence lets you route the 95% that are easy and spend human time on the rest. The caveat is that confidence must be calibrated - a template similarity is not a probability - so validate the threshold on labelled data and measure the error rate above and below it. In the lesson the merged glyph scores 0.0 and is flagged; a clean glyph scores 1.0.",
            },
            {
                "q": "Why does layout analysis matter after the text is recognised?",
                "a": "Because text without structure is not information: the same number is a line item, a total or a phone number depending on where it sits. Layout recovers reading order across columns, groups lines into fields, and keeps tables as rows and columns. It also detects when OCR order is wrong - a header read in the middle of a paragraph - which no character-level metric would notice.",
            },
            {
                "q": "What preprocessing helps OCR, and what can it destroy?",
                "a": "Grayscale, denoising, deskewing, contrast normalisation and upscaling small text usually help; binarisation makes segmentation crisp on clean scans. But each step can destroy information: aggressive thresholding kills faint strokes and thin fonts, sharpening amplifies noise, and rotation resampling blurs small glyphs. The rule is to evaluate on the real document distribution, keep the original image, and make preprocessing reversible so you can compare stages rather than guess.",
            },
        ],
        "spoken_answer": (
            "OCR is a pipeline: detect text regions, recognise characters, then rebuild the layout. In the "
            "lesson I implement a tiny version - row bands separate lines, column bands split glyphs, "
            "template matching returns a character and a confidence. A clean page reads perfectly; two "
            "touching glyphs become one wide segment that matches nothing, so it returns '?' with zero "
            "confidence and goes to review. That is the product point: confidence decides what a human "
            "sees. I measure with CER and WER, and the lost-space example shows why both: one character "
            "edit is 0.14 CER but 1.0 WER. Layout matters because a number's meaning depends on its "
            "column, and preprocessing must be validated on real scans rather than assumed."
        ),
        "project_drill": [
            {
                "q": "app/materials/generator.py renders HTML to PDF with Chromium and keeps the HTML when rendering fails. Why is the HTML the more trustworthy artefact?",
                "a": "Because the PDF is a rendered view while the HTML is structured, editable source: when Chromium is missing the function logs the failure and returns False, but the content is not lost. It is the same principle as keeping raw OCR output and confidence next to the parsed fields - the derived artefact can be regenerated, the source cannot. The PDF is for submission; the HTML is for regeneration and inspection.",
            },
            {
                "q": "The same generator also writes a DOCX resume with python-docx. Why produce two formats for the same content?",
                "a": "Because the consumers differ: a PDF preserves the visual layout a human sees, while DOCX is structured text that applicant-tracking systems parse more reliably. That is document understanding in one sentence - the same content has a presentation form and a machine-readable form - and it is why OCR pipelines keep both raw text and layout boxes instead of only the rendered page.",
            },
            {
                "q": "app/api/routes.py's download route resolves the stored path against the data directory and returns 403 outside it, and maps suffixes to media types with an octet-stream fallback. Why both checks?",
                "a": "The path check is security: the database row is a string, and a wrong or tampered value must not become an arbitrary file read - the document equivalent of bounding an OCR box to the image. The media map is interpretation: the browser or ATS needs to know that .pdf is a PDF and .docx a Word file, and an unknown suffix is served as opaque bytes rather than guessed. Neither check makes the document correct; they make handling it safe and predictable.",
            },
            {
                "q": "app/apply/adapters/generic_form.py finds the resume input by label text ('resume', 'cv', 'file', 'upload') and reports the field as unknown when a required resume was not filled. Why text matching with a human fallback instead of a fixed selector?",
                "a": "Because every employer's form is different HTML - there is no stable selector across sites. Matching on semantic label tokens is the same idea as layout parsing: use meaning over brittle coordinates. When it fails it does not guess - it records the unknown field and requests an approval, so a human supplies the answer. That is the confidence-threshold pattern applied to a form.",
            },
            {
                "q": ".gitignore excludes *.pdf and *.docx as 'Generated artefacts that may contain personal data' while keeping docs/screenshots/*.png. Why is that a document-pipeline decision, not just repo hygiene?",
                "a": "Because a generated resume or scanned document contains personal data, and once it is committed it lives in history forever - deletion does not remove it from old commits. Screenshots are documentation and are kept deliberately. An OCR system should treat its inputs the same way: scanned IDs and invoices belong in protected storage, never in the repository, and a text extraction is not automatically safe to log. Data governance is part of the pipeline, not an afterthought.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a third line to the page with a single glyph "
            "and confirm reading order is top to bottom. Finally, damage one template column of 'E' "
            "and see which character it is confused with - and at what confidence."
        ),
        "common_errors": [
            "Treating OCR output as clean text",
            "Reporting only CER when the downstream task is word-level",
            "Auto-accepting low-confidence regions",
            "Ignoring reading order on multi-column documents",
            "Assuming a text-layer extractor can read a scanned page",
            "Committing scanned documents or their outputs to Git",
        ],
        "modifications": [
            "Change the gap in render('HI', gap=0) to 2 and re-read the merged line.",
            "Add a lowercase glyph to FONT and see how case confusion changes the CER.",
            "Print per-glyph confidence instead of the line minimum and compare the routing decisions.",
            "Feed the recogniser a one-pixel-shifted glyph and watch the match score drop.",
        ],
        "challenge": (
            "Add a confidence threshold to a field-level validator: accept a field only if every glyph "
            "is above 0.8 and the value passes a checksum, otherwise mark it for review. Measure how "
            "many errors escape and how many good fields you send to humans as the threshold moves."
        ),
        "interview": [
            {"q": "How would you build an invoice extraction pipeline?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure OCR quality?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When do you send a field to human review?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-ethical": {
        "depth": "full",
        "intro": (
            "In one sentence: an image model is a decision about people, so ethics is measurement - "
            "who is in the data, what the error rates are per group, what is stored about them - and "
            "fairness metrics conflict, so choosing one is a policy decision you must state. This "
            "lesson computes selection rate, TPR and FPR per group, sweeps a threshold, and shows "
            "that matching one criterion breaks another."
        ),
        "what": (
            "Privacy and fairness in vision: collecting and keeping the minimum personal data, "
            "obtaining consent, redacting where possible, and auditing a model's error rates across "
            "groups rather than only overall. Group fairness has several incompatible definitions - "
            "demographic parity, equal opportunity, equalized odds - and a model can satisfy one "
            "while violating another. The engineering job is to measure all of them and make the "
            "trade-off explicit."
        ),
        "why": (
            "Vision models are trained on people and applied to people: faces, bodies, documents, skin. "
            "Dataset skew means worse accuracy for under-represented groups, and an aggregate number "
            "hides exactly that. Images are also personal data that cannot be un-leaked once stored or "
            "committed, and face recognition raises consent and surveillance questions that accuracy "
            "does not answer. Interviewers expect you to know the metrics, their conflicts, and the "
            "non-technical limits."
        ),
        "where": [
            "Face or ID redaction before storage",
            "Auditing detector errors by demographic slice",
            "Resume and document intake that contains personal data",
            "Hiring or screening systems that rank people",
            "Accessibility and assistive vision",
            "Any deployment where a human can be harmed by a false negative",
        ],
        "how": [
            "Define the decision and its harms: who is selected, who is rejected, what a false positive and a false negative cost.",
            "Collect the minimum: only what the purpose needs, with consent and a retention period; redact or hash identifiers.",
            "Measure per group: selection rate, true-positive rate (equal opportunity) and false-positive rate (equalized odds), plus calibration.",
            "Compare criteria: demographic parity asks for equal selection, equal opportunity for equal TPR, equalized odds for both TPR and FPR.",
            "Note the impossibility: with unequal base rates you cannot satisfy all of them at once - choose based on which harm matters.",
            "Sweep the threshold and see what each criterion costs; a threshold change is rarely the real fix.",
            "Fix the ranker, the labels or the features, and re-measure every slice - not only the target one.",
            "Document: data sources, slices measured, gaps found, intended and forbidden uses, review and appeal process.",
        ],
        "tradeoffs": [
            "Utility vs parity: forcing equal selection can lower accuracy or raise false positives for one group.",
            "Group vs individual fairness: equal rates can still treat similar individuals differently, and vice versa.",
            "Measuring bias vs privacy: auditing needs group attributes that are themselves sensitive - collect them separately, with consent, for the audit only.",
            "Accuracy vs coverage: abstaining on uncertain cases protects people but reduces automation.",
            "Redaction vs utility: blurring faces protects privacy and can destroy the signal the task needs.",
            "Transparency vs abuse: documenting limitations builds trust, but detailed failure modes can be exploited.",
            "More data vs better data: more of a skewed dataset reinforces the skew.",
        ],
        "architecture": [
            "purpose and consent: what decision, about whom, with what notice and appeal",
            "data: minimal collection, redaction, retention, access control; sensitive attributes kept only for audit",
            "model: features and objective; protected attributes excluded from the decision path but measured in evaluation",
            "evaluation: per-slice TPR/FPR/selection/calibration with support counts and intervals",
            "decision policy: threshold, abstention, human review - justified by harms",
            "governance: documentation, audit log, incident and complaint process, re-audit on drift",
        ],
        "worked_example": (
            "Two groups of ten, six qualified each, scored by a model. Group A at threshold 0.5: selection "
            "0.50, TPR 0.83, FPR 0.00. Group B at the same threshold: selection 0.40, TPR 0.50, FPR 0.25. "
            "The parity ratio is 0.80 - right at the usual four-fifths screening line - the TPR gap is "
            "0.33 and the FPR gap 0.25. Lower B's threshold to 0.40 and selection equalises (ratio 1.00) "
            "while the FPR gap stays 0.25 and the TPR gap only halves. Lower it to 0.35 and TPR matches "
            "(gap 0.00) but selection overshoots (ratio 1.20) and the FPR gap is unchanged. No threshold "
            "fixes the false positive: that candidate scores 0.55 and is selected at every threshold shown."
        ),
        "skeleton": """GROUP_A = [(1, 0.90), (1, 0.85), (0, 0.35)]
GROUP_B = [(1, 0.90), (0, 0.55)]

def rates(people, threshold):
    # TODO: selection rate, TPR over qualified, FPR over unqualified
    ...

def report(name, people, threshold):
    # TODO: print and return the three rates
    ...

# TODO: report A and B at 0.5, then B at 0.4 and 0.35
# TODO: print parity ratio, TPR gap and FPR gap for each
# TODO: keep the decision record separate from the audit record
""",
        "implementation": """GROUP_A = [(1, 0.90), (1, 0.85), (1, 0.80), (1, 0.75), (1, 0.70), (1, 0.45),
           (0, 0.35), (0, 0.30), (0, 0.20), (0, 0.10)]
GROUP_B = [(1, 0.90), (1, 0.80), (1, 0.70), (1, 0.40), (1, 0.35), (1, 0.30),
           (0, 0.55), (0, 0.20), (0, 0.15), (0, 0.10)]


def rates(people, threshold):
    selected = [score >= threshold for _, score in people]
    qualified = [bool(q) for q, _ in people]
    positives = sum(qualified)
    selection = sum(selected) / len(people)
    tpr = sum(s and q for s, q in zip(selected, qualified)) / max(1, positives)
    fpr = sum(s and not q for s, q in zip(selected, qualified)) / max(1, len(people) - positives)
    return selection, tpr, fpr


def report(name, people, threshold):
    selection, tpr, fpr = rates(people, threshold)
    print(f"{name} @ {threshold:.2f}: selection={selection:.2f} TPR={tpr:.2f} FPR={fpr:.2f}")
    return selection, tpr, fpr


a = report("group A", GROUP_A, 0.5)
for threshold in (0.5, 0.4, 0.35):
    b = report("group B", GROUP_B, threshold)
    print(f"  parity ratio={b[0] / a[0]:.2f} TPR gap={a[1] - b[1]:.2f} FPR gap={b[2] - a[2]:.2f}")

decision = {"candidate": "C-104", "score": 0.81, "decision": "shortlist"}
audit = {"candidate": "C-104", "group": "B"}      # kept for the audit, not the ranker
print("decision record:", decision)
print("audit record:", audit)
""",
        "line_notes": [
            "Each person is (qualified, score): qualification is the ground truth for the audit, not a model input.",
            "`rates` returns three numbers because one is never enough: selection rate answers parity, TPR and FPR answer error fairness.",
            "TPR divides by qualified people, FPR by unqualified - the denominators differ, which is why they can disagree.",
            "Group A is fixed at 0.5; only B's threshold moves, which is exactly the 'lower the bar' policy being tested.",
            "Parity ratio is B's selection rate over A's: 1.0 means equal, below 0.8 is the usual adverse-impact screen.",
            "The TPR gap and FPR gap do not disappear together - at 0.35 the TPR gap is 0.00 but the FPR gap is still 0.25.",
            "The decision record holds what the ranker used; the audit record holds the group label separately, for measurement only.",
        ],
        "expected_output": """group A @ 0.50: selection=0.50 TPR=0.83 FPR=0.00
group B @ 0.50: selection=0.40 TPR=0.50 FPR=0.25
  parity ratio=0.80 TPR gap=0.33 FPR gap=0.25
group B @ 0.40: selection=0.50 TPR=0.67 FPR=0.25
  parity ratio=1.00 TPR gap=0.17 FPR gap=0.25
group B @ 0.35: selection=0.60 TPR=0.83 FPR=0.25
  parity ratio=1.20 TPR gap=0.00 FPR gap=0.25
decision record: {'candidate': 'C-104', 'score': 0.81, 'decision': 'shortlist'}
audit record: {'candidate': 'C-104', 'group': 'B'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A hiring screen is reported as biased: 40% of group B are shortlisted vs 50% of group A. "
            "First do not tune the threshold. Check the denominators: B may have fewer qualified "
            "applicants, in which case equal selection would actually favour B. Compute TPR and FPR "
            "per group, with support counts - a group of ten has huge intervals. Then check the labels: "
            "if 'qualified' came from past hires, the model is learning the past policy, not merit. "
            "Check proxies - a postal code or school correlates with group and leaks into features even "
            "after the attribute is removed. Then the decision: choose the criterion from the harm "
            "model (missing a qualified person vs admitting an unqualified one), write it down, and fix "
            "the ranker rather than the threshold. Re-measure every slice after any change, including "
            "the ones that looked fine."
        ),
        "followups": [
            {
                "q": "What is demographic parity, and why is it not enough?",
                "a": "Parity means the selection rate is equal across groups. It is easy to measure and explain, but it ignores qualification and error rates: in the lesson you can hit parity by lowering B's threshold while a false positive stays selected and the TPR gap only halves. If base rates genuinely differ, parity forces you to select unqualified people or reject qualified ones. It is a screening signal, not a fairness guarantee - the four-fifths rule is exactly that, a screen.",
            },
            {
                "q": "What is the difference between equal opportunity and equalized odds?",
                "a": "Equal opportunity requires equal true-positive rates: among qualified people, the chance of being selected is the same. Equalized odds requires equal TPR and equal FPR: both errors are equalised. Odds is stricter because it also constrains how unqualified people are treated - and with unequal base rates you cannot satisfy parity, opportunity and odds simultaneously, which is the impossibility result. You must choose which harm you are prioritising and say so.",
            },
            {
                "q": "Why doesn't more data fix bias?",
                "a": "Because data encodes the world that produced it: historical hiring patterns, labeler preferences, who was photographed and who was not. More of the same data makes the model more accurate at reproducing that pattern, not fairer. The fixes are different data - representative sampling, better labels, audits - plus measurement, feature review and a policy decision. Adding rows is the cheapest action and the least likely to change a distributional problem.",
            },
            {
                "q": "What does privacy by design mean for an image pipeline?",
                "a": "Minimise collection, state the purpose, obtain consent, and delete what you no longer need. Redact or blur on the edge before storage where the task allows; encrypt at rest; restrict access; keep retention short; never log raw images or commit them. Keep identifiers and sensitive attributes separated from the decision record, as the lesson's two dictionaries show, and prefer derived features over raw pixels when they suffice. Privacy is a property of the pipeline, not a checkbox after the model.",
            },
            {
                "q": "Why document limitations, and what belongs in a model card?",
                "a": "Because undocumented limits are discovered by the people harmed. A model card states the intended use and the forbidden uses, the data and who is represented in it, per-slice results with support counts, known failure modes, privacy handling and the review/appeal path. It is the same honesty as a README's limitations section: it lets a reader decide whether to trust the system for their case, instead of inferring it from a headline metric.",
            },
        ],
        "spoken_answer": (
            "For a vision model that makes decisions about people, ethics is measurement plus governance. "
            "I start with the harm model: who is selected, what a false negative and a false positive cost. "
            "Then I measure per group - selection rate for parity, TPR for equal opportunity, FPR for "
            "equalized odds - and I present them together because they conflict: in the lesson, matching "
            "parity leaves a 0.25 FPR gap, and matching TPR overshoots parity. With unequal base rates you "
            "cannot satisfy all criteria, so the choice is a policy decision that must be written down. "
            "On the privacy side: collect the minimum, redact before storage, keep sensitive attributes only "
            "for the audit, never commit documents, and document the limits and the appeal path. More data "
            "does not fix bias; better data, better measurement and a stated policy might."
        ),
        "project_drill": [
            {
                "q": "app/domain/eligibility.py marks an unverifiable requirement as UNKNOWN rather than FAIL, and the verdict becomes POTENTIALLY eligible. Why is that the fair default?",
                "a": "Because a rejection is a real, hard-to-reverse harm, and the system does not actually know the answer - the profile has no marks recorded, or the experience may be internship-only. UNKNOWN routes the case to a human, while FAIL would silently exclude a possibly qualified person. It is the decision-level version of an abstention: when the evidence is missing, do not guess. The same principle applies to a vision model that is uncertain on a slice - abstain and review rather than predict confidently.",
            },
            {
                "q": "EligibilityResult.add defaults blocking to True for FAIL/UNKNOWN and False for PASS/NOTE. Why must a NOTE never change the verdict?",
                "a": "Because a NOTE is a preference or a caution - remote work not listed as acceptable, an unpaid role - not a legal requirement. If it blocked, soft factors would masquerade as ineligibility and the verdict would be unfair and unexplainable. Separating hard requirements from preferences is the same discipline as separating a metric from a policy: the measurement informs the decision, it does not silently become it.",
            },
            {
                "q": "app/apply/runner.py pauses on a CAPTCHA or sign-in, moves the application to awaiting_human_verification and requests approval instead of continuing. Why is that an ethical control and not just a technical one?",
                "a": "Because bypassing an access control to submit an application would violate the site's terms and the candidate's consent about what is automated. Pausing keeps a human in the loop for the step the machine should not take, and the approval record makes it auditable. It is the same boundary as redacting a face instead of storing it: the fact that you could automate something does not mean you should.",
            },
            {
                "q": ".gitignore excludes config/profile.local.yaml, the documents, cookies and browser directories, and generated PDF/DOCX. Why do cookies and browser state belong in that list?",
                "a": "Because they are credentials and behavioural traces: a session cookie can impersonate the user, and browser state contains history and personal data. Committing them leaks accounts into permanent Git history. Documents and generated resumes are personal data too; profile.local.yaml holds the real profile. The pattern is data minimisation - keep personal state outside the repository, and keep only what the purpose requires.",
            },
            {
                "q": "app/materials/truthfulness.py warns on unverifiable percentages but fails on an email that does not match the profile. Why the different severity?",
                "a": "Because the harms differ. A percentage claim that cannot be verified is a credibility risk to review; a wrong email is an identity error that can send a real application to a stranger or impersonate someone. The checker encodes that ranking - warn when uncertain, fail when wrong - which is exactly how an evaluation should treat unanswerable vs incorrect: separate buckets, separate consequences, never one average.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then move B's unqualified 0.55 score to 0.30 and "
            "re-run the sweep - the FPR gap should collapse. Explain why a threshold change can fix "
            "that gap now but could not fix it before."
        ),
        "common_errors": [
            "Believing bias is solved by more data",
            "Reporting only aggregate accuracy",
            "Removing the protected attribute and calling the model fair - proxies remain",
            "Optimising one parity metric while ignoring error rates",
            "Collecting sensitive attributes without consent or purpose",
            "Training on scraped faces without consent",
            "Shipping without documented limitations or an appeal path",
        ],
        "modifications": [
            "Give group B a lower qualification rate and recompute parity - does the conclusion change?",
            "Add a third group with a different base rate and a different threshold.",
            "Find the threshold that equalises FPR, and report what happens to TPR and selection.",
            "Delete the audit record and describe what evaluation you lose.",
        ],
        "challenge": (
            "Write a one-page decision memo for a deployment with a 0.80 parity ratio and a 0.25 FPR "
            "gap: choose which criterion to prioritise, justify it from the harms, propose a "
            "mitigation that is not a threshold change, and state how you will measure whether it "
            "worked without collecting more personal data than necessary."
        ),
        "interview": [
            {"q": "How do you audit a model for bias?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between demographic parity and equal opportunity?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle personal data in a CV pipeline?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
