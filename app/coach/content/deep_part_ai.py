"""Deep-topic blueprints, batch AI: machine learning, deep learning, NLP,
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
    "ml-overfitting": {
        "depth": "full",
        "intro": (
            "In one sentence: overfitting is a small training error with a much larger "
            "validation error - the model learned the sample instead of the signal - while "
            "underfitting is a large error on both. This lesson covers the mechanism, the "
            "learning-curve diagnosis, working polynomial code that makes the test error "
            "explode, a leakage story and the follow-ups."
        ),
        "what": (
            "Overfitting is the gap between empirical risk - the average loss on the rows "
            "you fitted - and generalisation error on unseen rows from the same "
            "distribution. A high-capacity model can drive training error to zero by "
            "memorising noise; an underfitting model cannot even fit the training rows. The "
            "diagnostic is never one number: it is the pair (training error, validation "
            "error) and the gap between them."
        ),
        "why": (
            "Every model-selection decision - features, depth, regularisation strength, "
            "early stopping - is made on evidence, and training error is not evidence: it "
            "improves monotonically as capacity grows, so it can never tell you when to "
            "stop. Validation error is the honest estimate, and the train/validation gap "
            "splits the two failure modes: a large gap means variance, a large common "
            "error means bias. Fixing the wrong one wastes weeks."
        ),
        "where": [
            "A deep decision tree with 99% train and 62% validation accuracy",
            "A polynomial regression that threads every training point",
            "Fine-tuning a large model on a few hundred labelled examples",
            "Feature selection run on the full dataset before splitting",
            "Early stopping on a boosted model",
            "A judge or prompt tuned until it passes one labelled answer set",
        ],
        "how": [
            "Split first: train, validation, and a test set that is touched once.",
            "Fit on train and record training error; score on validation without fitting.",
            "Read the pair: train low + validation high = variance (overfitting); both high = bias (underfitting).",
            "Plot learning curves (error vs number of training rows) to see whether more data would help.",
            "Plot validation curves (error vs a hyperparameter) to find the capacity sweet spot.",
            "For overfitting: more data, augmentation, a simpler model, L1/L2, dropout, early stopping, feature selection, ensembling.",
            "For underfitting: richer features, more capacity, less regularisation, longer training.",
            "Re-measure on the same validation scheme after each change; confirm on test only at the end.",
        ],
        "tradeoffs": [
            "Capacity vs data: more parameters can fit more signal and more noise; the ratio matters more than either number alone.",
            "Regularisation strength: too little overfits, too much underfits - it is a tuned hyperparameter, not a switch.",
            "Early stopping is cheap regularisation, but it needs a clean validation set and a patience setting.",
            "Feature selection reduces variance but can discard weak genuine signal, and leaks if done outside the cross-validation loop.",
            "A single split is cheap but noisy; k-fold is stable but k times more expensive.",
            "More data reduces variance but cannot fix bias or distribution shift.",
            "Validation error is itself an estimate: on a small validation set its variance can exceed the effect you are tuning.",
        ],
        "architecture": [
            "data: train / validation / test, split before any preprocessing that learns from data",
            "fit: model on train only; never on validation",
            "diagnose: (train error, validation error) -> gap -> variance; both high -> bias",
            "curves: learning curve for data, validation curve for capacity",
            "remedy: change capacity, regularisation or data; re-measure on the same scheme",
            "final: one test number, reported with its uncertainty",
        ],
        "worked_example": (
            "The lesson fits polynomials of degree 1, 3 and 11 to 12 training points and "
            "scores 12 held-out points. Degree 1 has 2 parameters: train 0.0554 and test "
            "0.0406 - large on both, the underfitting signature. Degree 3 (4 parameters) "
            "lowers train to 0.0502 and test to 0.0361. Degree 11 has 12 parameters for 12 "
            "training points: it interpolates them, train collapses to 0.0004, and between "
            "the points the polynomial swings so wildly that test error explodes to "
            "2303.3465. Same data, same split - only capacity changed."
        ),
        "skeleton": """import math

# 24 samples: a smooth signal plus a fast nuisance term; even rows train, odd rows test.
X = [i * 0.04 for i in range(24)]
Y = [math.sin(2 * x) + 0.3 * math.sin(37 * x) for x in X]
train = [(x, y) for i, (x, y) in enumerate(zip(X, Y)) if i % 2 == 0]
test = [(x, y) for i, (x, y) in enumerate(zip(X, Y)) if i % 2 == 1]

def solve(A, b):
    # TODO: Gaussian elimination with partial pivoting
    ...

def fit(rows, degree):
    # TODO: build the Vandermonde matrix, form the normal equations, solve
    ...

def mse(rows, coef):
    # TODO: mean squared error of the polynomial on these rows
    ...

for degree in (1, 3, 11):
    # TODO: print degree, parameter count, train MSE and test MSE
    ...
""",
        "implementation": """import math

# 24 samples: a smooth signal plus a fast nuisance term; even rows train, odd rows test.
X = [i * 0.04 for i in range(24)]
Y = [math.sin(2 * x) + 0.3 * math.sin(37 * x) for x in X]
train = [(x, y) for i, (x, y) in enumerate(zip(X, Y)) if i % 2 == 0]
test = [(x, y) for i, (x, y) in enumerate(zip(X, Y)) if i % 2 == 1]


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[pivot] = M[pivot], M[col]
        for r in range(n):
            if r != col:
                factor = M[r][col] / M[col][col]
                for c in range(col, n + 1):
                    M[r][c] -= factor * M[col][c]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(rows, degree):
    V = [[x ** p for p in range(degree + 1)] for x, _ in rows]
    y = [target for _, target in rows]
    A = [[sum(v[a] * v[b] for v in V) for b in range(degree + 1)] for a in range(degree + 1)]
    rhs = [sum(v[a] * target for v, target in zip(V, y)) for a in range(degree + 1)]
    return solve(A, rhs)


def mse(rows, coef):
    errors = [sum(c * x ** p for p, c in enumerate(coef)) - y for x, y in rows]
    return sum(e * e for e in errors) / len(errors)


for degree in (1, 3, 11):
    coef = fit(train, degree)
    print(f"degree {degree}: params={degree + 1} train={mse(train, coef):.4f} test={mse(test, coef):.4f}")""",
        "line_notes": [
            "The split happens before anything is fitted: `train` and `test` are fixed lists, and the model never sees `test`.",
            "`params=degree + 1` is the capacity: the number of coefficients, including the intercept.",
            "The Vandermonde row `[1, x, x**2, ...]` turns a polynomial fit into ordinary least squares.",
            "The normal equations `(V^T V) c = V^T y` are solved directly here; a library would use QR or SVD for stability.",
            "`mse` is computed on rows the coefficients were not fitted on - that is the only difference between the two columns.",
            "The 37x term is a fast nuisance component: at this sampling rate it behaves like noise, and degree 11 fits it exactly between samples.",
        ],
        "expected_output": """degree 1: params=2 train=0.0554 test=0.0406
