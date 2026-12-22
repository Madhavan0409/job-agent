"""Deep-topic blueprints, batch AN: machine learning, deep learning, NLP,
computer vision, multimodal and reinforcement learning.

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
    "ml-ensembles": {
        "depth": "full",
        "intro": (
            "In one sentence: an ensemble helps only when its members make different errors - "
            "bagging averages unstable models to cut variance, boosting adds models that correct "
            "the current residuals to cut bias, and stacking learns how to combine them without "
            "leaking the target. This lesson covers the mechanism, the variance arithmetic, "
            "working bagging and AdaBoost code, a stacking-leakage debugging case and the follow-ups."
        ),
        "what": (
            "An ensemble is a set of models whose predictions are combined into one. Bagging "
            "(bootstrap aggregating) fits the same learner on many bootstrap samples and averages "
            "or votes; a random forest adds feature randomness at each split. Boosting fits "
            "learners sequentially, each one on the errors or reweighted rows that the current sum "
            "gets wrong; gradient boosting fits each new tree to the negative gradient of the loss. "
            "Stacking fits a meta-model on the base models' predictions. What separates a real "
            "ensemble from a pile of models is diversity: the members must fail differently."
        ),
        "why": (
            "Because error has two parts that need opposite medicine. Averaging m models with "
            "individual variance s2 and pairwise correlation rho leaves roughly "
            "s2 * (1 + (m - 1) * rho) / m: more members help, but correlation sets the floor. "
            "Boosting attacks bias instead: a stump cannot represent an alternating pattern, but a "
            "weighted sum of stumps can. Knowing which part dominates - from a learning curve, not "
            "a hunch - decides whether to add bags or rounds. It also decides whether the ensemble "
            "is worth its cost: m models cost m predictions, and 300 boosted trees cannot be "
            "explained like a coefficient."
        ),
        "where": [
            "A tabular conversion or churn model where gradient boosting is still the strong default",
            "Fraud or anomaly detection with a rare positive class",
            "Blending an interpretable linear model with trees for stability",
            "A competition leaderboard where the last point comes from stacking",
            "Monitoring systems where several detectors vote on one alert",
            "A scoring pipeline that combines several weak signals into one decision",
        ],
        "how": [
            "Fit one strong baseline first and record its validation score; an ensemble is only justified against that number.",
            "Diagnose bias or variance from the train/validation pair before choosing a family.",
            "For variance, bag: bootstrap rows, fit the learner, average votes or probabilities. Add feature randomness if the members correlate.",
            "For bias, boost: fit a weak learner, compute its weighted error, upweight mistakes, and add the model with weight alpha.",
            "Keep members diverse - different families, feature views or seeds - because identical models average to themselves.",
            "For stacking, generate out-of-fold predictions per base model, fit the meta-model only on those, then refit the bases on all training data.",
            "Compare the ensemble with the best single member on the same split; keep it only if the gain is stable across folds.",
            "In production, version the members and monitor them separately: an ensemble can drift one member at a time.",
        ],
        "tradeoffs": [
            "Accuracy vs interpretability: the ensemble gains accuracy and loses the explanation a stakeholder can audit.",
            "Bagging vs boosting: bagging is parallel, noise-robust and mostly variance-reducing; boosting is sequential, more accurate and easier to overfit on noisy labels.",
            "Member strength vs diversity: a decorrelated weak model can add more than a clone of the strongest one.",
            "Stacking gain vs leakage risk: the meta-level is powerful exactly when its inputs are honest out-of-fold predictions.",
            "Inference cost: m members mean m times the latency and memory unless you distil into one model.",
            "Maintenance: more components to retrain, version and monitor; a silent member is a silent failure.",
        ],
        "architecture": [
            "level 0: base learners, each fitted on its own sample or feature view",
            "aggregation: average or vote (bagging), weighted sum with alpha (boosting), meta-model (stacking)",
            "level 1: a meta-learner trained on out-of-fold level-0 predictions, never on in-sample ones",
            "validation: a held-out set judges the whole ensemble; folds judge its stability",
            "serving: one pipeline fans out to the members and aggregates deterministically",
        ],
        "worked_example": (
            "Five trees with variance 0.04 and pairwise correlation 0.5 average to "
            "0.04 * (1 + 4*0.5) / 5 = 0.024: a 40% reduction, not the 80% that a naive 1/m "
            "suggests. With rho = 0 the same five give 0.008. That is why random forests inject "
            "feature randomness: it lowers rho, the term the average cannot remove. In the "
            "runnable demo, 25 bootstrap stumps produce 6 distinct thresholds: a single stump "
            "scores 0.6, the bagged vote 0.9, and 10 boosted stumps 1.0. Bagging helped because "
            "the threshold was unstable; boosting helped because the remaining error was bias."
        ),
        "skeleton": """X = list(range(10))
y = [0, 0, 1, 1, 0, 0, 1, 1, 0, 0]

def stump(xs, ys, weights):
    # TODO: best threshold and polarity by weighted error

def bag(X, y, rounds):
    # TODO: bootstrap rows, fit a stump, collect the models

def boost(X, y, rounds):
    # TODO: reweight mistakes, track alphas

# TODO: print single-stump, bagged and boosted accuracy
""",
        "implementation": """import math
import random

X = list(range(10))
y = [0, 0, 1, 1, 0, 0, 1, 1, 0, 0]


def stump(xs, ys, weights):
    best = None
    for threshold in sorted(set(xs)):
        for left, right in ((0, 1), (1, 0)):
            error = sum(
                w for x, label, w in zip(xs, ys, weights)
                if (left if x <= threshold else right) != label
            )
            if best is None or error < best[0]:
                best = (error, threshold, left, right)
    return best[1:]


def predict(model, x):
    threshold, left, right = model
    return left if x <= threshold else right


def accuracy(predictor):
    return sum(predictor(x) == label for x, label in zip(X, y)) / len(X)


single = stump(X, y, [1.0] * len(X))
print("single stump:", single, "accuracy:", round(accuracy(lambda x: predict(single, x)), 2))

rng = random.Random(0)
bags = []
for _ in range(25):
    sample = [rng.randrange(len(X)) for _ in range(len(X))]
    bags.append(stump([X[i] for i in sample], [y[i] for i in sample], [1.0] * len(sample)))


def bagged(x):
    votes = [predict(model, x) for model in bags]
    return 1 if votes.count(1) > votes.count(0) else 0


print("distinct stumps in 25 bags:", len(set(bags)))
print("bagged accuracy:", round(accuracy(bagged), 2))

weights = [1.0 / len(X)] * len(X)
stumps, alphas = [], []
for _ in range(10):
    model = stump(X, y, weights)
    wrong = [predict(model, x) != label for x, label in zip(X, y)]
    error = sum(w for w, is_wrong in zip(weights, wrong) if is_wrong)
    error = min(max(error, 1e-9), 1 - 1e-9)
    alpha = 0.5 * math.log((1 - error) / error)
    for i, is_wrong in enumerate(wrong):
        weights[i] *= math.exp(alpha) if is_wrong else math.exp(-alpha)
    total = sum(weights)
    weights = [w / total for w in weights]
    stumps.append(model)
    alphas.append(alpha)


def boosted(x):
    score = sum(
        alpha * (1 if predict(model, x) == 1 else -1)
        for model, alpha in zip(stumps, alphas)
    )
    return 1 if score >= 0 else 0


print("boosted accuracy:", round(accuracy(boosted), 2))""",
        "line_notes": [
            "A stump is deliberately the weakest useful learner: one threshold. A strong base learner would hide whether the ensemble is doing anything.",
            "Ties break by the first threshold in sorted order and by polarity (0, 1) before (1, 0), so the output is deterministic - which the expected output depends on.",
            "Bagging samples rows with replacement; each member sees a different multiset, which is where the 6 distinct thresholds come from.",
            "The vote is a majority, not an average, because the label is categorical; for probabilities you would average instead.",
            "AdaBoost's alpha grows as the stump error falls: a stump at chance gets alpha near 0 and is effectively ignored.",
            "Mistakes are upweighted by exp(alpha), correct rows downweighted by exp(-alpha), then renormalised so the weights stay a distribution.",
            "The boosted score is a weighted vote in {-1, +1} space; only its sign decides the class.",
        ],
        "expected_output": """single stump: (1, 0, 1) accuracy: 0.6
