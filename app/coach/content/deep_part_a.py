"""Deep-topic blueprints, batch A.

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
    "python-decorators": {
        "depth": "full",
        "intro": (
            "In one sentence: a decorator is a callable that takes a function and returns a "
            "replacement, and `@dec` is just syntax for `func = dec(func)` applied once at "
            "definition time. This lesson covers the mechanism, `functools.wraps`, "
            "parameterised decorators, ordering, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "A decorator wraps or replaces a callable. `@repeat(3)` above `def shout` means "
            "`shout = repeat(3)(shout)`: the expression is evaluated first, then called with the "
            "function, and the result is rebound to the name. The replacement is usually a "
            "closure that keeps a reference to the original function and adds behaviour around it."
        ),
        "why": (
            "Cross-cutting behaviour - logging, timing, caching, authentication, retries, route "
            "registration - would otherwise be copy-pasted into every function or tangled inside "
            "it. A decorator keeps that concern in one place, composable and testable. Frameworks "
            "are built on it: FastAPI's `@router.get`, pytest's `@pytest.fixture`, `@dataclass`, "
            "`@property` and `@lru_cache` are all decorators."
        ),
        "where": [
            "Logging, timing and tracing wrappers around handlers or service functions",
            "Caching and memoisation (`functools.lru_cache`)",
            "Authentication and permission checks on routes",
            "Retry and rate-limit policies around flaky calls",
            "Route registration in FastAPI, fixtures in pytest, `@dataclass`, `@property`",
        ],
        "how": [
            "The `def` statement creates the function object and binds its name.",
            "The decorator expression is evaluated: for `@repeat(3)`, `repeat(3)` runs and returns a decorator.",
            "That decorator is called with the function, and the returned object is rebound to the same name.",
            "A typical wrapper is a closure: it captures the original function and forwards `*args, **kwargs`.",
            "The wrapper calls the original and returns its result - forgetting the `return` silently returns None.",
            "`functools.wraps` copies `__name__`, `__doc__`, `__module__` and `__qualname__`, and sets `__wrapped__`.",
            "Multiple decorators apply bottom-up: the one closest to `def` wraps first, the topmost wraps last.",
            "Decorators run once at import time; any state they keep lives on the returned object for the process lifetime.",
        ],
        "tradeoffs": [
            "Metadata vs transparency: `functools.wraps` preserves the public identity, but tracebacks still show the wrapper frame.",
            "Call overhead: one extra function call per invocation - negligible normally, measurable in hot loops.",
            "Hidden behaviour: a decorator that swallows exceptions or mutates arguments is hard to debug from the call site.",
            "State on the wrapper (counters, caches) is process-local and not thread-safe unless you add a lock.",
            "Parameterised decorators need three levels and are easy to get wrong; a class-based decorator can be clearer when state grows.",
            "Order changes semantics: cache-over-retry is not retry-over-cache, and auth should usually run before expensive work.",
        ],
        "architecture": [
            "definition time: decorator expression -> decorator callable -> wrapped function -> name rebound",
            "call time: caller -> wrapper closure -> original function -> return value",
            "introspection: `__wrapped__` -> original function; `functools.wraps` copies the metadata that tools read",
        ],
        "worked_example": (
            "In the code below, `@count_calls` sits above `@repeat(3)`, so "
            "`shout = count_calls(repeat(3)(shout))`: the repeat wrapper is applied first and the "
            "counting wrapper last. One call to `shout('hi')` increments the outer counter once, "
            "while the inner function runs three times and returns ['HI', 'HI', 'HI']. `shout.calls` "
            "is 1, not 3. `shout.__name__` stays 'shout' and `shout.__wrapped__` exists because both "
            "wrappers used `functools.wraps`. `greet`, decorated by `naive`, reports "
            "`__name__ == 'wrapper'` and `__doc__ is None` - the metadata was lost even though the "
            "call still works."
        ),
        "skeleton": """import functools


def naive(func):
    # TODO: wrap the function without functools.wraps
    ...


def count_calls(func):
    # TODO: keep a counter on the wrapper itself
    ...


def repeat(times):
    # TODO: return a decorator (a factory, not the wrapper)
    ...


@naive
def greet():
    \"\"\"Say hello.\"\"\"
    return "hello"


@count_calls
@repeat(3)
def shout(word):
    return word.upper()

# TODO: print greet metadata, shout results, the counter and __wrapped__
""",
        "implementation": '''import functools


def naive(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


def count_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper


def repeat(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return [func(*args, **kwargs) for _ in range(times)]
        return wrapper
    return decorator


@naive
def greet():
    """Say hello."""
    return "hello"


@count_calls
@repeat(3)
def shout(word):
    return word.upper()


print(greet.__name__, "|", greet.__doc__)
print(shout("hi"))
print(shout.calls)
print(shout.__name__)
print(hasattr(shout, "__wrapped__"))''',
        "line_notes": [
            "`@naive` is `greet = naive(greet)`: the name now points at `wrapper`, not the original function.",
            "`wrapper.calls` is an attribute on the function object, so the closure keeps state between calls.",
            "`repeat(3)` runs first and returns `decorator`; that is why the parameterised form needs three levels.",
            "Decorators apply bottom-up: `repeat` wraps `shout`, then `count_calls` wraps the result.",
            "`functools.wraps` copies `__name__` and `__doc__` and sets `__wrapped__`, which introspection tools follow.",
            "The last line shows the metadata chain survives even after two wrappers.",
        ],
        "expected_output": """wrapper | None
