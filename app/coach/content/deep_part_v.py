"""Deep topic batch V: SVM, LSTM/GRU, word embeddings, detection, VLM, Q-learning."""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ml-svm": {
        "depth": "full",
        "intro": (
            "In one sentence: an SVM finds the hyperplane with the widest margin between the "
            "classes, and the kernel trick lets it do that in a space it never computes "
            "explicitly. This lesson covers the primal and dual views, what C really controls, "
            "an exact SMO solver you can run, and the follow-ups interviewers use to separate "
            "memorisation from understanding."
        ),
        "what": (
            "A support vector machine is a maximum-margin classifier. For separable data it "
            "chooses the separating hyperplane whose distance to the nearest point on either "
            "side is largest. The soft-margin version allows violations, priced by C, and "
            "kernels replace dot products so the same algorithm fits non-linear boundaries. "
            "The solution is sparse: only support vectors have non-zero weights."
        ),
        "why": (
            "Maximising the margin is a regulariser: generalisation bounds depend on the margin "
            "and the data radius, not on the dimension, which is why SVMs worked well when "
            "features outnumbered samples. The problem is convex, so the solution is global and "
            "reproducible. And the dual form depends on the data only through kernel values, "
            "which gives non-linearity without an explicit feature map. The costs are O(n^2) "
            "memory for the kernel matrix and a sharp sensitivity to scaling and C."
        ),
        "where": [
            "Text classification with many features and a few thousand documents",
            "Small medical or biological datasets where n is small and d is large",
            "Image descriptors before deep learning, and still a strong baseline",
            "One-class SVMs for anomaly detection",
            "Face verification with metric-learning variants",
            "Any small-data problem where a convex, reproducible baseline matters",
        ],
        "how": [
            "Write the decision function f(x) = w.x + b; the sign is the class and |f(x)| / ||w|| is the distance to the boundary.",
            "Hard margin: minimise 0.5 * ||w||^2 subject to y_i * f(x_i) >= 1. The margin width is 2 / ||w||, so minimising ||w|| maximises it.",
            "Soft margin: allow slack xi_i >= 1 - y_i * f(x_i), priced by C: minimise 0.5 * ||w||^2 + C * sum(xi). This is exactly hinge loss plus L2 regularisation.",
            "Dual: maximise sum(alpha_i) - 0.5 * sum sum(alpha_i * alpha_j * y_i * y_j * K(x_i, x_j)) subject to 0 <= alpha_i <= C and sum(alpha_i * y_i) = 0.",
            "KKT conditions: alpha_i = 0 means the point is outside the margin; 0 < alpha_i < C means it sits exactly on it and determines b; alpha_i = C means it is inside the margin or misclassified.",
            "Solve with SMO: choose a violating pair, update it in closed form inside the box and the equality constraint, recompute b from the free support vectors.",
            "Predict with f(x) = sum(alpha_i * y_i * K(x_i, x)) + b, keeping only alpha_i > 0.",
        ],
        "tradeoffs": [
            "C: low C buys a wider margin and more bias; high C fits harder and can chase label noise. It is also the cap on alpha, so it limits any single point's influence.",
            "Kernel: linear for many features and few samples, RBF for smooth non-linear boundaries (two hyperparameters, C and gamma), polynomial for explicit interactions.",
            "gamma: large gamma gives each point a local influence (jagged, overfits); small gamma is nearly linear.",
            "Scaling: mandatory. The kernel is a distance, so a feature ranging over thousands drowns one ranging over [0, 1].",
            "Cost: O(n^2) memory for K and roughly O(n^2) to O(n^3) time; millions of rows need a linear solver or SGD instead.",
            "Probability: margins are not probabilities; Platt scaling needs calibration data and can be miscalibrated under imbalance.",
            "Multiclass: one-vs-one by default in libsvm, so k(k-1)/2 models - fine for small k, wasteful for many.",
            "Sparsity: only support vectors matter at prediction time, but one noisy point at the bound can shape the boundary.",
        ],
        "architecture": [
            "training: raw features -> scaler -> kernel matrix K -> dual QP (SMO) -> alpha, b",
            "model: support vectors + alpha + b + kernel parameters + scaler",
            "prediction: x -> scale -> K(x, support vectors) -> sum(alpha * y * K) + b -> sign or calibrated score",
            "evaluation: confusion matrix -> precision, recall, F1; PR curve under imbalance",
            "selection: stratified CV over C and gamma, then refit on all data",
        ],
        "worked_example": (
            "On the six points used in the code, C=0.01 pins alpha at the upper bound for points 0 "
            "and 3 (alpha = 0.01 = C), giving a very wide margin of 47.140. C=1 gives "
            "alpha = [0.111, 0.026, 0, 0.137, 0, 0], all interior, with margin 3.556. C=100 returns "
            "the same alpha and the same margin: once C exceeds what the hard-margin solution "
            "needs, raising it changes nothing. The support vectors are points 0, 1 and 3 - the "
            "only ones with alpha > 0 - and w = (0.410, 0.385), b = -0.205 follows from them alone."
        ),
        "skeleton": """X = [(2.0, 2.0), (2.0, 1.0), (1.0, 2.0), (-1.0, -1.0), (-1.0, -2.0), (-2.0, -1.0)]
y = [1, 1, 1, -1, -1, -1]


def dot(a, b):
    return sum(ai * bi for ai, bi in zip(a, b))


def smo(X, y, C=1.0):
    # TODO: kernel matrix K = X @ X.T
    # TODO: alpha = 0, b = 0, error cache
    # TODO: loop over violating pairs, compute L and H, update alpha[i], alpha[j]
    # TODO: recompute b from a free support vector
    ...


def report(C):
    # TODO: w = sum(alpha * y * x), margin = 2 / ||w||, support = alpha > 0
    ...
""",
        "implementation": """# Soft-margin SVM solved exactly in the dual with simplified SMO.
X = [(2.0, 2.0), (2.0, 1.0), (1.0, 2.0), (-1.0, -1.0), (-1.0, -2.0), (-2.0, -1.0)]
y = [1, 1, 1, -1, -1, -1]


def dot(a, b):
    return sum(ai * bi for ai, bi in zip(a, b))


def smo(X, y, C=1.0, tol=1e-5, max_iter=2000):
    n = len(X)
    K = [[dot(a, b) for b in X] for a in X]
    alpha = [0.0] * n
    b = 0.0
    errors = [-yi for yi in y]  # f(x) - y with f = 0

    for _ in range(max_iter):
        candidates = [
            i for i in range(n)
            if (y[i] * errors[i] < -tol and alpha[i] < C)
            or (y[i] * errors[i] > tol and alpha[i] > 0)
        ]
        if not candidates:
            break
        i = max(candidates, key=lambda k: abs(errors[k]))
        j = max((k for k in range(n) if k != i), key=lambda k: abs(errors[i] - errors[k]))
        if abs(errors[i] - errors[j]) < tol:
            break
        a_i, a_j = alpha[i], alpha[j]
        if y[i] != y[j]:
            L, H = max(0.0, a_j - a_i), min(C, C + a_j - a_i)
        else:
            L, H = max(0.0, a_i + a_j - C), min(C, a_i + a_j)
        if L == H:
            continue
        eta = 2 * K[i][j] - K[i][i] - K[j][j]
        if eta >= 0:
            continue
        alpha[j] = min(H, max(L, a_j - y[j] * (errors[i] - errors[j]) / eta))
        if abs(alpha[j] - a_j) < 1e-7:
            alpha[j] = a_j
            continue
        alpha[i] = a_i + y[i] * y[j] * (a_j - alpha[j])
        b1 = b - errors[i] - y[i] * (alpha[i] - a_i) * K[i][i] - y[j] * (alpha[j] - a_j) * K[i][j]
        b2 = b - errors[j] - y[i] * (alpha[i] - a_i) * K[i][j] - y[j] * (alpha[j] - a_j) * K[j][j]
        b = b1 if 0 < alpha[i] < C else b2 if 0 < alpha[j] < C else (b1 + b2) / 2
        errors = [
            sum(alpha[k] * y[k] * K[m][k] for k in range(n)) + b - y[m]
            for m in range(n)
        ]
    return alpha, b


def report(C):
    alpha, b = smo(X, y, C)
    support = [i for i, a in enumerate(alpha) if a > 1e-4]
    w = [sum(alpha[j] * y[j] * X[j][k] for j in range(len(X))) for k in (0, 1)]
    margin = 2 / (dot(w, w) ** 0.5)
    correct = sum(1 for xi, yi in zip(X, y) if yi * (dot(w, xi) + b) > 0)
    print(f"C={C:g} w=({w[0]:.3f}, {w[1]:.3f}) b={b:.3f} margin={margin:.3f} accuracy={correct}/{len(X)}")
    print(f"  support={support} alpha={[round(a, 3) for a in alpha]}")


report(0.01)
report(1.0)
report(100.0)""",
        "line_notes": [
            "K is the linear kernel matrix: every later computation uses only inner products, which is exactly where a non-linear kernel would slot in.",
            "errors caches f(x) - y for every point; SMO uses it to find violations and to update b without recomputing all decisions.",
            "The KKT test is the pair of conditions y_i * E_i < -tol with alpha_i < C, or y_i * E_i > tol with alpha_i > 0: a violating point is either too far inside on the wrong side or pinned at the bound.",
            "Choosing j as the point with the largest |E_i - E_j| maximises the step size, which is the heuristic's whole point.",
            "L and H are the box and equality-constraint bounds for the pair; if L == H there is nothing to optimise.",
            "eta is the second derivative along the pair direction. If eta >= 0 the objective is not strictly concave there, so skip rather than take a bad step.",
            "alpha_i is not chosen freely: the equality sum(alpha * y) = 0 fixes it from the alpha_j update.",
            "b comes from a support vector strictly inside the box, because those satisfy y * f(x) = 1 exactly; otherwise the two estimates are averaged.",
            "Recomputing errors after each step is O(n^2) and fine for a lesson; production SMO keeps a shrinking working set and an error cache.",
            "w is reported only because this is the linear kernel: with a kernel, the model is the support vectors and alpha, not a weight vector.",
        ],
        "expected_output": """C=0.01 w=(0.030, 0.030) b=-0.030 margin=47.140 accuracy=6/6
  support=[0, 3] alpha=[0.01, 0.0, 0.0, 0.01, 0.0, 0.0]
C=1 w=(0.410, 0.385) b=-0.205 margin=3.556 accuracy=6/6
  support=[0, 1, 3] alpha=[0.111, 0.026, 0.0, 0.137, 0.0, 0.0]
C=100 w=(0.410, 0.385) b=-0.205 margin=3.556 accuracy=6/6
  support=[0, 1, 3] alpha=[0.111, 0.026, 0.0, 0.137, 0.0, 0.0]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team reports an SVM with 0.98 accuracy offline that flags almost nothing in "
            "production. First check the label distribution: with 2% positives, 0.98 is the "
            "majority-class baseline. Then check scaling: if the scaler was fitted in training but "
            "not saved with the model, production features arrive raw and the RBF kernel sees a "
            "completely different geometry - distances collapse onto one feature. Then check the "
            "threshold: the default decision value 0 may not be the operating point you need. "
            "Diagnose by printing the support-vector count, the fraction of alpha at C, and the "
            "decision-value distribution on train versus production. If alpha is mostly at C, C is "
            "too large or the labels are noisy; if every decision value has the same sign, suspect "
            "the scaler or a label-encoding mismatch (0/1 versus -1/+1). Never tune gamma before "
            "the preprocessing pipeline is identical in both places."
        ),
        "followups": [
            {
                "q": "Why does the dual only need dot products?",
                "a": "Because w = sum(alpha_i * y_i * x_i), so both the objective and the decision function can be written with inner products x_i . x_j. Replace each inner product with K(x_i, x_j) and you get a non-linear model without ever building the feature map - that is the kernel trick. The price is that K must be a valid positive semi-definite kernel for the dual to stay convex.",
            },
            {
                "q": "SVM or logistic regression?",
                "a": "Both are linear classifiers. Logistic regression minimises log loss, outputs probabilities, uses every point, and extends naturally to many classes. An SVM minimises hinge loss plus a margin penalty, outputs a geometric margin, and depends only on support vectors. Hinge ignores points already correct beyond the margin, which can be robust; log loss keeps pulling on them, which gives calibrated probabilities. If you need probabilities from an SVM, calibrate it or use logistic regression.",
            },
            {
                "q": "What exactly does C control?",
                "a": "It is the upper bound on each dual variable and the price of slack in the primal. Low C keeps alpha small, so the margin is wide and many points are allowed inside it; high C lets single points dominate and narrows the margin. As C goes to infinity you approach the hard-margin SVM. Under class imbalance C interacts badly with the majority class because it prices all errors equally, so class weights or resampling are still needed.",
            },
            {
                "q": "Why is scaling mandatory?",
                "a": "The kernel is a function of distances. If one feature ranges over 10,000 and another over 1, the second contributes nothing, and with an RBF kernel the effective gamma is set by the largest feature. Standardise or min-max scale using statistics fitted on training data only, and persist the scaler with the model.",
            },
            {
                "q": "Would you use an SVM today?",
                "a": "For small-to-medium data with many features, yes: with n in the thousands and d large it is strong, and it is a good convex baseline. For large n, gradient-boosted trees or a linear model trained with SGD are usually cheaper and at least as accurate; for images and text, pretrained deep models win. The interview answer is to name the regime, not the algorithm.",
            },
        ],
        "spoken_answer": (
            "An SVM is a maximum-margin classifier. It finds the hyperplane that separates the "
            "classes with the widest margin, which is a convex optimisation: minimise the norm of w "
            "subject to every point being on the right side by at least one. The soft-margin version "
            "adds slack priced by C, which is exactly hinge loss plus L2 regularisation. The dual "
            "form only uses dot products, so you can swap in a kernel and get a non-linear boundary "
            "without ever computing the feature map. The solution is sparse: only support vectors "
            "have non-zero alpha. I evaluate it with precision and recall, not accuracy, because "
            "imbalance is the norm, and I would always scale the features and persist the scaler "
            "with the model."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has the exercise sk-metrics (precision, recall, F1). Why is accuracy alone a bad report for an SVM on an imbalanced set?",
                "a": "Because a majority-class predictor scores high accuracy while minority recall collapses, and the SVM's C prices all errors equally, so it can settle for that. sk-metrics counts TP, FP and FN from the confusion matrix and returns precision, recall and F1, which separate the failure modes. Report it before and after tuning C.",
            },
            {
                "q": "The ml-svm topic lists 'scaling is mandatory'. Which repo exercise is exactly that operation?",
                "a": "app/coach/content/coding.py, exercise np-normalize: it normalises each row to unit L2 length and keeps an all-zero row zero. That is the operation a cosine-style pipeline needs; for an RBF SVM you would standardise per feature instead, but the principle is the same - the kernel sees only distances, so an unscaled feature dominates.",
            },
            {
                "q": "ml-logistic-step performs one logistic-regression gradient step. How does the SVM objective differ?",
                "a": "The logistic step uses the gradient (p - y) * x of log loss. An SVM uses hinge loss, whose gradient is -y * x only for points inside the margin and zero outside, plus the L2 term. That zero region is why SVM solutions are sparse in alpha while logistic-regression weights are not.",
            },
            {
                "q": "rag-cosine guards zero vectors. Why does the same guard matter before a distance-based model?",
                "a": "A zero vector has no direction, and dividing by its norm yields NaN. The repo returns 0.0 when either magnitude is zero, which ranks it last instead of crashing. In an SVM pipeline the same habit applies to any per-feature or per-row normalisation: replace a zero norm with 1 before dividing, or one NaN will poison the kernel matrix.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set C=0.05 and predict what happens to the support set "
            "and the margin before running. Finally flip the label of point 0 and see which alpha "
            "hits the bound - that point becomes the loudest objection to the boundary."
        ),
        "common_errors": [
            "Forgetting to scale features, or fitting the scaler before the train/test split.",
            "Reading alpha as a probability or an importance score instead of an influence weight.",
            "Tuning gamma without C - they interact, and one can hide the other's mistake.",
            "Reporting accuracy on imbalanced data.",
            "Building the full kernel matrix for a large dataset and running out of memory.",
        ],
        "modifications": [
            "Replace the linear kernel with K(a, b) = (1 + a.b) ** 2 in both training and the reported decision function. Which points become support vectors?",
            "Add class weights by using a different C per label and compare the support vectors for the two classes.",
            "Vary C over [0.01, 0.1, 1, 10, 100] and print the support-vector count and margin to see the plateau.",
            "Add a duplicated point and explain why its alpha splits between the copies.",
        ],
        "challenge": (
            "Implement the kernelised decision function for the polynomial kernel and compare it "
            "with the linear one on XOR data. Report the margin, the number of support vectors and "
            "which points the kernel makes separable."
        ),
        "interview": [
            {"q": "Explain the margin and why maximising it helps generalisation.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does C trade off, and how do you pick it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you not use an SVM?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-lstm-gru": {
        "depth": "full",
        "intro": (
            "In one sentence: an LSTM or GRU replaces a vanilla RNN's single squashing step with "
            "gates that decide what to write, keep and expose, so information and gradients can "
            "survive many time steps. This lesson covers the gate equations, why the cell state is "
            "the key, what the parameter counts mean, and where recurrence still beats attention."
        ),
        "what": (
            "Gated recurrent networks. An LSTM has input i, forget f and output o gates plus a "
            "candidate g and a cell state c: c_t = f * c_{t-1} + i * g and h_t = o * tanh(c_t). A "
            "GRU merges the cell and hidden state with reset r and update z gates: "
            "h_t = (1 - z) * h_{t-1} + z * n, where n = tanh(W x_t + U (r * h_{t-1})). Both process "
            "a sequence one step at a time and share weights across steps."
        ),
        "why": (
            "A vanilla RNN overwrites its hidden state every step, so the gradient of a loss at step "
            "T with respect to step 1 is a long product of Jacobians that vanishes or explodes. The "
            "LSTM's cell update is additive: the gradient path is the product of forget gates, which "
            "the network can learn to keep near 1. Gates also let the model choose a memory horizon "
            "per unit instead of fixing it through weight magnitudes. The result is stable learning "
            "over hundreds of steps - still sequential, which is exactly the limitation attention "
            "removed."
        ),
        "where": [
            "Time series and sensor streams where latency matters",
            "Speech and keyword spotting on small devices",
            "Text before transformers, and still in streaming or online settings",
            "Anomaly detection on sequences",
            "Sequence-to-sequence with attention (the pre-transformer translation stack)",
            "State tracking in agents with limited memory",
        ],
        "how": [
            "Concatenate the input x_t and the previous hidden state h_{t-1}, then apply four linear maps to get the gate pre-activations.",
            "Squash i, f and o with the sigmoid (values in (0, 1)); squash the candidate g with tanh (values in (-1, 1)).",
            "Update the cell: c_t = f * c_{t-1} + i * g. The forget gate scales the old memory; the input gate scales the new candidate.",
            "Expose the hidden state: h_t = o * tanh(c_t). The output gate decides how much is visible, not what is stored.",
            "For a GRU, use reset r to hide part of h_{t-1} in the candidate, then blend old and new with update z: h_t = (1 - z) * h_{t-1} + z * n.",
            "Backpropagate through time: the gradient through c is multiplied by f at each step, so a forget gate near 1 gives a long gradient path.",
            "Initialise the forget-gate bias positive (about 1) so the default is to remember, and clip gradients for stability.",
        ],
        "tradeoffs": [
            "LSTM vs GRU: LSTM has 3 gates plus a candidate (4 parameter blocks), GRU has 2 gates (3 blocks) - at d=8, h=16 that is 1600 vs 1200 parameters. The GRU trains faster; the LSTM can separate stored from exposed state. Neither wins universally.",
            "Bidirectional: better when the whole sequence is available, impossible for streaming or causal prediction.",
            "Depth: more layers model hierarchy but multiply the sequential cost; residual connections help.",
            "Hidden size: parameters grow as d*h + h^2, so doubling h is roughly four times the recurrent parameters.",
            "Recurrence vs attention: an RNN costs O(1) memory per step and handles unlimited length at inference, but cannot parallelise across time; attention is O(T^2) but trains in parallel.",
            "Teacher forcing speeds up seq2seq training but creates exposure bias at inference.",
        ],
        "architecture": [
            "one LSTM layer: x_t (d) -> 4 linear maps (d*h + h*h + h each) -> gates -> c_t, h_t",
            "stack: layer k takes h_t from layer k-1 as its input",
            "head: last hidden state (or pooled states) -> linear -> task output",
            "variants: bidirectional, attention over all states, layer normalisation between layers",
            "training: BPTT over truncated windows, gradient clipping, forget-gate bias initialisation",
        ],
        "worked_example": (
            "The code feeds x = 1.0 and then three zeros into a 2-unit LSTM with hand-set weights. "
            "Unit 0 has forget bias +3 (f = 0.953) and unit 1 has -3 (f = 0.047). At t=0 both cells "
            "hold 0.557. By t=3 unit 0 still holds 0.481 of it while unit 1 has decayed to 0.000: the "
            "same input, two memory horizons, decided entirely by the forget gate. With d=8 and h=16 "
            "an LSTM has 4 * (8*16 + 16*16 + 16) = 1600 parameters; a GRU has 3 * (...) = 1200, a 25% "
            "saving."
        ),
        "skeleton": """import math


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def lstm_step(x, h, c, W, U, b):
    # TODO: i = sigmoid(W_i x + U_i h + b_i)
    # TODO: f = sigmoid(...), o = sigmoid(...), g = tanh(...)
    # TODO: c = f * c + i * g
    # TODO: h = o * tanh(c)
    ...


