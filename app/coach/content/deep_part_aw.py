"""Deep-topic blueprints, batch AW.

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
    "ml-naive-bayes": {
        "depth": "full",
        "intro": (
            "In one sentence: Naive Bayes multiplies a class prior by per-word likelihoods and assumes - "
            "wrongly but usefully - that the words are independent given the class. This lesson goes past "
            "the definition: the event models, smoothing, the log-space trick, what the score is and is not, "
            "working code, a deployment bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A generative probabilistic classifier. It estimates P(class) and P(features | class) from "
            "counts, then applies Bayes' rule to pick the class with the highest posterior. 'Naive' names "
            "the conditional-independence assumption: P(w1, w2 | c) is approximated by P(w1 | c) P(w2 | c), "
            "so the model needs one parameter per word per class instead of a full covariance."
        ),
        "why": (
            "Training is one counting pass - no gradients, no epochs - so it works with tiny datasets, "
            "thousands of sparse features and multiclass targets out of the box. It gives a ranked score "
            "per class and is a strong, honest baseline for text before anything heavier. The price is "
            "that correlated features double-count evidence and the probabilities are usually overconfident, "
            "so the ranking is more trustworthy than the number."
        ),
        "where": [
            "Spam and phishing filters",
            "Sentiment and topic classification",
            "Language identification",
            "Log-line and alert triage",
            "A first baseline for any document-classification task",
        ],
        "how": [
            "Tokenise the text and fix the vocabulary on the training set only.",
            "Choose the event model: multinomial counts, Bernoulli presence/absence, or Gaussian for continuous features.",
            "Estimate priors P(c) = N_c / N.",
            "Estimate likelihoods with add-alpha smoothing: (count(w, c) + alpha) / (count(c) + alpha * |V|).",
            "Predict by summing the log prior and the log likelihood of every token, then taking the argmax: logs prevent underflow on long documents.",
            "Normalise the log scores only if you need probabilities - and check calibration separately, because independence makes them extreme.",
            "Handle unknown tokens explicitly: drop them, or reserve an <unk> bucket during training.",
        ],
        "tradeoffs": [
            "Independence prior: high bias, low variance. Hard to overfit, but it cannot represent interactions such as negation.",
            "Multinomial vs Bernoulli: multinomial ignores absent words and double-counts repeats; Bernoulli models presence and absence and can win on short text, at the cost of a larger effective feature set.",
            "Smoothing alpha: alpha=1 is the default; small alpha trusts the counts, large alpha pulls every likelihood toward uniform.",
            "Calibration vs ranking: the argmax is often right while the probability is wrong. Rank with the score, recalibrate (Platt, isotonic) before showing a probability.",
            "Bag of words vs order: cheap and interpretable, but 'not good' and 'good' share a token.",
            "Priors encode the training base rate. For cost-sensitive decisions you may want to override them rather than inherit them.",
        ],
        "architecture": [
            "offline: text -> tokenizer -> vocabulary -> per-class token counts + priors",
            "online: text -> the same tokenizer -> log prior + sum of log likelihoods -> argmax",
            "optional: score -> calibration map -> probability -> threshold -> decision",
        ],
        "worked_example": (
            "The demo trains on six short documents: 14-word vocabulary, equal priors, 10 spam tokens and "
            "9 ham tokens. P(unseen | spam) = 1 / (10 + 14) = 0.0417. For 'cash meeting', spam scores "
            "log 0.5 + log(4/24) + log(1/24) = -5.663 and ham scores log 0.5 + log(2/23) + log(2/23) = -5.172, "
            "so ham wins even though spam contains 'cash' three times: 'meeting' appears twice in ham and "
            "never in spam, and its smoothed likelihood ratio (3/23)/(1/24) = 3.1 outweighs the cash ratio "
            "(4/24)/(2/23) = 1.9."
        ),
        "skeleton": """import math
from collections import Counter

TRAIN = [("spam", "win cash prize now"), ("ham", "meeting at noon")]

def train(docs):
    # TODO: vocabulary, per-class counts, priors, smoothed denominators
    ...

def log_score(text, c, model):
    # TODO: log prior + sum of log likelihoods
    ...

def predict(text, model):
    # TODO: argmax over classes
    ...

# TODO: print the priors, then predict "cash meeting" and "unseen word"
""",
        "implementation": """import math
from collections import Counter

TRAIN = [
    ("spam", "win cash prize now"),
    ("spam", "cash cash offer"),
    ("spam", "claim your prize"),
    ("ham", "meeting at noon"),
    ("ham", "project cash budget"),
    ("ham", "lunch meeting notes"),
]

vocab = sorted({w for _, text in TRAIN for w in text.split()})
counts = {c: Counter() for c in ("spam", "ham")}
docs = Counter()
for c, text in TRAIN:
    docs[c] += 1
    counts[c].update(text.split())

total_docs = len(TRAIN)
denom = {c: sum(counts[c].values()) + len(vocab) for c in counts}


def log_score(text, c):
    score = math.log(docs[c] / total_docs)
    for w in text.split():
        score += math.log((counts[c][w] + 1) / denom[c])
    return score


print("vocab:", len(vocab), "| priors:", {c: round(docs[c] / total_docs, 3) for c in counts})
print("P(unseen | spam):", round(1 / denom["spam"], 4))

for text in ("cash prize", "meeting notes", "cash meeting", "unseen word"):
    scores = {c: log_score(text, c) for c in ("spam", "ham")}
    best = max(scores, key=scores.get)
    print(f"{text!r:15} -> {best:5} (spam {scores['spam']:.3f}, ham {scores['ham']:.3f})")

try:
    math.log(counts["ham"]["prize"])
except ValueError:
    print("without smoothing: log(0) is undefined")""",
        "line_notes": [
            "Counts and priors come from TRAIN only: the vocabulary is part of the model, and building it from test text is leakage.",
            "The +1 in the numerator and the +|vocab| in the denominator are one smoothing decision: no count is ever zero.",
            "Everything is summed in log space; multiplying fourteen small probabilities underflows long before it is wrong.",
            "max(scores, key=scores.get) is the decision. The printed scores show the margin, which is what you monitor in production.",
            "The try/except demonstrates why smoothing exists: log(0) is undefined, so one unseen word would erase the whole document score.",
            "The priors are equal here. On real data the prior often dominates, and every prediction collapses to the majority class.",
        ],
        "expected_output": """vocab: 14 | priors: {'spam': 0.5, 'ham': 0.5}
