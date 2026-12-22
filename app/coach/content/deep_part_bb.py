"""Deep-topic blueprints, batch BB: feature selection, pooling, POS tagging,
video understanding, DQN and diffusion models.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ml-feature-selection": {
        "depth": "full",
        "intro": (
            "In one sentence: feature selection is a model choice - you keep the inputs that "
            "generalise and drop the ones that are redundant, noisy or unavailable at prediction "
            "time. This lesson covers the three families, the leakage that makes a score lie, a "
            "runnable demo on a tiny job-match table, a real debugging case and the follow-ups."
        ),
        "what": (
            "Feature selection chooses a subset of the existing input columns. It is not feature "
            "extraction (PCA, embeddings), which creates new columns, and not feature engineering, "
            "which writes them. Three families: filter methods (variance, correlation, chi-square, "
            "mutual information) score each column independently; wrapper methods (forward "
            "selection, RFE) search subsets with a model in the loop; embedded methods (Lasso's L1 "
            "penalty, tree importance) select during training."
        ),
        "why": (
            "Fewer, better inputs mean less overfitting on small data, faster inference, cheaper "
            "collection and a model a human can audit. But the deeper reason it is an interview "
            "topic is that selection uses the labels: done outside cross-validation it silently "
            "optimistically biases every score you report afterwards. The hard part is not the "
            "ranking function, it is deciding what counts as a feature at all - a post-outcome "
            "column will always win."
        ),
        "where": [
            "Dropping a post-outcome field before it becomes a leak",
            "High-dimensional data: text, genomics, sensor logs",
            "Cheap inference on a small device",
            "Explaining which signals a model actually uses",
            "Removing duplicated columns that split importance",
            "Cutting collection cost for features nobody uses",
        ],
        "how": [
            "Start with availability: list every column and ask whether its value exists at prediction time. Post-outcome columns are removed before any scoring.",
            "Drop constants and near-constants with a variance threshold - they carry no information and can break scaling.",
            "Rank the rest with a filter: correlation for linear targets, mutual information for nonlinear ones, chi-square for counts.",
            "Search subsets with a wrapper: forward selection adds the column that improves cross-validated score most, RFE drops the weakest, refit, repeat.",
            "Let the model select: L1 drives coefficients to zero; tree importance ranks splits. These see interactions a filter cannot.",
            "Put the selector inside the CV pipeline so each fold refits it - otherwise the validation rows leak into the choice.",
            "Check redundancy: if two columns correlate near 1.0, keep one or group them, and re-measure.",
            "Report the final set and its CV score on a held-out split, then monitor the selected features' distributions in production.",
        ],
        "tradeoffs": [
            "Filter vs wrapper: filters are fast and model-agnostic but ignore redundancy and interactions; wrappers optimise real performance but cost one fit per candidate and overfit when n is small.",
            "Wrapper vs embedded: wrappers work with any model; embedded methods are one fit and see interactions, but the selection is specific to that model.",
            "Fewer features vs information: selection reduces variance but can throw away a weak feature that only matters in combination.",
            "Interpretability vs accuracy: a compact set is explainable; a model that keeps everything may score slightly better and be impossible to audit.",
            "Correlated features: keeping one is enough for accuracy but loses the story; grouping keeps the story at the cost of a more complex selector.",
            "Leakage vs honesty: a post-outcome feature improves every metric and destroys the model in production - the trade-off is between a good-looking number and a working system.",
        ],
        "architecture": [
            "raw table -> availability audit (does it exist at serving time?) -> drop leaks",
            "-> variance filter -> correlation / mutual-information shortlist",
            "-> wrapper or embedded search inside cross-validation",
            "-> selected columns + model, refit on the full training split",
            "-> held-out evaluation -> monitoring of the selected features",
        ],
        "worked_example": (
            "Twelve applications, six candidate columns. The constant column has variance 0 and is "
            "dropped immediately. The filter ranks projects (+0.841), post_interview (+0.845) and "
            "skills (+0.785) at the top, salary at +0.029. Greedy forward selection with a 1-NN "
            "leave-one-out score picks skills (0.833) then projects (0.917) and stops. The "
            "redundancy check shows skills_copy correlates +1.000 with skills - the same column - "
            "so it can never add anything. Left in the pool, post_interview alone reaches the same "
            "0.917, but it is written after the outcome: the equal score is the leak, not a win."
        ),
        "skeleton": """FEATURES = ["skills", "projects", "salary", "skills_copy", "constant", "post_interview"]

def variance(values):
    # TODO: population variance

def correlation(a, b):
    # TODO: Pearson correlation, 0.0 for a constant column

def loo_accuracy(columns):
    # TODO: 1-NN, leave one out, on the chosen columns

def greedy(candidates):
    # TODO: add the column that improves LOO most, stop when nothing does
""",
        "implementation": """FEATURES = ["skills", "projects", "salary", "skills_copy", "constant", "post_interview"]

# One row per job application: six candidate inputs and the label
# "was this a good match". post_interview is only known after the outcome.
DATA = [
    (0.20, 0.10, 1, 0.20, 5, 0, 0),
    (0.50, 0.40, 0, 0.50, 5, 0, 0),
    (0.90, 0.80, 1, 0.90, 5, 1, 1),
    (0.40, 0.20, 1, 0.40, 5, 0, 0),
    (0.80, 0.60, 0, 0.80, 5, 1, 1),
    (0.30, 0.50, 0, 0.30, 5, 0, 0),
    (0.70, 0.30, 1, 0.70, 5, 1, 0),
    (0.60, 0.70, 0, 0.60, 5, 1, 1),
    (0.10, 0.20, 1, 0.10, 5, 0, 0),
    (0.85, 0.90, 1, 0.85, 5, 1, 1),
    (0.45, 0.10, 0, 0.45, 5, 0, 0),
    (0.75, 0.50, 1, 0.75, 5, 1, 1),
]

X = [row[:-1] for row in DATA]
y = [row[-1] for row in DATA]
COL = {name: i for i, name in enumerate(FEATURES)}


