"""Deep-topic blueprints, batch M: machine learning and deep learning.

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
    "ml-knn": {
        "depth": "full",
        "intro": (
            "In one sentence: KNN predicts from the labels of the k training points nearest to the "
            "query - it has no training phase, and all of its behaviour lives in the distance metric "
            "and in k. This lesson covers the mechanism, why scaling can flip the answer, the "
            "bias-variance effect of k, working code, a leakage bug and the follow-ups."
        ),
        "what": (
            "K-nearest neighbours is an instance-based (lazy) learner: it stores the training set and, "
            "at prediction time, computes the distance from the query to every stored point, keeps the "
            "k closest and aggregates their labels - majority vote for classification, mean for "
            "regression. Nothing is fitted: the model is the data plus the distance function plus k."
        ),
        "why": (
            "It is the clearest illustration of the bias-variance trade-off: k=1 has almost no bias "
            "but huge variance (one noisy point flips the answer), while a large k is stable but "
            "biased towards the global majority. It is also the honest baseline when 'similar inputs "
            "have similar outputs' is the only assumption you have, and its failure modes - scaling, "
            "dimensionality, leakage - are exactly the ones that bite in real pipelines."
        ),
        "where": [
            "Recommenders: users or items near this one",
            "Anomaly detection: low density means far from your neighbours",
            "Missing-value imputation: average of the k nearest complete rows",
            "A baseline before a learned model on small tabular datasets",
            "Duplicate and near-duplicate detection on text embeddings",
        ],
        "how": [
            "Fit: store X and y, optionally building a KD-tree or ball-tree index.",
            "Query: compute a distance from the query to each stored point - Euclidean by default, Manhattan more robust per coordinate.",
            "Select the k smallest distances with a heap or partial sort: O(n log k) instead of sorting everything.",
            "Aggregate: majority vote for classification, mean for regression; distance weights give closer points more say.",
            "Break ties deterministically - by distance, then label, or by class prior - or the answer depends on row order.",
            "Prediction costs O(n*d) per query with brute force, so serving is the expensive phase, not training.",
            "Evaluate on a real split, or with leave-one-out that excludes the query itself.",
        ],
        "tradeoffs": [
            "Small k: low bias, high variance, jagged boundaries. Large k: smooth, high bias, local structure washed out.",
            "Scaling: features with large units dominate the distance, so standardise, fitting the scaler on training rows only.",
            "Metric choice is a modelling decision: Euclidean emphasises big differences, Manhattan is robust to outliers, cosine ignores magnitude.",
            "Brute force is exact but O(n*d) per query; KD-trees help in low dimensions and degrade to a scan in high dimensions.",
            "Curse of dimensionality: distances concentrate as d grows, so 'nearest' stops being meaningfully nearer.",
            "Class imbalance: majority vote favours the frequent class; distance weights or class priors counter it.",
            "Memory: the whole training set must be kept and served.",
        ],
        "architecture": [
            "offline: training rows -> fit scaler -> store X, y (optional tree index)",
            "online: query -> the same scaler -> distances -> k nearest -> vote or mean -> label",
            "evaluation: train/validation split, or leave-one-out that removes the query itself",
        ],
        "worked_example": (
            "Six employees described by (years, salary): juniors around (1-3, 12-14) and seniors "
            "around (8-10, 28-32). For the query (8, 20), raw distance is dominated by salary, so "
            "k=3 returns one senior and two juniors: junior. After standardising each column with the "
            "training mean and std, the same query's three nearest neighbours are all seniors: "
            "senior. With k=5 the raw vote is junior again while the scaled vote stays senior - k and "
            "scaling interact, which is why both must be chosen on validation data."
        ),
        "skeleton": """from collections import Counter
from math import sqrt

TRAIN = [
    ([1.0, 12.0], "junior"),
    ([2.0, 14.0], "junior"),
    ([3.0, 13.0], "junior"),
    ([8.0, 30.0], "senior"),
    ([9.0, 28.0], "senior"),
    ([10.0, 32.0], "senior"),
]
QUERY = [8.0, 20.0]

def fit_scaler(points):
    # TODO: per-column mean and population std from the TRAINING points only
    ...

def scale(point, means, stds):
    # TODO: (v - mean) / std per column
    ...

def predict(train, query, k, weighted=False):
    # TODO: rank by distance, vote among the first k, break ties by label
    ...

means, stds = fit_scaler([point for point, _ in TRAIN])
# TODO: print raw vs scaled predictions for k = 1, 3, 5
""",
        "implementation": """from collections import Counter
from math import sqrt

TRAIN = [
    ([1.0, 12.0], "junior"),
    ([2.0, 14.0], "junior"),
    ([3.0, 13.0], "junior"),
    ([8.0, 30.0], "senior"),
    ([9.0, 28.0], "senior"),
    ([10.0, 32.0], "senior"),
]
QUERY = [8.0, 20.0]


def fit_scaler(points):
    n = len(points)
    means = [sum(p[i] for p in points) / n for i in range(len(points[0]))]
    stds = [sqrt(sum((p[i] - means[i]) ** 2 for p in points) / n) for i in range(len(points[0]))]
    return means, stds


def scale(point, means, stds):
    return [(v - m) / s for v, m, s in zip(point, means, stds)]


def predict(train, query, k, weighted=False):
    def dist(point):
        return sqrt(sum((a - b) ** 2 for a, b in zip(point, query)))

    ranked = sorted(train, key=lambda row: (dist(row[0]), row[1]))
    nearest = ranked[:k]
    votes = Counter()
    for point, label in nearest:
        votes[label] += 1 / max(dist(point), 1e-9) if weighted else 1
    top = max(votes.values())
    winner = sorted(label for label, count in votes.items() if count == top)[0]
    return winner, [label for _, label in nearest]


means, stds = fit_scaler([point for point, _ in TRAIN])
scaled = [(scale(point, means, stds), label) for point, label in TRAIN]
scaled_query = scale(QUERY, means, stds)

for k in (1, 3, 5):
    label, near = predict(TRAIN, QUERY, k)
    print(f"raw      k={k}: {label:6s} {near}")
for k in (1, 3, 5):
    label, near = predict(scaled, scaled_query, k)
    print(f"scaled   k={k}: {label:6s} {near}")
print("weighted k=5:", predict(scaled, scaled_query, 5, weighted=True)[0])
print("train means:", [round(m, 2) for m in means], "stds:", [round(s, 2) for s in stds])""",
        "line_notes": [
            "`fit_scaler` sees only the training points: scaling with the query included would leak information.",
            "The distance is Euclidean, so a feature with a larger unit contributes more - that is the whole scaling story.",
            "`sorted(..., key=(distance, label))` makes ties deterministic; without it the winner depends on list order.",
            "Majority vote is a Counter over the k labels; the weighted branch adds 1/distance instead of 1.",
            "`max(distance, 1e-9)` avoids division by zero when the query duplicates a training point.",
            "Printing the neighbour labels, not just the winner, is what makes the behaviour explainable.",
        ],
        "expected_output": """raw      k=1: senior ['senior']
