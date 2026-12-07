"""Python curriculum and interview questions.

Content policy: every question in this module has three hand-written
answer levels. Nothing here is scraped, and no claim is made that a
company officially uses these questions.
"""

from __future__ import annotations

from typing import Any


def T(
    slug: str,
    title: str,
    level: str,
    summary: str,
    explanation: str,
    key_points: list[str],
    misconceptions: list[str],
    expectations: list[str],
    real_world: list[str],
    est: int = 25,
) -> dict[str, Any]:
    return {
        "track": "python",
        "slug": slug,
        "title": title,
        "level": level,
        "summary": summary,
        "explanation": explanation,
        "key_points": key_points,
        "misconceptions": misconceptions,
        "expectations": expectations,
        "real_world": real_world,
        "est_minutes": est,
    }


TOPICS: list[dict[str, Any]] = [
    T(
        "python-data-types",
        "Data types and the object model",
        "beginner",
        "Everything in Python is an object, and every object has a type, an identity and a value.",
        "Python's core built-in types are int, float, bool, str, list, tuple, set, dict and NoneType. "
        "Variables are names bound to objects, not typed boxes. The type belongs to the object, which "
        "is why a name can point to an int and later to a string. Mutable types (list, dict, set) can "
        "change in place; immutable types (int, str, tuple, frozenset) cannot.",
        [
            "type(x) returns the class; isinstance(x, T) respects inheritance and is preferred for checks.",
            "int has arbitrary precision; float is a binary double with rounding behaviour.",
            "None is a singleton and should be compared with `is None`.",
            "Strings are immutable sequences of Unicode code points.",
        ],
        [
            "Saying Python is statically typed. It is dynamically typed but strongly typed.",
            "Assuming `is` compares values. It compares identity.",
            "Thinking a tuple is always immutable: it is, but it can contain mutable objects.",
        ],
        [
            "Explain name-to-object binding and mutability without confusing the two.",
            "Know when to use a list, tuple, set or dict based on ordering, uniqueness and lookup.",
        ],
        [
            "Choosing a set for de-duplication, a dict for O(1) lookup, and a tuple for a fixed record.",
        ],
    ),
    T(
        "python-mutability-copying",
        "Mutability, references and copying",
        "beginner",
        "Assignment copies a reference, not the data. Copying is explicit and can be shallow or deep.",
        "`b = a` makes both names point to the same list, so mutating through either name is visible "
        "through the other. `list(a)` and `copy.copy(a)` create a shallow copy: the outer container is "
        "new but nested objects are shared. `copy.deepcopy(a)` recursively copies nested objects. "
        "Default arguments are evaluated once when the function is defined, which is why `def f(x=[])` "
        "is a classic bug.",
        [
            "Assignment never copies a mutable object.",
            "Shallow copy shares nested objects; deepcopy does not.",
            "Mutable default arguments are shared across calls.",
            "Function arguments are passed by object reference (sometimes called call-by-sharing).",
        ],
        [
            "Calling Python pass-by-value or pass-by-reference without nuance.",
            "Using `copy.copy` on nested structures and expecting isolation.",
            "Using a list as a default parameter.",
        ],
        [
            "Predict the output of code with aliasing and mutation.",
            "Explain how to pass a list to a function without letting it mutate the caller's data.",
        ],
        [
            "Pandas operations returning views versus copies is the same idea at a larger scale.",
            "API handlers accidentally mutating a shared in-memory cache.",
        ],
    ),
    T(
        "python-operators",
        "Operators and expressions",
        "beginner",
        "Operators combine values; precedence and short-circuiting decide what actually runs.",
        "Arithmetic (+ - * / // % **), comparison (== != < >), logical (and or not), membership (in), "
        "identity (is) and bitwise operators all behave differently. `/` always returns a float, `//` "
        "floors toward negative infinity. `and`/`or` return an operand, not a bool, and short-circuit. "
        "Chained comparisons such as `0 < x < 10` evaluate once.",
        [
            "`//` is floor division, not truncation, so `-7 // 2` is `-4`.",
            "`and`/`or` return one of their operands.",
            "`is` compares identity; `==` compares value.",
            "Use parentheses when mixing bitwise and boolean logic for readability.",
        ],
        [
            "Expecting `and` to always produce True or False.",
            "Using `is` for integer or string equality and seeing it work by accident (interning).",
            "Confusing `%` with a remainder that always has the divisor's sign in other languages.",
        ],
        [
            "Read short-circuit behaviour correctly and use it deliberately for guards.",
            "Know the difference between equality and identity.",
        ],
        [
            "`value = cache.get(key) or default` relies on short-circuit falsiness.",
            "Feature flags combined with bit masks in configuration systems.",
        ],
    ),
    T(
        "python-conditionals",
        "Conditionals and truthiness",
        "beginner",
        "if/elif/else chooses a branch; truthiness decides how non-boolean values behave in a condition.",
        "Python evaluates conditions using truthiness: empty containers, 0, '' and None are falsy. "
        "`elif` stops at the first true branch, so order matters. The conditional expression "
        "`a if cond else b` is an expression, not a statement. `match` (3.10+) offers structural "
        "pattern matching when many shapes must be distinguished.",
        [
            "Falsy values: None, False, 0, 0.0, '', [], {}, set().",
            "Explicit `is not None` checks avoid treating valid zeros as missing.",
            "Deeply nested ifs usually indicate a function doing too much.",
            "`match` supports patterns, guards and destructuring, not just value equality.",
        ],
        [
            "Using `if x:` when 0 or an empty string is a valid value.",
            "Assuming `elif` conditions are evaluated in parallel.",
            "Forgetting that `match` is not a switch statement with fall-through.",
        ],
        [
            "Write guard clauses that make the happy path obvious.",
            "Distinguish missing values from falsy but valid values.",
        ],
        [
            "Validation layers reject bad input early with guard clauses.",
            "Data pipelines must separate NaN/None from legitimate zeros.",
        ],
    ),
    T(
        "python-loops",
        "Loops and iteration patterns",
        "beginner",
        "for iterates over an iterable; while repeats on a condition. Most loops can be expressed more clearly.",
        "A `for` loop calls `iter()` on the object and consumes `next()` until StopIteration. `range` "
        "is lazy. `enumerate` gives index and value, `zip` pairs iterables, and `break`/`continue`/`else` "
        "control flow. A loop's `else` runs only when no break occurred. Mutating a list while iterating "
        "it produces skipped or duplicated elements.",
        [
            "Prefer `for item in items` over indexing with range unless the index is needed.",
            "`enumerate(items, start=1)` avoids manual counters.",
            "`zip` stops at the shortest iterable unless `strict=True` is used.",
            "Loop `else` is for search loops.",
        ],
        [
            "Removing items from a list while looping over it.",
            "Using `while True` without a guaranteed exit path.",
            "Building a list with repeated `append` inside a loop when a comprehension is clearer.",
        ],
        [
            "Choose the right iteration helper instead of manual index bookkeeping.",
            "Explain why mutating a collection during iteration is unsafe.",
        ],
        [
            "Batch processing with pagination loops.",
            "Searching a dataset until a condition is met and reporting when it was not found.",
        ],
    ),
    T(
        "python-functions",
        "Functions, arguments and scope",
        "beginner",
        "Functions are first-class objects with positional, keyword, default and variable-length parameters.",
        "Parameters can be positional-only (`/`), positional-or-keyword, keyword-only (`*`) or variadic "
        "(`*args`, `**kwargs`). Defaults are bound at definition time. Python uses the LEGB rule for "
        "name resolution: Local, Enclosing, Global, Built-in. `global` and `nonlocal` rebind outer names, "
        "but relying on them usually signals a design problem. Functions should do one thing and return "
        "predictable types.",
        [
            "`*args` collects extra positional arguments into a tuple; `**kwargs` collects extra keywords into a dict.",
            "Mutable defaults are shared; use `None` and create inside the function.",
            "`functools.lru_cache` requires hashable arguments.",
            "Type hints document intent and enable static checking; they are not enforced at runtime.",
        ],
        [
            "Thinking `*args`/`**kwargs` are required for every flexible function.",
            "Believing type hints validate data at runtime.",
            "Shadowing built-ins such as `list` or `id`.",
        ],
        [
            "Design a clean function signature and explain each parameter choice.",
            "Know the difference between returning None and raising an error.",
        ],
        [
            "FastAPI dependencies rely on keyword-only and defaulted parameters.",
            "Utility functions with a stable signature survive refactoring.",
        ],
    ),
    T(
        "python-recursion",
        "Recursion",
        "intermediate",
        "Recursion solves a problem by calling the same function on a smaller input until a base case is reached.",
        "Every recursive function needs a base case and a strictly smaller subproblem. Python has a "
        "default recursion limit (about 1000) because each call consumes C stack space; "
        "`sys.setrecursionlimit` is a workaround, not a fix. Recursion is natural for trees, nested "
        "structures and divide-and-conquer. Iterative or memoised versions are often safer in production.",
        [
            "Base case, progress toward the base case, and correct combination of sub-results.",
            "Recursion depth is bounded by the interpreter stack, not available RAM.",
            "Memoisation turns exponential naive recursion into polynomial for overlapping subproblems.",
            "Tail-call optimisation is not implemented in CPython.",
        ],
        [
            "Writing recursion without a base case or without shrinking the input.",
            "Assuming Python optimises tail recursion.",
            "Using recursion for a simple linear scan where a loop is clearer.",
        ],
        [
            "Derive the base case and recurrence before writing code.",
            "State time and space complexity, including stack space.",
        ],
        [
            "Walking a JSON tree, a file system, or an org chart.",
            "Flattening nested documents before chunking them for retrieval.",
        ],
    ),
    T(
        "python-collections",
        "Lists, tuples, sets and dictionaries",
        "beginner",
        "Each built-in collection optimises a different access pattern.",
        "Lists are ordered, mutable and O(1) to append but O(n) to search. Tuples are ordered and "
        "immutable, usable as dict keys if their contents are hashable. Sets are unordered, unique and "
        "give average O(1) membership. Dicts preserve insertion order (3.7+) and give average O(1) "
        "lookup by key. Choosing wrongly turns a fast solution into a quadratic one.",
        [
            "List append is amortised O(1); insert at the front is O(n).",
            "Set and dict membership is average O(1), worst case O(n) under hash collisions.",
            "Tuples are hashable only if all their elements are hashable.",
            "`collections.defaultdict`, `Counter`, `deque` and `OrderedDict` cover common needs.",
        ],
        [
            "Using a list for membership tests inside a loop.",
            "Assuming sets preserve order.",
            "Using a list as a dict key and getting a TypeError.",
        ],
        [
            "Pick a structure and justify it with complexity, not habit.",
            "Know when `Counter` or `defaultdict` removes boilerplate.",
        ],
        [
            "De-duplicating customer IDs before a join.",
            "Counting token frequencies with Counter.",
        ],
    ),
    T(
        "python-comprehensions",
        "Comprehensions",
        "beginner",
        "Comprehensions build a collection from an iterable in one expression.",
        "List, set and dict comprehensions plus generator expressions follow the pattern "
        "`[expr for item in iterable if condition]`. They are usually faster and clearer than an "
        "append loop. Nesting more than two `for` clauses hurts readability. Generator expressions are "
        "lazy and should be used when the whole collection is not needed.",
        [
            "Order is `for` clauses first, then filters, left to right.",
            "A dict comprehension needs `key: value` before the `for`.",
            "Generator expressions avoid materialising the full list.",
            "Side effects inside a comprehension are a smell.",
        ],
        [
            "Trying to build two lists in one comprehension.",
            "Assuming a generator can be iterated twice.",
            "Writing a four-level nested comprehension that nobody can review.",
        ],
        [
            "Transform and filter data in one readable step.",
            "Know when a plain loop is the more honest choice.",
        ],
        [
            "Cleaning a list of raw records before loading into a DataFrame.",
            "Extracting unique file extensions from a directory listing.",
        ],
    ),
    T(
        "python-oop-basics",
        "Classes, objects and __init__",
        "beginner",
        "A class bundles state (attributes) and behaviour (methods); an instance holds its own state.",
        "`__init__` initialises a new instance after `__new__` creates it. `self` is the instance passed "
        "explicitly. Class attributes are shared; instance attributes are per object. Dunder methods "
        "customise behaviour: `__repr__` for debugging, `__str__` for display, `__eq__` for value equality. "
        "Dataclasses reduce boilerplate for data-holding classes.",
        [
            "`__init__` returns None; it initialises, it does not construct.",
            "Class attributes are shared and dangerous when mutable.",
            "`@dataclass` generates `__init__`, `__repr__` and optionally `__eq__`.",
            "Prefer small classes with one responsibility.",
        ],
        [
            "Thinking `__init__` is the constructor.",
            "Forgetting `self` in method definitions.",
            "Putting mutable lists as class attributes.",
        ],
        [
            "Model a real entity with clear state and behaviour.",
            "Know when a dataclass or a plain dict is enough.",
        ],
        [
            "A `Chunk` dataclass carrying text, source and metadata through a RAG pipeline.",
            "A service class wrapping database access.",
        ],
    ),
    T(
        "python-inheritance-polymorphism",
        "Inheritance and polymorphism",
        "intermediate",
        "Inheritance shares behaviour; polymorphism lets different types satisfy the same interface.",
        "A subclass inherits attributes and methods and can override them. `super()` calls the parent "
        "implementation cooperatively, which matters with multiple inheritance and the MRO. Polymorphism "
        "means calling the same method on different objects. In Python, duck typing means an object only "
        "needs the right methods, not a shared base class. Composition is often safer than deep hierarchies.",
        [
            "Method resolution order (MRO) is computed with C3 linearisation.",
            "`super().__init__()` should usually run before subclass-specific setup.",
            "Abstract base classes define a contract; `Protocol` defines structural typing.",
            "Prefer composition over inheritance when the relationship is 'has-a'.",
        ],
        [
            "Using inheritance only to reuse code rather than to model an is-a relationship.",
            "Forgetting to call `super()` and losing parent initialisation.",
            "Assuming Python enforces an interface at runtime.",
        ],
        [
            "Explain override, `super()` and the MRO with a concrete example.",
            "Justify inheritance versus composition for a design decision.",
        ],
        [
            "Multiple LLM providers behind one common interface.",
            "Different data sources implementing the same `load()` contract.",
        ],
    ),
    T(
        "python-encapsulation-abstraction",
        "Encapsulation and abstraction",
        "intermediate",
        "Encapsulation protects internal state; abstraction exposes only the useful interface.",
        "Python uses conventions rather than hard access control. A single underscore (`_x`) means "
        "internal by convention; a double underscore triggers name mangling (`_Class__x`), which is not "
        "true privacy. `@property` lets a method behave like an attribute with validation and computed "
        "values. Abstraction hides implementation details behind a clear public API.",
        [
            "Name mangling is not security; it only avoids accidental clashes.",
            "Properties keep attribute syntax while adding validation or lazy computation.",
            "Expose behaviour, not internal data structures.",
            "Document the contract of public methods.",
        ],
        [
            "Believing double underscores make attributes private.",
            "Writing getters and setters for everything in Python.",
            "Leaking internal mutable collections through a property.",
        ],
        [
            "Design a small public interface and keep invariants inside the class.",
            "Explain why validation belongs in one place.",
        ],
        [
            "A configuration object that validates ranges on assignment.",
            "A vector-store client that hides provider-specific details.",
        ],
    ),
    T(
        "python-exceptions",
        "Exception handling",
        "beginner",
        "Exceptions signal that an operation could not complete; handle only what you can act on.",
        "`try`/`except`/`else`/`finally` controls error flow. Catch specific exception classes, not bare "
        "`except:`. `raise` re-raises, `raise X from e` preserves the cause. Custom exceptions document "
        "domain failures. `finally` always runs, which matters for cleanup. EAFP (easier to ask "
        "forgiveness) is idiomatic, but validation at boundaries is still necessary.",
        [
            "Never swallow exceptions silently; log with context or re-raise.",
            "Catch the narrowest exception that you can handle.",
            "Use context managers for deterministic cleanup.",
            "Distinguish recoverable errors (bad input) from programmer errors (TypeError).",
        ],
        [
            "Using a bare `except` and returning None.",
            "Using exceptions for normal control flow in a hot loop.",
            "Assuming `finally` does not run when an exception is raised.",
        ],
        [
            "Show that you can fail loudly and usefully.",
            "Know the difference between validation and exception handling.",
        ],
        [
            "API layer converts domain errors into 4xx/5xx responses.",
            "A retry wrapper that only retries transient network errors.",
        ],
    ),
    T(
        "python-file-handling",
        "File handling and paths",
        "beginner",
        "Use context managers, explicit encodings and pathlib for file work.",
        "`open(path, mode, encoding=...)` returns a file object; `with` closes it even on error. Text "
        "mode decodes bytes using an encoding, and omitting `encoding='utf-8'` causes platform-dependent "
        "bugs. `pathlib.Path` handles joins, parents and suffixes portably. For large files, iterate "
        "line by line or in chunks instead of `read()`.",
        [
            "Always specify `encoding='utf-8'` for text.",
            "Use `newline=''` for CSV when the csv module handles line endings.",
            "Stream large files; do not load gigabytes into memory.",
            "Write to a temporary file and rename for atomic replacement.",
        ],
        [
            "Forgetting to close files and leaking handles.",
            "Assuming newline handling is identical across platforms.",
            "Reading an entire log file into memory.",
        ],
        [
            "Demonstrate safe reads and writes with error handling.",
            "Know how to process a file larger than available memory.",
        ],
        [
            "Streaming a PDF-derived text file into chunks for embedding.",
            "Exporting a report atomically so a crash cannot leave a partial file.",
        ],
    ),
    T(
        "python-iterators-generators",
        "Iterators and generators",
        "intermediate",
        "An iterator yields values one at a time; a generator creates one with `yield`.",
        "An iterable implements `__iter__`; an iterator implements `__iter__` and `__next__` and raises "
        "StopIteration when exhausted. A generator function pauses at each `yield` and resumes on the next "
        "request, keeping local state. Generators are lazy, memory-efficient and single-use. `yield from` "
        "delegates to a sub-iterator.",
        [
            "Generators are exhausted after one pass.",
            "Laziness defers work, which can hide errors until iteration.",
            "`send()` and `throw()` allow two-way generator protocols.",
            "Use generators for pipelines and large files.",
        ],
        [
            "Iterating a generator twice and getting nothing.",
            "Returning a list from a function that should stream.",
            "Assuming a generator starts executing before the first `next()`.",
        ],
        [
            "Explain lazy evaluation and its memory benefit with numbers.",
            "Know when laziness hurts (repeated passes, debugging).",
        ],
        [
            "Reading a 5 GB log line by line.",
            "Batching embeddings so only one batch is in memory.",
        ],
    ),
    T(
        "python-decorators",
        "Decorators",
        "intermediate",
        "A decorator is a function that takes a function and returns a replacement, usually adding behaviour.",
        "`@decorator` is syntax for `func = decorator(func)`. Decorators are used for logging, timing, "
        "caching, authentication and retries. `functools.wraps` preserves the wrapped function's name and "
        "docstring. Decorators with arguments need three layers: the argument factory, the decorator and "
        "the wrapper. Class-based decorators work through `__call__`.",
        [
            "The wrapper must forward `*args, **kwargs` and return the original result.",
            "`functools.wraps` keeps introspection and FastAPI signature detection working.",
            "Decorator order matters: the closest decorator is applied first.",
            "Keep decorators transparent; hidden I/O surprises callers.",
        ],
        [
            "Forgetting to return the wrapper's result.",
            "Losing the function signature, which breaks frameworks that inspect it.",
            "Adding heavy work to a decorator used in a tight loop.",
        ],
        [
            "Write a small decorator from memory and explain each layer.",
            "Know why `functools.wraps` matters in a web framework.",
        ],
        [
            "A `@retry` decorator around LLM calls with exponential backoff.",
            "Timing middleware implemented as a decorator.",
        ],
    ),
    T(
        "python-modules-packages",
        "Modules, packages and imports",
        "beginner",
        "A module is a .py file; a package is a directory with an __init__.py and submodules.",
        "`import x` binds the module, `from x import y` binds an object. Absolute imports are preferred. "
        "Modules are executed once and cached in `sys.modules`. `if __name__ == '__main__'` separates "
        "library behaviour from script behaviour. Circular imports usually indicate tangled "
        "responsibilities, not a syntax problem.",
        [
            "Absolute imports are clearer than relative imports beyond small packages.",
            "Import-time side effects should be avoided.",
            "`python -m package.module` preserves package context.",
            "Dependencies should point inward: domain code should not import the web layer.",
        ],
        [
            "Relying on the current working directory for imports.",
            "Putting database connections at module import time.",
            "Fixing circular imports with local imports instead of restructuring.",
        ],
        [
            "Explain how to structure a small application package.",
            "Know why import side effects break tests.",
        ],
        [
            "FastAPI apps split into api, domain and db layers.",
            "A shared `core` package imported by both agents.",
        ],
    ),
    T(
        "python-gil-concurrency",
        "GIL, threads, processes and asyncio",
        "advanced",
        "The GIL serialises Python bytecode, so threads help I/O but not pure-Python CPU work.",
        "CPython has a Global Interpreter Lock: only one thread executes Python bytecode at a time. "
        "Threads still overlap waiting on I/O because the lock is released during blocking calls. "
        "`multiprocessing` gives separate interpreters and real parallelism at the cost of memory and "
        "IPC. `asyncio` is cooperative concurrency on one thread, ideal for many network waits. Choose "
        "by workload: CPU-bound → processes; I/O-bound and few → threads; I/O-bound and many → asyncio.",
        [
            "GIL does not make code thread-safe; races on shared state still exist.",
            "Threads are useful for file, network and database waits.",
            "Process pools need picklable arguments and results.",
            "Async code must not call blocking functions without offloading them.",
        ],
        [
            "Saying threads never help in Python.",
            "Using async for CPU-heavy work and expecting a speed-up.",
            "Assuming the GIL removes the need for locks.",
        ],
        [
            "Pick a concurrency model from the workload characteristics.",
            "Explain the trade-offs of threads, processes and async.",
        ],
        [
            "A FastAPI service calling several LLM endpoints with `asyncio.gather`.",
            "Batch embedding generation in a process pool.",
        ],
    ),
    T(
        "python-async",
        "Async programming",
        "advanced",
        "async/await lets one thread interleave many waiting tasks without blocking.",
        "`async def` defines a coroutine. Calling it returns a coroutine object that must be awaited or "
        "scheduled. `asyncio.run` starts the event loop; `gather` runs awaitables concurrently. Blocking "
        "calls (requests, time.sleep, heavy pandas) freeze the loop, so use async clients or "
        "`run_in_executor`. Timeouts and cancellation are part of correct async design.",
        [
            "Awaiting is not the same as running in parallel; `gather` provides concurrency.",
            "One blocking call can stall every task on the loop.",
            "Use `asyncio.timeout` / `wait_for` for bounded waits.",
            "Async generators and context managers have their own protocols.",
        ],
        [
            "Forgetting to await a coroutine and wondering why nothing happened.",
            "Mixing `requests` into an async endpoint.",
            "Creating unbounded concurrent tasks and exhausting connections.",
        ],
        [
            "Explain the event loop and why blocking calls are dangerous.",
            "Know how to add a timeout and handle cancellation.",
        ],
        [
            "FastAPI endpoints awaiting a database and an LLM call concurrently.",
            "Rate-limited fan-out to a vector database.",
        ],
    ),
    T(
        "python-complexity",
        "Time and space complexity for Python code",
        "intermediate",
        "Complexity describes how work grows with input size, independent of hardware.",
        "Big-O captures the dominant term as input grows. Common classes: O(1), O(log n), O(n), "
        "O(n log n), O(n²), O(2ⁿ). List membership is O(n); set/dict membership is average O(1); sorting "
        "is O(n log n). Space complexity counts extra memory, including recursion stack and copies. "
        "Interviewers care that you can identify the bottleneck, not that you memorise a table.",
        [
            "Two sequential loops are O(n), not O(n²).",
            "Nested loops over the same input are usually O(n²).",
            "Sorting plus a linear scan is O(n log n).",
            "Slicing and copying cost O(k) space.",
        ],
        [
            "Counting only the visible loop and ignoring a hidden O(n) operation inside it.",
            "Assuming dict lookup is always O(1) regardless of hashing.",
            "Ignoring recursion stack space.",
        ],
        [
            "State complexity before being asked and justify it.",
            "Offer a faster approach when the brute force is too slow.",
        ],
        [
            "Replacing a nested membership check with a set to go from O(n²) to O(n).",
            "Chunking a large document to keep memory bounded.",
        ],
    ),
]