# TODO: run a sequence, printing f, c and h per step
# TODO: compare LSTM and GRU parameter counts for d=8, h=16
""",
        "implementation": """# One LSTM cell unrolled over a sequence: gates decide what the cell keeps.
import math


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


# Fixed weights for hidden size 2 and input size 1: W maps the input to each
# gate, U maps the previous hidden state, bias sets the gate's resting point.
W = {"i": [0.0, 0.0], "f": [0.0, 0.0], "o": [0.0, 0.0], "g": [1.0, 1.0]}
U = {k: [[0.0, 0.0], [0.0, 0.0]] for k in "ifog"}
bias = {"i": [1.0, 1.0], "f": [3.0, -3.0], "o": [0.0, 0.0], "g": [0.0, 0.0]}


def linear(x, h, kind, unit):
    return W[kind][unit] * x + sum(U[kind][unit][v] * h[v] for v in range(2)) + bias[kind][unit]


def gates(x, h):
    i = [sigmoid(linear(x, h, "i", u)) for u in range(2)]
    f = [sigmoid(linear(x, h, "f", u)) for u in range(2)]
    o = [sigmoid(linear(x, h, "o", u)) for u in range(2)]
    g = [math.tanh(linear(x, h, "g", u)) for u in range(2)]
    return i, f, o, g


