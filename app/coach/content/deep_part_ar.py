"""Deep-topic blueprints, batch AR.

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
    "ml-supervised-unsupervised": {
        "depth": "full",
        "intro": (
            "In one sentence: the labels decide the question - with a target you learn a mapping "
            "(supervised), without one you look for structure (unsupervised) - and the same data "
            "can support either. This lesson covers the mechanism, why unlabelled problems need a "
            "different evaluation, working code, a real bug and the follow-ups."
        ),
        "what": (
            "Supervised learning fits a function from features to a known target: classification "
            "when the target is a category, regression when it is a number. The algorithm is "
            "incidental - a decision tree can do either. Unsupervised learning never sees a "
            "target: clustering partitions points by similarity, dimensionality reduction "
            "compresses them, anomaly detection ranks how unusual each one is. Semi-supervised "
            "learning mixes a few labels with many unlabelled points, and self-supervised learning "
            "manufactures targets from the data itself (the next token, a masked token), so it is "
            "supervised in mechanism but needs no human labels."
        ),
        "why": (
            "From the topic: labels decide the problem type, and the business question should "
            "drive the choice. Labels are expensive, slow and biased; unlabelled data is "
            "abundant. A supervised model can only answer the question you thought to label, "
            "while an unsupervised method can surface structure you did not know to ask about - "
            "but it comes with no ground truth to check the answer against. That is why the "
            "evaluation story, not the algorithm, is the hard part: accuracy is defined only "
            "when a target exists."
        ),
        "where": [
            "Churn or interview prediction from labelled outcomes (supervised classification)",
            "Customer segmentation from behaviour (unsupervised clustering)",
            "Topic discovery in a document corpus (clustering plus interpretation)",
            "Anomaly detection for fraud or broken sensors (unsupervised ranking)",
            "Embedding and retrieval pipelines (self-supervised representations)",
            "Pseudo-labelling when only a fraction of rows are annotated (semi-supervised)",
            "Dimensionality reduction before a supervised model (PCA as a feature step)",
        ],
        "how": [
            "Write the question first: is there a target, or are you looking for structure?",
            "If labelled examples exist, it is supervised: split train/validation/test before touching the data.",
            "Match the loss to the target - cross-entropy for classes, mean squared error for numbers.",
            "Fit on train, tune on validation, report once on test; never fit a scaler or selector on test.",
            "If no labels exist, define what 'similar' means: a distance and a representation, with features scaled first.",
            "Run the unsupervised method and treat its output as a hypothesis, not an answer.",
            "Interpret clusters with centroids and - afterwards - the labels you did not use for fitting.",
            "Evaluate differently: accuracy and F1 need labels; clustering uses silhouette, stability across seeds or a downstream task, and ARI only when labels exist for checking.",
            "If the structure proves useful, annotate it and switch to supervised learning - clustering often manufactures labels for the next model.",
            "Keep the boundary explicit in one project: an unsupervised feature step may feed a supervised model, but the labels must never leak into the unsupervised fit.",
        ],
        "tradeoffs": [
            "Labels vs certainty: supervised results are measurable against ground truth; unsupervised results need interpretation and are easy to over-read.",
            "Discovery vs prediction: clustering can find an unexpected segment but cannot say whether it matters; a supervised model predicts only what you labelled.",
            "k is a choice: k-means does not decide how many clusters exist - the elbow, silhouette or domain sense do.",
            "Purity vs chance: purity rises with k and ignores misassignment, so it cannot select k; ARI corrects for chance and is permutation-invariant.",
            "Scale: k-means and PCA are distance-based, so an unscaled money column dominates; trees split one feature at a time and are immune.",
            "Semi-supervised gains depend on the unlabelled data resembling the labelled set; pseudo-labels amplify early mistakes.",
            "Interpretability: cluster centroids are descriptive, but a supervised coefficient is tied to a target you can defend.",
        ],
        "architecture": [
            "supervised: data -> features -> train/validation/test -> model -> predictions -> label-based metric",
            "unsupervised: data -> scaled features -> similarity and k -> structure -> interpretation -> downstream check",
            "semi/self-supervised: data -> generated or partial targets -> representation -> supervised head",
            "leakage boundary: exploratory fits may see all data, but any transform feeding a supervised cross-validation must be fit inside the training fold only",
        ],
        "worked_example": (
            "One feature, eight points, two classes (A at 1, 2, 8, 9 and B at 3, 10, 12, 13). "
            "A supervised 1-nearest-neighbour classifier scored by leave-one-out gets 6/8 = 0.75: "
            "the point at 3 is predicted A because 2 is nearer than 10. K-means, which never sees "
            "the labels, splits at k=2 into [1, 2, 3] and [8, 9, 10, 12, 13] - both clusters mix A "
            "and B. Purity (majority label per cluster, summed) is 5/8 = 0.625. With k=3 it is "
            "0.750 and with k=4 it is 0.875, higher than the supervised accuracy although nothing "
            "improved: purity mechanically rises with more clusters. That is the lesson in one "
            "run - cluster ids are arbitrary, class labels are the target, and a number that grows "
            "with k is not a model-selection criterion."
        ),
        "skeleton": """DATA = [(1, "A"), (2, "A"), (3, "B"), (8, "A"), (9, "A"), (10, "B"), (12, "B"), (13, "B")]


def kmeans(values, k, init):
    # TODO: assign each value to the nearest center
    # TODO: move each center to the mean of its group (keep it if the group is empty)
    ...


def purity(groups, labels):
    # TODO: for each group, count its majority label and sum those counts
    ...


# TODO: 1-NN leave-one-out accuracy - this one uses the labels
# TODO: run k-means for k=2, 3, 4 and print purity for each
# TODO: explain why purity must not be used to choose k
""",
        "implementation": """DATA = [(1, "A"), (2, "A"), (3, "B"), (8, "A"), (9, "A"), (10, "B"), (12, "B"), (13, "B")]


def kmeans(values, k, init, iters=20):
    centers = [float(c) for c in init]
    for _ in range(iters):
        groups = [[] for _ in range(k)]
        for value in values:
            j = min(range(k), key=lambda i: abs(value - centers[i]))
            groups[j].append(value)
        updated = [sum(g) / len(g) if g else centers[i] for i, g in enumerate(groups)]
        if updated == centers:
            break
        centers = updated
    return centers, groups


values = [x for x, _ in DATA]
labels = [y for _, y in DATA]
print("values:", values)
print("labels:", labels)

correct = 0
for i, (x, y) in enumerate(DATA):
    others = [point for j, point in enumerate(DATA) if j != i]
    prediction = min(others, key=lambda point: abs(point[0] - x))[1]
    correct += prediction == y
print("supervised 1-NN leave-one-out accuracy:", correct / len(DATA))

for k, init in [(2, [values[0], values[-1]]), (3, [values[0], 8, values[-1]]), (4, [values[0], 8, 10, values[-1]])]:
    centers, groups = kmeans(values, k, init)
    purity = 0
    print(f"k={k} centers: {[round(c, 2) for c in centers]}")
    for group in groups:
        names = [labels[values.index(v)] for v in group]
        majority = max(set(names), key=names.count)
        purity += names.count(majority)
        print(f"  {group} -> {names}")
    print(f"  purity: {purity}/{len(DATA)} = {purity / len(DATA):.3f}")""",
        "line_notes": [
            "`values` and `labels` are printed separately because k-means below receives only `values` - the labels exist for interpretation.",
            "One iteration is assign-then-update: every point goes to its nearest center, then each center moves to its group's mean.",
            "Convergence is when the centers stop changing; the loop is capped at 20 iterations because k-means is not guaranteed to converge quickly.",
            "Initialisation matters: k-means minimises a non-convex objective and settles in a local optimum, which is why production code runs it several times (`n_init`).",
            "`purity` is computed after clustering, using labels the algorithm never saw - it measures agreement, not learning.",
            "Purity rises with k: at k equal to the number of points it is 1.0, so it can never choose k.",
            "The leave-one-out loop is supervised: each prediction is checked against the label that was hidden from it.",
            "0.75 (supervised) and 0.750 (k=3 purity) are numerically equal but answer different questions - prediction accuracy vs post-hoc cluster agreement.",
        ],
        "expected_output": """values: [1, 2, 3, 8, 9, 10, 12, 13]
labels: ['A', 'A', 'B', 'A', 'A', 'B', 'B', 'B']
supervised 1-NN leave-one-out accuracy: 0.75
k=2 centers: [2.0, 10.4]
  [1, 2, 3] -> ['A', 'A', 'B']
  [8, 9, 10, 12, 13] -> ['A', 'A', 'B', 'B', 'B']
  purity: 5/8 = 0.625
k=3 centers: [2.0, 9.0, 12.5]
  [1, 2, 3] -> ['A', 'A', 'B']
  [8, 9, 10] -> ['A', 'A', 'B']
  [12, 13] -> ['B', 'B']
  purity: 6/8 = 0.750
