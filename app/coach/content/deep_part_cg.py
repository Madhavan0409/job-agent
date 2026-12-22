"""Deep-topic blueprints, batch CG: bundlers, SwiftUI state, failure stories,
ratios, para jumbles and coding-decoding.

Six full-depth entries, one from each of six tracks. Each follows the
hand-written format in ``deep_topics``: the mechanism, real trade-offs, a
runnable example with its exact output, a debugging case, five answered
follow-ups, a spoken answer and a project drill grounded in this repository.

The implementations are self-contained, standard-library Python. They are
demonstrations of the idea, not production engines: the bundler model does not
parse imports, the SwiftUI model has no diffing or identity rules, and the
para-jumble scorer is a handful of discourse heuristics rather than a parser.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # Frontend
    # ------------------------------------------------------------------
    "fe-bundlers": {
        "depth": "full",
        "intro": (
            "In one sentence: a bundler walks the import graph from your entry points, drops "
            "what nothing reaches, splits what can load later, and names every output file by "
            "its content so the browser knows exactly what changed. This lesson runs that "
            "pipeline on a tiny module graph - tree shaking, route splitting and content "
            "hashing - with the exact output and the cache bug each step prevents."
        ),
        "what": (
            "A bundler is the build step that turns many source modules into a small number of "
            "browser-ready assets. It resolves imports into a module graph, transforms syntax "
            "the browser does not run (TypeScript, JSX, CSS), removes modules nothing reaches "
            "(tree shaking), groups modules into chunks (code splitting), and fingerprints each "
            "chunk so it can be cached for a long time."
        ),
        "why": (
            "Every byte of JavaScript must be downloaded, parsed and executed before the page "
            "is interactive, so the initial bundle directly delays first paint and input "
            "responsiveness. Without bundling you either ship hundreds of requests or no "
            "transforms; without tree shaking and splitting you ship code no route uses; and "
            "without content hashes every deploy busts every cache, or worse, users keep stale "
            "files. The bundler is where size, caching and compatibility are decided."
        ),
        "where": [
            "Single-page apps with route-level code splitting",
            "Dashboards that lazy-load heavy chart or editor libraries",
            "Design systems published as ESM packages",
            "Server-rendered pages with a hydrated client bundle",
            "Progressive web apps with a service-worker shell",
            "Any project using TypeScript, JSX, CSS modules or image imports",
        ],
        "how": [
            "Entry points are the roots; every import or require is an edge in the module graph.",
            "Resolve each specifier to a file, then transform it (TS/JSX/CSS) into JavaScript.",
            "Reachability from the entries decides what can be dropped - but only for static ESM with analyzable side effects.",
            "Group modules into chunks: an initial chunk for first paint, lazy chunks per route or heavy feature, shared chunks for common dependencies.",
            "Hash each chunk's content and put the hash in the file name; write a manifest from logical name to hashed URL.",
            "Serve hashed assets as immutable and the HTML with a short lifetime or revalidation, so a deploy swaps the HTML and leaves old assets cached.",
            "In development, keep the graph in memory and replace changed modules with hot module replacement instead of a full reload.",
            "Measure: a stats file or bundle analyzer, a size budget per chunk, and a real performance trace before and after.",
        ],
        "tradeoffs": [
            "Fewer requests vs smaller initial payload: one big bundle is simple but delays first paint; many small chunks add round trips.",
            "Route splitting helps first load, but a dependency shared by several routes can be duplicated into each lazy chunk unless it is extracted.",
            "Tree shaking depends on static analyzability: CommonJS and modules with side effects resist it, and marking a package side-effect-free is powerful but wrong if it is not.",
            "Content hashes maximise caching, but any change invalidates the whole chunk - finer splitting reduces churn and increases requests.",
            "A bundler adds a build step and configuration complexity; native ESM with no build is simpler but loses transforms and fine-grained optimisation.",
            "Minification and mangling shrink bytes but hurt debuggability; source maps are the compromise, and they should not be public by default.",
            "Aggressive compression and image optimisation help more than many micro-splits, but they are easy to measure and easy to ignore.",
        ],
        "architecture": [
            "source graph: entry -> imports -> modules, each with an id, source text and dependencies",
            "transform: TypeScript/JSX/CSS -> JavaScript the browser can run",
            "optimise: tree shake (keep reachable only), minify, deduplicate",
            "chunk graph: initial chunk + lazy route chunks + shared chunks",
            "emit: chunk content -> content hash -> file name",
            "manifest: logical id -> hashed URL, consumed by the HTML template",
            "runtime: a tiny module registry loads the initial chunk and fetches lazy chunks on demand",
            "cache policy: immutable hashed assets, revalidated HTML",
        ],
        "worked_example": (
            "The demo graph has 11 modules. Nothing imports unused-widget or heavy-lib, so "
            "reachability keeps 9 and shakes 2. Route splitting puts entry, app, router, styles "
            "and the shared utils in the initial chunk (5 modules), home with chart and "
            "heavy-chart-lib in a lazy chunk (3), and settings in another (1). Each chunk is "
            "hashed from its own sources. Editing utils changes only the initial hash: the home "
            "chunk did not change, so its cached file stays valid - which is the whole point of "
            "hashing content instead of a global build number."
        ),
        "skeleton": '''SOURCES = {"entry": "import app; import styles", "utils": "export const fmt = (x) => x"}
GRAPH = {"entry": ["app", "styles"], "app": ["router", "utils"], "styles": [], "utils": []}
ROUTES = {"home": ["home", "chart"], "settings": ["settings"]}


def reachable(entry, graph):
    # TODO: walk the graph and return every module reachable from entry
    ...


def split(entry, graph, routes):
    # TODO: kept - lazy = initial; one sorted chunk per route
    ...


def digest(names, sources):
    # TODO: hash the sorted sources of one chunk
    ...


# TODO: print kept/shaken, the chunks, their hashes, and what changes after editing utils
''',
        "implementation": '''import hashlib

SOURCES = {
    "entry": "import app; import styles",
    "app": "import router; import utils",
    "router": "import home; import settings",
    "home": "import utils; import chart",
    "settings": "import utils",
    "chart": "import heavy-chart-lib",
    "heavy-chart-lib": "export function draw() {}",
    "utils": "export const fmt = (x) => x",
    "styles": "body { margin: 0 }",
    "unused-widget": "import heavy-lib",
    "heavy-lib": "export const huge = 1",
}
GRAPH = {
    "entry": ["app", "styles"],
    "app": ["router", "utils"],
    "router": ["home", "settings"],
    "home": ["utils", "chart"],
    "settings": ["utils"],
    "chart": ["heavy-chart-lib"],
    "heavy-chart-lib": [],
    "utils": [],
    "styles": [],
    "unused-widget": ["heavy-lib"],
    "heavy-lib": [],
}
ROUTES = {
    "home": ["home", "chart", "heavy-chart-lib"],
    "settings": ["settings"],
}


def reachable(entry, graph):
    seen, stack = set(), [entry]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(graph.get(node, []))
    return seen


def split(entry, graph, routes):
    kept = reachable(entry, graph)
    lazy = set().union(*routes.values()) & kept
    return kept - lazy, {name: sorted(set(deps) & lazy) for name, deps in routes.items()}


def digest(names, sources):
    payload = "\\n".join(sources[name] for name in sorted(names)).encode()
    return hashlib.sha256(payload).hexdigest()[:8]


kept = reachable("entry", GRAPH)
print("kept:", len(kept), "tree-shaken:", sorted(set(GRAPH) - kept))
initial, chunks = split("entry", GRAPH, ROUTES)
print("initial:", sorted(initial))
for name in ("home", "settings"):
    print(f"lazy {name}:", chunks[name])
groups = {"initial": initial, **{name: set(deps) for name, deps in chunks.items()}}
hashes = {name: digest(names, SOURCES) for name, names in groups.items()}
for name, value in hashes.items():
    print(f"hash {name}: {value}")
SOURCES["utils"] += " // changed"
new_hashes = {name: digest(names, SOURCES) for name, names in groups.items()}
print("after editing utils, changed:", sorted(n for n in hashes if hashes[n] != new_hashes[n]))''',
        "line_notes": [
            "reachable is the whole of tree shaking: a module survives only if an entry can reach it through imports.",
            "The visited set also makes cycles safe - without it a circular import would loop forever.",
            "split subtracts the lazy modules from the kept set, so the initial chunk is exactly what first paint needs.",
            "A lazy chunk keeps only dependencies that are both in the route list and still reachable; a route can list an already-shaken module harmlessly.",
            "digest hashes the sorted sources, not the module names: renaming a file without changing its content should not bust the cache.",
            "The last block edits utils and recomputes every hash; only the chunk containing utils changes, which is the caching guarantee.",
        ],
        "expected_output": '''kept: 9 tree-shaken: ['heavy-lib', 'unused-widget']
initial: ['app', 'entry', 'router', 'styles', 'utils']
lazy home: ['chart', 'heavy-chart-lib', 'home']
lazy settings: ['settings']
hash initial: 6ab6772f
hash home: 52d69353
hash settings: d3ab7e6f
after editing utils, changed: ['initial']''',
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that a fix is not live after a deploy. Diagnose in order, before "
            "rebuilding anything: (1) view source or the Network tab and read the script URL the "
            "HTML actually requests - if it is the old hash, the HTML was cached, so check its "
            "Cache-Control (the document should revalidate, not be immutable); (2) if the URL is "
            "the new hash but the browser still runs old code, check the service worker cache - "
            "in this repo app/api/static/sw.js caches only same-origin /static/ GETs and never "
            "HTML or API responses, so a stale shell means the cache name was not bumped; (3) if "
            "the new chunk 404s, the old HTML references a file the deploy deleted. Never 'fix' "
            "this by telling users to hard-refresh; fix the cache policy. A second common case: "
            "the bundle grew after a barrel import - tree shaking stopped because the barrel "
            "re-exports modules with side effects."
        ),
        "followups": [
            {
                "q": "Why hash file names instead of adding a query string?",
                "a": "A content hash in the filename is unambiguous: some proxies and older caches ignore query strings, while a new path is a new resource. It also makes rollbacks free - the old hashed file still exists - and lets you serve the asset with immutable.",
            },
            {
                "q": "Why can code splitting make an app slower?",
                "a": "Every lazy chunk is another request, another parse and another round trip; splitting a tiny module adds latency without saving meaningful initial bytes. Split at meaningful boundaries - routes, heavy optional features - and prefetch what the user is likely to open next.",
            },
            {
                "q": "Why does tree shaking fail?",
                "a": "It needs statically analyzable ESM. CommonJS require, dynamic property access, top-level side effects, or a package without sideEffects metadata keep modules alive. A barrel file that re-exports everything is the classic culprit: importing one icon pulls the whole set.",
            },
            {
                "q": "What is the difference between a vendor chunk and a shared chunk?",
                "a": "A vendor chunk groups third-party code that changes rarely, so its hash survives your edits; a shared chunk groups your own modules imported by several lazy chunks, avoiding duplication. Both trade one extra request for better caching or deduplication.",
            },
            {
                "q": "How do you prove a bundling change helped?",
                "a": "Measure before and after with a stats file or analyzer: per-chunk gzip/Brotli size, and a real trace for LCP and INP. A smaller total that moves a dependency into the critical path can still be slower, so judge the critical path, not the total.",
            },
        ],
        "spoken_answer": (
            "A bundler turns a module graph into browser assets. It resolves imports from entry "
            "points, transforms TypeScript or JSX, drops unreachable modules - tree shaking - "
            "and groups what remains into chunks: an initial chunk for first paint and lazy "
            "chunks for routes or heavy features. Each chunk is named by a hash of its content, "
            "so hashed assets can be cached forever while the HTML stays short-lived; a deploy "
            "swaps the HTML and only changed chunks get new URLs. The trade-offs are request "
            "count versus initial size, and tree shaking versus side effects. I would measure "
            "with an analyzer and a performance trace, and I have debugged the classic stale "
            "deploy where the HTML or service worker served old hashes."
        ),
        "project_drill": [
            {
                "q": "app/api/templates/base.html loads /static/style.css and /static/app.js with plain tags, with no bundler. Why is that acceptable here?",
                "a": "The dashboard is server-rendered HTML with a small dependency-free helper script; there is no framework runtime to transform. A bundler would add a build step without shrinking much. The trade-off is that scaling to many modules or TypeScript would eventually justify one.",
            },
            {
                "q": "app/api/static/sw.js caches only same-origin /static/ GETs and never HTML or API responses. How does that relate to content hashing?",
                "a": "It is the same split: immutable shell assets may be cached, personal documents and decisions may not. Because the assets are static, a versioned cache name is enough; with hashed file names they could even be cached indefinitely. The service worker is deliberately not a general cache.",
            },
            {
                "q": "app/api/static/app.js registers the service worker inside a window load listener. Why defer registration?",
                "a": "It keeps first render and load metrics free of installation work - the app is usable before the shell cache exists. Registration is progressive enhancement, and the catch keeps a service-worker failure from breaking the page.",
            },
            {
                "q": "app/coach/templates/aptitude_quiz.html links /coach-static/coach.css per page while the API dashboard uses /static/style.css. What does that show about chunk boundaries?",
                "a": "Two apps with separate static trees: coach pages load only the coach CSS, not the job dashboard's. That is manual code splitting by app boundary - the same idea as a route chunk, decided by what a page actually needs.",
            },
            {
                "q": "app/coach/content/mentor_code_ui.py models the fe-bundlers graph in Python instead of running a real bundler. Why is that useful?",
                "a": "It isolates the concepts - reachability, chunking, hashing - from tool-specific config. The demo is not a bundler: it does not parse imports or minify. It shows the invariants you should be able to explain before touching esbuild or Vite.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a module imported only by settings and predict "
            "which hashes change before running. Finally, move utils out of the initial chunk "
            "into a shared chunk and explain what the browser must fetch before home can render."
        ),
        "common_errors": [
            "Assuming a bundler only concatenates files",
            "Expecting tree shaking to work on CommonJS or on modules with side effects",
            "Splitting so finely that the network waterfall dominates",
            "Caching HTML as if it were immutable",
            "Forgetting that a shared dependency can be duplicated across lazy chunks",
            "Judging a change by total bundle size instead of the critical path",
        ],
        "modifications": [
            "Add a cycle to the graph and remove the visited set from reachable() in a copy - watch it loop, then restore it.",
            "Mark one module as having a side effect and keep it even when unreachable; compare the hashes.",
            "Extract a shared chunk for utils and show that home and settings import it instead of duplicating it.",
            "Change one character in styles and list which chunks' hashes change.",
        ],
        "challenge": (
            "Extend the model to load a lazy chunk at runtime, tracking which URLs the browser "
            "has already cached, and produce a request waterfall for first paint versus "
            "navigating to settings."
        ),
        "interview": [
            {"q": "How does a bundler use the module graph?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why did tree shaking stop working?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do hashed filenames change your caching strategy?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Mobile
    # ------------------------------------------------------------------
    "mob-ios-swiftui": {
        "depth": "full",
        "intro": (
            "In one sentence: SwiftUI is declarative - you describe the view tree as a function "
            "of state, and the framework decides what to recompute - so the real skill is state "
            "ownership (@State, @Binding, @Observable) and identity, not drawing. This lesson "
            "models ownership in runnable Python, then shows where it fails."
        ),
        "what": (
            "SwiftUI is Apple's declarative UI framework. Views are structs - values - with a "
            "body that returns a description of the interface. Property wrappers express "
            "ownership: @State owns local value state, @Binding shares state owned by an "
            "ancestor, and @Observable or ObservableObject marks a reference-type model whose "
            "changes invalidate the views that read it."
        ),
        "why": (
            "Because a view is a value that can be recomputed at any moment, the hard part is not "
            "layout: it is deciding where each piece of state lives. State in the wrong place "
            "resets when identity changes, duplicates when two views each own a copy, or goes "
            "stale when a model is recreated. Impure bodies make it worse: they run many times "
            "and cause loops. Ownership and purity are what separate a UI that behaves from one "
            "that flickers or loses input."
        ),
        "where": [
            "iOS, macOS, watchOS and tvOS apps",
            "Forms and settings screens",
            "Navigation stacks, sheets and alerts",
            "A shared session or user model",
            "Widgets and app previews",
        ],
        "how": [
            "A view is a struct with a body; the body reads state and returns child views.",
            "@State creates storage owned by the view and preserved across body recomputation, tied to the view's identity.",
            "@Binding is a two-way reference to state owned by an ancestor - it has no storage of its own.",
            "@Observable (Observation) or ObservableObject marks a reference-type model; views that read observed properties update when they change.",
            "Body stays pure: compute the description from state; side effects go in button actions, tasks or onChange.",
            "Identity - structural position, an explicit .id, ForEach ids - decides whether state is preserved or reset.",
            "Keep state as local as possible and hoist it only when siblings really share it.",
        ],
        "tradeoffs": [
            "Local @State is simple and isolated but cannot be shared; a shared model is convenient but becomes a global dependency if overused.",
            "Value types are cheap to copy and compare, but a copy does not track later changes; reference models share mutations but need observation.",
            "Fine-grained @Observable reduces gratuitous renders, but tracking is per-property and a computed value can hide which properties were read.",
            "Small subviews keep each body cheap, but too many tiny types add noise and indirection.",
            "Injecting models improves previews and tests, but over-injection makes every view's dependencies explicit and verbose.",
            "@StateObject owns and creates a model once per identity; @ObservedObject only receives one. Choosing wrong recreates or releases the model.",
        ],
        "architecture": [
            "App -> Scene -> root View",
            "View (struct) -> body -> child Views",
            "@State storage keyed by view identity",
            "@Binding -> reference to an ancestor's storage",
            "@Observable model -> long-lived reference shared through init or Environment",
            "state change -> framework invalidates dependent bodies -> diff -> render",
        ],
        "worked_example": (
            "In the demo the parent owns is_on = State(False) and passes Binding(is_on) to the "
            "child. Both bodies print False, then True after a write through the binding - the "
            "child never owned storage. Badge reads model.count, a reference type, so it sees "
            "the new value from any view holding the same model. Render counters show Parent, "
            "Child and Badge each recomputed twice. The snapshot line is a value copy: it stays "
            "True after the live state becomes False. The model calls bodies explicitly; real "
            "SwiftUI decides invalidation from observed dependencies."
        ),
        "skeleton": '''class State:
    # TODO: storage owned by a view
    ...


class Binding:
    # TODO: forward reads and writes to the owner's State
    ...


class Observable:
    # TODO: a reference-type model shared by many views
    ...


def child(binding, renders):
    ...


def parent(state, renders):
    ...


# TODO: print bodies before and after writes, count renders, show a value copy
''',
        "implementation": '''class State:
    # @State: the view owns the storage; body reads and writes it.

    def __init__(self, value):
        self._value = value
        self.reads = 0

    @property
    def value(self):
        self.reads += 1
        return self._value

    def set(self, new):
        self._value = new


class Binding:
    # @Binding: no storage of its own - it reads and writes the owner's State.

    def __init__(self, state):
        self._state = state

    @property
    def value(self):
        return self._state.value

    def set(self, new):
        self._state.set(new)


class Observable:
    # @Observable: a reference type shared by every view that reads it.

    def __init__(self, **values):
        self._values = values
        self.notifications = 0

    def __getattr__(self, name):
        return self._values[name]

    def set(self, name, value):
        self._values[name] = value
        self.notifications += 1


renders = {"Parent": 0, "Child": 0, "Badge": 0}


def child(binding, renders):
    renders["Child"] += 1
    return f"Toggle(isOn: {binding.value})"


def parent(state, renders):
    renders["Parent"] += 1
    return f"VStack {{ {child(Binding(state), renders)} }}"


def badge(model, renders):
    renders["Badge"] += 1
    return f"Badge(count: {model.count})"


is_on = State(False)
model = Observable(count=0)

print(parent(is_on, renders))
print(badge(model, renders))
is_on.set(True)
model.set("count", 1)
print(parent(is_on, renders))
print(badge(model, renders))

snapshot = is_on.value
is_on.set(False)
print("snapshot:", snapshot, "live:", is_on.value)
print("renders:", renders)
print("state reads:", is_on.reads)''',
        "line_notes": [
            "@State owns storage; the value survives because storage is tied to the view's identity, not to the struct instance.",
            "@Binding has no storage - every read and write goes to the ancestor's State, which is why the child sees the parent's value.",
            "@Observable is a reference type: all views share one object, so a write is visible everywhere.",
            "The render counters make recomputation visible; real SwiftUI decides which bodies to recompute from observed dependencies.",
            "The snapshot is a value copy - it stays True when the live state becomes False.",
            "This models ownership only: no diffing, no identity rule, no property wrappers, no Swift runtime.",
        ],
        "expected_output": '''VStack { Toggle(isOn: False) }
Badge(count: 0)
VStack { Toggle(isOn: True) }
Badge(count: 1)
snapshot: True live: False
renders: {'Parent': 2, 'Child': 2, 'Badge': 2}
state reads: 4''',
        "run_command": "python lesson.py",
        "debugging_case": (
            "A toggle inside a sheet resets every time the sheet reopens, or a list row loses "
            "its text when it scrolls away. Check identity first: state is preserved per "
            "identity, so an if/else that puts the view in a different branch, a changing .id, "
            "or ForEach without stable ids creates a new identity and resets @State. Second, "
            "check ownership: a @StateObject created inside a parent body is recreated on every "
            "render, and an @ObservedObject passed around can be released when nobody owns it. "
            "Third, check purity: calling set(state) during body causes an update loop. Diagnose "
            "by printing identity or the model's lifetime count, or by using the Xcode view "
            "hierarchy; fix by hoisting state to a stable ancestor or giving stable ids - never "
            "by adding .id(UUID())."
        ),
        "followups": [
            {
                "q": "What is the difference between @State and @Binding?",
                "a": "@State owns storage local to the view that declares it; @Binding is a read-write reference to storage owned elsewhere. Use @State where the state is born, and @Binding where it is passed to a child that should edit it.",
            },
            {
                "q": "Why are SwiftUI views structs?",
                "a": "Value semantics make the view tree cheap to describe, copy and compare; the framework recomputes bodies without mutating a live object. The mutable runtime lives in the framework, not in your view.",
            },
            {
                "q": "When do you use @StateObject versus @ObservedObject?",
                "a": "@StateObject owns and creates the model once per view identity; @ObservedObject receives one from outside and does not keep it alive. Choosing wrong either recreates the model on every parent render or lets it be released.",
            },
            {
                "q": "What is identity and why does it matter?",
                "a": "SwiftUI uses identity to decide whether state and animations persist across updates. Stable ids preserve state; changing ids reset it. ForEach ids and structural position are the usual sources of accidental identity changes.",
            },
            {
                "q": "Why must body be pure?",
                "a": "Body can run many times, in any order, and results can be discarded. Side effects in body cause duplicated work, update loops and flaky behaviour; put them in actions, tasks or onChange instead.",
            },
        ],
        "spoken_answer": (
            "SwiftUI is declarative: a view is a struct whose body describes the UI from state. "
            "The ownership wrappers are the core - @State owns local storage, @Binding shares an "
            "ancestor's storage without owning it, and @Observable or ObservableObject is a "
            "reference model that many views can read. Because views are values, identity "
            "decides whether state survives an update, and body must stay pure because it can "
            "run many times. The bugs I watch for are state in the wrong place, a @StateObject "
            "created inside a body, and side effects in body. I would debug with identity and "
            "lifetime evidence, not by adding .id(UUID()) to force a refresh."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py models @State and @Binding in Python. Why a Python model in this repo?",
                "a": "The repo is a Python coach with no Swift toolchain, so the demo models ownership semantics instead of pretending to run SwiftUI. It is explicitly not SwiftUI: no diffing, no identity, no property wrappers.",
            },
            {
                "q": "app/coach/content/extended.py stores key_points, misconceptions and expectations for mob-ios-swiftui as separate lists. Why structured fields instead of a paragraph?",
                "a": "Each key point is a checkable claim and each misconception is a distinct failure mode; generated question variants and the mentor blueprint reuse them without re-parsing prose. A paragraph would be readable but hard to test consistently.",
            },
            {
                "q": "tests/test_mentor.py asserts that every topic's blueprint has non-empty followups, spoken answer and project drill. How does that protect an iOS topic with no compiler in CI?",
                "a": "There is no Swift compiler to catch gaps in the lesson, so the test guarantees the content sections exist. A missing drill or answer becomes a CI failure instead of a blank page in front of a learner.",
            },
            {
                "q": "The repository has no .swift files - the iOS teaching surface is the Python model. What does that imply for claims you can make about SwiftUI?",
                "a": "You can teach the semantics - ownership, purity, identity - but you cannot claim to have run SwiftUI. The honest framing is that the model is a teaching artifact, and the real framework behaviour must be checked on Apple's documentation or a device.",
            },
        ],
        "exercise": (
            "Run the code. Add a second child that reads the same binding and predict the render "
            "counts before running. Then replace Binding with a plain value copy at construction "
            "and explain why the child stops seeing updates."
        ),
        "common_errors": [
            "Treating @Binding as storage instead of a reference",
            "Creating a @StateObject inside a body",
            "Using .id(UUID()) to 'fix' state loss",
            "Mutating state from body",
            "Assuming a recreated view struct means recreated @State",
            "Putting one global model everywhere instead of local state where it belongs",
        ],
        "modifications": [
            "Add a second child view reading the same binding and show both re-render after one write.",
            "Replace Binding with a value copy and show the child no longer sees updates.",
            "Add an Environment-like registry that shares the Observable without passing it through every view.",
            "Change the Observable to notify only when a value actually differs and discuss whether that matches SwiftUI.",
        ],
        "challenge": (
            "Build a three-level view tree - parent owns state, middle passes a binding, leaf "
            "edits it - and prove with render counts that no level stores a duplicate. Then add "
            "a second independent model and show which views re-render when only one changes."
        ),
        "interview": [
            {"q": "What is the difference between @State and @Binding?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why are SwiftUI views structs?", "company": "Accenture", "evidence": "COMMON PATTERN"},
            {"q": "How does SwiftUI decide when to re-render?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Behavioural
    # ------------------------------------------------------------------
    "hr-failure": {
        "depth": "full",
        "intro": (
            "In one sentence: describe a failure means pick a real mistake, own your part "
            "without excuses, show the recovery, and name one concrete change that outlasted "
            "it - the interviewer is scoring accountability and learning, not the size of the "
            "disaster. This lesson turns that into a rubric you can run on your own answer."
        ),
        "what": (
            "A behavioural question about a failure you caused or contributed to. The expected "
            "shape is situation, your responsibility, the actions you took to recover, the "
            "result, and the specific lesson you now apply. It is not an invitation to confess "
            "everything, and it is not a chance to humble-brag."
        ),
        "why": (
            "Anyone can claim to learn from mistakes; the evidence is a change in behaviour "
            "afterwards. A candidate who blames the team or offers a fake weakness signals low "
            "self-awareness, which predicts the same mistake again. The question also tests "
            "judgement about what is safe and useful to share, and whether you can tell a short "
            "story with a clear result."
        ),
        "where": [
            "HR and manager screens",
            "Internship and campus interviews",
            "Promotion or performance conversations",
            "Post-incident reviews written as a narrative",
            "Behavioural rounds built around STAR",
        ],
        "how": [
            "Choose a real failure with real consequences, recent enough to remember and recoverable enough to tell.",
            "Keep the situation to two or three sentences and name the stakes.",
            "Own your part precisely - a decision, an omission, an assumption - with no blame.",
            "Describe the recovery: stop the damage, tell the people affected, fix it.",
            "Name one concrete change afterwards and the evidence it stuck.",
            "Close in one sentence; end on the lesson, not on more excuses.",
            "Practise aloud and keep it to 60-90 seconds.",
        ],
        "tradeoffs": [
            "Honesty vs impression: a trivial failure looks safe but teaches nothing, while a catastrophic one can dominate the room - choose something real and recoverable.",
            "Detail vs brevity: enough context to understand the stakes, not a full postmortem.",
            "Team context vs personal ownership: explain the situation fairly, then keep the focus on your decisions.",
            "Cultural norms: some interviews expect a polished STAR answer, others a conversation; both need the same facts.",
            "Learning vs defensiveness: 'I learned to communicate better' is weak; 'I now require a failing test' is checkable.",
        ],
        "architecture": [
            "situation: what was at stake (2-3 sentences)",
            "task: your responsibility in it",
            "action: what you decided and did, including the recovery",
            "result: the concrete outcome",
            "lesson: what changed in your process, with evidence",
            "delivery: 60-90 seconds, own part first, no blame",
        ],
        "worked_example": (
            "The weak answer says the deadline slipped because the team did not provide data and "
            "promises to be more careful: zero ownership cues, one blame cue, no recovery and no "
            "concrete change. The strong answer says I shipped a scoring change without a "
            "regression test, the approval queue was wrong for two days, I stopped, reverted, "
            "added a reproducing test and a postmortem, and now require a failing test before a "
            "scoring change. The scorer finds ownership, no blame, three recovery actions and a "
            "checkable lesson - so one is 'not yet' and the other is 'interview-ready'."
        ),
        "skeleton": '''OWNERSHIP = (...)
BLAME = (...)
RECOVERY = (...)
LESSON = (...)


def review(answer):
    # TODO: find cues, return own, blame, recovery, lesson and a verdict
    ...


weak = "..."
strong = "..."

for label, answer in (("weak", weak), ("strong", strong)):
    # TODO: print the verdict
    ...
''',
        "implementation": '''OWNERSHIP = ("i missed", "i shipped", "i assumed", "i forgot", "i broke", "i was wrong", "my mistake", "i decided")
BLAME = ("the team didn", "my manager", "nobody", "they didn", "it wasn't my")
RECOVERY = ("stopped", "reverted", "fixed", "added", "rewrote", "apologised", "told", "re-ran")
LESSON = ("since then", "now i", "i changed", "i require", "i check")


def review(answer):
    text = answer.lower()
    own = [cue for cue in OWNERSHIP if cue in text]
    blame = [cue for cue in BLAME if cue in text]
    recovery = [cue for cue in RECOVERY if cue in text]
    lesson = [cue for cue in LESSON if cue in text]
    verdict = "interview-ready" if own and not blame and recovery and lesson else "not yet"
    return own, blame, recovery, lesson, verdict


weak = (
    "The deadline slipped because the team didn't give me the data. It was unfortunate. "
    "I will try to be more careful."
)
strong = (
    "I shipped a scoring change without a regression test, and the approval queue showed "
    "wrong matches for two days. I stopped the rollout, reverted to the old version, added "
    "a test that reproduced the bug and wrote a short postmortem. Since then I require one "
    "failing test before any scoring change."
)
for label, answer in (("weak", weak), ("strong", strong)):
    own, blame, recovery, lesson, verdict = review(answer)
    print(f"{label}: own={len(own)} blame={blame} recovery={len(recovery)} lesson={bool(lesson)} -> {verdict}")''',
        "line_notes": [
            "The cue lists are a small deterministic rubric, not a semantic judgement of the answer.",
            "Ownership cues are first-person past actions ('I shipped', 'I assumed') rather than the bare word 'I'.",
            "Blame cues are reported separately because blaming other people is the main red flag.",
            "Recovery counts concrete repair actions, not feelings about the mistake.",
            "Lesson cues require a change that persists ('since then', 'now I') rather than a promise.",
            "The verdict is deliberately strict: ownership, no blame, recovery and lesson, or 'not yet'.",
        ],
        "expected_output": '''weak: own=0 blame=['the team didn'] recovery=0 lesson=False -> not yet
strong: own=1 blame=[] recovery=3 lesson=True -> interview-ready''',
        "run_command": "python lesson.py",
        "debugging_case": (
            "Feedback says your failure answer was vague or defensive. Diagnose before "
            "rewriting: transcribe it and tag each sentence O (own), R (recovery), L (lesson) or "
            "B (blame/excuse). If B appears, restate the same facts without describing other "
            "people's motives. If R is missing, add what you actually did to stop the damage. If "
            "L is a feeling ('I learned to be careful'), replace it with a checkable change and "
            "the evidence it held. Cut the situation to two sentences and re-time it. Do not "
            "swap in a bigger failure to sound impressive: depth comes from the lesson, not the "
            "damage."
        ),
        "followups": [
            {
                "q": "What if the failure was on a team project?",
                "a": "State the team context in one sentence, then speak only about your decisions and what you did next. Never imply you were the only competent person - interviewers listen for blame even when it is subtle.",
            },
            {
                "q": "I am a fresher - can I use a project failure?",
                "a": "Yes. Use the closest real equivalent: an internship task, a project deadline, a bug you shipped in a course project. The structure matters more than an employer, and you must never invent one.",
            },
            {
                "q": "What counts as a fake failure?",
                "a": "A humble-brag such as 'I work too hard' or 'I care too much'. It signals that you did not prepare or will not be honest. Choose something where you actually changed a process.",
            },
            {
                "q": "How recent should the failure be?",
                "a": "Recent enough that you remember the details and the change is still visible in how you work. An older failure is fine if the lesson lasted; a recent one is easier to defend under follow-up questions.",
            },
            {
                "q": "How is 'your biggest failure' different?",
                "a": "The same story can work, but 'biggest' wants the stakes and consequences named more explicitly. Keep one strong story and one backup, and do not reuse the same story for a conflict question.",
            },
        ],
        "spoken_answer": (
            "For a failure question I pick something real and recoverable. I state the situation "
            "briefly, say exactly what I did wrong - a decision or an omission - and then spend "
            "most of the answer on the recovery: what I stopped, what I fixed, who I told. I end "
            "with one concrete change I made afterwards and the evidence it stuck, such as a "
            "test I now require. I avoid blaming anyone, I avoid fake failures, and I keep it to "
            "about a minute. The interviewer should remember the fix, not the excuse."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py's hr-failure entry stores key_points, misconceptions and expectations as structured lists. Why is that better than a paragraph of advice?",
                "a": "Each key point maps to a scorable element - own part, recovery, concrete lesson - and each misconception names a distinct failure mode. The mentor and the generated variants reuse them without re-parsing prose.",
            },
            {
                "q": "app/coach/evaluation.py rewards STAR markers and ordering language in the structure dimension. How does that match a failure answer?",
                "a": "STAR is exactly the shape: situation, action, result. The rubric rewards explicit ordering and limitation language, so an answer told in order scores better than a ramble. It is a heuristic, not a truth: the scorer here is equally coarse.",
            },
            {
                "q": "tests/test_mentor.py requires every blueprint to have non-empty follow-ups, spoken answer and project drill. Why does that matter for behavioural content?",
                "a": "There is no compiler for soft skills. The test turns an empty lesson section into a CI failure instead of a blank page, which is the only automated quality gate such content can have.",
            },
            {
                "q": "app/coach/mentor.py's _spoken_answer truncates the topic answer to 900 characters. What does that mean for a 90-second answer?",
                "a": "At about 150 words per minute, 90 seconds is roughly 225 words, often more than 900 characters. The stored answer is a compressed reference, not a script - the candidate expands it with their own facts.",
            },
        ],
        "exercise": (
            "Run the scorer. Rewrite the weak answer using the same facts, adding one concrete "
            "changed process, until it prints interview-ready. Then cut it to 30 seconds and "
            "see which part you had to drop."
        ),
        "common_errors": [
            "Using a fake failure or a humble-brag",
            "Blaming circumstances or teammates",
            "Describing the failure but not the recovery",
            "Ending with 'I learned to communicate better' instead of a change",
            "Choosing a failure that questions your core competence for the role",
            "Running far past 90 seconds",
        ],
        "modifications": [
            "Add a cue for a metric in the result section and see which answers gain it.",
            "Add a penalty for repeated 'unfortunately' or 'but' and re-score.",
            "Split the scorer into an ownership score and a learning score and print both.",
        ],
        "challenge": (
            "Write two versions of the same failure - one for a technical interviewer, one for "
            "an HR round - and prove with the scorer that both stay interview-ready while the "
            "technical one adds a debugging detail."
        ),
        "interview": [
            {"q": "Tell me about a failure.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "What is the biggest mistake you have made?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How did you handle a project that went wrong?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Aptitude
    # ------------------------------------------------------------------
    "apt-ratio": {
        "depth": "full",
        "intro": (
            "In one sentence: a ratio is a comparison of parts, so write every quantity as a "
            "multiple of the same k, use the given constraint to solve for k, and check that the "
            "parts add back to the total. This lesson builds that k-method into runnable code "
            "for splits, combinations, changed ratios and ages."
        ),
        "what": (
            "A ratio a:b compares two or more quantities by division: a parts to b parts. The "
            "same ratio scales by any positive k, so the actual values are a*k and b*k. A "
            "proportion is an equality of two ratios, and splitting a total in a ratio means "
            "dividing it by the sum of the parts."
        ),
        "why": (
            "Ratios are the base of mixtures, sharing, maps, speed, profit splitting, ages and "
            "data interpretation. The expensive mistakes are treating a:b as a fraction of the "
            "whole (it is a fraction of the other part), adding ratios directly, and forgetting "
            "that a ratio carries no units until k does. Writing k-parts makes every one of "
            "those mistakes visible."
        ),
        "where": [
            "Recipes and mixtures",
            "Profit and loss sharing between partners",
            "Map scales and model scales",
            "Gear ratios and aspect ratios",
            "Speed, time and distance comparisons",
            "Age puzzles and data interpretation tables",
        ],
        "how": [
            "Simplify by dividing both terms by their gcd.",
            "Write a = a*k and b = b*k whenever you need actual values.",
            "To split a total: k = total / (a + b), then each share is its part times k.",
            "To combine a:b with c:d, make the shared middle term equal using the LCM.",
            "To handle a change, write the equation in k - for example (a*k + x)/(b*k + y) = c:d - and solve.",
            "Keep units consistent and convert before forming the ratio.",
            "Check by substitution: the parts must add to the total and the changed ratio must hold.",
            "Remember part-to-part versus part-to-whole: girls in 5:4 are 4/9 of the whole, not 4/5.",
        ],
        "tradeoffs": [
            "The k-method is systematic and handles changes; the unitary method is faster for a single split.",
            "Fractions are exact and avoid rounding errors; decimals are faster for estimates in data interpretation.",
            "Cross-multiplication is quick but hides the base; writing the proportion shows which quantity is on each side.",
            "Simplifying early reduces arithmetic but can lose the original scale a change question needs.",
            "A ratio compresses information: it says nothing about absolute size or spread - two datasets with the same ratio can differ by orders of magnitude.",
        ],
        "architecture": [
            "given ratio a:b -> k-parts -> constraint (total, difference, changed ratio) -> equation in k -> solve k -> actual values -> check",
            "combine: a:b and c:d -> common middle -> a:b:c -> simplify",
            "proportion: a/b = c/d -> cross-multiply -> isolate the unknown",
            "part-to-whole share: part / sum(parts), never part / other part",
        ],
        "worked_example": (
            "3:5 with a sum of 64: 8 parts = 64, so k = 8 and the numbers are 24 and 40. "
            "Combining 2:3 with 4:5: make the middle 12, giving 8:12 and 12:15, so 8:15. A 4:5:6 "
            "split whose smallest share is 800: 4 parts = 800, k = 200, total 15 parts = 3000. "
            "Boys:girls 5:4 becoming 5:7 after 18 girls join: boys stay 5k, girls 4k + 18 = 7k, "
            "so 3k = 18, k = 6, boys = 30. Ages 4:5 becoming 5:6 after 6 years: cross-multiplying "
            "gives k = 6, so 24 and 30. 2:5 differing by 27: 3 parts = 27, k = 9, numbers 18 and "
            "45, sum 63. Every answer is checked by substituting back."
        ),
        "skeleton": '''from fractions import Fraction


def simplify(a, b):
    # TODO: divide by the gcd
    ...


def split(total, *parts):
    # TODO: scale = total / sum(parts); return each part * scale
    ...


def combine(a, b, c, d):
    # TODO: make the middle terms equal, then simplify
    ...


def solve_added(old, new, added):
    # TODO: the first part is unchanged; write the equation in k
    ...


# TODO: print the examples and check each answer
''',
        "implementation": '''from fractions import Fraction
from math import gcd


def simplify(a, b):
    g = gcd(a, b)
    return a // g, b // g


def combine(a, b, c, d):
    # a:b and c:d share the middle quantity, so make b and c equal first.
    lcm = b * c // gcd(b, c)
    return simplify(a * (lcm // b), d * (lcm // c))


def split(total, *parts):
    scale = Fraction(total, sum(parts))
    return [part * scale for part in parts]


def solve_added(old, new, added):
    # The first part is unchanged; the second grew by `added`.
    a, b = old
    c, d = new
    k = Fraction(added, d - b)
    return a * k, b * k, d * k


def solve_after(old, new, years):
    # (a k + years) / (b k + years) = c / d
    a, b = old
    c, d = new
    k = Fraction((c - d) * years, d * a - c * b)
    return a * k, b * k


def solve_difference(ratio, difference):
    a, b = ratio
    k = Fraction(difference, b - a)
    return a * k, b * k, (a + b) * k


def fmt(value):
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


print("3:5 of 64 ->", [fmt(v) for v in split(64, 3, 5)], "k =", fmt(Fraction(64, 8)))
print("2:3 and 4:5 ->", combine(2, 3, 4, 5))
print("simplify 18:24 ->", simplify(18, 24))
print("4:5:6, smallest 800 -> total", 800 * 15 // 4)
boys, girls, total = solve_added((5, 4), (5, 7), 18)
print(f"5:4 +18 girls -> 5:7 -> boys={fmt(boys)} girls={fmt(girls)} total={fmt(total)}")
print("20% of x = 40% of y -> x:y =", simplify(40, 20))
print("ages 4:5, +6 years -> 5:6 -> now:", tuple(fmt(v) for v in solve_after((4, 5), (5, 6), 6)))
print("2:5 differ by 27 ->", tuple(fmt(v) for v in solve_difference((2, 5), 27)))''',
        "line_notes": [
            "simplify divides by the gcd: 18:24 and 3:4 are the same ratio.",
            "split uses Fraction so a non-divisible total stays exact instead of silently flooring.",
            "combine uses the LCM of the middle terms - the scale that makes b and c the same quantity.",
            "solve_added encodes 'the first part is unchanged': a*k stays a*k while the second is b*k + added.",
            "solve_after cross-multiplies (a*k + years)/(b*k + years) = c/d; the denominator is the algebra, not a magic formula.",
            "fmt prints an exact fraction as an integer when the denominator is 1, so 30 does not print as 30/1.",
            "Every printed answer matches a stored question: 40, 8:15, 3000, 30, 2:1, 24 and 63.",
        ],
        "expected_output": '''3:5 of 64 -> ['24', '40'] k = 8
2:3 and 4:5 -> (8, 15)
simplify 18:24 -> (3, 4)
4:5:6, smallest 800 -> total 3000
5:4 +18 girls -> 5:7 -> boys=30 girls=24 total=42
20% of x = 40% of y -> x:y = (2, 1)
ages 4:5, +6 years -> 5:6 -> now: ('24', '30')
2:5 differ by 27 -> ('18', '45', '63')''',
        "run_command": "python lesson.py",
        "debugging_case": (
            "Two numbers are in the ratio 2:5 and differ by 27. A student sets "
            "k = 27/(2+5) and answers about 7.7 and 19.3 - the ratio was applied to the "
            "difference as if it were the total. Diagnose by labelling every given number as "
            "total, part or difference before choosing a denominator: here the difference is "
            "3 parts, so k = 9 and the numbers are 18 and 45 (sum 63). Second case: after 18 "
            "girls join, a student moves both sides to 7k - but boys did not join. Identify the "
            "invariant (boys), write 5k against 4k + 18, and solve. Always substitute back: do "
            "the parts add to the total, and does the difference match?"
        ),
        "followups": [
            {
                "q": "Does a:b mean a/b?",
                "a": "It is the quotient for a part-to-part comparison, but it is not the share of the whole. With boys:girls = 5:4, girls are 4/9 of the whole, not 4/5. Mixing the two is the classic error.",
            },
            {
                "q": "How do you combine three ratios?",
                "a": "Chain them: a:b and b:c become a:b:c by making the shared b equal with the LCM. Repeat for four quantities, then simplify the result.",
            },
            {
                "q": "What happens with units?",
                "a": "A ratio is dimensionless, so convert first: 2 hours to 40 minutes is 120:40 = 3:1. Carrying units in the k-parts prevents nonsense answers.",
            },
            {
                "q": "Why does adding the same number to both parts change the ratio?",
                "a": "Because the ratio is relative: (a*k + x)/(b*k + x) moves toward 1 as x grows. That is exactly why age-ratio questions converge over time.",
            },
            {
                "q": "Can two different sets have the same ratio?",
                "a": "Yes - which is why a ratio alone cannot determine values. You need a second constraint: total, difference or a changed ratio. The k-method makes that missing constraint explicit.",
            },
        ],
        "spoken_answer": (
            "I treat a ratio as k-parts: if a:b is 3:5, the values are 3k and 5k. For a split I "
            "solve k from the total, for a combination I make the shared middle term equal, and "
            "for a changed ratio I write the equation in k and solve it. That one habit handles "
            "mixtures, ages and 'after n years' questions. I keep exact fractions while working "
            "and round only at the end, and I check by substitution - the parts must add to the "
            "total and the new ratio must hold. The mistakes I avoid are adding ratios directly, "
            "using the other part as the whole, and changing both quantities when only one "
            "changed."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/aptitude.py stores each ratio question with options and correct_index. Why an index rather than only the answer text?",
                "a": "The quiz renders the options and grades by identity; text matching would break when options are reordered or duplicated. The explanation stays attached to the question for review.",
            },
            {
                "q": "The aptitude questions carry common_wrong and a shortcut next to the explanation. Why?",
                "a": "The distractors encode real mistakes - adding ratios, using the wrong base - so the explanation can address the specific error instead of restating the solution. The shortcut is the fast path for a timed round.",
            },
            {
                "q": "app/coach/routes.py grades an aptitude attempt with chosen_index == question.correct_index. Why compare indices?",
                "a": "The index is the option's identity; text can be duplicated or reformatted. It also makes 'not answered' explicit as None instead of an empty string.",
            },
            {
                "q": "app/coach/content/generated.py builds up to nine variants per topic from authored fields. What keeps a generated ratio question accurate?",
                "a": "The variants are assembled from the topic's own summary, key points, misconceptions and real-world notes - the module states it does not invent facts. A ratio variant therefore re-asks the authored concept rather than inventing new numbers or claims.",
            },
            {
                "q": "app/coach/templates/aptitude_quiz.html posts the hidden ids and radio values back. Why send the ids?",
                "a": "The server must grade the same questions the user saw instead of sampling a new set; the hidden ids keep the attempt consistent between render and submit.",
            },
        ],
        "exercise": (
            "Run the code. Then change the ages example to +10 years and predict before running. "
            "Finally, find k for a 7:3 mixture of 50 litres and verify the parts add to 50."
        ),
        "common_errors": [
            "Adding ratios directly (2:3 + 4:5 is not 6:8)",
            "Using the ratio as a fraction of the whole",
            "Applying the wrong denominator to a difference",
            "Changing both quantities when only one changed",
            "Mixing units before forming the ratio",
            "Not checking that the parts sum to the total",
        ],
        "modifications": [
            "Replace Fraction with round(2) and show which answers become misleading.",
            "Add solve_removed() for '18 girls leave' and test it against solve_added with -18.",
            "Chain three ratios and verify the middle terms cancel.",
            "Add a function for part-to-whole share and compare it with the part-to-part fraction.",
        ],
        "challenge": (
            "A mixture is 2:3 milk:water. After 10 litres of water are added it is 1:2. Find the "
            "original quantities by writing the equation in k, then check the total."
        ),
        "interview": [
            {"q": "Two numbers are in the ratio 3:5 and their sum is 64. Find them.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "If a:b = 2:3 and b:c = 4:5, what is a:c?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do ratios appear in data interpretation?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Verbal
    # ------------------------------------------------------------------
    "verbal-para-jumbles": {
        "depth": "full",
        "intro": (
            "In one sentence: rebuild a paragraph by finding the sentence that introduces the "
            "topic, then following the chains - pronouns point backward, connectors encode the "
            "relation, and chronology orders a process. This lesson turns those clues into a "
            "small scorer you can run on two real jumbles."
        ),
        "what": (
            "A para jumble gives the sentences of one paragraph in scrambled order and asks for "
            "the original. The tested skill is coherence: detecting the opener, mandatory pairs "
            "and the logical flow from topic to detail to conclusion."
        ),
        "why": (
            "It tests reading and writing structure at the same time, and the same skill improves "
            "essays, documentation and incident reports. It is also cheap to score - either the "
            "paragraph coheres or it does not - which is why verbal sections use it."
        ),
        "where": [
            "Placement verbal sections and CAT-style exams",
            "Structuring an essay or a thesis section",
            "Ordering a release note or an incident report",
            "Editing documentation so a claim precedes its example",
            "Reviewing a paragraph for flow before publishing",
        ],
        "how": [
            "Read all sentences once and name the topic.",
            "Find the opener: it introduces the topic and has the fewest backward references - no leading pronoun or connector.",
            "Track pronouns (it, they, this) - each needs its noun earlier.",
            "Track connectors: however is contrast, therefore is consequence, for example follows a general claim.",
            "Look for a mandatory pair - two sentences that must be adjacent.",
            "Check chronology for process paragraphs: report, then patch, then consequence.",
            "Build around the mandatory pair, then read the full paragraph aloud.",
            "Remember the last sentence usually concludes rather than introduces.",
        ],
        "tradeoffs": [
            "A quick pair may find the option in a timed test, but checking the full order catches the choice that starts well and ends badly.",
            "Connector cues are reliable but can mislead when a sentence uses 'however' inside a larger concession.",
            "Reading for meaning is slower but beats keyword matching on tricky sets.",
            "Elimination by options is fast; it fails when two options share the same first sentence.",
            "In writing, structure comes first and polish second; in an exam, time-box each question.",
        ],
        "architecture": [
            "sentences -> features: opener score, backward references, connectors, chronology",
            "pair constraints: mandatory adjacency, pronoun -> antecedent, connector -> relation",
            "candidate orders -> score -> best order with a deterministic tie-break",
            "human check: read the winner aloud and name what the paragraph does",
        ],
        "worked_example": (
            "Cache sample: S 'The team measured the latency' opens - it introduces an action and "
            "has no backward reference. Q 'Reads were slow' is the problem the measurement "
            "found, P 'They therefore added a cache' is the consequence, and R 'This made the "
            "page fast' is the result. The heuristic scores S Q P R at 17; the runner-up Q P R S "
            "gets 11 because 'They' has no team to refer to and 'therefore' has no stated "
            "problem. Bug sample: Q 'The bug was reported' -> S 'We patched it quickly' -> P "
            "'However, the fix was incomplete' -> R 'It returned a week later', scored 19."
        ),
        "skeleton": '''from itertools import permutations

SENTENCES = {"P": "...", "Q": "...", "R": "...", "S": "..."}


def opener_penalty(text):
    # TODO: a pronoun or connector cannot open a paragraph
    ...


def pair_score(prev, nxt):
    # TODO: score pronoun, connector and chronology clues
    ...


def best_orders(sentences):
    # TODO: score every permutation, sort deterministically
    ...


# TODO: print the best order and the runner-up
''',
        "implementation": '''from itertools import permutations

CACHE = {
    "P": "They therefore added a cache.",
    "Q": "Reads were slow.",
    "R": "This made the page fast.",
    "S": "The team measured the latency.",
}
BUG = {
    "P": "However, the fix was incomplete.",
    "Q": "The bug was reported.",
    "R": "It returned a week later.",
    "S": "We patched it quickly.",
}

BACKREF = ("they", "this", "these", "those", "it", "however", "therefore")
GROUPS = ("team", "people", "engineers", "developers", "users")
ACTIONS = ("added", "fixed", "measured", "patched", "changed")


def opener_penalty(text):
    first = text.lower().split()[0].strip(",")
    return 8 if first in BACKREF else 0


def pair_score(prev, nxt):
    p, n = prev.lower(), nxt.lower()
    first = n.split()[0].strip(",")
    score = 0
    if first in ("they", "these", "those") and any(group in p for group in GROUPS):
        score += 5
    if first in ("this", "it") and any(action in p for action in ACTIONS):
        score += 5
    if first == "it" and any(noun in p for noun in ("fix", "bug", "patch")):
        score += 4
    if first == "it" and any(word in p for word in ("incomplete", "wrong", "missing")):
        score += 5
    if "therefore" in n and any(cue in p for cue in ("slow", "failed", "bug", "error")):
        score += 6
    if "however" in n and any(cue in p for cue in ("patched", "works", "fast")):
        score += 5
    if "measured" in p and any(cue in n for cue in ("slow", "failed", "bug")):
        score += 6
    if "reported" in p and any(cue in n for cue in ("patched", "fixed")):
        score += 5
    return score


def best_orders(sentences):
    ranked = []
    for order in permutations(sorted(sentences)):
        score = -opener_penalty(sentences[order[0]])
        score += sum(pair_score(sentences[a], sentences[b]) for a, b in zip(order, order[1:]))
        ranked.append((score, " ".join(order)))
    return sorted(ranked, key=lambda row: (-row[0], row[1]))


for name, sentences in (("cache", CACHE), ("bug", BUG)):
    best, runner_up = best_orders(sentences)[:2]
    print(f"{name}: {best[1]} (score {best[0]}), next {runner_up[1]} ({runner_up[0]})")''',
        "line_notes": [
            "The opener penalty encodes one rule: a back-reference needs something before it.",
            "pair_score is a handful of discourse heuristics, not a parser - each rule is one clue with a weight.",
            "'they' after a group noun and 'this' after an action are cheap approximations of pronoun resolution.",
            "The 'however' rule prefers a positive precedent, and the 'it' rule prefers a stated limitation before a consequence.",
            "Sorting by (-score, order) makes ties deterministic: the same input always prints the same winner.",
            "The runner-up is printed on purpose - a heuristic that looks certain is hiding its ambiguity.",
        ],
        "expected_output": '''cache: S Q P R (score 17), next Q P R S (11)
bug: Q S P R (score 19), next Q S R P (14)''',
        "run_command": "python lesson.py",
        "debugging_case": (
            "You choose an order and it 'reads fine', but the key says otherwise. Diagnose with "
            "the mandatory pair: find the sentence that cannot move - a pronoun with one "
            "plausible antecedent, an example that must follow its claim. Then check the opener: "
            "if your first sentence starts with This, They or However, it is wrong. Third, check "
            "connector direction: therefore follows a problem, however follows a claim it "
            "contradicts. Finally read both candidate orders aloud and say in one sentence what "
            "the paragraph is doing; if you cannot, the order is wrong. Re-test the pair after "
            "each fix instead of re-sorting by vibe."
        ),
        "followups": [
            {
                "q": "Is the longest sentence usually the opener?",
                "a": "No. The opener is defined by function - introducing the topic with no backward reference - not by length. A long sentence full of pronouns is a poor opener.",
            },
            {
                "q": "What if there is no obvious connector?",
                "a": "Use pronouns and content flow: the sentence introducing a new noun usually precedes the one that refers to it. Removing each sentence in turn and seeing where the paragraph breaks is another reliable test.",
            },
            {
                "q": "What if two options share the same first sentence?",
                "a": "Then the opener is not the discriminator: compare the mandatory pair or the last sentence. Eliminate using the most constrained position, not the first one.",
            },
            {
                "q": "Why is the last sentence usually a conclusion?",
                "a": "Paragraphs tend to move from general to specific or problem to resolution, so the final sentence often states the result or implication. It is a tendency, not a law - a list can end on an item.",
            },
            {
                "q": "Does this transfer to writing?",
                "a": "Yes: outline claims, put evidence after the claim, and place pronouns after their nouns. Editing is para-jumbling in reverse - you already know the meaning and are checking the order.",
            },
        ],
        "spoken_answer": (
            "For a para jumble I read everything once and find the opener - the sentence that "
            "introduces the topic and has no pronoun or connector pointing backward. Then I look "
            "for the mandatory pair: a pronoun and its noun, or an example and the claim it "
            "explains. Connectors tell me the direction - however is contrast, therefore is "
            "consequence - and chronology orders a process. I build around the pair, check the "
            "full paragraph by reading it, and only then choose the option. In my own writing the "
            "same rules apply: claim before evidence, noun before pronoun, conclusion last."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/verbal.py includes para-jumble questions about 'therefore' and about pronoun reference. Why those sub-skills?",
                "a": "They are the two most reliable ordering signals: a connector encodes the relation, and a pronoun requires an antecedent. The questions test the rule directly instead of a lucky read.",
            },
            {
                "q": "app/coach/content/verbal.py stores questions with options and correct_index. Why not store the ordered paragraph as the answer?",
                "a": "The quiz grades an option, not free text; the index is the identity of the chosen order, and the explanation can discuss why the others fail. Text matching would break when options are reordered.",
            },
            {
                "q": "app/coach/routes.py serves the verbal quiz from the same aptitude_quiz.html with kind='verbal'. What does that imply about content versus UI?",
                "a": "The UI is generic: a question with options and an explanation. Adding a verbal question needs no template change, so content and presentation stay separated.",
            },
            {
                "q": "app/coach/content/generated.py makes nine variants per topic from authored fields. Why can a generated para-jumble question still be valid?",
                "a": "It is assembled from the topic's own summary, key points and misconceptions rather than invented facts, and each variant type asks a genuinely different thing - definition, correction, application - so the learner meets the rule in several forms.",
            },
            {
                "q": "app/coach/templates/aptitude_quiz.html shows the explanation only after grading. Why is that the right time?",
                "a": "Before grading it would leak the answer; after grading it turns a wrong answer into a lesson. It also matches the coach's purpose - practice with feedback, not silent examination.",
            },
        ],
        "exercise": (
            "Run the heuristic on the cache sample. Then reorder the sentences so Q is first and "
            "explain which scores drop. Finally add 'The cache also costs memory' and decide "
            "where it must go."
        ),
        "common_errors": [
            "Starting with a pronoun or connector",
            "Trusting 'it sounds fine' instead of finding the mandatory pair",
            "Treating 'however' as a cause",
            "Ignoring chronology in a process paragraph",
            "Overfitting to one connector and ignoring topic flow",
            "Spending too long - the exam rewards elimination",
        ],
        "modifications": [
            "Add a 'for example' rule and a sample where the example must follow a claim.",
            "Penalise an order whose last sentence starts with a backward reference.",
            "Weight chronology higher and see whether the bug sample still wins.",
        ],
        "challenge": (
            "Write a four-sentence paragraph about a production incident, shuffle it, and check "
            "whether the heuristic recovers the order. Then find a shuffle where it fails and "
            "explain which clue was missing."
        ),
        "interview": [
            {"q": "Reorder these sentences into a coherent paragraph.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Which sentence is the opener and why?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do connectors and pronouns help in para jumbles?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Logical reasoning
    # ------------------------------------------------------------------
    "lr-coding-decoding": {
        "depth": "full",
        "intro": (
            "In one sentence: a coding-decoding question gives examples of a rule and asks you "
            "to apply it - so the work is inferring the rule from every example, not guessing "
            "from the first letter. This lesson runs a rule-inference helper over shift codes "
            "and a shared-digit word code, including a pair that no single shift can explain."
        ),
        "what": (
            "Coding-decoding presents words or phrases transformed into codes and asks for the "
            "code of a new word, or the word behind a code. Rules are usually letter shifts, "
            "reversals, position arithmetic, alternating shifts, or a mapping between digits and "
            "words."
        ),
        "why": (
            "It tests pattern inference under time pressure and the discipline of checking a "
            "hypothesis against all the evidence. The same habit - one example is not a proof - "
            "matters in debugging and data analysis, and the digit-mapping variant is a tiny "
            "exercise in elimination."
        ),
        "where": [
            "Aptitude and reasoning rounds",
            "Puzzle and escape-room games",
            "Simple ciphers and substitution puzzles",
            "Debugging a mistaken pattern in logs",
        ],
        "how": [
            "Write each pair letter by letter with alphabet positions.",
            "Check a constant shift first: the difference per position.",
            "If the shifts differ, check reversal, alternating shifts, a progressive shift, or position sums.",
            "For digit codes, intersect the digits of two phrases that share a word.",
            "Test the candidate rule on every example, never on one letter pair.",
            "Apply the rule to the target, then sanity-check the result against the options.",
            "If several rules fit, prefer the simplest and the one the options support.",
        ],
        "tradeoffs": [
            "Speed vs proof: the first plausible rule is often right but must be checked on all letters.",
            "Simplicity vs fit: a complex rule can always fit, but exam questions intend one consistent simple rule.",
            "Letters vs digits: keep the two mechanisms separate instead of forcing one rule onto both.",
            "Options can be reverse-engineered: elimination is faster but weaker than deriving the rule.",
            "Alternating shifts look like errors if you compare only the first two letters.",
        ],
        "architecture": [
            "examples: [(plain, coded), ...]",
            "candidate rules: constant shift, reversal, alternating shift, position sum, digit intersection",
            "filter: keep only rules consistent with every example",
            "apply: encode or decode the target",
            "check: the result matches an option or reads sensibly",
        ],
        "worked_example": (
            "MADRAS -> NBESBT has +1 at every letter, and BOMBAY -> CPNCBZ also has +1, so the "
            "inferred shift is 1. CANDLE with +2 is ECPFNG. FRIEND -> HUMJTK has shifts "
            "2,3,4,5,6,7 - no single constant shift fits, which proves that one letter pair is "
            "not a rule. For the digit code, '123' and '145' both contain 'boy', and their "
            "common digit is 1, so 1 means boy. The position sum of BAD is 2+1+4 = 7."
        ),
        "skeleton": '''ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def offsets(plain, coded):
    # TODO: per-letter shift, modulo 26
    ...


def infer_shift(pairs):
    # TODO: keep only offsets common to every pair
    ...


def encode(word, shift):
    # TODO: apply the shift with wrap-around
    ...


# TODO: print examples, the inferred shift, the encoded word and the digit intersection
''',
        "implementation": '''ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def offsets(plain, coded):
    return sorted({(ALPHABET.index(c) - ALPHABET.index(p)) % 26 for p, c in zip(plain.lower(), coded.lower())})


def infer_shift(pairs):
    common = set(range(26))
    for plain, coded in pairs:
        common &= set(offsets(plain, coded))
    return sorted(common)


def encode(word, shift):
    return "".join(ALPHABET[(ALPHABET.index(ch) + shift) % 26] for ch in word.lower()).upper()


print("MADRAS -> NBESBT offsets:", offsets("MADRAS", "NBESBT"))
print("BOMBAY -> CPNCBZ offsets:", offsets("BOMBAY", "CPNCBZ"))
print("inferred shift:", infer_shift([("MADRAS", "NBESBT"), ("BOMBAY", "CPNCBZ")]))
print("CANDLE with +2:", encode("CANDLE", 2))

friend = offsets("FRIEND", "HUMJTK")
print("FRIEND -> HUMJTK offsets:", friend, "-> no single shift" if len(friend) > 1 else "-> constant shift")

CODES = {"123": {"bright", "little", "boy"}, "145": {"tall", "big", "boy"}, "126": {"bright", "young", "girl"}}
shared = [set(code) for code, words in CODES.items() if "boy" in words]
digit = set.intersection(*shared)
print("codes with 'boy':", ["".join(sorted(code)) for code in shared])
print("digit for 'boy':", "".join(sorted(digit)))
print("position sum of BAD:", sum(ALPHABET.index(ch) + 1 for ch in "bad"))''',
        "line_notes": [
            "Modulo 26 makes Z -> A wrap instead of breaking.",
            "offsets returns a set: a constant rule leaves exactly one value per example.",
            "infer_shift intersects every example - the formal version of 'test the rule on all of them'.",
            "The FRIEND pair is printed as a counterexample: several offsets means no single shift fits.",
            "The digit part intersects the codes of phrases sharing a word - the standard elimination method.",
            "The position sum uses A=1 ... Z=26, the other common coding scheme.",
        ],
        "expected_output": '''MADRAS -> NBESBT offsets: [1]
BOMBAY -> CPNCBZ offsets: [1]
inferred shift: [1]
CANDLE with +2: ECPFNG
FRIEND -> HUMJTK offsets: [2, 3, 4, 5, 6, 7] -> no single shift
codes with 'boy': ['123', '145']
digit for 'boy': 1
position sum of BAD: 7''',
        "run_command": "python lesson.py",
        "debugging_case": (
            "You infer +2 from the first two letters of a pair, apply it, and half the word is "
            "wrong. Diagnose with a full per-letter table: plain, coded, position and difference "
            "for every letter. If the differences increase by one, the rule is a progressive "
            "shift; if they alternate, there are two shifts; if they are all zero, the code is a "
            "reversal or substitution. For digit codes, list each phrase's digits and the words "
            "they map to - a digit shared by two phrases with one shared word is that word. Do "
            "not discard the example that fails: the failing example is the rule. Re-test the "
            "final rule on all examples before applying it."
        ),
        "followups": [
            {
                "q": "What if the shifts are all different?",
                "a": "Check a progression (2,3,4,5...), an alternating pattern, or a reversal plus a shift. If nothing fits, the code may be a substitution: build the mapping from all pairs instead of assuming arithmetic.",
            },
            {
                "q": "How do you handle mixed letter and number codes?",
                "a": "Treat them as separate channels: letters for the word rule, digits for the word mapping. Do not force a numeric rule onto letters.",
            },
            {
                "q": "Is there always exactly one rule?",
                "a": "No. Exam questions intend one, but with few examples many rules fit. Prefer the simplest consistent rule and the one the options support; more examples reduce the ambiguity.",
            },
            {
                "q": "How do position sums work?",
                "a": "A=1 to Z=26, then sum the letters: BAD = 2+1+4 = 7. Some puzzles use products or reverse positions (A=26), so check both if the sum does not match an option.",
            },
            {
                "q": "Why is FRIEND -> HUMJTK a useful counterexample?",
                "a": "Its shifts are 2,3,4,5,6,7, so it is not a constant shift; someone who checks only F->H would wrongly apply +2 to everything. It teaches that a rule must fit every letter.",
            },
        ],
        "spoken_answer": (
            "For coding-decoding I write the pairs with alphabet positions and test rules in "
            "order: constant shift, reversal, position arithmetic, then alternating or "
            "progressive shifts. I keep only the rule that fits every letter of every example - "
            "a single matching pair proves nothing. For digit codes I intersect the digits of "
            "phrases that share a word. Then I apply the rule and check the result against the "
            "options. If the examples disagree, the disagreement is the clue: it points to a "
            "progressive shift or a different family, not to arithmetic to force."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/logical_reasoning.py's lr-coding-decoding bank includes shift codes, a position sum and a digit mapping. Why those varieties?",
                "a": "They cover the rule families the topic describes - constant shift, position sum and shared-digit elimination - so the topic is practised through examples instead of memorising one trick.",
            },
            {
                "q": "logical_reasoning.py questions are R(...) entries with options and correct_index. Why an index?",
                "a": "The quiz grades by option identity and shows the explanation; reordering options cannot break grading, and an unanswered question is explicit as None.",
            },
            {
                "q": "app/coach/routes.py serves the reasoning quiz with kind='logical_reasoning' through the same aptitude_quiz.html. What does that say about the design?",
                "a": "A question is a bank item with a prompt, options and an explanation; the template is track-agnostic. The content module is the only place a reasoning question lives.",
            },
            {
                "q": "app/coach/content/generated.py makes up to nine variants per topic from authored fields. How does that help a reasoning topic?",
                "a": "The variants re-express the same concept as definition, correction or application questions, so a learner meets the rule in several forms instead of memorising one question.",
            },
            {
                "q": "mentor_code_ui.py has no coding-decoding entry, so this lesson's implementation is standalone. Why is that still valuable?",
                "a": "It runs without the app and without network, so the reasoning is reproducible: the reader can change a word and watch the rule fail or hold. The quiz tests recall; the lesson tests the mechanism.",
            },
        ],
        "exercise": (
            "Run the code. Then add a third consistent pair, such as 'APPLE' -> 'BQQMF', and confirm "
            "the inferred shift stays 1. Finally, invent a pair with an alternating shift and "
            "explain why the constant-shift inference rejects it."
        ),
        "common_errors": [
            "Inferring the rule from one letter pair",
            "Discarding the example that does not fit",
            "Mixing letter shifts with digit mappings",
            "Assuming a shift is constant when it is progressive",
            "Forgetting to wrap around at Z",
            "Choosing an option because it 'looks coded' instead of applying the rule",
        ],
        "modifications": [
            "Add a reverse-shift (decode) function and verify it undoes encode.",
            "Add a progressive shift rule (+1, +2, +3...) and a pair that only it explains.",
            "Add a substitution mapping built from several pairs and print the inferred table.",
        ],
        "challenge": (
            "Given three coded examples with no explanation, write a solver that tries constant, "
            "progressive, alternating and reversed shifts in that order and reports which family "
            "fits all of them - or that none does."
        ),
        "interview": [
            {"q": "If MADRAS is NBESBT, how is DELHI coded?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "In '123' = bright little boy and '145' = tall big boy, what is 1?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you approach a code that does not follow a single shift?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
}
