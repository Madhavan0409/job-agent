"""Deep-topic blueprints, batch BV: six projects-track entries.

The projects track is about defending a whole path, not a single model, so
these six lessons cover the decisions around the code: leakage-free splits,
honest metrics, calibrated confidence, sandboxed execution, faithful
summaries and permissions enforced at retrieval time.

Each entry follows the hand-written format in ``deep_topics``: the
mechanism, real trade-offs, a runnable standard-library example with its
exact output, a debugging case, five answered follow-ups, a spoken answer
and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # Projects
    # ------------------------------------------------------------------
    "proj-spam-classifier": {
        "depth": "full",
        "intro": (
            "In one sentence: a spam classifier is not the model - it is the whole path from a "
            "raw email to a served prediction: an honest split, features fitted on train only, "
            "precision and recall per class, and an API with an explicit input contract. This "
            "lesson walks that path with runnable code, the leakage bug that inflates the "
            "score, and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Binary text classification over email: decide spam or ham for one message. The "
            "deliverable is a pipeline - clean the text, split stratified, fit the vectoriser "
            "on the training split only, train a linear scorer, choose a threshold from the "
            "cost of the two errors, and serve the result behind a validated request model."
        ),
        "why": (
            "Spam is imbalanced: a model that always says ham can be 90% accurate and useless. "
            "The interesting failures are not in the algorithm but around it - a vectoriser "
            "fitted before the split leaks test vocabulary, a random split puts near-duplicate "
            "emails on both sides, and a default 0.5 threshold ignores that a false positive (a "
            "lost invoice) and a false negative (spam in the inbox) cost different things. "
            "Getting the path right is what makes the score believable."
        ),
        "where": [
            "Email filtering and phishing detection",
            "Support-ticket triage and routing",
            "Comment and review moderation",
            "Intent classification in a chatbot",
            "Any binary text gate before an expensive step",
        ],
        "how": [
            "Collect labelled messages; keep an id and a timestamp so duplicates and time can be audited.",
            "Clean the text: drop unwanted headers, strip HTML and entities, normalise case and whitespace.",
            "Split first, stratified by label, and keep a test set you never look at while tuning.",
            "Fit the vectoriser (vocabulary and idf) on the training text only; transform the rest.",
            "Train a simple linear model; naive Bayes is a strong, explainable baseline.",
            "Evaluate precision, recall and F1 per class, plus the confusion matrix - not one accuracy number.",
            "Choose the threshold from the cost of a false positive versus a false negative, or from review capacity.",
            "Serve with a validated request and response contract, log inputs and outputs, and monitor the spam rate and drift.",
        ],
        "tradeoffs": [
            "Precision vs recall: a strict filter keeps spam out of the inbox but loses real mail; a loose one is the reverse. The cost of each error decides.",
            "Counts vs TF-IDF vs embeddings: counts are simple, idf down-weights ubiquitous words, embeddings catch paraphrase but are opaque and need a model at inference.",
            "Vocabulary vs hashing: a fixed vocabulary is inspectable but grows; hashing is bounded and fast but collisions are invisible.",
            "Default threshold vs tuned threshold: 0.5 is a convention, not a decision. Tune it on validation with costs.",
            "Freshness vs stability: retraining on new spam adapts quickly and can chase noise; a versioned model with a held-out check is safer.",
            "More features vs leakage: every header and metadata field is a chance to include something only known after the label.",
        ],
        "architecture": [
            "raw email -> header/body extraction -> text cleaning -> (text, label, id, timestamp)",
            "stratified split -> train / validation / test, fixed by seed or by time",
            "train-only vectoriser -> weight matrix -> linear scorer",
            "validation -> precision/recall curve -> cost-based threshold",
            "FastAPI contract: validate input, bound its length, return label + score + model version",
            "logging and monitoring: input hash, prediction, score, later the user's correction",
        ],
        "worked_example": (
            "Twenty emails, ten spam and ten ham, are split every third row per class: 14 train "
            "and 6 test, with 3 spam and 3 ham held out. At threshold 0.0 the model finds all "
            "three spam but also flags one ham: precision 0.75, recall 1.00. Raising the "
            "threshold to 0.5 removes the false positive but misses two spam: precision 1.00, "
            "recall 0.33. Always saying ham is 50% accurate; the model at 0.0 is 83%. The two "
            "rows with margin exactly +0.00 show a tie being broken by '>= threshold' - a "
            "policy, not a fact."
        ),
        "skeleton": """from collections import Counter
import math

EMAILS = [...]  # (text, label)


def stratified_split(rows, every=3):
    # TODO: split each class separately so both sides keep both labels
    ...


def train(rows):
    # TODO: count documents per label, token presence, build log-odds weights
    ...


def margin(model, text):
    # TODO: prior + sum of weights of the tokens present
    ...


def evaluate(model, rows, threshold=0.0):
    # TODO: confusion matrix, precision, recall, f1
    ...
""",
        "implementation": """from collections import Counter
import math


EMAILS = [
    ("win a free iphone now", "spam"),
    ("meeting notes for monday", "ham"),
    ("claim your lottery prize today", "spam"),
    ("project update attached", "ham"),
    ("free entry to the casino", "spam"),
    ("lunch with the team tomorrow", "ham"),
    ("limited offer buy now", "spam"),
    ("invoice for march attached", "ham"),
    ("cheap loans approved fast", "spam"),
    ("your interview is scheduled", "ham"),
    ("earn money from home", "spam"),
    ("please review the pull request", "ham"),
    ("exclusive deal just for you", "spam"),
    ("standup moved to ten", "ham"),
    ("click here for a free prize", "spam"),
    ("team meeting agenda for friday", "ham"),
    ("urgent: your account needs verification", "spam"),
    ("the report is attached for review", "ham"),
    ("congratulations, you won money", "spam"),
    ("project deadline is next week", "ham"),
]


def stratified_split(rows, every=3):
    train, test = [], []
    for label in ("spam", "ham"):
        group = [row for row in rows if row[1] == label]
        for index, row in enumerate(group):
            (test if index % every == every - 1 else train).append(row)
    return train, test


def train(rows):
    counts = {"spam": Counter(), "ham": Counter()}
    docs = Counter()
    for text, label in rows:
        docs[label] += 1
        for token in set(text.split()):
            counts[label][token] += 1
    weights = {}
    for token in set(counts["spam"]) | set(counts["ham"]):
        p_spam = (counts["spam"][token] + 1) / (docs["spam"] + 2)
        p_ham = (counts["ham"][token] + 1) / (docs["ham"] + 2)
        weights[token] = math.log(p_spam / p_ham)
    prior = math.log((docs["spam"] + 1) / (docs["ham"] + 1))
    return weights, prior


def margin(model, text):
    weights, prior = model
    return prior + sum(weights.get(token, 0.0) for token in set(text.split()))


def evaluate(model, rows, threshold=0.0):
    tp = fp = fn = tn = 0
    for text, actual in rows:
        predicted = "spam" if margin(model, text) >= threshold else "ham"
        if predicted == "spam" and actual == "spam":
            tp += 1
        elif predicted == "spam":
            fp += 1
        elif actual == "spam":
            fn += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return tp, fp, fn, tn, precision, recall, f1


train_rows, test_rows = stratified_split(EMAILS)
model = train(train_rows)
print("train:", len(train_rows), "test:", len(test_rows))
print("test labels:", dict(sorted(Counter(label for _, label in test_rows).items())))

for threshold in (0.0, 0.5):
    tp, fp, fn, tn, precision, recall, f1 = evaluate(model, test_rows, threshold)
    print(
        f"threshold {threshold:.1f}: tp={tp} fp={fp} fn={fn} tn={tn} "
        f"precision={precision:.2f} recall={recall:.2f} f1={f1:.2f}"
    )

tp, fp, fn, tn, precision, recall, f1 = evaluate(model, test_rows, 0.0)
accuracy = (tp + tn) / len(test_rows)
always_ham = sum(1 for _, label in test_rows if label == "ham") / len(test_rows)
print("accuracy at 0.0:", round(accuracy, 2), "always-ham accuracy:", round(always_ham, 2))

weights, prior = model
ranked = sorted(weights.items(), key=lambda item: (item[1], item[0]))
print("top spam tokens:", [token for token, _ in ranked[-5:][::-1]])
print("top ham tokens:", [token for token, _ in ranked[:5]])

for text, label in test_rows:
    print(f"true={label:<4} margin={margin(model, text):+.2f}  {text}")""",
        "line_notes": [
            "The split runs per class, so both sides keep both labels; a plain slice can put all spam in train.",
            "Only presence is counted (set(text.split())), so a long ham email cannot win by having more words.",
            "The +1 in the numerator and +2 in the denominator is Laplace smoothing: an unseen token gets a small, finite probability.",
            "A token's weight is the log ratio of its spam probability to its ham probability; positive pushes spam, negative pushes ham.",
            "The prior is the class imbalance as a single offset; on a balanced set it is near zero.",
            "margin is a score, not a probability - it is comparable across emails but not calibrated.",
            "The threshold is applied with >=, so an exact tie becomes spam. That is a deliberate policy, and it is why two rows show +0.00.",
            "Accuracy is printed next to the always-ham baseline so a 0.83 cannot be mistaken for a win on its own.",
        ],
        "expected_output": """train: 14 test: 6
