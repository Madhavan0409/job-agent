"""Deep-topic batch: frontend testing, mobile performance, conflict answers,
averages, tenses and blood relations.

Hand-authored blueprints for topics that only had the guided version. No app
imports happen here: this module is a plain data file, loaded by
``deep_topics.py`` through the ``deep_part_*.py`` glob.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "fe-testing": {
        "depth": "full",
        "intro": (
            "In one sentence: a frontend test should fail when the user-visible behaviour breaks, "
            "not when a class name changes - so query the UI the way a user (or a screen reader) "
            "does, and mock only the boundary. This lesson covers the levels, the queries, working "
            "code, a flaky-test bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Frontend testing is running UI logic and user flows in a controlled environment: pure "
            "functions as unit tests, a real component with a fake network as an integration test, "
            "and a browser driving the critical path as an end-to-end test."
        ),
        "why": (
            "The UI is where data, state and people meet, and it breaks in ways types do not catch: "
            "a loading state that never ends, an error swallowed, a button unreachable by keyboard. "
            "Tests give you confidence to refactor, document what the page promises, and double as "
            "accessibility checks when you query by role and accessible name."
        ),
        "where": [
            "A form submit flow with validation and a network error",
            "A loading, empty or error state",
            "A component library that many pages depend on",
            "Routing and permission guards",
            "An accessibility regression (a button with no name)",
            "A critical signup or checkout path",
        ],
        "how": [
            "Pick the cheapest level that can catch the bug: a unit test for pure logic, an integration test for a rendered component, a browser only for a critical path.",
            "Query the way a user does: role plus accessible name first, label or visible text second, test id last.",
            "Render the real component and fake only the boundary: network, clock, storage, navigation.",
            "Drive it with real events (click, type, submit), not by calling internal methods.",
            "Assert the user-visible outcome: text, role, focus, URL - not internal state or CSS classes.",
            "Cover the states: loading, empty, error, success, disabled and retry.",
            "Keep it deterministic: fixed data, no sleeps, await the UI, reset shared state.",
            "Treat a flaky test as a bug in the test or the app; fix it instead of retrying it away.",
        ],
        "tradeoffs": [
            "Unit vs integration vs E2E: units are fast and precise but prove little about the whole page; E2E is realistic but slow and flaky; integration is the usual sweet spot.",
            "Mocking the boundary vs mocking everything: boundary mocks keep the component real; mocking every child turns the test into a wiring check.",
            "Role queries vs test ids: roles reflect what users get; ids survive refactors but assert nothing about the experience.",
            "Snapshot vs behavioural assertion: snapshots are cheap to write but often approved without reading, and they fail on harmless markup changes.",
            "Coverage vs confidence: a high line percentage says nothing about whether the important flows work.",
            "Real browser vs jsdom: fidelity vs speed; layout and focus need a browser, most logic does not.",
        ],
        "architecture": [
            "arrange: render with providers and a fake boundary (network handler, fake clock)",
            "act: drive the UI with user events",
            "assert: role, name, text, focus, and the calls made to the boundary",
            "levels: many unit tests, fewer integration tests, a thin E2E layer on critical paths",
            "CI: unit and integration on every commit; E2E on the critical path before release",
        ],
        "worked_example": (
            "The same page is refactored: 'btn btn-primary' becomes 'c-button c-button--solid'. A test "
            "that queries the class now fails even though the button is unchanged for users; a test that "
            "queries role=button and name 'Submit application' still passes. The reverse also matters: "
            "rename the button text to 'Send application' and the role test fails while the class test "
            "happily passes. That is the whole argument in one example: query what the user experiences."
        ),
        "skeleton": """PAGE = [
    {"role": "button", "name": "Submit application", "css": "btn"},
    {"role": "alert", "name": "Email is required", "css": "error"},
]


def by_role(page, role, name=None):
    # TODO: filter by role and optional accessible name
    ...


def by_css(page, cls):
    # TODO: filter by one class token
    ...


# TODO: print pass/FAIL for both queries before and after a refactor
""",
        "implementation": """PAGE_V1 = [
    {"role": "button", "name": "Submit application", "css": "btn btn-primary"},
    {"role": "textbox", "name": "Email", "css": "input"},
    {"role": "alert", "name": "Email is required", "css": "error"},
]

# A refactor: same user-visible roles and names, different markup and classes.
PAGE_V2 = [
    {"role": "button", "name": "Submit application", "css": "c-button c-button--solid"},
    {"role": "textbox", "name": "Email", "css": "field__input"},
    {"role": "alert", "name": "Email is required", "css": "callout callout--danger"},
]


def by_role(page, role, name=None):
    return [el for el in page if el["role"] == role and (name is None or el["name"] == name)]


def by_css(page, cls):
    return [el for el in page if cls in el["css"].split()]


def check(label, hits):
    print(f"{label}: {'pass' if len(hits) == 1 else 'FAIL'} ({len(hits)} match)")


for version, page in (("v1", PAGE_V1), ("v2", PAGE_V2)):
    check(f"{version} role=button", by_role(page, "button", "Submit application"))
    check(f"{version} role=alert", by_role(page, "alert"))
    check(f"{version} class=btn", by_css(page, "btn"))

print("--- network boundary ---")
calls = []


def fake_fetch(email):
    calls.append(email)
    return 201 if "@" in email else 400


def submit(fetch, email):
    return "saved" if fetch(email) == 201 else "error"


print("submit valid:", submit(fake_fetch, "a@b.com"))
print("submit invalid:", submit(fake_fetch, "not-an-email"))
print("network calls:", calls)""",
        "line_notes": [
            "`by_role` filters on role and accessible name: the same pair a screen reader announces.",
            "`by_css` is here only to show what a refactor does to a class-based test.",
            "PAGE_V2 has the same roles and names but different classes: the role tests survive, the class test does not.",
            "`fake_fetch` records its calls, so a test can assert both the result and that the boundary was hit exactly twice.",
            "No real network is involved: the boundary is a function passed in, which is also what makes the error path easy to test.",
        ],
        "expected_output": """v1 role=button: pass (1 match)
