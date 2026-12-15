"""Canonical teaching implementations keyed by concept slug.

These fill the Mentor's "complete implementation" section for concepts whose
own content module does not carry code. Each entry is small, correct and
directly explained line by line by the Mentor. Adding a concept here upgrades
its lesson without touching the lesson engine.
"""

from __future__ import annotations

from typing import Any

from app.coach.content.mentor_code_apps import IMPLEMENTATIONS as _APPS
from app.coach.content.mentor_code_core import IMPLEMENTATIONS as _CORE
from app.coach.content.mentor_code_cs import IMPLEMENTATIONS as _CS
from app.coach.content.mentor_code_langs import IMPLEMENTATIONS as _LANGS
from app.coach.content.mentor_code_ml import IMPLEMENTATIONS as _ML
from app.coach.content.mentor_code_proj_a import IMPLEMENTATIONS as _PROJ_A
from app.coach.content.mentor_code_proj_b import IMPLEMENTATIONS as _PROJ_B
from app.coach.content.mentor_code_ui import IMPLEMENTATIONS as _UI

_BASE: dict[str, dict[str, Any]] = {
    "python-decorators": {
        "language": "Python",
        "code": """import functools

def logged(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper

@logged
def add(a, b):
    return a + b

print(add(2, 3))""",
    },
    "python-generators": {
        "language": "Python",
        "code": """def batches(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]

for chunk in batches(list(range(7)), 3):
    print(chunk)""",
    },
    "python-async": {
        "language": "Python",
        "code": """import asyncio

async def fetch(name, delay):
    await asyncio.sleep(delay)
    return name

async def main():
    return await asyncio.gather(fetch("a", 0.2), fetch("b", 0.1))

print(asyncio.run(main()))""",
    },
    "ml-linear-regression": {
        "language": "Python",
        "code": """def fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return slope, my - slope * mx

def predict(model, x):
    slope, intercept = model
    return slope * x + intercept

model = fit([1, 2, 3, 4], [3, 5, 7, 9])
print(model, predict(model, 5))""",
    },
    "ml-logistic-regression": {
        "language": "Python",
        "code": """import math

def sigmoid(z):
    return 1 / (1 + math.exp(-z))

def step(w, x, y, lr):
    p = sigmoid(sum(wi * xi for wi, xi in zip(w, x)))
    return [wi - lr * (p - y) * xi for wi, xi in zip(w, x)]

w = [0.0, 0.0]
for _ in range(100):
    w = step(w, [1.0, 2.0], 1, 0.1)
print([round(v, 4) for v in w], round(sigmoid(sum(a * b for a, b in zip(w, [1.0, 2.0]))), 4))""",
    },
    "ml-kmeans": {
        "language": "Python",
        "code": """def assign(points, centroids):
    return [min(range(len(centroids)), key=lambda i: sum((a - b) ** 2 for a, b in zip(p, centroids[i])))
            for p in points]

def update(points, labels, k):
    return [[sum(p[d] for p, l in zip(points, labels) if l == i) / max(1, labels.count(i))
             for d in range(len(points[0]))] for i in range(k)]

points, centroids = [[0, 0], [10, 0], [1, 1]], [[0, 0], [9, 0]]
labels = assign(points, centroids)
print(labels, update(points, labels, 2))""",
    },
    "ml-evaluation-metrics": {
        "language": "Python",
        "code": """def metrics(actual, predicted):
    tp = sum(1 for a, p in zip(actual, predicted) if a == p == 1)
    fp = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 1)
    fn = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 0)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return round(precision, 3), round(recall, 3), round(f1, 3)

print(metrics([1, 0, 1, 1, 0], [1, 0, 0, 1, 1]))""",
    },
    "dl-backprop": {
        "language": "Python",
        "code": """import math

def sigmoid(z):
    return 1 / (1 + math.exp(-z))

def step(w, b, x, y, lr):
    p = sigmoid(sum(wi * xi for wi, xi in zip(w, x)) + b)
    dz = p - y                       # dL/dz for BCE + sigmoid
    return [wi - lr * dz * xi for wi, xi in zip(w, x)], b - lr * dz

w, b = [0.0, 0.0], 0.0
for _ in range(100):
    w, b = step(w, b, [1.0, -1.0], 1, 0.5)
print([round(v, 3) for v in w], round(b, 3))""",
    },
    "genai-embeddings": {
        "language": "Python",
        "code": """import math

def embed(text, dim=8):
    vector = [0.0] * dim
    for token in text.lower().split():
        vector[sum(ord(c) for c in token) % dim] += 1
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [round(v / norm, 3) for v in vector]

def cosine(a, b):
    return round(sum(x * y for x, y in zip(a, b)), 3)

print(cosine(embed("rag pipeline"), embed("rag system")))""",
    },
    "genai-prompt-engineering": {
        "language": "Python",
        "code": """def build_prompt(question, context, role="support assistant"):
    numbered = "\\n".join(f"[{i}] {c}" for i, c in enumerate(context, 1))
    return (f"You are a {role}. Use only the context.\\n\\n"
            f"Context:\\n{numbered}\\n\\nQuestion: {question}\\n"
            "If the context is insufficient, say so.")

print(build_prompt("What is the leave limit?",
                   ["Casual leave is 12 days.", "Sick leave is 10 days."]))""",
    },
    "genai-rag-architecture": {
        "language": "Python",
        "code": """def retrieve(query, chunks, k=2):
    terms = set(query.lower().split())
    scored = [(len(terms & set(chunk.lower().split())), chunk) for chunk in chunks]
    return [chunk for score, chunk in sorted(scored, reverse=True)[:k] if score]

def answer(query, chunks):
    hits = retrieve(query, chunks)
    if not hits:
        return "Not enough evidence.", []
    return " ".join(hits)[:120], hits

print(answer("leave limit", ["Casual leave is 12 days.", "Laptop policy is online."]))""",
    },
    "ag-agent-loop": {
        "language": "Python",
        "code": """def run_agent(question, tools, model, max_steps=3):
    history = [{"role": "user", "content": question}]
    for step in range(max_steps):
        action = model(history)
        if action["type"] == "final":
            return action["content"], step + 1
        result = tools[action["name"]](**action["arguments"])
        history.append({"role": "tool", "content": str(result)})
    return "Stopped: step budget", max_steps

def fake_model(history):
    if len(history) == 1:
        return {"type": "tool", "name": "add", "arguments": {"a": 2, "b": 3}}
    return {"type": "final", "content": f"The sum is {history[-1]['content']}"}

print(run_agent("2+3?", {"add": lambda a, b: a + b}, fake_model))""",
    },
    "nlp-tokenization": {
        "language": "Python",
        "code": """import re

def tokenize(text):
    return re.findall(r"[a-z0-9']+", text.lower())

print(tokenize("RAG isn't magic: retrieve, then generate."))""",
    },
    "ds-eda": {
        "language": "Python",
        "code": """import pandas as pd

def eda(rows):
    df = pd.DataFrame(rows)
    return {
        "shape": list(df.shape),
        "missing": df.isna().sum().to_dict(),
        "means": df.mean(numeric_only=True).round(2).to_dict(),
    }

print(eda([{"a": 1, "b": 2}, {"a": 3, "b": None}]))""",
    },
    "sql-window-functions": {
        "language": "SQL",
        "code": """CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer TEXT,
    amount REAL,
    created_at TEXT
);
INSERT INTO orders VALUES
    (1, 'Asha', 100, '2026-01-01'),
    (2, 'Asha', 250, '2026-01-02'),
    (3, 'Ravi', 300, '2026-01-03');

SELECT customer,
       amount,
       SUM(amount) OVER (PARTITION BY customer ORDER BY created_at) AS running_total,
       RANK() OVER (PARTITION BY customer ORDER BY amount DESC) AS amount_rank
FROM orders;""",
    },
    "be-fastapi-basics": {
        "language": "Python",
        "code": """from fastapi import FastAPI

app = FastAPI()

@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}""",
    },
}

# Hand-written entries win over the generated registries.
IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    **_CS,
    **_LANGS,
    **_UI,
    **_PROJ_A,
    **_PROJ_B,
    **_CORE,
    **_ML,
    **_APPS,
    **_BASE,
}