degree 3: params=4 train=0.0502 test=0.0361
degree 11: params=12 train=0.0004 test=2303.3465""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A boosted churn model reports 0.99 training accuracy and 0.62 validation "
            "accuracy, and someone proposes deeper trees. First check the split, because a "
            "suspicious gap can be a broken validation setup: duplicate rows across the "
            "split, the same customer on both sides, target-derived columns such as "
            "'cancelled_at', or a scaler/encoder fitted on all data before splitting. Print "
            "the overlap of ids between train and validation and the list of features whose "
            "correlation with the target is implausibly high. Only if the split is clean do "
            "you treat it as variance: reduce depth or raise min_samples_leaf, add L2, use "
            "early stopping on the validation set. Then compare the train and validation "
            "feature distributions - a persistent gap that regularisation does not move is "
            "distribution shift, not overfitting. Re-measure the same fold after each change."
        ),
        "followups": [
            {
                "q": "How do you distinguish overfitting from distribution shift?",
                "a": "Overfitting is a gap on validation data drawn from the same distribution; shift is a drop on data drawn differently. Check by comparing feature and label distributions between the two sets, and by splitting by time or entity. Regularisation helps the first and can hurt the second.",
            },
            {
                "q": "Why does adding data help variance but not bias?",
                "a": "More samples average out the model's dependence on any particular draw, so variance falls. The hypothesis class is unchanged, so if it cannot represent the true function, the bias remains. A high-bias model needs better features or more capacity, not more rows.",
            },
            {
                "q": "What does a learning curve show?",
                "a": "Training and validation error as a function of training-set size. Curves that converge to a high error indicate bias; a persistent wide gap indicates variance. If validation error is still falling at the largest size, more data is the fix; if it plateaus with a gap, capacity or regularisation is.",
            },
            {
                "q": "Why is one train/test split not enough?",
                "a": "The estimate has high variance: a lucky or unlucky split can change the conclusion. Cross-validation averages over folds, and stratified, grouped or time-series folds are needed when rows are not i.i.d. The test set is for the final report, not for choosing between models.",
            },
            {
                "q": "Does regularisation always improve generalisation?",
                "a": "No. It constrains the model, which trades bias for variance: too much and you underfit. It helps when the prior it encodes is right (smoothness, sparsity) and hurts when the signal needs the flexibility it removes. Tune its strength on validation data.",
            },
        ],
        "spoken_answer": (
            "Overfitting is when training error is low but validation error is high: the "
            "model memorised the sample, including its noise. Underfitting is when both are "
            "high: the model cannot represent the signal. I diagnose with the pair of "
            "numbers and a learning curve, not with training accuracy alone. Then I check "
            "the split for leakage before blaming variance, because a broken validation set "
            "produces exactly the same symptom. If it is real variance, I add data, "
            "regularise, reduce capacity or use early stopping; if it is bias, I add "
            "features or capacity. Regularisation is a tuned trade-off, not a guarantee. "
            "Finally I confirm on a test set I did not tune on."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/machine_learning.py's ml-overfitting-diagnose question gives 98% train / 64% validation. Why is the first remedy to check the split rather than to reduce capacity?",
                "a": "Because a gap that large can be produced by leakage - duplicate rows, a post-outcome feature, preprocessing fitted before the split - and regularising would hide the bug instead of fixing it. The authored answer lists confirming the split and leakage before tuning. Only a clean split turns the gap into a variance problem.",
            },
            {
                "q": "app/domain/scoring.py weights six components with fixed defaults (skills 0.30, education 0.15, experience 0.15, projects 0.20, location 0.10, opportunity 0.10). Is that overfitting?",
                "a": "No - nothing was fitted, so the risk is the opposite: high bias from hand-set priors. If someone tuned those weights on a few dozen labelled outcomes they would overfit; then the defaults would act as regularisation and cross-validation would be the honest way to choose the weights. The thresholds (85 to autosubmit, 70 to prepare) have the same status: policy, not learned parameters.",
            },
            {
                "q": "app/coach/evaluation.py scores answers with fixed weights (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10). What would overfitting look like there?",
                "a": "Tuning prompts or weights until they pass one labelled answer set. The calibration set in app/coach/content/answer_eval_set.py is meant to be the held-out evidence - if you iterate against it, its pass condition stops being an estimate. Keep a separate set for tuning and one for final checking.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py requires every correct answer to score above every wrong, keyword-dump and too-short answer. Why is that margin better than average accuracy?",
                "a": "An average hides a judge that ranks a fluent wrong answer above a correct one; the margin condition forces the ranking to be right across the whole set. It is also harder to satisfy by luck and closer to the production decision, which is a comparison, not a mean.",
            },
            {
                "q": "app/coach/content/machine_learning.py's ml-cross-validation topic warns that random folds leak on time-series and grouped data. How does that relate to overfitting?",
                "a": "Leakage makes validation error optimistic, so a memorising model looks like it generalises. GroupKFold by customer or TimeSeriesSplit by date gives the honest estimate; only then can a train/validation gap be attributed to variance rather than to rows of the same entity appearing on both sides.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the 0.3 * math.sin(37 * x) term "
            "and re-run: explain why degree 11 stops exploding. Restore it and swap the split "
            "so test uses the even rows - does the conclusion change?"
        ),
        "common_errors": [
            "Judging a model by its training error.",
            "Tuning hyperparameters on the test set.",
            "Adding features to fix a variance problem.",
            "Regularising before checking for leakage.",
            "Trusting one split with a small validation set.",
        ],
        "modifications": [
            "Remove the fast nuisance term and compare all three degrees.",
            "Swap which rows are train and which are test.",
            "Add degree 5 and find where test error starts to grow.",
            "Standardise x before the fit and see whether the degree-11 blow-up shrinks.",
        ],
        "challenge": (
            "Build the learning-curve version: for training sizes 6 to 12, record train and "
            "test MSE at degree 11, then decide from the curve whether more data or less "
            "capacity is the right fix."
        ),
        "interview": [
            {"q": "How do you diagnose overfitting?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Overfitting or distribution shift - how do you tell?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you prefer a simpler model?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-perceptron": {
        "depth": "full",
        "intro": (
            "In one sentence: a perceptron is a weighted sum plus a step - a linear "
            "classifier - and stacking those units with non-linear activations is what makes "
            "a network more than a single line. This lesson covers the mechanism, the "
            "convergence guarantee and its limit, working code where AND and OR converge "
            "but XOR cannot, a debugging story and the follow-ups."
        ),
        "what": (
            "The simplest neuron: y = step(w . x + b). The weights w and the bias b define a "
            "hyperplane; the step reports which side of it the input is on. The perceptron "
            "learning rule moves that plane after every mistake: w += error * x, b += error. "
            "A multi-layer perceptron is many such units arranged in layers, with a "
            "non-linear activation between them."
        ),
        "why": (
            "It is the atom of deep learning and it exposes the limit that motivates depth: "
            "one unit can only separate linearly separable classes. AND and OR are "
            "separable; XOR is not, and no amount of training fixes that for a single unit. "
            "Understanding exactly why is the difference between 'stack more layers' as a "
            "slogan and as a mechanism."
        ),
        "where": [
            "Binary linear classifiers and their baselines",
            "The unit inside every multi-layer perceptron",
            "Historical basis of neural networks",
            "A sanity check on a deeper model's first layer",
            "Threshold logic in rule engines and scoring gates",
        ],
        "how": [
            "Compute z = w . x + b.",
            "Apply the step: 1 if z >= 0 else 0.",
            "Compare with the label: error = y - prediction.",
            "On a mistake update w += error * x and b += error.",
            "Iterate over the data; if the data is linearly separable the rule makes finitely many mistakes and converges.",
            "If it never converges, the data is not separable in this feature space - add features or a hidden layer.",
        ],
        "tradeoffs": [
            "The step is not differentiable, so it cannot be trained by gradient descent - that is why sigmoid and ReLU replace it.",
            "The perceptron rule converges only for linearly separable data; on XOR it cycles forever.",
            "Margin matters: the plane may separate the data while sitting arbitrarily close to a class; an SVM maximises the margin instead.",
            "The bias shifts the boundary; without it every plane must pass through the origin.",
            "One unit gives one boundary; depth composes boundaries into regions, at the cost of training complexity.",
            "Averaging (or the pocket variant) stabilises the rule when the data is not separable, but it is no longer exact.",
        ],
        "architecture": [
            "input x -> linear z = w . x + b -> step -> prediction",
            "error -> update w, b -> new hyperplane",
            "stack: many units -> hidden layer; activation between layers -> non-linear regions",
        ],
        "worked_example": (
            "The lesson trains the same perceptron on AND, OR and XOR for ten epochs. AND "
            "ends at w=[2.0, 1.0], b=-3.0 with zero errors - the plane x1*2 + x2 - 3 is only "
            "positive at (1, 1). OR ends at w=[1.0, 1.0], b=-1.0, also zero errors. XOR ends "
            "at w=[-1.0, 0.0], b=0.0 with predictions [1, 1, 0, 0] against a target of "
            "[0, 1, 1, 0]: two errors, and it has simply learned to split on x0 - no line can "
            "do better, because the positive examples are diagonal."
        ),
        "skeleton": """X = [(0, 0), (0, 1), (1, 0), (1, 1)]

def train(data, labels, epochs=10):
    # TODO: initialise w and b, loop, update on each mistake
    ...

for name, labels in [("AND", [0, 0, 0, 1]), ("OR", [0, 1, 1, 1]), ("XOR", [0, 1, 1, 0])]:
    # TODO: train, predict, count errors, print
    ...
""",
        "implementation": """X = [(0, 0), (0, 1), (1, 0), (1, 1)]


def train(data, labels, epochs=10):
    w, b = [0.0, 0.0], 0.0
    for _ in range(epochs):
        for x, label in zip(data, labels):
            prediction = 1 if w[0] * x[0] + w[1] * x[1] + b >= 0 else 0
            error = label - prediction
            w[0] += error * x[0]
            w[1] += error * x[1]
            b += error
    return w, b


for name, labels in [("AND", [0, 0, 0, 1]), ("OR", [0, 1, 1, 1]), ("XOR", [0, 1, 1, 0])]:
    w, b = train(X, labels)
    predictions = [1 if w[0] * x[0] + w[1] * x[1] + b >= 0 else 0 for x in X]
    errors = sum(p != t for p, t in zip(predictions, labels))
    print(f"{name}: w={w} b={b} predictions={predictions} target={labels} errors={errors}")""",
        "line_notes": [
            "`w . x + b >= 0` is the hyperplane test; the `>= 0` tie rule is a convention that must be consistent.",
            "`error = label - prediction` is 0, +1 or -1: only mistakes update anything.",
            "The update moves the plane towards the misclassified point; the step size is effectively 1.",
            "The same loop is run for all three problems - only the labels change, which is the point.",
            "AND and OR reach zero errors; XOR cannot, and the two remaining errors are the proof.",
            "`w=[-1, 0]` means the XOR model ignores x1 entirely and splits on x0 - the best a single line can do.",
        ],
        "expected_output": """AND: w=[2.0, 1.0] b=-3.0 predictions=[0, 0, 0, 1] target=[0, 0, 0, 1] errors=0
OR: w=[1.0, 1.0] b=-1.0 predictions=[0, 1, 1, 1] target=[0, 1, 1, 1] errors=0
XOR: w=[-1.0, 0.0] b=0.0 predictions=[1, 1, 0, 0] target=[0, 1, 1, 0] errors=2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A perceptron that 'almost works' usually has a mundane bug, not a learning "
            "problem. First print the errors per epoch: if they never reach zero on AND, "
            "check the label encoding (1/2 instead of 0/1 makes every error positive and the "
            "weights diverge), check that the bias is actually updated, and check that the "
            "features are not on wildly different scales - a large feature dominates the "
            "update and the plane oscillates. If errors oscillate between two values, the "
            "data may not be separable: stop tuning and test separability by adding the "
            "product feature x0*x1; if it then converges, the original space was the "
            "problem. Print the weights and the predictions together after every epoch - the "
            "first epoch where a point flips is usually the clue."
        ),
        "followups": [
            {
                "q": "Why does XOR break a single perceptron?",
                "a": "It is not linearly separable. Suppose a line w0*x0 + w1*x1 + b separates the classes: from (0,0) -> 0 and (1,1) -> 0 you get b < 0 and w0 + w1 + b < 0; from (1,0) -> 1 and (0,1) -> 1 you get w0 + b >= 0 and w1 + b >= 0. Adding the last two gives w0 + w1 + 2b >= 0, while the first two give w0 + w1 + 2b < 0 - a contradiction.",
            },
            {
                "q": "What does adding one hidden layer buy you?",
                "a": "Composition: each hidden unit draws a line, and the output unit combines those lines into regions. XOR becomes two lines - 'x0 or x1' minus 'x0 and x1'. With a non-linear activation and enough units, a one-hidden-layer network can approximate any continuous function on a compact set.",
            },
            {
                "q": "Why replace the step with sigmoid or ReLU?",
                "a": "The step has zero derivative almost everywhere, so gradient descent gets no direction. Sigmoid is smooth and squashes to (0, 1); ReLU keeps a constant gradient for positive inputs and avoids saturation. Both make backpropagation possible, at the cost of losing the clean 0/1 semantics.",
            },
            {
                "q": "Does the perceptron converge for any data?",
                "a": "No. The convergence theorem needs linear separability: with a positive margin the number of mistakes is bounded by (R/margin)^2. On non-separable data the rule can cycle forever - the pocket algorithm (keep the best weights seen) or averaging is the pragmatic fix.",
            },
            {
                "q": "What is the role of the bias?",
                "a": "It shifts the hyperplane away from the origin. Without it every boundary passes through the origin, so AND (which needs a negative threshold) cannot be represented - the model class, not the optimiser, is the limit.",
            },
        ],
        "spoken_answer": (
            "A perceptron is the simplest neuron: a weighted sum of the inputs plus a bias, "
            "passed through a step function. It is a linear classifier, and its learning "
            "rule only updates on mistakes. If the data is linearly separable, it provably "
            "converges in a finite number of mistakes; if it is not, it cycles. XOR is the "
            "canonical non-separable problem, so a single unit cannot solve it no matter how "
            "long it trains - which is exactly why we stack units with non-linear "
            "activations. The step is also non-differentiable, so in practice it is replaced "
            "by sigmoid or ReLU and trained with gradient descent. I think of the perceptron "
            "as the unit, and depth as the thing that turns one line into a region."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py computes total = sum(component * weight) / total_weight * 100. In perceptron terms, what is that?",
                "a": "Exactly the linear part: a weighted sum of six inputs. The band thresholds (85 to autosubmit, 70 to prepare) and the eligibility branches play the role of the step. The difference is that the weights are hand-set in preferences rather than learned, so it is a perceptron with fixed weights.",
            },
            {
                "q": "app/apply/policy.py decide_workflow returns manual, assisted or automated from score, eligibility, verification and platform policy. Is that a neuron?",
                "a": "It is a step function over several inputs with hard gates - the decision part of a perceptron, hand-written. It shows both the strength (auditable, deterministic) and the limit (the boundary is fixed by rules, not fitted from outcomes).",
            },
            {
                "q": "The dl-perceptron snippet in app/coach/content/mentor_code_ml.py trains on AND and prints weights and predictions. What does it not show?",
                "a": "The failure case. AND converges, so the snippet looks like the perceptron always works; the XOR run in my lesson is the missing half of the story, and it is the half that motivates hidden layers.",
            },
            {
                "q": "app/coach/content/extended.py's dl-perceptron entry says depth composes non-linear features. What is the one-line reason?",
                "a": "Without an activation between layers, two stacked linear maps are still one linear map - the composition collapses. The activation is what keeps the second layer able to carve regions rather than just rotate a line.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py also has a dl-activation snippet comparing ReLU, leaky ReLU, sigmoid and tanh. How does that connect?",
                "a": "Those are the differentiable replacements for the step: the perceptron's decision rule without the zero gradient. The snippet even prints the sigmoid derivative at 0 - the quantity backpropagation needs and the step cannot provide.",
            },
        ],
        "exercise": (
            "Small step: run the code, then set epochs=100 for XOR and confirm the errors stay "
            "at 2. Finally add the feature x0*x1 to each input and retrain: XOR becomes "
            "separable and the perceptron converges."
        ),
        "common_errors": [
            "Forgetting the bias term.",
            "Pairing the step function with gradient descent.",
            "Expecting convergence on non-separable data.",
            "Encoding labels as 1/2 instead of 0/1.",
            "Judging the model by the last epoch instead of the final predictions.",
        ],
        "modifications": [
            "Set epochs=100 and confirm XOR still fails.",
            "Add the product feature x0*x1 and retrain XOR.",
            "Initialise w to [1, 1] and compare AND's final weights.",
            "Remove the bias update and watch AND fail.",
            "Shuffle the order of the four points and see how the final weights change.",
        ],
        "challenge": (
            "Implement a two-layer network by hand for XOR: two perceptrons in a hidden "
            "layer plus one output unit, choose the weights yourself, and print the decision "
            "region on a 5x5 grid of inputs."
        ),
        "interview": [
            {"q": "Why can a single perceptron not solve XOR?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What changes when you add a hidden layer?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is the bias term necessary?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-bag-of-words": {
        "depth": "full",
        "intro": (
            "In one sentence: bag of words throws away order and keeps counts - a document "
            "becomes a vector over a fixed vocabulary - and the lesson is what that loses. "
            "This covers the mechanism, the sparsity and stopword trade-offs, working code "
            "where 'dog bites man' and 'man bites dog' are identical vectors, a vocabulary "
            "bug and the follow-ups."
        ),
        "what": (
            "Bag of words (BoW) represents a document by the counts of tokens from a "
            "vocabulary: a sparse vector of length |V|. Variants use binary presence, "
            "normalised counts, or n-grams instead of single tokens. It is a representation, "
            "not a model - it is paired with Naive Bayes, logistic regression, or a cosine "
            "index."
        ),
        "why": (
            "It is the cheapest strong baseline for classification and retrieval, it is "
            "interpretable (each dimension is a word), and its failure modes - order "
            "blindness, sparsity, stopwords dominating similarity - are exactly what later "
            "models were invented to fix. If a transformer does not beat BoW on your task, "
            "the problem is usually data, not the model."
        ),
        "where": [
            "Spam and topic classification baselines",
            "Keyword search and filters",
            "Document similarity where speed matters",
            "Feature input to linear models",
            "Deduplication by shingles",
            "A sanity-check baseline before embeddings",
        ],
        "how": [
            "Tokenise and normalise: lowercase, strip punctuation, maybe stem.",
            "Build the vocabulary from training documents only.",
            "Count tokens per document into a vector (or use binary presence).",
            "Optionally add n-grams to recover some local order.",
            "Optionally drop stopwords and prune rare or very frequent terms.",
            "Normalise (L2) before cosine so document length does not dominate.",
            "Feed to a linear classifier, or compare vectors with cosine.",
        ],
        "tradeoffs": [
            "Vocabulary size vs coverage: a larger vocabulary is more precise but sparse and memory-hungry.",
            "Counts vs binary: counts weigh repetition; binary stops one repeated word from dominating.",
            "Unigrams vs n-grams: bigrams recover 'not good' vs 'good' but multiply the dimensions.",
            "Stopword removal reduces noise but destroys examples like 'to be or not to be'.",
            "L2 normalisation changes nearest neighbours: without it a long document is similar to everything.",
            "Sparsity: most cells are zero, which is why dense embeddings win once data is plentiful.",
            "No semantics: 'car' and 'automobile' are orthogonal.",
        ],
        "architecture": [
            "corpus -> tokeniser -> vocabulary (fit on train only) -> document-term matrix",
            "matrix -> normaliser -> linear model or cosine index",
            "query -> the same tokeniser and vocabulary -> vector -> score",
        ],
        "worked_example": (
            "Three short documents give a vocabulary of eight words. 'dog bites man' and "
            "'man bites dog' map to the same vector [1, 1, 1], so their cosine is exactly "
            "1.0 - perfect similarity for opposite meanings. Adding bigrams breaks the tie: "
            "the first has ('dog', 'bites') and ('bites', 'man'), the second has ('man', "
            "'bites') and ('bites', 'dog'). And the two 'the ... sat on the ...' documents "
            "score 0.75 despite sharing almost no content, because the function words "
            "dominate the vector."
        ),
        "skeleton": """from collections import Counter
from math import sqrt

docs = ["the cat sat on the mat", "the dog sat on the log", "the cat chased the dog"]

def vector(doc, vocab):
    # TODO: counts in vocabulary order
    ...

def cosine(a, b):
    # TODO: dot product over the product of norms
    ...

vocab = sorted({word for doc in docs for word in doc.split()})
# TODO: print the vocabulary size, each document's vector
# TODO: show that "dog bites man" and "man bites dog" have the same vector
# TODO: compare bigrams and pairwise cosines
""",
        "implementation": """from collections import Counter
from math import sqrt

docs = ["the cat sat on the mat", "the dog sat on the log", "the cat chased the dog"]


def vector(doc, vocab):
    counts = Counter(doc.split())
    return [counts[word] for word in vocab]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm = sqrt(sum(x * x for x in a)) * sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


vocab = sorted({word for doc in docs for word in doc.split()})
print("vocab size:", len(vocab))
for doc in docs:
    print(vector(doc, vocab), "<-", doc)

# Order-blindness: identical counts, opposite meaning.
a, b = "dog bites man", "man bites dog"
pair_vocab = sorted(set(a.split()) | set(b.split()))
print("same bag:", vector(a, pair_vocab) == vector(b, pair_vocab), vector(a, pair_vocab))
print("cosine:", round(cosine(vector(a, pair_vocab), vector(b, pair_vocab)), 3))


def bigrams(doc):
    words = doc.split()
    return Counter(zip(words, words[1:]))


print("unigrams equal, bigrams equal?", bigrams(a) == bigrams(b))
print("bigrams a:", sorted(bigrams(a)), "b:", sorted(bigrams(b)))

for i in range(len(docs)):
    for j in range(i + 1, len(docs)):
        print(i, j, round(cosine(vector(docs[i], vocab), vector(docs[j], vocab)), 3))""",
        "line_notes": [
            "The vocabulary is a single global list; every document is expressed in that same coordinate system.",
            "`Counter` makes counting one pass; the vector is just a lookup in vocabulary order.",
            "`cosine` divides by both norms, so only the angle matters - document length drops out.",
            "The permutation pair is the shortest proof that the representation is order-blind.",
            "Bigram counters are compared directly: the words are identical, the pairs are not.",
            "The pairwise loop shows the stopword problem: 0.75 similarity from 'the', 'sat', 'on'.",
        ],
        "expected_output": """vocab size: 8
[1, 0, 0, 0, 1, 1, 1, 2] <- the cat sat on the mat
[0, 0, 1, 1, 0, 1, 1, 2] <- the dog sat on the log
[1, 1, 1, 0, 0, 0, 0, 2] <- the cat chased the dog
same bag: True [1, 1, 1]
cosine: 1.0
unigrams equal, bigrams equal? False
bigrams a: [('bites', 'man'), ('dog', 'bites')] b: [('bites', 'dog'), ('man', 'bites')]
0 1 0.75
0 2 0.668
1 2 0.668""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A text classifier works in a notebook and produces garbage after deployment. "
            "The usual cause is a separately fitted vectoriser: training used one vocabulary "
            "and the service builds another, so column 7 means a different word on each "
            "side. Diagnose by saving and comparing the vocabulary length and the first ten "
            "terms, and by asserting that the exact fitted object is used at serving time. "
            "The second suspect is normalisation drift - a stopword list or lowercasing that "
            "changed between fit and predict - and the third is tokenisation mismatch "
            "(punctuation attached at serving). Fix by serialising the whole pipeline "
            "(vectoriser plus model) as one artifact and testing it on raw strings, not "
            "pre-vectorised arrays."
        ),
        "followups": [
            {
                "q": "Why is cosine 1.0 for 'dog bites man' and 'man bites dog'?",
                "a": "Because the vectors are identical: each word appears once in each document. Cosine measures the angle between count vectors, and the angle is zero. The representation has nowhere to store order.",
            },
            {
                "q": "How do n-grams help, and what do they cost?",
                "a": "Bigrams encode adjacency, so 'not good' becomes a distinct feature from 'good', and the two sentences above become distinguishable. The cost is dimensionality: the number of possible n-grams grows combinatorially, so most are rare and the matrix gets sparser - prune by minimum count.",
            },
            {
                "q": "What is the difference between BoW and TF-IDF?",
                "a": "BoW uses raw counts; TF-IDF multiplies term frequency by inverse document frequency, so a word that appears in every document ('the') is downweighted to near zero. TF-IDF is often the better default because it implicitly handles stopwords, but it is still purely lexical.",
            },
            {
                "q": "Why fit the vocabulary on training data only?",
                "a": "Two reasons: fitting on all data leaks test information into the representation and inflates the score, and serving must reproduce exactly the same vocabulary - a stable, saved mapping is the only way to guarantee that.",
            },
            {
                "q": "When would you still choose BoW over an embedding model?",
                "a": "Tiny data, strict latency, interpretability, exact term matching (error codes, product ids), or as a baseline that must be beaten. Embeddings generalise across synonyms but lose exact tokens - hybrid retrieval exists because each is better at something.",
            },
        ],
        "spoken_answer": (
            "Bag of words represents a document by counts over a fixed vocabulary. It "
            "ignores order and grammar, so it is simple, sparse and high-dimensional - but "
            "it is a strong, interpretable baseline for classification and search. The "
            "classic failure is that 'dog bites man' and 'man bites dog' are identical, and "
            "cosine similarity is dominated by stopwords unless you weight or remove them. "
            "Bigrams recover local order at the cost of a much larger vocabulary. In a "
            "pipeline I fit the vocabulary on training data only, L2-normalise before "
            "cosine, and serialise the whole vectoriser with the model so serving matches "
            "training. TF-IDF is the natural next step: same representation, better weights."
        ),
        "project_drill": [
            {
                "q": "app/domain/text.py contains_any matches terms with word-boundary regexes, and its comment mentions 'ai' vs 'email'. Why is that comment about bag-of-words' weakness?",
                "a": "Because a token overlap on substrings is not a token overlap: 'ai' appears inside 'email'. The boundary pattern makes matching token-aware, which is the minimum fix for a lexical bag-of-terms matcher. It still cannot see negation or order - 'no AI experience' matches 'AI'.",
            },
            {
                "q": "app/coach/skills.py extract_skills scans synonym aliases and returns canonical skills. What is the representation it builds, and what does it miss?",
                "a": "A set of canonical terms - a bag of terms over the job text, with synonym groups as the vocabulary. It misses order and context: 'I have never used Python' extracts Python exactly like 'Python expert'. That is acceptable for a coverage heuristic and unacceptable for a claim about capability.",
            },
            {
                "q": "app/coach/skills.py topics_for_skills scores with +2 for an exact skill substring and +1 per keyword overlap. Is that cosine similarity?",
                "a": "No - it is an unnormalised dot product with hand-set weights. Nothing divides by the length of the topic text or the skill list, so long topics with many keywords are systematically favoured. Normalising or using TF-IDF weights would make scores comparable across topics.",
            },
            {
                "q": "The nlp-bag-of-words snippet in app/coach/content/mentor_code_ml.py prints vocabulary and count vectors. What would you add to make it an honest lesson?",
                "a": "The permutation example and a similarity number. A vector alone does not show order blindness; the identical vector for reversed text does. That is why my lesson prints the pair, the cosine, and the bigram counter.",
            },
            {
                "q": "app/coach/content/extended.py describes BoW as 'simple and interpretable, but sparse, high-dimensional and order-blind'. Which of those is a property of the representation and which of the data?",
                "a": "Order blindness is a property of the representation - it is what the model cannot express. Sparsity and dimensionality depend on the vocabulary and corpus: they are consequences, not definitions, and pruning changes them. Keeping the distinction matters when choosing between BoW and embeddings.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a fourth document 'the man the dog the cat' "
            "and find which pair now has the highest cosine - explain it with stopwords. "
            "Finally remove stopwords and recompute the pairwise similarities."
        ),
        "common_errors": [
            "Fitting the vocabulary on train and test together.",
            "Forgetting to normalise before cosine.",
            "Expecting BoW to handle negation.",
            "Building huge n-gram vocabularies without pruning.",
            "Comparing raw counts of different-length documents.",
        ],
        "modifications": [
            "Use binary presence instead of counts.",
            "Add bigrams to the three-document corpus and print the vocabulary size.",
            "Remove stopwords and recompute the pairwise cosines.",
            "Print the top five most frequent terms with Counter.most_common.",
            "L2-normalise the count vectors and confirm cosine is unchanged.",
        ],
        "challenge": (
            "Build a tiny spam classifier with BoW plus hand-written Naive Bayes and report "
            "per-class precision and recall on six labelled messages - then explain why "
            "accuracy alone would be misleading."
        ),
        "interview": [
            {"q": "What does bag of words lose, and why does it still work?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you choose between BoW, TF-IDF and embeddings?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why do stopwords dominate cosine similarity?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-classification": {
        "depth": "full",
        "intro": (
            "In one sentence: an image classifier is a backbone that turns pixels into "
            "features and a head that turns features into per-class scores - and the head's "
            "activation encodes whether the classes are exclusive or independent. This "
            "lesson covers that mechanism, the softmax vs sigmoid decision, working code on "
            "tiny images, per-class evaluation and the follow-ups."
        ),
        "what": (
            "Given an image tensor, predict one label or a set of labels. The backbone "
            "(CNN or vision transformer) extracts spatial features, pooling collapses them, "
            "and a linear head produces one logit per class. Softmax plus cross-entropy for "
            "mutually exclusive classes; sigmoid plus binary cross-entropy per class for "
            "multi-label."
        ),
        "why": (
            "Image classification is the base task of vision and the clearest case where "
            "the output layer is a statement about the problem. Softmax assumes exactly one "
            "class is true and forces the scores to sum to one; if two things can be "
            "present at once, that assumption silently throws one away. Accuracy then hides "
            "the damage - class imbalance and label noise dominate real projects, and "
            "per-class metrics are how you see them."
        ),
        "where": [
            "Product category tagging",
            "Medical image triage",
            "Defect detection on a line",
            "Document type classification",
            "Multi-label tagging of scenes and attributes",
            "The backbone of detection and segmentation",
        ],
        "how": [
            "Represent the image as H x W x C, scaled exactly as the backbone expects.",
            "Backbone: convolutions or attention produce feature maps.",
            "Pool globally or flatten into one feature vector.",
            "Head: a linear layer gives one logit per class.",
            "Softmax for single-label, sigmoid per class for multi-label.",
            "Loss: cross-entropy (class weights if imbalanced) or binary cross-entropy.",
            "Evaluate per class with a confusion matrix; check calibration before thresholds are used for decisions.",
            "Augment training images only, never validation.",
        ],
        "tradeoffs": [
            "Softmax vs sigmoid: exclusivity assumption; softmax forces a competition that multi-label data does not have.",
            "Accuracy vs per-class F1: imbalance lets accuracy flatter the majority class.",
            "Resolution vs cost: higher resolution helps fine-grained classes and costs quadratically.",
            "Transfer vs from scratch: pretrained wins with small data, but preprocessing must match the backbone.",
            "Label noise: a few mislabelled images move a small-data classifier; clean them or use robust losses.",
            "Threshold choice for multi-label: 0.5 is arbitrary - pick it from the precision/recall you need.",
            "Global average pooling vs flatten+FC: pooling removes spatial layout, which is a limitation for fine-grained tasks and a regulariser for coarse ones.",
        ],
        "architecture": [
            "image -> resize/normalise -> backbone -> feature map -> global pool -> head logits",
            "logits -> softmax (single-label) or sigmoid (multi-label) -> loss",
            "train loop -> per-class metrics -> confusion pairs -> error inspection",
            "serving: identical preprocessing, calibrated threshold, monitored input distribution",
        ],
        "worked_example": (
            "The lesson builds 4x4 binary images with a 2x2 block in one quadrant, uses a "
            "2x2 average-pool backbone (four features) and a linear head whose weights are "
            "the class templates. For a top-left block the scores are [1, 0, 0, 0]: softmax "
            "gives [0.48, 0.17, 0.17, 0.17] and picks TL; sigmoid gives [0.73, 0.5, 0.5, "
            "0.5] and also admits only TL. For a block in both TL and BR the scores are [1, "
            "0, 0, 1]: softmax still returns one class (TL, on the tie), while sigmoid returns "
            "both. Over four test cases the exact label-set match is 3/4 for softmax and 4/4 "
            "for sigmoid - the multi-label truth is the case softmax cannot represent."
        ),
        "skeleton": """import math

SIZE = 4
QUADRANTS = {"TL": (0, 0), "TR": (0, 2), "BL": (2, 0), "BR": (2, 2)}
LABELS = list(QUADRANTS)

def image(blocks):
    # TODO: 4x4 grid with a 2x2 bright block per quadrant name
    ...

def pool(img):
    # TODO: 2x2 average pooling -> four features
    ...

def softmax(scores):
    # TODO: stable softmax
    ...

def sigmoid(z):
    ...

# TODO: template head, then compare softmax and sigmoid on single and double blocks
""",
        "implementation": """import math

SIZE = 4
QUADRANTS = {"TL": (0, 0), "TR": (0, 2), "BL": (2, 0), "BR": (2, 2)}
LABELS = list(QUADRANTS)


def image(blocks):
    grid = [[0.0] * SIZE for _ in range(SIZE)]
    for name in blocks:
        r0, c0 = QUADRANTS[name]
        for r in range(r0, r0 + 2):
            for c in range(c0, c0 + 2):
                grid[r][c] = 1.0
    return grid


def pool(img):
    # Backbone: 2x2 average pooling turns 16 pixels into 4 features.
    return [sum(img[r][c] for r in rows for c in cols) / 4
            for rows in ((0, 1), (2, 3)) for cols in ((0, 1), (2, 3))]


TEMPLATES = {label: pool(image([label])) for label in LABELS}


def logits(vec):
    # Head: one linear unit per class, weights = that class's template.
    return [sum(a * b for a, b in zip(vec, TEMPLATES[label])) for label in LABELS]


def softmax(scores):
    top = max(scores)
    exps = [math.exp(z - top) for z in scores]
    return [e / sum(exps) for e in exps]


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


for blocks in (["TL"], ["TR"], ["TL", "BR"]):
    vec = pool(image(blocks))
    scores = logits(vec)
    probs = softmax(scores)
    independent = [label for label, z in zip(LABELS, scores) if sigmoid(z) > 0.5]
    print(blocks, "features:", vec)
    print("  scores:", scores)
    print("  softmax:", [round(p, 2) for p in probs], "-> argmax", LABELS[probs.index(max(probs))])
    print("  sigmoid:", [round(sigmoid(z), 2) for z in scores], "-> labels", independent)

# The same scores under the two heads, judged by exact label-set match.
tests = [(["TL"], {"TL"}), (["TR"], {"TR"}), (["BR"], {"BR"}), (["TL", "BR"], {"TL", "BR"})]
soft_hits = multi_hits = 0
for blocks, truth in tests:
    scores = logits(pool(image(blocks)))
    probs = softmax(scores)
    single = {LABELS[probs.index(max(probs))]}
    multi = {label for label, z in zip(LABELS, scores) if sigmoid(z) > 0.5}
    soft_hits += single == truth
    multi_hits += multi == truth
    print("truth", sorted(truth), "-> softmax", sorted(single), "| sigmoid", sorted(multi))
print(f"exact match: softmax={soft_hits}/{len(tests)} sigmoid={multi_hits}/{len(tests)}")""",
        "line_notes": [
            "`pool` is the backbone in miniature: it compresses 16 pixels into 4 location-aware features.",
            "The head is linear with template weights - the simplest classifier on top of features.",
            "`softmax` subtracts the max before exponentiating: the same result, without overflow.",
            "Softmax normalises across classes, so a strong TL suppresses BR even when both are present.",
            "Sigmoid applies to each logit independently: two classes can both be above the threshold.",
            "The final exact-match count is judged on label sets, not on the argmax - which is why softmax loses one.",
        ],
        "expected_output": """['TL'] features: [1.0, 0.0, 0.0, 0.0]
  scores: [1.0, 0.0, 0.0, 0.0]
  softmax: [0.48, 0.17, 0.17, 0.17] -> argmax TL
  sigmoid: [0.73, 0.5, 0.5, 0.5] -> labels ['TL']
['TR'] features: [0.0, 1.0, 0.0, 0.0]
  scores: [0.0, 1.0, 0.0, 0.0]
  softmax: [0.17, 0.48, 0.17, 0.17] -> argmax TR
  sigmoid: [0.5, 0.73, 0.5, 0.5] -> labels ['TR']
['TL', 'BR'] features: [1.0, 0.0, 0.0, 1.0]
  scores: [1.0, 0.0, 0.0, 1.0]
  softmax: [0.37, 0.13, 0.13, 0.37] -> argmax TL
  sigmoid: [0.73, 0.5, 0.5, 0.73] -> labels ['TL', 'BR']
truth ['TL'] -> softmax ['TL'] | sigmoid ['TL']
truth ['TR'] -> softmax ['TR'] | sigmoid ['TR']
truth ['BR'] -> softmax ['BR'] | sigmoid ['BR']
truth ['BR', 'TL'] -> softmax ['TL'] | sigmoid ['BR', 'TL']
exact match: softmax=3/4 sigmoid=4/4""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A classifier reports 92% accuracy but the rare class is never predicted. Open "
            "the confusion matrix first: the rare class's recall is 0 while accuracy looks "
            "great because the majority class is easy. Causes, in order of frequency: an "
            "unweighted loss under imbalance, a 0.5 threshold on an uncalibrated score, "
            "label noise that merges the rare class into a neighbour, or a preprocessing "
            "mismatch between train and serving (different normalisation or colour order) "
            "that destroys exactly the fine features the rare class depends on. Fix one at "
            "a time: class weights or resampling, a threshold chosen from the precision/"
            "recall curve, a label audit of a sample, and a byte-for-byte comparison of the "
            "preprocessing code paths. Re-check per-class metrics, not accuracy."
        ),
        "followups": [
            {
                "q": "When do you use softmax and when sigmoid?",
                "a": "Softmax when exactly one class is correct - mutually exclusive labels. Sigmoid when classes are independent, so several can be present - multi-label tags, attributes, medical findings. The loss must agree: cross-entropy with softmax, binary cross-entropy with sigmoid.",
            },
            {
                "q": "Why does accuracy mislead on imbalanced data?",
                "a": "Because a model that always predicts the majority class gets the majority frequency for free. It says nothing about the minority class, which is usually the one that matters. Report per-class precision and recall, macro F1 and the confusion matrix.",
            },
            {
                "q": "How do you handle label noise?",
                "a": "Find it first: inspect the highest-loss training examples and the confusion pairs. Then clean or relabel a sample, use a robust loss (label smoothing, symmetric cross-entropy), or train with a noise-robust scheme. More data and stronger augmentation also dilute the effect. Do not assume a confident model is a correct one.",
            },
            {
                "q": "Why is global average pooling common?",
                "a": "It removes the spatial size so the head works for any input resolution, has no parameters to overfit, and enforces translation invariance. The cost is losing where the features were - a problem for fine-grained or localised classes.",
            },
            {
                "q": "What is the difference between top-1 and top-5 accuracy?",
                "a": "Top-1 requires the best prediction to be correct; top-5 counts the correct class anywhere in the five highest scores. Top-5 is useful when many classes are visually similar or the cost of a shortlist is low - a triage system may only need to be right in the top 5.",
            },
        ],
        "spoken_answer": (
            "Image classification is a backbone plus a head. The backbone turns the image "
            "into features, pooling collapses them, and a linear layer produces one logit "
            "per class. The important design decision is the output layer: softmax with "
            "cross-entropy when classes are exclusive, sigmoid with binary cross-entropy "
            "when an image can have several labels. I evaluate with per-class precision and "
            "recall and a confusion matrix, never accuracy alone, because imbalance and "
            "label noise are the normal case. I also check that preprocessing at serving "
            "matches training exactly, and I calibrate before using a probability for a "
            "decision. In this repo the coach's own CV topic stresses the same points - "
            "softmax vs sigmoid by task, per-class metrics, noisy labels."
        ),
        "project_drill": [
            {
                "q": "The cv-classification snippet in app/coach/content/mentor_code_ml.py builds 8x8 synthetic images with a bright band, fits LogisticRegression on flattened pixels, and prints accuracy and the top pixel. What is the backbone and what is the head?",
                "a": "The backbone is the identity - raw pixels - and the head is a linear softmax classifier. The top pixel is the interpretable part: the model's weight is largest where the class band was. Accuracy alone, though, is exactly the metric the lesson warns about; a per-class breakdown would be the honest addition.",
            },
            {
                "q": "app/coach/content/extended.py's cv-classification entry says 'softmax for exclusive classes, sigmoid for multi-label'. How does my lesson make that concrete?",
                "a": "With the same four scores fed to both heads: for the TL+BR image, softmax must choose one (it picks TL on a tie) while sigmoid reports both. The exact-match count - 3/4 versus 4/4 - turns the sentence into a measurable difference rather than a definition.",
            },
            {
                "q": "app/coach/content/extended.py's cv-metrics entry recommends per-class F1 for imbalance and 'the curve, not one point'. Why does that matter for classification specifically?",
                "a": "Because the default threshold is a choice, not a property of the model. A single accuracy or F1 point hides where on the precision/recall curve you are; the curve shows the operating points, so you can pick the threshold from the cost of false positives versus false negatives.",
            },
            {
                "q": "app/coach/coverage.py maps the skill 'Image classification' to cv-classification. What does that mapping do for the learner?",
                "a": "It makes this topic the canonical home for the skill in the curriculum, so a gap in 'Image classification' routes to one page instead of a scattered set. The mapping is evidence that the topic is the repo's answer for that capability, which is why the drill belongs here.",
            },
            {
                "q": "app/coach/content/machine_learning.py's ml-evaluation-metrics topic covers precision, recall and PR-AUC. How does that relate to a vision classifier?",
                "a": "The metrics are task-agnostic: a rare-class detector has the same PR-AUC argument whether the input is a job description or an image. The vision-specific part is only that label noise and visual similarity make the confusion pairs harder to interpret - the metric logic is the same topic.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a test image with no block at all: sigmoid "
            "predicts the empty set while softmax is forced to pick some class. Explain why, "
            "and which behaviour you would want for an X-ray triage system."
        ),
        "common_errors": [
            "Using softmax for multi-label data.",
            "Reporting accuracy only.",
            "Augmenting validation images.",
            "Mismatched preprocessing at serving.",
            "Thresholding an uncalibrated score at 0.5.",
        ],
        "modifications": [
            "Use sigmoid for the single-class tests and compare.",
            "Add a third block to the multi-label image.",
            "Remove pooling and put raw pixels in the head.",
            "Lower the sigmoid threshold to 0.3 and see what changes.",
            "Add a class to the templates with no test images and watch the metrics.",
        ],
        "challenge": (
            "Add a third class and one mislabelled training image, then show how the "
            "confusion matrix changes and propose the cheapest fix - more data, a robust "
            "loss, or a label audit."
        ),
        "interview": [
            {"q": "Softmax or sigmoid - how do you decide?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a classifier with imbalanced classes?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you deal with noisy labels in image data?", "company": "NVIDIA", "evidence": "COMMON PATTERN"},
        ],
    },
    "rl-mdp": {
        "depth": "full",
        "intro": (
            "In one sentence: a Markov decision process is (S, A, P, R, gamma) - the state "
            "is everything the future needs, the policy chooses actions, and the return is "
            "discounted reward - and every RL algorithm is an answer to 'how do I estimate "
            "or improve that return?'. This lesson covers the definitions, Bellman "
            "equations, working value iteration, the discount's horizon effect and the "
            "follow-ups."
        ),
        "what": (
            "An MDP formalises sequential decisions under uncertainty: states S, actions A, "
            "transition probabilities P(s' | s, a), rewards R(s, a, s'), and a discount "
            "gamma. A policy pi maps states to actions. V^pi(s) is the expected return "
            "following pi from s; Q^pi(s, a) is the expected return after taking a and then "
            "following pi. The Markov property says s alone is enough to predict the "
            "future."
        ),
        "why": (
            "It is the definition that makes value, policy and optimality precise before "
            "any algorithm. It is also where most real bugs live: if the state omits "
            "history that matters, the process is not Markov, and no amount of learning "
            "fixes an aliased state. The discount is the other lever - it encodes how far "
            "ahead the agent should care and keeps the return finite."
        ),
        "where": [
            "Robot navigation",
            "Game playing",
            "Pricing and inventory control",
            "Dialogue and agent control",
            "Workflow routing: the repo's application state machine is a deterministic special case",
            "Clinical treatment planning",
        ],
        "how": [
            "Define S: what the agent observes.",
            "Define A: what it can do.",
            "Define P and R: what happens and what it gets.",
            "Define the return G_t = r_{t+1} + gamma r_{t+2} + ...",
            "Define V(s) and Q(s, a) as expected returns.",
            "Bellman expectation: V^pi(s) = sum_a pi(a|s) sum_s' P (R + gamma V^pi(s')).",
            "Bellman optimality: V*(s) = max_a sum_s' P (R + gamma V*(s')).",
            "Solve with value iteration or policy iteration when the model is known; learn when it is not.",
        ],
        "tradeoffs": [
            "gamma: 0 is myopic, close to 1 is long-horizon but slower credit assignment and higher variance.",
            "Model-based vs model-free: dynamic programming is exact but needs P and R; sampling is easy but noisy.",
            "On-policy vs off-policy: on-policy is stable but data-hungry; off-policy reuses data but can be unstable with function approximation.",
            "Tabular vs function approximation: exact but small, scalable but harder to guarantee.",
            "Exploration vs exploitation: greedy alone can lock in a suboptimal policy.",
            "Reward design: sparse rewards are honest but hard to learn from; shaped rewards speed learning and can be gamed.",
        ],
        "architecture": [
            "environment -> state, reward, done",
            "agent: policy (and/or value function)",
            "loop: observe s -> choose a -> receive r, s' -> update",
            "evaluation: average return over episodes with exploration off",
        ],
        "worked_example": (
            "A 3x3 grid with a +1 goal, a -1 pit and a -0.04 step cost. Value iteration at "
            "gamma=0.9 gives the start corner 0.591 and the cell next to the goal 0.96; at "
            "gamma=0.5 the start drops to 0.050, at gamma=0.99 it rises to 0.813 - the same "
            "rewards, different horizon. The goal-adjacent value is 0.96 for every gamma, "
            "because the reward is one step away and there is nothing left to discount: "
            "-0.04 + 1.0. The greedy arrows at gamma=0.9 route around the pit to the goal."
        ),
        "skeleton": """ROWS, COLS = 3, 3
GOAL, PIT = (0, 2), (1, 1)
TERMINAL = {GOAL: 1.0, PIT: -1.0}
ACTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
STEP_REWARD = -0.04

def move(state, action):
    # TODO: apply the action, clamp to the grid
    ...

def reward(next_state):
    # TODO: step reward plus terminal reward
    ...

def value_iteration(gamma, sweeps=100):
    # TODO: Bellman optimality backup until fixed sweeps
    ...

# TODO: print start values for three gammas, the value grid and the policy
""",
        "implementation": """ROWS, COLS = 3, 3
GOAL, PIT = (0, 2), (1, 1)
TERMINAL = {GOAL: 1.0, PIT: -1.0}
ACTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
ARROWS = {"up": "^", "down": "v", "left": "<", "right": ">"}
STEP_REWARD = -0.04
STATES = [(r, c) for r in range(ROWS) for c in range(COLS) if (r, c) not in TERMINAL]


def move(state, action):
    dr, dc = ACTIONS[action]
    return (min(ROWS - 1, max(0, state[0] + dr)), min(COLS - 1, max(0, state[1] + dc)))


def reward(next_state):
    return STEP_REWARD + TERMINAL.get(next_state, 0.0)


def value_iteration(gamma, sweeps=100):
    values = {state: 0.0 for state in list(STATES) + list(TERMINAL)}
    for _ in range(sweeps):
        values = {
            state: values[state] if state in TERMINAL else
            max(reward(move(state, a)) + gamma * values[move(state, a)] for a in ACTIONS)
            for state in values
        }
    return values


def best_action(state, values, gamma):
    return max(ACTIONS, key=lambda a: reward(move(state, a)) + gamma * values[move(state, a)])


for gamma in (0.5, 0.9, 0.99):
    values = value_iteration(gamma)
    print(f"gamma={gamma:<5} start value={values[(2, 0)]:.3f} goal-adjacent value={values[(0, 1)]:.3f}")

gamma = 0.9
values = value_iteration(gamma)
for r in range(ROWS):
    print(" ".join("  G" if (r, c) == GOAL else "  X" if (r, c) == PIT else f"{values[(r, c)]:+.2f}"
                   for c in range(COLS)))
for r in range(ROWS):
    print(" ".join("G" if (r, c) == GOAL else "X" if (r, c) == PIT else ARROWS[best_action((r, c), values, gamma)]
                   for c in range(COLS)))""",
        "line_notes": [
            "`STATES` excludes the terminals: they are absorbing and their value is fixed, not backed up.",
            "`reward` folds the step cost and the terminal reward: entering the goal gives -0.04 + 1.0.",
            "The Bellman backup takes the max over actions - that is the optimality equation, not the expectation one.",
            "`sweeps=100` is enough for this grid; a real loop checks the largest change against a tolerance.",
            "The value grid is the answer to 'how good is each square'; the policy grid is its argmax.",
            "The same start cell across gammas shows the horizon: 0.050, 0.591, 0.813.",
        ],
        "expected_output": """gamma=0.5   start value=0.050 goal-adjacent value=0.960
gamma=0.9   start value=0.591 goal-adjacent value=0.960
gamma=0.99  start value=0.813 goal-adjacent value=0.960
+0.82 +0.96   G
+0.70   X +0.96
+0.59 +0.70 +0.82
> > G
^ X ^
^ > ^""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An agent in a gridworld learns to hover instead of reaching the goal. First "
            "check the reward sign and the terminal flag: if `done` is never returned at the "
            "goal, the episode continues and the value of the goal keeps accumulating step "
            "rewards, so circling can look optimal. Next print the reward for entering the "
            "goal and for a step - a positive step reward makes hovering genuinely optimal, "
            "and the fix is the reward, not the algorithm. Third check state aliasing: if "
            "two different positions share a state index, the agent cannot tell them apart "
            "and the policy looks irrational - that is a Markov violation. Change one thing "
            "at a time and re-run the same seed; an RL bug that is fixed by 'more training' "
            "is usually one of these three."
        ),
        "followups": [
            {
                "q": "Why discount rewards?",
                "a": "Three reasons: the return stays finite for continuing tasks, the agent prefers sooner reward, and the effective horizon 1/(1-gamma) bounds how far credit has to travel. With gamma=1 and no terminal state the sum can diverge - the discount is what makes the value well defined.",
            },
            {
                "q": "What does the Markov property really require?",
                "a": "That the state summarises everything about the past needed to predict the future. It is a modelling claim, not a property of the world: if the agent cannot see a relevant variable, the process is aliased and the optimal policy in the observed state space can be far worse than the true one.",
            },
            {
                "q": "Value iteration vs policy iteration?",
                "a": "Value iteration applies the Bellman optimality backup repeatedly, then extracts the greedy policy. Policy iteration alternates exact evaluation of the current policy with improvement - usually fewer outer iterations, each more expensive. Both converge to the optimal policy for finite MDPs.",
            },
            {
                "q": "Why is the goal-adjacent value 0.96 for every gamma in the demo?",
                "a": "Because the reward is one step away: -0.04 + 1.0, and the terminal value is zero. The discount multiplies rewards that arrive later; a purely immediate reward is unchanged. The start cell, which is several steps away, is where gamma shows up.",
            },
            {
                "q": "On-policy vs off-policy in one sentence?",
                "a": "On-policy learns about the policy it is following (and must follow it); off-policy learns about a target policy - usually the greedy one - while following an exploratory behaviour policy, which lets it reuse old data at the cost of stability.",
            },
        ],
        "spoken_answer": (
            "An MDP is the formal model of an agent interacting with an environment: states, "
            "actions, transition probabilities, rewards and a discount. A policy maps states "
            "to actions, and its value is the expected discounted return. The Bellman "
            "equations turn that definition into a recursive computation, and value "
            "iteration solves them when the model is known. The two assumptions that matter "
            "in practice are the Markov property - if the state misses history, the agent "
            "cannot do better than its aliased view - and the discount, which controls the "
            "horizon and keeps the return finite. In the demo, the same grid gives the start "
            "cell 0.05, 0.59 or 0.81 depending on gamma, while a one-step-away reward is "
            "0.96 regardless: discounting only affects the future."
        ),
        "project_drill": [
            {
                "q": "app/tracking/service.py transition() checks the allowed set from app/db/models.py before changing status. What is the MDP object here?",
                "a": "The application status is the state, the requested status is the action, and TRANSITIONS is the transition function - deterministic, with probability 1 on allowed moves and a TransitionError (not a soft penalty) on illegal ones. It is an MDP with a hand-written policy and no reward, which is exactly what a workflow engine is.",
            },
            {
                "q": "app/apply/policy.py decide_workflow maps platform policy, score, eligibility and verification to manual, assisted or automated. Is that a policy in the RL sense?",
                "a": "Yes - a mapping from state to action, written by hand. decide_workflow even has the policy's shape: gates first, then a threshold on score. What it lacks is a reward and learning: nobody is optimising it against outcomes, so it is the fixed-policy baseline an RL treatment would improve on.",
            },
            {
                "q": "app/apply/runner.py attempt_application branches on FillResult status into submitted, blocked_captcha, closed, unknown_fields, dry_run and error. How is that an episode?",
                "a": "Each attempt starts from an application state, takes actions, and ends in a terminal or paused outcome that is written to status_history. The branch on `result.status` is the transition function, and `blocked_captcha` transitioning to awaiting_human_verification is a state that needs outside intervention - the analogue of a non-terminal absorbing condition.",
            },
            {
                "q": "app/db/models.py defines TRANSITIONS with 'interview_scheduled': set(). Why does that matter for the MDP analogy?",
                "a": "An empty outgoing set is a terminal state - absorbing, no further decisions. Terminal states are where the return ends and the value is fixed; getting them wrong (a terminal that still transitions) is the classic RL bug that makes values diverge. Here it is explicit in the data structure.",
            },
            {
                "q": "The rl-mdp snippet in app/coach/content/mentor_code_ui.py runs value iteration on a four-state chain. What is the difference from my grid demo?",
                "a": "The snippet is a chain with probabilistic transitions - it shows the Bellman expectation backup for a fixed stochastic transition, not the max over actions. My grid adds actions and a policy, which is what turns value computation into control.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then print the value grid at gamma=0.5 and explain why "
            "the far corner collapses towards the step reward alone. Finally set the step "
            "reward to +0.01 and see whether the policy changes."
        ),
        "common_errors": [
            "Forgetting to discount in the return.",
            "Letting terminal states accumulate value.",
            "A reward sign error that punishes the goal.",
            "Assuming the state is Markov when it is aliased.",
            "Updating in place and blaming the algorithm for order-dependence.",
        ],
        "modifications": [
            "Set the step reward to +0.01 and show that hovering can become optimal.",
            "Move the pit to (2, 1) and compare the value grid.",
            "Print Q-values for one state instead of V.",
            "Add a wall that blocks the up action from (2, 0).",
            "Replace the max with the expectation under a uniform random policy.",
        ],
        "challenge": (
            "Write policy iteration: evaluate the current policy exactly (solve the linear "
            "Bellman equations), improve it greedily, and prove for one state that the "
            "result satisfies V(s) = max_a [R + gamma V(s')] numerically."
        ),
        "interview": [
            {"q": "Define an MDP and its Bellman equations.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why discount rewards?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Value iteration vs policy iteration?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mm-document-intelligence": {
        "depth": "full",
        "intro": (
            "In one sentence: document intelligence reads a page as layout plus text - OCR "
            "gives words with coordinates, reading order reconstructs the page, extraction "
            "turns it into fields, and validation decides what a human must review. This "
            "lesson covers the pipeline, the trade-offs, working code on a tiny invoice, a "
            "confidently wrong total and the follow-ups."
        ),
        "what": (
            "A pipeline over layout-heavy documents - invoices, forms, IDs, statements. It "
            "detects regions, runs OCR while keeping bounding boxes, reconstructs reading "
            "order, extracts fields, validates types and cross-field arithmetic, and routes "
            "low-confidence results to a human. Multimodal models can read the page image "
            "directly, but the structured representation and the validation layer remain."
        ),
        "why": (
            "Business processes run on documents whose meaning is partly spatial: flatten a "
            "two-column invoice or a table into a text stream and the rows and columns "
            "dissolve. And a confidently extracted total that is wrong is worse than no "
            "extraction at all. The interesting engineering is not OCR - it is the "
            "structured representation, the cross-checks, and the confidence that decides "
            "when a human must look."
        ),
        "where": [
            "Invoice and receipt extraction",
            "ID verification",
            "Bank statement parsing",
            "Resume parsing",
            "Form filling from scanned documents",
            "Insurance claim triage",
        ],
        "how": [
            "Ingest: render or parse the page, keeping page numbers and coordinates.",
            "Detect layout regions: text blocks, tables, forms, signatures.",
            "OCR each region and keep each word's box, not just the string.",
            "Reconstruct reading order: top-to-bottom, left-to-right per column, rows within tables.",
            "Extract fields with rules or a model, attaching the evidence span.",
            "Validate: types, dates, totals against line items, required fields.",
            "Score confidence per field and route low-confidence cases to a human.",
            "Log corrections so the extractor can improve.",
        ],
        "tradeoffs": [
            "Text-only OCR vs coordinates: coordinates cost storage but enable reading order, tables and evidence.",
            "Rules vs model extraction: rules are auditable and brittle; models generalise and hallucinate - validate both.",
            "Layout model vs plain text: layout captures tables and forms, at the cost of a dependency and latency.",
            "End-to-end multimodal vs pipeline: fewer stages but harder to debug and no per-field evidence.",
            "Auto-accept vs human review: automation saves time, a wrong total costs trust - the threshold is a product decision.",
            "Arithmetic checks catch most errors, but not a consistent misread of both the total and the items.",
        ],
        "architecture": [
            "document bytes -> renderer/parser -> pages",
            "page -> layout detection -> regions",
            "regions -> OCR -> words with boxes",
            "words -> reading order -> text",
            "text -> extractor -> fields + evidence",
            "fields -> validators -> confidence -> auto-accept or human review",
        ],
        "worked_example": (
            "The lesson feeds OCR words with boxes from a small invoice. Sorting by (y, x) "
            "gives 'Laptop $1,000.00', 'Mouse $250.00', 'Total: $1,250.00'. Extraction "
            "returns total 1250.0, date 2024-03-15 and items [1000.0, 250.0]; the items sum "
            "matches the total, so all three checks pass and confidence is 1.00 - "
            "auto-accept. Then the OCR total is changed to $1,290.00: the items still sum to "
            "1250.0, the arithmetic check fails, confidence drops to 0.67 and the invoice "
            "goes to human review. The extractor never noticed; the validator did."
        ),
        "skeleton": r"""import re

# OCR output: (text, box) where box = (x1, y1, x2, y2).
CLEAN = [
    ("INVOICE", (40, 20, 120, 40)),
    ("Date:", (40, 60, 80, 72)),
    ("2024-03-15", (90, 60, 160, 72)),
    ("Laptop", (40, 100, 100, 112)),
    ("$1,000.00", (300, 100, 370, 112)),
    ("Mouse", (40, 120, 90, 132)),
    ("$250.00", (300, 120, 370, 132)),
    ("Total:", (40, 160, 90, 172)),
    ("$1,250.00", (300, 160, 370, 172)),
]

def rows(words):
    # TODO: group words by y, sort by x inside a row, return (y, line)
    ...

def extract(words):
    # TODO: fields total/date/items from the reading order
    ...

def validate(fields):
    # TODO: total present, items sum equals total, date present -> confidence
    ...

# TODO: print reading order and process CLEAN and a BROKEN copy
""",
        "implementation": r"""import re

# OCR output: (text, box) where box = (x1, y1, x2, y2).
CLEAN = [
    ("INVOICE", (40, 20, 120, 40)),
    ("Date:", (40, 60, 80, 72)),
    ("2024-03-15", (90, 60, 160, 72)),
    ("Laptop", (40, 100, 100, 112)),
    ("$1,000.00", (300, 100, 370, 112)),
    ("Mouse", (40, 120, 90, 132)),
    ("$250.00", (300, 120, 370, 132)),
    ("Total:", (40, 160, 90, 172)),
    ("$1,250.00", (300, 160, 370, 172)),
]
BROKEN = list(CLEAN)
BROKEN[-1] = ("$1,290.00", (300, 160, 370, 172))  # OCR misread the total


def rows(words):
    grouped = {}
    for text, (x1, y1, x2, y2) in words:
        grouped.setdefault(y1, []).append((x1, text))
    return [(y, " ".join(text for _, text in sorted(items))) for y, items in sorted(grouped.items())]


def extract(words):
    fields = {"total": None, "date": None, "items": []}
    for _, line in rows(words):
        amount = re.search(r"\$([\d,]+\.\d{2})", line)
        date = re.search(r"\d{4}-\d{2}-\d{2}", line)
        if date:
            fields["date"] = date.group(0)
        if amount and "Total:" in line:
            fields["total"] = float(amount.group(1).replace(",", ""))
        elif amount:
            fields["items"].append(float(amount.group(1).replace(",", "")))
    return fields


def validate(fields):
    summed = round(sum(fields["items"]), 2)
    checks = {
        "total_present": fields["total"] is not None,
        "items_sum_matches": fields["total"] is not None and abs(summed - fields["total"]) < 0.01,
        "date_present": fields["date"] is not None,
    }
    return summed, checks, sum(checks.values()) / len(checks)


print("reading order:", [line for _, line in rows(CLEAN)])
for name, words in (("clean", CLEAN), ("broken", BROKEN)):
    fields = extract(words)
    summed, checks, confidence = validate(fields)
    decision = "auto-accept" if confidence == 1.0 else "human review"
    print(name, "fields:", fields)
    print(name, "items sum:", summed, "checks:", checks)
    print(name, f"confidence={confidence:.2f}", "->", decision)""",
        "line_notes": [
            "The box is kept next to every word: text without coordinates cannot be put back into reading order.",
            "`rows` groups by the top y and sorts by x inside a row - a tiny reading-order model.",
            "Amounts are parsed with a regex that keeps the decimal part, then normalised to float.",
            "The line containing 'Total:' is separated from line items; otherwise the total would be summed twice.",
            "`validate` is the part that catches errors: arithmetic between fields, not trust in the extractor.",
            "Confidence is the fraction of checks passed - a rule-based score, useful for routing and not a probability.",
        ],
        "expected_output": """reading order: ['INVOICE', 'Date: 2024-03-15', 'Laptop $1,000.00', 'Mouse $250.00', 'Total: $1,250.00']
clean fields: {'total': 1250.0, 'date': '2024-03-15', 'items': [1000.0, 250.0]}
clean items sum: 1250.0 checks: {'total_present': True, 'items_sum_matches': True, 'date_present': True}
clean confidence=1.00 -> auto-accept
broken fields: {'total': 1290.0, 'date': '2024-03-15', 'items': [1000.0, 250.0]}
broken items sum: 1250.0 checks: {'total_present': True, 'items_sum_matches': False, 'date_present': True}
broken confidence=0.67 -> human review""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An invoice extractor is confidently wrong on totals. First compare the total "
            "field with the sum of line items - if they disagree, one of them was misread, "
            "and the arithmetic check is the cheapest detector you have. Then inspect the "
            "boxes: a total read before the items, a line item wrapped onto the next row, or "
            "a table cell merged with its neighbour all corrupt the reading order. Do not "
            "'fix' it by taking the larger number or the item sum - both hide the OCR "
            "error. Instead: fail the check, route the page to a human, and log the page "
            "with the failing fields so the extractor can be improved. If the mismatch is "
            "systematic, the regex or the row grouping is wrong; if it is random, it is OCR "
            "quality - try a better scan or a stronger OCR model before touching the rules."
        ),
        "followups": [
            {
                "q": "Why keep bounding boxes instead of only OCR text?",
                "a": "Because layout is information: boxes give reading order, table structure, which value belongs to which label, and the evidence you show a human. Text alone loses all of it, and most extraction bugs are layout bugs.",
            },
            {
                "q": "How do you measure field extraction quality?",
                "a": "Per field: exact or normalised match against labelled documents, plus precision and recall per field type - a total can be wrong while the date is right. Then end-to-end: the auto-accept rate and the error rate among auto-accepted documents. A single accuracy number hides which field and which decision failed.",
            },
            {
                "q": "When would you use a multimodal LLM instead of a pipeline?",
                "a": "For heterogeneous layouts, low volume, or when no strict audit trail is needed - it handles variety with one model. Keep validation: the model's confidence is not correctness, and totals still need arithmetic checks and a review path.",
            },
            {
                "q": "How do you handle tables?",
                "a": "Cluster word boxes into rows and columns (or use a table-structure model), then read cell by cell. Validate with row and column sums - arithmetic catches most table errors - and keep the cell coordinates as evidence.",
            },
            {
                "q": "What does confidence mean in this pipeline?",
                "a": "Here it is the fraction of validation checks passed - a rule-based score, not a calibrated probability. It is honest for routing ('send anything with a failed check to a human') and dishonest as '92% likely correct'. If you need the latter, calibrate it on labelled documents.",
            },
        ],
        "spoken_answer": (
            "Document intelligence is a pipeline, not an OCR call. OCR returns words with "
            "boxes; the boxes let me rebuild reading order and table structure. Extraction "
            "turns the text into fields, and validation - types, dates, and arithmetic such "
            "as line items summing to the total - is what makes the result trustworthy. "
            "Confidence decides routing: a clean invoice auto-accepts, one with a failed "
            "check goes to a human. The failure mode I care about is the confident wrong "
            "value, which is why I never auto-accept on extraction confidence alone. A "
            "multimodal model can replace parts of the pipeline, but the validation layer "
            "stays either way."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py returns Field(value, status, evidence) with status disclosed, not_disclosed or ambiguous, and never invents a missing value. How is that document intelligence?",
                "a": "It is the same contract: extract fields from an unstructured document while keeping per-field evidence and an explicit 'not disclosed' state. A missing CGPA is not 0.0 and not a guess - exactly the rule that stops a document pipeline from hallucinating. The job description is the document and the Field objects are the extracted invoice fields.",
            },
            {
                "q": "app/materials/truthfulness.py checks generated text for invented years, percentages, big numbers and unknown emails. What is that in pipeline terms?",
                "a": "The validation stage. It is the arithmetic check's cousin: after generation, verify claims against the profile and flag what cannot be verified. It shows the right architecture - generation and validation are separate, and the validator is allowed to fail the document.",
            },
            {
                "q": "app/materials/generator.py renders HTML to PDF with Playwright Chromium and writes DOCX resumes and cover letters. Why is that relevant to document intelligence?",
                "a": "Because the repo produces the documents that such a pipeline consumes, and it shows the format zoo: HTML, PDF, DOCX, Markdown. Each format carries text differently, and layout survives only in some - a PDF is a rendering, not a data structure, which is exactly why coordinates and parsing matter on the way back in.",
            },
            {
                "q": "The mm-document-intelligence snippet in app/coach/content/mentor_code_ml.py sorts words by (y, x) and regex-extracts the total and date. What does it not validate?",
                "a": "That the total agrees with anything. It extracts the first amount pattern and the first date, so a misread total is returned with the same confidence as a correct one. My lesson adds the items-sum check and a routing decision - the part that turns extraction into intelligence.",
            },
            {
                "q": "app/coach/content/extended.py's mm-document-intelligence entry says 'A confident extraction is a correct one' is a misconception. What is the evidence in this lesson?",
                "a": "The broken invoice: the extractor returns total 1290.0 with exactly the same mechanism and no complaint. Only the cross-field check reveals the error. Confidence from the extractor measures pattern match, not correctness - which is why the validation layer, not the model's certainty, decides what a human sees.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then move the Total box above the line items in y and "
            "confirm reading order still separates it. Finally write the date as 15/03/2024: "
            "the regex misses, date_present fails, and the invoice is routed to review."
        ),
        "common_errors": [
            "Treating OCR text as the document.",
            "Trusting a confident extraction.",
            "Skipping arithmetic cross-checks.",
            "Discarding coordinates and evidence.",
            "Auto-accepting when a required field is missing.",
        ],
        "modifications": [
            "Add a due date and validate that it is after the invoice date.",
            "Add a third line item and update the total.",
            "Lowercase 'total:' and watch the case-sensitive check fail.",
            "Replace the global confidence with one score per field.",
            "Merge two words into one box and see how reading order changes.",
        ],
        "challenge": (
            "Add a second page and a table with a wrapped row; design the reading-order and "
            "validation rules, then measure how many invoices pass without human review "
            "and how many of those are wrong."
        ),
        "interview": [
            {"q": "How would you build an invoice extraction pipeline?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure field extraction quality?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "When is a multimodal model better than an OCR pipeline?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
}
