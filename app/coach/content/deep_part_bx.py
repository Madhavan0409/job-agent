"""Deep-topic blueprints, batch BX: six full-depth entries across the
frontend, mobile, behavioural, aptitude, verbal and logical-reasoning tracks.

Each entry follows the hand-written format in ``deep_topics``: the mechanism,
real trade-offs, a runnable standard-library example with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

The implementations are self-contained Python demonstrations, not production
engines: the permission planner is a small decision model, the speed-distance
helpers use textbook formulas, and the reading-comprehension checker locates
evidence lexically instead of understanding the passage.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # Frontend
    # ------------------------------------------------------------------
    "fe-performance": {
        "depth": "full",
        "intro": (
            "In one sentence: web performance is three separate budgets - loading (LCP), "
            "stability (CLS) and interaction (INP) - and you fix them by measuring which "
            "budget is being spent, not by minifying everything. This lesson shows the "
            "mechanism, a runnable estimator, the trade-offs and the follow-ups."
        ),
        "what": (
            "Frontend performance is the latency and stability a user actually experiences "
            "while a page loads, renders and responds. The Core Web Vitals name the three "
            "user-visible parts: LCP for how long the largest content in the viewport takes "
            "to paint, INP for how long interactions take to show a response, and CLS for "
            "how much layout moves unexpectedly. Around them sit diagnostic measures such "
            "as total blocking time (TBT), bundle size, and long tasks."
        ),
        "why": (
            "Slow pages lose users before the product is seen, and janky interactions make "
            "a correct app feel broken. Performance is also a correctness constraint on "
            "the frontend: a 300 ms synchronous handler on every keystroke blocks input no "
            "matter how clean the code is. Because loading, rendering and interaction fail "
            "for different reasons, measuring them separately is what turns a vague "
            "'it feels slow' into a fix you can verify."
        ),
        "where": [
            "A dashboard whose first paint waits on a large chart bundle",
            "A search box that re-renders thousands of rows on every keystroke",
            "An image gallery that shifts content while pictures load",
            "A mobile web app on a slow network and a low-end phone",
            "A marketing page where LCP directly affects conversion",
        ],
        "how": [
            "Measure first: field data (real users) tells you which vital is bad; lab tools (Performance panel, Lighthouse) let you reproduce it.",
            "For LCP, identify the LCP element in the trace, then cut what delays it: critical CSS, the hero image, render-blocking scripts, server time.",
            "For INP, find long tasks and attribute them to handlers; split, defer, debounce or move work off the main thread.",
            "For CLS, reserve space for media and ads with width/height or aspect-ratio, and never inject content above what the user is reading.",
            "Reduce critical bytes: code-split by route, remove unused dependencies, compress and cache with content hashes.",
            "Lazy-load below the fold, but never the hero image or anything that is the LCP candidate.",
            "Virtualise long lists so the DOM holds the visible window, not every row.",
            "Re-measure the same interaction after each change; keep the trace, not just the score.",
        ],
        "tradeoffs": [
            "Virtualisation vs simplicity: a tiny DOM is fast, but you lose native find-in-page, and variable row heights need measurement.",
            "Lazy loading vs LCP: deferring offscreen work saves bytes, but lazy-loading the hero delays the one metric users feel first.",
            "Code splitting vs request overhead: smaller initial bundles mean more round trips; over-splitting can make the first interaction slower.",
            "Lab vs field: a trace is repeatable and explainable, field data is the truth about real devices and networks - you need both.",
            "TBT vs INP: TBT is a lab proxy that is easy to compute, INP is the real interaction metric; optimising the proxy can miss the user experience.",
            "Compression vs minification: minification cuts parse and transfer size, compression cuts transfer only; neither fixes a long task.",
        ],
        "architecture": [
            "user experience: load -> render -> interact",
            "metrics: LCP (loading) | CLS (stability) | INP (interaction)",
            "diagnostics: long tasks -> TBT; bundle graph -> critical bytes; trace -> attribution",
            "fix loop: reproduce -> attribute -> change one thing -> re-measure the same trace",
            "rendering: HTML/CSS -> layout -> paint -> composite, each with its own cost",
        ],
        "worked_example": (
            "The demo task list is [12, 80, 120, 45, 200] ms. Three tasks exceed the 50 ms "
            "long-task threshold, and only their excess counts: (80-50) + (120-50) + "
            "(200-50) = 250 ms of total blocking time, even though the tasks sum to 457 ms. "
            "The second half shows the other half of the budget: a 10,000-row list with "
            "32 px rows in a 640 px viewport needs 21 rows on screen - 20 that fit plus one "
            "partial - so virtualising keeps the DOM bounded while scrolling only changes "
            "which slice is rendered."
        ),
        "skeleton": """FRAME_BUDGET_MS = 1000 / 60
LONG_TASK_MS = 50


def blocking_time(tasks):
    # TODO: sum only the part of each task beyond LONG_TASK_MS
    ...


def visible_rows(scroll, viewport, row_height, total):
    # TODO: first visible index, then how many fit, plus one partial row
    ...


tasks = [12, 80, 120, 45, 200]
# TODO: print the frame budget, the long tasks and the total blocking time

total, row_height, viewport = 10_000, 32, 640
for scroll in (0, 3200):
    # TODO: print the row range and the node count instead of all rows
    ...
""",
        "implementation": """FRAME_BUDGET_MS = 1000 / 60  # one frame at 60 fps
LONG_TASK_MS = 50           # a task longer than this blocks input


def blocking_time(tasks):
    return sum(max(0, task - LONG_TASK_MS) for task in tasks)


