"""Deep-topic blueprints, batch CP: DOM events, fetch, TypeScript erasure and generics.

Six full-depth entries for JavaScript curriculum topics that had none: the
DOM and events, fetch and HTTP in the browser, TypeScript's erased types,
TypeScript generics, React's rendering model and React hooks. Each follows
the hand-written format - the mechanism, real trade-offs, a runnable Python
analogue with its exact output, a debugging case, five answered follow-ups,
a spoken answer and a project drill grounded in this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "js-dom": {
        "depth": "full",
        "intro": (
            "In one sentence: the DOM is a live tree of nodes, and an event is a message that walks from the "
            "node that fired it up through its ancestors - which is why one listener on a parent can serve "
            "every child. This topic goes past the definition: the tree, the event path, delegation, the "
            "security difference between textContent and innerHTML, a runnable model of all of it and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "The Document Object Model is the browser's in-memory tree for a page: every element is a node "
            "with a parent, children and attributes, and JavaScript reads and mutates that tree to change "
            "what the user sees. Events are objects dispatched at a target node; by default they bubble from "
            "the target up through its ancestors, invoking each listener registered for that event type. "
            "`querySelector` finds descendants by CSS selector, `closest` walks upward from a node, and "
            "`textContent` sets text while `innerHTML` parses a string into elements."
        ),
        "why": (
            "Because the tree is shared state between markup and code: nothing changes on screen unless a "
            "node changes. Bubbling explains why a click on a nested span still reaches a handler on the "
            "table, why delegation keeps working for rows created later, and why stopping propagation "
            "changes behaviour. Parsing explains the security boundary: an untrusted string assigned to "
            "innerHTML becomes elements with live attributes - including event handlers - while the same "
            "string assigned to textContent stays inert text."
        ),
        "where": [
            "A click handler delegated to a table of results",
            "Rendering user text safely in a comment or profile page",
            "Form submit handlers that confirm before sending",
            "Dynamic lists where rows are created and removed",
            "Countdowns and character counters that update on a timer or input",
            "Any browser extension or dashboard that mutates the page",
        ],
        "how": [
            "The browser parses HTML into a tree: document -> elements -> text nodes, each child with a parent pointer.",
            "`querySelector`/`querySelectorAll` walk the tree depth-first and match CSS selectors.",
            "An event is created at a target and dispatched: capture phase root -> target, then target, then bubble phase target -> root.",
            "`addEventListener(type, handler)` on an ancestor receives events from every descendant that bubbles.",
            "`event.target` is where it started; `event.currentTarget` is the node whose listener is running.",
            "`closest(selector)` starts at the target and walks up, which turns any inner click into the meaningful row or button.",
            "Reads that force layout (offsetHeight, getBoundingClientRect) followed by writes cause layout thrashing: batch all reads, then all writes.",
            "`textContent` creates a text node; `innerHTML` parses markup into elements, so untrusted input must never reach it without sanitising.",
        ],
        "tradeoffs": [
            "Delegation: one listener and it survives dynamic children, but the handler becomes a selector switch and per-node state is awkward.",
            "Direct listeners: simple and local, but one per node and they die with the node - or leak if the node is removed without removing the listener.",
            "`innerHTML`: concise and supports markup, but it parses and executes - the classic XSS door.",
            "`textContent`: always safe, but it cannot render formatting; build elements explicitly when you need structure.",
            "Batching DOM writes: fewer layouts, but more code and a stale-read risk if you cache a measurement too long.",
            "Capture phase: sees events before children and works for non-bubbling cases, but it is less intuitive and easy to overuse.",
        ],
        "architecture": [
            "document -> element tree -> text nodes (the live model)",
            "event dispatch: capture path -> target -> bubble path",
            "listener registry per node: type -> handler list",
            "delegation: one ancestor listener + closest(selector) resolves the target at dispatch time",
            "markup parsing: HTML string -> nodes (innerHTML) versus string -> one text node (textContent)",
        ],
        "worked_example": (
            "A click lands on the text inside a `<button data-copy>` inside a `<td>` inside a `<tr>`. The "
            "capture path is body -> table -> tr -> td -> button; then the bubble path runs in reverse. A "
            "delegated listener on body sees the event last, but `event.target` is still the text node or the "
            "button, and `closest('[data-copy]')` walks up to the button regardless of how deep the click "
            "started. A row listener added on the tr fires before the body listener because the tr is closer "
            "on the bubble path. Separately, assigning `<img src=x onerror=...>` with innerHTML creates an img "
            "element whose onerror attribute exists; assigning it with textContent creates a text node that "
            "renders the characters and does nothing."
        ),
        "skeleton": """class Node:
    # TODO: tag, attrs, children, parent
    # TODO: append, matches(selector), closest(selector)
    # TODO: text_content() and inner_html()
    ...

# TODO: build a small table, delegate one click listener on the root
# TODO: show bubbling and the innerHTML vs textContent difference
""",
        "implementation": '''from html import escape
from html.parser import HTMLParser


class Node:
    def __init__(self, tag, **attrs):
        self.tag = tag
        self.attrs = attrs
        self.children = []
        self.parent = None
        self.text = ""
        self.listeners = []

    def append(self, child):
        child.parent = self
        self.children.append(child)
        return child

    def text_node(self, text):
        node = Node("#text")
        node.text = text
        return self.append(node)

    def matches(self, selector):
        if selector.startswith("["):
            key, _, value = selector[1:-1].partition("=")
            if key not in self.attrs:
                return False
            return not value or str(self.attrs[key]) == value.strip('"')
        return self.tag == selector

    def closest(self, selector):
        node = self
        while node is not None:
            if node.matches(selector):
                return node
            node = node.parent
        return None

    def query_selector_all(self, selector):
        found = []
        for child in self.children:
            if child.matches(selector):
                found.append(child)
            found.extend(child.query_selector_all(selector))
        return found

    def text_content(self):
        if self.tag == "#text":
            return self.text
        return "".join(child.text_content() for child in self.children)

    def inner_html(self):
        if self.tag == "#text":
            return self.text
        return "".join(child.inner_html() for child in self.children)

    def add_event_listener(self, type_, handler):
        self.listeners.append((type_, handler))


class Event:
    def __init__(self, type_, target, bubbles=True):
        self.type = type_
        self.target = target
        self.bubbles = bubbles
        self.current_target = None
        self.default_prevented = False

    def prevent_default(self):
        self.default_prevented = True


def dispatch(event):
    node = event.target
    while node is not None:
        event.current_target = node
        for type_, handler in list(node.listeners):
            if type_ == event.type:
                handler(event)
        if not event.bubbles:
            break
        node = node.parent
    return event


root = Node("body")
table = root.append(Node("table"))
for job in ("Backend Intern", "Data Analyst"):
    row = table.append(Node("tr"))
    cell = row.append(Node("td"))
    cell.text_node(job)
    button = cell.append(Node("button", **{"data-copy": job}))
    button.text_node("Copy")

log = []


def on_root_click(event):
    button = event.target.closest("[data-copy]")
    log.append(("delegated", button.attrs["data-copy"] if button else "ignored"))


root.add_event_listener("click", on_root_click)
buttons = root.query_selector_all("[data-copy]")
dispatch(Event("click", buttons[1]))
print("delegated:", log)
print("root listeners:", len(root.listeners), "| button listeners:", sum(len(b.listeners) for b in buttons))

row = buttons[0].closest("tr")
row.add_event_listener(
    "click", lambda event: log.append(("row saw", event.target.tag, "via", event.current_target.tag))
)
dispatch(Event("click", buttons[0]))
print("last two:", log[-2:])


class Builder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = Node("#fragment")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, **dict(attrs))
        self.stack[-1].append(node)
        if tag not in {"img", "br", "input"}:
            self.stack.append(node)

    def handle_endtag(self, tag):
        if len(self.stack) > 1 and self.stack[-1].tag == tag:
            self.stack.pop()

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].text_node(data)


def set_inner_html(container, markup):
    container.children = []
    builder = Builder()
    builder.feed(markup)
    for child in builder.root.children:
        container.append(child)


def set_text_content(container, text):
    container.children = []
    container.text_node(text)


def describe(node, depth=0):
    pad = "  " * depth
    if node.tag == "#text":
        return f"{pad}#text {node.text!r}"
    lines = [f"{pad}<{node.tag}> {node.attrs}"]
    for child in node.children:
        lines.append(describe(child, depth + 1))
    return "\\n".join(lines)


host = Node("div")
payload = '<img src=x onerror="steal()">'
set_inner_html(host, payload)
print("innerHTML:")
print(describe(host))
set_text_content(host, payload)
print("textContent:")
print(describe(host))
print("escaped markup:", escape(payload))''',
        "line_notes": [
            "Each node keeps a parent pointer - that single field is what makes closest and bubbling possible.",
            "`matches` handles one attribute selector and one tag selector; a real engine parses a full selector grammar.",
            "`closest` starts at the node itself, so a click on the button and a click on its text both resolve to the button.",
            "`dispatch` walks the path target -> root, which is exactly the bubble phase; the capture phase is the same path reversed.",
            "`event.currentTarget` changes at every step while `event.target` never does - that is the difference the row log shows.",
            "The delegated listener lives on root only: two buttons, one listener, and new buttons would work without re-binding.",
            "`set_inner_html` uses the real HTML parser, so an img with an onerror attribute really becomes an element node.",
            "`set_text_content` can only ever create a text node - there is no parsing step to abuse.",
        ],
        "expected_output": """delegated: [('delegated', 'Data Analyst')]
root listeners: 1 | button listeners: 0
last two: [('row saw', 'button', 'via', 'tr'), ('delegated', 'Backend Intern')]
innerHTML:
<div> {}
  <img> {'src': 'x', 'onerror': 'steal()'}
textContent:
<div> {}
  #text '<img src=x onerror="steal()">'
