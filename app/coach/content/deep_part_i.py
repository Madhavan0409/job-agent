"""Deep-topic blueprints, batch I.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
this module is importable. Each entry follows the hand-written format: the
mechanism, real trade-offs, a runnable example with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "python-mutability-copying": {
        "depth": "full",
        "intro": (
            "In one sentence: a name is a handle to an object, so assignment aliases instead of "
            "copying, and every copy is either shallow or deep. This lesson shows the mechanism, "
            "the trade-offs, working code, a real aliasing bug and the follow-ups."
        ),
        "what": (
            "Mutability decides whether an object can change in place. Assignment binds another "
            "name to the same object; copying is an explicit operation with a depth. Containers "
            "(list, dict, set, tuple) hold references to their elements, so copying a container "
            "does not copy the elements it points to."
        ),
        "why": (
            "Python never copies implicitly: two names can share one list, and a change through "
            "either is visible through both. That is the root cause of leaked request state, "
            "corrupted caches, pandas view-versus-copy confusion and the mutable-default bug. "
            "Knowing the depth of a copy lets you buy isolation exactly where you need it instead "
            "of deep-copying everything - or worse, sharing everything."
        ),
        "where": [
            "Default arguments evaluated once at def time",
            "Module-level caches and registries",
            "Request handlers mutating a cached object",
            "Pandas views versus copies",
            "Passing lists or dicts to functions that mutate them",
            "copy.deepcopy for nested config or test fixtures",
        ],
        "how": [
            "A name is bound to an object: `b = a` copies the binding, not the object, so `b is a`.",
            "`id(a)` identifies the object; identity and value equality are different questions.",
            "Immutable objects (int, str, tuple of immutables, frozenset) cannot change in place - rebinding a name creates a new object.",
            "Mutable containers change in place: `list.append`, `dict[k] = v`, `set.add`.",
            "`copy.copy(a)` / `a.copy()` / `list(a)` / `dict(a)` build a new outer container filled with the same element references (shallow).",
            "`copy.deepcopy(a)` recursively copies every reachable object, keeps a memo so shared references stay shared inside the copy, and terminates on cycles.",
            "A function call binds parameter names to the same argument objects: mutating a parameter mutates the caller's object; rebinding it does not.",
            "Defaults are evaluated once at def time and stored in `fn.__defaults__`, so a mutable default is one object reused on every call.",
            "Dataclasses use `default_factory` so each instance gets a fresh value.",
        ],
        "tradeoffs": [
            "Shallow copy is cheap (references only) but isolates one level; deep copy is safe but costs time and memory proportional to the graph.",
            "deepcopy fails on uncopyable objects (locks, sockets, open files) and can be very slow for large dataframes.",
            "Immutability removes the question but forces a new object on every change; mutation is efficient but shared state must be disciplined.",
            "Defensive copying at API boundaries costs memory but stops callers corrupting internal state; copying everything is wasteful.",
            "`is` is fast but tests identity; `==` tests value and may be O(n) or user-defined.",
            "In pandas a view saves memory but risks surprise mutation; a copy is safe but doubles memory.",
        ],
        "architecture": [
            "object graph: names -> objects -> references to other objects",
            "copy depths: bind (zero copies), shallow (new outer container), deep (new graph)",
            "function call: caller's objects -> callee's parameter names",
            "defaults: function object -> __defaults__ tuple -> shared objects",
            "dataclass field: default_factory called per instance versus a shared default",
        ],
        "worked_example": (
            "A cache stores a list of job dicts and `get()` returns `cache[key]` directly. A caller "
            "pops a field from the returned dict and the cache is now corrupted. `list(cache[key])` "
            "does not save you: the list is new but each dict is still shared, so the pop still hits "
            "the cached dict. Only copying each dict (`[dict(job) for job in rows]`) or a deepcopy "
            "isolates the cache. That is the whole lesson in one bug: protect the level you mutate, "
            "not just the outermost object."
        ),
        "skeleton": """import copy

def add_tag(tag, tags=[]):
    # TODO: append and return

def add_tag_fixed(tag, tags=None):
    # TODO: fresh list per call

order = {"id": 7, "lines": [{"sku": "X", "qty": 1}]}
# TODO: shallow copy, mutate the nested list, print what the original sees
# TODO: deep copy, mutate, print both lengths
# TODO: pass a list to a mutating function and to a defensive one
""",
        "implementation": """import copy


def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags


print("default:", add_tag("a"), add_tag("b"))


def add_tag_fixed(tag, tags=None):
    tags = [] if tags is None else tags
    tags.append(tag)
    return tags


print("fixed:", add_tag_fixed("a"), add_tag_fixed("b"))

order = {"id": 7, "lines": [{"sku": "X", "qty": 1}]}
shallow = copy.copy(order)
shallow["lines"].append({"sku": "Y", "qty": 2})
print("shallow shares:", [line["sku"] for line in order["lines"]])

deep = copy.deepcopy(order)
deep["lines"].append({"sku": "Z", "qty": 3})
print("deep isolates:", len(order["lines"]), len(deep["lines"]))


def mutate(items):
    items.append("added")


data = ["original"]
mutate(data)
print("caller sees:", data)


def safe(items):
    items = list(items)
    items.append("added")
    return items


data2 = ["original"]
print("safe:", safe(data2), "caller:", data2)

row = ([1, 2], "meta")
row[0].append(3)
print("tuple holds a list:", row)""",
        "line_notes": [
            "`tags=[]` is created once when the function is defined, so both calls append to the same list.",
            "The first printed result shows ['a', 'b'] too, because print evaluates both calls before displaying either - the first value is the same object and changed after it was returned.",
            "`tags=None` plus a fresh list inside gives every call its own container; None is a sentinel, not a value.",
            "`copy.copy(order)` builds a new dict, but its 'lines' value is the same list object.",
            "Appending through the shallow copy is visible from the original: the outer copy did not isolate the inner list.",
            "`copy.deepcopy(order)` recursively copies the nested list and dicts, so later appends are invisible to the original.",
            "Passing `data` to `mutate` does not copy it: the parameter is another name for the caller's list.",
            "`safe` rebinds `items` to a new list before mutating, so the caller's list is untouched.",
            "A tuple is immutable but can hold a mutable list; `row[0].append` changes the list inside the tuple.",
        ],
        "expected_output": """default: ['a', 'b'] ['a', 'b']