def variance(values):
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def correlation(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((x - ma) * (z - mb) for x, z in zip(a, b))
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((z - mb) ** 2 for z in b)
    return cov / (va * vb) ** 0.5 if va and vb else 0.0


def loo_accuracy(columns):
    \"\"\"Leave-one-out accuracy of a 1-NN classifier on the chosen columns.\"\"\"
    if not columns:
        majority = max(set(y), key=y.count)
        return y.count(majority) / len(y)
    correct = 0
    for i in range(len(y)):
        best, best_d = None, None
        for j in range(len(y)):
            if j == i:
                continue
            d = sum((X[i][c] - X[j][c]) ** 2 for c in columns)
            if best_d is None or d < best_d:
                best, best_d = j, d
        correct += y[best] == y[i]
    return correct / len(y)


def greedy(candidates):
    chosen, score = [], loo_accuracy([])
    history = []
    while candidates:
        ranked = sorted(
            ((loo_accuracy(chosen + [c]), c) for c in candidates),
            key=lambda pair: (-pair[0], pair[1]),
        )
        best_score, best_col = ranked[0]
        if best_score <= score + 1e-9:
            break
        chosen.append(best_col)
        candidates.remove(best_col)
        score = best_score
        history.append((FEATURES[best_col], round(score, 3)))
    return chosen, score, history


print("feature           variance  corr(y)")
for name, i in COL.items():
    print(f"{name:16s} {variance([row[i] for row in X]):8.3f}  {correlation([row[i] for row in X], y):+.3f}")

kept = [name for name, i in COL.items() if variance([row[i] for row in X]) > 0]
print("variance filter keeps:", kept)

print("\\ngreedy forward selection (1-NN, leave-one-out):")
chosen, score, history = greedy([COL[name] for name in kept if name != "post_interview"])
for name, s in history:
    print(f"  + {name:12s} -> {s:.3f}")
print("selected:", [FEATURES[c] for c in chosen], "accuracy:", round(score, 3))

print("\\nredundancy check (correlation with the first pick):")
first = chosen[0]
for i, name in enumerate(FEATURES):
    if i != first and variance([row[i] for row in X]) > 0:
        print(f"  {name:16s} {correlation([row[first] for row in X], [row[i] for row in X]):+.3f}")

leaky, leak_score, leak_history = greedy([COL[name] for name in kept])
print("\\nif post_interview is left in the pool:")
for name, s in leak_history:
    print(f"  + {name:12s} -> {s:.3f}")
print("selected:", [FEATURES[c] for c in leaky], "accuracy:", round(leak_score, 3))
print("...but post_interview only exists after the interview: the score is a leak, not a win.")""",
        "line_notes": [
            "X and y are split once: every score below is computed from the same rows, which is exactly why the leak is dangerous - it looks like just another column.",
            "variance() is the cheapest filter: a constant column cannot help any model, and scaling it would divide by zero.",
            "correlation() is a filter too: it scores each column against the label independently, so it cannot notice that skills_copy carries the same information as skills.",
            "loo_accuracy() is the wrapper's objective: hold one row out, find its nearest neighbour on the chosen columns, predict that neighbour's label.",
            "greedy() only accepts a column if the cross-validated score improves, and it keeps a history so the decision is auditable instead of a final list.",
            "The second greedy run is the same algorithm with the leak left in the pool - it stops at post_interview because nothing else can beat it.",
        ],
        "expected_output": """feature           variance  corr(y)
skills              0.064  +0.785
projects            0.067  +0.841
salary              0.243  +0.029
skills_copy         0.064  +0.785
constant            0.000  +0.000
post_interview      0.250  +0.845
variance filter keeps: ['skills', 'projects', 'salary', 'skills_copy', 'post_interview']

greedy forward selection (1-NN, leave-one-out):
  + skills       -> 0.833
  + projects     -> 0.917
selected: ['skills', 'projects'] accuracy: 0.917

redundancy check (correlation with the first pick):
  projects         +0.754
  salary           +0.053
  skills_copy      +1.000
  post_interview   +0.876

if post_interview is left in the pool:
  + post_interview -> 0.917
selected: ['post_interview'] accuracy: 0.917
...but post_interview only exists after the interview: the score is a leak, not a win.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A notebook reports 0.92 accuracy and the deployed model gets 0.55. Do not start by "
            "tuning the model - start by listing every feature and when it is known. The usual "
            "cause is that the selector, or the feature table itself, was built on the full "
            "dataset: a column like post_interview, final_status or refund_date is written after "
            "the outcome, so it is almost perfectly predictive in training and absent or empty at "
            "serving time. Second cause: selection outside the CV loop, so the reported 0.92 is "
            "the score of a selector that already saw the validation rows. Diagnose in this "
            "order: (1) print the serving schema and diff it with the training columns; (2) for "
            "each feature, ask when it is written and ablate it; (3) rerun the same CV with the "
            "selector inside a pipeline; (4) compare nested CV with the flat number. A drop from "
            "0.92 to 0.55 after step 3 is selection bias; after step 1 it is leakage. Fix by "
            "removing post-outcome columns before selection and moving the selector into the "
            "pipeline, then re-measure both numbers."
        ),
        "followups": [
            {
                "q": "Filter, wrapper or embedded - how do you choose?",
                "a": "Filter first when there are many columns or the model is expensive: it is fast and model-agnostic, but it scores columns independently and cannot see redundancy or interactions. Wrapper when the candidate set is small and you trust the model, and you can afford cross-validation per candidate - it optimises exactly what you care about, but overfits with small n. Embedded is usually the best default: Lasso or tree importance selects during one training run and accounts for interactions, at the cost of being model-specific. In practice: drop leaks and constants, run a filter to shortlist, then finish with an embedded method or RFE inside CV.",
            },
            {
                "q": "Why must selection happen inside the CV loop?",
                "a": "Because selection uses the labels. If you rank features on all rows and then cross-validate, the validation rows already influenced which features were kept, so the estimate is optimistic - sometimes wildly. The selector is part of the model: put it in the pipeline so it is refit on each training fold. Nested CV is the honest way to tune a selector and report a score at the same time.",
            },
            {
                "q": "Why do correlated features split importance?",
                "a": "A model can use either copy, and with bootstrap samples or random feature subsets it picks different ones in different fits, so each gets partial credit. Drop one and accuracy may not move at all - which looks like 'the feature was useless' when the information was simply duplicated. Group correlated columns before selecting, or compute permutation importance on groups rather than single columns.",
            },
            {
                "q": "Lasso or RFE?",
                "a": "Lasso is embedded: the L1 penalty shrinks coefficients to zero in one convex fit, but it is unstable among correlated features and only applies to linear models. RFE is a wrapper: fit, drop the weakest, refit - model-agnostic and better with interactions, but k times more expensive and prone to overfitting the selection when n is small. Use Lasso for a fast linear shortlist and RFE with CV when the model is nonlinear and the data is plentiful.",
            },
            {
                "q": "How do you detect a leaky feature?",
                "a": "Ask when the value is known. If it is written after the outcome - interview score, final status, refund date - it is a leak. Statistically, a univariate correlation or importance that is suspiciously high, or a column that is missing exactly for negatives, is a red flag. Confirm by ablating it and by checking that it exists in the serving schema at prediction time. No selector can fix a leak: remove it before selection, not after.",
            },
        ],
        "spoken_answer": (
            "Feature selection is choosing a subset of the existing inputs. There are three "
            "families: filters score each column independently - variance, correlation, mutual "
            "information; wrappers search subsets with a model in the loop - forward selection, "
            "RFE; and embedded methods select during training - Lasso, tree importance. The "
            "critical rule is that selection uses the labels, so it belongs inside the "
            "cross-validation loop, otherwise every score afterwards is optimistic. Before any of "
            "that, I audit availability: a post-outcome column will always win and always fail in "
            "production. Then I handle redundancy - two copies of one signal split importance and "
            "make both look weak. In the demo, the filter ranks the leak at the top, the wrapper "
            "picks skills and projects, and a duplicate of skills correlates 1.0 and adds nothing. "
            "I report the final set with a nested-CV score and monitor the selected features."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py weights six components (skills 0.30, education 0.15, experience 0.15, projects 0.20, location 0.10, opportunity 0.10) and then divides by total_weight. Why divide?",
                "a": "Because the weights come from user preferences and need not sum to 1. Without the division, a user who scales every weight up would change the score's scale rather than its shape; dividing by total_weight keeps the result on the same 0-100 scale and makes configurations comparable. It is the same reason a selector must be evaluated under the final weighting, not just on individual column scores.",
            },
            {
                "q": "skills and projects in app/domain/scoring.py are both computed from overlap with the same job text. What does that do to their apparent importance?",
                "a": "They are correlated inputs, so any importance measure splits credit between them and dropping one may barely change the total. score_skills uses T.match_synonyms on the job text, and score_projects uses T.contains_any on the same text, so a description that names both skills and project keywords feeds both columns. That is why selection should think in groups, not single columns.",
            },
            {
                "q": "app/domain/scoring.py caps the total at 40 when a blocker exists and multiplies by (0.6 + 0.4 * relevance). Is that a feature or a gate?",
                "a": "A gate. It encodes a decision - a blocked or irrelevant job must not outrank a clean one - rather than a signal to be weighted. If you fed the final total into a model that predicts 'should apply', you would be leaking the decision you are trying to learn. Keep gates outside the feature set and evaluate them as rules.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's ml-feature-selection snippet prints mutual_info_classif and RFE on make_classification. When would you prefer each?",
                "a": "Mutual information is a filter: fast, model-agnostic, and it ranks the informative columns, but it scores each one independently and a correlated duplicate can score just as high. RFE is a wrapper around LogisticRegression: it returns a specific subset for a specific model and accounts for redundancy, but it costs several fits and must be cross-validated. The snippet showing both side by side is the point: the filter tells you what looks informative, the wrapper tells you what this model keeps.",
            },
            {
                "q": "app/api/routes.py displays the six score components with weights from settings_weights(). If you wanted to learn those weights, why is fitting them on the same jobs you report on a mistake?",
                "a": "The weights would fit the sample, not the process - the same selection bias as choosing features on the full dataset. You would need a held-out set or cross-validation over jobs, and a way to compare score versions: app/domain/scoring.py defines SCORE_VERSION and app/db/models.py stores it on JobMatchScore with a unique constraint on (job_id, profile_id, score_version), so old and new weightings can coexist without being mixed in one report.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a projects_copy column equal to projects and re-run: "
            "does the greedy pick it, and what does the redundancy table say? Then delete two rows "
            "that carry the only positive label near the boundary and watch the wrapper's accuracy "
            "drop - small-sample selection is noisy."
        ),
        "common_errors": [
            "Selecting features before the train/test split",
            "Keeping a post-outcome column because it improves the score",
            "Assuming feature importance means causality",
            "Selecting one of two identical columns and calling the other useless",
            "Tuning the selector on the test set and reporting that score",
        ],
        "modifications": [
            "Replace correlation with mutual information (bin the continuous columns) and compare the ranking.",
            "Standardise the columns before the 1-NN distance and explain what changes.",
            "Use 3-NN instead of 1-NN and see whether the greedy set changes.",
            "Wrap the selector in a 5-fold CV inside a nested loop and compare the reported accuracy.",
        ],
        "challenge": (
            "Implement stability selection: 20 bootstrap resamples, run the greedy selector on "
            "each, and report each feature's selection frequency. Which features survive, and why "
            "is that more trustworthy than one run?"
        ),
        "interview": [
            {"q": "Filter vs wrapper vs embedded methods - when would you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does feature selection leak, and how do you prevent it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your top feature has the highest importance - does that make it causal?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-pooling": {
        "depth": "full",
        "intro": (
            "In one sentence: pooling is a fixed, parameter-free aggregation over a local window - "
            "it trades spatial resolution for compute, receptive field and a little translation "
            "tolerance. This lesson covers the mechanism, the forward and backward passes, the "
            "shape arithmetic, when pooling hurts, a runnable demo, a real debugging case and the "
            "follow-ups."
        ),
        "what": (
            "A pooling layer slides a window over the input, per channel, and replaces each window "
            "with one number: the maximum, the average or the sum. Stride controls how far the "
            "window moves, so stride 2 halves the resolution. Global pooling reduces the whole map "
            "to one value per channel; adaptive pooling fixes the output size regardless of input "
            "size. Pooling has no weights - it is a fixed operation, unlike a strided convolution."
        ),
        "why": (
            "Halving the spatial size quarters the compute of every later layer, and stacking pools "
            "grows the receptive field so deep units see the whole image. Max pooling keeps the "
            "strongest evidence and tolerates small shifts, which helps classification. But the "
            "same operation throws away exactly the location detail that detection, segmentation "
            "and pose need - so pooling is a design decision, not a default. Understanding its "
            "gradient also explains why some detectors train smoothly and some oscillate."
        ),
        "where": [
            "CNN classifiers between convolution stages",
            "Global average pooling before the classification head",
            "Audio and speech models pooling over time",
            "Multiple-instance learning over a set of patches",
            "Graph pooling in GNNs",
            "Token reduction in vision transformers",
        ],
        "how": [
            "Choose the window size k, the stride s and the padding p. The output size is (n + 2p - k) // s + 1 per spatial dimension.",
            "The window is applied per channel: channel 0 and channel 1 never share a maximum.",
            "Max pooling returns the largest value in the window; average pooling returns the mean; sum pooling the total.",
            "Forward pass: record the argmax position for max pooling (needed by backward), or the window shape for average pooling.",
            "Backward pass: max routes the whole gradient to the argmax and zero to the rest; average spreads it equally as grad / (k * k).",
            "Stacking pools: receptive field grows by (k - 1) * jump, and jump multiplies by s. Two 2x2/stride-2 pools see 4x4, three see 8x8.",
            "Global average pooling collapses H x W to 1 per channel, replacing flatten + a huge fully connected layer.",
            "Alternatives: strided convolution (learnable downsampling), dilated convolution (receptive field without resolution loss), unpooling or interpolation (upsampling), attention pooling (learned weights).",
        ],
        "tradeoffs": [
            "Max vs average: max keeps the strongest activation and a sparse gradient; average smooths and spreads the gradient, which is more stable but blurs an isolated peak.",
            "Pooling vs strided convolution: pooling is free and fixed; a strided conv learns how to downsample but adds parameters and can overfit.",
            "Downsample early vs late: early pooling cuts compute and grows the receptive field fast, but loses detail before the network has extracted it.",
            "Global average pooling vs flatten: GAP regularises and has far fewer parameters; flatten keeps location, which matters when position is the label.",
            "Overlap vs no overlap: overlapping windows reduce information loss but cost more compute and complicate the shape arithmetic.",
            "Fixed vs learned aggregation: fixed is cheap and predictable; attention pooling adapts to the input at the cost of parameters and data.",
        ],
        "architecture": [
            "classification: input -> conv -> pool -> conv -> pool -> ... -> GAP -> FC -> logits",
            "detection/segmentation: input -> conv stages with fewer pools (or dilated convs) -> feature pyramid -> per-location head",
            "embedding: tokens -> encoder -> pooling (CLS, mean, max or attention) -> one vector",
            "backward: dL/dinput <- route or spread dL/doutput through each window",
        ],
        "worked_example": (
            "The 4x4 map [[1,3,2,0],[4,6,1,2],[0,2,5,1],[3,1,0,4]] pools to [[6,2],[3,5]] with max and "
            "[[3.5,1.25],[1.5,2.5]] with average. The top-left window's maximum is 6 at (1,1): max "
            "backward sends the whole gradient there and zero elsewhere, while average sends 0.25 to "
            "each of the four cells. A window [1,1,1,9] shows the summary difference directly: max 9, "
            "average 3.0. Two 2x2 pools see 4x4 input, three see 8x8. A classifier over 8x8x16 "
            "features costs 10,250 parameters after flatten versus 170 after global average pooling."
        ),
        "skeleton": """def out_size(n, k, s, p=0):
    # TODO: (n + 2p - k) // s + 1

def pool2d(grid, size=2, stride=2, mode="max"):
    # TODO: slides a window, returns pooled grid and argmax positions

def maxpool_backward(grad_out, argmax, shape):
    # TODO: route each gradient to its argmax

def avgpool_backward(grad_out, size, stride, shape):
    # TODO: spread each gradient evenly
""",
        "implementation": """def out_size(n, k, s, p=0):
    return (n + 2 * p - k) // s + 1


def pool2d(grid, size=2, stride=2, mode="max"):
    h, w = len(grid), len(grid[0])
    oh, ow = out_size(h, size, stride), out_size(w, size, stride)
    out, argmax = [], []
    for r in range(oh):
        row, am_row = [], []
        for c in range(ow):
            r0, c0 = r * stride, c * stride
            window = [(grid[i][j], i, j) for i in range(r0, r0 + size) for j in range(c0, c0 + size)]
            if mode == "max":
                value, i, j = max(window)
                row.append(value)
                am_row.append((i, j))
            else:
                row.append(sum(v for v, _, _ in window) / len(window))
                am_row.append(None)
        out.append(row)
        argmax.append(am_row)
    return out, argmax


def maxpool_backward(grad_out, argmax, shape):
    grad = [[0.0] * shape[1] for _ in range(shape[0])]
    for r, row in enumerate(grad_out):
        for c, g in enumerate(row):
            i, j = argmax[r][c]
            grad[i][j] += g
    return grad


def avgpool_backward(grad_out, size, stride, shape):
    grad = [[0.0] * shape[1] for _ in range(shape[0])]
    for r, row in enumerate(grad_out):
        for c, g in enumerate(row):
            share = g / (size * size)
            for i in range(r * stride, r * stride + size):
                for j in range(c * stride, c * stride + size):
                    grad[i][j] += share
    return grad


feature_map = [[1, 3, 2, 0],
               [4, 6, 1, 2],
               [0, 2, 5, 1],
               [3, 1, 0, 4]]

maxed, argmax = pool2d(feature_map, mode="max")
aved, _ = pool2d(feature_map, mode="avg")
print("input 4x4:", feature_map)
print("max 2x2 :", maxed)
print("avg 2x2 :", [[round(v, 2) for v in row] for row in aved])
print("argmax  :", argmax)

grad_out = [[1, 0], [0, 1]]
print("max backward:", maxpool_backward(grad_out, argmax, (4, 4)))
print("avg backward:", [[round(v, 2) for v in row] for row in avgpool_backward(grad_out, 2, 2, (4, 4))])

print("\\nshape formula (n=7, k=3):")
for s, p in ((1, 0), (2, 0), (2, 1)):
    print(f"  stride={s} pad={p}: {out_size(7, 3, s, p)} x {out_size(7, 3, s, p)}")

print("\\nreceptive field of stacked 2x2/stride-2 pools:")
rf, jump = 1, 1
for layer in range(1, 4):
    rf = rf + (2 - 1) * jump
    jump *= 2
    print(f"  after pool {layer}: {rf}x{rf}")

window = [1, 1, 1, 9]
print("\\nwindow", window, "-> max", max(window), "avg", sum(window) / len(window))

channels = [[[1, 2], [3, 4]], [[10, 20], [30, 40]]]
per_channel = [pool2d(ch, size=2)[0][0][0] for ch in channels]
print("two channels pooled separately:", per_channel)
print("pooled across channels (wrong):", max(per_channel))

spatial = 8 * 8 * 16
print("\\nflatten+FC params:", spatial * 10 + 10, "| global-average-pool+FC:", 16 * 10 + 10)""",
        "line_notes": [
            "out_size() is the arithmetic that prevents most pooling bugs: integer division floors, so a 7x7 input with a 2x2 window yields 3x3 and drops a row and a column.",
            "The window is built per channel because grid is one channel - max over a window never mixes channels, which the two-channel demo checks.",
            "argmax stores the winning coordinates: max pooling's backward pass has no other way to know where the gradient goes.",
            "maxpool_backward adds the gradient at the argmax only - overlapping windows can hit the same cell, hence += and not =.",
            "avgpool_backward spreads each gradient as g / (k * k) to every cell of the window - the exact average of the forward pass.",
            "The receptive field loop is the recurrence r = r + (k - 1) * jump, jump *= s: resolution loss compounds, which is why three pools already see 8x8.",
        ],
        "expected_output": """input 4x4: [[1, 3, 2, 0], [4, 6, 1, 2], [0, 2, 5, 1], [3, 1, 0, 4]]
max 2x2 : [[6, 2], [3, 5]]
avg 2x2 : [[3.5, 1.25], [1.5, 2.5]]
argmax  : [[(1, 1), (1, 3)], [(3, 0), (2, 2)]]
max backward: [[0.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 0.0]]
avg backward: [[0.25, 0.25, 0.0, 0.0], [0.25, 0.25, 0.0, 0.0], [0.0, 0.0, 0.25, 0.25], [0.0, 0.0, 0.25, 0.25]]

shape formula (n=7, k=3):
  stride=1 pad=0: 5 x 5
  stride=2 pad=0: 3 x 3
  stride=2 pad=1: 4 x 4

receptive field of stacked 2x2/stride-2 pools:
  after pool 1: 2x2
  after pool 2: 4x4
  after pool 3: 8x8

window [1, 1, 1, 9] -> max 9 avg 3.0
two channels pooled separately: [4, 40]
pooled across channels (wrong): 40

flatten+FC params: 10250 | global-average-pool+FC: 170""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A detector trains, the classification loss falls, but the box head predicts the same "
            "box for every image. The cause is usually resolution loss before the localisation "
            "head: too many stride-2 pools (or a global average pool) leave a feature map whose "
            "cells no longer correspond to positions, so the head can only see semantics. "
            "Diagnose before changing anything: print every tensor shape and the cumulative stride; "
            "measure how much the feature map varies across positions for two images with the "
            "object in different corners; check whether the box head reads the pooled vector or a "
            "spatial map. If the map is 2x2 for a 224 input, a 50-pixel object is a fraction of a "
            "cell - no head can localise it. Fixes in order of cost: remove the last pool and use "
            "stride-1 there; use dilated convolutions to keep the receptive field; add skip "
            "connections or a feature pyramid so the head sees high-resolution features; only "
            "then touch the loss. The same diagnosis applies to segmentation masks that are "
            "shifted or blocky: the stride arithmetic, not the loss, is the bug."
        ),
        "followups": [
            {
                "q": "Max or average pooling - how do you decide?",
                "a": "Max keeps the strongest evidence per window and tolerates small shifts, which suits classification and detection features; its gradient is sparse and can be unstable when several values are close. Average smooths, uses every value and spreads the gradient, which suits global summaries and audio or time pooling where every frame should count. In practice: max inside a conv backbone, average (or attention) for the final embedding. Decide with the task metric, not by habit.",
            },
            {
                "q": "Why does global average pooling work before a classifier?",
                "a": "It turns an H x W x C map into C numbers - one summary per channel - so the classifier is independent of input size and has C x classes parameters instead of H*W*C x classes. That is a strong regulariser: the model cannot memorise position, only presence. It works when the label is about what is in the image, and fails when the label is about where it is - which is why detectors do not use it before their box heads.",
            },
            {
                "q": "Pooling or strided convolution?",
                "a": "A strided convolution learns how to downsample: it can preserve the informative pattern and ignore the rest, at the cost of parameters and compute. Pooling is free, fixed and predictable, and max pooling adds a bit of shift tolerance. Modern architectures often use stride inside the convolution instead of a separate pool, especially early in the network. If you have data and compute, learn it; if you want a cheap, robust baseline, pool.",
            },
            {
                "q": "Why is pooling harmful for segmentation and detection?",
                "a": "Because the output needs location. Segmentation predicts a label per pixel and detection a box per object; pooling discards exactly the spatial detail that distinguishes a boundary or localises a small object. These models still downsample for context - but they recover resolution with skip connections, feature pyramids, dilated convolutions or transposed convolutions. The rule: pool for semantics, keep spatial maps for localisation.",
            },
            {
                "q": "What is the difference between adaptive pooling, global pooling and ROI pooling?",
                "a": "Global pooling is the special case that outputs 1x1 per channel. Adaptive pooling lets you request any output size (for example 7x7) and adjusts the window per cell, so the network works with any input size - the standard trick before a fixed classifier. ROI pooling (and the better ROI align) pools a variable-sized region of the feature map to a fixed grid, once per detected object, which is how two-stage detectors share one backbone across many proposals.",
            },
        ],
        "spoken_answer": (
            "Pooling is a parameter-free local aggregation: slide a window, take the max or the "
            "average, move by the stride. It buys three things - less compute and memory, a larger "
            "receptive field, and a little translation tolerance - at the cost of spatial detail. "
            "Max and average differ in what they keep and in their gradients: max routes the "
            "gradient only to the argmax, average spreads it evenly. The shape arithmetic "
            "(n + 2p - k) // s + 1 explains most pooling bugs, because integer division silently "
            "drops rows. For classification, global average pooling before the head is a strong "
            "regulariser; for detection and segmentation it is a mistake, because location is the "
            "label. Strided convolution is the learnable alternative, and attention pooling is the "
            "adaptive one. In the demo, the 4x4 map pools to 2x2, the argmax carries the gradient, "
            "three pools see 8x8, and GAP saves about 10,000 parameters."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py, exercise dl-max-pool, pools a square matrix with stride equal to size. What does it omit compared with a real pooling layer?",
                "a": "Channels and batches: real max pooling runs per channel and never across channels, but the exercise's flat matrix has no channel axis. It also assumes both spatial dimensions are divisible by size, has no padding or overlapping stride, and returns no argmax - so it cannot be used for a backward pass. The spatial idea is right, the tensor discipline is missing.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-pooling snippet reshapes the map into (h, size, w, size) to pool. What assumption does that reshape hide?",
                "a": "That both spatial dimensions are exactly divisible by size. With an odd size the reshape either raises or, worse, silently groups rows from different spatial positions into one window - the output shape still looks plausible. The fix is trimming, padding, an explicit loop or adaptive pooling, which is why the lesson's pool2d uses the out_size formula instead of a reshape.",
            },
            {
                "q": "app/coach/content/deep_part_g.py, key dl-cnn, notes that max pooling routes the gradient only to the argmax. What does that imply for training?",
                "a": "The gradient is sparse and winner-take-all: a window contributes only through its maximum, so close alternatives get nothing and can oscillate between winners across steps. Average pooling shares the gradient and is more stable but less selective. It is one reason modern architectures often replace max pooling with strided convolution, and why pooling layers do not need learning rates - they have no parameters, only gradient routing.",
            },
            {
                "q": "app/coach/content/deep_part_ai.py, key cv-classification, uses 2x2 average pooling to turn 16 pixels into four features before a template head. Why is pooling part of that 'backbone'?",
                "a": "Because it makes the head tolerant of within-quadrant shifts: the four quadrant sums are the same whether a bright block is at the top-left or bottom-right of its quadrant, so the template match only depends on which quadrant is lit. It also cuts the head's parameters by 4x. It is a deliberately tiny stand-in for a CNN backbone - and it shows the cost: the model can no longer distinguish positions inside a quadrant.",
            },
            {
                "q": "app/coach/content/deep_part_n.py, key mm-clip, lists token reduction (pooling, resampling) as a cost-vs-accuracy trade-off. Why is pooling over patch tokens risky for retrieval?",
                "a": "Because a document or image embedding is used to find one specific detail, and mean pooling dilutes it with all the other patches while max pooling keeps peaks but loses their combination. Reducing 576 tokens to one vector is cheap, but the one region that answers the query may contribute a tiny fraction. CLIP uses a learned projection (and a CLS token), and attention pooling learns which tokens matter - fixed pooling cannot. That is why retrieval quality drops before classification quality does.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set stride to 1 with a 2x2 window and recompute the "
            "output shape and the backward pass - explain why overlapping windows make the max "
            "gradient accumulate at shared cells. Finally replace average pooling with global "
            "average pooling on the 4x4 map and compare the number of values."
        ),
        "common_errors": [
            "Pooling across channels instead of within each channel",
            "Forgetting that integer division floors and dropping a row",
            "Putting global pooling before a localisation head",
            "Assuming max pooling keeps all the gradient",
            "Using pooling where a strided convolution was meant",
        ],
        "modifications": [
            "Add padding support to pool2d and verify out_size against a hand count.",
            "Implement average pooling's backward pass with overlapping windows and check the gradient sum equals the forward sum.",
            "Replace the 2x2 pools with 3x3/stride-2 and recompute the receptive field.",
            "Implement attention pooling with fixed uniform weights and show it reduces to average pooling.",
        ],
        "challenge": (
            "Implement unpooling with argmax indices - the inverse used by segmentation decoders - "
            "and prove that max pooling followed by unpooling is lossy by comparing the "
            "reconstruction with the input."
        ),
        "interview": [
            {"q": "Why does pooling help a CNN, and when does it hurt?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain the gradient through max pooling vs average pooling.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Global average pooling vs flatten - what changes in the parameter count and the inductive bias?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-pos": {
        "depth": "full",
        "intro": (
            "In one sentence: part-of-speech tagging assigns each token a syntactic category using "
            "its context, and the interesting part is resolving ambiguity. This lesson covers the "
            "tagset, the HMM mechanism with Viterbi decoding, what a CRF or transformer adds, a "
            "runnable tagger, a real debugging case and the follow-ups."
        ),
        "what": (
            "POS tagging labels every token with a category: NOUN, VERB, ADJ, ADV, DET, PRON, ADP, "
            "PUNCT in Universal Dependencies, or NN, VB, JJ, RB, DT in the Penn Treebank. It is a "
            "sequence-labelling problem: the tag of a word depends on the word, on its neighbours "
            "and on the tags around it. Most tokens are unambiguous; a small set of words - book, "
            "fast, run, that - carries most of the difficulty."
        ),
        "why": (
            "Many downstream components need the category before they can do their job: a "
            "lemmatiser needs to know that 'running' is a verb (lemma run) and not an adjective "
            "(lemma running); a parser needs POS to build constituents; NER and chunking use it as "
            "a feature; grammar checkers and TTS use it to disambiguate pronunciation. It is also "
            "the cleanest small example of a sequence model: local evidence, global consistency, "
            "and an evaluation metric that hides failures."
        ),
        "where": [
            "Lemmatising a sentence before search indexing",
            "Grammar checking and style tools",
            "Feeding a parser or a chunker",
            "NER features and entity boundary hints",
            "Speech synthesis: 'read' as present or past",
            "Resume and job-description parsing, where nouns and verbs differ",
        ],
        "how": [
            "Tokenise the text and choose a tagset - finer tags (PTB) vs coarse universal tags (UD). The choice must match the downstream consumer.",
            "Build a baseline: most frequent tag per word from a tagged corpus. It is surprisingly strong and gets every ambiguous word wrong the same way.",
            "Model the sequence. A bigram HMM needs P(tag | previous tag) and P(word | tag), estimated from counts with smoothing for unseen words.",
            "Decode with Viterbi: at each step keep, for each tag, the best score and a backpointer. The best path is exact, not greedy.",
            "A CRF replaces the generative counts with discriminative features (word shape, suffix, previous tags), so it can use information an HMM cannot represent.",
            "A BiLSTM-CRF or transformer tagger learns the context representation; the CRF layer still enforces valid label transitions.",
            "Handle unknown words with suffix/prefix features, a character model or subword tokens; never fall back silently to NOUN.",
            "Evaluate token accuracy, per-tag F1 and the downstream metric - token accuracy is dominated by the frequent tags.",
        ],
        "tradeoffs": [
            "Tagset granularity: fine tags carry more information for the parser but are harder to predict; coarse tags are accurate but lose distinctions.",
            "Context window: a bigram is cheap and local; a transformer sees the whole sentence but costs latency and data.",
            "Generative vs discriminative: an HMM needs only counts and is fast; a CRF needs feature engineering but uses richer evidence.",
            "Speed vs accuracy: a lexicon baseline is microseconds; a transformer tagger is milliseconds to tens of milliseconds per sentence.",
            "Unknown words: a NOUN fallback is simple and wrong; suffix features are cheap and better; a character model is best and heavier.",
            "Domain shift: a tagger trained on news degrades on code, chat and mixed-language text - the tokenisation itself may differ.",
        ],
        "architecture": [
            "raw text -> tokenizer (words, punctuation, contractions, subwords)",
            "-> tagger (HMM / CRF / BiLSTM-CRF / transformer) -> tag sequence",
            "-> downstream: lemmatiser (needs the tag), parser, chunker, NER features",
            "training: tagged corpus -> counts or features -> model; evaluation on a held-out set",
        ],
        "worked_example": (
            "In the tiny corpus 'book' is NOUN 3 times and VERB once, so the most-frequent baseline "
            "tags it NOUN everywhere; 'fast' is ADV twice and ADJ once, so it is always ADV. Both "
            "are wrong in context: 'i book a table' needs VERB and 'the fast car sleeps' needs ADJ. "
            "Viterbi fixes both by using transitions. The emission for book actually favours NOUN "
            "(-1.130) over VERB (-2.166), but the sequence with VERB scores -10.123 against -11.860 "
            "for NOUN: context beats the lexicon."
        ),
        "skeleton": """def viterbi(words):
    # TODO: score = start + emission for the first word
    # TODO: for each next word, best previous tag + transition + emission
    # TODO: keep backpointers, then walk back from the best final tag

def baseline(words):
    # TODO: most frequent tag per word
""",
        "implementation": """import math

CORPUS = [
    "the/DET dog/NOUN runs/VERB fast/ADV",
    "the/DET cat/NOUN runs/VERB fast/ADV",
    "a/DET dog/NOUN sleeps/VERB",
    "the/DET fast/ADJ car/NOUN sleeps/VERB",
    "i/PRON book/VERB a/DET table/NOUN",
    "the/DET book/NOUN is/VERB new/ADJ",
    "i/PRON saw/VERB the/DET book/NOUN",
    "she/PRON reads/VERB a/DET book/NOUN",
]

sentences = [[pair.split("/") for pair in line.split()] for line in CORPUS]
VOCAB = sorted({w.lower() for s in sentences for w, _ in s})
TAGS = sorted({t for s in sentences for _, t in s})
word_tag = {}
for s in sentences:
    for w, t in s:
        word_tag.setdefault(w.lower(), {}).setdefault(t, 0)
        word_tag[w.lower()][t] += 1

uni_tag = {t: 0 for t in TAGS}
trans = {a: {b: 0 for b in TAGS} for a in TAGS}
emiss = {t: {w: 0 for w in VOCAB} for t in TAGS}
start = {t: 0 for t in TAGS}
for s in sentences:
    start[s[0][1]] += 1
    for i, (w, t) in enumerate(s):
        uni_tag[t] += 1
        emiss[t][w.lower()] += 1
        if i:
            trans[s[i - 1][1]][t] += 1

V = len(VOCAB)


def log_emiss(t, w):
    return math.log((emiss[t].get(w.lower(), 0) + 0.1) / (uni_tag[t] + 0.1 * V))


def log_start(t):
    return math.log((start[t] + 1) / (len(sentences) + len(TAGS)))


def log_trans(a, b):
    return math.log((trans[a][b] + 1) / (uni_tag[a] + len(TAGS)))


def viterbi(words):
    score = {t: log_start(t) + log_emiss(t, words[0]) for t in TAGS}
    back = []
    for w in words[1:]:
        best, pointers = {}, {}
        for t in TAGS:
            prev = max(score, key=lambda p: score[p] + log_trans(p, t))
            best[t] = score[prev] + log_trans(prev, t) + log_emiss(t, w)
            pointers[t] = prev
        back.append(pointers)
        score = best
    last = max(score, key=score.get)
    path = [last]
    for pointers in reversed(back):
        path.append(pointers[path[-1]])
    return list(reversed(path)), score[last]


def sequence_logprob(words, tags):
    total = log_start(tags[0]) + log_emiss(tags[0], words[0])
    for i in range(1, len(words)):
        total += log_trans(tags[i - 1], tags[i]) + log_emiss(tags[i], words[i])
    return total


def baseline(words):
    out = []
    for w in words:
        counts = word_tag.get(w.lower(), {"NOUN": 1})
        out.append(max(counts, key=counts.get))
    return out


for w in ("book", "fast"):
    print(f"{w} tag counts:", dict(sorted(word_tag[w].items())))

for sentence in ("i book a table", "the fast car sleeps"):
    words = sentence.split()
    tags, score = viterbi(words)
    print(f"\\n{sentence!r}")
    print("  baseline:", baseline(words))
    print("  viterbi :", tags, f"(log-prob {score:.3f})")

words = "i book a table".split()
right = ["PRON", "VERB", "DET", "NOUN"]
wrong = ["PRON", "NOUN", "DET", "NOUN"]
print("\\nbook as VERB:", round(sequence_logprob(words, right), 3))
print("book as NOUN:", round(sequence_logprob(words, wrong), 3))
print("emission 'book': NOUN", round(log_emiss("NOUN", "book"), 3), "| VERB", round(log_emiss("VERB", "book"), 3))""",
        "line_notes": [
            "The corpus stores word/tag pairs inline - small, readable and enough to estimate every count the model needs.",
            "word_tag is the baseline's whole model: the most frequent tag per word. It cannot use context, which is exactly the point.",
            "trans counts tag-to-tag moves, so 'PRON then VERB' is learned from 'i book a table' and 'i saw the book'.",
            "emiss counts word-given-tag; add-0.1 smoothing keeps an unseen word from getting probability zero.",
            "log_start, log_trans and log_emiss add smoothing and return logs: products of many small probabilities underflow, sums of logs do not.",
            "viterbi keeps the best score per tag at each position plus backpointers - the final best path is recovered by walking back, not by greedy choices.",
            "sequence_logprob scores a fixed tag sequence, which is how the lesson compares 'book as VERB' with 'book as NOUN' instead of just printing the winner.",
        ],
        "expected_output": """book tag counts: {'NOUN': 3, 'VERB': 1}
fast tag counts: {'ADJ': 1, 'ADV': 2}

'i book a table'
  baseline: ['PRON', 'NOUN', 'DET', 'NOUN']
  viterbi : ['PRON', 'VERB', 'DET', 'NOUN'] (log-prob -10.123)

'the fast car sleeps'
  baseline: ['DET', 'ADV', 'NOUN', 'VERB']
  viterbi : ['DET', 'ADJ', 'NOUN', 'VERB'] (log-prob -10.531)

book as VERB: -10.123
book as NOUN: -11.86
emission 'book': NOUN -1.13 | VERB -2.166""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The tagger reports 96% token accuracy but the lemmatiser output is full of wrong "
            "lemmas. Token accuracy is dominated by frequent tags (DET, NOUN, PUNCT), so a tagger "
            "can be excellent on average and bad exactly on the ambiguous content words that change"
            "a lemma. Diagnose in order: (1) per-tag precision and recall, not one accuracy - look"
            "at VERB and ADJ; (2) a confusion matrix to see what the errors are (VERB -> NOUN is"
            "the usual collapse); (3) check tagset compatibility - a Penn Treebank tagger feeding a "
            "UD-based lemmatiser is a mapping bug, not a model bug; (4) check tokenisation - if "
            "training split contractions and inference does not, every downstream tag is shifted; "
            "(5) test on in-domain text, because a news tagger degrades on code and chat. Fixes: "
            "more in-domain tagged data, a CRF or transformer with suffix features, a lexicon for "
            "closed classes, and evaluating the downstream lemma accuracy directly instead of "
            "trusting token accuracy."
        ),
        "followups": [
            {
                "q": "HMM, CRF or BiLSTM-CRF - what does each add?",
                "a": "The HMM is generative: it models P(tags, words) with transition and emission counts, needs no feature engineering, and Viterbi decodes it exactly. A CRF is discriminative: it models P(tags | words) with arbitrary features - suffixes, word shape, neighbouring words - so it can use evidence an HMM cannot represent, at the cost of training and features. A BiLSTM-CRF learns the features with a recurrent encoder and keeps a CRF layer for label consistency. Each step buys accuracy and costs complexity; on small data, the HMM is often the honest choice.",
            },
            {
                "q": "Why is token accuracy a misleading metric?",
                "a": "Because the tag distribution is heavily imbalanced: DET, NOUN and PUNCT dominate, so a tagger that is perfect on them and poor on VERB or ADJ still scores above 90%. A tagger that predicts NOUN for everything can look respectable. Report per-tag precision/recall/F1, a confusion matrix, and the downstream metric (lemma accuracy, chunk F1) that actually matters.",
            },
            {
                "q": "How do you handle unknown words?",
                "a": "Never fall back silently to NOUN. Use suffix and prefix features (-ing is likely VERB, -tion NOUN), word shape (capitalised, digits, hyphen), a character-level model or subword tokens, and smoothing so an unseen word still has a small probability under every tag. A tagger that handles unknown words badly fails exactly on names, code identifiers and typos - the words most common in real inputs.",
            },
            {
                "q": "Why does POS matter for lemmatisation?",
                "a": "Because the lemma depends on the tag: 'running' as VERB lemmatises to run, as ADJ to running; 'better' as ADJ to good, as ADV to well; 'saw' as VERB to see, as NOUN to saw. A lemmatiser without a tagger has to guess the category or apply the wrong rule. That dependency is also a risk: tagger errors propagate silently into the lemma, which is why the downstream metric is the one to watch.",
            },
            {
                "q": "Why do taggers degrade on code, social text and mixed languages?",
                "a": "Domain shift: the vocabulary, capitalisation, punctuation and even the tokenisation differ from the training corpus. Code has camelCase identifiers, operators as tokens, and comments in another language; chat has abbreviations, emoji and no punctuation; mixed-language text violates the assumption that a sentence has one language. The model's features (suffixes, previous word) stop meaning what they meant, and the tagset may not even describe the input. Fix by in-domain data, subword tokenisation, and accepting that some tokens have no useful tag.",
            },
        ],
        "spoken_answer": (
            "Part-of-speech tagging assigns each token a category - noun, verb, adjective, "
            "determiner - using context, because many words are ambiguous: book is a noun or a "
            "verb, fast an adverb or an adjective. The classic model is a bigram HMM: transition "
            "probabilities between tags and emission probabilities from tags to words, decoded "
            "exactly with Viterbi. A most-frequent-tag baseline is strong but always wrong on the "
            "same ambiguous words; Viterbi fixes them using the tags around them. A CRF or a "
            "BiLSTM-CRF replaces counts with features or learned representations and is more "
            "accurate, at the cost of complexity. Evaluation is the trap: token accuracy is "
            "dominated by frequent tags, so I look at per-tag F1 and the downstream task - "
            "especially lemmatisation, which needs the tag. And domain shift is real: code, chat "
            "and mixed language break a news-trained tagger."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's nlp-pos snippet tags each word by its most likely emission count. What is missing compared with a real tagger?",
                "a": "Transitions and context: it is exactly the most-frequent-tag baseline, so 'book' is always NOUN and 'fast' always ADV. It also has no smoothing for unseen words beyond a NOUN fallback, and no sequence decoding. The lesson's Viterbi is the smallest fix that adds context; the snippet is the baseline you should always measure against.",
            },
            {
                "q": "app/coach/content/deep_part_ar.py, key nlp-stemming-lemma, says lemmatisation needs a tagger. Why does a stemmer not?",
                "a": "A stemmer is a fixed sequence of string rules - it chops suffixes without knowing the category, so it is fast and consistently wrong. A lemmatiser needs the POS first and then a lexicon or morphology for that tag: 'better' is good as an adjective and well as an adverb. That is also its failure mode - tagger errors propagate - which is why deep_part_ar treats the dependency as the main cost, not the lexicon.",
            },
            {
                "q": "app/coach/content/deep_part_an.py, key nlp-ner, notes that a tagger predicting only O can score 0.833 token accuracy with zero span recall. How does that apply to POS?",
                "a": "The same imbalance problem: a POS tagger that always predicts the most common tag for each word can look decent on token accuracy while failing every ambiguous content word. The fix is the same - per-tag F1 and a confusion matrix - because the average is dominated by the easy majority and the errors cluster exactly where the downstream task cares.",
            },
            {
                "q": "app/domain/requirements.py extracts degrees, branches, experience and deadlines with deterministic regex and phrase rules. Why not use a POS tagger there?",
                "a": "Because the module's docstring makes auditability the requirement: regex + phrase rules are deterministic, testable and explainable, and nothing is guessed. A tagger would add a model dependency, latency and its own failure modes, and the hard cases here are lexical (B.E vs BE, 'MCA completed' vs 'pursuing MCA'), not syntactic. It is a deliberate engineering trade-off, not a claim that tagging is useless.",
            },
            {
                "q": "app/domain/text.py's match_synonyms matches skill names in job text. What POS-level ambiguity can it not resolve?",
                "a": "Word-sense ambiguity: 'Java' is the language or the island, 'R' is the language or a letter, 'Go' is the language or a verb, 'React' a library or a verb. A POS tagger does not fix these either - the tag of Java is PROPN in both cases - so the real fix is context rules, canonical skill names and NER, not tagging. It is a good reminder that POS is a syntactic layer, not word sense disambiguation.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add two sentences where 'book' is used as NOUN and rerun: "
            "the baseline stays NOUN everywhere, but does Viterbi still get 'i book a table' right? "
            "Finally add an unseen word ('zorp') and watch the smoothed emissions distribute "
            "probability."
        ),
        "common_errors": [
            "Assuming each word has one fixed POS",
            "Reporting token accuracy and calling the tagger good",
            "Mixing tagsets between the tagger and the lemmatiser",
            "Silently tagging unknown words as NOUN",
            "Training and inference using different tokenizers",
        ],
        "modifications": [
            "Add a trigram (previous two tags) model and see whether the ambiguous cases improve.",
            "Replace add-k smoothing with a suffix feature for unknown words and compare.",
            "Compute per-tag precision and recall on a held-out sentence.",
            "Constrain Viterbi to forbid impossible transitions (e.g. DET after VERB) and measure the change.",
        ],
        "challenge": (
            "Build a confusion matrix for the tagger on a small held-out set, find the worst tag "
            "pair, and explain whether the fix is more data, better features or a tagset change."
        ),
        "interview": [
            {"q": "Explain HMM POS tagging and Viterbi decoding.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can token accuracy be high while the tagger is bad?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you improve a tagger on code and chat text?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-video": {
        "depth": "full",
        "intro": (
            "In one sentence: video understanding adds time to the image model - you sample frames, "
            "encode them, fuse them, and pay for every frame you keep. This lesson covers sampling, "
            "temporal fusion, the cost arithmetic, a runnable motion-and-tracking demo, a real "
            "debugging case and the follow-ups."
        ),
        "what": (
            "A video model takes a clip - T frames of H x W x C, optionally audio - and predicts "
            "something about the sequence: an action, a track, a caption, a temporal segment, an"
            "embedding for search. The core design questions are how many frames to sample, how to "
            "fuse them (pooling, recurrence, temporal convolution, 3D convolution, attention) and "
            "whether the task is online (every frame arrives) or offline (the whole clip is"
            "available)."
        ),
        "why": (
            "Time carries information a still image cannot: motion, causality, before/after, "
            "gesture, intent. But the cost is linear in frames and quadratic if you attend over"
            "tokens, so every video system is a budget negotiation. Getting sampling wrong is the"
            "most common failure: a short event between two sampled frames is invisible, and no"
            "backbone can recover it. That is why the interviewer asks about sampling before "
            "asking about architectures."
        ),
        "where": [
            "Action recognition in sports and surveillance",
            "Activity monitoring from a camera feed",
            "Video search and recommendation embeddings",
            "Meeting and lecture transcription plus summarisation",
            "Sign language and gesture interfaces",
            "Autonomous driving and robotics perception",
        ],
        "how": [
            "Decode the container and get frames plus timestamps; do not assume a constant frame rate.",
            "Sample deliberately: uniform over the clip for recognition, dense around an event for localisation, adaptive where motion is high.",
            "Preprocess exactly as in training: resize, colour order (OpenCV gives BGR), normalisation, and the same frame indices.",
            "Encode each frame with a 2D backbone, or the whole clip with a 3D / video transformer.",
            "Fuse time: mean or max pooling for a clip label, a temporal convolution or RNN for order, attention for long-range dependencies.",
            "Attach the head: class logits, a temporal boundary regression, a detection tracker, or an embedding for retrieval.",
            "For streaming, keep a ring buffer, run a tracker between detections, and measure latency per frame against the frame rate.",
            "Evaluate with clip accuracy, per-class mAP, temporal IoU / mAP for localisation, and latency; a single accuracy hides class collapse.",
        ],
        "tradeoffs": [
            "Frames vs cost: more frames see more events but grow compute and memory linearly; attention over tokens grows quadratically.",
            "2D backbone + pooling vs 3D convolution: 2D is cheap and reuses image weights but has no motion model at the feature level; 3D learns motion and needs more data.",
            "Early vs late fusion: pooling early is cheap and loses order; a temporal transformer keeps order and costs memory.",
            "Resolution vs frame count: one high-resolution keyframe often beats many blurry ones for small objects.",
            "Optical flow: explicit motion is robust and expensive; learned features may capture it for free.",
            "Online vs offline: streaming must decide with a few frames and low latency; offline can look at the whole clip and is easier and slower.",
        ],
        "architecture": [
            "offline: decode -> sample T frames -> preprocess -> per-frame or 3D encoder -> temporal fusion -> head",
            "streaming: frame queue -> detector -> tracker (motion model + IoU) -> event logic -> alerts",
            "retrieval: clip -> encoder -> pooled embedding -> vector index -> nearest neighbours",
            "evaluation: held-out clips -> clip metrics + temporal metrics + latency",
        ],
        "worked_example": (
            "Eight 10x10 frames with a 3x3 square moving on a static textured background: the motion "
            "energy per frame pair is [75, 65, 0, 130, 75, 60, 0] - zero while the object pauses, "
            "peaks when it jumps. Max pooling over time keeps the jump (130), mean pooling dilutes it "
            "to 57.86. With a budget of four samples, taking the first four captures 3 of the 5 "
            "motion pairs; uniform sampling captures 4. Naive IoU association gives 0.29 for a "
            "one-pixel move - below a 0.3 threshold - so a fast object breaks its track: association "
            "is ['keep','keep','keep','new','keep','lost','lost']."
        ),
        "skeleton": """def frame(position):
    # TODO: draw a 3x3 square on the static background

def diff(a, b):
    # TODO: sum absolute pixel differences

def sampled_indices(count, total, strategy):
    # TODO: first-N vs uniform

def iou(a, b):
    # TODO: intersection over union of two boxes
""",
        "implementation": """H = W = 10
BACKGROUND = [[(r + c) % 5 for c in range(W)] for r in range(H)]


def frame(position):
    pixels = [row[:] for row in BACKGROUND]
    if position is not None:
        r0, c0 = position
        for r in range(r0, r0 + 3):
            for c in range(c0, c0 + 3):
                pixels[r][c] = 9
    return pixels


positions = [(0, 0), (1, 1), (2, 2), (2, 2), (5, 5), (6, 6), None, None]
frames = [frame(p) for p in positions]


def diff(a, b):
    return sum(abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb))


motion = [diff(frames[i], frames[i + 1]) for i in range(len(frames) - 1)]
print("object position per frame:", positions)
print("motion energy per frame pair:", motion)
print("max-pooled motion:", max(motion), "| mean-pooled motion:", round(sum(motion) / len(motion), 2))


def sampled_indices(count, total, strategy):
    if strategy == "first":
        return list(range(count))
    step = total / count
    return [int(i * step) for i in range(count)]


for strategy in ("first", "uniform"):
    picks = sampled_indices(4, len(motion), strategy)
    captured = sum(1 for i in picks if motion[i] > 0)
    print(f"{strategy:8s} samples {picks} -> {captured} of {sum(1 for m in motion if m)} motion pairs")


def box(frame_pixels):
    cells = [(r, c) for r in range(H) for c in range(W) if frame_pixels[r][c] == 9]
    if not cells:
        return None
    rows = [r for r, _ in cells]
    cols = [c for _, c in cells]
    return min(rows), min(cols), max(rows), max(cols)


def iou(a, b):
    if a is None or b is None:
        return 0.0
    top, left = max(a[0], b[0]), max(a[1], b[1])
    bottom, right = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, bottom - top + 1) * max(0, right - left + 1)
    area_a = (a[2] - a[0] + 1) * (a[3] - a[1] + 1)
    area_b = (b[2] - b[0] + 1) * (b[3] - b[1] + 1)
    return inter / (area_a + area_b - inter)


boxes = [box(f) for f in frames]
overlaps = [round(iou(boxes[i], boxes[i + 1]), 2) for i in range(len(boxes) - 1)]
print("track IoU per frame pair:", overlaps)

association = []
for i, overlap in enumerate(overlaps):
    if boxes[i] is None or boxes[i + 1] is None:
        association.append("lost")
    elif overlap >= 0.25:
        association.append("keep")
    else:
        association.append("new")
print("association per frame pair:", association)
print("centroid velocity:", [(positions[i + 1][0] - positions[i][0]) if positions[i] and positions[i + 1] else "lost" for i in range(len(positions) - 1)])
print("pixels per frame here:", H * W, "| one 224x224 RGB frame:", 224 * 224 * 3)""",
        "line_notes": [
            "The background is static texture: differencing cancels it, so any energy left is the object or a global change.",
            "frame() only draws the object - the rest of the pipeline never needs to know what the object looks like.",
            "diff() sums absolute pixel differences over the whole frame - a cheap motion proxy that needs no model.",
            "The motion list is indexed by frame pair, not frame: motion[i] is between frames i and i+1, which is where off-by-one sampling bugs live.",
            "sampled_indices() is the whole sampling argument in five lines: first-N is biased to the start of the clip, uniform spreads the same budget.",
            "iou() is the association score: 0.29 for a one-pixel move of a 3x3 box, so the threshold decides whether a slow object keeps its identity.",
        ],
        "expected_output": """object position per frame: [(0, 0), (1, 1), (2, 2), (2, 2), (5, 5), (6, 6), None, None]
motion energy per frame pair: [75, 65, 0, 130, 75, 60, 0]
max-pooled motion: 130 | mean-pooled motion: 57.86
first    samples [0, 1, 2, 3] -> 3 of 5 motion pairs
uniform  samples [0, 1, 3, 5] -> 4 of 5 motion pairs
track IoU per frame pair: [0.29, 0.29, 1.0, 0.0, 0.29, 0.0, 0.0]
association per frame pair: ['keep', 'keep', 'keep', 'new', 'keep', 'lost', 'lost']
centroid velocity: [1, 1, 0, 3, 1, 'lost', 'lost']
pixels per frame here: 100 | one 224x224 RGB frame: 150528""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An action classifier gets 91% on validation clips and predicts the same class for "
            "every clip in the app. The model is not broken - the input pipeline is. Diagnose in "
            "order: (1) print the sampled frame indices for a few clips; if every clip is sampled "
            "from its first N frames and the interesting action is later, the model never sees it; "
            "(2) feed a single frame and a shuffled sequence - if accuracy stays at 91%, the model "
            "is using static scene cues, not motion, and the validation set must have leaked the "
            "background-label correlation; (3) compare one app frame tensor with one training "
            "frame: channel order (OpenCV BGR vs RGB), normalisation, resize and colour space are "
            "the usual mismatches; (4) check per-class confusion - one dominant class means the "
            "sampling or the labels collapsed. Fixes: uniform sampling over the clip, identical "
            "preprocessing, temporal augmentation with frame shuffling to force motion use, and a "
            "per-class evaluation. The lesson: 91% means nothing until you know what the model "
            "looked at."
        ),
        "followups": [
            {
                "q": "How do you sample frames, and why?",
                "a": "For clip recognition, uniform sampling over the clip with a fixed budget (8, 16 or 32 frames) - it covers the whole temporal extent with the same cost per clip. For temporal localisation, dense sampling around candidate segments. For streaming, every frame up to a latency budget, with adaptive sampling when motion is high. The rule is to match the sampling to where the label lives: a short event needs dense samples, a global action needs coverage, and first-N is almost always wrong.",
            },
            {
                "q": "2D backbone plus temporal pooling, 3D convolution or a temporal transformer?",
                "a": "2D + pooling is the cheapest and reuses image weights; it captures appearance but only weak motion, because pooling discards order. 3D convolution learns motion at the feature level and is stronger but needs more data and compute. A temporal transformer over per-frame tokens models long-range order and scales well with pretraining, at quadratic cost in frames. Start with 2D + pooling as a baseline, add temporal structure only if the metric says motion matters.",
            },
            {
                "q": "How do you handle variable-length clips?",
                "a": "Sample a fixed number of frames regardless of length (uniform in time), or use a temporal encoder that accepts variable lengths with masking, and pool with a mask so padding does not vote. Fixed-budget sampling keeps batches rectangular and cost predictable; the mask is the detail people forget - a mean over padded frames silently changes the embedding with clip length.",
            },
            {
                "q": "What changes for real-time video?",
                "a": "The design flips from clip-based to streaming: a ring buffer, a detector on key frames, a tracker between detections, and a latency budget per frame. You cannot uniformly sample the future. You trade accuracy for latency: smaller resolution, fewer frames, detection every N frames with tracking in between. Measure end-to-end latency and dropped frames, not just model accuracy.",
            },
            {
                "q": "How do you evaluate a video model beyond clip accuracy?",
                "a": "Per-class accuracy and mAP (class collapse hides in the average), temporal IoU and temporal mAP for localisation, tracking metrics (MOTA, IDF1) for identity, and latency plus throughput for deployment. Also slice by clip length, resolution and motion level - a model that only works on short, static clips can look excellent on the aggregate. For retrieval, recall@k over held-out clips.",
            },
        ],
        "spoken_answer": (
            "Video understanding is image understanding plus time. A clip is T frames, and every "
            "design decision is a budget question: how many frames do I sample, how do I encode "
            "them, how do I fuse them. Uniform sampling over the clip is the default for "
            "recognition; dense sampling around an event for localisation; every frame with a "
            "tracker for streaming. Fusion ranges from mean or max pooling - cheap, no motion - "
            "through temporal convolution and 3D convolution to a temporal transformer. The cost "
            "grows linearly with frames and quadratically if you attend over tokens. The two "
            "failure modes I watch for are sampling bugs, where a short event falls between "
            "samples, and static-cue shortcuts, where the model gets 91% without ever using "
            "motion. I evaluate per class, with temporal metrics, and I measure latency, not just "
            "accuracy. In a real-time system the tracker does the work between detections."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's cv-video snippet computes motion energy as the sum of absolute frame differences. What can that miss?",
                "a": "Motion energy detects change, not meaning. A moving camera makes every pixel change; two objects swapping places produce change without net motion; a short event contributes one spike that mean pooling then dilutes (130 vs 57.86 in the lesson). It also says nothing about what moved - you need a detector or a learned feature for that. It is a good cheap trigger for 'something happened here', which is exactly how it should be used: as a first pass, not a classifier.",
            },
            {
                "q": "app/coach/models.py stores InterviewSession.transcript as JSON, and app/coach/interviewer.py appends prompt, score and evaluator rows to it. Why is that a text transcript rather than video?",
                "a": "Because the feedback the coach produces is text: it scores answers, schedules revision and writes a summary. Storing video would multiply storage, need object storage and a retention policy, and require a vision model to use it - for no gain to the current product. The transcript is the smallest representation that supports the downstream task. If video answers were added, you would store frames separately and keep the transcript as the index.",
            },
            {
                "q": "app/coach/coverage.py lists 'Video understanding' under Multimodal AI. What does the app actually implement today?",
                "a": "The coverage list is a curriculum map, not a claim of a video pipeline: the coach's interview path is text (transcript JSON), and there is no frame decoder, sampler or video encoder in app/. The honest answer in an interview is to separate 'I have studied video architectures and sampling' from 'I have shipped a video model' - and this repo is the former. Building it would start with ingest, sampling and a per-frame encoder before any temporal model.",
            },
            {
                "q": "app/coach/content/deep_part_v.py, key cv-detection, covers IoU matching for detectors. What does a tracker add on top of per-frame detection?",
                "a": "Association across time: which detection at frame t+1 is the same object as at frame t. IoU matching is the simplest association, and the demo shows its weakness - a one-pixel move of a 3x3 box gives IoU 0.29, so a threshold near 0.3 fragments a slowly moving object, while a fast object breaks it completely. A motion model (predict the next box), a learned appearance embedding or a Hungarian assignment over both is what makes tracking robust. Detection answers 'what is here', tracking answers 'where did it go'.",
            },
            {
                "q": "app/coach/content/deep_part_n.py, key cv-convolution, discusses the receptive field. Why is the receptive field the bridge between image and video models?",
                "a": "Because a video model's temporal receptive field plays exactly the role its spatial one plays: a 3x3x3 convolution sees one frame of context, a stack of them sees several, and a temporal transformer sees the whole clip. The arithmetic is the same - r = r + (k - 1) * jump - with time as the third axis. If the temporal receptive field is shorter than the event, the model cannot see it regardless of how many parameters you add; that is why clip length and kernel choices matter more than depth for many video tasks.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make the object pause for three frames instead of one and "
            "see how the motion profile changes. Finally raise the association threshold to 0.3 and "
            "explain why a one-pixel move now breaks the track."
        ),
        "common_errors": [
            "Assuming video is just a batch of independent images",
            "Sampling the first N frames instead of the whole clip",
            "Using OpenCV's BGR frames where RGB was expected",
            "Mean-pooling over padded or empty frames",
            "Reporting clip accuracy with one dominant class",
        ],
        "modifications": [
            "Add a moving camera (shift the background each frame) and watch motion energy become useless.",
            "Replace mean pooling with attention pooling and explain what it learns.",
            "Add a second object and see IoU association fail on crossings.",
            "Compute motion energy on downsampled frames and compare the cost and the profile.",
        ],
        "challenge": (
            "Build a tracker with a constant-velocity motion model: predict the next box, match by "
            "IoU, and show that it survives the jump that breaks naive association."
        ),
        "interview": [
            {"q": "How would you design a real-time video monitoring pipeline?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is video not just a batch of images?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your video model scores 91% on validation but fails in production - what do you check?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "rl-dqn": {
        "depth": "full",
        "intro": (
            "In one sentence: a Deep Q-network replaces the Q-table with a neural network and adds "
            "two stabilisers - experience replay and a target network - to keep that approximation "
            "from chasing its own tail. This lesson covers the mechanism, the deadly triad, a "
            "runnable corridor agent with manual backprop, a real debugging case and the follow-ups."
        ),
        "what": (
            "DQN is Q-learning with a function approximator: instead of a table Q(s, a), a network "
            "maps a state (or state-action pair) to action values. Two extra ingredients make it"
            "train: a replay buffer that stores transitions and samples them randomly, and a target "
            "network - a frozen copy of Q - used to compute the bootstrap target, synced every C "
            "steps. The loss is the squared (or Huber) TD error on the taken action."
        ),
        "why": (
            "Tables are impossible once states are images, continuous, or simply many. "
            "Generalisation lets one update improve many similar states. But the combination of "
            "function approximation, bootstrapping and off-policy data - the deadly triad - has no "
            "convergence guarantee and can diverge spectacularly. Replay and the target network are "
            "the engineering answer: replay breaks the correlation between consecutive samples, "
            "and the target stops the network from regressing toward its own moving output. Every "
            "modern variant (double, dueling, PER, distributional) builds on that frame."
        ),
        "where": [
            "Atari and board-game agents",
            "Robot control with discrete actions",
            "Recommendation and ad allocation as bandits",
            "Resource scheduling and inventory decisions",
            "Bidding and pricing simulations",
            "Offline RL from logged decisions",
        ],
        "how": [
            "Model the problem as an MDP: states, actions, transition, reward, discount gamma.",
            "Act epsilon-greedily: explore randomly with probability epsilon, otherwise take the argmax of the online Q.",
            "Store every transition (s, a, r, s', done) in a replay buffer, dropping the oldest when full.",
            "Sample a random minibatch - random is the point: it breaks temporal correlation.",
            "Compute the target y = r if done else r + gamma * max over a' of Q_target(s', a'). The terminal mask is not optional.",
            "Regress Q_online(s, a) toward y with MSE or Huber loss and one gradient step.",
            "Every C steps, copy the online weights into the target network. Between syncs the target is a fixed objective.",
            "Decay epsilon, monitor return and TD error, and evaluate the greedy policy - then consider double DQN for max bias, dueling for value/advantage, PER for sample efficiency.",
        ],
        "tradeoffs": [
            "Replay size: bigger breaks correlation better and remembers more, but costs memory and can hold stale policy data.",
            "Target sync frequency: slow targets are stable but stale; fast targets track the policy but reintroduce the moving-objective instability.",
            "Learning rate and reward scale: too high diverges, too low learns slowly; reward clipping changes the optimal policy unless you are careful.",
            "Epsilon schedule: fast decay exploits early and can lock into a bad policy; slow decay wastes samples exploring.",
            "Network capacity: more generalises better and overfits the replay buffer faster; smaller is more stable on tiny tasks.",
            "DQN vs policy gradients: DQN is off-policy and sample-efficient but discrete-action only and biased by the max; PPO handles continuous and stochastic policies but needs on-policy data.",
        ],
        "architecture": [
            "environment -> (s, r, done, s') -> agent",
            "agent -> replay buffer -> random minibatch sampler",
            "online network Q(s, a) -> TD loss <- target network Q'(s, a)",
            "loss -> optimizer -> online weights; every C steps -> copy to target",
            "policy: argmax Q; behaviour: epsilon-greedy over it",
        ],
        "worked_example": (
            "The corridor has 5 states, 2 actions, reward 1 at the goal and gamma 0.9. Before "
            "training, greedy play never reaches the goal in 20 steps. After 600 transitions, "
            "Q(s0) is [-0.091, -0.049] before and [0.083, 0.696] after: the right action is now "
            "worth more, and greedy play reaches the goal in 4 steps - optimal. The loss falls from "
            "0.0723 to 0.002. Just before the first target sync, the online and target Q differ by "
            "0.4373; after the last sync they are identical by construction. 113 episodes reached "
            "the goal during training."
        ),
        "skeleton": """def forward(params, state):
    # TODO: one-hot state -> hidden tanh -> two Q values

def train_step(params, batch, target):
    # TODO: y = r if done else r + gamma * max Q_target(s2)
    # TODO: MSE on Q(s, a), manual gradients

def copy_params(params):
    # TODO: deep copy for the target network

# TODO: epsilon-greedy loop, replay buffer, sync every 20 steps
""",
        "implementation": """import math
import random

rng = random.Random(0)
GOAL, N_STATES, GAMMA = 4, 5, 0.9
ACTIONS = (-1, 1)


def env(state, action):
    nxt = min(GOAL, max(0, state + action))
    return nxt, (1.0 if nxt == GOAL else 0.0), nxt == GOAL


def init_params(hidden=8):
    return {
        "W1": [[rng.uniform(-0.5, 0.5) for _ in range(N_STATES)] for _ in range(hidden)],
        "b1": [0.0] * hidden,
        "W2": [[rng.uniform(-0.5, 0.5) for _ in range(hidden)] for _ in range(len(ACTIONS))],
        "b2": [0.0] * len(ACTIONS),
    }


def forward(params, state):
    x = [1.0 if i == state else 0.0 for i in range(N_STATES)]
    hidden = [math.tanh(sum(w * v for w, v in zip(row, x)) + b)
              for row, b in zip(params["W1"], params["b1"])]
    q = [sum(w * h for w, h in zip(row, hidden)) + b
         for row, b in zip(params["W2"], params["b2"])]
    return x, hidden, q


def q_values(params, state):
    return forward(params, state)[2]


def copy_params(params):
    return {k: [row[:] for row in v] if isinstance(v[0], list) else v[:] for k, v in params.items()}


def train_step(params, batch, target, lr=0.1):
    grads = {"W1": [[0.0] * N_STATES for _ in range(len(params["W1"]))],
             "b1": [0.0] * len(params["b1"]),
             "W2": [[0.0] * len(params["W1"]) for _ in range(len(params["W2"]))],
             "b2": [0.0] * len(params["b2"])}
    loss = 0.0
    for s, a, r, s2, done in batch:
        _, hidden, q = forward(params, s)
        # The target comes from the frozen copy, not from the network being updated.
        target_value = r if done else r + GAMMA * max(q_values(target, s2))
        error = q[a] - target_value
        loss += error * error / len(batch)
        dq = [0.0] * len(ACTIONS)
        dq[a] = 2 * error / len(batch)
        for i in range(len(ACTIONS)):
            grads["b2"][i] += dq[i]
            for h in range(len(hidden)):
                grads["W2"][i][h] += dq[i] * hidden[h]
        dh = [sum(dq[i] * params["W2"][i][h] for i in range(len(ACTIONS))) * (1 - hidden[h] ** 2)
              for h in range(len(hidden))]
        for h in range(len(hidden)):
            grads["b1"][h] += dh[h]
            for j in range(N_STATES):
                grads["W1"][h][j] += dh[h] * (1.0 if j == s else 0.0)
    for key in params:
        for i in range(len(params[key])):
            if isinstance(params[key][i], list):
                for j in range(len(params[key][i])):
                    params[key][i][j] -= lr * grads[key][i][j]
            else:
                params[key][i] -= lr * grads[key][i]
    return loss


def greedy_episode(params):
    state, steps = 0, 0
    while steps < 20:
        q = q_values(params, state)
        action = ACTIONS[max(range(len(ACTIONS)), key=lambda i: q[i])]
        state, _, done = env(state, action)
        steps += 1
        if done:
            break
    return steps


def target_gap(params, target):
    return max(abs(a - b) for s in range(N_STATES)
               for a, b in zip(q_values(params, s), q_values(target, s)))


params = init_params()
target_net = copy_params(params)
print("Q(s0) before:", [round(v, 3) for v in q_values(params, 0)])
print("greedy steps before:", greedy_episode(params))

replay, losses, successes, state = [], [], 0, 0
gap_before_sync = None
for step in range(600):
    epsilon = max(0.05, 0.5 - 0.45 * step / 600)
    if rng.random() < epsilon:
        action = rng.choice(ACTIONS)
    else:
        q = q_values(params, state)
        action = ACTIONS[max(range(len(ACTIONS)), key=lambda i: q[i])]
    nxt, reward, done = env(state, action)
    replay.append((state, action, reward, nxt, done))
    if len(replay) > 200:
        replay.pop(0)
    state = 0 if done else nxt
    successes += done
    losses.append(train_step(params, rng.sample(replay, min(16, len(replay))), target_net))
    if step % 20 == 19:
        if gap_before_sync is None:
            gap_before_sync = target_gap(params, target_net)
        target_net = copy_params(params)

print("Q(s0) after:", [round(v, 3) for v in q_values(params, 0)])
print("greedy steps after:", greedy_episode(params))
print("loss first 20:", round(sum(losses[:20]) / 20, 4), "| last 20:", round(sum(losses[-20:]) / 20, 4))
print("max |online - target| before first sync:", round(gap_before_sync, 4))
print("max |online - target| after last sync :", round(target_gap(params, target_net), 4))
print("episodes that reached the goal:", successes)""",
        "line_notes": [
            "The network is deliberately tiny - one tanh hidden layer of 8 units - so every gradient is visible: W1, b1, W2, b2.",
            "target_value uses the target network, not params: that is the only line that distinguishes DQN from naive Q-learning with a net.",
            "The done branch drops the bootstrap term: a terminal state has no future value, and bootstrapping through it is the classic divergence bug.",
            "dq is zero for the action not taken - the loss only constrains Q(s, a), not the other actions in that sample.",
            "dh multiplies by (1 - hidden ** 2), the tanh derivative, then flows into W1 and b1.",
            "The update loop is plain SGD over the dictionary of parameters; there is no autograd, which is why the shapes must line up by hand.",
            "Every 20 steps the target is replaced by a copy - between syncs it is a fixed objective, which is the whole stabiliser.",
        ],
        "expected_output": """Q(s0) before: [-0.091, -0.049]
greedy steps before: 20
Q(s0) after: [0.083, 0.696]
greedy steps after: 4
loss first 20: 0.0723 | last 20: 0.002
max |online - target| before first sync: 0.4373
max |online - target| after last sync : 0.0
episodes that reached the goal: 113""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The agent learns for a while and then the return collapses while Q values explode to "
            "huge numbers. The most common cause is bootstrapping through terminal states: if the "
            "target is r + gamma * max Q(s') even when done, the network keeps assigning value to "
            "the end of the episode and the error compounds. Diagnose before tuning: print the "
            "fraction of transitions with done=True, the mean and max Q, and the TD target next to "
            "Q for the same batch - if the target is larger than any possible return, the terminal "
            "mask or the reward scale is wrong. Check the target sync count (a target that is "
            "copied every step is no target at all), then the learning rate, then the replay ratio. "
            "Fixes in order: mask terminals, use Huber loss, normalise or clip rewards, lower the "
            "learning rate, slow the sync. Also report the mean over several seeds: on this toy "
            "corridor, 1 in 10 seeds failed to learn a greedy policy even with correct code - a "
            "single seed is not a result."
        ),
        "followups": [
            {
                "q": "Why experience replay?",
                "a": "Two reasons. Consecutive transitions are highly correlated - the same episode, nearby states - so training on them in order violates the i.i.d. assumption of SGD and the network forgets as fast as it learns. Random sampling from a buffer breaks that correlation. Replay also reuses each transition many times, which is sample efficiency. The cost is memory and stale data: the buffer holds transitions from older policies, which is fine off-policy but must be remembered when the policy changes fast.",
            },
            {
                "q": "Why a target network? What if you sync every step?",
                "a": "The TD target contains Q itself: r + gamma max Q(s'). If you regress Q toward a target computed from the same weights you are updating, you are chasing a moving goal - updates can overshoot and oscillate or diverge. The target network freezes that goal for C steps so the regression is toward a fixed objective. Syncing every step removes the stabiliser and reduces to naive semi-gradient Q-learning with a net - which can still work on easy tasks, but is exactly the setting where the deadly triad shows.",
            },
            {
                "q": "What is the deadly triad, and how do modern variants mitigate it?",
                "a": "Function approximation (a network cannot represent every value exactly), bootstrapping (the target depends on the estimate) and off-policy data (the distribution does not match the current policy) - together they can make value iteration diverge. Mitigations: target networks (slow the bootstrap), replay (change the data distribution), double Q-learning (decouple selection from evaluation), Huber loss and reward clipping (bound the error), gradient clipping, and periodic evaluation. None of them removes the triad; they make it survivable.",
            },
            {
                "q": "What does double DQN fix?",
                "a": "The max in the target is taken over noisy estimates, so it is upward-biased - the max of several noisy values exceeds the max of their means. Double DQN selects the best action with the online network but evaluates it with the target network: y = r + gamma Q_target(s', argmax_a' Q_online(s', a')). It reduces overestimation at almost no cost, which is why it is a standard baseline.",
            },
            {
                "q": "When would you pick PPO over DQN?",
                "a": "When actions are continuous, when you need a stochastic policy, or when training stability matters more than sample efficiency. DQN learns off-policy from replay - efficient, but it needs discrete actions and a max over them, and it carries the overestimation bias. PPO is on-policy, needs fresh data, but handles continuous action spaces, clipped trust regions and parallel environments well. In practice: discrete control with expensive simulation, DQN or a variant; continuous control or LLM fine-tuning, PPO or a policy-gradient method.",
            },
        ],
        "spoken_answer": (
            "DQN is Q-learning with a neural network instead of a table, plus two tricks that make "
            "it train. The network maps a state to action values. The agent acts epsilon-greedily "
            "and stores transitions in a replay buffer; training samples random minibatches, which "
            "breaks the correlation between consecutive steps. The TD target r + gamma max Q of the "
            "next state is computed with a target network - a frozen copy synced every C steps - "
            "so the network regresses toward a fixed objective instead of its own moving output. "
            "The terminal flag must be masked: bootstrapping through the end of an episode is the "
            "classic divergence bug. This sits in the deadly triad - function approximation, "
            "bootstrapping, off-policy data - so stability is engineering, not a guarantee. "
            "Variants: double DQN for max bias, dueling for advantage, PER for sampling, "
            "distributional for the full return distribution. In the demo a tiny corridor agent "
            "goes from never reaching the goal to the optimal four steps."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's rl-dqn snippet calls its Q dict a 'network stand-in'. Which DQN ingredients are real and which are faked?",
                "a": "Real: the replay buffer, the target dict, the periodic sync, epsilon-greedy behaviour and the TD update. Faked: the network itself - a dict keyed by (state, action) is a table, so it shows no generalisation across states and none of the approximation instability. It is a good pedagogical choice for the mechanics, but an interviewer will ask what changes when the table becomes a net: shared gradients, target instability and the deadly triad.",
            },
            {
                "q": "app/coach/content/deep_part_v.py, key rl-q-learning, says 'with a neural network it becomes DQN' and lists the deadly triad. What exactly does the network add - good and bad?",
                "a": "Good: generalisation - one update changes Q for many similar states, which is what makes images or continuous states tractable. Bad: the error is no longer local to one table cell, so an update can corrupt the values of many states at once; combined with bootstrapping and off-policy replay, that is the deadly triad. The table is exact and local; the network is approximate and global. Every DQN stabiliser exists to manage that global coupling.",
            },
            {
                "q": "app/coach/content/extended.py's rl-dqn topic traces 'transition stored -> sample batch -> sync every N steps'. Why is the sync a separate step instead of part of the update?",
                "a": "Because its value comes from being separate: the target must stay fixed while the online network regresses toward it. If the copy happened inside every update, the target would move with the weights and you would be back to chasing your own tail. Modelling it as a separate periodic event also makes the frequency a first-class hyperparameter - slow is stable but stale, fast is current but unstable.",
            },
            {
                "q": "app/coach/content/deep_part_ai.py, key rl-mdp, stresses the reward sign and the terminal flag in its debugging case. How do those bugs appear in a DQN specifically?",
                "a": "More explosively than in a table. A wrong reward sign makes the optimal policy avoid the goal, and the network will fit that consistently; a positive step reward makes hovering optimal. A missing terminal mask makes the bootstrap add value at the end of every episode, and with function approximation the error is fed back into all similar states - Q can blow up instead of merely being wrong. The table recovers because only one cell is corrupted; the network spreads it.",
            },
            {
                "q": "app/coach/content/deep_part_an.py, key rl-policy-gradient, motivates policy gradients with continuous actions and stochastic policies. What does that say about DQN's limits?",
                "a": "DQN needs a max over discrete actions and a deterministic greedy policy, so a continuous action space requires an optimiser inside the target (expensive) and a stochastic policy is not represented at all. Policy gradients parameterise the policy directly - continuous by construction, stochastic by construction - and pay with high variance and on-policy data. That is the trade: DQN is efficient with discrete choices, PG is flexible with continuous ones.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set the target sync to every step (sync=1) and compare the "
            "Q values and greedy steps - explain why the target gap is zero every step. Finally "
            "remove the terminal mask (use r + gamma * max Q even when done) and watch the Q values "
            "grow."
        ),
        "common_errors": [
            "Bootstrapping through terminal states",
            "Syncing the target every step (or never)",
            "Training on consecutive transitions without replay",
            "Forgetting to decay epsilon",
            "Reporting one seed as the result",
        ],
        "modifications": [
            "Implement double DQN and compare Q(s0).",
            "Add a Huber loss and see how the loss curve changes.",
            "Use a prioritised replay (TD error as priority) and compare goal visits.",
            "Run five seeds and report the mean and standard deviation of greedy steps.",
        ],
        "challenge": (
            "Run the corridor with and without a target network across ten seeds and report the "
            "distribution of final Q values - the toy may not separate them, and explaining why "
            "is part of the answer."
        ),
        "interview": [
            {"q": "Why replay and a target network? What breaks without each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the deadly triad and how does DQN cope with it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you choose PPO over DQN?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-diffusion-models": {
        "depth": "full",
        "intro": (
            "In one sentence: a diffusion model learns to undo a fixed noising process, and samples "
            "by starting from noise and denoising step by step. This lesson covers the forward "
            "closed form, the training objective, the sampling loop and its cost, a runnable "
            "exact-denoiser demo on a two-mode distribution, a real debugging case and the "
            "follow-ups."
        ),
        "what": (
            "A diffusion model has two processes. Forward: gradually add Gaussian noise to data "
            "over T steps - fixed, no parameters, and closed-form at any t. Reverse: a network "
            "learns to predict the noise (or the clean data, or the score) at each step, and "
            "sampling starts from pure noise and applies the learned reverse steps. DDPM is the"
            "ancestral sampler; DDIM and friends reuse the same network with fewer, deterministic "
            "steps. Latent diffusion runs the whole process in a compressed VAE space instead of "
            "pixels."
        ),
        "why": (
            "Training is a simple regression - no adversarial game, no autoregressive exposure bias - "
            "and it covers modes well, which is why diffusion replaced GANs for image generation. "
            "Conditioning is flexible: class labels, text embeddings, or nothing. The price is "
            "sampling: dozens to thousands of network calls per sample, which is why step "
            "distillation, DDIM and latent diffusion exist. Diffusion is also the clearest example "
            "of a model whose training and inference are completely different loops - a favourite "
            "interview distinction."
        ),
        "where": [
            "Image and video generation",
            "Text-to-image and text-to-audio",
            "Speech synthesis and enhancement",
            "Molecule and protein design",
            "Super-resolution, inpainting and restoration",
            "Diffusion policies in robotics and RL",
        ],
        "how": [
            "Define the forward process: x_t = sqrt(abar_t) x_0 + sqrt(1 - abar_t) eps, where abar_t is the cumulative product of (1 - beta_t).",
            "Note the closed form: any t can be sampled directly, no loop needed. At t=T, abar is near 0 and x_T is essentially N(0, I).",
            "Train: sample x0 from data, t uniformly, eps from N(0, I); form x_t; predict eps with the network; minimise MSE(eps, eps_hat).",
            "Equivalent targets: x0 (predict the clean data), eps (predict the noise), score (the gradient of log density). They are algebraically related - eps = -sqrt(1 - abar) * score - but behave differently numerically.",
            "Sample: start at x_T ~ N(0, I); for t = T..1, predict eps, compute the posterior mean, add the scheduled noise; at t=0 return the mean with no noise.",
            "DDIM: use the same eps prediction but a non-Markovian deterministic update that can skip steps - fewer calls, slightly different samples.",
            "Guidance: classifier-free guidance interpolates the conditional and unconditional predictions, trading diversity for prompt fidelity.",
            "Latent diffusion: encode with a VAE, run diffusion in the latent space, decode at the end - much cheaper per step and sharper at the same step budget.",
        ],
        "tradeoffs": [
            "Sample quality vs steps: more denoising steps are better and slower; distillation and DDIM buy steps back at some quality cost.",
            "Pixel vs latent: pixels avoid a decoder and its artefacts but cost far more per step; latents are cheap and lose fine detail unless the VAE is good.",
            "Predict eps vs x0 vs v: eps is well-scaled across t; x0 is directly interpretable but has a hard time at high noise; v-prediction balances the two.",
            "Guidance scale: higher follows the prompt more closely and reduces diversity, often oversaturating; lower is more varied and less faithful.",
            "Diffusion vs GAN: diffusion trains stably and covers modes but samples slowly; GANs are fast and unstable.",
            "Diffusion vs autoregressive: diffusion has no left-to-right order and can be parallel, but likelihood evaluation is harder and text is less natural.",
            "Training cost vs sampling cost: diffusion spends heavily at inference; a GAN spends at training only.",
        ],
        "architecture": [
            "training: x0 -> add noise at t -> network(x_t, t, condition) -> eps_hat -> MSE vs eps",
            "network: U-Net or transformer with a time embedding (sinusoidal -> MLP) and cross-attention for text conditions",
            "sampling: x_T ~ N(0, I) -> for t = T..1: eps_hat -> posterior mean + noise -> x_0",
            "latent diffusion: VAE encoder -> diffusion in latent space -> VAE decoder",
        ],
        "worked_example": (
            "A two-mode 1D distribution (Gaussians at -1 and +1, sigma 0.3) with 60 linear noise "
            "steps. abar falls from 0.9999 to 0.0087, so the last step is essentially pure noise. "
            "At t=59 the exact denoiser sees x=1.8 and only moves it to 0.182 - the component "
            "weights are [0.416, 0.584], almost a coin flip. At t=5 the same x snaps to 1.580 with "
            "weights [0.0, 1.0]: low noise means confident denoising. At x=0 the weights are exactly "
            "[0.5, 0.5] - the midpoint carries no evidence. Sampling 2,000 values reproduces the "
            "data histogram almost bin for bin, and cutting the denoiser calls from 60 to 5 raises "
            "the fraction of samples trapped in the gap between the modes from 0.01 to 0.102."
        ),
        "skeleton": """def x0_hat(xt, t):
    # TODO: posterior weights over the mixture, then the posterior mean

def eps_hat(xt, t):
    # TODO: (xt - sqrt(abar) * x0_hat) / sqrt(1 - abar)

def ddpm_sample(rng):
    # TODO: start at noise, loop t = T-1..0, no noise at t=0
""",
        "implementation": """import math
import random

rng = random.Random(0)
MUS, SIGMA = (-1.0, 1.0), 0.3
STEPS = 60
BETAS = [1e-4 + (0.15 - 1e-4) * t / (STEPS - 1) for t in range(STEPS)]
ALPHAS = [1 - b for b in BETAS]
ABAR = []
acc = 1.0
for a in ALPHAS:
    acc *= a
    ABAR.append(acc)


def responsibilities(xt, t):
    \"\"\"Posterior weight of each mixture component given the noisy value.\"\"\"
    ab = ABAR[t]
    v = ab * SIGMA ** 2 + (1 - ab)
    logp = [math.log(0.5) - 0.5 * math.log(2 * math.pi * v) - (xt - math.sqrt(ab) * mu) ** 2 / (2 * v)
            for mu in MUS]
    top = max(logp)
    norm = sum(math.exp(l - top) for l in logp)
    return [math.exp(l - top) / norm for l in logp], v


def x0_hat(xt, t):
    ab = ABAR[t]
    weights, v = responsibilities(xt, t)
    means = [(math.sqrt(ab) * SIGMA ** 2 * xt + (1 - ab) * mu) / v for mu in MUS]
    return sum(w * m for w, m in zip(weights, means)), weights


def eps_hat(xt, t):
    return (xt - math.sqrt(ABAR[t]) * x0_hat(xt, t)[0]) / math.sqrt(1 - ABAR[t])


def ddim_sample(steps, rng):
    x = rng.gauss(0, 1)
    for i, t in enumerate(steps):
        ab = ABAR[t]
        x0 = x0_hat(x, t)[0]
        eps = (x - math.sqrt(ab) * x0) / math.sqrt(1 - ab)
        ab_prev = ABAR[steps[i + 1]] if i + 1 < len(steps) else 1.0
        x = math.sqrt(ab_prev) * x0 + math.sqrt(1 - ab_prev) * eps
    return x


def ddpm_sample(rng):
    x = rng.gauss(0, 1)
    for t in reversed(range(STEPS)):
        ab, a, b = ABAR[t], ALPHAS[t], BETAS[t]
        eps = eps_hat(x, t)
        mean = (x - b / math.sqrt(1 - ab) * eps) / math.sqrt(a)
        if t:
            var = b * (1 - ABAR[t - 1]) / (1 - ab)
            x = mean + math.sqrt(var) * rng.gauss(0, 1)
        else:
            x = mean
    return x


def data_sample(rng):
    return rng.choice(MUS) + SIGMA * rng.gauss(0, 1)


def histogram(values):
    edges = (-2.1, -1.4, -0.7, 0.0, 0.7, 1.4, 2.1)
    counts = [0] * (len(edges) - 1)
    for v in values:
        for i in range(len(edges) - 1):
            if edges[i] <= v < edges[i + 1]:
                counts[i] += 1
                break
    return counts


print("abar at t=0,15,30,45,59:", [round(ABAR[t], 4) for t in (0, 15, 30, 45, 59)])
print("SNR abar/(1-abar) at t=30:", round(ABAR[30] / (1 - ABAR[30]), 3))

for xt, t in ((1.8, 59), (1.8, 5), (0.0, 59)):
    estimate, weights = x0_hat(xt, t)
    print(f"denoise x={xt} t={t:2d}: x0_hat={estimate:.3f} weights={[round(w, 3) for w in weights]}")

data = [data_sample(rng) for _ in range(2000)]
ddpm = [ddpm_sample(rng) for _ in range(2000)]
print("data histogram:", histogram(data))
print("DDPM 60-step  :", histogram(ddpm))
print("data mean/std    :", round(sum(data) / len(data), 3), round((sum((v - sum(data) / len(data)) ** 2 for v in data) / len(data)) ** 0.5, 3))
print("sample mean/std  :", round(sum(ddpm) / len(ddpm), 3), round((sum((v - sum(ddpm) / len(ddpm)) ** 2 for v in ddpm) / len(ddpm)) ** 0.5, 3))

gap = lambda values: round(sum(1 for v in values if -0.3 < v < 0.3) / len(values), 3)
print("gap fraction data:", gap(data))
for count in (60, 10, 4):
    stride = STEPS // count
    steps = list(range(STEPS - 1, -1, -stride))
    if steps[-1] != 0:
        steps.append(0)
    samples = [ddim_sample(steps, rng) for _ in range(2000)]
    print(f"DDIM {len(steps):2d} denoiser calls: gap fraction {gap(samples)}")""",
        "line_notes": [
            "BETAS grow linearly; ABAR is their cumulative product of (1 - beta), computed once - it is the only schedule quantity the formulas need.",
            "responsibilities() is the exact posterior over the two modes: the same softmax a classifier would compute, here derived from the Gaussian likelihoods.",
            "x0_hat() is the posterior mean of the clean value - the best possible denoiser for this distribution, which is what a network would have to learn.",
            "eps_hat() converts the x0 prediction to a noise prediction: algebraically equivalent, and the form the usual MSE training target uses.",
            "ddim_sample() never adds noise: it jumps from x_t to the posterior mean at the next chosen abar, which is why it can skip steps.",
            "ddpm_sample() adds the posterior variance at every step except t=0 - the final step must be deterministic or the sample keeps a noise floor.",
            "The histogram bins are fixed so the data and the samples are compared on exactly the same scale, not on an auto-range that hides a shift.",
        ],
        "expected_output": """abar at t=0,15,30,45,59: [0.9999, 0.733, 0.2963, 0.0644, 0.0087]
SNR abar/(1-abar) at t=30: 0.421
denoise x=1.8 t=59: x0_hat=0.182 weights=[0.416, 0.584]
denoise x=1.8 t= 5: x0_hat=1.580 weights=[0.0, 1.0]
denoise x=0.0 t=59: x0_hat=0.000 weights=[0.5, 0.5]
data histogram: [87, 748, 152, 168, 746, 99]
DDPM 60-step  : [56, 768, 167, 147, 794, 68]
data mean/std    : 0.01 1.04
sample mean/std  : 0.015 1.023
gap fraction data: 0.012
DDIM 60 denoiser calls: gap fraction 0.01
DDIM 11 denoiser calls: gap fraction 0.026
DDIM  5 denoiser calls: gap fraction 0.102""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Samples come out as grey mush, or every sample is the same mode. Do not start by "
            "adding layers. First check the index arithmetic: the sampler must use abar[t] for the "
            "current step and abar[t-1] (not t) for the variance of the previous one; an off-by-one "
            "leaves residual noise or removes too much. Second, check that the training target and "
            "the sampler agree - a model trained to predict eps but sampled as if it predicted x0 "
            "will look exactly like mush. Third, check the final step: adding noise at t=0 leaves a "
            "noise floor (the mentor snippet in the repo does this - the loop is not guarded). "
            "Fourth, isolate the scheduler from the network: run the sampler with the exact "
            "denoiser for a known distribution, as this lesson does; if that works, the scheduler "
            "is fine and the network or its conditioning is the problem. Fifth, check guidance: "
            "scale 0 ignores the prompt, a very high scale collapses diversity. Fix in that order "
            "and re-run the same histogram after each change."
        ),
        "followups": [
            {
                "q": "Why predict epsilon instead of x0?",
                "a": "Because the target is well-scaled at every noise level: eps is always unit Gaussian, while x0 ranges over the data distribution and is almost impossible to predict when x_t is nearly pure noise. Predicting eps also gives the score directly - eps = -sqrt(1 - abar) * score(x_t) - which is what the sampler needs. x0 prediction is more interpretable and v-prediction balances the two; the choice changes optimisation behaviour, not the model class.",
            },
            {
                "q": "DDPM vs DDIM - what changes and what stays?",
                "a": "The network and its training objective stay exactly the same. DDPM defines a Markov reverse chain and samples every step with added noise; DDIM derives a non-Markovian update with the same marginals that is deterministic at eta=0 and can skip steps. You can train once and sample either way. Fewer DDIM steps trade quality for speed - in the demo, 5 calls put 10% of samples in the gap versus 1% for 60.",
            },
            {
                "q": "What is classifier-free guidance, and what does the scale trade off?",
                "a": "Train one conditional and unconditional model (drop the condition randomly), then at sampling use eps = eps_uncond + w * (eps_cond - eps_uncond). Higher w follows the prompt more strongly and reduces diversity, often oversaturating; lower w is more varied and less faithful. It trades sample diversity for condition fidelity, and it doubles the network calls per step unless you batch the two predictions.",
            },
            {
                "q": "Why is diffusion sampling slow, and what are the main speedups?",
                "a": "Because generation runs the network many times - one call per step per sample - while a GAN runs once. Speedups: better solvers and fewer steps (DDIM, DPM-Solver), distillation into one or a few steps (progressive distillation, consistency models), latent diffusion (cheaper per call at the same quality), caching and parallel sampling. The training loop is not the bottleneck; inference is.",
            },
            {
                "q": "What does the network actually learn?",
                "a": "The score of the noisy data distribution - the gradient of the log density at each noise level - up to a known factor. Predicting eps is one parameterisation of it, x0 another. That is why diffusion connects to score matching and Langevin dynamics, and why the same network can be used for inpainting or editing: the score tells you which direction increases the likelihood of clean data.",
            },
        ],
        "spoken_answer": (
            "A diffusion model learns to reverse a fixed noising process. Forward, I add Gaussian "
            "noise over T steps; the closed form lets me jump to any t directly, with abar the "
            "cumulative signal. A network is trained on a simple regression: sample a clean value, "
            "a time and noise, form the noisy value, and predict the noise - or equivalently the "
            "clean value or the score. Sampling starts from pure noise and iterates the reverse "
            "steps; DDPM adds noise at each step, DDIM does not and can skip. The two big costs are "
            "sampling time and the choice of latent vs pixel space. Conditioning is flexible - "
            "classifier-free guidance interpolates conditional and unconditional predictions and "
            "trades diversity for fidelity. Training and inference are completely different loops, "
            "and the classic bugs live in the indexing between them. In the demo, an exact "
            "denoiser for a two-mode distribution reproduces the histogram, and fewer steps "
            "visibly raise the fraction trapped between the modes."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-diffusion-models snippet uses eps_pred = sqrt(1 - abar) * sample as the 'ideal denoiser for N(0,1) data'. Where does that formula come from?",
                "a": "For x0 ~ N(0, 1), the posterior mean of x0 given x_t is sqrt(abar) x_t, so eps = (x_t - sqrt(abar) * x0_hat) / sqrt(1 - abar) = sqrt(1 - abar) x_t. It is the exact Bayes denoiser for that distribution - what a network would learn from data. The lesson generalises it to a two-mode mixture, where the posterior weights make the same point with an ambiguous case.",
            },
            {
                "q": "The same snippet's reverse loop adds sqrt(beta) noise at every step, including t=0. What is the consequence?",
                "a": "The final sample keeps a noise floor of sqrt(beta_0) - small here (about 0.03) but wrong in principle: the last step should return the posterior mean, since there is no remaining noise to inject. It barely changes the mean/std comparison the snippet prints, which is exactly why such bugs survive: the aggregate looks fine while individual samples are noisy. The lesson's ddpm_sample guards the final step with `if t:`.",
            },
            {
                "q": "app/coach/content/deep_part_n.py, key mm-clip, lists 'guiding diffusion models as a conditioning encoder'. Why does a CLIP text embedding work as a diffusion condition?",
                "a": "Because CLIP's contrastive training puts captions and images in one aligned space, so the text embedding already points toward the visual region it describes. Diffusion conditions on it through cross-attention: the U-Net queries the text tokens at every spatial position. It is not a guarantee of faithfulness - CLIP similarity is coarse - which is why guidance scale and evaluation matter. A weaker encoder would still condition, just less precisely.",
            },
            {
                "q": "app/coach/content/deep_part_g.py, key dl-backprop, lists diffusion models among the networks backprop trains. Why does training not backpropagate through the whole sampling chain?",
                "a": "Because training samples one random t and does one denoising step - a single forward and backward - while sampling runs the whole chain. The chain is not differentiated in standard training: the target for step t is defined by the forward closed form, not by the sampler. That is what makes training parallel and cheap while sampling stays sequential and expensive. Differentiating through the chain appears only in specialised work like gradient-based guidance or diffusion policies.",
            },
            {
                "q": "app/coach/content/deep_part_n.py, key cv-convolution, names diffusion U-Nets as a consumer of conv feature extractors. What does the U-Net add over a plain CNN for denoising?",
                "a": "Downsampling for context and upsampling for resolution, with skip connections between matching levels - so a pixel can be denoised using both local detail and global structure. The time embedding is injected into every block, and conditioning enters by cross-attention. The convolution prior (locality, weight sharing) is the same one cv-convolution teaches; diffusion adds the time and noise-level dimensions on top.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set SIGMA to 0.05 (nearly two points) and rerun the "
            "histogram - explain why the gap fraction falls. Finally change the schedule to 10 steps "
            "and compare DDPM with DDIM at the same call budget."
        ),
        "common_errors": [
            "Treating sampling as a single forward pass",
            "Mixing abar[t] and abar[t-1] in the reverse step",
            "Training on x0 but sampling as if the output were eps",
            "Adding noise at the final step",
            "Blaming the network when the schedule indexing is wrong",
        ],
        "modifications": [
            "Switch to a cosine beta schedule and compare the abar curve.",
            "Train the mixture denoiser with a wrong sigma and show the samples drift.",
            "Add classifier-free guidance with a 'condition' on the mode and compare gap fractions at scale 1 and 3.",
            "Implement DDIM with eta=1 and show it reduces to DDPM at full steps.",
        ],
        "challenge": (
            "Replace the exact denoiser with a one-parameter learned model (predict mu from xt and "
            "t with a tiny MLP) and show the histogram degrading - then explain which part of the "
            "target it failed to learn."
        ),
        "interview": [
            {"q": "Explain the forward and reverse processes of a diffusion model.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can diffusion sample with fewer steps (DDIM), and what is the trade-off?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does classifier-free guidance do to diversity?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
