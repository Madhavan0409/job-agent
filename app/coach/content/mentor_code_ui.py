"""Teaching implementations for UI, mobile, game, RL and speech concepts.

Every snippet is runnable Python: framework ideas (HTML/CSS/React, Android,
iOS, engines) are demonstrated with tiny pure-Python analogues, and the real
framework snippet is printed as a labelled string where it helps.

Skips: none. All 47 slugs in these tracks are covered and verified.
"""

from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    "fe-html-semantics": {
        "language": "Python",
        "code": """class Node:
    def __init__(self, tag, text="", children=None):
        self.tag, self.text = tag, text
        self.children = children or []

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()

doc = Node("body", children=[
    Node("header", children=[Node("h1", "Portfolio")]),
    Node("main", children=[Node("p", "Projects"), Node("p", "Contact")]),
    Node("footer", children=[Node("small", "(c) 2026")]),
])

for node in doc.walk():
    if node.tag in {"h1", "p"}:
        print(f"<{node.tag}>{node.text}</{node.tag}>")

print("real markup: <header><h1>Portfolio</h1></header><main>...</main>")""",
    },
    "fe-css-box-model": {
        "language": "Python",
        "code": """def outer_width(content, padding, border, margin, box_sizing="content-box"):
    if box_sizing == "border-box":
        return content + margin
    return content + 2 * padding + 2 * border + margin

for sizing in ("content-box", "border-box"):
    width = outer_width(300, padding=16, border=2, margin=8, box_sizing=sizing)
    print(sizing, "->", width, "px total")""",
    },
    "fe-css-flexbox": {
        "language": "Python",
        "code": """def distribute(items, container=600, gap=10):
    free = container - gap * (len(items) - 1) - sum(i["basis"] for i in items)
    grow_total = sum(i["grow"] for i in items) or 1
    return [(i["name"], round(i["basis"] + max(0, free) * i["grow"] / grow_total))
            for i in items]

items = [{"name": "sidebar", "basis": 100, "grow": 0},
         {"name": "main", "basis": 200, "grow": 2},
         {"name": "aside", "basis": 200, "grow": 1}]
print("600px:", distribute(items))
print("400px:", distribute(items, container=400))""",
    },
    "fe-css-grid": {
        "language": "Python",
        "code": """def resolve(template, width=900, gap=20):
    space = width - gap * (len(template) - 1)
    fixed = sum(t for t in template if isinstance(t, int))
    frs = sum(t for t in template if not isinstance(t, int))
    return [t if isinstance(t, int) else round((space - fixed) * t / frs, 1)
            for t in template]

print("200px + 1fr + 2fr:", resolve([200, 1.0, 2.0]))
print("three equal columns:", resolve([1.0, 1.0, 1.0]))""",
    },
    "fe-responsive": {
        "language": "Python",
        "code": """def clamp(value, lo, hi):
    return max(lo, min(value, hi))

def columns(width):
    if width < 480:
        return 1
    if width < 900:
        return 2
    return 4

for width in (320, 768, 1440):
    font = clamp(14 + width / 100, 16, 22)
    print(width, "px ->", columns(width), "columns, font", round(font, 1))""",
    },
    "fe-accessibility": {
        "language": "Python",
        "code": """def luminance(hex_color):
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

def contrast(fg, bg):
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return round((a + 0.05) / (b + 0.05), 2)

for fg, bg in [("#1f2937", "#ffffff"), ("#9ca3af", "#ffffff"), ("#ffffff", "#2563eb")]:
    ratio = contrast(fg, bg)
    print(fg, "on", bg, "->", ratio, "AA" if ratio >= 4.5 else "fail")""",
    },
    "fe-react-state": {
        "language": "Python",
        "code": """def reducer(state, action):
    if action["type"] == "add":
        return {**state, "items": [*state["items"], action["item"]]}
    if action["type"] == "remove":
        items = [i for i in state["items"] if i != action["item"]]
        return {**state, "items": items}
    return state

state = {"items": []}
history = [state]
for action in ({"type": "add", "item": "milk"}, {"type": "add", "item": "eggs"},
               {"type": "remove", "item": "milk"}):
    state = reducer(state, action)
    history.append(state)

print("final:", state)
print("snapshots:", len(history), "| distinct:", len({str(s) for s in history}))""",
    },
    "fe-react-effects": {
        "language": "Python",
        "code": """def run_effects(renders, effect, deps):
    previous, log = None, []
    for render, props in enumerate(renders):
        current = [props[d] for d in deps]
        if current != previous:
            log.append(("run", render, tuple(current)))
            effect(props)
            previous = current
        else:
            log.append(("skip", render, tuple(current)))
    return log

events = []
renders = [{"room": "general"}, {"room": "general"}, {"room": "random"}]
log = run_effects(renders, lambda p: events.append(f"subscribe({p['room']})"), deps=["room"])
for entry in log:
    print(entry)
print("effects fired:", events)""",
    },
    "fe-performance": {
        "language": "Python",
        "code": """def visible_range(scroll, viewport, row_height, total):
    start = max(0, scroll // row_height)
    end = min(total, start + viewport // row_height + 1)
    return start, end

total, row_height, viewport = 10_000, 32, 640
for scroll in (0, 3200):
    start, end = visible_range(scroll, viewport, row_height, total)
    print(f"scroll={scroll}: rows {start}-{end} -> {end - start} nodes instead of {total}")""",
    },
    "fe-bundlers": {
        "language": "Python",
        "code": """graph = {
    "entry": ["app", "styles"],
    "app": ["utils"],
    "utils": [],
    "unused-widget": ["heavy-lib"],
    "heavy-lib": [],
    "styles": [],
}

def reachable(root, graph):
    seen, stack = set(), [root]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(graph.get(node, []))
    return seen

kept = reachable("entry", graph)
print("kept in bundle:", sorted(kept))
print("tree-shaken:", sorted(set(graph) - kept))""",
    },
    "fe-http-cache": {
        "language": "Python",
        "code": """def is_fresh(age, cache_control):
    directives = dict(d.strip().split("=") for d in cache_control.split(",") if "=" in d)
    return age < int(directives.get("max-age", 0))

entries = [("/app.js", 100, "public, max-age=600"),
           ("/api/me", 30, "private, max-age=0"),
           ("/logo.png", 900, "public, max-age=86400")]
for url, age, header in entries:
    print(url, "fresh" if is_fresh(age, header) else "revalidate")""",
    },
    "fe-cors": {
        "language": "Python",
        "code": """def cors_headers(origin, allowed, method="GET"):
    permitted = origin in allowed
    return {
        "Access-Control-Allow-Origin": origin if permitted else "null",
        "Access-Control-Allow-Methods": "GET, POST" if method in {"GET", "POST"} else "GET",
        "Vary": "Origin",
    }

allowed = {"https://app.example.com"}
for origin in ("https://app.example.com", "https://evil.example.com"):
    headers = cors_headers(origin, allowed)
    print(origin, "->", headers["Access-Control-Allow-Origin"])
print("preflight POST:", cors_headers("https://app.example.com", allowed, "POST"))""",
    },
    "fe-security-xss": {
        "language": "Python",
        "code": """def escape(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace('"', "&quot;"))

payload = '<img src=x onerror="steal()">'
safe = escape(payload)
print("raw :", payload)
print("safe:", safe)
print("still contains a tag:", "<img" in safe)""",
    },
    "fe-forms": {
        "language": "Python",
        "code": """import re

def validate(data):
    errors = {}
    email = data.get("email", "")
    if email.count("@") != 1 or not re.match("[^@]+@[^@]+[.][^@]+", email):
        errors["email"] = "Enter a valid email"
    if len(data.get("password", "")) < 8:
        errors["password"] = "Use at least 8 characters"
    if data.get("password") != data.get("confirm"):
        errors["confirm"] = "Passwords do not match"
    return errors

for form in ({"email": "a@b.com", "password": "secret123", "confirm": "secret123"},
             {"email": "nope", "password": "short", "confirm": "other"}):
    print(form["email"], "->", validate(form) or "valid")""",
    },
    "fe-testing": {
        "language": "Python",
        "code": """def add(a, b):
    return a + b

def expect_equal(actual, expected):
    assert actual == expected, f"{actual} != {expected}"

def run_tests(cases):
    results = []
    for name, test in cases.items():
        try:
            test()
            results.append((name, "pass"))
        except AssertionError:
            results.append((name, "fail"))
    return results

cases = {
    "sum positives": lambda: expect_equal(add(2, 3), 5),
    "sum negatives": lambda: expect_equal(add(-2, -3), -5),
    "intentional failure": lambda: expect_equal(add(2, 2), 5),
}
for name, status in run_tests(cases):
    print(status.upper(), name)""",
    },
    "fe-design-systems": {
        "language": "Python",
        "code": """tokens = {"color.primary": "#2563eb", "space.sm": 8, "radius.md": 6}

def button(variant):
    return {
        "background": tokens["color.primary"] if variant == "primary" else "transparent",
        "padding": tokens["space.sm"],
        "border-radius": tokens["radius.md"],
    }

print("primary:", button("primary"))
print("ghost:  ", button("ghost"))
tokens["color.primary"] = "#0ea5e9"
print("after token change:", button("primary"))""",
    },
    "fe-api-integration": {
        "language": "Python",
        "code": """import json

responses = [("error", 500), ("error", 503), ("ok", '{"items": [1, 2, 3]}')]

def call_api(responses, retries=3):
    for attempt, (status, body) in enumerate(responses[:retries], 1):
        print(f"attempt {attempt}: {status}")
        if status == "ok":
            return json.loads(body), attempt
    return None, retries

data, attempts = call_api(responses)
print("data:", data, "after", attempts, "attempts")""",
    },
    "fe-chat-streaming": {
        "language": "Python",
        "code": """def parse_sse(lines):
    events = []
    for line in lines:
        if line.startswith("data: "):
            payload = line[len("data: "):]
            if payload == "[DONE]":
                break
            events.append(payload)
    return events

stream = ["data: Hel", "data: lo ", "data: world", "data: [DONE]", "data: ignored"]
text = ""
for token in parse_sse(stream):
    text += token
    print("render:", repr(text))""",
    },
    "fe-file-uploads": {
        "language": "Python",
        "code": """def chunks(data, size):
    for start in range(0, len(data), size):
        yield start, data[start:start + size]

payload = b"x" * 10
uploaded = {}
for offset, chunk in chunks(payload, 4):
    uploaded[offset] = len(chunk)
    done = sum(uploaded.values())
    print(f"chunk at {offset}: {done}/{len(payload)} bytes ({done / len(payload):.0%})")""",
    },
    "mob-android-lifecycle": {
        "language": "Python",
        "code": """transitions = {
    "created": {"started", "destroyed"},
    "started": {"resumed", "stopped"},
    "resumed": {"paused"},
    "paused": {"resumed", "stopped"},
    "stopped": {"started", "destroyed"},
    "destroyed": set(),
}

def walk(events):
    state, log = "created", ["created"]
    for event in events:
        if event not in transitions[state]:
            log.append(f"invalid:{event}")
            break
        state = event
        log.append(state)
    return log

print(walk(["started", "resumed", "paused", "stopped", "started", "resumed"]))
print(walk(["resumed"]))""",
    },
    "mob-android-compose": {
        "language": "Python",
        "code": """def screen(count):
    return {"type": "Column", "children": [
        {"type": "Text", "text": f"Count: {count}"},
        {"type": "Button", "text": "Increment"},
    ]}

def render(node, depth=0):
    label = node["type"] + (f"({node['text']})" if "text" in node else "")
    print("  " * depth + label)
    for child in node.get("children", []):
        render(child, depth + 1)

count = 0
for _ in range(2):
    count += 1
    print(f"-- state count={count} -> recompose")
    render(screen(count))

print("Kotlin: @Composable fun Screen(count: Int) { Text(\\"Count: $count\\") }")""",
    },
    "mob-kotlin-coroutines": {
        "language": "Python",
        "code": """def job(name, steps):
    try:
        for step in range(steps):
            yield f"{name}:{step}"
    finally:
        print(f"{name} cancelled, cleanup ran")

def run(jobs, limit):
    queue, produced = list(jobs), 0
    while queue and produced < limit:
        current = queue.pop(0)
        try:
            print(next(current))
            produced += 1
            queue.append(current)
        except StopIteration:
            pass
    for current in queue:
        current.close()

run([job("download", 3), job("upload", 3)], limit=5)""",
    },
    "mob-ios-swiftui": {
        "language": "Python",
        "code": """class State:
    def __init__(self, value):
        self.value = value
    def set(self, value):
        changed = value != self.value
        self.value = value
        return changed

class ToggleView:
    def __init__(self):
        self.is_on = State(False)
        self.renders = 0
    def body(self):
        self.renders += 1
        return f"Toggle(isOn: {self.is_on.value})"
    def tap(self):
        if self.is_on.set(not self.is_on.value):
            print("re-render ->", self.body())
        else:
            print("no change, no re-render")

view = ToggleView()
print("first ->", view.body())
view.tap()
view.tap()
print("renders:", view.renders)""",
    },
    "mob-ios-lifecycle": {
        "language": "Python",
        "code": """events = ["launch", "foreground", "appear", "disappear",
          "background", "foreground", "appear", "terminate"]
state = "unattached"
for event in events:
    if event == "launch":
        state = "inactive"
    elif event == "foreground" and state in {"inactive", "background"}:
        state = "active"
    elif event == "background":
        state = "background"
    elif event == "appear" and state == "active":
        state = "visible"
    elif event == "disappear":
        state = "active"
    elif event == "terminate":
        state = "terminated"
    print(f"{event:10} -> {state}")""",
    },
    "mob-react-native": {
        "language": "Python",
        "code": """def resolve_style(*styles):
    flat = {}
    for style in styles:
        flat.update({k: v for k, v in style.items() if v is not None})
    return flat

base = {"padding": 12, "flexDirection": "row"}
override = {"backgroundColor": "#eee", "padding": None}
print("merged:", resolve_style(base, override))

def shadow(platform):
    if platform == "ios":
        return {"shadowColor": "#000", "shadowOpacity": 0.2}
    return {"elevation": 4}

for name in ("ios", "android"):
    print(name, shadow(name))""",
    },
    "mob-flutter": {
        "language": "Python",
        "code": """class Element:
    def __init__(self, key, label):
        self.key, self.label = key, label
        self.state = 0

def reconcile(old, new_keys):
    by_key = {element.key: element for element in old}
    result = []
    for key in new_keys:
        if key in by_key:
            result.append(by_key[key])          # key preserves state
        else:
            result.append(Element(key, f"widget-{key}"))
    return result

old = [Element("a", "A"), Element("b", "B")]
old[0].state = 42
new = reconcile(old, ["b", "a", "c"])
print([(element.key, element.state) for element in new])""",
    },
    "mob-mobile-storage": {
        "language": "Python",
        "code": """class Preferences:
    def __init__(self):
        self.memory = {}
        self.disk = {}
    def put(self, key, value):
        self.memory[key] = value
    def flush(self):
        self.disk.update(self.memory)
        print("flushed to disk:", sorted(self.disk))
    def get(self, key):
        return self.memory.get(key, self.disk.get(key))

prefs = Preferences()
prefs.put("theme", "dark")
prefs.put("token", "abc123")
prefs.flush()
print("theme:", prefs.get("theme"))""",
    },
    "mob-mobile-networking": {
        "language": "Python",
        "code": """def backoff(attempt, base=0.5, cap=4.0):
    return min(cap, base * 2 ** attempt)

print("retry delays:", [backoff(i) for i in range(5)])

queue = ["POST /like", "POST /comment"]
while queue:
    request = queue.pop(0)
    print("sent:", request, "| still queued:", len(queue))
print("offline queue drained")""",
    },
    "mob-mobile-permissions": {
        "language": "Python",
        "code": """def decide(granted_before, user_grants, denied_once):
    if granted_before or user_grants:
        return "granted"
    if denied_once:
        return "permanently denied - open settings"
    return "ask again with rationale"

cases = [("camera", True, True, False),
         ("location", False, True, False),
         ("microphone", False, False, False),
         ("contacts", False, False, True)]
for name, before, grants, denied in cases:
    print(name, "->", decide(before, grants, denied))""",
    },
    "mob-mobile-performance": {
        "language": "Python",
        "code": """frames_ms = [12, 18, 14, 22, 16, 31, 11, 17]
budget = 1000 / 60
dropped = [frame for frame in frames_ms if frame > budget]
print(f"budget per frame: {budget:.2f} ms")
print(f"dropped: {len(dropped)} of {len(frames_ms)} frames ({len(dropped) / len(frames_ms):.0%})")
print("worst frame:", max(frames_ms), "ms")""",
    },
    "mob-app-release": {
        "language": "Python",
        "code": """def bump(version, kind):
    major, minor, patch = map(int, version.split("."))
    if kind == "major":
        return f"{major + 1}.0.0"
    if kind == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"

def rollout(version, crash_rate, threshold=0.01):
    return "halt" if crash_rate > threshold else f"roll out {version}"

current = "2.4.1"
for kind in ("patch", "minor", "major"):
    print(kind, current, "->", bump(current, kind))

print(rollout("2.4.1", 0.003))
print(rollout("2.4.2", 0.02))""",
    },
    "gd-loop": {
        "language": "Python",
        "code": """dt = 1 / 60
frame_times = [0.020, 0.012, 0.033, 0.016]
accumulator, updates = 0.0, 0
for frame in frame_times:
    accumulator += frame
    while accumulator >= dt:
        updates += 1
        accumulator -= dt
print("fixed updates:", updates, "| leftover:", round(accumulator, 4))""",
    },
    "gd-ecs": {
        "language": "Python",
        "code": """from collections import defaultdict

class World:
    def __init__(self):
        self.entities = defaultdict(dict)
    def add(self, entity, component, **data):
        self.entities[entity][component] = data
    def query(self, *components):
        return [e for e, comps in self.entities.items()
                if all(c in comps for c in components)]

world = World()
world.add(1, "position", x=0, y=0)
world.add(1, "velocity", dx=1, dy=2)
world.add(2, "position", x=5, y=5)
world.add(2, "health", hp=10)
world.add(3, "position", x=1, y=1)
world.add(3, "velocity", dx=-1, dy=0)

for entity in world.query("position", "velocity"):
    position = world.entities[entity]["position"]
    velocity = world.entities[entity]["velocity"]
    position["x"] += velocity["dx"]
    position["y"] += velocity["dy"]
    print(entity, position)""",
    },
    "gd-physics": {
        "language": "Python",
        "code": """def overlap(a, b):
    return (a["x"] < b["x"] + b["w"] and a["x"] + a["w"] > b["x"] and
            a["y"] < b["y"] + b["h"] and a["y"] + a["h"] > b["y"])

player = {"x": 10, "y": 10, "w": 20, "h": 20, "vx": 3}
wall = {"x": 40, "y": 0, "w": 10, "h": 100}
for _ in range(5):
    player["x"] += player["vx"]
    if overlap(player, wall):
        player["x"] = wall["x"] - player["w"]
        player["vx"] = 0
    print("x:", player["x"], "vx:", player["vx"])""",
    },
    "gd-rendering": {
        "language": "Python",
        "code": """sprites = [
    {"name": "sky", "z": 0},
    {"name": "player", "z": 10},
    {"name": "tree", "z": 5},
    {"name": "hud", "z": 100},
    {"name": "cloud", "z": 2},
]
for sprite in sorted(sprites, key=lambda s: s["z"]):
    print(f"draw {sprite['name']:8} z={sprite['z']}")""",
    },
    "gd-input": {
        "language": "Python",
        "code": """grounded_frames = [True, True, False, False, False, True]
jump_pressed = {2, 4}
buffer = coyote = 0
max_buffer, max_coyote = 4, 3
for i, grounded in enumerate(grounded_frames):
    buffer = max_buffer if i in jump_pressed else max(0, buffer - 1)
    coyote = max_coyote if grounded else max(0, coyote - 1)
    if buffer and coyote:
        print(f"frame {i}: jump fires (buffered={buffer}, coyote={coyote})")
        buffer = coyote = 0
print("input handled without dropping the second jump")""",
    },
    "gd-optimization": {
        "language": "Python",
        "code": """class Pool:
    def __init__(self, factory, size):
        self.free = [factory(i) for i in range(size)]
        self.active = []
    def acquire(self):
        obj = self.free.pop() if self.free else None
        if obj:
            self.active.append(obj)
        return obj
    def release(self, obj):
        self.active.remove(obj)
        self.free.append(obj)

pool = Pool(lambda i: {"id": i, "alive": False}, 3)
bullets = [pool.acquire() for _ in range(4)]
print("spawned:", bullets)
pool.release(bullets[0])
print("reused:", pool.acquire(), "| free:", len(pool.free), "active:", len(pool.active))""",
    },
    "rl-mdp": {
        "language": "Python",
        "code": """states = ["A", "B", "C", "D"]
reward = {"D": 1.0}
transitions = {"A": [("B", 1.0)],
               "B": [("C", 0.8), ("A", 0.2)],
               "C": [("D", 0.6), ("B", 0.4)],
               "D": [("D", 1.0)]}

values = {s: 0.0 for s in states}
gamma = 0.9
for _ in range(30):
    values = {s: sum(p * (reward.get(nxt, 0) + gamma * values[nxt])
                     for nxt, p in transitions[s]) for s in states}
print({s: round(v, 3) for s, v in values.items()})""",
    },
    "rl-q-learning": {
        "language": "Python",
        "code": """import random

random.seed(0)
size, goal = 4, (3, 3)
moves = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
q = {(x, y, a): 0.0 for x in range(size) for y in range(size) for a in moves}
alpha, gamma, epsilon = 0.5, 0.9, 0.1

def step(state, action):
    dx, dy = moves[action]
    nxt = (min(size - 1, max(0, state[0] + dx)), min(size - 1, max(0, state[1] + dy)))
    return nxt, (1.0 if nxt == goal else -0.01)

for _ in range(200):
    state = (0, 0)
    for _ in range(30):
        if state == goal:
            break
        if random.random() < epsilon:
            action = random.choice(list(moves))
        else:
            action = max(moves, key=lambda a: q[(*state, a)])
        nxt, reward = step(state, action)
        best = max(q[(*nxt, a)] for a in moves)
        q[(*state, action)] += alpha * (reward + gamma * best - q[(*state, action)])
        state = nxt

positions = [(0, 0), (2, 2), (3, 3)]
print("greedy policy:", [(p, max(moves, key=lambda a: q[(*p, a)])) for p in positions])""",
    },
    "rl-dqn": {
        "language": "Python",
        "code": """import random

random.seed(1)
goal, gamma, lr, epsilon = 4, 0.9, 0.5, 0.5
actions = (-1, 1)
q = {(s, a): 0.0 for s in range(goal + 1) for a in actions}   # network stand-in
target, replay = dict(q), []

def env(state, action):
    nxt = min(goal, max(0, state + action))
    return nxt, (1.0 if nxt == goal else 0.0), nxt == goal

state = 0
for step in range(300):
    action = random.choice(actions) if random.random() < epsilon else max(actions, key=lambda a: q[(state, a)])
    nxt, reward, done = env(state, action)
    replay.append((state, action, reward, nxt, done))
    if len(replay) > 50:
        replay.pop(0)
    state = 0 if done else nxt
    for s, a, r, ns, d in random.sample(replay, min(4, len(replay))):
        value = r if d else r + gamma * max(target[(ns, na)] for na in actions)
        q[(s, a)] += lr * (value - q[(s, a)])    # replay update
    if step % 25 == 24:
        target = dict(q)                       # sync target network

print("Q at start:", {a: round(q[(0, a)], 3) for a in actions})
print("Q near goal:", {a: round(q[(3, a)], 3) for a in actions})""",
    },
    "rl-policy-gradient": {
        "language": "Python",
        "code": """import math
import random

random.seed(2)
arm_rewards = [0.2, 0.5, 1.0]
theta = [0.0, 0.0, 0.0]
lr = 0.3

def softmax(logits):
    top = max(logits)
    exps = [math.exp(z - top) for z in logits]
    total = sum(exps)
    return [e / total for e in exps]

for episode in range(200):
    probs = softmax(theta)
    arm = random.choices(range(3), weights=probs)[0]
    reward = arm_rewards[arm] + random.gauss(0, 0.1)
    for i in range(3):
        grad = (1 - probs[i]) if i == arm else -probs[i]
        theta[i] += lr * reward * grad          # REINFORCE
    if episode % 50 == 49:
        print(episode + 1, [round(p, 3) for p in softmax(theta)])

print("best arm:", max(range(3), key=lambda i: softmax(theta)[i]))""",
    },
    "rl-actor-critic-ppo": {
        "language": "Python",
        "code": """def surrogate(ratio, advantage, epsilon=0.2):
    unclipped = ratio * advantage
    clipped = max(min(ratio, 1 + epsilon), 1 - epsilon) * advantage
    return min(unclipped, clipped), unclipped, clipped

for ratio, advantage in [(1.0, 1.0), (1.5, 1.0), (0.5, -1.0), (1.5, -1.0), (0.5, 1.0)]:
    loss, raw, clipped = surrogate(ratio, advantage)
    print(f"ratio={ratio} adv={advantage:+.1f} raw={raw:+.2f} "
          f"clipped={clipped:+.2f} -> {loss:+.2f}")""",
    },
    "rl-rlhf": {
        "language": "Python",
        "code": """import math

pairs = [("good answer", "bad answer"), ("helpful", "rude"), ("concise", "rambling")]
scores = {"good answer": 0.8, "bad answer": 0.1, "helpful": 0.6,
          "rude": 0.0, "concise": 0.4, "rambling": 0.2}

def log_sigmoid(x):
    return -math.log(1 + math.exp(-x)) if x > -30 else x

total = 0.0
for chosen, rejected in pairs:
    margin = scores[chosen] - scores[rejected]
    loss = -log_sigmoid(margin)
    total += loss
    print(f"{chosen} > {rejected}: margin={margin:.2f} loss={loss:.3f}")
print("mean Bradley-Terry loss:", round(total / len(pairs), 3))""",
    },
    "speech-asr": {
        "language": "Python",
        "code": """def ctc_greedy(logits, blank=0):
    best = [max(range(len(frame)), key=frame.__getitem__) for frame in logits]
    collapsed, previous = [], None
    for token in best:
        if token != previous:
            collapsed.append(token)
        previous = token
    return [token for token in collapsed if token != blank]

vocab = {0: "_", 1: "h", 2: "e", 3: "l", 4: "o"}
logits = [
    [0, 5, 0, 0, 0],   # h
    [0, 0, 5, 0, 0],   # e
    [0, 0, 0, 5, 0],   # l
    [5, 0, 0, 0, 0],   # blank
    [0, 0, 0, 5, 0],   # l
    [0, 0, 0, 0, 5],   # o
]
tokens = ctc_greedy(logits)
print("tokens:", tokens)
print("text:", "".join(vocab[t] for t in tokens))""",
    },
    "speech-tts": {
        "language": "Python",
        "code": """DIGITS = {"0": "zero", "2": "two", "5": "five"}

def normalize(text):
    words = []
    for token in text.split():
        if token.isdigit():
            words.extend(DIGITS.get(ch, ch) for ch in token)
        else:
            words.append(token)
    return " ".join(words)

def estimate_ms(text, ms_per_phoneme=70):
    return len(text.replace(" ", "")) * ms_per_phoneme

spoken = normalize("room 250")
print("normalized:", spoken)
print("estimated duration:", estimate_ms(spoken), "ms")""",
    },
    "speech-vad": {
        "language": "Python",
        "code": """frames = [0.01, 0.02, 0.05, 0.30, 0.42, 0.25, 0.03, 0.02, 0.01]
threshold, hangover = 0.1, 2
speech, remaining = [], 0
for i, energy in enumerate(frames):
    if energy > threshold:
        remaining = hangover
    elif remaining:
        remaining -= 1
    if energy > threshold or remaining:
        speech.append(i)
print("speech frames:", speech)
print("coverage:", f"{len(speech)}/{len(frames)}")""",
    },
    "speech-audio-embeddings": {
        "language": "Python",
        "code": """import math

def frames(samples, size=4):
    return [samples[i:i + size] for i in range(0, len(samples), size)]

def frame_embedding(frame):
    return [round(sum(frame) / len(frame), 3), round(max(frame), 3),
            round(frame[0], 3), round(frame[-1], 3)]

def pool(embeddings):
    return [round(sum(column) / len(embeddings), 3) for column in zip(*embeddings)]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))
    return round(dot / norm, 3) if norm else 0.0

wave_a = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
wave_b = list(reversed(wave_a))
emb_a = pool([frame_embedding(f) for f in frames(wave_a)])
emb_b = pool([frame_embedding(f) for f in frames(wave_b)])
print("embedding:", emb_a)
print("similarity:", cosine(emb_a, emb_b))""",
    },
}