distinct stumps in 25 bags: 6
bagged accuracy: 0.9
boosted accuracy: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A stacker's cross-validation score is 0.91 but its test score is 0.62. The meta-model "
            "was trained on predictions made by base models on the same rows they were fitted on: "
            "each base has memorised those rows, so its in-sample predictions are too good, and the "
            "meta-learner learned to trust the most overfit member. Diagnose by comparing each "
            "member's in-sample accuracy with its out-of-fold accuracy - a large gap on one member "
            "is the tell - and check the fold boundaries: if OOF predictions use the same split as "
            "the evaluation, you are still leaking. Fix it with K-fold out-of-fold predictions "
            "(every row predicted by a model that never saw it), refit the bases on all training "
            "data afterwards for serving, and judge the whole stack on a holdout used by neither "
            "level. Never compare the stack's CV score with a single model's in-sample score."
        ),
        "followups": [
            {
                "q": "Bagging and boosting both combine models - what does each reduce?",
                "a": "Bagging reduces variance: each bootstrap member is unstable in the same way, and averaging their partially independent errors shrinks the variance by roughly (1 + (m-1)rho)/m. Boosting reduces bias: each new member is fitted to the errors the current sum still makes, so the ensemble can represent a boundary no single stump could. On noisy labels that same focus on errors fits noise, which is why boosting needs a small learning rate, early stopping and a validation set.",
            },
            {
                "q": "Why does a random forest add feature randomness on top of bagging?",
                "a": "Because correlation is the term bagging cannot remove. If one feature dominates, every bootstrapped tree splits on it first and the trees are highly correlated (rho near 1), so the average barely reduces variance. Restricting each split to a random feature subset lowers rho at the cost of a slightly worse individual tree - a good trade, as the variance formula shows.",
            },
            {
                "q": "How do you choose between bagging and boosting for a new tabular problem?",
                "a": "Start from the error profile: a strong model with low train error and high validation error (variance) favours bagging; high error on both (bias) leaves more headroom for boosting. In practice I fit a single tree, then a random forest, then gradient boosting with early stopping, and keep the simplest model whose gain is stable across folds. Boosting usually wins on accuracy for tabular data; bagging is more forgiving with noisy labels and parallelises trivially.",
            },
            {
                "q": "What is leakage in stacking and how do you prevent it?",
                "a": "Leakage is when the meta-learner sees predictions produced using the target of the same row. Prevent it with out-of-fold predictions: split the training data, predict each fold with a model fitted on the other folds, and only then fit the meta-model. Keep a final holdout untouched by both levels, and refit the base models on the full data for serving.",
            },
            {
                "q": "When does an ensemble fail to help?",
                "a": "When the members are identical (no diversity), when one member dominates so weighting cannot change anything, when the extra capacity just fits noise (boosting without regularisation on noisy labels), or when the gain is smaller than the operational cost of m-times inference and maintenance. Always compare against the best single model on the same split, with a confidence interval when the test set is small.",
            },
        ],
        "spoken_answer": (
            "Ensembles are about diversity and the two error components. Bagging fits many copies "
            "of an unstable learner on bootstrap samples and averages them; it cuts variance, with "
            "the reduction limited by how correlated the members are - the factor is "
            "(1 + (m-1)rho)/m. Boosting fits learners sequentially, each on the mistakes of the "
            "current sum; it cuts bias, and on noisy labels it can fit noise, so I use a small "
            "learning rate, early stopping and a validation set. Stacking trains a meta-model on "
            "out-of-fold predictions; the out-of-fold part is non-negotiable, because in-sample "
            "predictions leak the target and the stack looks great in cross-validation and fails in "
            "production. I always compare against the best single member on the same split and keep "
            "the ensemble only if the gain is stable. On tabular data I expect boosting to win, on "
            "noisy data bagging is safer, and in production I monitor the members separately "
            "because they can drift independently."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py sums six weighted components (skills 0.30, education 0.15, experience 0.15, projects 0.20, location 0.10, opportunity 0.10) and then multiplies by (0.6 + 0.4 * relevance). Is that an ensemble, and what is the multiplier?",
                "a": "It is a weighted linear blend - an ensemble only in the aggregation sense - but the weights are hand-set priors, not fitted parameters, so it is not stacking and has no learned meta-level. The multiplier is a gate: it scales the whole blend by role relevance, which makes the combination non-linear and means a perfect skills score cannot rescue a listing with no relevant role. The cap at 40 when blockers exist is a hard constraint on top, the same principle as a NOT ELIGIBLE verdict outranking a high technical score in ScoreBreakdown.sub_scores.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's ml-ensembles snippet uses a soft VotingClassifier and prints the ensemble next to its members. Why soft voting, and why print the members?",
                "a": "Soft voting averages predicted probabilities, so confidence is preserved: one confident correct member can outweigh two unsure wrong ones, while hard voting throws that away. It needs predict_proba, which is why the snippet uses LogisticRegression and a tree. Printing the members makes the gain over the best member visible - an ensemble that does not beat its members is pure cost.",
            },
            {
                "q": "app/coach/content/machine_learning.py's ml-ensembles topic says diversity is what makes ensembles work. Connect that to the variance formula and to the demo.",
                "a": "Diversity is low rho. With rho = 1 the average has exactly the variance of one member no matter how many you add; with rho = 0 it falls as 1/m. In the demo the 25 bags produced 6 distinct thresholds - real diversity - and the vote improved from 0.6 to 0.9. Average 25 identical stumps and nothing changes.",
            },
            {
                "q": "app/coach/evaluation.py weights five answer dimensions (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10). Is the judge an ensemble, and what would stacking it mean?",
                "a": "It is a weighted vote with fixed weights - an ensemble aggregator without a learned combiner. Stacking it would mean learning those weights, or a meta-model, from answers scored by a human, using out-of-fold judge scores so the meta-model never sees an answer the rubric was tuned on. The fixed weights are transparent and cannot leak, at the price of being arbitrary; the dimensions also correlate, which limits what a learned combiner could gain.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py's pass condition is that every correct answer scores above every wrong, keyword-dump and too-short answer. Why is that margin condition better than average accuracy?",
                "a": "Because it tests the ranking across the whole set, not a mean: a judge can have a high average and still put a fluent wrong answer above a correct one. It is the same reason I compare an ensemble example by example with its best member, not only in aggregate - a mean hides exactly the failures that matter. scripts/run_answer_set.py checks it against the real judge; the fake judge in the unit tests only checks the plumbing.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then sample half the rows without replacement "
            "inside the bagging loop and compare accuracy. Then remove the AdaBoost "
            "renormalisation and explain what the weights become and why alpha misbehaves."
        ),
        "common_errors": [
            "Averaging identical models and expecting a gain.",
            "Stacking with in-sample predictions and calling the CV score honest.",
            "Reporting the ensemble's mean without comparing it to the best member.",
            "Adding trees to fix a bias problem.",
            "Boosting noisy labels with a large learning rate and no early stopping.",
        ],
        "modifications": [
            "Raise the number of bags to 100 and print the distinct-stump count again.",
            "Replace the majority vote with an average of 0/1 predictions and compare.",
            "Print each boosting round's weighted error and alpha.",
            "Stop boosting after 3 rounds and find where accuracy stops improving.",
            "Flip one label (y[4] = 1) and compare bagged and boosted accuracy: which degrades more?",
        ],
        "challenge": (
            "Build a two-level stack: level 0 is a stump and a 3-nearest-neighbour classifier; "
            "level 1 is a meta-learner on out-of-fold predictions. Print in-sample and "
            "out-of-fold meta accuracy side by side and explain the gap."
        ),
        "interview": [
            {"q": "Explain bagging vs boosting and when you would use each.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does a random forest reduce variance?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you avoid leakage when stacking?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-rnn": {
        "depth": "full",
        "intro": (
            "In one sentence: an RNN applies one cell at every time step with the same weights, so "
            "its hidden state is a learned summary of the past - and its weakness is that learning "
            "must send the gradient back through every one of those steps. This lesson covers the "
            "recurrence equations, the Jacobian product behind vanishing and exploding gradients, "
            "runnable BPTT code that measures both, a hidden-state leakage bug and the follow-ups."
        ),
        "what": (
            "A recurrent network keeps a hidden state h_t = tanh(Wx x_t + Wh h_(t-1) + b) and "
            "produces an output from it at each step. The same parameters are reused at every "
            "position, so the parameter count is independent of sequence length. The hidden state "
            "is a fixed-size bottleneck: everything the model knows about the past must fit in it. "
            "Stacking cells and gated variants (LSTM, GRU) changes the cell, not the recurrence."
        ),
        "why": (
            "Sequences are not bags: order changes the answer and lengths vary. Weight sharing "
            "across time gives statistical strength at every position and handles any length. But "
            "the same multiplication by Wh at every step is also the problem: the backward pass is a "
            "product of Jacobians, so long-range credit decays or explodes depending on the "
            "product's magnitude. Understanding that product is what separates 'RNNs forget' from "
            "knowing when they forget and why."
        ),
        "where": [
            "Character- or word-level language modelling and text generation",
            "Time-series forecasting and sensor streams",
            "Speech frame encoders before attention-based models",
            "Streaming inference where a full attention window is too expensive",
            "Small-data sequence tasks where a transformer would overfit",
            "A baseline that a transformer must beat before it is justified",
        ],
        "how": [
            "Pick a cell (vanilla, GRU, LSTM), a hidden size and the sequence length you can afford.",
            "Unroll over time, keeping the states needed for the backward pass.",
            "Compute a loss per step (or a final loss) and sum.",
            "Backpropagate through time: each step accumulates gradients for the shared parameters.",
            "Truncate the graph every k steps for long sequences (TBPTT) and carry the state forward detached.",
            "Clip the global gradient norm before the optimiser step.",
            "Reset the state at sequence boundaries and detach it between batches.",
            "Evaluate per step and on the aggregate metric, and compare with a non-recurrent baseline.",
        ],
        "tradeoffs": [
            "Parallelism vs recurrence: the time dependency serialises computation; transformers trade O(n^2) attention for parallel time.",
            "Memory vs context: full BPTT keeps every state; truncation saves memory but biases the gradient beyond the window.",
            "Hidden size: capacity and cost; too small is an information bottleneck, too large overfits small data.",
            "Vanilla vs gated: gates ease optimisation but add parameters and compute.",
            "Streaming latency: O(1) per step with constant memory, versus a growing KV cache for attention.",
            "Statefulness: carrying state across chunks helps coherence and is exactly how leakage bugs happen.",
        ],
        "architecture": [
            "forward: input -> recurrent stack -> per-step head (or final head) -> loss",
            "backward: per-step loss -> BPTT -> accumulated dWx, dWh, db -> global-norm clip -> optimiser",
            "state: reset at sequence boundaries, carry only inside a chunk of the same sequence",
            "update: h_t = tanh(Wx x_t + Wh h_(t-1) + b); gradient flows through both terms at every step",
            "evaluation: per-step metrics plus the final-state metric the task actually cares about",
        ],
        "worked_example": (
            "A ten-step linear RNN with Wh = 1.5 multiplies the gradient by 1.5 at each backward "
            "step: 1.5^9 is about 38.4, so a gradient of 26.7 at the last step becomes 1028.2 at the "
            "first - the demo prints exactly that. With Wh = 0.5 the factor is 0.5^9, about 0.002, "
            "and 0.2736 becomes 0.00053. With tanh the same Wh = 1.5 does not explode: the state "
            "saturates, tanh'(s) goes to zero, and the earliest gradient is 1.2e-06 - smaller than "
            "the Wh = 0.5 case. The spectral radius that matters is Wh times the activation "
            "derivative, not Wh alone."
        ),
        "skeleton": """xs = [0.5, -0.3, 0.8, 0.1, -0.6, 0.4, 0.9, -0.2, 0.7, 0.3]

def gradient_norms(Wh, squash):
    # TODO: forward pass, keep every state
    # TODO: backward pass: tanh derivative, then multiply by Wh
    # TODO: return |dL/dh_t| for every t
    ...

# TODO: print earliest, latest and max for the four combinations
""",
        "implementation": """import math

xs = [0.5, -0.3, 0.8, 0.1, -0.6, 0.4, 0.9, -0.2, 0.7, 0.3]


def gradient_norms(Wh, squash):
    states = [0.0]
    for x in xs:
        pre = x + Wh * states[-1]
        states.append(math.tanh(pre) if squash else pre)
    grad = states[-1] - 1.0
    norms = []
    for t in range(len(xs), 0, -1):
        if squash:
            grad *= 1 - states[t] ** 2
        norms.append(abs(grad))
        grad *= Wh
    return norms


for label, Wh, squash in [
    ("linear Wh=0.5", 0.5, False),
    ("linear Wh=1.5", 1.5, False),
    ("tanh   Wh=0.5", 0.5, True),
    ("tanh   Wh=1.5", 1.5, True),
]:
    norms = gradient_norms(Wh, squash)
    print(f"{label}: earliest={norms[-1]:.8f} latest={norms[0]:.8f} max={max(norms):.8f}")""",
        "line_notes": [
            "`pre = x + Wh * states[-1]` is the recurrence; the activation is applied after it and only the state is kept.",
            "`squash` switches linear and tanh on identical data, so the comparison isolates the activation.",
            "The backward loop runs from the last step to the first: `grad` is dL/dh_t at the point where it is recorded.",
            "`grad *= 1 - states[t] ** 2` is the tanh derivative; skipping it in the linear case exposes pure Wh^steps growth.",
            "`grad *= Wh` moves the Jacobian one step further back, the same multiplication the forward pass applied.",
            "`norms[0]` is the latest step and `norms[-1]` the earliest, so the print labels them explicitly instead of relying on the index.",
        ],
        "expected_output": """linear Wh=0.5: earliest=0.00053444 latest=0.27363281 max=0.27363281
linear Wh=1.5: earliest=1028.24723625 latest=26.74707031 max=1028.24723625
tanh   Wh=0.5: earliest=0.00004302 latest=0.30501687 max=0.30501687
tanh   Wh=1.5: earliest=0.00000122 latest=0.00683508 max=0.00683508""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Training loss is flat while validation loss looks excellent - suspiciously excellent. "
            "The classic RNN bug is state leakage: h is carried across batches or across unrelated "
            "sequences, so the model partly sees the previous batch. Diagnose by comparing "
            "predictions with batch size 1 against the batched version, by shuffling the validation "
            "set and seeing whether the score changes, and by printing h at the start of each batch "
            "(it should be zeros for a fresh sequence). Fix it by detaching or resetting h at every "
            "sequence boundary, carrying state only within a chunk of the same document, and making "
            "TBPTT boundaries explicit. The opposite classic is no gradient clipping with a large "
            "Wh: the loss jumps to NaN in one step. Print the gradient norm before the update and "
            "clip to a small global norm; if the norm is 10^3 before clipping, the learning rate is "
            "not the first thing to change."
        ),
        "followups": [
            {
                "q": "Why share weights across time instead of learning a separate layer per position?",
                "a": "Because the parameter count becomes independent of length, the model generalises across positions, and the same detector is applied everywhere. It also makes the computation a single cell in a loop - which is precisely why it is sequential.",
            },
            {
                "q": "Why do gradients vanish in a vanilla RNN?",
                "a": "The backward pass is a product of Jacobians Wh * diag(tanh'(s_t)). If the product's largest singular value is below 1, the norm decays exponentially with distance; tanh' <= 1 makes it worse when the state saturates. The demo shows 0.2736 falling to 0.00053 over ten linear steps at Wh = 0.5.",
            },
            {
                "q": "What does truncated BPTT change?",
                "a": "It bounds memory and compute by cutting the graph every k steps and carrying the state forward detached. The gradient is exact inside the window but blind beyond it: a bias, not just noise. Choose k from the dependency length the task needs.",
            },
            {
                "q": "LSTM vs GRU?",
                "a": "LSTM keeps a separate cell state with input, forget and output gates; GRU merges cell and hidden state with reset and update gates. GRU has fewer parameters and often trains faster; LSTM is more expressive in its gating. Both ease vanishing through an additive cell path, and neither removes the sequential bottleneck. Choose by validation, not folklore.",
            },
            {
                "q": "Are RNNs obsolete now that transformers exist?",
                "a": "No. Transformers win on large-scale parallel training and long-range modelling, but a recurrent model is O(1) per step with constant memory at inference, which matters for streaming, edge and very long sequences, and it is a strong baseline on small data. The honest answer is task and resource dependent.",
            },
        ],
        "spoken_answer": (
            "An RNN is one cell reused at every step: h_t equals tanh of Wx x_t plus Wh h_(t-1). "
            "That sharing gives it any-length input and a fixed parameter count, but it serialises "
            "computation and makes the backward pass a long product of Jacobians. If the product's "
            "norm is below 1 the gradient vanishes; above 1 it explodes. In my demo a linear RNN "
            "with Wh 0.5 shrinks the earliest gradient to 5e-4 while Wh 1.5 blows it up to 1028; "
            "with tanh, Wh 1.5 actually decays faster because the state saturates and the derivative "
            "collapses - so the spectral radius is Wh times tanh', not Wh. In practice I truncate "
            "BPTT to bound memory, clip the gradient norm, and reset the hidden state at sequence "
            "boundaries because carrying it across batches is a leakage bug. For long-range "
            "dependencies I reach for attention or gated cells, and I always compare with a "
            "non-recurrent baseline."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-rnn snippet uses Wx=0.8, Wh=0.5 on a sine wave and prints the first six hidden states and the final one. Is Wh = 0.5 automatically the vanishing regime?",
                "a": "Not automatically: the per-step factor is Wh * tanh'(s), and early in the sequence the state is small so tanh' is near 1, giving about 0.5; over 20 steps the far gradient is on the order of 0.5^20, which is tiny. The first six states show the transient and the final state shows only the endpoint, and neither shows the gradient - which is exactly why this lesson measures it explicitly instead of eyeballing states.",
            },
            {
                "q": "The dl-lstm-gru snippet in the same file keeps a cell state c next to h. What does the additive cell path change for gradients?",
                "a": "c = f*c + i*g has derivative f with respect to the previous c, so the gradient can flow across many steps without repeatedly multiplying by tanh'. That is the constant-error-carousel idea. The gates learn when to keep or overwrite; it mitigates vanishing but does not remove the sequential bottleneck.",
            },
            {
                "q": "The dl-attention snippet computes softmax(QK^T / sqrt(d))V. What does attention fix about the RNN's problem?",
                "a": "The path between any two positions becomes O(1) instead of O(distance), and the computation parallelises over time; the cost moves to O(n^2) attention and you must inject position information. It removes the sequential bottleneck, not the need for order.",
            },
            {
                "q": "app/coach/content/extended.py's dl-rnn entry says truncated backpropagation through time bounds memory. What else does truncation bound?",
                "a": "The credit-assignment horizon: dependencies longer than the window get no gradient. Memory is the visible cost; bias is the hidden one.",
            },
            {
                "q": "Why is a sine wave a reasonable input for the teaching snippet instead of text?",
                "a": "It is a smooth 1-D sequence with no tokenizer or dataset, so the state and the gradient are interpretable - you can see the recurrence track the wave. It is a teaching device, not a benchmark, and the same recurrence code would run on tokens after an embedding.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then extend the sequence to 20 steps and compare the earliest "
            "gradients. Then set Wh = 1.0 and explain why the tanh row still decays while the "
            "linear row stays roughly constant."
        ),
        "common_errors": [
            "Carrying the hidden state across unrelated batches and calling it memory.",
            "Assuming a larger recurrent weight means exploding gradients without checking tanh saturation.",
            "Clipping after the optimiser step instead of before.",
            "Judging the model only by its final hidden state.",
            "Comparing an RNN with a transformer at equal parameters but not equal compute or data.",
        ],
        "modifications": [
            "Extend the sequence to 20 steps and re-print the earliest gradients.",
            "Clip the gradient at norm 1.0 and show the clipped values.",
            "Replace tanh with the identity and match the two Wh values.",
            "Compute Wh^9 by hand and compare with the linear rows.",
            "Print the hidden-state magnitude at each step for Wh = 1.5.",
        ],
        "challenge": (
            "Implement a minimal LSTM cell in the same forward/backward style and show that on "
            "this sequence the earliest gradient is larger than the vanilla tanh RNN's. Then say "
            "exactly which part of the cell caused it."
        ),
        "interview": [
            {"q": "Explain an RNN and why gradients vanish or explode.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "LSTM vs GRU vs transformer - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is truncated BPTT and what does it cost?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-ner": {
        "depth": "full",
        "intro": (
            "In one sentence: named entity recognition turns a token sequence into typed spans, "
            "and almost every decision - tag scheme, decoding, metric, ontology - is about "
            "boundaries. This lesson covers BIO, constrained decoding, exact-match span evaluation, "
            "a gazetteer baseline with a boundary-aware metric, a domain-shift debugging case and "
            "the follow-ups."
        ),
        "what": (
            "NER is a sequence-labelling task: each token gets a tag (O, B-TYPE, I-TYPE, or BILOU), "
            "and maximal runs are assembled into spans of an entity type from a defined ontology. "
            "It is usually a pipeline stage: the spans feed redaction, linking, search filters or "
            "structured extraction. The model is only half the system; the tag scheme, ontology and "
            "evaluation are the other half."
        ),
        "why": (
            "Text is unstructured and downstream code needs slots: Amazon as an organisation, not as "
            "a word. Exact boundaries matter because a consumer acts on the string - redacting New "
            "and leaving York is a privacy failure. Entity distributions are long-tailed and "
            "domain-specific, so a model that looks excellent on news can miss every education "
            "entry in a resume. It is also the cleanest place to learn the token-vs-span metric "
            "distinction that applies to all sequence labelling."
        ),
        "where": [
            "Resume parsing: person, company, degree, dates, skills",
            "PII detection and redaction before logging or sending text to a model",
            "Skill extraction from job descriptions",
            "Invoice and document field extraction",
            "Medical notes: conditions, drugs, dosages",
            "Search query tagging and knowledge-graph construction",
        ],
        "how": [
            "Define the ontology and an annotation guideline with positive and negative examples: Python is a skill, fast learner is not.",
            "Tokenize with a tokenizer whose offsets you keep, so model tokens map back to original words.",
            "Build a baseline: regex for structured entities (emails, IDs, dates), a gazetteer for known names.",
            "Train a tagger (CRF, biLSTM, transformer) on BIO-converted spans with class weighting for O.",
            "Decode with constraints: legal BIO transitions, Viterbi when the model emits transition scores.",
            "Post-process: repair orphan I-, merge adjacent same-type spans, drop single-stopword spans.",
            "Evaluate exact-match span precision, recall and F1 per type, and bucket errors into missed, wrong boundary and wrong type.",
            "Iterate on the dominant bucket; recall on a rare type usually needs data, not a threshold.",
        ],
        "tradeoffs": [
            "Gazetteer vs model: perfect precision on known names, zero recall on unseen ones; a model generalises but needs labels and drifts on new domains.",
            "BIO vs BILOU: BILOU removes some illegal sequences and simplifies decoding, at the cost of a more complex conversion.",
            "Exact vs partial evaluation: exact is honest and harsh; partial hides boundary errors.",
            "Fine-grained vs coarse ontology: more useful downstream, more classes and more confusion.",
            "Regex vs ML for structured entities: regex wins on emails and IDs, ML wins on names and ambiguity.",
            "Precision vs recall: redaction wants recall, auto-filling a form wants precision.",
        ],
        "architecture": [
            "text -> tokenizer with offsets -> encoder -> per-token logits -> constrained decode -> spans",
            "post-processing -> normalisation/linking -> consumers (redaction, extraction, search)",
            "training: labelled spans -> BIO -> weighted loss -> span-level model selection",
            "error loop: boundary vs type vs missed, per domain",
        ],
        "worked_example": (
            "Gold tags for 12 tokens: B-PERSON I-PERSON O O B-ORG O B-LOC I-LOC O O B-SKILL O. A "
            "tagger that predicts only O scores 10/12 = 0.833 token accuracy and 0 span recall - "
            "every entity is missed. A boundary error, B-LOC where gold is B-LOC I-LOC, costs one "
            "token but zeroes that entity's span credit. The runnable demo misses one two-token "
            "entity: token accuracy 0.833, span precision 1.000, recall 0.750, F1 0.857. Token "
            "accuracy is a diagnostic; span F1 is the objective."
        ),
        "skeleton": """TOKEN_RE = ...
GAZETTEER = {"amazon": "ORG", "new york": "LOC", "python": "SKILL"}

def tokenize(text):
    # TODO: keep tokens and offsets

def tag(tokens):
    # TODO: longest-match gazetteer -> BIO tags

def to_spans(tokens, tags):
    # TODO: B/I runs -> (type, span)

def repair(tags):
    # TODO: turn an orphan I- into B-

# TODO: compare with gold spans and print token accuracy and span P/R/F1
""",
        "implementation": """import re

TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9+#.]*")
GAZETTEER = {"amazon": "ORG", "new york": "LOC", "python": "SKILL"}

text = "Priya Sharma applied to Amazon in New York for a Python role"
gold = {("PERSON", "Priya Sharma"), ("ORG", "Amazon"), ("LOC", "New York"), ("SKILL", "Python")}


def tokenize(text):
    return [match.group(0) for match in TOKEN_RE.finditer(text)]


def tag(tokens):
    tags = ["O"] * len(tokens)
    lowered = [token.lower() for token in tokens]
    i = 0
    while i < len(tokens):
        for size in (2, 1):
            span = " ".join(lowered[i:i + size])
            if size <= len(tokens) - i and span in GAZETTEER:
                tags[i] = "B-" + GAZETTEER[span]
                for j in range(i + 1, i + size):
                    tags[j] = "I-" + GAZETTEER[span]
                i += size
                break
        else:
            i += 1
    return tags


def to_bio(spans, tokens):
    tags = ["O"] * len(tokens)
    for kind, span in spans:
        words = span.split()
        for start in range(len(tokens) - len(words) + 1):
            if tokens[start:start + len(words)] == words:
                tags[start] = "B-" + kind
                for offset in range(1, len(words)):
                    tags[start + offset] = "I-" + kind
    return tags


def to_spans(tokens, tags):
    found, current = [], None
    for token, tag in zip(tokens, tags):
        if tag.startswith("B-"):
            if current:
                found.append(current)
            current = [tag[2:], [token]]
        elif tag.startswith("I-") and current and tag[2:] == current[0]:
            current[1].append(token)
        else:
            if current:
                found.append(current)
            current = None
    if current:
        found.append(current)
    return {(kind, " ".join(words)) for kind, words in found}


def repair(tags):
    fixed = list(tags)
    for i, tag in enumerate(fixed):
        if tag.startswith("I-") and (i == 0 or fixed[i - 1][2:] != tag[2:]):
            fixed[i] = "B-" + tag[2:]
    return fixed


tokens = tokenize(text)
predicted_tags = tag(tokens)
gold_tags = to_bio(gold, tokens)
predicted = to_spans(tokens, predicted_tags)
print("tokens:", tokens)
print("predicted tags:", predicted_tags)
print("gold tags:     ", gold_tags)
print("predicted spans:", sorted(predicted))
print("token accuracy:", round(sum(p == g for p, g in zip(predicted_tags, gold_tags)) / len(tokens), 3))
tp = len(predicted & gold)
precision = tp / len(predicted) if predicted else 0.0
recall = tp / len(gold) if gold else 0.0
f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
print(f"span precision={precision:.3f} recall={recall:.3f} f1={f1:.3f}")
print("raw tags:", ["O", "I-LOC", "I-LOC", "O"])
print("repaired:", repair(["O", "I-LOC", "I-LOC", "O"]))""",
        "line_notes": [
            "The token regex keeps letters, digits and internal +#., so C++ and v2.0 survive as one token; a plain split would break offsets and spans.",
            "The gazetteer is lowercase and matched longest-first, so New York wins over New.",
            "`tags[i] = B-` and the loop fills I- for the rest of a multiword span: the BIO contract in three lines.",
            "`to_spans` opens on B-, continues only when the type matches, and closes on O or a type change.",
            "`repair` turns an orphan I- into B-, the minimal legal-sequence fix.",
            "Token accuracy compares tags one by one; span metrics compare exact (type, text) pairs, so a boundary error is a total miss.",
        ],
        "expected_output": """tokens: ['Priya', 'Sharma', 'applied', 'to', 'Amazon', 'in', 'New', 'York', 'for', 'a', 'Python', 'role']
predicted tags: ['O', 'O', 'O', 'O', 'B-ORG', 'O', 'B-LOC', 'I-LOC', 'O', 'O', 'B-SKILL', 'O']
gold tags:      ['B-PERSON', 'I-PERSON', 'O', 'O', 'B-ORG', 'O', 'B-LOC', 'I-LOC', 'O', 'O', 'B-SKILL', 'O']
predicted spans: [('LOC', 'New York'), ('ORG', 'Amazon'), ('SKILL', 'Python')]
token accuracy: 0.833
span precision=1.000 recall=0.750 f1=0.857
raw tags: ['O', 'I-LOC', 'I-LOC', 'O']
repaired: ['O', 'B-LOC', 'I-LOC', 'O']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The model reports 0.91 token F1 on news and 0.55 on resumes. Split the error before "
            "touching the model: how many gold spans were missed entirely, how many were found with "
            "wrong boundaries, how many with the wrong type. On resumes the dominant cause is "
            "usually the ontology, not the weights - education entries, skill lists and dates are "
            "not defined the way news defines them. Next check the tokenizer: subword tokens split "
            "Priya or IIT, and if you convert BIO on subwords but evaluate on words, boundaries "
            "drift. Then check PDF extraction artefacts: casing, line breaks, hyphenation. Fix in "
            "cost order: write the domain ontology with examples, relabel 100 spans, add regex for "
            "structured fields, and only then fine-tune. A news-trained model facing an ontology "
            "mismatch loses before the model is even the issue."
        ),
        "followups": [
            {
                "q": "Why BIO instead of a per-token multi-class label?",
                "a": "BIO encodes both the type and whether the span continues: O, B-TYPE, I-TYPE. Without the B/I distinction, two adjacent entities of the same type merge into one span. BILOU adds last-token and unit markers, making illegal sequences rarer.",
            },
            {
                "q": "Why is exact-match span F1 the standard metric?",
                "a": "Because the consumer needs the exact string. Partial overlap is often worse than a miss - redacting half a name is a privacy failure - and exact matching makes boundary errors visible, while token accuracy hides them behind the O majority.",
            },
            {
                "q": "A tagger has 97% token accuracy and poor entity F1 - why?",
                "a": "O is the majority class. A model that predicts O everywhere can be very accurate and find nothing. Use class weighting or a CRF with transitions, select models on span F1, and inspect per-type recall.",
            },
            {
                "q": "How do you handle entities outside the ontology?",
                "a": "Decide explicitly: an OTHER class, a catch-all, or O with an uncovered bucket in error analysis. Silently mapping them to O looks like a model miss; an explicit bucket tells you whether to extend the ontology.",
            },
            {
                "q": "When is regex better than a model?",
                "a": "For structured, well-defined patterns - emails, phone numbers, IDs, ISO dates - regex is fast, explainable and precise. Use it as a pre-pass or a feature, and reserve the model for ambiguity, names and language variation.",
            },
        ],
        "spoken_answer": (
            "NER is token-level sequence labelling that becomes span extraction: I predict a BIO "
            "tag per token, assemble maximal B/I runs into typed spans, and evaluate with "
            "exact-match span precision, recall and F1 per type. Boundaries are the whole game, "
            "because downstream code acts on the exact string; that is why token accuracy is only a "
            "diagnostic - the O class dominates it. In my demo a gazetteer misses one two-token "
            "person entity and still scores 0.833 token accuracy, while span recall is 0.750. The "
            "usual failure is domain shift: a news model on resumes loses to an ontology mismatch, "
            "not to bad weights, so I split errors into missed, wrong boundary and wrong type before "
            "retraining. I use regex for structured fields, a model for ambiguity, and constrained "
            "decoding so illegal tag sequences never reach the span assembler."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's nlp-ner snippet tags each token from a gazetteer and prints it. Why is that not yet NER?",
                "a": "Because no spans are assembled: New York is two labelled tokens, not one entity, and nothing is evaluated, so a miss is invisible. The lesson's demo adds span assembly and span-level metrics, which is where the real behaviour lives.",
            },
            {
                "q": "The nlp-sequence-labeling snippet in the same file decodes with Viterbi over a transition matrix. Why not take the argmax per token?",
                "a": "Per-token argmax can emit I-LOC after B-PER or a leading I-LOC because it ignores transitions. The transition matrix penalises illegal sequences and Viterbi finds the best legal path globally. It is constrained decoding: the same idea as repairing orphan I- tags, but principled.",
            },
            {
                "q": "app/coach/content/extended.py's nlp-ner entry says span-level evaluation must be exact-boundary aware. What does that mean for the metric?",
                "a": "A predicted span counts only if the type and both boundaries match a gold span exactly. Partial overlap scores zero. It is harsh, but it matches what a downstream redaction or form-filler does with the span.",
            },
            {
                "q": "app/coach/content/coding.py's sk-metrics exercise computes precision, recall and F1 from TP/FP/FN with 0/0 guarded. How is that the same computation as span F1?",
                "a": "Same formulas with a different unit: TP is the number of exact matching spans instead of positive tokens, and FP/FN are extra and missed spans. The 0/0 guards matter even more here because a type can have no gold spans in a document.",
            },
            {
                "q": "The nlp-pos snippet in mentor_code_ml.py picks the most likely tag per word from emission counts. What would a CRF add?",
                "a": "Transition weights over tag sequences, so the dog runs cannot end with two verbs just because each word's local emission favours it. POS and NER share the sequence-labelling machinery; NER's extra layer is span extraction and exact-match metrics.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add New York to the gazetteer as two separate one-word "
            "entries and explain why the span breaks. Then write a gold span with a wrong boundary "
            "and watch span F1 drop while token accuracy barely moves."
        ),
        "common_errors": [
            "Reporting token accuracy as the entity metric.",
            "Evaluating on words but decoding on subwords.",
            "Merging adjacent same-type entities without a B- tag.",
            "Assuming a news ontology transfers to resumes or medical text.",
            "Ignoring illegal tag transitions from a raw argmax.",
        ],
        "modifications": [
            "Add a second gazetteer entity type and print the per-type recall.",
            "Change the multiword match to shortest-first and explain what happens to New York.",
            "Remove `repair` and feed the raw tags to `to_spans`.",
            "Add a wrong-boundary prediction and compare token accuracy with span F1.",
            "Extend the gold set with a PERSON alias the gazetteer does not know.",
        ],
        "challenge": (
            "Implement a tiny Viterbi decoder over BIO tags with a transition score that forbids "
            "I-TYPE after B-OTHER, and show one sentence where it changes the output from the "
            "argmax-per-token path."
        ),
        "interview": [
            {"q": "How do you evaluate an NER system?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "BIO vs BILOU, and how do you decode?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you adapt NER to a new domain?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-segmentation": {
        "depth": "full",
        "intro": (
            "In one sentence: segmentation is classification at every pixel - semantic by class, "
            "instance by object, panoptic by both - and its metrics must be overlap-based because "
            "pixel accuracy is dominated by the background. This lesson covers the "
            "encoder-decoder mechanism, Dice and IoU arithmetic, runnable "
            "threshold-and-connected-components code, a preprocessing-mismatch debugging case and "
            "the follow-ups."
        ),
        "what": (
            "Segmentation assigns a label to each pixel. Semantic segmentation assigns a class "
            "(road, person, tumour); instance segmentation separates individual objects of the "
            "same class; panoptic combines stuff classes with countable instances. A model outputs "
            "logits per pixel (or per class per pixel), and post-processing turns the probability "
            "map into masks, instances and boundaries."
        ),
        "why": (
            "Because boxes throw shape away: for a tumour, a road or a cut-out, the boundary is the "
            "answer. It also exposes class imbalance in its purest form: with 2% foreground a model "
            "can be 98% accurate and useless, so both the loss and the metric must be "
            "overlap-based. And it is the task where preprocessing mismatches are most visible - a "
            "one-pixel shift is a real error, not a rounding detail."
        ),
        "where": [
            "Medical imaging: organ and lesion masks",
            "Background removal and product cut-outs",
            "Document layout: text regions, tables and figures",
            "Satellite and aerial land cover",
            "Manufacturing defect inspection",
            "Autonomous driving: drivable surface, lanes and objects",
        ],
        "how": [
            "Define the label space and whether instances matter; semantic and instance are different heads with different metrics.",
            "Build an encoder-decoder with skip connections: the encoder gives context, the decoder recovers resolution.",
            "Choose the loss from the imbalance: BCE or cross-entropy with class weights, Dice or Tversky, usually a combination.",
            "Augment image and mask together, with nearest-neighbour interpolation for masks.",
            "Train with per-class monitoring, not only the mean loss.",
            "Post-process: argmax, threshold, connected components, watershed for touching instances.",
            "Evaluate per-class IoU and Dice, boundary metrics, and worst-case images.",
            "Inspect overlays: a metric can be high while the mask is visibly one pixel off.",
        ],
        "tradeoffs": [
            "Resolution vs memory: full-resolution logits are expensive; downsampling then upsampling loses fine boundaries.",
            "Semantic vs instance: semantic is simpler but cannot count; instance needs detection or clustering.",
            "Dice vs cross-entropy: Dice optimises overlap and handles imbalance but is unstable on tiny objects; CE gives smoother per-pixel gradients. Combining is common.",
            "Threshold choice: lower catches dim objects and merges neighbours; higher splits and drops.",
            "Post-processing cost vs accuracy: watershed or a CRF can help and can also paper over model errors.",
            "Annotation cost: pixel masks are expensive; weak labels and boxes are cheaper and noisier.",
        ],
        "architecture": [
            "input -> encoder (downsampling, context) -> bottleneck -> decoder (upsampling) with skip connections -> per-pixel logits",
            "training: logits + mask -> weighted CE/Dice -> per-class validation",
            "inference: logits -> argmax/threshold -> connected components -> instances -> downstream",
            "evaluation: per-class confusion matrix -> IoU/Dice -> boundary F1 -> error buckets",
        ],
        "worked_example": (
            "Take a 1000x1000 image with 2% foreground. Predicting all background scores 98% pixel "
            "accuracy and IoU 0 - accuracy alone is meaningless. In the runnable 4x4 demo the "
            "thresholded mask has 8 foreground pixels against a 9-pixel gold mask: IoU = 8/9 = "
            "0.889, Dice = 16/17 = 0.941, pixel accuracy 15/16 = 0.938 and foreground recall 0.889. "
            "Lower the threshold from 0.5 to 0.3 and IoU rises slightly to 0.900 while the object "
            "count collapses from 2 to 1: the dim bridge pixels join two instances. Pixel accuracy "
            "is 0.938 at both thresholds - it cannot see the merge."
        ),
        "skeleton": """import numpy as np

image = ...   # 4x4 probabilities
gold = ...    # 4x4 boolean mask

def components(mask):
    # TODO: BFS flood fill, return labels and count

def scores(mask, gold):
    # TODO: return IoU, Dice, pixel accuracy, foreground recall

# TODO: for threshold in (0.5, 0.3): print objects and scores
""",
        "implementation": """from collections import deque

import numpy as np

image = np.array([[0.9, 0.8, 0.1, 0.1],
                  [0.8, 0.9, 0.4, 0.1],
                  [0.1, 0.4, 0.8, 0.9],
                  [0.1, 0.1, 0.9, 0.8]])
gold = np.array([[1, 1, 0, 0],
                 [1, 1, 1, 0],
                 [0, 0, 1, 1],
                 [0, 0, 1, 1]], dtype=bool)


def components(mask):
    labels = np.zeros(mask.shape, dtype=int)
    count = 0
    for i in range(mask.shape[0]):
        for j in range(mask.shape[1]):
            if mask[i, j] and labels[i, j] == 0:
                count += 1
                queue = deque([(i, j)])
                labels[i, j] = count
                while queue:
                    r, c = queue.popleft()
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < mask.shape[0] and 0 <= nc < mask.shape[1]:
                            if mask[nr, nc] and labels[nr, nc] == 0:
                                labels[nr, nc] = count
                                queue.append((nr, nc))
    return labels, count


for threshold in (0.5, 0.3):
    mask = image > threshold
    _, count = components(mask)
    intersection = int((mask & gold).sum())
    union = int((mask | gold).sum())
    print(f"threshold={threshold}: objects={count} IoU={intersection / union:.3f} "
          f"Dice={2 * intersection / (mask.sum() + gold.sum()):.3f} "
          f"pixel_accuracy={(mask == gold).mean():.3f}")
    if threshold == 0.5:
        print("mask:")
        print(mask.astype(int))
        print(f"foreground recall={intersection / gold.sum():.3f} "
              f"background recall={int((~mask & ~gold).sum()) / (~gold).sum():.3f}")""",
        "line_notes": [
            "`image > threshold` is the simplest possible segmenter: no learning, which makes the post-processing visible.",
            "`components` uses 4-connectivity; 8-connectivity would merge diagonal neighbours and change every count.",
            "`labels` is both the visited set and the output: zero means unvisited.",
            "BFS with a deque; a stack gives the same components in a different order.",
            "The same mask feeds both the object count and the metrics, so the threshold trade-off is measured, not asserted.",
            "Dice (0.941) is higher than IoU (0.889) because it double-counts the true positives; they rank the same here but are not interchangeable.",
        ],
        "expected_output": """threshold=0.5: objects=2 IoU=0.889 Dice=0.941 pixel_accuracy=0.938
mask:
[[1 1 0 0]
 [1 1 0 0]
 [0 0 1 1]
 [0 0 1 1]]
foreground recall=0.889 background recall=1.000
threshold=0.3: objects=1 IoU=0.900 Dice=0.947 pixel_accuracy=0.938""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Validation Dice is 0.91 but production masks are shifted by a few pixels. The model is "
            "probably fine; the input pipeline is not. Check in this order: resize - bilinear on "
            "the image and nearest on the mask, or the same interpolation for both; augmentation - "
            "a flip applied to the image but not the mask; normalisation - ImageNet mean/std at "
            "training vs raw 0-255 at inference; channel order - BGR from a camera vs RGB at "
            "training; crop origin - an offset not subtracted from the mask. Diagnose by pushing "
            "one training image through the inference pipeline and comparing the result with the "
            "training mask: if they differ, the model is innocent. Also print per-class IoU - a "
            "high mean Dice driven by the dominant class can hide a collapsed rare class - and "
            "overlay the worst five masks instead of only reading the number."
        ),
        "followups": [
            {
                "q": "Semantic vs instance vs panoptic segmentation?",
                "a": "Semantic labels every pixel by class and cannot tell two people apart. Instance finds and separates countable objects, usually via detection plus a mask head. Panoptic assigns a class to every pixel and an instance id to countable ones. They need different outputs and metrics: mIoU for semantic, mask AP for instance, PQ for panoptic.",
            },
            {
                "q": "Why Dice or IoU loss instead of cross-entropy?",
                "a": "With heavy imbalance, cross-entropy is dominated by the easy background pixels, so the gradient barely comes from the object. Dice directly optimises overlap and is scale-free across classes. It is unstable for tiny objects and empty masks (0/0), so it is usually combined with cross-entropy rather than used alone.",
            },
            {
                "q": "Why skip connections in U-Net?",
                "a": "Downsampling discards spatial detail that the bottleneck cannot recover. Skips carry high-resolution encoder features into the decoder, which is exactly what boundaries need. Without them the decoder is guessing the fine structure from a compressed code.",
            },
            {
                "q": "How do you evaluate a segmentation model?",
                "a": "Per-class IoU and mean IoU, Dice, boundary F1 when edges matter, the confusion matrix, and the worst images. Pixel accuracy only as a sanity check. Report per-class numbers, not just the mean, and look at overlays because a good average can hide a consistent one-pixel shift.",
            },
            {
                "q": "How do you separate touching instances?",
                "a": "Watershed on the distance transform, instance-embedding clustering, or a detector-based approach like Mask R-CNN. A semantic mask alone cannot do it: two touching cells with the same class are one blob, and the separation must come from an instance-aware step.",
            },
        ],
        "spoken_answer": (
            "Segmentation is per-pixel classification: semantic gives each pixel a class, instance "
            "separates objects, panoptic does both. A U-Net-style encoder-decoder with skip "
            "connections is the standard shape - the encoder gives context, the skips recover the "
            "boundary detail that pooling destroys. Because masks are heavily imbalanced, I train "
            "with a combination of cross-entropy and Dice, and I evaluate with per-class IoU and "
            "Dice, never pixel accuracy: a 2% tumour can give 98% accuracy with IoU zero. In my "
            "demo the 4x4 mask scores IoU 0.889, Dice 0.941 and pixel accuracy 0.938; lowering the "
            "threshold to 0.3 raises IoU to 0.900 but merges two objects into one, and pixel "
            "accuracy is blind to that. So the threshold is an operating point chosen from the task, "
            "and the debugging checklist starts with resizing, augmentation and normalisation "
            "mismatches before it ever blames the model."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's cv-segmentation snippet uses a threshold and flood fill, not a neural network. What is it actually demonstrating?",
                "a": "The half of segmentation that lives after the model: a probability map becomes objects only after a threshold and a connectivity rule. A U-Net outputs probabilities of the same shape; the threshold choice and the component count are the same decisions, which is why the snippet is a fair model of the post-processing.",
            },
            {
                "q": "The cv-metrics snippet in the same file computes IoU on boxes. What changes for masks?",
                "a": "Only the intersection and union: elementwise AND/OR counts instead of rectangle overlap. It is the same set formula; for masks you also compute it per class and average.",
            },
            {
                "q": "app/coach/content/extended.py's cv-segmentation entry says masks are class-imbalanced, so use Dice/IoU rather than pixel accuracy. Give the demo numbers that prove it.",
                "a": "Pixel accuracy is 0.938 at both thresholds, while IoU moves from 0.889 to 0.900 and the object count collapses from 2 to 1. Accuracy is blind to the instance merge; overlap metrics and the component count are not.",
            },
            {
                "q": "The mm-document-intelligence snippet in mentor_code_ml.py sorts OCR words by (y, x) for reading order and then extracts fields by regex. How is document layout analysis a segmentation problem?",
                "a": "The page is partitioned into regions - header, table, text block - and each word's box is a tiny mask. Reading order is a post-processing rule over those regions: sorting by (y, x) only works for a single-column layout, which is exactly the assumption a layout segmenter would have to replace on multi-column documents.",
            },
            {
                "q": "app/coach/content/coding.py's sk-metrics exercise computes precision and recall per class. How do they relate to IoU for the foreground?",
                "a": "IoU = TP/(TP+FP+FN), precision = TP/(TP+FP), recall = TP/(TP+FN), so IoU = P*R/(P+R-P*R). In the demo P = 1.0 and R = 0.889, giving IoU 0.889. It is one number that folds both errors together, which is why it is preferred to either alone.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then switch to 8-connectivity and explain why the count at "
            "threshold 0.5 can change. Then add one false-positive pixel to the mask and recompute "
            "IoU, Dice and pixel accuracy: which moves most?"
        ),
        "common_errors": [
            "Reporting pixel accuracy on an imbalanced mask.",
            "Resizing the image and the mask with different interpolation.",
            "Augmenting the image without the mask.",
            "Using a threshold tuned on the validation set and reporting it as test performance.",
            "Treating connected components as instances when objects touch.",
        ],
        "modifications": [
            "Use 8-connectivity and compare the object counts.",
            "Add a single false-positive pixel and compare the three metrics.",
            "Blur the image slightly and see when the two objects merge at 0.5.",
            "Print the label array instead of just the count.",
            "Compute per-class IoU with a second foreground class.",
        ],
        "challenge": (
            "Implement a distance-transform watershed on the merged 0.3 mask and show that it "
            "recovers two instances. Where can it still fail?"
        ),
        "interview": [
            {"q": "Why is pixel accuracy a bad segmentation metric?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Semantic vs instance segmentation - what changes in the model?", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a mask that is shifted by a few pixels?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "mm-vision-apis": {
        "depth": "full",
        "intro": (
            "In one sentence: a hosted vision API turns an image into text or structured fields "
            "over HTTP, so the engineering is less about the model and more about what you send, "
            "what you trust back, and what it costs. This lesson covers the request/response "
            "contract, retries and caching, a fake client that survives two 429s, a "
            "vendor-schema-change debugging case and the follow-ups."
        ),
        "what": (
            "A hosted vision API is an external service that accepts an image (bytes, a URL or a "
            "base64 data URL) plus a prompt or task parameter, and returns text, fields or boxes. "
            "You do not own the weights, the GPU or the scaling; you own preprocessing, the request "
            "lifecycle, validation, caching and privacy."
        ),
        "why": (
            "Because it is the fastest honest route to strong OCR or captioning when you have no "
            "GPU, and it is also where teams get burned: unbounded retries, megabytes per request, "
            "no cache, unvalidated JSON, and sensitive documents leaving the building. The "
            "interview point is not 'call the API'; it is the operational envelope around the call."
        ),
        "where": [
            "Document OCR and invoice field extraction",
            "Alt text for accessibility",
            "Image tagging and moderation",
            "Captioning a screenshot in a support tool",
            "A fallback when a local model is uncertain",
            "Batch enrichment where cost per image is the constraint",
        ],
        "how": [
            "Preprocess: rotate by EXIF, convert to RGB, resize to the useful resolution, compress and drop metadata.",
            "Hash the normalised bytes; serve from cache on a hit; key by model version and prompt too.",
            "Build the request with auth from the environment, never from source.",
            "POST with an explicit timeout and classify the status: 200, 429/5xx retryable, 4xx not.",
            "Retry with exponential backoff plus jitter, respecting Retry-After, with a capped attempt count.",
            "Validate the response against a schema before anything downstream trusts it.",
            "Log latency, status, cost units and cache hit rate; store the raw response for replay.",
            "Evaluate on a labelled slice of your own documents, not on a demo image.",
        ],
        "tradeoffs": [
            "Build vs buy: control and privacy vs time-to-value and zero infrastructure.",
            "Cost per call vs GPU amortisation: hosted wins at low or spiky volume, self-hosting can win at sustained volume.",
            "Latency: network plus queueing; batching helps throughput and hurts interactivity.",
            "Privacy: data leaves your boundary; check retention, training use, region and access controls.",
            "Accuracy on your domain: a frontier model can still fail on bad scans, so always validate on your slice.",
            "Vendor lock-in and schema drift: pin the model version and keep the raw payload.",
        ],
        "architecture": [
            "client -> preprocess -> hash/cache -> rate limiter -> HTTP (auth, timeout) -> status classification -> schema validation -> retry/backoff -> parsed result",
            "raw and parsed results stored for replay and audit",
            "observability: latency, status codes, schema failures, cost per call, cache hit rate",
            "privacy: redaction, region and retention policy decided before upload",
        ],
        "worked_example": (
            "Ten thousand documents a month at 4 MB each is 40 GB uploaded. Resizing to 1024 px and "
            "JPEG-encoding at roughly 300 KB makes it 3 GB - about 13x less. With a 40% "
            "content-hash hit rate, 4,000 of 10,000 calls are free, leaving 6,000 paid calls: at a "
            "unit price c the bill is 6,000c instead of 10,000c. c is vendor-specific and "
            "deliberately not assumed here. The runnable demo shows the same mechanics: two 429s "
            "produce delays 2 and 4, attempt 3 succeeds, and the identical second request is a "
            "cache hit with zero further calls."
        ),
        "skeleton": """import hashlib

class RateLimited(Exception):
    ...

def parse(payload):
    # TODO: validate text and confidence

def call_with_retry(payload, max_attempts=4):
    # TODO: fake API, retry only on RateLimited, record delays

CACHE = {}
def analyze(image_bytes):
    # TODO: hash -> cache hit? Otherwise call, validate, store

# TODO: call twice with the same bytes and print attempts, delays and total api calls
""",
        "implementation": """import hashlib


class RateLimited(Exception):
    pass


CALLS = {"count": 0}


def fake_vision_api(payload):
    CALLS["count"] += 1
    if CALLS["count"] <= 2:
        raise RateLimited("HTTP 429")
    return {"text": "Invoice 42 total 1200 INR", "confidence": 0.93}


def parse(payload):
    text = payload.get("text")
    confidence = payload.get("confidence")
    if not isinstance(text, str) or not text:
        raise ValueError("missing text")
    if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
        raise ValueError("confidence out of range")
    return {"text": text, "confidence": round(float(confidence), 2)}


def call_with_retry(payload, max_attempts=4):
    delays = []
    for attempt in range(1, max_attempts + 1):
        try:
            return parse(fake_vision_api(payload)), attempt, delays
        except RateLimited:
            delays.append(2 ** attempt)
    raise RuntimeError("rate limit persisted")


CACHE = {}


def analyze(image_bytes):
    key = hashlib.sha256(image_bytes).hexdigest()[:10]
    if key in CACHE:
        return {"key": key, "cache_hit": True, "attempts": 0, "delays": []}
    result, attempts, delays = call_with_retry({"image": key})
    CACHE[key] = result
    return {"key": key, "cache_hit": False, "attempts": attempts, "delays": delays, "result": result}


first = analyze(b"\\x89PNG invoice 42")
print("first:", first)
second = analyze(b"\\x89PNG invoice 42")
print("second:", second)
print("api calls:", CALLS["count"])
try:
    parse({"text": "ok", "confidence": 1.4})
except ValueError as error:
    print("rejected:", error)""",
        "line_notes": [
            "The cache key is the hash of the normalised bytes; if preprocessing is non-deterministic, the cache never hits.",
            "Only RateLimited is retried. Retrying a 400 burns quota and never succeeds.",
            "Delays are recorded rather than slept: the lesson is the logical backoff, and making the test wait would be noise.",
            "`parse` checks type and range before anything downstream trusts the payload; an unchecked response is a future crash.",
            "The fake API's counter is the only state - it stands in for a network that fails the first two attempts.",
            "The second identical request performs zero API calls: that is the entire value of the cache.",
        ],
        "expected_output": """first: {'key': '0a7016209b', 'cache_hit': False, 'attempts': 3, 'delays': [2, 4], 'result': {'text': 'Invoice 42 total 1200 INR', 'confidence': 0.93}}
second: {'key': '0a7016209b', 'cache_hit': True, 'attempts': 0, 'delays': []}
api calls: 3
rejected: confidence out of range""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After a vendor update some documents return empty text, but the pipeline logs HTTP 200. "
            "The likely cause is a schema change: the field moved from text to content, and a "
            "permissive .get('text', '') silently wrote an empty string. Diagnose by logging the raw "
            "payload keys and one sample, validating against a schema, and treating a missing field "
            "as an error - never as empty success. Add a contract test with a recorded fixture so "
            "the next change fails loudly. In parallel check the image path: ignored EXIF "
            "orientation gives rotated scans, CMYK or palette mode gives garbage, an alpha channel "
            "adds an unexpected fourth channel, and a 20 MB upload gives timeouts or 413. Fix by "
            "normalising before sending, pinning the model version, validating the response, and "
            "keeping the raw payload for replay."
        ),
        "followups": [
            {
                "q": "Build vs buy for document OCR?",
                "a": "It depends on volume, privacy, accuracy on your domain, latency and cost. Start hosted, measure on your own labelled slice, and self-host when volume or regulation justifies it; the preprocessing and evaluation code transfers either way.",
            },
            {
                "q": "How do you handle 429s and timeouts?",
                "a": "Exponential backoff with jitter, respect Retry-After, cap the attempts, use idempotency keys, a circuit breaker, and an async queue for batch work. Never retry a 4xx: it will fail the same way and burn quota.",
            },
            {
                "q": "How do you cache and invalidate?",
                "a": "Key on content hash plus model version, prompt and preprocessing version. Use a TTL, invalidate when the vendor model changes, and store both the raw and the parsed response so a cache entry can be audited and replayed.",
            },
            {
                "q": "What do you check before uploading an image?",
                "a": "PII and consent, the retention and training policy, the region, whether redaction is needed, encryption and access logs. If the answer to any of those is unknown, do not upload.",
            },
            {
                "q": "How do you evaluate a hosted OCR system?",
                "a": "A labelled slice per document type, field-level precision/recall/F1, character error rate, confidence calibration, cost and latency, and a failure bucket analysis. Compare against the current baseline and keep the raw responses so every regression is replayable.",
            },
        ],
        "spoken_answer": (
            "A hosted vision API is an HTTP dependency, so I treat it like one: preprocess the "
            "image - EXIF rotate, RGB, resize, compress - hash the normalised bytes and check a "
            "cache keyed by hash plus model and prompt versions. On a miss I send with auth from "
            "the environment and an explicit timeout, classify the status - 200, retryable "
            "429/5xx, non-retryable 4xx - and retry with exponential backoff and jitter, honouring "
            "Retry-After and capping attempts. Before anything downstream sees the response I "
            "validate its schema, because a vendor field rename with HTTP 200 is the classic silent "
            "failure. I log cost, latency and cache hit rate, and I keep the raw payload for "
            "replay. Privacy is a gate before the call, not after: retention policy, region and "
            "redaction. In the demo two 429s cost delays 2 and 4, the third attempt succeeds, and "
            "the identical second request makes zero calls."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's mm-vision-apis snippet builds a base64 data URL and parses choices[0].message.content. Why base64 a data URL instead of a multipart upload?",
                "a": "It keeps the request as one JSON document matching the chat-completions shape, which is simple to log and replay. It costs about 33% size overhead, so for large binaries multipart is more efficient - a real trade-off, not a free choice.",
            },
            {
                "q": "That snippet's parse_response indexes three levels without checks. What breaks, and how does this lesson's parse fix it?",
                "a": "A missing choices key, an error payload or a renamed field raises KeyError or returns the wrong object. The lesson's parse checks presence, type and range and raises a clear ValueError instead, so a vendor change fails at the boundary rather than corrupting downstream output.",
            },
            {
                "q": "app/coach/content/extended.py's mm-vision-apis entry lists resizing, caching by hash and checking the retention policy. Which is a cost control, which is correctness, and which is legal?",
                "a": "Resizing is cost (bytes per call); hashing is both cost and determinism; retention is legal and privacy. The demo code shows the cache; resize and retention live in the deployment layer around it.",
            },
            {
                "q": "app/discovery/verification.py classifies HTTP responses: 404/410 as expired, 401/403/429 as unverified, and 5xx as retry later. What is the same discipline in a vision client?",
                "a": "Classify before acting: a 404 is not retried, a 429 is not treated as a permanent failure, and a 5xx is retried with backoff. The verification module shows the taxonomy; the vision client shows the retry loop for the retryable class only.",
            },
            {
                "q": "app/coach/content/backend.py says rate limits should return 429 with a Retry-After header. Why respect Retry-After instead of always using 2^attempt?",
                "a": "The server knows when its window resets; blind exponential backoff can retry into the same limit or wait far too long. Use the header when present, fall back to exponential with jitter, and cap the total wait.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make the fake API fail three times and watch the delays. "
            "Then change the malformed payload to confidence = 'high' and explain which check "
            "fires. Finally add a second cache keyed by the hash and count how many calls a third "
            "identical request saves."
        ),
        "common_errors": [
            "Retrying 4xx responses.",
            "Trusting HTTP 200 to mean the payload has the expected schema.",
            "Uploading full-resolution images for a task that needs 1024 px.",
            "Caching on the file path instead of the content.",
            "Uploading customer documents without checking the retention policy.",
        ],
        "modifications": [
            "Make the API fail three times and cap max_attempts at 3 to see the exhaustion path.",
            "Add jitter to the recorded delays and explain why it helps thundering herds.",
            "Key the cache on hash plus a model version and show a version bump missing the cache.",
            "Add a latency field to the fake response and log it.",
            "Return the raw payload next to the parsed one and show why replay needs both.",
        ],
        "challenge": (
            "Implement a per-key token-bucket limiter in front of the fake API, then show that a "
            "burst of ten requests still completes without violating the bucket."
        ),
        "interview": [
            {"q": "Build vs buy for document OCR?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a third-party API call reliable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What privacy checks come before sending an image to a hosted model?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "rl-policy-gradient": {
        "depth": "full",
        "intro": (
            "In one sentence: a policy gradient optimises the policy directly by making actions "
            "that led to high return more likely - the REINFORCE estimator is grad log pi(a|s) "
            "times the return, and a baseline subtracts a value estimate without changing the "
            "expectation. This lesson covers the estimator, a softmax bandit that converges, the "
            "variance problem, a policy-collapse bug and the follow-ups."
        ),
        "what": (
            "A policy pi_theta(a|s) is a parameterised distribution over actions. The objective is "
            "J = E over trajectories of the summed discounted reward. The policy gradient theorem "
            "gives grad J = E[sum over t of grad log pi(a_t|s_t) * G_t]. REINFORCE samples "
            "trajectories and uses the return as the weight; a baseline b(s) replaces G with the "
            "advantage G - b(s). It is an on-policy, high-variance, unbiased estimator."
        ),
        "why": (
            "Because it works when the action space is continuous, high-dimensional or stochastic "
            "and a Q-function is awkward - robotics, language models, bandits. It is also the "
            "foundation of actor-critic, PPO and RLHF. Understanding the variance and the baseline "
            "is what separates 'it trains sometimes' from knowing why."
        ),
        "where": [
            "Multi-armed and contextual bandits with noisy rewards",
            "Game playing and continuous control",
            "Fine-tuning language models with reward models (RLHF/PPO)",
            "Recommendation with exploration",
            "Simulation-based optimisation where the model is not differentiable",
            "A/B decisions where you must learn while you earn",
        ],
        "how": [
            "Define the policy family (softmax over logits, Gaussian for continuous) and the reward.",
            "Sample trajectories with the current policy.",
            "Compute returns (discount, normalise) or advantages with a baseline.",
            "Accumulate grad log pi times advantage; normalise the advantages per batch.",
            "Ascend the gradient with a small learning rate; add an entropy bonus if it collapses.",
            "Evaluate on held-out episodes; average several seeds before believing anything.",
            "Move to actor-critic when the variance still dominates.",
        ],
        "tradeoffs": [
            "Baseline: lower variance and no bias; a bad baseline adds little, a learned critic adds its own error.",
            "On-policy vs off-policy: no replay from stale data, so sample inefficient, but stable for stochastic policies.",
            "Step size vs noise: large steps on a noisy gradient collapse the policy.",
            "Entropy bonus: exploration vs convergence; too much never commits.",
            "Discount: short-sighted vs high variance for long horizons.",
            "REINFORCE vs actor-critic: simple and unbiased vs lower variance and more moving parts.",
        ],
        "architecture": [
            "environment -> policy network -> sampled action -> reward and next state -> trajectory buffer",
            "returns/advantage computation -> gradient accumulator -> optimiser -> updated policy",
            "evaluation: held-out episodes, multiple seeds, reward curves and entropy",
        ],
        "worked_example": (
            "Three arms with equal logits: p = [1/3, 1/3, 1/3]. Take arm 2 and get reward 1.0. The "
            "gradient of log pi for the taken arm is 1 - 1/3 = 2/3, for the others -1/3. With "
            "learning rate 0.3 and no baseline the logits become [-0.1, -0.1, 0.2] and the "
            "probabilities [0.298, 0.298, 0.403]. With baseline 0.5 the advantage halves and so does "
            "the step: [0.316, 0.316, 0.368]. Same direction, smaller update - and across many "
            "episodes the expectation is unchanged. The runnable demo: mean reward 0.75 over the "
            "first 100 episodes, 0.962 over the last 100, and the best arm is 2."
        ),
        "skeleton": """import math
import random

random.seed(7)
rewards = [0.2, 0.5, 1.0]
theta = [0.0, 0.0, 0.0]
baseline = 0.0

def softmax(logits):
    # TODO: stable softmax

for episode in range(300):
    probs = softmax(theta)
    arm = random.choices(range(3), weights=probs)[0]
    reward = rewards[arm] + random.gauss(0, 0.05)
    advantage = ...
    # TODO: update each theta[i] by lr * advantage * ((i == arm) - probs[i])

# TODO: print the probabilities and the mean reward of the first and last 100 episodes
""",
        "implementation": """import math
import random

random.seed(7)
rewards = [0.2, 0.5, 1.0]
theta = [0.0, 0.0, 0.0]
baseline = 0.0
lr = 0.2
history = []


def softmax(logits):
    top = max(logits)
    exps = [math.exp(z - top) for z in logits]
    total = sum(exps)
    return [e / total for e in exps]


for episode in range(300):
    probs = softmax(theta)
    arm = random.choices(range(3), weights=probs)[0]
    reward = rewards[arm] + random.gauss(0, 0.05)
    advantage = reward - baseline
    baseline += 0.05 * (reward - baseline)
    for i in range(3):
        grad = (1.0 if i == arm else 0.0) - probs[i]
        theta[i] += lr * advantage * grad
    history.append(reward)
    if (episode + 1) % 100 == 0:
        print(episode + 1, [round(p, 3) for p in softmax(theta)])

print("best arm:", max(range(3), key=lambda i: softmax(theta)[i]))
print("mean reward first 100:", round(sum(history[:100]) / 100, 3))
print("mean reward last 100:", round(sum(history[-100:]) / 100, 3))""",
        "line_notes": [
            "`top = max(logits)` before exp is numerical stability; softmax with raw exp overflows for large logits.",
            "`random.choices(weights=probs)` samples the action from the policy - exploration is part of the algorithm, not an add-on.",
            "`advantage = reward - baseline` is the REINFORCE weight; the baseline is a running average here.",
            "The baseline update is exponential smoothing, not gradient descent.",
            "`(1 if i == arm else 0) - probs[i]` sums to zero over the arms: the quickest check that the estimator is right.",
            "All three logits are updated every episode - softmax couples them, so raising one lowers the others.",
        ],
        "expected_output": """100 [0.026, 0.058, 0.916]
200 [0.011, 0.026, 0.963]
300 [0.003, 0.012, 0.985]
best arm: 2
mean reward first 100: 0.75
mean reward last 100: 0.962""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The policy collapses to one arm after 20 episodes and never recovers. Diagnose in this "
            "order: print probs and advantages each episode; check for NaN or log(0) and use a "
            "stable log-prob; compare the learning rate with the reward scale - a reward of 100 at "
            "lr 0.3 is a 30-point logit jump; check that the taken-arm gradient was not applied to "
            "every arm (the correct gradient sums to 0 over arms, the buggy one sums to 2 for "
            "three arms); check the sign - a cost is not a reward. Fixes: normalise advantages per "
            "batch, subtract a baseline, add an entropy bonus, lower the learning rate, and run "
            "several seeds. A single-seed conclusion in RL is the equivalent of a train/test leak."
        ),
        "followups": [
            {
                "q": "Why subtract a baseline, and why doesn't it bias the gradient?",
                "a": "E[grad log pi * b(s)] = b(s) * sum over actions of grad pi(a|s) = b(s) * grad 1 = 0. It removes a state-dependent term that has no effect in expectation but adds variance.",
            },
            {
                "q": "Why is REINFORCE high variance?",
                "a": "The return is a single-sample estimate of an action's value, shared across every step of the episode - there is no credit assignment inside the trajectory. One noisy reward moves every log-prob in it. Remedies: baselines, advantage normalisation, more samples, actor-critic.",
            },
            {
                "q": "On-policy vs off-policy - why is policy gradient sample inefficient?",
                "a": "Data must come from the current policy; after an update it is stale and discarded. PPO reuses it with importance ratios bounded by clipping, but the bias-variance trade-off remains.",
            },
            {
                "q": "What does entropy regularisation do?",
                "a": "It adds policy entropy to the objective, keeping the distribution from collapsing too early - exploration and a smoother optimisation landscape. The coefficient trades exploration against commitment.",
            },
            {
                "q": "Policy gradient vs Q-learning - when do you use which?",
                "a": "Policy gradient for continuous or high-dimensional actions and stochastic policies; Q-learning for discrete actions where off-policy reuse is valuable. Actor-critic combines a learned value baseline with a policy, which is why PPO and RLHF use it.",
            },
        ],
        "spoken_answer": (
            "Policy gradients optimise the policy directly: sample actions from pi, weight the "
            "gradient of the log-probability by the return, and take an ascent step. It is unbiased "
            "but noisy, so the baseline matters - subtracting a value estimate leaves the "
            "expectation unchanged because the expected log-policy gradient is zero, and cuts "
            "variance. In the demo a softmax bandit converges from mean reward 0.75 to 0.96, with "
            "the best arm at 0.985 probability. The practical failure is collapse: a few lucky "
            "early rewards or a mis-signed update push all the mass onto one arm. I normalise "
            "advantages, add entropy, check that the gradient sums to zero across arms, and average "
            "seeds. When variance still dominates I move to actor-critic or PPO, and for a pure "
            "bandit I would use UCB or Thompson sampling instead."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's rl-policy-gradient snippet is a REINFORCE bandit with seed 2 that prints every 50 episodes. Why does the update touch all three logits, not just the chosen arm?",
                "a": "Softmax couples them: the gradient for the chosen arm is 1 - p_a and for the others -p_i, which is the direction that increases the chosen probability while decreasing the rest. Updating only the chosen arm would leave the normalisation inconsistent with the sampled distribution.",
            },
            {
                "q": "Why is a coarse printout every 50 episodes honest for a stochastic algorithm?",
                "a": "Single-episode values are noise; the distribution moves slowly. Printing every 50 shows the trend and keeps the output readable, and the final claim is about the probability vector and the best arm, not about one lucky reward.",
            },
            {
                "q": "app/coach/content/extended.py's rl-policy-gradient entry calls high variance the central difficulty and suggests normalising advantages per batch. What does that normalisation change?",
                "a": "It rescales the advantage batch to zero mean and unit variance, adapting the effective step size to the reward scale. It is a variance-reduction heuristic: in expectation it does not change the estimator, but on a finite batch it changes which episodes dominate the update.",
            },
            {
                "q": "app/apply/policy.py maps a URL, score and eligibility to an automation workflow. It is called a policy - how is it different from an RL policy?",
                "a": "Both map state to action, but this one is a hand-written deterministic rule table with hard gates - no parameters, no sampling, no reward. An RL policy is a parameterised distribution updated by returns. The shared word carries the right intuition (state -> action) and the wrong assumption (that it learns).",
            },
            {
                "q": "app/coach/evaluation.py weights rubric dimensions and app/coach/content/answer_eval_set.py holds a labelled pass condition. If you learned the judge's weights from human feedback, what would be the policy, the reward, and the evaluation risk?",
                "a": "The policy would be how the judge maps an answer to a score, the reward the human rating, and the risk reward hacking: tuning until the calibration set passes makes that set stop being an estimate - the same failure as overfitting a policy to one seed. A held-out answer set is the RL analogue of a test set.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the baseline and compare the final probabilities. "
            "Then change the best arm's reward to 0.3 and explain what the policy does now. "
            "Finally introduce the classic bug - apply the chosen-arm gradient to every arm - and "
            "check that the gradient no longer sums to zero."
        ),
        "common_errors": [
            "Using the return as if it were a supervised label.",
            "Forgetting the baseline and blaming the learning rate for the variance.",
            "Applying the chosen-arm gradient to every arm.",
            "Concluding from one seed.",
            "Adding an entropy bonus so large the policy never commits.",
        ],
        "modifications": [
            "Remove the baseline and compare the final probabilities.",
            "Normalise advantages per episode and compare.",
            "Add an entropy bonus and print the entropy over time.",
            "Change the reward noise from 0.05 to 0.5 and see how the curve changes.",
            "Run with three seeds and print the best arm for each.",
        ],
        "challenge": (
            "Replace the bandit with a two-state chain where the reward is only observed at the end, "
            "and show that the return-to-go weighting changes the update compared with using the "
            "final reward for every step."
        ),
        "interview": [
            {"q": "Derive the policy gradient and explain the baseline.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is REINFORCE high variance and how do you reduce it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you use PPO instead of vanilla policy gradient?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
}
