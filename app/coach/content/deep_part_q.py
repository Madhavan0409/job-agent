"""Deep interview blueprints, batch Q.

Six hand-written topics from the frontend, mobile, speech and audio, and
professional-skills tracks: streaming chat, React state, mobile storage,
voice activity detection, speech-to-text and code review.
``deep_topics`` imports this module and merges ``DEEP_BLUEPRINTS`` into its
registry, so this file imports nothing from the app and can be verified on
its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "fe-chat-streaming": {
        "depth": "full",
        "intro": (
            "In one sentence: a chat stream is an append-only buffer fed by an unreliable "
            "transport, so the UI must parse events (not chunks), keep partial text, allow a "
            "stop, and never let a stale response land in the wrong bubble. This topic covers "
            "the transport, the parser, the state machine, working code, a real framing bug "
            "and the follow-ups."
        ),
        "what": (
            "A chat interface that renders a model response as it arrives. The transport "
            "delivers bytes in arbitrary chunks (server-sent events, chunked HTTP or a "
            "WebSocket); a parser turns chunks into events; a reducer appends deltas to the "
            "current assistant message; a renderer updates the bubble; and a scroll manager "
            "decides whether to follow. Message history, a per-message status (streaming, "
            "done, stopped, error) and the abort handle are part of the state, not afterthoughts."
        ),
        "why": (
            "Waiting for a complete answer feels slow even when total latency is unchanged: the "
            "first token arrives in hundreds of milliseconds while the full answer may take many "
            "seconds. Streaming also makes the answer interruptible and lets the user start "
            "reading. But it turns one request into a sequence of partial states, so every "
            "failure mode - split events, mid-stream errors, aborts, out-of-order responses - "
            "becomes a UI bug unless the state machine handles it explicitly."
        ),
        "where": [
            "LLM chat products and coding assistants",
            "Live logs and progress feeds over server-sent events",
            "Voice assistants that stream partial transcripts",
            "Collaborative editors receiving incremental operations",
        ],
        "how": [
            "Open the request: POST the prompt and keep the response body reader (fetch streaming), or subscribe with EventSource.",
            "Decode bytes, not chunks: one UTF-8 character can be split across chunks, so use a streaming TextDecoder instead of decoding each chunk alone.",
            "Buffer text and cut only complete events. An SSE event ends at a blank line; a chunk may contain half an event or three events.",
            "Parse each event: join its data lines, skip comments and unknown fields, and treat the [DONE] sentinel as a convention, not as an SSE rule.",
            "Append the payload to the current assistant message; never rebuild the whole history for every token.",
            "Keep a status per message - streaming, done, stopped, error - and keep the partial text on every non-done path.",
            "Allow stop: abort the request, keep what arrived and mark the message stopped. The server may keep generating until it notices the disconnect.",
            "Batch renders (for example one per animation frame) and auto-scroll only when the user is already near the bottom.",
            "Persist after completion, or on error with an explicit retry, and reconcile with the server's canonical message id.",
            "Tag every request and ignore late chunks from superseded requests, or abort the old request before starting a new one.",
        ],
        "tradeoffs": [
            "SSE vs WebSocket vs streamed fetch: SSE is one-way, text-only and reconnects by itself; WebSocket is bidirectional but needs a second protocol and more infrastructure; a streamed fetch response supports a POST body and AbortController, but you implement framing and reconnection.",
            "Token-by-token vs batched rendering: every token is smoothest but can thrash layout and the main thread; batching per frame is nearly as smooth with far less work.",
            "Always auto-scroll vs follow only when pinned: always scrolling hides what the user is reading; never scrolling hides new tokens.",
            "Markdown during the stream vs plain text then Markdown at the end: live Markdown looks better but partial fences and tables render broken; plain text is stable and cheap.",
            "Keep the partial answer on error vs discard it: keeping it is honest and lets a retry continue; discarding avoids a confusing half-answer but hides what was already shown.",
            "Persist every token vs at the end: per-token writes are durable but amplify writes; end-of-stream persistence is cheap but loses the partial on a crash.",
        ],
        "architecture": [
            "transport: fetch response body / EventSource / WebSocket -> bytes",
            "decoder: streaming UTF-8 -> text buffer",
            "parser: complete SSE events -> data payloads",
            "reducer: payload -> message state (append, done, stopped, error) keyed by request id",
            "view: message list -> bubble renderer -> scroll manager",
            "persistence: finished or failed message -> server or local store",
        ],
        "worked_example": (
            "The server sends two events and a sentinel: 'Hello, I can help with that.' and 'Here is the "
            "first step.' The first three network chunks are 'data: Hel', 'lo, I can help' and ' with "
            "that.' plus a blank line. Only the third chunk completes an event, so a parser that renders "
            "each chunk shows raw framing text, then duplicates the answer, then renders the blank line "
            "as a paragraph break. The correct parser buffers all three chunks, emits one payload and "
            "appends it once. If the user hits Stop after the first event, the bubble keeps 'Hello, I can "
            "help with that.' and the status becomes stopped - not error, and the text is not cleared."
        ),
        "skeleton": """END = chr(10) * 2
CHUNKS = ["data: Hel", "lo!", END, "data: done", END]

def events(chunks):
    # TODO: buffer, split on END, yield each data payload
    ...

class Chat:
    # TODO: messages, ask(), a status per message, stop
    ...
""",
        "implementation": """END = chr(10) * 2
CHUNKS = [
    "data: Hel",
    "lo, I can help",
    " with that." + END,
    "data: Here is the ",
    "first step." + END,
    "data: [DONE]" + END,
]


def events(chunks):
    # Yield one data payload per SSE event, even when a chunk splits an event.
    buffer = ""
    for chunk in chunks:
        if chunk is None:
            raise ConnectionError("connection reset")
        buffer += chunk
        while END in buffer:
            raw, buffer = buffer.split(END, 1)
            for line in raw.splitlines():
                if line.startswith("data:"):
                    yield line[5:].lstrip()


class Chat:
    def __init__(self):
        self.messages = []

    def ask(self, text, chunks, stop_after=None):
        self.messages.append({"role": "user", "text": text})
        reply = {"role": "assistant", "text": "", "status": "streaming"}
        self.messages.append(reply)
        seen = 0
        try:
            for payload in events(chunks):
                if payload == "[DONE]":
                    reply["status"] = "done"
                    return reply
                if stop_after is not None and seen >= stop_after:
                    reply["status"] = "stopped"
                    return reply
                reply["text"] += payload
                seen += 1
        except ConnectionError:
            reply["status"] = "error"
            return reply
        reply["status"] = "done"
        return reply


def naive(chunks):
    # The bug: treating every chunk as a complete token.
    text = ""
    for chunk in chunks:
        text += chunk[6:] if chunk.startswith("data: ") else chunk
    return text


chat = Chat()
print(chat.ask("Say hello", CHUNKS)["text"])
print(chat.messages[-1]["status"])
print("naive (newlines as |):", naive(CHUNKS).replace(chr(10), "|"))
print(chat.ask("Stop early", CHUNKS, stop_after=1)["text"])
print(chat.messages[-1]["status"])
print(chat.ask("Break", [*CHUNKS[:3], None])["text"])
print(chat.messages[-1]["status"])
print("messages:", len(chat.messages), "| last kept:", repr(chat.messages[-1]["text"]))
""",
        "line_notes": [
            "The buffer plus the while loop is the framing fix: a chunk is transport noise, an event is the unit the UI renders.",
            "Splitting on the blank line first, then on lines, keeps a multi-line data event together.",
            "line[5:].lstrip() accepts both 'data: x' and 'data:x', which real servers emit interchangeably.",
            "[DONE] is checked before appending: it is an OpenAI convention, not something SSE strips for you.",
            "The stop check happens before the next append, so the text already received is exactly what stays.",
            "A ConnectionError keeps the assistant message in history with its partial text and status error; retry does not need to rebuild context.",
        ],
        "expected_output": """Hello, I can help with that.Here is the first step.