h = [0.0, 0.0]
c = [0.0, 0.0]
for step, x in enumerate([1.0, 0.0, 0.0, 0.0]):
    i, f, o, g = gates(x, h)
    c = [f[u] * c[u] + i[u] * g[u] for u in range(2)]
    h = [o[u] * math.tanh(c[u]) for u in range(2)]
    print(
        f"t={step} x={x:.1f} i=({i[0]:.3f}, {i[1]:.3f}) f=({f[0]:.3f}, {f[1]:.3f}) "
        f"c=({c[0]:.3f}, {c[1]:.3f}) h=({h[0]:.3f}, {h[1]:.3f})"
    )


def params(kind, inputs, hidden):
    gate_count = 4 if kind == "lstm" else 3
    return gate_count * (inputs * hidden + hidden * hidden + hidden)


print("LSTM params (d=8, h=16):", params("lstm", 8, 16))
print("GRU  params (d=8, h=16):", params("gru", 8, 16))""",
        "line_notes": [
            "The gate order i, f, o, g matters: mixing f and i silently turns memory into overwrite, and the loss often still decreases, just worse.",
            "Sigmoid keeps i, f and o in (0, 1) so they act as valves; tanh keeps the candidate and the exposed state bounded in (-1, 1).",
            "c = f * c + i * g is the only additive path: the gradient flows through f, not through a full matrix multiply.",
            "h = o * tanh(c): the output gate controls visibility, so the cell can store something it does not expose yet.",
            "The forget bias is the single most important initialisation: +3 gives f = 0.953, zero gives 0.5 and a memory half-life of one step.",
            "The two units share the same input but have opposite forget biases, which isolates the effect of f on memory.",
            "Parameter count: per gate, d*h input weights, h*h recurrent weights and h biases; LSTM has four gates, GRU three.",
        ],
        "expected_output": """t=0 x=1.0 i=(0.731, 0.731) f=(0.953, 0.047) c=(0.557, 0.557) h=(0.253, 0.253)
