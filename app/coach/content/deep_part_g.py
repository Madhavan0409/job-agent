"""Deep-topic blueprints, batch G: the deep-learning track.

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
    "dl-backprop": {
        "depth": "full",
        "intro": (
            "In one sentence: backpropagation is reverse-mode automatic differentiation of a "
            "scalar loss over the computation graph - one forward pass stores the intermediates, "
            "one backward pass applies the chain rule in reverse and yields every parameter "
            "gradient for roughly the cost of two forward passes. This lesson covers the "
            "mechanism, the memory trade-off, working code with a finite-difference check, a real "
            "gradient bug and the follow-ups interviewers ask."
        ),
        "what": (
            "Backpropagation computes the gradient of a scalar loss with respect to every "
            "parameter of a network. The forward pass evaluates the function and keeps the "
            "intermediate values; the backward pass starts with dL/dL = 1 and, walking the graph "
            "in reverse topological order, multiplies each node's incoming gradient by the local "
            "derivative (its vector-Jacobian product). Gradients are accumulated at shared nodes "
            "and leaves. It is the chain rule organised so that each intermediate derivative is "
            "computed once and reused."
        ),
        "why": (
            "Without it you would estimate each of N parameter gradients separately - finite "
            "differences cost N+1 forward passes for N parameters. Backprop costs about one extra "
            "forward pass for all N gradients at once, which is what makes training modern "
            "networks feasible. It also explains the failure modes you will meet in practice: "
            "memory grows with saved activations, and gradients are products of many local "
            "derivatives, which is where vanishing and exploding gradients come from."
        ),
        "where": [
            "Training every neural network: MLPs, CNNs, transformers, diffusion models",
            "Autograd engines: PyTorch, TensorFlow, JAX (reverse-mode transform)",
            "Gradient checking and debugging of hand-written layers",
            "Structured prediction and CRFs, where the loss is a partition function",
            "Differentiable rendering, physics and optimisation layers",
        ],
        "how": [
            "Forward: compute each node in order and keep the inputs/outputs the backward pass will need.",
            "The loss is a scalar; seed the backward pass with dL/dL = 1.",
            "Reverse topological order: for each node, grad_input = grad_output * local derivative.",
            "At a fan-out node, sum the gradients arriving from every consumer - a value used twice gets two contributions.",
            "Reach the leaves (parameters, inputs); their accumulated gradient is dL/dparam.",
            "The optimiser consumes those gradients: p <- p - lr * grad. Backprop is not the learning algorithm; it is the gradient provider.",
            "For a layer z = W x + b, dL/dW = dL/dz outer x, dL/db = dL/dz, dL/dx = W^T dL/dz.",
            "Through an activation, multiply by its derivative: for sigmoid, h(1-h); for ReLU, 1 if pre-activation > 0.",
        ],
        "tradeoffs": [
            "Memory vs compute: saved activations make backward cheap but memory grows with batch size and depth; checkpointing recomputes activations to trade memory for time.",
            "Reverse mode vs forward mode: reverse is cheap when the output is a scalar (many inputs, one output); forward mode is cheap when inputs are few - the transpose of the same cost argument.",
            "Precision: float32 is the default; the backward pass can underflow in deep products, so some frameworks keep the loss in float32 under mixed precision.",
            "Numerical stability: a fused softmax-cross-entropy has the clean gradient p - y; composing the two naively can overflow.",
            "Large batches give smoother gradients but need more memory - gradient accumulation emulates big batches by summing small ones.",
            "In-place operations save memory but can destroy a value the backward pass still needs; autograd raises on version changes.",
        ],
        "architecture": [
            "forward pass: input -> affine -> activation -> ... -> loss (activations cached)",
            "computational graph: nodes are operations, edges are tensors; each op knows its backward formula",
            "backward pass: reverse order, vector-Jacobian products, gradients accumulated into leaves",
            "optimiser step: applies parameter gradients (SGD, Adam, ...)",
            "autograd engine: tracks requires_grad tensors, builds grad_fn nodes during the forward pass, frees the graph after backward unless retained",
        ],
        "worked_example": (
            "A 2-2-1 sigmoid network on one example x = [1, -1], target 1. The forward pass gives "
            "prediction 0.6023 and BCE loss 0.507. For binary cross-entropy with sigmoid output, "
            "dL/dz2 simplifies to y - t = -0.3977: the sigmoid derivative cancels against the BCE "
            "derivative. Then dW2 = dL/dz2 * h = [-0.2828, -0.132] and db2 = -0.3977. For the hidden "
            "layer, dL/dz1_j = dL/dz2 * W2_j * h_j(1-h_j) - the same incoming gradient, weighted by "
            "the connection, times the activation derivative. Finally dW1 = outer(dL/dz1, x) = "
            "[[-0.0572, 0.0572], [0.0353, -0.0353]]. The finite-difference estimate of dW1[0][0] "
            "is -0.0572, matching the analytic value: that agreement is the whole verification "
            "method."
        ),
        "skeleton": """import math


def sigmoid(z):
    ...


def forward(x, W1, b1, W2, b2):
    # TODO: hidden layer, then output
    ...


def backward(x, target, W1, b1, W2, b2):
    # TODO: dL/dz2, dW2, db2, then the hidden delta and dW1, db1
    ...


# TODO: print the loss and gradients,
# then compare dW1[0][0] with a finite difference
""",
        "implementation": """import math


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def forward(x, W1, b1, W2, b2):
    h = [sigmoid(sum(w * xi for w, xi in zip(row, x)) + bias) for row, bias in zip(W1, b1)]
    y = sigmoid(sum(w * hi for w, hi in zip(W2, h)) + b2)
    return h, y


def backward(x, target, W1, b1, W2, b2):
    h, y = forward(x, W1, b1, W2, b2)
    d_out = y - target                                  # dL/dz2 for sigmoid + BCE
    dW2 = [d_out * hi for hi in h]
    db2 = d_out
    d_hidden = [W2[j] * d_out * h[j] * (1 - h[j]) for j in range(len(h))]
    dW1 = [[d * xi for xi in x] for d in d_hidden]
    return y, dW1, d_hidden, dW2, db2


x, target = [1.0, -1.0], 1.0
W1 = [[0.5, -0.3], [0.2, 0.8]]
b1 = [0.1, -0.1]
W2 = [0.7, -0.4]
b2 = 0.05

y, dW1, db1, dW2, db2 = backward(x, target, W1, b1, W2, b2)
loss = -(target * math.log(y) + (1 - target) * math.log(1 - y))
print("prediction:", round(y, 4), "loss:", round(loss, 4))
print("dW2:", [round(g, 4) for g in dW2], "db2:", round(db2, 4))
print("dW1:", [[round(g, 4) for g in row] for row in dW1])
print("db1:", [round(g, 4) for g in db1])

eps = 1e-6
base = W1[0][0]
W1[0][0] = base + eps
plus = forward(x, W1, b1, W2, b2)[1]
W1[0][0] = base - eps
minus = forward(x, W1, b1, W2, b2)[1]
W1[0][0] = base


def bce(p):
    return -(target * math.log(p) + (1 - target) * math.log(1 - p))


numeric = (bce(plus) - bce(minus)) / (2 * eps)
print("numeric vs backprop dW1[0][0]:", round(numeric, 4), round(dW1[0][0], 4))""",
        "line_notes": [
            "d_out = y - target: the sigmoid and BCE derivatives cancel; that is why the output delta is so simple.",
            "dW2 = d_out * h: the gradient of a weight is the incoming gradient times the input it multiplied.",
            "d_hidden multiplies by W2[j] (the connection back) and by h(1-h) (the sigmoid derivative) - forget either factor and the hidden layer stops learning correctly.",
            "dW1 = outer(d_hidden, x): each hidden delta scales the whole input vector.",
            "The finite-difference check perturbs one weight by +/- eps and compares (loss+ - loss-)/2eps with the analytic gradient; in float64 and with eps around 1e-6 the two agree to several decimals.",
            "The weight is restored after the check - a classic bug is leaving the perturbation in place and 'verifying' the wrong network.",
        ],
        "expected_output": """prediction: 0.6023 loss: 0.507