fixed: ['a'] ['b']
shallow shares: ['X', 'Y']
deep isolates: 2 3
caller sees: ['original', 'added']
safe: ['original', 'added'] caller: ['original']
tuple holds a list: ([1, 2, 3], 'meta')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard endpoint returns rows from a module-level cache and a template pops "
            "'raw_text' from each row. After a few requests the cache is missing fields. Reproduce "
            "with two calls and print the `is` relationships and lengths at each boundary. Diagnose: "
            "compare the identity of the returned object with the cached one, then the identity of "
            "the nested objects - the outer copy will differ while the inner dicts are the same. Fix "
            "in order of cost: return an immutable view (tuple, MappingProxyType), copy at the depth "
            "you actually mutate, or store immutable values in the cache. Do not 'fix' it by clearing "
            "the cache in the handler: that hides the sharing instead of removing it. The same shape "
            "appears in pandas SettingWithCopy - a mutation looks fine until the copy happens."
        ),
        "followups": [
            {
                "q": "If `b = a` does not copy, when is a copy actually made?",
                "a": "Only when something explicitly copies: `a[:]`, `list(a)`, `a.copy()`, `copy.copy`, `copy.deepcopy`, or a constructor like `dict(a)`. Assignment, argument passing and return values only bind new names to existing objects. That is why `def f(x): x.append(1)` changes the caller's list.",
            },
            {
                "q": "Why does `copy.copy` not protect a nested list?",
                "a": "It creates a new outer container but fills it with the same element references. If the elements are immutable (ints, strings) that is enough; if they are lists or dicts, mutating one through the copy is visible from the original. Use deepcopy, or copy the nested level you mutate.",
            },
            {
                "q": "How does deepcopy handle cycles and shared references?",
                "a": "It keeps a memo dict from original id to the copied object. It stores the copy in the memo before recursing, so a cycle points back to the copy instead of looping forever, and a reference shared twice in the original stays shared once in the copy. It can still fail on uncopyable objects such as locks, sockets or open files.",
            },
            {
                "q": "Are Python arguments passed by value or by reference?",
                "a": "Neither label is exact. The reference to the object is passed by value - call it call-by-sharing. The parameter is a new name for the same object: mutating it affects the caller, but rebinding it (`items = list(items)`) only changes the local name.",
            },
            {
                "q": "Why is `def f(x=[])` still so common?",
                "a": "Defaults are evaluated once when the function is defined and stored in `__defaults__`, so every call that omits the argument reuses one list. Small tests look fine because the first call is correct. Fix it with `None` plus a fresh value inside, or `default_factory` on a dataclass field.",
            },
        ],
        "spoken_answer": (
            "A Python name is a handle to an object, and assignment copies the handle, not the "
            "object. So `b = a` means two names for one list, and mutating through either is visible "
            "through both. Copying is explicit: `list(a)` or `copy.copy(a)` makes a new outer "
            "container but shares the elements, while deepcopy walks the whole graph with a memo so "
            "cycles and shared references are handled. Function calls work the same way: the "
            "parameter is another name for the caller's object, so mutation leaks out unless you "
            "copy or rebind locally. Default arguments are evaluated once at definition time, which "
            "is why a list default is shared across calls. In practice I decide at each boundary "
            "whether I need isolation, and I copy at the depth I actually mutate - copying "
            "everything is correct but expensive."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/service.py's `_cached_fetch` returns `list(cached[1])`. What does that protect, and what does it not?",
                "a": "It protects the cache's list structure: a caller appending to or clearing the returned list cannot change `_CACHE`. It does not protect the RawJob objects inside - both lists hold references to the same objects, so mutating one job's fields would still corrupt the cached value. Copy at the depth you mutate; deep-copying every job would be safe but wasteful.",
            },
            {
                "q": "app/config.py caches `get_settings` with `@lru_cache(maxsize=1)`. Why is sharing one Settings object usually fine, and when is it a bug?",
                "a": "Settings is read-mostly: code reads attributes, and re-parsing .env and YAML on every request would be wasteful. It becomes a bug the moment a handler mutates an attribute on the shared object - that change leaks into every later request for the life of the process. Treat cached config as immutable; if a test needs other values, clear the cache or override the dependency instead of editing the object.",
            },
            {
                "q": "app/domain/requirements.py's `Requirements` uses `field(default_factory=list)` instead of `= []`. Why?",
                "a": "A dataclass field default is evaluated once at class definition, exactly like a function default, so every instance would share one list. `default_factory` is called per instance, so each `Requirements()` gets its own list and Field objects. It is the dataclass version of the None-sentinel fix.",
            },
            {
                "q": "app/coach/gaps.py builds `have = {str(skill).lower() for skill in ...}` on each call. Why is that safer than updating the profile's own set?",
                "a": "The comprehension creates a new local set; lowercasing and deduplicating never touches the profile object. If it instead did `profile.known_skill_terms.update(...)`, a read-only report would mutate shared state and change later results. Allocating a small set is a cheap price for no aliasing between a report and its input.",
            },
            {
                "q": "app/coach/coding.py converts a pandas DataFrame with `to_dict(orient='records')` before comparing. How is that related to views versus copies?",
                "a": "A DataFrame operation can return a view into the same block of memory; whether mutating it affects the parent depends on how it was produced - the same shallow-copy ambiguity one level up. Converting to plain records materialises new Python objects, so later mutations cannot reach back into the frame. The code also normalises NaN, because a value copy still carries the float sentinel.",
            },
        ],
        "exercise": (
            "Before running, predict both default prints and both fixed prints. Then change "
            "`copy.copy(order)` to `copy.deepcopy(order)` and explain why exactly one of the next two "
            "lines changes. Finally, make `add_tag` non-mutating by returning `[*tags, tag]` and check "
            "which line changes first."
        ),
        "common_errors": [
            "Calling Python pass-by-value or pass-by-reference instead of call-by-sharing.",
            "Using `copy.copy` on nested data and expecting full isolation.",
            "Using a list, dict or set as a default argument.",
            "Mutating an argument the caller still owns.",
            "Assuming a tuple is fully immutable - it can contain a list.",
            "Comparing values with `is` and relying on interning.",
        ],
        "modifications": [
            "Replace the None sentinel with a private `_MISSING` object and handle an explicit None.",
            "Add a dataclass with a list field and compare `field(default_factory=list)` with a shared default.",
            "Return `[*tags, tag]` instead of appending and re-run: which lines change?",
            "Wrap the order dict in `types.MappingProxyType` and see which mutation now raises.",
        ],
        "challenge": (
            "Design a cache API that is safe by construction: decide what it stores, what it returns "
            "on a hit, and how a caller can read without corrupting it. Prove it with two tests - one "
            "where mutating the returned container cannot change the cache, and one where mutating a "
            "nested value cannot either."
        ),
        "interview": [
            {"q": "Explain how copying works in Python.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a mutable default argument dangerous?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Debug a shared-state bug in a cached API response.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-collections": {
        "depth": "full",
        "intro": (
            "In one sentence: each built-in collection optimises a different access pattern, so "
            "picking the wrong one turns a linear solution into a quadratic one. This lesson covers "
            "the mechanism, the complexity trade-offs, working code, a real performance bug and the "
            "follow-ups."
        ),
        "what": (
            "A collection is a container with an abstract data type - ordered sequence, unique set, "
            "key-value map, queue - and an implementation. list is a dynamic array, tuple a fixed "
            "array, dict and set hash tables, deque a linked block structure. The interface you need "
            "decides which you pick: index order, uniqueness, membership or key lookup."
        ),
        "why": (
            "The same de-duplication loop costs 7 comparisons on six ids with a list and 6 hash "
            "lookups with a set - and the gap grows quadratically. Interviews and production both "
            "punish the habit of using a list for membership. Knowing average and worst case lets "
            "you justify a choice instead of guessing."
        ),
        "where": [
            "De-duplicating ids or URLs before a join",
            "Counting tokens, skills or error codes",
            "Grouping rows by a key",
            "Membership checks inside a loop",
            "Queues (deque) and LRU caches (OrderedDict or dict)",
            "Seen sets in crawlers and pagination",
        ],
        "how": [
            "list: contiguous array of references; index O(1); append amortised O(1) with occasional reallocation; insert or remove at the front O(n); membership O(n).",
            "tuple: immutable fixed array; O(1) index; hashable if every element is hashable; cheap to pass around and safe as a dict key.",
            "dict: hash table mapping keys to values; average O(1) get/set/delete; insertion order guaranteed since 3.7; keys must be hashable; mutating during iteration raises RuntimeError.",
            "set: dict keys without values; uniqueness and average O(1) membership; unordered by contract; union, intersection and difference are linear-ish.",
            "Hash table mechanics: hash(key) -> bucket; collisions are resolved by probing or chaining; a resize rehashes everything; pathological collisions degrade to O(n).",
            "Helpers: Counter counts hashable values; defaultdict calls a factory on a missing key; deque gives O(1) append and popleft.",
            "Sorting is O(n log n) and is often the right first step before grouping or a two-pointer scan.",
        ],
        "tradeoffs": [
            "list: order and duplicates, cheap append, expensive search.",
            "set: fast membership and de-duplication, but no order and no duplicates.",
            "dict: fast key lookup plus order, but keys must be hashable and per-entry memory is higher.",
            "tuple: immutable and hashable, but no update.",
            "Hash tables trade memory and worst-case behaviour for average O(1).",
            "Sorting once can beat repeated linear scans or nested loops.",
        ],
        "architecture": [
            "abstract need: sequence / uniqueness / mapping / queue",
            "implementation: dynamic array / hash table / linked blocks",
            "hash table internals: buckets, load factor, resize, collision resolution",
            "derived helpers: Counter, defaultdict, deque, OrderedDict",
            "cost model: average O(1), worst case O(n)",
        ],
        "worked_example": (
            "De-duplicating 10,000 customer ids: a list does up to about 50 million comparisons, "
            "because every new id scans what is already stored, while a set does 10,000 hash "
            "lookups. The set is not free - it uses more memory per element and forgets order - so "
            "when order matters you keep a list alongside the set. Counting is the same story: a "
            "hand-rolled dict does a key check plus an update per word, while Counter removes the "
            "boilerplate and `most_common` ranks the result with a stable first-seen tie-break."
        ),
        "skeleton": """from collections import Counter, defaultdict

ids = [101, 102, 101, 103, 102, 101]
# TODO: de-duplicate with a list, counting comparisons
# TODO: de-duplicate with a set, keeping order
# TODO: count words with Counter and print the top two
# TODO: group words by first letter with defaultdict(list)
# TODO: show dict insertion order and a tuple key
# TODO: trigger a TypeError with a list key
""",
        "implementation": """from collections import Counter, defaultdict

ids = [101, 102, 101, 103, 102, 101]


def contains(items, value):
    checks = 0
    for item in items:
        checks += 1
        if item == value:
            return True, checks
    return False, checks


seen_list = []
comparisons = 0
for cid in ids:
    found, checks = contains(seen_list, cid)
    comparisons += checks
    if not found:
        seen_list.append(cid)
print("list:", seen_list, "comparisons:", comparisons)

seen_set = set()
ordered = []
for cid in ids:
    if cid not in seen_set:
        seen_set.add(cid)
        ordered.append(cid)
print("set:", ordered, "lookups:", len(ids))

words = "to be or not to be".split()
counts = Counter(words)
print("counts:", dict(counts))
print("top:", counts.most_common(2))

grouped = defaultdict(list)
for word in words:
    grouped[word[0]].append(word)
print("grouped:", dict(grouped))

ages = {}
ages["rhea"] = 23
ages["arun"] = 31
ages["rhea"] = 24
print("keys:", list(ages), "rhea:", ages["rhea"])

point = {(1, 2): "grid cell"}
print("tuple key:", point[(1, 2)])

try:
    {[1, 2]: "x"}
except TypeError:
    print("TypeError: a list cannot be a dict key")""",
        "line_notes": [
            "`contains` counts real element comparisons, so the list cost is measured instead of assumed.",
            "Each list membership check rescans what has been stored: the total grows with the square of the input.",
            "A set does one hash lookup per id, independent of size; the separate `ordered` list keeps first-seen order.",
            "`Counter` is a dict subclass: counting is `counts[word] += 1` with a missing-key default of zero.",
            "`most_common(2)` breaks ties by first appearance, which is why this output is stable.",
            "`defaultdict(list)` creates an empty list on first access; a plain dict would need setdefault or an if.",
            "A dict keeps insertion order: reassigning an existing key updates the value without moving the key.",
            "A tuple of hashables works as a key; a list does not, because it can change and has no stable hash.",
        ],
        "expected_output": """list: [101, 102, 103] comparisons: 7
set: [101, 102, 103] lookups: 6
counts: {'to': 2, 'be': 2, 'or': 1, 'not': 1}
top: [('to', 2), ('be', 2)]
grouped: {'t': ['to', 'to'], 'b': ['be', 'be'], 'o': ['or'], 'n': ['not']}
keys: ['rhea', 'arun'] rhea: 24
tuple key: grid cell
TypeError: a list cannot be a dict key""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report endpoint slows to a crawl as jobs grow. The loop does `if job.url in "
            "seen_urls:` where seen_urls is a list appended in the same loop - O(n^2) comparisons. "
            "Reproduce with a counter or cProfile, not by guessing: `python -m cProfile -s cumtime "
            "...` shows the membership line dominating. Fix by switching to a set, keeping a list "
            "only if order matters. Then check the next assumptions: printing a set of strings looks "
            "random across runs because string hashing is salted, so sort it for output; mutating a "
            "dict while iterating raises RuntimeError; and an unhashable key fails at insert time, "
            "not at lookup."
        ),
        "followups": [
            {
                "q": "List vs set for membership: when is a list still right?",
                "a": "For small n, when order and duplicates matter, when you need indexing or slicing, or when the constant factor of a short linear scan beats hashing. Measure before optimising: a set of five items is not automatically faster, and it costs memory.",
            },
            {
                "q": "Why are sets unordered, and why does printing one differ between runs?",
                "a": "Sets are hash-based, so iteration follows bucket layout, not insertion. Strings have salted hashes (PYTHONHASHSEED), so the order of a set of strings can change between processes. Dicts preserve insertion order, sets do not. Sort before printing when output must be deterministic.",
            },
            {
                "q": "What is the worst case of a dict lookup, and when does it happen?",
                "a": "O(n) when many keys collide into the same bucket, for example keys with a terrible __hash__ that always returns the same value, or an adversarial key set against an unprotected hash. CPython uses SipHash for str/bytes and resizes as the load factor grows, so the average case stays O(1).",
            },
            {
                "q": "Why can a list not be a dict key, but a tuple can?",
                "a": "A key must be hashable and its hash must stay stable while it is in the table. A list is mutable, so its contents could change after insertion and the lookup would break. A tuple is immutable, so a tuple of hashables is hashable - but a tuple containing a list is not.",
            },
            {
                "q": "Counter vs defaultdict(int) - which and why?",
                "a": "Both are dicts. Counter gives most_common, element arithmetic and clear intent for counting; defaultdict(int) is more general and slightly leaner when you only need an incrementing map. Use Counter when ranking or combining counts, defaultdict when the factory is not a count.",
            },
        ],
        "spoken_answer": (
            "A Python collection pairs an interface with an implementation: list is a dynamic "
            "array, tuple a fixed array, dict and set hash tables. I choose by access pattern - "
            "sequence and order for lists, uniqueness and membership for sets, key lookup for dicts "
            "- and I justify it with complexity, not habit. The list membership loop is the classic "
            "trap: O(n) per check makes a loop O(n^2), while a set is average O(1). The set is not "
            "free: it drops order and duplicates and uses more memory, so I often keep a list for "
            "order next to it. Helpers like Counter, defaultdict and deque remove boilerplate "
            "without changing the trade-offs, and the worst case of a hash table is still O(n) "
            "under collisions."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py counts required skills with Counter and groups companies with defaultdict(set). Why those two structures?",
                "a": "Counter is the right shape for a frequency table: `required[name] += 1` works without a key check and `most_common()` gives a ranked gap list. `defaultdict(set)` gives each skill a set of companies, so duplicates collapse for free and the report can say 'asked by four companies' honestly. A plain dict plus setdefault would work too, with more boilerplate.",
            },
            {
                "q": "app/domain/requirements.py de-duplicates merged requirements with a `seen` set while keeping a list. Why both?",
                "a": "The set answers 'have I kept this already?' in average O(1); the list preserves the order the requirements appeared. A set alone loses order, a list alone is quadratic. The list-plus-set pattern is exactly what you write when order and membership both matter.",
            },
            {
                "q": "app/discovery/base.py uses a `seen` set when removing duplicate jobs. What is the key, and why does that matter?",
                "a": "The key is a normalised identity - for example a canonical URL or a hash of title and company. The set only works if the key is hashable and stable: two URLs differing by a tracking parameter are different keys unless you normalise first. De-duplication quality is decided by the key, not by the set.",
            },
            {
                "q": "app/api/routes.py's `_latest_documents` keeps the newest row per kind with a `seen` set before sorting. Why not a nested scan?",
                "a": "The query is already ordered by created_at descending, so the set keeps the first row per kind - the newest - in one pass, O(n). A nested scan for 'the latest of each kind' is O(n*k), and a list membership check is O(n*k) as well. The set makes the intent obvious: this is streaming top-per-group.",
            },
            {
                "q": "app/domain/profile.py's `known_skill_terms` returns a new set on every access. Why a set rather than a list?",
                "a": "Consumers want membership and set algebra (intersection with job skills), which is average O(1) per check; duplicates are meaningless for skill names anyway. Returning a new set also protects the profile from callers mutating it, at the cost of rebuilding it each access - a candidate for caching if it ever shows up in a profile.",
            },
        ],
        "exercise": (
            "Run the code. Then append 50 more ids with repeats and compare the list comparisons "
            "with the set lookups - explain the growth. Finally sort `grouped` by key and print it, so "
            "the output no longer depends on insertion order."
        ),
        "common_errors": [
            "Using a list for membership inside a loop.",
            "Assuming a set preserves insertion order.",
            "Using a mutable object as a dict key.",
            "Mutating a dict while iterating over it.",
            "Assuming a dict lookup is always O(1) regardless of the key's __hash__.",
            "Sorting when a set or dict would remove the need.",
        ],
        "modifications": [
            "Replace the set in the de-dup loop with a dict used as an ordered set and compare.",
            "Make the id list 1,000 long and print comparisons divided by set lookups.",
            "Use Counter on characters instead of words.",
            "Try a frozenset as a dict key, then a tuple containing a list.",
        ],
        "challenge": (
            "Given a stream of one million job URLs, design a de-duplication that is "
            "memory-bounded and order-preserving, then explain what it loses compared with an exact "
            "set."
        ),
        "interview": [
            {"q": "List vs set vs dict - how do you choose?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is list membership in a loop a problem?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What is the worst case of a hash lookup?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-gil-concurrency": {
        "depth": "full",
        "intro": (
            "In one sentence: CPython lets only one thread execute Python bytecode at a time, so "
            "threads overlap I/O waits but not pure-Python CPU work. This lesson covers the "
            "mechanism, the trade-offs, a timing model, a race-condition demo and the follow-ups."
        ),
        "what": (
            "The Global Interpreter Lock is a mutex around CPython's interpreter state. A thread "
            "must hold it to execute bytecode; it releases it on a switch interval and around "
            "blocking calls. multiprocessing uses separate interpreters with separate GILs, and "
            "asyncio is cooperative concurrency on one thread."
        ),
        "why": (
            "It explains which concurrency tool to reach for: threads for blocking I/O, processes "
            "for CPU parallelism, asyncio for many simultaneous waits. It also explains why the GIL "
            "does not make `counter += 1` thread-safe - the lock protects the interpreter, not your "
            "invariants."
        ),
        "where": [
            "A FastAPI service fanning out to several LLM or HTTP calls",
            "Batch embedding or image processing (CPU) -> process pool",
            "Reading many files or running DB queries (I/O) -> threads or async",
            "A background uvicorn server thread",
            "Pipelines mixing parsing (CPU) and downloading (I/O)",
        ],
        "how": [
            "The eval loop holds the GIL while running bytecode and periodically releases it (sys.getswitchinterval, 5 ms by default) so other threads can run.",
            "Blocking C calls - file and network I/O, time.sleep, many database drivers - release the GIL while waiting, so other threads execute.",
            "CPU-bound pure-Python threads take turns on one core: no speed-up, plus context-switch overhead.",
            "multiprocessing starts separate interpreters with separate GILs and memory; arguments and results cross the boundary by pickling.",
            "asyncio runs coroutines on one thread; `await` yields to the event loop only if the awaited operation is non-blocking. A blocking call inside async code freezes every task.",
            "Threads still need locks: `counter += 1` is read-modify-write, not one atomic bytecode.",
            "Native extensions may release the GIL around heavy computation (numpy), regaining parallelism.",
        ],
        "tradeoffs": [
            "Threads: cheap, shared memory, but GIL-serialised CPU and races.",
            "Processes: true CPU parallelism and isolation, but memory duplication, pickling and startup cost.",
            "asyncio: thousands of waits with tiny overhead, but one blocking call stalls everything and the whole codebase must be async-aware.",
            "Locks: correctness versus contention and deadlock risk.",
            "Choose by workload, not fashion: CPU -> processes or native code; few blocking I/O -> threads; many waits -> asyncio.",
        ],
        "architecture": [
            "CPython interpreter: eval loop, GIL, per-thread state",
            "OS scheduler: decides which thread runs; the GIL decides which can run Python",
            "Process boundary: separate interpreter, memory, IPC",
            "Event loop: ready queue, selector for I/O, tasks and coroutines",
            "Thread pool: bounded workers (FastAPI sync endpoints, run_in_executor)",
        ],
        "worked_example": (
            "Three tasks, each 1 s of CPU then 2 s of I/O. Sequential takes 9 s. With threads the "
            "CPU parts serialise (3 s total) but the waits overlap, so the last I/O ends at 5 s. "
            "With asyncio and non-blocking awaits it is the same 5 s on one thread. With processes "
            "the CPUs run in parallel: 3 s. With no I/O at all, threads and asyncio give no speed-up "
            "(3 s) while processes give 1 s. The table in the code computes exactly this model - it "
            "is a model, not a benchmark."
        ),
        "skeleton": """import threading
from concurrent.futures import ThreadPoolExecutor

# TODO: model wall-clock time for 3 tasks with CPU and IO
# TODO: show the lost update when two readers see the same value
# TODO: make the counter correct with a lock
""",
        "implementation": """import threading
from concurrent.futures import ThreadPoolExecutor

TASKS, CPU, IO = 3, 1.0, 2.0


def wall(cpu, io, cpu_slots, io_overlaps):
    \"\"\"Model, not benchmark: each task does CPU then IO once.\"\"\"
    if not io_overlaps:
        return TASKS * (cpu + io)
    return TASKS * cpu / cpu_slots + io


print(f"{'workload':16}{'sequential':>10}{'threads':>10}{'asyncio':>10}{'processes':>10}")
for label, cpu, io in (("cpu 1s + io 2s", CPU, IO), ("cpu 1s only", CPU, 0.0)):
    values = (
        wall(cpu, io, 1, False),
        wall(cpu, io, 1, True),
        wall(cpu, io, 1, True),
        wall(cpu, io, TASKS, True),
    )
    print(f"{label:16}" + "".join(f"{value:>10.1f}" for value in values))

shared = 0
read_a = shared
read_b = shared
shared = read_a + 1
shared = read_b + 1
print("lost update:", shared)

lock = threading.Lock()
counter = 0


def bump():
    global counter
    for _ in range(1000):
        with lock:
            counter += 1


with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(lambda _: bump(), range(4)))
print("with lock:", counter)""",
        "line_notes": [
            "`wall` is a model: `io_overlaps=False` means one worker does CPU and I/O in order, like a blocking call.",
            "With overlapping waits, CPU time is divided by the number of CPU slots and one I/O segment is added at the end.",
            "The first row is I/O-bound work: threads and asyncio beat sequential, processes too.",
            "The second row is CPU-bound work: only processes help, because each process has its own interpreter.",
            "`read_a` and `read_b` both see the old value, so two increments produce one - the lost update.",
            "`with lock:` wraps the read-modify-write, so four threads produce exactly 4000.",
            "The lock demo is deterministic; a real unsynchronised counter would be flaky, which is exactly the point.",
        ],
        "expected_output": """workload        sequential   threads   asyncio processes
cpu 1s + io 2s         9.0       5.0       5.0       3.0
cpu 1s only            3.0       3.0       3.0       1.0
lost update: 1
with lock: 4000""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An async FastAPI endpoint got slower under load even though the work per request was "
            "tiny. The handler is `async def` but calls a synchronous SQLAlchemy Session and a "
            "synchronous httpx client. While that call waits on SQLite or the network, the event "
            "loop cannot schedule anything else - every concurrent request queues behind one wait. "
            "Diagnose: log event-loop lag, or time a trivial async ping while one request runs; a "
            "blocking handler makes the ping wait. Then check whether the endpoint needs async at "
            "all: declaring it `def` moves it to the threadpool and blocks only one thread. Fixes "
            "in order: make it `def`; keep it async and use an async client/session; or wrap the "
            "blocking part in `await asyncio.to_thread(...)`. For CPU-bound work none of these is "
            "enough - move it to a process pool. Prove the fix with concurrent load, not one request."
        ),
        "followups": [
            {
                "q": "Does the GIL make my code thread-safe?",
                "a": "No. It makes individual bytecodes atomic-ish, not compound operations. `+=`, check-then-act, and invariants spanning several attributes still race, so shared state needs a lock, an atomic data structure, or no sharing at all.",
            },
            {
                "q": "Do threads ever speed up Python?",
                "a": "Yes, for I/O-bound work and for C extensions that release the GIL. Network, disk, database waits and sleep release it, so threads overlap them. Pure-Python CPU work does not speed up - measure instead of assuming.",
            },
            {
                "q": "When do you use processes instead?",
                "a": "For CPU-bound pure Python: parsing, image transforms, batch scoring. ProcessPoolExecutor gives real parallelism, at the cost of memory, startup time and pickling arguments and results. Keep tasks coarse and data small.",
            },
            {
                "q": "asyncio or threads?",
                "a": "asyncio for many concurrent waits with little per-task memory, when the libraries are async-aware. Threads are simpler with blocking libraries but cost a thread each and share memory. Both are wrong for CPU work.",
            },
            {
                "q": "What about free-threaded Python?",
                "a": "Recent CPython releases ship an optional free-threaded build (PEP 703) where the GIL can be disabled. It is not the default and has its own trade-offs; it also does not remove the need for your own locks - shared-state races were never the GIL's job to fix.",
            },
        ],
        "spoken_answer": (
            "The GIL is a mutex around the CPython interpreter, so only one thread executes "
            "Python bytecode at a time. That sounds like threads are useless, but they release the "
            "lock while waiting on I/O, so threads overlap network, disk and database waits. For "
            "pure-Python CPU work they just take turns, which is why CPU parallelism needs "
            "processes or native code that releases the GIL. asyncio is a third option: one thread, "
            "cooperative tasks, ideal for many network waits - but one blocking call freezes them "
            "all. And the GIL never makes my code thread-safe: `counter += 1` is still "
            "read-modify-write, so shared state needs a lock or no sharing. I choose by workload: "
            "I/O-bound and few -> threads, many -> asyncio, CPU-bound -> processes."
        ),
        "project_drill": [
            {
                "q": "app/server.py runs uvicorn in a background thread. Why is a thread appropriate there?",
                "a": "The server thread spends its life waiting on sockets, and socket waits release the GIL, so the main thread can keep polling /health with httpx and sleeping. A process would work too but would cost a separate interpreter and make sharing the test client awkward. This is the textbook case for threads: blocking I/O, shared memory, no CPU-bound loop.",
            },
            {
                "q": "Most endpoints in app/api/routes.py are plain `def`, not `async def`. What does FastAPI do with them, and why does that matter for the GIL?",
                "a": "FastAPI runs sync endpoints in a bounded threadpool, so a blocking DB or file call blocks only one worker thread instead of the event loop. The GIL is released during those waits, so other workers progress. The pool size bounds how many sync requests run at once - that is the concurrency limit to know when tuning.",
            },
            {
                "q": "app/coach/routes.py's `api_answer` is `async def` but calls `session.get(QuestionBankItem, ...)` - a synchronous SQLite call. What is the risk?",
                "a": "The blocking call runs on the event loop, so while SQLite reads, no other coroutine can run - the exact anti-pattern the debugging case describes. Fixes: declare it `def` so FastAPI uses the threadpool, use an async driver, or `await asyncio.to_thread(session.get, ...)`. The first is the smallest correct change.",
            },
            {
                "q": "app/domain/llm.py makes synchronous httpx calls. When is that fine and when is it a problem?",
                "a": "Fine from a sync endpoint (threadpool) or a CLI, because waiting on the network releases the GIL and other threads run. A problem if called from `async def` without to_thread: the wait blocks the loop. The call itself is not 'slow Python'; it is a waiting operation that must be placed in the right concurrency model.",
            },
            {
                "q": "app/integrations/gmail.py does blocking httpx calls from sync routes. What happens under many concurrent users, and what are the options?",
                "a": "Each in-flight request occupies a threadpool worker while it waits, so concurrency is capped by the pool and latency is dominated by the remote call. Options: raise the pool size (bounded), switch the integration to httpx.AsyncClient and async endpoints, or move slow calls behind a background task. For CPU-heavy parsing of the responses, a process pool would be the next step - but the network wait itself is thread-friendly.",
            },
        ],
        "exercise": (
            "Run the model table. Then set IO to 0 and CPU to 3 and explain why the threads and "
            "asyncio columns stop improving. Finally remove the lock from `bump` and run it ten "
            "times, recording how often the counter is wrong: the flakiness is the lesson the "
            "deterministic lost-update lines make visible."
        ),
        "common_errors": [
            "Saying threads never help in Python.",
            "Using async for CPU-heavy work and expecting a speed-up.",
            "Assuming the GIL removes the need for locks.",
            "Calling a blocking library inside async code.",
            "Passing unpicklable objects to a process pool.",
            "Measuring concurrency with wall-clock time on one tiny input.",
        ],
        "modifications": [
            "Add a third row for a blocking call inside asyncio (it behaves like sequential).",
            "Give processes 2 CPU slots instead of 3 and recompute the table.",
            "Replace the lock with a threading.RLock and show it still works.",
            "Run the lock demo with 100 iterations instead of 1000.",
        ],
        "challenge": (
            "Design the concurrency for a service that, per request, fetches three URLs, parses the "
            "HTML (CPU), and writes one row to SQLite. Decide what runs in threads, what in a "
            "process pool, what async, and where the locks go - then list the measurement that "
            "would prove each choice."
        ),
        "interview": [
            {"q": "What is the GIL and why does it exist?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Threads vs processes vs asyncio - choose for a workload.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Does the GIL make Python thread-safe?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-http-rest": {
        "depth": "full",
        "intro": (
            "In one sentence: REST models resources as nouns, HTTP methods as the verbs, and status "
            "codes as the outcome - so clients, caches and retries behave predictably. This lesson "
            "covers the mechanism, the trade-offs, working code, a duplicate-write bug and the "
            "follow-ups."
        ),
        "what": (
            "A resource is a thing with an address: /jobs, /jobs/7, /jobs/7/applications. The method "
            "says what to do (GET read, POST create, PUT replace, PATCH update, DELETE remove), and "
            "the status code says what happened. Idempotency - repeating a request has the same "
            "effect on server state - is what makes retries safe."
        ),
        "why": (
            "Every client, proxy, cache and retry library assumes the method semantics: GET must not "
            "change state, PUT and DELETE can be repeated, POST cannot. Getting the status code "
            "wrong makes clients retry the wrong things or treat failures as success. Good REST is "
            "less about style and more about being predictable to machines you do not control."
        ),
        "where": [
            "The job agent's own routes: /jobs, /applications, /approvals",
            "Webhooks and third-party APIs",
            "Mobile clients with retry logic",
            "Browser form posts and redirects",
            "Public APIs that need versioning and pagination",
        ],
        "how": [
            "Name resources with nouns: /jobs, /jobs/{id}; put the verb in the method.",
            "GET is safe and idempotent; PUT and DELETE are idempotent; POST is neither; PATCH is not guaranteed idempotent.",
            "Idempotent means the effect on state repeats, not that the response is identical.",
            "Status families: 2xx success, 3xx redirect, 4xx client, 5xx server.",
            "201 Created + Location when a resource is created; 204 No Content when there is no body.",
            "400 malformed request; 401 no valid credentials; 403 authenticated but not allowed; 404 absent; 409 state conflict; 422 semantically invalid; 429 throttled; 500 server bug.",
            "Idempotency keys let a retried POST be de-duplicated server-side by storing key -> response atomically with the write.",
            "Version only for breaking changes; paginate collections; keep one error shape.",
        ],
        "tradeoffs": [
            "PUT replaces the whole resource and is idempotent; PATCH is smaller but harder to make idempotent and validate.",
            "POST create (server chooses id) versus PUT /jobs/7 (client chooses id, retry-safe).",
            "404 versus 403 for private resources: 404 avoids leaking existence, 403 is more honest when the user knows it exists.",
            "Action endpoints like /approve are clear and easy to authorize but less uniform than a status PATCH.",
            "Idempotency keys cost storage and an expiry policy; without them retries duplicate writes.",
            "Path versioning is visible and permanent; header versioning is cleaner but harder to test.",
            "Rich error bodies help clients but can leak internals.",
        ],
        "architecture": [
            "client -> method + path + headers + body",
            "server: routing -> authentication -> validation -> handler -> serialization",
            "response: status code + headers + body",
            "storage: resources with stable ids",
            "idempotency store: key -> first response",
            "observability: access logs with method, path, status and latency",
        ],
        "worked_example": (
            "A client posts an application, times out, and retries. Without an idempotency key the "
            "server stores two applications. With `Idempotency-Key: req-1`, the second request "
            "returns the stored first response and the database still has one row. A retried PUT is "
            "naturally safe because the second request writes the same state. A retried DELETE is "
            "safe in effect, though the second response may be 404. That difference is exactly why "
            "retry policy is part of API design."
        ),
        "skeleton": """import json
from dataclasses import dataclass, field

@dataclass
class Response:
    status: int
    body: dict | None = None
    headers: dict = field(default_factory=dict)

# TODO: implement create/get/replace/delete/approve on an in-memory store
# TODO: add an idempotency key to create
# TODO: print method, path, status and body for a realistic sequence
""",
        "implementation": """import json
from dataclasses import dataclass, field


@dataclass
class Response:
    status: int
    body: dict | None = None
    headers: dict = field(default_factory=dict)


JOBS = {}
NEXT_ID = 1
IDEMPOTENCY = {}


def create_job(payload, key=None):
    global NEXT_ID
    if key and key in IDEMPOTENCY:
        return IDEMPOTENCY[key]
    if not payload.get("title"):
        return Response(422, {"detail": [{"loc": ["body", "title"], "msg": "Field required"}]})
    job = {"id": NEXT_ID, "title": payload["title"], "status": "open"}
    JOBS[job["id"]] = job
    NEXT_ID += 1
    response = Response(201, job, {"Location": f"/jobs/{job['id']}"})
    if key:
        IDEMPOTENCY[key] = response
    return response


def get_job(job_id):
    job = JOBS.get(job_id)
    return Response(200, job) if job else Response(404, {"detail": "Job not found"})


def replace_job(job_id, payload):
    if job_id not in JOBS:
        return Response(404, {"detail": "Job not found"})
    if not payload.get("title"):
        return Response(422, {"detail": [{"loc": ["body", "title"], "msg": "Field required"}]})
    JOBS[job_id] = {"id": job_id, "title": payload["title"], "status": payload.get("status", "open")}
    return Response(200, JOBS[job_id])


def delete_job(job_id):
    if job_id not in JOBS:
        return Response(404, {"detail": "Job not found"})
    del JOBS[job_id]
    return Response(204)


def approve(job_id):
    job = JOBS.get(job_id)
    if not job:
        return Response(404, {"detail": "Job not found"})
    if job["status"] == "approved":
        return Response(409, {"detail": "Already approved"})
    job["status"] = "approved"
    return Response(200, job)


def show(label, response):
    body = "" if response.body is None else json.dumps(response.body, sort_keys=True)
    location = f" Location={response.headers['Location']}" if response.headers else ""
    print(f"{label:32} {response.status}{location} {body}".rstrip())


show("POST /jobs (key=req-1)", create_job({"title": "Backend Engineer"}, key="req-1"))
show("POST /jobs retry (same key)", create_job({"title": "Backend Engineer"}, key="req-1"))
show("POST /jobs (no key)", create_job({"title": "Data Engineer"}))
show("POST /jobs (no key, retry)", create_job({"title": "Data Engineer"}))
show("POST /jobs (missing title)", create_job({}))
show("GET /jobs/1", get_job(1))
show("GET /jobs/99", get_job(99))
show("PUT /jobs/1", replace_job(1, {"title": "Senior Backend Engineer"}))
show("PUT /jobs/1 again", replace_job(1, {"title": "Senior Backend Engineer"}))
show("POST /jobs/1/approve", approve(1))
show("POST /jobs/1/approve again", approve(1))
show("DELETE /jobs/2", delete_job(2))
show("DELETE /jobs/2 again", delete_job(2))""",
        "line_notes": [
            "`Response` bundles what HTTP actually returns - status, headers, body - not just a payload.",
            "The idempotency store maps a client key to the first response; a retry returns it without creating a row.",
            "`Location` tells the client where the new resource lives - part of 201.",
            "A missing title is 422, a validation error, not 400: the JSON is well-formed.",
            "GET on a missing id is 404: the resource is absent, not the route.",
            "PUT replaces the whole resource, so repeating it produces the same state - idempotent.",
            "Approving twice is 409 Conflict: the request is valid but the current state forbids it.",
            "DELETE returns 204 with no body, then 404 on the retry - the effect is idempotent even when the status is not.",
        ],
        "expected_output": """POST /jobs (key=req-1)           201 Location=/jobs/1 {"id": 1, "status": "open", "title": "Backend Engineer"}
POST /jobs retry (same key)      201 Location=/jobs/1 {"id": 1, "status": "open", "title": "Backend Engineer"}
POST /jobs (no key)              201 Location=/jobs/2 {"id": 2, "status": "open", "title": "Data Engineer"}
POST /jobs (no key, retry)       201 Location=/jobs/3 {"id": 3, "status": "open", "title": "Data Engineer"}
POST /jobs (missing title)       422 {"detail": [{"loc": ["body", "title"], "msg": "Field required"}]}
GET /jobs/1                      200 {"id": 1, "status": "open", "title": "Backend Engineer"}
GET /jobs/99                     404 {"detail": "Job not found"}
PUT /jobs/1                      200 {"id": 1, "status": "open", "title": "Senior Backend Engineer"}
PUT /jobs/1 again                200 {"id": 1, "status": "open", "title": "Senior Backend Engineer"}
POST /jobs/1/approve             200 {"id": 1, "status": "approved", "title": "Senior Backend Engineer"}
POST /jobs/1/approve again       409 {"detail": "Already approved"}
DELETE /jobs/2                   204
DELETE /jobs/2 again             404 {"detail": "Job not found"}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A mobile client retries after a timeout and duplicate applications appear. First read "
            "the access log: two POSTs with the same payload and no idempotency key. The server is "
            "behaving correctly for POST - the client retried a non-idempotent operation. Fix it "
            "with a stable Idempotency-Key per logical request, stored with the response in the "
            "same transaction as the write, and return the stored response on replay. Then fix the "
            "second bug the incident exposes: the endpoint returned 200 with `{'error': ...}` on "
            "validation failure, so the client thought it succeeded. Return 422 or 409 and let the "
            "client decide. Prove it by replaying the same key (one row) and sending a different "
            "key with the same body (two rows)."
        ),
        "followups": [
            {
                "q": "PUT vs PATCH?",
                "a": "PUT replaces the representation: the client sends the whole resource and repeating it is idempotent. PATCH applies a partial update: smaller payload, but it is not guaranteed idempotent and needs a defined patch format such as JSON Merge Patch. Use PUT for full replace, PATCH for a few fields with a documented merge rule.",
            },
            {
                "q": "401 vs 403?",
                "a": "401 means no valid credentials were supplied and should include a WWW-Authenticate challenge. 403 means the caller is authenticated but not allowed. They are not interchangeable: a client may retry a 401 after logging in, but retrying a 403 is pointless.",
            },
            {
                "q": "Is DELETE idempotent if the second call returns 404?",
                "a": "Yes in effect on server state: after the first delete the resource is gone, and it stays gone. Idempotency is about the state transition, not the response. Some APIs return 204 consistently on retries, which is friendlier to clients; either way the state is the same.",
            },
            {
                "q": "Why idempotency keys instead of making POST idempotent?",
                "a": "POST means 'create', and the server chooses the id, so the client cannot express 'this is the same request' in the path. A client-generated key lets the server recognise a logical retry without changing the method's meaning. The key must be stored atomically with the effect, or the race reappears.",
            },
            {
                "q": "When is 422 better than 400?",
                "a": "400 when the request is malformed - bad JSON, wrong content type, invalid syntax; 422 when it is well-formed but semantically invalid - a missing required field, a score out of range, a business rule. FastAPI uses 422 for Pydantic validation errors. The important thing is consistency across endpoints.",
            },
        ],
        "spoken_answer": (
            "REST is a contract about resources and methods: nouns in the path, verbs as HTTP "
            "methods, and status codes that describe the outcome. GET is safe, PUT and DELETE are "
            "idempotent, POST is not - and clients, caches and retry libraries rely on that. My "
            "checklist for a new endpoint is: what is the resource, what is the success status, what "
            "are the failure statuses, and is a retry safe? If a POST creates something, I add an "
            "idempotency key stored with the write. I keep 401 and 403 distinct, use 201 with "
            "Location for creation, 204 for no content, 409 for state conflicts and 422 for semantic "
            "validation. And I return one consistent error shape, because a client cannot branch on "
            "a 200 that contains an error string."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py's job_detail raises HTTPException(404, 'Job not found'). Why 404 rather than 400 or a 200 with an empty page?",
                "a": "The route exists and the request is valid; the identified resource does not. 404 is the honest code and lets clients and tests branch on it. 400 would blame the request shape, and 200 with an empty page hides the failure from every machine client.",
            },
            {
                "q": "`_redirect` returns RedirectResponse(url, status_code=303) after form posts. Why 303 and not 302?",
                "a": "303 See Other tells the client to follow with a GET. After a POST that changed state, that prevents a refresh from re-submitting the form - the POST/Redirect/GET pattern. 302 is historically ambiguous and may preserve the method; 307 and 308 preserve it deliberately, the opposite of what you want here.",
            },
            {
                "q": "download returns 403 when the resolved path is outside the agent data directory. Why not 404?",
                "a": "The document exists but this caller may not read it, so 403 is semantically correct. 404 is a defensible alternative when you do not want to reveal existence. Either way the check must use the resolved path, not the raw id, to stop traversal.",
            },
            {
                "q": "app/api/main.py's access guard returns 403 for a missing or invalid remote token, not 401. Is that right?",
                "a": "Defensible but debatable. 401 usually means 'no valid credentials' and should carry a WWW-Authenticate challenge; 403 means 'authenticated but forbidden'. With an opaque shared token and no challenge flow, 403 is honest, though a client library expecting 401 may not retry correctly. The important part is the fail-closed default: remote access needs both ALLOW_REMOTE_UI=1 and a token.",
            },
            {
                "q": "The dashboard serves /jobs as HTML and /api/jobs as JSON from the same data. Is that REST?",
                "a": "Yes - the resource is jobs, and the representation differs by route: HTML for the dashboard, JSON for clients. REST is about resources and uniform methods, not about always returning JSON. The split keeps a browser-friendly page and a machine-friendly endpoint without two sources of truth.",
            },
        ],
        "exercise": (
            "Run the sequence. Then remove the idempotency key from the two create calls and observe "
            "the duplicate ids. Finally make approve return 404 for an unknown job and decide whether "
            "a second approve should be 409 or 200 - write down the argument for each."
        ),
        "common_errors": [
            "Using GET for state changes.",
            "Returning 200 with an error body.",
            "Treating 401 and 403 as interchangeable.",
            "Making POST retryable without an idempotency key.",
            "Leaking existence with 403 where 404 is safer.",
            "Inconsistent error shapes across endpoints.",
        ],
        "modifications": [
            "Add an ETag to GET and return 304 when If-None-Match matches.",
            "Make DELETE return 204 on the second call too and discuss the trade-off.",
            "Add pagination (limit/offset) with a total count and the right status for a bad limit.",
            "Version the API under /v1 and redirect old paths with 308.",
        ],
        "challenge": (
            "Design the HTTP surface for job applications: create, read, list with filters and "
            "pagination, update status, approve, and delete. For each endpoint give the method, "
            "path, success status, error statuses, and whether a retry is safe. Then explain where "
            "an idempotency key belongs and why."
        ),
        "interview": [
            {"q": "PUT, PATCH, POST - what is the difference?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which status code for which failure?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a retried POST safe?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-pydantic": {
        "depth": "full",
        "intro": (
            "In one sentence: Pydantic turns a loose dict from the outside world into a typed, "
            "validated model at the boundary, so the rest of the code can trust its fields. This "
            "lesson covers the mechanism, the trade-offs, a runnable miniature validator, a real "
            "validation bug and the follow-ups."
        ),
        "what": (
            "Pydantic v2 is a validation and serialization library. You declare a model class with "
            "typed fields and constraints (Field), and constructing or `model_validate`-ing it "
            "either returns a fully typed object or raises ValidationError with per-field details. "
            "FastAPI uses it for request bodies, parameters, response models and settings."
        ),
        "why": (
            "Input is untrusted and JSON has almost no types. Without a boundary layer every "
            "handler re-checks the same things, misses one, and crashes deep inside business logic. "
            "A validated model makes the contract explicit, produces consistent 422 errors, and "
            "gives editors and type checkers real information. But validation is not authorization: "
            "a valid string can still be someone else's resource id."
        ),
        "where": [
            "FastAPI request and response bodies",
            "Configuration and environment parsing (pydantic-settings)",
            "LLM structured output before code consumes it",
            "CSV and JSON import pipelines",
            "Internal service contracts",
        ],
        "how": [
            "Declare fields with annotations: `title: str`, `score: int = Field(ge=0, le=100)`.",
            "On validation each field is coerced in lax mode ('87' -> 87) or checked strictly, then its constraints run.",
            "Missing required fields and, depending on model_config, extra fields are recorded as errors instead of raised one at a time.",
            "Validators (`field_validator`, `model_validator`) run after field validation for cross-field rules.",
            "`model_config = ConfigDict(extra='forbid', from_attributes=True, ...)` controls behaviour.",
            "`model_dump()` and `model_dump_json()` serialize; a FastAPI response_model filters what leaves the API.",
            "`ValidationError.errors()` yields `loc`, `msg`, `type` and `input`; FastAPI turns that into the 422 body.",
            "Use separate models per operation: JobCreate, JobUpdate (all optional) and JobRead (id and timestamps).",
        ],
        "tradeoffs": [
            "Coercion is convenient but surprising ('1' becomes 1); strict mode is predictable but noisier for clients.",
            "One model per resource is less code but leaks internal fields and makes required-on-create optional-on-update awkward; separate models cost duplication.",
            "extra='forbid' catches typos but breaks forward compatibility when clients send new fields; 'ignore' tolerates but hides mistakes.",
            "Boundary validation is cheap compared with a bad request reaching the database, but heavy validators on large payloads add latency.",
            "Models are mutable by default; frozen=True makes them safe to share but awkward to build incrementally.",
            "Response models prevent over-exposure but add serialization cost; from_attributes maps ORM rows without hand-written dicts.",
        ],
        "architecture": [
            "raw request -> JSON decode -> model_validate -> typed model -> handler -> response model -> serialization",
            "schema layer: create / update / read models",
            "validation layer: field constraints plus validators",
            "config: extra, strict, aliases, from_attributes",
            "error layer: ValidationError -> 422 detail list",
            "authorization layer: separate, after validation",
        ],
        "worked_example": (
            "A job import payload `{'url': 'not a url', 'title': 'QA', 'score': 130, 'admin': "
            "True}` fails four checks: URL scheme and host, title minimum length, score range, and "
            "the extra admin field. A valid payload with `'score': '87'` becomes 87 by coercion. In "
            "the demo the validator is hand-written to show the mechanics; Pydantic expresses the "
            "same checks declaratively and aggregates the same field-level errors."
        ),
        "skeleton": """from urllib.parse import urlparse

# TODO: url check, minimum length, range
# TODO: a schema mapping field -> (type, required, check)
# TODO: validate(payload) -> (clean, errors)
# TODO: print a valid result and every error for an invalid one
""",
        "implementation": """from urllib.parse import urlparse


def check_url(value):
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Input should be a valid URL")
    return value


def min_length(size):
    def check(value):
        if len(value) < size:
            raise ValueError(f"String should have at least {size} characters")
        return value
    return check


def between(low, high):
    def check(value):
        if not low <= value <= high:
            raise ValueError(f"Input should be between {low} and {high}")
        return value
    return check


JOB_SCHEMA = {
    "url": (str, True, check_url),
    "title": (str, True, min_length(3)),
    "score": (int, False, between(0, 100)),
}


def validate(payload, schema):
    clean, errors = {}, []
    for name, (kind, required, check) in schema.items():
        if name not in payload:
            if required:
                errors.append({"loc": ["body", name], "msg": "Field required", "type": "missing"})
            continue
        value = payload[name]
        if not isinstance(value, kind):
            try:
                value = kind(value)
            except (TypeError, ValueError):
                errors.append(
                    {"loc": ["body", name], "msg": f"Input should be a valid {kind.__name__}", "type": f"{kind.__name__}_type"}
                )
                continue
        try:
            value = check(value)
        except ValueError as exc:
            errors.append({"loc": ["body", name], "msg": str(exc), "type": "value_error"})
            continue
        clean[name] = value
    for name in payload:
        if name not in schema:
            errors.append({"loc": ["body", name], "msg": "Extra inputs are not permitted", "type": "extra_forbidden"})
    return clean, errors


good = {"url": "https://example.com/jobs/1", "title": "Backend Engineer", "score": "87"}
clean, errors = validate(good, JOB_SCHEMA)
print("valid:", clean, errors)

bad = {"url": "not a url", "title": "QA", "score": 130, "admin": True}
clean, errors = validate(bad, JOB_SCHEMA)
print("invalid:", clean)
for error in errors:
    print(f" - {'.'.join(error['loc'])}: {error['msg']} [{error['type']}]")""",
        "line_notes": [
            "`check_url` raises ValueError with a human message - Pydantic validators do the same and record msg/type.",
            "Constraint factories (`min_length`, `between`) mirror Field(min_length=..., ge=..., le=...).",
            "The schema is the model: field name, type, required flag and check - Pydantic's class body is this table.",
            "Coercion is tried only when the type is wrong, which is Pydantic's lax mode.",
            "Errors are collected, not raised on the first one, so the client sees every problem at once.",
            "Extras are rejected after the known fields - `extra='forbid'`.",
            "`clean` contains only validated values; the handler never sees the raw dict.",
        ],
        "expected_output": """valid: {'url': 'https://example.com/jobs/1', 'title': 'Backend Engineer', 'score': 87} []
invalid: {}
 - body.url: Input should be a valid URL [value_error]
 - body.title: String should have at least 3 characters [value_error]
 - body.score: Input should be between 0 and 100 [value_error]
 - body.admin: Extra inputs are not permitted [extra_forbidden]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A client sends `{'titel': 'Backend Engineer'}` and gets a 200 with an empty title in "
            "the database. The endpoint accepted a plain dict (or a model with extra='ignore'), so "
            "the typo was silently dropped and title defaulted to ''. Diagnose: log the raw body and "
            "the validated model side by side and assert required fields are present. Fix: a typed "
            "request model with extra='forbid', required fields without defaults, and a test that "
            "posts the typo and expects 422. Related traps: reusing the read model for create (id "
            "and timestamps become client-settable), mutating a validated model and assuming rules "
            "re-run (validation happens on construction, not attribute assignment unless "
            "validate_assignment=True), and trusting a validated job_id for authorization."
        ),
        "followups": [
            {
                "q": "Why separate create, update and read models?",
                "a": "Create has required fields and no id; update is all optional (or a dedicated patch model); read includes server fields and may hide internals. One model either makes id required on create or exposes it on read, and it tends to leak fields you never meant to return.",
            },
            {
                "q": "Does validation replace authorization?",
                "a": "No. Validation says the value is well-formed; authorization says this caller may act on that resource. A valid integer id can belong to someone else. Check ownership after validation, using the authenticated identity, never the id alone.",
            },
            {
                "q": "What does `model_config = ConfigDict(extra='forbid')` change?",
                "a": "Unknown fields become errors instead of being ignored. It catches typos, but older or newer clients that send extra fields will break - a real compatibility trade-off. Use 'forbid' for strict internal contracts and 'ignore' at tolerant public edges.",
            },
            {
                "q": "Why is a mutated model not revalidated?",
                "a": "Validation runs on construction or model_validate, not on attribute assignment by default. Enable validate_assignment=True or treat models as immutable (frozen=True). Otherwise constraints can be violated after the fact with no error.",
            },
            {
                "q": "Pydantic model vs dataclass - when?",
                "a": "Dataclasses are stdlib and lightweight, with no validation, coercion or serialization. Pydantic earns its dependency at boundaries - HTTP, config, LLM output - where untrusted data and detailed error reporting matter. Inside the core, a dataclass or a plain object is often enough.",
            },
        ],
        "spoken_answer": (
            "Pydantic is a boundary tool. I declare a model with typed fields and constraints, and "
            "validating a payload either gives me a typed object or a list of field errors. FastAPI "
            "wires that to request bodies and 422 responses, and response models keep internal "
            "fields from leaking out. The trade-offs are coercion versus strictness, one model "
            "versus separate create/update/read models, and forbidding extras versus tolerating "
            "forward-compatible clients. The mistakes I watch for are treating validation as "
            "authorization - a well-formed id can still be someone else's - and mutating a "
            "validated model while assuming the rules re-run. In my code I validate at the edge, "
            "then pass an immutable typed object inward."
        ),
        "project_drill": [
            {
                "q": "The be-validate-endpoint exercise in app/coach/content/coding.py uses Field(gt=0) and Field(min_length=3, max_length=5000). Why are those better than if-statements in the endpoint?",
                "a": "They are declarative, reusable and produce one consistent 422 with field locations before the handler runs. They also feed the OpenAPI schema, so clients see the constraints. The if-statement version repeats the rules, returns ad-hoc errors and can forget a case - and it cannot describe the contract.",
            },
            {
                "q": "app/coach/coding.py statically checks submitted code for `Field(` plus min/max length hints. What is that check worth?",
                "a": "It is a teaching hint, not proof: it can flag missing constraints, but it cannot know whether the model is actually used by the endpoint or whether the constraint is right. Only running the code with valid and invalid payloads proves it. Static hints and executed tests answer different questions.",
            },
            {
                "q": "app/api/routes.py declares required form fields with Form(...). What happens when one is missing, and what does the handler still have to do?",
                "a": "FastAPI validates the form before calling the handler and returns 422 with the field location, so the handler never sees a missing required value. The handler still does domain checks: does the row exist (404), is this transition allowed (409), is this caller allowed (403). Type validation is not the same as business validation.",
            },
            {
                "q": "app/domain/requirements.py defines its own Field dataclass. How is that different from Pydantic's Field, and why does the distinction matter?",
                "a": "Pydantic's Field configures a model field (constraints, defaults, metadata). The domain Field is a record: value, disclosure status and evidence for one extracted requirement. Same name, different job. It matters because `from pydantic import Field` and `from app.domain.requirements import Field` would silently shadow each other - always read the import.",
            },
            {
                "q": "app/config.py's Settings is a plain dataclass parsed from environment variables by hand. What would Pydantic or pydantic-settings add, and what does the dataclass miss now?",
                "a": "A dataclass gives structure but no validation: `int(os.environ.get('SMTP_PORT', '587'))` raises ValueError at startup for a bad value, and a typo in a variable name silently falls back to a default. Pydantic settings would validate types and ranges, aggregate errors, support aliases and .env loading, and give field-level messages. The dataclass is fine for a small local app; the trade-off is a dependency and a bit of magic.",
            },
        ],
        "exercise": (
            "Run the validator. Then add `'location': 'Remote'` as an optional constrained field to "
            "the schema and to both payloads. Finally make score required and observe how the error "
            "list changes."
        ),
        "common_errors": [
            "Using one model for every operation.",
            "Believing validation replaces authorization.",
            "Mutating a validated model and assuming revalidation.",
            "Using extra='ignore' and losing a typo'd field.",
            "Putting secrets in a response model and forgetting response_model.",
            "Doing database-dependent business rules in field validators.",
        ],
        "modifications": [
            "Make the model frozen and see which assignment fails.",
            "Switch the extra policy to ignore and rerun the invalid payload.",
            "Add a cross-field check: end must be after start.",
            "Serialize the clean model to JSON with a custom default.",
        ],
        "challenge": (
            "Design the schema layer for a job application API: create, update, read, and a list "
            "response with pagination. For each model list which fields are required, server-owned, "
            "and never returned. Then add one cross-field rule and decide whether it belongs in "
            "Pydantic, the service layer, or the database."
        ),
        "interview": [
            {"q": "Why validate at the boundary instead of inside the handler?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Create vs update vs read models - why separate them?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Does Pydantic validation make an endpoint secure?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-auth-jwt": {
        "depth": "full",
        "intro": (
            "In one sentence: a JWT is a signed, readable token that carries claims, so the server "
            "can verify who the caller is without a session lookup - as long as it verifies both the "
            "signature and the claims. This lesson covers the mechanism, the trade-offs, working "
            "code that breaks a token, a real auth bug and the follow-ups."
        ),
        "what": (
            "A JSON Web Token has three base64url parts: header, payload (claims), signature. The "
            "signature covers header.payload using HMAC (shared secret) or RSA/ECDSA (private key "
            "signs, public key verifies). It is signed, not encrypted: anyone can read the payload. "
            "Authentication proves identity; authorization decides what that identity may do."
        ),
        "why": (
            "APIs and distributed services must identify a caller on every request without a shared "
            "session store. A signed token is self-contained and verifiable, which scales. The same "
            "properties create the pitfalls: a readable payload invites secrets-in-token, stateless "
            "verification makes revocation hard, and skipping one check (exp, aud, alg) turns a "
            "token into an identity forgery."
        ),
        "where": [
            "API gateway or middleware on every request",
            "Browser sessions (cookie) versus mobile clients (bearer)",
            "Service-to-service calls",
            "CLI and automation tokens",
            "Password-reset and email-verification links (short-lived, single-use)",
        ],
        "how": [
            "The client proves identity (password, OAuth) over TLS.",
            "The server builds a header `{'alg': 'HS256', 'typ': 'JWT'}` and claims `{sub, role, iat, exp, aud, iss, jti}`.",
            "It base64url-encodes header and payload and signs header.payload with HMAC-SHA256 (or a private key).",
            "The client sends `Authorization: Bearer <token>` or an HttpOnly cookie.",
            "The server decodes the header, checks the algorithm against an allowlist, recomputes the signature and compares in constant time.",
            "It validates exp, nbf and iat with clock skew, plus aud, iss and required claims.",
            "Authorization then loads the resource and checks ownership or role - the token says who, not what they may touch.",
            "Short access token plus a longer refresh token, with rotation and a revocation path.",
        ],
        "tradeoffs": [
            "Stateless verification (fast, no session store) versus revocation (hard until expiry).",
            "localStorage (easy, XSS-readable) versus HttpOnly cookie (XSS-resistant, CSRF-exposed; SameSite mitigates).",
            "Long-lived tokens (fewer refreshes, more damage if stolen) versus short access plus refresh (more moving parts).",
            "HMAC (one shared secret with every verifier) versus asymmetric (public keys verify, the private key issues).",
            "Roles in claims (fast authorization) versus stale permissions after a change.",
            "Token size on every request versus a session id.",
        ],
        "architecture": [
            "client -> auth endpoint (verify credentials) -> token issuer (private key) -> client",
            "client -> API gateway or middleware -> verifier (alg, signature, claims) -> handler -> authorization check",
            "refresh endpoint -> rotation -> revocation store or session",
            "keys: signing key secret, verification keys distributed, rotation via kid",
        ],
        "worked_example": (
            "A token for sub=42, role=user, aud=job-agent, exp=1300 is signed at now=1000. Anyone "
            "who base64-decodes the payload can read it - so never put secrets there. Change role to "
            "admin and re-encode: the signature no longer matches and verification fails. Keep the "
            "signature but set exp in the past: verification fails on expiry. Send alg='none': the "
            "verifier rejects the algorithm before trusting anything. Verify with a rotated secret: "
            "bad signature. Each failure is one check in the verify path."
        ),
        "skeleton": """import base64
import hashlib
import hmac
import json

SECRET = b"demo-secret-not-for-production"

# TODO: base64url encode/decode helpers
# TODO: sign(payload) -> header.payload.signature
# TODO: verify(token) -> (payload, reason)
# TODO: tamper with the payload, expire a token, try alg=none
""",
        "implementation": """import base64
import hashlib
import hmac
import json

SECRET = b"demo-secret-not-for-production"
NOW = 1_000


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign(payload, secret=SECRET):
    header = {"alg": "HS256", "typ": "JWT"}
    parts = b64(json.dumps(header, sort_keys=True).encode()) + "." + b64(json.dumps(payload, sort_keys=True).encode())
    signature = hmac.new(secret, parts.encode(), hashlib.sha256).digest()
    return parts + "." + b64(signature)


def verify(token, secret=SECRET, now=NOW):
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except ValueError:
        return None, "malformed token"
    header = json.loads(unb64(header_b64))
    if header.get("alg") != "HS256":
        return None, "unexpected alg"
    signing_input = f"{header_b64}.{payload_b64}"
    expected = b64(hmac.new(secret, signing_input.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(expected, signature_b64):
        return None, "bad signature"
    payload = json.loads(unb64(payload_b64))
    if payload.get("exp", 0) <= now:
        return None, "expired"
    if payload.get("aud") != "job-agent":
        return None, "wrong audience"
    return payload, "ok"


token = sign({"sub": "42", "role": "user", "aud": "job-agent", "iat": NOW, "exp": NOW + 300})
print("claims (readable by anyone):", json.loads(unb64(token.split(".")[1])))
print("verify:", verify(token))

header_b64, payload_b64, signature_b64 = token.split(".")
tampered_claims = json.loads(unb64(payload_b64))
tampered_claims["role"] = "admin"
tampered = f"{header_b64}.{b64(json.dumps(tampered_claims, sort_keys=True).encode())}.{signature_b64}"
print("tampered role:", verify(tampered))

expired = sign({"sub": "42", "aud": "job-agent", "exp": NOW - 1})
print("expired:", verify(expired))

none_header = b64(json.dumps({"alg": "none", "typ": "JWT"}, sort_keys=True).encode())
none_token = f"{none_header}.{payload_b64}."
print("alg none:", verify(none_token))

print("wrong secret:", verify(token, secret=b"rotated-secret"))""",
        "line_notes": [
            "The demo secret stands in for a key from the environment; never commit a real one.",
            "`b64` strips '=' padding as JWT requires; `unb64` restores it before decoding.",
            "The header is data, not trusted input: verify checks alg before anything else.",
            "The signature covers the exact encoded header and payload, so any edit invalidates it.",
            "`hmac.compare_digest` avoids leaking how much of the signature matched.",
            "`exp` is checked after the signature: an attacker cannot extend it without the key.",
            "`aud` stops a token issued for another service from being accepted here.",
            "Tampering the payload without re-signing is the attack; 'bad signature' is the defence.",
        ],
        "expected_output": """claims (readable by anyone): {'aud': 'job-agent', 'exp': 1300, 'iat': 1000, 'role': 'user', 'sub': '42'}
verify: ({'aud': 'job-agent', 'exp': 1300, 'iat': 1000, 'role': 'user', 'sub': '42'}, 'ok')
tampered role: (None, 'bad signature')
expired: (None, 'expired')
alg none: (None, 'unexpected alg')
wrong secret: (None, 'bad signature')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A bug report says users see each other's data. The endpoint reads sub from the token "
            "but never verifies the signature - it just base64-decodes the payload. Reproduce: take "
            "your own token, decode the payload, change sub to another user, re-encode without "
            "signing, send it. If the server accepts it, the verify path is the bug. Check the other "
            "silent failures while you are there: exp not checked (tokens never expire), aud not "
            "checked (a token from another service works), the alg header trusted (none, or "
            "HMAC-with-public-key confusion), roles cached after a demotion, and the token in "
            "localStorage where XSS can read it. Fix centrally with one verify dependency used by "
            "every route, an algorithm allowlist, tests for tampered/expired/wrong-audience/none "
            "tokens, short expiry with refresh rotation, and a revocation path for logout. Log "
            "sub/jti, never the token."
        ),
        "followups": [
            {
                "q": "Is a JWT encrypted?",
                "a": "No - by default it is signed, so anyone can read the payload. JWE exists for encryption, but usually the right design is to keep only non-secret claims in a JWT and keep secrets server-side.",
            },
            {
                "q": "Where should a browser store it?",
                "a": "An HttpOnly, Secure, SameSite cookie is the safer default: XSS cannot read it, and SameSite plus an anti-CSRF token covers CSRF. localStorage is readable by any script on the page. Mobile and CLI clients use the OS keystore instead.",
            },
            {
                "q": "How do you revoke a JWT?",
                "a": "You cannot revoke a stateless token; you make it short-lived and keep refresh stateful: a denylist by jti, a session or token version in the database, or rotating refresh tokens you can revoke. Accept that an access token stays valid until it expires.",
            },
            {
                "q": "Which claims must you verify?",
                "a": "The signature with an allowlisted algorithm, exp with clock skew, nbf and iat if present, aud, iss, and any claim you authorize on (sub, scope). Decoding is not verifying.",
            },
            {
                "q": "JWT vs server-side session?",
                "a": "Sessions are revocable and small but need shared storage; JWTs scale statelessly but are hard to revoke and grow with claims. Many systems use both: a session id in a cookie, or a short JWT backed by a refresh session.",
            },
        ],
        "spoken_answer": (
            "A JWT is a signed token with a readable header, payload and a signature over both. I "
            "use it to carry identity and a few claims so each service can verify the caller "
            "without a session lookup - but I always verify the signature with an allowlisted "
            "algorithm, then exp, aud and iss, and then authorize the specific resource. The "
            "payload is not secret, so nothing sensitive goes in it. The trade-offs are stateless "
            "scaling versus revocation, localStorage versus HttpOnly cookies, and long-lived tokens "
            "versus short access plus refresh rotation. In the job agent I would keep the opaque "
            "shared token for the single-user dashboard, but any multi-user deployment needs real "
            "per-user tokens, short expiry and a revocation path."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py's access guard compares a shared token with `secrets.compare_digest`. Why is that better than `==`, and why is it not a JWT?",
                "a": "compare_digest is constant-time, so a timing attacker cannot learn the token one character at a time; == may return early on the first mismatch. It is not a JWT because there are no claims or signature to verify - it is an opaque shared secret checked on every request, revoked by changing the environment variable. That is simple and fine for one operator, but it does not scale to per-user identity or expiry.",
            },
            {
                "q": "The guard allows loopback clients and refuses everyone else unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN are set. Why does that layering matter?",
                "a": "The dashboard can approve applications and read personal documents, so the safe default is no network exposure at all. Authentication is the second layer, not the only one: an empty token fails closed instead of exposing everything on the LAN. Defence in depth means a missing environment variable is a denied request, not an open door.",
            },
            {
                "q": "After a query token is accepted, the guard sets a cookie with httponly=True and samesite='lax'. What does each flag buy, and what is missing?",
                "a": "HttpOnly keeps JavaScript from reading it, so XSS cannot exfiltrate the token; SameSite=lax blocks cross-site POSTs from carrying it, reducing CSRF while allowing top-level navigation. secure=True is missing because the UI runs on plain HTTP on localhost - setting it would stop the cookie from being sent there. On an HTTPS deployment Secure should be on.",
            },
            {
                "q": "The guard also accepts the token from `?token=`. Why is that risky, and how does the cookie exchange mitigate it?",
                "a": "Query strings end up in browser history, server logs, proxies and Referer headers, so a bearer token there leaks widely. The guard mitigates it by immediately exchanging the query token for an HttpOnly cookie, so later requests do not repeat it. The cleaner design is an Authorization header or a login form that sets the cookie directly; the query path is a pragmatic bootstrap.",
            },
            {
                "q": "app/integrations/gmail.py writes OAuth tokens to a JSON file with chmod 600 and an atomic replace. Why treat that file like a password, and what does app/config.py's secret_key default tell you?",
                "a": "A refresh token is a bearer credential: whoever reads it can act as the account until revoked. 0600 limits other users, the temp-then-replace avoids a half-written file, and losing it should mean re-consent, not a silent fallback. secret_key defaulting to 'change-me-in-your-own-env' is the same lesson in reverse: a default secret is a known secret, so any real signing or session use must override it via APP_SECRET_KEY in the environment.",
            },
        ],
        "exercise": (
            "Run the demo. Then change NOW to 1301 and re-run: which verification lines change? "
            "Finally add an iss claim ('job-agent') to the token and a check in verify, and try a "
            "token with the wrong issuer."
        ),
        "common_errors": [
            "Thinking a JWT is encrypted.",
            "Trusting the payload without verifying the signature.",
            "Trusting the alg header instead of an allowlist.",
            "Confusing authentication with authorization.",
            "Storing tokens in localStorage without considering XSS.",
            "Long-lived access tokens with no revocation plan.",
            "Logging the token itself.",
        ],
        "modifications": [
            "Add iss validation and an iat sanity check.",
            "Support a kid header and two secrets, then rotate.",
            "Return only sub and role from verify instead of the full payload.",
            "Wrap the token in a cookie-based flow and compare the CSRF story.",
        ],
        "challenge": (
            "Design auth for a job agent with a browser dashboard, a CLI and a mobile client. Decide "
            "where each gets its token, how refresh and revocation work, what is stored server-side, "
            "and what an attacker who steals each credential can do. Justify each choice with an "
            "expiry and a blast radius."
        ),
        "interview": [
            {"q": "Explain a JWT and its security pitfalls.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you revoke a token?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Authentication vs authorization in an API.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
