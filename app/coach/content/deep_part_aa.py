"""Deep-topic blueprints, batch AA.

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
    "python-conditionals": {
        "depth": "full",
        "intro": (
            "In one sentence: a condition is not a boolean - Python asks the object for its truth "
            "value, so `if value:` silently treats 0, '', [] and None the same, while `is None` "
            "separates 'missing' from 'empty'. This lesson covers the truthiness protocol, branch "
            "ordering, match, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "if/elif/else evaluates conditions top to bottom and runs at most one branch. Each "
            "condition is converted with bool(): an object is truthy unless it defines __bool__ "
            "returning False or __len__ returning 0. and/or short-circuit and return an operand, "
            "not a bool. The conditional expression `a if cond else b` is an expression, and match "
            "dispatches on structure with optional guards."
        ),
        "why": (
            "Most 'missing value' bugs are truthiness bugs. `config.get('retries') or 3` turns a "
            "configured 0 into 3; `if os.environ.get('FLAG'):` enables a feature for the string "
            "'0'. Knowing the truthiness protocol and the difference between is, == and in lets you "
            "write conditions that say what you mean, and branch order decides which rule wins."
        ),
        "where": [
            "Parsing environment variables and request payloads",
            "Pricing and eligibility rules where 0 is a valid amount",
            "Data cleaning that must distinguish None, NaN and empty strings",
            "Feature flags read from strings like '0' and 'false'",
            "Template rendering with optional fields",
        ],
        "how": [
            "Evaluate the condition with bool(): __bool__ first, then __len__, else True.",
            "if/elif/else stops at the first true branch; later branches are never tested.",
            "and/or evaluate left to right and return the deciding operand: `x or default` only falls back when x is falsy.",
            "The conditional expression selects a value, not a statement: usable inside a comprehension or a call.",
            "match compares patterns in order: literals, captures, class patterns, guards and the `_` wildcard.",
            "Use `is None` for absence, `== 0` for zero and `in` for membership; each answers a different question.",
            "Guard clauses (`if not valid: return`) flatten nesting by handling the failure first.",
        ],
        "tradeoffs": [
            "Truthiness is short but conflates None, empty and zero; `is None` is explicit but only handles None.",
            "`value or default` is one line but replaces valid falsy values; a sentinel is longer and correct.",
            "if/elif chains are simple and portable; match states intent for shapes but needs Python 3.10+.",
            "Guard clauses flatten code but spread exits; a single return is easier to trace in a long function.",
            "Dict dispatch is O(1) and data-driven but hides control flow; if/elif is obvious but linear.",
            "`==` compares value and can be overridden; `is` compares identity and is only right for singletons like None.",
        ],
        "architecture": [
            "condition -> truthiness protocol (__bool__/__len__) -> branch",
            "`and`/`or`: left operand evaluated once, right operand only when needed, operand returned",
            "match: subject -> patterns in order -> optional guard -> body",
            "conditional expression: one of two expressions, chosen after the condition",
        ],
        "worked_example": (
            "In the code below CONFIG has retries=0. `retries_buggy` returns `0 or 3` = 3: a "
            "configured zero becomes the default. `retries_fixed` checks `is None` and returns 0, "
            "and still returns 3 for a missing key. The truthiness table shows 0 and '' are falsy "
            "while the string '0' is truthy - exactly why `if os.environ.get('FLAG'):` is wrong for "
            "'0'. `grade(95)` returns A from the first branch, so the second `score >= 90` branch is "
            "unreachable; match with guards classifies 200/404/503/302."
        ),
        "skeleton": """CONFIG = {"retries": 0}


def retries_buggy(config):
    # TODO: the one-line `or` default
    ...


def retries_fixed(config):
    # TODO: default only when the key is missing
    ...


# TODO: print both for retries=0 and for {}
# TODO: print the truthiness of 0, "", [], "0", [0]
# TODO: write grade() with an unreachable elif and explain it
# TODO: classify status codes with match + guards
# TODO: show that 0 is falsy but not None
""",
        "implementation": """CONFIG = {"retries": 0, "timeout": 30, "label": ""}


def retries_buggy(config):
    # `or` replaces every falsy value, not just a missing one.
    return config.get("retries") or 3


def retries_fixed(config):
    value = config.get("retries")
    return 3 if value is None else value


print("buggy:", retries_buggy(CONFIG))
print("fixed:", retries_fixed(CONFIG))
print("missing:", retries_fixed({}))

values = [0, "", [], {}, None, False, "0", [0]]
print("truthy:", [bool(value) for value in values])


def describe(status):
    match status:
        case 200:
            return "ok"
        case code if 400 <= code < 500:
            return "client error"
        case code if 500 <= code < 600:
            return "server error"
        case _:
            return "other"


print("match:", [describe(code) for code in (200, 404, 503, 302)])


def grade(score):
    if score >= 90:
        return "A"
    elif score >= 60:
        return "B"
    elif score >= 90:
        return "never: the first branch already caught it"
    return "C"


print("grades:", [grade(score) for score in (95, 75, 10)])

number = 0
print("zero branch:", "truthy" if number else "falsy")
if number is not None:
    print("explicit check: zero is present")

print("ternary:", [n if n % 2 else -n for n in range(5)])""",
        "line_notes": [
            "`config.get('retries') or 3` cannot tell 0 from missing: both are falsy.",
            "`3 if value is None else value` keeps 0 and only defaults on absence.",
            "The truthiness list shows '0' is truthy: a non-empty string, regardless of content.",
            "In `grade`, the second `score >= 90` test can never run: the first branch already returned.",
            "`match` tries arms in order; the guarded arms only run when the literal 200 did not match.",
            "`number is not None` is true for 0, so the explicit check prints where `if number` would not.",
        ],
        "expected_output": """buggy: 3