dW2: [-0.2828, -0.132] db2: -0.3977
dW1: [[-0.0572, 0.0572], [0.0353, -0.0353]]
db1: [-0.0572, 0.0353]
numeric vs backprop dW1[0][0]: -0.0572 -0.0572""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The loss decreases, but the accuracy plateaus and the hidden layer's weights barely "
            "move. A gradient check shows W2 and b2 match the finite difference while W1 is wrong "
            "by a factor of h(1-h). Cause: you wrote d_hidden = W2[j] * d_out and forgot the "
            "sigmoid derivative. Diagnose methodically: (1) check each parameter matrix separately "
            "with central differences in float64, on a tiny batch, with dropout disabled; (2) look "
            "at the ratio numeric/analytic - a constant ratio means a missing factor, a random "
            "sign means an indexing or transpose bug; (3) print one entry rather than the sum, "
            "because sums hide compensating errors. Then fix the delta and re-check. Two more "
            "classic causes of the same symptom: forgetting to zero the gradients between steps "
            "(the check then compares accumulated values), and computing the numeric gradient "
            "after the optimiser already updated the weights."
        ),
        "followups": [
            {
                "q": "Why does backprop need stored activations, and what does that cost?",
                "a": "The backward pass needs the forward values (h, the pre-activation, the softmax output) to compute local derivatives. Keeping them costs memory proportional to batch size times depth times width - the main reason large batches do not fit. Activation checkpointing keeps only a few and recomputes the rest during backward, trading roughly 30% more compute for much less memory.",
            },
            {
                "q": "Forward mode or reverse mode - when do you use each?",
                "a": "Forward mode propagates one input tangent through the graph: cost scales with the number of inputs, so it is ideal when there are few inputs and many outputs (a jacobian-vector product). Reverse mode propagates one output gradient: cost scales with the number of outputs, ideal for training because the loss is scalar. The same rule explains why JAX exposes both jvp and vjp.",
            },
            {
                "q": "What is the vanishing gradient problem and where does it come from?",
                "a": "The gradient of an early layer is a product of one jacobian per layer. With sigmoid derivatives at most 0.25, a depth of 20 multiplies by at most 0.25^20 - effectively zero. Exploding gradients are the opposite: products above 1. Remedies: ReLU-style activations, residual connections, normalisation, careful initialisation, and gradient clipping for the exploding case.",
            },
            {
                "q": "Is autograd the same as symbolic differentiation?",
                "a": "No. Symbolic differentiation manipulates an expression and can produce huge formulas; autograd applies the chain rule numerically while the program runs, over an implicit graph built by operator overloading. It handles control flow, loops and data-dependent branches that a static expression could not, and it returns numbers, not a new expression.",
            },
            {
                "q": "How do you verify a hand-written backward pass?",
                "a": "Finite differences: central difference (f(w+eps) - f(w-eps)) / 2eps per parameter, in float64, on a tiny input, with stochastic layers off. Compare relative error |num - ana| / max(1e-8, |num| + |ana|) - below 1e-6 is good for float64. Check a handful of entries across every parameter tensor, not just the sum, then delete the check from the hot path.",
            },
        ],
        "spoken_answer": (
            "Backpropagation is reverse-mode autodiff of a scalar loss. I run the forward pass, "
            "keep the intermediate activations, then walk the graph backwards: the output delta "
            "for sigmoid plus cross-entropy is just y minus target, and each earlier delta is the "
            "incoming gradient times the weight times the activation derivative. Weight gradients "
            "are outer products of the delta with the layer input. The cost is about twice a "
            "forward pass for all gradients at once, and the price is memory for the saved "
            "activations - which is why inference needs far less memory than training. To trust a "
            "hand-written backward pass I check it against central finite differences in float64 "
            "with dropout off, entry by entry. The classic bug is a missing activation-derivative "
            "factor in the hidden delta; the classic interview trap is calling backprop an "
            "optimiser - it only produces gradients, the optimiser consumes them."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has the exercise dl-mlp-forward, which is a forward pass only. Why can inference discard intermediates while training cannot?",
                "a": "Inference only needs the output, so activations can be freed as soon as the next layer consumes them - hence torch.no_grad(). Training needs h and the pre-activations in the backward pass, so they are retained until backward finishes. That retention, not the extra arithmetic, is what makes training memory-hungry.",
            },
            {
                "q": "The ml-logistic-step exercise in app/coach/content/coding.py returns (p - y) * x for one gradient step. Why is there no sigmoid derivative in that expression?",
                "a": "Because the loss is binary cross-entropy on a sigmoid output, and the sigmoid derivative cancels the BCE derivative, leaving p - y. The same cancellation appears at the output layer of this lesson's network. If you changed the loss to MSE, the derivative of the sigmoid would reappear - a good reason to pair losses and output activations deliberately.",
            },
            {
                "q": "app/coach/content/mentor_code.py runs 100 steps of the dl-backprop snippet on a single point. Why does it converge at all on one example?",
                "a": "It is fitting that one point: the update drives the decision boundary until the point is classified correctly. That demonstrates the update rule and the gradient direction, not generalisation. With one example the minimum is anything that separates it, so the weights keep drifting after the loss is small.",
            },
            {
                "q": "The dl-cross-entropy exercise in app/coach/content/coding.py computes the loss from logits with log-sum-exp. Why do frameworks fuse softmax and cross-entropy instead of composing the two?",
                "a": "Numerical stability and the clean gradient. Composing softmax then log can underflow to log(0); log-sum-exp computes the same value without overflow. The fused backward is simply p - y, avoiding the full softmax jacobian. PyTorch's nn.CrossEntropyLoss takes logits for exactly this reason - pass probabilities and you get a silently wrong double softmax.",
            },
            {
                "q": "In app/coach/content/mentor_code_ml.py the dl-autograd snippet calls y.backward() and reads x.grad. What graph did PyTorch record, and what happens on a second backward?",
                "a": "The graph is x -> x**2 -> sum -> *3, with a grad_fn on every non-leaf tensor. After backward, the saved intermediates are freed, so a second backward raises 'Trying to backward through the graph a second time' unless retain_graph=True - and x.grad would then contain the sum of both passes, because gradients accumulate. Zero the gradient first if you really need a second pass.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the target to 0 and predict the sign of every "
            "gradient before running again (d_out = y - t becomes positive). Then delete the "
            "(1 - h[j]) factor from d_hidden and watch the finite-difference line disagree."
        ),
        "common_errors": [
            "Missing the activation derivative in the hidden delta",
            "Using y - target instead of target - y (a sign flip that still 'learns' upward on the loss)",
            "Forgetting to zero the gradients between steps, so they accumulate",
            "Verifying gradients after the optimiser has already changed the weights",
            "Perturbing a weight for the finite difference and not restoring it",
        ],
        "modifications": [
            "Add L2 weight decay to the loss and derive its gradient contribution by hand.",
            "Turn the single example into a batch: accumulate dW over samples before one update.",
            "Add a second hidden layer and check every parameter against finite differences in a loop.",
            "Replace sigmoid with ReLU at the hidden layer and re-derive d_hidden.",
        ],
        "challenge": (
            "Implement a minimal reverse-mode autograd engine for scalars: a Value class with "
            "add, mul, tanh and backward, then re-implement this network on top of it and confirm "
            "the gradients match the hand-derived ones."
        ),
        "interview": [
            {"q": "Walk me through backprop for a two-layer network.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does training use more memory than inference?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a wrong gradient?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-optimizer": {
        "depth": "full",
        "intro": (
            "In one sentence: an optimiser turns gradients into parameter updates - SGD follows "
            "the gradient, momentum smooths it with a velocity, and Adam normalises it with running "
            "estimates of the first and second moments so that every coordinate takes a step of "
            "roughly the learning rate. This lesson shows why that matters on badly scaled losses, "
            "with runnable code, a debugging case and the follow-ups."
        ),
        "what": (
            "An optimiser is a stateful update rule p <- p + delta(p, g). Plain SGD uses "
            "delta = -lr * g. Momentum keeps v <- beta*v - lr*g and applies v, an exponential "
            "moving average of gradients that accelerates consistent directions and damps "
            "oscillation. Adam keeps m (first moment) and s (second moment of the gradient), "
            "bias-corrects both, and steps by lr * m_hat / (sqrt(s_hat) + eps) - a per-coordinate "
            "step whose size is roughly lr regardless of gradient magnitude."
        ),
        "why": (
            "The gradient gives a direction, not a step size. When parameters have wildly "
            "different curvature or gradient scales - embeddings versus biases, rare versus common "
            "features - one global learning rate is a compromise that is wrong for most "
            "coordinates. Momentum and Adam change the effective step per coordinate, which is why "
            "they dominate deep-learning practice. The learning rate remains the most important "
            "hyperparameter; the optimiser changes how sensitive training is to it."
        ),
        "where": [
            "Every neural-network training loop",
            "Fine-tuning LLMs (AdamW is the default)",
            "Computer vision (SGD + momentum + schedule is still strong)",
            "Classical models: logistic regression, matrix factorisation, embeddings",
            "Reinforcement learning, GANs and other noisy-objective settings where adaptive steps help",
        ],
        "how": [
            "The backward pass produces g_t for the current mini-batch; the optimiser never sees the loss.",
            "SGD: p <- p - lr * g. Simple, but the step shrinks as the gradient shrinks and explodes when it grows.",
            "Momentum: v <- beta*v - lr*g; p <- p + v. Consistent directions accumulate, zig-zags cancel.",
            "Adam first moment: m <- beta1*m + (1-beta1)*g - the smoothed direction.",
            "Adam second moment: s <- beta2*s + (1-beta2)*g^2 - the smoothed squared magnitude.",
            "Bias correction: m_hat = m/(1-beta1^t), s_hat = s/(1-beta2^t), because both start at zero and are biased low early.",
            "Update: p <- p - lr * m_hat/(sqrt(s_hat) + eps). Dividing by sqrt(s_hat) removes the gradient scale.",
            "AdamW decouples weight decay: p <- p - lr*(...) - lr*wd*p, instead of adding wd*p to g where it would be rescaled by the adaptive denominator.",
            "A scheduler (warmup, cosine, step decay) changes lr over time and usually matters as much as the optimiser choice.",
        ],
        "tradeoffs": [
            "SGD + momentum: one extra buffer, often better final generalisation on vision tasks, but very sensitive to lr and curvature.",
            "Adam: fast early progress, robust to gradient scale, but two extra buffers per parameter and near a minimum its step stays around lr instead of shrinking - it needs decay.",
            "The generalisation difference between Adam and tuned SGD is task-dependent and contested; claim less, measure on your validation set.",
            "Momentum's effective learning rate near equilibrium is lr/(1-beta): lr=0.1 with beta=0.9 behaves like 1.0, hence overshoot.",
            "Adaptive scaling can amplify noise in coordinates with tiny gradients - eps and gradient clipping exist for that.",
            "Larger batches give less noisy gradients and allow larger lr (linear scaling rule), up to a point where stability breaks.",
        ],
        "architecture": [
            "training loop: forward -> loss -> backward -> gradients",
            "optimiser: per-parameter state (velocity, m, s, step count) plus the update rule",
            "parameter groups: different lr or weight decay for weights, biases and norm parameters",
            "scheduler: adjusts the learning rate over time",
            "checkpoint: the optimiser state dict must be saved with the model to resume exactly",
        ],
        "worked_example": (
            "f(a, b) = (a-2)^2 + 100(b-2)^2: the same optimum but 100x the curvature in b. With SGD "
            "and lr=0.004 (tuned for b), b reaches 2.00 while a crawls to 3.60 - the a update factor "
            "is only 0.008 per step. With lr=0.01 (tuned for a), a reaches 2.14 but b's update is "
            "b <- -b + 4, which oscillates 10 -> -6 -> 10 forever, so after 200 even steps it is "
            "back at 10.00. One learning rate cannot serve both curvatures. Adam with lr=0.1 ends "
            "at a=2.01, b=2.01: dividing by the gradient RMS makes both coordinates take steps of "
            "about lr. The catch is visible in those decimals - the step does not shrink near the "
            "optimum, so Adam jitters within roughly lr unless the schedule decays it."
        ),
        "skeleton": """def grad(a, b):
    return 2 * (a - 2), 200 * (b - 2)      # f(a, b) = (a - 2)^2 + 100 * (b - 2)^2


def sgd(steps, lr):
    # TODO: update both coordinates with the raw gradient
    ...


def adam(steps, lr):
    # TODO: first and second moments, bias correction, normalised step
    ...


# TODO: print the final (a, b) for lr=0.004 and lr=0.01 with SGD, then Adam
""",
        "implementation": """def grad(a, b):
    return 2 * (a - 2), 200 * (b - 2)      # f(a, b) = (a - 2)^2 + 100 * (b - 2)^2


def sgd(steps, lr):
    a = b = 10.0
    for _ in range(steps):
        ga, gb = grad(a, b)
        a, b = a - lr * ga, b - lr * gb
    return a, b


def adam(steps, lr, beta1=0.9, beta2=0.999, eps=1e-8):
    a = b = 10.0
    ma = mb = sa = sb = 0.0
    for t in range(1, steps + 1):
        ga, gb = grad(a, b)
        ma = beta1 * ma + (1 - beta1) * ga
        mb = beta1 * mb + (1 - beta1) * gb
        sa = beta2 * sa + (1 - beta2) * ga * ga
        sb = beta2 * sb + (1 - beta2) * gb * gb
        a -= lr * (ma / (1 - beta1 ** t)) / ((sa / (1 - beta2 ** t)) ** 0.5 + eps)
        b -= lr * (mb / (1 - beta1 ** t)) / ((sb / (1 - beta2 ** t)) ** 0.5 + eps)
    return a, b


for lr in (0.004, 0.01):
    a, b = sgd(200, lr)
    print(f"SGD      lr={lr:<5} 200 steps -> a={a:.2f} b={b:.2f}")
a, b = adam(200, 0.1)
print(f"Adam     lr=0.1   200 steps -> a={a:.2f} b={b:.2f}")
print("optimum: a=2 b=2")""",
        "line_notes": [
            "The two coordinates share one lr but have curvatures 2 and 200 - the whole experiment lives in that mismatch.",
            "The b update factor is lr*200: at lr=0.01 it is 2, so b <- -b + 4 oscillates and never settles.",
            "The a update factor is lr*2: at lr=0.004 it is 0.008, so a needs hundreds of steps.",
            "ma and sa are per-parameter state - Adam's memory cost is why large models care about optimiser choice.",
            "Bias correction divides by (1 - beta^t): without it the first steps are far too small.",
            "eps sits beside sqrt(s_hat), not under the square root, so it only matters when the gradient is ~0.",
        ],
        "expected_output": """SGD      lr=0.004 200 steps -> a=3.60 b=2.00
SGD      lr=0.01  200 steps -> a=2.14 b=10.00
Adam     lr=0.1   200 steps -> a=2.01 b=2.01
optimum: a=2 b=2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The loss explodes to NaN right after switching from SGD to Adam at the same learning "
            "rate. Cause: Adam's step is about lr per coordinate regardless of gradient magnitude, "
            "while SGD's is lr*g - the same number is far too aggressive for Adam. Diagnose before "
            "changing anything: print the update norm ||delta p|| per parameter group, print the "
            "gradient norm, and check for the usual suspects - missing zero_grad (gradients "
            "accumulate across steps), bias correction with t starting at 0 (division by zero), eps "
            "subtracted instead of added, or weight decay applied to biases and norm scales. Fix "
            "with a 10-100x smaller Adam lr, a warmup schedule, and global gradient clipping; then "
            "confirm that the model can overfit a single batch before trusting any longer run."
        ),
        "followups": [
            {
                "q": "Why does Adam need bias correction, and when does it stop mattering?",
                "a": "m and s start at zero, so early estimates are biased toward zero - after one step m is only (1-beta1) of the gradient. Dividing by (1-beta^t) rescales them to an unbiased estimate. With beta1=0.9 the factor is ~0.68 after 10 steps and ~0.99 after 50, so it matters only at the start - but that is exactly where a too-small step wastes warmup.",
            },
            {
                "q": "Why does momentum overshoot, and what controls it?",
                "a": "The velocity accumulates past the minimum: near the optimum the effective step is lr/(1-beta) times the gradient, not lr. With beta=0.9 that is 10x. Controls: lower lr, lower beta, Nesterov momentum (looks ahead before computing the gradient), or a schedule that decays lr as the loss flattens.",
            },
            {
                "q": "SGD or Adam - how do you actually choose?",
                "a": "Start with AdamW for transformers, sparse gradients and anything you want working quickly; SGD + momentum for many convolutional vision setups where you can afford to tune lr and schedule. Then decide with validation metrics at equal tuning effort, not reputation. Always tune the learning rate first - the optimiser changes its sensitivity, not its importance.",
            },
            {
                "q": "Where does epsilon live, and does it matter?",
                "a": "In the denominator next to sqrt(s_hat): lr * m_hat / (sqrt(s_hat) + eps). It guards against division by zero when the gradient is consistently zero. With fp32 and eps=1e-8 it rarely matters; in fp16/bf16 mixed precision sqrt(s_hat) can underflow, so frameworks use a larger eps (1e-5 or more). Putting eps inside the sqrt changes the maths and is a common typo.",
            },
            {
                "q": "What does AdamW change compared with Adam plus L2?",
                "a": "In Adam plus L2 the decay term is added to the gradient and then divided by sqrt(s_hat), so coordinates with small gradients get decayed much more aggressively - the regularisation is entangled with the adaptivity. AdamW applies the decay directly to the parameters: p <- p - lr*wd*p. It is one line, and it usually improves generalisation and makes weight decay mean what you think.",
            },
        ],
        "spoken_answer": (
            "An optimiser decides how far to move along the gradient. SGD moves lr times the "
            "gradient, which on a badly scaled loss is either too slow on flat directions or "
            "oscillating on steep ones. Momentum averages gradients over time, so consistent "
            "directions accelerate - its effective learning rate is lr over one minus beta, which "
            "is also why it can overshoot. Adam tracks the first and second moments, bias-corrects "
            "them, and steps by roughly lr per coordinate after dividing by the gradient RMS; "
            "AdamW decouples weight decay from that scaling. The trade-offs are memory, "
            "generalisation and the fact that Adam's step does not shrink near the optimum, so it "
            "needs a decay schedule. In practice I tune the learning rate and schedule first, and I "
            "verify with one batch that the model can overfit before blaming the optimiser."
        ),
        "project_drill": [
            {
                "q": "The dl-optimizer snippet in app/coach/content/mentor_code_ml.py compares SGD and momentum on (x-2)^2 at lr=0.1. Why does momentum reach the optimum in fewer steps, and what is the risk?",
                "a": "The velocity accumulates consistent gradients, so its effective step is about lr/(1-beta) = 1.0 rather than 0.1 - faster, but that same accumulation overshoots and rings around the optimum. That is the exact trade-off Adam's second moment also has to manage, and the reason schedules decay lr near the end.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-pytorch-basics snippet calls opt.zero_grad() before every step. Why is that necessary in PyTorch but not in the hand-written loops above?",
                "a": "PyTorch accumulates gradients into .grad by design - it enables micro-batching and multiple losses - while the loops above overwrite local variables from the analytic expression. Forgetting zero_grad sums the previous step's gradient into the next update, which behaves like an unintended, growing momentum and eventually diverges.",
            },
            {
                "q": "The ml-logistic-step exercise in app/coach/content/coding.py is a single gradient step w - lr * (p - y) * x. What does a real optimiser add on top of that line?",
                "a": "Only state and scheduling: momentum or moment buffers, per-parameter scaling, weight decay, and a schedule for lr. The gradient itself is already complete in that expression. Separating the two is the point - an optimiser bug and a gradient bug look different and should be debugged differently.",
            },
            {
                "q": "app/coach/content/extended.py lists 'Adam always beats SGD' as a misconception for dl-optimizer. How would you settle it with one experiment?",
                "a": "Same model, data, budget and seeds; tune the learning rate for each optimiser on validation; compare the validation metric and wall-clock, not the training loss. Often Adam wins early and tuned SGD+momentum catches up or wins slightly at the end - which is why the honest answer is 'it depends, here is the measurement'.",
            },
            {
                "q": "In the dl-optimizer snippet in app/coach/content/mentor_code_ml.py, lr is hard-coded at 0.1. What changes if the curvature were 100x steeper?",
                "a": "The SGD iteration becomes x <- -19x + 40 and diverges; the momentum version explodes even faster. That is precisely the motivation for adaptive methods: Adam's normalised step is nearly unchanged by a 100x rescaling of the gradient. The trade-off is that Adam also ignores genuinely informative small gradients, which is why eps and clipping exist.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change beta1 to 0.0 in adam and explain why b no longer "
            "reaches 2.01 (the direction is no longer smoothed). Then restore it and set eps=1.0 to "
            "see when eps stops being negligible."
        ),
        "common_errors": [
            "Using the same learning rate for SGD and Adam",
            "Forgetting optimizer.zero_grad(), so gradients accumulate",
            "Applying weight decay to biases and normalisation parameters",
            "Bias correction with the step counter starting at 0",
            "Putting eps inside the square root",
        ],
        "modifications": [
            "Add Nesterov momentum and compare its trajectory with plain momentum.",
            "Implement AdamW (decoupled decay) and compare final distance on a logistic-regression loss.",
            "Add a cosine decay schedule and plot the final distance against 200 steps at constant lr.",
            "Break the bias correction on purpose and see how many steps it takes to recover.",
        ],
        "challenge": (
            "Implement a parameter-group setup: AdamW for weight matrices, plain Adam with no "
            "weight decay for biases and norm parameters, and a warmup-plus-cosine schedule. "
            "Demonstrate on this quadratic that each group follows its own lr."
        ),
        "interview": [
            {"q": "Explain Adam and why it usually replaces plain SGD.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you still pick SGD with momentum?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does momentum overshoot the minimum?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-cnn": {
        "depth": "full",
        "intro": (
            "In one sentence: a convolution slides one small learned kernel over the input, reusing "
            "the same weights at every position - which encodes locality and translation "
            "equivariance with a tiny fraction of the parameters of a dense layer. This lesson "
            "covers the shape arithmetic, receptive fields, working code, the backprop intuition "
            "and the follow-ups."
        ),
        "what": (
            "A convolutional layer applies K learned kernels of size k x k across all positions of "
            "the input. Each output channel is the sum over input channels of the local dot product "
            "plus a bias. Two properties do the work: local connectivity (each output depends on a "
            "k x k neighbourhood) and weight sharing (the same kernel is used everywhere). Stride "
            "and padding control the output size; stacking layers grows the receptive field."
        ),
        "why": (
            "Images have local structure: nearby pixels correlate, and a feature that matters (an "
            "edge, a texture) can appear anywhere. A dense layer ignores adjacency, must relearn "
            "each feature at each position, and its parameter count explodes with resolution. A "
            "convolution bakes both priors in, which gives better sample efficiency and far fewer "
            "parameters - the same 3x3 edge detector works in every corner of the image."
        ),
        "where": [
            "Image classification, detection and segmentation",
            "Medical imaging: small datasets, strong spatial priors",
            "1D convolutions over audio, text and time series",
            "Depthwise-separable convs in mobile and edge models",
            "Feature extractors inside vision transformers and diffusion models",
        ],
        "how": [
            "Place the kernel at one position, multiply element-wise and sum -> one output value.",
            "Slide across the input: the output is the feature map for that kernel.",
            "Multiple kernels -> multiple output channels; each kernel detects a different pattern.",
            "Channels: output channel c = sum over input channels of conv(input_channel, kernel[c, :]) + bias[c].",
            "Output size: (n + 2*padding - k) // stride + 1 in each spatial dimension.",
            "Stacking: two 3x3 convs see 5x5, three see 7x7 - the receptive field grows by (k-1) per layer at stride 1.",
            "Downsample with stride > 1 or pooling to trade resolution for channels and compute.",
            "Backward: grad_kernel = correlation(input, grad_output); grad_input = conv(grad_output, flipped kernel) - a conv is differentiable in both directions.",
        ],
        "tradeoffs": [
            "Small kernels stacked vs one large: the same receptive field with fewer parameters and more non-linearities, but more layers and more activation memory.",
            "Stride vs pooling: stride is learnable and cheap; max pooling is parameter-free and gives some invariance, at the cost of spatial detail.",
            "Depthwise-separable convolutions cut multiply-adds by roughly k^2, but mix channels only in the 1x1 pointwise step.",
            "Padding keeps the spatial size but leaks border statistics; 'valid' shrinks and loses edge context differently.",
            "Translation equivariance is a prior, not a guarantee of invariance: classification heads need pooling or global averaging to ignore position.",
            "Channels-first (NCHW) vs channels-last (NHWC) changes speed and memory layout on different hardware; the maths is identical.",
        ],
        "architecture": [
            "input (N, C, H, W)",
            "conv block: Conv2d -> BatchNorm -> ReLU",
            "downsample: stride 2 or max pool, doubling channels as resolution halves",
            "repeat blocks; each output pixel integrates a larger receptive field",
            "global average pool -> linear classifier (or a fully convolutional head for segmentation)",
            "loss -> backward: gradients flow into kernels and inputs alike",
        ],
        "worked_example": (
            "A 6x6 binary image through two 3x3 kernels (vertical and horizontal edge detectors) "
            "gives two 4x4 feature maps - valid convolution, so 6-3+1 = 4. The dense layer that "
            "would produce the same 16 values from 36 inputs needs 36*16+16 = 592 weights; the two "
            "conv kernels need 2*(9+1) = 20 - a 29x reduction - because the same 20 weights are "
            "reused at all 16 positions. Stacking keeps the growth honest: receptive fields of "
            "3, 5 and 7 for one, two and three 3x3 convs. Stride 2 halves the map to 2, padding 1 "
            "preserves it at 6, and a 2x2 max pool halves it again, keeping only the strongest "
            "activation of each window."
        ),
        "skeleton": """import numpy as np

image = np.array([
    [0, 0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0, 0],
    [1, 1, 0, 0, 0, 1],
    [0, 0, 0, 1, 1, 0],
    [0, 0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0, 0],
])
kernel = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]])   # vertical edge detector


