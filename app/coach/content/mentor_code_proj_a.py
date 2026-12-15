from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    "proj-storytelling": {
        "language": "Python",
        "code": r"""def tell_story(project, evidence, limit=90):
    problem = project["problem"]
    approach = project["approach"]
    result = evidence.get("result")
    limitation = evidence.get("limitation")
    if result is None:
        return "I cannot claim a result: it was never measured."
    lines = [
        f"Problem: {problem}",
        f"Approach: {approach}",
        f"Result: {result}",
        f"Limitation: {limitation or 'not evaluated yet'}",
    ]
    story = " ".join(lines)
    return story[: limit * 6]

project = {"problem": "students lose notes across 12 PDFs",
           "approach": "chunk, embed, retrieve, cite"}
print(tell_story(project, {"result": "recall@3 = 0.67 on 15 labelled questions",
                           "limitation": "tables and scanned pages still fail"}))
print(tell_story(project, {}))""",
    },
    "proj-jolly-mady": {
        "language": "Python",
        "code": r"""import math
from collections import Counter

DOCS = {
    "leave-policy": "Casual leave is 12 days per year. Sick leave is 10 days. Leave must be approved by your manager.",
    "laptop-policy": "Laptops are replaced every three years. Report damage to IT within two days.",
}

def chunk(text, size=6, overlap=2):
    words = text.lower().split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step) if words[i:i + size]]

def embed(text):
    counts = Counter(text.lower().split())
    norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
    return {w: v / norm for w, v in counts.items()}

def cosine(a, b):
    return sum(v * b.get(w, 0.0) for w, v in a.items())

index = [(doc, i, c, embed(c)) for doc, text in DOCS.items() for i, c in enumerate(chunk(text))]

def ask(question, k=2, min_score=0.35):
    q = embed(question)
    ranked = sorted(((cosine(q, vec), doc, c) for doc, i, c, vec in index), reverse=True)[:k]
    hits = [(score, doc, c) for score, doc, c in ranked if score >= min_score]
    if not hits:
        return "I don't have enough evidence to answer.", []
    return hits[0][2], [doc for _, doc, _ in hits]

for question in ["how many casual leave days?", "how often are laptops replaced?", "what is the parking policy?"]:
    answer, sources = ask(question)
    print(f"Q: {question}\nA: {answer}\nSources: {sources}\n")""",
    },
    "proj-rag-qa": {
        "language": "Python",
        "code": r"""import math
import re
from collections import Counter

PASSAGES = [
    (1, "The warranty covers manufacturing defects for 24 months from purchase."),
    (2, "Water damage is not covered by the warranty."),
    (3, "To claim, email support with your order id and a photo of the defect."),
]

STOP = {"the", "is", "a", "an", "of", "to", "and", "by", "for", "with", "your", "i", "do", "how", "what", "in", "on"}

def tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]

def tfidf(docs):
    df = Counter(t for d in docs for t in set(d))
    n = len(docs)
    return [{t: math.log((n + 1) / (df[t] + 1)) for t in set(d)} for d in docs]

vectors = tfidf([tokens(p) for _, p in PASSAGES])

def answer(question, min_score=0.1):
    q = Counter(tokens(question))
    scores = [(sum(q[t] * w for t, w in vec.items()), page, text)
              for (page, text), vec in zip(PASSAGES, vectors)]
    score, page, text = max(scores)
    if score < min_score:
        return "I could not find that in the documents.", None
    sentence = max(re.split(r"(?<=\.)\s+", text), key=lambda s: len(set(tokens(s)) & set(q)))
    return sentence, page

for question in ["is water damage covered?", "how do i claim warranty?", "what is the refund policy?"]:
    text, page = answer(question)
    print(f"Q: {question}\nA: {text} [page {page}]\n")""",
    },
    "proj-powerbi": {
        "language": "Python",
        "code": r"""FACT = [
    {"date": "2026-01-01", "dept": "cardio", "patient": 1, "bed_days": 5},
    {"date": "2026-01-01", "dept": "cardio", "patient": 2, "bed_days": 3},
    {"date": "2026-01-02", "dept": "ortho", "patient": 3, "bed_days": 5},
    {"date": "2026-01-02", "dept": "ortho", "patient": 4, "bed_days": 4},
]
DIM_DEPT = {"cardio": {"name": "Cardiology", "beds": 8},
            "ortho": {"name": "Orthopaedics", "beds": 6}}
DAYS = 2

def occupancy(fact):
    bed_days = {}
    for row in fact:
        bed_days[row["dept"]] = bed_days.get(row["dept"], 0) + row["bed_days"]
    return {d: round(100 * bed_days[d] / (DIM_DEPT[d]["beds"] * DAYS), 1) for d in bed_days}

occ = occupancy(FACT)
for dept, pct in sorted(occ.items(), key=lambda kv: -kv[1]):
    print(f"{DIM_DEPT[dept]['name']:<14} {pct:>5}%")

source_total = sum(r["bed_days"] for r in FACT)
model_total = sum(round(occ[d] * DIM_DEPT[d]["beds"] * DAYS / 100) for d in occ)
print("source bed-days:", source_total, "| model check:", model_total, "| match:", model_total == source_total)
busiest = max(occ, key=occ.get)
print(f"decision: {DIM_DEPT[busiest]['name']} is the bottleneck; add a bed there first")""",
    },
    "proj-data-analysis": {
        "language": "Python",
        "code": r"""ROWS = [
    {"area": 50, "price": 120, "rooms": 2},
    {"area": 80, "price": 190, "rooms": 3},
    {"area": 120, "price": 260, "rooms": 4},
    {"area": 200, "price": 410, "rooms": 5},
    {"area": 70, "price": None, "rooms": 3},
]

def mean(xs):
    return sum(xs) / len(xs)

def median(xs):
    xs = sorted(xs)
    mid = len(xs) // 2
    return xs[mid] if len(xs) % 2 else (xs[mid - 1] + xs[mid]) / 2

prices = [r["price"] for r in ROWS if r["price"] is not None]
missing = sum(1 for r in ROWS if r["price"] is None)
print("rows:", len(ROWS), "| missing price:", missing)
print("price mean:", round(mean(prices)), "| median:", round(median(prices)))
print("max price is", round(max(prices) / median(prices), 2), "x the median -> check skew before trusting the mean")

cheap = [r for r in ROWS if r["price"] is not None and r["price"] < median(prices)]
rich = [r for r in ROWS if r["price"] is not None and r["price"] >= median(prices)]
print("mean area cheap:", mean([r["area"] for r in cheap]), "| expensive:", mean([r["area"] for r in rich]))
print("decision: impute the missing price with the median, not the mean")""",
    },
    "proj-spam-classifier": {
        "language": "Python",
        "code": r"""import math
from collections import Counter

TRAIN = [
    ("win a free prize now", 1),
    ("free money click the link", 1),
    ("meeting notes for monday", 0),
    ("please review the attached notes", 0),
    ("claim your prize today", 1),
    ("project deadline is friday", 0),
]
TEST = [("free prize click", 1), ("meeting notes attached", 0), ("claim your free money", 1), ("please review notes", 0)]

def train(rows):
    counts, totals, prior = {0: Counter(), 1: Counter()}, {0: 0, 1: 0}, Counter()
    for text, label in rows:
        prior[label] += 1
        for word in text.split():
            counts[label][word] += 1
            totals[label] += 1
    return counts, totals, prior, len(set(counts[0]) | set(counts[1]))

def spam_score(text, model):
    counts, totals, prior, vocab = model
    logp = {}
    for label in (0, 1):
        logp[label] = math.log(prior[label] / sum(prior.values()))
        for word in text.split():
            logp[label] += math.log((counts[label][word] + 1) / (totals[label] + vocab))
    diff = max(-50, min(50, logp[0] - logp[1]))
    return 1 / (1 + math.exp(diff))

model = train(TRAIN)
for text, label in TEST:
    score = spam_score(text, model)
    print(f"{score:.3f} predicted={int(score >= 0.5)} actual={label}  {text!r}")
tp = sum(1 for t, y in TEST if spam_score(t, model) >= 0.5 and y == 1)
fp = sum(1 for t, y in TEST if spam_score(t, model) >= 0.5 and y == 0)
fn = sum(1 for t, y in TEST if spam_score(t, model) < 0.5 and y == 1)
print(f"precision={tp / max(1, tp + fp):.2f} recall={tp / max(1, tp + fn):.2f}")""",
    },
    "proj-house-price": {
        "language": "Python",
        "code": r"""AREAS = [50, 80, 120, 200, 70]
PRICES = [120, 190, 260, 410, 150]

def fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return slope, my - slope * mx

def predict(model, x):
    return model[0] * x + model[1]

def mae(actual, predicted):
    return sum(abs(a - p) for a, p in zip(actual, predicted)) / len(actual)

model = fit(AREAS, PRICES)
baseline = [sum(PRICES) / len(PRICES)] * len(PRICES)
fitted = [predict(model, x) for x in AREAS]
print("slope, intercept:", round(model[0], 2), round(model[1], 2))
print("baseline MAE:", round(mae(PRICES, baseline), 1), "| model MAE:", round(mae(PRICES, fitted), 1))
print("residuals:", {x: round(p - y, 1) for x, y, p in zip(AREAS, PRICES, fitted)})
print("price for 150 sqm:", round(predict(model, 150), 1))""",
    },
    "proj-churn": {
        "language": "Python",
        "code": r"""CUSTOMERS = [
    {"id": 1, "tenure": 1, "usage": 2, "churned": 1},
    {"id": 2, "tenure": 2, "usage": 3, "churned": 1},
    {"id": 3, "tenure": 8, "usage": 9, "churned": 0},
    {"id": 4, "tenure": 9, "usage": 8, "churned": 0},
    {"id": 5, "tenure": 3, "usage": 2, "churned": 0},
    {"id": 6, "tenure": 7, "usage": 10, "churned": 1},
]

def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))

def kmeans(points, k=2, rounds=10):
    centroids = [points[0], max(points)]
    for _ in range(rounds):
        labels = [min(range(k), key=lambda i: dist(p, centroids[i])) for p in points]
        centroids = [[sum(p[d] for p, l in zip(points, labels) if l == i) / max(1, labels.count(i))
                      for d in range(len(points[0]))] for i in range(k)]
    return labels, centroids

points = [(c["tenure"], c["usage"]) for c in CUSTOMERS]
labels, centroids = kmeans(points)
segments = []
for i in range(2):
    members = [c for c, label in zip(CUSTOMERS, labels) if label == i]
    rate = round(sum(c["churned"] for c in members) / len(members), 2)
    segments.append((rate, i, len(members)))
    print(f"segment {i}: centroid={[round(v, 1) for v in centroids[i]]} size={len(members)} churn_rate={rate}")

risk, index, size = max(segments)
print(f"action: target segment {index} ({size} customers, churn {risk:.0%}) with a retention offer")""",
    },
    "proj-sentiment-app": {
        "language": "Python",
        "code": r"""LEXICON = {"love": 2, "great": 2, "good": 1, "fine": 1, "slow": -1, "bad": -2, "hate": -2, "broken": -2}
NEGATORS = {"not", "never", "no"}

def analyze(text):
    words = text.lower().replace(",", "").replace(".", "").split()
    score, hits, negate = 0, [], False
    for word in words:
        if word in NEGATORS:
            negate = True
            continue
        value = LEXICON.get(word, 0)
        if value:
            value = -value if negate else value
            score += value
            hits.append(f"{word}{' (negated)' if negate else ''}")
            negate = False
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    confidence = min(0.95, 0.5 + abs(score) * 0.15)
    return label, round(confidence, 2), hits

for review in ["I love this app", "it is not good", "delivery was slow but support was great", "it is fine"]:
    label, confidence, hits = analyze(review)
    flag = " -> ask a human" if confidence < 0.7 else ""
    print(f"{review!r}: {label} {confidence} via {hits}{flag}")""",
    },
    "proj-resume-parser": {
        "language": "Python",
        "code": r"""import re

RESUME = "\n".join([
    "Asha Rao",
    "asha.rao@example.com | +91 98765 43210",
    "Experience: 4 years as a data analyst at Acme.",
    "Skills: Python, SQL, Pandas, Power BI",
    "Education: BCA, 2020",
])

FIELDS = {
    "email": (r"[\w.+-]+@[\w-]+\.[\w.]+", 0.95),
    "phone": (r"\+\d{2} \d{5} \d{5}", 0.9),
    "years": (r"(\d+)\s+years", 0.7),
    "skills": (r"Skills:\s*(.+)", 0.8),
}

def parse(text):
    found = {}
    for name, (pattern, confidence) in FIELDS.items():
        match = re.search(pattern, text)
        value = match.group(1) if match and match.groups() else (match.group(0) if match else None)
        found[name] = {"value": value, "confidence": confidence if match else 0.0}
    return found

parsed = parse(RESUME)
for name, result in parsed.items():
    print(f"{name:<7} {str(result['value']):<30} confidence={result['confidence']}")
EXPECTED = {"email": "asha.rao@example.com", "phone": "+91 98765 43210", "years": "4"}
correct = sum(parsed[k]["value"] == v for k, v in EXPECTED.items())
print(f"field accuracy: {correct}/{len(EXPECTED)}")
print("needs a human:", [n for n, r in parsed.items() if r["value"] is None] or "none")""",
    },
    "proj-pdf-qa": {
        "language": "Python",
        "code": r"""import re

PAGES = {
    1: "The internship runs for 12 weeks. Interns receive a monthly stipend.",
    2: "Stipend payments are made on the last working day of the month. Travel is reimbursed separately.",
    3: "Applications close on 30 June. Scanned certificates are accepted as PDF.",
}

def sentence_chunks(pages):
    return [(page, s) for page, text in pages.items() for s in re.split(r"(?<=\.)\s+", text) if s]

CHUNKS = sentence_chunks(PAGES)

def retrieve(question, k=2):
    terms = set(re.findall(r"[a-z0-9]+", question.lower()))
    scored = [(len(terms & set(re.findall(r"[a-z0-9]+", text.lower()))), page, text) for page, text in CHUNKS]
    return sorted(scored, reverse=True)[:k]

def answer(question, min_overlap=2):
    hits = [h for h in retrieve(question) if h[0] >= min_overlap]
    if not hits:
        return "No evidence in the document.", None
    return hits[0][2], hits[0][1]

for question, expected in [("When are stipend payments made?", 2), ("How long is the internship?", 1), ("Is there a gym?", None)]:
    text, page = answer(question)
    hit = page == expected if expected else page is None
    print(f"Q: {question}\nA: {text} [page {page}]\nretrieval correct: {hit}\n")""",
    },
    "proj-chat-memory": {
        "language": "Python",
        "code": r"""import re

HISTORY = [
    "user: hi, i'm Asha",
    "user: i'm preparing for interviews",
    "user: my target role is data analyst",
    "assistant: noted",
    "user: can you quiz me on sql joins?",
    "assistant: sure, inner join returns matching rows",
]

def extract_slots(history):
    slots = {"name": None, "goal": None}
    for turn in history:
        name = re.search(r"i'm (\w+)$", turn)
        goal = re.search(r"target role is ([\w ]+)", turn)
        slots["name"] = name.group(1) if name else slots["name"]
        slots["goal"] = goal.group(1) if goal else slots["goal"]
    return slots

def build_context(history, slots, window=3, budget=30):
    head = [f"slots: {slots}", f"summary: {len(history) - window} older turns condensed"]
    kept, tokens = [], sum(len(line.split()) for line in head)
    for turn in reversed(history[-window:]):
        if tokens + len(turn.split()) > budget:
            break
        kept.insert(0, turn)
        tokens += len(turn.split())
    return head + kept

def recall(history, query):
    terms = set(query.lower().split())
    return max(history, key=lambda t: len(terms & set(t.lower().split())))

slots = extract_slots(HISTORY)
print("context sent to the model:")
print("\n".join(build_context(HISTORY, slots)))
print(f"\ngoal survived trimming: {slots['goal']!r}")
print("recall for 'which turn covered sql joins?':", recall(HISTORY, "which turn covered sql joins?"))""",
    },
    "proj-sql-assistant": {
        "language": "Python",
        "code": r"""import re
import sqlite3

SCHEMA = ("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, city TEXT);"
          "CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);"
          "INSERT INTO customers VALUES (1, 'Asha', 'Bengaluru'), (2, 'Ravi', 'Mumbai'), (3, 'Meera', 'Bengaluru');"
          "INSERT INTO orders VALUES (1, 1, 250), (2, 1, 100), (3, 2, 400), (4, 3, 50);")
DB = sqlite3.connect(":memory:")
DB.executescript(SCHEMA)
ALLOWED = {"customers", "orders"}

def to_sql(question):
    q = question.lower()
    if "revenue" in q or "amount" in q:
        found = re.search(r"top (\d+)", q)
        limit = int(found.group(1)) if found else 5
        return ("SELECT c.name, SUM(o.amount) AS revenue FROM customers c "
                f"JOIN orders o ON o.customer_id = c.id GROUP BY c.name ORDER BY revenue DESC LIMIT {limit}")
    if "customer" in q:
        return "SELECT id, name, city FROM customers LIMIT 10"
    return None

def validate(sql):
    if not sql or not sql.strip().lower().startswith("select"):
        return False, "only SELECT is allowed"
    if ";" in sql.strip().rstrip(";"):
        return False, "single statement only"
    tables = set(re.findall(r"(?:from|join)\s+(\w+)", sql.lower()))
    if not tables <= ALLOWED:
        return False, f"table not allowed: {sorted(tables - ALLOWED)}"
    return True, "ok"

for question in ["top 2 customers by revenue", "list customers", "drop the orders table"]:
    sql = to_sql(question)
    ok, reason = validate(sql)
    print(f"Q: {question}\nSQL: {sql}\nvalid: {ok} ({reason})")
    if ok:
        print("rows:", DB.execute(sql).fetchmany(10))
    print()""",
    },
}