k=4 centers: [2.0, 8.5, 10.0, 12.5]
  [1, 2, 3] -> ['A', 'A', 'B']
  [8, 9] -> ['A', 'A']
  [10] -> ['B']
  [12, 13] -> ['B', 'B']
  purity: 7/8 = 0.875""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A segmentation notebook reports 92% accuracy, then 8% when the random seed "
            "changes. The code mapped each cluster id to the majority label and computed "
            "accuracy. Cluster ids are arbitrary - swapping two ids swaps the mapping and the "
            "number collapses - and the mapping was fitted on the same points it scored. "
            "Diagnose before editing: print the contingency table (cluster x class), the number "
            "of clusters, the feature scales and whether k was chosen by looking at labels. "
            "Check scaling too: if annual income is in rupees and age in years, distance is "
            "income. Fixes, in order of cost: report ARI (permutation-invariant) or the "
            "contingency table for agreement; choose k with silhouette or stability across "
            "seeds; scale features; and if prediction is the goal, train a supervised model with "
            "proper cross-validation instead. Confirm with a seed sweep: a trustworthy clustering "
            "is stable, while an accuracy that jumps from 92 to 8 is a mapping artefact."
        ),
        "followups": [
            {
                "q": "If clustering outputs cluster labels, why is it still unsupervised?",
                "a": "Because the algorithm never receives a target. The ids it returns are an arbitrary partition of the input, not ground truth: renaming cluster 0 to 3 changes nothing. Supervised learning is defined by learning from (x, y) pairs, not by producing a column that looks like y. The moment you annotate clusters with human labels and train on them, the next model is supervised.",
            },
            {
                "q": "How do you evaluate clustering when you have no labels?",
                "a": "Internal metrics: silhouette (cohesion vs separation), Davies-Bouldin, inertia with the elbow. Stability: rerun with different seeds or subsamples and measure ARI between runs. Downstream utility: do the clusters help a real task such as retention or routing? Domain review: do the centroids describe recognisable segments? If labels exist but were not used for fitting, ARI or mutual information are fair post-hoc checks - never accuracy on arbitrary ids.",
            },
            {
                "q": "Where does self-supervised learning sit on this spectrum?",
                "a": "Mechanically it is supervised: there is a loss and a target. But the target is generated from the data itself (next token, masked token, an augmented view), so no human labelling is needed. It is how modern language and vision backbones are pretrained, usually followed by a supervised or unsupervised downstream step. The label question is about where the target came from, not about the loss.",
            },
            {
                "q": "Why does scaling matter for k-means but not for a decision tree?",
                "a": "K-means minimises Euclidean distance, so a feature with a large numeric range dominates the sum of squares. A tree splits one feature at a time on thresholds and is invariant to monotone rescaling. PCA is covariance-based and has the same problem as k-means. Scaling is a property of the algorithm, not a universal preprocessing rule.",
            },
            {
                "q": "When would you deliberately choose clustering over a supervised model for a business question?",
                "a": "When there is no target yet: exploring customer behaviour, compressing features, finding anomalies, or generating candidate segments to name. It is also useful as a preprocessing step (cluster id as a feature) and when labels are too costly or biased. Once the decision is known and labels exist, supervised learning is usually the better predictor - clustering remains a discovery tool.",
            },
        ],
        "spoken_answer": (
            "The labels decide the question. With a target I learn a mapping from features to it - "
            "classification or regression depending on the target type - and I evaluate against "
            "held-out labels. Without a target I look for structure: clustering, dimensionality "
            "reduction, anomaly detection - and I evaluate with internal metrics, stability or a "
            "downstream task, because there is no ground truth. In my demo, k-means on one "
            "feature mixes the two classes, and purity goes 0.625, 0.750, 0.875 as k grows, which "
            "shows why purity cannot choose k. The supervised leave-one-out baseline was 0.75. "
            "Semi- and self-supervised methods sit in between: they use a few labels or invent "
            "targets from the data. I would choose supervised for a known decision, unsupervised "
            "for discovery, and I would keep the labels out of any unsupervised fit so the later "
            "evaluation is honest."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py fits LogisticRegression and KMeans on the same iris data, then prints accuracy for the first and adjusted Rand score for the second. Why different metrics?",
                "a": "Because the outputs mean different things. LogisticRegression is supervised: its predictions are class ids in the label space, so accuracy is meaningful. KMeans never sees y: its cluster ids are arbitrary, so accuracy would depend on how the ids happened to line up. ARI compares the two partitions up to any relabelling and corrects for chance - the honest way to ask whether the clusters recovered the classes, and still only a check, not the objective.",
            },
            {
                "q": "In the same snippet KMeans is fit on X only, while the labels are used for the ARI print. Does that make it supervised?",
                "a": "No. Using y after fitting to evaluate structure is not learning from y. If y entered the fit - choosing k by label purity, for instance - the comparison would be optimistic. Keeping the fit label-free is exactly what makes the ARI a fair check.",
            },
            {
                "q": "app/domain/scoring.py weights six hand-set dimensions (skills 30%, education 15%, and so on) into a match score. Is that supervised learning?",
                "a": "No - it is a deterministic rule with hand-set weights: no training data, no labels, no fitted parameters. It is a metric. If you collected outcomes (interviewed, rejected) and fitted the weights to predict them, it would become supervised or ranking learning; grouping applicants by their scores without outcomes would be unsupervised.",
            },
            {
                "q": "app/coach/content/coding.py has the exercise ml-kmeans-step: assign, then recompute centroids, keeping the old centroid for an empty cluster. Why keep it instead of dropping the cluster?",
                "a": "Because k is fixed by the caller: returning fewer centroids changes the shape of the output and shifts every later index. An empty cluster has no evidence to move, so keeping its previous position lets a future point claim it. The exercise also notes that convergence is when assignments stop changing, not when centroids move less than an arbitrary epsilon - the assignments define the partition.",
            },
            {
                "q": "app/coach/gaps.py counts the skills required across stored job descriptions. Would clustering jobs by those skill vectors be supervised or unsupervised - and why does the report use counts?",
                "a": "Unsupervised: there is no target, only job descriptions represented as skill counts. Clustering would group similar roles, but the counts are explainable and directly actionable ('SQL is requested by 40 companies'), while clusters would need naming and validation. The report chooses descriptive statistics because the question is what is missing, not what groups exist.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the k=4 initialisation to "
            "[2, 8, 9, 10] and see whether it still reaches the same clusters - k-means is a local "
            "optimiser. Finally, write the contingency table for k=2 and explain why purity 0.625 "
            "is not '62.5% accuracy'."
        ),
        "common_errors": [
            "Calling clustering supervised because it outputs labels",
            "Assuming more labels always produce a better model",
            "Confusing the algorithm with the task",
            "Computing accuracy on arbitrary cluster ids",
            "Choosing k by purity, which always rises with k",
            "Forgetting to scale features before distance-based methods",
            "Fitting a scaler or PCA on the test set",
        ],
        "modifications": [
            "Implement ARI and compare it with purity for k=2, 3 and 4.",
            "Standardise the values (subtract the mean, divide by the standard deviation) and rerun - the clusters are unchanged because scaling is monotone in 1-D. Explain why.",
            "Add a second feature that is 1000x larger and show k-means effectively ignoring the first.",
            "Annotate the clusters with their majority label and use that as a target for a supervised model.",
        ],
        "challenge": (
            "Generate two interleaving moons (or two rings), run k-means and a density-based "
            "method on them, and explain which structure each can and cannot find. Report ARI "
            "against the true labels for both and decide which metric you would trust to pick a "
            "method."
        ),
        "interview": [
            {"q": "Explain supervised vs unsupervised learning and classify three real problems.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a clustering you cannot label?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is self-supervised learning supervised?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-loss": {
        "depth": "full",
        "intro": (
            "In one sentence: the loss is the only thing the optimiser sees - it turns predictions "
            "and targets into one scalar whose gradient tells the model how to change - so the "
            "choice of loss decides what the model is punished for. This lesson covers the "
            "mechanism, the loss-versus-metric distinction, working code, a real bug and the "
            "follow-ups."
        ),
        "what": (
            "A loss is a scalar per sample, reduced over a batch, that measures how wrong a "
            "prediction is. Cross-entropy for classification, binary cross-entropy for two "
            "classes, mean squared error for regression, pairwise or contrastive losses for "
            "ranking and embeddings. The loss must be differentiable (or have a usable "
            "subgradient); the metric you report need not be. A metric measures the business "
            "outcome (F1, Recall@k, MAE in rupees); the loss measures what gradient descent can "
            "actually minimise."
        ),
        "why": (
            "From the topic: the loss defines what the model optimises, and the metric you "
            "report may differ from the loss - optimising the wrong loss gives the wrong "
            "behaviour. The shape of the loss also decides how large the gradient is when the "
            "model is confidently wrong, and how much each class or example contributes. That is "
            "why accuracy cannot be the loss (it is not differentiable and ignores confidence), "
            "and why a model can have a falling loss with a flat business metric."
        ),
        "where": [
            "Classification and multi-class tagging (cross-entropy)",
            "Binary decisions: fraud, churn, click (binary cross-entropy)",
            "Regression: price, demand, time-to-event (MSE, MAE, Huber)",
            "Embedding and retrieval training (contrastive, triplet)",
            "Ranking and recommendation (pairwise logistic, BPR)",
            "Language models (token-level cross-entropy)",
            "Object detection (classification loss plus box regression)",
            "RLHF (a preference loss over a reward model)",
        ],
        "how": [
            "Predict logits and apply no activation before a loss that expects logits.",
            "Cross-entropy: L = -log softmax(z)[y] = logsumexp(z) - z[y]; its gradient wrt z is softmax(z) - onehot(y).",
            "Binary cross-entropy with logits: L = max(z, 0) - z*y + log(1 + exp(-|z|)); its gradient is sigmoid(z) - y.",
            "MSE: L = mean((pred - y)^2), gradient 2(pred - y)/n - and if pred = sigmoid(z), the gradient also carries sigmoid'(z) = p(1-p).",
            "Reduce deliberately: mean vs sum changes the gradient scale with batch size; pick one and keep it everywhere.",
            "Reweight examples: a class weight, or (1 - p_t)^gamma for focal loss, changes what the model spends capacity on.",
            "Regularise targets: label smoothing mixes the one-hot with uniform, so the model is not pushed to infinite confidence.",
            "Report metrics separately: threshold or rank the predictions, then compute accuracy, F1, Recall@k or MAE.",
            "Watch calibration: weighting and smoothing change what the probabilities mean.",
            "Debug with per-example losses, not only the mean.",
        ],
        "tradeoffs": [
            "CE vs MSE for classification: CE has well-scaled gradients; MSE through a softmax vanishes when the model is confidently wrong.",
            "Mean vs sum reduction: mean is independent of batch size; sum silently scales the effective learning rate.",
            "MSE vs MAE: squared error punishes outliers, absolute error is robust but non-smooth at zero; Huber blends them.",
            "Class weights vs resampling vs threshold tuning: weights change the loss (and calibration), resampling changes the data, threshold tuning changes only the decision.",
            "Focal loss: down-weights easy examples, but adds a hyperparameter and can starve learning of the majority class.",
            "Label smoothing: better calibration and regularisation, but it harms distillation and cases where sharp probabilities matter.",
            "Metric-aligned losses (e.g. ranking losses for Recall@k) target what you report but are often harder to optimise and to debug.",
        ],
        "architecture": [
            "training: data -> model -> logits -> loss -> autograd -> optimizer -> updated weights",
            "evaluation: data -> model -> logits -> metric (threshold or rank) -> report",
            "loss vs metric: the loss must be differentiable and decomposable per example; the metric can be non-differentiable, global (F1, AUC) and business-specific",
            "class balance: sampler, class weight, focal term and threshold are four different interventions, not one",
        ],
        "worked_example": (
            "On a three-class prediction the confident-wrong example has p_true = 0.0049: "
            "cross-entropy is 5.3182 and its gradient on the true class is -0.9951, while MSE is "
            "0.5304 with a gradient of only -0.0032. The MSE gradient is multiplied by "
            "p(1 - p) from the softmax, so a saturated wrong prediction barely moves; CE does not "
            "have that factor. Label smoothing changes the target from [1, 0, 0] to "
            "[0.9, 0.05, 0.05] and raises the loss on a confident correct prediction from 0.0247 "
            "to 0.4747. On a 90/10 imbalanced set, a constant 0.1 predictor scores 90% accuracy "
            "but zero recall on the positives, with BCE 0.3251 and class-weighted BCE 2.1672. "
            "Focal loss on a positive at p = 0.95 contributes 0.0001 instead of 0.0513, while a "
            "hard positive at 0.55 still contributes 0.1211."
        ),
        "skeleton": """import math


def softmax(logits):
    # TODO: subtract the max, exponentiate, normalise
    ...


def cross_entropy(probs, target):
    # TODO: -log p[target]
    ...


def mse(probs, target):
    # TODO: mean squared error against the one-hot target
    ...


def ce_grad(probs, target):
    # TODO: d loss / d logits
    ...


def mse_grad(probs, target):
    # TODO: the same derivative through the softmax
    ...


# TODO: compare a confident-correct and a confident-wrong prediction
# TODO: label smoothing, class imbalance, focal loss
""",
        "implementation": """import math


def softmax(logits):
    top = max(logits)
    exps = [math.exp(z - top) for z in logits]
    total = sum(exps)
    return [e / total for e in exps]


def cross_entropy(probs, target):
    return -math.log(probs[target])


def mse(probs, target):
    return sum((p - (1.0 if i == target else 0.0)) ** 2 for i, p in enumerate(probs)) / len(probs)


def ce_grad(probs, target):
    return [p - (1.0 if i == target else 0.0) for i, p in enumerate(probs)]


def mse_grad(probs, target):
    n = len(probs)
    return [2 * (p - (1.0 if i == target else 0.0)) * p * (1 - p) / n for i, p in enumerate(probs)]


for name, logits, target in [
    ("confident right", [4.0, 0.0, -1.0], 0),
    ("confident wrong", [-4.0, 1.0, 0.0], 0),
]:
    probs = softmax(logits)
    print(f"{name}: p_true={probs[target]:.4f}")
    print(f"  CE  loss={cross_entropy(probs, target):.4f} grad_true={ce_grad(probs, target)[target]:+.4f}")
    print(f"  MSE loss={mse(probs, target):.4f} grad_true={mse_grad(probs, target)[target]:+.4f}")

probs = softmax([4.0, 0.0, -1.0])
eps = 0.1
smooth_targets = [(1 - eps) if i == 0 else eps / 2 for i in range(3)]
smoothed = -sum(t * math.log(p) for t, p in zip(smooth_targets, probs))
print(f"one-hot CE={cross_entropy(probs, 0):.4f} smoothed CE={smoothed:.4f}")

labels = [1] * 10 + [0] * 90
constant = [0.1] * 100
bce = -sum(y * math.log(p) + (1 - y) * math.log(1 - p) for y, p in zip(labels, constant)) / len(labels)
accuracy = sum((p >= 0.5) == bool(y) for y, p in zip(labels, constant)) / len(labels)
weights = [9.0 if y else 1.0 for y in labels]
weighted = -sum(w * (y * math.log(p) + (1 - y) * math.log(1 - p)) for w, y, p in zip(weights, labels, constant)) / len(labels)
print(f"base-rate model: accuracy={accuracy:.2f} BCE={bce:.4f} weighted BCE={weighted:.4f}")


def focal(p, y, gamma=2.0):
    pt = p if y == 1 else 1 - p
    return -((1 - pt) ** gamma) * math.log(pt)


for p_pos in (0.95, 0.55):
    print(f"positive p={p_pos}: BCE={-math.log(p_pos):.4f} focal={focal(p_pos, 1):.4f}")""",
        "line_notes": [
            "Subtracting `max(logits)` before `exp` prevents overflow; the softmax value is mathematically unchanged.",
            "`cross_entropy` reads only the true class's probability - p_true = 0.0049 gives a loss of 5.3182.",
            "The CE gradient is `p - onehot`: on a confidently wrong prediction the true class's gradient is about -1, so the model is pushed hard.",
            "`mse_grad` carries the `p * (1 - p)` factor of the softmax, so the same wrong prediction gets -0.0032 - roughly 300x smaller. That saturation, not the loss value, is why classification uses cross-entropy.",
            "Label smoothing changes the target to [0.9, 0.05, 0.05]; on a confident correct prediction the CE rises from 0.0247 to 0.4747.",
            "A constant 0.1 probability scores 90% accuracy because everything is negative at the 0.5 threshold - yet recall on the ten positives is zero. Weighted BCE (2.1672) exposes what accuracy hid.",
            "Focal loss multiplies CE by (1 - p_t)^2: an easy positive at 0.95 contributes 0.0001 instead of 0.0513, while a hard one at 0.55 still contributes 0.1211.",
        ],
        "expected_output": """confident right: p_true=0.9756
  CE  loss=0.0247 grad_true=-0.0244
  MSE loss=0.0003 grad_true=-0.0004
confident wrong: p_true=0.0049
  CE  loss=5.3182 grad_true=-0.9951
  MSE loss=0.5304 grad_true=-0.0032
one-hot CE=0.0247 smoothed CE=0.4747
base-rate model: accuracy=0.90 BCE=0.3251 weighted BCE=2.1672
positive p=0.95: BCE=0.0513 focal=0.0001
positive p=0.55: BCE=0.5978 focal=0.1211""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fraud model's validation loss keeps falling while F1 on the fraud class "
            "collapses. The loss is the mean binary cross-entropy over a 99:1 dataset, so it is "
            "dominated by the negative class and can improve while the model gets sharper on "
            "'not fraud'. Diagnose before editing: print the confusion matrix at the current "
            "threshold, per-class recall and the predicted-probability histogram for each class. "
            "Check four things: (1) the threshold - 0.5 is arbitrary, especially after class "
            "weighting, which shifts probabilities; (2) the metric - PR-AUC and recall@fixed-FPR "
            "see what accuracy and loss hide; (3) leakage or a shuffled label bug, which would "
            "make the loss look great; (4) whether the loss is computed on probabilities that "
            "already went through a sigmoid twice (a classic double-sigmoid bug makes the loss "
            "flat and wrong). Fix the cheapest cause first: align the loss weighting with the "
            "decision cost, tune the threshold on validation, and re-measure the same split "
            "before and after. Never conclude 'the model got worse' from one aggregate number."
        ),
        "followups": [
            {
                "q": "Why cross-entropy instead of MSE for classification?",
                "a": "Cross-entropy is the negative log-likelihood of the correct categorical distribution - a proper scoring rule - and it is convex in the logits for a linear model. Its gradient, softmax minus one-hot, does not vanish when the prediction is confidently wrong. MSE through a softmax picks up the p(1-p) factor and shrinks exactly in that case. MSE still trains, just slower and less aligned with the probabilistic model.",
            },
            {
                "q": "When is MAE better than MSE?",
                "a": "When the target has outliers or heavy tails: MAE's gradient has constant magnitude, so one extreme point cannot dominate the update, and it estimates the conditional median instead of the mean. The costs are a non-smooth point at zero and slower convergence near the optimum; Huber loss keeps the robustness for large errors and the smoothness near zero.",
            },
            {
                "q": "What does label smoothing do, and when does it hurt?",
                "a": "It replaces the one-hot target with (1 - eps) on the true class and eps spread over the rest. That discourages infinite confidence, usually improves calibration and can improve generalisation. It hurts when the exact probabilities matter - distillation from a teacher, confidence-based abstention - and when classes are truly exclusive and sharp predictions are the goal.",
            },
            {
                "q": "How do class weights interact with calibration?",
                "a": "They change the effective prior of the training objective, so the output probabilities no longer estimate the true frequency - a weighted model is deliberately biased toward the minority class. That is fine for ranking, dangerous if you read the scores as probabilities. Either recalibrate on a held-out set or move the decision threshold instead of reweighting.",
            },
            {
                "q": "Give an example where the loss and the metric disagree.",
                "a": "Imbalanced fraud detection: BCE keeps improving as the model sharpens on the majority class while PR-AUC or recall at a fixed false-positive rate saturates. Retrieval: a contrastive loss improves the average margin but Recall@k depends only on the top-k cutoff. Generation: token-level CE improves while human preference or BLEU stalls. The gap is why offline training always ends with a separate metric evaluation.",
            },
        ],
        "spoken_answer": (
            "The loss is the objective the optimiser actually sees, so it decides what the model "
            "is punished for. For classification I use cross-entropy from logits, which is the "
            "negative log-likelihood of the true class: its gradient is softmax minus the one-hot "
            "target, so a confidently wrong prediction gets a strong correction. Mean squared "
            "error is for regression; through a softmax it carries a p(1-p) factor and nearly "
            "vanishes exactly when the model is most wrong - that is why it is a poor "
            "classification loss, not because of its value but because of its gradient. I keep "
            "the loss and the metric separate: the loss must be differentiable and decomposable, "
            "the metric can be F1, Recall@k or rupees of error. Class weights, focal loss and "
            "label smoothing change the objective, and they also change calibration, so I "
            "re-evaluate the metric and the threshold after using them. In the demo, the same "
            "wrong prediction had a CE gradient of about -1 and an MSE gradient of -0.003."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has the exercise dl-cross-entropy: return -log(softmax(logits)[target]) using log-sum-exp. Why compute it from logits instead of taking the log of the softmax output?",
                "a": "Because softmax can round a very negative probability to exactly 0, and log(0) is -inf. log-sum-exp computes logsumexp(z) - z[target] without ever forming the tiny probability, so the loss stays finite and accurate for large logit gaps. It is the same maths with better numerical behaviour - which is why frameworks expose cross_entropy over logits.",
            },
            {
                "q": "The same file has dl-softmax with the case [[1000, 1000]] expected to be [0.5, 0.5]. What is that case testing, and what would happen without the max subtraction?",
                "a": "It tests overflow: exp(1000) is inf in floating point, so inf/inf would be nan. Subtracting the maximum makes the exponents 0, and the result is exactly 0.5/0.5. It also shows that softmax is shift-invariant - adding a constant to every logit changes nothing - which is the same reason cross-entropy can be computed stably from logits.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py evaluates MSE and BCE on the same good/bad probability vectors. Why is BCE the standard for these 0/1 targets?",
                "a": "The targets are binary outcomes, so the likelihood is Bernoulli and BCE is its negative log-likelihood - a proper scoring rule. MSE on probabilities also trains, but it treats the target as a Gaussian mean, its gradient vanishes as p approaches 0 or 1, and it rewards overconfidence less sharply. For binary classification the probabilistic model is BCE; MSE belongs to regression.",
            },
            {
                "q": "app/coach/evaluation.py produces a final score from five weighted dimensions plus caps. What makes it a metric rather than a loss?",
                "a": "Nothing optimises it by gradient descent: it is computed after the answer, with hand-set weights, non-differentiable caps and an optional bounded LLM adjustment. It exists to rank answers and give feedback. A loss must be differentiable, decomposable per example and minimised during training - here no training happens at all.",
            },
            {
                "q": "app/domain/scoring.py weights six job-match dimensions into a total. If you trained those weights on application outcomes, what would change mathematically?",
                "a": "It would become a supervised ranking or regression objective: the weights would be fitted to maximise the likelihood of the outcomes, or a pairwise ranking loss, and you would need a time-based train/test split to avoid leakage. Until then it is a hand-set metric - like reporting a loss without ever optimising it.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the wrong prediction's logits to "
            "[-1, 4, 0] and compare the CE and MSE gradients again - explain why the gap grows. "
            "Finally, set all class weights to 1 and explain which line of output stops looking "
            "alarming, and why that is misleading."
        ),
        "common_errors": [
            "Applying sigmoid or softmax and then a loss that expects logits (double activation)",
            "Taking log of a probability without clipping, so a single example yields -inf or nan",
            "Minimising loss always improves the business metric",
            "Using accuracy as a loss, or reporting only accuracy for an imbalanced target",
            "Forgetting the reduction, so the learning rate depends on batch size",
            "Comparing losses computed with different reductions or targets",
            "Treating class-weighted probabilities as calibrated",
            "Optimising a metric that cannot be decomposed and calling it a loss",
        ],
        "modifications": [
            "Add Huber loss and compare it with MSE on one large outlier.",
            "Change the reduction from mean to sum and observe the effective learning rate change in a small gradient step.",
            "Vary focal gamma from 0 to 3 on the two positive examples and describe what each value does.",
            "Implement BCE with the stable logits formula and check it against the probability version.",
        ],
        "challenge": (
            "Verify the cross-entropy gradient numerically: perturb each logit by 1e-5 and compare "
            "the finite difference with softmax minus one-hot. Then implement class-balanced focal "
            "loss and show, on a toy imbalanced set, how the decision threshold changes F1 more "
            "than the loss does."
        ),
        "interview": [
            {"q": "Why cross-entropy rather than MSE for classification? Explain with gradients.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Your loss falls but the business metric does not. How do you debug it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you use focal loss or class weights, and what do they break?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-stemming-lemma": {
        "depth": "full",
        "intro": (
            "In one sentence: stemming chops word endings with fixed rules while lemmatisation "
            "returns the dictionary form using vocabulary and part of speech - so one maximises "
            "recall cheaply and the other protects meaning at a cost. This lesson covers the "
            "mechanism, the pipeline order, working code, a real bug and the follow-ups."
        ),
        "what": (
            "Both are normalisation steps applied after tokenisation. A stemmer strips affixes by "
            "rule (studies -> studi, running -> run) and may produce a string that is not a word. "
            "A lemmatiser maps a surface form to its lemma - the canonical dictionary entry - "
            "using a lexicon and usually a part-of-speech tag: better -> good (adjective), saw -> "
            "see (verb) or saw (noun). Stemming conflates aggressively; lemmatisation tries to "
            "distinguish."
        ),
        "why": (
            "From the topic: both normalise word forms, but lemmatisation is linguistically "
            "aware. Vocabulary reduction fights sparsity in bag-of-words and TF-IDF, and lets "
            "lexical search match inflections: a query for 'studies' should find 'study'. The "
            "cost is that conflation is lossy - organization and organ can share a stem - so "
            "precision drops. Lemmatisation keeps meaning but needs a tagger and a lexicon, and "
            "tagger errors propagate. Consistency between the index and the query matters more "
            "than which one you choose."
        ),
        "where": [
            "Search indexing and query normalisation",
            "Bag-of-words and TF-IDF vectorisers before topic modelling",
            "Phrase matching in answer rubrics and resume parsers",
            "BM25 and other lexical retrieval in a RAG pipeline",
            "Skill extraction where synonyms matter more than suffixes",
            "Multilingual pipelines with language-specific stemmers",
        ],
        "how": [
            "Tokenise first: normalisation operates on tokens, not on raw text.",
            "Lowercase (if your pipeline does) before matching suffixes, and keep the original for display.",
            "Stem by applying suffix rules, usually longest match first, with a minimum remaining length.",
            "Post-process the stem: collapse doubled consonants (runn -> run) and harmonise y/i (study/studies -> studi).",
            "Lemma by tagging each token's part of speech, then looking up or deriving the canonical form.",
            "Use the exact same normaliser on the index path and the query path.",
            "Version the normaliser and rebuild the index when it changes.",
            "Measure: vocabulary size, recall on known match pairs, false merges, latency and the downstream metric.",
        ],
        "tradeoffs": [
            "Speed and simplicity vs linguistic accuracy: a stemmer is a few rules, a lemmatiser needs a tagger and a lexicon.",
            "Recall vs precision of matching: aggressive stemming finds more variants and merges unrelated words.",
            "Over-stemming (different words collapse) vs under-stemming (related words stay apart) - you can only move the error, not remove it.",
            "Language support: rule-based stemmers exist for many languages, taggers and lexicons are uneven.",
            "Consistency cost: two code paths that normalise differently silently break search.",
            "Lemmatisation errors come from the tagger, and domain terms are often missing from the lexicon.",
            "Embeddings reduce the need for normalisation in semantic retrieval, but exact ids, codes and rare terms still favour lexical matching.",
        ],
        "architecture": [
            "index path: raw text -> tokenizer -> normaliser (stem or lemma) -> inverted index / vectoriser",
            "query path: query -> the same tokenizer -> the same normaliser -> lookup",
            "display path: raw text is kept for highlighting and citations",
            "the normaliser is a versioned component: changing it invalidates the index",
        ],
        "worked_example": (
            "running -> stem run, lemma run; better -> stem better, lemma good; studies -> stem "
            "studi, lemma study; was -> stem was, lemma be; saw tagged as a verb -> lemma see, "
            "tagged as a noun -> lemma saw; mice -> stem mice, lemma mouse. The stemmer never "
            "knows a word's meaning: it only sees suffixes. In the search demo, 'studies' finds "
            "the document containing 'study' (both stem to studi), 'organization' wrongly finds "
            "the document about an 'organ' (both stem to organ), and the corpus vocabulary drops "
            "from 7 distinct tokens to 3 stems - the recall gain and the precision loss in one "
            "line."
        ),
        "skeleton": """SUFFIXES = ("ational", "ization", "ingly", "edly", "ing", "ed", "ly", "s")


def stem(word):
    # TODO: strip the longest matching suffix, keep a minimum stem length
    ...


LEMMAS = {("better", "adj"): "good", ("saw", "verb"): "see", ("saw", "noun"): "saw"}


def lemma(word, pos):
    # TODO: look the pair up in the table
    ...


# TODO: print stem and lemma side by side for the same words
# TODO: show one word whose lemma depends on its POS
# TODO: use the stemmer on both sides of a search and find one false positive
# TODO: count the vocabulary before and after
""",
        "implementation": """SUFFIXES = ("ational", "ization", "ingly", "edly", "ing", "ed", "ly", "s")


def stem(word):
    if word.endswith("ies") and len(word) > 4:
        word = word[:-3] + "i"
    else:
        for suffix in SUFFIXES:
            if word.endswith(suffix) and len(word) - len(suffix) >= 3:
                word = word[: -len(suffix)]
                break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "aeiou":
        word = word[:-1]
    if word.endswith("y") and len(word) > 3:
        word = word[:-1] + "i"
    return word


LEMMAS = {
    ("better", "adj"): "good",
    ("was", "verb"): "be",
    ("running", "verb"): "run",
    ("running", "noun"): "running",
    ("studies", "noun"): "study",
    ("saw", "verb"): "see",
    ("saw", "noun"): "saw",
    ("mice", "noun"): "mouse",
}


def lemma(word, pos):
    return LEMMAS.get((word, pos), word)


print(f"{'word':10s} {'pos':5s} {'stem':10s} lemma")
for word, pos in [("running", "verb"), ("better", "adj"), ("studies", "noun"),
                  ("was", "verb"), ("saw", "verb"), ("saw", "noun"), ("mice", "noun")]:
    print(f"{word:10s} {pos:5s} {stem(word):10s} {lemma(word, pos)}")

sentence = ["I", "saw", "the", "saw"]
tags = ["pron", "verb", "det", "noun"]
print("tagged sentence ->", [lemma(w.lower(), t) if t in {"verb", "noun", "adj"} else w
                             for w, t in zip(sentence, tags)])

docs = ["the study of mice", "organ transplant", "running shoes"]
for query in ("studies", "organization", "running"):
    hits = [doc for doc in docs if any(stem(word) == stem(query) for word in doc.split())]
    print(f"query {query!r} -> {hits}")

corpus = "studies study studying cats cat running runs".split()
print("vocabulary: raw", len(set(corpus)), "stemmed", len({stem(w) for w in corpus}))""",
        "line_notes": [
            "The 'ies' branch runs first and rewrites to 'i', so studies and study meet at studi - the reason a stemmer combines several rules rather than one.",
            "Suffixes are tried in tuple order and the first match wins, so specific endings ('ization', 'edly') must come before shorter ones ('s', 'ly').",
            "The minimum remaining length (3) stops short words from collapsing to nothing.",
            "The doubled-consonant rule turns runn into run; without it, running and run would not match.",
            "The y -> i rule makes study meet studies; it is a rule about spelling, not meaning.",
            "`LEMMAS` is a lookup table, not a lemmatiser: it only knows the words it was given, and it needs the POS to be correct.",
            "saw appears twice with different tags, so it gets two different lemmas - the stemmer cannot do that.",
            "The search demo applies the same stem to the query and to every document token; 'organization' finds 'organ' because the merge is real.",
            "The vocabulary line shows the deal: 7 distinct tokens become 3 stems.",
        ],
        "expected_output": """word       pos   stem       lemma
running    verb  run        run
better     adj   better     good
studies    noun  studi      study
was        verb  was        be
saw        verb  saw        see
saw        noun  saw        saw
mice       noun  mice       mouse
tagged sentence -> ['I', 'see', 'the', 'saw']
query 'studies' -> ['the study of mice']
query 'organization' -> ['organ transplant']
query 'running' -> ['running shoes']
vocabulary: raw 7 stemmed 3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Search for 'studies' returns nothing although a document clearly says 'study'. "
            "The query was normalised with a stemmer while the index was built with a "
            "lemmatiser - or the index was never rebuilt after the normaliser changed. Diagnose "
            "before editing: print normalise(query) and [normalise(t) for t in doc.split()] for "
            "the failing pair; if they differ, the mismatch is in the normaliser, not in the "
            "data. Check the order too: lowercasing after suffix stripping changes the result. "
            "Then check for over-merging in the other direction: list the most frequent stems "
            "with several distinct surface words under them and read them - organization/organ "
            "is the kind of false merge a stemmer makes. Fixes: one shared normaliser function "
            "used by both paths, a version constant stored with the index, a full reindex on "
            "change, and a small labelled set of query-document pairs to measure recall before "
            "and after. Never tune the normaliser on the same pairs you report on."
        ),
        "followups": [
            {
                "q": "Why is lemmatisation slower than stemming?",
                "a": "It needs the part of speech first - a tagger, which is a model - and then a lexicon or morphological analysis for that POS. A stemmer is a fixed sequence of string rules with no model. The gap matters at index scale, but the bigger cost is the dependency and the failure mode: a tagger error produces a wrong lemma, while a stemmer is at least consistently wrong.",
            },
            {
                "q": "Does stemming still matter now that we have embeddings?",
                "a": "For semantic retrieval, much less - an embedding already places study and studies nearby, and stemming can destroy distinctions the model would have kept. For lexical retrieval (BM25), exact identifiers, error codes and rare terms, it still helps, and it is cheap. Many production hybrid systems stem the lexical branch and leave the embedding branch raw, which is a reasonable default.",
            },
            {
                "q": "Why normalise after tokenisation rather than before?",
                "a": "Token boundaries depend on the surface form: punctuation, contractions and whitespace define the tokens. A stemmer can create strings that would split differently (it is not required to produce a word), so normalising first would change how you split. Tokenise, then normalise each token, and keep the original offsets for highlighting.",
            },
            {
                "q": "How would you choose between stemming and lemmatising empirically?",
                "a": "Hold out a labelled set of query-document pairs, pin the index and the ranking function, and swap only the normaliser. Compare recall@k, precision, latency, index size and the worst false merges by eye. If the downstream task is semantic, check that the embedding branch is not already solving it. The answer is usually task-specific - which is exactly why the choice should be measured, not argued.",
            },
            {
                "q": "How does subword tokenisation relate to stemming?",
                "a": "Subword tokenisation (BPE, WordPiece) splits words into frequent pieces learned from data, so unseen words become known pieces instead of a special unknown token. It handles morphology implicitly but produces pieces, not interpretable lemmas, and it is part of the model's tokenizer rather than an indexing choice. Stemming is an explicit, rule-based normalisation you apply before a lexical index; they solve different problems and often coexist.",
            },
        ],
        "spoken_answer": (
            "Stemming and lemmatisation both reduce morphological variation, but they are "
            "different tools. A stemmer applies fixed suffix rules: studies becomes studi, "
            "running becomes run - fast, no model, and it can merge unrelated words. A "
            "lemmatiser returns the dictionary form using vocabulary and part of speech: better "
            "becomes good, and saw becomes see or saw depending on the tag - slower, more "
            "accurate, and dependent on a tagger. I normalise after tokenisation, use exactly "
            "the same function on the index and query paths, version it, and reindex when it "
            "changes. In my demo the vocabulary dropped from seven tokens to three stems, which "
            "is the recall gain, while organization matched organ, which is the precision loss. "
            "I would choose stemming for a cheap lexical index and lemmatisation when meaning "
            "and POS distinctions matter, then measure recall on labelled pairs."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py matches rubric phrases with a light `_stem` (suffix stripping plus a trailing-e rule) instead of a lemmatiser. Why is that enough there?",
                "a": "The goal is lenient phrase coverage, not linguistic analysis: the docstring says grounding/grounded and embeddings/embed should count as the same idea. A tagger would add a model dependency and latency to every answer evaluation, while the 80% coverage threshold already tolerates variants. The risk is false credit, but a rubric point is cheap to get wrong compared with the cost of a full NLP pipeline.",
            },
            {
                "q": "`_negated_claim` in the same file searches for `\\b` plus the stem with no trailing boundary. Why is that deliberate, and what does it cost?",
                "a": "The trailing boundary is omitted so that a stem like embed also matches embedding and embeddings - the same recall-oriented choice. The cost is prefix over-matching: a stem that is a prefix of an unrelated word will be treated as a mention. With negation windows of 45 characters the error is bounded, and the function errs toward not penalising, which is the right bias for a coach.",
            },
            {
                "q": "app/coach/skills.py canonicalises skills with a synonym table (postgres/mysql -> SQL, faiss/pgvector -> vector search) instead of stemming. Why?",
                "a": "Because the relations are semantic, not morphological: postgres does not share a stem with sql, and pgvector does not stem to vector search. A stemmer would also merge things that should stay apart. The synonym table is closer to lemmatisation - a canonical form per concept - but hand-built for the domain, which is exactly what a lemmatiser's lexicon is, only general-purpose.",
            },
            {
                "q": "app/coach/content/coding.py's TF-IDF exercise tokenises on lowercase alphanumeric runs and does not stem. Is that a mistake?",
                "a": "No for the exercise: it isolates the TF-IDF formula, and stemming would change the document frequencies, making the expected numbers harder to reason about. In a production lexical index you might stem first - but then you must re-tune and re-evaluate, because idf over merged terms is a different weighting. The choice belongs to the retrieval design, not to the TF-IDF definition.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's stemming snippet ends with a lemma lookup table. What would it take to make it a real lemmatiser?",
                "a": "A POS tagger (or at least a contextual disambiguator), a morphological lexicon, and rules for unseen words - plus handling for irregular forms and languages. The table only knows seven words and trusts the caller's tag. That is why the snippet teaches the distinction rather than claiming to implement lemmatisation: the interesting part is that the lemma depends on the tag, which the stemmer cannot represent.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add 'iti' to SUFFIXES and check what "
            "happens to university and universe - this is the over-stemming Porter is famous "
            "for. Finally, remove the 'ies' branch and explain which search query breaks."
        ),
        "common_errors": [
            "Normalising the query but not the index (or the reverse)",
            "Stemming before tokenising",
            "Assuming a stem is a word you can show to a user",
            "Displaying stems instead of the original text",
            "Forgetting to reindex after changing the normaliser",
            "Lemmatising without POS and expecting saw -> see",
            "Assuming stemming is always better because it is faster",
            "Tuning the normaliser on the evaluation pairs",
        ],
        "modifications": [
            "Add 'iti' to SUFFIXES and observe universe and university collapsing.",
            "Replace the lemma table with a second stemmer and compare vocabulary size and false merges.",
            "Add a stopword filter before stemming and rerun the search demo.",
            "Implement a tiny Porter step 1a (sses -> ss, ies -> i, s -> '') and compare it with the current stemmer.",
        ],
        "challenge": (
            "Build a small search index with a pluggable normaliser and a labelled set of "
            "query-document pairs. Measure recall and precision for raw, stemmed and lemmatised "
            "paths, list the worst false merges for each, and decide which normaliser you would "
            "ship for (a) a code search and (b) a policy-document assistant."
        ),
        "interview": [
            {"q": "Stemming vs lemmatisation: trade-offs and pipeline order.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Your search misses inflected forms. How do you debug it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would aggressive stemming hurt precision?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-augmentation": {
        "depth": "full",
        "intro": (
            "In one sentence: augmentation is a prior about which transformations leave the "
            "label unchanged - and every target (box, mask, keypoint) must move with the image. "
            "This lesson covers the mechanism, the label-preservation rule, working code with "
            "bounding boxes, a real bug and the follow-ups."
        ),
        "what": (
            "Training-time transformations of an input that should not change its label: "
            "flips, crops, rotations, scale, colour jitter, noise, blur, cutout, mixup. Geometric "
            "transforms must be applied coherently to the image and its annotations; photometric "
            "transforms change pixels only. Test-time augmentation (TTA) applies a set of "
            "transforms at inference and aggregates the predictions."
        ),
        "why": (
            "From the topic: transformations must preserve the label and match deployment. "
            "Augmentation multiplies effective data, teaches invariance to nuisance variation "
            "(viewpoint, lighting, sensor noise) and regularises the model. It is cheap "
            "compared with labelling. But it encodes an assumption: the wrong augmentation "
            "teaches the wrong invariance and can destroy the label - a horizontal flip on text, "
            "a rotation without transforming boxes, a hue jitter on a ripeness classifier."
        ),
        "where": [
            "Image classification with limited data",
            "Object detection and segmentation where boxes and masks must follow",
            "OCR and document images where orientation is meaningful",
            "Medical imaging with scanner and stain variation",
            "Autonomous driving with weather and lighting changes",
            "Retail shelf and industrial inspection with viewpoint variation",
            "Test-time augmentation for robustness at inference",
        ],
        "how": [
            "State the invariance first: what should the model ignore, and what must it never ignore?",
            "Apply geometric transforms to the image and to every target: boxes, masks, keypoints.",
            "Transform boxes by their corners, then clip to the image and drop boxes that disappear.",
            "Warp masks with nearest-neighbour interpolation; bilinear creates fractional labels.",
            "Apply photometric transforms only when colour is not part of the label.",
            "Randomise with a recorded seed and log the augmentation config with the experiment.",
            "Augment the training split only; keep validation and test deterministic.",
            "Measure on the clean validation set with and without augmentation, same seed and schedule.",
            "For TTA, average probabilities over transforms - not hard labels - and only if latency allows.",
        ],
        "tradeoffs": [
            "Diversity vs label validity: stronger transforms give more variety but risk changing the label.",
            "Strength vs underfitting: too aggressive and the model learns an invariance that erases signal.",
            "Training cost vs gains: augmentation multiplies epochs and preprocessing time.",
            "Interpolation quality: arbitrary rotations blur or alias; 90-degree rotations and flips are exact.",
            "Annotation complexity: boxes need clipping, masks need warping, keypoints need visibility flags.",
            "TTA accuracy vs inference cost: N transforms mean N forward passes.",
            "Colour jitter vs sensor semantics: brightness is usually safe; hue can be the label.",
            "Augmentation cannot fix a broken split or a distribution shift it does not model.",
        ],
        "architecture": [
            "training item: image + targets -> random geometric transform (all) -> photometric transform (image) -> tensor",
            "validation item: image -> deterministic resize and normalise -> tensor",
            "TTA: image -> n transform branches -> model -> aggregate probabilities -> prediction",
            "the transform is part of the data pipeline, so it must be versioned and reproducible with a seed",
        ],
        "worked_example": (
            "An 8x8 image with a 3x3 object at box (1, 2, 3, 3) matches its pixels exactly (IoU "
            "1.0). Flipping the image but keeping the old box drops IoU to 0.0; transforming the "
            "box to (4, 2, 3, 3) restores 1.0. Rotating 90 degrees moves the box to (2, 4, 3, 3) - "
            "width and height swap - again IoU 1.0. Cropping to rows 1-5 and columns 2-6 clips the "
            "box to (0, 1, 2, 3) with IoU 1.0, while the stale box scores 0.154. For colour, "
            "scaling all channels by 0.7 keeps red dominant (the label survives), while reversing "
            "the channels does not - the same operation is label-preserving or not depending on "
            "what the label means."
        ),
        "skeleton": """import numpy as np

image = np.zeros((8, 8), dtype=int)
image[2:5, 1:4] = 1
box = (1, 2, 3, 3)  # x, y, w, h


def bbox_of(img):
    # TODO: min/max of the nonzero pixels
    ...


def iou(a, b):
    # TODO: intersection over union
    ...


# TODO: flip the image and the box; compare with flipping only the image
# TODO: rotate 90 degrees and compute the new box
# TODO: crop, clip the box, and compare with the stale box
# TODO: show a photometric transform that preserves the label and one that does not
""",
        "implementation": """import numpy as np

image = np.zeros((8, 8), dtype=int)
image[2:5, 1:4] = 1
box = (1, 2, 3, 3)   # x, y, width, height


def bbox_of(img):
    ys, xs = np.nonzero(img)
    return (int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))


def iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    inter = ix * iy
    return round(inter / (aw * ah + bw * bh - inter), 3)


print("original:", box, "pixels:", bbox_of(image), "iou:", iou(box, bbox_of(image)))

flipped = image[:, ::-1]
flip_box = (image.shape[1] - box[0] - box[2], box[1], box[2], box[3])
print("flip image only: iou:", iou(box, bbox_of(flipped)))
print("flip image + box:", flip_box, "iou:", iou(flip_box, bbox_of(flipped)))

rotated = np.rot90(image)
rot_box = (box[1], image.shape[1] - box[0] - box[2], box[3], box[2])
print("rotate 90 + box:", rot_box, "iou:", iou(rot_box, bbox_of(rotated)))


def crop(img, box, top, left, size):
    out = img[top:top + size, left:left + size]
    x, y, w, h = box
    x1, y1 = max(x, left), max(y, top)
    x2, y2 = min(x + w, left + size), min(y + h, top + size)
    if x2 <= x1 or y2 <= y1:
        return out, None
    return out, (x1 - left, y1 - top, x2 - x1, y2 - y1)


cropped, crop_box = crop(image, box, top=1, left=2, size=5)
print("crop:", cropped.shape, "box:", crop_box, "iou:", iou(crop_box, bbox_of(cropped)))
print("crop with the old box: iou:", iou(box, bbox_of(cropped)))

rgb = np.zeros((2, 2, 3))
rgb[..., 0] = 0.8
rgb[..., 1] = 0.1
bright = np.clip(rgb * 0.7, 0, 1)
swapped = rgb[..., ::-1]
print("brightness keeps red dominant:", bool((bright[..., 0] > bright[..., 1]).all()))
print("channel swap keeps red dominant:", bool((swapped[..., 0] > swapped[..., 1]).all()))""",
        "line_notes": [
            "`bbox_of` derives the truth from the pixels - it is the self-check for every transform.",
            "The flip box is `W - x - w`: the object's distance from the right edge mirrors the left coordinate.",
            "Flipping the image without the box gives IoU 0.0: the pixels moved, the annotation did not.",
            "A 90-degree rotation swaps width and height and recomputes x from y; it is exact, with no interpolation.",
            "The crop clips the box to the window and shifts it to the new origin; a box fully outside becomes None rather than a negative size.",
            "The stale box after cropping still overlaps a little (0.154), which is why 'looks roughly right' is not a check - IoU is.",
            "Brightness scales all channels by the same factor, so their order is preserved: the colour label survives.",
            "Reversing the channels changes which channel is dominant: the same pixel operation is now label-destroying.",
        ],
        "expected_output": """original: (1, 2, 3, 3) pixels: (1, 2, 3, 3) iou: 1.0
flip image only: iou: 0.0
flip image + box: (4, 2, 3, 3) iou: 1.0
rotate 90 + box: (2, 4, 3, 3) iou: 1.0
crop: (5, 5) box: (0, 1, 2, 3) iou: 1.0
crop with the old box: iou: 0.154
brightness keeps red dominant: True
channel swap keeps red dominant: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Detection mAP drops after a new augmentation pipeline is enabled, although the "
            "training loss looks fine. The usual cause is that boxes were not transformed with "
            "the image, so the model is trained to predict stale coordinates - the loss still "
            "falls because it fits the wrong pairs. Diagnose before editing: draw twenty "
            "augmented samples with their boxes and masks overlaid; if the boxes drift, the "
            "pipeline is wrong. Check that masks use nearest-neighbour, that cropped boxes are "
            "clipped and dropped when empty, and that the validation split is not augmented. "
            "Then check label validity per class: a horizontal flip is wrong for text and for "
            "asymmetric objects, and a strong hue jitter is wrong when colour is the class. "
            "Finally compare mAP on the same clean validation set with augmentation on and off, "
            "same seed and schedule. Fix the transform, not the metric."
        ),
        "followups": [
            {
                "q": "Why should you never augment the validation or test set?",
                "a": "Because they estimate performance on the real distribution, and augmentation deliberately changes that distribution. Augmenting validation adds variance and can flatter or punish the model for invariances you chose, not ones it learned. The exception is TTA, where every test image gets the same set of transforms and the predictions are aggregated back into one - that is an inference technique, not a change of the evaluation set.",
            },
            {
                "q": "Which augmentations are unsafe for OCR or document images?",
                "a": "Anything that changes reading order or glyph identity: horizontal and vertical flips, large rotations, strong perspective, and aggressive colour jitter that destroys thin strokes. Mild scale, contrast, blur, small shears and small rotations with padding are usually safe. The test is whether a human can still read the same text after the transform - and whether the ground-truth transcription would change if they could not.",
            },
            {
                "q": "How do you rotate boxes, masks and keypoints correctly?",
                "a": "Use one geometric transform and apply it to everything. For boxes, transform the four corners and take the axis-aligned bounding box of the result (or keep an oriented box if the task supports it), then clip. For masks, warp with the same matrix and nearest-neighbour labels. For keypoints, transform the coordinates and carry a visibility flag for points that leave the image. Verify with IoU against the transformed mask, not by eye.",
            },
            {
                "q": "When is test-time augmentation worth it?",
                "a": "When the model is not fully invariant, the latency budget allows several forward passes, and the validation gain is real. Average probabilities over flips or scales, then decide. It typically buys a small, reliable gain for expensive inference - useful for competitions or batch jobs, rarely for real-time serving. Measure it on the same validation set; do not add it because it sounds robust.",
            },
            {
                "q": "Why can augmentation hurt accuracy?",
                "a": "Because it can change the label (flip on text), erase signal (heavy crop or blur on small objects), or make the training distribution too different from the test distribution so the model spends capacity on invariances that do not matter. It also interacts with batch norm and with class imbalance. The fix is to state the invariance you want, test one transform at a time, and keep the validation set honest.",
            },
        ],
        "spoken_answer": (
            "Augmentation is how I inject an invariance prior: I transform the input in ways "
            "that should not change the label, so the model sees more effective data. The first "
            "rule is label preservation, not variety - a horizontal flip is fine for a cat and "
            "wrong for text, a brightness change is fine for a shape classifier and wrong when "
            "colour is the class. The second rule is that geometric transforms must be applied "
            "to every target: boxes, masks and keypoints, not just pixels. In the demo, flipping "
            "only the image dropped box IoU from 1.0 to 0.0, and a stale box after cropping still "
            "scored 0.154 - visually plausible, numerically wrong. I augment the training split "
            "only, keep validation clean, log the seed and config, and measure the gain on the "
            "same validation set with and without it. Test-time augmentation is the one "
            "deliberate exception: transform at inference and aggregate the probabilities."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's cv-augmentation snippet uses `np.rot90` for rotate and `im[:, ::-1]` for flip. Why are those exact, and why is a 30-degree rotation a different problem?",
                "a": "Flips and 90-degree rotations are permutations of pixels: every output pixel comes from exactly one input pixel, so nothing is invented or blurred, and boxes transform with simple integer formulas. An arbitrary rotation lands between pixels, so it needs interpolation (which softens edges), padding for the corners, and a box transform from the four rotated corners. Masks must use nearest-neighbour or they get fractional labels.",
            },
            {
                "q": "app/coach/content/deep_part_ai.py's cv-classification blueprint says 'Augment training images only, never validation' and lists 'Augmenting validation images' as a common error. Why is that error so tempting and so damaging?",
                "a": "It is tempting because the transform is already written and applying it everywhere is one line. It is damaging because the validation number is your only estimate of deployment performance: augmenting it measures the model on a distribution you invented, adds randomness to a metric you compare across runs, and can hide overfitting. The one valid pattern is TTA, where the transforms are fixed, applied to every test item, and aggregated back to one prediction.",
            },
            {
                "q": "The cv-classification snippet in the same file builds 8x8 images with a bright band: rows 0-1 for label 0 and rows 6-7 for label 1. Which augmentations are safe there, and which swap the label?",
                "a": "Horizontal flip is safe - the band spans all columns. Vertical flip swaps the two classes, because label 0's band moves to the bottom where label 1 lives; the label must be swapped with the transform or the augmentation must be skipped. Rotation by 180 degrees does the same. This is the label-preservation rule in one concrete example, and it is exactly the kind of bug that a generic augmentation config introduces.",
            },
            {
                "q": "The curriculum entry for cv-augmentation says: 'Horizontal flip is invalid for text or asymmetric classes; rotation needs bounding-box transforms; colour jitter should respect the sensor.' How does the lesson demonstrate each clause?",
                "a": "The flip clause is the IoU 0.0 line: the pixels moved but the box did not. The rotation clause is the rot90 line, where the box had to swap width and height to stay at IoU 1.0. The sensor clause is the last two lines: brightness scaling preserves the dominant channel, while a channel swap changes it - a colour jitter that is harmless for shapes and fatal for a colour-defined class.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the crop window so the object is "
            "half outside and predict the clipped box before running. Finally, flip the RGB image "
            "horizontally and vertically and explain which one changes the 'red object' label."
        ),
        "common_errors": [
            "Augmenting the validation or test split",
            "Transforming the image but not the boxes, masks or keypoints",
            "Horizontal flips on text or asymmetric classes",
            "Colour jitter when colour is the label",
            "Bilinear interpolation for segmentation masks",
            "Cropping objects out of the image but keeping their labels",
            "Applying augmentation too aggressively and underfitting",
            "Forgetting a seed, so experiments cannot be reproduced",
        ],
        "modifications": [
            "Add a vertical flip and check whether it is label-preserving for the 8x8 band classifier.",
            "Compose two transforms (flip then crop) and verify the final box against the pixels.",
            "Implement TTA for a classifier: average probabilities over the original and the horizontal flip.",
            "Compare training accuracy with and without augmentation on the same small model.",
        ],
        "challenge": (
            "Build an augmentation pipeline for a detector with images, boxes and class labels: "
            "random horizontal flip only for symmetric classes, random crop with box clipping and "
            "dropping, and brightness jitter. Verify every output by computing IoU against the "
            "transformed mask, then measure the effect on a small validation set with augmentation "
            "on and off."
        ),
        "interview": [
            {"q": "How do you decide which augmentations are safe?", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
            {"q": "You added augmentation and mAP dropped. How do you debug it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain TTA and when it is worth the inference cost.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-embedding": {
        "depth": "full",
        "intro": (
            "In one sentence: an embedding is a learned lookup-table row - a discrete id becomes "
            "a dense vector - and the table is trained end to end by whatever loss the task "
            "provides, so its geometry encodes the task's notion of similarity, not an objective "
            "meaning. This lesson covers the mechanism, cosine versus dot product, the gradient "
            "of a lookup, working code, a real bug and the follow-ups."
        ),
        "what": (
            "An embedding matrix E of shape (vocab, dim) maps integer ids to vectors by row "
            "selection. It is a layer like any other: the forward pass is a gather, the backward "
            "pass is a scatter-add into the rows that were used. The same table can be shared "
            "between input and output (weight tying). Similarity is measured by dot product or "
            "cosine. In a contextual model the static row is only the start - position and "
            "attention turn it into a per-token vector that depends on the sentence."
        ),
        "why": (
            "One-hot vectors are sparse, high-dimensional, and every pair of distinct ids is "
            "equally distant, so nothing generalises from one id to another. Dense embeddings "
            "let similar ids share statistical strength, compress the input, and serve as the "
            "interface to retrieval, recommendation and multimodal alignment. From the topic: "
            "dense vectors place related items near each other; cosine and dot product differ; "
            "and the geometry inherits biases from its data - an embedding has no objective "
            "meaning to appeal to."
        ),
        "where": [
            "Token embeddings in language models",
            "User and item embeddings in recommender systems",
            "Document and query vectors in RAG retrieval",
            "Node embeddings on graphs",
            "Categorical feature embeddings for tabular deep learning",
            "Multimodal alignment such as CLIP image-text pairs",
            "Speech and audio representation learning",
        ],
        "how": [
            "Choose the vocabulary and the dimension; initialise the table with small random values.",
            "Forward: ids -> E[ids], a row gather with no arithmetic.",
            "Compute the downstream loss (classification, next token, contrastive) and its gradient.",
            "Backward: only the rows that appeared receive gradient, and repeated ids accumulate their contributions.",
            "Update the table with the optimiser, exactly like any other parameter.",
            "Choose a similarity deliberately: dot product mixes magnitude and direction; cosine uses direction only.",
            "Normalise once if you want dot product to equal cosine for every pair.",
            "Train end to end, or freeze a pretrained table and train only the head.",
            "Evaluate in context: nearest neighbours, retrieval metrics, downstream task, and slices for bias.",
        ],
        "tradeoffs": [
            "Dimension: more capacity vs more memory, compute and overfitting on small data.",
            "Dot vs cosine: magnitude can encode popularity or confidence in matrix factorisation, but it can also dominate for no semantic reason.",
            "Tied vs untied input/output embeddings: fewer parameters and sometimes better generalisation vs more flexibility.",
            "Static vs contextual: one vector per word is cheap and interpretable; per-occurrence vectors are stronger but require a transformer.",
            "Pretrained and frozen vs fine-tuned: cheap and general vs expensive and task-specific.",
            "Large vocabulary: a huge table and an expensive softmax - negative sampling or hierarchical softmax trade exactness for speed.",
            "Interpretability: dimensions are not concepts, so only relative geometry is meaningful - and it reflects the corpus's biases.",
        ],
        "architecture": [
            "training: ids -> embedding table (gather) -> model -> loss -> gradient -> scatter-add -> table update",
            "retrieval: corpus -> embedding model -> vector index; query -> the same model -> cosine top-k",
            "contextual: token embedding + position -> transformer layers -> per-token contextual vectors",
            "the model identity is part of the index: vectors from different models must never be compared",
        ],
        "worked_example": (
            "Six words are trained to predict three categories. After 2000 steps each word's "
            "nearest neighbour by cosine is its category mate: king-queen, man-woman, cat-dog. "
            "The table did not know those words were related - the classification loss moved the "
            "rows until they were. A lookup of ids [3, 1, 3] returns three rows where the first "
            "and third are identical, and np.add.at on the same ids accumulates two gradient rows "
            "into row 2: [[0, 1], [0, 0], [2, 1], [0, 0]]. Finally, for a = [3, 4], b = [1, 1] and "
            "c = [0, 2]: dot product prefers c (8.0 vs 7.0) while cosine prefers b (0.990 vs "
            "0.800) - magnitude versus direction."
        ),
        "skeleton": """import numpy as np

rng = np.random.default_rng(0)

words = ["king", "queen", "man", "woman", "cat", "dog"]
classes = {"king": 0, "queen": 0, "man": 1, "woman": 1, "cat": 2, "dog": 2}

E = rng.normal(scale=0.1, size=(len(words), 2))  # the embedding table
W = rng.normal(scale=0.1, size=(3, 2))            # classifier head
b = np.zeros(3)

# TODO: forward lookup, softmax, cross-entropy gradient
# TODO: update W, b and the used rows of E
# TODO: train and print each word's nearest neighbour
# TODO: show that repeated ids return the same row and that gradients accumulate
# TODO: compare dot product with cosine on vectors of different length
""",
        "implementation": """import numpy as np

rng = np.random.default_rng(0)

words = ["king", "queen", "man", "woman", "cat", "dog"]
classes = {"king": 0, "queen": 0, "man": 1, "woman": 1, "cat": 2, "dog": 2}
index = {word: i for i, word in enumerate(words)}

dim = 2
E = rng.normal(scale=0.1, size=(len(words), dim))   # the embedding table a lookup reads
W = rng.normal(scale=0.1, size=(3, dim))             # classifier head
b = np.zeros(3)


def softmax(z):
    z = z - z.max()
    e = np.exp(z)
    return e / e.sum()


lr = 0.2
for _ in range(2000):
    for i, word in enumerate(words):
        x = E[i]                    # lookup: row i of the table
        p = softmax(W @ x + b)
        p[classes[word]] -= 1.0      # d loss / d logits
        W -= lr * np.outer(p, x)     # head gradient
        b -= lr * p
        E[i] -= lr * (W.T @ p)       # gradient flows back into the lookup row


def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


print("words:", words)
for word in words:
    scores = [(cosine(E[index[word]], E[i]), w) for w, i in index.items() if w != word]
    print(f"{word:5s} nearest: {max(scores)[1]}")

ids = np.array([3, 1, 3])
rows = E[ids]
print("lookup:", rows.shape, "same id -> same vector:", np.array_equal(rows[0], rows[2]))

table = np.zeros((4, 2))
np.add.at(table, np.array([2, 0, 2]), np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]))
print("scattered gradient rows:")
print(table)

a = np.array([3.0, 4.0])
for name, v in [("b", np.array([1.0, 1.0])), ("c", np.array([0.0, 2.0]))]:
    print(f"{name}: dot={float(a @ v):.1f} cosine={cosine(a, v):.3f}")""",
        "line_notes": [
            "`E` is the embedding table - the model's first layer is literally a row lookup.",
            "`x = E[i]` is the whole forward pass of that layer: no multiplication, just indexing.",
            "`p[class] -= 1` is the cross-entropy gradient with respect to the logits.",
            "`W -= lr * np.outer(p, x)` updates the classifier head; `b` is the bias.",
            "`E[i] -= lr * (W.T @ p)` sends the same gradient back into the row that was used - unused rows never change.",
            "The training loop is end to end: the embedding has no private loss, it only serves the classifier.",
            "`cosine` divides by both norms, so nearest neighbours ignore vector length.",
            "`rows[0]` and `rows[2]` are the same id, hence exactly the same row - context would come from later layers.",
            "`np.add.at` accumulates repeated indices; `table[ids] += ...` would keep only the last write.",
            "Dot product and cosine disagree here because the vectors have different norms: dot prefers c, cosine prefers b.",
        ],
        "expected_output": """words: ['king', 'queen', 'man', 'woman', 'cat', 'dog']
king  nearest: queen
queen nearest: king
man   nearest: woman
woman nearest: man
cat   nearest: dog
dog   nearest: cat
lookup: (3, 2) same id -> same vector: True
scattered gradient rows:
[[0. 1.]
 [0. 0.]
 [2. 1.]
 [0. 0.]]
b: dot=7.0 cosine=0.990
c: dot=8.0 cosine=0.800""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Retrieval quality collapses after an index rebuild: the answers look plausible but "
            "the wrong documents come back. The query encoder and the document encoder are now "
            "different models - the index was rebuilt with a new model while the query path kept "
            "the old one - and the dimensions may even still match, so nothing crashes. Diagnose "
            "before editing: embed the same text twice and compare (it should be 1.0); print the "
            "model name, dimension and normalisation stored in the index metadata; score a known "
            "relevant pair before and after; and inspect the nearest neighbours of five queries. "
            "If the same text scores 1.0 but the known pair drops, the two sides disagree. Fixes: "
            "pin the model and version in the index, normalise on both sides or neither, rebuild "
            "once, and add a smoke test that asserts a query returns its own document. A second "
            "flavour: rare tokens never move because their rows receive almost no gradient - "
            "check token counts before blaming the optimiser."
        ),
        "followups": [
            {
                "q": "Why does the same token id always return the same vector in one forward pass?",
                "a": "Because the lookup is a pure row selection - there is no noise or position in the table. In a contextual model the table row is only the input; position encodings and attention produce different final vectors for the same token in different contexts. The table itself is static at inference time; it changes only when the optimiser updates it.",
            },
            {
                "q": "Cosine vs dot product: when do you prefer each?",
                "a": "Cosine when only direction should matter - text similarity, where vector length often reflects frequency or confidence. Dot product when magnitude carries meaning: in matrix factorisation, a popular item and an enthusiastic user should score higher, and length encodes that. For normalised vectors they are identical, which is why many retrieval systems normalise and then use the faster dot product.",
            },
            {
                "q": "Why do repeated ids accumulate gradients?",
                "a": "Because the total loss is a sum over occurrences: if id 3 appears twice, its row affects the loss twice, so d loss / d E[3] is the sum of both contributions. Implementations use scatter-add (np.add.at or index_add_) for exactly this reason; plain assignment keeps only the last gradient and silently trains the row less than intended.",
            },
            {
                "q": "Are embedding dimensions interpretable?",
                "a": "Rarely. Any rotation of the space preserves all distances and dot products, so individual axes are arbitrary; what is meaningful is relative geometry - nearest neighbours, directions between pairs. Even those reflect the training data's biases, so reading a dimension as 'gender' or 'royalty' is a story, not a measurement. Use neighbours and downstream behaviour, not axis inspection.",
            },
            {
                "q": "How do you evaluate an embedding?",
                "a": "Intrinsic checks - nearest neighbours, similarity on labelled pairs, analogy arithmetic - are cheap but weakly correlated with usefulness and easy to game. Extrinsic evaluation on the downstream task is what matters: classification accuracy, Recall@k for retrieval, NDCG for ranking. Add fairness slices (are neighbours stereotype-consistent?) and stability checks (do results hold across seeds and model versions?). Report the model and dimension with every number.",
            },
        ],
        "spoken_answer": (
            "An embedding is a lookup table: ids index rows of a matrix, and the matrix is trained "
            "with the rest of the model. The forward pass is a gather; the backward pass is a "
            "scatter-add, so repeated ids accumulate and unused rows stay untouched. That learned "
            "geometry is what makes related items close - but 'related' means related according "
            "to the loss and the data, not in any objective sense. I choose cosine when only "
            "direction matters and dot product when magnitude is meaningful, and I normalise when "
            "I want dot to equal cosine. In my demo a six-word table trained on a three-class "
            "task ends with king-queen, man-woman and cat-dog as nearest neighbours, and dot "
            "product and cosine rank two vectors differently because their lengths differ. The "
            "failure modes I watch for are comparing vectors from different models, forgetting to "
            "normalise, and reading meaning into individual dimensions."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has rag-cosine: return cosine similarity, or 0.0 if either vector has zero magnitude. Why the zero guard, and what is the normalisation shortcut?",
                "a": "Cosine divides by the product of norms, so an all-zero vector would divide by zero. Returning 0.0 is the conventional 'no similarity' answer. The shortcut is that if vectors are stored unit-length, the denominator is 1 and cosine is just the dot product - which is why retrieval systems normalise embeddings at index time.",
            },
            {
                "q": "rag-top-k in the same file sorts by (-score, doc_id). Why break ties by id, and why must the query and documents come from the same embedding model?",
                "a": "Ties are common with short vectors or duplicates, and an unstable order makes experiments irreproducible - -score descending, id ascending is deterministic. Query and documents must share one model because the space is only meaningful within a model: two encoders can produce the same dimension yet unrelated geometry, so similarities become noise.",
            },
            {
                "q": "rag-normalize-embeddings asks for row-wise normalisation with a guard for zero norms. Why normalise rows once instead of computing cosine every time?",
                "a": "Cosine divides by both norms for every pair; normalising once turns every later comparison into a single dot product, which is faster and lets a vector index use inner-product search. The zero-norm guard keeps an all-zero row at zero instead of producing NaNs. It is the same trade-off as storing unit vectors in a production index.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-embedding snippet uses nn.Embedding(10, 4) with ids [3, 1, 3]. What does it store, and what does the gradient look like after a loss?",
                "a": "It stores a 10x4 table - one 4-dimensional vector per id - and the forward pass returns vectors[0] == vectors[2] because both are row 3. After backward, weight.grad is a 10x4 tensor that is zero except for rows 1 and 3, and row 3 holds the sum of the gradients from both occurrences. That sparse, row-wise gradient is what makes embedding updates cheap.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the class assignment so king and cat "
            "share a class, retrain, and see how the nearest neighbours move. Finally set dim=1 "
            "and explain what is lost - with one dimension, cosine can only be 1 or -1."
        ),
        "common_errors": [
            "Comparing embeddings produced by different models or versions",
            "Using dot product as if it were cosine on unnormalised vectors",
            "Assuming embedding dimensions have individual meanings",
            "Updating embedding rows with a dense gradient instead of scatter-add",
            "Evaluating only by nearest neighbours and declaring quality",
            "Forgetting to rebuild the index when the model changes",
            "Over-reading clusters trained on a tiny corpus",
            "Sharing one id space between two unrelated vocabularies",
        ],
        "modifications": [
            "Run with dim=1 and dim=8 and compare the nearest-neighbour lists.",
            "Replace cosine in `nearest` with the raw dot product and find a pair whose ranking flips.",
            "Add a fourth class with one word and see where it lands after training.",
            "Freeze E and train only the head - which words become neighbours now?",
        ],
        "challenge": (
            "Train embeddings on a small text corpus with skip-gram and negative sampling, "
            "evaluate them with Recall@k on held-out word pairs, and inspect the nearest "
            "neighbours of a polysemous word like 'bank'. Explain why one static vector cannot "
            "represent both senses, and what contextual embeddings change."
        ),
        "interview": [
            {"q": "Explain what an embedding layer computes and how it is trained.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Cosine vs dot product - when does the choice change results?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your retrieval index returns bad results after a model upgrade. Debug it.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "rl-actor-critic-ppo": {
        "depth": "full",
        "intro": (
            "In one sentence: the actor proposes actions, the critic scores states, and PPO turns "
            "the policy-gradient step into a trust-region-ish update by clipping the "
            "probability ratio. This lesson covers the mechanism, GAE, the clipped objective, "
            "working code on a bandit, a real bug and the follow-ups."
        ),
        "what": (
            "An actor is a policy pi(a|s) - a distribution over actions. A critic is a value "
            "function V(s) - how good a state is. Their difference gives the advantage "
            "A(s, a) = Q(s, a) - V(s): how much better an action was than expected. Actor-critic "
            "methods update the policy with the advantage and regress the critic toward the "
            "returns. PPO maximises a clipped surrogate objective, "
            "min(ratio * A, clip(ratio, 1 - eps, 1 + eps) * A), plus an entropy bonus, where "
            "ratio = pi_new(a|s) / pi_old(a|s) is the probability change for the action taken."
        ),
        "why": (
            "From the topic's own note: vanilla policy gradients have high variance and can "
            "collapse after one bad update. The critic subtracts a baseline, reducing variance "
            "without adding bias, and PPO clips the ratio so a single optimisation sweep cannot "
            "move the policy arbitrarily far from the one that collected the data. Entropy keeps "
            "exploration alive and advantage normalisation makes the step scale-free."
        ),
        "where": [
            "Robotics and continuous control",
            "Games and simulated environments",
            "RLHF for language models (PPO against a reward model)",
            "Recommendation and ranking",
            "Resource allocation and scheduling",
            "Multi-armed bandits as the simplest special case",
        ],
        "how": [
            "Collect rollouts with the current policy: states, actions, rewards, values and the old action probabilities.",
            "Estimate returns and advantages - GAE interpolates between one-step TD and Monte Carlo.",
            "Normalise advantages across the batch (mean 0, std 1) to stabilise the step size.",
            "Update the critic by regression from V(s) toward the return or the TD target.",
            "Compute the ratio for each stored action: exp(new_logprob - old_logprob).",
            "Maximise the pessimistic surrogate: min(ratio * A, clip(ratio) * A).",
            "Add an entropy bonus (and optionally a KL penalty) and take a gradient step.",
            "Reuse the batch for several epochs, but monitor approximate KL and clip fraction and stop early if they explode.",
            "Discard the batch - PPO is on-policy - and evaluate the true return, not the surrogate.",
        ],
        "tradeoffs": [
            "Clip epsilon: small is stable but slow; large allows big steps and instability.",
            "On-policy sample inefficiency vs the stability of fresh data - PPO trades throughput for reliability.",
            "GAE lambda: low is biased but low-variance, high is unbiased but noisy.",
            "Entropy coefficient: more exploration vs faster convergence; too much prevents the policy from sharpening.",
            "Epochs per batch: more sample efficiency vs larger off-policy error and KL drift.",
            "Shared vs separate actor/critic networks: shared features vs interference between two objectives.",
            "Advantage normalisation changes the effective learning rate, so tuning it without normalisation is misleading.",
            "PPO clips the incentive, not the KL: the actual policy distance can still grow.",
        ],
        "architecture": [
            "environment -> rollout buffer (states, actions, rewards, values, old log-probs)",
            "advantage estimator: deltas -> GAE recursion -> normalised advantages",
            "losses: actor surrogate + entropy - value regression, combined or updated separately",
            "optimiser -> updated policy -> next rollout; the old policy is discarded",
            "evaluation: run the deterministic or sampled policy and report the true return",
        ],
        "worked_example": (
            "For ratio 1.5 and advantage +1, the raw surrogate is 1.5 but the clipped one is 1.2, "
            "so the min is 1.2 and its gradient is zero - the update is already capped. For ratio "
            "1.5 and advantage -1 the used value is -1.5, not -1.2: the min keeps the unclipped "
            "penalty, so a bad action is still punished for becoming more likely. GAE on rewards "
            "[1.0, 0.5, 0.2] with values [0.8, 0.6, 0.3], gamma 0.9 and lambda 0.8 gives deltas "
            "[0.74, 0.17, -0.1] and advantages [0.811, 0.098, -0.1]. Training a three-armed "
            "bandit with actor-critic plus clipping moves the policy from [0.333, 0.333, 0.333] "
            "to [0.955, 0.032, 0.013] by episode 10 and to [0.999, 0.001, 0.0] by episode 200, "
            "while the critic's value estimate tracks the mean reward."
        ),
        "skeleton": """import math
import random


def surrogate(ratio, advantage, epsilon=0.2):
    # TODO: return min(raw, clipped), raw, clipped
    ...


# TODO: compute GAE for a short trajectory
# TODO: train a 3-armed bandit with an actor (policy) and a critic (value baseline)
# TODO: normalise advantages and apply the clipped objective
# TODO: print the policy over time
""",
        "implementation": """import math
import random


def surrogate(ratio, advantage, epsilon=0.2):
    raw = ratio * advantage
    clipped = max(min(ratio, 1 + epsilon), 1 - epsilon) * advantage
    return min(raw, clipped), raw, clipped


print(f"{'ratio':>5} {'adv':>5} {'raw':>7} {'clipped':>8} {'used':>7}")
for ratio, advantage in [(1.0, 1.0), (1.5, 1.0), (0.5, -1.0), (1.5, -1.0), (0.5, 1.0)]:
    used, raw, clipped = surrogate(ratio, advantage)
    print(f"{ratio:>5.1f} {advantage:>+5.1f} {raw:>+7.2f} {clipped:>+8.2f} {used:>+7.2f}")

rewards = [1.0, 0.5, 0.2]
values = [0.8, 0.6, 0.3]
gamma, lam = 0.9, 0.8
deltas = [r + gamma * (values[i + 1] if i + 1 < len(values) else 0.0) - v
          for i, (r, v) in enumerate(zip(rewards, values))]
advantages = []
running = 0.0
for delta in reversed(deltas):
    running = delta + gamma * lam * running
    advantages.append(running)
print("GAE advantages:", [round(a, 3) for a in reversed(advantages)])

rng = random.Random(0)
arm_rewards = [1.0, 0.8, 0.5]
theta = [0.0, 0.0, 0.0]
value = 0.5
lr_actor, lr_critic, clip, beta = 0.05, 0.2, 0.2, 0.05


def softmax(z):
    top = max(z)
    e = [math.exp(v - top) for v in z]
    total = sum(e)
    return [v / total for v in e]


def entropy(p):
    return -sum(pi * math.log(pi) for pi in p if pi > 0)


def run_episode(epochs=4):
    global theta, value
    batch = []
    for _ in range(20):
        p = softmax(theta)
        action = rng.choices(range(3), weights=p)[0]
        batch.append((action, arm_rewards[action], p[action]))
    mean_reward = sum(r for _, r, _ in batch) / len(batch)
    raw_advs = [r - value for _, r, _ in batch]
    mean = sum(raw_advs) / len(raw_advs)
    std = math.sqrt(sum((x - mean) ** 2 for x in raw_advs) / len(raw_advs)) + 1e-8
    for _ in range(epochs):
        p = softmax(theta)
        h = entropy(p)
        for (action, _, old_p), adv in zip(batch, raw_advs):
            ratio = p[action] / old_p
            norm = (adv - mean) / std
            used, raw, clipped = surrogate(ratio, norm, clip)
            active = 1.0 if raw <= clipped else 0.0
            for i in range(3):
                onehot = 1.0 if i == action else 0.0
                pg = active * ratio * norm * (onehot - p[i])
                ent = -p[i] * (math.log(p[i]) + h)
                theta[i] += lr_actor * (pg + beta * ent)
            p = softmax(theta)
            h = entropy(p)
    value += lr_critic * (mean_reward - value)


for episode in range(201):
    if episode in (0, 10, 25, 50, 100, 200):
        print(f"episode {episode:3d} policy={[round(x, 3) for x in softmax(theta)]} value={value:.3f}")
    run_episode()

print("best arm:", max(range(3), key=lambda i: softmax(theta)[i]))""",
        "line_notes": [
            "`surrogate` returns the pessimistic value: PPO maximises the minimum of the raw and clipped objectives.",
            "Ratio 1.5 with advantage +1 uses 1.2 - the clipped branch - so its gradient is zero: the policy is already far enough.",
            "Ratio 1.5 with advantage -1 uses -1.5, not -1.2: the min keeps the unclipped penalty, so a bad action is still pushed down.",
            "The GAE recursion is backward: each advantage is the TD error plus gamma * lambda times the next advantage.",
            "`old_p` is stored at rollout time - the ratio must be relative to the behaviour policy, not the policy being updated.",
            "Advantages are normalised by the batch mean and standard deviation, so the update scale does not depend on reward units.",
            "`active` zeroes the policy gradient when the clipped branch is the minimum - that is the clip doing its job.",
            "The entropy term `-p * (log p + H)` is its exact gradient with respect to the logits; it keeps other arms alive.",
            "The critic is updated once per episode toward the batch mean reward - a one-state value function.",
        ],
        "expected_output": """ratio   adv     raw  clipped    used
  1.0  +1.0   +1.00    +1.00   +1.00
  1.5  +1.0   +1.50    +1.20   +1.20
  0.5  -1.0   -0.50    -0.80   -0.80
  1.5  -1.0   -1.50    -1.20   -1.50
  0.5  +1.0   +0.50    +0.80   +0.50
GAE advantages: [0.811, 0.098, -0.1]
episode   0 policy=[0.333, 0.333, 0.333] value=0.500
episode  10 policy=[0.955, 0.032, 0.013] value=0.894
episode  25 policy=[0.992, 0.004, 0.004] value=0.994
episode  50 policy=[0.995, 0.002, 0.003] value=1.000
episode 100 policy=[0.998, 0.001, 0.001] value=0.999
episode 200 policy=[0.999, 0.001, 0.0] value=1.000
best arm: 0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "PPO's return collapses after the first update: before training the policy is "
            "reasonable, after one epoch it is nearly uniform or stuck on a bad action, and the "
            "reward never recovers. Diagnose with logs before changing hyperparameters: "
            "approximate KL between the old and new policy, clip fraction, entropy, value loss, "
            "explained variance, and the mean and max ratio. If the ratio explodes, check that "
            "old log-probabilities were captured at rollout time and not recomputed after the "
            "update - overwriting them silently turns the ratio into 1. If the loss decreases "
            "while the reward falls, check the sign: the surrogate is maximised, so a descent "
            "step on it is ascent on the wrong objective. If the KL is fine but the reward is "
            "noisy, check advantage normalisation (per batch, not per epoch), that the action "
            "log-prob comes from the same distribution used to sample, and that the reward is not "
            "being hacked. Fix the cause, then confirm the KL stays bounded and the return "
            "improves on a tiny deterministic environment."
        ),
        "followups": [
            {
                "q": "What does the clip actually prevent?",
                "a": "It removes the incentive to push the ratio further once the action's probability has moved outside [1 - eps, 1 + eps] in the direction that improves the surrogate. When the clipped branch is the minimum, its gradient is zero, so one update cannot keep rewarding a huge policy jump. It is not a hard trust region: the actual KL can still grow over several steps, which is why implementations monitor it.",
            },
            {
                "q": "Why is PPO on-policy, and what breaks when you reuse data?",
                "a": "The ratio and the advantages are estimates relative to the behaviour policy that generated the batch. Reusing the batch for a few epochs is a controlled approximation, but as the policy drifts the old action probabilities stop describing it, the ratio estimate becomes stale, and the surrogate no longer bounds improvement. That is why epochs and epsilon are limited and why old data is discarded.",
            },
            {
                "q": "Why subtract a critic baseline instead of just using the raw return?",
                "a": "Because the gradient estimate is unchanged in expectation if the baseline depends only on the state - E[b(s) * grad log pi] = 0 - while its variance can drop a lot. The advantage A = return - V(s) tells the actor whether the action beat expectation, not whether the episode went well overall. A learned critic is the usual baseline, and its bias is traded against its variance.",
            },
            {
                "q": "What do gamma and lambda control in GAE?",
                "a": "Gamma discounts future rewards and sets the horizon. Lambda interpolates between one-step TD (lambda = 0: low variance, high bias from the critic) and Monte Carlo returns (lambda = 1: unbiased but high variance). Intermediate values usually work best, and both interact with the reward scale and the episode length.",
            },
            {
                "q": "Why add an entropy bonus?",
                "a": "To keep the policy from collapsing onto one action before it has explored enough - especially with sparse rewards. The bonus contributes an explicit gradient that keeps the distribution broad. Too much and the policy never sharpens; too little and it can converge to a mediocre local optimum. It is one more coefficient to tune, and it should be reported with the results.",
            },
        ],
        "spoken_answer": (
            "PPO is actor-critic with a clipped policy update. The actor is the policy, the critic "
            "is a value function, and the advantage - return minus value - tells the actor "
            "whether an action was better than expected, with much lower variance than the raw "
            "return. I collect rollouts, compute GAE advantages, normalise them, regress the "
            "critic, and update the actor by maximising the minimum of the raw and clipped "
            "surrogates: ratio times advantage, with ratio = new probability over old. Clipping "
            "removes the gradient incentive to move the policy too far in one step, though it is "
            "not a hard KL constraint, so I monitor KL and clip fraction. In my bandit demo the "
            "policy moved from uniform to almost all on the best arm, and the table shows that a "
            "positive advantage at ratio 1.5 is capped while a negative one is still penalised. "
            "The usual failure is a ratio computed against the wrong old policy, or an entropy "
            "collapse."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's rl-actor-critic-ppo snippet prints raw, clipped and used values for several ratio/advantage pairs. Why is the used value min(raw, clipped) and not just clipped?",
                "a": "Because the clip is only meant to remove the incentive to improve the objective by moving too far - it should not remove a penalty. For a positive advantage at ratio 1.5 the min is the clipped 1.2 (no more reward for pushing). For a negative advantage at ratio 1.5 the min is the raw -1.5 (the bad action is still pushed down). Taking min of both keeps the pessimistic bound in each direction.",
            },
            {
                "q": "app/coach/content/deep_part_an.py contains the rl-policy-gradient deep topic that this one lists as a prerequisite. What does PPO add on top of that REINFORCE update?",
                "a": "REINFORCE weights log pi(a|s) by the return (or the advantage with a baseline) and takes a step. PPO reuses the same batch for several epochs but reweights each sample by the ratio to the behaviour policy and clips that ratio, so the reuse stays close to the data-generating policy. It also usually adds the entropy bonus and GAE. The critic baseline idea is shared; the clipped importance ratio is the addition.",
            },
            {
                "q": "app/apply/policy.py decides whether a job can be automated, assisted or only applied manually. In what sense is that a 'policy', and how is it different from an RL policy?",
                "a": "It is a policy in the decision-rule sense: policy_for looks up the configured platform policy, and decide_workflow applies hard gates (manual-only, human verification, eligibility, live-submission authorisation) to return an AutomationDecision. An RL policy is a distribution over actions, parameterised and updated by gradient from reward; this one is a hand-written deterministic table with safety constraints. You could cast job application as an MDP - state is the listing and platform, actions are apply or skip, reward is an interview - but nothing here is learned, and the hard gates are exactly what you would keep out of the reward.",
            },
            {
                "q": "The same file has an rl-rlhf snippet that computes the Bradley-Terry preference loss. Where does PPO fit into RLHF?",
                "a": "The preference loss trains a reward model on human comparisons - chosen should score higher than rejected. PPO then fine-tunes the language model to maximise that reward, with the clipped ratio keeping each update near the supervised model and a KL penalty to a reference model preventing reward hacking. The snippet is the first stage; this lesson's objective is the second. That is also why RLHF policy collapse is usually a reward-model problem, not a PPO bug.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set clip=0.5 and re-read the surrogate "
            "table - which rows change? Finally set beta=0 and compare the policy at episode 200 "
            "with the entropy version."
        ),
        "common_errors": [
            "Recomputing old log-probabilities after the update, so the ratio is always 1",
            "Taking a gradient-descent step on a surrogate that must be maximised",
            "PPO guarantees the optimal policy",
            "Clipping removes the need to tune the learning rate",
            "Normalising advantages inside the epoch loop instead of once per batch",
            "Many epochs without monitoring KL",
            "Using a critic that shares too much with the actor and interferes",
            "Blaming PPO when the reward model or reward scale is wrong",
        ],
        "modifications": [
            "Set clip=0.5 and reprint the surrogate table.",
            "Disable the entropy term and compare the final policy and its spread.",
            "Change the arm rewards to [1.0, 0.9, 0.8] and observe how much softer the policy stays.",
            "Use one epoch per batch instead of four and compare the learning curve.",
        ],
        "challenge": (
            "Implement GAE from a real trajectory and verify it against the recursive formula "
            "step by step. Then add an approximate-KL early stop to the PPO epoch loop and show "
            "how it changes the number of epochs actually used and the stability of the return."
        ),
        "interview": [
            {"q": "Explain the clipped surrogate objective and what it actually prevents.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does PPO need a critic, and how do you compute the advantage?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your PPO run collapses after one update. What do you check first?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
