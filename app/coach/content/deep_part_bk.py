"""Deep interview blueprints, batch bk.

Topics: federated learning, overfitting and underfitting, transfer learning,
data augmentation, evaluation of NLP systems, classical computer vision.

The entries follow the same schema as ``deep_topics.DEEP_BLUEPRINTS`` and are
merged by ``deep_topics`` when this module is imported. Nothing here imports the
application at module import time.
"""

DEEP_BLUEPRINTS = {
    "adv-federated-learning": {
        "depth": "full",
        "intro": (
            "In one sentence: federated learning moves the model to the data, trains locally "
            "and aggregates only the updates, so raw records never leave their owner. This topic "
            "goes past the definition into the aggregation maths, non-IID failure modes, Byzantine "
            "clients and the privacy that averaging does not by itself give you."
        ),
        "what": (
            "A distributed training pattern: a server holds a global model, sends it to a set of "
            "clients, each client trains on its local data, and the server combines the returned "
            "updates (classically a sample-weighted average, FedAvg) into the next global model. "
            "The data stays where it is; only parameters or gradients travel."
        ),
        "why": (
            "Some data legally or practically cannot be centralised: hospital records, on-device "
            "keystrokes, bank transactions. Federated learning still extracts a shared model from "
            "it. It is also the system-design answer to 'how would you train without moving the "
            "data', so interviews push on communication cost, heterogeneous clients and whether "
            "privacy is actually guaranteed."
        ),
        "where": [
            "On-device keyboard and next-word models",
            "Hospital collaborations on patient records",
            "Banks sharing fraud signals without sharing transactions",
            "Cross-organisation training where data-residency rules apply",
        ],
        "how": [
            "The server initialises global weights and samples a subset of clients for the round.",
            "It broadcasts the current global model to those clients.",
            "Each client runs a few local epochs of SGD on its own data.",
            "Clients return updated weights, deltas or gradients - never the raw rows.",
            "The server aggregates, usually weighted by each client's sample count (FedAvg).",
            "The new global model is broadcast and the round repeats until validation plateaus.",
            "Optionally, secure aggregation hides individual updates and differential privacy adds noise after clipping.",
            "Evaluate per client, not only on the global average.",
        ],
        "tradeoffs": [
            "Communication vs computation: more local epochs means fewer rounds but more client drift.",
            "Privacy vs utility: clipping and DP noise cost accuracy; secure aggregation costs coordination.",
            "Personalisation vs one global model: a single average can serve nobody well under heterogeneity.",
            "Robustness vs efficiency: median or trimmed-mean aggregation resists poisoning but is slower and assumes a bound on bad clients.",
            "Client sampling vs full participation: sampling is cheaper and more realistic but adds variance.",
            "Weighted vs unweighted averaging: sample weighting matches pooled data better, but lets large clients dominate.",
        ],
        "architecture": [
            "client: local data -> local training -> update (raw data never leaves)",
            "server: sample clients -> aggregate updates -> global model -> broadcast",
            "privacy layer: clip -> secure aggregate -> differential privacy -> audit",
            "evaluation: global metric + per-client metrics + worst-client metric",
        ],
        "worked_example": (
            "Three clients each see y = 2x - 1 over a different x range. FedAvg with 80 local "
            "epochs and 21 rounds recovers w = (2.003, -1.000), close to the centralised least "
            "squares (2.009, -1.003), while the data never moves. Then one client returns a "
            "poisoned update (50, 50): the mean jumps to (18.0, 16.0) with MSE 1308, while the "
            "coordinate-wise median stays at (2.006, -0.993) with MSE 0.012."
        ),
        "skeleton": '''import random

random.seed(0)
clients = []  # TODO: build three (xs, ys) clients with different x ranges

def mse(w, data):
    # TODO: mean squared error of w[0] * x + w[1]

def local_train(w, data, epochs=80, lr=0.02):
    # TODO: a few epochs of gradient descent on the local data, starting from w
    # return the updated (w0, w1)

global_w = (0.0, 0.0)
for rnd in range(21):
    updates = [local_train(global_w, data) for data in clients]
    # TODO: average the updates (FedAvg), then print every few rounds

# TODO: compare with centralised least squares
# TODO: poison one update and compare mean vs median aggregation
''',
        "implementation": '''import random

random.seed(0)

# Three clients see the same relationship y = 2x - 1 but in different x ranges:
# non-IID data, the normal case in federated learning.
clients = []
for lo, hi in [(-2, -1), (0, 1), (2, 3)]:
    xs = [lo + (hi - lo) * i / 20 for i in range(20)]
    ys = [2 * x - 1 + random.gauss(0, 0.1) for x in xs]
    clients.append((xs, ys))


def mse(w, data):
    xs, ys = data
    return sum((w[0] * x + w[1] - y) ** 2 for x, y in zip(xs, ys)) / len(xs)


def local_train(w, data, epochs=80, lr=0.02):
    xs, ys = data
    w0, w1 = w
    for _ in range(epochs):
        g0 = sum((w0 * x + w1 - y) * x for x, y in zip(xs, ys)) / len(xs)
        g1 = sum(w0 * x + w1 - y for x, y in zip(xs, ys)) / len(xs)
        w0, w1 = w0 - lr * g0, w1 - lr * g1
    return w0, w1


global_w = (0.0, 0.0)
for rnd in range(21):
    updates = [local_train(global_w, data) for data in clients]   # data never moves
    global_w = (sum(u[0] for u in updates) / len(updates),
                sum(u[1] for u in updates) / len(updates))
    if rnd in (0, 1, 5, 10, 20):
        avg = sum(mse(global_w, d) for d in clients) / len(clients)
        print(f"round {rnd:2d}: w=({global_w[0]:.3f}, {global_w[1]:.3f}) avg client MSE={avg:.3f}")

per_client = [mse(global_w, d) for d in clients]
print("per-client MSE at the global model:", [round(v, 3) for v in per_client])

xs = [x for d in clients for x in d[0]]
ys = [y for d in clients for y in d[1]]
n, sx, sy = len(xs), sum(xs), sum(ys)
sxx = sum(x * x for x in xs)
sxy = sum(x * y for x, y in zip(xs, ys))
w0 = (n * sxy - sx * sy) / (n * sxx - sx * sx)
w1 = (sy - w0 * sx) / n
print(f"centralised least squares: w=({w0:.3f}, {w1:.3f})")

# One client is malicious or corrupted: its update is nonsense.
updates[0] = (50.0, 50.0)
mean_w = (sum(u[0] for u in updates) / 3, sum(u[1] for u in updates) / 3)
median_w = (sorted(u[0] for u in updates)[1], sorted(u[1] for u in updates)[1])
print(f"mean under poisoning:   {mean_w[0]:.3f}, {mean_w[1]:.3f}  avg MSE={sum(mse(mean_w, d) for d in clients) / 3:.3f}")
print(f"median under poisoning: {median_w[0]:.3f}, {median_w[1]:.3f}  avg MSE={sum(mse(median_w, d) for d in clients) / 3:.3f}")''',
        "line_notes": [
            "Every client starts local training from the same global_w, so its update measures what that client would change.",
            "The server averages the returned weights; the raw x and y lists are never sent anywhere.",
            "Per-client MSE is printed because a good global average can hide one client being badly served.",
            "The centralised least-squares fit is the reference: it is what pooling all data would give.",
            "Replacing one update with (50, 50) shows that the arithmetic mean has a breakdown point of zero.",
            "The coordinate-wise median is robust only while a majority of clients are honest.",
        ],
        "expected_output": """round  0: w=(1.159, -0.251) avg client MSE=2.118
round  1: w=(1.624, -0.485) avg client MSE=0.531
round  5: w=(1.973, -0.911) avg client MSE=0.021
round 10: w=(2.000, -0.991) avg client MSE=0.012
round 20: w=(2.003, -1.000) avg client MSE=0.012
per-client MSE at the global model: [0.012, 0.012, 0.012]
centralised least squares: w=(2.009, -1.003)
mean under poisoning:   18.000, 16.001  avg MSE=1308.395
median under poisoning: 2.006, -0.993  avg MSE=0.012""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "In the demo the global loss falls, because the clients share one relationship. In "
            "production the classic bug is the opposite: the global average improves while one "
            "client's accuracy collapses. Diagnose it by logging per-client loss and the variance "
            "of the updates before touching the learning rate. Common causes: (1) non-IID labels - "
            "one client only ever sees one class; (2) a client with far more samples dominates the "
            "average; (3) a stale or malicious update; (4) DP clipping set too tight. Fix in that "
            "order: per-client metrics, sample-weighted aggregation, FedProx or fewer local epochs "
            "against drift, then robust aggregation or secure aggregation with a privacy budget."
        ),
        "followups": [
            {
                "q": "Why is federated learning not automatically private?",
                "a": "Updates are functions of the data. Gradient inversion and membership inference can recover properties of individual records from them, so privacy needs a threat model plus secure aggregation (the server sees only the sum), clipping and differential privacy noise. Federation removes the raw-data transfer, not every leakage channel.",
            },
            {
                "q": "What is client drift, and why does it get worse with more local epochs?",
                "a": "Under non-IID data each client's local optimum differs. Many local SGD steps pull the model toward that client's optimum, so averaging the results is no longer a gradient step on the global objective. Mitigations: fewer local epochs, FedProx's proximal term, or control variates such as SCAFFOLD.",
            },
            {
                "q": "How does FedAvg differ from training on pooled data?",
                "a": "Pooled SGD uses every batch from the global distribution each step. FedAvg takes several local steps per client and then averages, which approximates pooled training when data is IID and local steps are few. With heterogeneous clients it can converge to a different point, or diverge, which is why FedProx and personalisation exist.",
            },
            {
                "q": "What does secure aggregation protect, and what does it not?",
                "a": "It hides each client's individual update from the server while still revealing the sum. It does not protect against what the final model reveals, against a client leaking its own data, or against a server that can observe participation patterns. Combine it with differential privacy for a meaningful guarantee.",
            },
            {
                "q": "How would you evaluate a federated model?",
                "a": "Report the global metric, per-client metrics (mean, worst case, variance), fairness across clients, communication cost per round and the privacy budget epsilon. Also compare against each client's local-only model: if federation does not beat local training for most clients, the aggregation is not paying for itself.",
            },
        ],
        "spoken_answer": (
            "Federated learning brings the model to the data. A server holds a global model, sends "
            "it to clients, each client trains locally, and the server averages the returned "
            "updates - FedAvg. Raw records never move, which is the point when data cannot leave a "
            "phone or a hospital. The hard parts are heterogeneity, communication cost and honest "
            "privacy claims. Non-IID clients drift apart, so more local epochs can hurt; one "
            "malicious client can wreck an arithmetic mean, so robust or secure aggregation "
            "matters; and updates can still leak, so DP and clipping are needed. I evaluate per "
            "client, not just on the global average, and I compare against local-only training."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ml.py the federated snippet trains three local linear models and sets global_w = np.mean(updates, axis=0). Why average the weights rather than the data?",
                "a": "Because the data must stay on the clients; averaging weights is the FedAvg aggregation step. It also exposes the weakness - averaging locally trained weights is not the same as training on pooled data when clients are heterogeneous, and an unweighted mean ignores how many samples each client has.",
            },
            {
                "q": "The same snippet comments that the server averages while 'data never moves'. What can still leak from the returned updates?",
                "a": "Gradients and weights are functions of the training rows. Gradient-inversion and membership-inference attacks can recover properties of individual examples, so the comment proves only that the raw arrays are not transmitted. Secure aggregation and differential privacy are what strengthen the guarantee.",
            },
            {
                "q": "Why is a plain unweighted mean acceptable in that snippet but not in general?",
                "a": "Each client there has exactly 60 samples, so weighted and unweighted means coincide. In a real deployment client sizes differ by orders of magnitude, and an unweighted mean over-weights small clients; FedAvg weights each update by its local sample count.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the third client's x range to (10, 11) and explain "
            "why the per-client MSE becomes uneven. Restore it and compare the mean and median rows "
            "under poisoning."
        ),
        "common_errors": [
            "Assuming federated learning is private by construction",
            "Averaging updates unweighted when clients have different sample counts",
            "Reporting only the global average accuracy",
            "Ignoring client drift caused by too many local epochs",
            "Trusting the server mean when a single client can poison it",
        ],
        "modifications": [
            "Weight the server average by each client's sample count and compare the result.",
            "Give one client a different intercept and watch the per-client MSE diverge.",
            "Compare one round with 1 local epoch against 80 and explain the difference.",
        ],
        "challenge": (
            "Implement FedProx: add the proximal term mu/2 * ||w - global_w||^2 to each client's "
            "local objective, then measure whether it helps when one client's data is shifted."
        ),
        "interview": [
            {"q": "Explain federated learning end to end and where it fails.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is federated averaging unstable with heterogeneous clients?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Is federated learning private? What would you add?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-overfitting-underfitting": {
        "depth": "full",
        "intro": (
            "In one sentence: underfitting is a model that has not learned the training set, "
            "overfitting is one that has memorised it, and train-versus-validation curves tell you "
            "which one you have. This topic goes past the definitions into a working polynomial "
            "experiment and the follow-ups interviewers actually ask."
        ),
        "what": (
            "Underfitting is high error on both training and validation data: the model is too "
            "simple, too regularised or undertrained. Overfitting is low training error with high "
            "validation error: the model has learned noise that does not generalise. The gap "
            "between the curves is the diagnosis; a single number is not."
        ),
        "why": (
            "Every model choice - capacity, epochs, regularisation - trades one failure for the "
            "other. Without a validation curve you cannot tell whether a change helped or merely "
            "moved the error around. This is the core diagnostic skill behind model selection, "
            "early stopping and hyperparameter tuning."
        ),
        "where": [
            "Choosing model capacity for a tabular or vision model",
            "Deciding when to stop training",
            "Explaining why a model that scored well offline fails in production",
            "Answering bias-variance questions in an ML interview",
        ],
        "how": [
            "Split into train, validation and a test set that is touched once.",
            "Train and record the loss on both train and validation at every epoch.",
            "If both curves are high and flat, the model underfits: add capacity, train longer, reduce regularisation.",
            "If train keeps falling while validation flattens or rises, it overfits: add data, augmentation or regularisation, or stop early.",
            "Select the epoch and hyperparameters with the best validation score, not the last epoch.",
            "Confirm once on the test set and report per-slice errors as well as the aggregate.",
        ],
        "tradeoffs": [
            "Capacity vs data: more parameters can fit more, but need more data or regularisation to generalise.",
            "More epochs: training loss almost always falls; validation loss is the honest curve.",
            "Regularisation strength: reduces variance, but too much causes underfitting.",
            "Dropout and augmentation: better generalisation, slower training and noisier curves.",
            "Early stopping: free regularisation, but needs a clean validation split.",
            "Larger validation split: a more reliable estimate, at the cost of training data.",
        ],
        "architecture": [
            "data split: train -> fit; validation -> decisions; test -> one final report",
            "loop: fit -> measure train/val -> classify underfit / good fit / overfit",
            "decision: capacity, epochs or regularisation, changed one at a time",
            "final: refit or early-stop, then report test and per-slice metrics",
        ],
        "worked_example": (
            "Fit polynomials of degree 1, 2, 3 and 6 to 12 points of a quadratic, with one "
            "corrupted label in the training split. Degree 1 has train MSE 0.932 and validation "
            "MSE 1.988 - both high, so it underfits. Degree 3 gets 0.499 and 0.314 - both low, a "
            "good fit. Degree 6 drives train MSE down to 0.254 but validation MSE explodes to "
            "28.597: seven parameters on eight training points have enough freedom to chase the noise."
        ),
        "skeleton": '''# Toy data: y = 1 - 2x + 3x^2 on 12 points, with one corrupted label
xs = [-1 + 2 * i / 11 for i in range(12)]
ys = [1 - 2 * x + 3 * x * x for x in xs]
ys[7] += 2.5
train = [i for i in range(12) if i % 3 != 0]
val = [i for i in range(12) if i % 3 == 0]

def solve(A, b):
    # TODO: Gaussian elimination on the augmented matrix

def fit(degree, idx):
    # TODO: normal equations AtA w = Aty on the selected rows
    # return the coefficient list

def mse(w, idx):
    # TODO: average (prediction - ys[i]) ** 2 over idx

def verdict(tr, va):
    # TODO: underfit if train is high; overfit if val is much worse than train

print(f"{'degree':>6} {'train MSE':>9} {'val MSE':>8}  verdict")
for d in (1, 2, 3, 6):
    w = fit(d, train)
    print(f"{d:>6} {mse(w, train):>9.3f} {mse(w, val):>8.3f}  {verdict(mse(w, train), mse(w, val))}")
''',
        "implementation": '''# Toy data: y = 1 - 2x + 3x^2 on 12 points, with one corrupted label
xs = [-1 + 2 * i / 11 for i in range(12)]
ys = [1 - 2 * x + 3 * x * x for x in xs]
ys[7] += 2.5
train = [i for i in range(12) if i % 3 != 0]
val = [i for i in range(12) if i % 3 == 0]


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[pivot] = M[pivot], M[col]
        for r in range(n):
            if r != col:
                f = M[r][col] / M[col][col]
                for c in range(col, n + 1):
                    M[r][c] -= f * M[col][c]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(degree, idx):
    A = [[xs[i] ** p for p in range(degree + 1)] for i in idx]
    AtA = [[sum(row[i] * row[j] for row in A) for j in range(degree + 1)] for i in range(degree + 1)]
    Aty = [sum(row[i] * ys[idx[k]] for k, row in enumerate(A)) for i in range(degree + 1)]
    return solve(AtA, Aty)


def mse(w, idx):
    return sum((sum(w[p] * xs[i] ** p for p in range(len(w))) - ys[i]) ** 2 for i in idx) / len(idx)


def verdict(tr, va):
    if tr > 0.6:
        return "underfit"
    if va > 2 * tr + 0.2:
        return "overfit"
    return "good fit"


print(f"{'degree':>6} {'train MSE':>9} {'val MSE':>8}  verdict")
for d in (1, 2, 3, 6):
    w = fit(d, train)
    print(f"{d:>6} {mse(w, train):>9.3f} {mse(w, val):>8.3f}  {verdict(mse(w, train), mse(w, val))}")''',
        "line_notes": [
            "train and val are index lists, so the split is explicit and reproducible.",
            "The corrupted point sits in the training set: it is noise the model can chase.",
            "Normal equations solve least squares in closed form, which keeps the demo dependency-free.",
            "Validation MSE never influences the fit, so it is the honest estimate of generalisation.",
            "The verdict function encodes the rule: high train error means underfit; a large train-to-val gap means overfit.",
        ],
        "expected_output": """degree train MSE  val MSE  verdict
     1     0.932    1.988  underfit
     2     0.558    0.344  good fit
     3     0.499    0.314  good fit
     6     0.254   28.597  overfit""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Validation MSE explodes for degree 6 while training MSE keeps falling. Do not 'fix' "
            "it by training longer or lowering the learning rate - the training curve is already "
            "telling you the model is fitting noise. First check for leakage or a bad split, then "
            "accept the diagnosis: seven parameters on eight points interpolate. Remedies in order "
            "of cost: lower the degree, collect more data, add L2 regularisation, or early-stop at "
            "the validation minimum. Re-run the degree-1 and degree-3 cases after each change so "
            "you do not cure the overfit by creating an underfit."
        ),
        "followups": [
            {
                "q": "Why is the gap between train and validation error the signal, rather than validation error alone?",
                "a": "High validation error alone is ambiguous: it happens both when the model is too weak and when it is too complex. The gap disambiguates. A small gap with high error means underfitting; a large gap with low training error means overfitting. That is why you always plot both curves.",
            },
            {
                "q": "What would you try first for an underfitting model?",
                "a": "Increase capacity or training length, and reduce regularisation. Check for a bug first - bad features, a learning rate that is too small, or labels that do not carry signal. Underfitting is often a pipeline problem, not a model problem.",
            },
            {
                "q": "How does regularisation change the two curves?",
                "a": "It raises training error and, if variance was the problem, lowers validation error - the gap shrinks. Too much regularisation pushes both curves up, which is underfitting. L2, dropout, augmentation and early stopping are all versions of the same dial.",
            },
            {
                "q": "Why not choose the degree using the test set?",
                "a": "Because then the test set participates in model selection and its score is optimistically biased - leakage in the decision loop, even if no rows overlap. Use validation for every choice and touch test once, at the end.",
            },
            {
                "q": "'More epochs always improve the model' - true or false?",
                "a": "False. More epochs almost always lower training loss, but validation loss typically bottoms out and then rises as the model starts fitting noise. The best checkpoint is the validation minimum, which is exactly why early stopping exists.",
            },
        ],
        "spoken_answer": (
            "Overfitting and underfitting are read from two curves. Underfitting: training and "
            "validation error are both high - the model is too weak, so add capacity or train "
            "longer. Overfitting: training error keeps falling while validation error flattens or "
            "rises - the model is memorising noise, so add data, augmentation, regularisation or "
            "stop early. In the demo, a degree-1 polynomial underfits, degree 3 is a good fit, and "
            "degree 6 interpolates the corrupted point and blows up on validation. The fix is "
            "driven by the gap, not by a single number, and the test set is touched once at the end."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ml.py the dl-overfitting-underfitting snippet fits a linear model and a fully grown decision tree on the same split and prints train and test scores. Which is high bias and which high variance?",
                "a": "Linear regression is high bias: both scores are moderate and the gap is small. The fully grown tree is high variance: training score is near perfect while the test score is much lower. Capping depth or minimum samples per leaf is the standard fix for the tree.",
            },
            {
                "q": "The dl-evaluation snippet in the same file prints a confusion matrix and a classification report instead of one accuracy number. Why does that matter when diagnosing a model?",
                "a": "Aggregate accuracy hides which class drives the error. Per-class precision and recall show whether validation error is concentrated in one slice, which changes the fix: more data for that class versus more regularisation overall.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move the corrupted point from the training set to the "
            "validation set and explain why the verdict table changes. Then add an L2 penalty to "
            "the fit and find the smallest penalty that turns degree 6 into a good fit."
        ),
        "common_errors": [
            "Judging the model by training loss alone",
            "Tuning on the test set and reporting it as an unbiased score",
            "Adding capacity when the model is already overfitting",
            "Regularising so hard that the model underfits",
            "Trusting a single aggregate metric instead of per-slice errors",
        ],
        "modifications": [
            "Add L2 regularisation to the normal equations and compare the degree-6 row.",
            "Use 5-fold cross-validation instead of one validation split.",
            "Increase the training set to 40 clean points and see which degree now wins.",
        ],
        "challenge": (
            "Implement early stopping over a sequence of polynomial degrees using only the "
            "validation error, then report the chosen model's error on a held-out test set."
        ),
        "interview": [
            {"q": "How do you tell overfitting from underfitting?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What would you do if train loss is low but validation loss is high?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does more training sometimes hurt?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-transfer-learning": {
        "depth": "full",
        "intro": (
            "In one sentence: transfer learning reuses representations learned on a large source "
            "task and adapts them to a target task with less data and compute. This topic covers "
            "the freezing strategy, what pretrained weights actually buy you, when they hurt, and "
            "a measured comparison of frozen, fine-tuned and from-scratch models."
        ),
        "what": (
            "Initialising from a model trained on a related task, then adapting it: freeze the "
            "backbone and train a new head, unfreeze some or all layers and fine-tune with a small "
            "learning rate, or use parameter-efficient methods such as LoRA or adapters. The "
            "source representation supplies features; the target data decides how much of it to keep."
        ),
        "why": (
            "Labelled target data is expensive, and pretrained features reduce sample complexity "
            "and training time - they are the default in vision and NLP. But transfer fails when "
            "the domain gap is large or the target set is small enough to overfit even a head, so "
            "the real skill is deciding what to freeze and proving the gain on your own distribution."
        ),
        "where": [
            "Fine-tuning an image backbone for a niche classifier",
            "Adapting a language model to a company's documents",
            "Adapting a speech model to a new accent",
            "Reusing tabular embeddings from a related prediction task",
        ],
        "how": [
            "Define the source and target distributions and check that they are actually related.",
            "Take the pretrained backbone and replace the head for the target label space.",
            "Freeze the backbone and train the head first - the cheap baseline.",
            "Evaluate on a held-out target split; that number is what you must beat.",
            "Unfreeze the top block with a smaller learning rate and re-evaluate.",
            "Progressively unfreeze while watching target validation and source validation (forgetting).",
            "Stop when target stops improving and keep the best checkpoint.",
            "Compare against training from scratch on the same budget; if transfer does not win, do not use it.",
        ],
        "tradeoffs": [
            "Frozen backbone: few parameters, fast, no forgetting, but can underfit a distant target.",
            "Full fine-tuning: adapts everything, best with plenty of data, but risks overfitting and catastrophic forgetting.",
            "Parameter-efficient tuning: cheap and forgets less, but adds moving parts and can lag full fine-tuning on a big domain shift.",
            "Learning rate: too high destroys the pretrained features, too low barely adapts.",
            "Domain gap: small gap favours freezing; large gap needs more unfrozen layers and more data.",
            "Target metric vs source metric: fine-tuning can improve one while silently degrading the other.",
        ],
        "architecture": [
            "source: large dataset -> pretraining -> backbone weights",
            "target: backbone (with frozen flags) -> new head -> target labels",
            "comparison: frozen vs partial vs full vs scratch on the same split and budget",
            "guards: target validation, source validation, trainable parameter count",
        ],
        "worked_example": (
            "A backbone is pretrained on a source task, then adapted to 24 labelled target "
            "examples. Freezing it updates 18 parameters and reaches target val 0.93 while "
            "keeping source accuracy 0.97. Unfreezing everything updates 130 parameters: target "
            "val rises only to 0.94, but source accuracy falls to 0.86 - the forgetting cost. A "
            "randomly initialised model with the same budget reaches 0.92 target and 0.83 source. "
            "With this little data, freezing is the best trade; the ordering can flip with more "
            "target data."
        ),
        "skeleton": '''import torch
import torch.nn as nn

torch.manual_seed(0)

def make_backbone():
    return nn.Sequential(nn.Linear(4, 8), nn.Tanh(), nn.Linear(8, 8), nn.Tanh())

# TODO: pretrain the backbone on a large source task
# TODO: snapshot the pretrained weights

# TODO: build a small target set and split train / validation

def run(mode):
    # TODO: rebuild the backbone and load the pretrained weights unless mode == "scratch"
    # TODO: set requires_grad = (mode != "frozen") on the backbone
    # TODO: attach a new head, train, and measure target train/val plus source accuracy
    ...

for mode in ("frozen", "finetune", "scratch"):
    print(mode, run(mode))
''',
        "implementation": '''import torch
import torch.nn as nn

torch.manual_seed(0)


def make_backbone():
    return nn.Sequential(nn.Linear(4, 8), nn.Tanh(), nn.Linear(8, 8), nn.Tanh())


# 1. Pretrain on a large related task (the "source domain").
backbone = make_backbone()
X_src = torch.randn(512, 4)
y_src = (X_src[:, 0] + X_src[:, 1] > 0).long()
src_model = nn.Sequential(backbone, nn.Linear(8, 2))
opt = torch.optim.SGD(src_model.parameters(), lr=0.05)
for _ in range(200):
    opt.zero_grad()
    nn.functional.cross_entropy(src_model(X_src), y_src).backward()
    opt.step()
pretrained = [p.detach().clone() for p in backbone.parameters()]

# 2. Small target set: a related task with only 24 labelled examples.
X = torch.randn(200, 4)
y = (X[:, 0] + X[:, 1] + 0.3 * X[:, 2] > 0).long()
Xtr, ytr, Xva, yva = X[:24], y[:24], X[24:], y[24:]


def run(mode):
    model_backbone = make_backbone()
    if mode != "scratch":
        for p, w in zip(model_backbone.parameters(), pretrained):
            p.data.copy_(w)
    for p in model_backbone.parameters():
        p.requires_grad = mode != "frozen"
    head = nn.Linear(8, 2)
    model = nn.Sequential(model_backbone, head)
    opt = torch.optim.SGD([p for p in model.parameters() if p.requires_grad], lr=0.05)
    for _ in range(300):
        opt.zero_grad()
        nn.functional.cross_entropy(model(Xtr), ytr).backward()
        opt.step()
    with torch.no_grad():
        tr = (model(Xtr).argmax(1) == ytr).float().mean().item()
        va = (model(Xva).argmax(1) == yva).float().mean().item()
        src = (model(X_src).argmax(1) == y_src).float().mean().item()
    params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return params, tr, va, src


for mode in ("frozen", "finetune", "scratch"):
    params, tr, va, src = run(mode)
    print(f"{mode:9s} trainable={params:3d} train={tr:.2f} val={va:.2f} source={src:.2f}")''',
        "line_notes": [
            "Pretraining runs first; `pretrained` snapshots the backbone weights before target training.",
            "Every run rebuilds the backbone from the same initialisation, so the three rows are comparable.",
            "requires_grad=False removes the backbone from the optimizer and from the trainable count.",
            "The head is always trainable; freezing changes only the backbone.",
            "Source accuracy after target training is a forgetting probe, not the target metric.",
        ],
        "expected_output": """frozen    trainable= 18 train=0.96 val=0.93 source=0.97
finetune  trainable=130 train=1.00 val=0.94 source=0.86
scratch   trainable=130 train=1.00 val=0.92 source=0.83""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "You unfreeze the backbone and target accuracy does not move. Before adding epochs, "
            "check five things: is the head actually in the optimizer; is the learning rate small "
            "enough not to destroy the features but large enough to move them; is the target split "
            "leaking; did you accidentally leave requires_grad False; and is the bottleneck the "
            "data (few examples, label noise) rather than the model. The most common real bug is "
            "unfreezing with the same large learning rate used for the head - source accuracy "
            "collapses and target never recovers. Diagnose it with the source-accuracy probe and a "
            "learning-rate sweep, not by staring at the target loss."
        ),
        "followups": [
            {
                "q": "Why freeze the backbone at all?",
                "a": "With few target labels the head has few parameters, so it generalises. Updating millions of backbone weights on 24 examples memorises them and destroys the features that made transfer worthwhile. Freezing is a strong prior, not laziness.",
            },
            {
                "q": "When would you unfreeze more layers?",
                "a": "When target validation keeps improving as you unfreeze, and you have enough data to support it. Unfreeze from the top - the most task-specific layers - downward, and give lower layers a smaller learning rate. Stop at the point where target gains are paid for by source collapse or overfitting.",
            },
            {
                "q": "What is catastrophic forgetting?",
                "a": "Target training overwrites source features, so performance on the source (or on other target slices) drops. You see it as source accuracy falling while target accuracy rises. Mitigations: lower learning rate, fewer epochs, parameter-efficient tuning, replay of source data, or regularisation such as EWC.",
            },
            {
                "q": "How do you split the target data?",
                "a": "Train, validation and test, with the validation set used for every freezing and learning-rate decision and the test set touched once. Keep a held-out sample of the source distribution as a forgetting probe, and remove near-duplicates across splits - pretrained models have often seen similar data, so leakage is easy to miss.",
            },
            {
                "q": "Does a pretrained model always help?",
                "a": "No - that is the misconception. A large domain gap, a different modality, or a target with plenty of data can make pretrained features no better than scratch. Transfer is a hypothesis you test on your own distribution, which is exactly what the three-row comparison does.",
            },
        ],
        "spoken_answer": (
            "Transfer learning reuses a model trained on a large source task and adapts it to a "
            "target task. The default strategy is freeze the backbone, train a new head, and only "
            "then unfreeze the top layers with a smaller learning rate. The pretrained features buy "
            "sample efficiency, but they are not guaranteed to help: a large domain gap or a tiny "
            "target set can make things worse. So I always compare frozen, fine-tuned and scratch "
            "on the same split and budget, and I watch source accuracy as a forgetting probe. In "
            "the demo, freezing matched full fine-tuning on the target while preserving source "
            "accuracy, which is the trade I would start with."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ml.py the dl-transfer-learning snippet sets requires_grad = False on the backbone and attaches a new head. Why does the printed trainable-parameter count include only the head?",
                "a": "The count is sum(p.numel() for p in model.parameters() if p.requires_grad), and the frozen backbone parameters have requires_grad False, so they are excluded. For an 8-to-4 backbone layer and a 4-to-2 head, the head alone is 4*2 + 2 = 10 parameters.",
            },
            {
                "q": "The same snippet builds the head and prints its output shape but never calls an optimizer. What is missing if you want to actually fine-tune?",
                "a": "An optimizer over the parameters that require gradients (the head), a loss, backward() and step() inside a loop. Without that, the snippet only demonstrates the freezing mechanics and parameter counting - it never updates a weight.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then cut the target set from 24 to 8 examples and explain what "
            "happens to the frozen-versus-fine-tune gap. Then raise the fine-tuning learning rate "
            "to 0.5 and watch the source-accuracy column."
        ),
        "common_errors": [
            "Fine-tuning with the same large learning rate used for the head",
            "Forgetting to freeze BatchNorm statistics as well as weights",
            "Reporting source accuracy as if it were target accuracy",
            "Never comparing against training from scratch",
            "Tuning on the target test set after every unfreeze decision",
        ],
        "modifications": [
            "Add a mode that unfreezes only the last backbone layer and compare the four rows.",
            "Use discriminative learning rates (backbone lr/10, head lr) and re-measure.",
            "Shift the target distribution (scale X by 3) and see which mode wins now.",
        ],
        "challenge": (
            "Implement a two-stage schedule: train the head for 100 steps, then unfreeze the top "
            "backbone layer with a tenth of the learning rate. Report target and source accuracy "
            "after each stage."
        ),
        "interview": [
            {"q": "When do you freeze a backbone and when do you fine-tune it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is catastrophic forgetting and how do you detect it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you prove transfer learning helped your project?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-augmentation": {
        "depth": "full",
        "intro": (
            "In one sentence: augmentation manufactures extra training examples with transformations "
            "that keep the label true, trading compute for effective data. This topic covers which "
            "transforms are safe for which label, how to match augmentation to the test "
            "distribution, and the bugs that come from augmenting the wrong split."
        ),
        "what": (
            "A family of transforms applied to training inputs whose meaning - and therefore label - "
            "is unchanged: flips and crops for images, paraphrase and back-translation for text, "
            "masking for sequences, mixup for interpolation. It acts as a regulariser and encodes "
            "the invariances you believe the task has."
        ),
        "why": (
            "More effective data means less overfitting and better generalisation when labels are "
            "scarce. It also teaches the model the invariances you actually care about - but only "
            "if the transform really preserves the label. Applied to the wrong split or the wrong "
            "class, augmentation silently trains on noise."
        ),
        "where": [
            "Image classification with flips, crops and colour jitter",
            "OCR with rotation, blur and contrast changes",
            "Text classification with paraphrase or back-translation",
            "Speech with time stretching and background noise",
        ],
        "how": [
            "State the invariances the task actually has: is a flipped digit still the same digit?",
            "Implement each transform and check that it preserves the label on samples you inspect.",
            "Apply transforms only to the training split; keep validation and test clean.",
            "Tune the strength: too weak does nothing, too strong turns data into noise.",
            "Re-evaluate - augmentation should improve validation, not just training.",
            "For text stay conservative: paraphrase can change meaning or sentiment.",
            "Audit per class: a transform safe for one class may not be safe for another.",
        ],
        "tradeoffs": [
            "Stronger augmentation regularises more but makes optimisation harder and can inject label noise.",
            "It costs compute every epoch, or storage if you materialise the outputs.",
            "Flips are free for natural images but wrong for text and often for digits.",
            "Mixup improves calibration but can hurt fine-grained labels.",
            "On-the-fly augmentation saves memory but can bottleneck the GPU; offline is easier to inspect but multiplies storage.",
            "Matching the test distribution helps accuracy, but a transform that is too realistic can leak test information if tuned on it.",
        ],
        "architecture": [
            "training path: input -> random transform -> model -> loss",
            "validation path: identity transform -> comparable metric",
            "audit: per-class label-preservation check plus visual samples",
            "policy: which transforms, at what strength, for which dataset",
        ],
        "worked_example": (
            "An 8x8 'T' with sensor noise: horizontal flip and brightness keep the toy label (ink "
            "heavier on top), while vertical flip turns the T upside down and flips the label. The "
            "crop changes shape from (8, 8) to (6, 4) - a reminder that a transform must also "
            "preserve the shape the model expects. rot90 happened to keep this toy label, which is "
            "exactly why you test instead of assuming: on digit data a 180-degree rotation turns 6 into 9."
        ),
        "skeleton": '''import numpy as np

rng = np.random.default_rng(0)
# TODO: build an 8x8 image with a top bar and a stem, plus small noise

def label(im):
    """TODO: toy label - ink heavier in the top half?"""

transforms = {
    "identity": lambda im: im,
    # TODO: hflip, vflip, crop, brightness, rot90
}

base = label(img)
# TODO: apply every transform, print shape, mean, label and whether the label survived
''',
        "implementation": '''import numpy as np

rng = np.random.default_rng(0)
img = np.zeros((8, 8))
img[1, :] = 1.0          # top bar of a "T"
img[:, 4] = 1.0          # stem
img = np.clip(img + rng.normal(0, 0.05, img.shape), 0, 1)   # sensor noise


def label(im):
    """Toy label: is the ink heavier in the top half than the bottom half?"""
    return int(im[: len(im) // 2].sum() > im[len(im) // 2 :].sum())


transforms = {
    "identity": lambda im: im,
    "hflip": lambda im: im[:, ::-1],
    "vflip": lambda im: im[::-1],
    "crop": lambda im: im[1:7, 2:6],
    "brightness": lambda im: np.clip(im * 1.2, 0, 1),
    "rot90": lambda im: np.rot90(im),
}

base = label(img)
print(f"original label={base} shape={img.shape}")
for name, fn in transforms.items():
    out = fn(img)
    print(f"{name:10s} shape={out.shape} mean={out.mean():.3f} label={label(out)} keeps_label={label(out) == base}")''',
        "line_notes": [
            "The label is a function of the image, so every transform can be checked against it automatically.",
            "Noise is added before the transforms: augmentation should make the model robust to noise, not define it.",
            "The crop changes shape; printing it exposes the problem instead of failing later in a Linear layer.",
            "keeps_label is computed, not hard-coded - that is the audit that scales to a real dataset.",
            "Brightness is clipped to [0, 1] because an out-of-range image is a silent training bug.",
        ],
        "expected_output": """original label=1 shape=(8, 8)
identity   shape=(8, 8) mean=0.247 label=1 keeps_label=True
hflip      shape=(8, 8) mean=0.247 label=1 keeps_label=True
vflip      shape=(8, 8) mean=0.247 label=0 keeps_label=False
crop       shape=(6, 4) mean=0.380 label=1 keeps_label=True
brightness shape=(8, 8) mean=0.258 label=1 keeps_label=True
rot90      shape=(8, 8) mean=0.247 label=1 keeps_label=True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Validation accuracy got worse after you added augmentation. Check the split first: if "
            "random transforms are applied to validation, the metric becomes noisy and no longer "
            "comparable across epochs. Then check label preservation per class - vertical flip is "
            "wrong for digits, rotation is wrong for 6 and 9, and paraphrase can flip sentiment. "
            "Then check strength: an aggressive crop can cut the object out entirely. Diagnose by "
            "dumping nine augmented samples per class and eyeballing them, and by comparing "
            "per-class accuracy before and after."
        ),
        "followups": [
            {
                "q": "Why must augmentation be applied to the training split only?",
                "a": "Validation and test must measure the real distribution. Augmenting them changes what you measure and makes epochs incomparable. Test-time augmentation is a separate, deliberate technique: average predictions over a few transforms at inference, and only after the decision is made on clean validation.",
            },
            {
                "q": "How do you choose augmentation strength?",
                "a": "One transform at a time, against validation: sweep the strength, watch accuracy and calibration, and stop before the model starts underfitting. The honest signal is validation, not how pretty the augmented batch looks.",
            },
            {
                "q": "Which augmentations are safe for text?",
                "a": "Small audited ones: back-translation, synonym replacement, random masking or deletion, and careful paraphrase. Sentiment, negation and named entities are easy to break. Generate, then verify the label of a sample; an LLM paraphraser is powerful but is not automatically label-preserving.",
            },
            {
                "q": "What is mixup, and when does it hurt?",
                "a": "Mixup forms convex combinations of inputs and their labels, which smooths the decision boundary and often improves calibration. It can hurt fine-grained tasks and small datasets, where blending two classes creates an ambiguous target that the model cannot resolve.",
            },
            {
                "q": "Is augmentation a substitute for more data?",
                "a": "No. It encodes known invariances and reduces variance, but it cannot add new information. It will not fix label noise, a distribution gap or a missing feature - real data does that. Use augmentation as a regulariser, not as a data-collection strategy.",
            },
        ],
        "spoken_answer": (
            "Augmentation creates extra training examples with transformations that keep the label "
            "true - flips and crops for images, paraphrase for text. It regularises the model and "
            "encodes invariances, so it helps most when labels are scarce. The non-negotiable rule "
            "is label preservation: a vertical flip is fine for a cat but turns a 6 into a 9, and "
            "paraphrase can flip sentiment. I apply it only to the training split, audit it per "
            "class, and tune strength on validation. If validation gets worse, I check the split "
            "first, then the label audit, then the strength - in that order."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ml.py the dl-augmentation snippet applies flip, random_crop, rot90 and colour jitter to one 8x8 image. Why should those transforms be applied only to the training split?",
                "a": "They are a training-time regulariser. Applied to validation or test they change the distribution being measured, so the score is no longer comparable across epochs or to the clean baseline. Test-time augmentation is a separate deliberate averaging technique.",
            },
            {
                "q": "The same snippet prints each augmented output's shape and mean. Why print the shape?",
                "a": "random_crop returns a smaller image than the original, so a model that expects a fixed input size would break. Printing the shape exposes that immediately, and the mean shows how much brightness jitter actually changed the pixels.",
            },
        ],
        "exercise": (
            "Run the audit unchanged. Then swap the 'T' for a '7' and re-run: which transforms now "
            "break the top-heavy label? Then add a gaussian-noise transform and decide whether it is "
            "label-preserving."
        ),
        "common_errors": [
            "Applying random augmentation to the validation or test split",
            "Using horizontal flips on text or vertical flips on digits",
            "Rotating 6 and 9 without relabelling",
            "Cranking strength until the model underfits",
            "Forgetting to clip pixel values after brightness or noise changes",
        ],
        "modifications": [
            "Add a gaussian-noise transform and compare its effect with brightness.",
            "Make the crop random and print the resulting shape distribution.",
            "Run the same audit per class over a small digit set and list the safe transforms.",
        ],
        "challenge": (
            "Build a label-preservation audit over a small digit set: for every transform and class, "
            "flag outputs whose label changed, then train only with the transforms that are safe for "
            "all classes."
        ),
        "interview": [
            {"q": "Which augmentations would you use for a medical imaging classifier?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can augmentation hurt accuracy?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you augment text without changing the label?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-evaluation": {
        "depth": "full",
        "intro": (
            "In one sentence: an NLP metric is only meaningful if it matches the task and the cost "
            "of its errors, and one aggregate number never decides quality. This topic covers "
            "extraction versus generation metrics, why BLEU and ROUGE disagree, how to slice, and "
            "how to calibrate an LLM judge."
        ),
        "what": (
            "Evaluating NLP systems: task-appropriate automatic metrics (exact match and span F1 "
            "for extraction, macro-F1 and PR-AUC for imbalanced classification, BLEU/ROUGE/COMET "
            "for generation), per-slice analysis, and human or LLM-judge evaluation with "
            "calibration."
        ),
        "why": (
            "Models are compared, selected and shipped on metrics, so the wrong metric optimises "
            "the wrong behaviour. A summariser can win BLEU while being less faithful, and an "
            "extractor can look good on average while failing one entity type. Interviews probe "
            "whether you can pick a metric and defend it."
        ),
        "where": [
            "Comparing two summarisation models",
            "Evaluating entity extraction per entity type",
            "Monitoring a classifier under class imbalance",
            "Calibrating an LLM judge against human ratings",
        ],
        "how": [
            "Define the task output and the cost of each error type.",
            "Choose the metric: exact match or span F1 for extraction, macro-F1 and PR-AUC for rare classes, BLEU/ROUGE/COMET for generation.",
            "Build a small labelled evaluation set that covers the slices you care about.",
            "Report the aggregate and the per-slice numbers (domain, length, entity type).",
            "Inspect actual errors, not only scores.",
            "For generation, add human checks - never ship on BLEU alone.",
            "If an LLM judges, calibrate it against human labels and control position and verbosity bias.",
        ],
        "tradeoffs": [
            "BLEU: cheap and reproducible, but it rewards n-gram overlap, ignores meaning and is precision-oriented.",
            "ROUGE: recall-oriented, still surface overlap, and can reward generic text.",
            "COMET and other learned metrics: better human correlation, but costlier and model-dependent.",
            "Exact match: strict and brittle to formatting; span F1 gives partial credit.",
            "Macro-F1: treats classes equally, but is sensitive to rare-class noise; micro and accuracy are dominated by the majority.",
            "LLM judge: scalable and semantic, but biased, expensive and in need of calibration.",
            "Human evaluation: the gold standard, but slow, noisy and hard to reproduce.",
        ],
        "architecture": [
            "data: a labelled set with the slices you care about",
            "metrics: one task metric plus per-slice breakdowns",
            "judge: prompt -> scores -> calibration against human labels",
            "decision: compare systems, inspect errors, then ship",
        ],
        "worked_example": (
            "For the reference 'the cat sat on the mat': a one-word substitution keeps BLEU-2 at "
            "0.707 and ROUGE-L at 0.833; the fluent-but-empty 'the the the the' gets BLEU 0.000 "
            "because it has no bigram matches, yet ROUGE-L 0.400 because 'the' occurs twice as a "
            "subsequence; the too-short 'the cat' gets BLEU 0.135 from the brevity penalty. For "
            "entity extraction, exact span plus type matching gives F1 0.50 when one entity's type "
            "is wrong, while ignoring the type gives 1.00 - the metric choice changes the conclusion."
        ),
        "skeleton": '''import math
from collections import Counter

ref = "the cat sat on the mat".split()
candidates = {
    "one substitution": "the cat sat on a mat".split(),
    "empty fluent": "the the the the".split(),
    "too short": "the cat".split(),
}

def ngrams(tokens, n):
    # TODO: Counter of every n-gram tuple

def bleu(cand, ref, n=2):
    # TODO: clipped n-gram precisions + brevity penalty
    # 0 if any precision is 0

def lcs(a, b):
    # TODO: dynamic-programming longest common subsequence length

def rouge_l(cand, ref):
    # TODO: LCS-based precision, recall and F1

for name, cand in candidates.items():
    print(f"{name:16s} BLEU-2={bleu(cand, ref):.3f} ROUGE-L={rouge_l(cand, ref):.3f}")

# TODO: the same entity predictions under exact span+type matching and entity-only matching
''',
        "implementation": '''import math
from collections import Counter

ref = "the cat sat on the mat".split()
candidates = {
    "one substitution": "the cat sat on a mat".split(),
    "empty fluent": "the the the the".split(),
    "too short": "the cat".split(),
}


def ngrams(tokens, n):
    return Counter(tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1))


def bleu(cand, ref, n=2):
    precisions = []
    for k in range(1, n + 1):
        c, r = ngrams(cand, k), ngrams(ref, k)
        overlap = sum(min(count, r[gram]) for gram, count in c.items())
        precisions.append(overlap / max(1, sum(c.values())))
    brevity = 1.0 if len(cand) >= len(ref) else math.exp(1 - len(ref) / max(1, len(cand)))
    if min(precisions) == 0:
        return 0.0
    return brevity * math.exp(sum(math.log(p) for p in precisions) / n)


def lcs(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1]


def rouge_l(cand, ref):
    common = lcs(cand, ref)
    if common == 0:
        return 0.0
    p, r = common / len(cand), common / len(ref)
    return 2 * p * r / (p + r)


for name, cand in candidates.items():
    print(f"{name:16s} BLEU-2={bleu(cand, ref):.3f} ROUGE-L={rouge_l(cand, ref):.3f}")

gold = {("Paris", "LOC"), ("Acme", "ORG")}
pred = {("Paris", "LOC"), ("Acme", "MISC")}
tp = len(gold & pred)
p, r = tp / len(pred), tp / len(gold)
print(f"exact span+type  P={p:.2f} R={r:.2f} F1={2 * p * r / (p + r):.2f}")
tp = len({e for e, _ in gold} & {e for e, _ in pred})
p, r = tp / len(pred), tp / len(gold)
print(f"entity only      P={p:.2f} R={r:.2f} F1={2 * p * r / (p + r):.2f}")''',
        "line_notes": [
            "Clipped n-gram counts stop repeated words from inflating precision.",
            "The brevity penalty punishes short candidates that would otherwise have high precision.",
            "min(precisions) == 0 returns BLEU 0: one missing bigram kills the score.",
            "ROUGE-L uses the longest common subsequence, so it credits order but not exact spans.",
            "The entity block computes the same predictions under two matching rules to show metric sensitivity.",
        ],
        "expected_output": """one substitution BLEU-2=0.707 ROUGE-L=0.833
empty fluent     BLEU-2=0.000 ROUGE-L=0.400
too short        BLEU-2=0.135 ROUGE-L=0.500
exact span+type  P=0.50 R=0.50 F1=0.50
entity only      P=1.00 R=1.00 F1=1.00""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A summariser improves BLEU but users say it is worse. Do not tune BLEU harder. Check "
            "(1) whether the references match the output's style and length, (2) whether BLEU is "
            "rewarding copied input, (3) what the per-length slices say, and (4) run a pairwise "
            "human or calibrated-judge evaluation. The usual cause is that BLEU rewards overlap "
            "while users care about faithfulness and coverage. Add a faithfulness check and report "
            "both. The mirror-image bug: macro-F1 drops while accuracy rises - inspect per-class "
            "recall, because the model is trading a rare class for the majority."
        ),
        "followups": [
            {
                "q": "Why can BLEU be high for a bad summary?",
                "a": "BLEU only counts clipped n-gram overlap, so a summary that copies phrases from the reference (or from a lead-biased source) scores well even if it is incoherent or unfaithful. It also ignores recall and meaning entirely. That is why generation work pairs BLEU with ROUGE, a learned metric and human checks.",
            },
            {
                "q": "When do you prefer macro-F1 over accuracy?",
                "a": "Whenever classes are imbalanced. Accuracy is dominated by the majority class, so a model that never predicts the rare class can look excellent. Macro-F1 averages per-class F1, so each class counts equally and the rare-class failure is visible. The cost is that macro-F1 is noisy when a class has very few examples.",
            },
            {
                "q": "How do you calibrate an LLM judge?",
                "a": "Label a sample by hand, measure agreement (for example Cohen's kappa) between the judge and the humans, and iterate on the rubric until it is acceptable. Control known biases: swap the order of two candidates to test position bias, keep lengths comparable to test verbosity bias, and re-calibrate whenever the judge model or prompt changes.",
            },
            {
                "q": "What is the difference between intrinsic and extrinsic evaluation?",
                "a": "Intrinsic measures the component in isolation - perplexity, BLEU, span F1. Extrinsic measures the downstream task or user outcome - does the assistant resolve the ticket. Intrinsic metrics are cheap and reproducible; extrinsic ones are what actually matters. A model can improve intrinsically and still hurt the product.",
            },
            {
                "q": "How do you evaluate an entity-extraction model?",
                "a": "Define the matching rule first (exact span, span plus type, or partial), then report precision, recall and F1 per entity type and overall, plus a confusion matrix between types. Slice by text domain and length, and inspect false positives on the O class. A single micro-F1 hides the type that is failing.",
            },
        ],
        "spoken_answer": (
            "Evaluation has to match the task. For extraction I use exact match and span F1 per "
            "entity type; for imbalanced classification, macro-F1 and PR-AUC; for generation, BLEU "
            "and ROUGE with human checks, because n-gram overlap is not meaning. I always slice by "
            "domain, length and class, and I inspect errors instead of trusting one aggregate "
            "number. If I use an LLM judge, I calibrate it against human labels and test position "
            "and verbosity bias. The key mindset: a metric is a proxy, and every proxy can be "
            "gamed or can silently disagree with the user."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py scores answers on five weighted dimensions (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10). What kind of metric is that, and what does it miss?",
                "a": "It is a deterministic rubric - a heuristic metric over surface and keyword signals. It is reproducible and cheap, but it can reward structure and connectives without understanding correctness, which is why the module bounds the LLM's contribution and why judge.py exists as a separate semantic check.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py labels answers correct, wrong, keyword_dump and too_short, and requires every correct answer to outrank every bad one. Why is that ranking condition stronger than an average score?",
                "a": "An average can look good while the ranking is wrong - a judge that loves keyword dumps can still have a fine mean if most answers are easy. The pairwise condition forces separation on the hard negatives. scripts/run_answer_set.py checks it against a real judge; the unit tests use a fake judge for the plumbing.",
            },
            {
                "q": "judge.py's SYSTEM_RULES say never reward keyword stuffing and that a fluent wrong answer is worse than a plain correct one. How does that relate to BLEU?",
                "a": "BLEU is essentially a keyword-stuffing metric: it rewards n-gram overlap. The judge prompt encodes the opposite preference, which is exactly why generation systems need a semantic check on top of overlap metrics - and why the metric must match the cost of each error.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a candidate that copies the reference exactly and "
            "explain why BLEU is 1.0. Then change the matching rule in the entity block to "
            "span-only (ignore the type) and describe how the conclusion changes."
        ),
        "common_errors": [
            "Using accuracy on an imbalanced classification problem",
            "Shipping a generation system on BLEU alone",
            "Comparing BLEU scores computed with different tokenisations",
            "Tuning the metric on the test set",
            "Trusting an LLM judge that was never calibrated against humans",
        ],
        "modifications": [
            "Add a fourth candidate that repeats one correct word and compare all three metrics.",
            "Replace the entity F1 with a per-type macro average and see which type dominates.",
            "Add a length slice to the summarisation comparison and explain the difference.",
        ],
        "challenge": (
            "Write a pairwise judge harness: give an LLM two summaries, ask which is better, swap "
            "the order, and report agreement. Explain what disagreement means and how you would "
            "resolve it."
        ),
        "interview": [
            {"q": "Which metrics would you use for a summarisation system and why?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate an LLM judge?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is accuracy the wrong metric for fraud detection?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-opencv": {
        "depth": "full",
        "intro": (
            "In one sentence: classical computer vision turns an image into a decision with a chain "
            "of explicit operations - colour conversion, filtering, thresholding, edges, contours - "
            "and every step is inspectable. OpenCV is the standard library for it. This topic "
            "rebuilds the core of that pipeline in plain Python so the mechanism is visible, then "
            "maps it back to the cv2 calls."
        ),
        "what": (
            "The classical image-processing pipeline: colour conversion, resizing, filtering, "
            "thresholding, edge detection, morphology, contours and drawing. In OpenCV these are "
            "cv2.cvtColor, cv2.GaussianBlur, cv2.Sobel/Canny, cv2.threshold, cv2.findContours and "
            "cv2.drawContours."
        ),
        "why": (
            "Even with deep models, most vision systems preprocess with these tools, and classical "
            "pipelines are fast, interpretable baselines for receipts, quality inspection and data "
            "cleaning. Interviews ask when classical beats a CNN and whether you understand BGR, "
            "dtypes and value ranges."
        ),
        "where": [
            "Receipt and document preprocessing before OCR",
            "Manufacturing quality inspection",
            "Motion or brightness checks in video",
            "Data cleaning and visualisation for a vision dataset",
        ],
        "how": [
            "Read the image and know its dtype and range (uint8 0-255 vs float 0-1).",
            "Convert colour spaces deliberately - OpenCV loads BGR, not RGB.",
            "Resize and denoise; blur before edge detection.",
            "Threshold or detect edges to get a binary mask.",
            "Find connected components or contours on the binary mask.",
            "Filter components by area, shape or position.",
            "Draw or crop the accepted regions, and visualise every intermediate step.",
        ],
        "tradeoffs": [
            "Gaussian vs box blur: better noise removal vs cheaper and simpler.",
            "Canny vs thresholded Sobel: thin hysteresis edges vs a simple gradient map.",
            "Global vs adaptive threshold: fast but sensitive to lighting vs robust to uneven illumination.",
            "Classical vs CNN: interpretable, fast and training-free vs brittle to appearance changes.",
            "Morphology: cleans masks but can merge or erase small objects.",
            "Colour vs grayscale: colour helps segmentation but triples the cost.",
        ],
        "architecture": [
            "input BGR uint8 -> colour convert -> resize -> blur",
            "-> threshold or edges -> morphology -> contours",
            "-> filter by area -> draw or crop -> inspect",
            "quality gate: save and look at each intermediate image",
        ],
        "worked_example": (
            "An 8x8 image with a 3x3 bright square: treating a pixel as BGR gives luminance 21.8, "
            "treating it as RGB gives 18.1 - a silent colour bug. Box blur spreads the square, "
            "Sobel shows its outline, and thresholding the blurred image yields one connected "
            "component with bounding box (3, 2, 5, 4). The area is 5, not 9, because blur pulled "
            "the corners below the threshold - exactly the detail you only see by inspecting the "
            "mask."
        ),
        "skeleton": '''image = [[0] * 8 for _ in range(8)]
# TODO: draw a bright 3x3 square and add two noise specks

def blur(img):
    # TODO: 3x3 mean filter over the valid neighbourhood

def sobel(img):
    # TODO: 3x3 Sobel gx and gy, return the gradient magnitude

def components(mask):
    # TODO: 4-connected flood fill, return (x0, y0, x1, y1, area) per component

smoothed = blur(image)
# TODO: print the edge map as ASCII
mask = [[1 if v > 100 else 0 for v in row] for row in smoothed]
# TODO: print the component boxes
''',
        "implementation": '''image = [[0] * 8 for _ in range(8)]
for y in range(2, 5):
    for x in range(3, 6):
        image[y][x] = 200
image[1][1] = 40          # sensor speck
image[6][6] = 35

# OpenCV stores colour as BGR; using RGB order silently changes luminance.
b, g, r = 10, 20, 30
print(f"as BGR: {0.299 * r + 0.587 * g + 0.114 * b:.1f}  as RGB: {0.299 * b + 0.587 * g + 0.114 * r:.1f}")


def blur(img):
    h, w = len(img), len(img[0])
    return [[round(sum(img[yy][xx] for yy in range(max(0, y - 1), min(h, y + 2))
                          for xx in range(max(0, x - 1), min(w, x + 2)))
                   / len([1 for yy in range(max(0, y - 1), min(h, y + 2))
                          for xx in range(max(0, x - 1), min(w, x + 2))]))
             for x in range(w)] for y in range(h)]


def sobel(img):
    kx = [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]
    ky = [[-1, -2, -1], [0, 0, 0], [1, 2, 1]]
    h, w = len(img), len(img[0])
    out = [[0] * w for _ in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            gx = sum(kx[i][j] * img[y + i - 1][x + j - 1] for i in range(3) for j in range(3))
            gy = sum(ky[i][j] * img[y + i - 1][x + j - 1] for i in range(3) for j in range(3))
            out[y][x] = round((gx * gx + gy * gy) ** 0.5)
    return out


smoothed = blur(image)
edges = sobel(smoothed)
print("edge map (|grad| > 150):")
for row in edges:
    print("".join("#" if v > 150 else "." for v in row))

mask = [[1 if v > 100 else 0 for v in row] for row in smoothed]
seen = [[False] * 8 for _ in range(8)]
boxes = []
for y in range(8):
    for x in range(8):
        if mask[y][x] and not seen[y][x]:
            stack, pts = [(y, x)], []
            seen[y][x] = True
            while stack:
                cy, cx = stack.pop()
                pts.append((cy, cx))
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < 8 and 0 <= nx < 8 and mask[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((ny, nx))
            ys, xs = [p[0] for p in pts], [p[1] for p in pts]
            boxes.append((min(xs), min(ys), max(xs), max(ys), len(pts)))
print("components (x0, y0, x1, y1, area):", boxes)''',
        "line_notes": [
            "The BGR/RGB check is a one-line demonstration of the convention bug.",
            "The blur averages only the valid neighbourhood, so borders do not darken artificially.",
            "The Sobel kernels estimate horizontal and vertical derivatives; the magnitude combines them.",
            "Thresholding happens on the smoothed image, not the raw one, or noise speckle becomes a component.",
            "The flood fill is 4-connected; 8-connectivity would merge diagonal pixels.",
            "The box is (x0, y0, x1, y1), the order you need for cropping.",
        ],
        "expected_output": """as BGR: 21.8  as RGB: 18.1
edge map (|grad| > 150):
........
..#####.
.######.
.###.##.
.######.
..#####.
...###..
........
components (x0, y0, x1, y1, area): [(3, 2, 5, 4, 5)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Your contour count jumps from 1 to 40. Do not lower the area filter first - dump the "
            "mask. Noise that survived thresholding is the usual cause: fix the order (blur, then "
            "threshold, then morphology) and re-check. If the object disappears instead, the "
            "threshold is too high or the blur too strong. If two objects merge, the morphology "
            "kernel is too large or they touch after blurring. A bounding box that is one pixel "
            "off usually means you mixed (row, col) with (x, y). In the demo the component area is "
            "5 rather than 9 because blur pushed the square's corners below the threshold - "
            "inspect the intermediate images instead of guessing."
        ),
        "followups": [
            {
                "q": "When is classical CV better than a CNN?",
                "a": "When the appearance is well defined and controlled, data is scarce, speed or interpretability matters, or you need a deterministic baseline. A CNN wins when appearance varies, semantics are needed, or the pipeline would need dozens of hand-tuned thresholds. Often the right answer is classical preprocessing plus a small learned model.",
            },
            {
                "q": "Why does OpenCV use BGR?",
                "a": "It inherited a capture-oriented convention from early camera libraries. cv2.imread returns BGR, while matplotlib expects RGB, so displaying without conversion swaps red and blue. Convert explicitly with cv2.cvtColor(img, cv2.COLOR_BGR2RGB) whenever you cross library boundaries.",
            },
            {
                "q": "Why blur before edge detection?",
                "a": "Derivatives amplify noise: a single speck can dominate the gradient. Smoothing first gives cleaner edges. The trade-off is that too much blur erases thin structures, so the kernel size must match the scale of what you want to detect.",
            },
            {
                "q": "What does findContours need as input?",
                "a": "A single-channel binary image - the output of thresholding or Canny, usually uint8. Passing a grayscale or colour image gives nonsense or an error. Version differences also matter: older OpenCV returned three values, newer versions return two, so pin and check the API.",
            },
            {
                "q": "How would you handle uneven lighting on a receipt photo?",
                "a": "Adaptive thresholding (local mean or Gaussian) instead of a global cut, or illumination correction: divide the image by a heavily blurred version before thresholding. Then morphology cleans the text mask. Always look at the intermediate mask, because uneven lighting failures are obvious there and invisible in the final OCR string.",
            },
        ],
        "spoken_answer": (
            "Classical CV is a chain of explicit operations: convert colour, resize, blur, threshold "
            "or detect edges, then find contours or connected components and filter them. OpenCV "
            "implements all of it, but the concepts matter more than the calls. The two classic "
            "traps are the BGR convention and the dtype/range - an image that looks right but is "
            "float 0-1 instead of uint8 0-255 will make thresholding behave strangely. I visualise "
            "every intermediate step, because a bad mask is obvious there and invisible in the "
            "final result. Classical pipelines are fast, interpretable baselines and often the "
            "right preprocessing even before a deep model."
        ),
        "project_drill": [
            {
                "q": "The header of app/coach/content/mentor_code_ml.py says cv-opencv is skipped because OpenCV is not installed. What does that tell you about reproducing a tutorial?",
                "a": "A lesson is not just code - it is code plus its dependency environment. If cv2 is missing, the honest options are to pin and install it, or to reimplement the core operations. This blueprint reimplements grayscale, blur, Sobel, thresholding and connected components in pure Python so the pipeline still runs anywhere.",
            },
            {
                "q": "The same header restricts the file's snippets to the standard library plus numpy, pandas, scikit-learn and torch. Why does the implementation here use plain Python lists instead of numpy?",
                "a": "The operations are tiny 8x8 examples where clarity matters more than speed, and plain lists remove every dependency. On real images numpy vectorisation would be the right choice: the same Sobel is a handful of array operations instead of four nested loops.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then lower the component threshold from 100 to 80 and explain "
            "why the area becomes 9 with the same bounding box. Then raise the Sobel threshold to "
            "300 and describe what disappears from the edge map."
        ),
        "common_errors": [
            "Treating a BGR image as RGB",
            "Thresholding a noisy image without blurring first",
            "Passing a grayscale image to findContours",
            "Mixing (x, y) with (row, col) when cropping or drawing",
            "Forgetting the dtype and range after normalising to 0-1",
        ],
        "modifications": [
            "Add adaptive thresholding and compare the mask with the global cut.",
            "Add a morphology open/close step and describe what it removes.",
            "Draw the accepted bounding box back onto the image and print it as ASCII.",
        ],
        "challenge": (
            "Implement Otsu's threshold from scratch on an 8-bit histogram and compare it with the "
            "fixed threshold on an image with a gradient background."
        ),
        "interview": [
            {"q": "When is classical CV better than a CNN?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Walk me through a preprocessing pipeline for OCR.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does OpenCV use BGR and when does it bite you?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
}