def Q(
    slug: str,
    topic: str,
    prompt: str,
    difficulty: str,
    simple: str,
    interview: str,
    advanced: str,
    goal: str,
    keywords: list[str],
    must: list[str],
    avoid: list[str],
    wrong: list[str],
    example: str,
    followups: list[str],
    kind: str = "concept",
) -> dict[str, Any]:
    return {
        "slug": slug,
        "topic": topic,
        "prompt": prompt,
        "kind": kind,
        "difficulty": difficulty,
        "simple_answer": simple,
        "interview_answer": interview,
        "advanced_answer": advanced,
        "interviewer_goal": goal,
        "keywords": keywords,
        "must_mention": must,
        "avoid": avoid,
        "common_wrong": wrong,
        "example": example,
        "followups": followups,
    }


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "py-list-vs-tuple",
        "python-collections",
        "What is the difference between a list and a tuple, and when would you choose each?",
        "beginner",
        "A list is mutable, so you can add or remove items. A tuple is immutable, so once created it "
        "cannot change. Use a list for a collection that grows or changes, and a tuple for a fixed record.",
        "Both are ordered sequences, but a list is mutable while a tuple is immutable. Lists support "
        "append, remove and in-place sorting; tuples do not. Tuples are hashable when their elements are, "
        "so they can be dictionary keys or set members. Because tuples have a fixed size, they also use "
        "slightly less memory. In practice I use lists for dynamic collections such as rows being "
        "filtered, and tuples for fixed records such as coordinates, return values or a composite key. "
        "If I need a read-only sequence that still supports indexing, a tuple communicates that intent.",
        "A list is a mutable, ordered sequence backed by a resizable array: append is amortised O(1), "
        "while inserting at the front is O(n). A tuple is an immutable, fixed-size sequence, which makes "
        "it hashable if all elements are hashable, enables use as a dict key, and allows the interpreter "
        "to store it more compactly. Tuples are also the natural type for multiple return values. The "
        "trade-off is flexibility versus safety and hashing. Some Python implementations can intern or "
        "reuse small tuples, but that is an implementation detail, not something to rely on.",
        "Whether you understand mutability and can connect it to hashability and real design choices.",
        ["mutable", "immutable", "ordered", "hashable", "dictionary key", "fixed record"],
        ["mutable", "immutable", "hashable", "dict key"],
        ["tuples are always faster", "tuples cannot contain lists"],
        [
            "Saying tuples are just faster lists with no reason.",
            "Claiming a tuple is deeply immutable when it contains a list.",
        ],
        "coords = (12.97, 77.59) as a fixed record; rows = [] then rows.append(row) for a growing collection.",
        [
            "Can a tuple contain a list, and is it still hashable?",
            "Where else does immutability matter in Python?",
        ],
    ),
    Q(
        "py-mutable-default",
        "python-mutability-copying",
        "Why is `def add(item, bucket=[])` a bug, and how do you fix it?",
        "intermediate",
        "Default arguments are created once when the function is defined. The same list is reused on "
        "every call, so items accumulate unexpectedly. Use `None` as the default and create a new list "
        "inside the function.",
        "Python evaluates default arguments at function definition time, not at call time. So the list "
        "object in `bucket=[]` is created once and shared by every call that does not pass a bucket. "
        "The standard fix is `def add(item, bucket=None):` and then `if bucket is None: bucket = []`. "
        "The same issue applies to dicts and sets. This is a common source of state leaking between "
        "requests or tests. The explicit `None` check is important because an empty list passed by the "
        "caller should still be respected.",
        "This is a consequence of Python's evaluation model: the function object stores the default "
        "values in `__defaults__`. Mutation persists across calls, which can produce cross-request "
        "contamination in a web service. The `None` sentinel pattern fixes it, though it conflates "
        "`None` with 'not provided'; if `None` is a valid value, use a private sentinel object. Dataclass "
        "fields have a similar trap, which is why `field(default_factory=list)` exists.",
        "Whether you understand evaluation time and shared mutable state, not just the workaround.",
        ["evaluated once", "shared", "None sentinel", "default_factory", "mutable state"],
        ["evaluated once", "shared"],
        ["just avoid defaults", "copy the list every time"],
        [
            "Saying Python re-creates the default on each call.",
            "Fixing it by copying inside the function but still using a mutable default.",
        ],
        "def collect(item, bucket=None):\n    bucket = [] if bucket is None else bucket\n    bucket.append(item)\n    return bucket",
        ["How would you do this for a dataclass field?", "What if None is a meaningful value?"],
    ),
    Q(
        "py-args-kwargs",
        "python-functions",
        "Explain *args and **kwargs, and give a case where they hurt readability.",
        "beginner",
        "*args collects extra positional arguments as a tuple. **kwargs collects extra keyword arguments "
        "as a dictionary. They let a function accept a flexible number of inputs.",
        "`*args` packs additional positional arguments into a tuple, and `**kwargs` packs additional "
        "keyword arguments into a dictionary. The names are a convention; the `*` and `**` are what "
        "matter. They are useful for wrappers, decorators and functions that forward arguments to "
        "another callable, such as `functools.wraps`-style decorators or framework dependency injection. "
        "They hurt readability when they replace a clear, documented signature: the caller cannot tell "
        "which keys are required, IDEs cannot help, and typos become runtime errors. My rule is to use "
        "explicit parameters for the public contract and `**kwargs` only for genuine forwarding.",
        "The mechanics are simple, but the design trade-off is not. `*args` and `**kwargs` enable "
        "generic adapters: a retry decorator that forwards the wrapped function's exact signature, or a "
        "provider abstraction that passes model-specific options. In FastAPI they appear in dependency "
        "injection and middleware. The cost is lost static information: no autocomplete, no type "
        "checking of keys, and errors surface late. With PEP 692 and `TypedDict`/`Unpack`, some of that "
        "typing can be recovered, but a precise signature is still better when the set of options is "
        "known and stable.",
        "Whether you can use flexible signatures deliberately and recognise their cost.",
        ["positional", "keyword", "tuple", "dictionary", "forwarding", "decorator", "readability"],
        ["tuple", "dictionary", "forwarding"],
        ["they are required for all functions", "they improve type safety"],
        [
            "Swapping the two: saying *args is a dict.",
            "Claiming **kwargs gives runtime type validation.",
        ],
        "def retry(fn):\n    def wrapper(*args, **kwargs):\n        return fn(*args, **kwargs)\n    return wrapper",
        ["How would you type-hint a kwargs-heavy function?", "Where does FastAPI use this pattern?"],
    ),
    Q(
        "py-decorator",
        "python-decorators",
        "What is a decorator? Write a decorator that logs how long a function takes.",
        "intermediate",
        "A decorator wraps a function to add behaviour without changing its body. It takes the function, "
        "returns a new function, and is applied with @decorator.",
        "A decorator is a callable that receives a function and returns a replacement, so `@log_time` "
        "is equivalent to `func = log_time(func)`. The wrapper calls the original inside a try/finally "
        "and measures elapsed time. I use `functools.wraps` so the original name, docstring and signature "
        "survive, which matters for frameworks that inspect signatures. The pattern is useful for "
        "logging, timing, caching, retries and authentication. The key correctness points are forwarding "
        "*args and **kwargs and returning the wrapped result rather than None.",
        "Decorators compose: `@a` over `@b` applies b first. With arguments, you need three levels — the "
        "factory, the decorator and the wrapper. `functools.wraps` copies `__name__`, `__doc__`, "
        "`__wrapped__` and `__dict__`, which preserves introspection. For async functions a synchronous "
        "wrapper returns a coroutine without awaiting it, so you need an async wrapper. Timing should use "
        "`time.perf_counter`, and a production version would emit structured logs or metrics rather than "
        "print. Heavy decorators on hot paths add overhead, so measure before adding them everywhere.",
        "Whether you can write one correctly, not just define the word.",
        ["callable", "wrapper", "functools.wraps", "perf_counter", "return the result", "compose"],
        ["wrapper", "wraps", "return"],
        ["print statements are enough", "decorators change the function body"],
        [
            "Forgetting to return the wrapper's return value.",
            "Not handling arguments or not using functools.wraps.",
        ],
        "import time, functools\ndef timed(fn):\n    @functools.wraps(fn)\n    def wrapper(*a, **k):\n        start = time.perf_counter()\n        try:\n            return fn(*a, **k)\n        finally:\n            print(fn.__name__, time.perf_counter() - start)\n    return wrapper",
        ["How would you write a decorator with arguments?", "What changes for an async function?"],
        "coding",
    ),
    Q(
        "py-generator-memory",
        "python-iterators-generators",
        "What is a generator, and why would you use one instead of returning a list?",
        "intermediate",
        "A generator produces values one at a time using yield. It does not build the whole list, so it "
        "uses far less memory and can start producing results immediately.",
        "A generator function contains `yield`; calling it returns a generator object that produces the "
        "next value on each iteration and remembers its local state between calls. A list comprehension "
        "materialises every element, so memory grows with the input. With a generator, memory stays "
        "roughly constant. That matters when reading a large file, streaming API results or batching "
        "embedding requests. The trade-off is single use: once exhausted, a generator yields nothing "
        "more, and you cannot index it or take its length without consuming it.",
        "A generator implements the iterator protocol, suspends at `yield` and resumes with `send`. It is "
        "an example of lazy evaluation: work is deferred until demanded. For a 5 GB log, `for line in f` "
        "keeps one line in memory instead of the whole file. For RAG ingestion, a generator can yield "
        "chunks and let the embedding step consume them in batches, bounding peak memory. The costs are "
        "one-shot semantics, harder debugging, and the risk of holding resources open if the consumer "
        "stops early, which is why generator-based file handling should still use `with` inside the "
        "generator or explicit `close()`.",
        "Whether you understand laziness and can connect it to memory in a real pipeline.",
        ["yield", "lazy", "memory", "single use", "iterator protocol"],
        ["yield", "memory", "lazy"],
        ["generators are always faster", "you can index a generator"],
        [
            "Saying a generator is just a list with different syntax.",
            "Ignoring that it can only be consumed once.",
        ],
        "def read_lines(path):\n    with open(path, encoding='utf-8') as f:\n        for line in f:\n            yield line.strip()",
        ["What happens if you iterate it twice?", "How would you batch 1 million embeddings?"],
    ),
    Q(
        "py-gil",
        "python-gil-concurrency",
        "What is the GIL, and how does it affect threading versus multiprocessing?",
        "advanced",
        "The GIL lets only one thread run Python bytecode at a time. Threads still help with waiting on "
        "network or disk, but CPU-heavy work needs processes.",
        "The Global Interpreter Lock is a mutex in CPython that allows one thread to execute Python "
        "bytecode at a time. It exists largely to make reference counting and memory management safe. "
        "For I/O-bound work, threads are effective because the lock is released while waiting on "
        "network, disk or a database. For CPU-bound pure-Python work, threads do not give parallelism, "
        "so `multiprocessing` or native extensions are needed. `asyncio` is a third option: cooperative "
        "concurrency on one thread, good for many simultaneous network waits. The GIL is not a "
        "thread-safety guarantee; shared mutable state still needs locks or message passing.",
        "The GIL is an implementation detail of CPython, not a language requirement. It serialises "
        "bytecode execution but is released around blocking I/O and inside many C extensions such as "
        "NumPy, which can release it for vectorised operations. Threads therefore help with I/O and some "
        "native compute, while processes bypass the GIL entirely at the cost of memory and pickling. "
        "Choosing a model is a workload question: CPU-bound → process pool; I/O-bound with moderate "
        "concurrency → threads; very high I/O concurrency → asyncio with an async client. Free-threaded "
        "builds are emerging, but the safe interview answer is to reason about the workload and measure.",
        "Whether you choose a concurrency model from evidence rather than repeating a slogan.",
        ["mutex", "bytecode", "I/O-bound", "CPU-bound", "process pool", "asyncio", "not thread-safe"],
        ["one thread at a time", "I/O", "process"],
        ["threads never help", "the GIL makes code thread-safe"],
        [
            "Saying the GIL means Python cannot do concurrency at all.",
            "Confusing the GIL with a lock you must acquire in your own code.",
        ],
        "A FastAPI service fetching 20 URLs: asyncio or a thread pool. Resizing 10,000 images in pure Python: process pool.",
        ["Can NumPy release the GIL?", "How would you serve 1,000 concurrent requests?"],
    ),
    Q(
        "py-is-vs-equals",
        "python-data-types",
        "What is the difference between `is` and `==`?",
        "beginner",
        "`==` compares values. `is` compares whether two names point to the same object in memory.",
        "`==` calls `__eq__` and asks whether two objects have equal value. `is` compares identity, "
        "meaning the same object. The correct use of `is` is for singletons such as `None`, `True` and "
        "`False`, and for sentinel objects. Using `is` for numbers or strings can appear to work because "
        "of interning and small-integer caching, but it is unreliable and a common interview trap. For "
        "value comparison, always use `==`; for a missing-value check, `x is None` is preferred over "
        "`x == None` because it cannot be affected by a custom `__eq__`.",
        "Identity is `id(a) == id(b)`; equality is `a.__eq__(b)`. They can disagree: two equal lists are "
        "different objects, and `float('nan')` is not equal to itself but `nan is nan` may be true for "
        "the same object. Interning of small integers and some strings is an implementation optimisation "
        "and must never be relied on. Custom classes inherit identity-based equality unless `__eq__` is "
        "defined, and defining `__eq__` without `__hash__` makes instances unhashable. That matters when "
        "objects are used as dict keys.",
        "Whether you know the object model, not just the syntax.",
        ["identity", "value", "None", "singleton", "interning", "__eq__"],
        ["identity", "value", "None"],
        ["they are the same", "is is faster so use it"],
        [
            "Using `is` to compare strings or numbers.",
            "Saying `is` compares values.",
        ],
        "a = [1, 2]; b = [1, 2]; a == b is True, a is b is False.",
        ["Why does `x is 1000` sometimes fail?", "What happens if you define __eq__ without __hash__?"],
    ),
    Q(
        "py-exception-practice",
        "python-exceptions",
        "How do you handle exceptions properly in a production Python service?",
        "intermediate",
        "Catch specific exceptions where you can recover, log with context, convert domain errors into "
        "clear API responses, and never swallow errors silently.",
        "I separate three layers. At the boundary, validation rejects bad input with a clear message. "
        "Inside the domain, I raise specific exceptions such as `DocumentNotFound` or `LLMTimeout` "
        "rather than returning None. At the API layer, a handler maps those to 404 or 503 with a stable "
        "error shape. I catch only exceptions I can act on, and use `raise ... from exc` to preserve the "
        "cause. A bare `except` is reserved for top-level logging right before shutdown. Transient "
        "failures such as a timeout get bounded retries with backoff; programming errors such as "
        "TypeError should fail loudly.",
        "Good handling is about failure classification. Recoverable operational errors (timeouts, rate "
        "limits) are retried with jitter and a cap; client errors (invalid input) are rejected without "
        "retry; invariant violations are bugs and should surface. Custom exception hierarchies let "
        "callers discriminate without string matching. `finally` and context managers guarantee cleanup. "
        "Logging should include a correlation ID and the operation, not the full payload with personal "
        "data. In async code, cancellation is a distinct path (`asyncio.CancelledError`) and should "
        "usually propagate. Tests should assert the mapping from domain error to HTTP status.",
        "Whether you can design failure behaviour instead of wrapping everything in try/except.",
        ["specific exception", "log", "raise from", "retry", "idempotency", "domain error", "HTTP status"],
        ["specific", "log", "retry"],
        ["catch everything and return None", "retry every error"],
        [
            "Catching Exception and continuing as if nothing happened.",
            "Retrying a validation error or a programming bug.",
        ],
        "except httpx.TimeoutException as exc:\n    raise LLMTimeout('provider timed out') from exc",
        ["Which errors should never be retried?", "How do you avoid leaking personal data into logs?"],
    ),
    Q(
        "py-oop-design",
        "python-inheritance-polymorphism",
        "When would you use inheritance and when composition? Give an example from your projects.",
        "intermediate",
        "Use inheritance for a genuine is-a relationship with shared behaviour. Use composition when an "
        "object has or uses another object, which is more flexible and easier to test.",
        "Inheritance lets a subclass reuse and override parent behaviour, and it works when the subtype "
        "really is a specialisation. Composition stores another object and delegates to it, which keeps "
        "coupling low and lets me swap implementations. In my RAG project, I would not subclass every "
        "vector store from one base class just to share a method. I would define a small interface such "
        "as `add`, `search` and `delete`, then have provider classes implement it, with the pipeline "
        "holding one as a dependency. That is composition plus duck typing, and it makes the pipeline "
        "testable with a fake store.",
        "The Liskov substitution principle is the test for inheritance: a subclass must be usable "
        "anywhere the parent is, without surprising behaviour. Deep hierarchies become fragile because a "
        "change at the root affects every leaf. Composition keeps the dependency explicit and allows "
        "runtime selection. Python supports both nominal contracts via ABCs and structural contracts via "
        "`typing.Protocol`, which is often the cleanest choice for pluggable infrastructure. The "
        "trade-off is more delegation boilerplate, which is usually cheaper than a rigid hierarchy.",
        "Whether you can justify a design decision with coupling and testability, not dogma.",
        ["is-a", "has-a", "delegation", "Liskov", "Protocol", "testability"],
        ["is-a", "has-a", "composition"],
        ["inheritance is always bad", "composition means no interfaces"],
        [
            "Saying always use one and never the other.",
            "Giving an example where the subclass is not substitutable.",
        ],
        "class RagPipeline:\n    def __init__(self, store):\n        self.store = store  # composition",
        ["What is the Liskov substitution principle?", "How would you test the pipeline without a real vector DB?"],
    ),
]