test labels: {'ham': 3, 'spam': 3}
threshold 0.0: tp=3 fp=1 fn=0 tn=2 precision=0.75 recall=1.00 f1=0.86
threshold 0.5: tp=1 fp=0 fn=2 tn=3 precision=1.00 recall=0.33 f1=0.50
accuracy at 0.0: 0.83 always-ham accuracy: 0.5
top spam tokens: ['you', 'prize', 'now', 'free', 'a']
top ham tokens: ['attached', 'is', 'meeting', 'project', 'agenda']
true=spam margin=+0.41  free entry to the casino
true=spam margin=+0.69  earn money from home
true=spam margin=+0.00  urgent: your account needs verification
true=ham  margin=-0.69  lunch with the team tomorrow
true=ham  margin=+0.00  please review the pull request
true=ham  margin=-2.48  the report is attached for review""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The notebook reports F1 0.99 and the inbox still fills with spam. First suspect "
            "leakage: the vectoriser was fitted on all emails before the split, so the idf and "
            "the vocabulary already know the test documents. Re-fit inside the split and the "
            "score usually drops to something honest. Second suspect duplicates: the same "
            "newsletter, with a different message id, appears in train and test, so the model "
            "memorises it. Deduplicate by normalised body or thread before splitting. Third "
            "suspect the metric: if the test set is 90% ham, accuracy hides a recall of 0.3; "
            "print the confusion matrix and per-class precision/recall. Fourth suspect the "
            "threshold: a model tuned at 0.5 may be optimising the wrong error. Diagnose in that "
            "order - leakage, duplicates, metric, threshold - because each later explanation is "
            "wasted if an earlier one is true."
        ),
        "followups": [
            {
                "q": "Why is accuracy misleading for spam?",
                "a": "Because the classes are imbalanced and the errors are not equally costly. If 90% of mail is ham, always saying ham is 90% accurate while catching no spam. Accuracy is dominated by the majority class and hides the recall you actually care about. Report the confusion matrix, per-class precision and recall, PR-AUC, and the always-ham baseline next to any accuracy number.",
            },
            {
                "q": "How do you prevent leakage in a text pipeline?",
                "a": "Split first, then fit every learned step - vocabulary, idf, feature selection, resampling, threshold - on the training fold only. Wrap the steps in a pipeline so cross-validation repeats the fit inside each fold. Deduplicate near-identical messages before splitting, keep the test set untouched until the end, and audit any feature that could only be known after the label, such as a spam-folder header or an unsubscribe flag.",
            },
            {
                "q": "TF-IDF, raw counts or embeddings?",
                "a": "Counts are the simplest and work with naive Bayes; TF-IDF down-weights ubiquitous words and usually helps linear models; embeddings capture paraphrase and short queries but cost a model at inference, are harder to explain, and can still miss exact ids. Start with counts or TF-IDF as a baseline, measure, and only add embeddings if the error analysis shows paraphrase failures. Hybrid retrieval of lexical plus vector is a common final answer.",
            },
            {
                "q": "How do you choose the threshold?",
                "a": "From costs and capacity, not from 0.5. Estimate the cost of a false positive (a real email lost) and a false negative (spam delivered), sweep the threshold on validation, and pick the point that minimises expected cost or maximises precision at the review budget. Then check calibration at that point and re-check it in production, because the base rate drifts. The demo shows the trade directly: 0.0 gives recall 1.00 with one false positive, 0.5 gives precision 1.00 with recall 0.33.",
            },
            {
                "q": "How would you serve it with a clear input contract?",
                "a": "A validated request model with a bounded, required text field; explicit 422 for invalid or oversized input; a response with label, score, model version and maybe an explanation; no raw email stored by default. Keep preprocessing identical between training and serving - the same cleaner, the same tokeniser - and log a hash of the input with the prediction so drift and regressions can be investigated without keeping personal data.",
            },
        ],
        "spoken_answer": (
            "A spam classifier is a full path, not a model. I start with labelled emails and an "
            "auditable id, clean the text, then split stratified before anything is fitted. The "
            "vectoriser lives inside the training fold, so the vocabulary and idf never see the "
            "test set - that is the leakage mistake I watch for. I baseline with naive Bayes, "
            "report per-class precision and recall plus the always-ham accuracy, and choose the "
            "threshold from the cost of a false positive versus a false negative. In the demo, "
            "threshold zero catches every spam with one false positive, while 0.5 is precise but "
            "misses two - the trade is the product decision. Finally I serve it behind a "
            "validated contract, keep preprocessing identical at train and serve time, and log "
            "predictions for drift."
        ),
        "project_drill": [
            {
                "q": "app/domain/text.py exposes clean_text, normalize and contains_any. Which of them belong in a spam pipeline, and where?",
                "a": "clean_text belongs in preprocessing, before tokenisation: it unescapes entities, strips script/style and tags, and collapses whitespace, so markup does not become tokens. normalize (lowercase plus whitespace) belongs in both training and serving, applied identically. contains_any is a rule layer, not a learned feature: it returns which terms are present and uses word boundaries so a short token like 'ai' does not match 'email' - exactly the kind of false match a naive substring check would create. A good pipeline keeps the deterministic cleaners shared and the learned vectoriser inside the training fold.",
            },
            {
                "q": "app/domain/requirements.py split_required_preferred sends a sentence containing 'preferred' - and not 'required' - to a separate bucket. How does that apply to spam?",
                "a": "It is the difference between a hard rule and a soft signal. '3+ years preferred' must not become a rejection, and in spam 'unsubscribe link present' or 'sent at 3am' are weak evidence, not proof. Keep hard blockers (the message came from a blocklisted domain, the user marked it spam) separate from weighted evidence, and never let a soft clue override a hard one. That separation is also what makes the decision explainable: you can name which rule fired and which score merely contributed.",
            },
            {
                "q": "app/domain/scoring.py caps a job's total at 40 when any blocker is present, even if the weighted components are high. Why is that the right shape for a classifier?",
                "a": "Because some failures are not tradeable. The repo computes a weighted sum of skills, education, experience, projects, location and opportunity, then multiplies by a role-relevance gate and caps at 40 on blockers - a high skill score cannot rescue a hard ineligibility. In spam, a blocklisted sender or an explicit user report should cap the decision regardless of how ham-like the text is. Keep a deterministic gate before the learned score, and make the gate's reasons visible.",
            },
            {
                "q": "tests/test_scoring_regressions.py pins the score version and the named sub-scores. What should a spam classifier's regression suite pin?",
                "a": "The same things: a fixed fixture with known predictions, the metric values computed by hand, the threshold policy, the model and feature version in the response, and a leakage test - fit on train, assert that no test token is in the vocabulary. Add a contract test for empty and oversized input, and a test that a near-duplicate in the test set is either removed or flagged. The suite proves behaviour on known cases; it does not prove the model is good, which is why the metric report is separate.",
            },
            {
                "q": "tests/test_scoring.py asserts a strong GenAI match scores at least 85 and a senior role at most 40. What is the spam equivalent of those two tests?",
                "a": "One test that an obvious spam fixture is classified spam, and one that an obvious ham fixture - a real invoice from a known colleague - is not. They are the two ends that must never flip: a filter that loses invoices is worse than one that lets spam through. Around them, keep tests for the ambiguous middle: a newsletter, a cold but legitimate recruiter email, and a phishing message that imitates a bank. The ends protect users; the middle documents the policy.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move the split boundary (every=4) and explain why "
            "precision and recall change. Add a duplicate of a spam email to both halves and "
            "watch the score jump. Finally fit the token counts on all 20 emails instead of the "
            "training rows only and explain, with the numbers, why the test result is no longer "
            "trustworthy."
        ),
        "common_errors": [
            "Reporting accuracy on an imbalanced set without the baseline",
            "Fitting the vectoriser or threshold before the split",
            "A random split with near-duplicate emails on both sides",
            "Tuning on the test set and then reporting its score as unseen",
            "Using 0.5 as the threshold without a cost argument",
            "Ignoring the false-positive cost when the filter is aggressive",
            "Preprocessing differently at training and serving time",
        ],
        "modifications": [
            "Add character n-grams for misspellings like 'fr33' and compare recall.",
            "Replace the hand-written token counts with a hashing vectoriser and discuss collisions.",
            "Add class weights and observe how precision/recall move at a fixed threshold.",
            "Calibrate the margin into a probability and re-plot the threshold table.",
            "Let the user correct a prediction, store it with the model version, and describe when it may be used for retraining.",
        ],
        "challenge": (
            "Build a leakage-proof pipeline end to end: deduplicate the corpus, split stratified, "
            "fit everything inside cross-validation, report a precision-recall curve and a "
            "cost-based threshold, and write a test that fails if the vectoriser ever sees a "
            "test document. Then write one paragraph defending the threshold you chose."
        ),
        "interview": [
            {"q": "Walk me through an end-to-end spam classifier.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why is accuracy misleading here, and what would you report instead?", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "How do you detect leakage in a text pipeline?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you serve and monitor it?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-house-price": {
        "depth": "full",
        "intro": (
            "In one sentence: a price model is a regression project whose real content is the "
            "baseline, the leakage-free pipeline and the residual analysis - the algorithm is "
            "the last step. This lesson runs a baseline and a one-feature regression, shows how "
            "a target-derived column fakes a perfect score, and connects the discipline to the "
            "scoring code in this repository."
        ),
        "what": (
            "Supervised regression on tabular data: learn a numeric target (price) from numeric "
            "and categorical features (size, age, bedrooms, location), evaluate with "
            "cross-validated MAE or RMSE against a baseline, and inspect residuals for the "
            "segments where the model is wrong."
        ),
        "why": (
            "It teaches the habits every regression needs: a baseline before a model, all "
            "preprocessing inside the cross-validation fold, a metric in the target's units, and "
            "error analysis instead of one R-squared. The trap is leakage through "
            "target-adjacent features - a commission or price-per-square-foot column makes the "
            "score perfect and the model useless in production."
        ),
        "where": [
            "Property valuation and rent estimation",
            "Delivery-time or demand forecasting",
            "Salary or cost estimation",
            "Any tabular regression baseline",
            "A first project to demonstrate evaluation discipline",
        ],
        "how": [
            "Explore the target: distribution, skew, outliers, missing values; consider a log target if skewed.",
            "Split before touching the preprocessing, and keep a held-out set for the end.",
            "Build a pipeline: impute, encode categoricals, scale if the model needs it - inside the CV.",
            "Establish the mean baseline and a one-feature model; if a complex model cannot beat them, stop.",
            "Fit a regularised linear model, then a tree-based model if the data justifies it.",
            "Compare cross-validated MAE and RMSE, not R-squared alone.",
            "Inspect residuals by feature and segment: large residuals for luxury houses are a limitation to write down.",
            "Audit every feature for target leakage and for availability at prediction time.",
        ],
        "tradeoffs": [
            "R-squared vs MAE/RMSE: R-squared is scale-free and hides the absolute error a user feels; MAE is in rupees and RMSE punishes large misses.",
            "Raw vs log target: log tames skew and multiplicative error, but predictions need back-transforming and the metrics change meaning.",
            "Simple vs flexible model: linear extrapolates and explains, trees capture interactions but cannot extrapolate outside the training range.",
            "Impute vs drop: imputing keeps rows but invents information; an indicator column lets the model learn that a value was missing.",
            "More features vs leakage: each extra column is another chance to encode something known only after the sale.",
            "Random vs time split: random is easier and optimistic when the market drifts; time respects deployment.",
        ],
        "architecture": [
            "raw table -> target definition -> EDA -> split",
            "pipeline: impute -> encode -> scale -> model, fitted inside CV",
            "baseline (mean) vs linear vs regularised -> CV MAE/RMSE",
            "residual report by segment -> limitations",
            "held-out test once -> final number",
            "served prediction with a feature-version stamp",
        ],
        "worked_example": (
            "Twelve houses with size, age and price; nine train, three test. The mean "
            "baseline has MAE 21.28 and RMSE 21.66. A one-feature regression on size fits "
            "price = 0.0515 * size - 1.42 and cuts MAE to 3.06 (85.6% better), but its residuals "
            "are -4.1, +1.3 and -3.8: it still misses by lakhs on individual houses, and the "
            "residuals are not random-looking. Adding a column that is 2% of the price makes "
            "MAE exactly 0.00 - the model has not improved, it has been told the answer."
        ),
        "skeleton": """import math

HOUSES = [...]  # (size_sqft, age_years, price_lakh)
TRAIN, TEST = HOUSES[:9], HOUSES[9:]


def fit(xs, ys):
    # TODO: least-squares slope and intercept
    ...


def predict(model, xs):
    ...


def mae(actual, predicted):
    ...


def rmse(actual, predicted):
    ...


# TODO: baseline, one-feature model, residuals, leaky feature
""",
        "implementation": """import math


# (size_sqft, age_years, price_lakh) - the last three rows are held out.
HOUSES = [
    (620, 18, 29.0),
    (750, 12, 37.0),
    (810, 9, 44.0),
    (900, 15, 41.5),
    (980, 6, 53.0),
    (1050, 8, 49.0),
    (1120, 5, 60.0),
    (1200, 10, 56.0),
    (1280, 4, 66.0),
    (1350, 7, 64.0),
    (1420, 3, 73.0),
    (1500, 6, 72.0),
]
TRAIN, TEST = HOUSES[:9], HOUSES[9:]


def fit(xs, ys):
    n = len(xs)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    denominator = sum((x - mean_x) ** 2 for x in xs)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / denominator
    return slope, mean_y - slope * mean_x


def predict(model, xs):
    slope, intercept = model
    return [slope * x + intercept for x in xs]


def mae(actual, predicted):
    return sum(abs(a - p) for a, p in zip(actual, predicted)) / len(actual)


def rmse(actual, predicted):
    return math.sqrt(sum((a - p) ** 2 for a, p in zip(actual, predicted)) / len(actual))


train_prices = [row[2] for row in TRAIN]
test_prices = [row[2] for row in TEST]
baseline = sum(train_prices) / len(train_prices)
baseline_predictions = [baseline] * len(TEST)
print(f"train n={len(TRAIN)} test n={len(TEST)} baseline(train mean)={baseline:.2f}")
print(f"baseline: MAE={mae(test_prices, baseline_predictions):.2f} RMSE={rmse(test_prices, baseline_predictions):.2f}")

model = fit([row[0] for row in TRAIN], train_prices)
predictions = predict(model, [row[0] for row in TEST])
print(f"size-only: price = {model[0]:.4f} * size {model[1]:+.2f}")
print(f"size-only: MAE={mae(test_prices, predictions):.2f} RMSE={rmse(test_prices, predictions):.2f}")
print(f"MAE improvement over baseline: {100 * (1 - mae(test_prices, predictions) / mae(test_prices, baseline_predictions)):.1f}%")

for (size, age, price), predicted in zip(TEST, predictions):
    print(f"size={size} age={age} actual={price:.1f} predicted={predicted:.1f} residual={price - predicted:+.1f}")

# A column computed from the target: it only exists after the sale.
leaky_train = [row[2] * 0.02 for row in TRAIN]
leaky_test = [row[2] * 0.02 for row in TEST]
leaky_model = fit(leaky_train, train_prices)
leaky_predictions = predict(leaky_model, leaky_test)
print(f"leaky feature (2% of price): MAE={mae(test_prices, leaky_predictions):.2f} RMSE={rmse(test_prices, leaky_predictions):.2f}")
print("a perfect score from a feature you will not have at prediction time is a bug, not a win")""",
        "line_notes": [
            "TRAIN and TEST are fixed slices here for reproducibility; a real project splits by time or with a seeded random split.",
            "fit is the closed-form least squares for one feature - no library needed, and the denominator guards the maths.",
            "predict applies the same slope and intercept to new sizes; nothing from the test set participates in fitting.",
            "MAE is in the target's units (lakh) and treats every error equally; RMSE squares first, so one bad house dominates it.",
            "The mean baseline is the number to beat: a model that does not beat it has learned nothing.",
            "The residual line keeps the sign: positive means underpriced by the model, negative overpriced - the pattern matters more than the average.",
            "The leaky feature is computed from price, so the fit is perfect and the evaluation meaningless; this is why feature provenance is part of review.",
        ],
        "expected_output": """train n=9 test n=3 baseline(train mean)=48.39
baseline: MAE=21.28 RMSE=21.66
size-only: price = 0.0515 * size -1.42
size-only: MAE=3.06 RMSE=3.29
MAE improvement over baseline: 85.6%
size=1350 age=7 actual=64.0 predicted=68.1 residual=-4.1
size=1420 age=3 actual=73.0 predicted=71.7 residual=+1.3
size=1500 age=6 actual=72.0 predicted=75.8 residual=-3.8
leaky feature (2% of price): MAE=0.00 RMSE=0.00
a perfect score from a feature you will not have at prediction time is a bug, not a win""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Cross-validation reports R-squared 0.99, but users see wild predictions on new "
            "listings. Audit the pipeline in this order. One: feature provenance - does any "
            "column exist only after the sale (commission, final price per square foot, sale "
            "date)? Drop each suspicious column and watch the score collapse to something "
            "honest. Two: split discipline - was imputation, encoding or scaling fitted before "
            "the split? Move it inside the pipeline. Three: duplicates - the same address sold "
            "twice can land in train and test. Four: distribution - the test set may contain "
            "sizes outside the training range, where a linear model extrapolates badly; inspect "
            "the residual plot against size. Five: metric - R-squared can hide a large absolute "
            "error when the target varies widely. Fix the first true cause, then re-run the "
            "baseline to see how much of the 'win' was real."
        ),
        "followups": [
            {
                "q": "Why start with a baseline?",
                "a": "Because a model is only useful relative to the cheapest alternative. The mean predictor costs nothing and gives the MAE/RMSE any model must beat; a one-feature model shows whether the signal is roughly linear before you add complexity. In the demo the baseline MAE is 21.28 and size alone reaches 3.06 - a huge gain - which also sets the bar for any fancier model. Without a baseline, an R-squared of 0.6 sounds good until you learn the mean already gets 0.55.",
            },
            {
                "q": "R-squared or MAE/RMSE?",
                "a": "All three, for different audiences. R-squared is scale-free and answers 'how much variance is explained', which is useful to compare against a baseline but hides the absolute error. MAE is in the target's units and tells a user how far off a typical prediction is. RMSE squares the errors, so it punishes the large misses that actually hurt. For a house price, report MAE and RMSE in lakh and keep R-squared as a secondary summary; never report only R-squared.",
            },
            {
                "q": "What is target leakage, with an example?",
                "a": "A feature that is derived from or only available after the target. Agent commission as a percentage of the sale price, final price per square foot, or a post-sale tax assessment all encode the answer. The model looks brilliant offline and has nothing to use at prediction time. Prevent it by asking of every column 'would I know this before the house is sold?' and by checking that removing one feature does not destroy the score. The demo's 2%-of-price column is the minimal example: MAE exactly 0.00.",
            },
            {
                "q": "How do you handle missing values and categorical features without leakage?",
                "a": "Inside the cross-validation pipeline: impute with a statistic learned on the fold (median, most frequent), add an indicator for 'was missing', and encode categories on the fold (one-hot with a handle-unknown policy, or target encoding fitted with out-of-fold statistics). Doing any of it before the split lets the test distribution shape the training preprocessing. Also decide what missing means - unknown is not zero - and keep the policy in one place so serving uses exactly the same transform.",
            },
            {
                "q": "Why inspect residuals instead of only the score?",
                "a": "Because a single aggregate hides where the model is wrong. Plot residuals against each feature and segment: a curve says the relationship is nonlinear, a fan says variance is not constant, a few huge residuals are outliers or data errors, and a whole segment with positive residuals says the model systematically underprices it. That is what turns a number into a limitation you can state honestly - and often into the next feature to engineer.",
            },
        ],
        "spoken_answer": (
            "I treat a price model as a regression discipline problem. First I define the "
            "target and explore it, then I split before any preprocessing and build a pipeline "
            "so imputation, encoding and scaling happen inside cross-validation. I always run a "
            "mean baseline and a one-feature model before anything fancy - in the demo size "
            "alone cuts MAE from 21.28 to 3.06, but the residuals are still several lakh on "
            "individual houses. I report MAE and RMSE in the target's units, inspect residuals "
            "by segment, and audit every feature for leakage: a column derived from price gives "
            "a perfect score and zero production value. At the end I keep a held-out set for one "
            "honest number and I write down the limitations rather than pretending the model "
            "generalises everywhere."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py builds a weighted sum of six components, divides by the total weight, multiplies by a role-relevance gate and caps at 40 on blockers. How is that a regression model?",
                "a": "It is a hand-set linear model: six features with explicit weights (skills 30%, education 15%, experience 15%, projects 20%, location 10%, opportunity 10%), then a multiplicative adjustment and a hard cap. The weights are the coefficients, the components are the features, and band_for turns the output into a decision at 85 and 70. Unlike a learned regression it is transparent and auditable, which is exactly why a hiring system uses it; an interviewer will still ask why the weights are not learned from outcomes and how you would validate them.",
            },
            {
                "q": "tests/test_scoring.py asserts a strong GenAI match scores at least 85 in the high band and a senior role at most 40. What are the price-model equivalents?",
                "a": "Contract tests around the decision boundary: a well-priced mid-size house must land near the baseline, an obviously mispriced outlier must produce a large residual, and the metric functions must agree with hand-computed MAE and RMSE on a fixture of three rows. Also pin the feature list and the model version in the output, as test_scoring_regressions.py pins SCORE_VERSION and the named sub-scores. These tests do not prove predictive quality; they prove the pipeline still computes what you think it computes.",
            },
            {
                "q": "app/domain/requirements.py models each field with a status of disclosed, not_disclosed or ambiguous instead of a guessed value. Why does that matter for a price dataset?",
                "a": "Because 'unknown' is information, and replacing it with zero or with the mean without a flag destroys it. The repository refuses to invent a CGPA or an experience requirement that the listing never stated; a price pipeline should similarly keep missing values visible - impute inside the fold and keep a missing-indicator column - instead of silently filling them before the split. The same Field(default_factory=...) pattern also avoids the shared-mutable-default bug, which is a reminder that data structures carry semantics.",
            },
            {
                "q": "app/domain/scoring.py band_for uses explicit 85 and 70 thresholds rather than a smooth score. Why are explicit thresholds better for a decision?",
                "a": "Because a decision needs a named boundary, not a continuous number. The bands make the action (auto-submit, approval, reject) reviewable and testable, and the config can change them without touching the model. For house prices the analogue is a pricing policy: a prediction is used for an offer only within a confidence band, and outside it a human valuer takes over. The trade-off is the cliff at the boundary - a score of 84.9 and 85.1 get different actions - which is why the score's uncertainty should be considered near the cut.",
            },
            {
                "q": "tests/test_scoring_regressions.py was written after an audit found bugs. Why version a model's output?",
                "a": "So a result can be reproduced and a regression can be attributed. The repo stamps SCORE_VERSION into as_dict, and the test asserts it is current; when the weights or rules change, old and new decisions remain distinguishable. A price model should stamp the feature set and model version with every prediction for the same reasons: a jump in error can then be traced to a change instead of argued about. It also makes rollback safe - you can compare the two versions on the same held-out period.",
            },
        ],
        "exercise": (
            "Run the code. Add bedrooms as a second feature by extending fit to two variables "
            "(or normalise the features and use a tiny gradient step) and see whether test MAE "
            "improves or the model overfits. Then delete one training row and watch the "
            "coefficients move. Finally replace the leaky column with a legitimate one - age - "
            "and compare its effect with the leak."
        ),
        "common_errors": [
            "Reporting R-squared alone",
            "Fitting imputation or encoding before the split",
            "Including a target-derived feature",
            "No baseline to compare against",
            "Random split on data with time structure",
            "Comparing MAE across different target scalings",
            "Extrapolating a tree model outside the training range",
            "Treating a missing value as zero",
        ],
        "modifications": [
            "Use a log target and back-transform; compare MAE in lakh.",
            "Add a missing-indicator column and a deliberately missing value.",
            "Replace the closed-form fit with gradient descent and check convergence.",
            "Split by age (older houses to test) and compare with the random slice.",
            "Add an outlier and show how much RMSE moves while MAE barely does.",
        ],
        "challenge": (
            "Write the model card for this price predictor: target definition, features and "
            "their availability at prediction time, split strategy, baseline and model metrics "
            "with confidence intervals, residual analysis by segment, known failure modes, and "
            "the one decision this model is allowed to support."
        ),
        "interview": [
            {"q": "Walk me through your house price project.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why not just report R-squared?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "What is target leakage, and how did you check for it?", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "How would you handle a categorical location with 200 values?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-sentiment-app": {
        "depth": "full",
        "intro": (
            "In one sentence: a sentiment application is a classifier plus an interface that "
            "tells the truth about uncertainty - calibrated confidence, a visible fallback for "
            "mixed or sarcastic reviews, and the evidence that drove the label. This lesson "
            "builds a small scorer, measures why confidence is not calibration, and drills the "
            "design questions an interviewer will ask."
        ),
        "what": (
            "A deployed text classifier for positive, negative and neutral or mixed sentiment, "
            "with a user-facing view that shows the label, a confidence, the text that produced "
            "it, and a fallback - flag for review, show two likely classes, or ask a clarifying "
            "question - when the evidence is weak."
        ),
        "why": (
            "Reviews are sarcastic, mixed and imbalanced, and a single label often hides the "
            "truth. A model without an interface and uncertainty handling is a notebook, not a "
            "product; a softmax without calibration is a number, not a probability. The project "
            "is the place to show that you can distinguish a model score from a measured "
            "probability, and that you designed the UX for being wrong."
        ),
        "where": [
            "Product review triage",
            "Customer feedback dashboards",
            "Support-ticket priority and tone",
            "Social media monitoring",
            "Any text classifier with a human in the loop",
        ],
        "how": [
            "Define the label set and what to do with mixed reviews; consider multi-label or aspect-level.",
            "Train a baseline, then calibrate on a validation set (reliability curve, temperature scaling or isotonic).",
            "Evaluate per class with precision, recall and confusion, not just accuracy.",
            "Set a confidence threshold for the fallback from the cost of a wrong automation.",
            "Show the evidence: the words or span that drove the prediction, and the two top labels when the margin is small.",
            "Collect user feedback with the model version and timestamp; review it before retraining.",
            "Monitor the input distribution - sarcasm and new slang are drift.",
        ],
        "tradeoffs": [
            "One label vs multi-label: one is simple to show, multi-label is honest for mixed reviews but harder to evaluate.",
            "Confidence display vs false precision: a raw score looks scientific; a calibrated probability is defensible but can be humbling.",
            "Auto-route vs human review: automation saves time, review protects quality; the threshold encodes the costs.",
            "Fast model vs strong model: latency is part of the product, especially in a UI.",
            "Feedback as data vs feedback as noise: it finds failures but is biased and needs review.",
            "Three classes vs an explicit 'mixed/unknown': forcing every review into positive or negative hides the hard cases.",
        ],
        "architecture": [
            "review text -> cleaning -> vectoriser/model -> raw score",
            "calibration layer fitted on validation -> probability",
            "policy: threshold -> auto label, or fallback (two labels, human queue)",
            "UI: label, calibrated confidence, evidence span, feedback buttons",
            "storage: prediction + model version + feedback",
            "monitoring: distribution drift, calibration by bin, error samples",
        ],
        "worked_example": (
            "Eight reviews through a lexicon scorer with negation and intensifiers. 'Great, "
            "another crash' nets +0.5 and is flagged low-confidence - the sarcasm is caught by "
            "luck, not understanding. 'The plot was good but the ending was awful' is predicted "
            "negative at 0.33 although the truth is mixed. The calibration table is the point: "
            "reviews in the 0.0-0.4 confidence bin have mean confidence 0.28 but 0% accuracy, "
            "while the 0.4-0.6 bin has mean 0.48 and 75% accuracy. The score is not a "
            "probability, and the UI must not present it as one."
        ),
        "skeleton": """LEXICON = {...}
NEGATORS = {...}
INTENSIFIERS = {...}
REVIEWS = [...]  # (text, true label)


def score(text):
    # TODO: sum lexicon values, flip after a negator, multiply after an intensifier
    ...


def classify(text):
    # TODO: label + confidence, or a mixed/low fallback
    ...


# TODO: print each review, then a calibration table by confidence bin
""",
        "implementation": """LEXICON = {
    "love": 2.0, "great": 2.0, "good": 1.0, "amazing": 2.0, "perfect": 2.0,
    "works": 1.0, "okay": 0.5, "slow": -1.0, "bad": -1.0, "awful": -2.0,
    "hate": -2.0, "broken": -2.0, "terrible": -2.0, "waste": -2.0, "crash": -1.5,
}
NEGATORS = {"not", "never", "no"}
INTENSIFIERS = {"very": 1.5, "really": 1.5, "slightly": 0.5}

REVIEWS = [
    ("the app is great and fast", "positive"),
    ("not good at all", "negative"),
    ("very slow and broken", "negative"),
    ("great, another crash", "negative"),
    ("the plot was good but the ending was awful", "mixed"),
    ("works okay", "neutral"),
    ("absolutely love the new update", "positive"),
    ("terrible support, never again", "negative"),
]


def score(text):
    tokens = [token.strip(".,!?") for token in text.lower().split()]
    total = 0.0
    for index, token in enumerate(tokens):
        value = LEXICON.get(token, 0.0)
        if not value:
            continue
        if index and tokens[index - 1] in NEGATORS:
            value = -0.8 * value
        elif index and tokens[index - 1] in INTENSIFIERS:
            value *= INTENSIFIERS[tokens[index - 1]]
        total += value
    return total


def classify(text):
    value = score(text)
    if abs(value) < 1.0:
        return "mixed/low", 0.25
    label = "positive" if value > 0 else "negative"
    confidence = abs(value) / (abs(value) + 2.0)
    return label, round(confidence, 2)


rows = []
for text, truth in REVIEWS:
    label, confidence = classify(text)
    rows.append((truth, label, confidence))
    flag = " FLAG" if confidence < 0.5 else ""
    print(f"true={truth:<8} predicted={label:<9} confidence={confidence:.2f}{flag}  {text}")

high = [row for row in rows if row[2] >= 0.5]
low = [row for row in rows if row[2] < 0.5]
print("high-confidence accuracy:", round(sum(t == p for t, p, _ in high) / len(high), 2), "n:", len(high))
print("low-confidence accuracy:", round(sum(t == p for t, p, _ in low) / len(low), 2), "n:", len(low))
for low_edge, high_edge in ((0.0, 0.4), (0.4, 0.6), (0.6, 1.0)):
    group = [row for row in rows if low_edge <= row[2] < high_edge]
    if not group:
        continue
    accuracy = sum(t == p for t, p, _ in group) / len(group)
    mean_confidence = sum(c for _, _, c in group) / len(group)
    print(
        f"bin {low_edge:.1f}-{high_edge:.1f}: n={len(group)} "
        f"mean_confidence={mean_confidence:.2f} accuracy={accuracy:.2f}"
    )
print("confidence is a model score, not a measured probability - calibrate it before showing it")""",
        "line_notes": [
            "Punctuation is stripped before lookup so 'great,' and 'great' are the same token.",
            "A negator flips the sign and softens by 0.8: 'not good' is negative but weaker than 'bad'.",
            "An intensifier multiplies the next token's value; 'very slow' is worse than 'slow'.",
            "The lexicon is a hand-set model: inspectable, and blind to sarcasm and context.",
            "The confidence formula is a heuristic, not a probability - the calibration table is what proves it.",
            "The fallback triggers below 0.5, which is a policy choice about how often to bother a human.",
            "The bin table compares mean confidence with observed accuracy; a gap in a bin is miscalibration.",
        ],
        "expected_output": """true=positive predicted=positive  confidence=0.50  the app is great and fast
true=negative predicted=mixed/low confidence=0.25 FLAG  not good at all
true=negative predicted=negative  confidence=0.64  very slow and broken
true=negative predicted=mixed/low confidence=0.25 FLAG  great, another crash
true=mixed    predicted=negative  confidence=0.33 FLAG  the plot was good but the ending was awful
true=neutral  predicted=positive  confidence=0.43 FLAG  works okay
true=positive predicted=positive  confidence=0.50  absolutely love the new update
true=negative predicted=negative  confidence=0.50  terrible support, never again
high-confidence accuracy: 1.0 n: 4
low-confidence accuracy: 0.0 n: 4
bin 0.0-0.4: n=3 mean_confidence=0.28 accuracy=0.00
bin 0.4-0.6: n=4 mean_confidence=0.48 accuracy=0.75
bin 0.6-1.0: n=1 mean_confidence=0.64 accuracy=1.00
confidence is a model score, not a measured probability - calibrate it before showing it""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users say the confidence number is meaningless, and they are right. The model "
            "returns a softmax - or, here, a formula - that was never checked against outcomes. "
            "Diagnose by binning predictions by confidence and comparing mean confidence with "
            "observed accuracy: the 0.0-0.4 bin claims 0.28 and delivers 0.00, so it is "
            "overconfident exactly where it should be quiet. Then fix in order: clean the labels "
            "(mixed reviews forced into one class are label noise), calibrate on a validation set "
            "(temperature scaling or isotonic), and change the UI to show a band or two labels "
            "instead of two decimals. Finally add the sarcasm samples to the error set - a "
            "confidence fix cannot repair a model that does not understand 'great, another "
            "crash'."
        ),
        "followups": [
            {
                "q": "Why calibrate confidence?",
                "a": "Because a model score is not a probability. A classifier can be accurate on average and still say 0.9 when it is right 60% of the time; users and downstream policies act on the number, so it must mean what it says. Calibrate on a validation set with a reliability curve, using temperature scaling for a single parameter or isotonic regression for a flexible monotone map, and re-check the curve after any retraining. In the demo the 0.0-0.4 bin has mean confidence 0.28 and 0% accuracy - uncalibrated by construction.",
            },
            {
                "q": "How do you handle mixed and sarcastic reviews?",
                "a": "Do not force them into one class. Options in order of cost: an explicit mixed or unknown label with a fallback, multi-label or aspect-based output (plot positive, ending negative), evidence spans so the user sees both sides, and a human queue for the low-confidence ones. Sarcasm needs context a bag of words does not have - collect hard examples, consider a transformer, and above all evaluate per group instead of averaging them away. Showing two likely classes when the margin is small is a UX fix that buys honesty immediately.",
            },
            {
                "q": "Why show the evidence that drove the prediction?",
                "a": "Because it makes the prediction checkable and the failure fixable. A highlighted span lets a user see that 'not good' was read as negative or that 'great' alone drove a wrong positive, and it gives your error analysis a concrete object. It also builds trust: an answer with its reason is easier to accept or reject than an opaque label. For a model with attention, the same idea is an attribution view - but keep it honest about being an approximation.",
            },
            {
                "q": "What should the UI do for a low-confidence prediction?",
                "a": "Not show a confident label. Show the two most likely classes with their probabilities, mark the result as uncertain, and offer an action: ask for clarification, request human review, or let the user pick. In a feedback dashboard, route it to a queue instead of colouring a chart. The threshold comes from the cost of a wrong automation versus the cost of review, and it should be visible in the product spec, not hidden in the model.",
            },
            {
                "q": "How do you collect feedback without poisoning the model?",
                "a": "Store it with the prediction, model version, timestamp and user, keep it immutable, and review it before it becomes training data - users disagree, click by accident, and are biased toward the cases they noticed. Split it into a labelled evaluation set and a candidate training set, check for duplicates and label noise, and never feed it back automatically into the same model that served it. Also keep a random sample of unaided behaviour so the feedback distribution does not drift the model toward complaint-prone inputs.",
            },
        ],
        "spoken_answer": (
            "A sentiment app is a classifier plus an honest interface. I define the label set, "
            "allow an explicit mixed or unknown outcome, and train a baseline. Then I calibrate "
            "on validation and check the reliability curve, because a softmax is not a "
            "probability - in my demo the lowest-confidence bin claims 0.28 and is 0% accurate. "
            "The UI shows the label, the calibrated confidence, the evidence span and a fallback: "
            "two likely classes or a human queue when the margin is small. I collect feedback "
            "with the model version, review it before retraining, and monitor drift because "
            "sarcasm and slang move. The design principle is that being wrong is expected, so "
            "the product must make the uncertainty visible instead of hiding it behind two "
            "decimals."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py can run with provider 'none', in which case the UI shows a self-check checklist and no score. Why is that the right behaviour for a sentiment app?",
                "a": "Because a missing judge is better than a fake one. The judge module documents that 'none' means never judge; the interface degrades to a checklist instead of inventing a score. A sentiment app should do the same when it cannot produce a calibrated prediction: show the evidence and an 'uncertain' state, not a confident label. Abstaining is a feature, and it must be designed into the response shape - nullable score, explicit reason - rather than bolted on.",
            },
            {
                "q": "app/coach/evaluation.py says the rubric is deterministic first and the LLM contribution is bounded, with the final score recomputed from five weighted dimensions. Why that order?",
                "a": "For reproducibility and resistance to flattery. The deterministic rubric anchors the judgement; the LLM may refine wording or nudge a dimension, but it cannot rescue an answer the rubric found thin, and the score is always recomputed from technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15 and structure 0.10. A sentiment system should copy that: deterministic rules and calibration first, a model second, and never let the model override a hard fact. It also tells you exactly where a disagreement came from when you debug.",
            },
            {
                "q": "app/coach/judge.py normalise_judgement maps the model's JSON into covered, factual_errors, missing and a follow-up, capped at eight items. What does that teach about parsing model output?",
                "a": "Never trust the shape. It accepts either legacy lists or a points array, coerces strings, caps sizes, and drops empty entries; bad output becomes an empty dict instead of a crash. The same defensive parsing is needed if a sentiment app uses an LLM: validate the label against the allowed set, clamp the confidence to 0-1, keep the evidence strings bounded, and have a fallback when the response is malformed. A schema is part of the model interface, not an afterthought.",
            },
            {
                "q": "app/materials/truthfulness.py returns a status of pass, warn or fail rather than a single score. How could a sentiment UI use that idea?",
                "a": "By separating 'this is wrong' from 'this needs a human look'. The truthfulness guard fails on an invented year of experience or an unknown email, but only warns on an unverifiable percentage or a missing phone. Sentiment can mirror it: fail when the label is impossible given the evidence, warn when the confidence is low or the review is mixed, pass otherwise - and show the status, not just a number. Three states are easier to act on than a continuous score nobody calibrated.",
            },
            {
                "q": "app/coach/evaluation.py uses marker lists (definition markers, example markers, limitation markers) as features. Why are such heuristics brittle for sentiment?",
                "a": "Because they measure surface form, not meaning. 'For example' signals an example in an interview answer, but 'great, another crash' contains a positive word and expresses the opposite; marker lists have no notion of irony or scope. They are still useful as a fast, explainable baseline - just like a lexicon - but the error analysis should show exactly which cases they miss, and the fallback should catch them. The lesson is to keep heuristics for what they are and to measure where they fail instead of assuming they generalise.",
            },
        ],
        "exercise": (
            "Run the code. Add a review with two negations ('not bad at all') and explain the "
            "score. Move the flag threshold to 0.35 and count how many reviews now reach a human. "
            "Finally add one sarcastic review that the lexicon scores confidently positive and "
            "write down what information a model would need to get it right."
        ),
        "common_errors": [
            "Showing softmax as if it were a calibrated probability",
            "Forcing every review into positive or negative",
            "Evaluating with accuracy on an imbalanced set",
            "Ignoring sarcasm and mixed reviews in the error analysis",
            "Collecting feedback and retraining on it unreviewed",
            "No fallback path for low confidence",
            "Changing preprocessing between training and serving",
        ],
        "modifications": [
            "Add bigram negation ('not very good') and compare with the unigram version.",
            "Replace the lexicon with a tiny naive Bayes model and compare the calibration bins.",
            "Implement temperature scaling on a validation list and redraw the bin table.",
            "Show two labels when the top two scores are within 0.5.",
            "Add a per-aspect output (plot vs ending) for the mixed review.",
        ],
        "challenge": (
            "Design the full response contract for the sentiment endpoint - label, calibrated "
            "probability, evidence spans, fallback reason, model version - plus the evaluation "
            "report that would let someone decide whether the fallback threshold should move."
        ),
        "interview": [
            {"q": "How would you detect sarcasm failures?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is softmax confidence not a probability?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you design the UI for an uncertain classifier?", "company": "Freshworks", "evidence": "COMMON PATTERN"},
            {"q": "How do you use user feedback without poisoning the model?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-ai-coding-assistant": {
        "depth": "full",
        "intro": (
            "In one sentence: an AI coding assistant is a tool-using agent whose value is "
            "decided by safety and verification - restricted file access, execution that is not "
            "on the host, tests as the evidence, and a diff a human can review. This lesson "
            "implements a patch reviewer, shows why a static scanner is not a sandbox, and "
            "drills the design against this repository's own code runner."
        ),
        "what": (
            "An agent that reads a repository, plans a change, edits files and runs tests in a "
            "sandbox, then shows the diff and the test result. The model proposes; the harness "
            "constrains, executes and verifies. The deliverable is a reviewable patch, not a "
            "chat message."
        ),
        "why": (
            "A model can write plausible code that is wrong, and it can be persuaded to do "
            "dangerous things with the tools it is given. Running untrusted code on the host, "
            "letting it read any file, or trusting 'the tests pass' without showing the command "
            "and the exit code are the three failures that matter. The engineering is in the "
            "sandbox, the allowlist and the verification loop."
        ),
        "where": [
            "Pair programming and code review",
            "Automated bug fixes and migrations",
            "Test generation and coverage gaps",
            "Repo Q&A and onboarding",
            "CI assistants that must run in isolation",
        ],
        "how": [
            "Read the repo through an allowlisted tool; never hand the model raw filesystem access.",
            "Plan first: restate the task, locate the files, propose the smallest change.",
            "Edit through a patch format so the change is reviewable and reversible.",
            "Run tests in an isolated process or container: separate working directory, minimal environment, network off, timeout.",
            "Scan the code before running it and treat the scan as defence in depth, not as the sandbox.",
            "Require a failing test before the fix and a passing test after it; show the command and the exit code.",
            "Show the diff for human approval before applying or pushing.",
            "Log the task, plan, diff, commands and results for audit and evaluation.",
        ],
        "tradeoffs": [
            "Autonomy vs review: the more the agent does alone, the more the human review costs when it is wrong.",
            "Speed vs isolation: a container is slower to start than a subprocess but is the only real boundary for untrusted code.",
            "Big context vs focus: reading the whole repo helps planning and dilutes attention and budget.",
            "Static scan vs sandbox: the scan catches obvious mistakes cheaply; only the sandbox bounds what the code can do.",
            "Generating tests vs trusting existing ones: generated tests can encode the same misunderstanding as the code.",
            "Small diffs vs complete fixes: small diffs are reviewable but may leave the task half done.",
        ],
        "architecture": [
            "task -> planner -> file search (allowlisted) -> patch proposal",
            "static scan -> sandbox execution (temp dir, isolated interpreter, timeout, env allowlist, no network)",
            "test runner -> exit code + output -> verdict",
            "diff + evidence -> human approval -> apply",
            "audit log: task, plan, patch, commands, results, approvals",
        ],
        "worked_example": (
            "Three candidate patches for app/report.py. The first adds 'import os' and an "
            "os.system call: the scanner blocks it on two added lines before anything runs. The "
            "second changes a division to guard an empty list but touches no test file: the "
            "verdict is 'needs a test before review'. The third makes the same change and adds "
            "tests/test_report.py: 'ready for human review'. The verdicts are gates, not proofs "
            "- the scanner is regex-based and the test detection is a filename heuristic, which "
            "is exactly why the human sees the diff."
        ),
        "skeleton": r"""import re

BANNED = [...]  # (pattern, message)
PATCHES = {...}  # name -> unified diff lines


def added_lines(patch):
    # TODO: only '+' lines, skip '+++' headers
    ...


def touched_files(patch):
    # TODO: read '--- ' paths, deduplicate
    ...


def review(patch):
    # TODO: scan added lines, decide blocked / needs a test / ready
    ...
""",
        "implementation": r"""import re

BANNED = [
    (r"\bimport\s+(?:os|subprocess|socket|shutil)\b", "system import"),
    (r"\b(?:eval|exec)\s*\(", "dynamic execution"),
    (r"\bopen\s*\(", "file access"),
    (r"\bos\.(?:system|popen)\b", "shell call"),
]

PATCHES = {
    "dangerous": [
        "--- app/report.py",
        "+++ app/report.py",
        "@@ -1,2 +1,4 @@",
        "+import os",
        "+def write(text):",
        "+    os.system('echo ' + text)",
    ],
    "untested": [
        "--- app/report.py",
        "+++ app/report.py",
        "@@ -10,2 +10,2 @@",
        "-    return total / len(rows)",
        "+    return total / max(1, len(rows))",
    ],
    "tested": [
        "--- app/report.py",
        "+++ app/report.py",
        "@@ -10,2 +10,2 @@",
        "-    return total / len(rows)",
        "+    return total / max(1, len(rows))",
        "--- tests/test_report.py",
        "+++ tests/test_report.py",
        "@@ -1,1 +1,2 @@",
        "+def test_empty_rows():",
        "+    assert report([]) == 0",
    ],
}


def added_lines(patch):
    return [
        (number, line[1:])
        for number, line in enumerate(patch, 1)
        if line.startswith("+") and not line.startswith("+++")
    ]


def touched_files(patch):
    return list(dict.fromkeys(line[4:].strip() for line in patch if line.startswith("--- ")))


def review(patch):
    findings = []
    for line_number, line in added_lines(patch):
        for pattern, message in BANNED:
            if re.search(pattern, line):
                findings.append((line_number, message))
    files = touched_files(patch)
    if findings:
        verdict = "blocked"
    elif files and not any("test" in name for name in files):
        verdict = "needs a test before review"
    else:
        verdict = "ready for human review"
    return files, findings, verdict


for name, patch in PATCHES.items():
    files, findings, verdict = review(patch)
    print(f"{name}: {verdict}")
    print("  files:", files)
    for line_number, message in findings:
        print(f"  line {line_number}: {message}")""",
        "line_notes": [
            "Only added lines are scanned: a removed dangerous line is not a new risk, and context lines were already there.",
            "'+++' headers are excluded from added_lines, otherwise the file path itself would be scanned as code.",
            "The patterns are a cheap first gate: imports, dynamic execution, file access, shell calls.",
            "touched_files deduplicates while preserving order, so a patch that edits one file twice is counted once.",
            "The verdict is ordered: any finding blocks, then a missing test file blocks review, then it is ready for a human.",
            "'test' in the filename is a heuristic - a real system should also require the tests to run and pass.",
            "Nothing here executes the patch; the scanner decides what may enter the sandbox, never what is safe.",
        ],
        "expected_output": """dangerous: blocked
  files: ['app/report.py']
  line 4: system import
  line 6: shell call
untested: needs a test before review
  files: ['app/report.py']
tested: ready for human review
  files: ['app/report.py', 'tests/test_report.py']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The assistant says 'all tests pass' and the deployed app is broken. The first "
            "question is not why the code is wrong but what evidence the claim rests on: which "
            "command, which exit code, which test count, on which commit? Common causes: the "
            "tests ran on the host against an old working tree, the new test file was never "
            "discovered, a cached result was reused, or the agent ran only the tests it wrote - "
            "which encode its own misunderstanding. Reproduce in a clean sandbox: apply the "
            "diff, run the full suite with discovery, print the exit code and the number of "
            "tests, and compare with the base commit. Then note the deeper limit: a static "
            "scanner and a passing suite are evidence, not proof. The runner in "
            "app/coach/coding.py says it plainly - best-effort, not a sandbox."
        ),
        "followups": [
            {
                "q": "Why does the assistant need a sandbox at all?",
                "a": "Because it executes code that a model wrote from untrusted input - a repo, an issue, a user prompt - and the model can be wrong or manipulated. The host has your files, your credentials and your network. A sandbox bounds the blast radius: a separate process or container, a temporary working directory, a minimal environment, no network, a timeout and a memory cap. The repo's runner uses a subprocess with -I, a temp dir and a timeout, and its docstring is honest that this is best-effort isolation, not a hardened sandbox. For real untrusted code, use a container or VM.",
            },
            {
                "q": "Why are tests the verification instead of the model's explanation?",
                "a": "Because tests are executable evidence and explanations are not. A model can describe a fix convincingly while the code still fails; a test either exits zero or it does not. The strongest loop is: reproduce with a failing test, make the smallest change, see the test pass, run the full suite for regressions. The model's explanation is still useful for the plan and the review, but it never substitutes for the exit code.",
            },
            {
                "q": "Why show a diff before applying?",
                "a": "Because review is cheaper than recovery. A diff shows exactly what changed, in a format that can be reverted, and it forces the agent to keep the change small. It also exposes the failure mode where the agent edits unrelated files or rewrites a whole module to fix one line. Applying without review trades a minute of human attention for a much larger debugging cost later.",
            },
            {
                "q": "How do you restrict what the assistant can access?",
                "a": "By giving it tools, not a filesystem: an allowlisted root, read access to source, write access only through reviewable patches, no access to secrets or environment files, no network unless explicitly needed. Canonicalise paths and check the resolved path is inside the root - '..' and symlinks are the classic escapes. The model should never receive a raw shell on the host; every capability is a named tool with a contract and an audit entry.",
            },
            {
                "q": "How would you evaluate the assistant itself?",
                "a": "On tasks with known outcomes: does the final patch pass the hidden tests, does it stay small, does it avoid regressions, how many attempts did it take, and did it require human repair? Keep a held-out set of issues that are not in the prompt, score the diff and the test result rather than the prose, and inspect the failures by category - wrong location, wrong fix, over-broad change, unsafe tool use. A demo that looks impressive on one task is not an evaluation.",
            },
        ],
        "spoken_answer": (
            "An AI coding assistant is an agent with tools, so the design is mostly about "
            "containment and evidence. It reads the repo through an allowlisted interface, "
            "plans the smallest change, proposes a patch, and runs the tests in an isolated "
            "process with a temp directory, minimal environment, no network and a timeout. A "
            "static scan blocks obvious dangers before execution, but I treat it as defence in "
            "depth - only the sandbox is a boundary, and even that is best-effort unless it is a "
            "container. The model's claim that tests pass is never the evidence: I want the "
            "command, the exit code and the test count, plus the diff for human review. In my "
            "demo, one patch is blocked, one needs a test, and one is ready - the verdict is a "
            "gate, not a proof."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py scans submissions against BLOCKED_PATTERNS before running them, yet its docstring says the runner is best-effort, not a sandbox. Why both?",
                "a": "Because the two are different layers. The scan rejects obvious dangers - importing os, subprocess, socket, shutil, eval/exec, open, pathlib, Popen - cheaply and with a clear error, but it is regex-based and bypassable (getattr, builtins indirection, string construction). The process isolation - a separate interpreter with -I, a temp working directory, a minimal environment and a timeout - bounds what the code can do even if the scan misses something. Neither layer alone is enough, and calling it a sandbox would be dishonest. Real untrusted code needs a container or VM.",
            },
            {
                "q": "The HARNESS in app/coach/coding.py loads submission.py, calls the entrypoint with each case's args and compares with equal(). Why compare structured values instead of printed output for Python?",
                "a": "Because the exercise contract is a function, not a program. equal handles floats with a tolerance, dictionaries by key set, lists element by element and booleans strictly - so [0, 1] and [0, 1] match regardless of formatting, while True and 1 do not. Comparing stdout would make the result depend on print formatting and on stray debug output. Java is the exception: its cases are stdin/stdout, because the unit of execution is a program. The lesson is to compare at the level the contract is defined.",
            },
            {
                "q": "app/coach/coding.py _run_python runs [sys.executable, '-I', '_harness.py'] with cwd set to a temp dir, a trimmed environment and a 20-second timeout. What does each of those buy?",
                "a": "The temp cwd means relative writes land in a throwaway directory that is deleted in finally; the trimmed environment removes API keys and other inherited secrets; the timeout stops infinite loops; and -I is isolated mode, which ignores PYTHONPATH and user site-packages, skips environment variables and does not prepend an unsafe path - so the submission cannot import from your user environment by accident. It does not stop a determined escape: the process still shares the OS, so this is containment for trusted-ish student code, not a security boundary for hostile code.",
            },
            {
                "q": "The py-two-sum exercise in app/coach/content/coding.py includes the case [[3, 3], 6] and a negative-number case. Why those specifically?",
                "a": "They are the cases that break naive solutions. [3, 3] exposes the bug of reusing the same index - a solution that returns [0, 0] passes [[2, 7, 11, 15], 9] but fails here; negatives catch sign assumptions and off-by-one errors in the complement arithmetic. The starter code returns None, and tests/test_coach_coding.py asserts that the starter does not pass while the reference does, per case. Good test cases are chosen for the failure they can detect, not for how typical they look.",
            },
            {
                "q": "tests/test_coach_coding.py checks reference solutions, the failing starter, per-case reporting and blocked imports. What does that suite not prove?",
                "a": "It does not prove the runner is secure, that the scanner cannot be bypassed, or that an exercise's cases are complete. It proves the harness executes known-good code, rejects known-bad code and reports failures with the case that produced them. That is why app/coach/coding.py keeps an explicit security-model docstring and why an assistant needs a real sandbox for untrusted input. Tests pin behaviour; the threat model is a separate argument.",
            },
        ],
        "exercise": (
            "Run the code. Add a patch that uses 'getattr(__builtins__, \"open\")' and explain why "
            "the scanner misses it, then add a rule and a note that it is still bypassable. "
            "Change the test detection to require a changed test file *and* a new test "
            "function, and discuss what it now misses. Finally write the sandbox command you "
            "would use for real untrusted code and justify each flag."
        ),
        "common_errors": [
            "Running model-generated code on the host",
            "Treating a regex scanner as a sandbox",
            "Claiming tests pass without the command and exit code",
            "Letting the agent write tests that merely mirror its fix",
            "Applying edits without showing a diff",
            "Giving the agent broad filesystem or network access",
            "Trusting the model's explanation of what it changed",
        ],
        "modifications": [
            "Add a rule for 'requests' and 'httpx' imports and explain the false positives it may create.",
            "Parse the diff hunks and apply the patch to a string, then show the before/after.",
            "Require both a source change and a test change for a 'ready' verdict.",
            "Add a timeout/memory note to the sandbox design and why the subprocess alone is insufficient.",
            "Add a rule that flags edits outside an allowlisted directory.",
        ],
        "challenge": (
            "Design and defend the execution boundary for this assistant: what runs in the "
            "sandbox, what the sandbox can read, how network and credentials are removed, how "
            "results are verified, and which failure of the boundary you would test first."
        ),
        "interview": [
            {"q": "How do you make an AI coding agent safe to run?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you know the code it wrote is correct?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a subprocess not a sandbox?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate the assistant?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-meeting-notes": {
        "depth": "full",
        "intro": (
            "In one sentence: a meeting-notes system transcribes with speakers and timestamps, "
            "then structures the result into decisions, actions with owners, and open "
            "questions - and it is judged separately on transcript quality and on summary "
            "faithfulness. This lesson builds the structuring step, shows an unfaithful summary "
            "being generated by a seemingly safe edit, and covers privacy."
        ),
        "what": (
            "Speech to text with speaker segments and timestamps, cleaned domain terms, then an "
            "extraction step that produces a structured summary: decisions, action items with "
            "owners and due dates, and open questions. The output should link each claim back to "
            "a timestamp or quote so a human can verify it."
        ),
        "why": (
            "A summary that is fluent but invents a decision is worse than no summary, because people act on it. Transcript errors (names, numbers, negation) propagate, and summarisation errors (dropping a condition, merging a suggestion into a decision) are invisible unless every claim is checked against the transcript. The engineering is the separation of the two stages and the evaluation of each."
        ),
        "where": [
            "Team stand-ups and project reviews",
            "Lecture and course summaries",
            "Customer calls and support handovers",
            "Interview notes (with consent and access control)",
            "Any recorded internal meeting with actions",
        ],
        "how": [
            "Transcribe with timestamps and speaker labels; keep the raw transcript as the source of truth.",
            "Clean cautiously: normalise whitespace and known domain terms, never remove negation or hedges.",
            "Extract structure with cue phrases and roles, then verify each extracted item against its span.",
            "Represent decisions with their conditions; keep suggestions and decisions apart.",
            "Attach owners from the speaker or an explicit name, and due dates only when stated.",
            "Evaluate the transcript (word error rate, name and number accuracy) separately from the summary (claim-level faithfulness, action recall).",
            "Require a supporting quote for every decision and action; mark unsupported ones.",
            "Handle privacy: consent, retention, redaction, access control, local processing where possible.",
        ],
        "tradeoffs": [
            "Extractive vs abstractive: extraction is faithful by construction but awkward; abstraction reads better and can hallucinate.",
            "Verbose vs terse notes: detail preserves conditions but buries actions; a structured format balances it.",
            "Automatic owners vs human confirmation: automation is fast and wrong on diarization errors; confirmation is slow and correct.",
            "Cloud vs local ASR: cloud is often more accurate and a privacy risk; local is private and slower.",
            "Keep everything vs retention: full transcripts help audit and are a liability.",
            "One summary vs two levels: a short action list plus a detailed section serves both readers.",
        ],
        "architecture": [
            "audio -> ASR + diarization -> transcript segments (speaker, start, end, text)",
            "cleanup: whitespace, domain terms, keep negation and numbers intact",
            "structuring: decisions (with conditions), actions (owner, due), open questions",
            "verification: each item must quote a supporting span; unsupported -> flagged",
            "summary renderer -> notes + evidence links",
            "evaluation: WER on transcripts, claim faithfulness and action recall on summaries",
            "privacy: consent, retention, redaction, access control",
        ],
        "worked_example": (
            "A seven-segment transcript: decisions at 05:00 ('we go with Friday') and 06:00 "
            "('release on Friday only if QA passes'), an action at 04:00 owned by Meera, and an "
            "open question at 07:00. A naive flattener turns the conditional decision into "
            "'release on Friday' - the words are extractive but the claim is now false, because "
            "'only if QA passes' was dropped. The check 'condition lost: True' is the minimal "
            "faithfulness test."
        ),
        "skeleton": """TRANSCRIPT = [...]  # (minute, speaker, text)

ACTION_CUES = (...)
DECISION_CUES = (...)


def extract(transcript):
    # TODO: classify each segment into decision, action (owner) or open question
    ...


# TODO: print the three sections with timestamps
# TODO: show a flattened decision losing its condition
""",
        "implementation": """TRANSCRIPT = [
    (1, "Priya", "Welcome. We need to settle the release date."),
    (2, "Arun", "The migration is done, so I think we can ship on Friday."),
    (3, "Priya", "Let's not decide yet - the QA report is missing."),
    (4, "Meera", "I will finish the QA report by Thursday."),
    (5, "Arun", "If QA passes, we go with Friday."),
    (6, "Priya", "Agreed: release on Friday only if QA passes."),
    (7, "Meera", "Should we notify support?"),
]

ACTION_CUES = ("i will", "i'll", "action:", "will finish", "will send")
DECISION_CUES = ("agreed:", "decided", "we go with", "final:")
NAMES = ("Priya", "Arun", "Meera")


def extract(transcript):
    decisions, actions, questions = [], [], []
    for minute, speaker, text in transcript:
        low = text.lower()
        if "?" in text:
            questions.append((minute, text))
        elif any(cue in low for cue in DECISION_CUES):
            decisions.append((minute, text))
        elif any(cue in low for cue in ACTION_CUES):
            owner = speaker
            for name in NAMES:
                if name.lower() in low and name != speaker:
                    owner = name
            actions.append((minute, owner, text))
    return decisions, actions, questions


decisions, actions, questions = extract(TRANSCRIPT)
print("DECISIONS")
for minute, text in decisions:
    print(f"  [{minute:02d}:00] {text}")
print("ACTIONS")
for minute, owner, text in actions:
    print(f"  [{minute:02d}:00] owner={owner}: {text}")
print("OPEN QUESTIONS")
for minute, text in questions:
    print(f"  [{minute:02d}:00] {text}")

# Extractive is not automatically faithful: dropping a condition changes the claim.
decision = decisions[-1][1]
flattened = decision.split(" only if ")[0]
print()
print("faithful: ", decision)
print("flattened:", flattened)
print("condition lost:", "only if" in decision.lower() and "only if" not in flattened.lower())""",
        "line_notes": [
            "Every item keeps its timestamp so a reader can check it against the transcript.",
            "The question check runs first: 'Should we...?' is not a decision even if it contains a decision word.",
            "Cue phrases are a transparent baseline; they will miss 'let's do X' and will over-fire on 'we decided not to'.",
            "The owner defaults to the speaker and is overridden only by an explicit other name - diarization errors become owner errors.",
            "Actions have no due date unless the text states one; the demo does not invent 'Thursday' as a parsed field, it stays in the text.",
            "The flattened line is produced by a plain string split, which is exactly how a summariser can silently drop a condition.",
            "The 'condition lost' check is a one-line faithfulness assertion - cheap, and it catches the most damaging class of error.",
        ],
        "expected_output": """DECISIONS
  [05:00] If QA passes, we go with Friday.
  [06:00] Agreed: release on Friday only if QA passes.
ACTIONS
  [04:00] owner=Meera: I will finish the QA report by Thursday.
OPEN QUESTIONS
  [07:00] Should we notify support?

faithful:  Agreed: release on Friday only if QA passes.
flattened: Agreed: release on Friday
condition lost: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The notes say 'team decided to launch on Friday' but the transcript said 'Friday "
            "only if QA passes'. Diagnose by treating each summary claim as a hypothesis and "
            "finding its supporting span: if the claim cannot quote the transcript, it is "
            "unsupported. Common causes: the summariser merges a suggestion ('we could ship "
            "Friday') into a decision, drops a condition, resolves a pronoun to the wrong "
            "person, or faithfully repeats an ASR error ('may' heard as 'will'). Fix in this "
            "order: keep suggestions and decisions in separate fields, require the condition to "
            "travel with the decision, attach owners from diarization with an uncertainty mark, "
            "and show the quote next to every action. Then add the case to the evaluation set."
        ),
        "followups": [
            {
                "q": "Why evaluate transcription and summarisation separately?",
                "a": "Because they fail for different reasons and need different fixes. Transcription is measured by word error rate and by accuracy on names, numbers and negation; summarisation is measured by whether each claim is supported by the transcript and whether the actions were found. If the transcript says 'not approved' and the summary says 'approved', fixing the summariser is pointless until the ASR is fixed - and conversely, a perfect transcript can still be summarised unfaithfully. Separate metrics tell you which stage to work on.",
            },
            {
                "q": "How do you measure summary faithfulness?",
                "a": "Claim by claim: split the summary into atomic claims, and for each one check whether the transcript entails it. Automate with an entailment model or an LLM judge, but anchor it with human labels on a sample, and always look at the unsupported-claim rate rather than a vague quality score. Conditions, negation, numbers and owners are the high-risk claim types, so test them explicitly. A summary with zero unsupported claims and low action recall is safe but useless; report both.",
            },
            {
                "q": "How do you extract action items with owners?",
                "a": "Combine cues ('I will', 'action:', 'take', a future tense), the speaker label, and any explicit name or role in the sentence; require a verb and, when possible, a due date. Keep the evidence span and mark uncertainty when the owner comes from diarization or when the sentence names someone else. Then let a human confirm - an action list is a promise, and a wrong owner is worse than a missing one. Evaluate with action recall and owner accuracy, not by eyeballing one meeting.",
            },
            {
                "q": "What does privacy mean for internal recordings?",
                "a": "Consent before recording, a stated purpose, the shortest retention that works, access control on the transcript and the summary, redaction of sensitive topics, and a deletion path that actually deletes derived files. Prefer local processing or a provider with a no-training guarantee, encrypt at rest and in transit, and never paste raw transcripts into an unrelated tool. In a company setting, the meeting notes may be more sensitive than the audio because they are easy to search and forward.",
            },
            {
                "q": "What about speaker-diarization errors?",
                "a": "They propagate straight into owners, so treat them as first-class uncertainty: label a segment as 'Speaker 2' when the system is unsure rather than guessing a name, show the uncertainty in the action item, and allow one-click correction. Improve with voice profiles only with consent, and evaluate diarization separately (who spoke when) from the action extraction. In the demo the owner defaults to the speaker, so one bad label assigns the task to the wrong person - which is exactly why the evidence stays visible.",
            },
        ],
        "spoken_answer": (
            "A meeting-notes system has two stages with different failure modes. First, "
            "transcription with timestamps and speaker labels, evaluated by word error rate and "
            "by names, numbers and negation. Second, structuring into decisions, actions with "
            "owners, and open questions - evaluated claim by claim against the transcript, not "
            "by how readable it looks. I keep suggestions separate from decisions, keep a "
            "decision's condition attached to it, and require a supporting quote for every "
            "action. A flattened summary can be extractive and still false: dropping 'only if "
            "QA passes' changes a conditional release into a commitment. Finally, privacy - "
            "consent, retention, access control - is part of the product, not an afterthought."
        ),
        "project_drill": [
            {
                "q": "app/materials/generator.py states that every sentence is assembled from config/profile.yaml and that the job description only decides ordering and emphasis. How does that principle apply to meeting notes?",
                "a": "It is the same faithfulness rule with a different source: the transcript is the only truth, and the summary may reorder, compress and label but must not add a decision, an owner or a date that was not said. The generator enforces this by construction - it assembles from the profile rather than free-writing - and notes should do the same: extract items with their spans, then render, rather than asking a model to 'summarise' freely and hoping. When a summary claim cannot be traced to a span, it is a bug by definition.",
            },
            {
                "q": "app/materials/truthfulness.py fails on an inflated years-of-experience claim or an unknown email, but only warns on an unverifiable percentage. How would that guard look for meeting notes?",
                "a": "Fail on claims that contradict the transcript - an owner who never spoke, a decision that was only suggested, a date that was never said, a number that differs from the transcript. Warn on claims that are plausible but unverifiable - a paraphrase with no exact quote, an ambiguous pronoun, a speaker label with low confidence. The pass/warn/fail status is more useful than a score because it maps to an action: block, review, or accept. The rule 'empty profile fields must never be filled with invented values' translates directly to 'missing owner stays missing'.",
            },
            {
                "q": "app/domain/text.py clean_text strips script and style blocks, unescapes entities and collapses whitespace. What should a transcript cleaner keep, and why?",
                "a": "It should remove formatting artefacts and filler that carry no meaning, normalise whitespace and casing where the downstream model does not need it, and fix domain terms from a known list. It must keep negation, hedges ('maybe', 'only if'), numbers, names and question marks - those are exactly the tokens that decide whether a sentence is a decision, a suggestion or an open question. The repo's cleaner is conservative for the same reason: it collapses whitespace but does not delete content. Over-cleaning a transcript is a faithfulness bug before it is a modelling choice.",
            },
            {
                "q": "app/tracking/service.py writes an ApplicationLog row with the event, a message capped at 4000 characters and metadata. Why is an audit log essential here?",
                "a": "Because the system takes actions - submissions, approvals, status changes - and an action without a record cannot be reviewed, reproduced or undone. The same is true of notes: keep the transcript version, the model version, the extracted items and the edits a human made. The cap and the structured meta show the practical design: bounded storage, queryable fields, no dumping of the whole document into a log line. For a meeting, that log is what lets someone ask 'why did this action appear with this owner?' and get an answer.",
            },
            {
                "q": "The repo keeps the LLM behind app/domain/llm.py and the judge behind a provider switch. Why should the summariser be a replaceable component rather than baked into the route?",
                "a": "So the system can degrade and be tested. The judge can be Ollama, an OpenAI-compatible endpoint or none; the app still works and says what it cannot do. A notes pipeline should be able to run with a local ASR, a cloud ASR, or a stub in tests, and the structuring step should be independently runnable on a transcript text file. That separation is also what makes evaluation possible: you can hold the transcript fixed and compare two summarisers, or hold the summariser fixed and compare two ASR outputs.",
            },
        ],
        "exercise": (
            "Run the code. Add a segment 'Priya: we decided not to launch Friday' and watch the "
            "cue-based extractor classify it as a decision - then fix it by requiring a "
            "negation check. Add an action with an explicit other owner and check it. Finally "
            "write a one-line verifier that rejects any decision whose condition ('if', 'only "
            "if', 'unless') was lost in a flattened version."
        ),
        "common_errors": [
            "Treating a summary as faithful by default",
            "Merging suggestions into decisions",
            "Dropping conditions and negation",
            "Assigning owners from bad diarization without uncertainty",
            "Evaluating the summary without evaluating the transcript",
            "Keeping raw recordings forever",
            "Inventing due dates that were not stated",
        ],
        "modifications": [
            "Add due-date parsing that only fires on explicit dates, and show 'not stated' otherwise.",
            "Add a 'suggestion' section and reclassify the 05:00 line.",
            "Add evidence quotes to each item and a flag when none is found.",
            "Run the extractor on a transcript with an ASR-style error ('may' vs 'will') and discuss.",
            "Add redaction for a named sensitive topic before printing.",
        ],
        "challenge": (
            "Write the evaluation plan for this system: a transcript metric, a claim-level "
            "faithfulness metric, an action-item recall and owner-accuracy metric, the human "
            "sample size, and the privacy policy for the recordings - then explain which of them "
            "you would fix first if the notes were fluent but untrustworthy."
        ),
        "interview": [
            {"q": "How do you evaluate a meeting summariser?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle hallucinations in summaries?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep internal recordings private?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you extract actions and owners from a transcript?", "company": "Freshworks", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-enterprise-knowledge": {
        "depth": "full",
        "intro": (
            "In one sentence: enterprise knowledge is multi-tenant search and answering where permissions are enforced at retrieval time, deletion and freshness are part of the product, and every access is auditable. This lesson demonstrates tenant and role filtering, a tombstone for deleted documents, and the prompt leak that a UI-only filter does not stop."
        ),
        "what": (
            "A platform that connects to company sources, ingests and indexes their content, and serves hybrid search and RAG answers with per-tenant and per-role access control, freshness and deletion handling, audit logging, and evaluation per tenant and per source."
        ),
        "why": (
            "A company's documents contain salaries, contracts and strategy. One cross-tenant result is a security incident, not a ranking bug; a deleted document that still answers questions is a compliance problem; and a permission check in the UI does nothing if the retrieval step still puts the text into the prompt, the logs or the cache. The hard part is the data lifecycle, not the embedding model."
        ),
        "where": [
            "Enterprise search across wikis, drives and tickets",
            "Internal assistants that must cite policy",
            "HR, legal and finance knowledge bases with strict roles",
            "Customer-support knowledge per product tenant",
            "Any SaaS with per-customer documents",
        ],
        "how": [
            "Model the tenant and the principal first: every document, chunk and cache entry carries a tenant and an ACL.",
            "Filter at retrieval time - ideally in the index query or a per-tenant namespace - before ranking and before building the prompt.",
            "Enforce the same filter for the answer, the citations, the logs and any cache key.",
            "Handle deletion with a tombstone plus reindex plus cache invalidation, and verify with a query that must return nothing.",
            "Track freshness per source: last sync, document version, and what happens when a source is unreachable.",
            "Audit every query: who, which tenant, what was returned, what was denied.",
            "Evaluate per tenant and per source, because an average can hide one broken tenant.",
            "Answer with citations and an explicit refusal when evidence is missing.",
        ],
        "tradeoffs": [
            "Shared index vs per-tenant index: shared is cheaper, isolation is easier to prove with separate namespaces or indexes.",
            "Pre-filter vs post-filter: pre-filter never ranks forbidden documents, post-filter can starve results and leaks if the prompt is built first.",
            "Recall vs permission strictness: filtering reduces the candidate pool; a tenant with few documents may get no results, which is better than a wrong one.",
            "Freshness vs cost: reindexing often is expensive; stale answers are a support burden.",
            "Hybrid vs dense-only: lexical catches ids and names, dense catches paraphrase; enterprise queries contain both.",
            "Deletion vs audit: you must delete content while keeping a record that it was deleted and who accessed it.",
        ],
        "architecture": [
            "connectors -> normalised documents + tenant + ACL + source version",
            "chunking -> embedding -> index keyed by tenant (namespace or metadata filter)",
            "query: principal -> tenant/role filter -> hybrid retrieval -> rerank -> prompt with citations",
            "answer: cite or refuse; never cite a chunk the principal could not retrieve",
            "deletion: tombstone -> remove from index -> invalidate cache -> verify",
            "audit: query, principal, tenant, returned ids, denials; retention per policy",
            "evaluation: per tenant, per source, recall@k and faithfulness",
        ],
        "worked_example": (
            "Five documents across two tenants and three roles. The query 'deploy approval' "
            "returns acme-eng-1 and globex-eng-1 when nothing is filtered; an acme/eng user gets "
            "only acme-eng-1; an acme/hr user gets nothing. A deleted acme document still appears "
            "without the tombstone, and disappears with it. The unsafe prompt - filtered only in "
            "the UI - still contains the globex sentence, which is the leak: the answer and the "
            "logs would see it even if the screen did not."
        ),
        "skeleton": """DOCS = [...]  # each has id, tenant, roles, text
DELETED = {...}
AUDIT = []


def rank(query, docs):
    # TODO: overlap score, deterministic tie-break by id
    ...


def retrieve(query, tenant, role, k=2):
    # TODO: filter tenant + role + not deleted BEFORE ranking
    ...


def prompt(chunks):
    ...


# TODO: show unfiltered vs filtered, tombstone on/off, and the unsafe prompt
""",
        "implementation": """DOCS = [
    {"id": "acme-eng-1", "tenant": "acme", "roles": {"eng"}, "text": "Deploy approval needs two reviewers."},
    {"id": "globex-eng-1", "tenant": "globex", "roles": {"eng"}, "text": "Deploy approval needs one reviewer."},
    {"id": "acme-eng-2", "tenant": "acme", "roles": {"eng"}, "text": "The deploy freeze starts in December."},
    {"id": "acme-hr-1", "tenant": "acme", "roles": {"hr"}, "text": "Parental leave is 26 weeks."},
    {"id": "acme-fin-1", "tenant": "acme", "roles": {"finance"}, "text": "Deploy costs are billed monthly."},
]
DELETED = {"acme-eng-2"}
AUDIT = []


def rank(query, docs):
    terms = set(query.lower().split())
    scored = [(len(terms & set(doc["text"].lower().split())), doc) for doc in docs]
    ranked = sorted(scored, key=lambda pair: (-pair[0], pair[1]["id"]))
    return [doc for score, doc in ranked if score]


def unsafe_retrieve(query, k=2):
    return rank(query, DOCS)[:k]


def retrieve(query, tenant, role, k=2):
    candidates = [
        doc for doc in DOCS
        if doc["tenant"] == tenant and role in doc["roles"] and doc["id"] not in DELETED
    ]
    return rank(query, candidates)[:k]


def prompt(chunks):
    return "Answer from these notes:\\n" + "\\n".join(f"- {chunk['text']}" for chunk in chunks)


def audited_retrieve(query, tenant, role, user):
    hits = retrieve(query, tenant, role)
    AUDIT.append({"user": user, "tenant": tenant, "query": query, "returned": [h["id"] for h in hits]})
    return hits


query = "deploy approval"
print("unfiltered top-2:", [doc["id"] for doc in unsafe_retrieve(query)])
print("acme/eng top-2:  ", [doc["id"] for doc in retrieve(query, "acme", "eng")])
print("acme/hr top-2:   ", [doc["id"] for doc in retrieve(query, "acme", "hr")])
no_tombstone = rank(query, [d for d in DOCS if d["tenant"] == "acme" and "eng" in d["roles"]])
print("acme/eng without the tombstone:", [doc["id"] for doc in no_tombstone])
print()
print("UNSAFE prompt (filtered in the UI, not in retrieval):")
print(prompt(unsafe_retrieve(query)))
print()
print("SAFE prompt (filter before ranking):")
print(prompt(audited_retrieve(query, "acme", "eng", user="meera")))
print()
print("audit:", AUDIT[-1])""",
        "line_notes": [
            "Every document carries a tenant and a role set - the ACL is data, not a UI convention.",
            "retrieve filters tenant, role and tombstone before rank ever sees a candidate.",
            "The tombstone check is part of retrieval because an index can lag behind a deletion.",
            "rank sorts by score then id, so equal-scoring documents are deterministic.",
            "The unsafe path ranks globally and only the display would filter - proof that the filter must be earlier.",
            "The prompt is the real leak surface: whatever enters it can enter the answer, the logs and the cache.",
            "The audit entry records the principal, tenant, query and returned ids - the minimum for investigation.",
        ],
        "expected_output": """unfiltered top-2: ['acme-eng-1', 'globex-eng-1']
acme/eng top-2:   ['acme-eng-1']
acme/hr top-2:    []
acme/eng without the tombstone: ['acme-eng-1', 'acme-eng-2']

UNSAFE prompt (filtered in the UI, not in retrieval):
Answer from these notes:
- Deploy approval needs two reviewers.
- Deploy approval needs one reviewer.

SAFE prompt (filter before ranking):
Answer from these notes:
- Deploy approval needs two reviewers.

audit: {'user': 'meera', 'tenant': 'acme', 'query': 'deploy approval', 'returned': ['acme-eng-1']}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A customer reports seeing another company's sentence in an answer. Reproduce with "
            "a query that exists in both tenants and log every retrieved id with its tenant. "
            "The usual causes, in order: the permission filter was applied after retrieval or "
            "only in the UI, so the prompt still contained foreign text; the cache key omitted "
            "the tenant, so one tenant's answer was served to another; the index is shared and "
            "the metadata filter was forgotten in one code path (search but not the RAG route); "
            "or a deleted document was still in the index. Fix the retrieval boundary - filter "
            "in the query or use per-tenant namespaces - add a regression test that asserts no "
            "foreign id can be returned for any role, include the tenant in every cache key, "
            "and verify deletion with a query that must return nothing. Then audit the logs to "
            "see whether the leak was answered or only retrieved."
        ),
        "followups": [
            {
                "q": "Why enforce permissions at retrieval instead of in the UI?",
                "a": "Because the UI is only one consumer of the retrieved text. If the document enters the prompt, it can appear in the answer, in the citations, in logs, in a cache, or in a model provider's request - even if the screen hides it. Filtering before ranking also keeps the candidate pool honest and makes the guarantee testable at one place. The UI check is still useful for hiding buttons, but it is not access control; the retrieval layer must never return a document the principal cannot read.",
            },
            {
                "q": "How do you handle deletion and freshness?",
                "a": "Deletion is a pipeline, not a DELETE statement: mark a tombstone, remove the document and its chunks from the index, invalidate every cache entry derived from it, and verify with a query that must return nothing. Keep an audit record that it was deleted without keeping the content. Freshness needs per-source state - last successful sync, document version, last error - and a visible stale badge rather than silently answering from an old copy. A source that is unreachable is a known unknown, not an empty source.",
            },
            {
                "q": "How do you evaluate per tenant and per source?",
                "a": "With separate labelled query sets and separate reports: recall@k, faithfulness, refusal correctness and latency for each tenant and each connector. Averaging hides the tenant with ten documents and the one with ten thousand, and hides a source whose parser broke last week. Track the worst tenant, not only the mean, and include permission tests - a query that must return nothing for a role is as important as a query that must return the right page. Re-run after every index or ACL change.",
            },
            {
                "q": "What about data residency and retention?",
                "a": "They are product requirements that shape the architecture: a tenant's content may have to stay in a region, which means per-region storage and model routing, not one global index; retention may require deleting transcripts and derived summaries after a period; and the embedding provider must be part of the data-flow review because the text leaves your system. Encode the policy as configuration per tenant, enforce it in the ingestion and query paths, and prove it in tests rather than documenting it in a wiki.",
            },
            {
                "q": "How do hybrid retrieval and RAG fit in?",
                "a": "Enterprise queries mix exact ids, names and error codes with natural language, so hybrid - BM25 plus dense vectors, fused by rank - beats either alone; a reranker then improves the top few. RAG adds the generation step with citations and an explicit refusal when the evidence is missing. The permission filter wraps all of it: retrieve only from what the principal may read, rerank, answer, cite. If the top evidence is outside the ACL, it must be invisible to the ranker too, otherwise the result is starved or, worse, leaked.",
            },
        ],
        "spoken_answer": (
            "Enterprise knowledge is multi-tenant search plus answering, and the security "
            "boundary is retrieval. Every document and chunk carries a tenant and an ACL, and I "
            "filter before ranking - ideally in the index query or a per-tenant namespace - so a "
            "forbidden document never reaches the prompt, the citations, the logs or the cache. "
            "Deletion is a pipeline: tombstone, reindex, invalidate caches, verify. Freshness is "
            "tracked per source and shown, not assumed. I audit who queried what and what was "
            "returned, and I evaluate per tenant and per source because averages hide broken "
            "ones. In the demo, the unfiltered query includes another tenant's document, the "
            "filtered one does not, and the deleted document disappears only with the tombstone "
            "- the unsafe prompt is the leak that a UI filter would not stop."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py access_guard refuses non-loopback clients unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN is set, and uses secrets.compare_digest. Why does it fail closed?",
                "a": "Because the dashboard can approve applications and read personal documents, so an unset token must mean 'deny', not 'allow'. The guard returns 403 when remote access is not enabled, 403 when no token is configured, and 403 when the supplied token is wrong; only a constant-time match passes. That is the same shape as an ACL filter: the default is deny, the check is at the boundary, and the comparison does not leak timing. An enterprise knowledge service should copy the pattern - unknown tenant or role means no results, never all results.",
            },
            {
                "q": "app/tracking/service.py log_event writes ApplicationLog rows with an event, a capped message and metadata. What should an enterprise search audit log contain?",
                "a": "The principal, the tenant, the query (or its hash, per policy), the retrieved document ids and their tenants, the answer id, any denials, and the timestamp. The repo's row shows the practical shape: bounded message, structured meta, tied to the entity. An audit log is not a debug log - it must answer 'who could see what, and what did they actually see' after an incident, and it must survive the deletion of the content it refers to. That is why you log ids and decisions, not document text.",
            },
            {
                "q": "app/integrations/gmail.py requests only gmail.readonly and stores tokens outside Git and the database with owner-only permissions. How does that inform connector design?",
                "a": "Least privilege, explicit consent, and token custody. The connector asks for the narrowest scope that does the job, never handles the user's password, stores the token where only the process owner can read it, and supports revocation that deletes the local copy. For enterprise knowledge, each source should have its own scoped credential and its own disconnect path, and the ACL of the source must be ingested with the document - a read-only token does not tell you who may read the result. The header's security rules are a good checklist to copy.",
            },
            {
                "q": "app/apply/policy.py decide_workflow checks the platform policy, whether live submission is enabled, whether the domain is authorised and the eligibility verdict before choosing automated, assisted or manual. How is that a permission model?",
                "a": "It is authorisation at action time with several independent gates: a platform may be manual-only by policy, live submission may be off (dry-run), the domain may not be in authorized_domains, and an ineligible or rejected application falls back to manual. None of the gates is sufficient alone, and the default is the safest action. Enterprise retrieval needs the same layering: tenant isolation, role ACL, document-level restrictions, and a product policy on top - each checked at the moment of the action, not inferred once at login.",
            },
            {
                "q": "app/domain/requirements.py distinguishes disclosed, not_disclosed and ambiguous instead of guessing. How should 'unknown' behave for permissions?",
                "a": "For data extraction, unknown stays unknown - you do not invent a CGPA or a deadline. For permissions the rule is stricter: unknown means deny. If a document has no tenant, no ACL, or an ACL the system cannot parse, it must not be retrievable, because the cost of a wrong allow is a breach and the cost of a wrong deny is a support ticket. The two rules share the same discipline - never guess - but they resolve the guess differently because the costs are asymmetric.",
            },
        ],
        "exercise": (
            "Run the code. Change the query to 'leave' and show that the acme/hr user gets the "
            "parental-leave document while the eng user does not. Then remove 'acme-eng-2' from "
            "DELETED and watch it reappear, and add a cache key that omits the tenant to "
            "demonstrate how one tenant could receive another's answer."
        ),
        "common_errors": [
            "Treating a UI filter as access control",
            "Filtering after the prompt is built",
            "A cache key that omits the tenant or the role",
            "Deleting from the database but not from the index or cache",
            "One evaluation set averaged over all tenants",
            "Assuming a source is fresh because the job ran",
            "Storing document text in debug logs",
            "Ignoring data residency in the model and storage choices",
        ],
        "modifications": [
            "Add a document-level ACL on top of the role and show the filter order.",
            "Add a stale flag per document and make the answer refuse when it is set.",
            "Change rank to a TF-IDF score and compare the ordering with the overlap score.",
            "Add a per-tenant cache dict and show the wrong answer when the key is shared.",
            "Add a test that asserts no document from another tenant can ever be returned.",
        ],
        "challenge": (
            "Design the threat model and the test plan for this platform: the assets, the actors "
            "including a curious tenant admin and a compromised connector, the trust boundaries, "
            "and the five automated tests you would write before shipping - including one that "
            "must fail if a filter is ever moved after ranking."
        ),
        "interview": [
            {"q": "How do you enforce multi-tenant isolation in a RAG system?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle deleted documents in a vector index?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate enterprise search per customer?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What would you audit, and why?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
}