def conv2d(img, k):
    # TODO: slide k over img and store the sums
    ...


# TODO: print the feature map,
# compare parameter counts with a dense layer,
# and try stride 2 and padding 1
""",
        "implementation": """import numpy as np

image = np.array([
    [0, 0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0, 0],
    [1, 1, 0, 0, 0, 1],
    [0, 0, 0, 1, 1, 0],
    [0, 0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0, 0],
])

vertical = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]])     # detects vertical edges
horizontal = vertical.T                                      # detects horizontal edges


def conv2d(img, kernel):
    kh, kw = kernel.shape
    out = np.zeros((img.shape[0] - kh + 1, img.shape[1] - kw + 1))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            out[i, j] = (img[i:i + kh, j:j + kw] * kernel).sum()
    return out


feature_maps = np.stack([conv2d(image, k) for k in (vertical, horizontal)])
print("input:", image.shape, "-> feature maps:", feature_maps.shape)
print("max activation:", [int(m.max()) for m in feature_maps])

dense_params = image.size * feature_maps[0].size + feature_maps[0].size
conv_params = sum(k.size + 1 for k in (vertical, horizontal))
print("dense params:", dense_params, "conv params:", conv_params, "ratio:", dense_params // conv_params)


def out_size(n, k, stride=1, pad=0):
    return (n + 2 * pad - k) // stride + 1


print("6x6, k3 s1 p0:", out_size(6, 3), "s2:", out_size(6, 3, 2), "p1:", out_size(6, 3, 1, 1))


def receptive_field(convs, k=3):
    size = 1
    for _ in range(convs):
        size += k - 1
    return size


print("receptive field 1/2/3 convs:", receptive_field(1), receptive_field(2), receptive_field(3))

relu = np.maximum(0, feature_maps)
pooled = relu.reshape(2, 2, 2, 2, 2).max(axis=(2, 4))
print("after ReLU non-zeros:", int((relu > 0).sum()), "of", relu.size)
print("after 2x2 max pool:", pooled.shape, pooled.round(1).tolist())""",
        "line_notes": [
            "The kernel is shared across all 16 positions - that sharing, not the sliding loop, is the convolution.",
            "feature_maps has shape (2, 4, 4): two kernels, each a 4x4 map; every map value came from a 3x3 window.",
            "The dense comparison is the fair one: same output values, 592 weights versus 20.",
            "out_size is the formula to memorise: (n + 2p - k)//s + 1; every shape error in a CNN is this line.",
            "Receptive field grows by k-1 per layer only for stride 1; strides multiply it, dilations expand it.",
            "The reshape-based pooling assumes both spatial sizes are divisible by 2 - drop a row and the reshape fails or silently misgroups.",
        ],
        "expected_output": """input: (6, 6) -> feature maps: (2, 4, 4)
max activation: [2, 2]
dense params: 592 conv params: 20 ratio: 29
6x6, k3 s1 p0: 4 s2: 2 p1: 6
receptive field 1/2/3 convs: 3 5 7
after ReLU non-zeros: 13 of 32
after 2x2 max pool: (2, 2, 2) [[[1.0, 2.0], [0.0, 2.0]], [[2.0, 2.0], [1.0, 2.0]]]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "RuntimeError: mat1 and mat2 shapes cannot be multiplied (128x32x13x13 and "
            "128x169). The classifier expects 169 features but the conv stack produced 32 "
            "channels of 13x13. Diagnose by printing shapes layer by layer before touching "
            "anything: the flatten step forgot that PyTorch is channels-first, 32*13*13 = 5408, "
            "not 169. Fix with nn.Flatten() (which flattens everything after the batch) or, better, "
            "a global average pool so the classifier is resolution-independent. While you are "
            "there, check for the neighbours of this bug: two downsampling steps in a row (stride-2 "
            "conv followed by max pool halves twice), padding that silently shrinks the map, and "
            "unnormalised inputs that make the first layer's gradients useless."
        ),
        "followups": [
            {
                "q": "Why does a convolution have fewer parameters than a dense layer - and is it always cheaper in compute?",
                "a": "Parameters: k*k*C_in*C_out + C_out versus H*W*C_in times H'*W'*C_out - weight sharing removes the position factor. Compute is a different question: the kernel runs at every position, so FLOPs are H'*W'*k*k*C_in*C_out, which can exceed a dense layer at low resolution. Convolutions win on parameters and sample efficiency, not necessarily on raw FLOPs.",
            },
            {
                "q": "What is the receptive field and why does it matter?",
                "a": "The region of the input that influences one output value. It grows by k-1 per stride-1 layer, multiplies with stride, and expands with dilation. If the receptive field is smaller than the object you need to classify or segment, no amount of training can give that unit the context - architecture fixes it, not more epochs.",
            },
            {
                "q": "Why do deep-learning frameworks implement cross-correlation and call it convolution?",
                "a": "Because kernels are learned: flipping or not flipping is just a reparameterisation, so frameworks skip the flip for speed. It matters only when you mix in a mathematical convolution (signal processing) or when you implement the backward pass, where the flip reappears in the gradient formula.",
            },
            {
                "q": "What does a 1x1 convolution do?",
                "a": "It mixes channels at each position: out_c = sum over c_in of W[c, c_in] * x[c_in] for every pixel. It is a per-position linear layer used for bottlenecks, projection between channel counts and adding non-linearity cheaply - the second half of a depthwise-separable block.",
            },
            {
                "q": "How do you reduce overfitting in a CNN trained on 10k images?",
                "a": "First augmentation (flips, crops, colour jitter) because it adds data, then transfer learning from a pretrained backbone, then capacity control (smaller width, dropout, weight decay) and early stopping on a validation split. Measure each change on the same split - and remember that a low train loss with high validation loss is the signature that you need regularisation, not more epochs.",
            },
        ],
        "spoken_answer": (
            "A convolution is a small learned kernel applied at every position, so it encodes "
            "locality and translation equivariance while sharing weights - 20 parameters can do "
            "the job of 592 in my demo. The shape arithmetic is (n + 2p - k)/s + 1, and stacking "
            "layers grows the receptive field by k-1 each time, which is how a CNN sees larger "
            "objects. Downsampling trades resolution for channel depth. The trade-offs are kernel "
            "size versus depth, stride versus pooling, and the fact that equivariance is not "
            "invariance - you still need pooling or a global head for classification. Backprop "
            "through a conv is itself a conv: kernel gradients are the correlation of input and "
            "output gradient, and input gradients use the flipped kernel. The bugs I see most are "
            "shape mismatches at the flatten step and forgetting to normalise the inputs."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-cnn snippet implements conv2d with a vertical edge kernel. Why is the output 4x4 from a 6x6 input?",
                "a": "Valid convolution with no padding: a 3x3 kernel can only start at positions where the whole window fits, so there are 6-3+1 = 4 positions per axis. Adding padding=1 would keep it at 6 - the choice is exactly the out_size formula in this lesson's code.",
            },
            {
                "q": "The dl-max-pool exercise in app/coach/content/coding.py asks for max pooling. What does max pooling do to gradients compared with average pooling?",
                "a": "Max pooling routes the gradient only to the argmax of each window and zero to the rest - a sparse, winner-take-all gradient that can be unstable when several values are close. Average pooling spreads it evenly. That is one reason modern architectures often use strided convolutions instead.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-pooling snippet reshapes the map into (h, size, w, size) to pool. What assumption does that reshape hide?",
                "a": "That both spatial dimensions are divisible by the pool size. An odd 5x5 map with a 2x2 pool cannot reshape to (2, 2, 2, 2) - the leftover row and column are dropped or the reshape fails. Production code uses slicing or nn.MaxPool2d, which handle the remainder explicitly.",
            },
            {
                "q": "app/coach/content/extended.py lists 'CNNs cannot learn global context' as a misconception for dl-cnn. How does a CNN get global context?",
                "a": "Through depth (the receptive field eventually covers the input), global average pooling before the classifier, dilated convolutions that widen the receptive field cheaply, and hybrid designs that add attention or transformer blocks. The correct statement is that the prior is local, not that the capability is absent.",
            },
            {
                "q": "The dl-batchnorm snippet in app/coach/content/mentor_code_ml.py normalises each feature with the batch's statistics. Why does that require train/eval mode distinctions?",
                "a": "At training time the batch statistics are available and used; at inference a single example must get the same answer regardless of what else is in the batch, so the module uses running averages collected during training. Forgetting model.eval() makes predictions depend on the rest of the batch - a classic silent bug. The dl-batch-norm-inference exercise in app/coach/content/coding.py drills exactly that.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then swap the vertical and horizontal kernels and explain why "
            "the pooled activations change. Then add padding=1 to the conv loop and check the map is "
            "6x6 again."
        ),
        "common_errors": [
            "Wrong tensor layout when flattening (NCHW vs NHWC)",
            "Forgetting that conv shrinks the spatial size without padding",
            "Doubling the downsampling (stride-2 conv plus max pool)",
            "Unnormalised inputs making the first layer's gradients useless",
            "Confusing equivariance with invariance",
        ],
        "modifications": [
            "Implement padding='same' and confirm the output shape matches the input.",
            "Add a second conv layer and measure how the pooled feature map changes.",
            "Replace max pooling with average pooling and compare the printed maps.",
            "Compute the FLOPs of the conv layer and compare with the dense equivalent.",
        ],
        "challenge": (
            "Implement the backward pass of conv2d: given grad_output, return grad_kernel and "
            "grad_input, then verify both with finite differences against the forward loop."
        ),
        "interview": [
            {"q": "Why do CNNs use weight sharing, and what does it buy you?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you compute the output shape of a conv layer?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the receptive field and when is it too small?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-attention": {
        "depth": "full",
        "intro": (
            "In one sentence: attention is a content-based weighted average - each token forms a "
            "query, compares it with every key, softmaxes the similarities into weights, and mixes "
            "the values with those weights. This lesson covers QKV, the sqrt(d) scaling, masking, "
            "the quadratic cost, working code and the follow-ups."
        ),
        "what": (
            "Scaled dot-product attention maps n tokens of dimension d to n outputs: "
            "Attention(Q, K, V) = softmax(QK^T / sqrt(d_k)) V. Q, K and V are learned linear "
            "projections of the same (self-attention) or different (cross-attention) inputs. The "
            "scores matrix is n x n; each row is a distribution over the keys; the output is a "
            "convex combination of value vectors. Multi-head attention splits d into h subspaces, "
            "runs the operation in parallel and concatenates the results through an output "
            "projection."
        ),
        "why": (
            "A convolution has a fixed neighbourhood and an RNN has a fixed order; attention lets "
            "any position read any other position in one step, with the routing decided by content. "
            "That gives a constant path length between distant tokens, full parallelism over the "
            "sequence, and a differentiable selection mechanism. It is the core operation of the "
            "transformer and the reason long-context cost is the central engineering problem in "
            "modern deep learning."
        ),
        "where": [
            "Transformer language models (self-attention with a causal mask)",
            "BERT-style encoders and retrieval models (bidirectional attention)",
            "Vision transformers and multimodal models (attention over patches and tokens)",
            "Speech, time-series and graph transformers",
            "Rerankers and memory addressing outside transformers",
        ],
        "how": [
            "Project each token: Q = X Wq, K = X Wk, V = X Wv.",
            "Score every query against every key: S = Q K^T.",
            "Scale by 1/sqrt(d_k) so the logits' variance does not grow with dimension.",
            "Mask: set disallowed positions (future tokens, padding) to -inf before the softmax.",
            "Softmax each row -> weights that are non-negative and sum to 1.",
            "Output = weights V: each output is a weighted average of all value vectors.",
            "Multi-head: split into h heads of size d/h, do this in parallel, concatenate, project with Wo.",
            "Cost: O(n^2 d) time and O(n^2) score memory per head; the output path is O(n d^2).",
        ],
        "tradeoffs": [
            "Quadratic sequence cost: doubling n quadruples compute and score memory - the reason for long-context research.",
            "No locality prior: every position can attend everywhere, so position must be injected explicitly.",
            "One head averages different relations into one distribution; multiple heads split the subspaces at the same total width.",
            "Softmax saturates when logits are large: without scaling, gradients through it vanish.",
            "Masked (causal) vs unmasked changes what is representable: generation needs causality, encoding wants both directions.",
            "Exact fast kernels (flash attention) save memory by tiling and recomputation; approximate sparse or linear attention trades accuracy for scale.",
        ],
        "architecture": [
            "input tokens (n x d)",
            "linear projections: Q = X Wq, K = X Wk, V = X Wv",
            "scores = Q K^T / sqrt(d_k) -> mask -> softmax",
            "per-head output = weights V; concatenate heads -> output projection Wo",
            "residual add + layer norm -> feed-forward block",
        ],
        "worked_example": (
            "Three tokens with d=2. The scores QK^T/sqrt(2) print as a 3x3 matrix whose rows sum to 1 "
            "after the softmax - the first row is [0.456, 0.225, 0.32], so token 1 puts most weight "
            "on itself. Token 3's query [1, 1] scores 0.707 against every key, which softmaxes to "
            "uniform [0.333, 0.333, 0.333]: when every key looks the same, attention degrades to a "
            "mean. The output is the weighted average of the value rows. With a causal mask, row 1 "
            "sees only itself (weight exactly 1.0), row 2 splits [0.33, 0.67, 0], and row 3 is "
            "unchanged - the mask does not just hide weights, it renormalises the rest. The last "
            "line makes the cost concrete: 128 tokens is 16,384 score entries, 512 tokens is "
            "262,144 - four times the length, sixteen times the work."
        ),
        "skeleton": """import numpy as np


def softmax(x):
    ...


def attention(Q, K, V, mask=None):
    # TODO: scores, scale by sqrt(d), mask, softmax, weighted sum
    ...


Q = np.array([[1.0, 0.0], [0.0, 1.0]])
K = np.array([[1.0, 0.0], [0.0, 1.0]])
V = np.array([[1.0, 2.0], [3.0, 4.0]])
# TODO: print the weights and check that every row sums to 1
""",
        "implementation": """import numpy as np


def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


Q = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])      # 3 tokens, d = 2
K = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]])
V = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])

scores = Q @ K.T / np.sqrt(Q.shape[1])
weights = softmax(scores)
out = weights @ V
print("scores:")
print(scores.round(3))
print("row sums:", weights.sum(axis=1).round(3))
print("weights:")
print(weights.round(3))
print("output:")
print(out.round(3))

causal_mask = np.triu(np.ones((3, 3)), k=1).astype(bool)
masked = scores.copy()
masked[causal_mask] = -np.inf
causal = softmax(masked)
print("causal weights:")
print(causal.round(3))
print("causal output:")
print((causal @ V).round(3))

print("score entries, 128 tokens:", 128 * 128, "vs 512 tokens:", 512 * 512)""",
        "line_notes": [
            "Q @ K.T is the n x n all-pairs similarity; the transpose is what makes each row a query over all keys.",
            "Dividing by sqrt(d) keeps the logits' scale independent of the embedding width.",
            "softmax normalises each row, so each output is a convex combination of value rows.",
            "The causal mask is upper-triangular with a zero diagonal: position i may attend to j <= i.",
            "Setting masked logits to -inf before the softmax gives exactly zero weight afterwards; row sums stay 1.",
            "The final print is the complexity argument in one line: entries grow with n squared.",
        ],
        "expected_output": """scores:
[[0.707 0.    0.354]
 [0.    0.707 0.354]
 [0.707 0.707 0.707]]
row sums: [1. 1. 1.]
weights:
[[0.456 0.225 0.32 ]
 [0.225 0.456 0.32 ]
 [0.333 0.333 0.333]]
output:
[[2.729 3.729]
 [3.191 4.191]
 [3.    4.   ]]
causal weights:
[[1.    0.    0.   ]
 [0.33  0.67  0.   ]
 [0.333 0.333 0.333]]
causal output:
[[1.   2.  ]
 [2.34 3.34]
 [3.   4.  ]]
score entries, 128 tokens: 16384 vs 512 tokens: 262144""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Every attention row is uniform [0.333, 0.333, 0.333] and the model will not learn. "
            "Diagnose by printing the scores before the softmax: they are all zero because the "
            "code computes Q @ K without the transpose - the shapes happen to broadcast when "
            "n == d, so nothing crashes. The related failure modes to check in order: softmax over "
            "axis 0 instead of axis -1 (normalising across queries instead of keys); the mask "
            "applied after the softmax (weights no longer sum to 1 and masked positions leak); a "
            "padding mask that leaves one row fully -inf, producing NaN after the softmax; and "
            "dropout left on during evaluation. Fix the transpose, assert the score shape is "
            "(n, n), assert each row sums to 1 and masked entries are exactly 0, and only then "
            "look at the loss."
        ),
        "followups": [
            {
                "q": "Why divide by sqrt(d_k) and not by d_k?",
                "a": "Each score is a dot product of d independent entries; if they have unit variance the score has variance d, so standard deviation sqrt(d). Dividing by sqrt(d) standardises it back to unit scale. Dividing by d would shrink the logits toward zero as d grows, making the softmax nearly uniform and removing its ability to select.",
            },
            {
                "q": "Why apply the mask before the softmax?",
                "a": "Because -inf becomes exactly 0 after the softmax and the remaining weights automatically renormalise to sum to 1. Masking after the softmax leaves the row unnormalised and requires an extra renormalisation step - and if you forget it, the model silently attends less than fully.",
            },
            {
                "q": "Why multiple heads instead of one head of the same total dimension?",
                "a": "Each head has its own projections, so different heads can specialise: one tracks syntax, another coreference, another position. A single head must average those relations into one distribution. Splitting d into h subspaces keeps the total parameter count and FLOPs roughly the same, then the output projection mixes the heads back together.",
            },
            {
                "q": "What is the actual complexity, and where does memory go?",
                "a": "Time O(n^2 d) for scores plus weights-V, memory O(h n^2) for the score matrices per layer (or O(h n d) for the output). Long sequences are memory-bound before they are compute-bound, which is why flash attention tiles the computation, never materialises the n x n matrix, and recomputes it in the backward pass.",
            },
            {
                "q": "Can you trust attention weights as explanations?",
                "a": "No. A weight is one factor among many: value vectors, other heads, later layers and the residual stream all determine the output, and a high weight can be effectively ignored downstream. Attention maps are useful for debugging, but causal claims need ablation (remove the token, measure the change) or gradient-based attribution.",
            },
        ],
        "spoken_answer": (
            "Attention is a soft, content-based lookup. Each token projects to a query, a key and "
            "a value; scores are query-key dot products scaled by root d, optionally masked, then "
            "softmaxed per row. The output is the weighted average of the values - a convex "
            "combination, so the routing is differentiable. Multi-head splits the width into "
            "subspaces so different heads can track different relations at the same cost. The main "
            "trade-off is quadratic cost in sequence length, for time and especially memory, which "
            "is why flash attention and sparse variants exist. The scaling matters because the dot "
            "product's variance grows with d and saturates the softmax; the mask must come before "
            "the softmax so masked weights are exactly zero and rows still sum to one. I would "
            "debug it by printing scores, checking the axis of the softmax, and asserting row sums "
            "before ever looking at the loss."
        ),
        "project_drill": [
            {
                "q": "The dl-attention-weights exercise in app/coach/content/coding.py subtracts the maximum logit before exponentiating. Softmax is shift-invariant, so why bother?",
                "a": "Because exp overflows for large logits: exp(1000) is inf in float64. Subtracting the max is mathematically neutral and numerically essential, which is why every serious implementation does it. The same reason motivates fused log-sum-exp cross-entropy in the dl-cross-entropy exercise.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-attention snippet uses `Wq, Wk, Wv = rng.normal(size=(3, 8, 8))`. What does the leading 3 represent?",
                "a": "The three projection matrices stacked into one array - index 0 is Wq, 1 is Wk, 2 is Wv - each 8x8 mapping an 8-dimensional token to an 8-dimensional query, key or value. Production code keeps them as separate nn.Linear layers so each gets its own parameters and gradients.",
            },
            {
                "q": "The dl-transformer snippet in app/coach/content/mentor_code_ml.py computes softmax(Q @ K.T / sqrt(d)) @ V inside the block. Where is the multi-head split?",
                "a": "It is absent: this is single-head attention for teaching. Multi-head would reshape the last dimension into (heads, d/heads), run the same formula batched over heads, concatenate and project with Wo. The formula is identical - that is the point of writing it out once.",
            },
            {
                "q": "app/coach/content/extended.py lists 'Attention is just a lookup table' as a misconception for dl-attention. Why is that unfair?",
                "a": "A lookup table has fixed keys and hard selection; attention's keys and queries are learned, the selection is soft and differentiable, and every output mixes all values with data-dependent weights. It is closer to a differentiable dictionary where both the dictionary and the query are learned end to end.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py also has dl-positional-encoding. Why does attention need position injected at all?",
                "a": "Because attention is permutation-equivariant: shuffle the tokens and the outputs shuffle identically. Nothing in QK^T knows that token 2 comes after token 1. Positional encodings (sinusoidal, learned, rotary) break that symmetry so order-sensitive tasks become representable - and the causal mask alone only hides the future, it does not encode distance.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the scaling to /d instead of /sqrt(d) and see how "
            "the weights flatten toward uniform. Then remove the mask and compare the first row of "
            "the causal weights with the unmasked weights."
        ),
        "common_errors": [
            "Forgetting the transpose: Q @ K instead of Q @ K.T",
            "Softmaxing over the wrong axis",
            "Applying the mask after the softmax",
            "A fully masked row producing NaN",
            "Leaving dropout active at evaluation time",
        ],
        "modifications": [
            "Implement multi-head attention from the single-head code by reshaping to (heads, n, d/heads).",
            "Add a padding mask alongside the causal mask and verify rows still sum to 1.",
            "Compare -inf masking with -1e9 masking: when does the difference show?",
            "Time the score computation for n=64, 256, 1024 and fit the growth.",
        ],
        "challenge": (
            "Write an attention layer with a causal mask, multiple heads and an output projection, "
            "then verify with finite differences that gradients flow to Wq, Wk, Wv and Wo."
        ),
        "interview": [
            {"q": "Explain Q, K, V and why attention needs all three.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why scale by sqrt(d), and what happens if you do not?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is attention quadratic and what do you do about it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-transformer": {
        "depth": "full",
        "intro": (
            "In one sentence: a transformer is a stack of identical blocks - multi-head "
            "self-attention plus a position-wise feed-forward network, each wrapped in a residual "
            "connection and a normalisation - that turns a sequence of token vectors into a "
            "sequence of contextual vectors. This lesson covers the block, pre- vs post-norm, the "
            "three architecture families, working code and the follow-ups."
        ),
        "what": (
            "A transformer block maps n tokens of width d to n tokens of width d: "
            "x = x + MHA(LN(x)); x = x + FFN(LN(x)) in the pre-norm form. Multi-head attention moves "
            "information between positions; the FFN transforms each position independently; the "
            "residual connections preserve an identity path; LayerNorm keeps activations well "
            "scaled. Stacking N blocks gives the model its depth. Encoder-only (bidirectional), "
            "decoder-only (causal) and encoder-decoder (cross-attention) variants differ in masks and "
            "where attention reads from."
        ),
        "why": (
            "The block is parallel over the sequence (unlike an RNN), has a short path between any "
            "two positions (unlike a deep CNN), and scales predictably with parameters and data. "
            "That combination is why one architecture family now covers language, vision, audio and "
            "multimodal work. Understanding the block explains the failures too: a missing mask "
            "leaks the future, a missing residual stops depth from training, and a norm on the wrong "
            "axis silently degrades everything."
        ),
        "where": [
            "Large language models (decoder-only, causal mask)",
            "BERT-style encoders for classification, retrieval and tagging",
            "Encoder-decoder models for translation and speech recognition",
            "Vision transformers over image patches",
            "Multimodal models that attend across text and image tokens",
        ],
        "how": [
            "Embed tokens (vocabulary x d) and add or rotate in positional information.",
            "Per block, pre-norm form: x = x + MultiHeadAttention(LayerNorm(x)).",
            "Then x = x + FFN(LayerNorm(x)), with FFN = Linear(d, 4d) -> GELU -> Linear(4d, d).",
            "The attention sub-layer is the only place tokens mix; everything else is position-wise.",
            "Residual adds keep the signal and gradient path O(1) through depth.",
            "Decoder-only adds a causal mask in attention; encoder-decoder adds a cross-attention sub-layer reading the encoder output.",
            "After N blocks: final LayerNorm, then a linear head to vocabulary (often weight-tied with the embedding).",
            "Parameter count per block is about 12d^2: 4d^2 in attention projections and 8d^2 in the 4x FFN.",
        ],
        "tradeoffs": [
            "Pre-norm: stable at depth without fragile warmup, standard in LLMs; post-norm can be slightly stronger at small scale but needs warmup and care.",
            "Width vs depth: width raises per-token capacity and parallel efficiency; depth raises compositional power and serial cost.",
            "Attention is quadratic in n; the FFN is linear in n but holds most of the parameters - long context costs memory, big models cost FLOPs.",
            "KV caching makes generation fast but costs O(n) memory per layer; grouped-query attention reduces the cache at a small quality risk.",
            "Encoder-only is bidirectional but cannot generate; decoder-only can do both via prompting but needs masking; encoder-decoder is natural for translation.",
            "More context is not free: quality degrades on the 'lost in the middle' pattern, and memory grows quadratically without specialised kernels.",
        ],
        "architecture": [
            "tokens -> token embedding + positional encoding",
            "block: LayerNorm -> multi-head attention -> residual add",
            "block: LayerNorm -> feed-forward (d -> 4d -> d) -> residual add",
            "repeat N blocks (the residual stream is shared across blocks)",
            "final LayerNorm -> linear head (often tied to the embedding)",
            "variants: causal mask (decoder-only), cross-attention (encoder-decoder), no mask (encoder-only)",
        ],
        "worked_example": (
            "A two-dimensional pre-norm block on three tokens. layer_norm turns the first token "
            "[1, 0] into [1, -1] with mean 0 and variance 1 - that is all LayerNorm does, per token "
            "across features. The block output keeps the shape (3, 2) and the residual stream's norm "
            "grows for two tokens ([1, 0.707, 2] before, [2.355, 0.707, 2.817] after): each sub-layer "
            "adds to the stream rather than replacing it. The middle token's norm happens to stay "
            "0.707 - a coincidence of this input, not a rule. The decisive line is "
            "permutation-equivariant: True - shuffle the tokens and the output shuffles identically, "
            "which is exactly why positional encoding must be injected, and why a transformer "
            "without it is a bag-of-tokens model. Nine attention entries for three tokens is the "
            "quadratic term in miniature."
        ),
        "skeleton": """import numpy as np


def softmax(x):
    ...


def layer_norm(x):
    ...


def self_attention(x):
    ...


def block(x):
    # TODO: pre-norm attention + residual, then pre-norm FFN + residual
    ...


x = np.array([[1.0, 0.0], [0.5, 0.5], [0.0, 2.0]])
# TODO: print the block output and check permutation equivariance
""",
        "implementation": """import numpy as np


def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def layer_norm(x, eps=1e-5):
    mean = x.mean(axis=-1, keepdims=True)
    var = x.var(axis=-1, keepdims=True)
    return (x - mean) / np.sqrt(var + eps)


def self_attention(x):
    d = x.shape[-1]
    scores = x @ x.T / np.sqrt(d)
    return softmax(scores) @ x


FFN = np.array([[1.0, 0.5], [0.5, -1.0]])


def block(x):
    x = x + self_attention(layer_norm(x))        # attention sub-layer, pre-norm
    x = x + np.maximum(0, layer_norm(x) @ FFN)    # position-wise feed-forward
    return x


x = np.array([[1.0, 0.0], [0.5, 0.5], [0.0, 2.0]])
ln = layer_norm(x)
print("layer_norm row 0:", ln[0].round(3), "mean:", round(float(ln[0].mean()), 3), "var:", round(float(ln[0].var()), 3))
out = block(x)
print("input:")
print(x.round(3))
print("output:")
print(out.round(3))
print("norm before:", np.linalg.norm(x, axis=-1).round(3))
print("norm after:", np.linalg.norm(out, axis=-1).round(3))
print("shape preserved:", out.shape == x.shape)

order = [2, 0, 1]
print("permutation-equivariant:", bool(np.allclose(block(x[order]), out[order])))
print("attention matrix entries:", x.shape[0] ** 2, "for", x.shape[0], "tokens")""",
        "line_notes": [
            "layer_norm normalises each token across its features - per row, not per column; the axis is the whole point.",
            "self_attention here uses x for Q, K and V: the simplest self-attention, without learned projections.",
            "The pre-norm placement (norm inside the residual branch) is what makes deep transformers trainable.",
            "x = x + ... is the residual: the block learns a perturbation of the identity, so depth starts near a no-op.",
            "The FFN is position-wise: each token goes through the same matrix independently, which is why it cannot move information across tokens.",
            "Permutation equivariance is proven by the last comparison - and is the reason positional encodings exist.",
        ],
        "expected_output": """layer_norm row 0: [ 1. -1.] mean: 0.0 var: 1.0
input:
[[1.  0. ]
 [0.5 0.5]
 [0.  2. ]]
output:
[[ 2.222  0.777]
 [ 0.5    0.5  ]
 [-0.723  2.723]]
norm before: [1.    0.707 2.   ]
norm after: [2.355 0.707 2.817]
shape preserved: True
permutation-equivariant: True
attention matrix entries: 9 for 3 tokens""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A decoder-only model reaches training loss 0.1 in the first epoch while validation "
            "loss stays at 5.0. Before touching the optimiser, test for the causal-mask leak: print "
            "the attention matrix and check there is no weight above the diagonal; then feed two "
            "inputs that differ only in a future token and assert the earlier positions' outputs "
            "are identical. A leaky mask makes next-token prediction trivial during training and "
            "impossible at inference - exactly this loss pattern. The neighbouring causes: "
            "positional encoding never added (the model is permutation-invariant and cannot learn "
            "order), LayerNorm over the token axis instead of the feature axis, and dropout left "
            "on for validation. Fix the mask (set future logits to -inf before the softmax), add a "
            "unit test for the two-input invariance, and re-measure."
        ),
        "followups": [
            {
                "q": "Why residuals and normalisation together?",
                "a": "The residual gives every block an identity path, so gradients reach early layers without being multiplied through many nonlinearities - a stack of blocks is a perturbation of the identity. LayerNorm keeps the activation scale stable so those additions do not explode or vanish. Alone, either helps; together they are what allows dozens or hundreds of blocks to train.",
            },
            {
                "q": "Pre-norm or post-norm?",
                "a": "Pre-norm (LayerNorm inside the residual branch, before attention and FFN) is more stable at depth and is standard in LLMs; it trains without delicate warmup. Post-norm normalises after the residual add and historically gave slightly better final quality at small scales but is harder to train deep. The trade-off is stability versus a small potential quality difference - pick pre-norm unless you have a reason.",
            },
            {
                "q": "Why is the FFN usually 4x wider, and what does it do?",
                "a": "It gives each token a nonlinear transform with enough capacity to store and combine features - it holds about two thirds of the block's parameters. The expansion factor 4 is a convention that balances capacity and compute. One useful reading: the FFN behaves like a key-value memory, with the first matrix matching patterns and the second writing associated outputs.",
            },
            {
                "q": "Encoder-only, decoder-only, encoder-decoder - when do you use each?",
                "a": "Encoder-only (bidirectional) for understanding tasks: classification, tagging, retrieval embeddings. Decoder-only (causal) for generation and few-shot prompting - it can also do understanding tasks by reading the answer. Encoder-decoder for sequence-to-sequence where the input is fully available: translation, speech recognition, summarisation. The mask and where attention reads from are the whole difference.",
            },
            {
                "q": "Why is generation memory-bound, and what is the KV cache?",
                "a": "Autoregressive decoding produces one token at a time, so each step is a matrix-vector product that cannot fill a GPU - memory bandwidth dominates. The KV cache stores the keys and values of past tokens so they are not recomputed; it turns O(n) work per step into O(1) attention work plus a cache read, at the cost of O(n) memory per layer that grows with the context. Grouped-query attention shrinks that cache by sharing KV heads.",
            },
        ],
        "spoken_answer": (
            "A transformer block is attention plus a feed-forward network, each with a residual "
            "connection and a LayerNorm. Attention is the only cross-token mixing; the FFN is "
            "position-wise and holds most of the parameters. Residuals keep an identity path so "
            "gradients survive depth, and normalisation keeps the scale stable - pre-norm is the "
            "standard for deep models because it trains without fragile warmup. Stack N blocks, add "
            "the final norm and the head, and you have the model. The variants are just masks and "
            "where attention reads from: encoder-only is bidirectional, decoder-only is causal, "
            "encoder-decoder adds cross-attention. The main costs are quadratic attention in "
            "sequence length and a KV cache that grows with context during generation. A nice "
            "sanity check is permutation equivariance: without positional encoding the block cannot "
            "tell order at all."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-transformer block has two residual adds. What happens if you remove one?",
                "a": "The block no longer starts near the identity: the sub-layer output replaces the stream, and with several blocks stacked the gradient path is a product of jacobians with no identity shortcut - training becomes unstable or simply stops improving with depth. The residual is the cheapest and most important line in the block.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py also has dl-positional-encoding. Why sinusoidal encodings if learned embeddings work?",
                "a": "Sinusoids are deterministic, add no parameters, and have a fixed structure that relative offsets can exploit; they also extrapolate in a limited sense to lengths beyond those seen. Learned position embeddings are simpler and often fine, but they are capped by max_len and must be trained. Rotary encodings are the modern compromise - relative-ish behaviour injected into the attention product.",
            },
            {
                "q": "The core of the block is the dl-attention-weights exercise in app/coach/content/coding.py. How many such attention computations does a 4-head block perform?",
                "a": "Four - one per head - batched into a single tensor operation, each on d/4 dimensions, then concatenated and projected by Wo. The parameter count stays ~4d^2 regardless of the number of heads; only the reshape changes.",
            },
            {
                "q": "app/coach/content/extended.py lists 'Transformers have no inductive bias at all' as a misconception for dl-transformer. What inductive biases remain?",
                "a": "Weight sharing across positions, a permutation-equivariant structure that position encodings then break, residual locality, and the MLP's per-token processing. The architecture makes few assumptions about adjacency - that is its flexibility - but 'none' is wrong; and the data and masking choices add more.",
            },
            {
                "q": "Transformers use LayerNorm, while app/coach/content/mentor_code_ml.py's dl-batchnorm snippet demonstrates BatchNorm. Why the preference?",
                "a": "BatchNorm couples examples in a batch and needs running statistics at inference - awkward with variable sequence lengths, small batches and autoregressive decoding. LayerNorm normalises each token independently across features, so it behaves identically at train and inference time and does not depend on batch composition. The dl-batch-norm-inference exercise in app/coach/content/coding.py shows exactly the train/eval discrepancy that motivates avoiding it here.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then comment out the positional-free assumption by shuffling "
            "the tokens - the output shuffles too. Then change layer_norm's axis to 0 and explain "
            "why it normalises across tokens instead of features."
        ),
        "common_errors": [
            "Forgetting the causal mask in a decoder (future leakage)",
            "Normalising over the token axis instead of the feature axis",
            "Removing residuals 'to simplify' and losing trainability",
            "Not adding positional information",
            "Leaving dropout active during evaluation",
        ],
        "modifications": [
            "Add learned Q, K, V projections and an output projection to the attention.",
            "Implement post-norm and compare how the output norms differ.",
            "Add a causal mask and verify that the first token's output is unchanged by later tokens.",
            "Count parameters for d=64 and 4 blocks, then compare with the 12d^2 estimate.",
        ],
        "challenge": (
            "Build a two-block decoder-only transformer in numpy with causal masking and a "
            "cross-entropy loss on a tiny character-level task; verify the loss falls and the "
            "attention rows stay normalised."
        ),
        "interview": [
            {"q": "Draw and explain a transformer block.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why pre-norm instead of post-norm?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you use an encoder-decoder instead of decoder-only?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dl-pytorch-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: PyTorch gives you tensors that record their own history - a tensor "
            "with requires_grad builds a graph as you compute, backward() fills every leaf's "
            ".grad, and nn.Module + optimiser turn that into the standard training loop. This "
            "lesson covers autograd, modules, the loop, working code and the follow-ups."
        ),
        "what": (
            "Three layers. Tensors: typed n-dimensional arrays with a device and a shape. Autograd: "
            "operations on tensors with requires_grad record a grad_fn, forming a dynamic graph; "
            "calling backward() on a scalar walks it in reverse and accumulates into .grad of the "
            "leaves. nn.Module: a class that registers parameters and submodules by attribute "
            "assignment and defines forward(). Around them: losses, optimisers, data loaders, and "
            "the train/eval mode distinction."
        ),
        "why": (
            "It is the default research-to-production stack in deep learning: eager execution means "
            "you can print and debug any intermediate, autograd removes hand-written gradients, "
            "modules handle parameter registration and device moves, and the same code runs on CPU "
            "and GPU. Knowing what the framework does for you (and what it silently does not - "
            "zeroing gradients, switching modes) is exactly what separates working code from code "
            "that trains nothing."
        ),
        "where": [
            "Training and fine-tuning neural networks of every kind",
            "Inference services and model export (ONNX, TorchScript)",
            "Research prototyping where Python control flow changes per input",
            "Custom autograd functions and differentiable layers",
            "The torch ecosystem: torchvision, torchaudio, Hugging Face transformers",
        ],
        "how": [
            "Create tensors; mark leaves with requires_grad=True to track them.",
            "Every operation on a tracked tensor builds a grad_fn node - the graph is dynamic, rebuilt per forward pass.",
            "loss.backward() seeds with 1 and fills .grad on every leaf; gradients accumulate by default.",
            "optimizer.zero_grad() clears them, optimizer.step() applies the update - the order is zero, forward, loss, backward, step.",
            "nn.Module registers parameters when you assign nn.Linear/Parameter attributes; model.parameters() feeds the optimiser.",
            "model.train() / model.eval() toggle dropout and running-statistics behaviour; torch.no_grad() stops graph building for inference.",
            "Move model and data to the same device before building the optimiser.",
            "Save model.state_dict() and optimizer.state_dict() together to resume exactly.",
        ],
        "tradeoffs": [
            "Eager mode: debuggable and flexible, but slower than a compiled graph - torch.compile recovers much of the speed.",
            "Autograd keeps activations for backward: no_grad for inference, detach to cut a graph, and delete intermediates to free memory.",
            "nn.Module boilerplate buys registration, checkpointing, device moves and hooks; pure functional code is shorter but loses all that.",
            "Batch size trades memory and gradient noise against step count; with mixed precision the trade changes again.",
            "DataLoader workers speed loading but cost memory and complicate Windows (spawn) setups.",
            "float32 is the safe default; fp16/bf16 mixed precision is faster and smaller but needs loss scaling and a larger eps in optimisers.",
        ],
        "architecture": [
            "Tensor: storage + shape/stride + dtype + device",
            "autograd: grad_fn graph over tensors with requires_grad; leaves keep .grad",
            "nn.Module tree: parameters and buffers registered by attribute assignment",
            "optimizer: parameter groups + per-parameter state; state_dict for checkpointing",
            "loop: data -> forward -> loss -> backward -> step -> zero",
        ],
        "worked_example": (
            "A hand linear layer y = xW + b on x = [[1, 2], [3, 4]] gives y = [[-0.5], [-0.5]], so "
            "the mean-squared loss is 0.25. The mean's 1/2 cancels the 2 from y^2, so dL/dy = y = "
            "[-0.5, -0.5]. Then dW0 = sum over rows of dL/dy * x0 = -0.5*1 + -0.5*3 = -2.0, dW1 = "
            "-3.0 and db = -1.0 - exactly what PyTorch prints. The nn.Linear version with the same "
            "weights copied in returns the same output and exposes 3 parameters in total. The "
            "cross-entropy 0.2444 equals the manual log-sum-exp value, because CrossEntropyLoss is "
            "log_softmax plus NLL, not a softmax applied twice. Five SGD steps at lr=0.01 drop the "
            "loss from 4.25 to 0.1367 - a training loop in miniature."
        ),
        "skeleton": """import torch
import torch.nn as nn


class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        # TODO: define the layers

    def forward(self, x):
        # TODO: return the logits
        ...


x = torch.randn(3, 4)
# TODO: forward, cross-entropy loss, backward, one SGD step
""",
        "implementation": """import torch
import torch.nn as nn

x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
w = torch.tensor([[1.0], [-1.0]], requires_grad=True)
b = torch.tensor([0.5], requires_grad=True)
y = x @ w + b
loss = (y ** 2).mean()
loss.backward()
print("y:", y.detach().tolist(), "loss:", round(loss.item(), 4))
print("dw:", w.grad.tolist(), "db:", b.grad.tolist())

model = nn.Linear(2, 1)
with torch.no_grad():
    model.weight.copy_(torch.tensor([[1.0, -1.0]]))
    model.bias.copy_(torch.tensor([0.5]))
print("module output:", model(x).detach().tolist())
print("parameters:", [tuple(p.shape) for p in model.parameters()], "total:", sum(p.numel() for p in model.parameters()))
with torch.no_grad():
    print("no_grad tracked:", (x * 2).requires_grad)

logits = torch.tensor([[2.0, 0.5], [0.1, 1.2]])
labels = torch.tensor([0, 1])
print("cross-entropy:", round(nn.CrossEntropyLoss()(logits, labels).item(), 4))
manual = (torch.logsumexp(logits, dim=1) - logits[torch.arange(2), labels]).mean()
print("manual log-sum-exp:", round(manual.item(), 4))

model = nn.Linear(2, 1)
with torch.no_grad():
    model.weight.copy_(torch.tensor([[0.5, -0.5]]))
    model.bias.zero_()
opt = torch.optim.SGD(model.parameters(), lr=0.01)
target = torch.tensor([[1.0], [2.0]])
before = nn.functional.mse_loss(model(x), target).item()
for _ in range(5):
    opt.zero_grad()
    step_loss = nn.functional.mse_loss(model(x), target)
    step_loss.backward()
    opt.step()
after = nn.functional.mse_loss(model(x), target).item()
print("loss before/after 5 steps:", round(before, 4), round(after, 4))""",
        "line_notes": [
            "requires_grad=True marks the leaves; the graph nodes are created automatically by the operations.",
            "y.detach().tolist() reads a value without dragging the graph into the print.",
            "loss.item() converts the 0-d tensor to a Python float - do not keep it in the graph.",
            "w.grad has the same shape as w: one accumulated gradient per element.",
            "copy_ under no_grad sets the module's weights without autograd complaining about in-place changes on leaves.",
            "nn.CrossEntropyLoss takes logits; the manual logsumexp line proves it is the same number.",
            "zero_grad -> forward -> backward -> step is the invariant order; skip zero_grad and the gradients sum across iterations.",
        ],
        "expected_output": """y: [[-0.5], [-0.5]] loss: 0.25
dw: [[-2.0], [-3.0]] db: [-1.0]
module output: [[-0.5], [-0.5]]
parameters: [(1, 2), (1,)] total: 3
no_grad tracked: False
cross-entropy: 0.2444
manual log-sum-exp: 0.2444
loss before/after 5 steps: 4.25 0.1367""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "RuntimeError: Trying to backward through the graph a second time (or directly access "
            "saved tensors after they have already been freed). You called loss.backward() twice "
            "on the same graph - for example two losses computed from one forward output, or a "
            "backward inside a loop that reuses `out`. Diagnose: the traceback points at the second "
            "backward; inspect which tensors it reuses, and remember PyTorch frees the saved "
            "intermediates after the first pass. Fixes, in order of preference: combine the losses "
            "and call backward once; recompute the forward pass; detach() the tensor to start a new "
            "graph. Use retain_graph=True only when you really need the same graph twice - it keeps "
            "the memory alive. The sibling errors: 'element 0 of tensors does not require grad' "
            "(you detached the loss from its graph) and 'one of the variables needed for gradient "
            "computation has been modified by an inplace operation' (clone before modifying)."
        ),
        "followups": [
            {
                "q": "What is the difference between detach() and torch.no_grad()?",
                "a": "detach returns a new tensor that shares storage with no history - a per-tensor cut. no_grad is a context that stops recording for every operation inside it and saves memory because nothing is stored for backward. Use no_grad for inference loops, detach when you want to keep using a value inside a graph that should not flow through it.",
            },
            {
                "q": "Why does PyTorch accumulate gradients instead of overwriting them?",
                "a": "Accumulation is the general case: gradient accumulation over micro-batches, multiple losses sharing a backbone, and distributed reduction all sum gradients. Overwriting would make those impossible. The cost is that the default is dangerous - forgetting zero_grad gives an unintended, growing momentum, which is one of the most common silent training bugs.",
            },
            {
                "q": "What does model.train() / model.eval() actually change?",
                "a": "It sets a flag that modules consult in their forward pass: dropout is active in train and identity in eval, BatchNorm uses batch statistics in train and running statistics in eval. It changes nothing about autograd - you still need torch.no_grad() for inference, and you still need model.eval() for correct validation numbers.",
            },
            {
                "q": "Why is x.grad None after backward if x is not a leaf?",
                "a": "Autograd only retains gradients for leaves (parameters, inputs marked requires_grad) to save memory; intermediate tensors are freed once consumed. If you need an intermediate's gradient, call x.retain_grad() before the backward pass - useful for debugging and for gradient-based attribution.",
            },
            {
                "q": "Why can in-place operations break autograd?",
                "a": "The backward pass may need a tensor's value from the forward pass; modifying it in place destroys that value. Autograd tracks a version counter and raises when a saved tensor was modified. Some in-place ops are safe (on tensors not needed later, under no_grad); when in doubt, write the out-of-place form or clone first.",
            },
        ],
        "spoken_answer": (
            "PyTorch is tensors plus autograd plus modules. A tensor with requires_grad records every "
            "operation into a dynamic graph; backward walks it and accumulates gradients into the "
            "leaves. The training loop is zero_grad, forward, loss, backward, step - and the two "
            "silent bugs are forgetting zero_grad and leaving the model in train mode during "
            "validation. nn.Module registers parameters and submodules so the optimiser and device "
            "moves can find them; state_dict is what you checkpoint. For inference you switch to "
            "eval and wrap in no_grad to save memory. My mental model of the graph is that it is "
            "rebuilt every forward pass and freed after backward - which is why a second backward "
            "fails without retain_graph, and why detach or recomputation are the usual fixes."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py's dl-pytorch-basics snippet calls nn.CrossEntropyLoss()(logits, labels). Why logits and not probabilities?",
                "a": "Because the loss fuses log_softmax and negative log-likelihood internally, for numerical stability and the clean gradient p - y. Passing probabilities would apply softmax twice - a silent accuracy bug, not an error. The dl-cross-entropy exercise in app/coach/content/coding.py shows the same log-sum-exp maths by hand.",
            },
            {
                "q": "The dl-embedding snippet in app/coach/content/mentor_code_ml.py uses nn.Embedding(10, 4). What does it actually store, and what does its gradient look like?",
                "a": "A 10x4 lookup table - one trainable vector per token id. The forward is a row select; the backward scatters the incoming gradient into the rows that were used, accumulating for repeated ids (the snippet's id 3 appears twice). That is why sparse gradients and embedding-specific optimisers exist.",
            },
            {
                "q": "The dl-autograd snippet in app/coach/content/mentor_code_ml.py reads x.grad after y.backward() where x was created with requires_grad=True. Why does the same code fail if x is computed from another tensor?",
                "a": "Only leaves keep .grad. If x were itself the result of an operation it would be an intermediate, and its gradient is freed after being consumed - you would need x.retain_grad(). The snippet works precisely because x is a leaf.",
            },
            {
                "q": "app/coach/content/coding.py's dl-mlp-forward implements the forward pass by hand. What does nn.Linear add on top of that maths?",
                "a": "Parameter registration (so .parameters(), .to(device) and state_dict work), sensible initialisation, device and dtype handling, and a fused matrix multiplication. The maths is identical: y = xW^T + b. The framework value is everything around the arithmetic, not the arithmetic.",
            },
            {
                "q": "app/coach/content/extended.py lists 'nn.Module is just a class' as a misconception for dl-pytorch-basics. What does nn.Module give you beyond a plain class?",
                "a": "A registration protocol: assigning an nn.Linear attribute registers its parameters and submodules in the module tree, which powers .parameters(), .to(), .state_dict(), train/eval, hooks and checkpointing. A plain class holding tensors gets none of that - you would move it to a device and save it by hand, and forget one of the two eventually.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then remove opt.zero_grad() from the loop and rerun - the "
            "final loss is different because gradients accumulate. Then print model.training inside "
            "and outside model.eval()."
        ),
        "common_errors": [
            "Forgetting optimizer.zero_grad()",
            "Leaving the model in train mode during evaluation",
            "Using .item() or numpy conversion inside the graph by accident",
            "Creating the optimiser before moving the model to the device",
            "Calling backward twice on the same graph without retain_graph",
        ],
        "modifications": [
            "Add a validation split and use model.eval() with torch.no_grad().",
            "Replace nn.Linear with nn.Sequential of two layers and count parameters.",
            "Add a learning-rate scheduler and print the lr each step.",
            "Switch to mixed precision with torch.autocast and compare the loss values.",
        ],
        "challenge": (
            "Write a custom autograd.Function for a numerically stable softmax, verify its backward "
            "against finite differences, and use it in a small classifier."
        ),
        "interview": [
            {"q": "What happens when you call loss.backward()?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why do you zero gradients, and what happens if you forget?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "detach() vs no_grad() - explain the difference.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