fixed: 0
missing: 3
truthy: [False, False, False, False, False, False, True, True]
match: ['ok', 'client error', 'server error', 'other']
grades: ['A', 'B', 'C']
zero branch: falsy
explicit check: zero is present
ternary: [0, 1, -2, 3, -4]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A feature flag read as `if os.environ.get('AGENT_LIVE_SUBMIT'):` enables live "
            "submissions whenever the variable exists - including '0' and 'false', because any "
            "non-empty string is truthy. Diagnose it by printing repr(raw) instead of the value, and "
            "by testing '', '0' and '1'. Do not 'fix' it with `== 'true'` only: you will miss '1' and "
            "'yes'. Parse explicitly, as app/config.py `_bool` does: None or '' means default, "
            "otherwise strip().lower() in {'1', 'true', 'yes', 'on'}. Then add tests for '', '0', "
            "'false', '1' and 'yes'. The same pattern is `limit = payload.get('limit') or 10`, where "
            "0 becomes 10."
        ),
        "followups": [
            {
                "q": "Why is `if items:` not the same as `if items is not None:`?",
                "a": "Because an empty list is falsy: the first test skips a value that exists. Use `is not None` when empty is meaningful, `if items` when emptiness should skip work.",
            },
            {
                "q": "What do `and`/`or` return, and why does it matter?",
                "a": "The deciding operand, not a bool. `x or default` returns x when x is truthy, otherwise default; `user and user.name` returns the user object when it is falsy. That enables idioms but also leaks non-bool values into code that expects True/False.",
            },
            {
                "q": "Why can `0 == False` bite you?",
                "a": "Because 0 and False compare equal and hash equal, so a dict keyed by False collides with 0. Distinguish with `is` when the type matters.",
            },
            {
                "q": "When is match better than a dict dispatch?",
                "a": "Match expresses shape - tuples, class fields, nested patterns and guards - while a dict maps one hashable key to a value. For a simple code -> handler table the dict is faster and data-driven; for parsing heterogeneous structures match is clearer.",
            },
            {
                "q": "How do you find an unreachable elif?",
                "a": "Check that no earlier condition is implied by a later one (a `>= 90` before `>= 60` makes the second `>= 90` dead), then cover each branch with a distinct input; linters and coverage also flag branches that never execute.",
            },
        ],
        "spoken_answer": (
            "In Python a condition is any object: if asks for its truth value, using __bool__, then "
            "__len__, and treats 0, empty containers, '' and None as false. That is convenient, but "
            "it conflates 'missing' with 'empty' or 'zero'. So I use `is None` when absence is the "
            "question, and truthiness when emptiness is. The classic bug is `value or default`, which "
            "replaces a valid 0 or '' - I show it with a retries setting. and/or short-circuit and "
            "return an operand, elif order decides priority and can hide unreachable branches, and "
            "match with guards is the structured alternative to long if-chains. In the repo, env "
            "flags are parsed explicitly for exactly this reason: the string '0' is truthy."
        ),
        "project_drill": [
            {
                "q": "app/config.py `_bool` maps only '1', 'true', 'yes', 'on' to True. Why not just `bool(value)`?",
                "a": "Because every non-empty string is truthy: bool('0') and bool('false') are True, so a disabled flag would enable features. _bool also treats None and '' as 'use the default', which keeps unset distinct from explicitly empty.",
            },
            {
                "q": "`Settings.live_submit_effective()` is `self.live_submit_env and self.live_submit.get('enabled')`. Why two conditions?",
                "a": "Defence in depth: an environment flag alone or a YAML switch alone cannot enable real submissions; both must agree. `and` short-circuits, so the YAML check only runs when the env flag is true.",
            },
            {
                "q": "In app/discovery/base.py `dedupe_key` filters with `if part and part.strip()`. What happens to an empty location?",
                "a": "It is dropped from the joined key, so two jobs with the same company and title but one empty location still dedupe together - intended, since location is often missing from feeds. `part and part.strip()` also rejects whitespace-only strings.",
            },
            {
                "q": "app/discovery/base.py `robots_allowed` returns True when `parser is None`. Why `is None` instead of `not parser`?",
                "a": "None means 'no robots.txt, or it could not be fetched', which is a decision to allow. `is None` documents that sentinel; a truthiness check would conflate it with any future parser object that defines emptiness. The cache stores None deliberately.",
            },
            {
                "q": "app/coach/gaps.py `_plausible_skill` is a chain of early returns. Why guard clauses here?",
                "a": "Each check rejects one malformed shape - unbalanced parentheses, too many words, short unknown tokens, function words - and the happy path is the final line. Nesting those conditions would put many levels between the reader and `return True`.",
            },
        ],
        "exercise": (
            "Small step: run the code. Change CONFIG['retries'] to None and to False and predict all "
            "three 'retries' lines before running. Then add a `pick(mapping, key, default)` that "
            "distinguishes a missing key from a stored 0."
        ),
        "common_errors": [
            "Using `if value:` when 0 or '' is valid",
            "`x = x or default` overwriting a valid falsy value",
            "Comparing to None with == instead of is",
            "Expecting `and`/`or` to return True/False",
            "Assuming match falls through like C's switch",
        ],
        "modifications": [
            "Replace the `or` default with a sentinel object and show all three behaviours.",
            "Add a `match` arm for status 301 and re-run.",
            "Rewrite `grade` as a chain of guard clauses and compare.",
            "Add a custom class with __bool__ to the truthiness table.",
        ],
        "challenge": (
            "Write `pick(mapping, key, default)` that returns the stored value even when it is 0, "
            "'' , [] or None, and returns default only when the key is absent; prove it with a "
            "table-driven test."
        ),
        "interview": [
            {"q": "What is the difference between `if x:` and `if x is not None:`?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What do and/or return in Python?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "When would you use match over if/elif?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-loops": {
        "depth": "full",
        "intro": (
            "In one sentence: a for loop is just `iter()` plus repeated `next()` until StopIteration, "
            "and most loop bugs are really iterator bugs - mutation, missing progress, or a break "
            "that never happens. This lesson shows the protocol, the patterns, working code, a real "
            "mutation bug and the follow-ups."
        ),
        "what": (
            "A for statement obtains an iterator from an iterable and consumes it until "
            "StopIteration; a while statement re-tests a condition each pass. enumerate, zip and "
            "range return lazy iterators. break/continue/else control the loop, and the else block "
            "runs only when the loop ended without a break."
        ),
        "why": (
            "Pipelines, pagination and retries are loops. Knowing the protocol explains why you "
            "cannot re-iterate a generator, why mutating a list skips elements, and why a while "
            "without progress hangs. Interviewers use loops to check whether you reach for the right "
            "helper instead of manual index bookkeeping."
        ),
        "where": [
            "API pagination until a short or empty page",
            "Batch scoring and streaming large files",
            "Retry loops with backoff",
            "Searching a collection with break/else",
            "Building collections with comprehensions",
        ],
        "how": [
            "`for x in obj` calls iter(obj) once, then next(iterator) until StopIteration.",
            "The loop variable is rebound each pass and survives after the loop.",
            "break exits immediately, skipping else; continue jumps to the next iteration.",
            "while re-evaluates the condition; every path must change something that affects it.",
            "enumerate, zip, range and itertools avoid manual index bookkeeping.",
            "Never add or remove items while iterating the same list; iterate a copy or build a new list.",
            "Comprehensions express transform/filter; a generator expression streams instead of materialising.",
        ],
        "tradeoffs": [
            "for is safer than while because the iterator guarantees progress; while is needed when the exit depends on computed state.",
            "A list comprehension is concise and fast but cannot express break, side effects or two outputs.",
            "Iterating a copy is safe but costs memory; a comprehension builds a new list anyway.",
            "zip stops at the shortest input by default; strict=True turns a length mismatch into an error.",
            "break/else is compact but confuses readers; a found flag is longer but obvious.",
            "Streaming a generator saves memory but it can be consumed only once.",
        ],
        "architecture": [
            "iterable -> iter() -> iterator -> next() -> ... -> StopIteration",
            "loop header once, body per item, else after clean exhaustion",
            "helpers: enumerate (index, value), zip (tuples), range (lazy ints), itertools (chaining, islice)",
        ],
        "worked_example": (
            "In the code, the pagination while loop fetches [10, 20] from page 1, [30] from page 2 and "
            "[] from page 3, then breaks with fetched = [10, 20, 30] and page = 3. The for/else prints "
            "'found: 10' and skips the else; a second loop with no break prints its else. The mutation "
            "demo starts from [1, 2, 2, 3, 2] and ends at [1, 3, 2]: the iterator advances by index "
            "while remove() deletes the first matching element, so one 2 is skipped and a later one is "
            "deleted out of turn."
        ),
        "skeleton": """PAGES = {1: [10, 20], 2: [30], 3: []}


def fetch(page):
    return PAGES.get(page, [])


# TODO: while-loop pagination with a break on an empty page
# TODO: for/else search over numbers for the first multiple of 5
# TODO: remove 2s from [1, 2, 2, 3, 2] while iterating - observe the bug
# TODO: the comprehension version
# TODO: enumerate, zip, and a strict zip that raises
""",
        "implementation": """PAGES = {1: [10, 20], 2: [30], 3: []}


def fetch(page):
    return PAGES.get(page, [])


fetched = []
page = 1
while True:
    batch = fetch(page)
    if not batch:
        break
    fetched.extend(batch)
    page += 1
print("pagination:", fetched, "stopped at page", page)

numbers = [4, 7, 10, 15]
for number in numbers:
    if number % 5 == 0:
        print("found:", number)
        break
else:
    print("none divisible by 5")

for number in [1, 2, 3]:
    if number > 10:
        break
else:
    print("loop else: no break happened")

items = [1, 2, 2, 3, 2]
for item in items:
    if item == 2:
        items.remove(item)
print("mutated while looping:", items)
print("comprehension:", [item for item in [1, 2, 2, 3, 2] if item != 2])

names = ["a", "b", "c"]
print("enumerate:", list(enumerate(names, start=1)))
print("zip:", list(zip(names, numbers)))
try:
    list(zip(names, numbers, strict=True))
except ValueError:
    print("strict zip: lengths differ")""",
        "line_notes": [
            "`while True` is only safe with a guaranteed break: here, an empty page.",
            "`fetched.extend(batch)` flattens the page; append would build a list of pages.",
            "for/else runs the else only when the loop was not broken out of.",
            "`items.remove(item)` searches from the start, not from the current position - the source of the skipped element.",
            "The comprehension builds a new list, so nothing is mutated mid-iteration.",
            "`zip(..., strict=True)` raised ValueError because three names met four numbers.",
        ],
        "expected_output": """pagination: [10, 20, 30] stopped at page 3
found: 10
loop else: no break happened
mutated while looping: [1, 3, 2]
comprehension: [1, 3]
enumerate: [(1, 'a'), (2, 'b'), (3, 'c')]
zip: [('a', 4), ('b', 7), ('c', 10)]
strict zip: lengths differ""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports duplicated rows after a cleanup loop that removes invalid entries from "
            "the same list it iterates: `for item in items: if bad(item): items.remove(item)`. The "
            "iterator keeps an index, so after a removal the next element shifts left and is never "
            "visited - and remove() deletes the first match, which may be a different element than "
            "the one under test (the demo ends at [1, 3, 2], not [1, 2, 3]). Diagnose by printing the "
            "index, the value and the list each pass, or by comparing id(items) before and after. "
            "Fix: build a new list (`[x for x in items if not bad(x)]`) or iterate a copy and remove "
            "from the original. Add a test with two adjacent invalid entries. The while-loop variant "
            "is a missing increment after continue, which hangs instead of skipping."
        ),
        "followups": [
            {
                "q": "Why can't you iterate a generator twice?",
                "a": "A generator is its own iterator: it keeps one position and is exhausted after the first pass. Iterating again yields nothing. Materialise it into a list if you need two passes.",
            },
            {
                "q": "When is `while` better than `for`?",
                "a": "When the exit depends on state computed inside the body - retries with backoff, a queue that grows, reading until a sentinel - rather than on a finite iterable.",
            },
            {
                "q": "What does `zip(..., strict=True)` change?",
                "a": "By default zip silently truncates to the shortest input; strict raises ValueError on a length mismatch, turning silent data loss into a visible bug.",
            },
            {
                "q": "Why is `for x in list` followed by `list.remove(x)` wrong?",
                "a": "The iterator indexes into a list that shrinks under it: elements shift left and get skipped, and remove deletes the first equal element, not necessarily the current one.",
            },
            {
                "q": "How do you break out of nested loops?",
                "a": "Extract the inner loop into a function and return, use a flag with break at each level, or flatten with itertools.product. for/else only tracks the innermost loop.",
            },
        ],
        "spoken_answer": (
            "A for loop in Python is the iterator protocol: get an iterator once, call next until "
            "StopIteration. That explains three common bugs - mutating the container while iterating "
            "skips or duplicates elements, a while loop whose condition never changes hangs, and a "
            "generator can only be consumed once. I reach for enumerate and zip instead of manual "
            "indexes, use for/else for search loops, and prefer a comprehension when the body is a "
            "pure transform. In the repo, the discovery adapters show the right pagination shape: "
            "fetch a page, break on an empty or short page, and let a page budget be only an upper "
            "bound. And I dedupe with a set inside the loop, not a list membership test, to avoid "
            "quadratic behaviour."
        ),
        "project_drill": [
            {
                "q": "app/discovery/feeds.py Adzuna: `for page in range(1, pages + 1)` with `break` when a page returns fewer than results_per_page. Why break instead of requesting every configured page?",
                "a": "A short page means the API has no more results; requesting the rest wastes calls against a rate limit and returns empty payloads. The page budget is only an upper bound, and an empty page ends the loop.",
            },
            {
                "q": "In the same adapter, why `if not data: if page == 1: raise ...; break`?",
                "a": "An empty first page is a real failure - blocked, bad key or network - and raising surfaces it. An empty later page just means the end of results, so it breaks. Treating both the same would either hide an auth error or crash on normal exhaustion.",
            },
            {
                "q": "app/discovery/base.py `collect()` uses `seen: set[str]` inside the loop. Why not `if job not in out`?",
                "a": "Membership in a list is O(n) per item, so dedupe would be O(n^2) over hundreds of listings. The set is O(1) average, and `out` keeps order. `key = job.url_hash or job.dedupe_key()` also shows the fallback for listings without a URL.",
            },
            {
                "q": "app/coach/gaps.py counts required skills with nested loops and a Counter. What is the complexity?",
                "a": "One pass over jobs, one over each job's skills: O(total skills). Counter increments are O(1) average. The alternative - list.count inside a loop over unique skills - would rescan the data per skill. `for requirements, company, source_key in jobs` also unpacks the three selected columns directly.",
            },
            {
                "q": "app/discovery/feeds.py Jooble fetches page 1 before the loop and only re-queries for page > 1. Why?",
                "a": "The India-wide fallback may replace the page-1 response, so fetching it twice would waste a call. The loop reuses that response for page 1 and queries the rest. It is the same pagination shape as Adzuna with a pre-loop first request.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then delete the `if not batch: break` and explain what the "
            "loop does differently (hint: PAGES.get returns [] forever). Then fix the mutation demo "
            "by iterating a copy and compare outputs."
        ),
        "common_errors": [
            "Removing items from a list while iterating it",
            "While loops without a guaranteed change",
            "Off-by-one in range",
            "Assuming zip pads to the longest input",
            "Using loop else as if it meant 'if empty'",
        ],
        "modifications": [
            "Make the pagination loop stop after three pages with a for loop and compare.",
            "Replace the mutation loop with copy iteration and re-run.",
            "Add itertools.islice to the pagination and explain the difference.",
            "Turn the search loop into a function that returns the first match or None.",
        ],
        "challenge": (
            "Write a paginated fetcher that (a) stops on an empty page, (b) stops on a short page, "
            "(c) has a hard page cap, and (d) records why it stopped; prove each exit with a fake "
            "fetch."
        ),
        "interview": [
            {"q": "Why does removing from a list while looping skip elements?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does the else on a for loop do?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "When do you prefer a generator to a list?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-oop-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: a class is a namespace plus a recipe - instances get their own "
            "attribute dict, while class attributes are shared by every instance, which is exactly "
            "where the classic leak comes from. This lesson covers the object lifecycle, dunders, "
            "dataclasses, working code, a real shared-state bug and the follow-ups."
        ),
        "what": (
            "A class bundles state (attributes) and behaviour (methods). __init__ initialises an "
            "already-created instance; self is that instance. Attribute lookup checks the instance "
            "first, then the class, then its bases. Dunder methods hook into Python syntax - repr(), "
            "==, with, len() - and dataclasses generate the common ones from annotations."
        ),
        "why": (
            "State has to live somewhere, and the difference between instance and class state is the "
            "difference between a correct object and a cross-request leak. Dunders are how your type "
            "becomes a first-class Python value: printable, comparable, usable in `with`. Dataclasses "
            "remove the boilerplate but only if you know what they generate."
        ),
        "where": [
            "Domain objects such as a Chunk carrying text, source and metadata",
            "Service wrappers around a database or HTTP client",
            "ORM entities",
            "Configuration objects with validated fields",
            "Test doubles implementing the same behaviour as the real thing",
        ],
        "how": [
            "`Cart('a')` calls type.__call__, which calls __new__ to create the object, then __init__ to fill it.",
            "Assigning `self.items = []` stores it in the instance dict; a bare `items = []` in the class body is one object shared by all instances.",
            "Attribute lookup: instance dict -> class dict -> base classes.",
            "__repr__ is for developers (echoable), __str__ for users; print() prefers __str__.",
            "__eq__ defines ==; defining it sets __hash__ to None unless you define it too.",
            "@dataclass generates __init__, __repr__ and __eq__ from annotated fields; field(default_factory=list) allocates per instance.",
            "__enter__/__exit__ make an object usable in `with`, which guarantees cleanup.",
        ],
        "tradeoffs": [
            "A dict is instant to write and JSON-friendly but has no invariants, methods or typo protection; a class has both but costs code.",
            "Dataclass removes boilerplate but generates a full __repr__ and __eq__ you may not want on large objects.",
            "Mutable class attributes are convenient constants but leak when mutated; instance attributes are safer but repeated per object.",
            "Rich dunders integrate with Python but widen the public API and must stay consistent (eq/hash, repr/str).",
            "__slots__ saves memory and blocks typos but removes dynamic attributes and complicates dataclasses.",
            "Properties validate access but add indirection; plain attributes are simple until an invariant exists.",
        ],
        "architecture": [
            "object creation: type.__call__ -> __new__ -> __init__",
            "attribute lookup: instance __dict__ -> class __dict__ -> MRO",
            "dunder dispatch: syntax (==, print, with, len) -> special method on the type, not the instance",
            "dataclass: annotations -> generated methods at class creation",
        ],
        "worked_example": (
            "In the code, `Cart.items` is a class attribute, so `first.add('apple')` mutates the list "
            "that `second` also sees: all three prints show ['apple'] and `first.items is second.items` "
            "is True. FixedCart assigns self.items per instance, so a and b stay independent, "
            "__repr__ shows their state and __eq__ compares by value. The dataclass Chunk shows "
            "default_factory: appending to c1.tags leaves c2 empty, and two Chunks with the same "
            "fields compare equal."
        ),
        "skeleton": """class Cart:
    # TODO: a shared class attribute and an __init__ that forgets an instance attribute
    ...


# TODO: show the leak across two instances and `is`


class FixedCart:
    # TODO: per-instance list, __repr__, __eq__
    ...


# TODO: dataclass Chunk with default_factory and the shared-default mistake
""",
        "implementation": """class Cart:
    items = []  # class attribute: shared by every instance

    def __init__(self, owner):
        self.owner = owner

    def add(self, item):
        self.items.append(item)


first = Cart("first")
second = Cart("second")
first.add("apple")
print("shared:", first.items, second.items, Cart.items)
print("same list:", first.items is second.items)


class FixedCart:
    def __init__(self, owner, items=None):
        self.owner = owner
        self.items = [] if items is None else items

    def add(self, item):
        self.items.append(item)

    def __repr__(self):
        return f"FixedCart(owner={self.owner!r}, items={self.items!r})"

    def __eq__(self, other):
        return isinstance(other, FixedCart) and (self.owner, self.items) == (other.owner, other.items)


a = FixedCart("a")
b = FixedCart("b")
a.add("pear")
print("fixed:", a, b)
print("equal by value:", a == FixedCart("a", ["pear"]), a == b)


from dataclasses import dataclass, field


@dataclass
class Chunk:
    text: str
    source: str
    tags: list[str] = field(default_factory=list)


c1 = Chunk("hello", "a.md")
c2 = Chunk("world", "b.md")
c1.tags.append("greeting")
print(c1)
print(c2)
print("dataclass eq:", Chunk("x", "s") == Chunk("x", "s"))""",
        "line_notes": [
            "`items = []` in the class body runs once, at class creation.",
            "`self.items.append` looks up the class attribute when no instance attribute exists.",
            "The fixed version assigns to self, which shadows the class attribute per instance.",
            "`__repr__` uses !r so strings are quoted: the output is unambiguous.",
            "`isinstance(other, FixedCart)` keeps `==` from raising on unrelated types.",
            "`field(default_factory=list)` calls list() for every instance.",
        ],
        "expected_output": """shared: ['apple'] ['apple'] ['apple']
same list: True
fixed: FixedCart(owner='a', items=['pear']) FixedCart(owner='b', items=[])
equal by value: True False
Chunk(text='hello', source='a.md', tags=['greeting'])
Chunk(text='world', source='b.md', tags=[])
dataclass eq: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A FastAPI service returns another user's recent searches. The handler class has "
            "`history = []` at class level and appends to `self.history`. Every request shares the "
            "list, so state leaks between users and grows forever. Diagnose: print "
            "`id(self.history)` for two requests - identical - and `type(self).__dict__['history']` - "
            "non-empty. Do not clear the list in a finally block: that races under concurrency. Fix: "
            "assign `self.history = []` in __init__ (or use a dataclass with default_factory), then "
            "add a test that creates two instances, mutates one, and asserts the other is empty."
        ),
        "followups": [
            {
                "q": "__init__ versus __new__?",
                "a": "__new__ creates and returns the instance (rarely overridden, needed for immutable types); __init__ receives it and returns None. Returning anything else from __init__ is a TypeError.",
            },
            {
                "q": "Why does a mutable class attribute leak?",
                "a": "It lives on the class, and instances that never assign to that name resolve to it. Appending mutates the shared object; assigning `self.items = ...` would shadow it with an instance attribute.",
            },
            {
                "q": "Why does a dataclass reject `default=[]`?",
                "a": "Because every instance would share one list. It raises ValueError at class definition and asks for default_factory, which is called per instance.",
            },
            {
                "q": "What breaks if you define __eq__ but not __hash__?",
                "a": "The class becomes unhashable (hash is set to None), so it cannot be a dict key or set member. Define __hash__ over the same immutable fields used by __eq__, or keep the class immutable.",
            },
            {
                "q": "When is a dict better than a class?",
                "a": "For short-lived data crossing a JSON boundary with no invariants or behaviour. Move to a dataclass when fields get validated, reused, or passed around by name.",
            },
        ],
        "spoken_answer": (
            "A class holds shared behaviour and class-level constants, while each instance has its "
            "own attribute dictionary; attribute lookup checks the instance first, then the class. "
            "That is why a mutable class attribute leaks between objects and a mutable default "
            "argument leaks between calls - the classic bug I demo. __init__ initialises an object "
            "that __new__ already created, and dunders are what connect a type to print, == or with. "
            "Dataclasses generate those methods from annotations, and default_factory is the "
            "per-instance version of a default. In this repo, dataclasses like RawJob and Evaluation "
            "rely on that, and HttpClient's __enter__/__exit__ is a dunder pair that guarantees "
            "cleanup."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py RawJob uses `field(default_factory=list)` for tags and raw. What would `tags: list[str] = []` do?",
                "a": "Share one list across every RawJob, so tags added to one listing would appear on all of them - and dataclasses reject it at class definition for exactly that reason. default_factory calls list() per instance.",
            },
            {
                "q": "app/coach/evaluation.py Evaluation is a dataclass whose list fields all use default_factory. Why does that matter for a per-answer object?",
                "a": "Each Evaluation is created per answer; a shared correct_points list would mix one answer's points into another's report. default_factory gives every Evaluation its own lists, and as_dict() then serialises independent state.",
            },
            {
                "q": "app/discovery/base.py HttpClient implements __enter__ and __exit__. What does that buy?",
                "a": "`with HttpClient(settings) as http:` closes the underlying httpx client on exit even when the body raises. __exit__ calls close(); without it a long-running process leaks sockets.",
            },
            {
                "q": "app/config.py Settings exposes db_path and documents_dir as properties. Why not plain attributes?",
                "a": "They are derived from data_dir, so storing them separately would allow the two to drift. Properties compute from the single source of truth and stay read-only from outside.",
            },
            {
                "q": "app/coach/models.py uses mapped_column(default=utcnow) and default=dict. Why callables?",
                "a": "SQLAlchemy calls the default for each insert: utcnow() gives each row its own timestamp, dict gives each row its own JSON object. A bare datetime.now() would freeze one timestamp at import, and {} would share one dict.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then remove `self.items = []` from FixedCart.__init__ and "
            "predict the output. Then add __hash__ to FixedCart and explain why it must agree with "
            "__eq__."
        ),
        "common_errors": [
            "Mutable class attributes",
            "Mutable defaults in __init__",
            "Forgetting self in a method",
            "Returning a value from __init__",
            "Defining __eq__ and losing hashability",
            "A dataclass field without a default after one with a default",
        ],
        "modifications": [
            "Convert FixedCart to a frozen dataclass and observe hashability.",
            "Add __len__ and __iter__ to FixedCart.",
            "Make Cart.items a tuple and see the error on add.",
            "Add a property that rejects a negative quantity.",
        ],
        "challenge": (
            "Model an Order with line items, a total property, an invariant that quantity > 0, and "
            "__eq__/__hash__ that agree; write two tests: one for the invariant, one for equality."
        ),
        "interview": [
            {"q": "What is the difference between a class attribute and an instance attribute?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why does a dataclass reject a mutable default?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What happens if you define __eq__ without __hash__?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-inheritance-polymorphism": {
        "depth": "full",
        "intro": (
            "In one sentence: inheritance shares behaviour, but `super()` is not 'the parent' - it is "
            "the next class in the instance's MRO, which is why cooperative multiple inheritance "
            "works at all. This lesson covers overriding, C3 linearisation, duck typing, Protocol "
            "versus ABC, working code, a real broken-hierarchy bug and the follow-ups."
        ),
        "what": (
            "A subclass inherits and can override attributes and methods. super() resolves the next "
            "implementation along the MRO. Polymorphism means calling the same method on objects of "
            "different types. Python does not require a shared base: duck typing only needs the "
            "method, and Protocol documents that structurally."
        ),
        "why": (
            "Interviewers use it to test design judgement, not syntax: when is inheritance right, why "
            "did the diamond break, what does super() actually do. In real code, adapter hierarchies "
            "and plugin interfaces depend on it, and a missed super() call surfaces as an "
            "AttributeError far from the cause."
        ),
        "where": [
            "Discovery adapters sharing an HTTP client and a collect() helper",
            "LLM providers behind one generate() interface",
            "Test fakes replacing real services",
            "ORM models sharing columns",
            "Frameworks calling user hooks (FastAPI, pytest plugins)",
        ],
        "how": [
            "Class creation computes the MRO with C3 linearisation: each class after its bases, preserving their order.",
            "Attribute lookup walks the instance, then the class and its MRO.",
            "Overriding replaces a method; calling super() reaches the next MRO entry.",
            "Cooperative __init__: each class initialises itself and calls super().__init__() exactly once.",
            "Duck typing: the call site only needs the method to exist; a Protocol makes that expectation checkable by a type checker.",
            "isinstance against a Protocol raises TypeError unless it is @runtime_checkable.",
            "Composition: hold the collaborator as an attribute instead of inheriting from it.",
        ],
        "tradeoffs": [
            "Inheritance gives an is-a contract and shared code for free, but couples subclasses to the base's internals and to the MRO.",
            "Composition is more flexible and testable but requires forwarding methods and more wiring.",
            "ABC enforces the contract at instantiation and allows shared implementations; Protocol allows structural typing with no import dependency, but only checks statically (or shallowly at runtime).",
            "Deep hierarchies make super() paths hard to reason about; shallow mixins stay comprehensible.",
            "Duck typing is flexible but moves errors from class definition to call time; isinstance checks are explicit but close the set of accepted types.",
            "Overriding __init__ without super() is tempting and loses base invariants.",
        ],
        "architecture": [
            "class definition -> C3 MRO -> method resolution order list",
            "call obj.method() -> lookup along type(obj).__mro__",
            "super() -> next class after the current one in type(self).__mro__, bound to the instance",
            "Protocol: structural contract checked by a type checker; runtime_checkable adds isinstance",
        ],
        "worked_example": (
            "Worker(Notify, Retry, Base) builds an MRO of Worker, Notify, Retry, Base, object. "
            "Worker.__init__ resets the log and calls super(), which runs Notify, whose super() runs "
            "Retry, whose super() runs Base: the log is ['Notify', 'Retry', 'Base'] and no class is "
            "initialised twice. describe() composes the same chain into 'worker+retry+base'. Broken "
            "inherits the same bases but skips super().__init__(), so Base never sets self.name and "
            "describe() raises AttributeError. FileLoader and FakeLoader share no base, yet run() "
            "accepts both because both have load(); isinstance against the bare Protocol raises "
            "TypeError, while the runtime_checkable version returns True for Person and False for "
            "Robot."
        ),
        "skeleton": """# TODO: Base with state, Retry and Notify mixins that call super()
# TODO: Worker(Notify, Retry, Base) that logs init order
# TODO: print the MRO
# TODO: a Broken subclass that skips super().__init__()
# TODO: a Protocol Loader, duck-typed implementations, and isinstance with/without runtime_checkable
""",
        "implementation": """class Base:
    def __init__(self):
        self.log.append("Base")
        self.name = "base"

    def describe(self):
        return self.name


class Retry:
    def __init__(self):
        self.log.append("Retry")
        super().__init__()

    def describe(self):
        return "retry+" + super().describe()


class Notify:
    def __init__(self):
        self.log.append("Notify")
        super().__init__()


class Worker(Notify, Retry, Base):
    def __init__(self):
        self.log = []
        super().__init__()

    def describe(self):
        return "worker+" + super().describe()


worker = Worker()
print("init order:", worker.log)
print("describe:", worker.describe())
print("mro:", [cls.__name__ for cls in Worker.__mro__])


class Broken(Retry, Base):
    def __init__(self):
        self.log = []  # forgot super().__init__()


try:
    Broken().describe()
except AttributeError as exc:
    print("broken:", exc)


from typing import Protocol, runtime_checkable


class Loader(Protocol):
    def load(self) -> str: ...


class FileLoader:
    def load(self):
        return "file"


class FakeLoader:
    def load(self):
        return "fake"


def run(loader: Loader) -> str:
    return loader.load()


print("duck typing:", run(FileLoader()), run(FakeLoader()))
try:
    print(isinstance(FileLoader(), Loader))
except TypeError as exc:
    print("protocol isinstance:", type(exc).__name__)


@runtime_checkable
class Named(Protocol):
    def name(self) -> str: ...


class Person:
    def name(self):
        return "Ada"


class Robot:
    pass


print("runtime protocol:", isinstance(Person(), Named), isinstance(Robot(), Named))""",
        "line_notes": [
            "Each __init__ calls super().__init__() - that is what makes the chain cooperative.",
            "self.log is reassigned before super so every parent appends to the same list.",
            "super() in Retry resolves to Base because of the instance's MRO, not Retry's base list.",
            "Broken skips the chain, so Base.name is never set.",
            "Protocol classes are for static checking; isinstance needs @runtime_checkable.",
            "runtime_checkable only checks that names exist, not their signatures.",
        ],
        "expected_output": """init order: ['Notify', 'Retry', 'Base']
describe: worker+retry+base
mro: ['Worker', 'Notify', 'Retry', 'Base', 'object']
broken: 'Broken' object has no attribute 'name'
duck typing: file fake
protocol isinstance: TypeError
runtime protocol: True False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A plugin subclass overrides __init__ to read its own config and never calls "
            "super().__init__(). The plugin loads, then fails later with AttributeError: 'Plugin' "
            "object has no attribute 'http' when a parent method runs. Diagnose: read the traceback "
            "bottom-up, print type(obj).__mro__ and vars(obj) to see what is missing, and compare with "
            "a working sibling. Do not patch by setting the attribute manually in the subclass - you "
            "duplicate the parent's invariant. Fix: call super().__init__(...) first, then add "
            "subclass state; add a test that instantiates the subclass and exercises a base method. "
            "The multiple-inheritance variant is a diamond where both sides initialise the shared "
            "base twice - cooperative super() prevents it."
        ),
        "followups": [
            {
                "q": "What does super() actually return?",
                "a": "A proxy bound to the instance that starts lookup after the current class in type(self).__mro__. In multiple inheritance it may resolve to a sibling, not the parent written in the source.",
            },
            {
                "q": "How does C3 linearisation order the MRO?",
                "a": "It merges the bases' MROs and the list of direct bases, always taking the head that appears in no other list's tail. It guarantees a class precedes its parents and preserves declared order, and raises TypeError on an inconsistent hierarchy.",
            },
            {
                "q": "ABC or Protocol?",
                "a": "ABC when you control implementers and want enforced inheritance plus shared code. Protocol when you want structural typing across code you do not control, with no import edge. ABC checks at instantiation; Protocol at type-check time.",
            },
            {
                "q": "Why does isinstance(obj, MyProtocol) raise?",
                "a": "Protocols are static contracts; runtime checking is opt-in with @runtime_checkable. Even then it only checks method presence, not signatures or types.",
            },
            {
                "q": "When do you choose composition?",
                "a": "When the relationship is has-a, when the base has unrelated responsibilities, when behaviour must be swapped at runtime, or when the hierarchy would be deeper than two levels. Forward the few methods you need or expose the collaborator.",
            },
        ],
        "spoken_answer": (
            "Inheritance is an is-a contract: a subclass reuses and overrides behaviour, and super() "
            "is the key detail - it is not 'call my parent', it is 'call the next class in this "
            "instance's MRO'. That is what makes cooperative multiple inheritance work when every "
            "class calls super and a diamond initialises each base once. Python also does "
            "polymorphism without inheritance: duck typing only needs the method, and Protocol "
            "documents that for a type checker, with runtime isinstance available only if you mark "
            "it. I prefer composition when the relationship is has-a or when a hierarchy grows deep. "
            "In this repo, the discovery adapters are a clean template-method hierarchy: the base "
            "owns collect(), each subclass owns fetch()."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py SourceAdapter.fetch raises NotImplementedError. Why not an ABC with @abstractmethod?",
                "a": "Both enforce the contract, but NotImplementedError keeps the class instantiable and dependency-free, while ABC moves the error to construction time and adds metaclass machinery. This base also provides real behaviour - __init__, collect() - so it is a template-method base, and subclasses own fetch.",
            },
            {
                "q": "AdzunaAdapter overrides fetch but inherits collect(). What pattern is that?",
                "a": "Template method: the base fixes the shared post-processing (filter invalid jobs, dedupe by url_hash) and the subclass supplies the variable step (fetch). It is why every adapter gets consistent dedupe without copying it.",
            },
            {
                "q": "RssAdapter overrides __init__ and calls super().__init__(settings, http). What breaks without that call?",
                "a": "self.settings, self.http and self.notes are never set, so fetch() fails on self.http and the caller loses the notes channel. It sets feed_url/key/name after the super call, which is the cooperative order.",
            },
            {
                "q": "build_adapters maps 'adzuna': AdzunaAdapter and calls cls(settings, http). Why does that scale?",
                "a": "Every adapter shares one constructor signature from SourceAdapter, so the loop treats classes uniformly - polymorphism at construction. Adding a source is one dict entry plus a subclass, not a new branch in the caller.",
            },
            {
                "q": "app/domain/llm.py defines OllamaClient with generate_json and enrich_job. Why no provider base class?",
                "a": "Because callers only need the methods they call - duck typing - and there is one implementation today. A Protocol would document the expected interface without forcing a base class; adding a second provider is the moment to extract one. A premature hierarchy would be the worse trade.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then reorder Worker's bases to (Retry, Notify, Base) and "
            "predict the new init order and describe() string. Then delete Base from Broken's bases "
            "and explain the different AttributeError."
        ),
        "common_errors": [
            "Forgetting super().__init__()",
            "Using inheritance only to reuse code",
            "Assuming Python enforces an interface at runtime",
            "Initialising a base twice in a diamond",
            "Overriding a method with an incompatible signature",
        ],
        "modifications": [
            "Reorder the bases and re-run.",
            "Add a class that does not call super and observe the chain break.",
            "Rewrite Worker as composition and compare the call sites.",
            "Make Loader runtime_checkable before defining it and re-run.",
        ],
        "challenge": (
            "Take the Worker hierarchy and refactor it to composition with the same log order and "
            "describe() output; then argue which version you would ship."
        ),
        "interview": [
            {"q": "What does super() do in multiple inheritance?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "ABC versus Protocol?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Inheritance or composition - how do you decide?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "py-pytest": {
        "depth": "full",
        "intro": (
            "In one sentence: pytest is a fixture-driven function runner - it discovers `test_*`, "
            "resolves each function's parameters as fixtures, runs setup, the test and teardown, and "
            "reports one result per case. This lesson rebuilds the core in about fifty stdlib lines, "
            "maps each piece back to pytest, and covers the trade-offs and failure modes."
        ),
        "what": (
            "pytest collects test files and functions, resolves fixtures by parameter name (cached "
            "per scope), generates one test per parametrize row, and uses assertion rewriting to show "
            "the values behind a bare assert. conftest.py provides shared fixtures; markers select "
            "or configure tests."
        ),
        "why": (
            "Tests are the executable specification of the behaviour the rest of this repo relies on: "
            "the content registry, the API contracts, the scoring regressions. A runner's mechanics "
            "explain isolation, order dependence and flaky failures - the things that decide whether "
            "a suite is trusted."
        ),
        "where": [
            "CI quality gates",
            "Regression tests after a bug fix",
            "API contract tests with TestClient",
            "Content integrity tests for the deep-part modules",
            "Data pipeline checks",
        ],
        "how": [
            "Collection: import test modules, find test_ functions and Test* classes.",
            "Fixture resolution: each parameter name is looked up in the fixture registry; fixtures may request other fixtures.",
            "Scope: function (default), class, module, session - a session fixture is set up once and torn down at the end.",
            "Setup/call/teardown: a return fixture has no teardown; a yield fixture's code after yield is teardown, run LIFO.",
            "Parametrize expands one function into N cases with ids.",
            "Assertion rewriting reports the expression and the values when a bare assert fails.",
            "Reporting and selection: -x stops at the first failure, -k filters by name, --lf reruns the last failures.",
        ],
        "tradeoffs": [
            "Coverage measures executed lines, not asserted behaviour; chasing 100% produces tests that cannot fail.",
            "Unit tests are fast and precise but mock boundaries; integration tests are slow but catch wiring.",
            "Function-scoped fixtures isolate but re-run setup; session scope is fast but leaks state if mutable.",
            "Parametrize keeps a table readable but reports per row; a loop inside one test hides which row failed.",
            "Mock only at I/O boundaries; over-mocking tests the mocks.",
            "Flaky tests are worse than no tests: they teach people to re-run instead of read.",
        ],
        "architecture": [
            "collector -> fixture registry (conftest chain) -> runner (setup/call/teardown) -> reporter",
            "test id: file::class::function[param-id]",
            "scope cache: fixture value stored per scope instance",
        ],
        "worked_example": (
            "The mini runner sorts the test functions, resolves `rows` by calling `base_rows` first, "
            "appends each generator to a teardown list and unwinds it in reverse after the test. "
            "`test_fixture_is_fresh` appends 99, and `test_fixture_is_isolated` still receives "
            "[1, 2, 3]: a fresh fixture per test, exactly pytest's default function scope. "
            "`test_add_message` fails with its own message. The parametrized table runs three cases "
            "and reports only the third as failed. In real pytest the same run would be `pytest -q`, "
            "with each case reported as `test_file.py::test_add[2-3-6]`."
        ),
        "skeleton": """# TODO: registry + fixture decorator
# TODO: resolve(name) that recurses into fixture parameters
# TODO: a runner that calls test_* functions, catches AssertionError,
#       and unwinds generator teardowns in reverse
# TODO: fixtures base_rows -> rows (yield) and two tests proving isolation
# TODO: a parametrized case table with one failing row
""",
        "implementation": """FIXTURES = {}


def fixture(func):
    FIXTURES[func.__name__] = func
    return func


def resolve(name, teardowns):
    func = FIXTURES[name]
    needed = func.__code__.co_varnames[: func.__code__.co_argcount]
    args = [resolve(param, teardowns) for param in needed]
    result = func(*args)
    if hasattr(result, "__next__"):  # a generator fixture: value, then teardown
        value = next(result)
        teardowns.append(result)
        return value
    return result


def run_tests(namespace):
    passed = failed = 0
    for name, func in sorted(namespace.items()):
        if not name.startswith("test_") or not callable(func):
            continue
        teardowns = []
        try:
            params = func.__code__.co_varnames[: func.__code__.co_argcount]
            func(*[resolve(param, teardowns) for param in params])
            print(f"PASS {name}")
            passed += 1
        except AssertionError as exc:
            print(f"FAIL {name}: {exc}")
            failed += 1
        finally:
            for generator in reversed(teardowns):
                try:
                    next(generator)
                except StopIteration:
                    pass
    print(f"{passed} passed, {failed} failed")


def add(a, b):
    return a + b


@fixture
def base_rows():
    return [1, 2, 3]


@fixture
def rows(base_rows):
    data = list(base_rows)
    yield data
    print("  teardown: rows released")


def test_add():
    assert add(2, 3) == 5


def test_add_message():
    assert add(2, 2) == 5, "2 + 2 is 4"


def test_fixture_is_fresh(rows):
    assert rows == [1, 2, 3]
    rows.append(99)


def test_fixture_is_isolated(rows):
    assert rows == [1, 2, 3], "previous test leaked into this one"


CASES = [(2, 3, 5), (-1, 1, 0), (2, 3, 6)]
for index, (a, b, expected) in enumerate(CASES, start=1):
    try:
        assert add(a, b) == expected
        print(f"case {index} PASS")
    except AssertionError:
        print(f"case {index} FAIL: add({a}, {b}) != {expected}")

print("---")
run_tests(globals())""",
        "line_notes": [
            "FIXTURES is the registry: the decorator is what conftest.py does with @pytest.fixture.",
            "resolve() recurses into fixture parameters, so fixtures compose like pytest's.",
            "hasattr(result, '__next__') is how the runner tells a yield fixture from a return fixture.",
            "Teardowns are unwound reversed: LIFO, like nested context managers.",
            "The finally block guarantees teardown even when the test fails.",
            "sorted(namespace) fixes the order; pytest leaves it to file order and plugins.",
        ],
        "expected_output": """case 1 PASS
case 2 PASS
case 3 FAIL: add(2, 3) != 6
---
PASS test_add
FAIL test_add_message: 2 + 2 is 4
PASS test_fixture_is_fresh
  teardown: rows released
PASS test_fixture_is_isolated
  teardown: rows released
3 passed, 1 failed""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test passes alone (`pytest tests/test_x.py::test_one`) but fails in the full suite. "
            "Almost always shared state: a module-level cache, a session-scoped fixture mutated by "
            "an earlier test, an environment variable, or get_settings() being lru_cached from the "
            "first import. Diagnose: run the single test, then the file, then the suite; use -x and "
            "--lf to find the first failure; print ids or fixture values; finally bisect with -k. "
            "Fix the scope (function-scoped fixture, factory fixture, autouse cleanup like "
            "conftest.py's clean_db), not the assertion. If the test is flaky, look for time, "
            "randomness, network or file paths - remove them. A test that can never fail (assert "
            "inside a swallowed except, or no assert at all) is the opposite disease: check that it "
            "fails when you break the code."
        ),
        "followups": [
            {
                "q": "Function, module and session scope - how do you choose?",
                "a": "Function scope when the fixture holds mutable state or a transaction; module for expensive read-only setup; session for the database schema or a browser. Wider scope is faster but leaks state, so start narrow and widen only with evidence.",
            },
            {
                "q": "Why tmp_path instead of a fixed test file?",
                "a": "tmp_path is unique per test and cleaned by pytest, so parallel runs and repeated runs cannot collide. A fixed path leaks between tests and leaves junk behind. Use shipped read-only data for input and tmp_path for output.",
            },
            {
                "q": "When should you mock?",
                "a": "At a boundary you do not control and cannot run: network, clock, model calls, email. Keep the fake minimal and assert the call contract. Mocking internal functions couples tests to implementation.",
            },
            {
                "q": "How do you test a FastAPI endpoint without a server?",
                "a": "fastapi.testclient.TestClient wraps the ASGI app in-process; use `with TestClient(app)` so lifespan runs, override dependencies for the database or external services, and assert status codes and bodies for both success and error paths.",
            },
            {
                "q": "Why parametrize with ids?",
                "a": "One row per case gives a separate pass/fail and a readable id in the report. A loop inside one test stops at the first assert and hides which row failed. ids also make -k selection possible.",
            },
        ],
        "spoken_answer": (
            "pytest is a function runner with dependency injection. It collects test_ functions, and "
            "for each parameter name it finds a fixture - possibly composed of other fixtures - with "
            "a scope that decides how often setup runs. Yield fixtures teardown after the test, in "
            "reverse order. Parametrize turns one function into a table of cases, and assertion "
            "rewriting makes a bare assert report the actual values. I rebuilt exactly that in the "
            "lesson: a registry, recursive resolution, generator teardown, and a table - and the two "
            "fixture tests prove isolation. The practical rules are: isolate state, test behaviour, "
            "mock only boundaries, and make sure a test can actually fail. In this repo, conftest.py "
            "does the isolation with env vars set before import and a per-test database reset."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py sets JOB_AGENT_DATA_DIR and DATABASE_URL before importing app modules. Why before?",
                "a": "Because app.config.get_settings is @lru_cache(maxsize=1): the first call builds Settings from the environment and later calls return the cached object. Importing app.db.base creates the engine, which reads DATABASE_URL. Setting env afterwards would be too late and tests would hit the real data directory.",
            },
            {
                "q": "Why are _schema (session, autouse) and clean_db (function, autouse) separate fixtures?",
                "a": "Schema creation is expensive, so it runs once per session. clean_db then drops and recreates all tables before every test, so each test starts from an empty database. Two scopes, two jobs: structure once, data per test.",
            },
            {
                "q": "The client fixture uses `with TestClient(app)`. Why the context manager?",
                "a": "Entering runs the app's lifespan - init_db and sync_sources in app/api/main.py - and exiting shuts it down. A bare TestClient(app) without the context skips startup, so tests would fail on missing tables or un-synced sources.",
            },
            {
                "q": "test_coach_content.py parametrizes over sorted(TRACKS). What does that buy?",
                "a": "One test per track instead of one loop that stops at the first failure. The report names the failing track, and TRACKS comes from app.coach.models so the test fails if a track has no module.",
            },
            {
                "q": "test_coach_coding.py has test_starter_code_does_not_pass. Why test a failure?",
                "a": "A suite that only asserts success can pass even if the harness always reports passed. Asserting the starter code fails, on all cases, proves the runner can distinguish right from wrong - the negative test protects the positive ones.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a fixture `numbers` that depends on `base_rows` and a "
            "test that mutates it, and confirm isolation. Then make `rows` module-scoped and re-run to "
            "see the leak."
        ),
        "common_errors": [
            "No isolation: shared file, database or module state",
            "Testing implementation details instead of behaviour",
            "Assertions inside a swallowed except",
            "Over-mocking until the test only tests mocks",
            "Order-dependent tests",
            "One giant test with ten asserts",
        ],
        "modifications": [
            "Add a parametrize helper to the mini runner and convert CASES to it.",
            "Add a monkeypatch-style fixture that saves and restores a global.",
            "Make the rows fixture module-scoped and explain the new output.",
            "Add a test that asserts the runner reports a failure (a meta-test).",
        ],
        "challenge": (
            "Write tests/test_deep_blueprints.py that loads every deep_part_*.py, checks the required "
            "keys and exactly five followups, and exec()s each implementation against its "
            "expected_output - the same check used to verify this file."
        ),
        "interview": [
            {"q": "What makes a test flaky?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Fixture scope: when session and when function?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What makes a good assertion?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-deployment": {
        "depth": "full",
        "intro": (
            "In one sentence: deployment is everything between `python app.py` working on your "
            "laptop and the service still working tomorrow - configuration, process supervision, "
            "health checks, logs, and a way to notice failure. This lesson audits real deployment "
            "config, models a readiness probe, and grounds each idea in this repo's local-first "
            "setup."
        ),
        "what": (
            "Deployment packages an application, supplies its configuration, starts and supervises "
            "its process, exposes health, collects logs and metrics, applies migrations before "
            "dependent code, and defines rollback. For a local-first agent the 'platform' may be a "
            "Windows scheduled task and a loopback uvicorn server, not Kubernetes."
        ),
        "why": (
            "The failure modes change once nobody is watching: environment variables missing, wrong "
            "working directory, no virtual environment, a process that hangs, a port exposed to the "
            "LAN, a log nobody reads. Most production incidents are configuration and process "
            "incidents, not algorithm bugs."
        ),
        "where": [
            "Local-first dashboards on a laptop",
            "Windows Task Scheduler for daily pipelines",
            "A container behind a reverse proxy",
            "CI/CD deployment to a server",
            "Demo machines and shared workstations",
        ],
        "how": [
            "Package: pin dependencies (requirements or lockfile) and run from a reproducible environment such as .venv.",
            "Configure: read settings from the environment or config files; never bake secrets into code; validate at startup and fail fast.",
            "Bind: choose an interface - loopback for a personal dashboard, a proxy in front for public services.",
            "Supervise: uvicorn workers behind a process manager, or Task Scheduler for batch runs; set restart policy and execution time limits.",
            "Probe: /health reports dependencies; readiness decides whether traffic should arrive.",
            "Observe: structured logs to a dated file, metrics, and alerts on the error rate rather than the log size.",
            "Migrate and roll back: apply migrations before code that needs them; keep the previous version runnable.",
        ],
        "tradeoffs": [
            "Local-first is private and cheap but only runs while the machine is on and logged in; cloud is always-on but adds cost, secrets and network exposure.",
            "Multiple workers raise throughput but SQLite serialises writes: more workers can mean more 'database is locked'.",
            "Scheduled batch runs are simple and catch up after sleep, but latency is minutes; a long-running service reacts instantly but must be supervised.",
            "A deep health check catches real failures but is slow and can flap; a shallow one is fast but lies.",
            "Verbose logs are invaluable in an incident and expensive in storage and noise.",
            "Auto-migrating on startup is convenient and risky: a bad migration takes down the old version too.",
            "Exposing the dashboard to the LAN is convenient and dangerous: it can read your CV and approve applications.",
        ],
        "architecture": [
            "dashboard: start.ps1 -> app.cli serve -> uvicorn -> FastAPI app -> lifespan (init_db, sync_sources) -> access_guard middleware -> routes",
            "daily: Task Scheduler -> run_daily.ps1 -> app.cli run-daily -> discovery/scoring/prepare -> dated log file",
            "config: .env / environment -> Settings -> get_settings() (lru_cache) -> components",
            "health: /health -> database, LLM status, live_submit, daily_target",
        ],
        "worked_example": (
            "The audit loads a raw mapping over defaults, refuses when a required key is missing, "
            "redacts secrets before printing, and checks four operational rules. The healthy config "
            "prints no problems; HOST 0.0.0.0 is flagged because the dashboard should stay on "
            "loopback; PORT 70000 is out of range; PORT 'http' is not a number; the default secret "
            "key is flagged. The readiness loop models a probe: two failures then success reports "
            "'ready after 2 probe(s)', while three failures give up - a health check that retries "
            "must have a bound."
        ),
        "skeleton": """# TODO: REQUIRED keys, DEFAULTS, LOAD from a raw mapping
# TODO: redact() secrets before printing
# TODO: audit(): loopback host, numeric port in range, default secret, log level
# TODO: show() a healthy, a broken and a refused config
# TODO: wait_until_ready(probes, attempts) with a bound
""",
        "implementation": """REQUIRED = ("DATABASE_URL", "APP_SECRET_KEY")
DEFAULTS = {"HOST": "127.0.0.1", "PORT": "8077", "LOG_LEVEL": "INFO"}
LOOPBACK = ("127.0.0.1", "localhost", "::1")


def load_config(raw):
    config = {**DEFAULTS, **raw}
    missing = [key for key in REQUIRED if not config.get(key)]
    if missing:
        raise ValueError(f"missing required config: {', '.join(missing)}")
    return config


def redact(value):
    if len(value) <= 4:
        return "*" * len(value)
    return f"{value[:2]}...{value[-2:]}"


def audit(config):
    problems = []
    if config["HOST"] not in LOOPBACK:
        problems.append("bound to a non-loopback interface")
    try:
        port = int(config["PORT"])
    except ValueError:
        problems.append("port is not a number")
    else:
        if not 0 < port < 65536:
            problems.append("port out of range")
    if config["APP_SECRET_KEY"] == "change-me-in-your-own-env":
        problems.append("default secret key")
    if config["LOG_LEVEL"].upper() not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
        problems.append("invalid log level")
    return problems


def show(raw):
    try:
        config = load_config(raw)
    except ValueError as exc:
        print("refused:", exc)
        return
    safe = {key: (redact(value) if "SECRET" in key else value) for key, value in sorted(config.items())}
    print("config:", safe)
    print("problems:", audit(config) or ["none"])


show({"DATABASE_URL": "sqlite:///job.db", "APP_SECRET_KEY": "s3cret-value"})
show({"DATABASE_URL": "sqlite:///job.db", "APP_SECRET_KEY": "change-me-in-your-own-env", "HOST": "0.0.0.0", "PORT": "70000"})
show({"DATABASE_URL": "sqlite:///job.db", "APP_SECRET_KEY": "s3cret-value", "PORT": "http"})
show({"APP_SECRET_KEY": "abc"})


def wait_until_ready(probes, attempts=3):
    for attempt in range(1, attempts + 1):
        if probes[attempt - 1]:
            return f"ready after {attempt} probe(s)"
    return f"not ready after {attempts} probes"


print(wait_until_ready([False, True, True]))
print(wait_until_ready([False, False, False]))""",
        "line_notes": [
            "Merging raw over DEFAULTS means every setting has one documented default.",
            "Missing required keys raise before the server starts: fail fast beats a 500 later.",
            "Redaction happens at the edge, before values reach a log.",
            "The loopback allowlist encodes the security default, not just a convention.",
            "int(config['PORT']) is guarded because a bad env var is a deployment error, not a crash.",
            "The readiness loop bounds attempts: an unbounded probe would hang the deploy.",
        ],
        "expected_output": """config: {'APP_SECRET_KEY': 's3...ue', 'DATABASE_URL': 'sqlite:///job.db', 'HOST': '127.0.0.1', 'LOG_LEVEL': 'INFO', 'PORT': '8077'}
problems: ['none']
config: {'APP_SECRET_KEY': 'ch...nv', 'DATABASE_URL': 'sqlite:///job.db', 'HOST': '0.0.0.0', 'LOG_LEVEL': 'INFO', 'PORT': '70000'}
problems: ['bound to a non-loopback interface', 'port out of range', 'default secret key']
config: {'APP_SECRET_KEY': 's3...ue', 'DATABASE_URL': 'sqlite:///job.db', 'HOST': '127.0.0.1', 'LOG_LEVEL': 'INFO', 'PORT': 'http'}
problems: ['port is not a number']
refused: missing required config: DATABASE_URL
ready after 2 probe(s)
not ready after 3 probes""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A scheduled task exits with code 1 while the same command works in a terminal. The "
            "task's working directory is C:\\Windows\\System32, the PATH may not include the venv, "
            "and user-mapped drives may be invisible in the task's context. Diagnose: reproduce with "
            "the exact action and no profile (`powershell -NoProfile ...`), check the task's Last Run "
            "Result, and read the log run_daily.ps1 writes under %LOCALAPPDATA%\\job-agent\\logs. The "
            "repo's scripts already encode the fix: Set-Location to the project root, prefer "
            ".venv\\Scripts\\python.exe, tee output to a dated log, and exit $LASTEXITCODE so the "
            "scheduler sees the real result. Do not debug by adding sleeps or leaving the dev server "
            "running in the background; make the task's environment explicit. Verify with "
            "Start-ScheduledTask and check both the log and the task history."
        ),
        "followups": [
            {
                "q": "Why bind 127.0.0.1 by default?",
                "a": "Because the dashboard can read personal documents and approve applications. Loopback keeps it on the machine. app/api/main.py adds an access_guard that refuses non-loopback clients unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN are set - bind address and middleware are two independent layers, and both fail closed.",
            },
            {
                "q": "Why require both the env flag and the YAML switch for live submit?",
                "a": "One configuration source should not be able to enable real submissions. live_submit_effective() is env AND yaml; a copied .env or a stray YAML edit alone stays dry-run. Defence in depth for an irreversible action.",
            },
            {
                "q": "Health or readiness?",
                "a": "Health/liveness asks whether the process is alive - cheap, no dependencies. Readiness asks whether it can serve - database reachable, model available, migrations applied. Restarting on a failed liveness check is right; sending traffic on a failed readiness check is not. The repo's /health reports LLM and database state, which is closer to readiness.",
            },
            {
                "q": "Why Task Scheduler instead of a service for the daily run?",
                "a": "No admin rights, no stored password, runs as the user while logged on, catches up after sleep with StartWhenAvailable, and a two-hour execution limit stops a hung run. The cost: it does not run when nobody is logged on, which is acceptable for a personal agent.",
            },
            {
                "q": "What must exist before you expose this beyond loopback?",
                "a": "Authentication and authorisation on every action, HTTPS via a proxy, CSRF protection for the forms, rate limits, audit logging, a review of what the UI can read, and backups. The token guard is a start, not a complete answer.",
            },
        ],
        "spoken_answer": (
            "Deployment is the environment around the code: dependencies pinned in a venv, config "
            "from the environment with fail-fast validation, a process that is supervised, a health "
            "endpoint that reports real dependencies, logs someone can read, migrations applied "
            "before the code that needs them, and a rollback path. For this local-first agent, the "
            "platform is a loopback uvicorn server started by a PowerShell script and a Windows "
            "scheduled task for the daily pipeline. That choice is a trade-off - private and "
            "admin-free, but only running while the user is logged on. The two things I check first "
            "in an incident are the task's exit code and its log, and the two things I check before "
            "exposing anything are the bind address and the access guard."
        ),
        "project_drill": [
            {
                "q": "scripts/start.ps1 prefers .venv\\Scripts\\python.exe. Why?",
                "a": "The project's dependencies are pinned in that environment; a global python may be a different version or miss packages. Falling back to `python` keeps the script usable on a fresh checkout with a clear failure later, and the port/host parameters keep the dashboard local by default.",
            },
            {
                "q": "start.ps1 defaults to 127.0.0.1:8077. What changes if a user sets HOST=0.0.0.0?",
                "a": "The socket listens on every interface, but non-loopback requests still hit access_guard in app/api/main.py and get 403 unless ALLOW_REMOTE_UI=1 and a matching REMOTE_UI_TOKEN are set. Exposure needs three deliberate changes, not one - and the guard fails closed when the token is empty.",
            },
            {
                "q": "install_schedule.ps1 sets -StartWhenAvailable and a two-hour ExecutionTimeLimit. What failures do they prevent?",
                "a": "StartWhenAvailable runs a missed task after sleep instead of skipping a day. The execution limit kills a hung pipeline that would otherwise block later runs and hold the database lock. Both are cheap defaults for an unattended job.",
            },
            {
                "q": "run_daily.ps1 tees to a dated log and exits $LASTEXITCODE. Why is that deployment-critical?",
                "a": "The scheduler records the exit code, so a failing run is visible and a hung or failed one is not reported as success. The dated log is the only forensic trail for an unattended run; without it the failure is invisible. It also prints dry-run status up front, so a live run is never assumed.",
            },
            {
                "q": "app/api/routes.py /health returns llm status, live_submit and daily_target, not just 200. Why?",
                "a": "A 200 only proves the process accepts connections. Reporting model availability, the database type and the live-submit state answers 'can it actually work' - and exposes accidental live submission. A probe that cannot distinguish a degraded service from a healthy one is just a liveness check.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a rule that rejects a DATABASE_URL pointing outside "
            "the data directory and a rule that warns when LOG_LEVEL is DEBUG. Change the probe list "
            "and predict the output first."
        ),
        "common_errors": [
            "Committing secrets",
            "Running the development server in production",
            "No health check",
            "No log destination",
            "Migrating after deploying code that needs the new schema",
            "Binding to 0.0.0.0 'temporarily'",
        ],
        "modifications": [
            "Add a check that DATABASE_URL is absolute or starts with sqlite:///.",
            "Make redact keep the last four characters and re-run.",
            "Add retry/backoff to the readiness probe and compare outputs.",
            "Add a rule that rejects PORT below 1024 for non-root.",
        ],
        "challenge": (
            "Write a deploy checklist as code: given a config and a list of probe results, print a "
            "single GO/NO-GO verdict with every reason, and prove it with three scenarios."
        ),
        "interview": [
            {"q": "How do you deploy and monitor a FastAPI service?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between liveness and readiness?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep secrets out of a repo?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