done
naive (newlines as |): Hello, I can help with that.||Here is the first step.||[DONE]||
Hello, I can help with that.
stopped
Hello, I can help with that.
error
messages: 6 | last kept: 'Hello, I can help with that.'
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the assistant bubble shows raw 'data: Hel' text followed by 'lo, I can help', and "
            "sometimes the page layout breaks because a half-open Markdown code fence swallows the rest "
            "of the page. Diagnose by logging the raw chunks and the parsed payloads side by side; the "
            "concatenation of payloads must equal the final message. The first bug is that the renderer "
            "runs on chunks instead of events: fix the parser (buffer, split on the blank line), then the "
            "renderer (append into one bubble). A second bug hides behind it: open the same chat twice "
            "and the older response can append into the newer bubble. Reproduce it by delaying one "
            "response, then fix it with one AbortController per send plus a request id checked before "
            "every append. Never start by increasing the timeout."
        ),
        "followups": [
            {
                "q": "Why not just use EventSource?",
                "a": "EventSource only does GET, cannot send a request body or custom headers, and reconnects automatically - which can replay or duplicate events unless the server sends ids and the client tracks the last one. For a chat you usually need a POST with the conversation, an Authorization header and an abort, so a streamed fetch response is the better default. EventSource is a good fit for a public, read-only feed.",
            },
            {
                "q": "What does the Stop button actually do?",
                "a": "It aborts the client request (AbortController), which rejects the read with an AbortError. The UI keeps the partial text and marks the message stopped. The server may keep generating until it notices the disconnect, so if cost matters the backend should also cancel on a closed connection or expose a cancel endpoint. Never mark it as an error: the user asked for it.",
            },
            {
                "q": "How do you stop a late response from overwriting a newer one?",
                "a": "Give every send a request id and store it with the assistant message. Before appending a chunk, compare the chunk's request id with the id of the message being updated; drop mismatches. Aborting the previous request on a new send is the other half. This is the same stale-response problem as type-ahead search, and it is not solved by debouncing alone.",
            },
            {
                "q": "How do you render Markdown safely while streaming?",
                "a": "Treat the model output as untrusted text. During the stream, render plain text or a tolerant Markdown subset and never assign raw HTML; sanitise at the end with an allow-list. Escape by context, add a Content Security Policy as defence in depth, and expect partial constructs - an unclosed code fence or table - so the renderer must degrade gracefully rather than swallow the page.",
            },
            {
                "q": "How do you keep auto-scroll from fighting the user?",
                "a": "Measure the distance to the bottom before appending: if the user was within a small threshold, scroll after the update; if not, leave the position alone and show a 'jump to latest' affordance. CSS overflow-anchor can reduce jumps from content above the viewport. On mobile, also account for the keyboard resizing the viewport.",
            },
        ],
        "spoken_answer": (
            "A chat stream has three layers. The transport gives me bytes in arbitrary chunks; I decode "
            "them with a streaming decoder and buffer until a complete event arrives - for SSE that means "
            "splitting on a blank line - then parse the data field. The reducer appends each payload to the "
            "current assistant message, which carries a status: streaming, done, stopped or error. Stop "
            "aborts the request but keeps the partial text, an error keeps it too and offers retry, and "
            "every request has an id so a late chunk cannot land in a newer bubble. On the view side I "
            "batch renders, sanitise Markdown, and only auto-scroll when the user is already at the bottom. "
            "The bug I have actually hit is rendering chunks instead of events: raw framing text appears "
            "in the bubble and a half-open code fence breaks the layout. The fix is always the parser "
            "first, then the renderer."
        ),
        "project_drill": [
            {
                "q": "In this repo the mentor answer is a normal form POST: app/coach/templates/mentor_lesson.html posts to /coach/mentor/<slug> and app/coach/routes.py mentor_action returns a full rendered page. What has to change to stream that feedback?",
                "a": "The route must return a streaming response (or an SSE endpoint) instead of render(), the form must be intercepted by JavaScript, and the page needs an assistant bubble with a request id, abort and status. The current shape - render the whole lesson, or _redirect for reset and validation - is incompatible with a stream: once the body has started you can neither re-render nor redirect. See app/coach/routes.py around mentor_action and _redirect.",
            },
            {
                "q": "app/coach/static/coach.js updates the countdown text every second and the character counter on every input. What state does a chat stream add that those widgets do not have?",
                "a": "The widgets are stateless views of one value: the countdown closure holds a number and the counter derives from the textarea. A chat stream needs append-only history, a per-message status, an abort handle and request identity, plus scroll pinning. That is a state machine, which is why the same progressive-enhancement style stops being enough. See the countdown and counter blocks in app/coach/static/coach.js.",
            },
            {
                "q": "app/coach/templates/session.html renders the interview transcript from interview.transcript on the server. What is the risk of also appending streamed answers client-side, and how would you reconcile?",
                "a": "Two writers to one transcript can duplicate or reorder messages: the client appends optimistically while the server later renders the same answer from the database. Reconcile by having the server return the canonical message id and by treating the client copy as a pending entry that is replaced, not merged, on the next load. The server stays the source of truth; see the transcript loop in app/coach/templates/session.html.",
            },
            {
                "q": "app/coach/static/coach.css has small-screen rules at 900px (.split becomes one column) and 640px (.dim narrows). What else does a streaming chat layout need on a phone?",
                "a": "A scroll container that survives the on-screen keyboard, an input pinned to the bottom, and a scroll anchor that does not jump when the keyboard opens. The existing media queries show the small-screen pattern, but chat needs visual-viewport handling and overflow-y on the message list. See app/coach/static/coach.css lines 42 and 120.",
            },
            {
                "q": "app/coach/routes.py uses _redirect after POST actions such as topic_complete and the reset branch of mentor_action. Why is that pattern good for forms and wrong for streams?",
                "a": "Redirect-after-POST prevents duplicate submissions on refresh and hands rendering to a GET, which fits a full-page form. A stream has already committed the response status and headers when the first token is written, so a redirect at the end is impossible and a refresh cannot replay it safely. Streaming endpoints need idempotency keys or a resumable message id instead. See _redirect in app/coach/routes.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then split the first chunk in the middle of the 'data:' prefix - "
            "for example 'da' followed by 'ta: Hel' - and confirm the parser still works. Then change END "
            "to a carriage return plus a newline and watch the parser fail; normalise line endings and "
            "make it pass again. Explain which change was a parser fix and which was a transport fix."
        ),
        "common_errors": [
            "Treating every chunk as a complete event or token.",
            "Assigning streamed model text with innerHTML instead of escaping it.",
            "Forgetting to abort on unmount or on a new send, then appending to the wrong message.",
            "Clearing the partial answer when the stream errors.",
            "Always auto-scrolling and stealing the user's reading position.",
            "Persisting every token instead of the completed message.",
        ],
        "modifications": [
            "Normalise carriage-return line endings before framing and re-run the same chunks.",
            "Support multiple data lines per event by joining them with a newline.",
            "Add a retry that keeps the partial text and appends a marker before the retried tokens.",
            "Batch appends every three tokens and print one line per batch; compare the final text.",
        ],
        "challenge": (
            "Add request ids to Chat and a fake transport that delivers an old response after a new one "
            "has started. Prove with an assertion that the old chunks cannot append to the new bubble, "
            "then remove the id check and watch the test fail."
        ),
        "interview": [
            {"q": "How would you build a ChatGPT-style streaming UI?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you cancel an in-flight request, and what happens to the partial answer?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "SSE or WebSocket for a chat product?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent XSS when rendering streamed Markdown?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you test streaming and race conditions?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-react-state": {
        "depth": "full",
        "intro": (
            "In one sentence: state is the smallest set of values that changes over time, and "
            "everything else should be derived during render. This topic covers what belongs in "
            "state, how reducers make transitions explicit, how duplicated state goes stale, "
            "working code, a real prop-copied-into-state bug and the follow-ups."
        ),
        "what": (
            "State design is the choice of what a component remembers between renders. React state "
            "is a snapshot: setState schedules a render with a new value, and reading the variable in "
            "the current render still gives the old one. Local state belongs to one component; lifted "
            "state belongs to the closest common ancestor; a reducer centralises transitions that "
            "depend on the previous state. Server data (a cache of remote truth) is a different kind "
            "of state from UI state (what the user is doing right now)."
        ),
        "why": (
            "Most React bugs are state bugs: two copies of the same value disagree, a filtered list is "
            "stored and cannot be un-filtered, a prop is copied into state and stops updating, or a "
            "stale closure reads yesterday's value. Keeping state minimal makes the number of possible "
            "states small enough to reason about, and deriving the rest removes a whole class of "
            "inconsistency. Reducers turn 'how did we get here' into an explicit list of actions."
        ),
        "where": [
            "Filter and sort controls whose rows are derived",
            "Multi-step forms where the step and the draft are separate",
            "A selected row shared by a list and a detail panel",
            "Server data cached in a client while the UI shows loading, empty and error states",
        ],
        "how": [
            "List every value that changes; mark each one as source or derived. Only sources go into state.",
            "Derive during render: filtered rows, counts, selected objects and totals are computed from source state plus props.",
            "Colocate state with the component that uses it; lift it to the closest common ancestor only when a sibling needs it.",
            "Use a reducer when the next state depends on the previous one or when several fields change together; the reducer is a pure (state, action) -> state function.",
            "Never mutate state in place: return new objects and arrays so identity changes and React re-renders.",
            "Use functional updates (setCount(c => c + 1)) when the next value depends on the previous one, because state is a snapshot and several updates batch.",
            "Do not mirror props into state. If you need to reset on a new identity, use a key or derive from the prop.",
            "Separate server state: caching, refetching, staleness and retries belong in a query layer, not in a global UI store.",
            "Keep the URL as state for anything shareable: filters, page and selected tab survive reloads and the back button.",
        ],
        "tradeoffs": [
            "Local vs lifted state: local keeps components independent and re-renders small; lifted enables sharing at the cost of prop drilling and wider re-renders.",
            "useState vs useReducer: useState is shorter for independent values; useReducer is better when transitions are complex, testable or must be logged.",
            "Context vs external store vs props: context is built in but re-renders every consumer on change; a store allows selector-level subscriptions; props are explicit but noisy at depth.",
            "Derived vs stored: deriving is always consistent but costs compute on every render; storing is fast but can go stale. Memoise the expensive derivation instead of storing it.",
            "Controlled vs uncontrolled inputs: controlled gives validation and formatting but re-renders per keystroke; uncontrolled is simpler and faster for large forms.",
            "URL vs memory state: the URL is shareable and back-button friendly but public and limited; memory is private but dies on reload.",
        ],
        "architecture": [
            "event -> action -> reducer -> next state -> render -> selectors -> view",
            "source state: query, sort, selected id, draft text, open step",
            "derived state: visible rows, counts, selected row, validation errors",
            "server state cache: keyed requests with loading, data, error and stale flags",
            "URL state: shareable filters and navigation, synchronised one way from the router",
        ],
        "worked_example": (
            "Three rows - alpha (30), beta (10), gamma (20) - with a query, a sort and a selected id. "
            "Query 'a' matches all three and the default score sort returns beta, gamma, alpha. Sorting "
            "by name returns alpha, beta, gamma. Query 'ga' returns gamma only, and selecting id 3 marks "
            "gamma without changing the rows. Now store the filtered rows in state instead: filtering "
            "by 'ga' replaces the list with gamma, and clearing the query cannot bring alpha and beta "
            "back because they were overwritten. The source rows were the truth all along."
        ),
        "skeleton": """ROWS = [
    {"id": 1, "name": "alpha", "score": 30},
    {"id": 2, "name": "beta", "score": 10},
    {"id": 3, "name": "gamma", "score": 20},
]

def reducer(state, action):
    # TODO: handle query, sort and select without mutating state
    ...

def visible_rows(state, rows):
    # TODO: filter by query, then sort by the chosen key
    ...
""",
        "implementation": """ROWS = [
    {"id": 1, "name": "alpha", "score": 30},
    {"id": 2, "name": "beta", "score": 10},
    {"id": 3, "name": "gamma", "score": 20},
]


def reducer(state, action):
    if action["type"] == "query":
        return {**state, "query": action["value"]}
    if action["type"] == "sort":
        return {**state, "sort": action["value"]}
    if action["type"] == "select":
        return {**state, "selected": action["id"]}
    raise ValueError(action["type"])


def visible_rows(state, rows):
    found = [row for row in rows if state["query"].lower() in row["name"]]
    key = "score" if state["sort"] == "score" else "name"
    return sorted(found, key=lambda row: row[key])


state = {"query": "", "sort": "score", "selected": None}
for action in (
    {"type": "query", "value": "a"},
    {"type": "sort", "value": "name"},
    {"type": "query", "value": "ga"},
    {"type": "select", "id": 3},
):
    state = reducer(state, action)
    names = [row["name"] for row in visible_rows(state, ROWS)]
    print(action["type"], names, "selected:", state["selected"])

# Duplicated state: the filtered list is stored, so the original rows are lost.
duplicated = {"query": "", "rows": list(ROWS)}
duplicated["query"] = "ga"
duplicated["rows"] = [r for r in duplicated["rows"] if duplicated["query"] in r["name"]]
duplicated["query"] = ""
print("after clearing the query:", [r["name"] for r in duplicated["rows"]])
print("source rows:", [r["name"] for r in ROWS])
""",
        "line_notes": [
            "The reducer returns a new dict for every action; identity changes, so a React component would re-render.",
            "visible_rows is pure and takes the source rows as an argument, so it can always recompute from the truth.",
            "The query is lowercased at read time, not stored lowercased: the user's text stays exactly as typed.",
            "Sorting by a key chosen from state keeps one list and one source of order.",
            "The selected id, not the selected row object, is stored: the row can change and the selection stays valid.",
            "The duplicated example overwrites its own source list; clearing the query cannot recover rows that no longer exist.",
        ],
        "expected_output": """query ['beta', 'gamma', 'alpha'] selected: None
sort ['alpha', 'beta', 'gamma'] selected: None
query ['gamma'] selected: None
select ['gamma'] selected: 3
after clearing the query: ['gamma']
source rows: ['alpha', 'beta', 'gamma']
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: clearing the search box leaves the table filtered, and refreshing fixes it. The "
            "component stores both query and rows, and the rows were filtered in place as the user typed. "
            "Diagnose by logging the source rows and the displayed rows: the source has three, the "
            "display has one, and the query is empty. The fix is to delete the rows state and derive the "
            "display from query plus the source. A second version of the same bug is a prop copied into "
            "state: the parent sends a new id, the child keeps the old one in useState, and only a "
            "remount resets it. Reproduce by changing the prop, then fix with a key or by deriving. "
            "Do not 'fix' it with a useEffect that copies the prop into state on every change: that "
            "adds a render and a race."
        ),
        "followups": [
            {
                "q": "When should state be lifted?",
                "a": "When two components must agree on the same value and neither is the other's ancestor. Lift to their closest common ancestor and pass the value and the setter down. If only one component uses it, keep it local; lifting early makes every sibling re-render and the props harder to follow.",
            },
            {
                "q": "Why is React state called a snapshot?",
                "a": "Each render sees a fixed value of state; calling a setter schedules a new render with a new value but does not change the variable in the current one. That is why reading state right after setting it gives the old value, and why an event handler closes over the render's values. Functional updates solve the 'next value depends on the previous' case.",
            },
            {
                "q": "useState or useReducer?",
                "a": "useState for independent, simple values. useReducer when several fields change together, when the next state depends on the previous, or when you want the transitions testable as a pure function and loggable as actions. A reducer is not 'more advanced'; it is a different shape of the same state.",
            },
            {
                "q": "How do you handle form state without re-rendering on every keystroke?",
                "a": "Use uncontrolled inputs with refs for large forms, or a form library that subscribes per field. Controlled inputs re-render the form on every keystroke, which is fine for a login form and painful for a hundred fields. Validation can run on submit or debounced, and server validation is still mandatory.",
            },
            {
                "q": "Where does server data belong?",
                "a": "In a query cache, not in a hand-rolled global store: it has its own lifecycle (loading, error, stale, refetch, retry, dedupe) and is not owned by the UI. Tools such as TanStack Query or SWR model it; with plain React you write a hook with an abort and a cache key. Keep UI state (open tab, draft text) separate from the cache.",
            },
        ],
        "spoken_answer": (
            "My rule is: state is the smallest set of values that changes over time, and everything else "
            "is derived during render. I start by listing the values and marking each as source or derived. "
            "Filtered rows, counts and the selected object are derived from the query, the sort and the id. "
            "State stays local until a sibling genuinely needs it, and then it is lifted to the closest "
            "common ancestor. When transitions get complex or several fields move together I use a reducer, "
            "which is a pure function I can unit test. I never mirror props into state - I use a key or "
            "derive - and I keep server data in a query cache with its own loading, error and stale states. "
            "The bug I have seen most is storing a filtered list next to the query: the two disagree and the "
            "user cannot clear the filter. The fix is to delete the duplicated state, not to synchronise it."
        ),
        "project_drill": [
            {
                "q": "app/coach/templates/session.html passes the remaining interview seconds into data-countdown, and app/coach/static/coach.js keeps its own decrementing copy in a closure. Why is that a prop copied into state, and what is the fix?",
                "a": "The server value is the truth, but the closure keeps a local copy and never re-reads the attribute, so a server update (for example after a refresh of the panel) cannot reach the timer. React would call this mirrored props. The fix is to treat the attribute as the source, re-read it when it changes, or remount the widget with a key. See app/coach/templates/session.html line 21 and the countdown block in app/coach/static/coach.js.",
            },
            {
                "q": "The character counter in app/coach/static/coach.js recomputes target.value.trim().length on every input instead of storing a count. Why is that the right call?",
                "a": "The count is a pure function of the textarea, so storing it would create a second source that can drift when the text changes programmatically. Deriving is always consistent and costs almost nothing here. It is the same principle as visible_rows in the lesson. See the data-counter-for block in app/coach/static/coach.js.",
            },
            {
                "q": "app/coach/routes.py redirects after POST actions such as topic_answer and mentor_action. In that architecture, where is the single source of truth, and what state would you move to the client?",
                "a": "The database and the server-rendered page are the source of truth: the POST writes, then a GET re-renders from persisted state. On the client you would only add ephemeral UI state - an open answer editor, a pending submit flag, optimistic text - and reconcile it with the server response. Do not duplicate scores or progress in the client; they are server state. See _redirect and mentor_action in app/coach/routes.py.",
            },
            {
                "q": "app/coach/templates/mentor_lesson.html has two textareas (answer and code) that post to the same route. How would a React version model which task is active without duplicating state?",
                "a": "Store one active task id and one draft per task, or store the drafts keyed by task and derive the visible one. Do not keep 'active' both in a state variable and in a DOM class. The lesson page also renders server-provided content per task, so the task id is the source and the editor is a controlled view. See the two forms in app/coach/templates/mentor_lesson.html.",
            },
            {
                "q": "app/coach/models.py persists scores and revisions, and app/db/base.py owns the session. Why should that data not live in a global UI store?",
                "a": "It is server state: other clients, background jobs and the database can change it, and it needs loading, error, stale and refetch behaviour. Copying it into a global store means writing your own cache with no invalidation. Keep it in a query layer keyed by resource, and keep only UI state globally. See app/db/base.py and the coach models in app/coach/models.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a delete action that removes a row: first delete from the "
            "source ROWS and see the derived list update automatically; then delete from the duplicated "
            "rows list and see the source go stale. Finally add a sort direction and confirm that only "
            "the sort field in state changed."
        ),
        "common_errors": [
            "Storing a filtered or formatted copy of data that could be derived.",
            "Mirroring props into useState and never resyncing.",
            "Using one global store for both UI state and server cache.",
            "Mutating an object or array in place and expecting a re-render.",
            "Reading state immediately after setting it inside the same handler.",
            "Lifting state too early, so every sibling re-renders.",
        ],
        "modifications": [
            "Add a selected-row selector that returns the row object from the id, and show it is derived.",
            "Add sort direction and make visible_rows flip the order without touching the source.",
            "Memoise visible_rows with a small cache keyed by (query, sort) and count hits and misses.",
            "Replace the reducer loop with a dict of action handlers and confirm the output is unchanged.",
        ],
        "challenge": (
            "Implement a tiny createStore(reducer, initial) with subscribe and dispatch, then add two "
            "selectors that only notify when their slice changes. Compare it with a naive store that "
            "notifies every subscriber and measure how many renders each does for the same actions."
        ),
        "interview": [
            {"q": "How do you decide what belongs in state?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you lift state, and when would you use context?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does reading state right after setState return the old value?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you separate server state from UI state?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug a component that shows stale data?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-mobile-storage": {
        "depth": "full",
        "intro": (
            "In one sentence: mobile storage is a decision, not a default - preferences for small "
            "flags, a database for structured data, files for blobs and the Keychain/Keystore for "
            "secrets, each with its own eviction, backup and migration rules. This topic covers the "
            "decision, working code, a real token-in-the-wrong-store bug and the follow-ups."
        ),
        "what": (
            "Choosing where an app keeps bytes on a device: UserDefaults/DataStore for small key-value "
            "flags, SQLite (often through Room, Core Data or SwiftData) for structured queryable data, "
            "files for blobs and documents, the Keychain on iOS or Keystore-backed encryption on Android "
            "for secrets, and a bounded cache for anything re-downloadable. Storage also includes the "
            "policies around it: eviction, backup, encryption, migrations and per-user cleanup."
        ),
        "why": (
            "The wrong store fails in different ways: a token in preferences leaks on backup or root, a "
            "cache treated as the only copy disappears when the OS reclaims space, a database opened on "
            "the main thread drops frames, and a schema change without a migration either crashes or - "
            "with destructive migration - silently deletes the user's drafts. Getting the classification "
            "right at design time is much cheaper than a data-loss incident later."
        ),
        "where": [
            "Session tokens and refresh tokens after login",
            "Offline caches for lists, images and drafts",
            "User settings such as theme, language and flags",
            "Local databases for messages, drafts and progress",
            "Downloaded media and generated documents",
        ],
        "how": [
            "Classify the data first: size, structure, sensitivity, lifetime and query pattern. The classification picks the store.",
            "Small, non-sensitive flags go to UserDefaults on iOS or DataStore/SharedPreferences on Android; keep them tiny, because the whole file is loaded and rewritten.",
            "Structured, queryable data goes to SQLite (Room/Core Data/SwiftData) with an explicit schema version and migrations.",
            "Blobs and documents go to files. Re-downloadable data goes to Caches (purgeable); user-created data goes to Documents or Application Support; temporary data goes to tmp.",
            "Secrets go to the Keychain on iOS or Keystore-backed encryption on Android - never to preferences, a plain file or a database column.",
            "Every cache needs a budget and an eviction policy (LRU, TTL) and must assume the OS can delete it at any moment.",
            "Write backup rules: exclude caches and secrets, include genuine user data, and remember that Keychain items can outlive an uninstall.",
            "Do disk I/O off the main thread; for SQLite enable WAL, foreign keys and a busy timeout when several threads share one file.",
            "Version the schema and test the upgrade from the previous version, not only a fresh install.",
            "Clear or namespace data per user on logout, and decide the retention policy for personal data.",
        ],
        "tradeoffs": [
            "Preferences vs database: prefs are trivial but whole-file and unqueryable; a database is heavier to set up but supports queries, indexes and transactions.",
            "Normalised tables vs one JSON blob: normalised is queryable and constrained but rigid; a blob is flexible but opaque and hard to migrate.",
            "File vs database for blobs: files stream and are easy to delete; a database gives transactions and one backup unit but bloats the file.",
            "Encrypt everything vs only secrets: encryption everywhere is safer but costs CPU, complexity and key management; only secrets is faster but one mistake is a leak.",
            "Larger cache vs hit rate: more cache means fewer network calls but more disk pressure and more stale data.",
            "Local-first vs server-first: local-first works offline but needs conflict resolution; server-first is simpler but useless without a network.",
        ],
        "architecture": [
            "UI -> repository -> local sources (prefs, SQLite, files, secure store) and a remote source",
            "repository policy: which source wins, when to refresh, when to evict",
            "cache layer: memory LRU -> disk cache with a budget and a TTL",
            "secure boundary: Keychain/Keystore values, never logged or backed up in the clear",
            "schema layer: versioned migrations on open, tested upgrade from the previous release",
        ],
        "worked_example": (
            "A profile screen saves four things: the theme (a flag), the session token (a secret), the "
            "avatar (a 6-byte blob) and a screenshot (a 6-byte blob), with a 10-byte cache. Theme lands "
            "in preferences, the token in the secure store, the avatar and screenshot in the file cache. "
            "Saving the screenshot evicts the avatar because the budget is 10 and both are 6: the avatar "
            "must be re-downloadable, which is exactly why it is in the cache and not in Documents. The "
            "cover letter (2048 bytes, structured enough to query) goes to SQLite, where an index makes "
            "the title lookup a covering-index search instead of a table scan."
        ),
        "skeleton": """class FileCache:
    # TODO: a byte budget, LRU eviction, get() that refreshes recency
    ...

def choose_store(kind, size, sensitive):
    # TODO: secret -> keychain; flag -> prefs; blob -> files; else sqlite
    ...
""",
        "implementation": """import sqlite3
from collections import OrderedDict


class SecureStore:
    # Stands in for Keychain/Keystore: never exported with backups, never printed.

    def __init__(self):
        self._items = {}

    def set(self, key, value):
        self._items[key] = value

    def get(self, key):
        return self._items.get(key)

    def __repr__(self):
        return "SecureStore(***)"


class FileCache:
    def __init__(self, budget):
        self.budget = budget
        self.items = OrderedDict()
        self.used = 0

    def put(self, name, size):
        if name in self.items:
            self.used -= self.items.pop(name)
        while self.used + size > self.budget and self.items:
            old, freed = self.items.popitem(last=False)
            self.used -= freed
            print(f"evicted {old} ({freed} bytes)")
        self.items[name] = size
        self.used += size

    def get(self, name):
        if name not in self.items:
            return None
        self.items.move_to_end(name)
        return self.items[name]


def choose_store(kind, size, sensitive):
    if sensitive:
        return "keychain/keystore"
    if kind == "flag":
        return "preferences"
    if kind == "blob" or size > 100_000:
        return "files"
    return "sqlite"


class Storage:
    def __init__(self, cache_budget=10):
        self.prefs = {}
        self.secure = SecureStore()
        self.files = FileCache(cache_budget)
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE drafts (id INTEGER PRIMARY KEY, title TEXT, body TEXT)")
        self.db.execute("CREATE INDEX idx_drafts_title ON drafts(title)")

    def save(self, name, value, kind="flag", size=0, sensitive=False):
        store = choose_store(kind, size, sensitive)
        if store == "preferences":
            self.prefs[name] = value
        elif store == "keychain/keystore":
            self.secure.set(name, value)
        elif store == "files":
            self.files.put(name, size)
        else:
            self.db.execute("INSERT INTO drafts (title, body) VALUES (?, ?)", (name, value))
            self.db.commit()
        return store


storage = Storage()
print(storage.save("theme", "dark"))
print(storage.save("session_token", "s3cr3t", sensitive=True))
print(storage.save("avatar", "png", kind="blob", size=6))
print(storage.save("screenshot", "png", kind="blob", size=6))
print(storage.save("cover-letter", "Dear hiring manager", kind="doc", size=2048))
print("prefs:", storage.prefs)
print("secure:", storage.secure, "| token present:", storage.secure.get("session_token") is not None)
print("files:", list(storage.files.items))
print("draft:", storage.db.execute("SELECT title FROM drafts WHERE title = ?", ("cover-letter",)).fetchone())
plan = storage.db.execute("EXPLAIN QUERY PLAN SELECT title FROM drafts WHERE title = ?", ("cover-letter",)).fetchone()
print("plan:", plan[3])
""",
        "line_notes": [
            "Sensitivity is checked first: a secret is never a preference, however small it is.",
            "The OrderedDict is the LRU list; put moves an existing key to the end and get refreshes recency.",
            "The eviction loop runs before insertion, so the budget is never exceeded even by one large item - a single oversized item evicts everything else.",
            "SecureStore hides its contents in repr but the app can still read the token; hiding the value is not the same as encrypting it.",
            "The SQLite index turns the title lookup into a covering-index search, so the plan says SEARCH, not SCAN.",
            "Preferences stay small and human readable; they are for flags, not for documents or tokens.",
        ],
        "expected_output": """preferences
keychain/keystore
files
evicted avatar (6 bytes)
files
sqlite
prefs: {'theme': 'dark'}
secure: SecureStore(***) | token present: True
files: ['screenshot']
draft: ('cover-letter',)
plan: SEARCH drafts USING COVERING INDEX idx_drafts_title (title=?)
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: users are logged out after a few days, and a reinstall sometimes logs them back in. "
            "Diagnose by inspecting where the token lives and who can delete it: if it is in preferences "
            "or a cache, a backup restore or an OS purge explains the logout; if it is in the Keychain, "
            "items can survive an uninstall and explain the surprise login. Also check whether the "
            "Keystore key was invalidated (device unlock changes, biometric enrolment) and whether the "
            "refresh flow runs before expiry. Fix by storing the token in the Keychain/Keystore with the "
            "right accessibility class, keeping a refresh token, and clearing both on logout. A second "
            "classic: a schema change crashes on open; the 'quick fix' of destructive migration deletes "
            "the user's drafts. Write the migration and test the upgrade from the previous release."
        ),
        "followups": [
            {
                "q": "Why not store a session token in UserDefaults or SharedPreferences?",
                "a": "They are plain files in the app sandbox: they appear in backups, can be read on a rooted or jailbroken device, and are included in debug exports. The Keychain (iOS) and Keystore-backed encryption (Android) give access control tied to the device, and on iOS Keychain items can even outlive an uninstall. Store the token there, clear it on logout, and never log it.",
            },
            {
                "q": "Where do large images belong, and why not in SQLite?",
                "a": "In files, referenced from the database by path or id. SQLite can hold blobs, but large ones bloat the database file, slow down every query that touches it, and complicate vacuum and backup. Files stream, can be deleted individually, and are easy to put in a cache directory that the OS may purge. Keep thumbnails small enough for the database only if you actually query them.",
            },
            {
                "q": "How do you handle a schema change on a phone?",
                "a": "Version the schema, write an explicit migration from the previous version to the new one, and test the upgrade path on a copy of a real old database - not only a fresh install. Never ship destructive migration in production unless the data is truly disposable. Run migrations off the main thread, in a transaction, with a backup of the database file first if the migration is risky.",
            },
            {
                "q": "What should be backed up?",
                "a": "Genuine user-created data and settings, not caches, not secrets, and not anything re-downloadable. On iOS exclude cache files from backup and decide whether documents are user-visible. On Android use the backup rules to exclude sensitive files and caches. Remember that the Keychain may be backed up separately, so a logout must delete the item rather than rely on the backup rules.",
            },
            {
                "q": "How do you design offline-first sync?",
                "a": "Write locally first with a stable local id and a pending-operation log, sync in the background with retries, and reconcile by server id with a last-write-wins or per-field merge policy. The hard parts are conflicts, deletes, idempotency and partial failure - not the fetch. Expose the sync state in the UI, and never silently drop a pending write when the cache is evicted.",
            },
        ],
        "spoken_answer": (
            "On mobile I treat storage as a decision. I classify the data by size, structure, sensitivity "
            "and lifetime. Small flags go to preferences; structured queryable data goes to SQLite with a "
            "schema version and migrations; blobs go to files, with re-downloadable data in a cache that "
            "the OS may purge; and secrets go to the Keychain or Keystore, never to preferences. Every "
            "cache gets a budget and an eviction policy, and backup rules exclude caches and secrets. I do "
            "I/O off the main thread and enable WAL and a busy timeout for SQLite. The bugs I have seen "
            "are tokens in the wrong store, a cache treated as the only copy, and a schema upgrade with "
            "no migration. The first question in any storage bug is: where exactly does this byte live, "
            "and who is allowed to delete it?"
        ),
        "project_drill": [
            {
                "q": "app/db/base.py enables WAL, foreign keys and a 30-second busy timeout for SQLite. Why do those three pragmas matter even more on a phone?",
                "a": "A phone has one writer and several readers - UI queries plus background sync - so WAL lets readers continue while a write is in progress; foreign keys prevent orphan rows when the app deletes a parent while offline; and busy_timeout turns an immediate SQLITE_BUSY error into a short wait. The NullPool comment in the same file explains the other half: a fixed pool runs out when many workers share one small device. See app/db/base.py lines 26-42.",
            },
            {
                "q": "app/config.py keeps runtime data under LOCALAPPDATA and reads secrets from the environment. What is the mobile equivalent of each choice?",
                "a": "The sandbox replaces LOCALAPPDATA: Application Support or Documents for persistent data, Caches for re-downloadable files. The Keychain/Keystore replaces .env for secrets, because there is no server environment on a phone and a .env file would ship inside the app bundle. docs/SECURITY.md makes the same point for the desktop app: secrets stay out of the repo. See app/config.py lines 18-23 and docs/SECURITY.md.",
            },
            {
                "q": "app/db/base.py applies additive column migrations at startup. Compare that with Room's fallbackToDestructiveMigration.",
                "a": "Additive migrations preserve data and are idempotent - the code checks existing columns first. Destructive migration drops and recreates tables, so the app opens fast but the user's drafts and progress are gone. A reviewer should ask for a real migration for any table that holds user data, and should test opening a database created by the previous version. See COLUMN_MIGRATIONS in app/db/base.py.",
            },
            {
                "q": "app/coach/workspace.py writes lesson notebooks and project files under data_dir/mentor/<slug>. If this ran on a phone, which directory would you choose for each file?",
                "a": "The lesson files are regenerated deterministically from the blueprint, so they are cache-like: Application Support or Caches, not Documents. Exported user files (a downloaded notebook the user wants to keep) belong in Documents. Temporary previews belong in tmp. The key distinction is whether the user would be sad if the file disappeared - see lesson_dir in app/coach/workspace.py.",
            },
            {
                "q": "docs/SECURITY.md says .env is gitignored and runtime data lives outside OneDrive. What is the mobile analogue of that policy?",
                "a": "The app sandbox is the 'outside the repo' boundary, the Keychain/Keystore is the '.env' for secrets, and backup rules are the OneDrive exclusion: caches and tokens must not be backed up in the clear. On logout, delete the secure items instead of trusting the backup configuration. See the threat-model table in docs/SECURITY.md.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a TTL to FileCache entries and expire one before get(). "
            "Then namespace every key by user id and simulate a logout: confirm that only that user's data "
            "is cleared. Finally, simulate an OS cache purge by clearing FileCache and show which screen "
            "must re-download instead of crashing."
        ),
        "common_errors": [
            "Storing tokens in preferences or a plain file.",
            "Treating a cache as the only copy of user data.",
            "Doing database I/O on the main thread.",
            "Shipping a schema change without a migration (or with destructive migration).",
            "Backing up secrets and caches.",
            "An unbounded cache that fills the device.",
        ],
        "modifications": [
            "Lower the cache budget to 6 bytes and predict which item is evicted before running.",
            "Add a second SQLite table with a foreign key and show that the enabled pragma refuses an orphan.",
            "Move the cover letter from SQLite to a file and explain what query you lose.",
            "Add a get() test that proves recency changes the eviction order.",
        ],
        "challenge": (
            "Build a two-tier cache: an in-memory LRU in front of the file cache. Expose hit and miss "
            "counters for each tier, simulate a purge of the file tier, and show that the memory tier "
            "still serves the hot item while the cold one is re-downloaded."
        ),
        "interview": [
            {"q": "Where do you store a session token on iOS and Android?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle offline caching and eviction?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you migrate a mobile database between versions?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What would you exclude from a phone backup?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you design offline-first sync?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "speech-vad": {
        "depth": "full",
        "intro": (
            "In one sentence: voice activity detection turns a stream of audio frames into speech "
            "segments by classifying each frame and then smoothing the decisions with hangover, a "
            "minimum duration and padding. This topic covers the mechanism, the parameters that "
            "matter, working code, a noisy-room bug and the follow-ups."
        ),
        "what": (
            "Binary segmentation of audio into speech and non-speech. Frames of 10-30 ms are classified "
            "by energy, spectral features or a model; a state machine keeps a segment alive through "
            "short dips (hangover), drops bursts shorter than a minimum duration, and pads the "
            "boundaries so word onsets and tails survive. The output feeds ASR, turn-taking, barge-in "
            "and cost control."
        ),
        "why": (
            "Transcribing silence wastes money and invites hallucinated text - Whisper-style models "
            "invent words on silence and noise. VAD also powers barge-in (the user interrupts the "
            "assistant), endpointing (when the user has finished), and privacy or bandwidth decisions "
            "(do not upload silence). But aggressive trimming cuts word tails, and a fixed threshold "
            "fails in noise, so the parameters are the product."
        ),
        "where": [
            "Real-time voice assistants and barge-in",
            "Meeting transcription and speaker segmentation",
            "Captions and call-centre analytics",
            "Hearing aids and noise suppression",
            "Cheap gating before an expensive ASR call",
        ],
        "how": [
            "Frame the audio: 20 ms windows with a 10 ms hop are a common default; the frame size trades time resolution against frequency resolution.",
            "Extract a feature per frame: RMS energy is the baseline; zero-crossing rate separates voiced speech from some noise; mel or spectral flux are stronger.",
            "Classify: a fixed threshold is fragile, hysteresis (a higher start threshold, a lower continue threshold) is better, and an adaptive noise floor or a small neural VAD is better still.",
            "Apply hangover: after the last speech frame, keep the segment open for a few hundred milliseconds so a closing consonant or a short pause does not split a word.",
            "Enforce a minimum speech duration so a door slam or a click does not become an utterance - and remember hangover stretches short bursts, so tune the two together.",
            "Pad both ends before sending to ASR; cutting exactly at the boundary clips the onset.",
            "Merge segments that are close together, and cap a segment's maximum length so one long monologue still streams.",
            "For barge-in, run echo cancellation first: VAD on the raw mic hears the assistant's own TTS and cancels itself.",
            "Evaluate on labelled, noisy audio with frame-level precision/recall and boundary latency; tune on the worst recording, not the studio one.",
        ],
        "tradeoffs": [
            "Latency vs robustness: a long hangover avoids cutting words but delays the end of speech; a short one feels fast and splits utterances.",
            "Sensitivity vs false positives: a low threshold catches quiet speech and also fan noise; a high one is clean in the office and deaf in the car.",
            "Energy vs neural: energy is microseconds and portable; a neural VAD is robust to noise but costs battery, memory and a model file.",
            "On-device vs server: on-device is private and instant but limited; server-side can use a bigger model but adds a round trip.",
            "Trimming vs keeping context: trimming saves ASR cost; padding and context improve accuracy on the first and last words.",
            "Fixed threshold vs adaptive noise floor: adaptive handles changing rooms but can adapt to speech itself if the update is too fast.",
        ],
        "architecture": [
            "mic -> echo cancellation -> ring buffer -> framer -> feature extractor",
            "classifier (threshold, hysteresis, GMM or neural) -> state machine (silence, speech, hangover)",
            "segmenter -> min duration, padding, merge, max length",
            "consumers: ASR stream, turn detector, barge-in canceller, cost meter",
            "evaluation: labelled audio -> frame decisions -> precision/recall and boundary latency",
        ],
        "worked_example": (
            "Sixteen 20 ms frames: silence, silence, three speech frames, a low-energy word tail, one more "
            "speech frame, four silences, a click and four silences. Without smoothing the tail splits the "
            "word into two segments (40-100 ms and 120-140 ms) and the click is a third (220-240 ms). With "
            "two frames of hangover, the tail bridges the word into one 40-180 ms segment, but the click is "
            "stretched to 220-280 ms. A minimum of four frames then drops the click, and one frame of "
            "padding turns the surviving segment into 20-200 ms - exactly the context the ASR needs."
        ),
        "skeleton": """FRAME_MS = 20
ENERGIES = [0.001, 0.002, 0.12, 0.15, 0.14, 0.01, 0.13, 0.002]

def classify(energies, threshold=0.02):
    # TODO: one boolean per frame
    ...

def hold(flags, hangover):
    # TODO: keep speech alive for hangover frames
    ...

def runs(flags):
    # TODO: (start, end) index pairs
    ...
""",
        "implementation": """FRAME_MS = 20
ENERGIES = [
    0.001, 0.002,                      # silence
    0.12, 0.15, 0.14,                 # speech
    0.01,                             # word tail (low energy)
    0.13,                             # speech again
    0.002, 0.001, 0.001, 0.002,       # silence
    0.20,                             # a click
    0.001, 0.001, 0.001, 0.001,       # silence
]


def classify(energies, threshold=0.02):
    return [energy >= threshold for energy in energies]


def hold(flags, hangover):
    # Keep speech alive for hangover frames after the last speech frame.
    out = []
    remaining = 0
    for flag in flags:
        if flag:
            remaining = hangover
            out.append(True)
        elif remaining:
            remaining -= 1
            out.append(True)
        else:
            out.append(False)
    return out


def runs(flags):
    segments = []
    start = None
    for index, flag in enumerate(flags):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            segments.append((start, index - 1))
            start = None
    if start is not None:
        segments.append((start, len(flags) - 1))
    return segments


def pad_and_merge(segments, pad, total):
    padded = [(max(0, a - pad), min(total - 1, b + pad)) for a, b in segments]
    merged = []
    for a, b in padded:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged


def ms(segments):
    return [(a * FRAME_MS, (b + 1) * FRAME_MS) for a, b in segments]


raw = classify(ENERGIES)
held = hold(raw, hangover=2)
kept = [(a, b) for a, b in runs(held) if b - a + 1 >= 4]
print("raw: ", "".join("S" if f else "." for f in raw))
print("held:", "".join("S" if f else "." for f in held))
print("no smoothing:", ms(runs(raw)))
print("hangover:    ", ms(runs(held)))
print("min speech:  ", ms(kept))
print("padded:      ", ms(pad_and_merge(kept, pad=1, total=len(raw))))
""",
        "line_notes": [
            "classify is deliberately trivial here: a threshold on frame energy. Every stronger VAD keeps the same interface - a boolean per frame.",
            "hold resets the counter on every speech frame, so a run of speech followed by a dip stays one segment.",
            "runs converts booleans to index intervals; the inclusive end index is why the millisecond conversion adds one frame.",
            "The minimum-duration filter runs after hangover, because hangover changes the length of short bursts.",
            "pad_and_merge expands each segment and then merges overlaps, so padding cannot create two segments that touch.",
            "The output shows the whole tuning story: raw is fragmented, hangover merges, min duration removes the click, padding restores context.",
        ],
        "expected_output": """raw:  ..SSS.S....S....
held: ..SSSSSSS..SSS..
no smoothing: [(40, 100), (120, 140), (220, 240)]
hangover:     [(40, 180), (220, 280)]
min speech:   [(40, 180)]
padded:       [(20, 200)]
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: in a cafe the assistant transcribes background chatter as commands, while in a quiet "
            "room it misses a soft-spoken user. Diagnose by logging the per-frame energy and the decision "
            "for a few seconds of each recording: the cafe noise floor is around 0.05, above the fixed 0.02 "
            "threshold, so everything is speech; the quiet speaker peaks at 0.015, below it, so nothing is. "
            "The threshold is the bug, not the ASR. Fix in order of cost: hysteresis with separate start "
            "and continue thresholds, an adaptive noise floor estimated from non-speech frames, then a small "
            "neural VAD. Re-test both recordings after each change - a fix that helps the cafe and hurts the "
            "quiet user is not a fix. Also check that hangover is not so long that a click survives the "
            "minimum-duration filter."
        ),
        "followups": [
            {
                "q": "How does VAD enable barge-in, and why is echo cancellation required?",
                "a": "Barge-in means the user can interrupt the assistant while it is speaking. VAD on the microphone detects the user's voice, and the app stops playback. But the microphone also hears the assistant's own TTS, so without acoustic echo cancellation the VAD triggers on the assistant itself and either never lets it finish or cuts it constantly. AEC removes the known playback signal from the mic; VAD then runs on the near-end signal. A double-talk detector helps when both speak at once.",
            },
            {
                "q": "Why is end-of-turn detection not just VAD?",
                "a": "VAD tells you there is speech, not that the thought is complete. A user pauses mid-sentence to think, and a silence timeout alone either cuts them off or feels sluggish. Production systems combine VAD with a silence duration, prosody and a small semantic model that predicts whether the utterance is complete. The timeout is a trade-off between latency and interruptions, and it should adapt to the context.",
            },
            {
                "q": "Energy threshold or a neural VAD?",
                "a": "Start with energy plus hysteresis for a prototype on clean audio; it is free and explainable. Move to a neural VAD (Silero is a common small model) when noise, music or distant microphones matter, and measure the battery and latency cost on the target device. The interface stays the same - frames in, booleans out - so the segmenter does not change.",
            },
            {
                "q": "How do you evaluate a VAD?",
                "a": "Use labelled audio with speech intervals, compute frame-level precision and recall (or ROC-AUC) and, more importantly for the product, the latency to detect the start and end of speech and the number of split or merged utterances. Evaluate per noise condition and per speaker, not on one average. A VAD that is 95 percent accurate but cuts every word tail is worse than one that is 90 percent accurate and keeps them.",
            },
            {
                "q": "Why hangover and padding, if they add latency?",
                "a": "Because the alternative is losing the ends of words. Hangover keeps the segment open across short low-energy dips inside an utterance; padding adds context before and after it. Both deliberately trade a little latency for accuracy, and both should be tuned with the ASR on real noisy recordings. If latency is critical, run ASR on the padded segment while the VAD is still deciding, rather than waiting for the final boundary.",
            },
        ],
        "spoken_answer": (
            "VAD is frame-level binary classification followed by smoothing. I frame the audio at about 20 "
            "milliseconds, compute a feature - energy first, zero-crossing rate or mel later - and decide "
            "speech or not. A raw decision is too jittery, so I add hangover to bridge short dips, a minimum "
            "speech duration to drop clicks, and padding before I hand the segment to ASR. For barge-in I "
            "run echo cancellation first, because otherwise the mic hears the assistant's own voice. I "
            "evaluate on noisy labelled audio: frame precision and recall, plus boundary latency, per "
            "condition. The parameters are a trade-off between cutting words and feeling slow, and I tune "
            "them with the ASR, not by eye. End-of-turn is a separate decision that combines VAD with a "
            "silence timeout and semantics."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js drives the interview countdown with window.setTimeout(tick, 1000). Why can that pattern not drive VAD, and what replaces it?",
                "a": "Browser timers are throttled in background tabs, jitter under load, and the 1-second interval is 50 times coarser than a 20 ms audio frame. Audio needs a continuous callback with access to the sample buffer: AudioWorklet on the web, an audio callback on native. The ring buffer decouples the audio thread from the UI thread. See the countdown block in app/coach/static/coach.js.",
            },
            {
                "q": "app/coach/content/extended.py lists speech-asr as a prerequisite of speech-vad even though VAD runs before ASR in the pipeline. Why does the curriculum order it that way?",
                "a": "Because you cannot tune a VAD without understanding what the ASR does with its output: word tails, whisper hallucinations on silence, and the end-of-turn timeout only make sense once you know the consumer. The prerequisite is about understanding, not execution order. See the speech track in app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/coverage.py places Speech-to-text, Text-to-speech, Voice activity detection and Audio embeddings under 'Speech and audio', and maps both Audio transcription and Audio understanding to speech-asr. What does that mapping get right and what does it hide?",
                "a": "It gets right that transcription is the entry point to both. It hides that 'understanding' may need embeddings or an LLM on the transcript, not just ASR. A coverage map is a claim about skills, and a reviewer should question a many-to-one mapping - the same way a code reviewer questions a catch-all exception. See app/coach/coverage.py lines 98-99 and 231-234.",
            },
            {
                "q": "The interview page in app/coach/templates/session.html shows a countdown and an answer box. What would a barge-in voice mode add to that page's state machine?",
                "a": "States for idle, listening, user speaking, assistant speaking and interrupted, plus an echo-cancelled VAD and a playback handle that can be cancelled. The countdown is a one-way timer; barge-in is a race between playback and detection, so it needs explicit states and a rule for who wins. See the countdown span and the answer form in app/coach/templates/session.html.",
            },
            {
                "q": "This lesson's implementation must run deterministically with no microphone. How does the synthetic ENERGY list make VAD testable, and what would a test assert?",
                "a": "It replaces the mic with a known frame sequence, so each stage - classify, hangover, runs, minimum duration, padding - has an exact expected output. A test would assert the segment boundaries and, separately, that a click is dropped and a word tail is bridged. That is the same discipline as tests/test_coach_coding.py running reference solutions per case: deterministic inputs, exact expected output.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then lower the threshold to 0.005 and raise it to 0.1 and explain each "
            "change. Add hysteresis (start at 0.05, continue at 0.02) and show it keeps the word but ignores "
            "the click. Finally set padding to 0 and see which boundary loses context."
        ),
        "common_errors": [
            "No hangover, so word tails split one utterance into several.",
            "Trimming exactly at the boundary and clipping the onset.",
            "One fixed threshold tuned on studio audio.",
            "Forgetting echo cancellation before barge-in detection.",
            "Confusing frame size in milliseconds with samples (20 ms at 16 kHz is 320 samples).",
            "Tuning minimum duration before hangover, when hangover changes segment lengths.",
        ],
        "modifications": [
            "Add hysteresis with separate start and continue thresholds.",
            "Estimate the noise floor from the first five frames and set the threshold relative to it.",
            "Merge segments closer than 100 ms and report the total speech ratio.",
            "Print the estimated ASR cost saved by skipping non-speech, assuming a per-second price.",
        ],
        "challenge": (
            "Implement hysteresis plus an adaptive noise floor, then run it on two synthetic recordings - "
            "one noisy, one quiet - and show the segments stay stable on both. Compare with the fixed "
            "threshold and explain every difference."
        ),
        "interview": [
            {"q": "How does VAD interact with barge-in?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide when the user has finished speaking?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Energy or neural VAD - and how do you evaluate it?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Why does silence cause ASR hallucinations?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How would you build a voice interface on a low-power device?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
        ],
    },
    "speech-asr": {
        "depth": "full",
        "intro": (
            "In one sentence: speech-to-text turns a waveform into text with features, an acoustic "
            "model and a decoder, and the decoder's job is to pick the most likely label sequence, "
            "not the most likely frame labels. This topic covers the pipeline, CTC decoding, word "
            "error rate, working code, a metric trap and the follow-ups."
        ),
        "what": (
            "Automatic speech recognition: audio is converted to features (typically a log-Mel "
            "spectrogram), an acoustic model maps features to character or token distributions, and "
            "a decoder searches for the best text sequence, optionally with a language model. "
            "Post-processing adds punctuation, casing, inverse text normalisation and domain "
            "corrections. Quality is measured with word error rate, but the per-category error "
            "distribution decides whether the product is usable."
        ),
        "why": (
            "Speech is the fastest input on a phone and the only one while driving, and huge amounts "
            "of audio (meetings, calls, support tickets) are useless until transcribed. ASR is also a "
            "complete interview topic: it combines signal processing, sequence modelling, search and "
            "measurement. Word error rate alone hides the errors that matter - a name, a number or a "
            "negation wrong can invert the meaning of an otherwise perfect sentence."
        ),
        "where": [
            "Meeting transcription and notes",
            "Voice commands and voice agents",
            "Captions and accessibility",
            "Call-centre and support analytics",
            "Search over podcasts and videos",
        ],
        "how": [
            "Preprocess: mono, typically 16 kHz, normalise loudness, and cut silence with VAD so the model does not hallucinate on noise.",
            "Extract features: a log-Mel spectrogram with a short window and hop (for example 25 ms and 10 ms) is the standard input.",
            "Run an acoustic model: CTC, an attention encoder-decoder, or a streaming RNN-T; the output is a distribution over tokens per frame.",
            "Decode: greedy takes the best token per frame, collapses repeats and removes blanks; prefix beam search keeps several hypotheses and sums the alignments that reach each one.",
            "Understand CTC: the blank separates repeated characters, and many alignments map to the same label sequence, so the best path is not the best label sequence.",
            "Add a language model or bias list for domain vocabulary, and weight it against the acoustic score.",
            "Post-process: punctuation, capitalisation, inverse text normalisation (spoken 'twenty one' to '21') and a glossary correction for names.",
            "Evaluate: normalise both sides, compute WER = (substitutions + deletions + insertions) / reference words, and slice by category (names, numbers, negation, noise, accents).",
            "For streaming: emit partial hypotheses, endpoint with VAD plus a timeout, and measure latency separately from accuracy.",
            "Adapt to the domain with a prompt or bias list first, fine-tuning or a correction model later.",
        ],
        "tradeoffs": [
            "Greedy vs beam search: greedy is fast and often fine, but it optimises the path, not the label sequence; beam search buys accuracy with compute.",
            "Model size vs latency: a larger model is more accurate and slower, which matters on-device and in streaming.",
            "Streaming vs batch: streaming gives partials and low latency but sees less context; batch is more accurate but waits for the end.",
            "On-device vs cloud: on-device is private, free per request and works offline but is limited; cloud is stronger but costs money, latency and a privacy review.",
            "Language-model weight: a stronger LM fixes spelling and hurts on names, numbers and code-switching.",
            "WER vs semantic quality: WER is cheap and comparable, but two systems with the same WER can differ enormously in the errors users notice.",
        ],
        "architecture": [
            "audio -> preprocess (mono, resample, normalise) -> VAD -> features (log-Mel)",
            "features -> acoustic model (CTC / attention / RNN-T) -> frame distributions",
            "decoder: prefix beam search + optional LM / bias list -> token sequence",
            "post-process: punctuation, casing, ITN, glossary -> text",
            "evaluation: normalise -> align -> WER overall and per category",
        ],
        "worked_example": (
            "Four frames over the alphabet blank, a, b. Frames 1-2 prefer a slightly, frames 3-4 prefer b "
            "slightly, but blank is 0.55 in every frame. Greedy picks blank four times and returns the "
            "empty string. Prefix beam search finds 'ab' with probability 0.4865, because every alignment "
            "that contains an a in the first half and a b in the second half collapses to 'ab' - the mass "
            "is spread over many paths. The exact CTC forward algorithm confirms 0.4865, and 'a' and 'b' "
            "tie at 0.2110. Word error rate then shows why normalisation matters: 'the cat sat' vs 'the "
            "hat sat' is 0.3333, but 'twenty one' vs '21' scores 1.0 until both are normalised."
        ),
        "skeleton": """FRAMES = [
    {"_": 0.55, "a": 0.45, "b": 0.00},
    {"_": 0.55, "a": 0.45, "b": 0.00},
    {"_": 0.55, "a": 0.00, "b": 0.45},
    {"_": 0.55, "a": 0.00, "b": 0.45},
]

def greedy(frames):
    # TODO: best char per frame, collapse repeats, drop blanks
    ...

def beam_search(frames, width=4):
    # TODO: prefix -> (p_blank, p_non_blank), repeat rules, prune
    ...

def wer(reference, hypothesis):
    # TODO: word-level edit distance divided by reference length
    ...
""",
        "implementation": """FRAMES = [
    {"_": 0.55, "a": 0.45, "b": 0.00},
    {"_": 0.55, "a": 0.45, "b": 0.00},
    {"_": 0.55, "a": 0.00, "b": 0.45},
    {"_": 0.55, "a": 0.00, "b": 0.45},
]


def greedy(frames):
    best = [max(probs, key=probs.get) for probs in frames]
    out = []
    previous = None
    for char in best:
        if char != previous and char != "_":
            out.append(char)
        previous = char
    return "".join(out)


def beam_search(frames, width=4):
    beams = {"": (1.0, 0.0)}  # prefix -> (probability ending in blank, ending in a character)
    for probs in frames:
        nxt = {}

        def add(prefix, blank, non_blank):
            old_blank, old_non_blank = nxt.get(prefix, (0.0, 0.0))
            nxt[prefix] = (old_blank + blank, old_non_blank + non_blank)

        for prefix, (p_blank, p_non_blank) in beams.items():
            total = p_blank + p_non_blank
            add(prefix, total * probs["_"], 0.0)
            for char, p in probs.items():
                if char == "_" or p == 0.0:
                    continue
                if prefix.endswith(char):
                    add(prefix, 0.0, p_non_blank * p)
                    add(prefix + char, 0.0, p_blank * p)
                else:
                    add(prefix + char, 0.0, total * p)
        ranked = sorted(nxt.items(), key=lambda kv: (-(kv[1][0] + kv[1][1]), kv[0]))
        beams = dict(ranked[:width])
    return sorted(beams.items(), key=lambda kv: (-(kv[1][0] + kv[1][1]), kv[0]))


def label_probability(frames, label):
    # Exact CTC probability: sum over every alignment that collapses to label.
    extended = ["_"]
    for char in label:
        extended += [char, "_"]
    dp = [0.0] * len(extended)
    dp[0] = frames[0]["_"]
    if len(extended) > 1:
        dp[1] = frames[0].get(extended[1], 0.0)
    for probs in frames[1:]:
        nxt = [0.0] * len(extended)
        for state, char in enumerate(extended):
            p = probs.get(char, 0.0)
            nxt[state] += dp[state] * p
            if state >= 1:
                nxt[state] += dp[state - 1] * p
            if state >= 2 and char != "_" and extended[state - 2] != char:
                nxt[state] += dp[state - 2] * p
        dp = nxt
    return dp[-1] + (dp[-2] if len(extended) > 1 else 0.0)


def wer(reference, hypothesis):
    ref, hyp = reference.split(), hypothesis.split()
    previous = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, start=1):
        current = [i]
        for j, h in enumerate(hyp, start=1):
            cost = 0 if r == h else 1
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost))
        previous = current
    return previous[-1] / len(ref)


print("greedy:", repr(greedy(FRAMES)))
for prefix, (p_blank, p_non_blank) in beam_search(FRAMES):
    print(f"beam {prefix!r}: {p_blank + p_non_blank:.4f}")
print(f"exact P('ab'): {label_probability(FRAMES, 'ab'):.4f}")
print(f"WER('the cat sat', 'the hat sat'): {wer('the cat sat', 'the hat sat'):.4f}")
print(f"WER('twenty one', '21'): {wer('twenty one', '21'):.4f}")
""",
        "line_notes": [
            "max(probs, key=probs.get) takes the single best character per frame; greedy never looks ahead and never sums alternatives.",
            "The collapse loop compares with the previous frame character including the blank, so 'a a' becomes 'a' while 'a _ a' becomes 'aa'.",
            "Beam state keeps the probability of ending in a blank separate from ending in a character, because a repeated character is only a new character after a blank.",
            "In the repeat branch, staying on the prefix consumes a non-blank repeat, while extending consumes a repeat that followed a blank.",
            "Pruning by total probability keeps the width best prefixes; a width of one degenerates towards greedy behaviour.",
            "label_probability is the CTC forward algorithm over the extended label with blanks; it is the ground truth used to check the beam scores.",
            "WER is word-level edit distance divided by the reference length; insertions make it exceed 1.0.",
        ],
        "expected_output": """greedy: ''
beam 'ab': 0.4865
beam 'b': 0.2110
beam 'a': 0.2110
beam '': 0.0915
exact P('ab'): 0.4865
WER('the cat sat', 'the hat sat'): 0.3333
WER('twenty one', '21'): 1.0000
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the average WER drops from 18 to 15 percent, but support tickets about wrong names "
            "and numbers go up. Diagnose by slicing the errors by category instead of trusting the average: "
            "align reference and hypothesis per utterance, count substitutions on names, digits and "
            "negations, and listen to the worst examples. A common cause is a stronger language model that "
            "fixes grammar while rewriting rare names into common words. Another is a normalisation "
            "mismatch: the reference says '21' and the hypothesis says 'twenty one', so a correct answer is "
            "scored as an error - normalise both sides before concluding anything. Fix the metric, then the "
            "bias list or glossary, then the LM weight, and re-run the same evaluation set so the comparison "
            "is fair."
        ),
        "followups": [
            {
                "q": "Why can greedy decoding return a different answer from beam search?",
                "a": "Greedy takes the most likely token at each frame and collapses the result. That is the single most likely alignment path, not the most likely label sequence: many paths can collapse to the same text, and their probabilities add. Beam search keeps several prefixes and sums the paths reaching each one, so a label whose individual paths are never the argmax can still win overall - exactly what happens in the lesson example.",
            },
            {
                "q": "WER improved but users are unhappier. How?",
                "a": "The average hides the distribution. If the improvement comes from easy, frequent words while names, numbers and negations get worse, users notice the worse ones. Also check that the evaluation set matches production (accents, noise, domain terms) and that normalisation is consistent. Always report WER per category and inspect the worst utterances, not just the mean.",
            },
            {
                "q": "How do you make the model recognise your company's product names?",
                "a": "In order of cost: post-correct with a glossary, bias the decoder with a word list or prompt, add domain text to the language model, and only then fine-tune. Measure each on a held-out set of real names. A glossary fix is transparent and reversible; a fine-tune can regress general speech. Always keep a list of false corrections too.",
            },
            {
                "q": "Streaming or batch ASR?",
                "a": "Streaming for live captions, voice agents and barge-in, where partial hypotheses and low latency matter; batch for meetings and files, where full context gives better accuracy. Streaming models use chunked or look-ahead attention and RNN-T-style decoding; the engineering cost is endpointing and partial stability, and you should measure latency per stage separately from WER.",
            },
            {
                "q": "Why do ASR models hallucinate on silence?",
                "a": "The model was trained to produce text from audio, including noisy and weakly labelled data, and the decoder has a language-model prior that prefers fluent output. Given silence or noise, there is no strong acoustic evidence, so the prior fills in a plausible phrase. The practical fixes are VAD before the model, a no-speech probability, and rejecting low-confidence segments - not a bigger model.",
            },
        ],
        "spoken_answer": (
            "ASR is a pipeline: preprocess to mono 16 kHz, cut silence with VAD, compute log-Mel "
            "features, run an acoustic model, decode, and post-process. The decoder is where the "
            "interesting theory lives. With CTC, the model emits a blank and characters, repeats are "
            "collapsed, and many alignments map to the same text. Greedy takes the best path per frame, "
            "which is not the best text; prefix beam search keeps several hypotheses and sums the paths "
            "that reach each one. I evaluate with WER after normalising both sides, and I slice by "
            "names, numbers, negation, noise and accent, because the average hides the errors users "
            "actually notice. For the product I add VAD to avoid hallucinations on silence, a glossary "
            "for domain terms, and a streaming mode with endpointing when latency matters."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py grades a candidate answer against reference points with a model, and explicitly says it is not a keyword counter. Why is WER the wrong metric for that job, and what is the right one?",
                "a": "A candidate answer is free text that may be correct in many wordings; WER would punish paraphrase and reward copying. The judge needs semantic correctness against the reference points, plus detection of wrong claims - which is why judge.py asks for a verdict per point and a why-followup. WER is for transcription, where there is one reference string. See the SYSTEM_RULES and judge_prompt in app/coach/judge.py.",
            },
            {
                "q": "app/coach/content/extended.py lists nlp-tokenization as a prerequisite of speech-asr. Why does an ASR topic depend on tokenization?",
                "a": "Because the output is text that must be normalised and scored: WER is computed over tokens, inverse text normalisation turns spoken numbers into digits, punctuation and glossary correction operate on tokens, and domain terms are often multi-word. Without a tokenization model, 'twenty one' versus '21' is a false error. See the speech track in app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/coverage.py maps both Audio transcription and Audio understanding to speech-asr. Is that a defensible simplification?",
                "a": "Partially: transcription is the entry point for both, and an ASR transcript plus an LLM covers much of understanding. But 'understanding' can also mean audio embeddings, speaker identity or emotion, which are different models. A reviewer should ask for the mapping's justification, the same way they question a catch-all exception. See app/coach/coverage.py lines 231-234.",
            },
            {
                "q": "The implementations in this repo's deep-part files must be deterministic and runnable. What does that require of an ASR example, and what would you assert in CI?",
                "a": "No microphone, no network and no model download: fixed frame probabilities, a fixed alphabet and exact printed output. CI would exec the implementation and compare stdout to expected_output, and separately assert that the greedy and beam results differ and that the exact forward probability matches the beam score. That is the same pattern as tests/test_coach_coding.py running reference solutions per case.",
            },
            {
                "q": "app/coach/static/coach.js shows a character counter for answer boxes. Why is character count a weak proxy for transcription quality, and what would you show instead?",
                "a": "Length says nothing about correctness: a longer transcript can be more complete or more full of insertions. For ASR you would show WER against a reference, per-category error counts, and confidence or no-speech flags. For a typed answer, the counter is fine because its purpose is effort feedback, not quality. See the data-counter-for block in app/coach/static/coach.js.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set the beam width to 1 and see how close it comes to greedy. "
            "Change one probability so greedy finally returns 'ab', and explain what changed. Finally "
            "normalise 'twenty one' to '21' before scoring and re-run the last WER line."
        ),
        "common_errors": [
            "Comparing WER without normalising text (digits, casing, punctuation).",
            "Judging the system from one transcript instead of per-category errors.",
            "Ignoring insertions because they do not appear in a diff of words.",
            "Comparing WER across different datasets or references.",
            "Skipping VAD and then blaming the model for hallucinations.",
            "Assuming the best path is the best label sequence.",
        ],
        "modifications": [
            "Add character error rate and compare it with WER on the same pair.",
            "Add a glossary post-correction that fixes a deliberately misspelled name.",
            "Print the substitution pairs from the WER alignment.",
            "Add a toy language model that prefers 'ab' and show the beam reordering.",
        ],
        "challenge": (
            "Implement lexicon-constrained beam search: only allow prefixes that can still form a word "
            "in a small vocabulary. Show that a domain term is recovered without retraining, and that a "
            "too-small vocabulary blocks a correct answer."
        ),
        "interview": [
            {"q": "Walk me through an ASR pipeline end to end.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does WER improve while the product gets worse?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain CTC and why greedy decoding is not optimal.", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you add domain vocabulary without retraining?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "Streaming vs batch ASR - what changes?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "prof-code-review": {
        "depth": "full",
        "intro": (
            "In one sentence: a code review is a prioritised, respectful inspection of a change's "
            "problem, tests, correctness and design - with style handled by tools and must-fix "
            "separated from nits. This topic covers the checklist, severity levels, working code, a "
            "review-priority bug and the follow-ups."
        ),
        "what": (
            "Systematic feedback on a proposed change before it merges. A good review checks the "
            "problem the change solves, whether the tests prove the behaviour, the edge cases and "
            "error paths, security and data safety, and the design - in that order - and labels each "
            "comment as must-fix, question, suggestion or nit. Style is delegated to formatters and "
            "linters; the human review is for intent, evidence and risk."
        ),
        "why": (
            "Defects caught before merge are cheaper than incidents, and the review spreads context "
            "so more than one person understands the code. But a review is also a blocking dependency "
            "for the author, and a pile of style nits can hide a real bug. Prioritising and separating "
            "blocking from non-blocking feedback is what makes reviews both fast and useful. It is "
            "also a core interview signal: how you reason about someone else's code and how you "
            "disagree."
        ),
        "where": [
            "Pull requests in every team",
            "Design docs and architecture proposals",
            "Test and migration changes",
            "Incident follow-ups",
            "AI-generated code that still needs a human owner",
        ],
        "how": [
            "Read the description first: what problem, what approach, what is out of scope. If that is unclear, ask before reading the diff.",
            "Read the tests next: do they fail without the change, do they prove the behaviour, and do they cover the edge cases?",
            "Read the diff top-down with the problem in mind; check correctness, error paths, boundaries, concurrency, security and data handling.",
            "Check the operational surface: migrations, backwards compatibility, configuration, logging (no secrets or PII), and rollback.",
            "Classify each finding: must-fix (correctness, security, data loss, broken tests), question (unclear intent or missing evidence), suggestion (a better approach), nit (taste - never blocking).",
            "Write the comment about the code, not the person: explain why, propose an alternative, and ask when uncertain.",
            "Approve when the intent is sound even if nits remain; use request-changes only for must-fix items.",
            "Respond quickly - a review blocks the author - and re-review the delta, not the whole diff.",
            "For generated code, verify the behaviour and the tests yourself; fluency is not correctness.",
        ],
        "tradeoffs": [
            "Thoroughness vs latency: a deep review costs the author a day; a fast one may miss a bug. Match depth to risk.",
            "Many comments vs a few priorities: exhaustive comments teach but bury the must-fix; prioritised feedback is actionable.",
            "Async vs pairing: async scales across time zones but loses nuance; pairing is faster for hard design problems.",
            "Block vs approve-with-comments: blocking protects correctness but costs momentum; approve with nits keeps trust.",
            "Automation vs human judgement: formatters, linters and type checkers handle mechanics; humans handle intent, design and evidence.",
            "Small PRs vs fewer PRs: small diffs review better but cost overhead; a 2,000-line PR often gets a rubber stamp.",
        ],
        "architecture": [
            "author: problem -> change + tests + description -> CI (lint, types, tests)",
            "reviewer: context -> tests -> diff -> findings labelled by severity -> comments",
            "author: revision -> re-review of the delta -> approval -> merge",
            "post-merge: the review checklist feeds incident analysis and onboarding",
        ],
        "worked_example": (
            "A diff changes average() and adds a risky() function that calls eval on text. The review "
            "helper finds four things: a must-fix on eval, a question because behaviour changed with no "
            "test change, a suggestion for the leftover TODO, and a nit for a line over 80 characters. "
            "The verdict is request changes. Adding a test removes the question but not the must-fix. "
            "After the eval is replaced and the TODO is resolved, the same diff - now with a test - has "
            "no findings and the verdict is approve. The point is not the linter: it is that must-fix "
            "and nits are visibly different priorities."
        ),
        "skeleton": """RULES = [
    # TODO: (check, severity, message) for eval, bare except, secrets, TODO, long lines
]

def review(diff):
    # TODO: parse + lines and hunk headers, apply rules, add a test question
    ...

def verdict(findings):
    # TODO: must-fix -> request changes; question -> comment; else approve
    ...
""",
        "implementation": """RULES = [
    (lambda line: "eval(" in line, "must-fix", "eval executes arbitrary code; use ast.literal_eval or json.loads"),
    (lambda line: line.strip().startswith("except") and line.strip().endswith(":"), "must-fix", "bare except hides every error; catch the expected exception"),
    (lambda line: any(f"{name} = " in line for name in ("password", "api_key", "secret")), "must-fix", "hardcoded secret; read it from the environment"),
    (lambda line: "TODO" in line or "FIXME" in line, "suggestion", "unfinished marker; link an issue or finish it"),
    (lambda line: len(line) > 80, "nit", "line longer than 80 characters"),
]

CODE_ONLY = '''diff --git a/app/calc.py b/app/calc.py
--- a/app/calc.py
+++ b/app/calc.py
@@ -1,5 +1,10 @@
 def average(values):
     if not values:
         raise ValueError("empty")
-    return sum(values) / len(values)
+    total = sum(values)
+    return total / len(values)
+
+def risky(text):
+    # TODO: validate first, then this comment makes the line far too long for the house style
+    return eval(text)
'''

WITH_TEST = CODE_ONLY + '''diff --git a/tests/test_calc.py b/tests/test_calc.py
--- a/tests/test_calc.py
+++ b/tests/test_calc.py
@@ -1,2 +1,6 @@
+def test_average_rejects_empty():
+    with pytest.raises(ValueError):
+        average([])
'''

FIXED = '''diff --git a/app/calc.py b/app/calc.py
--- a/app/calc.py
+++ b/app/calc.py
@@ -1,5 +1,8 @@
 def average(values):
     if not values:
         raise ValueError("empty")
-    return sum(values) / len(values)
+    total = sum(values)
+    return total / len(values)
diff --git a/tests/test_calc.py b/tests/test_calc.py
--- a/tests/test_calc.py
+++ b/tests/test_calc.py
@@ -1,2 +1,6 @@
+def test_average_rejects_empty():
+    with pytest.raises(ValueError):
+        average([])
'''


def review(diff):
    findings = []
    paths = set()
    path = ""
    line_no = 0
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
            paths.add(path)
        elif line.startswith("@@"):
            plus = line.split("+", 1)[1]
            line_no = int(plus.split(",", 1)[0])
        elif line.startswith("+") and not line.startswith("+++"):
            for check, severity, message in RULES:
                if check(line[1:]):
                    findings.append((severity, path, line_no, message))
            line_no += 1
        elif line.startswith("-") and not line.startswith("---"):
            continue
        else:
            line_no += 1
    if paths and not any(p.startswith("tests/") or "test_" in p for p in paths):
        findings.append(("question", "tests", 0, "behaviour changed without a test change; what proves it?"))
    order = {"must-fix": 0, "question": 1, "suggestion": 2, "nit": 3}
    return sorted(findings, key=lambda f: (order[f[0]], f[1], f[2]))


def verdict(findings):
    severities = {severity for severity, *_ in findings}
    if "must-fix" in severities:
        return "request changes"
    if "question" in severities:
        return "comment, do not block"
    return "approve"


for label, diff in (("code only", CODE_ONLY), ("with a test", WITH_TEST), ("fixed", FIXED)):
    findings = review(diff)
    print(f"--- {label} ---")
    for severity, path, line, message in findings:
        location = f"{path}:{line}" if line else path
        print(f"{severity:10} {location} {message}")
    print("verdict:", verdict(findings))
""",
        "line_notes": [
            "The hunk header is parsed for the new-file line number, so every comment points at the line the author sees.",
            "Only added lines are inspected; a removed line is context for the reviewer, not new code.",
            "The rules are deliberately dumb heuristics - they encode review instincts, not understanding.",
            "A test question is added from the set of changed paths, because 'no test change' is a property of the whole diff.",
            "Severity ordering puts must-fix first: the reader must not have to hunt for the blocking item.",
            "The verdict is derived from the severities, so an approval is a claim that nothing blocking remains.",
        ],
        "expected_output": """--- code only ---
must-fix   app/calc.py:9 eval executes arbitrary code; use ast.literal_eval or json.loads
question   tests behaviour changed without a test change; what proves it?
suggestion app/calc.py:8 unfinished marker; link an issue or finish it
nit        app/calc.py:8 line longer than 80 characters
verdict: request changes
--- with a test ---
must-fix   app/calc.py:9 eval executes arbitrary code; use ast.literal_eval or json.loads
suggestion app/calc.py:8 unfinished marker; link an issue or finish it
nit        app/calc.py:8 line longer than 80 characters
verdict: request changes
--- fixed ---
verdict: approve
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a change was approved with a green CI, and a week later a bug report shows the "
            "new behaviour was never tested - the added test asserted the old behaviour and passed "
            "before and after. Diagnose by checking out the parent commit and running the new test: it "
            "must fail without the change. The reviewer's mistake was reading the diff but not the test "
            "semantics, and trusting the green badge. A second version: a huge PR where the reviewer "
            "reads the last file carefully and skims the rest, so the must-fix in file one is missed. "
            "The fix is process, not effort: ask for small PRs, read tests first, and label findings by "
            "severity so the blocking one cannot hide among nits."
        ),
        "followups": [
            {
                "q": "What do you look for first in a pull request?",
                "a": "The problem and the tests. If the description does not say what breaks and why, I ask before reading the diff. Then I check whether the tests would fail without the change and cover the edge cases. Only then do I read the implementation for correctness, security and design. Style comes last and mostly from tooling.",
            },
            {
                "q": "How do you review a very large PR?",
                "a": "Ask the author to split it first, or agree on a reading order (schema, tests, core path, then the rest). Review by commit or by file group, take notes, and post one prioritised summary rather than fifty scattered comments. If it cannot be split, pair on the risky part. A rubber-stamped 2,000-line diff is worse than an honest 'I can only review this properly in pieces'.",
            },
            {
                "q": "How do you give critical feedback without demotivating the author?",
                "a": "Comment on the code, not the person; assume good intent; explain the why and offer an alternative; use questions when uncertain ('what happens if values is empty?') and reserve firm statements for real must-fix items. Acknowledge what was done well. The goal is a better change and a better author, not a winning argument.",
            },
            {
                "q": "When do you block a merge?",
                "a": "For must-fix findings: correctness bugs, security or privacy issues, data loss, broken or missing tests for risky behaviour, migrations that cannot roll back safely. Not for style, naming preferences or a different-but-valid design - those are suggestions. If I am unsure whether something is blocking, I say so and ask, rather than hiding the uncertainty in an approval.",
            },
            {
                "q": "How do you review AI-generated code?",
                "a": "The same as any code, with less benefit of the doubt: read it for what it actually does, run the tests, and check that the tests are meaningful rather than generated to match the implementation. Look for plausible but wrong APIs, silent exception handling, invented configuration and missing edge cases. The author still owns it - 'the model wrote it' is not a review.",
            },
        ],
        "spoken_answer": (
            "I review in order: problem, tests, correctness, design, nits. First I read the description "
            "and ask whether the change solves the stated problem. Then I read the tests - would they fail "
            "without the change, do they cover the edge cases? Then the diff, looking for error paths, "
            "boundaries, security, data handling, migrations and logging. I label every comment as "
            "must-fix, question, suggestion or nit, and I keep nits out of the way of the blocking item. I "
            "explain why and propose an alternative instead of just saying 'this is wrong'. If the intent "
            "is sound I approve with nits rather than blocking on taste. And I try to respond quickly, "
            "because a review is a dependency for the author. The mistake I look for most is a green CI "
            "being treated as proof - tests can assert the wrong thing."
        ),
        "project_drill": [
            {
                "q": "tests/test_coach_labs.py checks that every deep blueprint has non-empty keys and exactly five follow-ups. What does it not check, and what would you ask for in review?",
                "a": "It does not execute the implementation, compare stdout with expected_output, check that project_drill answers cite real repo files, or validate that interview evidence is honest. A reviewer should ask for a test that execs each implementation and asserts the exact output - a blueprint with a broken lesson is worse than a missing one. See test_deep_blueprints_are_full_and_complete in tests/test_coach_labs.py.",
            },
            {
                "q": "docs/TEST_RESULTS.md reports 344 passed in about 57 minutes. What questions do you ask before trusting that number?",
                "a": "Were any tests skipped or xfailed, and why? Was the browser suite included? Is the count from this branch and this commit? Are there flaky tests hidden by a rerun? The document is honest about the environment and has a 'what is not tested' section, which is exactly what a good report should have. A count without skips and environment is not evidence. See docs/TEST_RESULTS.md.",
            },
            {
                "q": "app/db/base.py applies additive column migrations at startup. What migration risks would you flag in review?",
                "a": "ALTER TABLE on a large table can lock or rewrite; adding a NOT NULL column with a default may backfill; the migration runs in every process that starts, so it must be idempotent (this one checks existing columns); there is no down migration; and a PostgreSQL dialect branch exists but is untested here. I would also ask for a test that opens an old database and verifies the upgrade preserves rows. See COLUMN_MIGRATIONS in app/db/base.py.",
            },
            {
                "q": "app/coach/content/__init__.py validate() collects content problems into a list, app/coach/seed.py raises on them, and tests/test_coach_content.py asserts the list is empty. Should CI also fail on a non-empty result, and what comment would you write on a PR that adds a topic without a question?",
                "a": "It already fails in two places: seed_all raises before writing, and the content test asserts an empty list - so CI does fail, provided the test runs. My review comment would still ask the author to add an authored question or mark the topic planned, because the failure appears at seed time with a generic message. I would also check that the validation message names the topic, so the next person does not have to bisect the registry. See validate() and seed_all.",
            },
            {
                "q": "app/config.py defaults secret_key to 'change-me-in-your-own-env'. Is that a must-fix in a PR?",
                "a": "Not by itself: a safe placeholder that forces override is better than a random default that hides misconfiguration. It becomes must-fix if a deployment path can silently run with the default - for example a production start that does not check it. My review comment would ask for a startup check that refuses the default outside development, and for confirmation that .env is gitignored (docs/SECURITY.md says it is).",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a rule that flags a removed test line as must-fix and "
            "re-run the fixed diff. Then add a noqa mechanism: a line ending in '# noqa' suppresses its "
            "findings, and show which finding disappears. Finally make the verdict block on questions "
            "too, and explain when that strictness is worth the friction."
        ),
        "common_errors": [
            "A flood of style nits hiding the one must-fix comment.",
            "Approving because CI is green without reading what the tests assert.",
            "Blocking a merge on personal taste.",
            "Reviewing the diff without the problem or the description.",
            "Leaving a review for days while the author is blocked.",
            "Treating generated code as reviewed because it looks fluent.",
        ],
        "modifications": [
            "Add a noqa suppression and re-run the same diff.",
            "Add a rule that flags a changed migration file without a new migration entry.",
            "Print findings grouped by file instead of severity and compare readability.",
            "Emit a ready-to-paste review comment with a suggested alternative for each rule.",
        ],
        "challenge": (
            "Pick a real commit from this repository with git show, review it against the checklist, "
            "and write three comments labelled must-fix, question and nit. Decide the verdict, then "
            "compare your findings with the commit message and the tests that were added."
        ),
        "interview": [
            {"q": "What do you look for first in a PR?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you review a huge change?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you block a merge?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you give critical feedback?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you review AI-generated code?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
}