t=1 x=0.0 i=(0.731, 0.731) f=(0.953, 0.047) c=(0.530, 0.026) h=(0.243, 0.013)
t=2 x=0.0 i=(0.731, 0.731) f=(0.953, 0.047) c=(0.505, 0.001) h=(0.233, 0.001)
t=3 x=0.0 i=(0.731, 0.731) f=(0.953, 0.047) c=(0.481, 0.000) h=(0.224, 0.000)
LSTM params (d=8, h=16): 1600
GRU  params (d=8, h=16): 1200""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A sequence model trains but ignores anything older than a few steps. The usual cause is "
            "the forget-gate bias initialised at zero: sigmoid(0) = 0.5, so expected memory halves "
            "every step and the gradient decays like 0.5^T. Diagnose it by logging the mean forget "
            "value per layer and the mean absolute gradient reaching the earliest steps: if f hovers "
            "near 0.5 and the gradient is 1e-6, it is a memory problem, not a capacity problem. Fixes "
            "in order: initialise the forget bias to 1-2, add layer normalisation, shorten the BPTT "
            "window or add attention. Also check the two classic wiring bugs: updating h before "
            "computing the gates, and mixing h with c when passing state between calls. If the loss "
            "is NaN, check gradient clipping and the learning rate before blaming the gates."
        ),
        "followups": [
            {
                "q": "Why does the cell state give a better gradient path than the hidden state?",
                "a": "Because c_t = f * c_{t-1} + i * g, so dc_t/dc_{t-1} is f (plus terms through the gates). If f is near 1 the gradient passes almost unchanged - the constant error carousel. In a vanilla RNN the hidden state is recomputed through tanh and a full matrix every step, so the product of Jacobians shrinks. The gates learn the horizon instead of it being fixed by weight norms.",
            },
            {
                "q": "When would you pick a GRU over an LSTM?",
                "a": "Small data or tight latency: fewer parameters, faster per step, often equal accuracy. The LSTM is preferable when the task must store one thing and expose another, because the output gate separates c from h. The honest answer is that the difference is usually small compared with data and preprocessing, so benchmark both.",
            },
            {
                "q": "Why are bidirectional RNNs not allowed in language modelling?",
                "a": "A causal language model must not see future tokens, and a backward pass uses them - it leaks the target. Bidirectional layers are fine for tagging, encoding, or any task where the whole input is available.",
            },
            {
                "q": "Do gates solve vanishing gradients completely?",
                "a": "No. They mitigate it: the product of forget gates can still decay, gates can saturate, and long sequences still have long paths. Exploding gradients still need clipping. That is why attention - with path length O(1) between any two positions - replaced recurrence for long context.",
            },
            {
                "q": "When is an RNN still the right tool?",
                "a": "Streaming and edge settings: O(1) memory per step, constant compute, no growing KV cache, natural handling of variable length. Time series and sensor fusion often prefer recurrence or convolution. If the sequence is short or the whole sequence is available, a transformer is usually better.",
            },
        ],
        "spoken_answer": (
            "An LSTM keeps a cell state that is updated additively: the forget gate scales the old "
            "memory, the input gate scales a new candidate, and the output gate decides how much is "
            "exposed. That additive path is why gradients survive: the derivative through the cell "
            "is the forget gate, so the network can learn to remember. A GRU is the same idea with "
            "two gates and the cell merged into the hidden state, which saves a quarter of the "
            "parameters. Both are still sequential - they cannot parallelise over time - which is "
            "exactly the bottleneck attention removed. I still reach for them for streaming, edge "
            "and time-series work, and I would always initialise the forget bias positive and clip "
            "gradients before training."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has dl-attention-weights (scaled dot-product attention weights). What does attention do that an LSTM cannot?",
                "a": "It connects any two positions in one hop: the path length between tokens is O(1), while in an LSTM information must pass through every intermediate step. Attention also forms all queries at once, so it parallelises over time; the LSTM recurrence is inherently sequential. The cost is O(T^2) scores and a growing KV cache at inference.",
            },
            {
                "q": "dl-mlp-forward is the feed-forward block used inside a transformer. Where is the equivalent computation in an LSTM stack?",
                "a": "In the per-step linear maps: the four gate pre-activations are matrix-vector products plus a bias, exactly what dl-mlp-forward implements, applied four times and without the ReLU. In a transformer the MLP is applied position-wise after attention; in an LSTM it sits inside the recurrent cell at every step.",
            },
            {
                "q": "tf-positional-encoding injects position because attention is permutation-invariant. Why does an LSTM not need it?",
                "a": "Because recurrence is ordered by construction: the hidden state at step t has consumed exactly the first t tokens, so position is implicit in the computation. A transformer sees the set of tokens and must be told the order.",
            },
            {
                "q": "nlp-bigram-prob is an add-k smoothed bigram model. What is the LSTM adding over it?",
                "a": "A Markov model's state is the previous token (order 1); an LSTM's state is a learned vector that can carry information from arbitrarily far back. The bigram has one-step memory by definition, while the LSTM learns what to remember - that is the whole point of the gates.",
            },
            {
                "q": "app/coach/content/extended.py authors the dl-lstm-gru topic, which says gates 'mitigate vanishing gradients but do not remove the sequential bottleneck'. Where does that bottleneck show up in deployment?",
                "a": "Latency and throughput: step t+1 cannot start before t, so a long sequence is T sequential kernel launches and cannot be batched across time. A transformer's KV cache grows with context but its steps are parallel, which is why serving stacks prefer transformers and edge devices often still prefer recurrent nets.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set unit 1's forget bias to +3 and predict the t=3 cell "
            "value before running. Finally feed a two-step pulse [1.0, 1.0, 0.0, 0.0] and explain why "
            "the cell is no longer a simple sum of the inputs."
        ),
        "common_errors": [
            "Initialising the forget bias at zero, so memory decays by half every step.",
            "Passing h where c is expected between calls, or resetting c per batch element incorrectly.",
            "Forgetting to clip gradients before the loss becomes NaN.",
            "Using a bidirectional layer in a causal model.",
            "Assuming more gates means the LSTM always beats the GRU - usually it does not.",
        ],
        "modifications": [
            "Give the two units different input-gate biases and compare how much of the first input each stores.",
            "Add a peephole-style term (c_{t-1} into the input gate) and see how the memory horizon changes.",
            "Replace the hand-set weights with seeded random values and observe that the forget gate still dominates the decay.",
            "Implement one GRU step at the same size and print z, r and h; compare with the LSTM line at t=1.",
        ],
        "challenge": (
            "Train the 2-unit LSTM with hand-written BPTT on a task that needs the first token: the "
            "sequence starts with 1 or 0 and is followed by ten zeros, and the target is that first "
            "bit. Measure accuracy with forget bias 0 versus +2 and explain the difference through "
            "the gradient path."
        ),
        "interview": [
            {"q": "Explain the LSTM cell and why it helps.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "LSTM vs GRU vs transformer - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the vanishing gradient problem?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "nlp-word-embeddings": {
        "depth": "full",
        "intro": (
            "In one sentence: an embedding maps a word to a dense vector whose geometry encodes "
            "meaning, learned from the company the word keeps. This lesson builds static vectors "
            "from co-occurrence statistics, shows exactly where they fail on polysemy, and connects "
            "the same cosine geometry to contextual models and retrieval."
        ),
        "what": (
            "A dense vector per token, learned so that words used in similar contexts end up close. "
            "Static embeddings (word2vec, GloVe) give one vector per word type; contextual "
            "embeddings (ELMo, transformers) give one per occurrence. Similarity is cosine or dot "
            "product, and the geometry carries relatedness - individual axes usually do not."
        ),
        "why": (
            "One-hot vectors are sparse, huge and orthogonal: 'cat' and 'kitten' are as far apart as "
            "'cat' and 'carburettor'. Embeddings compress the vocabulary into a few hundred "
            "dimensions where distance means relatedness, so downstream models are smaller and "
            "generalise across words. They are also the first layer of every language model, and "
            "the same geometry powers semantic search and RAG."
        ),
        "where": [
            "Semantic search and retrieval-augmented generation",
            "Text classification and clustering",
            "Named entity recognition and tagging features",
            "Recommendation (item and user embeddings)",
            "Deduplication and near-duplicate detection",
            "The input layer of every language model",
        ],
        "how": [
            "Start from the distributional hypothesis: words in similar contexts have similar meanings.",
            "Build a co-occurrence matrix over a window, or generate (centre, context) pairs.",
            "Weight counts: PPMI = max(0, log(p(w, c) / (p(w) * p(c)))) downweights frequent pairs and pushes unrelated ones to zero.",
            "word2vec: predict context from the centre (skip-gram) with negative sampling, or the centre from context (CBOW); the embedding is the trained input matrix.",
            "GloVe: factorise log co-occurrence counts with weighted least squares.",
            "Normalise and compare with cosine; for retrieval, normalise once and use the dot product.",
            "Contextual models replace the lookup table with a transformer, so the vector for 'bank' depends on the sentence.",
        ],
        "tradeoffs": [
            "Static vs contextual: static is cheap, cacheable and one vector per word; contextual handles polysemy but costs a forward pass and cannot be precomputed for every occurrence.",
            "Window size: small windows capture syntactic similarity (same part of speech); large windows capture topical similarity.",
            "Dimension: more dimensions fit more distinctions but need more data and memory; 100-300 is typical for static vectors.",
            "PPMI vs learned: PPMI is deterministic and needs no training but is sparse and high-dimensional; word2vec is dense and predictive but stochastic.",
            "Normalisation: cosine ignores magnitude, dot product does not. Mixing the two silently changes the ranking.",
            "OOV: word-level vocabularies have no vector for unseen words; subword tokenisation trades interpretability for coverage.",
            "Bias: co-occurrence statistics absorb stereotypes, so 'doctor' and 'nurse' inherit them.",
        ],
        "architecture": [
            "static: corpus -> tokeniser -> co-occurrence or pair generator -> embedding matrix (V x d) -> cosine index",
            "word2vec: centre id -> embedding row -> dot with context rows -> softmax / negative sampling -> gradient",
            "contextual: tokens -> subword ids -> transformer layers -> hidden state per token -> pooled vector",
            "retrieval: documents -> chunks -> embeddings -> index; query -> embedding -> top-k by cosine",
        ],
        "worked_example": (
            "On the four-sentence corpus in the code, 'bank' has one PPMI vector whose nearest "
            "neighbours mix both senses: loan (0.296), interest (0.221) and river (0.209) are all "
            "close. That is the static-embedding failure in one line. Averaging the context words of "
            "'raised interest rates' gives cosine 0.128 with bank, 'river flooded' gives 0.096 and "
            "'sat on' gives 0.056: the context vector moves toward the sense, which is exactly what a "
            "contextual encoder learns to do per occurrence."
        ),
        "skeleton": """import math

CORPUS = ["the bank raised interest rates", "the river bank flooded",
          "i sat on the bank", "the bank approved the loan"]
# TODO: vocabulary and co-occurrence counts over a window
# TODO: PPMI weighting: max(0, log(count * total / (row * col)))
# TODO: cosine with a zero-magnitude guard
# TODO: print nearest neighbours of "bank"
# TODO: compare "bank" with context vectors for the money and river sentences
""",
        "implementation": """# Static word vectors from co-occurrence: PPMI weighting, cosine similarity.
import math

CORPUS = [
    "the bank raised interest rates",
    "the river bank flooded",
    "i sat on the bank",
    "the bank approved the loan",
]

words = [sentence.split() for sentence in CORPUS]
vocab = sorted({w for sentence in words for w in sentence})
index = {w: i for i, w in enumerate(vocab)}
counts = [[0] * len(vocab) for _ in vocab]
total = 0
for sentence in words:
    for i, word in enumerate(sentence):
        for j in (i - 1, i + 1):
            if 0 <= j < len(sentence):
                counts[index[word]][index[sentence[j]]] += 1
                total += 1

rows = [sum(row) for row in counts]
cols = [sum(counts[i][j] for i in range(len(vocab))) for j in range(len(vocab))]
ppmi = [
    [
        max(0.0, math.log(counts[i][j] * total / (rows[i] * cols[j])))
        if counts[i][j]
        else 0.0
        for j in range(len(vocab))
    ]
    for i in range(len(vocab))
]


def cosine(a, b):
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if not na or not nb:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def neighbours(word, k=5):
    i = index[word]
    ranked = sorted(
        ((cosine(ppmi[i], ppmi[j]), vocab[j]) for j in range(len(vocab)) if j != i),
        reverse=True,
    )
    return [(w, round(s, 3)) for s, w in ranked[:k]]


def context(sentence):
    vector = [0.0] * len(vocab)
    for word in sentence.split():
        if word != "bank":
            for j, value in enumerate(ppmi[index[word]]):
                vector[j] += value
    return vector


print("vocab:", vocab)
print("bank neighbours:", neighbours("bank"))
print("bank vs money context:", round(cosine(ppmi[index["bank"]], context("raised interest rates")), 3))
print("bank vs river context:", round(cosine(ppmi[index["bank"]], context("river flooded")), 3))
print("bank vs study context:", round(cosine(ppmi[index["bank"]], context("sat on")), 3))""",
        "line_notes": [
            "The vocabulary is sorted so indices are deterministic: embeddings are just rows, and reproducibility starts with that.",
            "The window is one word on each side; widening it shifts similarity from syntactic to topical.",
            "PPMI uses log(count * total / (row * col)), which is log(p(w,c) / (p(w)p(c))) after cancelling totals.",
            "Frequent words such as 'the' still surface in neighbours - a stopword list or sublinear weighting would change that, and the lesson is that raw statistics reflect frequency.",
            "'bank' gets exactly one row, so every sense shares it: this is the static-embedding limitation made concrete.",
            "The context vector sums the PPMI rows of the other words, which is a crude sentence embedding - the same pooling idea a contextual encoder refines.",
            "The cosine guard returns 0.0 for a zero vector instead of dividing by zero, matching the repo's rag-cosine exercise.",
        ],
        "expected_output": """vocab: ['approved', 'bank', 'flooded', 'i', 'interest', 'loan', 'on', 'raised', 'rates', 'river', 'sat', 'the']
bank neighbours: [('loan', 0.296), ('the', 0.275), ('interest', 0.221), ('river', 0.209), ('approved', 0.209)]
bank vs money context: 0.128
bank vs river context: 0.096
bank vs study context: 0.056""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Semantic search returns nonsense while the embedding model looks fine. Check in this "
            "order. (1) Are queries and documents embedded with the same model and the same "
            "normalisation? A query from model A against an index from model B is random. (2) Is the "
            "index stale after a model swap? (3) Are vectors normalised consistently - if you rank by "
            "dot product but only the documents were normalised, long queries dominate. (4) Is the "
            "padding token getting a non-zero vector and winning neighbours? (5) Is the vocabulary "
            "index off by one, a classic when a special token is added after the matrix is built? "
            "Diagnose by embedding a known pair ('dog', 'puppy') and its opposite ('dog', 'algebra') "
            "and checking the ordering before touching the index."
        ),
        "followups": [
            {
                "q": "Why cosine and not Euclidean distance?",
                "a": "For unnormalised embeddings Euclidean distance is dominated by magnitude, and magnitude often tracks frequency rather than meaning. Cosine is the angle only - Euclidean distance on the unit sphere. If vectors are L2-normalised, cosine and dot product rank identically, and squared Euclidean distance ranks the same way too. Use cosine when magnitude is not meaningful, dot product when it is (some retrieval models train for it).",
            },
            {
                "q": "Skip-gram or CBOW?",
                "a": "Skip-gram predicts context from the centre; it does better on rare words and small corpora and is slower. CBOW predicts the centre from the context; it is faster and smooths over many context words, which helps frequent words. Negative sampling makes both cheap by turning the softmax into binary classification between real and random pairs.",
            },
            {
                "q": "Are embedding dimensions interpretable?",
                "a": "Only rarely. Individual dimensions are usually polysemous and rotation-dependent; any rotation of the space preserves similarities. What is meaningful is directions and relative geometry - analogies work in some spaces, but they are a fragile demonstration, not a guarantee. Do not claim 'dimension 42 means gender' without probing.",
            },
            {
                "q": "How do you evaluate word embeddings?",
                "a": "Intrinsic: word similarity (WordSim, SimLex), analogy sets, clustering. Extrinsic: the downstream task you care about - classification F1, retrieval recall@k, NER. Intrinsic scores correlate weakly with downstream gains, so use them to debug, not to decide. Always include a random or one-hot baseline.",
            },
            {
                "q": "Why does the same word get different vectors in a transformer?",
                "a": "Because self-attention mixes in the surrounding tokens, so the representation is a function of the whole context. That solves polysemy but makes embedding a document require a pooling choice (CLS, mean, last token), each giving a different vector. Static embeddings are a lookup; contextual ones are a computation.",
            },
        ],
        "spoken_answer": (
            "An embedding is a dense vector for a token, learned so that words in similar contexts "
            "land close together. The classic recipe counts co-occurrences, weights them with PPMI "
            "or trains word2vec/GloVe, and compares with cosine. The catch is that a static table "
            "gives one vector per word, so 'bank' mixes its river and money senses - I can show that "
            "with a four-sentence corpus where 'loan' and 'river' are both neighbours. Contextual "
            "encoders fix that by producing a vector per occurrence. In practice I normalise vectors "
            "before indexing so dot product equals cosine, and I evaluate on the downstream task, not "
            "on analogy demos."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py, exercise rag-cosine: why does it return 0.0 for a zero-magnitude vector instead of raising?",
                "a": "Because a zero vector has no direction, so the similarity is undefined - but in a pipeline a missing or empty embedding should not crash retrieval. Returning 0.0 makes it rank last, which is the correct behaviour, and it mirrors the guard every production similarity function needs.",
            },
            {
                "q": "rag-normalize-embeddings normalises each vector to unit length before indexing. What does that buy?",
                "a": "Once both sides are unit length the dot product equals cosine, so an inner-product index (FAISS, pgvector) ranks by cosine for free. It also removes magnitude effects: a long chunk and a short one are compared by direction only.",
            },
            {
                "q": "np-normalize keeps an all-zero row zero instead of producing NaN. Why does that matter for embeddings?",
                "a": "Dividing by a zero norm yields NaN, and one NaN propagates through the whole index and every distance. The exercise replaces zero norms with 1 before dividing. In embedding pipelines a zero row usually means an empty chunk or a missing vector, which should be harmless, not fatal.",
            },
            {
                "q": "app/coach/coverage.py maps GloVe to nlp-word-embeddings. Why is GloVe the same topic as word2vec?",
                "a": "Both produce one static vector per word type; they differ only in the objective (GloVe factorises log co-occurrence, word2vec predicts contexts). The distinction that matters in an interview is static versus contextual, not which static method - so the coverage map groups them.",
            },
            {
                "q": "app/coach/evaluation.py treats 'embeddings' and 'embed' as the same idea when matching must-mention keywords. What does that show about evaluation?",
                "a": "That keyword matching must normalise morphology and synonyms or a correct answer fails on wording. The same issue appears when evaluating retrieval: compare vectors or human judgements, not exact strings. The synonym map is a cheap fix with a known limit - it misses paraphrases it never lists.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the window from 1 to 2 and write down which new "
            "neighbours 'bank' gains. Finally add 'the bank of the river' to the corpus and check "
            "whether the cosine between 'bank' and 'river' rises - explain the mechanism (shared "
            "context words, not direct co-occurrence) and why one vector for both senses is still a bug."
        ),
        "common_errors": [
            "Comparing an unnormalised query with normalised documents.",
            "Indexing with a different model or tokeniser than the one used at query time.",
            "Forgetting to rebuild the index after changing the embedding model.",
            "Letting the padding token participate in nearest-neighbour search.",
            "Reading individual dimensions as concepts.",
            "Evaluating only on words seen in training.",
        ],
        "modifications": [
            "Drop stopwords before building the co-occurrence matrix and compare the neighbours.",
            "Replace PPMI with raw counts and see what changes - frequency dominates.",
            "Average all money contexts into one vector and compare it with the river vector.",
            "Apply cosine to the unnormalised count vectors and compare the ranking with PPMI.",
        ],
        "challenge": (
            "Implement skip-gram with negative sampling on the same corpus without a library, train "
            "for a few hundred steps, and compare its nearest neighbours with the PPMI ones. Which "
            "is more stable across seeds, and why?"
        ),
        "interview": [
            {"q": "Static vs contextual embeddings - when does it matter?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is cosine similarity preferred for embeddings?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate an embedding model?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cv-detection": {
        "depth": "full",
        "intro": (
            "In one sentence: object detection predicts a set of boxes with classes and scores, and "
            "the hard parts are assignment, de-duplication and an evaluation that is easy to fool. "
            "This lesson covers IoU, NMS and mAP with runnable code, plus the coordinate bugs that "
            "make a good model look bad in a demo."
        ),
        "what": (
            "Detection is classification plus localisation plus assignment: for each image, output "
            "boxes with class scores, and decide which prediction is responsible for which object. "
            "The standard vocabulary is IoU for overlap, NMS for de-duplication and AP/mAP for the "
            "ranking quality of the detections."
        ),
        "why": (
            "Many real questions are 'how many and where', not 'what is in the centre'. Counting "
            "people, finding defects, reading a page layout or driving all need multiple objects, "
            "sizes and positions. It is also the cleanest example of an evaluation that is easy to "
            "fool: a high mAP can hide a model that is useless at the threshold you deploy."
        ),
        "where": [
            "Counting and tracking people or vehicles",
            "Defect detection on a production line",
            "Medical imaging lesions",
            "Document layout and OCR regions",
            "Retail shelf auditing",
            "Robotics grasping and autonomy",
        ],
        "how": [
            "Extract features with a backbone (CNN or ViT) and a neck (FPN) that merges scales.",
            "Propose locations: anchors on a grid (one-stage) or a region proposal network (two-stage).",
            "Assign ground truth to proposals by IoU; the rest are negatives, handled by sampling or focal loss.",
            "Predict class scores and box offsets (dx, dy, dw, dh or direct corners).",
            "Train with a classification loss plus a box regression loss (L1, smooth L1, GIoU/DIoU).",
            "Decode offsets to boxes, apply a confidence threshold, then NMS per class.",
            "Match kept detections to ground truth at an IoU threshold and count TP and FP in score order.",
            "Build the precision-recall curve, integrate it to AP per class, and average the classes for mAP.",
        ],
        "tradeoffs": [
            "One-stage vs two-stage: one-stage is faster but faces extreme foreground/background imbalance; two-stage is more accurate on small objects and slower.",
            "Anchors vs anchor-free: anchors give scale priors but need tuning; anchor-free is simpler and often needs better assignment (centre sampling).",
            "IoU threshold for matching: 0.5 is lenient, 0.75 rewards tight boxes; COCO averages 0.5 to 0.95 and penalises loose localisation.",
            "Confidence threshold: lowering it raises recall and false positives; the PR curve shows the whole trade-off, a single threshold hides it.",
            "NMS: class-aware avoids suppressing a different class on the same object; soft-NMS helps crowded scenes but is slower.",
            "Resolution and small objects: doubling the input helps tiny objects but costs roughly four times the compute.",
            "Annotation cost: boxes are expensive, and noisy or missing labels cap the achievable mAP and can make a model look worse than it is.",
        ],
        "architecture": [
            "image -> backbone (ResNet/ViT) -> multi-scale features -> neck (FPN/PAN)",
            "neck -> head: per-location class logits + box deltas (+ objectness)",
            "training: assignment (IoU or centre) -> classification loss + regression loss",
            "inference: decode -> score threshold -> NMS -> detections",
            "evaluation: match to GT -> TP/FP -> PR curve -> AP per class -> mAP",
        ],
        "worked_example": (
            "In the code, two cat boxes overlap at IoU 0.822, so NMS at a 0.5 threshold keeps only the "
            "higher-scoring one. Cat AP is 0.667: one high-confidence false positive sits above both "
            "true positives, so precision is 0.5 at recall 0.5 and 0.667 at recall 1.0, and the "
            "interpolated area is 0.667. Dog AP is 0.5 for the same reason with one GT. mAP is 0.583. "
            "Remove the cat false positive and cat AP jumps to 1.0 - one box at the top of the "
            "ranking costs more than a missed object at the bottom."
        ),
        "skeleton": """DETECTIONS = [("cat", [10, 10, 50, 50], 0.95), ("cat", [12, 12, 52, 52], 0.80)]
GROUND_TRUTH = {"cat": [[11, 11, 51, 51]]}


def iou(a, b):
    # TODO: intersection over union of two [x1, y1, x2, y2] boxes
    ...


def nms(detections, threshold=0.5):
    # TODO: sort by score, keep a box if it does not overlap a kept box of the same class
    ...


def average_precision(detections, ground_truth, threshold=0.5):
    # TODO: rank, match to GT, build precision/recall, integrate with the precision envelope
    ...
""",
        "implementation": """# Detection basics: IoU, non-max suppression and average precision.
DETECTIONS = [
    ("cat", [10, 10, 50, 50], 0.95),
    ("cat", [12, 12, 52, 52], 0.80),
    ("dog", [100, 100, 140, 140], 0.90),
    ("cat", [200, 200, 240, 240], 0.60),
    ("cat", [300, 300, 340, 340], 0.99),
    ("dog", [300, 300, 340, 340], 0.95),
    ("dog", [102, 102, 142, 142], 0.55),
]
GROUND_TRUTH = {
    "cat": [[11, 11, 51, 51], [201, 201, 241, 241]],
    "dog": [[101, 101, 141, 141]],
}


def iou(a, b):
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area_a + area_b - inter)


def nms(detections, threshold=0.5):
    kept = []
    for cls, box, score in sorted(detections, key=lambda d: -d[2]):
        if all(cls != k[0] or iou(box, k[1]) < threshold for k in kept):
            kept.append((cls, box, score))
    return kept


def average_precision(detections, ground_truth, threshold=0.5):
    ranked = sorted(detections, key=lambda d: -d[2])
    matched = set()
    tp = fp = 0
    precisions, recalls = [], []
    for _, box, _ in ranked:
        best, best_iou = None, 0.0
        for i, gt in enumerate(ground_truth):
            if i in matched:
                continue
            overlap = iou(box, gt)
            if overlap > best_iou:
                best, best_iou = i, overlap
        if best is not None and best_iou >= threshold:
            matched.add(best)
            tp += 1
        else:
            fp += 1
        precisions.append(tp / (tp + fp))
        recalls.append(tp / len(ground_truth))
    ap, previous_recall = 0.0, 0.0
    for i, recall in enumerate(recalls):
        if recall > previous_recall:
            ap += (recall - previous_recall) * max(precisions[i:])
            previous_recall = recall
    return ap


print("iou cat#0 vs cat#1:", round(iou(DETECTIONS[0][1], DETECTIONS[1][1]), 3))
kept = nms(DETECTIONS)
print("kept after nms:", [(cls, score) for cls, _, score in kept])
aps = []
for cls in ("cat", "dog"):
    ap = average_precision([d for d in kept if d[0] == cls], GROUND_TRUTH[cls])
    aps.append(ap)
    print(f"AP {cls}: {ap:.3f}")
print("mAP:", round(sum(aps) / len(aps), 3))
without_fp = [d for d in kept if d[0] == "cat" and d[2] != 0.99]
print("AP cat without the top false positive:", round(average_precision(without_fp, GROUND_TRUTH["cat"]), 3))""",
        "line_notes": [
            "Boxes are [x1, y1, x2, y2] in pixels here; mixing that with [x, y, w, h] is the most common detector bug.",
            "IoU is intersection over union: intersection area divided by the sum of areas minus the intersection.",
            "NMS sorts by score descending, so the highest-confidence box always wins a cluster.",
            "The class check in NMS makes it class-aware: a cat and a dog on the same object are both kept.",
            "AP matches each detection to the best unclaimed GT, so one GT cannot be counted twice.",
            "Precision and recall are recorded at every rank, not only at a threshold: the curve is the whole trade-off.",
            "The AP loop integrates only when recall increases and uses max(precisions[i:]), the precision envelope of VOC2010+ - the standard all-point interpolation.",
            "mAP is the mean over classes, which hides per-class failures; always print the per-class numbers.",
            "Removing the top false positive raises cat AP from 0.667 to 1.0, showing that AP is rank-based, not count-based.",
        ],
        "expected_output": """iou cat#0 vs cat#1: 0.822
kept after nms: [('cat', 0.99), ('cat', 0.95), ('dog', 0.95), ('dog', 0.9), ('cat', 0.6)]
AP cat: 0.667
AP dog: 0.500
mAP: 0.583
AP cat without the top false positive: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A detector reports mAP 0.62 in evaluation but draws visibly shifted boxes in the demo. "
            "The usual cause is a coordinate convention mismatch: (x, y, w, h) versus (x1, y1, x2, y2), "
            "absolute versus normalised, or boxes in the letterboxed image versus the original. Check "
            "by computing IoU between a prediction and its matched GT: if AP is high, the evaluator "
            "and the drawing code disagree. Then check NMS: class-agnostic suppression hides a second "
            "class on the same object, and a too-high IoU threshold keeps duplicates that inflate FP. "
            "Finally audit the annotations: duplicate GT boxes make a correct detection count as FP for "
            "the second duplicate. Print the number of GT per class and the score distribution before "
            "touching the model."
        ),
        "followups": [
            {
                "q": "Why NMS at all?",
                "a": "Dense detectors produce many overlapping boxes for one object. NMS sorts by score and removes any box that overlaps a kept one above a threshold, per class. Without it, AP would count duplicates as false positives and the demo would draw a dozen boxes around one face. The cost is that two genuinely overlapping objects of the same class can suppress each other; soft-NMS or learned NMS address that.",
            },
            {
                "q": "What does mAP hide?",
                "a": "The operating point: mAP integrates over all confidence thresholds, but you deploy at one. It also hides per-class failures in the mean, small-object performance (COCO's area splits help), localisation quality (AP50 vs AP75), and the cost of false positives in your application. Always report per-class AP and the PR curve at the deployed threshold.",
            },
            {
                "q": "How do you handle class imbalance in detection?",
                "a": "Most anchors are background. Two-stage detectors sample a fixed ratio; one-stage detectors use focal loss to down-weight easy negatives, or define objectness so the classification head sees balanced positives. Also report per-class AP: a rare class can be excellent in the mean and terrible in practice.",
            },
            {
                "q": "What is the difference between AP50 and AP[.5:.95]?",
                "a": "AP50 matches at IoU 0.5 only, so a loose box still counts. COCO's AP averages over thresholds 0.5 to 0.95 in steps of 0.05, rewarding tight localisation. A model can look strong at AP50 and weak at AP75 if its boxes are systematically too large or shifted.",
            },
            {
                "q": "How would you deploy a detector under a latency budget?",
                "a": "Pick the operating threshold from the PR curve for your precision/recall requirement, not the default. Distil or prune the backbone, lower the input resolution (and re-measure small-object AP), export to ONNX or TensorRT, fuse batch norm, and profile NMS - it is often the bottleneck at high resolution. Measure end-to-end latency on the target hardware, not FLOPs.",
            },
        ],
        "spoken_answer": (
            "Object detection predicts a set of boxes with classes and scores. A backbone extracts "
            "features, a neck merges scales, and a head predicts class scores and box offsets for "
            "anchors or points. Training is an assignment problem: proposals matching a ground-truth "
            "box by IoU are positives and the rest are negatives, with focal loss or sampling for "
            "the imbalance. At inference you decode boxes, threshold and run per-class NMS. "
            "Evaluation matches detections to GT at an IoU threshold, counts TP and FP in score "
            "order, and integrates the precision-recall curve into AP; mAP averages classes. The "
            "thing I would emphasise is that AP is rank-based and threshold-free, while deployment "
            "is a single operating point, so I always report the per-class AP and the PR curve."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py, exercise dl-max-pool: why is pooling part of a detector backbone?",
                "a": "Max pooling halves spatial resolution and grows the effective receptive field, so deeper stages see larger context while keeping the strongest activations. In a detector the same trade-off appears as stride: high-resolution maps find small objects, low-resolution maps carry semantics. That is exactly why an FPN neck exists - it combines both scales instead of choosing one.",
            },
            {
                "q": "sk-metrics computes precision, recall and F1 from a confusion matrix. How does AP relate to it?",
                "a": "AP is precision and recall computed over a ranking of detections instead of a fixed threshold. Each rank adds one TP or FP, giving a (precision, recall) point, and AP integrates that curve. sk-metrics is the single-threshold version; AP is the whole curve - which is why AP is threshold-free but still depends on the IoU threshold.",
            },
            {
                "q": "dl-batch-norm-inference uses running statistics at inference. Why does that matter for a detector in production?",
                "a": "Training normalises with batch statistics and updates the running estimates; inference must use the running ones, or one image's output would depend on the others in the batch. A detector exported with unfused or incorrectly restored batch-norm statistics can lose many points of mAP - a classic 'the model got worse after deployment' bug.",
            },
            {
                "q": "tf-positional-encoding exists because attention is permutation-invariant. What role does it play in a transformer detector like DETR?",
                "a": "DETR treats detection as set prediction: object queries attend over image features, and positional encodings tell the queries where the patches are. Without them attention sees an unordered bag of features and cannot localise. It is the same reason the encoding exercise matters for text transformers.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then lower the NMS threshold to 0.3 and predict which boxes "
            "disappear before running. Finally raise the AP IoU threshold to 0.95 and explain why cat "
            "AP collapses - the boxes are near-perfect, but not that near."
        ),
        "common_errors": [
            "Mixing box formats (xywh vs xyxy) between training, NMS and evaluation.",
            "Class-agnostic NMS on a multi-class detector.",
            "Reporting mAP without the per-class breakdown or the deployed threshold.",
            "Duplicated or missing ground-truth annotations.",
            "Evaluating at a different input resolution than deployment.",
            "Forgetting that AP is rank-based: one confident false positive costs more than a low-confidence miss.",
        ],
        "modifications": [
            "Make NMS class-agnostic and compare the kept list.",
            "Add a second ground-truth dog that overlaps the first and watch AP change.",
            "Apply a score threshold of 0.9 before computing AP and explain why AP is no longer comparable.",
            "Implement soft-NMS (decay scores by IoU instead of removing) and compare on the crowded boxes.",
        ],
        "challenge": (
            "Given detections and ground truth, implement AP at IoU 0.5 and 0.75 and decide which "
            "model you would deploy for a defect detector where a missed defect costs 100x a false "
            "alarm."
        ),
        "interview": [
            {"q": "Explain mAP and its failure modes.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do one-stage and two-stage detectors differ?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle small objects?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mm-vision-language": {
        "depth": "full",
        "intro": (
            "In one sentence: a vision-language model turns an image into tokens, projects them into "
            "the language model's embedding space, and lets the decoder attend over image and text "
            "together. This lesson covers the encoder-to-LLM bridge, the token budget arithmetic, "
            "what resolution buys and costs, and the OCR hybrid that document systems actually use."
        ),
        "what": (
            "A vision-language model (VLM) accepts images and text and returns text. The standard "
            "recipe is a vision encoder that turns an image into a sequence of tokens, a projector "
            "that maps those tokens into the language model's embedding space, and an LLM that "
            "attends over image and text tokens together and generates the answer. Training usually "
            "has an alignment stage (contrastive or captioning) and an instruction-tuning stage."
        ),
        "why": (
            "Text extraction loses layout: a table's cells, a chart's shape, a UI's buttons and a "
            "form's checkboxes are visual facts. A VLM can answer questions about them in one model, "
            "and it can combine OCR text with spatial context. It is also the architecture behind "
            "document understanding, visual agents, accessibility tools and chart QA - and its "
            "failure modes (resolution, token budget, hallucination) are interview favourites "
            "because they are practical."
        ),
        "where": [
            "Document understanding and form extraction",
            "Visual question answering and chart reading",
            "UI and screenshot agents",
            "Accessibility descriptions",
            "Medical imaging reports (with domain models)",
            "Content moderation and captioning",
        ],
        "how": [
            "Split the image into patches (14x14 or 16x16 pixels), flatten each patch, and embed it linearly - the ViT patch embedding.",
            "Add positional information for the patch grid, run the vision encoder, and keep one token per patch (or a pooled summary).",
            "Project the vision tokens to the LLM's embedding dimension with a linear layer, an MLP, or a resampler that reduces the count.",
            "Prepend or interleave the projected tokens with the text token embeddings; the LLM then attends over both.",
            "Train in stages: contrastive alignment of image and text encoders, then captioning, then instruction tuning on (image, question, answer) triples.",
            "At inference, generate text conditioned on the joint sequence; optionally pass OCR text as extra tokens.",
            "Control cost by resolution and patch size: the token count is (height / patch) * (width / patch), and attention grows with its square.",
        ],
        "tradeoffs": [
            "Resolution vs tokens: smaller patches or larger images see more detail but cost quadratically in attention and linearly in the KV cache.",
            "Frozen vs tuned encoder: frozen is cheap and preserves general features; tuning adapts to the domain but needs data and can forget.",
            "Pixels vs OCR text: OCR is exact for digits and small text but loses layout; pixels keep layout but blur small glyphs. The best document systems pass both.",
            "Token reduction (pooling, resampling) vs accuracy: fewer tokens are cheaper and sometimes regularise, but can drop the one region that matters.",
            "Aspect ratio: resizing a tall document to a square distorts text; tiling or native-resolution patch grids preserve it at a higher token cost.",
            "Hallucination vs refusal: instruction tuning that always answers produces confident wrong answers; adding 'I cannot see that' data helps but lowers answer rate.",
            "Latency: prefill over thousands of image tokens dominates time to first token.",
        ],
        "architecture": [
            "image -> patchify -> linear embedding + position -> vision encoder (ViT) -> patch tokens",
            "tokens -> projector (linear / MLP / resampler) -> LLM embedding dimension",
            "[image tokens] + [text tokens] -> decoder LLM -> answer",
            "optional OCR branch -> text tokens -> concatenated with image tokens",
            "training: alignment on image-text pairs -> captioning -> instruction tuning",
        ],
        "worked_example": (
            "The code patchifies an 8x8 image with 4x4 patches into 4 tokens, each projected to "
            "(mean, horizontal gradient, vertical gradient). Only the top-left patch contains the "
            "vertical line, so its token is (0.25, 0.333, 0.0) and the others are zero. A query for "
            "'vertical edge on the right', (0.2, 0.9, 0.1), gets attention weights "
            "(0.29, 0.237, 0.237, 0.237) and cosine 0.906 with that patch, 0.0 with an empty one. The "
            "same arithmetic explains the cost: 224px at patch 14 is 256 tokens, 1024px at patch 16 "
            "is 4096 tokens - 16x the tokens and far more than 16x the attention work."
        ),
        "skeleton": """import math

IMAGE = [[0, 0, 0, 1, 0, 0, 0, 0]] * 4 + [[0] * 8] * 4
PATCH = 4


def patches(image, patch):
    # TODO: yield patch-sized 2D blocks in row-major order
    ...


def project(patch):
    # TODO: return [mean brightness, horizontal gradient, vertical gradient]
    ...


def attention(query, keys):
    # TODO: softmax(query.key / sqrt(d))
    ...


# TODO: print the tokens and the attention weights
# TODO: print the token count for 224/14, 448/14, 1024/16, 1024/32
""",
        "implementation": """# Image patches become tokens, tokens join the text context, attention selects.
import math

IMAGE = [
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
]
PATCH = 4


def patches(image, patch):
    out = []
    for r in range(0, len(image), patch):
        for c in range(0, len(image), patch):
            out.append([row[c:c + patch] for row in image[r:r + patch]])
    return out


def project(patch):
    # Three interpretable features: mean brightness, horizontal and vertical gradient.
    values = [v for row in patch for v in row]
    mean = sum(values) / len(values)
    horizontal = sum(
        patch[r][c + 1] - patch[r][c]
        for r in range(len(patch)) for c in range(len(patch) - 1)
    ) / (len(patch) * (len(patch) - 1))
    vertical = sum(
        patch[r + 1][c] - patch[r][c]
        for r in range(len(patch) - 1) for c in range(len(patch))
    ) / ((len(patch) - 1) * len(patch))
    return [round(mean, 3), round(horizontal, 3), round(vertical, 3)]


def softmax(scores):
    shifted = [s - max(scores) for s in scores]
    exps = [math.exp(s) for s in shifted]
    return [e / sum(exps) for e in exps]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cosine(a, b):
    na = math.sqrt(dot(a, a))
    nb = math.sqrt(dot(b, b))
    return 0.0 if not na or not nb else dot(a, b) / (na * nb)


def attention(query, keys):
    scores = [dot(query, key) / math.sqrt(len(query)) for key in keys]
    return softmax(scores)


tokens = [project(p) for p in patches(IMAGE, PATCH)]
query = [0.2, 0.9, 0.1]  # "a vertical edge on the right"
weights = attention(query, tokens)

print("patch tokens (mean, h-grad, v-grad):")
for token in tokens:
    print(" ", token)
print("attention:", [round(w, 3) for w in weights])
print("best patch:", max(range(len(tokens)), key=lambda i: weights[i]))
print("cosine(query, token 0):", round(cosine(query, tokens[0]), 3))
print("cosine(query, token 1):", round(cosine(query, tokens[1]), 3))
for size, patch in [(224, 14), (448, 14), (1024, 16), (1024, 32)]:
    count = (size // patch) ** 2
    print(f"{size}px / patch {patch}: {count} tokens ({count / 256:.0f}x the 224px count)")""",
        "line_notes": [
            "Patches are taken in row-major order, so token index = (row // patch) * (width // patch) + (col // patch) - that mapping is how a region citation works.",
            "The projection is deliberately interpretable instead of a random matrix: a real ViT learns it, but the shape of the computation is identical.",
            "The horizontal gradient is positive when brightness increases left to right, which is why the line on the right edge of a patch scores positively.",
            "Softmax subtracts the maximum before exponentiating for numerical stability - the same trick as the repo's dl-softmax exercise.",
            "Scaling by sqrt(d) keeps logits from growing with the token dimension; without it attention saturates.",
            "The attention weights sum to 1, so 'best patch' is a relative statement even when all patches are empty.",
            "Cosine returns 0.0 for a zero token instead of NaN; an empty patch has no direction.",
            "Token count grows with the square of the side divided by the patch size: 1024px at patch 16 is 16x the 224px count.",
        ],
        "expected_output": """patch tokens (mean, h-grad, v-grad):
  [0.25, 0.333, 0.0]
  [0.0, 0.0, 0.0]
  [0.0, 0.0, 0.0]
  [0.0, 0.0, 0.0]
attention: [0.29, 0.237, 0.237, 0.237]
best patch: 0
cosine(query, token 0): 0.906
cosine(query, token 1): 0.0
224px / patch 14: 256 tokens (1x the 224px count)
448px / patch 14: 1024 tokens (4x the 224px count)
1024px / patch 16: 4096 tokens (16x the 224px count)
1024px / patch 32: 1024 tokens (4x the 224px count)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A document VLM reads every number in a table wrong, while a human and an OCR tool read "
            "them fine. Likely causes, in order: the page was resized to a square and the text became "
            "too small (check effective pixels per glyph); the token budget truncated the page (check "
            "how many image tokens survived); the OCR text was available but not passed (the model "
            "can only see what is in the prompt); or the question asks for a precise value that the "
            "model is bad at even when it can see it. Diagnose by cropping the failing cell, "
            "upscaling it and asking the same question - if it now answers, it is resolution. Then "
            "pass OCR text alongside the image: if the error disappears, the failure is visual "
            "acuity, not reasoning. Do not tune the prompt before that ablation."
        ),
        "followups": [
            {
                "q": "Why not just OCR the document and use a text model?",
                "a": "OCR gives exact characters but throws away layout: which number belongs to which column, whether a box is checked, where a signature sits, how tall a bar is. For extracting fields, OCR plus rules is excellent; for questions about structure, a VLM that sees the page is better. The strongest systems do both: OCR for exact strings, vision for layout, and a model that reconciles them.",
            },
            {
                "q": "How is the image encoder trained?",
                "a": "Usually pretrained on image-text pairs with a contrastive objective (CLIP-style), so its features already align with language, then optionally fine-tuned jointly with the LLM during instruction tuning. Some models freeze it, some unfreeze the top layers, some train a resampler. That is a data and compute trade-off, not a law.",
            },
            {
                "q": "Why does more resolution help and hurt?",
                "a": "It helps because small text and fine defects occupy more pixels - an 8pt digit at 512px is a blur. It hurts because tokens grow with the square of the side, attention with the square of tokens, and the KV cache linearly; long contexts also dilute attention and can lower accuracy on the needle. Tiling, dynamic resolution and token merging are the usual compromises.",
            },
            {
                "q": "How do you reduce hallucination in a VLM?",
                "a": "Make refusal acceptable and train it, ground answers in region citations, evaluate with a faithfulness check that asks whether the answer is supported by the image, and use deterministic extraction (OCR) for exact values. Temperature 0 helps reproducibility, not truth. For high-stakes documents a human review gate is still the honest answer.",
            },
            {
                "q": "How would you evaluate a VLM?",
                "a": "Separate perception from reasoning: OCR/character accuracy, region grounding, VQA accuracy on held-out sets, hallucination rate on questions whose answer is absent, and field-level precision/recall for extraction. Include a text-only baseline and an OCR baseline to see what the image adds. Report per-document-type results - averages hide that tables fail while prose works.",
            },
        ],
        "spoken_answer": (
            "A VLM is an encoder-projector-LLM pipeline. Patches of the image go through a vision "
            "encoder, a projector maps them into the language embedding space, and the decoder "
            "attends over image and text tokens together to generate the answer. Training is "
            "alignment first, then instruction tuning. The engineering is dominated by the token "
            "budget: token count scales with the square of the image side over the patch size, so a "
            "1024px page costs 16 times a 224px thumbnail, and attention grows faster still. That is "
            "why document systems tile, use dynamic resolution and pass OCR text alongside the "
            "pixels. I evaluate perception and reasoning separately, because a model can describe a "
            "chart perfectly and still misread one digit."
        ),
        "project_drill": [
            {
                "q": "app/materials/generator.py renders resumes to PDF with Playwright Chromium (html_to_pdf). Why should a document VLM not be the only reader of those PDFs?",
                "a": "Because the exact strings that matter - dates, phone numbers, percentages - are small glyphs that vision models misread, while the PDF already contains the text. The generator knows the HTML it rendered, so text extraction is exact and free; the VLM adds layout and structure. Use both, and let the exact text win for fields.",
            },
            {
                "q": "app/coach/content/coding.py, exercise dl-attention-weights computes softmax(q.k / sqrt(d)). What is the equivalent step inside a VLM?",
                "a": "Every LLM layer attends from text tokens to image tokens with exactly that scaled dot-product. Image tokens are just more keys and values in the same attention, and the sqrt(d) scaling matters even more because image token counts are large and logits can grow.",
            },
            {
                "q": "rag-markdown-chunks splits a document by headings. How would you chunk a scanned PDF for a VLM?",
                "a": "By layout, not markdown: page, then detected region (table, figure, paragraph), keeping each region's coordinates as metadata. Headings still exist but must be detected visually. The principle from the exercise carries over - chunk on structure so each chunk is about one idea - only the structure detector changes.",
            },
            {
                "q": "app/coach/coverage.py lists CLIP, Whisper and Vision APIs under multimodal AI. What do the three share?",
                "a": "All three are encoders that turn a non-text modality into a representation a text model can use: CLIP aligns images with text, Whisper turns audio into text tokens, and hosted vision APIs return text descriptions. A VLM is the same pattern with the encoder wired directly into an LLM - encode, project, join the text context.",
            },
            {
                "q": "rag-citation-check validates citations against the retrieved context. How does that idea apply to a VLM that cites regions?",
                "a": "A citation is only useful if it is checkable: the cited chunk must actually support the claim. For a VLM the citation is a region id or bounding box, so the check is whether the answer's claim appears inside that region - and a mismatch is a detectable hallucination. The exercise's discipline (verify, do not trust the model's own reference) carries over exactly.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move the vertical line to column 5 and predict which patch "
            "wins attention before running. Finally change the query to (0.9, 0.1, 0.1) ('bright "
            "patch') and explain why the attention spreads across the left patches."
        ),
        "common_errors": [
            "Square-resizing a tall document and destroying small text.",
            "Ignoring the token budget - the page is truncated before the question is asked.",
            "Assuming the model can read tiny digits because it can describe the picture.",
            "Not passing OCR text that is already available.",
            "Reporting VQA accuracy without a hallucination or refusal measure.",
            "Comparing VLMs at different input resolutions.",
        ],
        "modifications": [
            "Use patch size 2 and count the tokens, then explain the 4x growth.",
            "Add a second vertical line in the bottom-right patch and see how attention splits.",
            "Replace the interpretable projection with a mean-only token and observe that all patches look alike.",
            "Ask a query that should attend to an empty patch and explain the uniform softmax.",
        ],
        "challenge": (
            "Build a tiny document-VLM evaluation: take three generated resume PDFs, extract text "
            "with the PDF pipeline, render the page to an image, and ask the same field questions to "
            "(a) text only, (b) image only, (c) both. Report field-level accuracy and a hallucination "
            "count, and recommend which channel to trust for which field."
        ),
        "interview": [
            {"q": "Why can a VLM fail on a chart that OCR reads fine?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you reduce the token cost of a high-resolution image?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a document VLM?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "rl-q-learning": {
        "depth": "full",
        "intro": (
            "In one sentence: Q-learning learns how good each action is in each state by repeatedly "
            "nudging its estimate toward the reward plus the best value of the next state. This "
            "lesson covers the Bellman update, why it is off-policy, what exploration and discounting "
            "do, a runnable grid-world agent, and the bugs that make an RL run look like it is "
            "learning when it is not."
        ),
        "what": (
            "Q-learning is a model-free, off-policy reinforcement-learning algorithm that learns the "
            "optimal action-value function Q(s, a) from sampled transitions. It bootstraps: the target "
            "for a transition is the immediate reward plus the discounted best value of the next "
            "state. With a table it converges to the optimal policy under exploration conditions; "
            "with a neural network it becomes DQN."
        ),
        "why": (
            "It needs no model of the environment - no transition probabilities, just experience. It "
            "learns the optimal policy while following an exploratory one (off-policy), so it can "
            "learn from random data, replay buffers or another policy. It is the conceptual bridge "
            "from dynamic programming (known model) to deep RL (function approximation), and its "
            "failure modes - exploration, bootstrapping, maximisation bias - are the failure modes of "
            "every deep RL system."
        ),
        "where": [
            "Grid worlds and toy control",
            "Pricing and inventory simulations",
            "Recommendation and ad allocation (as a bandit)",
            "Scheduling and resource allocation",
            "Game agents (DQN on Atari)",
            "Robotics and industrial control (with function approximation)",
        ],
        "how": [
            "Model the problem as an MDP: states S, actions A, transition P(s' | s, a), reward R, discount gamma.",
            "Define Q(s, a) as the expected discounted return after taking a in s and then acting optimally.",
            "Use the Bellman optimality equation: Q*(s, a) = E[r + gamma * max over a' of Q*(s', a')].",
            "Initialise Q (zeros, or optimistically).",
            "Act with an exploratory policy: epsilon-greedy, softmax, or count-based optimism.",
            "Observe (s, a, r, s') and update Q(s, a) <- Q(s, a) + alpha * (r + gamma * max over a' of Q(s', a') - Q(s, a)). The parenthesised term is the TD error.",
            "Do not bootstrap if s' is terminal: the target is just r.",
            "Decay alpha and epsilon; tabular convergence needs every state-action pair visited infinitely often.",
            "Extract the greedy policy pi(s) = argmax over a of Q(s, a).",
        ],
        "tradeoffs": [
            "alpha: high learns fast but forgets and oscillates; low is stable but slow. Decay it for convergence.",
            "gamma: low is myopic; high values long horizons but propagates noise and can diverge with bad approximation.",
            "epsilon: constant exploration never converges to a deterministic policy; decayed (GLIE) exploration does, but too fast gets stuck.",
            "Q-learning vs SARSA: Q uses the max (off-policy, optimistic, can overestimate); SARSA uses the action actually taken (on-policy, safer near cliffs).",
            "Maximisation bias: the max of noisy estimates is upward-biased; double Q-learning decouples selection from evaluation.",
            "Tabular vs function approximation: tables are exact but scale with the state space; a network generalises but loses convergence guarantees (the deadly triad of function approximation, bootstrapping and off-policy data).",
            "Reward shaping: speeds learning but can change the optimal policy; potential-based shaping is the safe form.",
        ],
        "architecture": [
            "environment: state -> step(action) -> (next state, reward, done)",
            "agent: Q table or network, behaviour policy (epsilon-greedy), update rule",
            "data: transitions (s, a, r, s', done), optionally a replay buffer",
            "loop: act, store, sample, compute target, update, decay",
            "evaluation: greedy rollouts, episode return, policy visualisation",
        ],
        "worked_example": (
            "In the code's 3x3 grid the trap is reachable from (0, 1) by moving right, and after 300 "
            "episodes Q(0, 1) = [0, 0.81, 0.656, -1.0] for up, down, left, right: the trap's value is "
            "exactly -1, the best move is down at 0.81, and the greedy policy from the start walks "
            "(0,0) -> (1,0) -> (1,1) -> (1,2) -> (2,2) for a return of 1.0. The agent takes the long "
            "way around the wall because the discounted goal is worth more than the immediate -1, "
            "and it learned that only by sampling the trap."
        ),
        "skeleton": """import random

GRID = [["S", ".", "T"], [".", ".", "."], [".", "#", "G"]]
TERMINALS = {"G": 1.0, "T": -1.0}
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def step(state, action):
    # TODO: move, bounce off walls, return (next_state, reward, done)
    ...


q = {}
rng = random.Random(0)
for episode in range(300):
    # TODO: epsilon-greedy action, observe, TD update, decay epsilon
    ...
""",
        "implementation": """# Tabular Q-learning on a tiny grid: learn action values from sampled rewards.
import random

GRID = [
    ["S", ".", "T"],
    [".", ".", "."],
    [".", "#", "G"],
]
TERMINALS = {"G": 1.0, "T": -1.0}
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
ARROWS = ["^", "v", "<", ">"]


def step(state, action):
    r, c = state
    dr, dc = ACTIONS[action]
    nr, nc = r + dr, c + dc
    if not (0 <= nr < 3 and 0 <= nc < 3) or GRID[nr][nc] == "#":
        return state, 0.0, False
    if GRID[nr][nc] in TERMINALS:
        return (nr, nc), TERMINALS[GRID[nr][nc]], True
    return (nr, nc), 0.0, False


def legal(state):
    return [a for a in range(4) if step(state, a)[0] != state or step(state, a)[2]]


states = [(r, c) for r in range(3) for c in range(3) if GRID[r][c] not in "#GT"]
q = {s: [0.0] * 4 for s in states}
rng = random.Random(0)
alpha, gamma = 0.5, 0.9

for episode in range(300):
    epsilon = max(0.05, 1.0 - episode / 200)
    state = (0, 0)
    for _ in range(50):
        if rng.random() < epsilon:
            action = rng.choice(legal(state))
        else:
            action = max(legal(state), key=lambda a: q[state][a])
        nxt, reward, done = step(state, action)
        future = 0.0 if done or nxt not in q else gamma * max(q[nxt])
        q[state][action] += alpha * (reward + future - q[state][action])
        state = nxt
        if done:
            break

print("Q at start:", [round(v, 3) for v in q[(0, 0)]])
print("Q at (0, 1):", [round(v, 3) for v in q[(0, 1)]])
for r in range(3):
    row = []
    for c in range(3):
        cell = GRID[r][c]
        row.append(cell if cell in "#GT" else ARROWS[max(legal((r, c)), key=lambda a: q[(r, c)][a])])
    print(" ".join(row))

path = [(0, 0)]
state = (0, 0)
for _ in range(10):
    action = max(legal(state), key=lambda a: q[state][a])
    state, reward, done = step(state, action)
    path.append(state)
    if done:
        break
print("greedy path:", path, "reward:", reward)""",
        "line_notes": [
            "The reward lives only on terminal transitions, so every earlier Q value is learned by bootstrapping backwards from G or T.",
            "legal() filters moves that leave the state unchanged with no reward, so bumping into a wall is never mistaken for a good action.",
            "Q is a dict from state to a list of four action values: the tabular agent's whole memory.",
            "The seed makes the run reproducible; RL results without a seed are anecdotes.",
            "Epsilon decays linearly to 0.05 over 200 episodes: early episodes explore, later ones exploit.",
            "The max over q[nxt] is what makes it off-policy - the update targets the best next action, not the one the behaviour policy would take.",
            "future is zero when done or when nxt is terminal: bootstrapping from a terminal state is the classic value-inflation bug.",
            "alpha=0.5 averages recent experience heavily; a decaying alpha is what the convergence proof wants.",
            "The policy grid is argmax over legal actions only, which is why walls do not show arrows.",
            "The greedy path is evaluated with the same environment, so its reward is the honest test of what was learned.",
        ],
        "expected_output": """Q at start: [0.0, 0.729, 0.0, 0.729]
Q at (0, 1): [0.0, 0.81, 0.656, -1.0]
v v T
> > v
^ # G
greedy path: [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2)] reward: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An agent trains for hours and its Q table is still all zeros or the policy is random. "
            "Check in order: (1) is the reward ever reached? Print the number of terminal transitions "
            "and the episode return - if the goal is never hit, the episode length or epsilon is "
            "wrong. (2) Is epsilon decaying? A constant epsilon keeps the behaviour policy random, so "
            "the greedy policy never stabilises. (3) Is the terminal transition bootstrapped? Using "
            "r + gamma * max Q(s') when done is true inflates terminal values; the target must be r. "
            "(4) Are illegal actions included in the max? A self-loop on a wall can make bumping look "
            "as good as moving. (5) Is gamma = 1 with a non-episodic loop? Values can grow without "
            "bound. (6) Is alpha too large with function approximation? The TD error oscillates and "
            "diverges - the deadly triad. Diagnose with a fixed seed, a tiny grid and a print of the "
            "TD-error distribution before changing the algorithm."
        ),
        "followups": [
            {
                "q": "On-policy vs off-policy?",
                "a": "SARSA is on-policy: it updates Q(s, a) toward the value of the action the behaviour policy actually took next, so it learns the value of the policy it follows, exploration included. Q-learning is off-policy: it updates toward the max over next actions, so it learns the optimal policy even while behaving randomly. Off-policy is more data-efficient and can learn from replay, but it is optimistic in noisy environments and can overestimate; on-policy is safer near cliffs but needs fresh data.",
            },
            {
                "q": "Why explore at all?",
                "a": "Without exploration the agent only visits states its current policy reaches, so a slightly worse action is never tried and the policy can lock into a local optimum. Epsilon-greedy guarantees every action a chance; optimism or count-based bonuses explore more intelligently. The theory needs every state-action pair visited infinitely often, which is why epsilon must not decay to zero too fast.",
            },
            {
                "q": "What does gamma do?",
                "a": "It sets the horizon: the effective horizon is about 1/(1-gamma). Gamma near 0 makes the agent myopic (it grabs an immediate reward even if it is a trap); gamma near 1 makes it value the distant goal but slows credit propagation and amplifies noise. In episodic tasks with a terminal reward, gamma also scales the value of the goal itself.",
            },
            {
                "q": "How does this become DQN?",
                "a": "Replace the table with a neural network Q_theta(s, a), train it on minibatches from a replay buffer, and use a frozen target network for the bootstrap target to stop the moving-target instability. Add epsilon-greedy behaviour, reward clipping and a Huber loss. The update rule is the same TD error; the three additions (replay, target network, function approximation) are what make it stable.",
            },
            {
                "q": "How do you know it converged?",
                "a": "Tabular Q-learning converges when every pair is visited infinitely often and alpha decays appropriately. Practically: watch the greedy policy and the value function stabilise, evaluate with greedy rollouts over many episodes, and check that the Bellman residual ||Q - TQ|| is small on visited states. A flat learning curve with a random policy is not convergence - look at the return distribution.",
            },
        ],
        "spoken_answer": (
            "Q-learning learns the value of each action in each state from sampled experience. After "
            "each transition it moves the estimate a fraction alpha toward the reward plus the "
            "discounted best value of the next state - the Bellman optimality target. Because the "
            "target uses the max, it is off-policy: it learns the optimal policy while the agent "
            "explores with epsilon-greedy. Terminal states must not be bootstrapped, and epsilon must "
            "decay or the policy never settles. With a table it converges under the usual visiting "
            "conditions; replacing the table with a network, a replay buffer and a target network "
            "gives DQN. I debug it by checking the reward is reached, the terminal target, and the "
            "TD-error distribution before touching the algorithm."
        ),
        "project_drill": [
            {
                "q": "app/coach/progress.py grade_revision is an SM-2-style policy: it updates ease, interval and repetitions from a quality score. Frame it as an RL problem - what are the state, action and reward?",
                "a": "State: the learner's memory strength for an item, observed through its history (repetitions, ease, lapses, last result). Action: the next interval in days. Reward: whether the learner recalls it at review time, minus a cost for reviewing too often. SM-2 is a hand-designed policy, not a learned one - it applies fixed rules instead of estimating Q(state, interval).",
            },
            {
                "q": "app/coach/models.py RevisionItem stores interval_days, ease, repetitions and lapses. Why is that a good state representation for a bandit or Q-learning formulation?",
                "a": "It is compact and close to a sufficient statistic: ease summarises how fast the item is learned, repetitions the exposure, lapses the failures. A bandit over intervals could use exactly these as features and learn which interval maximises recall per review. The table would be over discretised (ease, repetitions) buckets - small enough to learn, big enough to matter.",
            },
            {
                "q": "app/coach/content/coding.py has py-number-of-islands (grid BFS). Why is BFS the right tool there while Q-learning is right for a stochastic environment?",
                "a": "BFS assumes a known, deterministic transition model and finds the shortest path exactly by exploring level by level. An MDP with unknown or stochastic transitions has no adjacency list to BFS; Q-learning learns values from sampled transitions, including the expectation over randomness. If the grid were slippery, the BFS shortest path could be the wrong policy.",
            },
            {
                "q": "ml-kmeans-step is a greedy assignment/update iteration with no reward signal. What makes it different from RL?",
                "a": "K-means has a fixed objective (inertia) and full knowledge of the data; each step decreases the objective deterministically. RL has delayed, sampled rewards and an unknown transition model, so the agent must balance exploration against exploitation and estimate values from returns. K-means is closer to policy iteration on a degenerate MDP where the data is given and exploration is unnecessary.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set gamma = 0.99 and explain why the goal's value rises "
            "relative to the trap. Finally change the trap reward to +1 and watch the policy take the "
            "shortcut - the reward function, not the algorithm, defines what is optimal."
        ),
        "common_errors": [
            "Bootstrapping from a terminal state.",
            "Including invalid actions in the max.",
            "Never decaying epsilon, or decaying it too fast.",
            "Forgetting that Q-learning is off-policy when debugging with replay.",
            "Interpreting Q values as rewards rather than discounted returns.",
            "Using gamma = 1 in a continuing task with no bound on values.",
        ],
        "modifications": [
            "Set alpha to 0.1 and compare how many episodes are needed to learn the trap.",
            "Use SARSA (update with the action actually taken) and compare the policy near the trap.",
            "Make the environment slippery (a 10% chance of a random move) and see whether Q-learning still finds the goal.",
            "Initialise Q optimistically at 1.0 and observe how exploration changes before epsilon decays.",
        ],
        "challenge": (
            "Implement double Q-learning on the same grid and compare the Q values for the states "
            "next to the trap with standard Q-learning. Explain where the overestimation came from."
        ),
        "interview": [
            {"q": "On-policy vs off-policy?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain the Q-learning update and the role of the max.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug an RL agent that is not learning?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
