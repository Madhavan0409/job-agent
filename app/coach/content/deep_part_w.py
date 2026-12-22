"""Deep-topic batch W: Python foundations and backend essentials.

Hand-written lessons for topics that have no deep blueprint yet. Each entry
follows the schema in ``deep_topics``: prose, runnable code and the exact
output that code produces. The code is standard library only; nothing here
touches the network, the filesystem, subprocesses or user input.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "python-data-types": {
        "depth": "full",
        "intro": (
            "In one sentence: every value in Python is an object with a type, an identity and a "
            "value - the type decides what you can do to it, and the identity decides whether two "
            "names see the same object. This lesson shows the model on real values, the difference "
            "between == and is, what mutability really means, and the follow-ups an interviewer "
            "will ask."
        ),
        "what": (
            "Python's core built-in types are int, float, bool, str, list, tuple, set, dict and "
            "NoneType. A variable is a name bound to an object, not a typed box; the type belongs "
            "to the object, which is why one name can point at an int and later at a string. "
            "Mutable objects (list, dict, set, bytearray) can change in place; immutable ones "
            "(int, float, str, tuple, frozenset) cannot - though a tuple can contain mutable "
            "objects, so it is only shallowly immutable."
        ),
        "why": (
            "Almost every Python bug that is not a logic bug is a type or identity bug: comparing "
            "ids with is, mutating a list through an alias, assuming a tuple is deeply immutable, "
            "or expecting a float to be exact. Knowing the object model lets you predict behaviour "
            "instead of guessing, and it is the first thing an interviewer probes because every "
            "other topic rests on it."
        ),
        "where": [
            "Request payloads and JSON round-trips in an API",
            "ORM rows and dataclasses that carry domain values",
            "Cache keys and set membership checks",
            "Configuration values read from environment variables",
            "Parsing third-party feeds whose shapes vary",
        ],
        "how": [
            "Every expression produces an object; assignment binds a name to it.",
            "type(x) is the object's class; isinstance(x, T) also accepts subclasses, so bool passes as int.",
            "`==` asks the object's own equality; `is` compares identity. Use `is` only for singletons such as None.",
            "Immutable objects are never changed in place: `s.upper()` returns a new string.",
            "Mutable objects are shared through every alias: append through one name and the others see it.",
            "Hashability is the price of being a dict key or set member: the hash must not change while stored, so mutable containers are excluded.",
            "A tuple hashes only if every element hashes - a tuple containing a list raises TypeError.",
            "Floats are binary fractions: 0.1 + 0.2 is not exactly 0.3; use math.isclose or Decimal for money.",
            "Dicts keep insertion order, but order is not why you choose a dict - O(1) lookup is.",
        ],
        "tradeoffs": [
            "list vs tuple: a list is mutable and flexible; a tuple is hashable when its items are, smaller, and signals a fixed record.",
            "set vs list: a set gives O(1) membership and deduplication but loses order and demands hashable items.",
            "dict vs list of pairs: a dict gives key lookup; pairs keep duplicates and order for free.",
            "float vs Decimal: float is fast and native; Decimal is exact for money but slower and needs deliberate rounding.",
            "`is` vs `==`: `is` is exact and cheap but only meaningful for singletons; `==` asks the object's equality, which you can define.",
            "Dynamic typing is flexible; type hints and runtime validation (Pydantic) buy back safety at a cost.",
        ],
        "architecture": [
            "name -> object: the name lives in a namespace; the object lives on the heap with a reference count",
            "object -> type -> methods: attribute lookup goes through the type, not the instance",
            "container -> references: a list stores pointers to objects, never copies of them",
            "dict/set -> hash table: hash(key) picks a bucket, then equality resolves collisions",
        ],
        "worked_example": (
            "Of the nine values printed, only the list, set and dict are unhashable - exactly the "
            "mutable containers. `a == b` is True but `a is b` is False: two literals are two "
            "objects with equal values. After `alias = a; alias.append(3)`, a prints [1, 2, 3] - "
            "one object, two names. `pair = (1, [2]); pair[1].append(3)` prints (1, [2, 3]): the "
            "tuple's slots cannot be rebound, but the list inside it can change. 0.1 + 0.2 == 0.3 "
            "is False while the sum prints 0.30000000000000004. True is an int instance, so True + 1 "
            "is 2. And the dict prints ['b', 'a', 'c'] in insertion order, not sorted order."
        ),
        "skeleton": '''values = [42, 3.14, True, "text", [1, 2], (1, 2), {1, 2}, {"k": 1}, None]


def hashable(value):
    # TODO: hash() raises TypeError for unhashable objects
    ...


for value in values:
    print(type(value).__name__, hashable(value))

# TODO: show == vs is, then mutate through an alias
# TODO: show a tuple that contains a list
# TODO: show 0.1 + 0.2
# TODO: show that bool is a subclass of int
''',
        "implementation": '''values = [42, 3.14, True, "text", [1, 2], (1, 2), {1, 2}, {"k": 1}, None]


def hashable(value):
    try:
        hash(value)
    except TypeError:
        return False
    return True


print(f"{'type':10}hashable")
for value in values:
    print(f"{type(value).__name__:10}{hashable(value)}")

a = [1, 2]
b = [1, 2]
print("equal:", a == b, "same object:", a is b)
alias = a
alias.append(3)
print("after alias append:", a)

pair = (1, [2])
pair[1].append(3)
print("tuple with list:", pair)

print("float equality:", 0.1 + 0.2 == 0.3)
print("float sum:", 0.1 + 0.2)

text = "abc"
print("upper:", text.upper(), "original:", text)

print("bool is int:", isinstance(True, int), True + 1)
print("none identity:", None is None)
print("dict order:", list({"b": 1, "a": 2, "c": 3}))
''',
        "line_notes": [
            "`hashable` asks the object, not the type: hash() raises TypeError for a list, a set or a dict.",
            "`a == b` is True while `a is b` is False: equal values, different objects.",
            "`alias = a` copies the reference, so an append through either name is visible through both.",
            "The tuple's own slots are fixed, but `pair[1]` still points at a mutable list.",
            "`0.1 + 0.2` prints more digits than 0.3 because binary floats cannot represent those decimals exactly.",
            "`isinstance(True, int)` is True because bool subclasses int - which is also why True + 1 works.",
        ],
        "expected_output": """type      hashable