def visible_rows(scroll, viewport, row_height, total):
    start = min(total, scroll // row_height)
    end = min(total, start + viewport // row_height + 1)
    return start, end


tasks = [12, 80, 120, 45, 200]
print(f"frame budget: {FRAME_BUDGET_MS:.2f} ms")
print("long tasks:", [task for task in tasks if task > LONG_TASK_MS])
print("total blocking time:", blocking_time(tasks), "ms")

total, row_height, viewport = 10_000, 32, 640
for scroll in (0, 3200):
    start, end = visible_rows(scroll, viewport, row_height, total)
    print(f"scroll={scroll}: rows {start}..{end - 1} -> {end - start} nodes instead of {total}")""",
        "line_notes": [
            "FRAME_BUDGET_MS documents the 60 fps target: work that takes longer than a frame is not lost, it is deferred to the next one.",
            "LONG_TASK_MS = 50 is the threshold behind Total Blocking Time: only the excess over 50 ms counts, not the whole task.",
            "blocking_time sums that excess, so a 200 ms task contributes 150 ms - the number that matters for responsiveness.",
            "visible_rows is pure geometry: start index from the scroll offset, count from the viewport height, plus one for the partially visible row.",
            "min(total, ...) clamps the slice at the end of the list, so the last screen never overruns the data.",
            "The printed node count is what the DOM pays for; the 10,000 rows stay in the data, not in the document.",
        ],
        "expected_output": """frame budget: 16.67 ms
long tasks: [80, 120, 200]
total blocking time: 250 ms
scroll=0: rows 0..20 -> 21 nodes instead of 10000
scroll=3200: rows 100..120 -> 21 nodes instead of 10000""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A search box became laggy after a 'small' feature: every keystroke now runs a "
            "fuzzy match over 10,000 rows synchronously. The first instinct is to minify "
            "the bundle, but the trace tells a different story - LCP is unchanged while "
            "each keypress shows a 350 ms long task. Diagnose in this order: record the "
            "interaction in the Performance panel, find the long task, read its call "
            "tree to the handler, and check whether the work is layout, script or "
            "network. Then fix the actual cost: debounce the input, precompute an index, "
            "move the match to a worker, and virtualise the result list. Re-record the "
            "same keystroke before and after and compare task duration - never conclude "
            "'it feels faster' from a changed score alone. If CLS also regressed, look "
            "for an image or a results banner inserted above the input without reserved "
            "space."
        ),
        "followups": [
            {
                "q": "What do LCP, INP and CLS each measure, and which fix belongs to which?",
                "a": "LCP: when the largest viewport element painted - fix critical CSS, the hero image, render-blocking scripts, server time. INP: latency from input to the next paint - fix long tasks, split handlers, move work to a worker. CLS: unexpected layout movement - reserve dimensions for media, ads and injected content. They are separate budgets, so a fix for one rarely helps another.",
            },
            {
                "q": "Why is minifying everything not enough?",
                "a": "Minification reduces bytes, which helps loading and parse time. It does not remove a 350 ms handler, a re-render of 10,000 rows, or an image without dimensions. If the trace shows a long task or a layout shift, smaller JavaScript changes none of it. Measure first, then choose the fix that matches the bottleneck.",
            },
            {
                "q": "When is lazy loading the wrong choice?",
                "a": "When the resource is the LCP candidate or is needed for the first interaction. Lazy-loading the hero image or the above-the-fold chart adds a round trip exactly when the user is waiting. Lazy-load below the fold, offscreen routes and heavy widgets that are not part of the first screen.",
            },
            {
                "q": "How do lab and field measurements differ?",
                "a": "Lab tools (Lighthouse, the Performance panel) run a controlled page load on your machine: repeatable and good for attribution. Field data (RUM, CrUX) aggregates real users, devices and networks: the truth about what people experience, but noisy and hard to reproduce. Use field data to find what is bad, lab traces to explain why, and both to confirm the fix.",
            },
            {
                "q": "What breaks when you virtualise a list?",
                "a": "Browser find-in-page only searches rendered nodes, an offscreen row is invisible to screen readers unless you manage counts and live regions, focus can be lost when the row containing it unmounts, and variable row heights need measurement. Keep the accessible count, render focused rows, and test keyboard navigation - speed is not worth a list that cannot be read.",
            },
        ],
        "spoken_answer": (
            "I treat frontend performance as three budgets. Loading: LCP - I find the "
            "largest element, then cut render-blocking CSS and scripts, compress the hero "
            "image and split the bundle by route. Stability: CLS - reserve space for media "
            "and anything injected above the fold. Interaction: INP - I look for long tasks, "
            "attribute them to handlers, and split, debounce or move work to a worker. TBT, "
            "the sum of the excess over 50 ms per long task, is my lab proxy for "
            "responsiveness. I always measure before and after on the same interaction, "
            "because minifying a bundle does nothing for a 350 ms keystroke handler, and a "
            "green score does not prove the user-visible delay is gone."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's fe-performance entry renders a virtualised list. Why does 21 rows matter when the data has 10,000?",
                "a": "Because DOM size and layout cost scale with rendered nodes, not with the rows in the data. The visible window is computed from scroll offset and viewport height, so only the rows on screen exist in the document; scrolling changes the slice. The same idea keeps a long interview history or job list responsive.",
            },
            {
                "q": "app/coach/static/coach.js updates a character counter on every input event. Is that a performance bug?",
                "a": "Not by itself: the handler writes one text node, which is cheap. The pattern to watch is doing expensive work in an input handler - layout reads, filtering a large list, or a network call per keystroke. If you add any of that, debounce it or move it off the main thread; a counter alone does not justify it.",
            },
            {
                "q": "Why does the countdown in coach.js use setTimeout(tick, 1000) instead of requestAnimationFrame?",
                "a": "It changes one text node once per second. requestAnimationFrame would wake up 60 times a second for a change that happens once, and timers are also throttled in background tabs. Use rAF for visual updates tied to the frame; use a timer for a clock display.",
            },
            {
                "q": "extended.py's fe-http-cache entry says immutable hashed assets can be cached for a year while HTML stays short-lived. Why is that also a performance decision?",
                "a": "Caching is the cheapest performance win: a hashed bundle never changes under its URL, so the browser reuses it instead of paying the network again, while the short-lived HTML is what points at the new hashes. Get the policy backwards - long-cached HTML - and users keep an old app; cache nothing and every visit pays full price.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a 300 ms task to the list and predict the new "
            "total blocking time before running. Finally, change row_height to 48 and "
            "explain why the node count changes while the data size does not."
        ),
        "common_errors": [
            "Optimising without a trace (minifying before measuring)",
            "Lazy-loading the hero image and making LCP worse",
            "Images without dimensions, causing layout shift",
            "Reading layout properties in a loop (layout thrash)",
            "Rendering every row of a long list",
            "Treating a Lighthouse score as proof that the interaction is fast",
        ],
        "modifications": [
            "Add a layout-thrash counter: simulate alternating read and write operations and count the forced reflows in a simple cost model.",
            "Report the median task duration as well as TBT, and explain which one better matches what a user feels.",
            "Add a variable row height and recompute the visible range with a cumulative-height list.",
        ],
        "challenge": (
            "Take one real page, record a trace, and write down its LCP element, worst long "
            "task and any layout shift with the element that caused it. Fix only the worst "
            "one, then re-record and prove the change with the same interaction."
        ),
        "interview": [
            {"q": "How would you diagnose a slow page?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What are Core Web Vitals and how do you improve INP?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can lazy loading hurt performance?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Mobile
    # ------------------------------------------------------------------
    "mob-mobile-permissions": {
        "depth": "full",
        "intro": (
            "In one sentence: a permission is a request for a capability at the moment the "
            "user needs it, with a reason - and every outcome, including no, needs a path "
            "through the app. This lesson models the decision, shows the platform "
            "differences and gives the follow-ups."
        ),
        "what": (
            "Runtime permissions are the operating system's gate on sensitive capabilities "
            "(camera, location, microphone, contacts, notifications). The app declares what "
            "it may ask for, then at runtime the OS shows a system dialog and records the "
            "user's answer. Between the app and the feature sit four states: not asked, "
            "granted, denied (may ask again) and permanently denied (can only be changed in "
            "Settings)."
        ),
        "why": (
            "Permissions are where privacy, trust and feature availability meet. Asking for "
            "everything at launch trains users to deny, a denial that is not handled turns a "
            "working app into a blank screen, and on iOS one careless prompt can be final "
            "for that install. Store review also checks declarations and purpose strings, so "
            "a sloppy request can be both a bad experience and a rejected release."
        ),
        "where": [
            "Camera or photo library when uploading a resume or profile picture",
            "Location when showing nearby jobs or setting a city",
            "Microphone during a mock interview or speech-to-text practice",
            "Notifications when a recruiter reply arrives",
            "Contacts when asking for a referral",
            "Calendar when scheduling an interview reminder",
        ],
        "how": [
            "Map each feature to the minimum capability it needs - and prefer a system picker (photo picker, file picker) when one exists without a permission.",
            "Declare only those capabilities: the Android manifest / the iOS Info.plist purpose strings.",
            "Check the current status before asking; never assume granted.",
            "Ask at the moment of need, with a one-line in-app rationale that says why and what happens if the user says no.",
            "Show the system prompt once - on iOS a denial is final for the app, on Android a second ask may be allowed.",
            "Handle every result: granted -> use it; denied -> explain and degrade; permanently denied -> offer a Settings link and a fallback.",
            "Degrade instead of blocking: photo picker instead of camera, typed city instead of GPS, in-app inbox instead of push.",
            "Re-check on resume, because the user can change the answer in Settings while the app is in the background.",
            "Test every state on both platforms, including 'deny once', 'deny twice' and 'granted later in Settings'.",
        ],
        "tradeoffs": [
            "Ask at launch vs in context: launch is one dialog for everything and invites denial; in context is only understandable when the feature is reachable.",
            "Pre-permission rationale vs direct system prompt: the extra screen can lose users, but on iOS a burned system prompt cannot be shown again.",
            "Blocking vs degrading: blocking keeps the feature honest but loses the user; degrading keeps them but needs a real fallback for every capability.",
            "Minimum permissions vs feature richness: fewer permissions means less friction, fewer policy declarations and more fallback code.",
            "Android vs iOS parity: the same UX should feel native, but the constraints are not the same - iOS denials are terminal, Android has a second ask and a Settings path.",
            "Privacy vs personalisation: location improves nearby results but is the most sensitive ask; a typed city is often good enough.",
        ],
        "architecture": [
            "feature -> capability -> permission(s)",
            "status: not asked | granted | denied | permanently denied",
            "decision: rationale -> system prompt -> result -> feature or fallback",
            "fallback: an alternative capability (picker, manual entry, in-app inbox)",
            "platform adapter: Android (manifest, ask again, settings intent) vs iOS (Info.plist string, one prompt, Settings URL)",
            "test matrix: platform x status x denial count x feature",
        ],
        "worked_example": (
            "The demo walks six cases for the camera. On Android with no prior denial it "
            "shows a rationale and asks; after one denial it asks again with a rationale; "
            "after two it stops asking and opens app settings, with the photo picker as the "
            "fallback. On iOS the first ask carries the purpose string; a denial sends the "
            "user to Settings because the system will not prompt again. A granted status "
            "short-circuits everything and uses the camera directly. The denial count is a "
            "model of Android's 'don't ask again' behaviour, not a real OS API."
        ),
        "skeleton": """def next_step(platform, status, denials, capability):
    # TODO: granted short-circuits
    # TODO: iOS - one prompt, then Settings
    # TODO: Android - rationale, second ask, then Settings
    # TODO: always return (action, fallback)
    ...


cases = [
    ("android", "not_asked", 0),
    ("android", "denied", 1),
    ("android", "denied", 2),
    ("ios", "not_asked", 0),
    ("ios", "denied", 1),
    ("ios", "granted", 0),
]
for platform, status, denials in cases:
    # TODO: print platform, status, action and fallback
    ...
""",
        "implementation": """def next_step(platform, status, denials, capability):
    if status == "granted":
        return f"use {capability}", "none needed"
    if platform == "ios":
        if status == "not_asked":
            return f"ask for {capability} with a purpose string", "degrade until answered"
        return "open Settings", "use the photo picker meanwhile"
    if denials == 0:
        return f"show rationale, then ask for {capability}", "manual entry meanwhile"
    if denials == 1:
        return f"ask again with rationale for {capability}", "manual entry meanwhile"
    return "open app settings", "use the photo picker meanwhile"


cases = [
    ("android", "not_asked", 0),
    ("android", "denied", 1),
    ("android", "denied", 2),
    ("ios", "not_asked", 0),
    ("ios", "denied", 1),
    ("ios", "granted", 0),
]
for platform, status, denials in cases:
    action, fallback = next_step(platform, status, denials, "camera")
    print(f"{platform:<7} {status:<9} denials={denials}: {action} | fallback: {fallback}")""",
        "line_notes": [
            "The granted branch is first: once the capability works, nothing else should matter.",
            "The platform split is explicit because the prompt rules really differ - this is not cosmetic branching.",
            "iOS has no 'ask again' branch: after a denial the only path is Settings, and the fallback keeps the feature usable meanwhile.",
            "denials models Android's behaviour: rationale first, a second ask, then the system stops showing the dialog.",
            "Every branch returns a fallback, so no user is left with a dead button.",
            "The case table is the test matrix in miniature: platform, status and denial count.",
        ],
        "expected_output": """android not_asked denials=0: show rationale, then ask for camera | fallback: manual entry meanwhile
android denied    denials=1: ask again with rationale for camera | fallback: manual entry meanwhile
android denied    denials=2: open app settings | fallback: use the photo picker meanwhile
ios     not_asked denials=0: ask for camera with a purpose string | fallback: degrade until answered
ios     denied    denials=1: open Settings | fallback: use the photo picker meanwhile
ios     granted   denials=0: use camera | fallback: none needed""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The camera button shows a blank screen for 'half the users'. Diagnose by "
            "logging platform, permission status and denial count at the moment of use. "
            "Typical findings: iOS users who denied once never see another prompt, so the "
            "app waits forever; Android users past the second denial have no Settings path; "
            "on iOS a missing purpose string crashes the app at request time (check the "
            "crash log for the usage-description key). Fix in order: re-check the status "
            "instead of caching it, add the Settings path only when the platform will not "
            "prompt again, add a fallback for every denial, and re-check on resume because "
            "the user may grant it in Settings while the app is backgrounded. Then run the "
            "full matrix - grant, deny once, deny twice, change in Settings - on both "
            "platforms."
        ),
        "followups": [
            {
                "q": "How do Android and iOS permission models differ?",
                "a": "Android has runtime permissions since Android 6: an app may ask again with a rationale, and after repeated denials the system stops showing the dialog ('don't ask again'). iOS shows the system prompt once per permission per install; a denial can only be changed in Settings. iOS also requires an Info.plist purpose string, and requesting without one crashes the app. Design for the stricter model (iOS) and use Android's second chance where it exists.",
            },
            {
                "q": "Why not request every permission at launch?",
                "a": "A user who has not used the feature has no reason to grant it, so a wall of dialogs trains them to deny - and on iOS a denial is final. Asking in context gives a reason the user can evaluate, and a feature that is visible when asked is more likely to be granted. It also keeps the app usable for someone who says no.",
            },
            {
                "q": "What should happen when the user permanently denies?",
                "a": "Explain in one line what stops working, offer a Settings button when the platform will not prompt again, and keep a fallback available - the photo picker, manual entry or an in-app inbox. Never nag with repeated dialogs and never block the whole app for one optional capability.",
            },
            {
                "q": "What is a purpose string and why does it matter technically?",
                "a": "It is the short user-facing reason in Info.plist (for example NSCameraUsageDescription) shown inside the iOS prompt. It is not just copy: requesting the permission without it terminates the app. The text should say what the app does with the data, not 'needs camera access'.",
            },
            {
                "q": "How do you test permission flows?",
                "a": "A matrix of platform x status x denial count x entry point: granted, denied once, denied twice / don't ask again, changed in Settings while backgrounded, and a system-picker fallback. Reset app permission state between runs (uninstall or reset in Settings / adb), and verify that re-opening the feature re-checks the status instead of trusting a cached answer.",
            },
        ],
        "spoken_answer": (
            "I treat a permission as a capability request, not a setup step: map the feature "
            "to the minimum permission, declare only that, check the current status, and ask "
            "when the user actually starts the feature with a one-line reason. Then I handle "
            "all outcomes. Granted: use it. Denied: explain and degrade - photo picker, typed "
            "city, in-app inbox. Permanently denied: no more dialogs, a Settings link and the "
            "fallback. The platform differences matter: iOS shows the prompt once and a "
            "denial is final, while Android may allow a second ask before the system stops. I "
            "re-check on resume because Settings can change underneath me, and I test the "
            "whole matrix, because the blank-screen bug is almost always an unhandled denial, "
            "not a missing API."
        ),
        "project_drill": [
            {
                "q": "This repository has no Android or iOS module - where does the mobile track actually live?",
                "a": "In the coach content: extended.py defines mob-mobile-permissions with its key points and misconceptions, mentor_code_ui.py stores a small runnable decision demo, and this blueprint adds the platform model. The app itself is a FastAPI web dashboard, so the mobile topics are authored curriculum and demonstrated logic, not a shipped mobile client.",
            },
            {
                "q": "mentor_code_ui.py's decide() returns 'permanently denied - open settings' on the first denial. Where is that right and where is it premature?",
                "a": "Right on iOS: after one denial the system will not prompt again, so Settings is the only path. Premature on Android: the app can usually ask a second time with a rationale before the system treats it as 'don't ask again'. The deep version here adds a denial count so each platform gets its own rule instead of one shared guess.",
            },
            {
                "q": "Why does every branch of the demo return a fallback string instead of raising or returning nothing?",
                "a": "Because the product rule is degrade, do not block. A permission result is an expected outcome, not an error: the caller needs something to show the user. Returning the fallback with the decision keeps the UI code simple and makes 'what happens if they say no' visible in the output instead of hidden in an exception path.",
            },
            {
                "q": "tests/test_mentor.py asserts every concept's blueprint has non-empty followups and project_drill. Why does that help a track with no mobile code?",
                "a": "Because content completeness is testable without a device. The test guarantees that a candidate opening the mobile permission topic sees follow-ups, a drill and a spoken answer instead of an empty page - the same failure a real app would show as a blank screen. It is the content equivalent of handling the denial path.",
            },
        ],
        "exercise": (
            "Run the code. Add a case for iOS 'denied' with a notifications capability and "
            "one for Android granted, and predict both lines first. Then change the Android "
            "threshold so the Settings path starts after three denials and explain which "
            "real-world assumption that models."
        ),
        "common_errors": [
            "Requesting every permission at launch",
            "Assuming the permission is granted after the first ask",
            "Never handling denial, so the feature shows a blank screen",
            "Repeating the system prompt without a rationale",
            "Blocking the entire app for an optional capability",
            "Forgetting the iOS purpose string (the app crashes on request)",
            "Caching the status instead of re-checking on resume",
        ],
        "modifications": [
            "Add a 'rationale already shown' flag so the rationale screen appears at most once per feature.",
            "Model the notification permission separately: it is optional and should be asked after the user sees value.",
            "Return a structured decision (action, fallback, show_settings) instead of a tuple of strings and use it to render a menu.",
        ],
        "challenge": (
            "Write the permission test matrix for one feature on both platforms, including "
            "the Settings-while-backgrounded case, and implement the handler so every cell "
            "has a defined screen and no dead end."
        ),
        "interview": [
            {"q": "How do you handle runtime permissions?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is different between Android and iOS permission flows?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What do you do when a user denies a permission?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Behavioural
    # ------------------------------------------------------------------
    "hr-project": {
        "depth": "full",
        "intro": (
            "In one sentence: a project answer is a short technical story - problem, "
            "constraints, your actions, result, learning - told so the interviewer can probe "
            "any layer of it. This lesson gives the structure, a runnable story auditor, the "
            "traps and the follow-ups."
        ),
        "what": (
            "The project answer is the behavioural question where you choose the evidence. "
            "It should say what the project did and why it mattered, the stack and "
            "constraints, what you personally built, the hardest problem and how you solved "
            "it, the outcome (measured or qualitative), and what you learned. It is not a "
            "feature tour and not the team's press release."
        ),
        "why": (
            "Interviewers use it to verify the resume and to see how you think: can you "
            "separate your work from the team's, do you know why you chose something, do you "
            "know what failed? A vague answer invites generic follow-ups; a precise one lets "
            "the interviewer go deeper into exactly the areas you can defend. Honesty matters "
            "because the next three questions will test the claims you just made."
        ),
        "where": [
            "The behavioural round after the technical screen",
            "A hiring-manager interview ('walk me through a project')",
            "Campus placements and fresher interviews",
            "The resume line that the interviewer points at",
            "A portfolio or GitHub review that turns into a discussion",
        ],
        "how": [
            "Pick one project with a real decision, not the longest one.",
            "Open with the problem in one sentence: who needed what, and what was slow, manual or broken.",
            "Name the constraints: time, data, hardware, deadline, team size - they make your choices meaningful.",
            "Describe your actions with 'I': what you built, what you chose, what you tested.",
            "Go one level deeper on the hardest problem: symptom, diagnosis, fix, verification.",
            "State the result: a measured number if you have one, a qualitative outcome if you do not - never invent a metric.",
            "End with the learning: what you would do differently, tied to something concrete.",
            "Keep the main answer to 90-120 seconds, then let the interviewer choose the depth.",
            "Prepare a fact sheet: files, numbers, failures and trade-offs you can defend.",
            "Attribute shared work honestly ('the team built X; I owned Y').",
        ],
        "tradeoffs": [
            "One project deep vs many shallow: one story with layers shows more than five summaries.",
            "Technical depth vs business impact: engineers want the mechanism, managers want the outcome - include one line of each and expand on request.",
            "Metrics vs honesty: a real qualitative outcome beats an invented percentage, which collapses under one follow-up.",
            "Polish vs authenticity: a rehearsed story is clear but can hide the messy decision; keep the failure in.",
            "Chronology vs problem-first: 'first I did X, then Y' buries the point; lead with the problem and the result, use time only inside the hardest problem.",
            "Ownership vs credit: claiming the team's work wins the sentence and loses the interview; naming your part wins both.",
        ],
        "architecture": [
            "spine: problem -> constraints -> my actions -> hardest problem -> result -> learning",
            "fact sheet: repo files, numbers, decisions, failures, trade-offs",
            "delivery: 90-120 seconds for the spine, then depth on request",
            "follow-up layers: why this choice | what failed | how measured | what would you change | how would it scale",
            "honesty rule: 'I' for your work, 'we' for the team's, no number you could not explain",
        ],
        "worked_example": (
            "The auditor scores two stories. The vague one is 19 words: it says 'we built', "
            "uses 'learned' and contains no number, so it hits only the learning cue and its "
            "team credit has no 'I'. The strong one is 65 words and hits all five parts: the "
            "problem (300 policy pages, minutes per search, no citations), constraints "
            "(three weeks, no GPU), actions ('I built', 'I tested', 'I measured'), a result "
            "with a before-and-after (recall@5 from 0.52 to 0.86) and a learning that names "
            "the bottleneck and a change for next time. The stories are illustrative; the "
            "point is the shape, not the numbers."
        ),
        "skeleton": """PARTS = {
    "problem": (...),
    "constraints": (...),
    "action": (...),
    "result": (...),
    "learning": (...),
}


def audit(story):
    # TODO: lower-case the story, find which parts have a cue
    # TODO: flag 'we/our' credit when there is no 'I'
    # TODO: report whether it contains a number and its word count
    ...


stories = {"vague": "...", "strong": "..."}
for label, story in stories.items():
    # TODO: print the parts found, the missing ones, the flags and the length
    ...
""",
        "implementation": """PARTS = {
    "problem": ("problem", "needed", "slow", "could not", "manual"),
    "constraints": ("deadline", "budget", "no ", "only", "offline", "limited"),
    "action": ("i built", "i wrote", "i tested", "i chose", "i fixed", "i measured"),
    "result": ("reduced", "saved", "from", "to", "faster", "passed", "ms"),
    "learning": ("learned", "next time", "would", "because"),
}


def audit(story):
    text = story.lower()
    found = [name for name, cues in PARTS.items() if any(cue in text for cue in cues)]
    missing = [name for name in PARTS if name not in found]
    padded = f" {text} "
    borrowed_credit = (" we " in padded or "our " in padded) and " i " not in padded
    has_number = any(char.isdigit() for char in text)
    return found, missing, borrowed_credit, has_number, len(text.split())


stories = {
    "vague": (
        "We built an AI project and it was really good. The team worked hard "
        "and we learned a lot."
    ),
    "strong": (
        "The support team needed answers from 300 policy pages, but a search took minutes "
        "and could not cite a source. I had a deadline of three weeks and no GPU. I built a "
        "retrieval index in Python, tested 40 questions, and measured recall@5 from 0.52 to "
        "0.86. I learned that retrieval quality, not the model, was the bottleneck, so next "
        "time I would measure first."
    ),
}
for label, story in stories.items():
    found, missing, borrowed, number, count = audit(story)
    print(f"{label}: {count} words, parts={found}")
    print(f"  missing={missing} team-credit-without-I={borrowed} has-number={number}")""",
        "line_notes": [
            "The cue lists are heuristics: a part counts when one of its phrases appears, not when the sentence means it.",
            "Parts are reported as a set, not an order - a good story can state the result early, but all five should exist somewhere.",
            "borrowed_credit fires only when 'we/our' appears without any 'I', which is the specific failure of hiding behind the team.",
            "has_number is not a metric check: a number can be a date or invented. It is only a prompt to ask 'what does that number mean?'.",
            "Word count is a length signal: 19 words cannot carry five parts, while 65 can - but a long story can still be empty.",
            "Passing the audit does not prove the story is good: it proves none of the structural parts is missing.",
        ],
        "expected_output": """vague: 19 words, parts=['learning']
  missing=['problem', 'constraints', 'action', 'result'] team-credit-without-I=True has-number=False
strong: 65 words, parts=['problem', 'constraints', 'action', 'result', 'learning']
  missing=[] team-credit-without-I=False has-number=True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The story sounds smooth in rehearsal, but in the interview the follow-ups die: "
            "'what did you personally do?', 'why did you choose that?', 'what failed?'. "
            "Diagnose before rewriting: record the answer, transcribe it, and label each "
            "sentence as problem, constraint, action, result or learning. Most failing "
            "answers are missing the hardest-problem layer and the result, or use 'we' for "
            "the actions. Then check the fact sheet: can you name the file you changed, the "
            "trade-off you rejected, the bug you fixed and how you verified it? Fix with one "
            "concrete decision, one failure and one honest outcome, not more adjectives. "
            "Re-record and have someone else ask the three follow-ups before you call it done."
        ),
        "followups": [
            {
                "q": "Which project should I choose?",
                "a": "The one where you made a decision with a trade-off and can explain the layers - not necessarily the biggest. A small project with a real debugging story, a before-and-after and a clear ownership boundary beats a large team project you can only describe from the outside. If the interviewer names a project, use that one.",
            },
            {
                "q": "What if I have no metrics?",
                "a": "Say what actually changed qualitatively: 'the report loaded without timeouts', 'the manual step disappeared', 'the test coverage now includes the failure case'. Then explain how you would measure it: latency, error rate, time saved per task. Never invent a percentage - one follow-up ('how did you measure that?') exposes it and costs you the credibility of the whole answer.",
            },
            {
                "q": "How do I answer 'what was the hardest part?'",
                "a": "Pick a real technical difficulty, not 'managing time'. Give the symptom, how you diagnosed it, the fix you chose and why, and how you verified it. One layer deeper than the rest of the story is right - that is where the interviewer learns how you work.",
            },
            {
                "q": "How do I talk about a team project without sounding like a spectator?",
                "a": "Map the work first: for each part say who did it. Then tell the story from your lane - 'the team built the pipeline; I owned the scoring and the approval gate' - and be ready to discuss the parts you did not own at a design level. Honesty plus specificity reads as ownership; 'we' for everything reads as none.",
            },
            {
                "q": "How long should the answer be, and how deep?",
                "a": "About 90-120 seconds for the spine, with one layer of depth on the hardest problem. Then stop: the interviewer will choose where to go. Prepare three depths - 30 seconds, 2 minutes, 10 minutes - from the same fact sheet, and let the questions pick the level.",
            },
        ],
        "spoken_answer": (
            "I choose one project with a real decision and tell it as a short technical "
            "story. First the problem: who needed what, and what was slow or manual. Then the "
            "constraints - time, data, hardware - because they explain my choices. Then my "
            "actions with 'I': what I built, what I chose, what I tested. I spend one extra "
            "layer on the hardest problem: the symptom, how I diagnosed it, the fix and how I "
            "verified it. Then the result, measured if I have a number and qualitative if I "
            "do not - I never invent one. I end with the learning: what I would do "
            "differently. I keep the main answer to about two minutes and prepare a fact "
            "sheet - files, numbers, failures - so the follow-ups can go as deep as the "
            "interviewer wants. If it was a team effort, I say exactly which part was mine."
        ),
        "project_drill": [
            {
                "q": "extended.py defines hr-project with key_points and misconceptions as structured lists. Why does that produce a better lesson than one paragraph of advice?",
                "a": "Each key point is a check the answer can be held against ('state your personal contribution', 'explain the hardest problem', 'no invented metrics'), and each misconception is a named failure mode. The mentor can turn them into follow-ups and drills without re-parsing prose, which is exactly what this blueprint does with the story auditor.",
            },
            {
                "q": "mentor.py's _spoken_answer returns at most 900 characters. What does that imply for a 2-minute project answer?",
                "a": "At roughly 150 words per minute, two minutes is about 300 words, often more than 900 characters. The stored answer is a compressed reference, not a script: the candidate expands it with their own facts. It is also a reminder that the interview is spoken while the lesson is read.",
            },
            {
                "q": "tests/test_mentor.py requires project_drill, followups and spoken_answer for every concept. How does that protect a behavioural topic?",
                "a": "There is no compiler for advice. The test makes an empty section a test failure instead of a blank page in front of a candidate, so every topic - behavioural included - must ship a drill, five follow-ups and a spoken answer.",
            },
            {
                "q": "README.md describes this repository as a 'free-first, local AI job-search and interview-preparation agent'. How would you present it as a project answer without inventing metrics?",
                "a": "Problem: a job search needs many tools and paid subscriptions. Constraints: local, free, SQLite, no GPU. Actions: the discovery and application pipeline plus the coach module. Result: qualitative and true - it runs locally with no account or subscription, and the dashboard covers search, tracking and interview practice. That is a complete story with zero invented numbers; scale or time-saved numbers would need a measurement first.",
            },
        ],
        "exercise": (
            "Run the auditor. Rewrite the vague story until it prints all five parts, no "
            "borrowed credit and a number you can explain. Then delete the learning sentence "
            "and see which follow-up question the missing part would invite."
        ),
        "common_errors": [
            "Telling the feature tour instead of the problem and the decision",
            "Using 'we' for work you personally did, or 'I' for the team's",
            "Inventing a metric that cannot survive a follow-up",
            "No hardest-problem layer, so the story has no depth",
            "Reciting a memorised script and collapsing when interrupted",
            "Choosing the biggest project instead of the one you can defend",
        ],
        "modifications": [
            "Add a cue for a decision plus its trade-off ('chose', 'instead of', 'because') and see which story scores higher.",
            "Add a penalty for jargon that is not explained and rewrite the strong story without it.",
            "Print the parts in story order (by first cue position) instead of a fixed dict order, and explain why order matters for delivery.",
        ],
        "challenge": (
            "Write your project answer at three lengths - 30 seconds, 2 minutes, 10 minutes - "
            "from one fact sheet, then have someone ask the five follow-ups this lesson lists "
            "and note which one you cannot answer."
        ),
        "interview": [
            {"q": "Tell me about a project you are proud of.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "What was the hardest problem in that project?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What would you do differently if you rebuilt it?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Aptitude
    # ------------------------------------------------------------------
    "apt-speed-distance": {
        "depth": "full",
        "intro": (
            "In one sentence: distance = speed x time, and almost every speed question "
            "is won by fixing the units and the base before doing arithmetic - especially "
            "average speed over equal distances, which is the harmonic mean, not the "
            "arithmetic one. This lesson shows the mechanism, runnable helpers and the "
            "classic traps."
        ),
        "what": (
            "Speed is distance per unit time (km/h, m/s), so distance = speed x time and "
            "time = distance / speed. Two complications generate most questions: unit "
            "conversion (1 km/h = 5/18 m/s) and averaging - the average speed of a journey "
            "is total distance / total time, which is the harmonic mean when equal "
            "distances are covered at different speeds. Relative speed handles two moving "
            "objects, and the boat-and-stream pair is just downstream = still + stream, "
            "upstream = still - stream."
        ),
        "why": (
            "It is the base under train-crossing, boat-stream, race and data-interpretation "
            "questions, and it is where plausible wrong answers are easiest to produce: "
            "mixing minutes with km/h, averaging speeds arithmetically, or adding streams "
            "in the wrong direction. The habits - write the units, name the base, check the "
            "magnitude - transfer to any rate problem."
        ),
        "where": [
            "Train crossing and platform questions",
            "Boat and stream problems",
            "Commute and travel planning",
            "Races and relative speed in data interpretation",
            "Any rate calculation in code (throughput, timeouts, retries)",
        ],
        "how": [
            "Write the relation and the unit of every quantity before computing.",
            "Convert to one unit at the boundary: km/h with minutes becomes km/h with hours/60, or km/h becomes m/s with 5/18.",
            "For average speed use total distance / total time; for equal distances that simplifies to 2ab/(a+b).",
            "For two objects moving in opposite directions, add the speeds; when chasing, subtract.",
            "For trains crossing each other use the sum of their lengths; crossing a pole uses only the train's length.",
            "For boats: downstream = still + stream, upstream = still - stream, so still = (down + up)/2 and stream = (down - up)/2.",
            "Estimate the answer first and reject anything off by an order of magnitude.",
        ],
        "tradeoffs": [
            "Formula vs first principles: the harmonic mean is fast but easy to misremember; total distance / total time is slower but self-checking.",
            "Exact fractions vs decimals: fractions stay exact through conversions (5/18), decimals are easier to compare with options.",
            "km/h vs m/s: km/h suits trains between stations, m/s suits crossing times - convert once, not twice.",
            "Shortcut vs drawing: relative-speed arrows are quick for two objects, a small diagram is safer for boats and platforms.",
            "Speed vs checking: in a timed test, estimate with round numbers to eliminate options, then compute exactly only if two remain.",
        ],
        "architecture": [
            "core relation: d = s x t (and its two rearrangements)",
            "units: km/h <-> m/s via 5/18; minutes <-> hours via 1/60",
            "one object: distance, speed, time",
            "two objects: relative speed = sum (opposite) or difference (same direction)",
            "boat: downstream/upstream <-> still-water and stream",
            "check: magnitude, units, and the harmonic-vs-arithmetic sanity check",
        ],
        "worked_example": (
            "Equal distances at 30 and 70 km/h average to 2x30x70/100 = 42 km/h, not 50: "
            "you spend more time at the slower speed, so it pulls the average down. Two "
            "trains 120 m and 180 m long at 54 and 36 km/h have a relative speed of 90 km/h "
            "= 25 m/s and cross in 300/25 = 12 s. A boat with downstream 15 and upstream 9 "
            "has still-water speed (15+9)/2 = 12 and stream (15-9)/2 = 3 km/h. And 18 km/h "
            "for 20 minutes covers 18 x 1/3 = 6 km - treating 20 as hours gives 360, the "
            "classic unit error."
        ),
        "skeleton": """def kmh_to_ms(speed):
    # TODO: km/h -> m/s
    ...


def average_speed_equal_distance(a, b):
    # TODO: harmonic mean, not (a + b) / 2
    ...


def crossing_time(length1, length2, speed1, speed2):
    # TODO: relative speed in m/s, total length
    ...


def boat_speeds(downstream, upstream):
    # TODO: return still-water and stream
    ...


# TODO: print conversions, the two averages, the crossing time and a unit-mismatch example
""",
        "implementation": """def kmh_to_ms(speed):
    return speed * 5 / 18


def average_speed_equal_distance(a, b):
    return 2 * a * b / (a + b)


def crossing_time(length1, length2, speed1, speed2):
    # Opposite directions: relative speed is the sum, converted to m/s.
    return (length1 + length2) / kmh_to_ms(speed1 + speed2)


def boat_speeds(downstream, upstream):
    return (downstream + upstream) / 2, (downstream - upstream) / 2


print("54 km/h =", kmh_to_ms(54), "m/s")
print("36 km/h =", kmh_to_ms(36), "m/s")
print("equal-distance average of 30 and 70 =", average_speed_equal_distance(30, 70), "km/h")
print("arithmetic mean (the trap) =", (30 + 70) / 2, "km/h")
print("crossing time =", crossing_time(120, 180, 54, 36), "s")

still, stream = boat_speeds(15, 9)
print("boat still-water =", still, "km/h, stream =", stream, "km/h")

naive = 18 * 20
correct = 18 * (20 / 60)
print("18 km/h for 20 min: naive =", naive, "km, correct =", correct, "km")""",
        "line_notes": [
            "kmh_to_ms is the only conversion used later; doing it once at the boundary prevents mixed units.",
            "average_speed_equal_distance is the harmonic mean: 2ab/(a+b), derived from total distance over total time.",
            "The arithmetic mean is printed next to it precisely because it is the attractive wrong answer.",
            "crossing_time adds the lengths and divides by the relative speed - correct only for opposite directions.",
            "boat_speeds inverts the more familiar downstream/upstream pair: the average is still water, half the difference is the stream.",
            "The last pair shows the unit bug numerically: 360 looks plausible only until you check the units.",
        ],
        "expected_output": """54 km/h = 15.0 m/s
36 km/h = 10.0 m/s
equal-distance average of 30 and 70 = 42.0 km/h
arithmetic mean (the trap) = 50.0 km/h
crossing time = 12.0 s
boat still-water = 12.0 km/h, stream = 3.0 km/h
18 km/h for 20 min: naive = 360 km, correct = 6.0 km""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate computes 360 km for a 20-minute ride at 18 km/h. Nothing is wrong "
            "with the multiplication - the units are. Diagnose by writing the unit next to "
            "every number: 18 km/h x 20 min is not km unless minutes become hours. Convert "
            "once at the boundary (20 min = 1/3 h) and check the magnitude: a 20-minute ride "
            "cannot be 360 km at a bicycle-like speed. The second classic failure is "
            "averaging speeds arithmetically: for equal distances at 10 and 90 km/h the "
            "answer is 18 km/h, not 50 - test with an extreme pair, where the harmonic mean "
            "sits near the slow speed because that is where the time is spent."
        ),
        "followups": [
            {
                "q": "Why is average speed over equal distances the harmonic mean?",
                "a": "Average speed is total distance / total time. With two equal distances d at a and b, the time is d/a + d/b, so the average is 2d / (d/a + d/b) = 2ab/(a+b). The arithmetic mean would be right only if you spent equal time at each speed, not equal distance.",
            },
            {
                "q": "When do you convert km/h to m/s?",
                "a": "Whenever a time or a length is in metres or seconds - train crossings, poles, platforms. Multiply by 5/18. If everything is in km and hours, stay in km/h. Convert once, write the unit, and never mix a km/h speed with a seconds time.",
            },
            {
                "q": "How does relative speed work for two trains?",
                "a": "Opposite directions: add the speeds. Same direction: subtract (the faster gains on the slower). Then convert to m/s and divide the total distance by the relative speed: sum of lengths when crossing each other, the train's own length when crossing a pole, train plus platform when crossing a platform.",
            },
            {
                "q": "How do you get still-water speed and stream speed?",
                "a": "Downstream = still + stream, upstream = still - stream. Add the two equations: still = (down + up)/2. Subtract: stream = (down - up)/2. If you are given distance and time, compute the downstream or upstream speed first, then apply this.",
            },
            {
                "q": "What is the fastest check in an exam?",
                "a": "Estimate with round numbers and check the magnitude: a 300 m crossing at about 25 m/s is about 12 s, not 120. For averages, use an extreme pair - 10 and 90 must give 18, not 50 - which immediately exposes arithmetic averaging. Units and magnitude catch most errors before you compare options.",
            },
        ],
        "spoken_answer": (
            "Speed is distance per time, so I write d = s x t and, more importantly, the "
            "unit of each quantity. If lengths are in metres or times in minutes, I convert "
            "once: km/h to m/s is 5/18, minutes to hours is 1/60. For average speed I use "
            "total distance over total time; over equal distances that is the harmonic mean "
            "2ab/(a+b), which is why 30 and 70 average to 42, not 50 - the slower speed "
            "occupies more time. For two objects I add speeds when they move towards each "
            "other and subtract when chasing, and for trains I add the lengths when they "
            "cross. For boats, downstream is still plus stream and upstream is still minus "
            "stream, so still water is the average and the stream is half the difference. "
            "Finally I check the magnitude, because a unit error produces a plausible number."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/aptitude.py has ten apt-speed questions (apt-speed-1..10). What does that spread buy over one question per topic?",
                "a": "Each question targets a different sub-skill: unit conversion (apt-speed-2), train crossing (apt-speed-3), boat-stream (apt-speed-4), harmonic average (apt-speed-5), pole crossing, multi-leg average and relative speed. One question would test one of them; the set tests whether you can choose the right model, which is what placement rounds measure.",
            },
            {
                "q": "apt-speed-5 asks for the average of equal distances at 30 and 70 km/h. Why is 50 an option?",
                "a": "Because arithmetic averaging is the natural wrong answer and it is deliberately offered as a distractor: the options are 50, 48, 42 and 45, with 42 correct. A well-built MCQ encodes the likely mistake in the options, so the explanation can say exactly why the harmonic mean is right.",
            },
            {
                "q": "apt-speed-3 is the two trains question from the demo. How does the stored explanation differ from the code?",
                "a": "The explanation states the answer in prose - relative speed 90 km/h = 25 m/s, total length 300 m, 12 s - while the helper computes it from the same inputs. The prose is what a candidate reads; the code is what makes the arithmetic checkable. Both must agree, which is why the demonstration is a good sanity test for the explanation.",
            },
            {
                "q": "app/coach/routes.py's aptitude_submit marks an answer with chosen_index == question.correct_index. Why is index equality safer than comparing option text?",
                "a": "The index identifies the option regardless of wording, duplicates or whitespace, and 'not answered' stays explicit as None. Text comparison would break the moment an option is reworded or two options are similar - and speed questions often have very similar-looking numeric options.",
            },
        ],
        "exercise": (
            "Run the code. Then change the crossing speeds to same-direction (60 and 42 km/h), "
            "predict the new time before running, and decide what the formula must change. "
            "Finally, find the speed that makes the equal-distance average 48 when one leg "
            "is 40 km/h."
        ),
        "common_errors": [
            "Mixing km/h with minutes or metres",
            "Averaging speeds arithmetically over equal distances",
            "Adding speeds when one object chases another",
            "Using the train's length alone when crossing a platform",
            "Swapping still-water and stream in the boat formulas",
            "Trusting a plausible magnitude without a unit check",
        ],
        "modifications": [
            "Add a same_direction flag to crossing_time and verify the pole case (length2 = 0, speed2 = 0) separately.",
            "Use Fraction from the standard library to show the exact harmonic mean instead of a float.",
            "Add a function that returns the time for each leg of a journey and compare the harmonic mean with the true total distance / total time.",
        ],
        "challenge": (
            "Build a small journey calculator: several legs with distance and speed, total "
            "distance, total time and average speed - then prove that the average is not the "
            "arithmetic mean of the leg speeds unless the legs take equal time."
        ),
        "interview": [
            {"q": "Two trains cross each other - how do you find the time?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why is the average speed over equal distances not the average of the speeds?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "A boat takes different times downstream and upstream - find the stream speed.", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Verbal
    # ------------------------------------------------------------------
    "verbal-reading-comprehension": {
        "depth": "full",
        "intro": (
            "In one sentence: every reading-comprehension answer must be traceable to a line in "
            "the passage - the correct one is supported, and an inference must follow necessarily, "
            "not just plausibly. This lesson turns that rule into a runnable evidence checker and "
            "shows where a lexical check stops being honest."
        ),
        "what": (
            "Reading comprehension asks you to answer from a passage, not from memory: the main "
            "idea (topic plus the author's point), a detail (stated somewhere), an inference (must "
            "follow from what is stated), the tone (attitude signalled by word choice) or the "
            "meaning of a word in context. The correct option is supported by the text; a "
            "distractor is often true in the world, but not stated, or stated with an unsupported "
            "extreme."
        ),
        "why": (
            "It tests reading under constraint - the same skill as reading a spec, a bug report or "
            "an API document accurately. It is also where careful candidates lose marks by "
            "answering the question they expected instead of the one asked. Practising evidence "
            "discipline improves both the test score and the everyday habit of checking a claim "
            "against its source."
        ),
        "where": [
            "Placement and competitive verbal sections",
            "Reading technical documentation before coding",
            "Reviewing a research summary or a policy page",
            "Understanding an issue or a pull request description",
            "Summarising a long report for someone who will not read it",
        ],
        "how": [
            "Skim once for structure: what is the topic, what is the author's claim, where is a contrast (but, yet, however), an example or a conclusion?",
            "Read the question and classify it: main idea, detail, inference, tone or vocabulary.",
            "For a detail question, locate the exact lines and re-read the window around them before looking at the options.",
            "For a main idea, ask what the whole passage is about - not which sentence was most interesting.",
            "For an inference, ask the counterexample test: could the passage be true and the option false? If yes, it does not follow.",
            "For tone, read the adjectives and hedges (clearly, suggests, unfortunately), not the topic.",
            "For vocabulary, replace the word in the sentence with each option and re-read.",
            "Eliminate options with extreme qualifiers, a different scope, or a true fact that the passage never states.",
            "Verify the final choice by pointing at the line that supports it.",
        ],
        "tradeoffs": [
            "Skim vs close read: structure first is faster and enough for main idea; detail and inference need the local close read.",
            "Memory vs passage: memory is faster but drifts under time pressure - return to the lines for anything that matters.",
            "Exact matching vs inference: a lexical check can locate evidence and flag unsupported words, but it cannot certify that a paraphrase follows - the last step is judgement.",
            "Speed vs certainty: eliminating confidently wrong options is cheap; deciding between two close ones deserves the extra re-read.",
            "Main idea vs detail: the detail option is attractive because it is provably true; the main idea must cover the whole passage.",
        ],
        "architecture": [
            "passage -> structure map: topic | claim | contrast | evidence | conclusion",
            "question -> type: main idea | detail | inference | tone | vocabulary",
            "type -> strategy: whole passage | locate lines | counterexample test | adjective scan | substitution",
            "option -> evidence check: grounded? extreme? scope shift? true but unstated?",
            "final answer -> one line of the passage as proof",
        ],
        "worked_example": (
            "The demo passage says remote work cut commuting costs, yet teams report weaker "
            "spontaneous collaboration, and some companies now mandate three office days. "
            "'Remote work is always better' is rejected for its extreme 'always' and for "
            "'better', which the passage never claims. The option that reuses the passage's own "
            "words is sent to manual verification, with evidence located in sentences 1 and 2. "
            "'Companies mandate three office days because commuting is expensive' is rejected: "
            "every word appears, but the causal link is not stated. An option about model "
            "accuracy is rejected because it belongs to another passage. And the fair "
            "paraphrase 'some teams find collaboration harder when remote' is also rejected - "
            "the checker shares too few exact words - which is exactly the limit a human must "
            "close."
        ),
        "skeleton": """import re

STOP = {...}
EXTREME = {...}


def words(text):
    # TODO: lowercase words minus stop words
    ...


def assess(option, sentences):
    # TODO: ungrounded words = option words not in the passage
    # TODO: extreme words
    # TODO: which sentences share words with the option
    # TODO: verdict: reject extreme / reject not stated / verify by hand
    ...


PASSAGE = [...]
OPTIONS = [...]
for option in OPTIONS:
    # TODO: print the verdict, evidence and ungrounded words
    ...
""",
        "implementation": """import re

STOP = {
    "the", "a", "an", "is", "are", "was", "were", "to", "of", "in", "for", "and",
    "or", "it", "that", "this", "but", "may", "can", "be", "by", "on", "with", "yet",
}
EXTREME = {"always", "never", "all", "none", "only", "must", "every"}


def words(text):
    return set(re.findall(r"[a-z]+", text.lower())) - STOP


def assess(option, sentences):
    option_words = words(option)
    vocabulary = words(" ".join(sentences))
    ungrounded = sorted(option_words - vocabulary)
    extreme = sorted(option_words & EXTREME)
    overlaps = [
        (index + 1, sorted(option_words & words(sentence)))
        for index, sentence in enumerate(sentences)
        if option_words & words(sentence)
    ]
    if extreme:
        verdict = "reject: extreme"
    elif ungrounded:
        verdict = "reject: not stated"
    else:
        verdict = "verify by hand"
    return verdict, [number for number, _ in overlaps], ungrounded


PASSAGE = [
    "Remote work reduced commuting costs for many employees.",
    "Yet many teams report weaker spontaneous collaboration.",
    "Some companies now mandate three office days.",
]
OPTIONS = [
    "Remote work is always better for employees.",
    "Remote work reduced commuting costs yet teams report weaker collaboration.",
    "Companies mandate three office days because commuting is expensive.",
    "The model is accurate on average but unreliable for rare classes.",
    "Some teams find collaboration harder when remote.",
]

for option in OPTIONS:
    verdict, evidence, ungrounded = assess(option, PASSAGE)
    shown = ",".join(f"s{number}" for number in evidence) or "none"
    print(f"{verdict:<18} evidence={shown:<6} ungrounded={ungrounded} :: {option}")""",
        "line_notes": [
            "words() lowercases, extracts letters and drops stop words, so matching is about content, not grammar.",
            "ungrounded is the set of option words that appear nowhere in the passage - the first, cheapest check.",
            "EXTREME words are flagged separately because they are a known trap pattern, not because they are always wrong.",
            "overlaps lists every sentence that shares a word, not just the best one: a good option often needs two sentences.",
            "The verdict is deliberately cautious: 'verify by hand' means the checker found no objection, not that the option is correct.",
            "The last option shows the limit: it is a fair paraphrase but shares too few exact words, so the checker rejects it.",
        ],
        "expected_output": """reject: extreme    evidence=s1     ungrounded=['always', 'better'] :: Remote work is always better for employees.
verify by hand     evidence=s1,s2  ungrounded=[] :: Remote work reduced commuting costs yet teams report weaker collaboration.
reject: not stated evidence=s1,s3  ungrounded=['because', 'expensive'] :: Companies mandate three office days because commuting is expensive.
reject: not stated evidence=none   ungrounded=['accurate', 'average', 'classes', 'model', 'rare', 'unreliable'] :: The model is accurate on average but unreliable for rare classes.
reject: not stated evidence=s1,s2,s3 ungrounded=['find', 'harder', 'when'] :: Some teams find collaboration harder when remote.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate keeps choosing the option that 'sounds true' and losing marks. "
            "Diagnose by forcing a line number next to every choice: if you cannot point at "
            "one, it is not your answer yet. The usual causes, in order: the option is true "
            "in general but unstated (the model-accuracy option in the demo), an extreme "
            "qualifier slipped through ('always', 'never', 'only'), or the scope changed "
            "(the passage discusses remote work broadly, the option discusses one company's "
            "policy). Fix by re-reading the question type first - a main-idea question cannot "
            "be answered by a detail - then eliminating with the three checks, then verifying "
            "the survivor against its line. Do not fix by reading faster; the error is "
            "discipline, not speed."
        ),
        "followups": [
            {
                "q": "How do you find the main idea quickly?",
                "a": "Read the first and last sentences of the passage and note any contrast (but, yet, however) - authors usually put the claim there. State it in your own words as topic plus point, then choose the option closest to that, not the one with the most familiar words. A detail that is true but narrow is not the main idea.",
            },
            {
                "q": "What is the difference between an inference and an assumption?",
                "a": "An inference must follow from the passage - if the passage is true, the inference cannot be false. An assumption is something the argument needs but does not state, often used in critical-reasoning questions. For RC inference, apply the counterexample test: if you can imagine the passage being true and the option false, it is not an inference.",
            },
            {
                "q": "What do extreme words signal?",
                "a": "A strong claim that needs strong evidence. Words like always, never, all, only and must often make an option false even when the general idea is right, because the passage usually hedges (some, may, suggests). They are not automatically wrong - a passage can state an absolute - so check the line, but check it first.",
            },
            {
                "q": "Why is an option that is true in the world still wrong?",
                "a": "Because the question asks what the passage supports, not what is true. If the passage never states it, it is unsupported even if a search engine agrees. The test is 'where is that written?', not 'is that plausible?'.",
            },
            {
                "q": "How do you get faster without losing accuracy?",
                "a": "Practise the structure skim and the question-type classification until they are automatic, eliminate aggressively (extreme, unstated, wrong scope) instead of evaluating every option, and only close-read for the two survivors. Speed comes from skipping work you do not need, not from reading every line faster.",
            },
        ],
        "spoken_answer": (
            "I read the passage once for structure: topic, the author's claim, any contrast, the "
            "conclusion. Then I classify the question - main idea, detail, inference, tone or "
            "vocabulary - because each needs a different move. Detail and vocabulary send me "
            "back to the exact lines; main idea needs the whole passage, not the most "
            "interesting sentence; tone comes from adjectives and hedges; inference gets the "
            "counterexample test: could the passage be true and the option false? I eliminate "
            "extreme words, options that are true but not stated, and scope shifts, then I "
            "verify the survivor by pointing at its line. I treat a paraphrase as a reason to "
            "slow down, not a reason to accept - matching words is not the same as following "
            "meaning."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/verbal.py stores five verbal-rc questions (verbal-rc-1..5). What range of RC skills do they cover?",
                "a": "Main idea (the remote-work passage), a supported inference, tone ('accurate on average but unreliable'), a question about the classic trap option, and vocabulary in context ('introduces'). Five questions, five question types - the same structure this lesson describes.",
            },
            {
                "q": "verbal_submit in app/coach/routes.py grades by chosen_index == question.correct_index. Why does that matter more for RC than for a one-word question?",
                "a": "RC options are long, similar and easy to reword; comparing text would be fragile to whitespace or a small edit. Index equality is unambiguous, and it keeps 'not answered' explicit as None. The explanation shown afterwards is tied to the same question row.",
            },
            {
                "q": "validate() in app/coach/content/__init__.py rejects a question whose correct_index is not a valid option index. What would a bad index do to an RC quiz?",
                "a": "Either crash the results page or silently mark every answer wrong - and on a long passage question you would blame your reading, not the data. The validator turns a content typo into a startup problem instead of a user-facing one.",
            },
            {
                "q": "The checker in this lesson rejects a fair paraphrase of the passage. Should it be made smarter?",
                "a": "Not for this lesson's purpose. Its job is the mechanical first pass - locate evidence, flag ungrounded words and extremes - and it should say 'verify by hand' rather than pretend to understand. Making it appear smarter with stemming or synonyms would reduce false rejects but also hide the real limit: inference is a judgement. The honest design is the one that exposes what it cannot do.",
            },
        ],
        "exercise": (
            "Run the checker. Rewrite the last option so it is fully grounded, and explain why "
            "it is now accepted for verification. Then add an option with a scope shift - true "
            "of one company but stated as a general rule - and see whether the checker can "
            "catch it without a human."
        ),
        "common_errors": [
            "Answering from general knowledge instead of the passage",
            "Accepting a plausible inference that does not follow",
            "Ignoring extreme qualifiers",
            "Choosing a true detail for a main-idea question",
            "Changing the scope of the passage",
            "Not locating the line before choosing",
        ],
        "modifications": [
            "Add a simple stemming step (strip trailing 'ed', 's') and see which rejections disappear - and which new false matches appear.",
            "Add a check that a causal option contains 'because' only if the passage does, and explain the remaining gaps.",
            "Print the overlap words per sentence instead of just the sentence number, so the evidence is inspectable.",
        ],
        "challenge": (
            "Write five RC questions for the same passage - one per question type - each with "
            "one correct option, one true-but-unstated distractor and one extreme distractor. "
            "Then swap with someone and justify every option by line."
        ),
        "interview": [
            {"q": "What is the main idea of this passage?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Which inference is best supported?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What is the tone of the author?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Logical reasoning
    # ------------------------------------------------------------------
    "lr-seating": {
        "depth": "full",
        "intro": (
            "In one sentence: a seating puzzle is a constraint problem - slots plus relative "
            "clues - so you place the most constrained clue first, keep every surviving "
            "arrangement, and answer 'must be true' by intersecting them. This lesson makes "
            "that definition runnable and shows the difference between must and can."
        ),
        "what": (
            "Seating and ordering questions ask you to place people or objects into slots "
            "(a row, a circle, a queue, a ranking) subject to clues such as 'A is immediately "
            "left of B', 'C is between D and E', 'F is not at an end'. The answer is either a "
            "complete arrangement or a property that holds across all arrangements that "
            "satisfy every clue."
        ),
        "why": (
            "It is constraint satisfaction in miniature, and the same skill appears in scheduling, "
            "resource allocation and dependency ordering. The common failure is not arithmetic: "
            "it is committing to the first plausible arrangement instead of checking all clues, "
            "or confusing 'could be' with 'must be'. A systematic method - slots, clue types, "
            "filter, intersect - turns a puzzle from intuition into bookkeeping."
        ),
        "where": [
            "Placement and campus aptitude rounds",
            "Team seating questions in competitive exams",
            "Scheduling rooms, shifts or interviews under constraints",
            "Ordering tasks with dependencies",
            "Any 'who is where' puzzle with relative clues",
        ],
        "how": [
            "Fix the frame first: a row, a circle or a queue; facing north/south or centre/outward. Left and right are from the sitter's perspective.",
            "Draw the slots and list the clues by type: fixed position, adjacent, immediate, between, not, distance, attribute.",
            "Start with the most constrained clue: an extreme position, a fixed pair, or 'X is exactly between Y and Z'.",
            "Place it, then re-read every clue against the partial arrangement - clues you have not used yet are the next constraint.",
            "Keep all surviving arrangements; never discard one because it looks less natural.",
            "If more than one survives, answer 'must be true' by intersecting the arrangements and 'can be true' by checking the union.",
            "For a circle, fix one person's seat to remove rotations, then apply left/right with the facing arrows.",
            "Verify the final answer against every clue, not only the one it came from.",
        ],
        "tradeoffs": [
            "Drawing vs enumeration: a diagram is fast for five or six people and easier to explain; exhaustive filtering is exact and fine up to about nine (9! = 362,880) but not for fifteen.",
            "Must vs can: the operations are different - intersection for must, existence for can - and the wrong one produces a confident wrong answer.",
            "Linear vs circular: a circle removes endpoints but adds symmetry and facing direction, which is exactly where sign errors happen.",
            "All arrangements vs testing options: sometimes checking each option against the clues is faster than deriving the full arrangement.",
            "Speed vs verification: the time saved by skipping the last clue is lost when two arrangements survive and you guess.",
        ],
        "architecture": [
            "slots: positions 1..n (or a circle with one seat fixed)",
            "entities: people or objects to place",
            "clues: predicates over a complete arrangement",
            "candidate space: every permutation",
            "filter: apply clues one by one, most constrained first",
            "query: unique arrangement | must be true (intersection) | can be true (union)",
        ],
        "worked_example": (
            "Five people in a row give 120 arrangements. Measured against the full space, "
            "'A sits at the left end' alone allows 24 and 'D sits immediately right of C' "
            "also allows 24, so one of them is applied first; after both only 6 remain. "
            "'B sits next to A' cuts to 2, 'C is not at either end' cuts nothing (a clue can "
            "be information-free at this point), and 'E is not next to D' leaves exactly 1: "
            "A B E C D. Without the last clue two arrangements survive - A B C D E and "
            "A B E C D - and the intersection shows positions 1 and 2 are forced while the "
            "rest are not."
        ),
        "skeleton": """from itertools import permutations

PEOPLE = ("A", "B", "C", "D", "E")
CLUES = [
    ("A sits at the left end", lambda row: ...),
    # TODO: B next to A, C not at an end, D immediately right of C, E not next to D
]

space = list(permutations(PEOPLE))
# TODO: apply the clues, most constrained first, printing how many survive
# TODO: print the solution if one remains
# TODO: print what must be true at each position (the intersection)
""",
        "implementation": """from itertools import permutations

PEOPLE = ("A", "B", "C", "D", "E")
CLUES = [
    ("A sits at the left end", lambda row: row[0] == "A"),
    ("B sits next to A", lambda row: abs(row.index("B") - row.index("A")) == 1),
    ("C is not at either end", lambda row: row.index("C") not in (0, 4)),
    ("D sits immediately right of C", lambda row: row.index("D") == row.index("C") + 1),
    ("E is not next to D", lambda row: abs(row.index("E") - row.index("D")) != 1),
]

space = list(permutations(PEOPLE))
print("arrangements before clues:", len(space))
for text, clue in sorted(CLUES, key=lambda pair: sum(1 for row in space if pair[1](row))):
    space = [row for row in space if clue(row)]
    print(f"{text}: {len(space)} left")

print("solution:", " ".join(space[0]) if len(space) == 1 else space)
for position in range(len(PEOPLE)):
    names = {row[position] for row in space}
    if len(names) == 1:
        print(f"position {position + 1}: must be {names.pop()}")

partial = [
    row for row in permutations(PEOPLE)
    if row[0] == "A"
    and abs(row.index("B") - row.index("A")) == 1
    and row.index("C") not in (0, 4)
    and row.index("D") == row.index("C") + 1
]
forced = [position + 1 for position in range(len(PEOPLE)) if len({row[position] for row in partial}) == 1]
print("without the last clue:", len(partial), "arrangements", partial)
print("forced positions:", forced)""",
        "line_notes": [
            "permutations(PEOPLE) is the entire candidate space: 5! = 120 rows before any clue.",
            "Each clue is a predicate over a complete row, so filtering is a list comprehension - the same operation a human does with a diagram, but exact.",
            "Sorting clues by how many rows each allows alone is 'most constrained first' computed instead of guessed.",
            "After every clue the survivor count is printed: a clue that removes nothing is information-free at that point, which is useful to notice.",
            "The final intersection over positions is what 'must be true' means: a value at a position in every surviving row.",
            "The partial block keeps two arrangements to show the difference - positions 1 and 2 are forced, the rest are not.",
        ],
        "expected_output": """arrangements before clues: 120
A sits at the left end: 24 left
D sits immediately right of C: 6 left
B sits next to A: 2 left
C is not at either end: 2 left
E is not next to D: 1 left
solution: A B E C D
position 1: must be A
position 2: must be B
position 3: must be E
position 4: must be C
position 5: must be D
without the last clue: 2 arrangements [('A', 'B', 'C', 'D', 'E'), ('A', 'B', 'E', 'C', 'D')]
forced positions: [1, 2]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Two arrangements survive and the candidate answers 'C could be in position 3' "
            "when the question asks what must be true. Diagnose by writing every surviving "
            "arrangement and comparing position by position: a value is forced only if it "
            "appears in all of them. The second common failure is a reversed clue - "
            "'immediately to the right' read as 'somewhere to the right', or left/right taken "
            "from the reader's view when people face south. Restate each clue in words, "
            "re-derive the arrangements, and test the chosen option against every one, not "
            "only the arrangement you drew first."
        ),
        "followups": [
            {
                "q": "How do you start a seating puzzle?",
                "a": "Fix the frame and draw slots, then scan for the most constrained clue: an endpoint, a fixed pair, or a between-clue that pins three positions. Place it, re-read all clues, and repeat. Starting from a vague clue like 'A is somewhere left of B' leaves too many arrangements and wastes time.",
            },
            {
                "q": "What is the difference between 'must be true' and 'can be true'?",
                "a": "Must: true in every arrangement that satisfies the clues - the intersection. Can: true in at least one - existence in the union. They need different checks, and a question usually asks one of them explicitly. If two arrangements remain, a 'must' answer is a property they share, not a property of the first one you found.",
            },
            {
                "q": "How do you handle facing directions?",
                "a": "Left and right are from the sitter's perspective, so they flip when the facing flips: someone facing south has their left on the diagram's right. Draw an arrow for each person before applying any left/right clue, and never mix rows with different facings without labelling them.",
            },
            {
                "q": "How is circular seating different?",
                "a": "There are no endpoints, and rotations of the same arrangement are identical, so fix one person's seat first (say A at the top) and arrange the rest. Mirror images are usually different arrangements, and with facing centre/outward the left/right rule flips, so draw the facing arrows before placing anyone.",
            },
            {
                "q": "When is brute force acceptable?",
                "a": "For small N in an interview or a script: 5! is 120, 8! is 40,320, 9! is 362,880 - all trivial for a computer. For 15 people it is not, and you need constraint propagation or a solver. In a human exam, brute force means 'enumerate the few surviving arrangements', not all n!.",
            },
        ],
        "spoken_answer": (
            "I treat seating as constraint satisfaction: slots, entities and clues that are "
            "predicates over a full arrangement. First I fix the frame - row, circle or queue, "
            "and the facing direction, because left and right are from the sitter's view. "
            "Then I start with the most constrained clue, an endpoint or an immediate pair or "
            "a between-clue, and after each placement I re-read every clue. I keep all "
            "surviving arrangements instead of committing to the first plausible one. If more "
            "than one survives, 'must be true' is the intersection across them and 'can be "
            "true' is existence in any one. In the demo, enumeration shows exactly that: five "
            "clues reduce 120 arrangements to one, and without the last clue two remain with "
            "only the first two positions forced."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/logical_reasoning.py stores five lr-seat questions (lr-seat-1..5). What range of arrangement types do they cover?",
                "a": "A linear row with relative positions (lr-seat-1), two ordering questions about height and weight (lr-seat-2 and lr-seat-5), a circular table facing the centre (lr-seat-3), and a queue position from both ends (lr-seat-4). Linear, ranking, circular and queue - the same slots-and-clues model with different frames.",
            },
            {
                "q": "lr-seat-4 says A is 7th from the front and B 12th from the back in a queue of 20. Why is B at position 9, not 12?",
                "a": "Because '12th from the back' means 20 - 12 + 1 = 9 from the front: the +1 avoids double-counting the person. Then A at 7 and B at 9 leave exactly one person (position 8) between them. This is the classic off-by-one trap, and writing positions on a number line fixes it.",
            },
            {
                "q": "The lr-seating topic lists 'left and right are interchangeable' as a misconception. Why is that a misconception rather than a simplification?",
                "a": "Because a clue like 'P is immediately left of Q' changes meaning when the facing changes - it is the difference between one arrangement and its mirror. Treating them as interchangeable silently adds arrangements that violate the clues. In a row facing north, left is the diagram's left; facing south it is the diagram's right.",
            },
            {
                "q": "reasoning_submit in app/coach/routes.py grades by chosen_index == question.correct_index, like aptitude. Why share the pattern for long seating options?",
                "a": "The options can be long strings ('Q', 'T', or a full arrangement), and index equality is unambiguous where text matching is fragile. It also makes 'not answered' explicit as None and keeps the stored explanation attached to the exact question that was graded.",
            },
        ],
        "exercise": (
            "Run the code. Remove 'C is not at either end' and see how many arrangements "
            "survive - the clue looked useful but removed nothing. Then change the last clue "
            "to 'E is at the right end' and find the new solution by hand before running."
        ),
        "common_errors": [
            "Committing to the first arrangement that satisfies one clue",
            "Confusing 'must be true' with 'can be true'",
            "Reading left and right from the wrong facing direction",
            "Treating 'next to' as 'immediately next to' or vice versa",
            "Ignoring a clue that was already satisfied by the partial arrangement",
            "Forgetting that rotations of a circle are the same arrangement",
        ],
        "modifications": [
            "Add a clue 'A is somewhere to the left of E' and implement it as a position comparison, then note it removes fewer arrangements than 'A is immediately left of E'.",
            "Add a 'position' query that prints whether a given statement is must, can or cannot be true for every pair of people.",
            "Model a circular arrangement by fixing A at position 0 and generating permutations of the rest, then compare the count with the linear case.",
        ],
        "challenge": (
            "Take one real seating question with five clues, write the clues as predicates, "
            "and answer three queries - who must be at position 3, can B be at an end, and "
            "is the arrangement unique - proving each answer from the surviving set."
        ),
        "interview": [
            {"q": "Five people sit in a row under these clues - who is second from the left?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Around a circular table facing the centre, who is opposite S?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How many people are between A and B in the queue?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
}