['HI', 'HI', 'HI']
1
shout
True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A FastAPI route decorated with a custom `@require_auth` starts failing: path and "
            "query parameters are missing (or every request gets a 422), and the OpenAPI page shows "
            "the route as `wrapper`. Diagnose before editing: print `route.__name__`, "
            "`inspect.signature(route)` and `getattr(route, '__wrapped__', None)`. If the signature is "
            "`(*args, **kwargs)`, FastAPI cannot see the declared parameters. The fix is "
            "`functools.wraps(func)` on the wrapper, which sets `__wrapped__` so `inspect.signature` "
            "follows it. Check two more things: an async endpoint wrapped by a sync wrapper returns a "
            "coroutine that is never awaited (the response is a 500 or never sent), so the wrapper must "
            "be async or must return `await func(...)`; and if the wrapper catches `HTTPException`, "
            "the intended 401 becomes a 200 or 500. Finally confirm decorator order: the route "
            "decorator must sit above the auth decorator so it registers the authenticated wrapper, "
            "not the original function."
        ),
        "followups": [
            {
                "q": "What is the difference between `@decorator` and `@decorator()`?",
                "a": "`@decorator` passes the function directly to the decorator. `@decorator()` first calls the factory with no arguments, which must return the actual decorator. The second form is what you need when the decorator takes configuration, such as `@repeat(3)`; it costs an extra level of nesting.",
            },
            {
                "q": "Why does `functools.wraps` matter in a web framework?",
                "a": "FastAPI builds dependency injection and the OpenAPI schema from the endpoint's signature. `inspect.signature` follows `__wrapped__`, which `wraps` sets, so without it the framework sees `(*args, **kwargs)` and loses path, query and body parameters. It also preserves the route name and docstring for debugging and docs.",
            },
            {
                "q": "How do you write a decorator that works on both sync and async functions?",
                "a": "Inspect the function with `inspect.iscoroutinefunction`. If it is async, return an `async def` wrapper that awaits it; otherwise return a normal wrapper. Keep `functools.wraps(func)` in both branches. A sync wrapper around an async function returns a coroutine instead of running it - a classic silent bug.",
            },
            {
                "q": "When is a class a better decorator than a closure?",
                "a": "When the decorator needs meaningful state or configuration: a class instance stores counters, a cache or options as attributes, can expose methods to inspect them, and can be subclassed. A closure is simpler for stateless wrapping. The class must implement `__call__`, and you lose some of the transparency of a plain function.",
            },
            {
                "q": "Why do decorators apply bottom-up, and give an example where order matters.",
                "a": "`@a` over `@b` over `def f` is `f = a(b(f))`, so `b` wraps first. Order matters: `@cache` over `@retry` caches the final result and skips retries on later hits, while `@retry` over `@cache` retries a cached failure but may retry a call that already succeeded. Similarly, authentication should wrap before expensive work, and a route decorator must be outermost to register the final wrapper.",
            },
        ],
        "spoken_answer": (
            "A decorator is a callable that takes a function and returns a replacement. `@dec` is "
            "assignment syntax for `func = dec(func)`, applied once when the module is imported. The "
            "usual replacement is a closure that keeps the original function and adds behaviour around "
            "it - logging, timing, caching, authentication, retries. Two things matter in practice. "
            "First, use `functools.wraps` so the wrapper keeps the name, docstring and `__wrapped__`; "
            "frameworks like FastAPI inspect signatures, so losing it breaks parameter injection. "
            "Second, order matters: decorators apply bottom-up, so `@count_calls` over `@repeat(3)` "
            "counts one outer call while the inner function runs three times. The trade-offs are a "
            "small call overhead, harder tracebacks, and wrapper state that is not thread-safe by "
            "default. In review I check that the wrapper forwards arguments, returns the result and "
            "preserves metadata."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code.py the python-decorators implementation defines `logged(func)` with `@functools.wraps(func)`. What breaks in a web framework if you drop wraps?",
                "a": "The wrapper replaces the function, so `__name__` becomes 'wrapper' and the signature becomes `(*args, **kwargs)`. FastAPI inspects the signature to build parameter injection and the OpenAPI schema, and `inspect.signature` follows `__wrapped__`, which wraps sets. Without it, declared path and query parameters disappear and every route is named 'wrapper' in logs.",
            },
            {
                "q": "app/config.py marks `get_settings` with `@lru_cache(maxsize=1)`. Why is caching the whole Settings object safe and useful here?",
                "a": "Settings are loaded once per process and treated as immutable, so one cached instance avoids re-reading YAML and environment variables on every request. `maxsize=1` keeps only the most recent call. The caveat: a test that changes environment variables must call `get_settings.cache_clear()` or it observes stale configuration.",
            },
            {
                "q": "app/api/main.py stacks `@asynccontextmanager` on `lifespan` and `@app.middleware(\"http\")` on `access_guard`. What does each decorator do?",
                "a": "`@asynccontextmanager` turns the async generator `lifespan` into an async context manager: code before `yield` runs at startup and code after it at shutdown. `@app.middleware('http')` registers `access_guard` as HTTP middleware, so it wraps every request and must `await call_next(request)` to pass control downstream. One transforms a generator's protocol; the other registers a callback.",
            },
            {
                "q": "app/db/base.py uses `@event.listens_for(engine, \"connect\")` on `_sqlite_pragmas` and `@contextmanager` on `session_scope`. How are these two decorators different in kind?",
                "a": "`event.listens_for` is a registration decorator: it attaches the function to an engine event and returns it unchanged. `contextmanager` is a transforming decorator: it converts the generator `session_scope` into an object usable in `with`, mapping the code before `yield` to setup and the code after to teardown. One adds a callback, the other changes the callable's protocol.",
            },
            {
                "q": "app/coach/routes.py puts `@router.get(\"\")` and `@router.get(\"/\")` on the same function. In what order do they apply, and what is the result?",
                "a": "Bottom-up: `@router.get('/')` registers the original function for `/`, then `@router.get('')` registers what the first returned for `''`. FastAPI's route decorator returns the function unchanged, so both paths point at the same handler. If a decorator in between wrapped the function, the second registration would see a different object - that is when order starts to matter.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change `repeat(3)` to `repeat(2)` and predict "
            "both the list and `shout.calls` before running. Finally delete `@functools.wraps` from "
            "`naive` and explain the metadata line."
        ),
        "common_errors": [
            "Forgetting to return the wrapper from the decorator",
            "Calling the function inside the decorator (`return func()`) instead of returning a wrapper",
            "Not forwarding `*args, **kwargs`",
            "Omitting `functools.wraps`, then losing the signature in frameworks",
            "A sync wrapper around an async function, returning an un-awaited coroutine",
            "Swallowing exceptions inside the wrapper",
        ],
        "modifications": [
            "Rewrite `count_calls` as a class-based decorator with a `calls` attribute and compare readability.",
            "Add a `timed` decorator using `time.perf_counter` and run it on a function with a loop.",
            "Add an optional-argument decorator `@repeat` that works both with and without parentheses.",
        ],
        "challenge": (
            "Implement `@retry(times, exceptions)` that retries only the listed exception types, "
            "preserves the last traceback, and keeps metadata. Then decide whether it belongs above "
            "or below a cache decorator and justify it with a failure scenario."
        ),
        "interview": [
            {"q": "How does a decorator change a function's identity, and why does functools.wraps matter?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Write a retry decorator with backoff. Where do you put it relative to a cache?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What breaks when a sync decorator wraps an async function?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-iterators-generators": {
        "depth": "full",
        "intro": (
            "In one sentence: a generator produces values one at a time and suspends its frame at "
            "each `yield`, so a pipeline can process an endless stream in constant memory. This "
            "lesson covers the iterator protocol, laziness, single use, `yield from`, the "
            "trade-offs, working code and the follow-ups."
        ),
        "what": (
            "A generator function contains `yield`. Calling it does not run the body; it returns a "
            "generator object that implements the iterator protocol (`__iter__` returns itself, "
            "`__next__` resumes the frame). Each `next` runs until the next `yield`, hands the value "
            "out, and freezes the frame - locals, instruction pointer and all. When the function "
            "returns, the generator raises `StopIteration` and is exhausted."
        ),
        "why": (
            "A list of a million rows costs a million objects; a generator costs one frame and one "
            "item at a time. That is what makes streaming files, database cursors, paginated APIs "
            "and RAG ingestion practical: memory stays flat, the first result arrives before the "
            "last is computed, and stages compose without intermediate lists. The price is single "
            "use and errors that surface only when someone consumes the stream."
        ),
        "where": [
            "Reading a large file line by line instead of loading it",
            "Database cursors and ORM `yield_per` streaming",
            "Batching items for an embedding model or an HTTP API",
            "FastAPI yield dependencies: session setup and teardown around a request",
            "Async generators for streaming responses and server-sent events",
            "RAG ingestion: load -> clean -> chunk -> embed, one document at a time",
            "`itertools` pipelines and infinite sequences",
        ],
        "how": [
            "`iter(obj)` calls `__iter__`; `next(it)` calls `__next__`; `StopIteration` signals the end.",
            "A generator function, when called, returns a generator object without executing the body.",
            "`next()` runs to the next `yield`, returns that value, and suspends the frame.",
            "Resuming continues right after the `yield`; local variables keep their values.",
            "On return, the generator raises `StopIteration`; later `next` calls raise it immediately.",
            "A `for` loop calls `iter` once, then `next` until `StopIteration`, which it swallows.",
            "`yield from sub` delegates to a sub-iterator, forwarding values (and `send`/`throw`), and evaluates to its return value.",
            "A generator expression `(f(x) for x in xs)` is lazy; a list comprehension is eager.",
            "A generator is its own iterator (`iter(gen) is gen`), so it cannot be rewound.",
        ],
        "tradeoffs": [
            "Memory vs replay: O(1) memory but one pass - materialise a list if you need len, indexing or a second pass.",
            "Laziness defers exceptions: a bad row raises at consumption time, far from the source; validate eagerly when that matters.",
            "Per-item speed: generators pay a frame switch per item; for small data a list loop can be faster.",
            "Pipeline depth: each stage adds overhead; one fused loop can beat four chained generators.",
            "Resource lifetime: a generator holding a file or session keeps it open until exhausted or closed; use `finally` or a context manager.",
            "Infinite sources need a bound (`itertools.islice`, a `take` stage).",
            "Generators are not thread-safe or task-safe: sharing one between consumers loses items.",
        ],
        "architecture": [
            "producer: generator function -> generator object (one frame with suspended state)",
            "consumer: for loop -> iter()/next() -> value ... -> StopIteration",
            "pipeline: source -> transform -> filter -> take; one item flows through all stages at a time",
        ],
        "worked_example": (
            "`numbers(3)` is called but prints nothing: a generator function only creates the "
            "object. The first `next` prints start and yield 0, then returns 0. The second prints "
            "yield 1 and returns 1. `list(gen)` drains the rest: it prints yield 2, collects 2, "
            "prints done, and stops. The second `list(gen)` is [] because the generator is "
            "exhausted - it is its own iterator. The pipeline "
            "`take(only(parse(logs), 'ERROR'), 2)` pulls one line at a time through three stages: "
            "two ERROR messages are produced and the rest of the log is never parsed. The second "
            "`list(pipeline)` is empty for the same single-use reason."
        ),
        "skeleton": """def numbers(n):
    # TODO: print, then yield each number
    ...


def parse(lines):
    # TODO: yield (level, message)
    ...


def only(records, level):
    # TODO: filter lazily
    ...


def take(records, n):
    # TODO: stop after n without building a list
    ...


gen = numbers(3)
# TODO: show that nothing runs until next()
# TODO: show exhaustion and that a second pass is empty
""",
        "implementation": """def numbers(n):
    print("start")
    for i in range(n):
        print("yield", i)
        yield i
    print("done")


gen = numbers(3)
print(next(gen))
print(next(gen))
print(list(gen))
print(list(gen))


def parse(lines):
    for line in lines:
        level, _, message = line.partition(" ")
        yield level, message


def only(records, level):
    for record in records:
        if record[0] == level:
            yield record[1]


def take(records, n):
    for i, record in enumerate(records):
        if i == n:
            return
        yield record


def chain(*iterables):
    for it in iterables:
        yield from it


logs = ["INFO started", "ERROR disk full", "INFO ready", "ERROR timeout", "ERROR retry"]
pipeline = take(only(parse(logs), "ERROR"), 2)
print(list(pipeline))
print(list(pipeline))
print(list(chain([1, 2], (3, 4))))""",
        "line_notes": [
            "`numbers(3)` prints nothing: calling a generator function only creates the object.",
            "The first `next` prints start and yield 0, then hands 0 back; the frame is frozen mid-loop.",
            "The second `next` resumes at i = 1 - the loop state survived the suspension.",
            "`list(gen)` drains the rest: it prints yield 2 and done, collects [2], and stops.",
            "The second `list(gen)` is []: a generator is its own iterator and cannot rewind.",
            "`take` stops pulling after n items, so upstream stages do no work for the remaining lines.",
            "`yield from it` forwards every value from each iterable into one flat stream.",
        ],
        "expected_output": """start
yield 0
0
yield 1
1
yield 2
done
[2]
[]
['disk full', 'timeout']
[]
[1, 2, 3, 4]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A FastAPI endpoint suddenly returns empty data on the second request, and the logs show "
            "the database session was reused after it closed. The cause: a generator (a yield "
            "dependency or a helper wrapping one) was stored on a module global instead of being "
            "created per request, so the second request received an exhausted generator and its "
            "session teardown had already run. Diagnose with `id(gen)` in the logs and "
            "`inspect.getgeneratorstate(gen)`: GEN_SUSPENDED means teardown has not run yet, "
            "GEN_CLOSED means it has. Never cache a request-scoped generator. Fix by creating a fresh "
            "generator per request, putting cleanup in `finally`, and closing explicitly if you "
            "consume it yourself. A second flavour of the same bug: a function returns a generator "
            "that reads a file after the `with open(...)` block exited - iteration then raises "
            "`ValueError: I/O operation on closed file`. Consume inside the `with`, or return a "
            "list. A generator's `finally` runs only on exhaustion, close, or collection."
        ),
        "followups": [
            {
                "q": "What is the difference between an iterator and a generator?",
                "a": "Every generator is an iterator; the reverse is not true. An iterator is anything with `__iter__` and `__next__`; a generator is one convenient way to create one with `yield`. A class can implement the iterator protocol without being a generator, and that is the right choice when you need extra state or methods.",
            },
            {
                "q": "If a generator is never exhausted, when does its `finally` run?",
                "a": "When it is closed (`gen.close()`), when it is garbage-collected (CPython usually frees it promptly by reference counting, but that is not guaranteed), or when the surrounding construct exits. Resource-holding generators should therefore be used through a context manager or `contextlib.closing`, not left to the garbage collector.",
            },
            {
                "q": "When would you return a list instead of a generator?",
                "a": "When the data is small, when you need len, indexing, sorting or a second pass, when you want errors raised eagerly at call time instead of at consumption, or when the consumer is eager anyway. Materialising is also easier to debug because the whole result is visible at once.",
            },
            {
                "q": "How does `send` work?",
                "a": "`yield expr` is an expression: `gen.send(value)` resumes the generator and makes `value` the result of the yield. It is how coroutines were written before `async`/`await`; `throw` raises at the yield point and `close` raises `GeneratorExit`. Most application code should use plain `for` iteration instead.",
            },
            {
                "q": "Why does `yield from` matter beyond flattening?",
                "a": "It delegates the whole protocol: values, `send`, `throw` and `close` pass through, and the expression evaluates to the sub-generator's `return` value. A manual loop would lose return values and send semantics, which is why `yield from` is the correct way to compose generators.",
            },
        ],
        "spoken_answer": (
            "A generator is a function with `yield`. Calling it does not run the body; it returns a "
            "generator object that is its own iterator. Each `next` runs until the next yield, hands "
            "the value out, and suspends the frame with its locals intact. When the function returns "
            "it raises StopIteration and is exhausted for good. That gives constant-memory "
            "pipelines: file lines, database cursors, batches for embeddings, FastAPI dependencies "
            "that need teardown after the response. The costs are single use - no rewind, no len - "
            "deferred exceptions that surface far from their cause, and resource lifetime: a "
            "generator holding a file or session keeps it open until exhausted, closed, or "
            "collected. `yield from` delegates to a sub-generator. I choose generators for streams, "
            "and lists when I need to replay, index or debug eagerly."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py `get_session` is a generator dependency that yields a Session. Why a generator instead of a function that returns a session?",
                "a": "The code after `yield` is teardown: FastAPI resumes the generator after the response, so `session.commit()` runs on success and `session.rollback()` on an exception, then `finally` closes it. A plain return would leave nobody to close the session, leaking connections. The generator keeps setup and cleanup in one place.",
            },
            {
                "q": "app/discovery/jsonld.py `_iter_nodes` is recursive and uses `yield from`. Why not build a list of nodes?",
                "a": "JSON-LD nests arbitrarily through lists, `@graph`, `itemListElement` and `mainEntity`; a recursive generator walks any shape without knowing its depth and yields nodes as they are found. Building a list would allocate every node and still need the same recursion. `yield from` forwards each child value, so the caller sees one flat stream.",
            },
            {
                "q": "app/api/main.py `lifespan` is an async generator passed to `@asynccontextmanager`. What is the role of its single `yield`?",
                "a": "It separates startup from shutdown: everything before `yield` (ensuring directories, `init_db`, syncing sources) runs before the app serves requests, and everything after runs when the app stops. The context manager protocol drives the generator, so the yield is a boundary, not a value someone consumes.",
            },
            {
                "q": "The `batches` generator in app/coach/content/mentor_code.py (python-generators) uses `range(0, len(items), size)` and slicing. Why is the last batch shorter?",
                "a": "`range` stops before `len(items)` and slicing clamps to the end, so `items[start:start + size]` returns fewer than `size` elements for the final start. For seven items and size 3 the starts are 0, 3 and 6: [0, 1, 2], [3, 4, 5], [6]. That is the desired chunking behaviour, and it is why callers must not assume every batch is full.",
            },
            {
                "q": "app/coach/content/mentor_code_ui.py has `chunks(data, size)` yielding `(offset, chunk)` for uploads and `walk()` using `yield from`. What is the practical difference between yielding a value and yielding from a child?",
                "a": "`yield (offset, chunk)` hands one tuple to the caller. `yield from child.walk()` delegates the whole iteration to the child generator, forwarding every value - and send/throw semantics - until the child is exhausted. It flattens a tree traversal without an intermediate list.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the pipeline to `take(..., 1)` and count how many "
            "`yield` lines print - prove the upstream stops early. Finally reuse `pipeline` once "
            "more and explain the empty list."
        ),
        "common_errors": [
            "Reusing an exhausted generator and expecting the data again",
            "Returning a generator that reads a closed file or session",
            "Calling len() or indexing a generator",
            "Assuming the function body ran at call time",
            "Mixing eager and lazy stages by accident",
            "Sharing one generator between threads or tasks",
            "Forgetting that exceptions surface at consumption, not creation",
        ],
        "modifications": [
            "Rewrite `only(parse(logs), 'ERROR')` as a generator expression and compare readability.",
            "Replace `take` with `itertools.islice` and check that the output is identical.",
            "Add a `finally: print('cleanup')` to `numbers` and close the generator early.",
            "Add a `send`-based running total to see two-way communication.",
        ],
        "challenge": (
            "Implement `chunked(iterable, size)` that works on any iterable (not just sequences) "
            "without slicing, plus a `take` stage. Prove with an infinite source "
            "(`itertools.count`) that memory stays constant, and explain where the final partial "
            "chunk goes."
        ),
        "interview": [
            {"q": "When would you choose a generator over a list, and when not?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does a FastAPI yield dependency use the generator protocol?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What happens to a generator's finally block if it is never exhausted?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-async": {
        "depth": "full",
        "intro": (
            "In one sentence: `async def` creates a coroutine, and the event loop runs many "
            "coroutines on one thread by switching only at `await` points - which is why async "
            "speeds up waiting for I/O but never speeds up CPU work. This lesson covers the "
            "mechanism, scheduling, blocking, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "A coroutine is a function that can suspend at `await`. The event loop is a "
            "single-threaded scheduler with a ready queue, a selector for I/O readiness and timers. "
            "Awaiting a future yields control back to the loop, which runs another ready task; when "
            "the awaited operation completes, the task is rescheduled. `asyncio.gather` and "
            "`create_task` give concurrency (interleaving), not parallelism."
        ),
        "why": (
            "For I/O-bound work - network calls, database waits, LLM fan-out - most of the time is "
            "spent waiting. Threads cost memory and context switches and are capped; async lets one "
            "process hold thousands of in-flight waits cheaply. But the cooperative model has a "
            "sharp edge: any blocking call freezes every task, because there is no preemption. "
            "Understanding that edge is what interviewers probe."
        ),
        "where": [
            "Web servers such as FastAPI on Uvicorn",
            "HTTP clients (`httpx.AsyncClient`) and async database drivers",
            "Streaming responses and websockets",
            "Fan-out to several LLM or service calls with `gather`",
            "Timeouts, cancellation and background tasks",
        ],
        "how": [
            "Calling `async def` returns a coroutine object; nothing runs until it is awaited or scheduled.",
            "`asyncio.run(main())` creates a loop, runs main to completion, cancels leftovers and closes.",
            "`await coro` drives the coroutine; `await future` suspends the task and registers a callback.",
            "The loop takes ready callbacks from its queue, runs each until it yields, then takes the next.",
            "`asyncio.sleep(0)` yields on purpose: other ready tasks get a turn (cooperative round-robin).",
            "`gather` wraps awaitables in tasks, starts them all, and returns results in input order.",
            "`create_task` schedules immediately; a task with no live reference can be garbage-collected.",
            "A blocking call (`time.sleep`, `requests.get`, heavy compute) never yields, so the loop cannot switch.",
            "Cancellation is delivered as `CancelledError` at the await point; `finally` blocks run while unwinding.",
        ],
        "tradeoffs": [
            "Throughput vs complexity: async scales many waits, but it is viral - one blocking library spoils the path.",
            "Concurrency vs latency: gather cuts total time for independent I/O, not the latency of one call.",
            "Threads vs async: threads are preemptive and work with blocking libraries; async needs async-aware clients and explicit yielding.",
            "CPU work: the GIL and a single thread mean async cannot parallelise computation; use processes.",
            "Unbounded gather can exhaust connections, file descriptors or memory; a semaphore bounds it.",
            "Debugging: tracebacks cross await boundaries, and exceptions in orphan tasks are easy to lose.",
            "Cancellation: swallowing CancelledError breaks timeouts and shutdown.",
        ],
        "architecture": [
            "event loop: ready queue + selector (I/O readiness) + timer heap",
            "coroutine: a resumable frame; task: coroutine + future + scheduling state",
            "await chain -> I/O registration -> callback -> task rescheduled",
        ],
        "worked_example": (
            "The first `gather` starts a and b in order. a yields twice, b yields once, so the ready "
            "queue finishes b first: the output is start a, start b, end b, end a - yet the printed "
            "result is ['A', 'B'] because `gather` returns results in input order, not completion "
            "order. `create_task` schedules c and d immediately, and each finishes after its single "
            "yield. In the blocking demo, `time.sleep` inside `blocker` never yields, so `waiter` "
            "cannot even print its start until blocker returns: blocker start, blocker end, waiter "
            "start, waiter end. The sleep did nothing for concurrency."
        ),
        "skeleton": """import asyncio
import time


async def fetch(name, ticks):
    # TODO: print, yield the requested number of times, return the name
    ...


async def blocker():
    # TODO: a blocking call inside a coroutine
    ...


async def waiter():
    # TODO: an await that would let others run
    ...


async def main():
    # TODO: gather two fetches and print the results
    # TODO: gather blocker() with waiter() and explain the order
    ...


asyncio.run(main())
""",
        "implementation": """import asyncio
import time


async def fetch(name, ticks):
    print("start", name)
    for _ in range(ticks):
        await asyncio.sleep(0)
    print("end", name)
    return name.upper()


async def blocker():
    print("blocker start")
    time.sleep(0.05)
    print("blocker end")


async def waiter():
    print("waiter start")
    await asyncio.sleep(0)
    print("waiter end")


async def main():
    print(await asyncio.gather(fetch("a", 2), fetch("b", 1)))
    tasks = [asyncio.create_task(fetch("c", 1)), asyncio.create_task(fetch("d", 1))]
    print(await asyncio.gather(*tasks))
    print("--- blocking call ---")
    await asyncio.gather(blocker(), waiter())


asyncio.run(main())""",
        "line_notes": [
            "`asyncio.run` owns the loop for the whole program; nesting it inside a running loop is an error.",
            "`await asyncio.sleep(0)` yields once; the task goes to the back of the ready queue.",
            "`gather` returns results in argument order, regardless of completion order.",
            "`create_task` starts the coroutine immediately; `gather` then only waits for the results.",
            "`time.sleep` blocks the OS thread, so the loop cannot run `waiter` during it.",
            "The blocking demo prints waiter's lines only after blocker finishes - that is the whole bug.",
        ],
        "expected_output": """start a
start b
end b
end a
['A', 'B']
start c
start d
end c
end d
['C', 'D']
--- blocking call ---
blocker start
blocker end
waiter start
waiter end""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An async service is fast with one user and collapses under a handful: CPU stays low "
            "and requests queue. That signature means the event loop is blocked, not saturated. "
            "Diagnose with loop lag: a watchdog task that sleeps 0.1 s and measures how late it "
            "wakes, logging the pending tasks from `asyncio.all_tasks()`. Enable "
            "`PYTHONASYNCIODEBUG=1` (or `loop.set_debug(True)`) to log slow callbacks, and take a "
            "stack dump to see where the loop sits. The usual culprits: `requests` or another sync "
            "HTTP client, `time.sleep`, a synchronous DB driver, file I/O, password hashing, pandas. "
            "Fix with the async client/driver, offload with `asyncio.to_thread`/`run_in_executor`, or "
            "make the endpoint sync so it runs in the threadpool. Do not 'fix' it by adding workers - "
            "every worker still blocks. Also check orphan tasks: an exception in a task nobody "
            "awaited surfaces only at garbage collection, and the request silently returns a wrong "
            "result. Keep references and await them, or use `gather(..., return_exceptions=True)`."
        ),
        "followups": [
            {
                "q": "Does async make CPU-bound code faster?",
                "a": "No. There is one thread and one GIL: async only interleaves waits. CPU work blocks every task while it runs. For CPU-bound work use a process pool or separate worker processes, or accept that the request occupies the loop.",
            },
            {
                "q": "Coroutine, task, future - what is the difference?",
                "a": "A coroutine is the object returned by calling `async def` - lazy and awaitable. A task is a coroutine scheduled on the loop, running concurrently with others. A future is the low-level placeholder for a result that a callback will set; tasks are futures with coroutines attached.",
            },
            {
                "q": "What happens if you call an async function without awaiting it?",
                "a": "Nothing runs. You get a coroutine object, and when it is collected Python warns 'coroutine was never awaited'. Use `await`, `create_task` or `gather` to actually drive it.",
            },
            {
                "q": "Why does `await asyncio.sleep(0)` help?",
                "a": "It explicitly yields to the loop, letting other ready tasks run - useful for fairness, tests and demonstrating interleaving. It is not a fix for a blocking call: if the code never reaches the await, it does nothing.",
            },
            {
                "q": "How do timeouts and cancellation work?",
                "a": "`asyncio.wait_for` or `asyncio.timeout` cancels the task and raises TimeoutError. Cancellation raises CancelledError at the await point and `finally` blocks run while unwinding. Clean up, then re-raise CancelledError; `asyncio.shield` protects an inner task when the outer one is cancelled.",
            },
        ],
        "spoken_answer": (
            "Async is cooperative concurrency on one thread. An `async def` call returns a "
            "coroutine; the event loop runs it until it awaits something that is not ready, then "
            "switches to another task. That is why async helps I/O-bound work - the thread is free "
            "to do other things while waiting - and never helps CPU-bound work, because nothing "
            "yields during computation. The failure mode is a blocking call inside a coroutine: "
            "`time.sleep`, a sync HTTP or database client, heavy parsing. It never yields, so every "
            "task on that loop stalls, and the CPU can look idle while latency explodes. I diagnose "
            "that with loop-lag monitoring and stack dumps, fix it with async libraries or "
            "`asyncio.to_thread`, and bound concurrency with a semaphore. `gather` is for "
            "independent fan-out, `create_task` for fire-and-keep, and timeouts for cancellation."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py's `access_guard` middleware is `async def` and awaits `call_next(request)`. Why must it be async?",
                "a": "Middleware wraps the entire request. `call_next` is an awaitable that runs the downstream app; only an async middleware can await it without blocking the loop. If it did blocking work between receiving the request and calling next, every request in that worker would wait.",
            },
            {
                "q": "app/api/routes.py has dozens of sync `def` endpoints and exactly one `async def` endpoint, `harness_submit`. What is the risk in that one?",
                "a": "`harness_submit` runs on the event loop but calls the blocking SQLAlchemy `session.get` and renders a template. While it waits on SQLite, no other request on that worker can run. A sync `def` would be dispatched to the threadpool and block only its own thread. Either keep the endpoint sync or offload the blocking part with `await asyncio.to_thread(...)`.",
            },
            {
                "q": "app/coach/routes.py has async submit endpoints (`api_answer`, `aptitude_submit`, `verbal_submit`, `reasoning_submit`) that take the sync `Session = Depends(get_session)`. Why does the dependency's syncness not make them safe?",
                "a": "FastAPI can run a sync dependency in the threadpool, but the session it yields is used inside the async endpoint body. The dependency setup is offloaded; the endpoint's own `session.get`, queries and `commit` are not. They still run on the loop and block it. Async correctness is about every blocking call in the path, not just the dependency.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py's python-async example wraps `blocking_db_call` in `asyncio.to_thread`. What does that buy, and what does it not fix?",
                "a": "`to_thread` runs the blocking function in a worker thread and returns an awaitable, so the loop stays free while the database call waits. It does not make the call faster, does not remove the GIL for CPU-bound code, and consumes a thread from a bounded pool. A native async driver is better when one exists.",
            },
            {
                "q": "app/coach/content/backend.py contains the question `be-blocking-async` (topic be-async-endpoints) about `requests.get` inside an async endpoint. How does the repo's own code relate to the answer?",
                "a": "The answer says blocking calls never yield, so the loop cannot schedule other tasks, and names the fixes: an async client, `asyncio.to_thread`/`run_in_executor`, or a normal `def` endpoint. Most of the repo's endpoints are sync `def`, consistent with that advice. The few `async def` endpoints that use the sync Session are exactly the pattern the question warns about - a good honest trade-off to raise in an interview.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change `fetch(\"b\", 1)` to `fetch(\"b\", 3)` and predict "
            "the new start/end order before running. Finally replace the `time.sleep` in `blocker` "
            "with `await asyncio.sleep` and explain why waiter now interleaves."
        ),
        "common_errors": [
            "Forgetting `await`, so the coroutine never runs",
            "Calling `asyncio.run` inside an already running loop",
            "Blocking calls inside `async def`",
            "Creating tasks without keeping a reference",
            "Unbounded `gather` fan-out",
            "Swallowing `CancelledError`",
            "Assuming `gather` returns completion order",
            "Using async for CPU-bound work",
        ],
        "modifications": [
            "Wrap `fetch` with `asyncio.wait_for(..., timeout=...)` and observe the TimeoutError.",
            "Add an `asyncio.Semaphore(1)` around `fetch` and compare the ordering.",
            "Use `asyncio.as_completed` to print results in completion order.",
            "Replace `gather` with sequential awaits and explain the difference in total time.",
        ],
        "challenge": (
            "Build a bounded fan-out helper: run N async jobs, at most K at a time with a "
            "semaphore, preserve input order in the result, retry transient failures, and cancel "
            "the remaining jobs on the first fatal error. Explain which part is concurrency and "
            "which is just bookkeeping."
        ),
        "interview": [
            {"q": "Explain how the event loop runs two coroutines at once on one thread.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "An async service is slow under load with low CPU. How do you diagnose it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "gather vs create_task vs wait - when do you use each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "python-exceptions": {
        "depth": "full",
        "intro": (
            "In one sentence: an exception is an object that unwinds the call stack until some "
            "`except` clause claims it, and a retry is a loop that decides which failures deserve "
            "another attempt. This lesson covers the mechanism, `else`/`finally`, chaining, retry "
            "policy, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "`try` marks a protected block; `except` matches exception classes (subclasses "
            "included, first match wins); `else` runs only on success; `finally` always runs. "
            "`raise` starts propagation, and an uncaught exception ends the thread after printing "
            "the traceback. A retry catches a narrow class of transient errors, repeats a bounded "
            "number of times with backoff, and either succeeds or re-raises the last failure."
        ),
        "why": (
            "Return codes are easy to ignore and mix error and success values; exceptions separate "
            "the happy path from failure and force someone, at some layer, to decide. But "
            "exceptions are also where reliability is won or lost: retrying a 404 wastes time, "
            "retrying a payment duplicates a charge, swallowing an error hides a bug, and a "
            "missing rollback leaves a session dirty. The interview question is rarely 'what is "
            "try/except' - it is 'which errors do you retry, and how do you know?'"
        ),
        "where": [
            "Network and HTTP calls",
            "Database transactions",
            "File, JSON and PDF parsing",
            "API boundaries mapping domain errors to status codes",
            "Background jobs and message queues",
            "Validation and user input",
        ],
        "how": [
            "`raise` creates the exception object with a traceback and starts unwinding frames.",
            "Each frame's `try` checks its `except` clauses in order; the first matching class handles it.",
            "Matching uses `isinstance`, so `except Exception` catches subclasses you never named.",
            "If nothing matches, the exception continues to the caller; at the top it terminates the thread.",
            "`else` runs only when the `try` block finished without an exception; `finally` always runs.",
            "Inside a handler, a bare `raise` re-raises the same exception with its original traceback.",
            "`raise NewError(...) from exc` sets `__cause__` and prints an explicit chain; raising inside a handler sets `__context__` even without `from`.",
            "`with` is `try/finally` in disguise: `__exit__` receives the exception information.",
            "A retry loop classifies the error, checks the attempt budget, waits (ideally with jitter), and finally succeeds or re-raises the last error.",
        ],
        "tradeoffs": [
            "Broad `except Exception` at a boundary (log, convert, respond) is fine; in the middle it hides bugs.",
            "Retries improve transient success but amplify load on a failing service; cap attempts, add jitter, honour Retry-After.",
            "Retries add latency; the per-attempt timeout must fit inside the caller's budget.",
            "Custom hierarchies clarify handling at module boundaries but become noise if every error gets a class.",
            "EAFP (try/except) is race-free and fast when errors are rare; LBYL (checks) is clearer when errors are common.",
            "Swallowing (`pass`) is the worst option; log with context and re-raise or return a typed error.",
            "Chaining preserves diagnosis but can leak internals if the message reaches an API response.",
        ],
        "architecture": [
            "raise -> unwind -> handler match -> handler -> else/finally",
            "retry: attempt -> classify -> backoff -> attempt ... -> success or raise last",
            "boundary: domain error -> HTTP status + consistent body",
        ],
        "worked_example": (
            "`retry(flaky)` runs `flaky` three times: attempts 1 and 2 raise TransientError, each is "
            "printed and retried, and attempt 3 returns 'ok'. The permanent-error demo shows the "
            "other branch: `retry(always_permanent, tries=2)` prints permanent on 1 and re-raises "
            "immediately - there is no second attempt. In `divide(6, 3)` the else block prints "
            "before finally; in `divide(1, 0)` the handler prints, returns None, and finally still "
            "runs. `load({})` shows chaining: the ValueError says 'config needs a timeout' and its "
            "cause is the KeyError, both visible in the output and in a traceback."
        ),
        "skeleton": """class TransientError(Exception):
    ...


def flaky():
    # TODO: fail twice, then succeed
    ...


def retry(func, tries=3):
    # TODO: loop, catch only transient errors, re-raise the last one
    ...


def divide(a, b):
    # TODO: try / except ZeroDivisionError / else / finally
    ...


def load(config):
    # TODO: translate KeyError into ValueError with `from`
    ...
""",
        "implementation": """import time


class TransientError(Exception):
    pass


class PermanentError(Exception):
    pass


attempts = 0


def flaky():
    global attempts
    attempts += 1
    if attempts < 3:
        raise TransientError(f"attempt {attempts} failed")
    return "ok"


def retry(func, tries=3, base_delay=0.0):
    last = None
    for attempt in range(1, tries + 1):
        try:
            result = func()
        except TransientError as exc:
            last = exc
            print(f"retryable on {attempt}: {exc}")
            if attempt < tries:
                time.sleep(base_delay * 2 ** (attempt - 1))
        except PermanentError as exc:
            print(f"permanent on {attempt}: {exc}")
            raise
        else:
            print(f"succeeded on {attempt}")
            return result
    raise last


print(retry(flaky))


def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("cannot divide")
        return None
    else:
        print("else runs only without an exception")
        return result
    finally:
        print("finally always runs")


print(divide(6, 3))
print(divide(1, 0))


def load(config):
    try:
        return config["timeout"]
    except KeyError as exc:
        raise ValueError("config needs a timeout") from exc
    finally:
        print("load finished")


try:
    load({})
except ValueError as exc:
    print(type(exc).__name__, "|", exc, "| cause:", type(exc.__cause__).__name__)


def always_permanent():
    raise PermanentError("bad request")


try:
    retry(always_permanent, tries=2)
except PermanentError as exc:
    print("gave up:", exc)""",
        "line_notes": [
            "`last` keeps the last exception object so the loop can re-raise it after the final attempt.",
            "Only TransientError is retried; PermanentError is printed and re-raised immediately.",
            "`else` runs only when no exception escaped the try block - it is the success path.",
            "`finally` runs on both paths, including the early return from the handler.",
            "`raise ... from exc` sets `__cause__`, so the traceback shows both errors.",
            "A bare `raise` inside a handler preserves the traceback; `raise last` re-raises the stored object.",
        ],
        "expected_output": """retryable on 1: attempt 1 failed
retryable on 2: attempt 2 failed
succeeded on 3
ok
else runs only without an exception
finally always runs
2.0
cannot divide
finally always runs
None
load finished
ValueError | config needs a timeout | cause: KeyError
permanent on 1: bad request
gave up: bad request""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly job 'sometimes works' but the data is half-written, and the logs show "
            "retries. Diagnose in this order. (1) Read the exception classes: is it retrying a "
            "400/404 or a programming error like TypeError that can never succeed? (2) Check "
            "idempotency: if the failed operation was a POST that already reached the server, a "
            "retry can duplicate it - you need a dedupe key, not more retries. (3) Check the final "
            "failure path: if the loop returns None on exhaustion, the caller treats failure as "
            "success; re-raise or return a typed failure. (4) Check the transaction: is there a "
            "rollback before the retry? app/db/base.py's get_session rolls back and re-raises for "
            "exactly that reason. (5) Check backoff: a zero delay turns a rate limit into a hammer. "
            "Fix by classifying errors, bounding attempts and total time, adding jitter, logging "
            "attempt numbers with the traceback, and proving with a test that a permanent error is "
            "attempted exactly once."
        ),
        "followups": [
            {
                "q": "except Exception vs a bare except?",
                "a": "A bare `except` catches BaseException, including KeyboardInterrupt and SystemExit, so Ctrl-C stops working. `except Exception` covers ordinary errors and lets process-terminating exceptions through. Catch the narrowest class you can handle, and log the rest.",
            },
            {
                "q": "When do you use else?",
                "a": "For code that should run only after the try block succeeded, and whose own exceptions should not be caught by the same handlers. It keeps the protected block small and makes the success path explicit.",
            },
            {
                "q": "What does `raise ... from` do?",
                "a": "It sets `__cause__` and prints an explicit chain ('The above exception was the direct cause...'). `from None` suppresses the context when the original error is noise. Without `from`, the implicit `__context__` is still shown, just less clearly.",
            },
            {
                "q": "Which errors should be retried?",
                "a": "Only transient ones: timeouts, connection resets, 429, 5xx, deadlocks. Not 4xx (except 408/429), not validation errors, not programming errors. And only when the operation is idempotent or protected by a dedupe key, otherwise a retry can duplicate the side effect.",
            },
            {
                "q": "Why is `finally` dangerous with return?",
                "a": "A return or raise in finally overrides whatever the try block was doing, silently discarding an exception or changing the result. Use finally for cleanup only, never for control flow.",
            },
        ],
        "spoken_answer": (
            "An exception is an object that unwinds the stack until a matching except claims it. "
            "try protects a block, except matches classes with subclass semantics and first-match "
            "order, else runs only on success, and finally always runs. Retries are a reliability "
            "decision layered on top: catch only transient classes, bound the attempts and total "
            "time, back off with jitter, and either succeed or re-raise the last error - never "
            "return None and pretend. I also care about chaining: `raise ValueError from KeyError` "
            "keeps the root cause while giving the caller a useful type. In this repo, get_session "
            "rolls back and re-raises before closing, and the ATS client retries 5xx and 429 but not "
            "404. That is the distinction I would defend in an interview: retry what can heal, fail "
            "fast on what cannot."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/ats.py `_get_json` retries a GET up to RETRIES times and sleeps `1.5 * (attempt + 1)` between attempts. Why does it return on 401/403/404/410 instead of retrying?",
                "a": "Those are permanent client errors: the board is not accessible or the URL is wrong, and retrying cannot change that. Retrying them wastes time and looks like load to the server. It retries network exceptions, 429 and other statuses, then returns `(None, None, error)` so one broken board does not abort the whole search.",
            },
            {
                "q": "app/db/base.py `get_session` catches Exception, rolls back and re-raises, with `session.close()` in finally. Why not just swallow the error?",
                "a": "Swallowing would let the request return a success page after a failed write and leave the session dirty. Rollback restores a usable connection state; re-raising lets the HTTP layer produce a 500 and keeps the traceback in the logs. Finally guarantees the connection is returned to the pool. That is the correct three-part shape: cleanup, recovery, propagation.",
            },
            {
                "q": "app/api/routes.py catches `tracking.TransitionError` around approval and application actions. Why catch that specific exception instead of Exception?",
                "a": "TransitionError means the user asked for an invalid state change (approve a rejected application, confirm before approval). It is an expected, explainable failure that should become a message or redirect with a 4xx, not a 500. Catching Exception would also hide programming errors. The narrow clause keeps the unexpected loud.",
            },
            {
                "q": "app/apply/adapters/generic_form.py catches broad `Exception` several times with `# noqa: BLE001`. When is that acceptable?",
                "a": "It is automation against an unpredictable external page: a missing label, a detached element or a timeout on one field should not abort the entire application run. The handler is at the boundary, records the failure, and continues with best effort. What makes it acceptable is that the error is reported rather than silently discarded, and that the operation is not a critical write whose failure must propagate.",
            },
            {
                "q": "app/api/routes.py catches `gmail_tools.GmailError` from app/integrations/gmail.py. What does the custom exception buy over a generic RuntimeError?",
                "a": "It gives the route one named failure class for 'Gmail integration failed' - token expired, not connected, HTTP error - so all of them map to a friendly reconnect message without guessing from strings. It also documents the contract: gmail.py raises GmailError, callers handle GmailError. A custom hierarchy is most valuable at a module boundary.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change `attempts < 3` to `attempts < 5` so the retry "
            "budget is exhausted, and explain what `raise last` prints. Finally make `flaky` raise "
            "PermanentError on attempt 2 and confirm there is no attempt 3."
        ),
        "common_errors": [
            "Bare `except` or swallowing errors",
            "Retrying everything, including 4xx and programming errors",
            "Retrying non-idempotent work without a dedupe key",
            "No backoff or no attempt cap",
            "Losing the traceback with `raise exc` instead of `raise`",
            "Returning a default value from the final except",
            "`return` inside finally",
            "Wrapping a huge block in one try",
        ],
        "modifications": [
            "Add full jitter to the backoff and a deadline for total time.",
            "Add a `Retryable` base class with two subclasses, then catch the base.",
            "Make retry return a `(result, error)` tuple instead of raising, and compare the call sites.",
            "Log with `log.exception` and the attempt number.",
        ],
        "challenge": (
            "Implement a retry decorator that retries only listed exception types, caps attempts "
            "and total elapsed time, adds jitter, and preserves the last traceback. Then write a "
            "test proving a permanent error is attempted once and a transient one succeeds on the "
            "third attempt."
        ),
        "interview": [
            {"q": "Design a retry policy for a flaky HTTP dependency.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When is catching Exception acceptable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between raise, raise exc and raise exc from cause?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-async-endpoints": {
        "depth": "full",
        "intro": (
            "In one sentence: FastAPI runs `async def` endpoints on the event loop but plain `def` "
            "endpoints in a threadpool, so the right choice depends on whether the code inside "
            "actually awaits or blocks. This lesson covers the dispatch mechanism, blocking calls, "
            "dependencies, the trade-offs, a runnable simulation and the follow-ups."
        ),
        "what": (
            "A FastAPI path operation is just a function. Starlette inspects it: an async function "
            "is awaited directly on the event loop; a sync function is executed with "
            "`run_in_threadpool` (anyio's worker thread pool). Dependencies follow the same rule, "
            "and a `yield` dependency keeps its teardown after the response. The endpoint's "
            "declaration is a promise about what the body does - it does not make the body "
            "non-blocking."
        ),
        "why": (
            "One event loop per worker serves every concurrent request. A blocking call inside "
            "`async def` - SQLAlchemy's sync session, `requests`, `time.sleep`, a big file read - "
            "freezes all of them, and adding workers only multiplies the freeze. A sync endpoint "
            "blocks one thread, and the threadpool is bounded, so it degrades more gracefully. "
            "Getting this wrong is a classic production incident and a classic interview question."
        ),
        "where": [
            "FastAPI/Starlette route handlers and dependencies",
            "Sync SQLAlchemy sessions vs async drivers (asyncpg, aiosqlite)",
            "HTTP clients: `requests` vs `httpx.AsyncClient`",
            "File uploads and PDF parsing",
            "CPU-heavy work: hashing, pandas, image processing",
            "Background tasks and streaming responses",
        ],
        "how": [
            "Uvicorn runs one event loop per worker process.",
            "For an `async def` path function, Starlette awaits it directly on the loop.",
            "For a plain `def` path function, Starlette calls it through `run_in_threadpool` (anyio worker thread).",
            "Dependencies are solved the same way: sync dependencies in the threadpool, async dependencies on the loop.",
            "A `yield` dependency is resumed after the response for teardown (commit, rollback, close).",
            "Awaiting an async driver releases the loop while I/O is in flight; a blocking driver does not.",
            "CPU-bound work blocks either way because of the GIL; offload it to a process pool or a worker.",
            "The threadpool is bounded (anyio's default is 40 tokens), so many slow sync endpoints queue.",
            "`await asyncio.to_thread(fn)` moves a blocking call off the loop but still uses that bounded pool.",
        ],
        "tradeoffs": [
            "Async endpoint + async driver: best concurrency, but every library in the path must be async.",
            "Async endpoint + blocking call: the worst combination; it stalls the loop for everyone.",
            "Sync endpoint: simple and safe with blocking libraries, but each request holds a thread.",
            "Async endpoint + `to_thread`: keeps the loop responsive, still bounded by the threadpool, adds overhead.",
            "CPU work: neither declaration helps; use a process pool or a separate worker.",
            "Mixing: a sync dependency under an async endpoint is offloaded, but an async dependency with blocking code is on the loop.",
            "More workers: increases capacity but never fixes blocking within one worker.",
        ],
        "architecture": [
            "uvicorn worker -> event loop -> router -> endpoint",
            "async endpoint: loop -> coroutine awaited in place",
            "sync endpoint: loop -> threadpool -> function -> result",
            "dependency: sync/async decides where it runs; yield = teardown after the response",
        ],
        "worked_example": (
            "In the simulation, the first `gather` runs `async_handler('a', blocking=True)` and "
            "`quick('b')`. Because `time.sleep` never yields, a prints start and end before b even "
            "starts: a start, a end, b start, b end. The second gather uses "
            "`await asyncio.sleep(0.05)`, so c yields, d runs to completion, and only then c "
            "resumes: c start, d start, d end, c end. The threadpool section runs two sync "
            "handlers at the same time - both sleep in separate threads - and `pool.map` returns "
            "['e done', 'f done'] in input order."
        ),
        "skeleton": """import asyncio
import time
from concurrent.futures import ThreadPoolExecutor


async def async_handler(name, blocking):
    # TODO: time.sleep when blocking, otherwise await asyncio.sleep
    ...


async def quick(name):
    # TODO: one await, then finish
    ...


def sync_handler(name):
    # TODO: blocking sleep, return a result
    ...


async def main():
    # TODO: compare the blocking and awaiting versions
    ...


asyncio.run(main())
# TODO: run two sync handlers in a thread pool
""",
        "implementation": """import asyncio
import time
from concurrent.futures import ThreadPoolExecutor


async def async_handler(name, blocking):
    print(name, "start")
    if blocking:
        time.sleep(0.05)
    else:
        await asyncio.sleep(0.05)
    print(name, "end")


async def quick(name):
    print(name, "start")
    await asyncio.sleep(0)
    print(name, "end")


def sync_handler(name):
    time.sleep(0.05)
    return f"{name} done"


async def main():
    print("--- async def with a blocking call ---")
    await asyncio.gather(async_handler("a", True), quick("b"))
    print("--- async def with await ---")
    await asyncio.gather(async_handler("c", False), quick("d"))


asyncio.run(main())
with ThreadPoolExecutor(max_workers=2) as pool:
    print("threadpool:", list(pool.map(sync_handler, ("e", "f"))))""",
        "line_notes": [
            "`time.sleep` in a coroutine blocks the only thread, so `quick` cannot run until it returns.",
            "`await asyncio.sleep` suspends the coroutine, so the loop is free to run `quick`.",
            "The sync handler is a normal blocking function; the thread pool is what makes two of them overlap.",
            "`pool.map` preserves input order in its results even when threads finish in another order.",
            "The endpoint declaration does not change the body - that is the whole lesson in four lines.",
        ],
        "expected_output": """--- async def with a blocking call ---
a start
a end
b start
b end
--- async def with await ---
c start
d start
d end
c end
threadpool: ['e done', 'f done']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report that the whole dashboard freezes while one page loads, and CPU is low. "
            "Diagnose: list every `async def` route (`grep -n 'async def' app/api/routes.py "
            "app/coach/routes.py`) and read each body for blocking calls: `session.get` and "
            "`session.execute`, `requests`, `time.sleep`, template rendering, file reads, hashing, "
            "pandas. Confirm with event-loop lag logging or a stack dump - if the loop is stuck "
            "inside a route you will see it. Fix in order of cost: (1) if the whole path is "
            "blocking, make the endpoint `def` and FastAPI moves it to the threadpool; (2) if only "
            "one call is blocking, `await asyncio.to_thread(...)` around it; (3) if an async driver "
            "exists, use it; (4) for CPU work, a process pool or a worker queue. Then measure with "
            "concurrent requests before and after. Do not add uvicorn workers as the first fix: "
            "each worker still freezes on the same call, and you have hidden the bug, not fixed it."
        ),
        "followups": [
            {
                "q": "Does FastAPI run sync endpoints in a threadpool?",
                "a": "Yes. Starlette dispatches plain `def` path operations through `run_in_threadpool` (anyio). The pool is bounded - anyio defaults to 40 tokens - so it is concurrency with a ceiling, not unlimited. That is why slow sync endpoints can queue too.",
            },
            {
                "q": "Why is an async endpoint with a blocking DB call worse than a sync endpoint?",
                "a": "A sync endpoint blocks only its own worker thread; other threads keep serving. The async endpoint blocks the single event loop, so every request on that worker waits, including fast ones. The async version looks modern but has less concurrency.",
            },
            {
                "q": "When should you use async def at all?",
                "a": "When every I/O in the path is awaited through an async client or driver, or when you need to await tasks (fan-out, timeouts, streaming). If the body is blocking, sync is the honest declaration. The rule is about the whole path, not the first line.",
            },
            {
                "q": "What about CPU-bound work?",
                "a": "It blocks either way because of the GIL. A threadpool does not help pure Python computation; use a process pool, a task queue or a separate service. A request handler should stay short.",
            },
            {
                "q": "Does `await asyncio.to_thread(...)` solve blocking?",
                "a": "It moves the blocking call to a worker thread and keeps the loop free, but the threadpool is bounded, there is overhead, and a sync DB session shared across threads is unsafe. Prefer a true async driver; use to_thread as a bridge for libraries that have none.",
            },
        ],
        "spoken_answer": (
            "FastAPI dispatches on the function kind. A plain `def` endpoint runs in a threadpool, "
            "so blocking libraries - a sync SQLAlchemy session, requests, file I/O - block only that "
            "thread. An `async def` endpoint is awaited on the event loop, so any blocking call "
            "inside it freezes every request in that worker. Async only pays off when the I/O is "
            "actually awaited through an async driver or client. So my rule is: make the endpoint "
            "async only if the whole path is async; otherwise keep it sync, or offload the blocking "
            "piece with `asyncio.to_thread`. Dependencies follow the same rule, and a yield "
            "dependency's teardown runs after the response. CPU-bound work needs a process pool or "
            "a worker, not a clever endpoint. And I measure with concurrent requests before "
            "claiming a fix."
        ),
        "project_drill": [
            {
                "q": "Almost every endpoint in app/api/routes.py is a plain `def`, while `harness_submit` is `async def`. Given that the whole path uses the blocking SQLAlchemy Session, which choice is correct?",
                "a": "Plain `def`. FastAPI runs it in the threadpool, so blocking SQLite or PostgreSQL calls block only that worker thread. The async endpoint runs on the event loop and its `session.get` blocks every request in the worker. Unless the path is fully async (async driver, async HTTP client), sync is the honest declaration.",
            },
            {
                "q": "app/db/base.py `get_session` is a sync generator dependency. Where does FastAPI execute it, and what does that mean for an async endpoint that uses its session?",
                "a": "FastAPI runs sync dependencies in the threadpool, so opening, committing and closing the session do not block the loop. But the Session object is then used inside the endpoint body; those calls run wherever the endpoint runs. Under an `async def` endpoint they are on the loop and block it. The dependency boundary is safe; the usage is not automatically safe.",
            },
            {
                "q": "app/api/main.py registers `access_guard` as async middleware. Why is middleware a different case from an endpoint?",
                "a": "Middleware must `await call_next(request)` to run the rest of the stack, so it has to be async by nature. The rule is still 'never block': no sync DB or network calls between the request arriving and next being called. Middleware that blocks delays every route, not just one.",
            },
            {
                "q": "app/coach/routes.py's async submit endpoints take `Session = Depends(get_session)` and then read and write rows. What would you change, and how would you prove it helps?",
                "a": "Either declare them `def` so the whole body runs in the threadpool, or keep async and move the DB work to `asyncio.to_thread` (or an async session). Prove it by firing concurrent requests at the endpoint and measuring event-loop lag or p95 latency before and after; a change you cannot measure is a guess.",
            },
            {
                "q": "The repo's own coach content (app/coach/content/backend.py, question `be-blocking-async`) warns about `requests.get` in an async endpoint. How would you audit this codebase for that pattern?",
                "a": "Grep for `async def` in app/api/routes.py and app/coach/routes.py, then read each body for blocking calls: SQLAlchemy Session methods, `requests`, `time.sleep`, file reads, template rendering, password hashing, pandas. Cross-check the dependency graph too, because a blocking call can hide in a helper. Each hit is either made sync, offloaded, or justified with a measurement.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change `async_handler(\"a\", True)` to `False` and "
            "predict the order before running. Finally add a third coroutine to each gather and "
            "explain why the threadpool section's output order is stable even though thread "
            "completion order is not."
        ),
        "common_errors": [
            "Believing 'async makes it faster'",
            "Blocking calls inside `async def`",
            "Using sync `requests` or `httpx` in an async endpoint",
            "CPU work in a request handler",
            "Forgetting `await`",
            "Assuming sync dependencies run on the loop",
            "Unbounded `gather` fan-out",
            "Adding workers to hide blocking",
        ],
        "modifications": [
            "Replace `time.sleep` with a small CPU loop and observe that even the 'await' demo blocks while it runs.",
            "Set the threadpool to one worker and watch the two sync handlers serialise.",
            "Add an `asyncio.Semaphore(1)` around the awaiting handler.",
            "If you run the app, compare four concurrent requests against a blocking and a non-blocking endpoint.",
        ],
        "challenge": (
            "Build a minimal measurement: one blocking async endpoint and one sync endpoint, fire "
            "four concurrent requests at each, record wall time, then fix the async one with "
            "`asyncio.to_thread` and compare. Explain the numbers and what they would look like "
            "with four uvicorn workers."
        ),
        "interview": [
            {"q": "When is a FastAPI endpoint async, and when sync?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "You put a blocking DB call in an async endpoint. What happens under load?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does FastAPI execute sync dependencies vs async dependencies?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
