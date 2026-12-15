"""Canonical teaching implementations for the ML, DL, NLP, CV and multimodal tracks.

Every snippet is short, self-contained and prints at least one result. Only the
standard library plus numpy / pandas / scikit-learn / torch is used.

Already covered in mentor_code.py (not repeated here): ml-linear-regression,
ml-logistic-regression, ml-evaluation-metrics, dl-backprop, nlp-tokenization.

Skipped because the concept needs something this environment cannot run:
dl-tensorflow (TensorFlow is not installed), nlp-huggingface-workflow and
nlp-ner-practical (they need pretrained model downloads), cv-opencv (OpenCV is
not installed).
"""

from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    "ml-supervised-unsupervised": {
        "language": "Python",
        "code": """from sklearn.datasets import load_iris
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import adjusted_rand_score

X, y = load_iris(return_X_y=True)
supervised = LogisticRegression(max_iter=500).fit(X, y)
unsupervised = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X)
print("supervised accuracy:", round(supervised.score(X, y), 3))
print("cluster agreement (ARI):", round(adjusted_rand_score(y, unsupervised.labels_), 3))""",
    },
    "ml-decision-trees": {
        "language": "Python",
        "code": """from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier, export_text

X, y = load_iris(return_X_y=True)
tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)
print(export_text(tree, feature_names=["sepal_len", "sepal_wid", "petal_len", "petal_wid"]))
print("accuracy:", round(tree.score(X, y), 3))""",
    },
    "ml-random-forest": {
        "language": "Python",
        "code": """from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
forest = RandomForestClassifier(n_estimators=50, random_state=0).fit(Xtr, ytr)
print("test accuracy:", round(forest.score(Xte, yte), 3))
print("most important feature:", int(forest.feature_importances_.argmax()))""",
    },
    "ml-knn": {
        "language": "Python",
        "code": """import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

def knn_predict(Xtr, ytr, x, k=3):
    distances = np.linalg.norm(Xtr - x, axis=1)
    nearest = ytr[np.argsort(distances)[:k]]
    return np.bincount(nearest).argmax()

X, y = load_iris(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
preds = [knn_predict(Xtr, ytr, x) for x in Xte]
print("accuracy:", round(np.mean(np.array(preds) == yte), 3))""",
    },
    "ml-svm": {
        "language": "Python",
        "code": """from sklearn.datasets import make_moons
from sklearn.svm import SVC

X, y = make_moons(n_samples=100, noise=0.2, random_state=0)
linear = SVC(kernel="linear").fit(X, y)
rbf = SVC(kernel="rbf").fit(X, y)
print("linear:", round(linear.score(X, y), 3), "rbf:", round(rbf.score(X, y), 3))
print("support vectors (rbf):", int(rbf.n_support_.sum()))""",
    },
    "ml-clustering": {
        "language": "Python",
        "code": """import numpy as np
from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans

X, _ = make_blobs(n_samples=150, centers=3, cluster_std=0.8, random_state=0)

def kmeans(X, k, iters=20):
    centers = X[np.random.default_rng(0).choice(len(X), k, replace=False)]
    for _ in range(iters):
        labels = np.argmin(((X[:, None] - centers) ** 2).sum(axis=2), axis=1)
        centers = np.array([X[labels == i].mean(axis=0) for i in range(k)])
    inertia = ((X - centers[labels]) ** 2).sum()
    return labels, centers, inertia

labels, centers, inertia = kmeans(X, 3)
print("inertia (ours):", round(inertia, 2))
print("inertia (sklearn):", round(KMeans(3, n_init=10, random_state=0).fit(X).inertia_, 2))""",
    },
    "ml-ensembles": {
        "language": "Python",
        "code": """from sklearn.datasets import make_classification
from sklearn.ensemble import VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split

X, y = make_classification(n_samples=300, n_features=6, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
vote = VotingClassifier([("lr", LogisticRegression(max_iter=500)),
                         ("tree", DecisionTreeClassifier(random_state=0))], voting="soft")
vote.fit(Xtr, ytr)
print("ensemble:", round(vote.score(Xte, yte), 3))
print("members:", [round(m.score(Xte, yte), 3) for m in vote.estimators_])""",
    },
    "ml-overfitting": {
        "language": "Python",
        "code": """from sklearn.datasets import make_regression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression

X, y = make_regression(n_samples=120, n_features=1, noise=15, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
for degree in (1, 3, 12):
    model = make_pipeline(PolynomialFeatures(degree), LinearRegression()).fit(Xtr, ytr)
    print(degree, "train", round(model.score(Xtr, ytr), 3), "test", round(model.score(Xte, yte), 3))""",
    },
    "ml-bias-variance": {
        "language": "Python",
        "code": """import numpy as np

def true_fn(x):
    return np.sin(2 * np.pi * x)

rng = np.random.default_rng(0)
x = np.linspace(0, 1, 40)
predictions = []
for _ in range(200):
    sample_x = rng.uniform(0, 1, 15)
    sample_y = true_fn(sample_x) + rng.normal(0, 0.25, 15)
    predictions.append(np.polyval(np.polyfit(sample_x, sample_y, deg=3), x))
preds = np.array(predictions)
bias2 = ((preds.mean(axis=0) - true_fn(x)) ** 2).mean()
variance = preds.var(axis=0).mean()
print("bias^2:", round(bias2, 4), "variance:", round(variance, 4))""",
    },
    "ml-cross-validation": {
        "language": "Python",
        "code": """import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import KFold, cross_val_score
from sklearn.linear_model import LogisticRegression

X, y = load_iris(return_X_y=True)
scores = cross_val_score(LogisticRegression(max_iter=500), X, y,
                         cv=KFold(5, shuffle=True, random_state=0))
print("folds:", np.round(scores, 3))
print("mean +/- std:", round(scores.mean(), 3), round(scores.std(), 3))""",
    },
    "ml-feature-selection": {
        "language": "Python",
        "code": """from sklearn.datasets import make_classification
from sklearn.feature_selection import mutual_info_classif, RFE
from sklearn.linear_model import LogisticRegression

X, y = make_classification(n_samples=300, n_features=8, n_informative=3, random_state=0)
scores = mutual_info_classif(X, y, random_state=0)
print("mutual info:", scores.round(3))
rfe = RFE(LogisticRegression(max_iter=500), n_features_to_select=3).fit(X, y)
print("RFE keeps:", rfe.support_.astype(int), rfe.ranking_)""",
    },
    "ml-deployment": {
        "language": "Python",
        "code": """import numpy as np

def drift_report(reference, live, bins=5):
    edges = np.histogram_bin_edges(reference, bins=bins)
    ref = np.histogram(reference, bins=edges)[0] / len(reference)
    cur = np.histogram(live, bins=edges)[0] / len(live)
    psi = float(np.sum((cur - ref) * np.log((cur + 1e-6) / (ref + 1e-6))))
    return {"psi": round(psi, 4), "alert": psi > 0.2}

rng = np.random.default_rng(0)
print(drift_report(rng.normal(0, 1, 500), rng.normal(0.1, 1, 500)))
print(drift_report(rng.normal(0, 1, 500), rng.normal(1.5, 1, 500)))""",
    },
    "adv-federated-learning": {
        "language": "Python",
        "code": """import numpy as np

rng = np.random.default_rng(0)
X = [rng.normal(size=(60, 2)) for _ in range(3)]
y = [3 * x[:, 0] - 2 * x[:, 1] + 1 + rng.normal(0, 0.1, 60) for x in X]

def local_train(X, y, w, epochs=20, lr=0.01):
    Xb = np.c_[X, np.ones(len(X))]
    for _ in range(epochs):
        w -= lr * Xb.T @ (Xb @ w - y) / len(y)
    return w

global_w = np.zeros(3)
for round_ in range(5):
    updates = [local_train(Xi, yi, global_w.copy()) for Xi, yi in zip(X, y)]
    global_w = np.mean(updates, axis=0)          # server averages, data never moves
print("global weights:", global_w.round(3))""",
    },
    "ml-naive-bayes": {
        "language": "Python",
        "code": """import math
from collections import Counter

docs = [("spam", "win cash prize now"), ("spam", "cash cash offer"),
        ("ham", "meeting at noon"), ("ham", "project cash budget")]
vocab = sorted({w for _, d in docs for w in d.split()})
counts = {c: Counter() for c in ("spam", "ham")}
priors = {c: 0.0 for c in counts}
for c, d in docs:
    priors[c] += 1
    counts[c].update(d.split())
total = {c: sum(counts[c].values()) + len(vocab) for c in counts}

def score(text, c):
    return (math.log(priors[c] / len(docs))
            + sum(math.log((counts[c][w] + 1) / total[c]) for w in text.split()))

for text in ("cash prize", "meeting noon"):
    print(text, "->", max(counts, key=lambda c: score(text, c)))""",
    },
    "ml-hyperparameter-tuning": {
        "language": "Python",
        "code": """from sklearn.datasets import load_iris
from sklearn.model_selection import GridSearchCV
from sklearn.svm import SVC

X, y = load_iris(return_X_y=True)
search = GridSearchCV(SVC(), {"C": [0.1, 1, 10], "kernel": ["linear", "rbf"]}, cv=5).fit(X, y)
print("best params:", search.best_params_)
print("best cv score:", round(search.best_score_, 3))""",
    },
    "dl-perceptron": {
        "language": "Python",
        "code": """import numpy as np

def step(z):
    return 1 if z >= 0 else 0

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([0, 0, 0, 1])                  # AND
w, b = np.zeros(2), 0.0
for _ in range(10):
    for xi, yi in zip(X, y):
        error = yi - step(w @ xi + b)
        w += error * xi
        b += error
print("weights:", w, "bias:", b)
print("predictions:", [step(w @ xi + b) for xi in X])""",
    },
    "dl-activation": {
        "language": "Python",
        "code": """import numpy as np

x = np.linspace(-3, 3, 7)
relu = np.maximum(0, x)
leaky = np.where(x > 0, x, 0.1 * x)
sigmoid = 1 / (1 + np.exp(-x))
for name, values in [("relu", relu), ("leaky", leaky), ("sigmoid", sigmoid), ("tanh", np.tanh(x))]:
    print(f"{name:8s}", values.round(2))
print("sigmoid'(0) =", round((sigmoid * (1 - sigmoid))[3], 2))""",
    },
    "dl-loss": {
        "language": "Python",
        "code": """import numpy as np

y = np.array([1.0, 0.0, 1.0])

def mse(pred, y):
    return float(np.mean((pred - y) ** 2))

def bce(pred, y):
    pred = np.clip(pred, 1e-7, 1 - 1e-7)
    return float(-np.mean(y * np.log(pred) + (1 - y) * np.log(1 - pred)))

good = np.array([0.9, 0.1, 0.8])
bad = np.array([0.6, 0.4, 0.5])
print("MSE good/bad:", round(mse(good, y), 3), round(mse(bad, y), 3))
print("BCE good/bad:", round(bce(good, y), 3), round(bce(bad, y), 3))""",
    },
    "dl-optimizer": {
        "language": "Python",
        "code": """def grad(x):
    return 2 * (x - 2)                     # d/dx of (x - 2)^2

x_sgd = x_mom = 10.0
velocity = 0.0
for _ in range(20):
    x_sgd -= 0.1 * grad(x_sgd)                     # plain SGD
    velocity = 0.9 * velocity - 0.1 * grad(x_mom)  # momentum buffer
    x_mom += velocity
print("SGD:", round(x_sgd, 3), "momentum:", round(x_mom, 3), "optimum: 2")""",
    },
    "dl-regularization": {
        "language": "Python",
        "code": """from sklearn.datasets import make_regression
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split

X, y = make_regression(n_samples=80, n_features=20, noise=10, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
for alpha in (0.0, 1.0, 100.0):
    model = Ridge(alpha=alpha).fit(Xtr, ytr)
    print(f"alpha={alpha:5.0f} train={model.score(Xtr, ytr):.3f} test={model.score(Xte, yte):.3f}")""",
    },
    "dl-batchnorm": {
        "language": "Python",
        "code": """import numpy as np

def batch_norm(x, eps=1e-5):
    mean, var = x.mean(axis=0), x.var(axis=0)
    return (x - mean) / np.sqrt(var + eps), mean, var

rng = np.random.default_rng(0)
x = rng.normal(5, 3, size=(8, 3))           # a batch: 8 samples, 3 features
normalized, mean, var = batch_norm(x)
print("before mean/std:", mean.round(2), x.std(axis=0).round(2))
print("after  mean/std:", normalized.mean(axis=0).round(2), normalized.std(axis=0).round(2))""",
    },
    "dl-cnn": {
        "language": "Python",
        "code": """import numpy as np

image = np.array([[0, 0, 1, 1, 0],
                  [0, 1, 1, 0, 0],
                  [1, 1, 0, 0, 0],
                  [0, 0, 0, 1, 1],
                  [0, 0, 1, 1, 0]])
kernel = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]])   # vertical edge detector

def conv2d(img, k):
    out = np.zeros((img.shape[0] - 2, img.shape[1] - 2))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            out[i, j] = (img[i:i + 3, j:j + 3] * k).sum()
    return out

feature_map = conv2d(image, kernel)
print(feature_map)
print("edge magnitude:", np.abs(feature_map).sum())""",
    },
    "dl-pooling": {
        "language": "Python",
        "code": """import numpy as np

feature_map = np.array([[1, 3, 2, 0],
                        [4, 6, 1, 2],
                        [0, 2, 5, 1],
                        [3, 1, 0, 4]])

def pool(x, size=2, mode="max"):
    h, w = x.shape[0] // size, x.shape[1] // size
    windows = x.reshape(h, size, w, size)
    return windows.max(axis=(1, 3)) if mode == "max" else windows.mean(axis=(1, 3))

print("max:", pool(feature_map, mode="max").tolist())
print("avg:", pool(feature_map, mode="avg").round(2).tolist())""",
    },
    "dl-rnn": {
        "language": "Python",
        "code": """import numpy as np

sequence = np.sin(np.linspace(0, 4 * np.pi, 20))
Wx, Wh = 0.8, 0.5                    # input and hidden weights
h, states = 0.0, []
for x in sequence:
    h = np.tanh(Wx * x + Wh * h)     # h_t = tanh(Wx x_t + Wh h_{t-1})
    states.append(h)
print("first hidden states:", np.round(states[:6], 3))
print("final state:", round(states[-1], 3))""",
    },
    "dl-lstm-gru": {
        "language": "Python",
        "code": """import numpy as np

def sigmoid(x):
    return 1 / (1 + np.exp(-x))

def lstm_step(x, h, c, W):
    joined = np.r_[x, h]
    forget = sigmoid(W[0] @ joined)
    update = sigmoid(W[1] @ joined)
    candidate = np.tanh(W[2] @ joined)
    output = sigmoid(W[3] @ joined)
    c = forget * c + update * candidate
    return output * np.tanh(c), c

rng = np.random.default_rng(0)
W = rng.normal(0, 0.3, size=(4, 3 + 2))     # 4 gates x (input 3 + hidden 2)
h, c = np.zeros(2), np.zeros(2)
for x in rng.normal(size=(6, 3)):
    h, c = lstm_step(x, h, c, W)
print("hidden:", h.round(3), "cell:", c.round(3))""",
    },
    "dl-attention": {
        "language": "Python",
        "code": """import numpy as np

def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

rng = np.random.default_rng(0)
tokens = rng.normal(size=(4, 8))                    # 4 tokens, dim 8
Wq, Wk, Wv = rng.normal(size=(3, 8, 8))
Q, K, V = tokens @ Wq, tokens @ Wk, tokens @ Wv
scores = Q @ K.T / np.sqrt(8)                       # query-key similarity
weights = softmax(scores)
out = weights @ V
print("attention weights:\\n", weights.round(2))
print("output shape:", out.shape)""",
    },
    "dl-transformer": {
        "language": "Python",
        "code": """import numpy as np

def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def transformer_block(x, W):
    Q, K, V = x @ W[0], x @ W[1], x @ W[2]
    attn = softmax(Q @ K.T / np.sqrt(x.shape[1])) @ V
    x = x + attn                                    # residual after attention
    h = np.maximum(0, x @ W[3])                      # feed-forward
    return x + h                                    # residual again

rng = np.random.default_rng(0)
x = rng.normal(size=(3, 4))                          # 3 tokens, dim 4
W = [rng.normal(size=(4, 4)) for _ in range(4)]
out = transformer_block(x, W)
print("block output shape:", out.shape)
print("first token:", out[0].round(2))""",
    },
    "dl-embedding": {
        "language": "Python",
        "code": """import torch
import torch.nn as nn

embedding = nn.Embedding(num_embeddings=10, embedding_dim=4)
ids = torch.tensor([3, 1, 3])               # token ids, 3 appears twice
vectors = embedding(ids)
print("shape:", vectors.shape)             # (3, 4)
print("same id, same vector:", torch.equal(vectors[0], vectors[2]))
print("learnable table:", embedding.weight.shape)""",
    },
    "dl-positional-encoding": {
        "language": "Python",
        "code": """import numpy as np

def positional_encoding(max_len, d_model):
    positions = np.arange(max_len)[:, None]
    dims = np.arange(d_model)[None, :]
    angle = positions / np.power(10000, (2 * (dims // 2)) / d_model)
    return np.where(dims % 2 == 0, np.sin(angle), np.cos(angle))

enc = positional_encoding(max_len=5, d_model=4)
print(enc.round(3))
print("position 0 differs from 2:", not np.allclose(enc[0], enc[2]))""",
    },
    "dl-transfer-learning": {
        "language": "Python",
        "code": """import torch
import torch.nn as nn

base = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 4))
for param in base.parameters():
    param.requires_grad = False           # freeze the pretrained backbone
head = nn.Linear(4, 2)                    # new task-specific head
model = nn.Sequential(base, head)
output = model(torch.randn(5, 8))
print("output:", output.shape)
print("trainable params:", sum(p.numel() for p in model.parameters() if p.requires_grad))""",
    },
    "dl-finetuning": {
        "language": "Python",
        "code": """import torch
import torch.nn as nn

torch.manual_seed(0)
model = nn.Linear(4, 2)
optimizer = torch.optim.SGD(model.parameters(), lr=0.05)
x = torch.randn(32, 4)
y = (x.sum(dim=1) > 0).long()               # toy labels
for _ in range(20):
    loss = nn.functional.cross_entropy(model(x), y)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
print("final loss:", round(loss.item(), 3))
print("accuracy:", round((model(x).argmax(1) == y).float().mean().item(), 3))""",
    },
    "dl-augmentation": {
        "language": "Python",
        "code": """import numpy as np

rng = np.random.default_rng(0)
image = rng.random((8, 8))                  # stand-in grayscale image

def random_crop(img, size=6):
    top, left = rng.integers(0, img.shape[0] - size + 1, size=2)
    return img[top:top + size, left:left + size]

def color_jitter(img, factor=0.2):
    return np.clip(img * (1 + rng.uniform(-factor, factor)), 0, 1)

augmentations = {"flip": lambda im: im[:, ::-1], "crop": random_crop,
                 "rotate": np.rot90, "jitter": color_jitter}
for name, fn in augmentations.items():
    out = fn(image)
    print(f"{name:7s} -> shape {out.shape}, mean {out.mean():.3f}")""",
    },
    "dl-evaluation": {
        "language": "Python",
        "code": """import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

actual = np.array([1, 0, 1, 1, 0, 1, 0, 0])
predicted = np.array([1, 0, 0, 1, 0, 1, 1, 0])
print(confusion_matrix(actual, predicted))
print(classification_report(actual, predicted, target_names=["neg", "pos"], zero_division=0))""",
    },
    "dl-overfitting-underfitting": {
        "language": "Python",
        "code": """from sklearn.datasets import make_regression
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor

X, y = make_regression(n_samples=100, n_features=5, noise=20, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0)
models = [("linear (high bias)", LinearRegression()),
          ("deep tree (high variance)", DecisionTreeRegressor(random_state=0))]
for name, model in models:
    model.fit(Xtr, ytr)
    print(name, "train", round(model.score(Xtr, ytr), 2), "test", round(model.score(Xte, yte), 2))""",
    },
    "dl-gpu-training": {
        "language": "Python",
        "code": """import torch

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = torch.nn.Linear(4, 2).to(device)
batch = torch.randn(8, 4, device=device)
output = model(batch)
print("device:", device)
print("output:", output.shape, "on", output.device.type)""",
    },
    "dl-diffusion-models": {
        "language": "Python",
        "code": """import numpy as np

rng = np.random.default_rng(0)
data = rng.normal(size=2000)
betas = np.linspace(1e-3, 0.05, 20)
alphas = 1 - betas
abar = np.cumprod(alphas)

x = data.copy()
for alpha, beta in zip(alphas, betas):          # forward: gradually add noise
    x = np.sqrt(alpha) * x + np.sqrt(beta) * rng.normal(size=data.shape)

sample = x.copy()
for t in reversed(range(len(betas))):           # reverse: remove predicted noise
    eps_pred = np.sqrt(1 - abar[t]) * sample    # ideal denoiser for N(0, 1) data
    sample = (sample - betas[t] * eps_pred / np.sqrt(1 - abar[t])) / np.sqrt(alphas[t])
    sample += np.sqrt(betas[t]) * rng.normal(size=data.shape)
print("data   mean/std:", round(data.mean(), 2), round(data.std(), 2))
print("sample mean/std:", round(sample.mean(), 2), round(sample.std(), 2))""",
    },
    "dl-autograd": {
        "language": "Python",
        "code": """import torch

x = torch.tensor([2.0, 3.0], requires_grad=True)
y = (x ** 2).sum() * 3          # y = 3 * (x0^2 + x1^2)
y.backward()                   # dy/dx = 6 * x
print("y:", y.item())
print("grad (should be 6x):", x.grad.tolist())
with torch.no_grad():           # detach from the graph
    print("no grad tracked:", (x * 2).requires_grad)""",
    },
    "dl-pytorch-basics": {
        "language": "Python",
        "code": """import torch
import torch.nn as nn

class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 2))

    def forward(self, x):
        return self.layers(x)

x = torch.randn(3, 4)          # 3 samples, 4 features
model = MLP()
logits = model(x)
loss = nn.CrossEntropyLoss()(logits, torch.tensor([0, 1, 0]))
loss.backward()
print("logits:", logits.shape, "loss:", round(loss.item(), 3))
print("grad shape:", model.layers[0].weight.grad.shape)""",
    },
    "nlp-stemming-lemma": {
        "language": "Python",
        "code": """def simple_stem(word):
    for suffix in ("ational", "ization", "ing", "edly", "ies", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[: -len(suffix)]
            break
    if len(word) > 3 and word[-1] == word[-2]:
        word = word[:-1]
    return word

lemma_table = {"running": "run", "better": "good", "was": "be", "mice": "mouse"}
for word in ["running", "walked", "studies", "cats", "better"]:
    print(f"{word:9s} stem={simple_stem(word):8s} lemma={lemma_table.get(word, simple_stem(word))}")""",
    },
    "nlp-bag-of-words": {
        "language": "Python",
        "code": """from collections import Counter

docs = ["the cat sat", "the dog sat", "the cat ran"]
vocab = sorted({word for doc in docs for word in doc.split()})
print("vocabulary:", vocab)
for doc in docs:
    counts = Counter(doc.split())
    print(doc, "->", [counts[word] for word in vocab])""",
    },
    "nlp-tfidf": {
        "language": "Python",
        "code": """import math
from collections import Counter

docs = ["the cat sat on the mat", "the dog sat", "the cat ran"]
df = Counter(word for doc in docs for word in set(doc.split()))

def tfidf(doc):
    counts = Counter(doc.split())
    return {w: round((counts[w] / len(doc.split())) * math.log(len(docs) / df[w]), 3) for w in counts}

for doc in docs:
    top = sorted(tfidf(doc).items(), key=lambda pair: pair[1], reverse=True)[:2]
    print(doc, "->", top)""",
    },
    "nlp-word-embeddings": {
        "language": "Python",
        "code": """import numpy as np

corpus = "the cat sat on the mat . the dog sat on the log . the cat ran .".split()
window, vocab = 2, sorted(set(corpus))
index = {w: i for i, w in enumerate(vocab)}
cooc = np.zeros((len(vocab), len(vocab)))
for i, word in enumerate(corpus):
    for j in range(max(0, i - window), min(len(corpus), i + window + 1)):
        if j != i:
            cooc[index[word], index[corpus[j]]] += 1

u, s, _ = np.linalg.svd(cooc)          # embeddings = compressed co-occurrence
embeddings = u[:, :2] * s[:2]

def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))

ranking = sorted((w for w in vocab if w != "cat"), key=lambda w: cosine(embeddings[index["cat"]], embeddings[index[w]]), reverse=True)
print("nearest to cat:", ranking[:3])
print("embedding shape:", embeddings.shape)""",
    },
    "nlp-classification": {
        "language": "Python",
        "code": """from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

texts = ["win cash now", "free prize", "meeting at noon", "project update", "cash budget review", "lunch tomorrow"]
labels = ["spam", "spam", "ham", "ham", "ham", "ham"]
model = make_pipeline(TfidfVectorizer(), LogisticRegression()).fit(texts, labels)
print("predictions:", model.predict(["free cash", "project meeting"]).tolist())
print("classes:", model.classes_.tolist())""",
    },
    "nlp-ner": {
        "language": "Python",
        "code": """tokens = "Apple opened a store in Paris on Monday".split()
gazetteer = {"Apple": "ORG", "Paris": "LOC", "Monday": "DATE"}

for token in tokens:
    tag = gazetteer.get(token, "O")
    print(f"{token:8s} {tag}")""",
    },
    "nlp-pos": {
        "language": "Python",
        "code": """from collections import defaultdict

training = [("the dog runs", "DET NOUN VERB"), ("a cat sleeps", "DET NOUN VERB")]
emissions = defaultdict(lambda: defaultdict(int))
for sentence, tags in training:
    for word, tag in zip(sentence.split(), tags.split()):
        emissions[tag][word.lower()] += 1

def tag(words):
    result = []
    for word in words:
        candidates = {t: counts[word.lower()] for t, counts in emissions.items()}
        result.append(max(candidates, key=candidates.get) if any(candidates.values()) else "NOUN")
    return result

print(tag("the dog sleeps".split()))
print(tag("a cat runs".split()))""",
    },
    "nlp-sequence-labeling": {
        "language": "Python",
        "code": """import numpy as np

states = ["O", "B-LOC", "I-LOC"]
start = np.array([0.0, -0.5, -2.0])
trans = np.array([[-0.2, -1.0, -3.0],       # O -> ...
                  [-1.0, -2.5, -0.3],       # B-LOC -> ...
                  [-1.5, -2.5, -0.3]])      # I-LOC -> ...
emissions = np.array([[-2.0, -0.2, -2.5],   # New
                      [-2.0, -2.0, -0.1]])  # York

def viterbi(emissions):
    score = start + emissions[0]
    backpointers = []
    for obs in emissions[1:]:
        candidates = score[:, None] + trans
        backpointers.append(candidates.argmax(axis=0))
        score = candidates.max(axis=0) + obs
    path = [int(score.argmax())]
    for bp in reversed(backpointers):
        path.append(int(bp[path[-1]]))
    return [states[i] for i in reversed(path)]

print(viterbi(emissions))""",
    },
    "nlp-machine-translation": {
        "language": "Python",
        "code": """phrases = {"the cat": "le chat", "the dog": "le chien",
           "sat": "s'est assis", "on the mat": "sur le tapis"}

def translate(sentence, phrases):
    words, output, i = sentence.split(), [], 0
    while i < len(words):
        for length in (3, 2, 1):                 # longest phrase match first
            chunk = " ".join(words[i:i + length])
            if chunk in phrases:
                output.append(phrases[chunk])
                i += length
                break
        else:
            output.append(words[i])             # untranslated word
            i += 1
    return " ".join(output)

print(translate("the cat sat on the mat", phrases))
print(translate("the dog sat", phrases))""",
    },
    "nlp-summarization": {
        "language": "Python",
        "code": """import re
from collections import Counter
from heapq import nlargest

text = ("Coffee is grown in many countries. Coffee beans are roasted before brewing. "
        "Many people drink coffee in the morning. Tea is another popular drink. "
        "Coffee farmers harvest beans by hand.")
sentences = re.split(r"(?<=[.!?])\\s+", text)[:-1]
words = Counter(w.lower() for w in re.findall(r"\\w+", text))
scores = {s: sum(words[w.lower()] for w in re.findall(r"\\w+", s)) / len(s.split())
          for s in sentences}
print("summary:", " ".join(nlargest(2, scores, key=scores.get)))""",
    },
    "nlp-question-answering": {
        "language": "Python",
        "code": """context = ("The Eiffel Tower is in Paris. It was completed in 1889. "
           "The Louvre, also in Paris, houses the Mona Lisa.")

def answer(question, context):
    terms = {w.lower() for w in question.split() if len(w) > 3}
    best = max(context.split(". "), key=lambda s: len(terms & set(s.lower().split())))
    return best.strip()

for question in ["Where is the Eiffel Tower?", "When was it completed?"]:
    print(question, "->", answer(question, context))""",
    },
    "nlp-evaluation": {
        "language": "Python",
        "code": """import math
from collections import Counter

reference = "the cat sat on the mat".split()
candidate = "the cat is on the mat".split()

def bleu(candidate, reference, n=3):
    scores = []
    for k in range(1, n + 1):
        cand = Counter(tuple(candidate[i:i + k]) for i in range(len(candidate) - k + 1))
        ref = Counter(tuple(reference[i:i + k]) for i in range(len(reference) - k + 1))
        overlap = sum(min(count, ref[gram]) for gram, count in cand.items())
        scores.append(overlap / max(1, sum(cand.values())) or 1e-9)
    brevity = min(0, 1 - len(reference) / len(candidate))
    return math.exp(brevity) * math.exp(sum(math.log(s) for s in scores) / n)

print("BLEU-3:", round(bleu(candidate, reference), 3))
print("BLEU-3 perfect:", round(bleu(reference, reference), 3))""",
    },
    "nlp-transformers": {
        "language": "Python",
        "code": """import numpy as np

def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

rng = np.random.default_rng(0)
tokens = rng.normal(size=(5, 8))
Wq, Wk, Wv = (rng.normal(size=(8, 8)) for _ in range(3))
Q, K, V = tokens @ Wq, tokens @ Wk, tokens @ Wv

mask = np.triu(np.ones((5, 5)), k=1).astype(bool)     # causal: no peeking ahead
scores = Q @ K.T / np.sqrt(8)
scores[mask] = -np.inf
weights = softmax(scores)
print("row sums:", weights.sum(axis=1).round(3))
print("first token attends only to itself:", round(weights[0, 0], 3))""",
    },
    "cv-images": {
        "language": "Python",
        "code": """import numpy as np

image = np.zeros((4, 4, 3), dtype=np.uint8)   # height x width x channels
image[1:3, 1:3] = [255, 0, 0]                 # a red square
print("shape (H, W, C):", image.shape)
print("pixel (1, 1):", image[1, 1].tolist())
gray = (image @ np.array([0.299, 0.587, 0.114])).round(0)
print("grayscale:\\n", gray)
print("normalised range:", (image / 255.0).min(), (image / 255.0).max())""",
    },
    "cv-convolution": {
        "language": "Python",
        "code": """import numpy as np

image = np.array([[0, 0, 1, 1, 0],
                  [0, 1, 1, 0, 0],
                  [1, 1, 0, 0, 0],
                  [0, 0, 0, 1, 1],
                  [0, 0, 1, 1, 0]], dtype=float)
sobel_x = np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]])

def conv2d(img, kernel):
    k = kernel.shape[0]
    out = np.zeros((img.shape[0] - k + 1, img.shape[1] - k + 1))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            out[i, j] = (img[i:i + k, j:j + k] * kernel).sum()
    return out

edges = conv2d(image, sobel_x)
print(edges)
print("each output sees a 3x3 receptive field")""",
    },
    "cv-augmentation": {
        "language": "Python",
        "code": """import numpy as np

rng = np.random.default_rng(0)
image = rng.random((8, 8))                  # stand-in grayscale image

def random_crop(img, size=6):
    top, left = rng.integers(0, img.shape[0] - size + 1, size=2)
    return img[top:top + size, left:left + size]

def color_jitter(img, factor=0.2):
    return np.clip(img * (1 + rng.uniform(-factor, factor)), 0, 1)

augmentations = {"flip": lambda im: im[:, ::-1], "crop": random_crop,
                 "rotate": np.rot90, "jitter": color_jitter}
for name, fn in augmentations.items():
    out = fn(image)
    print(f"{name:7s} -> shape {out.shape}, mean {out.mean():.3f}")""",
    },
    "cv-classification": {
        "language": "Python",
        "code": """import numpy as np
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(0)
images, labels = [], []
for label in (0, 1):
    for _ in range(100):
        img = rng.random((8, 8))
        img[slice(0, 2) if label == 0 else slice(6, 8), :] += 1.5   # bright band
        images.append(img.ravel())
        labels.append(label)
X, y = np.array(images), np.array(labels)
model = LogisticRegression(max_iter=1000).fit(X, y)
print("accuracy:", round(model.score(X, y), 3))
print("top pixel:", int(model.coef_[0].argmax()))""",
    },
    "cv-detection": {
        "language": "Python",
        "code": """def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area_a + area_b - inter)

def nms(boxes, scores, threshold=0.4):
    keep = []
    for index in sorted(range(len(boxes)), key=lambda i: scores[i], reverse=True):
        if all(iou(boxes[index], boxes[k]) < threshold for k in keep):
            keep.append(index)
    return keep

boxes = [[0, 0, 10, 10], [1, 1, 11, 11], [30, 30, 40, 40]]
scores = [0.9, 0.8, 0.7]
print("IoU of overlapping boxes:", round(iou(boxes[0], boxes[1]), 3))
print("kept after NMS:", nms(boxes, scores))""",
    },
    "cv-segmentation": {
        "language": "Python",
        "code": """import numpy as np

image = np.array([[0.1, 0.2, 0.8, 0.9],
                  [0.1, 0.7, 0.8, 0.2],
                  [0.9, 0.8, 0.1, 0.1],
                  [0.8, 0.1, 0.1, 0.2]])
mask = image > 0.5                       # threshold segmentation

def connected_components(mask):
    labels = np.zeros(mask.shape, dtype=int)
    current = 0
    for i in range(mask.shape[0]):
        for j in range(mask.shape[1]):
            if mask[i, j] and labels[i, j] == 0:
                current += 1
                stack = [(i, j)]
                while stack:
                    r, c = stack.pop()
                    if 0 <= r < mask.shape[0] and 0 <= c < mask.shape[1] and mask[r, c] and labels[r, c] == 0:
                        labels[r, c] = current
                        stack.extend([(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)])
    return labels

print(mask.astype(int))
print("objects found:", connected_components(mask).max())""",
    },
    "cv-transfer": {
        "language": "Python",
        "code": """import torch
import torch.nn as nn

backbone = nn.Sequential(nn.Conv2d(3, 8, 3), nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten())
for param in backbone.parameters():
    param.requires_grad = False                    # freeze pretrained features
classifier = nn.Linear(8, 4)                       # new head for 4 classes
model = nn.Sequential(backbone, classifier)

images = torch.randn(2, 3, 32, 32)
print("features:", backbone(images).shape)
print("logits:", model(images).shape)
print("trainable params:", sum(p.numel() for p in model.parameters() if p.requires_grad))""",
    },
    "cv-metrics": {
        "language": "Python",
        "code": """import numpy as np

def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union

truth = [[10, 10, 50, 50], [60, 10, 90, 40]]
pred = [[12, 12, 48, 48], [100, 100, 120, 120]]
matches = [max(iou(p, t) for t in truth) for p in pred]
print("IoU per prediction:", [round(m, 2) for m in matches])
print("precision@0.5:", round(np.mean([m > 0.5 for m in matches]), 2))
print("mean IoU:", round(np.mean(matches), 2))""",
    },
    "cv-video": {
        "language": "Python",
        "code": """import numpy as np

frames = np.zeros((6, 8, 8))
frames[2, 2:5, 2:5] = 1                      # object appears at frame 2
frames[3, 3:6, 3:6] = 1                      # and moves at frame 3
frames[4, 4:7, 4:7] = 1

diffs = np.abs(np.diff(frames, axis=0)).sum(axis=(1, 2))
print("motion energy per frame pair:", diffs.round(1))
print("most motion between frames:", int(diffs.argmax()), "and", int(diffs.argmax()) + 1)""",
    },
    "cv-pose": {
        "language": "Python",
        "code": """import numpy as np

heatmaps = {"nose": np.zeros((6, 6)), "shoulder": np.zeros((6, 6))}
heatmaps["nose"][1, 3] = 0.9
heatmaps["shoulder"][4, 2] = 0.8

def keypoints(heatmaps):
    return {name: tuple(int(v) for v in np.unravel_index(heatmap.argmax(), heatmap.shape))
            for name, heatmap in heatmaps.items()}

points = keypoints(heatmaps)
print("keypoints (row, col):", points)
print("bone length:", round(float(np.hypot(points["nose"][0] - points["shoulder"][0],
                                           points["nose"][1] - points["shoulder"][1])), 2))""",
    },
    "cv-ocr": {
        "language": "Python",
        "code": """import numpy as np

font = {  # 5x3 pixel templates
    "A": ["01110", "10001", "11111", "10001", "10001"],
    "B": ["11110", "10001", "11110", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "01111"],
}
templates = {ch: np.array([[int(c) for c in row] for row in rows]) for ch, rows in font.items()}
image = np.hstack([templates["A"], np.zeros((5, 1)), templates["B"]])   # "A B" with a gap

def segments(image):
    spans, start = [], None
    for i, ink in enumerate(list(image.any(axis=0)) + [False]):
        if ink and start is None:
            start = i
        elif not ink and start is not None:
            spans.append((start, i))
            start = None
    return spans

def read_glyphs(image):
    return "".join(max(templates, key=lambda ch: (templates[ch] * image[:, s:e]).sum())
                   for s, e in segments(image))

print("recognised:", read_glyphs(image))""",
    },
    "cv-ethical": {
        "language": "Python",
        "code": """import numpy as np

image = np.arange(64, dtype=float).reshape(8, 8)   # stand-in photo
face = (2, 2, 5, 5)                                # y1, x1, y2, x2

def blur_region(img, box, radius=1):
    y1, x1, y2, x2 = box
    out = img.copy()
    for y in range(y1, y2):
        for x in range(x1, x2):
            patch = img[max(0, y - radius):y + radius + 1, max(0, x - radius):x + radius + 1]
            out[y, x] = patch.mean()
    return out

redacted = blur_region(image, face)
region = (slice(face[0], face[2]), slice(face[1], face[3]))
print("face region changed:", not np.allclose(image[region], redacted[region]))
accuracy = {"group_a": 0.94, "group_b": 0.71}
print("accuracy gap between groups:", round(max(accuracy.values()) - min(accuracy.values()), 2))""",
    },
    "cv-yolo": {
        "language": "Python",
        "code": """import numpy as np

grid, anchors, classes = 4, 2, 3
raw = np.zeros((grid, grid, anchors, 5 + classes))
# one object in cell (row 2, col 1), anchor 0: tx, ty, tw, th, conf, class scores
raw[2, 1, 0] = [0.6, 0.4, 0.5, 0.3, 0.9, 0.0, 0.0, 0.95]

def decode(raw, conf_threshold=0.5):
    detections = []
    for row in range(grid):
        for col in range(grid):
            for anchor in range(anchors):
                tx, ty, tw, th, conf, *scores = raw[row, col, anchor]
                if conf < conf_threshold:
                    continue
                cx, cy = (col + tx) / grid, (row + ty) / grid
                w, h = tw ** 2, th ** 2
                box = [round(float(cx - w / 2), 3), round(float(cy - h / 2), 3),
                       round(float(cx + w / 2), 3), round(float(cy + h / 2), 3)]
                detections.append((box, round(float(conf * max(scores)), 3)))
    return detections

print(decode(raw))""",
    },
    "mm-vision-language": {
        "language": "Python",
        "code": """import torch
import torch.nn as nn

class VLModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.image_proj = nn.Linear(8, 16)
        self.text_proj = nn.Linear(8, 16)
        self.cross_attention = nn.MultiheadAttention(16, num_heads=4, batch_first=True)
        self.classifier = nn.Linear(16, 2)

    def forward(self, image, text):
        image = self.image_proj(image).unsqueeze(1)          # one image token
        text = self.text_proj(text)
        fused, _ = self.cross_attention(text, image, image)  # text attends to image
        return self.classifier(fused.mean(dim=1))

model = VLModel()
logits = model(torch.randn(2, 8), torch.randn(2, 7, 8))      # batch of 2
print("logits:", logits.shape)
print("params:", sum(p.numel() for p in model.parameters()))""",
    },
    "mm-clip": {
        "language": "Python",
        "code": """import torch
import torch.nn.functional as F

def clip_loss(image_emb, text_emb, temperature=0.07):
    image_emb = F.normalize(image_emb, dim=-1)
    text_emb = F.normalize(text_emb, dim=-1)
    logits = image_emb @ text_emb.T / temperature     # batch x batch similarities
    labels = torch.arange(len(image_emb))             # each image matches its caption
    return (F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels)) / 2

torch.manual_seed(0)
images = torch.randn(4, 16)
texts = images + 0.1 * torch.randn(4, 16)              # captions close to their images
print("matched loss:", round(clip_loss(images, texts).item(), 3))
print("shuffled loss:", round(clip_loss(images, texts[torch.randperm(4)]).item(), 3))""",
    },
    "mm-whisper": {
        "language": "Python",
        "code": """import numpy as np

def mel_filterbank(n_mels=16, n_fft=256, sample_rate=8000):
    def hz_to_mel(hz):
        return 2595 * np.log10(1 + hz / 700)

    def mel_to_hz(mel):
        return 700 * (10 ** (mel / 2595) - 1)

    points = mel_to_hz(np.linspace(hz_to_mel(0), hz_to_mel(sample_rate / 2), n_mels + 2))
    bins = np.floor((n_fft + 1) * points / sample_rate).astype(int)
    filters = np.zeros((n_mels, n_fft // 2 + 1))
    for m in range(1, n_mels + 1):
        left, centre, right = bins[m - 1], bins[m], bins[m + 1]
        for k in range(left, centre):
            filters[m - 1, k] = (k - left) / max(1, centre - left)
        for k in range(centre, right):
            filters[m - 1, k] = (right - k) / max(1, right - centre)
    return filters

audio = np.sin(2 * np.pi * 440 * np.arange(8000) / 8000)      # 1 s at 8 kHz
frame = audio[:256] * np.hanning(256)
mel = mel_filterbank() @ np.abs(np.fft.rfft(frame))
print("strongest mel band:", int(mel.argmax()))

def ctc_greedy(ids, blank=0):                    # collapse repeats, then drop blanks
    collapsed = [i for k, i in enumerate(ids) if k == 0 or i != ids[k - 1]]
    return [i for i in collapsed if i != blank]

print("transcript ids:", ctc_greedy([1, 1, 0, 2, 2, 0, 2, 1]))""",
    },
    "mm-document-intelligence": {
        "language": "Python",
        "code": """import re

# OCR output: text with bounding boxes (x1, y1, x2, y2)
words = [("INVOICE", (40, 20, 120, 40)), ("Total:", (40, 100, 90, 112)),
         ("$1,250.00", (100, 100, 170, 112)), ("Date:", (40, 60, 80, 72)),
         ("2024-03-15", (90, 60, 160, 72))]

def reading_order(words):
    return [text for text, _ in sorted(words, key=lambda item: (item[1][1], item[1][0]))]

def extract_fields(words):
    text = " ".join(reading_order(words))
    return {"total": re.search(r"\\$([\\d,]+\\.\\d{2})", text).group(1),
            "date": re.search(r"\\d{4}-\\d{2}-\\d{2}", text).group(0)}

print("reading order:", reading_order(words))
print("fields:", extract_fields(words))""",
    },
    "mm-vision-apis": {
        "language": "Python",
        "code": """import base64
import json

def build_request(image_bytes, prompt="Describe this image."):
    data_url = "data:image/png;base64," + base64.b64encode(image_bytes).decode()
    return {"model": "vision-model",
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": data_url}}]}]}

def parse_response(payload):
    return payload["choices"][0]["message"]["content"]

request = build_request(b"\\x89PNG fake image bytes")
response = {"choices": [{"message": {"content": "A small red square on white."}}]}
print(json.dumps(request)[:120], "...")
print("parsed:", parse_response(response))""",
    },
}