escaped markup: &lt;img src=x onerror=&quot;steal()&quot;&gt;""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The copy button works when you click its label but not when you click the icon you just added "
            "inside it. Diagnose before changing anything: log `event.target.tagName` and "
            "`event.target.outerHTML` inside the handler. You will see the icon, not the button - the handler "
            "checked `event.target.matches('button')`, which is only true when the click starts on the button "
            "itself. The fix is `event.target.closest('button[data-copy]')`, which walks up from whatever was "
            "clicked. A second variant of the same bug: rows re-rendered in a loop each add a new listener, so "
            "one click logs three times - count the listeners or log an incrementing id, then move to a single "
            "delegated listener on a stable ancestor. Do not fix either by adding a listener to the icon: the "
            "next nested element breaks it again."
        ),
        "followups": [
            {
                "q": "What is the difference between bubbling and capturing?",
                "a": "Capture runs from the root down to the target before the target's own listeners; bubble runs from the target back up. `addEventListener` uses bubble by default; pass `true` or `{capture: true}` for capture. Delegation usually uses bubble because the ancestor sees the event after the target's own handlers. Some events do not bubble at all - focus and blur - which is why focusin and focusout exist.",
            },
            {
                "q": "Why does delegation survive rows added later?",
                "a": "Because the listener is attached to an ancestor that already exists, not to the row. When a new row is clicked, the event bubbles through the ancestor like any other, and `closest(selector)` resolves against the live tree at dispatch time. Nothing has to be re-bound after rendering - that is the main reason frameworks and vanilla tables both use it.",
            },
            {
                "q": "textContent vs innerHTML - when is each correct?",
                "a": "textContent is correct whenever the content is data: it creates one text node, so no markup is parsed and no handler can execute. innerHTML is only for markup you trust or have sanitised - a template you control, not a comment or a name from an API. If you need structure from data, create elements and set textContent on them. The rule is: data goes in as text, markup goes in as markup, and the two never mix.",
            },
            {
                "q": "preventDefault vs stopPropagation?",
                "a": "`preventDefault` cancels the browser's default action for the event - following a link, submitting a form, checking a checkbox - and is visible as `event.defaultPrevented`. `stopPropagation` stops the event from travelling to further nodes (or `stopImmediatePropagation` to further listeners on the same node); it does not cancel the default action. They are independent: a handler can call neither, either or both.",
            },
            {
                "q": "When is delegation the wrong choice?",
                "a": "When the event does not bubble and you rely on bubbles; when each node has its own state or expensive setup that a switch would obscure; when the ancestor receives events from unrelated subtrees and the handler becomes a large conditional; or when you need capture-specific ordering. For a handful of static buttons, direct listeners are clearer. Delegation is a scaling tool, not a rule.",
            },
        ],
        "spoken_answer": (
            "The DOM is the live tree the browser renders from, and JavaScript changes the page by mutating "
            "that tree. Events are dispatched at a target and bubble up through its ancestors, so a listener "
            "on a parent sees clicks from every child - that is delegation, and it keeps working when rows are "
            "added later. `event.target` is the origin, `event.currentTarget` is where the listener runs, and "
            "`closest` walks from the target to the element you actually care about. The other half is safety: "
            "textContent creates a text node, while innerHTML parses a string into elements, so untrusted "
            "input assigned to innerHTML can create an image with an onerror handler. I batch DOM reads and "
            "writes to avoid layout thrashing, and I delegate on a stable ancestor instead of re-binding "
            "listeners after every render."
        ),
        "project_drill": [
            {
                "q": "app/api/static/app.js:2-15 listens for clicks on document and resolves the button with `event.target.closest('[data-copy]')`. Why delegate here instead of binding each button?",
                "a": "The copy buttons are rendered per job row and pages re-render; a listener on document survives all of that with one registration. `closest` handles clicks on the label or any icon inside the button. The handler also returns early when there is no match, so unrelated clicks cost one selector check. app/api/templates/job_detail.html:163 is the matching button: `<button ... data-copy=\"{{ job.url }}\">Copy URL</button>`.",
            },
            {
                "q": "app/api/static/app.js:9-11 saves `target.textContent`, writes 'Copied', then restores it after 1200 ms. Why textContent and not innerHTML?",
                "a": "The label is data, not markup, and textContent cannot parse anything - even if a future label contained angle brackets it would render as text. innerHTML here would be an unnecessary parser invocation and a habit that becomes an XSS bug the day the value stops being a constant. The saved original also shows the read-before-write pattern: read once, write, restore.",
            },
            {
                "q": "app/api/static/app.js:17-23 handles submit on document and reads `form.getAttribute('data-confirm')`. Why does that work with bubbling?",
                "a": "Submit bubbles from the form to document, so one listener covers every form. `event.target` is the form that submitted, and `event.preventDefault()` cancels its navigation when the user declines the confirm. The `data-confirm` attribute keeps the message with the markup instead of hard-coding each form in JavaScript. session.html:149 and base.html:34 use the same attribute.",
            },
            {
                "q": "app/coach/static/coach.js:6-23 uses `document.querySelectorAll('[data-countdown]')` and attaches a listener per node instead of delegating. Why is that reasonable?",
                "a": "There is no event to delegate - the timer is driven by setTimeout, not by user events - and each node carries its own remaining value and interval. A per-node closure is the simplest way to keep that state. Delegation only applies to events; timers are a different mechanism. The cost to note is that nothing clears these timers if the nodes are replaced.",
            },
            {
                "q": "app/coach/static/coach.js:52-60 derives the counter text from `target.value.trim().length` on every input. What would the innerHTML version of this code look like, and why is it worse?",
                "a": "It would build a string like `node.innerHTML = '<b>' + len + '</b> characters'` on every keystroke. That re-parses markup constantly, destroys and recreates the child nodes (losing any state or selection), and would embed user-influenced content if the count or label ever came from input. Setting textContent on a stable node updates one text node and keeps the element identity - the same reason React avoids raw innerHTML.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then click the first button instead of the second and explain the log. "
            "Then change `closest('[data-copy]')` to `matches('[data-copy]')` and explain why the delegated "
            "handler now ignores clicks on the button's text node. Finally assign the payload with innerHTML "
            "and describe what a browser would do with the img element that the tree now contains."
        ),
        "common_errors": [
            "Checking `event.target` instead of `event.target.closest(selector)` - breaks on nested elements.",
            "Assigning untrusted strings to innerHTML - the classic XSS bug.",
            "Adding a listener inside a render loop, so every re-render stacks another one.",
            "Reading layout properties inside a write loop - layout thrashing.",
            "Assuming all events bubble - focus, blur, mouseenter and load do not.",
            "Removing a node from the DOM but keeping references and listeners - a memory leak.",
        ],
        "modifications": [
            "Add a capture-phase listener that logs before the target listener, and compare the order.",
            "Call `stopPropagation` in the row handler and show that the root listener no longer fires.",
            "Dispatch a `bubbles=False` event and show that only the target's listeners run.",
            "Replace the two per-node button listeners with the delegated one (they are already delegated - then add a third button dynamically and show it works).",
        ],
        "challenge": (
            "Write `on(root, selector, type, handler)` that delegates an event, resolves the target with "
            "closest, and returns an unsubscribe function. Then add a `once` option and prove with a counter "
            "that the handler runs exactly one time."
        ),
        "interview": [
            {"q": "Explain event bubbling and how delegation uses it.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between textContent and innerHTML for user input?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug a click handler that fires twice?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-fetch": {
        "depth": "full",
        "intro": (
            "In one sentence: `fetch` resolves with a Response as soon as the server replies - even for a 404 "
            "or a 500 - and you must check the status, parse the body yourself and decide what a failure means. "
            "This topic builds a runnable model of that contract, shows the two different error paths and the "
            "abort path, and covers the follow-ups."
        ),
        "what": (
            "`fetch(url, options)` returns a promise for a Response. The Response carries `status`, `ok` "
            "(true only for 2xx), headers and a body that is read once through `json()`, `text()` and friends. "
            "The promise rejects only when the request itself fails - DNS, offline, CORS, or an abort - not "
            "when the server answers with an HTTP error. `AbortController` gives you a signal to cancel."
        ),
        "why": (
            "Because HTTP errors are still valid responses with useful bodies: a 404 from your API usually has "
            "a JSON message, and a 500 has a trace id. Treating them as exceptions throws that away, while "
            "treating them as success leads to crashes on missing fields. And a late response from an old "
            "request can overwrite fresher UI unless the request is cancelled or ignored - which is what the "
            "abort signal is for."
        ),
        "where": [
            "Calling a JSON API from a browser page",
            "Service worker fetch handlers and caching",
            "Form submission and file upload",
            "Polling or search-as-you-type with cancellation",
            "Loading and error states in a React component",
            "Health checks that read a JSON body",
        ],
        "how": [
            "Call fetch and await the Response - the promise settles when headers are available, not when the body is read.",
            "Check `response.ok` (or the status) before assuming success; 3xx/4xx/5xx are not rejections.",
            "Choose the parser explicitly: `json()` for JSON, `text()` for anything else - the body can only be consumed once.",
            "Wrap the call in try/catch for network failures and aborts, which do reject.",
            "On an error status, read the error body before returning or rethrowing - it usually explains the failure.",
            "Create an AbortController, pass `signal` in the options, and call `abort()` on a timeout or when the request becomes irrelevant.",
            "In a service worker, `event.respondWith(promise)` ties the response to a promise - a rejected promise becomes a network error page.",
        ],
        "tradeoffs": [
            "Checking `ok` explicitly: a few lines, but it forces you to decide what an error status means.",
            "Parsing as text first: lets you inspect an error body of unknown type, but costs an extra parse for JSON.",
            "Abort on timeout: frees the connection, but the server may still finish the work - abort is client-side.",
            "Ignoring a late response by checking a request id: simpler than abort, but the request still runs.",
            "Cache-first in a service worker: fast and offline-capable, but stale assets until the cache version changes.",
            "Retrying automatically: good for idempotent GETs, dangerous for POSTs that may have already applied.",
        ],
        "architecture": [
            "fetch(url, options) -> Promise<Response>",
            "Response: status, ok, headers, body -> json()/text() (once)",
            "network failure or abort -> promise rejects",
            "HTTP error -> promise fulfils with a non-ok Response",
            "AbortController -> signal -> fetch rejects with AbortError",
            "service worker: fetch event -> respondWith(cache match or network)",
        ],
        "worked_example": (
            "`GET /api/jobs` returns 200 with `{\"jobs\": [...]}`: ok is true and `json()` gives the list. "
            "`GET /api/missing` returns 404 with `{\"error\": \"not found\"}`: the promise still fulfils, ok is "
            "false, and `json()` reads the error message - the code that skipped the ok check would read "
            "`undefined.jobs` and crash. `GET http://offline.example` never reaches a server: the promise "
            "rejects and only try/catch sees it. Aborting before the request rejects with an AbortError, "
            "which a catch must distinguish from a network failure if the UI should behave differently."
        ),
        "skeleton": """class Response:
    # TODO: status, ok, json(), text()
    ...

def fetch(url, signal=None):
    # TODO: network errors raise; HTTP errors return a Response
    ...

def load_jobs(signal=None):
    # TODO: check ok, parse the body, keep the error message
    ...
""",
        "implementation": '''import json


class AbortError(Exception):
    pass


class AbortSignal:
    def __init__(self):
        self.aborted = False


class AbortController:
    def __init__(self):
        self.signal = AbortSignal()

    def abort(self):
        self.signal.aborted = True


class Response:
    def __init__(self, url, status, body):
        self.url = url
        self.status = status
        self.body = body

    @property
    def ok(self):
        return 200 <= self.status < 300

    def json(self):
        return json.loads(self.body)

    def text(self):
        return self.body


ENDPOINTS = {
    "/api/jobs": (200, json.dumps({"jobs": ["Intern", "Analyst"]})),
    "/api/missing": (404, json.dumps({"error": "not found"})),
    "/api/flaky": (500, json.dumps({"error": "internal"})),
    "/api/plain": (200, "hello"),
}


def fetch(url, signal=None):
    if signal is not None and signal.aborted:
        raise AbortError("aborted before the request")
    if url.startswith("http://"):
        raise ConnectionError("network unreachable")
    status, body = ENDPOINTS.get(url, (404, json.dumps({"error": "no route"})))
    return Response(url, status, body)


def load_jobs(signal=None):
    response = fetch("/api/jobs", signal)
    if not response.ok:
        return f"HTTP {response.status}: {response.json()['error']}"
    return response.json()["jobs"]


print("ok:", load_jobs())

missing = fetch("/api/missing")
print("404 ok?", missing.ok, "| status:", missing.status, "| body:", missing.json())

try:
    fetch("http://offline.example")
except ConnectionError as exc:
    print("network rejects:", exc)

controller = AbortController()
controller.abort()
try:
    fetch("/api/jobs", controller.signal)
except AbortError as exc:
    print("aborted:", exc)

plain = fetch("/api/plain")
print("plain text:", plain.text())
try:
    plain.json()
except ValueError as exc:
    print("json() on non-JSON:", type(exc).__name__)''',
        "line_notes": [
            "`ok` is a status range check, not a promise state: a 404 Response is fulfilled and not ok.",
            "`json()` parses the body and raises on invalid JSON - parsing is a separate, failable step.",
            "The network failure is the only path that raises from `fetch`; the 404 path returns normally.",
            "The abort check happens before any work, like a signal checked at the start of a real request.",
            "`load_jobs` handles the error status by reading the JSON error body instead of crashing on a missing key.",
            "`text()` works for any body; `json()` on 'hello' raises JSONDecodeError, which is a ValueError.",
        ],
        "expected_output": """ok: ['Intern', 'Analyst']
404 ok? False | status: 404 | body: {'error': 'not found'}
network rejects: network unreachable
aborted: aborted before the request
plain text: hello
json() on non-JSON: JSONDecodeError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The page shows 'Cannot read properties of undefined (reading map)' after a deploy. The fetch "
            "code was `const data = await fetch(url).then(r => r.json()); setJobs(data.jobs.map(...))` - it "
            "never checked `ok`, so a 500 error body without a jobs key became undefined. Diagnose by logging "
            "`response.status`, `response.ok` and the raw `await response.text()` before parsing; never start "
            "by adding `?.` to hide it. Fix: check ok, parse the error body for a message, and return a typed "
            "result (`{jobs}` or `{error}`). A second variant: the catch shows 'AbortError' as a real failure "
            "when the user navigated away - check `error.name === 'AbortError'` and ignore it. And if the "
            "error body is HTML, `json()` throws a second, confusing error: branch on content-type or parse "
            "text first. Re-test with a 200, a 404, a 500, an offline request and an abort."
        ),
        "followups": [
            {
                "q": "Does fetch reject on a 404?",
                "a": "No. The promise fulfils with a Response whose `ok` is false and `status` is 404. It rejects only on network-level failures - DNS, offline, CORS preflight failure - or an abort. That is the single most common fetch misconception: you need both a try/catch for transport errors and an `ok` check for HTTP errors.",
            },
            {
                "q": "Why do you have to parse the body explicitly?",
                "a": "Because the Response is a stream of bytes, not a value: fetch resolves as soon as headers arrive, and the body may still be downloading. `json()` and `text()` consume the stream and decide the decoding. Parsing is also failable - invalid JSON throws - so it belongs in your own error handling, not hidden in the request.",
            },
            {
                "q": "How do you implement a timeout?",
                "a": "Create an AbortController, schedule `controller.abort()` with setTimeout, pass `signal` to fetch, and clear the timer when the request settles. The fetch rejects with an AbortError, which you can map to a timeout message. The server is not necessarily stopped - abort cancels the client's interest, so design the endpoint to be idempotent or cheap to abandon.",
            },
            {
                "q": "What happens to an aborted request?",
                "a": "The fetch promise rejects with a DOMException named AbortError, the body stream is cancelled and the connection is released. Any `.then` handlers after it are skipped; a catch sees the error. If the response had already resolved, aborting does not un-resolve it - you also have to ignore late results, usually by checking a request id or a mounted flag.",
            },
            {
                "q": "How do you handle an error body of unknown type?",
                "a": "Read `text()` first, then try `JSON.parse` inside a try/catch and fall back to the raw text. Branching on `content-type` is the more precise version. Never call `json()` on an error response blindly: an HTML error page makes the parse throw and hides the real status and message.",
            },
        ],
        "spoken_answer": (
            "fetch returns a promise for a Response, not for parsed data. The promise rejects only on network "
            "failures or aborts; a 404 or a 500 is a fulfilled response with ok false, so I check ok before "
            "using the body and I read the error body when it is not ok. Parsing is explicit and failable - "
            "json() consumes the body once and throws on invalid JSON - so I decide the parser by content "
            "type. For cancellation I use an AbortController: pass its signal, abort on timeout or when the "
            "component unmounts, and treat AbortError differently from a real failure. In a service worker, "
            "respondWith ties the response to a promise, so the same rules apply to the cache-or-network path."
        ),
        "project_drill": [
            {
                "q": "app/api/static/sw.js:32-41 responds to a fetch with `caches.match(request).then(hit => hit || fetch(request))`. What happens offline on a cache miss?",
                "a": "The `then` callback returns `fetch(request)` on a miss, and the promise is adopted; offline that fetch rejects, `respondWith` receives a rejected promise and the browser shows a network error. There is no catch, so nothing fallback happens. If offline matters, the fix is `.catch(() => caches.match('/static/offline.html'))` or a network-first strategy for the routes that must be fresh.",
            },
            {
                "q": "app/api/static/sw.js:2-5 says only static assets are cached and HTML/API responses are never cached. Why does that matter for fetch semantics?",
                "a": "Because a cached response is indistinguishable from a network one to the caller - if personal HTML or API payloads were cached, a later fetch could return another session's data. The service worker deliberately limits its interception to GET requests under /static/ (lines 34-37), so everything else goes to the network and keeps its real status, headers and privacy. Caching is a fetch-level decision, not a cosmetic one.",
            },
            {
                "q": "app/api/static/app.js:27-31 registers the service worker with `.catch(() => {})`. What does that hide?",
                "a": "Every registration failure: unsupported context, a 404 on the script, a scope problem, a syntax error. The app runs without offline support and nobody knows. A better handler logs the error once or shows a notice. Swallowing a rejection is the promise equivalent of an empty except block.",
            },
            {
                "q": "app/api/routes.py:727-739 returns JSON with `ok` and `llm.available` fields but the default 200 status. How should a fetch client read it?",
                "a": "It must read the body, not only `response.ok`: the endpoint reports health inside the JSON, so a client that stops at ok treats a degraded system as healthy. `const body = await response.json(); if (!body.ok || !body.llm.available) ...`. That is the same lesson from the other side - the status is not the whole story, and the body is not the whole story either; a client has to decide which contract it trusts.",
            },
            {
                "q": "app/api/routes.py:1065-1068 is a POST JSON endpoint. What must a fetch call get right?",
                "a": "The method, a `Content-Type: application/json` header, and serialising the body with JSON.stringify - otherwise the server cannot parse it as the annotated `dict[str, Any] | None`. On the response side the same rules apply: check ok, then parse. A GET with no options is the easy case; the moment there is a body, the headers are part of the request.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then point `load_jobs` at /api/flaky and read the 500 error body instead "
            "of crashing. Then make /api/plain return JSON and see the `json()` error disappear. Finally "
            "abort in the middle of a call: add an `aborted` check after the response is built and explain "
            "why a real fetch checks the signal at more than one point."
        ),
        "common_errors": [
            "Assuming fetch rejects on 404 or 500.",
            "Forgetting to await the response or the body parse.",
            "Calling json() on an error body that is HTML.",
            "Treating an AbortError as a real network failure.",
            "Not clearing the timeout after the request settles.",
            "Retrying a POST that may already have been applied.",
        ],
        "modifications": [
            "Add a `timeout(controller, seconds)` helper and abort after a deadline.",
            "Add one retry for 5xx with a delay, and explain why it is safe only for idempotent requests.",
            "Return a result object `{'ok': bool, 'data': ..., 'error': ...}` instead of raising.",
            "Parse text first and JSON only when it starts with '{' - compare with a content-type check.",
        ],
        "challenge": (
            "Implement `request(url, {retries, timeout, parse})` on top of the model: it aborts on timeout, "
            "retries only network errors and 5xx, preserves the last error body, and never retries a 4xx. "
            "Prove each rule with one call."
        ),
        "interview": [
            {"q": "Why does fetch not reject on a 404, and how do you handle it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you cancel a request and distinguish cancellation from failure?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What can go wrong when you parse an error response as JSON?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-typescript": {
        "depth": "full",
        "intro": (
            "In one sentence: TypeScript checks your program at compile time and then erases every type, so at "
            "runtime there is only JavaScript - which means data from outside your program still needs a "
            "runtime check. This topic shows the erasure with a runnable analogue, the any/unknown difference, "
            "discriminated unions and the follow-ups."
        ),
        "what": (
            "TypeScript is JavaScript plus a static type layer: annotations, interfaces, generics and unions "
            "are checked by the compiler and removed from the emitted JavaScript. The runtime sees plain "
            "objects and strings - there is no type tag to inspect. `any` switches checking off, `unknown` is "
            "the safe top type that forces narrowing before use, and a union models alternatives that are "
            "separated by a discriminant field."
        ),
        "why": (
            "Types catch whole classes of mistakes before running - a misspelled property, a wrong argument, a "
            "case you forgot in a switch - and they document intent while enabling safe refactors. But a type "
            "is a claim about values, and claims about external input are exactly what the compiler cannot "
            "verify: the API can send anything. Trusting `as Job` on a JSON body is the type-level version of "
            "hoping. The honest pattern is to parse `unknown` at the boundary and narrow with a guard."
        ),
        "where": [
            "Parsing a JSON request body or an API response",
            "Discriminated unions for UI state (loading | error | done)",
            "Form values and query parameters",
            "Library contracts and public interfaces",
            "Configuration files read from disk",
            "Event payloads with a type field",
        ],
        "how": [
            "The compiler infers and checks types; annotations are documentation it verifies.",
            "Emit strips annotations, interfaces, generics and type-only imports - nothing remains at runtime.",
            "`any` is assignable in both directions and disables checks for everything it touches.",
            "`unknown` accepts anything but allows only comparisons and narrowing before use.",
            "Narrowing happens through typeof, instanceof, `in`, equality with a literal, or a user-defined type guard `x is T`.",
            "A discriminated union is narrowed by its literal discriminant field, which gives exhaustiveness checking.",
            "At every external boundary (JSON.parse, localStorage, request bodies) the value starts as unknown: validate the shape yourself.",
            "`as` is an assertion, not a check: it changes the compiler's belief and does nothing at runtime.",
        ],
        "tradeoffs": [
            "`any`: fastest to write, contagious and silent; `unknown`: safe but every use needs narrowing.",
            "Compile-time only: zero runtime cost, but zero runtime protection at the boundary.",
            "Hand-written guards: explicit and dependency-free, but duplicated shape knowledge; a schema library: one source of truth, at the cost of a dependency.",
            "Strict mode: catches more, but adds friction with third-party types; loose mode: quieter, but the null checks you disabled are the bugs you get.",
            "Type assertions: concise and sometimes necessary, but they silence exactly the error that would have saved you.",
            "Structural typing: flexible and JavaScript-friendly, but a value with the right shape passes even if it was not meant to.",
        ],
        "architecture": [
            "source.ts -> type checker (reports errors) -> emit -> plain .js",
            "type layer: annotations, interfaces, generics, unions (all erased)",
            "runtime layer: values, objects, functions - no type metadata",
            "boundary: unknown input -> validator/type guard -> typed value",
            "discriminated union: tag field -> narrowed variant in each branch",
        ],
        "worked_example": (
            "`JSON.parse(body) as Job` compiles and lies: if the body is `{\"title\": 42}`, the compiler "
            "believes the salary is a number and the crash happens later, far from the boundary. "
            "`JSON.parse(body) as unknown` plus `isJob(value)` tells the truth: the guard checks title and "
            "salary at runtime, and only inside the `if` does the value become a Job. The same shape appears "
            "in Python: `def double(x: int) -> int` happily multiplies two strings, because annotations are "
            "not enforced - the check has to be written as an `isinstance` branch."
        ),
        "skeleton": """def double(x: int) -> int:
    # TODO: what happens when x is a string at runtime?
    ...

def handle(payload):
    # TODO: narrow before using; reject the wrong shape
    ...
""",
        "implementation": '''from typing import Any


def double(x: int) -> int:
    return x * 2


print("annotations:", double.__annotations__)
print("int call:", double(21))
print("str call still runs:", double("ab"))


def parse_json(raw: str) -> Any:
    import json
    return json.loads(raw)


def is_job(payload: object) -> bool:
    return (
        isinstance(payload, dict)
        and isinstance(payload.get("title"), str)
        and isinstance(payload.get("salary"), (int, float))
    )


def handle(payload: object) -> str:
    if not is_job(payload):
        return "rejected: not a job"
    return f"accepted: {payload['title']}"


data = parse_json('{"title": "Intern", "salary": "twelve"}')
print("parsed:", data)
print("handle bad:", handle(data))
print("handle good:", handle({"title": "Intern", "salary": 12000}))
print("handle non-object:", handle(["Intern"]))


def render(state: dict) -> str:
    kind = state.get("status")
    if kind == "loading":
        return "spinner"
    if kind == "error":
        return "error: " + state.get("message", "")
    if kind == "done":
        return "items: " + str(len(state.get("items", [])))
    return "unknown"


print("states:", [render(s) for s in (
    {"status": "loading"},
    {"status": "error", "message": "timeout"},
    {"status": "done", "items": [1, 2, 3]},
)])''',
        "line_notes": [
            "The annotations are stored and printed, but nothing consults them when the function is called.",
            "`double('ab')` runs and returns 'abab' - the type was a comment, not a check.",
            "`parse_json` returns Any: the caller gets no narrowing and no obligation.",
            "`is_job` is the type guard - it checks every field it later relies on, at runtime.",
            "`handle` takes `object` (the unknown analogue) and may only use it after the guard.",
            "The discriminated union branches on the status field, exactly like a TS switch on a literal tag.",
        ],
        "expected_output": """annotations: {'x': <class 'int'>, 'return': <class 'int'>}
int call: 42
str call still runs: abab
parsed: {'title': 'Intern', 'salary': 'twelve'}
handle bad: rejected: not a job
handle good: accepted: Intern
handle non-object: rejected: not a job
states: ['spinner', 'error: timeout', 'items: 3']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A page crashes with 'Cannot read properties of undefined (reading salary)' only for some jobs, "
            "even though the code has `const job = response.data as Job`. The assertion did no checking; one "
            "endpoint returns a wrapper object or a null. Diagnose at the boundary: log the raw body and its "
            "typeof before any assertion, then write down the fields the code actually reads. Fix by typing "
            "the parsed value as unknown and adding an isJob guard (or a schema validator), returning a "
            "rejected result with the reason instead of a half-valid Job. Do not add optional chaining "
            "everywhere - that spreads the lie instead of finding it. The same failure in Python is an "
            "annotation saying `int` while the caller passes a string: nothing complains until the operation "
            "that cannot handle it."
        ),
        "followups": [
            {
                "q": "any vs unknown?",
                "a": "`any` is compatible with everything in both directions and disables checking for every use - it spreads silently through the program. `unknown` accepts any value but permits nothing except comparison and narrowing, so the compiler forces you to prove the shape before using it. Use unknown for anything from outside (JSON, storage, user input) and any almost never - and if you must, keep it at one boundary and convert it immediately.",
            },
            {
                "q": "Why doesn't TypeScript validate API responses automatically?",
                "a": "Because types do not exist at runtime: the response is a string or a parsed object, and there is no type metadata to compare against. TypeScript only checks what it can see in the program source; the network is outside it. That is why the boundary needs a runtime validator (a hand-written guard or a schema library) whose result the compiler then trusts.",
            },
            {
                "q": "What does `as` actually do?",
                "a": "It is a type assertion: it tells the compiler to treat the expression as that type, checking only that the assertion is plausible (or nothing, with `as unknown as T`). It emits no code and performs no check. It is the escape hatch of last resort - prefer narrowing, satisfies, or a guard that returns `x is T`.",
            },
            {
                "q": "What is a discriminated union and why is it useful?",
                "a": "A union of object types that share a literal tag field, like `{status: 'loading'} | {status: 'error', message: string} | {status: 'done', items: Item[]}`. Switching on the tag narrows to exactly one variant, so fields that only exist in one branch are accessible there and nowhere else. With an exhaustive switch you get a compile error when a new variant is added but not handled - the union becomes a checklist.",
            },
            {
                "q": "Structural vs nominal typing?",
                "a": "Structural typing compares shapes: a value with the required properties is assignable even if it was not declared as that type. Nominal typing compares declarations (class names, branded types). TypeScript is structural, which fits JavaScript's object style, but it also means a `User`-shaped object is accepted where `Admin` is expected if the fields match - brands (`type UserId = string & {__brand: 'UserId'}`) are the usual fix.",
            },
        ],
        "spoken_answer": (
            "TypeScript adds a static type layer and then erases it: the emitted JavaScript has no types, so "
            "nothing checks values at runtime. That is fine for code I control, and useless at the boundary - "
            "JSON, storage, request bodies - where the value is whatever the outside sent. My rule is that "
            "external data enters as unknown and leaves a validator as a typed value; `as` is not a validator. "
            "Inside the program, unions with a discriminant tag make state exhaustive, and unknown instead of "
            "any forces narrowing. The Python code here shows the same law: annotations are stored but not "
            "enforced, and the runtime check has to be written explicitly."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py:105 declares `value: Any` on the Field dataclass. What does that annotation guarantee at runtime?",
                "a": "Nothing - it is the `any` escape hatch. Field can hold a string, a float, a bool, a dict or a datetime, and every reader has to know which. The annotation documents that the value is heterogeneous, and `as_dict` (lines 113-117) pays for it with an isinstance check before serialising a date. A more precise type would be a union of the actual types, or a generic Field[T] with separate field types per requirement.",
            },
            {
                "q": "app/domain/requirements.py:711-732 does regex extraction and then range checks like `30 <= value <= 100` and `4 <= value <= 10`. Why are those checks written in code instead of left to annotations?",
                "a": "Because annotations are not enforced: the text comes from a job listing at runtime and can contain anything. The range checks are the runtime validator at the boundary - exactly the `unknown` -> guard pattern in TypeScript. The dataclass says `min_cgpa: float | None`; only the code can decide that 12 is not a plausible CGPA and discard it.",
            },
            {
                "q": "app/domain/requirements.py:161-201 flattens Requirements into `dict[str, Any]` in as_dict. What is the typing trade-off at that boundary?",
                "a": "The dict is easy to serialise and store, but it erases every field's type: consumers get Any and must re-validate or trust the producer. It is the equivalent of returning JSON from a typed function - the boundary is where type information stops. Keeping the dataclass for internal code and as_dict only at the edge is the standard compromise.",
            },
            {
                "q": "app/coach/evaluation.py:238-250 annotates Evaluation's fields (`score: float | None`, `dimensions: dict[str, float]`, lists of str). What enforces those shapes?",
                "a": "Only the code that constructs Evaluation - the annotations are documentation for the reader and the type checker. If a judge returned a string score, the dataclass would accept it; the first arithmetic or format on it would fail. That is why the constructor site, not the class, is where validation belongs when the data comes from an LLM.",
            },
            {
                "q": "app/api/routes.py:1066 declares `payload: dict[str, Any] | None`. Why is that different from a plain Python annotation?",
                "a": "Because FastAPI uses the annotation to validate the HTTP body at runtime through Pydantic before the function runs - a non-dict body is rejected with a 422 instead of arriving as garbage. It is the runtime boundary check that TypeScript does not give you for free: the framework turns the annotation into a validator. The inner values are still Any, so the handler still has to validate their shapes.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then delete the `isinstance` checks from `is_job` one at a time and see "
            "which bad payload slips through. Then call `double` with a list and explain the error versus the "
            "string case. Finally add a fourth state to `render` with a new status and decide what the default "
            "branch should do."
        ),
        "common_errors": [
            "Using `as T` on external data instead of validating it.",
            "Typing input as any, which disables every check downstream.",
            "Believing an interface exists at runtime (checking `instanceof` against it).",
            "Forgetting that `JSON.parse` returns any and assuming it is already the right shape.",
            "Ignoring the undefined case of an optional field.",
            "Adding a union variant without handling it in every switch.",
        ],
        "modifications": [
            "Add a `isJob` variant that also validates an optional `tags: string[]` field.",
            "Change `handle` to return a discriminated result instead of a string.",
            "Add a branded type analogue with a tiny class and show that a plain string is rejected.",
            "Replace the hand-written guard with a schema dict and a generic validate function.",
        ],
        "challenge": (
            "Write `parse_unknown(schema, value)` that validates nested dicts and lists from a schema "
            "description and returns either the typed value or a list of paths with errors - with no `Any` "
            "casts in the caller. Then show how a discriminated union schema would dispatch on the tag."
        ),
        "interview": [
            {"q": "Why can't TypeScript validate an API response for you?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you use unknown instead of any?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do discriminated unions make state handling safer?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-generics-ts": {
        "depth": "full",
        "intro": (
            "In one sentence: a generic is a type parameter - a placeholder that lets one function or class "
            "state a relationship between its input and output types, while the compiler infers the concrete "
            "type at each call. This topic covers inference, constraints, the generics that only add noise, a "
            "runnable analogue and the follow-ups."
        ),
        "what": (
            "A generic declares type parameters (`<T>`, `<K, V>`) and uses them in the signature: at each call "
            "the compiler either infers them from the arguments or accepts them explicitly. A constraint "
            "(`T extends Named`) promises capabilities so the body can use them without narrowing. Generics "
            "exist only at compile time - the emitted JavaScript is the same function with the parameters "
            "erased. A generic that appears once links nothing; a generic that appears twice says 'these two "
            "positions have the same type'."
        ),
        "why": (
            "Without generics a reusable function either fixes one type or falls back to any, losing the "
            "relation between input and output: `first` should say 'whatever you put into a list of, you get "
            "one back'. Constraints express what the function needs without over-restricting the caller, and "
            "inference keeps call sites clean. The failure modes are equally instructive: a parameter used "
            "once adds a name with no information, an unconstrained T cannot call any method, and a T used in "
            "two unrelated positions conflates types that have nothing to do with each other."
        ),
        "where": [
            "Collection helpers: first, groupBy, map",
            "API clients that return the resource type they fetched",
            "Repository interfaces: load(id) -> Entity",
            "Typed event emitters: event name -> payload",
            "React hooks: useState<T>, useRef<T>",
            "Schema validators: parse<Schema>(raw) -> Schema out",
        ],
        "how": [
            "Declare the type parameter after the name: `function first<T>(items: T[]): T | undefined`.",
            "The compiler infers T from the arguments at each call - usually better than writing it.",
            "Constrain with `extends` to promise a capability: `T extends { name: string }` allows `.name`.",
            "Use `keyof T` to derive property names, so a key argument returns the matching value type.",
            "Use several parameters when there are several independent relationships: `Pair<K, V>`.",
            "Give defaults for parameters that are not inferable: `class Cache<T = string>`.",
            "Generic classes and interfaces store the parameter and apply it to every method.",
            "All of it is erased at runtime: no instanceof T, no reflection - pass a guard or a class if you need a runtime check.",
        ],
        "tradeoffs": [
            "Precision vs complexity: a fully generic signature documents the relation but is harder to read and produces scarier errors.",
            "Inference vs explicit arguments: inference keeps call sites short; explicit arguments help when the argument does not carry the type.",
            "Constraint tightness: too tight blocks valid callers, too loose lets the body do nothing useful.",
            "Many parameters vs few: each parameter should link at least two positions; otherwise it is noise.",
            "Generic class vs generic method: the class parameter applies to all methods, the method parameter only where it is needed.",
            "Runtime validation vs type parameters: types are free but erased; guards cost code but survive to runtime.",
        ],
        "architecture": [
            "generic declaration: type parameters + constraints",
            "instantiation: inference from arguments or explicit type arguments",
            "checker: substitute the type parameter and verify each use",
            "emit: erase all parameters -> one JavaScript function",
            "runtime: only values remain - a guard is needed for any runtime check",
        ],
        "worked_example": (
            "`first([10, 20])` infers T = number and returns number | None; `first([\"a\"])` infers string. "
            "`group_by([1, 2, 3, 4], lambda n: n % 2)` infers T from the list and K from the key function's "
            "return, so the result is dict[int, list[int]]. `label(job)` requires Job to satisfy the Named "
            "bound, which is why `.name()` is legal inside. At runtime all three are ordinary functions: the "
            "inference happened in the checker and vanished in the emit - which is why `label(\"text\")` "
            "still compiles to a call and fails with AttributeError."
        ),
        "skeleton": """from typing import Generic, TypeVar

T = TypeVar("T")

def first(items: list[T]) -> T | None:
    # TODO: preserve the element type in the return
    ...

class Box(Generic[T]):
    # TODO: value: T, and map returns Box of the new type
    ...
""",
        "implementation": '''from typing import Generic, Iterable, TypeVar

T = TypeVar("T")
K = TypeVar("K")
V = TypeVar("V")


class Box(Generic[T]):
    def __init__(self, value: T):
        self.value = value

    def map(self, fn):
        return Box(fn(self.value))

    def __repr__(self):
        return f"Box({self.value!r})"


class Pair(Generic[K, V]):
    def __init__(self, key: K, value: V):
        self.key = key
        self.value = value

    def swap(self):
        return Pair(self.value, self.key)

    def __repr__(self):
        return f"Pair({self.key!r}, {self.value!r})"


def first(items: list[T]) -> T | None:
    return items[0] if items else None


def group_by(items: Iterable[T], key) -> dict[K, list[T]]:
    grouped: dict[K, list[T]] = {}
    for item in items:
        grouped.setdefault(key(item), []).append(item)
    return grouped


class Named:
    def name(self) -> str:
        raise NotImplementedError


N = TypeVar("N", bound=Named)


class Job(Named):
    def __init__(self, title: str):
        self.title = title

    def name(self) -> str:
        return self.title


def label(item: N) -> str:
    return item.name().upper()


print("inferred int:", first([10, 20]))
print("inferred str:", first(["a", "b"]))
print("empty:", first([]))
print("box mapped:", Box(2).map(lambda n: n * 10))
print("pair swapped:", Pair("count", 3).swap())
print("grouped:", group_by([1, 2, 3, 4], lambda n: n % 2))
print("labels:", label(Job("Backend Intern")), label(Job("Analyst")))

try:
    label("plain string")
except AttributeError as exc:
    print("constraint is static only:", type(exc).__name__)''',
        "line_notes": [
            "`T` appears in the parameter and the return of first - that repetition is the whole point.",
            "`Box(2).map(...)` returns a new Box; the parameter flows through the method and can change type there.",
            "`Pair` has two parameters because key and value are independent - `swap` exchanges them.",
            "`group_by` infers T from the items and K from the key function's return.",
            "`N = TypeVar('N', bound=Named)` is the constraint: inside label, `.name()` is allowed because the bound promises it.",
            "The bound is checked by the type checker, not at runtime - label('plain string') reaches `.name` and raises AttributeError.",
        ],
        "expected_output": """inferred int: 10
inferred str: a
empty: None
box mapped: Box(20)
pair swapped: Pair(3, 'count')
grouped: {1: [1, 3], 0: [2, 4]}
labels: BACKEND INTERN ANALYST
constraint is static only: AttributeError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A repository helper `load<T>(id: T): T` compiles everywhere and crashes with 'number has no "
            "attribute name' when someone calls `load(1)`. Diagnose by looking at the parameter's positions: "
            "T is the id type and the entity type at once, so the compiler is forced to conclude that the "
            "entity is whatever the id was - the generic linked two unrelated things instead of relating two "
            "related ones. Do not fix it by casting the result. Fix the signature: separate the id from the "
            "entity (`load<E extends Entity>(id: E['id']): E`) or make id a concrete type. Then add a call "
            "with a wrong id and confirm the compiler rejects it. The same smell in a smaller form: "
            "`function log<T>(value: T): void` - T appears once and buys nothing."
        ),
        "followups": [
            {
                "q": "Why is a generic used once considered noise?",
                "a": "Because a type parameter is a statement that two positions share a type. If it appears once, there is no second position to relate: `log<T>(value: T)` says exactly as much as `log(value: unknown)` or `log(value: object)`, but it invents a name the caller has to read. Remove it, or use it to connect the return or another parameter (like `wrap<T>(value: T): T[]`).",
            },
            {
                "q": "What does `extends` mean in a generic - inheritance?",
                "a": "It is a bound, not a class hierarchy requirement. `T extends Named` means 'whatever T is, it must be assignable to Named' - structurally it must have the members Named declares. The body may then use those members. A class that never mentions Named still satisfies it if it has a compatible `name` method, which is the structural typing difference from most object-oriented languages.",
            },
            {
                "q": "When do you pass type arguments explicitly?",
                "a": "Only when inference cannot do the job: the argument carries no type information (an empty array, a callback whose parameter is untyped), or inference picks something wider than you need (a literal widened to string when a union is required). Explicit arguments are also useful as documentation at a tricky call site. If you find yourself writing them everywhere, the signature is probably wrong.",
            },
            {
                "q": "What is `keyof` for?",
                "a": "It turns an object type into the union of its property names, which lets you type a function that takes a key and returns the matching value: `function get<T, K extends keyof T>(obj: T, key: K): T[K]`. The two parameters are linked by the constraint, so a misspelled key is a compile error and the return type follows the key. It is the standard way to express 'a valid property of this object'.",
            },
            {
                "q": "Do generics exist at runtime?",
                "a": "No - they are erased like every other type. You cannot write `x instanceof T`, create `new T()` or inspect type arguments. If the runtime needs to know the type, pass something real: a class constructor, a type guard function, or a schema object. That is the same boundary lesson as the TypeScript erasure topic: the type system stops at the edge of your program.",
            },
        ],
        "spoken_answer": (
            "A generic is a type parameter: it lets a function or class state that two positions share a type, "
            "and the compiler infers it at each call. `first` is the smallest example - a list of T in, a T or "
            "undefined out. Constraints with extends promise a capability so the body can use it, and that "
            "check is static only: a wrong runtime value still reaches the method and throws. Inference is "
            "usually better than explicit arguments because the value already carries the type. The rule I "
            "apply in review is that every type parameter must appear at least twice, otherwise it is noise. "
            "At runtime nothing remains - so a boundary that needs a real check gets a guard, not a generic."
        ),
        "project_drill": [
            {
                "q": "app/domain/text.py:58 is `match_synonyms(text: str, synonyms: dict[str, list[str]]) -> dict[str, list[str]]`. Why is that a meaningful parameterized type?",
                "a": "The element types say what the dict holds at both ends: canonical skill -> the synonym terms that matched. The same `str -> list[str]` shape in the parameter and return is the point - a caller can index the result by the keys it passed in. It is the collection analogue of `first<T>`: the type parameter links input and output instead of collapsing to Any.",
            },
            {
                "q": "app/coach/skills.py:81 is `synonyms() -> dict[str, list[str]]`. What does the return type promise a caller?",
                "a": "That every key is a canonical skill name and every value is a list of strings - so iteration can unpack `for canonical, terms in synonyms().items()` with no checks. It does not promise the lists are non-empty or the keys unique beyond dict semantics; those are invariants of the implementation, not of the type. That is the honest limit of a type annotation.",
            },
            {
                "q": "app/coach/cli.py:113 is `main(argv: Sequence[str] | None = None) -> int`. Why Sequence instead of list?",
                "a": "Sequence is the capability the body needs - indexing and iteration - so list, tuple or any other sequence is accepted. Typing the parameter as list would reject a tuple of arguments for no reason. That is exactly the bound idea: express what you use, not the concrete type you happened to test with. The None union handles the 'read sys.argv' default.",
            },
            {
                "q": "app/coach/evaluation.py:241 declares `dimensions: dict[str, float]`. What does that preserve that `dict` alone would not?",
                "a": "The key and value types: readers know dimension names are strings and scores are floats, so arithmetic and formatting are safe. A bare `dict` (or dict[str, Any]) would force an isinstance check at every use. The dataclass field does not enforce it at runtime - the constructor can still be handed a string - but it documents and checks the internal code that builds it.",
            },
            {
                "q": "app/domain/requirements.py:105 is `value: Any`. How is that the opposite lesson from generics?",
                "a": "Any is the type parameter that says nothing: it links no positions and preserves no information, so every consumer has to re-check (`as_dict` does exactly that with isinstance for datetime). A generic Field[T] or a union of the real value types would carry the relation. The file works because the extraction code and the serialiser agree by convention - which is the cost Any always pushes onto the reader.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a second type parameter to Box.map by making it return "
            "`Box(fn(self.value))` where fn changes the type, and describe why the runtime cannot tell. Then "
            "call `first([])` and decide what the return type should be. Finally call `label` with an object "
            "that has a `name` attribute but does not inherit Named - and explain why it still works."
        ),
        "common_errors": [
            "Adding a type parameter that is used once - it adds noise without linking anything.",
            "Using any instead of a type parameter, which loses the relation entirely.",
            "Forgetting a constraint and then calling a method T does not have.",
            "Passing explicit type arguments that fight a correct inference.",
            "Expecting `instanceof T` or any runtime access to a type parameter.",
            "Making every class generic when only one method needs the parameter.",
        ],
        "modifications": [
            "Add `def pick(items: list[T], index: int) -> T | None` and compare with first.",
            "Add a `Default` type parameter to a Cache class: `class Cache[T = str]`.",
            "Constrain a function to objects with a `__len__` and show what the bound enables.",
            "Write `pluck(obj, key)` with a keyof-style constraint in Python and compare with getattr.",
        ],
        "challenge": (
            "Model a typed event emitter: an events mapping from event name to payload type, an `on` that "
            "accepts only a handler matching that payload, and an `emit` that checks the payload. In Python "
            "you can express the types but not enforce them at runtime - show both layers and explain which "
            "one catches which bug."
        ),
        "interview": [
            {"q": "What makes a generic useful versus noise?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain a constrained generic and when you need one.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can't you check a generic type at runtime?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-react-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: a React component is a function that turns state into a description of the UI, "
            "and React reconciles the new description against the previous one to update the DOM minimally. "
            "This topic covers the render/commit split, keys and identity, derived versus stored state, a "
            "runnable reconciliation model and the follow-ups."
        ),
        "what": (
            "Rendering is `view = f(state, props)` returning a tree of elements. Changing state schedules a "
            "re-render of that component and its children (unless memoized); React diffs the returned tree "
            "against the previous one and commits only the differences to the DOM. Keys are the identity of a "
            "list item across renders - the diff reuses an element with the same type and key even if its "
            "position changed. Derived values are computed during render; storing them duplicates state that "
            "can then drift."
        ),
        "why": (
            "Because manual DOM updates get out of sync with state: you have to remember every place that reads a value to update every place that shows it. A pure render function collapses that to one source of truth, and reconciliation keeps the update cheap. Keys matter because React cannot know which list item is which without them - by position, deleting one row shifts every following row's state, which is how text typed in row 2 appears in row 3. Stored derived state has the same failure in slow motion: it is a copy that nothing updates."
        ),
        "where": [
            "A filtered table where the filter result should be derived",
            "A list with inputs that loses focus or swaps text after deletion",
            "Parent state that several children need - lifted up",
            "Conditional rendering of loading/error/done states",
            "Any UI where state and view can disagree",
        ],
        "how": [
            "Call the component with props and state; it returns elements - the render phase must be pure.",
            "React compares the new element tree with the previous: same type and key -> reuse the instance, otherwise create or remove.",
            "For a list, keys identify items; without them the index is the implicit key.",
            "Commit phase: apply the computed changes to the DOM and run layout effects.",
            "`setState` schedules a new render (batched); the new value is not visible in the current closure.",
            "When the parent re-renders, children re-render too by default - props equality is not the trigger.",
            "Lift shared state to the closest common parent instead of copying it into children.",
            "Compute derived data during render (filter, sort, count) instead of storing it in state.",
        ],
        "tradeoffs": [
            "Local state is simple but duplicated when two components need it; lifted state is one source of truth but prop drilling.",
            "Re-rendering everything is predictable; memoization reduces work but adds comparison cost and dependency bugs.",
            "Derived values are always fresh but recomputed; stored values are fast to read but can drift.",
            "Index keys are trivial but break identity on insert/delete/reorder; stable ids require real data.",
            "Controlled inputs keep state in React but re-render per keystroke; uncontrolled inputs are faster but leave the DOM as the source of truth.",
            "Batching updates is efficient but makes state reads after setState surprising.",
        ],
        "architecture": [
            "component tree -> render -> element tree (plain descriptions)",
            "reconciler: previous element tree vs next, matched by type + key",
            "commit: DOM mutations, refs, effects",
            "state queue: setState -> schedule render of the component and its subtree",
            "keys: identity map for list children across renders",
        ],
        "worked_example": (
            "A list `[alpha, beta, gamma]` where the beta row holds typed text, then beta is removed. With "
            "stable keys the reconciler matches alpha and gamma by key and removes beta's row with its state: "
            "gamma starts empty. With index keys the next list is `[alpha, gamma]` keyed 0 and 1 - the row now "
            "at index 1 reuses beta's instance, so beta's typed text appears on gamma. Nothing is wrong with "
            "the render function; the identity was wrong. The same lesson for state: if `visible` is stored "
            "from a filter and the query changes, the stored list is stale until something recomputes it - "
            "while `items.filter(...)` during render is correct by construction."
        ),
        "skeleton": """def reconcile(prev_keys, next_keys):
    # TODO: return reuse / move / create / remove operations by key
    ...

def derived_filter(state):
    # TODO: compute during render instead of storing
    ...
""",
        "implementation": '''def reconcile(prev_keys, next_keys):
    ops = []
    for index, key in enumerate(next_keys):
        if key not in prev_keys:
            ops.append(("create", key))
        elif prev_keys.index(key) != index:
            ops.append(("move", key))
        else:
            ops.append(("reuse", key))
    for key in prev_keys:
        if key not in next_keys:
            ops.append(("remove", key))
    return ops


print("stable keys:", reconcile(["alpha", "beta", "gamma"], ["alpha", "gamma"]))
print("index keys:", reconcile([0, 1, 2], [0, 1]))


def update_rows(rows, next_items, key_fn):
    previous = {row["key"]: row["text"] for row in rows}
    return [
        {"key": key_fn(index, item), "text": previous.get(key_fn(index, item), "")}
        for index, item in enumerate(next_items)
    ]


rows = [{"key": name, "text": ""} for name in ("alpha", "beta", "gamma")]
rows[1]["text"] = "typed in beta"
print("stable row state:", update_rows(rows, ["alpha", "gamma"], lambda index, item: item))

rows_by_index = [{"key": index, "text": ""} for index in range(3)]
rows_by_index[1]["text"] = "typed in beta"
print("index row state:", update_rows(rows_by_index, ["alpha", "gamma"], lambda index, item: index))


def stored_filter(state):
    if "visible" not in state:
        state["visible"] = [item for item in state["items"] if item.startswith(state["query"])]
    return state["visible"]


def derived_filter(state):
    return [item for item in state["items"] if item.startswith(state["query"])]


state = {"items": ["apple", "banana", "cherry"], "query": "a"}
print("stored first:", stored_filter(state))
state["query"] = "b"
print("stored after query change:", stored_filter(state))
print("derived after query change:", derived_filter(state))

renders = []


def child(props):
    renders.append("child")
    return props["label"]


def parent(state):
    renders.append("parent")
    return child({"label": state["label"]})


parent({"label": "hello"})
parent({"label": "hello"})
print("renders:", renders)''',
        "line_notes": [
            "The keyed diff matches by key, so gamma is a move, not a new row - its instance and state survive.",
            "Index keys never move: every position matches, so the last row is removed and the wrong state stays.",
            "`update_rows` keeps each row's local text by key - the row state model of a component instance.",
            "`stored_filter` writes into the state once and then trusts it, which is exactly why it goes stale.",
            "`derived_filter` reads the current query every call: no copy, no drift, a little recomputation.",
            "The child is called even with the same props, because the parent rendered - re-render flows down the tree.",
        ],
        "expected_output": """stable keys: [('reuse', 'alpha'), ('move', 'gamma'), ('remove', 'beta')]
index keys: [('reuse', 0), ('reuse', 1), ('remove', 2)]
stable row state: [{'key': 'alpha', 'text': ''}, {'key': 'gamma', 'text': ''}]
index row state: [{'key': 0, 'text': ''}, {'key': 1, 'text': 'typed in beta'}]
stored first: ['apple']
stored after query change: ['apple']
derived after query change: ['banana']
renders: ['parent', 'child', 'parent', 'child']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A table of editable rows loses focus, or the text typed in row 2 jumps to row 3, after deleting a row. First reproduce and log the keys React actually sees - the key prop of each row before and after the delete. If they are indexes, the row at index 1 after the delete is a different item reusing the old instance. Fix: key by a stable id from the data (job id, database id), never by index, and never by a value that can change. A second variant: the search box filters a list stored in state, and clearing it shows old results - the filter result was stored instead of derived. Diagnose by changing the query and logging both the state copy and a fresh filter; fix by computing during render. Do not fix key bugs by forcing a remount with a random key: that throws away state on every render instead of preserving the right state."
        ),
        "followups": [
            {
                "q": "Why are keys required for lists?",
                "a": "Because elements in a list have no other identity: the reconciler needs to know that the element now at position 1 is the same item as before, or a different one. With keys it can reuse an instance and move it; without them it falls back to position, so an insert or delete shifts every following item's state. Keys must be stable and unique among siblings - an index is stable only if the list never changes order or length.",
            },
            {
                "q": "Why does a child re-render when its props did not change?",
                "a": "Because the default behaviour is that a parent render renders its whole subtree: React calls the child function again to find out whether anything changed. Props equality is not checked first - that is an optimisation, not a rule, which is why memo exists. It is usually the right default (the child may depend on context or a hook), and the fix for expensive children is measured memoization, not assuming a prop-based skip.",
            },
            {
                "q": "Derived state versus stored state - what is the rule?",
                "a": "If a value can be computed from existing state or props, compute it during render and store nothing. Stored copies have to be updated by hand everywhere the source changes, and the bug is always the same: one path forgot. Store only what cannot be derived - user input, the result of an action, an id. If a computation is genuinely expensive, memoize the derived value by its inputs rather than storing it as state.",
            },
            {
                "q": "Why is setState asynchronous and batched?",
                "a": "Because a render is expensive and several updates often happen in one event: React collects them and renders once with the final state. The consequence is that reading state right after setState gives the old value from this render's closure - use the updater form `setCount(c => c + 1)` when the next value depends on the previous. Batching is a performance property that leaks into correctness if you assume synchronous assignment.",
            },
            {
                "q": "What does lifting state up solve?",
                "a": "Divergent copies. If two children each hold their own copy of the same value, they drift, and neither is authoritative. Moving the state to the closest common parent makes one source of truth and passes value plus setter down - more props, but a single value. The trade-off is prop drilling, which context or a store addresses when the tree gets deep.",
            },
        ],
        "spoken_answer": (
            "React is `view = f(state)`: a component is a function that returns a description of the UI, and "
            "when state changes React schedules a re-render, diffs the new tree against the old one and commits "
            "the minimal DOM changes. The diff matches list items by type and key, so keys are identity - "
            "index keys survive an insert or delete by shifting state onto the wrong row. A parent render "
            "re-renders its children by default, so memoization is an optimisation you measure, not a mental "
            "model. State should be minimal: anything computable from state or props is derived during render, "
            "not stored, because stored copies drift. And shared state lives in the closest common parent, "
            "not duplicated in each child."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js:9-21 recomputes minutes and seconds from `remaining` on every tick instead of storing them. How does that map to the React rule?",
                "a": "`remaining` is the state; m and s are derived values computed during each render of the tick. Storing m and s separately would create three values that must stay consistent - exactly the stored-derived-state bug. The same reasoning applies to the formatted string: compute it, do not keep it. This repo has no React, but the discipline is the same in plain DOM code.",
            },
            {
                "q": "app/coach/static/coach.js:52-60 derives the counter text from `target.value.trim().length` on every input. What would the duplicated-state version look like?",
                "a": "It would keep a `characters` variable updated in several places - the input handler, any programmatic value change, a reset - and one of them would eventually be missed, leaving a stale count. Reading the textarea at the moment of display cannot drift. In React this is the difference between `const len = value.trim().length` during render and `useState` updated in an effect.",
            },
            {
                "q": "app/coach/static/coach.js:37-49 keeps a `dirty` flag but reads `answer.value` inside the beforeunload handler. Why read the current value instead of a copy?",
                "a": "Because the DOM value is the source of truth at that moment; a captured copy would be stale after further typing. `dirty` is legitimate stored state - it records that the user touched the field, which cannot be derived from the current value alone (typing and undoing leaves the value equal but the intent different). The pair is a good example of storing what cannot be derived and reading what can.",
            },
            {
                "q": "app/coach/static/coach.js:7-8 parses the countdown attribute and bails with `Number.isFinite(remaining) || remaining <= 0`. What is the rendering-model lesson?",
                "a": "Props from markup are strings and can be missing or malformed; the render must handle the invalid case before deriving anything. In React terms it is validating props before rendering - an early return instead of rendering NaN:NaN. Templates are the boundary here, exactly like an API response: the type says string, the value can be anything.",
            },
            {
                "q": "app/coach/templates/session.html renders server-side with Jinja. Why does this codebase not have the key problem at all - and what would introduce it?",
                "a": "The HTML is rendered once per request on the server, so there is no client-side list reconciliation and no instance state to misplace. The key problem appears the moment a list is re-rendered on the client without a full page load - for example if the countdown or answer form were rewritten as a React component with rows. The templates are honest server rendering, not a framework with keys.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then delete the first item instead of the second and predict both row "
            "outputs before running. Then make `stored_filter` update its copy when the query changes and "
            "explain why that is still worse than deriving. Finally add a `memo` check to the child render "
            "and count the calls again."
        ),
        "common_errors": [
            "Using the array index as a key for a list that can change.",
            "Storing a value that can be computed from state or props.",
            "Mutating state in place instead of replacing it.",
            "Expecting setState to update the current render's variable.",
            "Duplicating shared state in two children instead of lifting it.",
            "Assuming a child only re-renders when its props change.",
        ],
        "modifications": [
            "Add a `memo` flag to the parent/child demo and show the render count difference.",
            "Add a second state slice (query and sort) and show that the derived result combines both.",
            "Reverse the list with stable keys and with index keys - compare the row state.",
            "Make the reconciliation return the minimal move operations instead of one per item.",
        ],
        "challenge": (
            "Implement keyed reconciliation for a list of rows: given the previous and next key orders, "
            "return the minimal create/move/remove operations (hint: longest increasing subsequence), and "
            "show what React would do for a delete in the middle versus a full reversal."
        ),
        "interview": [
            {"q": "Why are keys important, and why is the index a bad key?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When does a component re-render, and how do you reduce it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Derived state versus stored state - give a bug from each.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-hooks": {
        "depth": "full",
        "intro": (
            "In one sentence: hooks are calls into a per-component list of slots matched by call order, so the rules - top level, same order every render - are what make them work, and the dependency array is what decides when an effect re-runs. This topic builds a small hook runtime, shows the stale closure and the order bug, and covers the follow-ups."
        ),
        "what": (
            "`useState` returns the current value and a setter that schedules a re-render; `useEffect` schedules a side effect to run after paint when its dependencies changed, and its returned cleanup runs before the next run or on unmount; `useRef` is a mutable box that survives renders without causing one; `useMemo`/`useCallback` cache a value or function by dependencies. The runtime has no names to match on - each call takes the next slot in order, which is why hooks cannot be conditional."
        ),
        "why": (
            "They give function components state and lifecycle without classes and without breaking functions into render/mount/update methods. The cost is an implicit contract: because slots are positional, a conditional hook shifts every later slot onto the wrong state - silently, since a state slot looks like any other state slot. Dependency arrays are the other contract: they decide when an effect re-runs, and a missing dependency keeps the effect's closure from the render that created it - the stale closure. Cleanup is what prevents duplicated subscriptions and timers."
        ),
        "where": [
            "Form inputs and validation",
            "Subscriptions: websocket, event listener, interval",
            "Data fetching with loading and error state",
            "Debouncing a search input",
            "Measuring an element with a ref",
            "Extracting a custom hook for reuse",
        ],
        "how": [
            "Each render resets the slot index to zero and walks the same calls in the same order.",
            "`useState(initial)` takes or creates the next slot; the initial value is used only on the first render.",
            "The setter schedules a re-render - the current render keeps its old value (closures capture it).",
            "`useEffect(fn, deps)` compares deps element by element; [] runs once on mount, no array runs every render.",
            "Before the next effect run (and on unmount), the previous cleanup runs - that is where you clear timers and subscriptions.",
            "`useRef(value)` returns the same mutable object each render; changing `.current` does not render.",
            "`useMemo(fn, deps)` recomputes only when deps change - it is a cache, not a semantic guarantee.",
            "Custom hooks are just functions that call hooks - they share logic, never state between components.",
        ],
        "tradeoffs": [
            "Deps correctness vs convenience: omitting a dep avoids re-runs but freezes values; adding it re-creates the effect.",
            "`[]` for mount-only effects: cheap, but any state read inside is from the first render.",
            "`useMemo`/`useCallback`: saves recomputation but costs a dependency comparison and can hide a wrong dep.",
            "Refs: escape the render cycle to hold a mutable value, but changes are invisible to rendering.",
            "One big effect vs several: one is fewer cleanups but couples unrelated concerns; several are clearer and independent.",
            "CSS/event alternatives to effects: often simpler (debounce via a library, animation via CSS), but not always available.",
        ],
        "architecture": [
            "component instance -> hook slot list (state, effect, memo, ref)",
            "render: index resets, each hook call consumes the next slot",
            "setState -> schedule render -> new slot values",
            "commit: run pending effects after paint, cleanup first",
            "dependency array: element-wise comparison decides re-run",
            "effect queue -> cleanup + effect in order",
        ],
        "worked_example": (
            "A search component calls `useEffect(subscribe, [query])`. Render with 'a': the effect runs and "
            "subscribes to 'a'. Render again with 'a': the deps are equal, nothing runs. Render with 'b': the "
            "cleanup unsubscribes from 'a', then the new effect subscribes to 'b'. If the array were omitted, "
            "every render would unsubscribe and resubscribe; if it were [], only 'a' would ever be subscribed "
            "and every later query would read the first render's value - the stale closure. The order demo is "
            "the same mechanism from the other side: a conditional hook shifts the slots, so the state named "
            "'label' silently reads 'nickname'."
        ),
        "skeleton": """class HookRuntime:
    def useState(self, initial):
        # TODO: one slot per call, in order
        ...

    def useEffect(self, effect, deps):
        # TODO: run after render only when deps changed; cleanup first
        ...
""",
        "implementation": '''class HookRuntime:
    def __init__(self):
        self.slots = []
        self.index = 0
        self.pending = []
        self.log = []

    def begin(self):
        self.index = 0
        self.pending = []

    def useState(self, initial):
        slot = self._slot("state", {"value": initial})
        return slot["value"], lambda new: slot.__setitem__("value", new)

    def useEffect(self, effect, deps):
        slot = self._slot("effect", {"deps": None, "cleanup": None})
        if slot["deps"] is None or deps is None or list(deps) != list(slot["deps"]):
            self.pending.append((slot, effect))
            slot["deps"] = None if deps is None else list(deps)
        return slot

    def useMemo(self, compute, deps):
        slot = self._slot("memo", {"deps": None, "value": None})
        if slot["deps"] is None or list(deps) != list(slot["deps"]):
            slot["value"] = compute()
            slot["deps"] = list(deps)
        return slot["value"]

    def _slot(self, kind, initial):
        index = self.index
        self.index += 1
        if index >= len(self.slots):
            self.slots.append({"kind": kind, **initial})
        slot = self.slots[index]
        if slot["kind"] != kind:
            raise RuntimeError(f"hook order changed at slot {index}: expected {kind}, got {slot['kind']}")
        return slot

    def commit(self):
        for slot, effect in self.pending:
            if slot["cleanup"] is not None:
                slot["cleanup"]()
            slot["cleanup"] = effect()
        self.pending = []


search_runtime = HookRuntime()


def search_component(runtime, query):
    def effect():
        runtime.log.append(f"subscribe({query})")
        return lambda: runtime.log.append(f"unsubscribe({query})")

    runtime.useEffect(effect, [query])


for query in ["a", "a", "b"]:
    search_runtime.begin()
    search_component(search_runtime, query)
    search_runtime.commit()
print("effect log:", search_runtime.log)


profile_runtime = HookRuntime()
captured = {}


def profile_component(runtime):
    enabled, set_enabled = runtime.useState(True)
    captured["disable"] = lambda: set_enabled(False)
    if enabled:
        runtime.useState("nickname")
    label, _ = runtime.useState("label")
    return enabled, label


profile_runtime.begin()
print("render 1:", profile_component(profile_runtime))
profile_runtime.commit()
captured["disable"]()
profile_runtime.begin()
print("render 2:", profile_component(profile_runtime))
profile_runtime.commit()


memo_runtime = HookRuntime()
calls = []


def expensive(n):
    calls.append(n)
    return n * n


def row_component(runtime, n):
    return runtime.useMemo(lambda: expensive(n), [n])


memo_runtime.begin()
print("memo render 1:", row_component(memo_runtime, 4))
memo_runtime.commit()
memo_runtime.begin()
print("memo render 2:", row_component(memo_runtime, 4))
memo_runtime.commit()
print("expensive calls with memo:", calls)

calls.clear()


def plain_row(n):
    return expensive(n)


plain_row(4)
plain_row(4)
print("expensive calls without memo:", calls)''',
        "line_notes": [
            "`_slot` is the whole mechanism: it takes the next slot by index and never matches by name.",
            "The initial state is used only when the slot is created - a later render cannot reset it by passing a new initial.",
            "`useEffect` schedules instead of running: `commit` is the after-paint phase.",
            "The deps comparison is element-wise; a new array with the same values does not re-run the effect.",
            "The cleanup runs before the next effect, not only at unmount - that is why the log shows unsubscribe(a) before subscribe(b).",
            "`useMemo` caches by deps and has no semantic guarantee - React may drop the cache, so the code must be correct without it.",
            "In `profile_component`, skipping the conditional hook shifts the later slot: the state named label reads nickname.",
        ],
        "expected_output": """effect log: ['subscribe(a)', 'unsubscribe(a)', 'subscribe(b)']
render 1: (True, 'label')
render 2: (False, 'nickname')
memo render 1: 16
memo render 2: 16
expensive calls with memo: [4]
expensive calls without memo: [4, 4]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A counter inside setInterval always shows 1: every tick does `setCount(count + 1)` from the "
            "closure created on the first render, where count was 0. Diagnose by logging the count the "
            "callback sees next to the count the component renders - they diverge after the first tick. The "
            "effect had `[]` dependencies, so it never re-created the interval with a fresh closure. Three "
            "fixes, in order of preference: use the updater form `setCount(c => c + 1)` so the callback does "
            "not need the value; keep the latest value in a ref if another API needs it; or add count to the "
            "deps so the interval is torn down and recreated - correct but wasteful. Do not fix it by removing "
            "the dependency array and hoping: you get a new interval every tick. Also return a cleanup that "
            "clears the interval, or the old ones keep running and the count jumps by N."
        ),
        "followups": [
            {
                "q": "Why must hooks be called at the top level?",
                "a": "Because the runtime identifies each hook by its position in the call sequence, not by a name. A hook inside an `if` or a loop changes how many slots are consumed, so every later hook reads the slot of a different hook - state becomes someone else's value, silently. The rules-of-hooks lint exists precisely because this fails at runtime with no type error. Custom hooks are allowed because they are just functions that call hooks in a fixed order.",
            },
            {
                "q": "How does the dependency array work?",
                "a": "After each render, React compares each element with the previous element using Object.is. If any differs, the effect is scheduled; cleanup from the previous run executes first. `[]` means 'never again', no array means 'every render', and a new object or function literal in the array is a new element every render - which is why useCallback/useMemo exist. The comparison is shallow: an object with the same contents but a new identity counts as changed.",
            },
            {
                "q": "What is a stale closure and how do you fix it?",
                "a": "A function created in an earlier render keeps reading that render's variables - state, props, anything captured. If an effect with [] holds a callback, the callback sees the first render forever. Fixes: use the updater form of setState, read the current value from a ref, add the dependency so the closure is recreated, or restructure so the handler does not need the value. The bug is not React-specific - it is how closures over mutable values work in JavaScript.",
            },
            {
                "q": "useEffect vs useLayoutEffect?",
                "a": "useEffect runs after the browser paints - good for subscriptions and anything the user should not wait for. useLayoutEffect runs after DOM mutations but before paint, synchronously - for measuring the DOM and updating state that must be visible in the same frame, at the cost of blocking paint. Default to useEffect; use layout only for a measured flash you can actually see.",
            },
            {
                "q": "When does cleanup run?",
                "a": "Before the effect runs again with changed dependencies, and on unmount. Not after every render if the deps did not change. That is why an effect that subscribes must return an unsubscribe: the next run would otherwise stack a second subscription. In development with StrictMode, effects are mounted, cleaned and mounted again deliberately - a missing cleanup shows up as a double subscription, which is the point of the check.",
            },
        ],
        "spoken_answer": (
            "Hooks give function components state and effects, and they work because each call is matched by "
            "order to a slot stored on the component instance - so the rules are top level and the same order "
            "every render. useState returns a value and a setter that schedules a render; the current closure "
            "keeps the old value, which is the root of the stale closure bug. useEffect runs after paint when "
            "its dependencies change, and its cleanup runs before the next run and on unmount - that is where "
            "subscriptions and timers are torn down. useMemo and useCallback are caches by dependency, for "
            "measured costs, not defaults. The two bugs I always check for are a conditional hook that shifts "
            "the slots and an effect with a missing dependency holding an old closure."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js:9-22 schedules the next countdown tick with setTimeout but never clears it. What is the hooks equivalent?",
                "a": "An effect that starts a timer and returns no cleanup. In React the effect would re-run on dependencies and stack timers; here the page unload is the only thing that stops it. The fix in hooks terms is `return () => clearTimeout(id)`, and in this vanilla code it is storing the id and clearing it when the node is removed. The bug is invisible while the page lives and appears when part of the page is replaced.",
            },
            {
                "q": "app/coach/static/coach.js:37-49 registers beforeunload and an input listener. Which parts are setup and which are cleanup?",
                "a": "The input listener sets `dirty`; the beforeunload handler reads it and the current textarea value; the submit handler resets it. The browser removes them at unload, so no explicit cleanup is needed here - but in a hooks component that mounted and unmounted without a full page reload, both listeners would need removal, or they would keep firing for a dead component. The lesson is that setup without teardown is only safe when the whole page is the lifetime.",
            },
            {
                "q": "app/coach/static/coach.js:52-60 adds an input listener for every [data-counter-for] node. How does that compare with one effect per component instance?",
                "a": "Each node gets its own closure over its target and its own listener - like one component instance per counter, each with its own effect. That is the correct granularity: one listener per counter, not one global one. What is missing is the removal path if a counter node is ever removed. In React the component's cleanup would handle it automatically.",
            },
            {
                "q": "app/coach/static/coach.js:2 wraps everything in an IIFE that runs once on load. Which hooks concept does that resemble?",
                "a": "An effect with an empty dependency array: it runs once for the lifetime of the page. The difference is that hooks re-run setup and cleanup per component instance and can re-run on dependency changes, while this IIFE has no instance and no teardown. Reading it as `useEffect(..., [])` makes its limitations obvious: anything inside it captures the initial DOM forever.",
            },
            {
                "q": "app/coach/static/coach.js:26-35's Tab handler reads selectionStart, writes value and then writes selectionStart. Why is that ordering familiar to a React developer?",
                "a": "It is the read-then-write pattern: reading layout state and writing it in the wrong order causes extra work, exactly like batching DOM reads before writes. In React the same feature is usually a controlled textarea with a ref, and the ref exists because selection is imperative DOM state that rendering cannot express. Hooks do not remove the need for refs when the browser owns the value.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the search effect's deps to [] and watch only the first "
            "subscribe appear. Then remove the `if enabled:` line and see the slot shift disappear. Finally "
            "call the memo component with a new list with the same contents and explain why a shallow "
            "comparison misses it."
        ),
        "common_errors": [
            "Calling hooks conditionally or inside loops.",
            "Leaving a dependency out to avoid re-runs, then reading a stale value.",
            "No cleanup for timers, subscriptions or event listeners.",
            "Using useMemo/useCallback everywhere without measuring.",
            "Mutating state in place instead of calling the setter.",
            "Creating a new object in the deps array on every render, so the effect always runs.",
        ],
        "modifications": [
            "Add useRef to the runtime and use it to keep the latest count inside a tick.",
            "Add a functional updater to useState (`set_count(lambda old: old + 1)`) and fix the stale counter.",
            "Add useCallback and show that an inline lambda in deps defeats it.",
            "Make deps comparison deep for one demo and explain why React does not do that by default.",
        ],
        "challenge": (
            "Implement useReducer on top of the runtime, then a custom `useDebounced(value, ms)` hook that "
            "returns the last value that stayed unchanged for ms - using an effect with cleanup - and prove "
            "with a fake clock that only the final value is delivered."
        ),
        "interview": [
            {"q": "Why can't hooks be conditional?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain the dependency array and stale closures.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When do you reach for useMemo or useCallback?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