P(unseen | spam): 0.0417
'cash prize'    -> spam  (spam -4.564, ham -6.271)
'meeting notes' -> ham   (spam -7.049, ham -5.172)
'cash meeting'  -> ham   (spam -5.663, ham -5.172)
'unseen word'   -> ham   (spam -7.049, ham -6.964)
without smoothing: log(0) is undefined""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A support-ticket classifier labels almost every new ticket 'billing' after deployment, while "
            "offline accuracy looked fine. The usual cause is a train/serve mismatch: the vocabulary or the "
            "tokenizer was rebuilt at serving time (or punctuation and case handling changed), so most tokens "
            "are out of vocabulary and every score collapses to the class prior - and billing is the largest "
            "class. Diagnose in this order: log the OOV rate per request, print the per-class log scores for a "
            "few tickets, compare tokenizer output on the same raw string in training and serving, and check "
            "whether the offline score came from a split the model had never seen. Fixes: ship one tokenizer "
            "and one vocabulary artifact, add an <unk> bucket, monitor the score margin and per-class recall, "
            "and add a serving-path test that runs the exact production tokenizer. Do not 'fix' it by lowering "
            "the threshold."
        ),
        "followups": [
            {
                "q": "Why is the independence assumption acceptable if it is false?",
                "a": "Because classification only needs the correct argmax, not correct probabilities. Even with correlated features the winning class often gets the largest score. When the correlation is strong and the classes are close, it fails - which is exactly when a discriminative model earns its keep. The assumption buys a tiny parameter count: O(classes * vocabulary) instead of a full covariance.",
            },
            {
                "q": "Multinomial, Bernoulli or Gaussian - how do you choose?",
                "a": "Match the model to the feature type: multinomial for token counts, Bernoulli when presence/absence is the signal (and include the absence terms), Gaussian for continuous features per class. For text, multinomial is the usual baseline; Bernoulli can win on short documents where a missing word is informative.",
            },
            {
                "q": "What does Laplace smoothing actually change?",
                "a": "It adds a pseudo-count to every token in every class. Without it a single unseen token makes the likelihood zero, so the whole class probability is zero. With alpha=1 it is equivalent to a uniform Dirichlet prior. Alpha is a hyperparameter: too small overfits rare words, too large washes the evidence toward uniform.",
            },
            {
                "q": "Can you trust the predicted probability?",
                "a": "Usually not. Independence double-counts correlated evidence, which pushes posteriors toward 0 and 1. The ranking is often fine; the number is not. Evaluate with log loss or the Brier score, draw a reliability curve, and calibrate on a held-out set if a probability will drive a threshold or a human decision.",
            },
            {
                "q": "When would you drop Naive Bayes for a linear model or a transformer?",
                "a": "When interactions matter (negation, word order, sarcasm), when you have enough labels to learn discriminative weights, or when you need calibrated probabilities. Logistic regression on the same TF-IDF features is the next cheap step; a fine-tuned transformer is the expensive one. Keep Naive Bayes as the baseline you must beat.",
            },
        ],
        "spoken_answer": (
            "Naive Bayes is a generative classifier: count how often each word appears in each class, add a "
            "prior, and at prediction time multiply the likelihoods - or better, sum their logs - and take "
            "the largest. It is called naive because it assumes words are independent given the class, which "
            "is false, but the argmax is often still right and the model has very few parameters. The two "
            "things that matter in practice are smoothing, so one unseen word does not zero the score, and "
            "calibration, because the probabilities are overconfident even when the ranking is good. It is a "
            "fast, honest baseline: one counting pass, multiclass for free. It fails when word order or "
            "negation decides the label, and then I move to logistic regression on TF-IDF or a transformer."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py ships a Naive Bayes snippet with `+1` smoothing. Why not use the raw counts?",
                "a": "Because a single unseen word would zero the product for that class. The snippet adds one to every count and |vocab| to each class's denominator - exactly add-one smoothing. It also sums log probabilities instead of multiplying, so a long document cannot underflow.",
            },
            {
                "q": "In the same snippet, why is `max(counts, key=lambda c: score(text, c))` safe even though the scores are negative?",
                "a": "Because argmax only cares about order, and the log is monotonic. The scores are negative log numbers, but the largest one is still the most probable class. Turning them into probabilities is a separate step, and the snippet deliberately does not pretend to be calibrated.",
            },
            {
                "q": "app/domain/text.py's `_term_pattern` lowercases the text but still adds boundary lookarounds. Why?",
                "a": "Because substring matching silently changes the feature: without the lookarounds 'ai' matches 'email' and 'r' matches every word containing an r. It compiles `(?<![a-z0-9])term(?![a-z0-9])`, so a short token must be a whole token. A Naive Bayes tokenizer has the same vulnerability: split on whitespace and 'email' is one token; split on characters and it is four.",
            },
            {
                "q": "app/domain/scoring.py's `score_skills` matches skills against the job text with explicit synonyms. Why a deterministic matcher instead of a trained classifier?",
                "a": "Because it has to be auditable and explainable: every match traces back to a term in the text, and there is no labelled training set for this domain. The cost is paraphrase and context - a skill matches only if the text or a configured synonym says it. A classifier would generalise better but would be much harder to defend when it rejects a job.",
            },
            {
                "q": "tests/test_scoring_regressions.py::test_missing_required_skill_is_named asserts that 'Rust' appears in `missing_required_skills`, not just that the score is low. Why is that the stronger test?",
                "a": "Because a low score can be produced by any bug. Asserting the named skill pins the explanation the user sees, so a regression fails with a message that says what broke. It is the same principle as evaluating a classifier with per-class recall instead of one accuracy number.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add the word 'cash' to one ham document and re-predict "
            "'cash meeting'. Explain which score moved and why the prediction did or did not flip."
        ),
        "common_errors": [
            "Multiplying probabilities instead of summing logs, then underflowing to 0.0",
            "Forgetting smoothing, so one unseen word zeroes a class",
            "Building the vocabulary from test data (leakage)",
            "Treating the Naive Bayes score as a calibrated probability",
            "Tokenising differently in training and serving",
            "Reporting accuracy on an imbalanced dataset",
        ],
        "modifications": [
            "Add a stopword list and re-run: which predictions change?",
            "Switch to the Bernoulli event model (presence/absence plus absence terms) and compare.",
            "Change alpha to 0.1 and 10.0 and watch the score margins move.",
            "Override the priors to 50/50 on unbalanced data and see which class suffers.",
            "Calibrate the scores on a held-out split and compare accuracy with log loss.",
        ],
        "challenge": (
            "Add a held-out set, compute the Brier score and a reliability table, then calibrate with "
            "isotonic regression implemented by hand. Report whether accuracy changed and whether log loss did, "
            "and explain why they can disagree."
        ),
        "interview": [
            {"q": "Explain Naive Bayes and the independence assumption.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would Naive Bayes beat logistic regression?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle unseen words and class imbalance?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-hyperparameter-tuning": {
        "depth": "full",
        "intro": (
            "In one sentence: a hyperparameter is a setting you choose before training, and tuning is "
            "estimating which setting generalises best without fooling yourself. This lesson covers the "
            "search strategies, nested cross-validation, the winner's curse, and code where an optimistic "
            "0.833 becomes a nested 0.778."
        ),
        "what": (
            "Hyperparameters control the model or the training process - k in kNN, C and gamma in an SVM, "
            "tree depth, learning rate, weight decay, number of trees - and are not learned by the fitting "
            "procedure itself. Parameters (weights, split thresholds, leaf values) are learned. Tuning is a "
            "search over configurations, scored by an estimate of generalisation error."
        ),
        "why": (
            "The same algorithm can underfit or overfit depending on its hyperparameters, and the right value "
            "is data-dependent. But every score used to choose is itself a noisy estimate: taking the maximum "
            "over many configurations selects luck as well as quality. Tuning discipline exists to separate "
            "'this configuration is better' from 'this configuration got a lucky fold'."
        ),
        "where": [
            "k in k-nearest neighbours",
            "C and gamma in an SVM",
            "Tree depth and minimum samples per leaf",
            "Learning rate and weight decay in a neural network",
            "Number of estimators in a forest",
            "Retrieval k in a RAG pipeline, or a decision threshold",
        ],
        "how": [
            "Define a search space: ranges, a log scale for learning rate or C, integers for k.",
            "Choose the resampling that matches deployment: stratified k-fold, grouped, or a time-series split.",
            "Pick a strategy: grid (exhaustive), random (sample), Bayesian (surrogate plus acquisition), or Hyperband/ASHA (multi-fidelity).",
            "Score each configuration and keep the mean and the spread, not just the mean.",
            "Select with a rule that accounts for noise: the 1-SE rule, or mean minus one standard deviation.",
            "Refit on all training data and touch the test set once.",
            "If you will report the tuned model's score, use nested CV: inner folds select, outer folds estimate.",
        ],
        "tradeoffs": [
            "Grid vs random: grid is exhaustive and trivially parallel but exponential in dimensions; random covers more distinct values of the dimensions that matter when only a few do (Bergstra and Bengio's argument).",
            "Bayesian optimisation: sample-efficient and sequential, but the surrogate can be misled by noise and it parallelises poorly.",
            "Hyperband / successive halving: cheap on expensive models, but it needs a fidelity signal (epochs, data subset) and can prune a slow starter.",
            "Nested CV: honest, at k times the cost.",
            "More folds: lower-bias estimate, more compute.",
            "Over-tuning: the maximum over many noisy estimates is optimistic; repeat with seeds and report intervals.",
            "Tuning on the test set: it makes every later number meaningless.",
        ],
        "architecture": [
            "search space -> sampler -> evaluator (fit on inner train, score on inner validation)",
            "results table: configuration, mean, spread, cost",
            "selection rule -> refit on all training data -> one final test evaluation",
        ],
        "worked_example": (
            "The demo has 18 one-dimensional points and a 3-fold outer split. Over eight values of k the mean "
            "accuracy is {1: 0.778, 3: 0.833, 5: 0.5, 7: 0.556, 9: 0.389, 11: 0.611, 13: 0.611, 15: 0.611}, so "
            "the best is k=3 with an optimistic 0.833 - but its fold scores are [1.0, 0.667, 0.833]. Nested CV "
            "re-selects k inside each outer fold (choosing 1, 1 and 3) and estimates 0.778. The gap is the "
            "winner's curse: the max of eight noisy estimates is biased upward, and the nested loop is the "
            "only number that has not seen the fold it is scored on."
        ),
        "skeleton": """from collections import Counter

POINTS = [(0.0, "A"), (0.1, "A"), (0.2, "B")]  # a small 1-D dataset

def knn(train, x, k):
    # TODO: nearest neighbours and majority vote
    ...

def accuracy(train, test, k):
    # TODO: fraction correct
    ...

def cv_scores(k):
    # TODO: fixed folds; score every k on the same splits
    ...

# TODO: grid over k, print the mean and the spread
# TODO: nested loop: inner folds select k, outer folds estimate the score
""",
        "implementation": """from collections import Counter

# runs of A / B with two label flips: local structure helps small k, noise hurts k=1
POINTS = [
    (0.00, "A"), (0.10, "A"), (0.20, "A"), (0.30, "A"),
    (0.40, "B"), (0.50, "B"), (0.60, "B"),
    (0.70, "A"), (0.80, "A"), (0.90, "A"),
    (1.00, "B"), (1.10, "B"), (1.20, "B"), (1.30, "B"),
    (1.40, "A"), (1.50, "A"),
    (1.60, "A"), (1.70, "A"),
]


def knn(train, x, k):
    neighbours = sorted(train, key=lambda p: (abs(p[0] - x), p[0]))[:k]
    votes = Counter(label for _, label in neighbours)
    return max(sorted(votes), key=votes.get)


def accuracy(train, test, k):
    return sum(knn(train, x, k) == label for x, label in test) / len(test)


def outer_folds():
    return [[p for i, p in enumerate(POINTS) if i % 3 == f] for f in range(3)]


def cv_scores(k):
    scores = []
    for f in range(3):
        test = outer_folds()[f]
        train = [p for i, p in enumerate(POINTS) if i % 3 != f]
        scores.append(accuracy(train, test, k))
    return scores


GRID = [1, 3, 5, 7, 9, 11, 13, 15]
means = {k: round(sum(cv_scores(k)) / 3, 3) for k in GRID}
print("grid mean accuracy:", means)
best_k = max(GRID, key=lambda k: (means[k], -k))
print("best k:", best_k, "| optimistic estimate:", means[best_k])
print("fold scores of best k:", [round(s, 3) for s in cv_scores(best_k)])

outer_scores = []
for f in range(3):
    outer_test = outer_folds()[f]
    pool = [p for i, p in enumerate(POINTS) if i % 3 != f]
    inner = []
    for g in range(2):
        inner_test = [p for i, p in enumerate(pool) if i % 2 == g]
        inner_train = [p for i, p in enumerate(pool) if i % 2 != g]
        inner.append({k: accuracy(inner_train, inner_test, k) for k in GRID})
    inner_means = {k: sum(row[k] for row in inner) / len(inner) for k in GRID}
    chosen = max(GRID, key=lambda k: (inner_means[k], -k))
    outer = accuracy(pool, outer_test, chosen)
    outer_scores.append(outer)
    print(f"outer {f}: chosen k={chosen} -> outer accuracy {outer:.3f}")
print("nested estimate:", round(sum(outer_scores) / len(outer_scores), 3))""",
        "line_notes": [
            "Folds are fixed by index, so every k is scored on exactly the same splits; otherwise the comparison mixes hyperparameter effect with split luck.",
            "The tie-break (means[k], -k) prefers the smaller k: on equal evidence, choose the simpler model.",
            "The grid mean hides the spread; the next line shows [1.0, 0.667, 0.833] for the 'best' k.",
            "Nested CV re-runs the whole selection inside each outer fold; the outer fold is never used to choose k.",
            "The nested estimate is lower than the optimistic one, and that gap is the point - not a bug.",
            "With six points per fold the noise is huge; the honest conclusion is that this dataset cannot distinguish k=1 from k=7.",
        ],
        "expected_output": """grid mean accuracy: {1: 0.778, 3: 0.833, 5: 0.5, 7: 0.556, 9: 0.389, 11: 0.611, 13: 0.611, 15: 0.611}
best k: 3 | optimistic estimate: 0.833
fold scores of best k: [1.0, 0.667, 0.833]
outer 0: chosen k=1 -> outer accuracy 1.000
outer 1: chosen k=1 -> outer accuracy 0.500
outer 2: chosen k=3 -> outer accuracy 0.833
nested estimate: 0.778""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Cross-validation says 0.95, production says 0.6. Work through the causes in order of likelihood: "
            "(1) leakage - a scaler, vectorizer or target-derived feature was fitted before the split; (2) "
            "duplicate rows or the same document appearing in train and validation; (3) group leakage - the "
            "same user, company or session on both sides; (4) time leakage - a feature computed after the "
            "label; (5) selecting and reporting on the same folds; (6) a threshold tuned on the test set. "
            "Diagnose by rebuilding the split from raw ids, checking duplicates, running nested CV, and "
            "comparing train, validation and test curves. Fix the protocol, then re-measure - and do not tune "
            "the fix on the test set."
        ),
        "followups": [
            {
                "q": "Grid or random search - when?",
                "a": "Random when only a few dimensions matter: with the same budget it tests more distinct values of each important dimension, while a grid wastes most of its points varying irrelevant ones. Grid when the space is small, when you need full coverage for a report, or when every combination is cheap and parallel. Bayesian search when each evaluation is expensive and you can afford sequential decisions.",
            },
            {
                "q": "What is nested cross-validation and why pay for it?",
                "a": "An outer loop estimates performance and an inner loop selects hyperparameters, so the score you report was produced by a model that never saw that outer fold. Plain CV that both selects and reports is optimistically biased - especially with many configurations. It costs roughly k times more, which is why you use it for a final claim, not for every experiment.",
            },
            {
                "q": "How do you tune when the metric is noisy?",
                "a": "Repeat CV with several seeds, report mean and standard deviation, use the 1-SE rule to prefer a simpler configuration within one standard error of the best, and do not chase differences smaller than the noise. If two configurations are within noise, choose the cheaper or simpler one. The demo's fold scores [1.0, 0.667, 0.833] are a warning, not a ranking.",
            },
            {
                "q": "Why put the learning rate on a log scale?",
                "a": "Because its effect is multiplicative: 0.001 to 0.01 changes behaviour as much as 0.01 to 0.1. A linear grid spends almost all its points above 0.1 and almost none where training is stable. Log-uniform sampling gives each decade equal weight. The same applies to C, gamma and any positive scale parameter.",
            },
            {
                "q": "How does Bayesian optimisation choose the next point?",
                "a": "It fits a surrogate (a Gaussian process or a tree-structured estimator) to the observed scores, which gives a predictive mean and uncertainty at every candidate. An acquisition function - expected improvement or upper confidence bound - balances exploiting a good mean against exploring high uncertainty. It evaluates the best candidate, updates the surrogate, and repeats. It is sample-efficient but sequential, and noisy evaluations can fool the surrogate.",
            },
        ],
        "spoken_answer": (
            "Hyperparameters are the settings I choose before training - k, C, depth, learning rate, weight "
            "decay - as opposed to the weights the model learns. I tune them on a validation scheme that "
            "matches deployment, usually stratified k-fold, and I compare configurations with both the mean "
            "and the spread. Grid search is exhaustive and parallel; random search is better when only a few "
            "dimensions matter; Bayesian optimisation and Hyperband help when evaluations are expensive. The "
            "trap is reporting the best CV score: the maximum of many noisy estimates is optimistic, so for a "
            "final number I use nested CV, where the outer fold was never used to choose. In the demo the "
            "optimistic estimate was 0.833 and the nested one 0.778 - that gap is the winner's curse."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py reads weights from `prefs` with defaults skills=0.30, education=0.15, experience=0.15, projects=0.20, location=0.10, opportunity=0.10. Are those hyperparameters?",
                "a": "They are configuration, not fitted hyperparameters: nothing in the repo learns them from outcomes. They behave like hand-set priors - changing them changes every score - and tests/test_scoring.py::test_weights_sum_to_one pins that the configured weights sum to 1.0. Treating them as tuned values would require a labelled outcome set and a held-out protocol; today they are policy.",
            },
            {
                "q": "`band_for` defaults to 85 for high and 70 for low, and tests assert 85, 84.9, 70 and 69.9. Why test exactly those numbers?",
                "a": "Because boundary bugs are the most common threshold bug: >= versus > decides whether a job at exactly 85 is auto-submitted. tests/test_scoring.py::test_band_thresholds pins the defaults, and tests/test_scoring_regressions.py::test_band_thresholds_accept_overrides pins that configured values 90/60 move both edges. A threshold without boundary tests is a future incident.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's ml-hyperparameter-tuning snippet runs GridSearchCV over C in [0.1, 1, 10] and kernel in [linear, rbf] with cv=5. Why is `best_score_` not the number to report?",
                "a": "Because it is the maximum over six configurations on the same five folds - the winner's curse in one line. It is fine for choosing, but reporting it as the model's accuracy is optimistic. The honest number comes from a separate holdout or nested CV, which the snippet omits deliberately to stay short.",
            },
            {
                "q": "app/domain/scoring.py defines SCORE_VERSION = 'v3', and app/domain/matching.py filters JobMatchScore rows by that version. Why version scores instead of overwriting them?",
                "a": "Because a score is only comparable to another score produced by the same rules. After a tuning change, mixing v2 and v3 rows silently compares different models. The version column lets the code select the current rows and keeps the old ones for auditing - the same reason you pin a model version next to its metrics.",
            },
            {
                "q": "tests/test_scoring_regressions.py::test_score_version_is_current asserts that `as_dict()` reports the current SCORE_VERSION. What failure does that catch?",
                "a": "A change to SCORE_VERSION that is not propagated to the serialised output - or a cached row built with an older constant. It is a cheap consistency check: if the version in the report and the version in the database disagree, every later comparison is suspect. It is the tuning equivalent of logging which hyperparameters produced a run.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add k=2 and k=4 to the grid and explain why the "
            "estimates jump around; finally, delete the nested loop and argue what number you would have "
            "reported - and why it would have been wrong."
        ),
        "common_errors": [
            "Selecting and reporting on the same folds",
            "Tuning on the test set, even once",
            "Preprocessing fitted before the split (leakage)",
            "Comparing configurations with different seeds or folds",
            "Reporting only the best mean, without its spread",
            "Assuming the best CV score will reproduce in production",
        ],
        "modifications": [
            "Use 5 outer folds instead of 3 and compare the nested estimate.",
            "Add a second hyperparameter to the grid and watch the number of evaluations multiply.",
            "Replace the grid with a seeded random sample of the same size.",
            "Use the 1-SE rule to choose among the top configurations.",
            "Report per-fold scores for every k and draw the spread.",
        ],
        "challenge": (
            "Implement random search and Bayesian optimisation (a simple GP or a TPE-style density) for this "
            "kNN problem with the same evaluation budget, and compare the best value found and the number of "
            "evaluations needed to reach it. Explain the result honestly, including the role of noise."
        ),
        "interview": [
            {"q": "How do you choose hyperparameters, and how do you know you are not overfitting them?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is nested cross-validation and when do you use it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Grid versus random versus Bayesian search - compare them.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-regularization": {
        "depth": "full",
        "intro": (
            "In one sentence: regularisation is any constraint that makes a model prefer simple explanations over "
            "memorised noise, trading a little bias for a lot less variance. This lesson covers the main families, "
            "how each one actually works, when it hurts, working code, the train/eval bug that ships, and the "
            "follow-ups."
        ),
        "what": (
            "A penalty or constraint added to the learning problem - L1/L2 weight penalties, dropout, early "
            "stopping, data augmentation, label smoothing, noise injection, weight constraints - that limits "
            "the functions a model can express or the region of parameter space it can reach. It is not one "
            "technique but a family sharing one goal: better generalisation, not better training loss."
        ),
        "why": (
            "Modern models have far more capacity than data, so the training loss keeps falling while validation "
            "error turns upward. Regularisation encodes prior beliefs - smoothness, sparsity, invariance to a "
            "known nuisance - and stabilises optimisation. Without it, capacity is spent fitting label noise, "
            "and the model looks excellent on the data it has already seen."
        ),
        "where": [
            "Vision: augmentation, dropout, weight decay, mixup",
            "Transformers: dropout, weight decay, label smoothing",
            "Tabular models: L2, early stopping, feature selection",
            "Reinforcement learning: entropy bonuses",
            "Recommenders and retrieval: embedding norms, temperature",
        ],
        "how": [
            "L2 (weight decay): add lambda/2 * ||w||^2 to the loss; the gradient gains lambda*w, shrinking every weight toward zero.",
            "L1: add lambda * ||w||_1; the subgradient is lambda*sign(w), which pushes small weights to exactly zero and gives sparsity.",
            "Dropout: sample a mask m ~ Bernoulli(1-p), multiply the activations, and divide by (1-p) so the expectation is unchanged; switch it off at inference.",
            "Early stopping: monitor validation loss, keep the best weights, stop after `patience` epochs without improvement, then restore the best epoch.",
            "Data augmentation: apply label-preserving transformations so the model sees more of the input manifold it should be invariant to.",
            "Label smoothing: train against (1-eps)*onehot + eps/K instead of a hard target; it tempers confidence and often improves calibration.",
            "Batch normalisation is not primarily a regulariser: it adds minibatch noise, but its job is optimisation stability.",
            "Choose the strength on a validation split, on a log grid, with more than one seed.",
        ],
        "tradeoffs": [
            "Strength: too little overfits, too much underfits. The validation curve, not the training loss, picks lambda.",
            "Dropout slows convergence and can hurt when p is too high; it must be disabled at inference, and it interacts awkwardly with batch norm.",
            "L2 vs L1: L2 shrinks smoothly, L1 produces sparse weights but is unstable when features are correlated.",
            "Early stopping is free regularisation, but only as good as the validation set - repeated tuning on it leaks.",
            "L2 inside Adam is not the same as decoupled weight decay (AdamW): the adaptive denominator rescales the penalty.",
            "Augmentation must preserve the label; a wrong augmentation is a label-noise generator.",
            "Regularisation cannot substitute for more or better data; it is the second lever, not the first.",
        ],
        "architecture": [
            "loss = data term + lambda * penalty(parameters)",
            "training loop: stochastic forward (masks, noise) -> loss -> backward -> update",
            "validation monitor -> best checkpoint -> early stop",
            "inference: deterministic mode - no dropout, frozen batch statistics",
        ],
        "worked_example": (
            "The demo shows three mechanisms. Inverted dropout on 5000 ones with p=0.4 gives a training mean of "
            "0.987 (the expected value is 1.0; the sampling error is about 0.015) and drops 40.8% of units, while "
            "the eval call returns the input unchanged. Ridge on three points shrinks the OLS slope 1.25 to "
            "0.833 at lambda=1 and 0.208 at lambda=10: more penalty, more bias, less variance. Early stopping on "
            "the validation curve [0.90, 0.70, 0.55, 0.50, 0.52, 0.58, 0.65] with patience 2 stops at epoch 6 and "
            "restores epoch 4, the minimum - not the last epoch."
        ),
        "skeleton": """import random

def dropout(x, p, training):
    # TODO: inverted dropout; identity at eval
    ...

def ridge_slope(x, y, lam):
    # TODO: closed-form slope cov / (var + lam)
    ...

def early_stop(val_losses, patience=2):
    # TODO: return the best epoch and its loss
    ...

# TODO: show the dropout mean, the shrinking slopes and the restored epoch
""",
        "implementation": """import random

random.seed(0)


def dropout(x, p, training):
    if not training or p == 0:
        return list(x)
    keep = 1 - p
    return [v / keep if random.random() < keep else 0.0 for v in x]


activations = [1.0] * 5000
train = dropout(activations, 0.4, True)
print("dropout train mean:", round(sum(train) / len(train), 3))
print("dropout eval unchanged:", dropout(activations, 0.4, False) == activations)
print("fraction dropped:", round(1 - sum(1 for v in train if v) / len(train), 3))

X = [1.0, 2.0, 3.0]
Y = [1.0, 2.0, 3.5]
mean_x = sum(X) / len(X)
mean_y = sum(Y) / len(Y)
cov = sum((x - mean_x) * (y - mean_y) for x, y in zip(X, Y))
var = sum((x - mean_x) ** 2 for x in X)
for lam in (0.0, 1.0, 10.0):
    print(f"lambda={lam:4.1f} slope={cov / (var + lam):.3f}")

val_loss = [0.90, 0.70, 0.55, 0.50, 0.52, 0.58, 0.65]
best_loss, best_epoch, wait = float("inf"), 0, 0
for epoch, loss in enumerate(val_loss, 1):
    if loss < best_loss - 1e-9:
        best_loss, best_epoch, wait = loss, epoch, 0
    else:
        wait += 1
        if wait >= 2:
            print(f"early stop at epoch {epoch}, restore epoch {best_epoch} (loss {best_loss})")
            break""",
        "line_notes": [
            "`v / keep` is inverted dropout: the compensation happens during training, so inference is the identity.",
            "The `training` flag is the whole train/eval distinction; leaving it on at inference is the classic bug.",
            "The dropout mean stays near 1.0 - that is the property inverted dropout is designed to preserve.",
            "`cov / (var + lam)` is ridge in closed form: lam=0 is OLS and the slope shrinks monotonically as lam grows.",
            "The early-stopping loop compares against the best loss, not the previous one, so a slow drift cannot reset patience forever.",
            "It restores the best epoch, not the last one: the last weights are already overfit.",
        ],
        "expected_output": """dropout train mean: 0.987
dropout eval unchanged: True
fraction dropped: 0.408
lambda= 0.0 slope=1.250
lambda= 1.0 slope=0.833
lambda=10.0 slope=0.208
early stop at epoch 6, restore epoch 4 (loss 0.5)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Validation looks great but production predictions are noisy and worse. Check in this order: is the "
            "model in eval mode (`model.eval()`, `torch.no_grad()`)? Dropout left on at inference randomly zeros "
            "activations and scales the rest by 1/(1-p), so every prediction is a different random draw. Are the "
            "batch-norm running statistics actually updated, or is the model using minibatch statistics at "
            "inference? Was augmentation applied to the validation set as well as the training set? Was the "
            "validation set used repeatedly for early stopping and for tuning, so it is no longer clean? "
            "Diagnose by running the same batch in train and eval mode and diffing the outputs, checking "
            "`model.training`, inspecting running_mean/running_var, and printing the validation transform. Fix "
            "the mode handling first - it is the cheapest cause - then re-measure on data that was never "
            "touched."
        ),
        "followups": [
            {
                "q": "Why does dropout scale by 1/(1-p) during training?",
                "a": "So the expected activation is unchanged: with mask probability (1-p), E[m*v/(1-p)] = v. That is inverted dropout - inference is the identity, with no scaling to remember. The older formulation scaled at test time instead, which is equivalent mathematically but easier to get wrong in code, because every inference path must remember to apply it.",
            },
            {
                "q": "Is batch normalisation a regulariser?",
                "a": "It has a regularising side effect, because minibatch statistics add noise, but its main purpose is optimisation stability - it smooths the loss landscape and reduces sensitivity to initialisation. Do not count on it as your only regulariser, and remember its behaviour differs between train and eval. If you want regularisation, use something whose strength you can tune.",
            },
            {
                "q": "L2 versus weight decay in Adam - do they differ?",
                "a": "Yes. Adding L2 to the loss adds lambda*w to the gradient, and Adam then divides that by the adaptive denominator, so coordinates with small gradients get decayed much more aggressively. AdamW applies p <- p - lr*wd*p directly, decoupled from the adaptive scaling. The difference is largest for parameters with small gradient magnitudes, and it usually matters.",
            },
            {
                "q": "How do you choose the regularisation strength?",
                "a": "On a validation split or with cross-validation, on a log grid, with several seeds. Watch the training and validation curves together: a persistent gap means more regularisation or more data; both curves high means underfitting. Use the 1-SE rule to prefer the simpler model within noise. More data and better augmentation come first, because they do not trade bias for variance.",
            },
            {
                "q": "Does early stopping count as regularisation?",
                "a": "Yes - it limits effective capacity by stopping near the point of best generalisation. It is implicit and cheap, but it needs a clean validation set, a patience setting and restoration of the best weights. If you tune other hyperparameters on the same validation set you are double-dipping, and the early-stopped score becomes optimistic.",
            },
        ],
        "spoken_answer": (
            "Regularisation is how I keep a high-capacity model from fitting noise. The main families are "
            "penalties like L1 and L2, stochastic methods like dropout, implicit methods like early stopping, "
            "and data-side methods like augmentation and label smoothing. Each encodes a different prior: "
            "small weights, redundant features, invariance to a nuisance transform. I choose the strength on "
            "validation data, on a log grid, and I look at the gap between training and validation error to "
            "decide whether I need more or less. The two mistakes I see most are leaving dropout on at "
            "inference and treating batch norm as a regulariser. More and better data is always the first "
            "lever; regularisation is the second."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-regularization snippet fits Ridge with alpha 0, 1 and 100 and prints train and test R^2. Why does the largest alpha not automatically win?",
                "a": "Because shrinkage trades bias for variance: alpha=100 stabilises the coefficients but can underfit, so the test score decides, not the training score. The snippet is a small demonstration of exactly that - the train number always favours less regularisation, and the test number is the honest one. Its `random_state=0` split is what makes the comparison reproducible.",
            },
            {
                "q": "app/domain/scoring.py's weights and its 85/70 thresholds were set by hand. Why is that different from a learned model?",
                "a": "Because nothing in the repo fits them to outcomes: they are policy, encoded as defaults and overridable from prefs. That makes them auditable but not evidence-based - they are priors. If someone tuned them on the same jobs they later report on, that would be leakage; the right way would be a labelled outcome set and a held-out protocol.",
            },
            {
                "q": "app/coach/evaluation.py clamps every dimension and the final weighted score to 0..100. Why cap instead of letting a strong dimension run away?",
                "a": "Because the dimensions are combined with fixed weights into a 0..100 score, and an unbounded dimension would silently swamp the rest. Clamping keeps the scale meaningful and makes an extreme value visible as saturation rather than as a distorted total. It is a guardrail, like gradient clipping: it limits the influence of any single signal.",
            },
            {
                "q": "app/coach/evaluation.py defines WEIGHTS (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10) and rounds the weighted sum to one decimal. What does the weighting encode?",
                "a": "A prior about what matters: technical correctness dominates, communication is a smaller share. The weights sum to 1.0 so the result stays on the 100-point scale. They are hand-set, so they should be validated against human ratings - otherwise the rubric is a plausible opinion, not a measurement.",
            },
            {
                "q": "In app/domain/scoring.py's `score_job`, LLM output may add detail but never removes a deterministic fact. Why is that a regularisation-like constraint?",
                "a": "It restricts what the flexible component is allowed to do to the rigid one - the LLM can add skills or a minimum-years hint, but it cannot overwrite regex-extracted requirements. That is a prior in the form of a hard constraint, and it prevents a fluent model from silently erasing auditable evidence. The same pattern applies in training: constrain the model where you have a guarantee, and let it learn only where you do not.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set p=0.8 and explain the new mean and drop fraction; "
            "set patience=1 and watch the early stop move; add lambda=100 and decide whether the slope is still "
            "useful."
        ),
        "common_errors": [
            "Leaving dropout (or batch-norm training mode) on at inference",
            "Applying augmentation to the validation set",
            "Using the training loss to choose the regularisation strength",
            "Assuming batch norm is a substitute for regularisation",
            "Using L2 in Adam and believing it is decoupled weight decay",
            "Regularising before checking for leakage or label noise",
        ],
        "modifications": [
            "Add label smoothing to a tiny softmax classifier and compare log loss.",
            "Implement L1 on the ridge example and show which slope becomes exactly zero.",
            "Add gradient clipping and explain why it is a constraint, not a penalty.",
            "Repeat the early-stopping demo with a noisy validation curve and patience 3.",
            "Compare Adam plus L2 with AdamW on the same toy problem.",
        ],
        "challenge": (
            "Take the XOR network from the autograd lesson, add label noise, and compare L2, dropout and early "
            "stopping across three seeds. Report mean and spread of validation error, then argue which one you "
            "would ship and why."
        ),
        "interview": [
            {"q": "Explain the main regularisation techniques and when each one fits.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is dropout different at training and inference time?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you tell overfitting from underfitting?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-autograd": {
        "depth": "full",
        "intro": (
            "In one sentence: reverse-mode automatic differentiation records the forward computation as a graph, "
            "then applies the chain rule backwards to get every parameter's gradient in one sweep. This lesson "
            "builds a working engine in forty lines, checks it against numerical derivatives, trains an XOR "
            "network with it, and covers the bugs that make gradients silently wrong."
        ),
        "what": (
            "Automatic differentiation (AD) computes exact derivatives of a program by combining the derivatives "
            "of its elementary operations. Reverse mode does it in two phases: a forward pass that builds a DAG "
            "of operations and saves intermediate values, and a backward pass that starts from the output "
            "gradient and propagates vector-Jacobian products (VJPs) to every input. It is neither symbolic "
            "differentiation nor finite differences - it differentiates the executed computation, exactly, at "
            "floating-point precision."
        ),
        "why": (
            "Hand-written derivatives do not scale and are easy to get wrong. Numerical differentiation is "
            "accurate-ish but costs one forward pass per input dimension - hopeless with millions of parameters. "
            "Reverse mode costs roughly one extra forward pass in total, independent of the number of inputs, "
            "which is exactly the shape of training: one scalar loss, many parameters. That efficiency is why "
            "every deep-learning framework is, underneath, an autograd engine plus kernels."
        ),
        "where": [
            "PyTorch, JAX and TensorFlow training loops",
            "Custom layers and losses",
            "Optimisers and meta-learning (gradients of gradients)",
            "Differentiable rendering, physics and control",
            "Gradient checking and research on training dynamics",
        ],
        "how": [
            "Represent every value as a node storing data, grad, its parents, and a backward closure.",
            "Each forward operation computes the output value and records the local derivative rule (for multiply: d/da = b, d/db = a).",
            "Run the backward pass in reverse topological order: every node's gradient is complete before it propagates.",
            "Seed the output gradient with 1.0 and call each node's backward closure, which accumulates into its parents with `+=`.",
            "Accumulation is required, not stylistic: a node with several consumers receives one contribution per path, and the chain rule sums them.",
            "The optimiser reads `.grad`, updates the parameters, then zeroes the gradients before the next step.",
            "Validate with central differences in float64: (f(x+h) - f(x-h)) / 2h, with h around 1e-5, and compare relative error.",
        ],
        "tradeoffs": [
            "Memory vs compute: reverse mode keeps intermediate activations alive; checkpointing recomputes them instead.",
            "Reverse vs forward mode: reverse wins for few outputs and many inputs; forward wins for many outputs and few inputs.",
            "Accumulate vs assign: assignment silently drops gradients from shared nodes - a bug that still trains, just worse.",
            "In-place operations and views break saved values; broadcasting needs an explicit sum-to-shape in backward.",
            "Numeric checking: h too large gives truncation error, h too small gives roundoff; use float64 and relative error.",
            "Dynamic graphs are flexible and easy to debug; static graphs compile better.",
            "Higher-order gradients need the backward pass itself to be differentiable - a much bigger design decision.",
        ],
        "architecture": [
            "forward: values + graph edges + saved intermediates",
            "backward: topological sort -> seed -> reverse sweep of VJP closures -> leaf gradients",
            "optimiser: read grad -> update parameter -> zero grad",
            "diagnostics: numeric gradient check per leaf",
        ],
        "worked_example": (
            "For f(a, b) = (a*b + tanh(a))*b at a=0.5, b=-1.2, the engine reports da=0.4963 and db=-0.7379, and "
            "central differences agree to four decimals - which is the only reason to trust the closures. "
            "The same engine then trains a 2-2-1 tanh network on XOR with full-batch SGD (lr 0.5): the mean "
            "squared error falls from 0.4372 at epoch 0 to 0.0001 at epoch 2000, and the predictions become "
            "0.0, 0.99, 0.99 and 0.02 for the four inputs. The exact same `+=` that handles the diamond in the "
            "gradient check is what makes the network train at all."
        ),
        "skeleton": """class Var:
    def __init__(self, data):
        self.data = data
        self.grad = 0.0

    def __add__(self, other):
        # TODO: record parents and the backward rule
        ...

    def __mul__(self, other):
        ...

    def tanh(self):
        ...

    def backward(self):
        # TODO: topological order, seed, reverse sweep
        ...

# TODO: check against central differences, then train XOR
""",
        "implementation": """import math
import random

random.seed(0)


class Var:
    def __init__(self, data, parents=(), backward=None):
        self.data = data
        self.grad = 0.0
        self._parents = parents
        self._backward = backward or (lambda: None)

    def __add__(self, other):
        other = other if isinstance(other, Var) else Var(other)
        out = Var(self.data + other.data, (self, other))

        def backward():
            self.grad += out.grad
            other.grad += out.grad

        out._backward = backward
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Var) else Var(other)
        out = Var(self.data * other.data, (self, other))

        def backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad

        out._backward = backward
        return out

    def tanh(self):
        value = math.tanh(self.data)
        out = Var(value, (self,))

        def backward():
            self.grad += (1 - value * value) * out.grad

        out._backward = backward
        return out

    def backward(self):
        order, seen = [], set()

        def visit(node):
            if id(node) in seen:
                return
            seen.add(id(node))
            for parent in node._parents:
                visit(parent)
            order.append(node)

        visit(self)
        self.grad = 1.0
        for node in reversed(order):
            node._backward()


def f(a, b):
    return (a * b + a.tanh()) * b


a, b = Var(0.5), Var(-1.2)
f(a, b).backward()
h = 1e-5
num_a = (f(Var(0.5 + h), Var(-1.2)).data - f(Var(0.5 - h), Var(-1.2)).data) / (2 * h)
num_b = (f(Var(0.5), Var(-1.2 + h)).data - f(Var(0.5), Var(-1.2 - h)).data) / (2 * h)
print("grad a: autograd", round(a.grad, 4), "numeric", round(num_a, 4))
print("grad b: autograd", round(b.grad, 4), "numeric", round(num_b, 4))

X = [(0.0, 0.0, 0.0), (0.0, 1.0, 1.0), (1.0, 0.0, 1.0), (1.0, 1.0, 0.0)]
W1 = [[Var(random.uniform(-1, 1)) for _ in range(2)] for _ in range(2)]
b1 = [Var(0.0), Var(0.0)]
W2 = [Var(random.uniform(-1, 1)) for _ in range(2)]
b2 = Var(0.0)
params = W1[0] + W1[1] + b1 + W2 + [b2]


def forward(x1, x2):
    h1 = (W1[0][0] * x1 + W1[0][1] * x2 + b1[0]).tanh()
    h2 = (W1[1][0] * x1 + W1[1][1] * x2 + b1[1]).tanh()
    return (W2[0] * h1 + W2[1] * h2 + b2).tanh()


def mean_squared_error():
    total = Var(0.0)
    for x1, x2, y in X:
        diff = forward(x1, x2) + Var(-y)
        total = total + diff * diff
    return total * (1 / len(X))


for epoch in range(2001):
    loss = mean_squared_error()
    loss.backward()
    if epoch % 500 == 0:
        print(f"epoch {epoch:4d} loss {loss.data:.4f}")
    for p in params:
        p.data -= 0.5 * p.grad
        p.grad = 0.0

print("predictions:", [(x1, x2, round(forward(x1, x2).data, 2)) for x1, x2, _ in X])""",
        "line_notes": [
            "`+=` in every backward closure is the chain rule for a node with several consumers; `=` would keep only the last contribution.",
            "Each closure captures `out` and the local values it needs, so nothing is recomputed in the backward pass.",
            "The topological order is a DFS postorder reversed: every parent comes after all of its children.",
            "`self.grad = 1.0` seeds dL/dL; everything else is the chain rule from there.",
            "`Var(-y)` and `Var(0.0)` are constants: they participate in the graph but are not optimised.",
            "`diff * diff` reuses one node twice - the diamond that makes accumulation observable.",
            "Zeroing `p.grad` after the update is not optional: gradients accumulate by design.",
        ],
        "expected_output": """grad a: autograd 0.4963 numeric 0.4963
grad b: autograd -0.7379 numeric -0.7379
epoch    0 loss 0.4372
epoch  500 loss 0.0009
epoch 1000 loss 0.0003
epoch 1500 loss 0.0002
epoch 2000 loss 0.0001
predictions: [(0.0, 0.0, 0.0), (0.0, 1.0, 0.99), (1.0, 0.0, 0.99), (1.0, 1.0, 0.02)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The loss decreases, but the first layer's weights barely move. The likely causes are all "
            "gradient-plumbing bugs: assigning instead of accumulating (`self.grad = out.grad`), creating a "
            "constant with `.data` or `item()` and cutting the graph, an in-place update of a value the backward "
            "pass still needs, a missing activation derivative (tanh without the (1 - tanh^2) factor), or "
            "zeroing gradients before the update instead of after. Diagnose by gradient-checking each leaf "
            "against central differences, printing per-layer gradient norms, and shrinking the graph to the "
            "smallest expression that fails. Keep a test with a diamond - one node consumed twice - because "
            "that is exactly where assignment versus accumulation shows up."
        ),
        "followups": [
            {
                "q": "Why accumulate gradients instead of overwriting them?",
                "a": "Because the multivariate chain rule sums over all paths from a node to the output. In `diff * diff` the same node feeds both operands, so it receives two contributions; overwriting keeps only the second. The bug is subtle because training still runs - it just optimises a different, wrong function. A diamond test in the gradient check catches it immediately.",
            },
            {
                "q": "Why reverse mode rather than forward mode for training?",
                "a": "Training has one scalar output and millions of inputs. Reverse mode gets all input gradients in one backward sweep, at a constant multiple of the forward cost. Forward mode propagates one input direction at a time, so it needs one pass per parameter - fine for a few inputs, hopeless for a network. The duality is: reverse for many-to-one, forward for one-to-many.",
            },
            {
                "q": "What does detach (or torch.no_grad) do?",
                "a": "It cuts gradient flow while keeping the value: the tensor stops being part of the graph, so backward does not reach through it. That is what you want for targets, logging, evaluation and frozen layers - and what you must avoid in the middle of a training path. `no_grad` also saves memory by not recording operations at all.",
            },
            {
                "q": "Why can in-place operations break autograd?",
                "a": "Because the backward pass needs the intermediate value that the forward pass saved, and an in-place op overwrites it. The derivative is then evaluated at the wrong point, silently. Frameworks detect some cases and error, but not all - especially with views. The safe rule is: do not mutate a tensor that is still needed for backward.",
            },
            {
                "q": "How do you validate an autograd implementation?",
                "a": "With central differences in float64 on random inputs: compute the analytic gradient and (f(x+h) - f(x-h)) / 2h for h around 1e-5, then compare relative error - not absolute, because scales differ. Include an expression where one node is reused, a function with a saturating nonlinearity, and a constant. Disable stochastic layers first. If relative error is below ~1e-6, trust it; if it is 1e-2, you have a bug, not noise.",
            },
        ],
        "spoken_answer": (
            "Autograd is reverse-mode automatic differentiation. In the forward pass I build a graph: every "
            "value knows its parents and a closure that computes the local derivative. In the backward pass I "
            "topologically sort the graph, seed the output gradient with one, and walk it in reverse, each "
            "node adding its contribution to its parents. Accumulating with += is essential because a node "
            "can be used several times, and the chain rule sums those paths. The reason it matters is cost: "
            "one backward pass gives every parameter gradient, independent of how many there are. I validate "
            "an implementation with central differences on random inputs, and I have seen the assignment-versus-"
            "accumulation bug train a model that quietly optimises the wrong objective."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-autograd snippet computes y = (x ** 2).sum() * 3 for x = [2.0, 3.0] and prints the gradient. Why is it 6x?",
                "a": "Because d/dx of 3 * (x0^2 + x1^2) is 6x, so the gradient is [12, 18] and y is 39. It is a one-line chain rule: the sum's derivative is 1 per element, the square's is 2x, and the constant 3 multiplies. The snippet exists to make the point that the framework records the operations and applies exactly that rule.",
            },
            {
                "q": "In the same snippet, why does `(x * 2).requires_grad` print False inside `torch.no_grad()`?",
                "a": "Because no_grad disables graph recording for the operations inside it, so the result is a plain tensor even though x requires grad. That is what evaluation and logging should use - it saves memory and prevents accidental accumulation. The mistake is wrapping the training step in it, which produces no gradients at all.",
            },
            {
                "q": "app/coach/evaluation.py scores answers with hand-written dimensions and weights rather than a learned model. Why no gradients there?",
                "a": "Because there is no labelled dataset of graded answers to fit, and the product needs an explainable score: each dimension can be shown to the user with a reason. The weights are priors, not learned parameters. A learned scorer would need labels, would lose that explanation, and could drift silently; the deterministic rubric can be tested case by case.",
            },
            {
                "q": "app/domain/scoring.py is entirely deterministic - regex extraction, weighted components, hard eligibility rules. Why is there no trainable model in the decision path?",
                "a": "Because the decision affects real applications and must be auditable: a rejected job can be explained by a named blocker. There is also no labelled outcome set to train on. The 'model' is policy plus rules, and the tests pin each rule. A learned ranker could be added on top for ordering, but the eligibility verdict would stay deterministic.",
            },
            {
                "q": "tests/test_coach_coding.py runs the reference solutions of the coding exercises in a sandbox. Why does the repo execute its own content?",
                "a": "Because content rots: a snippet that no longer runs teaches the wrong thing, and a stale expected output is worse than no exercise. Executing the reference solution turns every lab into a regression test. The sandbox tests around it - blocked imports, file access, timeouts - are the same idea applied to safety: verify the boundary, not just the happy path.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the `diff * diff` reuse (use two separate diffs) "
            "and compare gradients; finally replace `+=` with `=` in `__add__` and explain which gradient "
            "becomes wrong and why training still runs."
        ),
        "common_errors": [
            "Assigning instead of accumulating gradients",
            "Forgetting to zero gradients between steps",
            "Calling .item() or .data and cutting the graph",
            "In-place updates of tensors needed for backward",
            "A wrong or missing local derivative in a custom op",
            "Checking gradients in float32 with a bad step size",
        ],
        "modifications": [
            "Add `__pow__` and `relu` to Var and gradient-check both.",
            "Replace full-batch SGD with mini-batches and compare the loss curve.",
            "Add momentum and explain what it does to the XOR convergence.",
            "Implement a `detach` method and use it for the XOR targets.",
            "Add a numeric gradient check for every parameter in the XOR network.",
        ],
        "challenge": (
            "Extend Var with `exp`, `log` and `max`, then implement a tiny softmax-cross-entropy classifier and "
            "train it on two moons generated by hand. Verify each new op numerically before you trust the "
            "training curve."
        ),
        "interview": [
            {"q": "Explain reverse-mode automatic differentiation and why it suits training.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why must gradients be accumulated, not assigned, in a backward pass?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug a layer whose gradients are always zero?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-classification": {
        "depth": "full",
        "intro": (
            "In one sentence: text classification turns variable-length text into a fixed representation, applies a "
            "classifier, and turns its score into a label with a decision rule. This lesson covers the pipeline, "
            "the representation choices, the metrics that actually matter, working code with a centroid classifier, "
            "a train/serve bug and the follow-ups."
        ),
        "what": (
            "Assigning one or more labels to a span of text - document, sentence or token - for tasks such as "
            "sentiment, intent, topic, spam, language identification or toxicity. The system is a pipeline: "
            "normalisation, tokenisation, a vector representation, a classifier, and a threshold or argmax that "
            "converts scores into decisions. Every stage is a design decision, and most failures are in the "
            "first and last stage, not the model."
        ),
        "why": (
            "Text is symbolic and variable-length; classifiers need numeric, fixed-size features. The gap "
            "between the two is where the engineering lives. A strong baseline - TF-IDF plus a linear model - "
            "is cheap, fast and surprisingly hard to beat on small data, so you should establish it before "
            "reaching for a transformer. And because classes are usually imbalanced and errors have different "
            "costs, the evaluation protocol has to be chosen with the product, not after the fact."
        ),
        "where": [
            "Support-ticket routing and intent detection",
            "Spam and phishing detection",
            "Sentiment and review analysis",
            "Language identification",
            "Content moderation and toxicity",
            "Resume or document triage (with fairness care)",
        ],
        "how": [
            "Normalise carefully: lowercase, unicode normalisation, HTML stripping - but keep case or punctuation when they carry signal.",
            "Tokenise by words, subwords or character n-grams; the tokenizer must be identical in training and serving.",
            "Vectorise: bag of words, TF-IDF (idf fitted on training data only), hashing, or contextual embeddings.",
            "Choose a model: Naive Bayes as a baseline, logistic regression or a linear SVM on sparse features, gradient boosting on embeddings, or a fine-tuned transformer.",
            "Handle imbalance explicitly: class weights, resampling, or threshold tuning instead of the default 0.5.",
            "Evaluate with a split that matches deployment: stratified, grouped by document or user, or time-based; report per-class recall, macro F1 and the confusion matrix, not just accuracy.",
            "Do error analysis on 30-50 mistakes, group them into patterns, and fix the highest-value pattern - data, preprocessing, features or model.",
        ],
        "tradeoffs": [
            "Bag of words vs contextual models: fast, interpretable and order-blind versus semantic, data-hungry and opaque.",
            "TF-IDF vs raw counts: idf downweights ubiquitous words, but it is fitted on the corpus and leaks if fitted before the split.",
            "Micro vs macro vs weighted F1: micro favours the majority class, macro treats every class equally, weighted reflects the deployment mix.",
            "Accuracy vs PR-AUC: accuracy is misleading under imbalance; the precision-recall curve shows the whole operating range.",
            "Threshold: the default argmax is a decision, and the cost of a false positive rarely equals a false negative.",
            "More preprocessing vs less: stopword removal and lowercasing help keyword models and can destroy negation and case cues.",
            "Bigger model vs more labels: a transformer with noisy labels can lose to TF-IDF with clean ones.",
        ],
        "architecture": [
            "offline: raw text -> preprocess -> tokenizer -> vectorizer (fit on train) -> classifier",
            "online: raw text -> the same preprocess/tokenizer/vectorizer -> score -> threshold -> label",
            "evaluation harness: split by document/group, per-class metrics, confusion matrix, calibration",
        ],
        "worked_example": (
            "The demo trains a nearest-centroid classifier on six short documents with a 19-word vocabulary. "
            "idf values: 'invoice' and 'login' 1.85 (each appears in two documents), 'crashes' 2.25 (one "
            "document). On the test rows, 'invoice declined' scores billing 0.555 against tech 0.0; 'file upload "
            "error' scores tech 0.414; and 'invoice screen freezes' - labelled tech - scores billing 0.252 but "
            "tech 0.358. The mixed example is the interesting one: two tech cues ('screen', 'freezes') outvote "
            "one billing cue because they have higher idf and both land in the tech centroid, and bag-of-words "
            "has no idea that 'invoice' is the head noun. The printed accuracy of 1.0 over three examples is a "
            "demonstration, not an evaluation."
        ),
        "skeleton": """import math
from collections import Counter

TRAIN = [("billing", "invoice payment failed"), ("tech", "app crashes on login")]
TEST = [("billing", "invoice declined")]

def tokens(text):
    # TODO: the same tokenizer in train and serve
    ...

def vector(text, idf):
    # TODO: term counts times idf, dropping out-of-vocabulary words
    ...

def cosine(a, b):
    # TODO: normalise away length
    ...

# TODO: fit idf on TRAIN only, build class centroids, predict TEST
""",
        "implementation": """import math
from collections import Counter

TRAIN = [
    ("billing", "invoice payment failed"),
    ("billing", "refund for duplicate charge"),
    ("billing", "card declined invoice"),
    ("tech", "app crashes on login"),
    ("tech", "error when uploading file"),
    ("tech", "login screen freezes"),
]
TEST = [
    ("billing", "invoice declined"),
    ("tech", "file upload error"),
    ("tech", "invoice screen freezes"),
]


def tokens(text):
    return text.lower().split()


docs = [tokens(text) for _, text in TRAIN]
vocab = sorted({w for doc in docs for w in doc})
df = Counter(w for doc in docs for w in set(doc))
idf = {w: math.log((1 + len(docs)) / (1 + df[w])) + 1 for w in vocab}


def vector(text):
    counts = Counter(tokens(text))
    return {w: counts[w] * idf[w] for w in counts if w in idf}


def cosine(a, b):
    dot = sum(a[w] * b[w] for w in a if w in b)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


centroids = {}
for label in ("billing", "tech"):
    rows = [vector(t) for l, t in TRAIN if l == label]
    centroids[label] = {w: sum(row.get(w, 0.0) for row in rows) / len(rows) for w in vocab}

print("vocab:", len(vocab))
print("idf:", {w: round(idf[w], 2) for w in ("invoice", "login", "crashes")})

correct = 0
for truth, text in TEST:
    scores = {label: cosine(vector(text), centroid) for label, centroid in centroids.items()}
    pred = max(scores, key=scores.get)
    correct += pred == truth
    print(f"{text!r:22} truth={truth:7} pred={pred:7} scores=({scores['billing']:.3f}, {scores['tech']:.3f})")
print("accuracy:", round(correct / len(TEST), 3))
print("OOV example:", vector("refunded"))""",
        "line_notes": [
            "The vocabulary and idf come from TRAIN only; using the test text here would leak information.",
            "`df` counts documents containing a word, not token occurrences - that is what idf means.",
            "The +1 smoothing in idf keeps it finite for a word that appears in every document.",
            "`if w in idf` silently drops out-of-vocabulary words - visible in the final OOV line.",
            "Cosine normalises away document length, so a long document is not automatically closer to everything.",
            "A centroid is the average of a class's vectors; it is the cheapest classifier that uses the whole class.",
            "The mixed test row is predicted tech even though the truth is also tech: read the scores, not just the tick.",
            "Accuracy over three examples is a demonstration; a real claim needs a held-out set and per-class metrics.",
        ],
        "expected_output": """vocab: 19
idf: {'invoice': 1.85, 'login': 1.85, 'crashes': 2.25}
'invoice declined'     truth=billing pred=billing scores=(0.555, 0.000)
'file upload error'    truth=tech    pred=tech    scores=(0.000, 0.414)
'invoice screen freezes' truth=tech    pred=tech    scores=(0.252, 0.358)
accuracy: 1.0
OOV example: {}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Offline evaluation reports 0.92 accuracy; in production the model is barely better than the majority "
            "class. Check in order: (1) the serving tokenizer or preprocessing differs from training - punctuation, "
            "case, HTML, truncation; (2) the vectorizer was fitted on all data before the split, inflating the "
            "offline score; (3) duplicate or near-duplicate texts straddle train and test; (4) the label "
            "distribution shifted, so per-class recall collapsed while accuracy held; (5) accuracy was the only "
            "metric, hiding a rare class that matters. Diagnose by logging the OOV rate and score distribution in "
            "production, comparing tokenizer output on the same raw strings, and re-running a grouped, time-based "
            "split. Fix the pipeline mismatch first; it is the most common and the cheapest."
        ),
        "followups": [
            {
                "q": "Why is accuracy a bad metric for imbalanced text?",
                "a": "Because predicting the majority class forever can score 95% while the class you care about is never found. Report per-class precision and recall, macro F1, and the confusion matrix; for ranking use PR-AUC rather than ROC-AUC when positives are rare. Choose the headline metric from the cost of the two error types, and state the class distribution next to it.",
            },
            {
                "q": "When is TF-IDF plus logistic regression enough?",
                "a": "When the signal is largely lexical, the dataset is small or medium, you need speed or interpretability, or you have not yet proven that a bigger model helps. It is a strong baseline for topic, spam and intent classification. Move on when errors are dominated by word order, negation, paraphrase or domain shift - that is, when the bag of words is the bottleneck, not the classifier.",
            },
            {
                "q": "Why fit the vectorizer inside each cross-validation fold?",
                "a": "Because idf and the vocabulary are learned from data. If you fit them on the full corpus, the validation fold's terms influence the representation, and the score is optimistic. The safe pattern is a pipeline object fitted per fold - exactly what sklearn's make_pipeline gives you - so preprocessing is always inside the split.",
            },
            {
                "q": "How do you handle negation and word order?",
                "a": "Start cheap: word n-grams capture local patterns like 'not good', and a negation-aware transform can mark tokens after a negator. Character n-grams help with morphology and typos. Contextual models handle it properly but cost data and compute. Test whether it matters with error analysis before adding complexity - on many tasks the bag of words is not the limiting factor.",
            },
            {
                "q": "How do you choose the decision threshold and which metric do you report?",
                "a": "Pick the metric from the product cost: recall when missing a case is dangerous, precision when a false alarm is expensive, F1 when you need one number. Choose the threshold on validation data from the precision-recall curve, not on the test set, and report the full curve plus the operating point. A threshold is a product decision, and it should be reviewed when the class mix changes.",
            },
        ],
        "spoken_answer": (
            "Text classification is a pipeline, not a model. I normalise and tokenise, vectorise - usually TF-IDF "
            "for a first pass, with idf fitted only on training data - and then classify, with a linear model as "
            "the baseline and a transformer only if the errors justify it. The two places it usually breaks are "
            "the boundaries: a tokenizer mismatch between training and serving, and an evaluation that reports "
            "accuracy on imbalanced classes. So I split by document or time, report per-class recall and macro "
            "F1, look at the confusion matrix, and choose the threshold from the cost of the two error types. "
            "Then I do error analysis on real mistakes before changing anything. In the demo the mixed text "
            "'invoice screen freezes' shows the core limitation: bag-of-words has no idea which word is the "
            "head noun."
        ),
        "project_drill": [
            {
                "q": "app/domain/text.py's `normalize` lowercases and collapses whitespace. What does that gain, and what does it lose?",
                "a": "It makes keyword matching stable: 'Python', ' python ' and 'PYTHON' become the same term, and irregular spacing stops mattering. It loses case cues - 'US' versus 'us', 'Apple' the company versus the fruit - which matter for entities. For this repo's skill and requirement matching the trade is right; for named-entity work you would keep the original text as well.",
            },
            {
                "q": "`_term_pattern` wraps every term in `(?<![a-z0-9])...(?![a-z0-9])`. Why not use plain substring matching?",
                "a": "Because substring matching silently changes the feature: 'ai' would match 'email', 'r' would match every word with an r, and 'sql' would match 'mysql' when you meant the standalone skill. The lookarounds require the term to be a whole token. It is a small, testable decision that prevents a whole class of false positives in the matcher.",
            },
            {
                "q": "app/domain/requirements.py extracts requirements with deterministic regex and phrase rules. Why not use an LLM classifier for that?",
                "a": "Because the extractor must be auditable and must never guess: the module's contract says a missing CGPA is not invented and an unstated deadline stays unstated. Regex rules can be tested case by case and explained to a user. An LLM could add recall, but the repo allows it only to add detail, never to override a deterministic value.",
            },
            {
                "q": "app/materials/truthfulness.py flags claims with regexes for years of experience, percentages and big numbers. Why rules rather than a classifier?",
                "a": "Because these are the highest-risk, most stereotyped claims in generated material, and a regex is cheap, explainable and hard to fool on those exact forms. A classifier would generalise to paraphrase but would need labels and would be harder to justify when it flags something. The honest limitation is that a rephrased claim slips through - which is why it is a check, not a guarantee.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's nlp-classification snippet uses `make_pipeline(TfidfVectorizer(), LogisticRegression())`. Why a pipeline instead of fitting the vectorizer and the model separately?",
                "a": "Because a pipeline makes the preprocessing part of the model: when it is fitted on a training fold, the vectorizer is fitted there too, and when it predicts, the same vocabulary and idf are applied. That is the structural fix for the leakage bug. It also makes the object one thing to save, version and serve - which removes the train/serve tokenizer mismatch by construction.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add the test row ('billing', 'refunded') and explain why "
            "both scores are 0.0 and which class wins the tie; finally add the word 'refunded' to one training "
            "document and re-run."
        ),
        "common_errors": [
            "Fitting the vectorizer on all data before splitting",
            "A different tokenizer or preprocessing path in serving",
            "Reporting accuracy on imbalanced classes",
            "Removing stopwords that carry negation",
            "Evaluating on duplicates that also appear in training",
            "Treating the classifier's probability as calibrated",
        ],
        "modifications": [
            "Add character n-grams and compare the test predictions.",
            "Replace the centroid with logistic regression trained by gradient descent.",
            "Add an <unk> bucket and show how the OOV example changes.",
            "Report macro F1 and a confusion matrix on a larger synthetic set.",
            "Deliberately fit idf on all data and measure how much the score inflates.",
        ],
        "challenge": (
            "Build a small three-class dataset, implement both a centroid and a logistic-regression classifier, "
            "and compare macro F1 with a grouped split. Then do an error analysis and make one fix; report "
            "whether the metric moved and whether the errors changed kind."
        ),
        "interview": [
            {"q": "Walk me through a text-classification pipeline and where it usually fails.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which metric would you use for an imbalanced text dataset, and why?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "TF-IDF baseline or a transformer - how do you decide?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-metrics": {
        "depth": "full",
        "intro": (
            "In one sentence: a vision metric is a matching procedure plus a summary - IoU decides what counts as a "
            "hit, the ranking builds a precision-recall curve, and mAP integrates it. This lesson covers "
            "classification, detection and segmentation metrics, implements AP and mAP by hand, and shows why "
            "pixel accuracy can be 0.75 while the segmentation is visibly wrong."
        ),
        "what": (
            "The numbers used to judge vision models. Classification uses the confusion matrix and per-class "
            "precision/recall/F1. Detection uses IoU between boxes, one-to-one matching at a threshold, and "
            "average precision per class (mAP). Segmentation uses pixel accuracy, IoU (Jaccard) and Dice per "
            "class. In every case the metric contains a decision - a threshold, a matching order, an averaging "
            "rule - which is part of its definition, not an implementation detail."
        ),
        "why": (
            "Vision outputs are structured: a box is 'right' if it overlaps enough, a mask is right if most pixels "
            "agree. Exact equality is useless. The metric you pick decides which failure mode you optimise: a "
            "model can have excellent mAP and still miss the one class your product needs. Understanding the "
            "matching and averaging is how you avoid shipping a number instead of a model."
        ),
        "where": [
            "Object detection in retail, driving and robotics",
            "Medical image segmentation",
            "OCR and document layout",
            "Tracking and pose estimation",
            "Image retrieval and face recognition thresholds",
        ],
        "how": [
            "Classification: build the confusion matrix, then per-class precision/recall/F1, then macro or micro averages; add top-k when the product shows k candidates.",
            "Detection: sort predictions by confidence descending, then greedily match each to an unmatched ground-truth box with IoU >= threshold (one-to-one).",
            "Mark matches as true positives and everything else as false positives; a missed ground-truth box is a false negative.",
            "Walk the ranked list accumulating TP/FP to get cumulative precision and recall, then compute AP as the area under the all-point interpolated PR curve.",
            "mAP is the mean of AP over classes - and over IoU thresholds for COCO-style mAP@[.5:.95].",
            "Segmentation: per class, intersection over union of the mask sets; Dice is the harmonic-style alternative; aggregate per image and class.",
            "Sanity-check the harness: perfect predictions should give AP 1, no predictions AP 0, and shuffled confidences something lower.",
            "Choose the deployed operating point from the precision-recall curve and the cost of the two error types.",
        ],
        "tradeoffs": [
            "IoU threshold: 0.5 is lenient, 0.75 strict, 0.5:0.95 the COCO average; the ranking of two models can change with it.",
            "Macro mAP weights every class equally, including rare ones; if the product cares about one class, report it separately.",
            "AP integrates over all confidence thresholds; deployment fixes one. A great AP can coexist with a bad operating point.",
            "Pixel accuracy is dominated by the background; IoU and Dice focus on the foreground; boundary F1 is better for thin structures.",
            "Matching order and NMS change TP/FP counts; duplicates and low-confidence boxes can move AP a lot.",
            "Confidence filtering before AP just truncates the curve - usually not what you meant.",
            "Latency and test-time augmentation are part of the real trade-off, not the metric.",
        ],
        "architecture": [
            "detection: predictions (image, class, score, box) -> per-class sort -> match to GT -> TP/FP sequence -> PR curve -> AP -> mAP",
            "segmentation: masks -> per-class intersection/union -> IoU, Dice -> aggregate over images",
            "classification: labels -> confusion matrix -> per-class P/R/F1 -> macro/micro",
        ],
        "worked_example": (
            "Cat has 3 ground-truth boxes and 4 predictions. Sorted by confidence the outcomes are TP, FP, TP, TP, "
            "so precision is [1.0, 0.5, 0.667, 0.75] and recall is [0.333, 0.333, 0.667, 1.0]. All-point AP is "
            "0.333*1.0 + 0 + 0.333*0.75 + 0.333*0.75 = 0.833. Dog has 1 ground truth and 2 predictions: TP, FP, so "
            "precision [1.0, 0.5] and recall [1.0, 1.0], and AP is 1.0 - a reminder that one easy class can lift "
            "mAP. mAP is (0.833 + 1.0) / 2 = 0.916. For a segmentation mask with 2 TP, 1 FP, 1 FN and 4 TN, pixel "
            "accuracy is 6/8 = 0.75 but IoU is 2/4 = 0.5 and Dice 4/6 = 0.667: the background hides the error."
        ),
        "skeleton": """def iou(a, b):
    # TODO: intersection over union for xyxy boxes
    ...

def average_precision(predictions, ground_truth, threshold=0.5):
    # TODO: sort by confidence, match one-to-one, build the PR curve
    ...

# TODO: AP per class, then mAP
# TODO: segmentation IoU and Dice from a mask
""",
        "implementation": """def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union else 0.0


def average_precision(predictions, ground_truth, threshold=0.5):
    matched = {image: [False] * len(boxes) for image, boxes in ground_truth.items()}
    hits = []
    for image, _confidence, box in sorted(predictions, key=lambda p: -p[1]):
        best_iou, best_j = threshold, -1
        for j, truth in enumerate(ground_truth.get(image, [])):
            if matched[image][j]:
                continue
            overlap = iou(box, truth)
            if overlap >= best_iou:
                best_iou, best_j = overlap, j
        if best_j >= 0:
            matched[image][best_j] = True
            hits.append(1)
        else:
            hits.append(0)
    n_gt = sum(len(boxes) for boxes in ground_truth.values())
    tp, precisions, recalls = 0, [], []
    for i, hit in enumerate(hits, 1):
        tp += hit
        precisions.append(tp / i)
        recalls.append(tp / n_gt)
    ap, previous = 0.0, 0.0
    for i, recall in enumerate(recalls):
        ap += (recall - previous) * max(precisions[i:])
        previous = recall
    return round(ap, 3)


GT_CAT = {"img1": [(10, 10, 50, 50), (60, 10, 90, 40)], "img2": [(10, 10, 50, 50)]}
PRED_CAT = [
    ("img1", 0.95, (12, 12, 48, 48)),
    ("img1", 0.80, (100, 100, 120, 120)),
    ("img2", 0.70, (10, 10, 50, 50)),
    ("img1", 0.60, (60, 10, 90, 40)),
]
GT_DOG = {"img1": [(60, 10, 90, 40)]}
PRED_DOG = [("img1", 0.90, (62, 12, 88, 38)), ("img2", 0.50, (200, 200, 220, 220))]

print("IoU cat first pred vs each GT:", [round(iou(PRED_CAT[0][2], t), 2) for t in GT_CAT["img1"]])
ap_cat = average_precision(PRED_CAT, GT_CAT)
ap_dog = average_precision(PRED_DOG, GT_DOG)
print("AP cat:", ap_cat, "| AP dog:", ap_dog, "| mAP:", round((ap_cat + ap_dog) / 2, 3))

truth = [1, 1, 1, 0, 0, 0, 0, 0]
pred = [1, 1, 0, 1, 0, 0, 0, 0]
tp = sum(1 for t, p in zip(truth, pred) if t == p == 1)
fp = sum(1 for t, p in zip(truth, pred) if t == 0 and p == 1)
fn = sum(1 for t, p in zip(truth, pred) if t == 1 and p == 0)
tn = sum(1 for t, p in zip(truth, pred) if t == p == 0)
print("segmentation pixel accuracy:", round((tp + tn) / len(truth), 3))
print("segmentation IoU:", round(tp / (tp + fp + fn), 3), "| Dice:", round(2 * tp / (2 * tp + fp + fn), 3))""",
        "line_notes": [
            "`max(0, ...)` clamps a non-overlap to zero instead of a negative area.",
            "Subtracting `inter` from the union avoids counting the overlap twice.",
            "Initialising `best_iou` to the threshold turns `>= threshold` into the matching rule.",
            "`matched[image][j]` enforces one-to-one matching: a ground-truth box cannot be claimed twice.",
            "Sorting by `-confidence` is what makes the precision-recall sequence meaningful.",
            "`max(precisions[i:])` is the all-point interpolation - the precision envelope to the right.",
            "mAP is a macro average: the dog class with one box counts as much as the cat class with three.",
            "Pixel accuracy counts the background; IoU and Dice do not.",
        ],
        "expected_output": """IoU cat first pred vs each GT: [0.81, 0.0]
AP cat: 0.833 | AP dog: 1.0 | mAP: 0.916
segmentation pixel accuracy: 0.75
segmentation IoU: 0.5 | Dice: 0.667""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "mAP collapses from 0.42 to 0.05 after a refactor that 'only moved code'. Check, in order: the box "
            "format (xyxy vs xywh vs cxcywh - a conversion bug makes every IoU zero); the coordinate convention "
            "(inclusive vs exclusive pixels, off-by-one); the class-index mapping (predictions and ground truth "
            "using different label ids); the sort order (ascending confidence reverses the PR curve); matching "
            "(a prediction matched to an already-claimed ground truth); NMS or the confidence filter changes; "
            "empty ground truth for a class (AP 0 by definition). Diagnose by visualising ten predictions "
            "overlaid on images, printing the IoU distribution of matched pairs, asserting x2 > x1 and y2 > y1, "
            "and unit-testing IoU against a hand-computed example. Do not touch the model until the harness is "
            "proven."
        ),
        "followups": [
            {
                "q": "Why is the IoU threshold a choice rather than a fact?",
                "a": "Because 'the right box' depends on the use case: for counting people, 0.5 may be enough; for measuring a lesion, 0.75 or higher is honest. The threshold changes which predictions count as hits, so it changes AP and can change which model wins. Report the threshold (or the 0.5:0.95 average) next to the number, and never compare mAP values computed at different thresholds.",
            },
            {
                "q": "Why average AP per class instead of per image?",
                "a": "Because AP is a ranking metric defined per class over the whole dataset, and a per-image average would weight images with many objects the same as empty ones. Per-class averaging makes a rare class count as much as a frequent one - good for balanced quality, bad if you only care about one class, which is why you should also report per-class AP. It is a macro versus micro decision, exactly like F1 averaging.",
            },
            {
                "q": "Why can a duplicate detection lower AP?",
                "a": "Because after the first box matches a ground truth, the duplicate can only be a false positive. It inserts a point where precision drops before later true positives arrive, and the all-point interpolation then lowers the precision assigned to earlier recall levels. NMS removes duplicates, and a missing NMS is a common reason for a mysteriously low AP.",
            },
            {
                "q": "Dice, IoU or pixel accuracy for segmentation?",
                "a": "Pixel accuracy when the classes are balanced and you care about overall correctness - but it is dominated by the background on imbalanced masks. IoU is the standard for detection-style overlap and penalises both false positives and false negatives. Dice weights overlap more and is common in medical imaging; for the same mask Dice >= IoU. Report per-class values, and boundary F1 for thin structures.",
            },
            {
                "q": "When would you use top-k accuracy or retrieval metrics instead?",
                "a": "When the product returns k candidates rather than one decision - search, recommendation, autocomplete - or when the label itself is ambiguous and any of the top few is acceptable. Detection and segmentation instead need localisation metrics, because the position of the answer is part of the answer. Pick the metric that matches what the user does with the output.",
            },
        ],
        "spoken_answer": (
            "For vision I start by asking what 'correct' means, because the output is structured. For detection "
            "that means IoU plus a one-to-one matching at a threshold, then a precision-recall curve per class, "
            "and mAP as the area. For segmentation I use per-class IoU and Dice, not pixel accuracy, because the "
            "background dominates. The two decisions that change the number most are the IoU threshold and the "
            "averaging rule - macro over classes gives a rare class the same weight as a common one. I always "
            "sanity-check the harness with perfect and empty predictions before blaming the model, and I look at "
            "per-class AP, not just the mean. In the demo, mAP 0.916 hides that the dog class has one easy box, "
            "and pixel accuracy 0.75 hides a foreground IoU of only 0.5."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py's precision/recall/F1 exercise guards every denominator. Why does that matter more in a metric than in most code?",
                "a": "Because degenerate cases are exactly where metrics get used in anger: no positive predictions, no actual positives, or both. A ZeroDivisionError in an evaluation script during a release is worse than a wrong-but-defined score. The exercise returns 0.0 for each undefined ratio, which is a convention - it says 'no evidence, no credit' - and it rounds to 4 decimals so expected values compare exactly.",
            },
            {
                "q": "app/coach/evaluation.py reports five named dimensions and a weighted total. Why not only the total?",
                "a": "Because an aggregate hides which dimension failed - the same problem as mAP hiding a class. A candidate can score well overall with a weak technical answer offset by clarity. Keeping the dimensions visible makes the feedback actionable and the rubric debuggable. The weights (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10) are a stated prior about importance, not a measured truth.",
            },
            {
                "q": "app/domain/scoring.py's `sub_scores` forces `eligibility_match` to 0 for a NOT ELIGIBLE verdict regardless of the technical score. Why does a hard constraint beat an aggregate?",
                "a": "Because averaging lets a strong component compensate for a disqualifying one. If a role requires a degree the candidate does not have, a high skills score should not put it in the approval queue. The same applies to metrics: a detector with great AP on the common class but zero recall on the safety-critical class should not be accepted on its mean. Report hard gates separately from aggregates.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's cv-metrics snippet calls `np.mean([m > 0.5 for m in matches])` 'precision@0.5'. Why is that not mAP?",
                "a": "Because there is no one-to-one matching, no confidence ranking, no precision-recall curve and no per-class average: it is the fraction of predictions whose best IoU exceeds 0.5, which rewards duplicates and ignores ordering. It is a useful sanity check - if a box does not overlap anything, the model is broken - but it cannot compare two detectors that differ in ranking quality. Real AP needs the full ranking procedure.",
            },
            {
                "q": "tests/test_coach_coding.py executes the reference solutions of the labs. Why does a metrics lesson need that?",
                "a": "Because a metric implementation that does not run - or that prints a different number than the lesson claims - is worse than no lesson: it teaches the wrong invariant. Executing the reference solution makes the expected output a regression test. The same discipline applies to a real mAP harness: unit-test IoU and AP against hand-computed examples before trusting them on a model.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a duplicate cat box at confidence 0.9 and re-run: "
            "explain the new AP. Finally set the matching threshold to 0.75 and explain which prediction stops "
            "matching."
        ),
        "common_errors": [
            "Mixing box formats (xyxy vs xywh vs cxcywh)",
            "Sorting predictions by ascending confidence",
            "Letting two predictions match the same ground-truth box",
            "Applying a confidence filter before computing AP",
            "Dividing by zero when a class has no ground truth",
            "Using pixel accuracy on imbalanced segmentation masks",
        ],
        "modifications": [
            "Compute AP at IoU 0.75 and compare with 0.5.",
            "Add NMS and see how the duplicate box changes AP.",
            "Report per-class AP instead of only mAP.",
            "Add a second dog ground truth and watch AP change.",
            "Implement COCO-style mAP@[0.5:0.95] and compare two toy detectors.",
        ],
        "challenge": (
            "Implement mAP averaged over ten IoU thresholds and rank two toy detectors with it. Then show a case "
            "where the ranking differs at 0.5 and at 0.75, and argue which threshold the product should use."
        ),
        "interview": [
            {"q": "How is mAP computed, and what does it hide?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can two models rank differently at IoU 0.5 and 0.75?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Which segmentation metric would you choose and why?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