v1 role=alert: pass (1 match)
v1 class=btn: pass (1 match)
v2 role=button: pass (1 match)
v2 role=alert: pass (1 match)
v2 class=btn: FAIL (0 match)
--- network boundary ---
submit valid: saved
submit invalid: error
network calls: ['a@b.com', 'not-an-email']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A UI test passes alone and fails in the suite. The usual causes, in order: shared state "
            "(a module-level mock or a DOM left mounted), real time (a sleep racing the UI), unresolved "
            "async work (asserting before the fetch resolves), and order dependence (test A leaves a "
            "cache). Diagnose by running the single test, then the file, then the suite, and printing "
            "the DOM at the moment of failure. Do not add a longer sleep. Fix it by resetting mocks and "
            "the DOM between tests, awaiting findByRole instead of sleeping, using fake timers for a "
            "debounce, and giving each test its own data. A retry button hides the bug; it does not fix it."
        ),
        "followups": [
            {
                "q": "Why query by role and accessible name instead of a test id?",
                "a": "Role plus name is what a screen-reader user gets, so the query checks behaviour and accessibility at once. A test id is stable but asserts nothing about the experience; it is the fallback when no role or name exists. If a refactor breaks the role query, a real user is affected too.",
            },
            {
                "q": "What exactly should you mock in a frontend test?",
                "a": "The boundary: network, time, randomness, storage and navigation. Keep the component, its state and its children real. If you mock every child you are testing the wiring, and the test can pass while the feature is broken.",
            },
            {
                "q": "Why can a snapshot test give false confidence?",
                "a": "It only proves the markup changed, not that the UI works. Large snapshots are usually approved without being read, they fail on harmless formatting, and they pass when behaviour breaks without the markup changing. Use them for small intentional outputs and assert behaviour separately.",
            },
            {
                "q": "How do you test loading and error states without sleeps?",
                "a": "Make the boundary controllable: a pending promise for loading, a rejected promise or a 500 for error. Assert role=status or role=alert, then resolve and assert the success UI. findByRole waits for the change; a fixed sleep only guesses how long it takes.",
            },
            {
                "q": "What makes a UI test flaky, and how do you fix it?",
                "a": "Shared state, real timers, races with async updates, animation, network and order dependence. Isolate state, await the UI, fake time, use deterministic data, and run the test alone and in the suite. If it still flakes, delete the retry and fix the cause.",
            },
        ],
        "spoken_answer": (
            "I test the UI at the cheapest level that can catch the bug: pure logic as units, a rendered "
            "component with a fake boundary as integration, and a browser only for critical paths. I query "
            "by role and accessible name, because that is what a user of a screen reader gets and it makes "
            "the test an accessibility check too. I mock the network, clock and storage at the boundary, "
            "never the child components, and I assert what the user sees rather than internal state or "
            "class names. I cover loading, empty, error and success. Flaky tests are bugs: I fix the race "
            "or the shared state instead of adding sleeps or retries. Coverage is a hint, not the goal - "
            "the goal is confidence to refactor."
        ),
        "project_drill": [
            {
                "q": "tests/test_app_shell.py fetches /manifest.webmanifest and /sw.js through the real FastAPI app instead of asserting on the files. Why is that the right level?",
                "a": "Because the contract is that the app serves them at those URLs with the right content. Reading the files would pass even if a route were missing. The test checks short_name == 'Job Agent', the cache name and the /static/ guard - behaviour a user of the installed shell depends on.",
            },
            {
                "q": "The same test asserts 'startsWith(\"/static/\")' inside the service worker. Is that an implementation detail or a behaviour?",
                "a": "It is a privacy contract: the worker must never cache HTML or API responses, which can contain personal documents and approval decisions. Asserting the source guard is a compromise - a stronger test would request a non-static URL and assert nothing was cached. app/api/static/sw.js states the rule in its header comment.",
            },
            {
                "q": "How does tests/test_app_shell.py simulate a remote client without starting a second server?",
                "a": "It builds TestClient(app, client=(\"192.168.1.50\", 5000)), so the app sees a non-local address, and monkeypatches the environment for the token cases. That is deterministic, fast and needs no network: the boundary is the client address plus the environment.",
            },
            {
                "q": "app/coach/static/coach.js is about 2.5 KB of vanilla JS. What does that imply for testing?",
                "a": "There is little framework machinery to mock, so a DOM-based integration test with real events covers most of it. Layout, focus and print behaviour still need a browser. A small surface area is itself a testability win.",
            },
            {
                "q": "app/api/templates/base.html exposes a nav with real links and a form with a button. How would you test it accessibly?",
                "a": "Render it and query the navigation by role, each link by name, and the submit button by name; assert the form posts to the right URL and the confirm attribute is wired. If a control has no accessible name, fix the template rather than adding a test id.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then edit PAGE_V2 so the button's name becomes 'Send application'. "
            "Predict which checks fail before running: the role query should fail and the class query "
            "should pass. Then add a third page that keeps the name but changes the role to 'link' and "
            "explain the result."
        ),
        "common_errors": [
            "Asserting on CSS class names or internal component state.",
            "Treating a snapshot as proof that the UI works.",
            "Sleeping instead of awaiting the UI.",
            "Mocking every child component, then calling it an integration test.",
            "Testing only the happy path and never the loading or error state.",
            "A shared mock or DOM that leaks between tests.",
        ],
        "modifications": [
            "Add a loading state: a pending fake fetch, assert role=status, then resolve it.",
            "Add an error path: fake fetch raises, assert role=alert and that retry calls the boundary again.",
            "Replace the class query with a test id and explain what you gained and lost.",
            "Make the fake fetch return a 500 and check that submit() reports 'error'.",
        ],
        "challenge": (
            "Write the test suite for one form: success, validation error, network error and a disabled "
            "submit while the request is in flight. Use only role or label queries and one fake boundary, "
            "then delete every retry."
        ),
        "interview": [
            {"q": "How do you decide what to mock in a frontend test?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why do snapshot tests give false confidence?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you fix a flaky UI test?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-mobile-performance": {
        "depth": "full",
        "intro": (
            "In one sentence: mobile performance is measured, not felt - you pick a metric (startup, "
            "frame time, memory, battery), profile a release build on a low-end device, fix the biggest "
            "main-thread cost, and prove the change on the same scenario. This lesson shows the metrics, "
            "working code, a jank bug and the follow-ups."
        ),
        "what": (
            "Mobile performance is the measured cost of starting, drawing, storing and networking on a "
            "device with constrained CPU, memory, battery and thermal budget."
        ),
        "why": (
            "Users run apps on cheap phones with little memory, and they feel every dropped frame: jank "
            "during scroll, a slow cold start, an ANR, an out-of-memory kill, a flat battery. None of that "
            "shows up in a unit test. Measure it, set a budget, and keep it from regressing."
        ),
        "where": [
            "Cold start on a low-end phone",
            "Scrolling a long feed",
            "Image-heavy screens",
            "Network and offline behaviour",
            "Background sync and battery",
            "Memory leaks across navigation",
        ],
        "how": [
            "Define the metric first: cold start (TTID/TTFD), frame time and jank, peak memory, battery, network bytes.",
            "Profile a release build on a low-end device, not a debug build on a flagship.",
            "Find main-thread work: disk, network, database, JSON, bitmap decode, layout.",
            "Move it off the main thread, batch it, or cache it.",
            "Use lazy lists with stable keys and pagination instead of materialising every row.",
            "Decode images at the size you display them.",
            "Measure again on the same scenario, then set a budget and watch it in CI (baseline profile, Macrobenchmark).",
            "Fix one thing at a time; keep the before and after numbers.",
        ],
        "tradeoffs": [
            "Cache vs freshness and memory: a cache is faster until it is stale or fills the heap.",
            "Preloading vs startup: warming screens makes them instant but delays the first frame.",
            "Image quality vs decode memory: a full-resolution bitmap for a thumbnail can be the whole OOM.",
            "Background work vs battery: sync more often for freshness, less often for battery.",
            "Release profiling vs debuggability: release shows reality, but crash symbolication needs the mapping file.",
            "Native vs cross-platform: each has startup and bridge costs that must be measured, not assumed.",
        ],
        "architecture": [
            "startup: process -> app init -> first screen -> first frame -> usable content",
            "render: input -> main thread (measure/layout/draw) -> render thread -> GPU -> frame",
            "data: memory cache -> disk cache -> network; each layer trades freshness for speed",
            "memory: heap + bitmaps + native allocations; a leak keeps objects reachable after their screen dies",
            "measurement: Perfetto/Macrobenchmark on Android, Instruments on iOS, always release and low-end",
        ],
        "worked_example": (
            "Ten frames of main-thread work: 8, 9, 10, 22, 9, 8, 30, 9, 10, 8 ms against a 16.67 ms budget "
            "at 60 Hz. Two frames miss the deadline, so the user sees two drops. The 22 and 30 ms frames "
            "contain a 14 ms synchronous disk read; moving it off the main thread leaves 8 and 16 ms, and "
            "no frame misses. Separately, materialising 10,000 rows at 4 KB each costs 40,000 KB, while a "
            "20-row lazy window costs 80 KB. Both fixes are visible in one number before and after."
        ),
        "skeleton": """BUDGET_MS = 1000 / 60
FRAMES = [8, 9, 10, 22, 9, 8, 30, 9, 10, 8]


def summary(frames):
    # TODO: count frames over budget, max and mean
    ...


print(summary(FRAMES))
# TODO: move a 14 ms disk read off the main thread and print again
# TODO: compare 10,000 materialised rows with a 20-row window
""",
        "implementation": """BUDGET_MS = 1000 / 60
FRAMES = [8, 9, 10, 22, 9, 8, 30, 9, 10, 8]  # main-thread work per frame, in ms


def summary(frames):
    janky = sum(1 for ms in frames if ms > BUDGET_MS)
    return f"janky={janky}/{len(frames)} max={max(frames)}ms mean={sum(frames) / len(frames):.1f}ms"


print(f"frame budget at 60 Hz: {BUDGET_MS:.2f} ms")
print("before:", summary(FRAMES))

# Move a 14 ms synchronous disk read off the main thread.
OFFLOADED_MS = 14
after = [ms - OFFLOADED_MS if ms >= OFFLOADED_MS else ms for ms in FRAMES]
print("after: ", summary(after))

# Keep a lazy window instead of materialising every row.
ROWS = 10_000
ROW_KB = 4
print(f"rows materialised: {ROWS:,} ({ROWS * ROW_KB:,} KB)")
print(f"lazy window: 20 ({20 * ROW_KB} KB)")""",
        "line_notes": [
            "`BUDGET_MS = 1000 / 60` is the whole frame budget at 60 Hz: 16.67 ms for input, layout, draw and GPU.",
            "`summary` reports jank count, max and mean: the max is what the user feels, the mean hides it.",
            "`after` models moving the 14 ms disk read off the main thread; the 22 and 30 ms frames become 8 and 16 ms.",
            "16 ms is still under 16.67, but barely - the next feature on that frame will drop it again.",
            "The row comparison is the memory version of the same idea: materialise everything vs keep a bounded window.",
        ],
        "expected_output": """frame budget at 60 Hz: 16.67 ms
before: janky=2/10 max=30ms mean=12.3ms
after:  janky=0/10 max=16ms mean=9.5ms
rows materialised: 10,000 (40,000 KB)
lazy window: 20 (80 KB)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "'The app feels fine on my phone' - then a low-end device drops frames while scrolling. "
            "Diagnose in this order: confirm the device and build (release, low-end), record a Perfetto "
            "trace while scrolling, and look for GC pauses, bitmap decode, disk reads, deep layout passes "
            "and allocations inside onBindViewHolder. Check that the list recycles views, uses stable keys "
            "and has a bounded window. Watch memory across navigation - a growing heap points at a leak, "
            "not at the frame code. Fix one cause, then re-run the exact same scroll and compare the jank "
            "count and p95 frame time. Never declare victory from a mean."
        ),
        "followups": [
            {
                "q": "Why profile a release build on a low-end device?",
                "a": "Debug builds skip R8, add checks and run slower; a flagship hides costs that a cheap phone exposes. Release plus low-end is what users actually get. Keep a debug build for stack traces and symbolicate release crashes with the mapping file.",
            },
            {
                "q": "Why is the frame budget 16.67 ms at 60 Hz?",
                "a": "1000 ms divided by 60 frames. Everything for one frame - input, animation, measure, layout, draw, GPU - must fit, or the frame is late and the display repeats the previous one. At 120 Hz the budget halves to 8.33 ms.",
            },
            {
                "q": "What usually causes an ANR?",
                "a": "The main thread is blocked long enough to miss the deadline - input dispatch or a broadcast/service timeout. Usual culprits: disk, database or network on the main thread, lock contention, a long layout or a synchronous binder call. StrictMode is the cheap detector.",
            },
            {
                "q": "How do you track down a memory leak?",
                "a": "Reproduce it by navigating in and out, then use LeakCanary or a heap dump to see what is still reachable. Common causes: a static field holding a Context, a listener never removed, a handler or closure holding a screen, an unbounded bitmap cache. Fix the reference, then verify the dump.",
            },
            {
                "q": "When does caching hurt performance?",
                "a": "When it serves stale data, when invalidation costs more than the fetch, or when it grows until the OS kills the app. Define a TTL, a size limit and an eviction policy, and measure the hit rate and memory - not just the speed on the happy path.",
            },
        ],
        "spoken_answer": (
            "Mobile performance starts with a metric: startup, frame time, memory or battery. I profile a "
            "release build on a low-end device, because debug on a flagship lies. Then I find the biggest "
            "main-thread cost - disk, network, bitmap decode, layout - and move, batch or cache it. Lists "
            "stay lazy with bounded windows; images are decoded at display size. I measure the same "
            "scenario before and after and keep the numbers, and I watch p95 and jank rather than the "
            "mean, because the worst frame is what the user feels. Finally I set a budget and a CI check "
            "so the win does not silently regress."
        ),
        "project_drill": [
            {
                "q": "app/api/static/sw.js caches only /static/ assets, cache-first, and deletes old caches on activate. Why is that a performance design with a privacy limit?",
                "a": "Static assets are large and rarely change, so cache-first removes the network from the critical path. HTML and API responses are never cached because they can contain personal documents and approval decisions, and a shared cache would outlive the session. The activate handler deletes caches whose name is not current, so a deploy cannot grow the cache forever. tests/test_app_shell.py asserts the static-only guard.",
            },
            {
                "q": "tests/test_app_shell.py asserts that the service worker only touches /static/. How does that test constrain a performance change?",
                "a": "If someone caches API responses to make the dashboard faster, the test fails. That is deliberate: the performance win must not break the privacy rule. A good change updates the worker and the test together, with the reasoning in the comment.",
            },
            {
                "q": "app/coach/static/coach.js is about 2.5 KB of vanilla JS and app/api/static/app.js about 1 KB. Why is that a mobile-performance fact?",
                "a": "Parse and execute time is paid on every cold start, and it hurts most on low-end CPUs. A small vanilla script has no framework runtime to download, parse or hydrate. The templates and server rendering carry the rest.",
            },
            {
                "q": "docs/ARCHITECTURE.md section 8 lists 'deterministic scoring over embeddings - explainable and testable on 8 GB RAM'. What trade-off is recorded there?",
                "a": "Accuracy or semantic richness versus explainability, testability and resource cost. Embeddings would add a model download and opaque decisions; deterministic scoring fits the 8 GB target and can be tested exactly. It is a performance decision as much as a product one.",
            },
            {
                "q": "The same section says 'local LLM optional - the app must not fail when Ollama is missing or slow'. What does that imply for latency?",
                "a": "The LLM call is a boundary with a timeout and a fallback, not a hard dependency. Slow must degrade to an unavailable status instead of hanging the request. That is the mobile-style rule - never block the whole experience on one expensive call - applied to a local server.",
            },
        ],
        "exercise": (
            "Run the code. Then set OFFLOADED_MS to 10: the max frame is still 20 ms, over the 16.67 ms "
            "budget, so jank remains. Find the smallest offload that removes all jank, then explain why "
            "'some improvement' is not the same as 'meets the budget'."
        ),
        "common_errors": [
            "Optimising before measuring, or measuring a debug build on a flagship.",
            "Doing disk, network or database work on the main thread.",
            "Holding an Activity or Context in a static field or a long-lived listener.",
            "Materialising an unbounded list instead of a lazy window.",
            "Decoding a full-size image for a thumbnail.",
            "Caching without invalidation or an eviction policy.",
            "Reporting the mean and ignoring p95 and jank.",
        ],
        "modifications": [
            "Add p95 frame time and print it next to the mean.",
            "Model a 120 Hz device (8.33 ms budget) and list which frames jank.",
            "Add a bitmap cache with a size limit and print hit rate against memory.",
            "Simulate a leak: rows retained across ten navigations.",
        ],
        "challenge": (
            "Take one screen, write its budget (startup, frame, memory), measure a before number, make one "
            "change, and prove the after number on the same scenario."
        ),
        "interview": [
            {"q": "How do you diagnose jank on Android?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which metrics would you track for app startup?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent memory leaks in a mobile app?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-conflict": {
        "depth": "full",
        "intro": (
            "In one sentence: a conflict answer is a short, specific story about a disagreement over "
            "work that shows how you listened, tested ideas and reached a resolution. This lesson gives "
            "the structure, a weak and a strong version, a reviewable checklist and the follow-ups."
        ),
        "what": (
            "A behavioural answer to 'describe a conflict' built on STAR plus a reflection line: the "
            "situation, the task, what you did, the result, and what you changed afterwards."
        ),
        "why": (
            "Every job has disagreements, and the interviewer wants evidence of how you behave under "
            "one: do you listen, do you bring evidence, do you own your part, do you leave the "
            "relationship intact? The question predicts behaviour better than a claim like 'I am a "
            "team player'."
        ),
        "where": [
            "A code review disagreement",
            "A priority or deadline negotiation",
            "A design choice with two reasonable options",
            "An on-call incident under pressure",
            "A cross-team dependency",
            "Feedback from a manager",
        ],
        "how": [
            "Choose a real, low-drama disagreement about the work - design, priority, deadline or review - not a personality clash.",
            "Set the scene in two sentences: the project, the stakes, who disagreed and about what.",
            "State both positions fairly, including the strongest version of theirs.",
            "Describe what you did: listened, asked questions, brought evidence, proposed a test or a compromise.",
            "Say what was agreed and what happened - the outcome, with a number if you have one.",
            "Reflect: what you would do differently or what you changed afterwards.",
            "Keep it to 90-120 seconds; use 'I' for your actions and give the team credit for the result.",
            "Never badmouth; if it escalated, explain why and how you kept it professional.",
        ],
        "tradeoffs": [
            "Honesty vs discretion: never badmouth a colleague, but do not hide that there was a disagreement.",
            "Ownership vs credit: 'I' for your actions, 'we' for the outcome; both are needed.",
            "Detail vs length: enough context for the stakes, not the whole project history.",
            "Being right vs learning: a story where you learned nothing sounds defensive.",
            "Conflict vs disagreement: do not inflate a small thing into a fight, and do not claim you never disagreed.",
            "One story vs many: one specific story beats a summary of your general style.",
        ],
        "architecture": [
            "STAR: situation -> task -> action -> result, plus one reflection line",
            "interviewer hears: ownership, listening, evidence, judgement, outcome",
            "weak signals: blame, no result, only 'we', no reflection, a conflict you caused and left",
            "strong signals: both sides stated fairly, a concrete action, a measurable result, a lesson",
        ],
        "worked_example": (
            "Weak: 'My teammate always changed the plan at the last minute. We argued and I told the "
            "manager. It got done somehow.' Strong: a teammate wanted a cache before a two-day release; "
            "you thought it was risky. You asked for a 30-minute review, wrote both options with measured "
            "load times, and agreed to ship the query fix first. It shipped on time and the cache followed "
            "two weeks later with numbers. The weakness is not the event - it is the missing reflection, "
            "the blame word and the absence of your own actions."
        ),
        "skeleton": """SECTIONS = ("situation", "task", "action", "result", "reflection")

STORY = {
    "situation": "...",
    "task": "...",
    "action": "...",
    "result": "...",
    "reflection": "...",
}


def review(story):
    # TODO: list missing sections
    # TODO: count words, ownership words and blame words
    ...


print(review(STORY))
""",
        "implementation": """SECTIONS = ("situation", "task", "action", "result", "reflection")

WEAK = {
    "situation": "My teammate always changed the plan at the last minute.",
    "task": "We had to finish the feature.",
    "action": "We argued and I told the manager.",
    "result": "It got done somehow.",
    "reflection": "",
}

STRONG = {
    "situation": "A teammate wanted to add a cache before a two-day release; I thought that was risky.",
    "task": "We had to ship a dashboard fix on time without making data go stale.",
    "action": "I asked for a 30-minute review, wrote both options with measured load times, and we agreed to ship the query fix first.",
    "result": "We shipped on time; the cache followed two weeks later with numbers behind it.",
    "reflection": "Now I bring measurements to the first conversation, not the third.",
}


def review(story):
    missing = [name for name in SECTIONS if not story.get(name, "").strip()]
    words = " ".join(story.get(name, "") for name in SECTIONS).split()
    lower = [w.lower().strip(".,;") for w in words]
    return {
        "missing": missing,
        "words": len(words),
        "ownership": sum(1 for w in lower if w in {"i", "my", "me"}),
        "team": sum(1 for w in lower if w in {"we", "our", "us"}),
        "blame": sum(1 for w in lower if w in {"always", "never", "incompetent", "idiot"}),
    }


def verdict(r):
    if r["missing"]:
        return "revise: add the missing sections"
    if r["blame"]:
        return "revise: remove blame language"
    if r["words"] > 140:
        return "tighten: it runs long"
    return "ready"


for label, story in (("weak", WEAK), ("strong", STRONG)):
    r = review(story)
    print(
        f"{label}: missing={r['missing'] or 'none'} words={r['words']} "
        f"ownership={r['ownership']} team={r['team']} blame={r['blame']} -> {verdict(r)}"
    )""",
        "line_notes": [
            "SECTIONS is the STAR contract plus reflection; a story missing one is incomplete, not just shorter.",
            "The weak story has no reflection and a blame word ('always'), which is exactly what the reviewer flags.",
            "Ownership counts I/my/me; team counts we/our/us. Both matter - ownership for actions, team for the result.",
            "Word count is a rough proxy for speaking time (about two words per second); the verdict only flags clearly long answers.",
            "The verdict order matters: missing sections first, then blame, then length.",
        ],
        "expected_output": """weak: missing=['reflection'] words=27 ownership=2 team=2 blame=1 -> revise: add the missing sections
strong: missing=none words=77 ownership=3 team=3 blame=0 -> ready""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An answer lands badly: 'My teammate was wrong, so I escalated.' The interviewer pushes "
            "back. Diagnose what is missing, not what is rude: both positions, the listening step, your "
            "own contribution, and a result. Rewrite it as: 'We disagreed about X. I asked why, we put "
            "both options on a whiteboard with the numbers, and agreed to test the cheaper one first. It "
            "shipped on time; I now bring data to the first conversation.' The same facts, a different "
            "signal. The other failure is 'I have never had a conflict' - use a disagreement, not a fight, "
            "and never invent drama."
        ),
        "followups": [
            {
                "q": "What if you have never had a real conflict?",
                "a": "Use a disagreement about approach, priority or a review comment - it does not need to be a fight. Do not invent drama or say 'I have never disagreed'; that sounds evasive. The structure is the same: both positions, what you did, outcome, lesson.",
            },
            {
                "q": "Should you admit you were wrong?",
                "a": "Yes, if you were. The reflection is where self-awareness shows; a story where you were right about everything sounds defensive. Say briefly what you would do differently, then move on - it is a reflection, not a confession.",
            },
            {
                "q": "How do you handle a conflict with your manager?",
                "a": "Same structure, but be careful with blame and confidentiality. Show that you raised it privately with evidence, listened, and escalated only when the decision needed someone else. Never make the manager the villain of the story.",
            },
            {
                "q": "How long should the answer be?",
                "a": "About 90-120 seconds: two sentences of context, most of the time on your actions, one on the result, one on the lesson. Then stop and let the interviewer probe.",
            },
            {
                "q": "What if they ask what the other person did wrong?",
                "a": "Stay factual about behaviour, not character: 'they wanted to ship the cache first; their concern was latency' rather than 'they were reckless'. Then return to what you did and what you learned.",
            },
        ],
        "spoken_answer": (
            "I pick a real disagreement about the work and tell it in STAR form with a reflection. I set "
            "the stakes in two sentences, state both positions fairly, and spend most of the time on what "
            "I did: listened, asked questions, brought evidence, proposed a test or a compromise. Then the "
            "outcome with a number if I have one, and the lesson. I use 'I' for my actions and 'we' for the "
            "result, and I never badmouth anyone. If the interviewer asks a follow-up, I stay factual about "
            "behaviour and go back to what I learned. I keep it to about ninety seconds."
        ),
        "project_drill": [
            {
                "q": "docs/ARCHITECTURE.md section 8 records SQLite over Postgres. A reviewer wants Postgres. How do you handle it?",
                "a": "Start from the recorded criteria: zero setup and cost, and a portable schema. Ask what decision would change if Postgres were available - concurrency, deployment target, team familiarity. Bring evidence (tests, load numbers) rather than preference; if they are right, say so and update the document.",
            },
            {
                "q": "A teammate proposes caching API responses to speed up the dashboard, but app/api/static/sw.js and tests/test_app_shell.py forbid it. How do you resolve that?",
                "a": "Name the constraint first: API responses can contain personal documents and approval decisions, and a shared cache outlives the session. The test encodes the rule. Then work on the real goal - measure whether static-only caching is enough, and if not, look at query or render cost before touching the privacy boundary.",
            },
            {
                "q": "app/coach/content/deep_topics.py raises when a deep batch is broken but silently skips a missing one. A teammate wants try/except around the import. What do you say?",
                "a": "The code comment states the intent: a typo in one batch should not silently hide content. Discuss which failure mode you want; if you add the guard, log loudly and add a test that fails when a batch is unreadable. The disagreement is about observability, not style.",
            },
            {
                "q": "docs/SOURCES.md says 'a source is never reported as searched when the request failed'. A teammate shows a source as searched on error. How do you raise it?",
                "a": "This is a documented product rule, not a style choice: it protects users from false negatives. Bring the line and the user consequence. If the UI needs a spinner, separate 'attempted' from 'searched' instead of weakening the rule.",
            },
            {
                "q": "Product wants the remote UI on by default, but docs/ARCHITECTURE.md says local-only because the app reads personal documents and approves applications. How do you handle the disagreement?",
                "a": "Name the risk, not the preference: the default is a security decision with a test. Ask what threat model changed. If remote is needed, keep the token requirement and the 403 tests in tests/test_app_shell.py, and make the change explicit rather than flipping a default.",
            },
        ],
        "exercise": (
            "Rewrite the weak story in your own words, keeping it real. Run review() until it reports no "
            "missing sections, no blame words and at least three ownership words. Then cut it under 120 "
            "words without losing the result."
        ),
        "common_errors": [
            "'I have never had a conflict.'",
            "Blaming a teammate or manager by name.",
            "No result - the story stops at the argument.",
            "Only 'we', so the interviewer cannot see your actions.",
            "A fake or trivial conflict that shows no judgement.",
            "A five-minute answer with every detail of the project.",
            "Choosing a conflict you caused and did not repair.",
        ],
        "modifications": [
            "Add a check for at least one number in the result.",
            "Add a check for 'because' so the action shows reasoning.",
            "Write the same story from the other person's point of view and see what changes.",
            "Add a section-length check: action should be the longest section.",
        ],
        "challenge": (
            "Write two versions of one real disagreement - blaming and owning - run both through "
            "review(), and explain the difference in the output. Then deliver the owning version in "
            "under 90 seconds."
        ),
        "interview": [
            {"q": "Tell me about a time you disagreed with a teammate.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle disagreement in a code review?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Describe a time you influenced without authority.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "apt-average": {
        "depth": "full",
        "intro": (
            "In one sentence: almost every average question gets easier when you work with the total "
            "sum instead of the mean - joining, removing and replacing change the sum, and the count "
            "changes too. This lesson covers the formulas, the harmonic-mean trap, working code and the "
            "follow-ups."
        ),
        "what": (
            "The arithmetic mean is sum divided by count. The same word 'average' also hides the "
            "weighted mean (when groups differ in size) and the harmonic mean (when rates apply over "
            "equal distances or equal work)."
        ),
        "why": (
            "Placement tests and dashboards both use averages, and the two classic traps are combining "
            "averages of unequal groups and using the arithmetic mean for speeds over equal distances. "
            "Converting to sums avoids both, and the sum is also the sanity check."
        ),
        "where": [
            "Marks and salary bands",
            "Average speed over equal distances",
            "Data interpretation tables",
            "Comparing groups of different sizes",
            "Joining and replacement puzzles",
        ],
        "how": [
            "Convert the average to a total immediately: sum = average x count.",
            "When a value x joins n values with average A: new average = (nA + x)/(n+1).",
            "When a value is replaced: change in sum = change in average x n.",
            "Weighted average = sum(value x weight) / sum(weights).",
            "Combined groups: add the sums, add the counts, divide once.",
            "Equal distances or equal work: use the harmonic mean 2ab/(a+b).",
            "Sanity-check: the answer lies between the smallest and largest value.",
            "Keep units; convert speeds before averaging.",
        ],
        "tradeoffs": [
            "Shortcut vs full sum: the shortcut is faster but easy to misapply; the sum is slower but self-checking.",
            "Arithmetic, harmonic, geometric mean: they answer different questions - totals, rates over equal quantities, growth factors.",
            "Mean vs median: one outlier moves the mean, not the median.",
            "Weighted vs unweighted: averaging group averages is only right when the groups are equal size.",
            "Exact vs approximation: options often differ enough for a rounded sum - but check the gap.",
        ],
        "architecture": [
            "given: values, or an average plus a count",
            "invariant: sum = average x count",
            "transform: join, remove, replace, weight, combine groups",
            "compute: one division at the end",
            "verify: bounds, units, plug the answer back into the sum",
        ],
        "worked_example": (
            "Values 12, 18, 20, 30: sum 80, mean 20. Join 40 -> 120/5 = 24. Replace 30 with 10 -> "
            "60/4 = 15; the mean falls by exactly (10 - 30)/4 = 5. Weighted 80 (weight 2) and 90 "
            "(weight 3) -> 430/5 = 86. Groups 10 at 60 and 30 at 80 -> 75, not 70. Equal distances at "
            "40 and 60 km/h -> harmonic mean 48, not the arithmetic 50."
        ),
        "skeleton": """def mean(values):
    # TODO: sum / count
    ...


values = [12, 18, 20, 30]
print(mean(values))
# TODO: print the mean after joining 40
# TODO: print the mean after replacing 30 with 10
# TODO: print the weighted average of 80 (weight 2) and 90 (weight 3)
# TODO: print the equal-distance average speed of 40 and 60
""",
        "implementation": """def mean(values):
    return sum(values) / len(values)


values = [12, 18, 20, 30]
total = sum(values)
n = len(values)
print(f"values={values} sum={total} mean={mean(values):.1f}")

joined = 40
new_mean = (n * mean(values) + joined) / (n + 1)
print(f"join {joined}: (nA + x)/(n+1) = ({n}*{mean(values):.1f} + {joined})/{n + 1} = {new_mean:.1f}")

old, new = 30, 10
print(
    f"replace {old} with {new}: change = ({new} - {old})/{n} = {(new - old) / n:.1f}, "
    f"new mean = {(total - old + new) / n:.1f}"
)

scores = [(80, 2), (90, 3)]
weighted = sum(value * weight for value, weight in scores) / sum(weight for _, weight in scores)
print(f"weighted average = {weighted:.1f}")

group_a, group_b = (10, 60), (30, 80)
combined = (group_a[0] * group_a[1] + group_b[0] * group_b[1]) / (group_a[0] + group_b[0])
print(f"combined average = {combined:.1f}")

a, b = 40, 60
print(f"equal-distance average speed = 2*{a}*{b}/({a}+{b}) = {2 * a * b / (a + b):.1f} km/h")
print(f"the arithmetic mean would be {(a + b) / 2:.1f} km/h - wrong for equal distances")""",
        "line_notes": [
            "`total = sum(values)` is the number every later step reuses; the mean is just total / n.",
            "Joining changes both the sum and the count: (nA + x)/(n+1), not (A + x)/2.",
            "A replacement changes the sum by new - old, so the mean changes by (new - old)/n.",
            "The weighted mean divides by the total weight, not by the number of scores.",
            "The harmonic mean is for rates over equal distances; the arithmetic mean overstates it.",
            "Printing the wrong arithmetic mean next to the harmonic one makes the trap visible.",
        ],
        "expected_output": """values=[12, 18, 20, 30] sum=80 mean=20.0
join 40: (nA + x)/(n+1) = (4*20.0 + 40)/5 = 24.0
replace 30 with 10: change = (10 - 30)/4 = -5.0, new mean = 15.0
weighted average = 86.0
combined average = 75.0
equal-distance average speed = 2*40*60/(40+60) = 48.0 km/h
the arithmetic mean would be 50.0 km/h - wrong for equal distances""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard shows 70 as the average score of two groups whose averages are 60 and 80. It is "
            "wrong unless both groups are the same size: 10 people at 60 and 30 at 80 give "
            "(600 + 2400)/40 = 75. Diagnose by asking for the counts and converting to sums; never average "
            "averages without weights. The second classic: a car covers equal distances at 40 and 60 km/h "
            "and someone reports 50 - the correct average speed is the harmonic mean 48 because the slow "
            "half takes longer. Sanity-check with total distance over total time."
        ),
        "followups": [
            {
                "q": "Why can't you average two averages?",
                "a": "Only if the groups are the same size. The mean is sum/count, so add the sums and the counts: (n1A1 + n2A2)/(n1+n2). With 10 at 60 and 30 at 80 the answer is 75, not 70.",
            },
            {
                "q": "When is the harmonic mean the right one?",
                "a": "When you average rates over an equal quantity: speed over equal distances, work rate over equal work, price per share when you invest equal amounts. The arithmetic mean weights each speed equally, but the slow leg takes more time.",
            },
            {
                "q": "How does one new value change the average?",
                "a": "New average = (nA + x)/(n+1). The change is (x - A)/(n+1): join a value above the mean and it rises by that fraction; join the mean itself and nothing changes.",
            },
            {
                "q": "Can the average be a value that is not in the list?",
                "a": "Yes. The mean of 1 and 2 is 1.5; nothing requires it to be an observed value. That is one of the misconceptions the aptitude notes list.",
            },
            {
                "q": "How do you sanity-check an average quickly?",
                "a": "It must lie between the minimum and maximum; sum must equal average x count; keep units consistent; and plug it back into the original total.",
            },
        ],
        "spoken_answer": (
            "I treat an average as sum over count and immediately convert it to a sum. Joining a value "
            "changes the sum and the count, so the new mean is (nA + x)/(n+1). A replacement changes the "
            "sum by new minus old, so the mean changes by that over n. Weighted groups need the weights, "
            "not a plain mean of means. And when the rate is over equal distances - average speed - the "
            "harmonic mean 2ab/(a+b) is correct, not the arithmetic one. I finish by checking that the "
            "answer sits between the min and max and that the sum adds up."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/aptitude.py defines apt-average with sum = average x count and (nA + x)/(n+1). Why lead with the sum rather than the mean?",
                "a": "Because joining, removing and replacing all change the sum; the mean is one division at the end. The shortcut is derived, not memorised, and the same sum is the sanity check.",
            },
            {
                "q": "apt-avg-4 asks for equal-distance speeds and explains 2x40x60/100 = 48. Why is 50 the trap option?",
                "a": "Because 50 is the arithmetic mean of 40 and 60. The slow leg takes longer, so equal distances need the harmonic mean. The question exists to test exactly that misconception.",
            },
            {
                "q": "apt-avg-5 asks for the weighted average of 80 (weight 2) and 90 (weight 3). What does the answer 86 show?",
                "a": "That the group with weight 3 pulls the result past the midpoint 85. Dividing by 5, not 2, is the point: weights are counts.",
            },
            {
                "q": "The aptitude questions store options, correct_index and an explanation (module docstring, app/coach/templates/aptitude_quiz.html). Why is the explanation content, not just the key?",
                "a": "The quiz page shows it after grading, and wrong answers are the useful ones. The explanation is also the only way to notice a question whose options are ambiguous.",
            },
            {
                "q": "The content registry generates nine grounded variants per topic from the authored fields (app/coach/content/__init__.py). What does that mean for an average topic?",
                "a": "The variants are only as good as the authored formula, shortcut and misconception text - a wrong shortcut is multiplied nine times. Fix the source, not the variants.",
            },
        ],
        "exercise": (
            "Run the code. Then join a value equal to the current mean (20) and explain why the mean "
            "does not change. Then compute the mean of [5, 5, 5, 20] and compare it with the median."
        ),
        "common_errors": [
            "Averaging averages without the group sizes.",
            "Using the arithmetic mean for equal-distance speeds.",
            "Forgetting that the count changes when a value joins.",
            "Dividing by the number of scores in a weighted average.",
            "Mixing km/h with minutes.",
            "Assuming the average must be one of the values.",
        ],
        "modifications": [
            "Add the median and print it next to the mean for an outlier list.",
            "Add a third group and recompute the combined average.",
            "Show the join that leaves the mean unchanged.",
            "Print the change in mean after a replacement with the shortcut, then verify by recomputing.",
        ],
        "challenge": (
            "Given a table of groups with different sizes, compute the combined average and the average "
            "speed over equal distances, and explain in one line why each uses a different mean."
        ),
        "interview": [
            {"q": "The average of 5 numbers is 18; removing one makes it 16. Find the removed number.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "A car covers equal distances at 40 and 60 km/h. What is its average speed?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you combine the averages of two unequal groups?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "verbal-tenses": {
        "depth": "full",
        "intro": (
            "In one sentence: tense places an action in time and aspect says whether it is finished, "
            "ongoing or earlier than something else - so you choose the form from the time marker and "
            "the order of events, not from how the sentence sounds. This lesson has the rules, a working "
            "checker, the classic wrong sentence and the follow-ups."
        ),
        "what": (
            "Tense is time (past, present, future); aspect is the view of the action (simple, continuous, "
            "perfect, perfect continuous). Together they make the verb forms a placement test asks you "
            "to choose."
        ),
        "why": (
            "A wrong tense changes the timeline: 'I finished it', 'I have finished it' and 'I had "
            "finished it' are three different relationships. Tests check the marker (since, yesterday, "
            "by the time) and the order of events; interviews and status updates need the same precision."
        ),
        "where": [
            "Status updates and standups",
            "Describing work experience",
            "Placement-test fill-in-the-blanks",
            "Reading comprehension about order",
            "Emails that must be precise, not just polite",
        ],
        "how": [
            "Find the time marker first: since, for, yesterday, by the time, look, by next week.",
            "Decide the time frame: past, present or future.",
            "Decide the aspect: finished (simple), ongoing (continuous), earlier than another event or linked to now (perfect).",
            "Read the whole sentence: the marker may sit in the other clause.",
            "Eliminate options that mix frame and aspect.",
            "For two past events, use past perfect for the earlier one only when the order matters.",
            "Say the timeline aloud before choosing.",
            "Watch stative verbs: 'I see it', not 'I am seeing it' for perception.",
        ],
        "tradeoffs": [
            "Simple past vs present perfect: a definite past time (yesterday) forces simple past; a present result or an unstated time allows present perfect.",
            "Past perfect vs simple past: past perfect marks the earlier of two past events; overusing it sounds heavy and is often wrong.",
            "Present continuous vs present perfect continuous: now vs duration up to now.",
            "Formal vs conversational: speech tolerates tense shifts that a test will not.",
            "Marker as hint vs proof: 'for two years' is present perfect if the period continues, simple past if it is finished - context decides.",
        ],
        "architecture": [
            "timeline: past < present < future, with one event possibly before another",
            "marker -> time frame -> aspect -> verb form",
            "verb form table: simple / continuous / perfect / perfect continuous",
            "sentence check: subject-verb agreement, marker, time order",
        ],
        "worked_example": (
            "'She has lived in Bengaluru since 2023' - since plus a point -> present perfect. 'By the "
            "time we arrived, the meeting had ended' - the meeting ended before arrival -> past perfect. "
            "'I finished the report yesterday' - definite past -> simple past. 'Look! The server is "
            "crashing' - now -> present continuous. 'They will have worked ... by next week' - duration "
            "complete by a future point -> future perfect. 'I have finished it yesterday' - the marker "
            "says simple past, the verb says present perfect: wrong."
        ),
        "skeleton": """RULES = {"since": "present perfect", "yesterday": "simple past"}


def expected(sentence):
    # TODO: find the marker
    ...


def used(sentence):
    # TODO: detect the verb form
    ...


# TODO: compare and print ok / WRONG for a list of sentences
""",
        "implementation": """RULES = [
    ("by the time", "past perfect"),
    ("by next week", "future perfect"),
    ("since", "present perfect"),
    ("yesterday", "simple past"),
    ("look", "present continuous"),
    ("for", "present perfect"),
]


def expected(sentence):
    lowered = sentence.lower()
    for marker, tense in RULES:
        if marker in lowered:
            return marker, tense
    return "-", "simple present"


def used(sentence):
    words = sentence.lower().replace("!", "").replace(".", "").replace(",", "").split()
    if "will" in words and "have" in words:
        return "future perfect"
    if "had" in words:
        return "past perfect"
    if "has" in words or "have" in words:
        return "present perfect"
    if any(w in words for w in ("is", "are", "am")) and any(w.endswith("ing") for w in words):
        return "present continuous"
    if any(w.endswith("ed") for w in words):
        return "simple past"
    return "simple present"


SENTENCES = [
    "She has lived in Bengaluru since 2023.",
    "By the time we arrived, the meeting had ended.",
    "I finished the report yesterday.",
    "Look! The server is crashing again.",
    "They will have worked on the model for six months by next week.",
    "I have finished the report yesterday.",
]

for sentence in SENTENCES:
    marker, want = expected(sentence)
    have = used(sentence)
    status = "ok  " if have == want else "WRONG"
    print(f"[{status}] {sentence}")
    print(f"        used={have}; marker '{marker}' expects {want}")""",
        "line_notes": [
            "RULES is ordered: 'by next week' must win over 'for', so the more specific marker is checked first.",
            "expected() returns the marker too, so the output explains why, not just what.",
            "used() checks the most specific form first: future perfect before present perfect, past perfect before simple past.",
            "The last sentence is deliberately wrong: the marker and the verb disagree, which is exactly the test trap.",
            "Normalising punctuation before splitting keeps 'Look!' and 'ended.' as words.",
        ],
        "expected_output": """[ok  ] She has lived in Bengaluru since 2023.
        used=present perfect; marker 'since' expects present perfect
[ok  ] By the time we arrived, the meeting had ended.
        used=past perfect; marker 'by the time' expects past perfect
[ok  ] I finished the report yesterday.
        used=simple past; marker 'yesterday' expects simple past
[ok  ] Look! The server is crashing again.
        used=present continuous; marker 'look' expects present continuous
[ok  ] They will have worked on the model for six months by next week.
        used=future perfect; marker 'by next week' expects future perfect
[WRONG] I have finished the report yesterday.
        used=present perfect; marker 'yesterday' expects simple past""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate picks 'has lived' for 'She lived in Bengaluru in 2023' because it sounds "
            "natural. Diagnose by underlining the time expression: 'in 2023' is a finished past point -> "
            "simple past; 'since 2023' links that point to now -> present perfect. One word changes the "
            "answer, which is why you read the marker, not the topic. The second failure is ignoring the "
            "other clause: 'By the time we arrived, the meeting ended' is not ungrammatical, but 'had "
            "ended' makes the order explicit and is expected when the question asks which happened first."
        ),
        "followups": [
            {
                "q": "Present perfect vs simple past?",
                "a": "Simple past is a finished action at a definite past time (yesterday, in 2023, two hours ago). Present perfect links a past action to now: an unstated time, an experience, or a result that still matters. If the sentence names the finished time, use simple past.",
            },
            {
                "q": "Why do we need past perfect at all?",
                "a": "To mark the earlier of two past events: by the time we arrived, the meeting had ended. Without it the order is left to context. Do not use it for a single past event - that is the common overcorrection.",
            },
            {
                "q": "What do since and for select?",
                "a": "Since takes a starting point (since 2023) and for takes a duration (for six months); both usually take the present perfect when the action continues to now. With a finished period, simple past: I worked there for two years.",
            },
            {
                "q": "Is 'Look!' always present continuous?",
                "a": "It signals now, so usually: Look! The server is crashing. Stative verbs resist the continuous: Look, I see the error. Choose by the verb as well as the marker.",
            },
            {
                "q": "How do you answer quickly under exam pressure?",
                "a": "Marker first, then time frame, then aspect; eliminate options; read the whole sentence aloud. If two remain, prefer the one that keeps the timeline unambiguous.",
            },
        ],
        "spoken_answer": (
            "Tense is time and aspect is the view of the action, so I start from the time marker. 'Since' "
            "plus a point or 'for' plus a duration usually means present perfect; 'yesterday' forces "
            "simple past; 'by the time' plus a later past event means past perfect for the earlier one; "
            "'look' points at now; 'by next week' points at a future completion. I read the whole "
            "sentence, eliminate options that mix time and aspect, and say the timeline aloud. And I do "
            "not trust what sounds natural: 'I have finished it yesterday' sounds fine to many speakers "
            "and is still wrong, because 'yesterday' is a definite past time."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/verbal.py defines verbal-tenses with 'since + past point -> present perfect' and 'by the time + past -> past perfect'. Why store both the rule and the mnemonic?",
                "a": "The rule is the decision procedure; the mnemonic ('look for time markers first') is the fast path under time pressure. Storing both also gives generated variants something to paraphrase without inventing grammar.",
            },
            {
                "q": "verbal-ts-2 is 'By the time we arrived, the meeting ___'. Why does 'had ended' beat 'ended'?",
                "a": "The arrival is the later past event; the meeting's end is earlier. 'Had ended' marks that order; 'ended' is not ungrammatical but leaves the order to context. The explanation in the file states exactly this.",
            },
            {
                "q": "verbal-ts-3 is 'I ___ the report yesterday' with 'finished' correct. Why is 'have finished' wrong?",
                "a": "A finished action with a definite past time takes simple past, and 'yesterday' is definite. 'Have finished' would need an unstated time or a present result.",
            },
            {
                "q": "app/coach/content/__init__.py registers verbal as an authored module and generated.py builds nine grounded variants per topic from the authored fields. Where could a tense error multiply?",
                "a": "In the authored explanation or correct answer - every variant inherits it. That is why tests/test_coach_content.py checks each question has simple, interview and advanced answers plus keywords and followups: a thin explanation is visible.",
            },
            {
                "q": "tests/test_coach_content.py requires len(simple_answer) < len(interview_answer). How does that apply to a tense question?",
                "a": "The simple answer can name the tense and the marker; the interview answer must justify it against the alternatives. If both are the same sentence, the levels are not actually distinct.",
            },
        ],
        "exercise": (
            "Run the code. Then add 'I worked there for two years.' and 'I have worked there for two "
            "years.' The checker flags the first as WRONG even though it is correct English. Explain why "
            "the marker 'for' alone is not enough and what extra context decides it."
        ),
        "common_errors": [
            "Using simple past for every past action.",
            "Using present perfect with a definite past time (yesterday).",
            "Using past perfect for a single past event.",
            "Mixing tenses in one sentence without a time reason.",
            "Ignoring a marker in the other clause.",
            "Applying a marker rule without reading the whole sentence.",
        ],
        "modifications": [
            "Add the marker 'already' with present perfect and 'ago' with simple past.",
            "Add a stative verb case: 'I see' vs 'I am seeing'.",
            "Make expected() return all markers found and explain which wins.",
            "Add a sentence with two past events and assert the earlier one is past perfect.",
        ],
        "challenge": (
            "Write a short project status paragraph using simple past, present perfect and past perfect "
            "at least once each, then check every sentence with the helper and justify each choice in one "
            "line."
        ),
        "interview": [
            {"q": "Which tense would you use in a status update: 'I finished' or 'I have finished'?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "She ___ in Bengaluru since 2023. Choose the option and explain.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why is 'I have finished it yesterday' wrong?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "lr-blood-relations": {
        "depth": "full",
        "intro": (
            "In one sentence: blood-relations questions are graph problems - draw people as nodes with "
            "gender, parent and marriage as edges, then read the relation off the tree instead of "
            "holding the chain in your head. This lesson shows the notation, working code, the two "
            "classic bugs and the follow-ups."
        ),
        "what": (
            "A blood-relations puzzle gives statements about a family and asks how two people are "
            "related. The work is parsing the statements into a small tree, tracking gender and "
            "resolving the question in the right direction."
        ),
        "why": (
            "The reasoning is simple but the working memory is not: long chains, gender words and "
            "direction ('how is P related to S' vs the reverse) are where most answers go wrong. A "
            "diagram makes every mistake visible and checkable, and the same tree thinking applies to "
            "org charts and any hierarchical data."
        ),
        "where": [
            "Aptitude and reasoning rounds",
            "Coded relations (A + B means ...)",
            "Reading an actual family tree in a document",
            "Any tree-shaped data: org charts, categories, dependencies",
        ],
        "how": [
            "Draw every person as a node: square or M for male, circle or F for female.",
            "Vertical edge = parent-child; horizontal edge = marriage; siblings share a parent.",
            "Resolve the innermost phrase first: 'my mother's only son' before the rest.",
            "Say the relation aloud in one sentence.",
            "Mark gender next to each node; do not infer it from the role.",
            "For coded relations, expand one symbol at a time and redraw.",
            "Check the direction of the question before choosing.",
            "Eliminate options after each derived fact.",
        ],
        "tradeoffs": [
            "Diagram vs mental chain: the diagram is slower to start and far more reliable.",
            "Single-parent edges vs full spouse edges: simple trees are enough until the question asks about in-laws.",
            "Gender-neutral terms vs guessing: if gender is unknown, 'grandparent' is correct and 'grandmother' is a guess.",
            "Inside-out vs left-to-right: inside-out follows the grammar; left-to-right fails on nested phrases.",
            "Speed vs checking: under a timer, one redraw beats guessing twice.",
        ],
        "architecture": [
            "statements -> people + gender + edges (parent, spouse, sibling)",
            "query -> relative and person, with a direction",
            "derive -> sibling, parent, child, aunt/uncle, grandparent, in-law",
            "answer -> the option that matches, after eliminating contradictions",
        ],
        "worked_example": (
            "P is Q's brother, Q is R's sister, R is S's father. Sibling links are transitive, so P, Q "
            "and R are one sibling group; R is S's father, so P is S's uncle. Then A is B's wife, C is "
            "B's mother, D is B's daughter: C is B's mother and D is B's daughter, so C is D's "
            "grandmother - D's mother is A, not C. Finally 'his mother is the only daughter of my "
            "mother': the only daughter is the woman herself, so she is his mother, not his grandmother."
        ),
        "skeleton": """GENDER = {"P": "M", "Q": "F", "R": "M", "S": "M"}
PARENT = {"S": "R"}
SIBLINGS = [("P", "Q"), ("Q", "R")]


def siblings(person):
    # TODO: follow sibling links transitively
    ...


def relation_of(relative, person):
    # TODO: handle sibling, parent, child, uncle/aunt, grandparent
    ...


print(relation_of("P", "S"))
""",
        "implementation": """GENDER = {
    "P": "M", "Q": "F", "R": "M", "S": "M",
    "A": "F", "B": "M", "C": "F", "D": "F",
    "X": "M", "Y": "F", "Z": "?",
}
PARENT = {"S": "R", "B": "C", "D": "B", "X": "Y", "Y": "Z"}
SIBLINGS = [("P", "Q"), ("Q", "R")]


def siblings(person):
    seen, stack = set(), [person]
    while stack:
        current = stack.pop()
        for a, b in SIBLINGS:
            other = b if a == current else a if b == current else None
            if other and other not in seen:
                seen.add(other)
                stack.append(other)
    return seen


def parent(person):
    return PARENT.get(person)


def relation_of(relative, person):
    if relative == person:
        return "self"
    if relative in siblings(person):
        return "sister" if GENDER[relative] == "F" else "brother"
    if parent(person) == relative:
        return "mother" if GENDER[relative] == "F" else "father"
    if parent(relative) == person:
        return "daughter" if GENDER[relative] == "F" else "son"
    if parent(person) and relative in siblings(parent(person)):
        return "aunt" if GENDER[relative] == "F" else "uncle"
    if parent(parent(person)) == relative:
        return {"F": "grandmother", "M": "grandfather"}.get(GENDER[relative], "grandparent")
    return "unrelated"


print("P is the brother of Q; Q is the sister of R; R is the father of S.")
print("P related to S:", relation_of("P", "S"))
print()
print("A is the wife of B; C is the mother of B; D is the daughter of B.")
print("C related to D:", relation_of("C", "D"))
print()
print("X is the son of Y; Y is the daughter of Z.")
print("Z related to X:", relation_of("Z", "X"))""",
        "line_notes": [
            "GENDER is separate from the edges: a relation name depends on both the path and the gender.",
            "siblings() is a graph search, not a lookup: P-Q and Q-R must make P and R siblings too.",
            "relation_of takes (relative, person) and reads as 'relative is the ___ of person'.",
            "The parent checks come before the sibling-of-parent check, or a parent could be mislabelled as an uncle.",
            "GENDER['Z'] is '?', so the grandparent branch falls back to the neutral term instead of guessing.",
        ],
        "expected_output": """P is the brother of Q; Q is the sister of R; R is the father of S.
P related to S: uncle

A is the wife of B; C is the mother of B; D is the daughter of B.
C related to D: grandmother

X is the son of Y; Y is the daughter of Z.
Z related to X: grandparent""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate answers 'father' for the P/Q/R/S question. Trace: they read P as R's brother "
            "and stopped, or they reversed the direction. Diagnose by drawing the tree and writing the "
            "question under it: 'P is the ___ of S'. Walk from S: father R, R's sibling P -> uncle. The "
            "second common bug is gender: assuming a parent's sibling is always an aunt. Fix by checking "
            "the option's gendered noun against GENDER, and by re-deriving from the innermost phrase. If "
            "two options survive, check which arrangement makes each true - the question usually asks "
            "what must be true."
        ),
        "followups": [
            {
                "q": "What does 'only son' really mean?",
                "a": "If a mother has exactly one son, that son could be the speaker or the speaker's brother, depending on who is speaking. The phrase eliminates other sons; it does not name a person. Draw the tree before deciding.",
            },
            {
                "q": "What do you do when gender is not given?",
                "a": "Answer with the neutral term the options allow: parent, grandparent, sibling, child. Choosing 'grandmother' when the tree only proves 'grandparent' is a guess - the repo's lr-blood-3 answer is 'Grandparent' for exactly that reason.",
            },
            {
                "q": "How do you solve coded relations?",
                "a": "Write the code table, expand one symbol pair at a time, and redraw after each. 'M + N - O' means M is the mother of N and N is the sister of O, so M is O's mother. Never expand the whole string in your head.",
            },
            {
                "q": "Why does direction matter?",
                "a": "'How is P related to S' asks for P's role from S's perspective (uncle), not S's role from P's (nephew). Both are true; only one is an option. Say the question aloud with the names swapped to check.",
            },
            {
                "q": "When should you eliminate options?",
                "a": "After every derived fact: cross out any option that contradicts the tree. If two survive, the question probably asks what must be true - check both arrangements rather than picking the first.",
            },
        ],
        "spoken_answer": (
            "I treat it as a graph. Every person is a node, gender is a label, and parent, marriage and "
            "sibling are edges. I resolve the innermost phrase first, draw the tree, and then answer by "
            "walking from the person in the question to the relative - direction matters, because 'P "
            "related to S' is not 'S related to P'. Sibling links are transitive, so a chain P-Q-R makes "
            "P and R siblings too. I check gender words against the options, and if gender is unknown I "
            "use the neutral term instead of guessing. For coded relations I expand one symbol at a time "
            "and redraw. If two options survive, I test which one must be true."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/logical_reasoning.py defines lr-blood-relations with 'square = male, circle = female, vertical = child'. Why include the notation instead of just saying 'draw a tree'?",
                "a": "Because the notation is the working memory: gender and edges on paper cannot be forgotten mid-chain. The topic also names the trap - gender words - and the mnemonic for 'only son'.",
            },
            {
                "q": "lr-blood-2: P is Q's brother, Q is R's sister, R is S's father. The answer is Uncle. What does the explanation compress?",
                "a": "That sibling links are transitive: P, Q and R are one sibling group, so P is a sibling of S's father. The explanation 'P is R's brother, so P is S's uncle' assumes you already merged the group - the step most people skip.",
            },
            {
                "q": "lr-blood-5: A is B's wife, C is B's mother, D is B's daughter. Why Grandmother and not Mother?",
                "a": "C is B's mother, so C is D's grandmother; D's mother is A, B's wife, not C. The question is exactly the trap of assigning one woman's role to another. Draw the spouses explicitly.",
            },
            {
                "q": "lr-blood-1: 'His mother is the only daughter of my mother.' Why is the woman his mother?",
                "a": "The only daughter of the woman's mother is the woman herself, so his mother is the woman. If you assume the only daughter is someone else, you answer Grandmother. Resolve 'my mother' first.",
            },
            {
                "q": "tests/test_coach_content.py requires each question to carry simple, interview and advanced answers plus keywords, must_mention, common_wrong and followups. What does that demand of a blood-relations explanation?",
                "a": "That it states the tree step, the trap and the rule - not just 'the answer is Uncle'. The common_wrong field is where 'Father' or 'Aunt' should be named and explained.",
            },
        ],
        "exercise": (
            "Run the code. Then set GENDER['Z'] = 'F' and predict the third output before running. Then "
            "print relation_of('Q', 'S') and explain why Q is an aunt even though the tree only stores "
            "sibling links."
        ),
        "common_errors": [
            "Ignoring gender and calling every parent's sibling an aunt.",
            "Reversing the direction of the question.",
            "Dropping one link in a long chain.",
            "Assuming 'only son' is always the speaker.",
            "Not making sibling links transitive.",
            "Choosing an option that is possible but not forced.",
        ],
        "modifications": [
            "Add a spouse map and answer the in-law relation in lr-blood-5.",
            "Add coded relations as a small decoder and feed the decoded statements into the tree.",
            "Add a reciprocal() function that returns how S is related to P.",
            "Add an unknown-gender case and print the neutral term.",
        ],
        "challenge": (
            "Extend the model with marriage edges and implement in-law relations, then answer the repo's "
            "lr-blood-5 entirely in code and compare with the authored answer."
        ),
        "interview": [
            {"q": "Pointing to a man, a woman said: 'His mother is the only daughter of my mother.' How is she related to him?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "P is the brother of Q; Q is the sister of R; R is the father of S. How is P related to S?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "If A + B means A is the mother of B, what does M + N - O mean?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
}
