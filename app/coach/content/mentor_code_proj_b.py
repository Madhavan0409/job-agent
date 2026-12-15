from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    "proj-semantic-search": {
        "language": "Python",
        "code": """import math
from collections import Counter

DOCS = [
    {"id": "d1", "team": "eng", "text": "vector database indexing for semantic search"},
    {"id": "d2", "team": "eng", "text": "embedding drift monitoring in production"},
    {"id": "d3", "team": "sales", "text": "pricing objection handling for search deals"},
    {"id": "d4", "team": "sales", "text": "semantic search demo script for prospects"},
]
QUERY, TEAM = "semantic search demo", "sales"

def tfidf_vectors(texts):
    df = Counter(term for text in texts for term in set(text.split()))
    n = len(texts)
    vectors = []
    for text in texts:
        counts = Counter(text.split())
        vec = {t: (1 + math.log(c)) * math.log((1 + n) / (1 + df[t])) for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors.append({t: v / norm for t, v in vec.items()})
    return vectors

filtered = [doc for doc in DOCS if doc["team"] == TEAM]
vectors = tfidf_vectors([doc["text"] for doc in filtered] + [QUERY])
query = vectors[-1]
ranked = sorted(((sum(w * query.get(t, 0.0) for t, w in vec.items()), doc)
                 for vec, doc in zip(vectors, filtered)),
                key=lambda pair: pair[0], reverse=True)
for score, doc in ranked:
    print(f"{doc['id']} score={score:.3f} :: {doc['text']}")""",
    },
    "proj-multi-agent-research": {
        "language": "Python",
        "code": """TOPIC = "small language model adoption"

def planner(topic):
    return [f"market drivers for {topic}", f"risks of {topic}"]

def researcher(question, corpus):
    facts = [fact for key, fact in corpus if key in question]
    return {"question": question, "facts": facts, "confidence": "high" if facts else "low"}

def writer(briefs):
    print("# Research brief")
    for brief in briefs:
        print(f"## {brief['question']} ({brief['confidence']} confidence)")
        for fact in brief["facts"]:
            print(f"- {fact}")
        if not brief["facts"]:
            print("- No evidence; flagged for follow-up.")

def critic(briefs):
    return [brief["question"] for brief in briefs if brief["confidence"] == "low"]

CORPUS = [
    ("market", "Cheaper inference is widening adoption."),
    ("market", "Open weights shorten procurement cycles."),
    ("risks", "Evaluation gaps hide regressions."),
]
questions = planner(TOPIC) + ["regulation of small models"]
briefs = [researcher(q, CORPUS) for q in questions]
writer(briefs)
print("follow-ups:", critic(briefs))""",
    },
    "proj-voice-assistant": {
        "language": "Python",
        "code": """FRAMES = [(0.02, "sil"), (0.81, "hello"), (0.65, "there"), (0.05, "sil"),
          (0.90, "book"), (0.72, "a"), (0.88, "room"), (0.03, "sil")]
VAD_THRESHOLD = 0.5

def vad(frames, threshold):
    segments, current = [], []
    for energy, token in frames:
        if energy >= threshold and token != "sil":
            current.append(token)
        elif current:
            segments.append(current)
            current = []
    if current:
        segments.append(current)
    return segments

def asr(segments):
    return [" ".join(tokens) for tokens in segments]

def route(text):
    if "book" in text:
        return "action", "create_booking"
    return "chat", "greeting"

def tts(text):
    return f"[speech] {text.strip().capitalize()}"

for segment in vad(FRAMES, VAD_THRESHOLD):
    text = asr([segment])[0]
    intent, action = route(text)
    print(f"heard={text!r} intent={intent} -> {tts(action)}")""",
    },
    "proj-production-saas": {
        "language": "Python",
        "code": """USAGE = {"tenant-a": 9, "tenant-b": 2}
QUOTA = {"tenant-a": 10, "tenant-b": 3}
REQUESTS = [("tenant-a", 1), ("tenant-a", 1), ("tenant-b", 1), ("tenant-b", 1), ("tenant-c", 1)]

def check(tenant, cost, usage, quota):
    if tenant not in quota:
        return False, "unknown tenant"
    used = usage.get(tenant, 0)  # always scoped to one tenant
    if used + cost > quota[tenant]:
        return False, f"quota exceeded ({used}/{quota[tenant]})"
    return True, "allowed"

def handle(tenant, cost, usage, quota):
    ok, reason = check(tenant, cost, usage, quota)
    if ok:
        usage[tenant] = usage.get(tenant, 0) + cost
    return f"{tenant:9} cost={cost} ok={ok!s:5} reason={reason:24} used={usage.get(tenant, 0)}"

for tenant, cost in REQUESTS:
    print(handle(tenant, cost, USAGE, QUOTA))
print("isolated usage:", USAGE)
print("tenant-b unaffected by tenant-a:", USAGE["tenant-b"] == 3)""",
    },
    "proj-rag-doc-assistant": {
        "language": "Python",
        "code": """CHUNKS = [
    {"id": "c1", "source": "handbook.md", "text": "Employees get 12 casual leave days."},
    {"id": "c2", "source": "handbook.md", "text": "Sick leave needs a note after 3 days."},
    {"id": "c3", "source": "it.md", "text": "Laptops are replaced every four years."},
]
STOPWORDS = {"how", "many", "do", "does", "the", "a", "an", "is", "are", "of", "to", "what"}

def terms(text):
    return {word.strip("?.,") for word in text.lower().split()} - STOPWORDS

def retrieve(question, chunks, k=2):
    query = terms(question)
    scored = [(len(query & terms(chunk["text"])), chunk) for chunk in chunks]
    hits = sorted(scored, key=lambda pair: pair[0], reverse=True)[:k]
    return [(score, chunk) for score, chunk in hits if score]

def answer(question, chunks):
    hits = retrieve(question, chunks)
    if not hits or hits[0][0] < 2:
        return "I don't have enough evidence to answer that.", []
    best = hits[0][0]
    kept = [(score, chunk) for score, chunk in hits if score * 2 >= best]
    body = " ".join(chunk["text"] for _, chunk in kept)
    citations = [f"[{i}] {chunk['source']}#{chunk['id']}" for i, (_, chunk) in enumerate(kept, 1)]
    return body, citations

for question in ["how many casual leave days do employees get?", "what is the wifi password?"]:
    body, citations = answer(question, CHUNKS)
    print(f"Q: {question}")
    print(f"A: {body}")
    print(f"   citations: {citations}")""",
    },
    "proj-resume-screening": {
        "language": "Python",
        "code": """JD = {"title": "ML Engineer", "required": {"python", "sql", "machine learning"},
      "nice": {"docker", "airflow"}}
RESUMES = [
    {"name": "Asha", "years": 4, "skills": {"python", "sql", "machine learning", "docker"}},
    {"name": "Ravi", "years": 1, "skills": {"python", "excel"}},
    {"name": "Meera", "years": 6, "skills": {"python", "sql", "airflow", "spark"}},
]

def screen(jd, resume):
    skills = resume["skills"]
    matched, missing = jd["required"] & skills, jd["required"] - skills
    bonus = jd["nice"] & skills
    score = (0.7 * len(matched) / len(jd["required"])
             + 0.2 * min(resume["years"] / 5, 1.0)
             + 0.1 * len(bonus) / len(jd["nice"]))
    evidence = [f"matched {sorted(matched)}"]
    if missing:
        evidence.append(f"missing {sorted(missing)}")
    if bonus:
        evidence.append(f"nice-to-have {sorted(bonus)}")
    return {"name": resume["name"], "score": round(score, 3),
            "evidence": evidence, "advance": len(matched) / len(jd["required"]) >= 0.66}

results = sorted((screen(JD, resume) for resume in RESUMES),
                 key=lambda row: row["score"], reverse=True)
for row in results:
    verdict = "ADVANCE" if row["advance"] else "HOLD"
    print(f"{verdict:7} {row['name']:6} score={row['score']} evidence={row['evidence']}")""",
    },
    "proj-support-chatbot": {
        "language": "Python",
        "code": """KB = [
    {"intent": "refund", "keywords": {"refund", "charged", "money"},
     "answer": "Refunds are processed within 5 business days."},
    {"intent": "shipping", "keywords": {"shipping", "tracking", "package"},
     "answer": "Track your package from the Orders page."},
]
ESCALATE_WORDS = {"lawyer", "fraud", "manager", "angry"}

def words(message):
    return {word.strip("?.,!") for word in message.lower().split()}

def classify(message):
    tokens = words(message)
    best, score = None, 0
    for entry in KB:
        overlap = len(tokens & entry["keywords"])
        if overlap > score:
            best, score = entry, overlap
    return best, score

def respond(message):
    tokens = words(message)
    if tokens & ESCALATE_WORDS:
        return "escalate", "Connecting you to a human agent."
    entry, score = classify(message)
    if entry is None:
        return "escalate", "I could not match this; handing off to a human."
    return "auto", entry["answer"]

for message in ["where is my package?", "I was charged twice",
                "this is fraud, call my manager", "do you sell shoes?"]:
    route, reply = respond(message)
    print(f"{route:8} | {message} -> {reply}")""",
    },
    "proj-ai-data-analyst": {
        "language": "Python",
        "code": """import sqlite3

SCHEMA = '''CREATE TABLE orders (id INTEGER, region TEXT, amount REAL, status TEXT);
INSERT INTO orders VALUES
  (1, 'north', 120.0, 'paid'), (2, 'north', 80.0, 'refunded'),
  (3, 'south', 200.0, 'paid'), (4, 'south', 50.0, 'paid'),
  (5, 'west', 300.0, 'paid');'''

def to_sql(question):
    q = question.lower()
    if "revenue" in q and "region" in q:
        return ("SELECT region, SUM(amount) AS revenue FROM orders "
                "WHERE status = 'paid' GROUP BY region ORDER BY revenue DESC")
    if "how many" in q and "order" in q:
        return "SELECT COUNT(*) AS orders FROM orders"
    return None

def ask(conn, question):
    sql = to_sql(question)
    if sql is None or not sql.lstrip().upper().startswith("SELECT"):
        return "read-only SELECT only; question not understood", []
    return sql, conn.execute(sql).fetchall()

conn = sqlite3.connect(":memory:")
conn.executescript(SCHEMA)
for question in ["total revenue by region", "how many orders?", "drop the orders table"]:
    sql, rows = ask(conn, question)
    print(f"Q: {question}")
    print(f"   SQL: {sql}")
    print(f"   rows: {rows}")""",
    },
    "proj-meeting-notes": {
        "language": "Python",
        "code": """TRANSCRIPT = '''Asha: We reviewed the launch checklist.
Ravi: I will fix the payment bug by Friday.
Asha: Action item: update the pricing page.
Meera: I'll draft the customer email tomorrow.
Ravi: The bug is tricky.
Asha: We decided to delay the launch to next week.'''

COMMITMENT = ("i will", "i'll", "action item")
DECISION = ("decided", "agreed", "approved")

def extract_due(text):
    for hint in ("today", "tomorrow", "friday", "next week"):
        if hint in text:
            return hint
    return "no date"

def summarize(transcript):
    actions, decisions = [], []
    for line in transcript.splitlines():
        speaker, _, text = line.partition(":")
        speaker, lowered = speaker.strip(), text.strip().lower()
        if any(word in lowered for word in DECISION):
            decisions.append((speaker, text.strip()))
        elif any(marker in lowered for marker in COMMITMENT):
            owner = "unassigned" if lowered.startswith("action item") else speaker
            actions.append({"owner": owner, "task": text.strip(), "due": extract_due(lowered)})
    return actions, decisions

actions, decisions = summarize(TRANSCRIPT)
print("action items:")
for item in actions:
    print(f"  - {item['owner']:10} | {item['task']} (due: {item['due']})")
print("decisions:")
for speaker, text in decisions:
    print(f"  - {speaker}: {text}")""",
    },
    "proj-ai-coding-assistant": {
        "language": "Python",
        "code": """TESTS = [((2, 3), 6), ((0, 5), 0), ((4, 4), 16)]

def run_tests(fn):
    failures = [(args, expected, fn(*args)) for args, expected in TESTS if fn(*args) != expected]
    return len(TESTS) - len(failures), failures

PATCHES = [
    '''def multiply(a, b):
    return a + b''',
    '''def multiply(a, b):
    return a * b''',
]

def apply_patch(patch):
    namespace = {}
    exec(patch, namespace)
    return namespace["multiply"]

for attempt, patch in enumerate(PATCHES, 1):
    fn = apply_patch(patch)
    passed, failures = run_tests(fn)
    print(f"attempt {attempt}: {passed}/{len(TESTS)} tests passed")
    if failures:
        print(f"  failures: {failures}")
        continue
    print("  accepted patch; stopping loop")
    break
else:
    print("no patch passed; escalate to human")""",
    },
    "proj-autonomous-job-agent": {
        "language": "Python",
        "code": """POSTINGS = [
    {"id": "j1", "title": "ML Engineer", "remote": True, "skills": {"python", "ml"}, "salary": 140},
    {"id": "j2", "title": "Data Engineer", "remote": False, "skills": {"python", "sql"}, "salary": 120},
    {"id": "j3", "title": "MLOps Engineer", "remote": True, "skills": {"python", "docker"}, "salary": 130},
]
PROFILE = {"skills": {"python", "ml", "sql"}, "remote_only": True, "min_salary": 125}
MAX_AUTO_APPLY = 1

def score(posting, profile):
    return len(posting["skills"] & profile["skills"]) * 10 + posting["salary"] / 100

def eligibility(posting, profile):
    reasons = []
    if profile["remote_only"] and not posting["remote"]:
        reasons.append("not remote")
    if posting["salary"] < profile["min_salary"]:
        reasons.append("below salary floor")
    if not posting["skills"] & profile["skills"]:
        reasons.append("no skill overlap")
    return reasons

def run(postings, profile):
    applied, pending, skipped = [], [], []
    for posting in sorted(postings, key=lambda p: score(p, profile), reverse=True):
        reasons = eligibility(posting, profile)
        if reasons:
            skipped.append((posting["id"], reasons))
        elif len(applied) < MAX_AUTO_APPLY:
            applied.append(posting["id"])
        else:
            pending.append(posting["id"])  # human approval gate
    return applied, pending, skipped

applied, pending, skipped = run(POSTINGS, PROFILE)
print("auto-applied:", applied)
print("awaiting approval:", pending)
print("skipped:", skipped)""",
    },
    "proj-enterprise-knowledge": {
        "language": "Python",
        "code": """USER = {"name": "Asha", "groups": {"sales"}}
DOCS = [
    {"id": "k1", "groups": {"sales"}, "text": "Q3 enterprise pricing was approved."},
    {"id": "k2", "groups": {"all"}, "text": "Pricing policy: discounts need manager approval."},
    {"id": "k3", "groups": {"hr"}, "text": "Compensation bands are confidential."},
    {"id": "k4", "groups": {"eng"}, "text": "Pricing service deploys on Tuesdays."},
]
QUERY = "pricing approval"

def allowed(doc, user):
    return bool(doc["groups"] & (user["groups"] | {"all"}))

def retrieve(query, docs, user):
    terms = set(query.lower().split())
    visible = [doc for doc in docs if allowed(doc, user)]
    scored = [(len(terms & set(doc["text"].lower().split())), doc) for doc in visible]
    hits = [doc for score, doc in sorted(scored, key=lambda pair: pair[0], reverse=True) if score]
    return hits, len(docs) - len(visible)

hits, hidden = retrieve(QUERY, DOCS, USER)
print(f"user={USER['name']} groups={sorted(USER['groups'])} query={QUERY!r}")
for doc in hits:
    print(f"  {doc['id']}: {doc['text']}")
print(f"hits={len(hits)} hidden_by_acl={hidden}")
print("all hits authorized:", all(allowed(doc, USER) for doc in hits))""",
    },
}