int       True
float     True
bool      True
str       True
list      False
tuple     True
set       False
dict      False
NoneType  True
equal: True same object: False
after alias append: [1, 2, 3]
tuple with list: (1, [2, 3])
float equality: False
float sum: 0.30000000000000004
upper: ABC original: abc
bool is int: True 2
none identity: True
dict order: ['b', 'a', 'c']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A scoring loop caches results with `cache[required_skills] = score`, where "
            "required_skills is a list, and the first call raises `TypeError: unhashable type: "
            "'list'`. Reproduce it in one line with `hash([1, 2])` before changing anything. The "
            "diagnosis is not that dicts are broken: a dict key must have a hash that never changes "
            "while it is stored, and a list can be mutated in place, so Python deliberately makes "
            "it unhashable. Fixes in order of preference: key by `tuple(required_skills)` when every "
            "item is hashable; key by `json.dumps(sorted(skills))` when order should not matter; key "
            "by `frozenset(skills)` when duplicates do not matter. Then add two tests: equal lists "
            "hit the same entry, and mutating the original list after insertion does not corrupt "
            "the stored key - the second one is exactly why the tuple copy matters."
        ),
        "followups": [
            {
                "q": "What is the difference between == and is?",
                "a": "`==` calls the objects' equality (__eq__) and can be overridden; `is` compares identity and cannot. Use `is` for None and private sentinels, `==` for values. Small ints and some strings are cached or interned, so `is` can accidentally be True for equal values - never rely on that.",
            },
            {
                "q": "Why can a tuple containing a list not be used as a dict key?",
                "a": "Hashing a tuple hashes each element, and a list is unhashable, so `hash((1, [2]))` raises TypeError. The tuple is only shallowly immutable: its slots are fixed but the list inside can change, which would change the hash while stored. Use a tuple of primitives, a frozenset, or a serialized string instead.",
            },
            {
                "q": "Why is 0.1 + 0.2 != 0.3, and what should you use instead?",
                "a": "Floats are binary64 fractions; 0.1, 0.2 and 0.3 have no exact binary representation, so the rounding error is visible. Use math.isclose(a, b) for physical quantities, Decimal for money with an explicit rounding mode, or integer paise/cents. Never compare floats with == when the values came from arithmetic.",
            },
            {
                "q": "Is Python statically typed?",
                "a": "No - it is dynamically typed, and strongly typed: names have no declared type, but objects do, and `'1' + 1` raises instead of coercing silently. Type hints are optional metadata checked by tools such as mypy, not by the interpreter at runtime, which is why boundary validation (Pydantic) still matters.",
            },
            {
                "q": "Why is bool a subclass of int, and what problem does that cause?",
                "a": "Historically bool was added after int and had to remain compatible, so True == 1 and False == 0. Consequences: `sum([True, True])` is 2, and `{True: 'a', 1: 'b'}` has one key because equal values share a hash. It is convenient for counting and surprising for type dispatch - check `type(x) is bool` when it matters.",
            },
        ],
        "spoken_answer": (
            "Everything in Python is an object with a type, an identity and a value, and a variable "
            "is just a name bound to one. The type belongs to the object, so a name can point at an "
            "int now and a string later. `==` compares values, `is` compares identity - I use `is` "
            "only for None and sentinels. Mutable objects are shared through aliases, which is why "
            "appending through one name changes what every other name sees, and why lists cannot be "
            "dict keys: their hash would change. Immutable does not mean deeply immutable - a tuple "
            "can hold a list. Floats are binary fractions, so I compare them with isclose or use "
            "Decimal for money. I reach for a set for membership, a dict for keyed lookup, a tuple "
            "for a fixed record and a list when I need to mutate."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py wraps every extracted value in a Field(value, status, evidence) instead of returning a plain value. Why?",
                "a": "Because None is already a legitimate value: 'not disclosed' must be distinguishable from 'disclosed as empty'. The status carries that distinction, evidence cites the text that justified it, and as_dict() converts date/datetime to isoformat because JSON cannot carry them. See app/domain/requirements.py.",
            },
            {
                "q": "app/discovery/jsonld.py `_is_job_posting` does `types = node_type if isinstance(node_type, list) else [node_type]`. Why normalise?",
                "a": "JSON-LD allows @type to be a single string or a list of types, so the code makes both shapes one type (a list) before `any(...)` - one code path instead of two. It is the classic lesson: normalise at the boundary, then reason about a single shape.",
            },
            {
                "q": "In `posting_to_dict`, why all the isinstance checks around company, salary and employmentType?",
                "a": "The source data is third-party JSON-LD: hiringOrganization can be a dict or a string, baseSalary.value can be a dict or a scalar, employmentType a list or a string. The checks branch per shape instead of assuming one, and every field is cleaned into a string (or a bool for `remote`, derived from jobLocationType == 'TELECOMMUTE').",
            },
            {
                "q": "app/apply/policy.py's AutomationDecision dataclass defaults requires_approval to True. Why is that the right default?",
                "a": "It is the safe default for an action that submits job applications: anything constructed without an explicit decision still needs a human. The only path that sets it False is the fully-checked automated branch. Dataclass defaults are part of the security design, not just convenience.",
            },
            {
                "q": "app/api/main.py defines LOCAL_HOSTS as a set. Why not a list?",
                "a": "Membership is checked on every request, and set membership is O(1) average instead of a linear scan; a set also makes duplicates impossible. With four entries the speed is irrelevant, but the intent - a small closed allow-list - is clearer.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add `(1, [2])` to values and predict what hashable "
            "returns before running - hash() raises TypeError inside the helper, so it returns "
            "False. Then try using that tuple as a dict key directly and read the error. Finally "
            "replace the float comparison with math.isclose and justify the tolerance you pick."
        ),
        "common_errors": [
            "Using `is` to compare numbers or strings",
            "Assuming a tuple is deeply immutable",
            "Using a mutable object as a dict key",
            "Comparing floats with `==`",
            "Thinking `type(x) == T` and `isinstance(x, T)` are equivalent",
        ],
        "modifications": [
            "Add a frozenset to values and explain why it is hashable while the set is not.",
            "Define a small class with __eq__ but no __hash__ and show what happens when it becomes a dict key.",
            "Show that JSON round-tripping turns a tuple into a list and integer keys into strings.",
        ],
        "challenge": (
            "Model one job record three ways - a dict, a dataclass and a NamedTuple - and decide "
            "which should be the cache key, which the JSON payload and which the mutable working "
            "object. Defend each choice with the object model."
        ),
        "interview": [
            {"q": "What is the difference between == and is?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a tuple with a list inside not hashable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is 0.1 + 0.2 != 0.3, and how do you handle money?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-comprehensions": {
        "depth": "full",
        "intro": (
            "In one sentence: a comprehension builds a collection from an iterable in one "
            "expression, and a generator expression yields items lazily instead of building the "
            "whole thing. This lesson covers the syntax order, when each is right, the traps, and "
            "the follow-ups."
        ),
        "what": (
            "List, set and dict comprehensions plus generator expressions, all following "
            "`[expr for item in iterable if condition]` with optional extra for clauses. A "
            "comprehension is an expression that returns a new container (or a generator); it is "
            "not a statement, and in Python 3 it has its own scope."
        ),
        "why": (
            "They replace the boilerplate of `out = []; for ...: out.append(...)` with one "
            "reviewable line, and they are usually faster because the interpreter appends without "
            "a method lookup. Generator expressions let a pipeline run in constant memory. But "
            "nesting them too far turns clear code into puzzle code, so knowing when not to use "
            "one matters as much as knowing the syntax."
        ),
        "where": [
            "Cleaning raw records before loading them into a DataFrame",
            "Extracting unique values (companies, tags, file extensions)",
            "Building lookup dicts from lists of objects",
            "Filtering and reshaping API responses",
            "Streaming a large file line by line with a generator",
        ],
        "how": [
            "Read left to right: the expression first, then each `for` clause, then its filter.",
            "The first `for` is the outer loop; later `for` clauses nest inside it.",
            "A dict comprehension puts `key: value` before the `for`; a set comprehension has no colon.",
            "Each filter runs before the expression for that item, so order multiple filters cheapest first.",
            "A generator expression is lazy and single-use: it yields on demand and is exhausted after one pass.",
            "Comprehensions have their own scope in Python 3: the loop variable does not leak.",
            "Side effects inside a comprehension hide intent - use a loop when you are doing, not building.",
        ],
        "tradeoffs": [
            "List comprehension: everything materialised, indexable, reusable; memory O(n).",
            "Generator expression: lazy and constant memory, but one-shot and slower per item.",
            "Set comprehension: dedupe and O(1) membership, but loses order and needs hashable items.",
            "Dict comprehension: keyed lookup, but a duplicate key silently overwrites - sometimes the point, sometimes a bug.",
            "Nested comprehensions can be faster than an append loop, but past two for clauses readability collapses.",
            "A comprehension with side effects is shorter than a loop and worse to review.",
        ],
        "architecture": [
            "iterable -> for clause -> filter -> expression -> container (or yield for a generator)",
            "[expr for a in A for b in B if cond] == for a in A: for b in B: if cond: append(expr)",
            "generator: the same pipeline, pulled one item at a time by next()",
            "scope: a hidden function frame in Python 3; loop names do not escape",
        ],
        "worked_example": (
            "The shortlist keeps only scores >= 80, so two of four titles survive. The set "
            "comprehension collapses three Acme rows into one company. The dict comprehension turns "
            "the list into a lookup table where a later duplicate title would win. `pairs` from two "
            "for clauses equals the explicit nested loop item for item - that equality is the best "
            "proof you understood the order. The generator yields 0, then the rest [1, 4, 9, 16], "
            "then []: it is an iterator that gets exhausted, not a list you can re-read. And the "
            "first-letter dict keeps only the last word per letter: 'avocado' overwrites 'apple'."
        ),
        "skeleton": '''jobs = [
    {"title": "Backend Engineer", "company": "Acme", "score": 82},
    {"title": "Data Analyst", "company": "Beta", "score": 61},
    {"title": "Python Developer", "company": "Acme", "score": 91},
    {"title": "ML Intern", "company": "Gamma", "score": 74},
]

shortlist = [...]   # TODO: titles with score >= 80
companies = {...}   # TODO: unique companies
scores = {...}      # TODO: title -> score

# TODO: two for clauses, then the equivalent nested loop
# TODO: a generator expression; consume it twice
# TODO: a dict comprehension where a duplicate key wins
''',
        "implementation": '''jobs = [
    {"title": "Backend Engineer", "company": "Acme", "score": 82},
    {"title": "Data Analyst", "company": "Beta", "score": 61},
    {"title": "Python Developer", "company": "Acme", "score": 91},
    {"title": "ML Intern", "company": "Gamma", "score": 74},
]

shortlist = [job["title"] for job in jobs if job["score"] >= 80]
print("shortlist:", shortlist)

companies = {job["company"] for job in jobs}
print("companies:", sorted(companies))

scores = {job["title"]: job["score"] for job in jobs}
print("scores:", scores)

pairs = [(x, y) for x in range(3) for y in range(2) if x != y]
print("pairs:", pairs)

loop_pairs = []
for x in range(3):
    for y in range(2):
        if x != y:
            loop_pairs.append((x, y))
print("same as loop:", loop_pairs == pairs)

squares = (n * n for n in range(5))
print("first:", next(squares))
print("rest:", list(squares))
print("exhausted:", list(squares))

words = ["apple", "avocado", "banana", "blueberry", "cherry"]
first_letter = {word[0]: word for word in words}
print("last wins:", first_letter)
''',
        "line_notes": [
            "The filter sits at the end of the list comprehension: keep the job only when score >= 80.",
            "A set comprehension has no colon; it deduplicates as it builds.",
            "`{job['title']: job['score'] ...}` is a dict comprehension - the expression is key: value.",
            "`pairs` and `loop_pairs` being equal shows the left-to-right nesting order of two for clauses.",
            "`next(squares)` consumes one item; `list(squares)` takes the rest; the second list is empty.",
            "In the first-letter dict, a later word with the same initial overwrites the earlier one.",
        ],
        "expected_output": """shortlist: ['Backend Engineer', 'Python Developer']
companies: ['Acme', 'Beta', 'Gamma']
scores: {'Backend Engineer': 82, 'Data Analyst': 61, 'Python Developer': 91, 'ML Intern': 74}
pairs: [(0, 1), (1, 0), (2, 0), (2, 1)]
same as loop: True
first: 0
rest: [1, 4, 9, 16]
exhausted: []
last wins: {'a': 'avocado', 'b': 'blueberry', 'c': 'cherry'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report builder does `rows = (clean(r) for r in raw)`, then `total = count(rows)`, "
            "then `for row in rows: render(row)` - and the table is empty. count() consumed the "
            "generator, so the loop has nothing left. Diagnose by printing `list(rows)` between the "
            "two steps: it is [] after the count. The fix is a contract decision, not a patch: if "
            "the data is needed twice, materialise it once (`rows = [clean(r) for r in raw]`) or "
            "build two independent generators from the re-iterable raw list. Do not silently call "
            "list() in one place and leave the other caller assuming laziness - that is how the same "
            "bug comes back. Add a test that iterates the result twice and asserts both passes see "
            "the same items."
        ),
        "followups": [
            {
                "q": "When is a generator expression better than a list comprehension?",
                "a": "When the whole collection is not needed: large or streamed data, a pipeline that feeds one consumer, or early exit with any()/all()/next(). Keep a list when you need len(), indexing, slicing or more than one pass. Memory is the usual reason; speed per item is usually better with a list.",
            },
            {
                "q": "What is the evaluation order of [f(x, y) for x in xs for y in ys if g(y)]?",
                "a": "x is the outer loop, y the inner one, left to right. For each pair, g(y) is evaluated first and f(x, y) only if it is true. That order is exactly the equivalent nested for loops, which is why writing the loop version is a good way to check a nested comprehension.",
            },
            {
                "q": "Can a comprehension build two lists at once?",
                "a": "No - one comprehension produces one container. Either write an explicit loop that appends to both, or build two comprehensions (which iterates twice), or produce tuples and zip them apart. If you need two outputs, the loop is usually the honest choice.",
            },
            {
                "q": "Does the loop variable leak after a comprehension?",
                "a": "Not in Python 3: a comprehension has its own scope, so `[x for x in range(3)]` followed by `print(x)` raises NameError. Python 2 leaked the variable - a favourite interview detail. A generator expression behaves the same way, and a plain for loop still leaks because it is not a separate scope.",
            },
            {
                "q": "Why is a dict comprehension with duplicate keys dangerous?",
                "a": "The last value silently wins, so an accidental duplicate (two jobs with the same title) drops data with no error. If duplicates are expected, aggregate them deliberately with a loop or itertools.groupby; if they are a bug, build the dict with an explicit check that raises. A comprehension cannot tell you which case you are in.",
            },
        ],
        "spoken_answer": (
            "A comprehension is one expression that builds a list, set or dict from an iterable: "
            "expression first, then for clauses left to right, then filters. Generator expressions "
            "share the pipeline but stay lazy and are single-use. I use list comprehensions when I "
            "need the result twice or by index, generators when the data is large or I might stop "
            "early, sets to deduplicate, and dicts to build a lookup. The traps are nesting past "
            "two for clauses, side effects, duplicate dict keys silently overwriting, and keeping a "
            "reference to a generator after something else consumed it. If it needs three levels or "
            "a comment per line, I write the loop instead."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py applies score caps with `min([raw, *[cap for cap, _message in caps]])`. Why a comprehension there?",
                "a": "Each cap is a (limit, reason) pair and the score must respect all of them at once: the inner comprehension extracts every limit, the star splices them next to raw, and min picks the binding one. The `_message` name documents that the reason is intentionally unused at that point - it is returned separately as notes.",
            },
            {
                "q": "app/recruitment/report.py builds grouped records with `field(default_factory=lambda: {g: [] for g in GROUPS})`. Why not a plain dict default?",
                "a": "A plain dict default would be created once and shared by every JobReport instance - the mutable-default bug - so appending to one report's group would leak into another. The lambda makes a fresh dict per instance, and the dict comprehension seeds every group with its own list. It is a comprehension inside a factory, which is why it looks dense.",
            },
            {
                "q": "app/domain/requirements.py filters preferred skills with `[s for s in explicit_preferred if s.lower() not in {r.lower() for r in required}]`. What is worth noticing?",
                "a": "The set comprehension sits in the condition, so it is rebuilt for every element of explicit_preferred. It is correct and fine at these sizes, but the set would normally be hoisted above the list comprehension: `needed = {r.lower() for r in required}`. That is the performance follow-up an interviewer would ask.",
            },
            {
                "q": "Why is `text_stems = {_stem(word) for word in ...}` a set comprehension in _phrase_present?",
                "a": "The next line tests each phrase word's stem for membership, many times. A set makes each test O(1) average and removes duplicates for free; a list would be O(n) per lookup and allow repeats. The comprehension expresses 'the distinct stems of the text' in one line.",
            },
            {
                "q": "app/recruitment/companies.py maps rows with `[AtsBoard(ats=row.ats_type, token=row.ats_token) for row in rows]`. Why not filter in the comprehension too?",
                "a": "Because the filtering and ordering belong to the database query that produced the rows - the comprehension only transforms a row into a dataclass. Doing selection in SQL uses indexes and keeps the Python simple; a comprehension with three conditions would duplicate query logic. Transform in Python, select in SQL.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then rewrite `pairs` with itertools.product and compare the "
            "factorisation. Then change the first-letter dict to keep the FIRST word per letter "
            "using an explicit loop, and explain why the comprehension cannot do that without an "
            "extra condition on the existing dict."
        ),
        "common_errors": [
            "Reusing a generator after it is exhausted",
            "Nesting more than two for clauses",
            "Putting side effects inside a comprehension",
            "Expecting a dict comprehension to keep duplicate keys",
            "Assuming the loop variable leaks (it does not in Python 3)",
        ],
        "modifications": [
            "Replace the generator with a list and show what changes for the `exhausted` line.",
            "Add a third for clause and decide whether it is still reviewable.",
            "Invert scores with a dict comprehension and note when two titles would collide.",
        ],
        "challenge": (
            "Given a list of raw job dicts, build a shortlist of unique companies with their best "
            "score twice: once with a loop and an explicit max, once with comprehensions. Prove the "
            "outputs agree, then argue which version you would keep in review."
        ),
        "interview": [
            {"q": "List comprehension vs generator expression - when each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the evaluation order of multiple for clauses and filters?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why did my generator produce nothing the second time?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-modules-packages": {
        "depth": "full",
        "intro": (
            "In one sentence: an import runs a module's body once, caches the module object in "
            "sys.modules, and binds names in the importing namespace - so understanding imports is "
            "understanding what runs when and what is shared. This lesson shows the cache, the "
            "binding difference, the __main__ guard and the follow-ups."
        ),
        "what": (
            "A module is a .py file (or any object registered in sys.modules); a package is a "
            "directory with an __init__.py and submodules. `import x` binds the module object, "
            "`from x import y` binds an attribute of it. Imports are cached by module name, so the "
            "module body executes once per process."
        ),
        "why": (
            "Import mistakes produce the confusing failures: 'cannot import name' from a circular "
            "import, tests that pass alone and fail together because of import-time state, or a "
            "script that works from the repo root and fails from anywhere else. The rules are "
            "simple, and knowing them exactly saves hours of guessing."
        ),
        "where": [
            "FastAPI apps split into api, domain and db layers",
            "Shared core packages imported by several services",
            "CLI entry points such as `python -m app.cli`",
            "Plugin folders that register themselves on import",
            "Tests that monkeypatch module attributes",
        ],
        "how": [
            "The importer checks sys.modules first; on a hit it reuses the object and runs nothing.",
            "On a miss it finds the file via sys.path, creates the module object and executes the body top to bottom.",
            "The module is registered only after the body finishes - which is why a cyclic import sees a half-built module.",
            "`import x` binds x (the module); `from x import y` binds the current value of x.y.",
            "Rebinding x.y later does not update names already imported with from-import.",
            "`if __name__ == '__main__'` separates script behaviour from library behaviour: '__main__' when run directly, the module name when imported.",
            "A package runs __init__.py on first import; keep it light to avoid import-time side effects.",
            "Absolute imports name the full path from the project root; relative imports are for inside a package.",
            "`python -m package.module` runs it with package context and the current directory on sys.path; `python package/module.py` runs it as __main__ with package/ on sys.path.",
        ],
        "tradeoffs": [
            "Convenience imports in __init__.py give a nice public API but lengthen every import and can create cycles.",
            "Lazy imports inside a function break a cycle but hide a dependency; restructure first.",
            "Module-level singletons (settings, engines) are convenient but shared by every test; lru_cache plus cache_clear is the pragmatic middle.",
            "From-imports read better but capture a value at import time; module imports always see the latest attribute.",
            "Many small modules are testable but add navigation cost; few large modules are easy to find but hard to review.",
            "Dynamic plugin discovery scales without edits but makes failures runtime - a broken plugin must raise, not vanish.",
        ],
        "architecture": [
            "sys.path -> finder -> loader -> module object -> sys.modules[name]",
            "package: dir/__init__.py + submodules; importing pkg.sub runs pkg then pkg.sub",
            "import graph should point inward: api -> domain -> db, never domain -> api",
            "entry points: `python -m app.cli`, `uvicorn app.api.main:app`",
        ],
        "worked_example": (
            "The module body prints once even though it is imported twice: the second import is a "
            "sys.modules hit. `lesson_module_demo is again` is True because both names point at the "
            "same object. `from lesson_module_demo import value` copied 1 at that moment; after "
            "`lesson_module_demo.value = 2` the module attribute prints 2 while the local name still "
            "prints 1. Finally __name__ prints '__main__' because the file is run directly, so the "
            "guard calls main(); imported, the guard would be False and only the definitions would "
            "run."
        ),
        "skeleton": '''import sys
import types

# TODO: create a module object and register it in sys.modules
# TODO: import it twice and show it is the same object
# TODO: from-import a name, then change the module attribute
# TODO: show the __main__ guard
''',
        "implementation": '''import sys
import types

source = "print('module body runs once')\\nvalue = 1"
demo = types.ModuleType("lesson_module_demo")
exec(compile(source, "lesson_module_demo.py", "exec"), demo.__dict__)
sys.modules["lesson_module_demo"] = demo

import lesson_module_demo
import lesson_module_demo as again

print("same module object:", lesson_module_demo is again)
print("cached in sys.modules:", sys.modules["lesson_module_demo"] is lesson_module_demo)

from lesson_module_demo import value

lesson_module_demo.value = 2
print("module attribute:", lesson_module_demo.value)
print("from-import binding:", value)

print("module __name__:", demo.__name__)


def entry_point(name):
    return "script behaviour" if name == "__main__" else "library behaviour"


print("imported:", entry_point(demo.__name__))
print("run directly:", entry_point("__main__"))
del sys.modules["lesson_module_demo"]
''',
        "line_notes": [
            "exec(compile(source, ...), demo.__dict__) runs the body into the module's own namespace - exactly what the import machinery does.",
            "Registering in sys.modules before importing is what makes the second import a cache hit.",
            "`import lesson_module_demo as again` rebinds the same object, not a copy.",
            "`from lesson_module_demo import value` copies the reference at import time.",
            "Changing the module attribute afterwards is visible through the module, not through the copied name.",
            "__name__ is '__main__' only for the directly executed file, which is what the guard tests.",
        ],
        "expected_output": """module body runs once
same module object: True
cached in sys.modules: True
module attribute: 2
from-import binding: 1
module __name__: lesson_module_demo
imported: library behaviour
run directly: script behaviour""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Running `python app/cli.py` raises `ModuleNotFoundError: No module named 'app'`, while "
            "`python -m app.cli` works. Why: executing a file puts that file's directory (app/) on "
            "sys.path - not the repository root - so `import app.config` has no parent package to "
            "find. Diagnose by printing sys.path and __name__ at the top of the file: you will see "
            "app/ instead of the root, and __main__ instead of app.cli. The fix is not a sys.path "
            "hack: run it as a module (`python -m app.cli`) or install the project (`pip install "
            "-e .`). Then document the invocation and add a smoke test, because this bug always "
            "comes back the moment someone runs the file directly."
        ),
        "followups": [
            {
                "q": "What happens if you import a module twice?",
                "a": "The second import is a sys.modules cache hit: the body does not run and you get the same object. That is why module-level state persists between imports. importlib.reload(module) re-executes the body, but existing from-imported names keep pointing at the old objects, so reload is a development tool, not a fix.",
            },
            {
                "q": "Why is `if __name__ == '__main__'` needed?",
                "a": "Because a module can be both a library and a script. When executed directly, __name__ is '__main__' and the block runs; when imported by tests or another module, it is the module's dotted name and the block is skipped. Without it, importing a CLI or a server would start it.",
            },
            {
                "q": "How do you debug a circular import?",
                "a": "Read the traceback: it names the module being imported and the partially initialised module it fails in. Then find the top-level import edge that closes the cycle. The usual fix is to move the shared names into a third module that both import, or to restructure responsibilities; a local import inside a function breaks the cycle but hides it, so it is the last resort, not the first.",
            },
            {
                "q": "What is the difference between `python app/cli.py` and `python -m app.cli`?",
                "a": "The first runs the file as __main__ with app/ as sys.path[0], so absolute imports of the parent package fail and relative imports have no package. The second finds the package from the current directory, sets __package__, and runs the module inside it. Use -m for anything that imports the project.",
            },
            {
                "q": "Why is get_settings wrapped in lru_cache, and how do tests reset it?",
                "a": "It reads YAML and environment variables once and returns the same Settings object to every caller - a process-wide singleton that is cheap and consistent. The cost is that environment changes are invisible afterwards, so tests call get_settings.cache_clear() after monkeypatching (tests/test_integrations.py does exactly that).",
            },
        ],
        "spoken_answer": (
            "An import finds a file through sys.path, executes the module body once, and stores the "
            "module object in sys.modules; later imports reuse it. `import x` gives you the module, "
            "`from x import y` gives you the object y at that moment - rebinding x.y later does not "
            "update your local name. Packages are directories with __init__.py, and __init__ runs "
            "on first import, so it should stay light. The __main__ guard separates script and "
            "library behaviour. Circular imports usually mean responsibilities are tangled, not "
            "that Python is broken. And running a file directly puts its folder on sys.path, which "
            "is why `python -m package.module` is the reliable entry point."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/__init__.py imports every authored content module and aggregates TOPICS. Why that structure?",
                "a": "It is a registry package: each track owns its module with TOPICS and QUESTIONS, and __init__ is the only place that knows them all. Callers import one package and get a combined list. The extended track merge shows the trade-off - a dict merge keeps authored modules extended instead of replaced - while the package stays the public API.",
            },
            {
                "q": "At the bottom of deep_topics.py, why import the deep_part_* modules with importlib inside a loop instead of listing them at the top?",
                "a": "Each batch is written and verified independently, and the glob picks up whatever exists. The comment states the contract: a missing batch is simply not merged, but a broken one raises instead of being silently ignored. The placement after DEEP_BLUEPRINTS also lets each merged module assume the base dict exists. It is plugin discovery with an explicit failure policy.",
            },
            {
                "q": "app/config.py caches get_settings with lru_cache(maxsize=1). What are the consequences?",
                "a": "Every caller gets the same Settings object per process - cheap and consistent, and shared mutations are visible everywhere. Tests must call get_settings.cache_clear() after changing environment variables (as tests/test_integrations.py does) or they see stale values. It is a module-level singleton expressed with a decorator instead of a global variable.",
            },
            {
                "q": "app/api/main.py ends with `app = create_app()`. What does importing that module actually do?",
                "a": "It builds the FastAPI application at import time: registers middleware, mounts static directories and includes both routers. That is why uvicorn can be given the import string 'app.api.main:app' (app/server.py) - the server imports the module and takes the attribute. It also means importing the module has side effects, which is acceptable for an entry point but would be wrong for a library module.",
            },
            {
                "q": "app/__init__.py is empty. Why does the package need it?",
                "a": "It marks a regular package so `app.api.routes` resolves as a package path and the package can be imported by name from the project root. Namespace packages can omit it in Python 3, but the explicit marker keeps the intent obvious and avoids depending on sys.path layout. Subpackage __init__ files are empty for the same reason.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then create a second in-memory module that imports the first "
            "from its body, and show that importing the first again re-runs neither. Finally switch "
            "the from-import to a plain module import and show that it now sees the updated value."
        ),
        "common_errors": [
            "Relying on the current working directory for imports",
            "Import-time side effects (opening files, starting clients)",
            "Fixing circular imports with local imports instead of restructuring",
            "Assuming a from-import updates when the module attribute changes",
            "Running a project file directly instead of with -m",
        ],
        "modifications": [
            "Move the module body print into a function and call it from the guard; observe when it runs.",
            "Simulate a circular import with two in-memory modules that import each other and read the error.",
            "Use importlib.reload(demo) and show that an existing from-imported name does not update.",
        ],
        "challenge": (
            "Sketch the import graph of this repository's app package (api, coach, domain, db) and "
            "mark any edge that points outward from domain. Justify one restructuring with the "
            "dependency direction you find."
        ),
        "interview": [
            {"q": "What happens when a module is imported twice?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does `python app/cli.py` fail where `python -m app.cli` works?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you resolve a circular import?", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-recursion": {
        "depth": "full",
        "intro": (
            "In one sentence: recursion solves a problem by calling the same function on a smaller "
            "input, with a base case that stops it and a combination step that builds the answer. "
            "This lesson covers the mechanics, the call-count cost, memoisation, tree walks, the "
            "stack limit and the follow-ups."
        ),
        "what": (
            "A recursive function calls itself on a subproblem strictly smaller than its input, "
            "until a base case returns without recursing. Every call pushes a frame holding its "
            "arguments, locals and return address; returning pops it. Python caps the depth (about "
            "1000 by default) because the interpreter stack is finite, and exceeding it raises "
            "RecursionError."
        ),
        "why": (
            "Trees, nested documents, divide-and-conquer and backtracking are naturally recursive, "
            "and an interviewer expects you to state the base case, the recurrence and the "
            "complexity - including stack space - before writing code. But naive recursion can be "
            "exponential, and deep recursion crashes; knowing when to memoise or switch to an "
            "explicit stack is the real skill."
        ),
        "where": [
            "Walking JSON or nested dicts and lists",
            "Filesystem trees and org charts",
            "Merge sort, quicksort and divide-and-conquer",
            "Parsers and expression trees",
            "Backtracking: permutations, subsets, graph search",
        ],
        "how": [
            "Identify the base case: the smallest input you can answer directly.",
            "Identify the recursive case: solve a strictly smaller subproblem and combine the results.",
            "Prove progress: every call must move toward the base case, or it loops until the stack dies.",
            "Read the call stack: each frame keeps its locals until it returns.",
            "Count calls to see the cost: naive fib(10) calls itself 177 times.",
            "Memoise overlapping subproblems: cache by argument; fib_memo(10) needs only 19 calls.",
            "For nested containers, recurse on dict values and list items and count a leaf when the value is not a container.",
            "Convert to an explicit stack when the depth is data-driven and may exceed the limit.",
        ],
        "tradeoffs": [
            "Clarity vs depth: recursion mirrors the problem; a loop or stack is safer for deep data.",
            "Memoisation trades O(n) memory for exponential time savings, but only when subproblems repeat.",
            "Global cache vs lru_cache vs a passed-in dict: shared and leaky vs local and testable.",
            "Recursion vs iteration: iteration avoids the stack limit but you manage the state yourself.",
            "Tail recursion is not optimised in CPython, so tail-recursive style buys nothing.",
            "A helper closure keeps the public signature clean but hides parameters; an explicit helper is easier to debug.",
        ],
        "architecture": [
            "call -> push frame (arguments, locals, return address) -> recurse -> pop frame -> combine",
            "base case returns directly; recursive case makes one or more self-calls",
            "memo: dict keyed by arguments -> result; check before computing, store after",
            "tree walk: node -> children -> leaf predicate",
        ],
        "worked_example": (
            "factorial(5) multiplies 5*4*3*2*1 and returns 120. Naive fib(10) returns 55 but makes "
            "177 calls because fib(8) is recomputed many times; fib_memo(10) returns the same 55 in "
            "19 calls by caching each n once. count_leaves sees the outer dict, then its values: "
            "'Job' is a leaf, the nested dict contributes two skills and one list, and the dict "
            "inside the list contributes its integer - 4 leaves total. depth(10) returns 10, while "
            "asking for more than the recursion limit raises RecursionError, which the code catches "
            "instead of crashing."
        ),
        "skeleton": '''import sys

# TODO: factorial with a base case
# TODO: naive fib with a call counter
# TODO: memoised fib with a cache dict
# TODO: count leaves of a nested dict/list
# TODO: catch RecursionError when the depth exceeds sys.getrecursionlimit()
''',
        "implementation": '''import sys


def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)


print("factorial(5):", factorial(5))

calls = 0


def fib(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


print("fib(10):", fib(10), "calls:", calls)

memo_calls = 0
cache = {}


def fib_memo(n):
    global memo_calls
    memo_calls += 1
    if n in cache:
        return cache[n]
    result = n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)
    cache[n] = result
    return result


print("fib_memo(10):", fib_memo(10), "calls:", memo_calls)

document = {"title": "Job", "requirements": {"skills": ["Python", "SQL"], "items": [{"years": 2}]}}


def count_leaves(node):
    if isinstance(node, dict):
        return sum(count_leaves(value) for value in node.values())
    if isinstance(node, list):
        return sum(count_leaves(value) for value in node)
    return 1


print("leaves:", count_leaves(document))


def depth(n):
    if n == 0:
        return 0
    return 1 + depth(n - 1)


print("depth(10):", depth(10))
try:
    depth(sys.getrecursionlimit() + 10)
except RecursionError:
    print("too deep: RecursionError")
''',
        "line_notes": [
            "The base case `n <= 1` returns without recursing; without it the chain never stops.",
            "`n * factorial(n - 1)` shrinks the argument by one on every call.",
            "The `global calls` counter makes the exponential call count visible.",
            "The memo dict is checked before computing and filled after - the order matters.",
            "count_leaves dispatches on type and sums recursive results; anything that is not a container is a leaf.",
            "The try/except turns the stack limit into a printed fact instead of a crashed lesson.",
        ],
        "expected_output": """factorial(5): 120
fib(10): 55 calls: 177
fib_memo(10): 55 calls: 19
leaves: 4
depth(10): 10
too deep: RecursionError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A flattener `def walk(node): for child in node.values(): walk(child)` never returns "
            "on a dict that contains itself (`data['self'] = data`), ending in RecursionError. JSON "
            "cannot express a cycle, but Python objects can, and ORM relationships often do. "
            "Diagnose by printing id(node) on entry: the same id repeats. Fix with a `seen` set of "
            "ids for containers on the current path, or a depth cap that raises with the path. Then "
            "decide the semantics: a path-based guard still counts a shared subtree twice (correct "
            "for leaf counts), while a global seen set visits it once (correct for graph reachability) "
            "- pick one deliberately and add a cyclic test and a diamond-shaped DAG test."
        ),
        "followups": [
            {
                "q": "How do you convert a recursive tree walk to an explicit stack?",
                "a": "Keep `stack = [root]` and pop while it is non-empty: process the node, push its children. Push children reversed for pre-order left-to-right. For post-order, push (node, visited) markers and process on the second pop. The stack version has the same complexity but no interpreter depth limit, and it is easier to pause or debug.",
            },
            {
                "q": "Why does Python have a recursion limit?",
                "a": "Because the interpreter stack is finite: unbounded recursion would exhaust memory or crash the process. RecursionError is the controlled failure. sys.setrecursionlimit raises the cap but not the underlying stack, so setting it too high can crash instead of raising - it is a workaround, not a fix.",
            },
            {
                "q": "Memoisation vs tabulation?",
                "a": "Memoisation is top-down: keep the recursion and cache results, so only reachable subproblems are computed. Tabulation is bottom-up: fill a table in dependency order, which avoids the call stack and lets you drop old rows for space. Both need overlapping subproblems and optimal substructure; choose by whether the natural recurrence is easier to write top-down or to iterate bottom-up.",
            },
            {
                "q": "What is tail recursion, and does Python optimise it?",
                "a": "A call is tail-recursive when it is the last operation of the function, so its frame could be reused. CPython does not do tail-call optimisation, so depth still grows and the limit still applies. Schemes and some other languages do optimise it; in Python you rewrite as a loop.",
            },
            {
                "q": "How do you state the complexity of a recursive function?",
                "a": "Write the recurrence, for example T(n) = 2T(n/2) + O(n) for merge sort, then solve it by expansion or the Master theorem. Include space: stack depth times frame size, plus memo storage. For fib the naive recurrence is T(n) = T(n-1) + T(n-2), which is exponential, while memoised it becomes O(n) states each O(1).",
            },
        ],
        "spoken_answer": (
            "Recursion is a function that solves a smaller version of its own problem until a base "
            "case stops it. I always state three things first: the base case, the progress - every "
            "call must shrink toward it - and the combination step. The cost comes from the "
            "recurrence: naive fib is exponential because it recomputes subproblems, and a memo "
            "dict makes it linear. Each call is a frame on the stack, so depth is bounded by the "
            "recursion limit; for data-driven depth I use an explicit stack instead. For nested "
            "documents I recurse on dicts and lists and count a leaf otherwise, and if cycles are "
            "possible I guard with a seen set. Python does not optimise tail calls, so I never rely "
            "on that."
        ),
        "project_drill": [
            {
                "q": "app/discovery/jsonld.py `_iter_nodes` is a recursive generator. Why recursion here?",
                "a": "JSON-LD nests arbitrarily through lists, @graph, itemListElement and mainEntity, and the depth is unknown in advance - recursion matches the shape, and `yield from` forwards children so the caller sees one flat stream without building a list. It is exactly the case where recursion is the clearest option, with the caveat that the depth is attacker-influenced.",
            },
            {
                "q": "app/coach/content/__init__.py validate() uses a nested visit(slug) for the prerequisite graph. What makes it terminate?",
                "a": "The visiting/visited sets: a slug already visited returns True immediately (the base case), and a slug on the current path returns False, which is reported as a prerequisite cycle. Without those sets, a cycle in the prerequisite data would recurse forever. It is recursion over a graph with explicit state, not over a tree.",
            },
            {
                "q": "app/integrations/gmail.py message_body uses a nested walk(part). Why is recursion natural for MIME?",
                "a": "A MIME message is a tree: each part may contain child parts, and only leaves carry body data. walk collects text/plain and text/html from any depth, then the caller joins them. The depth is small in practice, but it is still untrusted email structure - the recursion has no explicit depth cap, which is worth knowing when you reason about hostile input.",
            },
            {
                "q": "This repo never calls sys.setrecursionlimit in app code. Why is that the right default?",
                "a": "Raising the limit does not add stack; it just moves the crash from a controlled RecursionError to a possible hard crash. The code instead keeps the recursive paths over data that is shallow or bounded, and the lessons mention setrecursionlimit only as a workaround. Deeper structures should be walked iteratively.",
            },
            {
                "q": "Where would an explicit stack be better in this codebase?",
                "a": "Any walk over user-supplied nesting where depth is not bounded: _iter_nodes on a hostile JSON-LD page, or message_body on a deeply nested MIME message. The recursive versions are shorter and correct for normal input; an iterative rewrite is the defensive choice when the input comes from outside. That is the trade-off: clarity now vs a stack limit later.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the memo dict and time fib(30) against fib_memo(30) "
            "with time.perf_counter. Finally rewrite count_leaves with an explicit stack and prove "
            "both versions agree on the document."
        ),
        "common_errors": [
            "No base case, or a base case that is never reached",
            "Recursing without shrinking the input",
            "Assuming Python optimises tail recursion",
            "Forgetting stack space in the complexity",
            "Recomputing overlapping subproblems without a memo",
        ],
        "modifications": [
            "Add functools.lru_cache to fib and compare cache_info() hits instead of the global counter.",
            "Make count_leaves handle tuples as containers too.",
            "Raise the recursion limit locally and explain - or demonstrate - why that is not a fix.",
        ],
        "challenge": (
            "Write an iterative iter_nodes for JSON-LD and prove it yields exactly the same nodes "
            "in the same order as the recursive generator in app/discovery/jsonld.py."
        ),
        "interview": [
            {"q": "Explain the recursion limit and when you would avoid recursion.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Memoisation vs tabulation - give a problem for each.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Convert this recursive tree walk to an explicit stack.", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-oauth-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: OAuth 2.0 lets a user grant an app scoped, revocable access to a "
            "resource without handing over their password, and OIDC adds an identity layer on top. "
            "This lesson follows an authorization-code + PKCE flow step by step, then covers scopes, "
            "refresh tokens, the trade-offs and the follow-ups."
        ),
        "what": (
            "OAuth is a delegated authorization framework: the client obtains an access token from "
            "an authorization server, scoped to permissions the resource owner approved. OIDC is an "
            "identity layer on OAuth that adds an ID token describing who the user is. The "
            "authorization-code flow with PKCE is the default for user-facing apps; client "
            "credentials is for machine-to-machine; device code is for input-constrained devices."
        ),
        "why": (
            "Because it is how 'Sign in with Google' and every third-party integration works, and "
            "because getting it wrong leaks tokens: a client secret in a frontend, a missing state "
            "check (login CSRF), a redirect URI that can be changed, or a refresh token stored where "
            "any script can read it. Interviewers want the flow, the threat each parameter stops, "
            "and the difference between authorization and authentication."
        ),
        "where": [
            "Sign in with Google or GitHub (OIDC)",
            "A backend service calling another API (client credentials)",
            "CLI tools and smart TVs (device code)",
            "Connecting a mailbox or calendar to a dashboard",
            "Any 'connect your account' integration page",
        ],
        "how": [
            "The client generates a high-entropy code_verifier and its S256 challenge: base64url(sha256(verifier)) without padding.",
            "It redirects the browser to the authorization endpoint with client_id, the exact redirect_uri, scope, state and code_challenge.",
            "The user authenticates at the provider and consents to the scopes - the client never sees the password.",
            "The provider redirects back to the registered URI with a short-lived code and the same state.",
            "The client checks that state matches what it stored and has not expired (CSRF and callback correlation).",
            "The client exchanges code + verifier at the token endpoint over TLS; the provider checks sha256(verifier) against the stored challenge.",
            "The response carries a short-lived access token, often a refresh token and, for OIDC, an ID token.",
            "The client calls the resource API with `Authorization: Bearer <access token>`; the API validates it and checks scopes.",
            "When the access token expires, the refresh token obtains a new one; revoking the refresh token ends the grant.",
        ],
        "tradeoffs": [
            "Authorization code + PKCE: most secure for user-facing apps, but more round trips and state to store.",
            "Client credentials: simplest for services, but the token represents the service, not a person.",
            "Device code: works on TVs and CLIs, but the user must type a code on another device.",
            "Implicit flow: fewer steps, but tokens end up in the URL fragment and history - deprecated for new apps.",
            "Short-lived access tokens limit damage but mean more refresh traffic; long-lived tokens are convenient and riskier.",
            "Narrow scopes reduce blast radius but may force several consent screens; broad scopes are easier now and worse after a leak.",
            "A client secret helps confidential clients but must never ship in a frontend; PKCE protects public clients without one.",
        ],
        "architecture": [
            "browser/client -> authorization endpoint -> user consent -> redirect with code",
            "client backend -> token endpoint (code + verifier + client auth) -> access/refresh/ID tokens",
            "client -> resource server: Bearer token -> validate signature, expiry, scopes -> data",
            "refresh: refresh token -> token endpoint -> new access token (and rotation)",
            "revocation: revoke endpoint -> refresh token invalid -> reconnect required",
        ],
        "worked_example": (
            "The authorization URL carries the S256 challenge but not the verifier - the check "
            "`verifier not in auth_url` prints True. The token endpoint accepts the exchange only "
            "when the verifier is the one behind the challenge: the correct form returns an access "
            "token, a refresh token, Bearer and a 3600-second lifetime, while the same form with "
            "'stolen' returns invalid_grant. The scope string is split on spaces and checked: "
            "gmail.readonly is present, gmail.send is not, so the token can read mail but not send "
            "it. The refresh endpoint accepts a known refresh token and rejects a revoked one - "
            "which is exactly why revoking a refresh token ends the grant."
        ),
        "skeleton": '''import base64
import hashlib
from urllib.parse import urlencode

verifier = "..."  # in production: secrets.token_urlsafe(64)
challenge = ...   # TODO: S256 = base64url(sha256(verifier)) without padding

# TODO: build the authorization URL with state, scope and code_challenge
# TODO: a fake token endpoint that checks grant_type and code_verifier
# TODO: check scopes on the returned token
# TODO: refresh flow
''',
        "implementation": '''import base64
import hashlib
from urllib.parse import parse_qs, urlencode, urlparse

# Demo values; a real client generates these with secrets.token_urlsafe.
verifier = "demo-verifier-0123456789abcdefghijklmnopqrstuvwxyz"
state = "demo-state"
challenge = (
    base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest())
    .rstrip(b"=")
    .decode("ascii")
)

auth_url = "https://accounts.example.com/authorize?" + urlencode(
    {
        "response_type": "code",
        "client_id": "job-agent",
        "redirect_uri": "http://127.0.0.1:8077/integrations/gmail/callback",
        "scope": "openid email https://www.googleapis.com/auth/gmail.readonly",
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    }
)
params = parse_qs(urlparse(auth_url).query)
print("method:", params["code_challenge_method"][0])
print(
    "challenge sent, verifier kept:",
    params["code_challenge"][0] == challenge,
    verifier not in auth_url,
)

callback = {"code": "auth-code-123", "state": state}
print("state ok:", callback["state"] == state)


def token_endpoint(form):
    if form.get("grant_type") != "authorization_code":
        return {"error": "unsupported_grant_type"}
    if form.get("code_verifier") != verifier:
        return {"error": "invalid_grant"}
    return {
        "access_token": "access-demo",
        "refresh_token": "refresh-demo",
        "token_type": "Bearer",
        "expires_in": 3600,
        "scope": "openid email https://www.googleapis.com/auth/gmail.readonly",
    }


form = {
    "grant_type": "authorization_code",
    "code": callback["code"],
    "client_id": "job-agent",
    "redirect_uri": "http://127.0.0.1:8077/integrations/gmail/callback",
    "code_verifier": verifier,
}

token = token_endpoint(form)
print("token keys:", sorted(token))
print("wrong verifier:", token_endpoint({**form, "code_verifier": "stolen"}))


def has_scope(token, scope):
    return scope in token.get("scope", "").split()


print("can read mail:", has_scope(token, "https://www.googleapis.com/auth/gmail.readonly"))
print("can send mail:", has_scope(token, "https://www.googleapis.com/auth/gmail.send"))
print("refresh token present:", "refresh_token" in token)


def refresh_endpoint(refresh_token, known):
    if refresh_token not in known:
        return {"error": "invalid_grant"}
    return {"access_token": "access-refreshed", "expires_in": 3600}


print("refresh:", refresh_endpoint("refresh-demo", {"refresh-demo"}))
print("bad refresh:", refresh_endpoint("revoked", {"refresh-demo"}))
''',
        "line_notes": [
            "The challenge is sha256(verifier) in base64url, so the provider can verify later without ever seeing the verifier in the browser.",
            "The verifier appears only in the token request, over TLS - never in the authorization URL.",
            "state is echoed back and compared; that is the CSRF and callback-correlation check.",
            "The token endpoint branches on grant_type and answers with the OAuth error shape (`invalid_grant`) instead of a stack trace.",
            "Scope checking splits the space-delimited string; a substring check would wrongly accept gmail.readonlyX.",
            "Refresh tokens are the long-lived credential: treat them like passwords and always support revocation.",
        ],
        "expected_output": """method: S256
challenge sent, verifier kept: True True
state ok: True
token keys: ['access_token', 'expires_in', 'refresh_token', 'scope', 'token_type']
wrong verifier: {'error': 'invalid_grant'}
can read mail: True
can send mail: False
refresh token present: True
refresh: {'access_token': 'access-refreshed', 'expires_in': 3600}
bad refresh: {'error': 'invalid_grant'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The Gmail connect button works, Google redirects back, and the app says 'Invalid or "
            "expired OAuth state'. The pending state and verifier live in a module-level dict with "
            "a 900-second TTL, and consume_state pops the entry. Diagnose in order: (1) is the "
            "callback hitting the same process that created the state - a restart or a second "
            "worker loses the dict; (2) did more than 15 minutes pass on the consent screen; (3) was "
            "the callback URL hit twice, so the second consume returns None; (4) is the redirect URI "
            "exact - a different port or a trailing slash sends the code elsewhere. Fixes: persist "
            "pending state in the database if more than one process exists, raise the TTL only for a "
            "genuinely slow consent flow, and always redirect with a readable error instead of "
            "exchanging the code anyway. The single-user, single-process assumption is why a dict is "
            "acceptable here, and the code comments say so."
        ),
        "followups": [
            {
                "q": "OAuth vs OIDC - which one authenticates?",
                "a": "OAuth authorizes: it grants an access token for scopes. OIDC adds authentication: an ID token (a JWT) with subject, issuer, audience and expiry that tells the client who logged in. 'Sign in with Google' is OIDC; calling an API with the access token is OAuth. Confusing the two is the classic interview slip.",
            },
            {
                "q": "Why is PKCE required for public clients?",
                "a": "A public client (SPA, mobile app, CLI) cannot keep a client secret - anything shipped can be extracted. PKCE binds the authorization code to the client that requested it: the verifier never leaves the client until the token exchange, and an intercepted code is useless without it. S256 (hashed) is required over plain because the challenge travels in the URL.",
            },
            {
                "q": "What does the state parameter protect against?",
                "a": "Login CSRF and code injection: an attacker starts a flow, obtains a code for their own account, and tricks the victim's browser into hitting the callback with it - the victim would then be logged into the attacker's account. state is a per-attempt secret compared on return, and it also correlates the callback with the session. It must be single-use and expire.",
            },
            {
                "q": "Access token vs refresh token?",
                "a": "The access token is a short-lived bearer credential sent to resource servers; anyone who holds it can use it, so keep it in memory or an HttpOnly cookie and keep lifetimes short. The refresh token is long-lived, sent only to the token endpoint, and can mint new access tokens - so it deserves password-grade storage, rotation and revocation.",
            },
            {
                "q": "Where do you store tokens in a web app?",
                "a": "Refresh tokens server-side (encrypted at rest, keyed to the session) or in an HttpOnly, Secure, SameSite cookie - never localStorage, where any XSS can read them. Access tokens can stay in memory for short calls. Minimise scopes, encrypt at rest, and delete on logout or revoke.",
            },
        ],
        "spoken_answer": (
            "OAuth delegates access without sharing the password; OIDC adds identity with an ID "
            "token. For a user-facing app I use authorization code with PKCE: generate a verifier, "
            "send its SHA-256 challenge with state and scopes, let the user consent at the provider, "
            "then check the state and exchange the code plus verifier for an access token and often "
            "a refresh token. The access token goes in a Bearer header to the resource server, which "
            "validates it and checks scopes. Refresh tokens are long-lived and only ever go to the "
            "token endpoint, so I store them server-side or in an HttpOnly cookie and support "
            "revocation. Public clients use PKCE instead of a client secret, and the implicit flow "
            "is deprecated."
        ),
        "project_drill": [
            {
                "q": "app/integrations/gmail.py `_pkce_pair` generates verifier = secrets.token_urlsafe(64) and challenge = base64url(sha256(verifier)) without padding. Why is the verifier high-entropy, and why is hashing it enough?",
                "a": "The verifier is the only secret a public client has; high entropy makes guessing it infeasible in the lifetime of the code. Hashing is enough because the provider stores the challenge from the authorization request and recomputes sha256(verifier) at the token exchange - seeing the challenge tells an attacker nothing usable. S256 with urlsafe base64 matches the spec exactly.",
            },
            {
                "q": "gmail.py keeps _PENDING in memory with STATE_TTL_SECONDS = 900 and consume_state pops the state. What do those two details buy?",
                "a": "Single use and expiry: a replayed callback finds nothing, and a stale state from an abandoned consent screen is rejected. tests/test_integrations.py asserts the second consume_state(state) is None. The cost is that a restart or a second worker loses pending states - acceptable for a single-user, single-process local app, and the comment in the code says exactly that.",
            },
            {
                "q": "gmail.py authorization_url asks for gmail.readonly, access_type=offline and prompt=consent. Why each?",
                "a": "The scope is the minimum needed to read mail - no send, no modify. access_type=offline asks Google for a refresh token so the app can keep reading after the access token expires. prompt=consent forces the consent screen even on reconnection, which is how you reliably get a refresh token again. Least privilege plus an explicit reason for each parameter.",
            },
            {
                "q": "app/api/routes.py gmail_callback consumes state before exchanging the code. Why that order?",
                "a": "State validates that this callback belongs to a flow this server started; exchanging first would spend a possibly attacker-supplied code and could bind the wrong account. The route also checks for the provider's `error` parameter first and redirects with a readable message, and it saves the token only after the exchange and email lookup succeed.",
            },
            {
                "q": "gmail.py exchange_code adds client_secret only when configured, and save_token writes with chmod 0600 and an atomic replace. What is the reasoning?",
                "a": "The secret is optional because PKCE protects public clients - a desktop/local app can ship without one, and the code must not fail when it is absent. The token file is a password-equivalent: 0600 limits it to the user, the temp file plus replace avoids a half-written token, and app/db/models.py notes the token is deliberately never stored in the database.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then rewrite token_endpoint to receive the stored challenge "
            "and compare sha256(provided verifier) to it - that is what the provider really does - "
            "and confirm the wrong verifier still fails. Then remove the state check and describe "
            "the attack that becomes possible."
        ),
        "common_errors": [
            "Calling OAuth an authentication protocol by itself",
            "Shipping a client secret in frontend code",
            "Skipping the state check",
            "Storing refresh tokens in localStorage",
            "Requesting broad scopes you do not use",
        ],
        "modifications": [
            "Add a scope check that rejects a token without openid.",
            "Track expires_in and make the code treat the access token as expired after 3600 seconds.",
            "Rotate the refresh token on each use and explain why rotation detects replay.",
        ],
        "challenge": (
            "Design token storage for this dashboard: where the access token, refresh token and ID "
            "token live, their lifetimes, what is encrypted, and what happens on logout or revoke - "
            "then defend it against a stolen laptop."
        ),
        "interview": [
            {"q": "OAuth vs OIDC - what is the difference?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why PKCE, and when do you still need a client secret?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does state protect against, and where do you store the tokens?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-security": {
        "depth": "full",
        "intro": (
            "In one sentence: API security is mostly not cryptography - it is checking that this "
            "authenticated caller may touch this specific object, bounding what they can ask for, "
            "and failing closed. This lesson demonstrates object-level authorization, "
            "constant-time token checks, input bounds and a loopback guard, then the trade-offs and "
            "follow-ups."
        ),
        "what": (
            "The practical security of a small HTTP API: authentication (who), authorization (may "
            "they do this, on this object), input validation and bounds, output minimisation, secret "
            "comparison, rate limits and a safe network-exposure default. It maps to the OWASP API "
            "risks - broken object-level authorization, broken authentication, excessive data "
            "exposure, unrestricted resource consumption, injection and SSRF."
        ),
        "why": (
            "Because a passing login test feels like security, while the real bugs are one id away: "
            "change /documents/1 to /documents/2 and read another user's data (BOLA/IDOR). A local "
            "dashboard is not automatically safe either - a malicious page or a LAN client can "
            "reach it. These checks are cheap to add early and expensive to retrofit."
        ),
        "where": [
            "Dashboards holding personal documents and application data",
            "Job application APIs that act on behalf of a candidate",
            "Internal admin tools",
            "File download endpoints",
            "URL importers that fetch user-supplied links (SSRF)",
            "Token-guarded remote access to a local UI",
        ],
        "how": [
            "Authenticate once: verify the token or session and resolve the caller.",
            "Authorize per object: fetch with `id = :id AND owner = :caller`, not just `id = :id`.",
            "Return 404 for someone else's object when existence is sensitive; never return internal fields.",
            "Bound every input: pagination limit, string length, file size, URL scheme, host and port.",
            "Compare secrets with hmac.compare_digest, not `==`.",
            "Fail closed on configuration: a missing token means refuse, not allow.",
            "Default to loopback; remote access needs an explicit flag and a configured token.",
            "Rate-limit expensive endpoints and cap read-only SQL or row limits.",
            "Never trust client-side validation; validate at the boundary and again in the query.",
        ],
        "tradeoffs": [
            "Strict bounds protect the server but can break legitimate bulk use; make the cap explicit and documented.",
            "403 tells the truth; 404 hides existence. Choose per resource and stay consistent.",
            "Loopback-only is safest but limits the dashboard to one machine; remote access needs token management.",
            "Short token lifetimes reduce theft impact but add refresh complexity.",
            "Detailed error messages help developers and attackers; log details server-side and return generic bodies.",
            "Rate limits protect availability but annoy honest clients; per-key and per-endpoint is the usual compromise.",
            "Constant-time comparison matters where an attacker can measure many guesses; it is cheap, so just use it.",
        ],
        "architecture": [
            "request -> TLS/proxy -> access guard (loopback or token) -> auth dependency -> route",
            "route -> parse and validate (bounded) -> authorization query (owner scope) -> serialise a public view",
            "errors: one handler -> {detail} plus status; full traceback only in logs",
            "data: select only the needed columns, never the internal ones",
            "outbound fetch: allowlist scheme/port -> resolve -> reject private ranges -> re-check redirects",
        ],
        "worked_example": (
            "The document demo has two owners. get_document('alice', 1) returns 200 with only the "
            "title, while get_document('alice', 2) returns 404 even though document 2 exists - the "
            "missing case and the not-yours case give the same answer on purpose. page(10_000, -5) "
            "becomes limit 100, offset 0: the client asked for everything and the server decided. "
            "remote_access allows loopback unconditionally, refuses a LAN client by default, "
            "refuses even with allow_remote when no token is configured (fail closed), and allows "
            "only a matching token compared with compare_digest."
        ),
        "skeleton": '''import hmac

# TODO: authenticate a bearer token without ==
# TODO: object-level check: the owner of THIS document
# TODO: return 404 rather than leaking existence
# TODO: bound limit and offset
# TODO: loopback guard that fails closed
''',
        "implementation": '''import hmac

LOCAL_HOSTS = {"127.0.0.1", "::1", "localhost"}
DOCUMENTS = {
    1: {"owner": "alice", "title": "Offer letter", "internal_note": "salary band B"},
    2: {"owner": "bob", "title": "Resume", "internal_note": "phone 555"},
}


def authenticate(token):
    users = {"alice": "alice-token", "bob": "bob-token"}
    for user, expected in users.items():
        if hmac.compare_digest(token, expected):
            return user
    return None


def get_document(user, doc_id):
    doc = DOCUMENTS.get(doc_id)
    if doc is None or doc["owner"] != user:
        return 404, {"error": "not found"}
    return 200, {"title": doc["title"]}


print("alice:", authenticate("alice-token"))
print("wrong token:", authenticate("guess"))
print("alice reads 1:", get_document("alice", 1))
print("alice reads 2:", get_document("alice", 2))
print("missing:", get_document("alice", 99))

MAX_LIMIT = 100


def page(limit, offset):
    limit = max(1, min(int(limit), MAX_LIMIT))
    offset = max(0, int(offset))
    return {"limit": limit, "offset": offset}


print("bounded:", page(10_000, -5))
print("normal:", page(20, 40))


def remote_access(client, allow_remote=False, token="", supplied=""):
    if client in LOCAL_HOSTS:
        return True
    if not allow_remote or not token:
        return False
    return hmac.compare_digest(token, supplied)


print("loopback:", remote_access("127.0.0.1"))
print("lan, default:", remote_access("192.168.1.50"))
print("lan, no token:", remote_access("192.168.1.50", allow_remote=True))
print("lan, good token:", remote_access("192.168.1.50", True, "s3cret", "s3cret"))
print("lan, wrong token:", remote_access("192.168.1.50", True, "s3cret", "guess"))
''',
        "line_notes": [
            "authenticate uses compare_digest so timing does not depend on how many characters match.",
            "get_document merges missing and not-yours into the same 404.",
            "Only the title is copied into the response; internal_note never leaves the server.",
            "min(int(limit), MAX_LIMIT) is the upper bound, max(1, ...) stops zero or negative limits, and offset is clamped at 0.",
            "remote_access returns False when allow_remote is set but no token is configured - fail closed.",
            "The supplied token is compared with compare_digest too, not with ==.",
        ],
        "expected_output": """alice: alice
wrong token: None
alice reads 1: (200, {'title': 'Offer letter'})
alice reads 2: (404, {'error': 'not found'})
missing: (404, {'error': 'not found'})
bounded: {'limit': 100, 'offset': 0}
normal: {'limit': 20, 'offset': 40}
loopback: True
lan, default: False
lan, no token: False
lan, good token: True
lan, wrong token: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports seeing someone else's resume. Reproduce with two sessions: log in as A "
            "and request /documents/2, which belongs to B, and watch the 200. The route "
            "authenticated A and then fetched by id only. Diagnose by reading the query, not the "
            "template. Fix: scope the query by owner (or a permission table), return 404 on the "
            "mismatch, and add a test that A gets 404 for B's document and 200 for their own. Then "
            "audit every route that takes an id - downloads and JSON endpoints are easy to forget. "
            "Log denials with a reason, but keep the response body generic."
        ),
        "followups": [
            {
                "q": "Authentication vs authorization?",
                "a": "Authentication establishes who is calling (a valid token or session); authorization decides what that caller may do. A valid token is not a permission. Both levels matter: function-level (may this user call this route) and object-level (may they touch this row). Most real breaches are the second one.",
            },
            {
                "q": "What is BOLA/IDOR and how do you prevent it?",
                "a": "Broken object-level authorization: the client supplies an object id and the server trusts it without checking ownership. Prevent it by scoping every query by the caller (`WHERE id = :id AND owner = :user`), centralising that in a dependency or repository, using unguessable ids only as defence in depth, and testing every id-taking route with two users.",
            },
            {
                "q": "How do you defend an endpoint that fetches a user-supplied URL (SSRF)?",
                "a": "Allowlist http/https and standard ports, resolve the host and reject private, loopback, link-local, reserved and multicast addresses, re-check after every redirect, and block cloud metadata addresses. Better: fetch through a proxy with its own egress policy, or do not fetch arbitrary URLs at all. Blacklisting strings like 'localhost' is not enough - decimal or DNS forms bypass it.",
            },
            {
                "q": "Why compare_digest instead of ==?",
                "a": "`==` on strings can stop at the first differing character, so the time depends on the matching prefix; with many measurements an attacker can recover a token byte by byte. hmac.compare_digest runs in time independent of the contents. It is cheap insurance for tokens and signatures - use it even when a practical timing attack is hard.",
            },
            {
                "q": "Why is loopback-only a security control?",
                "a": "Binding 127.0.0.1 means remote machines cannot connect at all, removing a whole class of attackers. It is not absolute - malware on the machine, a malicious browser page (via CSRF or DNS rebinding) and misconfiguration still matter - so the guard should be enforced server-side, fail closed, and require both an explicit flag and a strong token for any remote access.",
            },
        ],
        "spoken_answer": (
            "Most API security is authorization, not crypto. I authenticate the caller once, then "
            "for every object I scope the query by the caller - id plus owner - and return 404 if it "
            "is not theirs, so I neither leak data nor confirm existence. I bound every input: "
            "pagination, lengths, URL schemes and hosts, and I never return internal fields. "
            "Secrets are compared with compare_digest, and configuration fails closed: no token "
            "means no remote access. The dashboard binds loopback by default; remote access needs "
            "an explicit flag and a configured token. For outbound fetches I resolve the host and "
            "reject private ranges to stop SSRF. Then I test the deny paths with two users, because "
            "the happy path proves nothing."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py access_guard allows loopback, then requires ALLOW_REMOTE_UI=1 and a configured REMOTE_UI_TOKEN before compare_digest. Why both conditions?",
                "a": "The flag is intent and the token is proof: with only the flag anyone on the LAN gets in, with only the token there is no way to disable remote access. Missing token fails closed with a 403 that says so. On success it sets an HttpOnly, SameSite=lax cookie so the token does not stay in every URL, and it compares with compare_digest rather than ==.",
            },
            {
                "q": "tests/test_app_shell.py builds TestClient(app, client=(\"192.168.1.50\", 5000)). Why fake the client address?",
                "a": "Because loopback is always allowed, so a normal test client exercises only the boring branch. Faking a LAN address tests the guard's actual purpose: 403 by default, 403 without a token, 403 with a wrong token, 200 with the right one. monkeypatch sets and removes the environment per test, so cases stay isolated and nothing depends on the developer's machine.",
            },
            {
                "q": "app/apply/policy.py gates automated submission on policy, live-submit config, authorised domain, eligibility, verification, score and known answers. Why is that authorization and not just configuration?",
                "a": "It decides whether a specific action on a specific job is permitted - the decision object records workflow, can_submit, reason and requires_approval. Authorization is exactly that: a check per action and per object, not a single logged-in flag. The localhost harness exception is explicit and returns its own reason, so it can never be mistaken for a third-party submission.",
            },
            {
                "q": "app/coach/company.py `_is_public_host` resolves a host and rejects private, loopback, link-local, reserved, multicast and unspecified addresses. Why is this the right shape of an SSRF check?",
                "a": "Because it decides on the resolved IP, not on the hostname string: 'localhost', '127.0.0.1', a decimal IP or a DNS name pointing at 10.0.0.1 all end at an address the check can classify. is_allowed_url also restricts scheme to http/https and ports to 80/443. The remaining gap is redirects and DNS rebinding - re-checking after redirects is the follow-up worth mentioning.",
            },
            {
                "q": "app/config.py defaults host to '127.0.0.1' and app/cli.py serve defaults --host likewise. What principle is that?",
                "a": "Secure by default: the safe configuration is the one you get without thinking, and exposing the dashboard is an explicit choice. Combined with the access guard it is defence in depth - the bind address keeps packets out, and the guard still refuses non-loopback clients in case the host is overridden.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change get_document to return 403 instead of 404 and argue "
            "when that is better. Then remove the min() bound and explain what an attacker can do "
            "with limit=10**9."
        ),
        "common_errors": [
            "Thinking authentication implies authorization",
            "Relying on a hidden URL or client-side validation",
            "Returning the ORM object (with internal fields) as the response",
            "Unbounded pagination or request size",
            "Comparing tokens with ==",
        ],
        "modifications": [
            "Add a simple per-caller rate limiter and show it stops a brute-force loop.",
            "Log denials with a reason while keeping the response body identical.",
            "Add a URL guard function and test it against 127.0.0.1, 169.254.169.254 and example.com.",
        ],
        "challenge": (
            "Threat-model the dashboard as deployed: loopback only, one operator, Gmail OAuth, "
            "SQLite. List the top five risks, the control for each, and the one you would test "
            "first - then write that test."
        ),
        "interview": [
            {"q": "Authentication vs authorization - give an example of each failing.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is BOLA/IDOR, and how do you test for it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent SSRF in a URL-fetching endpoint?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