raw      k=3: junior ['senior', 'junior', 'junior']
raw      k=5: junior ['senior', 'junior', 'junior', 'senior', 'junior']
scaled   k=1: senior ['senior']
scaled   k=3: senior ['senior', 'senior', 'senior']
scaled   k=5: senior ['senior', 'senior', 'senior', 'junior', 'junior']
weighted k=5: senior
train means: [5.5, 21.5] stds: [3.59, 8.6]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team reports 99% accuracy for a KNN churn model. The evaluation calls predict on the "
            "same rows it stored - and with k=1 every point is its own nearest neighbour at distance "
            "0, so accuracy is 1.0 by construction. Diagnose it by printing the nearest distance for "
            "a few rows: if it is 0.0, the query is in the training set. The second suspect is "
            "unscaled features - one column in rupees and one in years means the distance is almost "
            "entirely the rupee column, so the model is effectively one-dimensional. Fix both: a real "
            "hold-out split (or leave-one-out that removes the row), a scaler fitted on the training "
            "fold only, and k chosen inside cross-validation rather than on the test set."
        ),
        "followups": [
            {
                "q": "Why standardise features for KNN but not for a decision tree?",
                "a": "KNN compares raw distances, so each feature's unit sets its influence. A tree splits one feature at a time and only cares about the order of values, so monotone rescaling changes nothing.",
            },
            {
                "q": "How do you choose k?",
                "a": "By validation: try a range of odd k values, score each on the same folds, pick the best mean, then refit on all data. Small k is noisy; large k smooths towards the class prior. With imbalanced classes, weight by distance or by class.",
            },
            {
                "q": "Why is prediction slow, and what would you change?",
                "a": "Brute force touches every training point: O(n*d) per query. A KD-tree or ball tree prunes by geometry, which helps in low dimensions; in high dimensions the pruning fails and you are back to a scan. Alternatives are approximate indexes (HNSW, IVF) or a learned model.",
            },
            {
                "q": "What happens to KNN as the number of features grows?",
                "a": "Distances concentrate: the ratio of nearest to farthest distance tends to 1, so 'nearest' is barely nearer than anything else, and you need exponentially more data to stay dense. Fixes: drop irrelevant features, learn a metric from data, or use a model built for high dimensions.",
            },
            {
                "q": "How would you handle a tie in the vote?",
                "a": "Make it deterministic and defensible: break by summed distance, by class prior, or by a fixed label order, and document it. An odd k avoids most binary ties; with more classes it cannot guarantee anything.",
            },
        ],
        "spoken_answer": (
            "KNN is a lazy learner: training is just storing the data, and prediction computes the "
            "distance from the query to every stored point, takes the k nearest and votes. Because "
            "the distance is the model, feature scaling is not optional - a column in rupees will "
            "swallow a column in years. k controls the bias-variance trade-off: k=1 fits every noisy "
            "point, a large k approaches the majority class. Prediction is O(n*d), so it is expensive "
            "at serving time, and in high dimensions distances concentrate and the method degrades. "
            "I would evaluate it with a proper split or leave-one-out, choose k by cross-validation, "
            "and use it as a baseline rather than a production model unless the data is small and "
            "low-dimensional."
        ),
        "project_drill": [
            {
                "q": "The ml-knn snippet in app/coach/content/mentor_code_ml.py ranks with np.linalg.norm(Xtr - x, axis=1) and takes the first k. What does it do with ties?",
                "a": "np.argsort is stable, so equal distances keep the original row order: the answer silently depends on dataset order. My lesson sorts by (distance, label) so the tie is explicit. In production I would break ties by summed distance or by class prior.",
            },
            {
                "q": "The same snippet aggregates with np.bincount(nearest).argmax(). What does that assume?",
                "a": "That labels are non-negative integers - bincount raises on strings or negative labels - and argmax resolves a tie towards the smallest label. Iris is 0/1/2 so it works, but the constraint is hidden in the code.",
            },
            {
                "q": "app/coach/content/machine_learning.py's ml-knn entry says 'Scale features before computing distances'. Does that matter for the iris example?",
                "a": "Less than usual: all four iris features are in centimetres, so the units already agree. It matters enormously when one feature is in years and another in rupees - that is exactly the flip my lesson shows.",
            },
            {
                "q": "app/coach/skills.py ranks curriculum topics by keyword overlap, not by KNN. What is the difference?",
                "a": "topics_for_skills counts matching keywords (2 per skill, 1 per track keyword) and sorts by score then order_index - no distance, no k, no neighbours. It is a sparse similarity score. KNN would represent each topic as a vector and let near-duplicates share votes; the trade-off is that KNN needs a real embedding, while keywords stay inspectable.",
            },
            {
                "q": "app/domain/scoring.py combines six hand-weighted components (30/15/15/20/10/10). Would KNN be a better model?",
                "a": "KNN is the opposite extreme: almost zero bias but high variance and no explanation. The weighted score is high bias but stable and auditable - the same job gets the same verdict every run. For a filter that gates applications, stability and reasons matter more than squeezing out variance; I would keep the deterministic score and use KNN only as an offline comparison.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then set QUERY equal to a training row - the distance is 0 - "
            "and explain what the 1e-9 guard does to the weighted vote. Remove the guard and watch "
            "the ZeroDivisionError."
        ),
        "common_errors": [
            "Evaluating on the training rows (k=1 gives distance 0 to itself and 100% accuracy).",
            "Scaling before splitting, so the test set leaks into the mean and std.",
            "Choosing k on the test set.",
            "Using Euclidean distance on unscaled mixed-unit features.",
            "Assuming training is free because it is empty - the cost moved to prediction and serving.",
        ],
        "modifications": [
            "Replace Euclidean with Manhattan distance and re-run: which neighbours changed?",
            "Add a class prior (divide votes by class frequency) and see which query flips.",
            "Drop the years column and compare the k=3 answer - which feature was doing the work?",
            "Implement leave-one-out accuracy with k=3 on the scaled data and explain why the point must be excluded.",
        ],
        "challenge": (
            "Implement a KD-tree for 2-D points, verify it returns the same neighbours as brute force "
            "on 1,000 random points, then measure how the speed-up changes when you add 20 noise "
            "dimensions."
        ),
        "interview": [
            {"q": "Explain KNN and how k changes bias and variance.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does feature scaling matter for KNN?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you not use KNN in production?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-bias-variance": {
        "depth": "full",
        "intro": (
            "In one sentence: the expected squared error of a model at a point splits exactly into "
            "noise, bias squared and variance - and each term responds to different fixes. This "
            "lesson derives the decomposition, measures it on 200 resampled datasets, and shows why "
            "more data, regularisation and capacity are not interchangeable."
        ),
        "what": (
            "Bias is the gap between the average prediction across all possible training sets and "
            "the true function: it measures wrong assumptions. Variance is the spread of predictions "
            "around that average: it measures sensitivity to the particular sample. Irreducible noise "
            "is the variance of the target around the true function and no model can remove it."
        ),
        "why": (
            "It turns 'my model is bad' into a diagnosis with a specific remedy. High bias means the "
            "model class cannot represent the signal: add capacity or better features. High variance "
            "means it fits the sample rather than the distribution: add data, regularise, average "
            "models. Applying the wrong remedy makes things worse - regularising an underfitting "
            "model raises error - so the decomposition is the first question, not the last."
        ),
        "where": [
            "Model selection between linear, tree and ensemble models",
            "Reading learning curves: train vs validation error",
            "Deciding between more data and better features",
            "Explaining why bagging helps a deep tree and boosting helps a stump",
            "Diagnosing unstable production predictions across retraining weeks",
        ],
        "how": [
            "Fix a true function f and a noise process y = f(x) + eps, with E[eps] = 0 and Var(eps) = sigma^2.",
            "Draw many training sets D from the same distribution and fit f_D on each.",
            "At a point x, average the predictions: f_bar(x) = E_D[f_D(x)].",
            "Bias is f_bar(x) - f(x); variance is E_D[(f_D(x) - f_bar(x))^2].",
            "Expand E[(y - f_D)^2] and the cross term vanishes because eps is independent of f_D and zero-mean.",
            "Result: expected error = sigma^2 + bias^2 + variance, exactly, at each x; average over x for a single number.",
            "Estimate each term empirically by resampling, or read the shape from learning curves.",
        ],
        "tradeoffs": [
            "Capacity lowers bias and raises variance; the best total error is usually in between, not at either end.",
            "More data reduces variance but not bias - it converges to the best model in the class, wrong or right.",
            "Bagging averages models to cut variance; boosting fits residuals to cut bias; neither does both for free.",
            "Regularisation deliberately adds bias to remove more variance - it only pays when variance dominates.",
            "The decomposition is per-point and for squared error; for 0/1 loss the decomposition is different (though the intuition survives).",
            "The classic U-curve is not a law: double descent shows error falling again past the interpolation threshold.",
            "'Bias' here is statistical bias, not fairness bias - the same word for a different concept.",
        ],
        "architecture": [
            "true function f + noise eps -> many resampled datasets D -> many fitted models f_D",
            "at each x: average prediction f_bar -> bias = f_bar - f; variance = spread around f_bar",
            "expected error = noise + bias^2 + variance -> choose the capacity that minimises the sum",
        ],
        "worked_example": (
            "Fitting polynomials to 200 resampled sets of 25 noisy points from sin(2*pi*x): degree 1 "
            "has low variance (0.0236) but the highest bias (0.2171) - a line cannot bend. Degree 3 is "
            "the best total (bias^2 0.0060 + variance 0.0158 + noise 0.0625 = 0.0844). Degree 5 almost "
            "removes bias (0.0002) but variance grows (0.0519), so the total rises to 0.1147. Degree 7 "
            "is the cautionary tale: bias^2 looks small (0.0203) while variance explodes (2.2518), for "
            "a total of 2.3346 - more capacity, far worse error."
        ),
        "skeleton": """import numpy as np

def true_fn(x):
    return np.sin(2 * np.pi * x)

grid = np.linspace(0, 1, 41)
for degree in (1, 3, 5, 7):
    # TODO: draw 200 training sets with the same seed for every degree
    # TODO: fit a polynomial on each and predict on grid
    # TODO: bias^2 = mean over grid of (mean prediction - true)^2
    # TODO: variance = mean over grid of prediction variance across sets
    ...
""",
        "implementation": """import numpy as np


def true_fn(x):
    return np.sin(2 * np.pi * x)


grid = np.linspace(0, 1, 41)
print(f"noise floor (sigma^2): {0.25 ** 2:.4f}")
for degree in (1, 3, 5, 7):
    rng = np.random.default_rng(0)  # the same 200 datasets for every degree
    preds = []
    for _ in range(200):
        x = rng.uniform(0, 1, 25)
        y = true_fn(x) + rng.normal(0, 0.25, 25)
        preds.append(np.polyval(np.polyfit(x, y, degree), grid))
    preds = np.array(preds)
    bias2 = ((preds.mean(axis=0) - true_fn(grid)) ** 2).mean()
    variance = preds.var(axis=0).mean()
    print(
        f"degree {degree:2d}: bias^2={bias2:.4f} variance={variance:.4f} "
        f"expected_err={bias2 + variance + 0.25 ** 2:.4f}"
    )""",
        "line_notes": [
            "`default_rng(0)` is recreated inside the loop, so every degree sees the same 200 datasets - a paired comparison.",
            "`preds` collects one full prediction curve per resample; the array is (200, 41).",
            "`preds.mean(axis=0)` averages over training sets at each grid point - that is f_bar(x).",
            "`preds.var(axis=0)` is the variance across training sets, not across x: the axis choice is the whole meaning.",
            "The noise term is added explicitly; bias^2 + variance alone is below sigma^2 and would look impossible.",
            "Degree 7's variance dwarfs its bias - averaging one model would not reveal that, resampling does.",
        ],
        "expected_output": """noise floor (sigma^2): 0.0625
degree  1: bias^2=0.2171 variance=0.0236 expected_err=0.3032
degree  3: bias^2=0.0060 variance=0.0158 expected_err=0.0844
degree  5: bias^2=0.0002 variance=0.0519 expected_err=0.1147
degree  7: bias^2=0.0203 variance=2.2518 expected_err=2.3346""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Validation error is much worse than training error, and adding features made it worse. "
            "Decompose before tuning: refit on several bootstrap resamples and measure bias^2 and "
            "variance at a fixed x. If the average prediction is far from the truth, it is bias - add "
            "capacity or better features. If predictions scatter around a correct average, it is "
            "variance - add data, regularise or bag. Two traps: reading a single test R^2 and "
            "guessing, and 'fixing' variance by deleting the features that carry the signal, which "
            "just converts it into bias. Confirm the diagnosis with numbers from the resampling "
            "experiment, then apply one remedy and re-measure."
        ),
        "followups": [
            {
                "q": "Why does bagging reduce variance but not bias?",
                "a": "The average of M models has variance rho*sigma^2 + (1-rho)*sigma^2/M, where rho is the correlation between models; bias of the average equals the average bias, unchanged. Random forests add feature randomness to lower rho, which is why they beat plain bagging.",
            },
            {
                "q": "Why doesn't more data reduce bias?",
                "a": "The average prediction converges to the best function in the model class. If that class cannot represent the truth, the gap remains no matter how many samples you have - you just estimate the wrong function more precisely.",
            },
            {
                "q": "How do you estimate bias^2 and variance with only one dataset?",
                "a": "You cannot decompose directly. Approximations: bootstrap resampling of the one dataset, learning curves (train vs validation error as data grows), or several model seeds. The decomposition is a diagnostic concept, not a number you read off a single test set.",
            },
            {
                "q": "Is the bias-variance trade-off always a U-curve?",
                "a": "No. Double descent shows test error rising at the interpolation threshold and then falling again for heavily overparameterised models. The U-curve is a useful approximation for classical models, not a law.",
            },
            {
                "q": "Is statistical bias the same as fairness bias?",
                "a": "No. Statistical bias is systematic estimation error. Fairness bias is disparate treatment or outcomes across groups. They share a word only; a high-variance model can also be unfair because its decisions depend on the sample.",
            },
        ],
        "spoken_answer": (
            "Expected squared error at a point decomposes into irreducible noise, bias squared and "
            "variance. Bias is how far the average model over all training sets is from the truth - "
            "it means the model class is too simple. Variance is how much the model moves when the "
            "training set changes - it means the model is fitting the sample. The remedies differ: "
            "capacity and better features for bias; more data, regularisation or averaging for "
            "variance. I estimate the terms by resampling, as in my lesson: degree 1 is biased, "
            "degree 3 is best, degree 7 has small bias but explodes in variance. The mistake is to "
            "apply a variance fix to a bias problem, or to trust one test score instead of the "
            "decomposition."
        ),
        "project_drill": [
            {
                "q": "The ml-bias-variance snippet in app/coach/content/mentor_code_ml.py fixes degree 3 and prints only bias^2 and variance. What would extending it to several degrees show?",
                "a": "The U-shape: bias falls with degree while variance rises, so the total has a minimum in the middle. My lesson runs degrees 1, 3, 5, 7 with the same 200 datasets and finds the minimum at 3 and a variance explosion at 7.",
            },
            {
                "q": "The same snippet uses np.var(axis=0), which is ddof=0. Does that matter?",
                "a": "With 200 resamples the difference between ddof=0 and 1 is a factor 200/199 - negligible. More important is the axis: variance across resampled models at each x, then averaged over x - not variance across x.",
            },
            {
                "q": "In app/coach/evaluation.py, _refine_with_llm clips the judge's dimension value to within 12 of the rubric value and blends 60/40. Why is that a bias-variance decision?",
                "a": "The deterministic rubric is low variance and high bias; the LLM judge is richer but noisier. Clipping and shrinking towards the rubric deliberately introduce bias to cut variance, and the thinness caps stay in force so the judge cannot lift a short answer. It is regularisation applied to an evaluation, not a model.",
            },
            {
                "q": "app/domain/scoring.py uses hand-set weights (30/15/15/20/10/10). Is that a high-bias or high-variance model?",
                "a": "High bias, low variance: a linear combination with human weights is stable and explainable but can be systematically wrong. Learning the weights from labelled outcomes would lower bias and add variance - and then it needs cross-validation to estimate honestly.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py requires every correct answer to score above every wrong one. How is that a variance test rather than an accuracy test?",
                "a": "It tests the ordering margin under the judge's noise: a judge with the same mean but high variance can put a wrong answer above a correct one. The set is small, so the pass condition is deliberately strict about the spread, not the average.",
            },
        ],
        "exercise": (
            "Small step: run it. Then change the noise from 0.25 to 0.5 and predict which terms "
            "move before you run - bias^2, variance, noise, or all three. Then use 10 points instead "
            "of 25 and see which degree wins."
        ),
        "common_errors": [
            "Reading one test score as bias or variance without a resampling experiment.",
            "Thinking more data fixes a biased model - it converges to the wrong function faster.",
            "Regularising a model that already underfits, raising bias further.",
            "Confusing statistical bias with fairness bias.",
            "Ignoring irreducible noise when blaming the model.",
            "Assuming the trade-off is monotone (double descent exists).",
        ],
        "modifications": [
            "Double the noise from 0.25 to 0.5: which term rises, and by how much?",
            "Change the true function to a straight line: which degree becomes optimal?",
            "Use 10 points instead of 25 and watch the higher degrees' variance explode.",
            "Set degree 12 and compare the total with degree 7 - does the U-curve still hold?",
        ],
        "challenge": (
            "Implement a 1-D bootstrap decomposition for a k-NN regressor (k=1 vs k=15) and explain "
            "which k wins where x has few nearby points."
        ),
        "interview": [
            {"q": "Derive the bias-variance decomposition.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you tell overfitting from underfitting?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does bagging reduce variance?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-cross-validation": {
        "depth": "full",
        "intro": (
            "In one sentence: cross-validation rotates the validation role so every row is scored "
            "exactly once by a model that never saw it - and the splitter, not the average, decides "
            "what the estimate means. This lesson shows random, grouped and time-ordered folds on "
            "the same tiny dataset, where the same model scores 1.0 or 0.167 depending only on the "
            "split."
        ),
        "what": (
            "K-fold cross-validation partitions the indices into k folds; for each fold it trains on "
            "the other k-1 and scores on the held-out one, then averages. The variants encode what a "
            "'new example' is: StratifiedKFold keeps class proportions, GroupKFold keeps an entity "
            "entirely on one side, TimeSeriesSplit trains only on the past, and nested CV runs tuning "
            "inside each outer training fold."
        ),
        "why": (
            "A single train/test split is a high-variance estimate: with 30 test rows one lucky row "
            "moves accuracy by more than three points. CV averages k estimates and uses every row for "
            "both training and validation, at k times the compute. More importantly, the splitting "
            "scheme encodes your assumptions about independence - a random fold on grouped or "
            "time-ordered data silently answers a different question than the one you asked."
        ),
        "where": [
            "Model selection and hyperparameter tuning",
            "Feature selection done inside the pipeline",
            "Imbalanced-class evaluation with stratified folds",
            "Time-series backtesting with forward chaining",
            "Grouped data: customers, patients, documents from one source",
            "Nested CV for an honest score after tuning",
        ],
        "how": [
            "Split indices into k folds, shuffled unless order is meaningful.",
            "For each fold, fit every preprocessing step on the k-1 training folds and only then transform the held-out fold.",
            "Train on the training folds and score on the held-out fold.",
            "Average the fold scores and report the spread - the per-fold values, not just the mean.",
            "For tuning, run CV inside each training fold (nested), or at minimum never touch the outer test set.",
            "Choose the scheme from the data structure: stratified for classes, grouped for entities, forward-chaining for time.",
            "Refit the final model on all data once the scheme has finished estimating and choosing.",
        ],
        "tradeoffs": [
            "k=5 or 10 reduces the variance of the estimate versus one split but costs k fits; leave-one-out is nearly unbiased and very expensive, with high variance of its own.",
            "Random folds assume rows are exchangeable; grouped and time-ordered data violate that and leak.",
            "Stratification helps rare classes but is meaningless when a class has one member.",
            "Shuffling before grouping can still leak if the group id is ignored by the splitter.",
            "Nested CV is honest but costs inner folds times outer folds fits.",
            "CV estimates the error of the procedure, not the uncertainty of one prediction - and it assumes the future resembles the folds.",
        ],
        "architecture": [
            "data -> splitter (KFold / Stratified / Group / TimeSeries) -> folds of indices",
            "for each fold: fit preprocessors on train -> transform validation -> fit model -> score",
            "scores -> mean and spread -> model choice",
            "outer loop estimates, inner loop tunes",
        ],
        "worked_example": (
            "24 rows from 6 customers, 4 near-identical rows each, scored by 1-NN on one feature. "
            "Random 4-fold gives 1.0 accuracy: every held-out row has a near-duplicate from the same "
            "customer in the training part. Group 6-fold, holding out a whole customer, gives 0.167: "
            "the model has never seen that customer and its nearest neighbour is a different customer "
            "with an unrelated label. Both numbers are correct; they estimate different questions, and "
            "only the second one is 'how will this do on a new customer?'. For the ordered series, "
            "random folds report MAE 3.87 against 4.71 for forward chaining - random folds trained on "
            "future values, so their mean sits closer to the test points."
        ),
        "skeleton": """import random

# 6 customers x 4 near-identical rows: rows of one customer are not independent.
LABELS = [0, 1, 1, 0, 1, 0]
rows = [
    {"group": g, "x": g * 10.0 + i * 0.1, "y": LABELS[g]}
    for g in range(6)
    for i in range(4)
]

def nearest_label(train, x):
    # TODO: label of the closest x in train
    ...

def accuracy(train, test):
    # TODO: fraction of test rows whose nearest neighbour has the same label
    ...

# TODO: random 4-fold scores
# TODO: group 6-fold scores (hold out one whole customer)
# TODO: time series - mean predictor, random folds vs forward chaining
""",
        "implementation": """import random

# 6 customers x 4 near-identical rows: rows from one customer are not independent.
LABELS = [0, 1, 1, 0, 1, 0]
rows = [
    {"group": g, "x": g * 10.0 + i * 0.1, "y": LABELS[g]}
    for g in range(6)
    for i in range(4)
]


def nearest_label(train, x):
    return min(train, key=lambda r: abs(r["x"] - x))["y"]


def accuracy(train, test):
    return sum(nearest_label(train, r["x"]) == r["y"] for r in test) / len(test)


order = list(range(len(rows)))
random.Random(0).shuffle(order)
random_scores = []
for fold in range(4):
    test_idx = order[fold::4]
    train = [rows[i] for i in range(len(rows)) if i not in set(test_idx)]
    random_scores.append(accuracy(train, [rows[i] for i in test_idx]))

group_scores = []
for group in range(6):
    train = [r for r in rows if r["group"] != group]
    test = [r for r in rows if r["group"] == group]
    group_scores.append(accuracy(train, test))

print("random 4-fold:", [round(s, 3) for s in random_scores], "mean:", round(sum(random_scores) / 4, 3))
print("group 6-fold: ", [round(s, 3) for s in group_scores], "mean:", round(sum(group_scores) / 6, 3))

# Time order: a mean predictor must never see the future.
values = [10, 12, 11, 14, 13, 16, 15, 18, 20, 19, 22, 24]


def mae(splits):
    errors = []
    for train_idx, test_idx in splits:
        mu = sum(values[i] for i in train_idx) / len(train_idx)
        errors += [abs(mu - values[i]) for i in test_idx]
    return sum(errors) / len(errors)


order = list(range(len(values)))
random.Random(0).shuffle(order)
random_splits = [
    ([i for i in order if i not in set(order[j::4])], order[j::4]) for j in range(4)
]
forward_splits = [([i for i in range(t)], [t]) for t in range(3, len(values))]
print("time random 4-fold MAE:", round(mae(random_splits), 2))
print("time forward-chain MAE:", round(mae(forward_splits), 2))""",
        "line_notes": [
            "A row is not an independent sample just because it is a row: the group column is the real unit.",
            "`nearest_label` is the entire model - 1-NN - so there is nothing else that could leak.",
            "Random folds shuffle indices; group folds remove a whole customer from training.",
            "The time-series part trains on the mean of the training indices, so random folds include future values in that mean.",
            "Forward chaining only trains on the past, which is what you can actually do at prediction time.",
            "Per-fold scores are printed because one mean hides the spread.",
        ],
        "expected_output": """random 4-fold: [1.0, 1.0, 1.0, 1.0] mean: 1.0
group 6-fold:  [0.0, 0.5, 0.5, 0.0, 0.0, 0.0] mean: 0.167
time random 4-fold MAE: 3.87
time forward-chain MAE: 4.71""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A churn model scores 0.94 with 5-fold CV but 0.71 on the next month's data. Diagnose the "
            "split before the model. (1) Are the rows independent? If each customer has several rows, "
            "random folds put the same customer on both sides and the model memorises the customer. "
            "(2) Is the target time-dependent? Random folds trained on future months. (3) Does any "
            "preprocessing run before the split - scaling, target encoding, feature selection? Target "
            "encoding is the classic leak: a category's encoding is computed from rows that end up in "
            "validation. Fix by moving every step inside the fold, choosing GroupKFold or "
            "TimeSeriesSplit, and comparing the CV estimate with the genuinely held-out future. If "
            "the gap closes, the model was fine and the estimate was wrong."
        ),
        "followups": [
            {
                "q": "Why is k=10 more expensive than a single 80/20 split?",
                "a": "It is 10 fits on 90% of the data plus 10 scorings, against one fit on 80%. k=5 is the usual compromise between cost and the variance of the estimate.",
            },
            {
                "q": "When is leave-one-out a bad idea?",
                "a": "It is nearly unbiased but can have high variance because the n models differ by one point and are highly correlated, and it costs n fits. With grouped data it leaks unless the whole group is removed. For unstable learners the LOO average can mislead.",
            },
            {
                "q": "What exactly is nested cross-validation?",
                "a": "An outer loop estimates performance and an inner loop selects hyperparameters on each outer training fold. The outer score is not the best inner score, so it is not optimistically biased by the tuning.",
            },
            {
                "q": "Why must preprocessing live inside the fold?",
                "a": "Any statistic computed on all rows - mean, std, target encoding, selected features - carries information from the validation fold into training. Pipelines exist to make that hard to get wrong.",
            },
            {
                "q": "How do you cross-validate a time series?",
                "a": "Forward chaining or a rolling origin: train on the past, validate on the next block, advance, never shuffle. Report per-origin errors and watch for drift, because the estimate assumes the future resembles the recent past.",
            },
        ],
        "spoken_answer": (
            "Cross-validation estimates generalisation by rotating which fold is held out, so every "
            "row is scored by a model that did not see it. The average matters less than the "
            "splitter: random folds assume independent, exchangeable rows. With repeated rows per "
            "customer you need group folds, with time series you need forward chaining, and with "
            "imbalanced classes you stratify. In my lesson the same 1-NN model scores 1.0 with "
            "random folds and 0.167 with grouped folds - random folds had near-duplicates from the "
            "same customer on both sides. That is the whole failure mode: the estimate is not wrong, "
            "it answers a different question. I also keep all preprocessing inside the fold, report "
            "the per-fold spread, and use nested CV when I tune."
        ),
        "project_drill": [
            {
                "q": "The ml-cross-validation snippet in app/coach/content/mentor_code_ml.py uses KFold(5, shuffle=True) on iris. Why is that acceptable there but wrong for a time series?",
                "a": "Iris rows are independent samples with no order - shuffling changes nothing about the meaning of a fold. Time-series rows are not exchangeable: a shuffled fold trains on the future. The splitter must match the data's dependence structure, not the habit.",
            },
            {
                "q": "The same snippet prints scores.mean() and scores.std(). Why report both?",
                "a": "A mean of 0.96 with one fold at 0.60 is a very different model from four folds near 0.96 - the spread tells you whether the estimate is stable and whether one subset is hard. The mean alone hides that.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py is a fixed labelled set with a pass condition. How is that related to cross-validation?",
                "a": "It is the same principle without folds: measure on cases that were not used to build the judge. It is a held-out evaluation set, and its pass rule (every correct above every wrong) is deliberately sensitive to spread rather than average.",
            },
            {
                "q": "app/coach/evaluation.py blends the judge with a deterministic rubric before scoring. Why does that make the eval set more, not less, necessary?",
                "a": "The blend is a variance-reduction trick, but it still has a bias, and the caps still apply. Only running the labelled set after every change shows whether the whole procedure - rubric, judge, blend - still ranks correct answers above wrong ones.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py says a fake judge in unit tests checks only the plumbing. Why separate that from scripts/run_answer_set.py?",
                "a": "The fake judge is deterministic and fast, so it tests the harness; the real judge is noisy and slow, so it is evaluated separately on the labelled set. Mixing them would either make tests flaky or hide the judge's real variance.",
            },
        ],
        "exercise": (
            "Small step: run it. Then change the four rows per customer to one and check that random "
            "and group folds converge - with one row per customer there is nothing left to leak."
        ),
        "common_errors": [
            "Shuffling time-ordered rows.",
            "Splitting after preprocessing or feature selection.",
            "Ignoring groups: the same user, patient or document on both sides.",
            "Choosing hyperparameters on the outer test folds.",
            "Reporting a mean without the per-fold spread.",
            "Comparing models tuned on different folds.",
        ],
        "modifications": [
            "Change LABELS to [0, 0, 1, 1, 0, 0] and compare the group score - which held-out customer is hardest, and why?",
            "Use 2 folds instead of 4: what happens to the random-fold estimate and its spread?",
            "Add a target-encoded feature computed before the split and watch the random-fold score inflate.",
            "Replace the mean predictor in the time-series part with a linear trend fit and compare forward-chain MAE.",
        ],
        "challenge": (
            "Write a nested CV for a k-NN classifier over k in {1, 3, 5}: report the outer score for "
            "the inner-chosen k and compare it with the best inner score. Explain the gap."
        ),
        "interview": [
            {"q": "Why can random k-fold leak on grouped data?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is nested cross-validation and when do you need it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you validate a time-series model?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-activation": {
        "depth": "full",
        "intro": (
            "In one sentence: the activation function is the only non-linearity in a neuron, so it "
            "decides both what the network can represent and how much gradient survives the trip "
            "backwards. This lesson proves the linear-collapse argument, builds a shape no line can "
            "fit from ReLUs, measures saturation, and shows why softmax must subtract its max."
        ),
        "what": (
            "An activation is the element-wise non-linear function applied to a neuron's "
            "pre-activation z = w*x + b. It sets the neuron's output and, through its derivative, the "
            "share of the upstream gradient that flows back. Common choices: ReLU (cheap, sparse, "
            "non-saturating for positive z), sigmoid and tanh (bounded but saturating), GELU (smooth, "
            "standard in transformers), and softmax (not a hidden activation - it turns logits into a "
            "distribution at the output)."
        ),
        "why": (
            "Without a non-linearity, composing affine layers is affine: depth buys nothing. With "
            "one, the network can approximate non-linear functions, and the derivative decides "
            "whether training works at all. A saturated sigmoid has derivative at most 0.25 and "
            "nearly 0 in the tails, so gradients vanish with depth; ReLU has derivative exactly 1 on "
            "the positive side but 0 on the negative side, which is the dying-ReLU risk. The forward "
            "shape is the easy part; the derivative range is what makes or breaks training."
        ),
        "where": [
            "Every hidden layer of every neural network",
            "Output heads: softmax for multi-class, sigmoid for binary, identity for regression",
            "Gates (sigmoid) and candidate states (tanh) in LSTM and GRU cells",
            "Attention scores: softmax over keys",
            "Mixture-of-experts routing: softmax over experts",
        ],
        "how": [
            "Compute the pre-activation z = w*x + b.",
            "Apply the function: relu(z) = max(0, z); sigmoid(z) = 1/(1+e^-z); tanh(z); GELU(z) = z*Phi(z) approximately.",
            "In the backward pass multiply the upstream gradient by the derivative at z.",
            "ReLU derivative: 1 for z>0, 0 for z<0, and a convention (usually 0) at 0.",
            "Sigmoid derivative: s*(1-s), maximum 0.25 at z=0, tending to 0 as |z| grows.",
            "Tanh derivative: 1 - tanh(z)^2, maximum 1 at z=0, tending to 0 as |z| grows.",
            "Softmax: subtract the maximum before exponentiating - the ratio is unchanged and exp(v - max) <= 1 cannot overflow.",
        ],
        "tradeoffs": [
            "ReLU: cheap and non-saturating for z>0, but units can die (zero gradient forever) and it is not zero-centred.",
            "Leaky ReLU and GELU keep a small gradient for negatives and are smoother, at some compute cost.",
            "Sigmoid and tanh: bounded, useful for gates and probabilities, but saturating gradients make deep stacks hard to train.",
            "Softmax: normalised and interpretable as probabilities, but couples all logits and is sensitive to extreme values.",
            "Activation choice rarely beats data and architecture, but it can decide whether training converges at all.",
            "The derivative's range matters more than the forward shape: it is a multiplier repeated at every layer.",
        ],
        "architecture": [
            "neuron: z = w*x + b -> a = g(z) -> next layer",
            "backward: dL/dz = dL/da * g'(z); dL/dw = dL/dz * x",
            "deep stack: product of g'(z) over layers -> vanishing if each factor is below 1",
            "output: softmax or sigmoid -> cross-entropy loss",
        ],
        "worked_example": (
            "Two affine layers with weights 2 then -1 and biases 1 then 2 give -5 at x=3 - exactly "
            "what the collapsed single layer -2x+1 gives. The ReLU tent relu(x) - 2*relu(x-1) + "
            "relu(x-2) evaluates to [0, 0.5, 1, 0.5, 0]: the straight line through its endpoints at "
            "x=1 would be 0, but the tent peaks at 1, so no linear function can represent it. At "
            "x=-8 sigmoid's derivative is 0.00034 and tanh's rounds to 0.00000, while ReLU's is 0 - "
            "saturation is not a sigmoid-only problem. And softmax([1000, 1001, 1002]) works only "
            "because the max is subtracted; naive exp overflows."
        ),
        "skeleton": """import math

def relu(x):
    # TODO
    ...

def sigmoid(x):
    # TODO
    ...

def softmax(logits):
    # TODO: subtract the max first
    ...

# TODO: show two linear layers collapse to one
# TODO: show a ReLU tent that no line can fit
# TODO: print derivatives at -8, -2, 2, 8
# TODO: show softmax is shift-invariant and naive exp overflows
""",
        "implementation": """import math


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def relu(x):
    return max(0.0, x)


def softmax(logits):
    top = max(logits)
    exps = [math.exp(v - top) for v in logits]
    total = sum(exps)
    return [e / total for e in exps]


# 1. Without an activation, two linear layers are one linear layer.
x = 3.0
hidden = 2.0 * x + 1.0
two_layers = -1.0 * hidden + 2.0
collapsed = (2.0 * -1.0) * x + (1.0 * -1.0 + 2.0)
print("two linear layers:", two_layers, "collapsed:", collapsed)

# 2. ReLU adds kinks: this tent is not any single straight line.
def tent(v):
    return relu(v) - 2 * relu(v - 1) + relu(v - 2)


points = [-1.0, 0.5, 1.0, 1.5, 3.0]
print("tent:", [tent(p) for p in points])
print("the line through the ends at x=1.0:", 0.0)

# 3. Saturation: the derivative is the gradient that flows backwards.
print(f"{'x':>5} {'relu':>6} {'sigmoid':>8} {'tanh':>7}")
for v in (-8.0, -2.0, 2.0, 8.0):
    s = sigmoid(v)
    print(f"{v:>5.1f} {1.0 if v > 0 else 0.0:>6.1f} {s * (1 - s):>8.5f} {1 - math.tanh(v) ** 2:>7.5f}")

# 4. Softmax: a distribution, shift-invariant, and safe only with max subtraction.
print("softmax([2, 1, 0]):", [round(p, 3) for p in softmax([2.0, 1.0, 0.0])])
print("softmax([102, 101, 100]):", [round(p, 3) for p in softmax([102.0, 101.0, 100.0])])
try:
    [math.exp(v) for v in (1000.0, 1001.0, 1002.0)]
except OverflowError:
    print("naive exp(1000): OverflowError")""",
        "line_notes": [
            "The collapse identity W2(W1x+b1)+b2 is the whole 'why non-linearity' argument in one line.",
            "The tent is three ReLUs: every kink adds one linear piece.",
            "The derivative table is the multiplier applied at each layer on the way back.",
            "sigmoid'(8) is 0.00034, not 0 - twenty such layers give about 1e-70.",
            "Softmax subtracts the max, so exp(v - max) <= 1: no overflow, same ratios.",
            "The OverflowError line is the bug the stable version prevents.",
        ],
        "expected_output": """two linear layers: -5.0 collapsed: -5.0
tent: [0.0, 0.5, 1.0, 0.5, 0.0]
the line through the ends at x=1.0: 0.0
    x   relu  sigmoid    tanh
 -8.0    0.0  0.00034 0.00000
 -2.0    0.0  0.10499 0.07065
  2.0    1.0  0.10499 0.07065
  8.0    1.0  0.00034 0.00000
softmax([2, 1, 0]): [0.665, 0.245, 0.09]
softmax([102, 101, 100]): [0.665, 0.245, 0.09]
naive exp(1000): OverflowError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Loss stops improving after a few epochs and half the ReLU units output exactly 0 for "
            "every input. Diagnose: log the fraction of dead units per layer and the gradient norm "
            "per layer. A large learning rate can push a unit's pre-activation negative for the whole "
            "dataset; then relu' is 0 everywhere and it never recovers. Fixes: lower the learning "
            "rate, use Leaky ReLU or GELU, initialise with He init, or add normalisation. Second "
            "classic: a sigmoid output with MSE loss - the gradient contains s' <= 0.25, so learning "
            "crawls; use logits with cross-entropy. Third: nan probabilities from softmax - check for "
            "exp of large logits and subtract the max. Reproduce with a fixed seed and compare "
            "gradient norms before and after the fix."
        ),
        "followups": [
            {
                "q": "Why not just use a linear activation?",
                "a": "A composition of affine maps is affine, so depth collapses to a single matrix. Without a non-linearity there is no universal approximation and XOR remains unsolvable.",
            },
            {
                "q": "Why does ReLU help with vanishing gradients compared with sigmoid?",
                "a": "Its derivative is exactly 1 for positive pre-activations, so the activation does not shrink the gradient. The chain still contains weight matrices, which is why initialisation and normalisation matter, but the activation itself is no longer the bottleneck.",
            },
            {
                "q": "What is dying ReLU and how do you detect it?",
                "a": "A unit whose pre-activation is negative for all inputs: output 0, gradient 0, weights frozen. Detect it by logging per-unit activation rates; fix with a lower learning rate, Leaky ReLU, GELU or better initialisation.",
            },
            {
                "q": "Why is softmax used at the output but rarely in hidden layers?",
                "a": "It forces the vector onto the simplex - all positive, summing to 1 - which destroys magnitude information and couples units. Hidden layers want independent features; the output wants a distribution over classes.",
            },
            {
                "q": "Does the choice of activation still matter?",
                "a": "Less than data, architecture and optimiser, but it matters at the margin: GELU/SiLU in transformers, ReLU in CNNs and MLPs, sigmoid and tanh in gates. Reason about the derivative's saturation range, not the forward shape.",
            },
        ],
        "spoken_answer": (
            "An activation is the non-linear element in a neuron. Without it, two affine layers "
            "collapse into one - I can show that with a single line of algebra - so depth would be "
            "pointless. With it, the network can represent piecewise functions: a tent built from "
            "three ReLUs is not any straight line. What matters for training is the derivative: "
            "sigmoid's is at most 0.25 and nearly zero in the tails, so deep stacks vanish; ReLU's is "
            "exactly one on the positive side but zero on the negative side, so units can die. "
            "Softmax is a different animal: it is for the output layer, it turns logits into a "
            "distribution, and it must subtract the max to avoid overflow. I choose activations by "
            "the derivative range they need, and I test the network's ability to fit a tiny "
            "non-linear function before trusting anything bigger."
        ),
        "project_drill": [
            {
                "q": "The dl-activation snippet in app/coach/content/mentor_code_ml.py reads sigmoid'(0) as (sigmoid * (1 - sigmoid))[3] with x = np.linspace(-3, 3, 7). Why is index 3 the maximum derivative?",
                "a": "Index 3 is x=0. s(1-s) is a downward parabola in s, maximised at s=0.5, which happens exactly at z=0 - so 0.25 is the best-case gradient multiplier a sigmoid can offer.",
            },
            {
                "q": "The same snippet prints relu, leaky, sigmoid and tanh on the same grid. Which are bounded, and what follows?",
                "a": "Sigmoid and tanh are bounded in (0,1) and (-1,1); ReLU and Leaky ReLU are unbounded above. Bounded activations saturate - their derivatives go to zero in the tails - which is the trade-off the table shows numerically.",
            },
            {
                "q": "app/coach/content/extended.py's dl-activation entry says 'ReLU ... can die'. Where does the code show it?",
                "a": "At x=-2 the ReLU derivative is 0.0 and at -8 it is also 0.0: a unit whose pre-activation stays negative receives zero gradient no matter how large the upstream error, so its weights never move again.",
            },
            {
                "q": "The dl-transformer snippet in mentor_code_ml.py uses h = np.maximum(0, x @ W[3]) for the feed-forward. Why is ReLU acceptable in a toy block, and what do real transformers use?",
                "a": "The toy only checks shapes, so any non-linearity works; ReLU is the simplest. Real transformers mostly use GELU or SiLU, which are smooth and keep a small gradient for negatives - the dying-unit risk is lower across many layers.",
            },
            {
                "q": "The dl-attention snippet in mentor_code_ml.py computes softmax as exp(x - max) / sum. What would break without the subtraction?",
                "a": "exp of large logits overflows to inf and the division yields nan. My lesson catches the OverflowError for [1000, 1001, 1002]; the subtraction makes the largest exponent exp(0)=1 while preserving every ratio.",
            },
        ],
        "exercise": (
            "Small step: run it. Then replace ReLU in the tent with GELU, approximated by "
            "0.5*x*(1 + tanh(sqrt(2/pi)*(x + 0.044715*x**3))), and compare the five values - explain "
            "why the shape is smoother and the peak moves."
        ),
        "common_errors": [
            "Stacking linear layers and expecting more capacity.",
            "Using sigmoid in deep hidden layers and blaming the optimiser for vanishing gradients.",
            "Forgetting that ReLU is non-differentiable at 0, so the convention matters.",
            "Naive softmax without max subtraction.",
            "Pairing softmax with MSE instead of logits with cross-entropy.",
            "Judging an activation by its forward shape and ignoring its derivative range.",
        ],
        "modifications": [
            "Replace ReLU with Leaky ReLU (0.1x for negatives) in the tent and see which values change.",
            "Compute GELU's derivative numerically and compare with ReLU at -2 and 2.",
            "Build a 20-layer sigmoid stack and print the gradient at x=8 - how small is it?",
            "Remove the max subtraction in softmax and run with [1000, 1001, 1002]: catch the error and explain it.",
        ],
        "challenge": (
            "Implement a 2-layer ReLU network by hand on XOR (forward and backward), train it with "
            "gradient descent, and show why one hidden unit cannot fit all four points. Then swap "
            "ReLU for sigmoid and compare the epochs to convergence."
        ),
        "interview": [
            {"q": "Prove that a deep linear network is just a linear model.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does ReLU mitigate vanishing gradients, and what can go wrong instead?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you pick sigmoid over ReLU?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-batchnorm": {
        "depth": "full",
        "intro": (
            "In one sentence: BatchNorm standardises each feature across the batch while LayerNorm "
            "standardises each example across its features - and that axis difference decides when "
            "each one is usable. This lesson shows the coupling numerically, tracks running "
            "statistics through train and eval mode, and explains why transformers chose LayerNorm."
        ),
        "what": (
            "A normalisation layer standardises activations, then applies a learnable scale and "
            "shift. BatchNorm computes the mean and variance of each feature over the batch; "
            "LayerNorm computes them over the features of each example. Both output "
            "(x - mean) / sqrt(var + eps) * gamma + beta. BatchNorm keeps running statistics for "
            "inference; LayerNorm has no state because its statistics come from the example itself."
        ),
        "why": (
            "Normalised activations keep the scale stable across layers, which allows higher "
            "learning rates and makes training less sensitive to initialisation. The two variants "
            "encode different assumptions: BatchNorm assumes examples are exchangeable and batches "
            "are large; LayerNorm assumes each example must be self-contained. That is exactly why "
            "transformers - variable-length sequences, small batches, generation one token at a "
            "time - use LayerNorm."
        ),
        "where": [
            "CNNs: BatchNorm after convolutions",
            "Transformers: LayerNorm (pre-norm or post-norm) around attention and MLP blocks",
            "RNNs: LayerNorm at each time step",
            "Small-batch or online settings: LayerNorm, GroupNorm or RMSNorm instead of BatchNorm",
            "Diffusion U-Nets: GroupNorm",
        ],
        "how": [
            "Compute the mean and variance along the normalisation axis: batch for BatchNorm, features for LayerNorm.",
            "Normalise: x_hat = (x - mean) / sqrt(var + eps).",
            "Scale and shift: y = gamma * x_hat + beta with learnable gamma, beta.",
            "Backward: the gradient flows through the mean and variance too, so elements along the axis are coupled.",
            "BatchNorm in train mode updates running_mean and running_var with momentum; eval mode reads them.",
            "LayerNorm has no running state: the same formula applies in train and eval.",
        ],
        "tradeoffs": [
            "BatchNorm: fast and stable for CNNs, but couples examples (one sample's output depends on the rest) and fails with small batches; it needs train/eval bookkeeping.",
            "LayerNorm: per example, works with any batch size and variable lengths, but normalises across features - it assumes feature statistics should be shared within a token.",
            "Both add gamma/beta; without them the layer can only remove information, not restore it.",
            "BatchNorm's running stats can drift if the inference distribution differs from training.",
            "GroupNorm is a middle ground for small batches; RMSNorm drops the mean subtraction and is cheaper.",
            "Normalisation is not regularisation in the dropout sense, though BatchNorm's batch noise has a mild regularising effect.",
        ],
        "architecture": [
            "activation x (N, F) -> mean/var along the chosen axis -> x_hat -> gamma, beta -> output",
            "BatchNorm: axis = N (per feature); state: running_mean, running_var",
            "LayerNorm: axis = F (per example); no state",
            "backward: gradient through the affine, then through the normalisation including the mean/var terms",
        ],
        "worked_example": (
            "A batch of 4 samples by 3 features with one outlier [30, -10, 20] has batch means "
            "[11.36, 1.09, 8.52]. Row 0's BatchNorm output is [1.679, -1.662, 1.706]. Removing the "
            "outlier changes row 1's BatchNorm output from [-0.544, 0.345, -0.363] to "
            "[0.054, -0.645, 1.035] - the same row, a different answer, because the batch changed. "
            "LayerNorm row 1 is [0.339, -1.359, 1.019] with or without the outlier, and every row's "
            "normalised values average to 0. That coupling difference is why transformers use "
            "LayerNorm."
        ),
        "skeleton": """import numpy as np

rng = np.random.default_rng(0)
batch = rng.normal(5, 3, size=(4, 3))
batch[0] = [30.0, -10.0, 20.0]  # one outlier

def batch_norm(x, eps=1e-5):
    # TODO: mean/var per feature (axis=0)
    ...

def layer_norm(x, eps=1e-5):
    # TODO: mean/var per sample (axis=1, keepdims=True)
    ...

# TODO: print normalised rows and their means
# TODO: show row 1 changes when the outlier is removed for BatchNorm but not LayerNorm
# TODO: running statistics and an eval-mode example
""",
        "implementation": """import numpy as np

rng = np.random.default_rng(0)
batch = rng.normal(5, 3, size=(4, 3))  # 4 samples, 3 features
batch[0] = [30.0, -10.0, 20.0]  # one outlier sample


def batch_norm(x, eps=1e-5):
    mean = x.mean(axis=0)  # per feature, across the batch
    var = x.var(axis=0)
    return (x - mean) / np.sqrt(var + eps), mean, var


def layer_norm(x, eps=1e-5):
    mean = x.mean(axis=1, keepdims=True)  # per sample, across features
    var = x.var(axis=1, keepdims=True)
    return (x - mean) / np.sqrt(var + eps), mean, var


bn, bn_mean, bn_var = batch_norm(batch)
ln, ln_mean, ln_var = layer_norm(batch)
print("batch mean per feature:", bn_mean.round(2))
print("batch norm row 0:", bn[0].round(3))
print("layer mean per sample:", ln_mean.ravel().round(2))
print("layer norm row 0:", ln[0].round(3))
print("layer norm row means:", [round(float(v), 3) + 0.0 for v in ln.mean(axis=1)])

# One sample's BatchNorm output depends on the others; LayerNorm does not.
bn_without, _, _ = batch_norm(batch[1:])
ln_without, _, _ = layer_norm(batch[1:])
print("batch row 1 with outlier:", bn[1].round(3), "without:", bn_without[0].round(3))
print("layer row 1 with outlier:", ln[1].round(3), "without:", ln_without[0].round(3))

# Train mode updates running statistics; eval mode reuses them.
running_mean = np.zeros(3)
running_var = np.ones(3)
for _ in range(3):
    _, mean, var = batch_norm(batch)
    running_mean = 0.9 * running_mean + 0.1 * mean
    running_var = 0.9 * running_var + 0.1 * var
print("running mean after 3 steps:", running_mean.round(2))
single = batch[2:3]
eval_out = (single - running_mean) / np.sqrt(running_var + 1e-5)
print("eval-mode row 2:", eval_out.round(3))

# Learnable scale and shift are applied after normalising.
gamma, beta = np.array([2.0, 1.0, 0.5]), np.array([1.0, 0.0, -1.0])
print("batch norm row 0 * gamma + beta:", (bn[0] * gamma + beta).round(3))""",
        "line_notes": [
            "axis=0 for BatchNorm is the point: each feature is normalised across examples.",
            "axis=1 for LayerNorm normalises each example independently - no other row can affect it.",
            "keepdims=True keeps the mean broadcastable against the (N, F) matrix.",
            "eps prevents division by zero when a feature is constant in the batch.",
            "The running-statistics loop is exactly what train mode does; eval mode only reads the buffers.",
            "gamma and beta are applied after normalisation, so the layer can even represent the identity.",
        ],
        "expected_output": """batch mean per feature: [11.36  1.09  8.52]
batch norm row 0: [ 1.679 -1.662  1.706]
layer mean per sample: [13.33  4.93  6.55  3.15]
layer norm row 0: [ 0.981 -1.373  0.392]
layer norm row means: [0.0, 0.0, 0.0, 0.0]
batch row 1 with outlier: [-0.544  0.345 -0.363] without: [ 0.054 -0.645  1.035]
layer row 1 with outlier: [ 0.339 -1.359  1.019] without: [ 0.339 -1.359  1.019]
running mean after 3 steps: [3.08 0.3  2.31]
eval-mode row 2: [[0.998 2.11  0.161]]
batch norm row 0 * gamma + beta: [ 4.358 -1.662 -0.147]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A model trains well but validation loss jumps whenever model.eval() is forgotten. "
            "Diagnose: print model.training and run the same batch in both modes. If BatchNorm "
            "normalises a single validation example with its own statistics, the output depends on "
            "the other examples in that batch - and with batch size 1 the variance is 0, so the "
            "output is just beta. Fixes: call eval(), use the running stats, and never evaluate with "
            "a different batch composition than production. Second failure: loss turns nan right "
            "after adding BatchNorm - check eps with a constant feature (zero variance) and check the "
            "normalisation axis. Third: small-batch training is unstable with BatchNorm - switch to "
            "GroupNorm or LayerNorm."
        ),
        "followups": [
            {
                "q": "Why does BatchNorm need running statistics but LayerNorm does not?",
                "a": "At inference an example may arrive alone. BatchNorm was trained with batch statistics, and using them at inference would make predictions depend on the batch. LayerNorm computes its statistics from the example itself, so train and eval are identical.",
            },
            {
                "q": "Where do you place LayerNorm in a transformer block, and does it matter?",
                "a": "Pre-norm (before attention and MLP) trains more stably without warmup and is standard for deep models; post-norm (after the residual) matches the original paper but needs careful warmup. In pre-norm the residual path stays unnormalised, which is the point.",
            },
            {
                "q": "Why does BatchNorm often allow a larger learning rate?",
                "a": "Normalised activations make the loss surface better conditioned and reduce sensitivity to weight scale, so gradients are less likely to explode and a larger step is safe.",
            },
            {
                "q": "Is BatchNorm a regulariser?",
                "a": "A little: batch statistics add noise, which has a mild regularising effect. But do not rely on it - use dropout or weight decay for that, and remember it changes the loss you are optimising.",
            },
            {
                "q": "What is the difference for a (batch, seq, dim) tensor?",
                "a": "BatchNorm over (batch, seq) per dim is awkward with variable lengths and couples examples; LayerNorm over dim per (batch, seq) position is independent of batch size and works for any sequence length - the reason transformers use it.",
            },
        ],
        "spoken_answer": (
            "Normalisation layers standardise activations and then apply a learnable scale and "
            "shift. BatchNorm uses the mean and variance of each feature across the batch, so one "
            "example's output depends on the others in the batch - I show that by removing an "
            "outlier and watching row 1 change. It needs running statistics at inference, and it "
            "struggles with small batches. LayerNorm uses the mean and variance across features "
            "within each example, so it is self-contained, has no state and works for any batch "
            "size - which is why transformers use it, especially with variable-length sequences. "
            "Both help optimisation: better conditioning, higher learning rates. The debugging "
            "classic is forgetting eval() so BatchNorm keeps using batch statistics."
        ),
        "project_drill": [
            {
                "q": "The dl-batchnorm snippet in app/coach/content/mentor_code_ml.py returns (normalized, mean, var). Why return the statistics as well?",
                "a": "So the caller can inspect them - and in a real layer they are exactly what gets written into the running buffers during training. The snippet keeps the function pure and prints the means and stds to prove the normalisation worked.",
            },
            {
                "q": "The same snippet prints x.std(axis=0) before and normalized.std(axis=0) after. Why is the after value not exactly 1?",
                "a": "Normalisation divides by sqrt(var + eps), which is slightly larger than the std, so the result is slightly below 1 - and the printed values are rounded. It is a good reminder that eps is not cosmetic.",
            },
            {
                "q": "app/coach/content/extended.py's dl-batchnorm entry says BatchNorm 'couples examples'. Which of my lines proves it?",
                "a": "The two 'batch row 1' prints: with the outlier the row is [-0.544, 0.345, -0.363], without it [0.054, -0.645, 1.035]. The row itself did not change - only its batch-mates did - while the LayerNorm row is identical in both runs.",
            },
            {
                "q": "The dl-transformer snippet in mentor_code_ml.py adds residuals but applies no LayerNorm. What would adding one change?",
                "a": "The toy only prints shapes, so nothing changes there; in a real deep block a pre-norm keeps the residual stream's scale controlled and stabilises training. The snippet is a shape demo, not a trainable transformer - the omission is honest but worth noting.",
            },
            {
                "q": "app/domain/text.py also defines normalize(). Is it related to BatchNorm?",
                "a": "No - it lowercases and collapses whitespace for text matching. Same word, different job: statistical normalisation centres and scales numbers, text normalisation canonicalises strings. Confusing them in an interview is a quick way to sound vague.",
            },
        ],
        "exercise": (
            "Small step: run it. Then change the outlier to [3, 2, 4] (not an outlier) and check "
            "that BatchNorm row 1 and LayerNorm row 1 still disagree - they should, but by less. "
            "Explain why the difference shrinks."
        ),
        "common_errors": [
            "Forgetting model.eval() before validation (BatchNorm keeps using batch statistics).",
            "Normalising over the wrong axis.",
            "Using BatchNorm with batch size 1 in training.",
            "Applying gamma/beta before normalisation, or forgetting them.",
            "Treating LayerNorm and BatchNorm as interchangeable in a transformer.",
            "Updating running stats in eval mode (or not updating them in train mode).",
        ],
        "modifications": [
            "Set eps=0 and see what happens when a feature is constant in the batch.",
            "Change momentum from 0.9 to 0.1 and compare running_mean after 3 steps.",
            "Use 2 samples instead of 4 and compare how much BatchNorm row 1 changes when the other is removed.",
            "Implement RMSNorm (no mean subtraction) and compare row 0 with LayerNorm.",
        ],
        "challenge": (
            "Implement a training loop for a 2-layer MLP on a tiny two-class spiral dataset with "
            "and without LayerNorm, and compare the loss curves and the sensitivity to the learning "
            "rate. Generate the data yourself - no downloads."
        ),
        "interview": [
            {"q": "BatchNorm vs LayerNorm: when do you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does BatchNorm behave differently in train and eval mode?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why do transformers use LayerNorm?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-positional-encoding": {
        "depth": "full",
        "intro": (
            "In one sentence: attention is permutation-invariant, so order has to be injected - and "
            "the clever part of sinusoidal and rotary encodings is that a fixed offset produces a "
            "constant dot product. This lesson builds the table, verifies the relative-offset "
            "property numerically, implements RoPE, and proves with attention that order is "
            "invisible without an encoding."
        ),
        "what": (
            "Positional encoding adds order information to a model whose core operation ignores "
            "order. Encodings are absolute (sinusoidal, learned) or relative (RoPE rotates queries "
            "and keys by position; ALiBi adds a distance bias to the scores). The encoding is usually "
            "added to the token embedding, x_i = token_i + pos_i, though RoPE is applied to q and k "
            "instead."
        ),
        "why": (
            "Language, code and time series are ordered, and attention has no recurrence or "
            "convolution to infer order from. The encoding also determines what generalises: "
            "absolute encodings are tied to specific positions and extrapolate poorly, while "
            "relative schemes make the score a function of the offset, which transfers better to "
            "longer contexts."
        ),
        "where": [
            "Every transformer: encoders, decoders, vision transformers (2-D), speech models",
            "Long-context models: RoPE scaling variants and ALiBi slopes",
            "Diffusion transformers: position embeddings for patches and timesteps",
            "Retrieval rerankers: the position of the passage in the query",
        ],
        "how": [
            "Compute a vector per position and add it to the token embedding: x_i = token_i + pos_i.",
            "Sinusoidal: for the dimension pair j, angle = pos / 10000^(2j/d); even dims sin, odd dims cos.",
            "Each pair rotates at its own frequency: low dimensions change fast, high dimensions slowly.",
            "Because rotations compose, PE(pos + k) is a linear function of PE(pos), so the dot product depends only on k.",
            "Learned: one trainable vector per position, capped at the maximum length seen in training.",
            "RoPE: rotate q and k (not the embedding) by pos * theta_i, so q.k depends on the relative offset.",
            "ALiBi: subtract a per-head slope times the distance from the attention scores.",
        ],
        "tradeoffs": [
            "Sinusoidal: no parameters, deterministic, relative-offset property; but absolute and fixed - extrapolation is weak.",
            "Learned absolute: flexible and simple, but cannot represent positions beyond the trained range and has no relative structure.",
            "RoPE: relative in the dot product, no added parameters, compatible with KV caching; but it needs scaling tricks for long contexts.",
            "ALiBi: cheap and extrapolates well, but it is a bias rather than a representation and is less expressive.",
            "Adding vs concatenating: adding is free but entangles position with content; concatenation costs dimensions.",
            "Position information can hurt: for bag-of-words tasks, forced order is noise.",
        ],
        "architecture": [
            "token embedding (seq, d) + positional table (seq, d) -> transformer block",
            "attention scores: QK^T; with RoPE the rotation is applied to Q and K before the product",
            "sinusoidal: fixed table; learned: embedding matrix; RoPE: per-pair rotation; ALiBi: score bias",
        ],
        "worked_example": (
            "With d_model=4 the table starts [0, 1, 0, 1] at position 0 - sin 0 = 0 for even dims, "
            "cos 0 = 1 for odd dims. Position 1 is [0.841, 0.54, 0.01, 1.0]: the first pair rotated by "
            "1 radian, the second by 0.01. For a fixed offset the dot product between rows is "
            "constant: offset 1 gives 1.54 at every starting position, offset 2 gives 0.584, offset 3 "
            "gives 0.01 - the signature of the rotation property. RoPE shows the same with a gap of 1: "
            "0.518 at positions 0, 1 and 5. Attention on the tokens of 'dog bites man' gives mean "
            "output [0.737, 0.737] in any order; adding the position table makes the mean change when "
            "the order changes: [1.36, 0.991] versus [1.3, 1.305]."
        ),
        "skeleton": """import math

def sinusoidal(max_len, d_model, base=10000.0):
    # TODO: one row per position; sin for even i, cos for odd i;
    # angle = pos / base ** (2 * (i // 2) / d_model)
    ...

# TODO: print the first rows
# TODO: show dot(enc[p], enc[p + offset]) does not depend on p
# TODO: implement rope(vec, pos, theta) and show the same for q . k
# TODO: attention_mean(tokens), then compare a sentence with its reordering
""",
        "implementation": """import math


def sinusoidal(max_len, d_model, base=10000.0):
    table = []
    for pos in range(max_len):
        row = []
        for i in range(d_model):
            omega = 1 / (base ** (2 * (i // 2) / d_model))
            angle = pos * omega
            row.append(math.sin(angle) if i % 2 == 0 else math.cos(angle))
        table.append(row)
    return table


enc = sinusoidal(6, 4)
for pos, row in enumerate(enc[:4]):
    print(pos, [round(v, 3) for v in row])

# For a fixed offset the dot product is independent of where you start:
# each (sin, cos) pair is just a rotation by omega * offset.
for offset in (1, 2, 3):
    dots = [round(sum(a * b for a, b in zip(enc[p], enc[p + offset])), 3) for p in range(6 - offset)]
    print(f"offset {offset}:", dots)


# RoPE rotates q and k by their position; the dot product depends only on the gap.
def rope(vec, pos, theta=0.5):
    c, s = math.cos(pos * theta), math.sin(pos * theta)
    x, y = vec
    return [x * c - y * s, x * s + y * c]


q, k = [1.0, 0.5], [0.5, 1.0]
for gap in (1, 2):
    dots = [round(sum(a * b for a, b in zip(rope(q, p), rope(k, p + gap))), 3) for p in (0, 1, 5)]
    print(f"rope gap {gap}:", dots)


# Attention without positions cannot tell an order: the mean output is unchanged.
def softmax(xs):
    e = [math.exp(x - max(xs)) for x in xs]
    total = sum(e)
    return [v / total for v in e]


def attention_mean(tokens):
    weights = [softmax([sum(a * b for a, b in zip(qi, kj)) for kj in tokens]) for qi in tokens]
    out = [[sum(w * v[d] for w, v in zip(row, tokens)) for d in range(2)] for row in weights]
    return [round(sum(o[d] for o in out) / len(out), 3) for d in range(2)]


sentence = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]  # dog, bites, man
reordered = [sentence[2], sentence[0], sentence[1]]  # man, dog, bites
print("mean attention, original:  ", attention_mean(sentence))
print("mean attention, reordered: ", attention_mean(reordered))
with_pos = [[a + b for a, b in zip(tok, enc[i])] for i, tok in enumerate(sentence)]
with_pos_reordered = [[a + b for a, b in zip(tok, enc[i])] for i, tok in enumerate(reordered)]
print("with positions, original:  ", attention_mean(with_pos))
print("with positions, reordered: ", attention_mean(with_pos_reordered))""",
        "line_notes": [
            "i // 2 pairs the dimensions: both dims of a pair share one frequency.",
            "The geometric progression 10000^(2j/d) gives wavelengths from 2*pi to 2*pi*10000 - short for local, long for global.",
            "The dot product is constant for a fixed offset because each pair contributes cos(omega * offset).",
            "rope rotates both vectors by their own position, so only the relative rotation survives the dot product.",
            "attention_mean averages the outputs: permuting the inputs permutes the outputs, so the mean is unchanged.",
            "Adding the encoding to the token vector is what lets attention see order at all.",
        ],
        "expected_output": """0 [0.0, 1.0, 0.0, 1.0]
1 [0.841, 0.54, 0.01, 1.0]
2 [0.909, -0.416, 0.02, 1.0]
3 [0.141, -0.99, 0.03, 1.0]
offset 1: [1.54, 1.54, 1.54, 1.54, 1.54]
offset 2: [0.584, 0.584, 0.584, 0.584]
offset 3: [0.01, 0.01, 0.01]
rope gap 1: [0.518, 0.518, 0.518]
rope gap 2: [-0.091, -0.091, -0.091]
mean attention, original:   [0.737, 0.737]
mean attention, reordered:  [0.737, 0.737]
with positions, original:   [1.36, 0.991]
with positions, reordered:  [1.3, 1.305]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A transformer trained on shuffled sentences performs as well as on ordered ones, and "
            "it cannot answer 'who bit whom?'. Diagnose in this order: (1) is the encoding actually "
            "added - a classic bug is computing it and forgetting x = x + pe[:x.size(1)]; (2) is the "
            "table sliced from the right offset - reusing a cached table gives every batch the same "
            "positions; (3) did adding the table upcast or move the tensor to another dtype/device; "
            "(4) for a decoder, is the causal mask hiding everything except the current token, which "
            "makes order irrelevant. Fix, then verify with a probe: permute the input and confirm the "
            "output changes. If it still does not, the task may not need order - check on a synthetic "
            "task where order determines the label."
        ),
        "followups": [
            {
                "q": "Why can't you just use token indices as features?",
                "a": "They are arbitrary integers: 10 is not twice 5, and the scale depends on vocabulary order. The model would have to learn the index-to-order mapping and would not generalise across lengths. Encodings give a smooth, bounded representation.",
            },
            {
                "q": "What is the difference between absolute and relative encoding?",
                "a": "Absolute identifies a position; relative encodes the offset between two positions. Attention with absolute encodings can still learn relative comparisons, but relative encodings build them in, which extrapolates better.",
            },
            {
                "q": "How does RoPE work and why is it popular?",
                "a": "It rotates q and k in 2-D pairs by an angle proportional to position, so the dot product depends only on the difference. It adds no parameters, works with the KV cache, and has variants for long-context scaling - which is why it became the default in LLMs.",
            },
            {
                "q": "Why add the sinusoidal encoding to embeddings instead of concatenating it?",
                "a": "Adding costs no extra dimensions and lets the model use the same subspace; concatenation keeps them separate but grows the width. Both work in practice; adding is standard.",
            },
            {
                "q": "How do you extend positional encodings to longer contexts?",
                "a": "Interpolate or rescale RoPE frequencies, use ALiBi's distance bias, or fine-tune on longer sequences. The honest answer is that it is an extrapolation problem: measure perplexity at the longer length instead of assuming it transfers.",
            },
        ],
        "spoken_answer": (
            "Attention has no notion of order - permute the tokens and the outputs just permute - so "
            "position must be injected. The sinusoidal encoding gives each dimension pair a frequency "
            "and rotates it with position; because rotations compose, the dot product between two "
            "positions depends only on the offset. I verify that numerically: offset 1 gives 1.54 "
            "regardless of the starting position. RoPE applies the same idea to queries and keys, and "
            "I show its dot product is constant for each gap. Finally, attention on 'dog bites man' "
            "has the same mean output as 'man bites dog' without positions, and different means with "
            "them. Learned absolute encodings are simple but do not extrapolate; relative schemes do "
            "better at long context, which is why RoPE dominates."
        ),
        "project_drill": [
            {
                "q": "The dl-positional-encoding snippet in app/coach/content/mentor_code_ml.py computes one angle matrix and then np.where(dims % 2 == 0, sin, cos). Why does that work?",
                "a": "Both dimensions of a pair share the same angle - dims 0 and 1 use pair 0, dims 2 and 3 use pair 1 - so a single angle matrix suffices, and the parity picks sin or cos. It is a compact vectorised version of the double loop in my lesson.",
            },
            {
                "q": "The same snippet's only test is that position 0 differs from position 2. What would be a stronger test?",
                "a": "Test the properties, not one inequality: that the dot product depends only on the offset, that adding encodings makes attention order-sensitive, or that the table has the expected shape and bounds. 'Rows differ' passes even if the frequencies are wrong.",
            },
            {
                "q": "The dl-attention snippet in mentor_code_ml.py computes attention on random tokens with no positional encoding. Does that matter for its demo?",
                "a": "No - it prints the weight matrix and output shape, and random tokens have no order to preserve. The omission only matters when the task depends on order, which is exactly what my permutation probe checks.",
            },
            {
                "q": "app/coach/content/extended.py's dl-positional-encoding entry says 'Without position, a bag of tokens is all attention can see.' Which output line proves it?",
                "a": "The two mean-attention lines without positions are both [0.737, 0.737] for the original and the reordered sentence - identical. With positions they become [1.36, 0.991] and [1.3, 1.305], so order is finally visible.",
            },
            {
                "q": "The dl-transformer snippet in mentor_code_ml.py applies no positional encoding at all. Why does the block still work as a demo, and what would break in a real model?",
                "a": "The demo only checks the output shape and one token's values, so order is irrelevant. A real sequence model trained like that would be order-blind: it could learn bag-of-words tasks and nothing where order changes meaning - the reason every production transformer has some positional scheme.",
            },
        ],
        "exercise": (
            "Small step: run it. Then reverse the sentence and print the mean attention with and "
            "without positions - which one changes? Then set d_model to 8 and check that offset 1 is "
            "still constant across starting positions, and explain why its value changed."
        ),
        "common_errors": [
            "Computing the encoding but not adding it to the embeddings.",
            "Slicing a cached table from the wrong offset.",
            "Mixing dtypes or devices when adding the table.",
            "Assuming learned absolute encodings extrapolate beyond the training length.",
            "Expecting RoPE-like long-context behaviour from sinusoidal encodings.",
            "Forgetting that a decoder with a causal mask and no positional encoding cannot see order.",
        ],
        "modifications": [
            "Reverse the sentence and print the mean attention with and without positions - which changes?",
            "Use d_model=6 and compare the offset-1 dot products with d_model=4.",
            "Initialise a learned embedding table with the sinusoidal values and show it starts identical.",
            "Scale positions by 0.5 (a crude 'longer context') and see how the offset dot products change.",
        ],
        "challenge": (
            "Implement RoPE for a 4-D query and key, verify numerically for 100 random position pairs "
            "that q.k depends only on the offset, then explain what breaks if you rotate only the "
            "query."
        ),
        "interview": [
            {"q": "Why does attention need positional encoding?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Sinusoidal vs learned vs RoPE: compare them.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you extend a model to a longer context?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
