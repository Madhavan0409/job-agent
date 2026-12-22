"""Deep-topic batch BZ: Java, JavaScript, Go and systems topics.

Each blueprint follows the schema in ``deep_topics``: prose, a runnable
standard-library implementation, the exact output it produces, a debugging
case, exactly five follow-ups and a project drill grounded in real files
from this repository. The code simulates the systems it teaches; nothing
here touches the network or the filesystem, and this module imports nothing
from ``app`` at import time.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-exceptions": {
        "depth": "full",
        "intro": (
            "In one sentence: Java's checked exceptions are enforced by the compiler, unchecked "
            "ones mark bugs, and the real skill is classifying a failure, preserving its cause and "
            "retrying only what is safe. This topic goes past the hierarchy: try-with-resources "
            "ordering, suppressed exceptions, exception chaining, retry policy, working code that "
            "models all of it in Python, a swallowed-cause debugging case and the follow-ups."
        ),
        "what": (
            "Throwable is the root. Error and its subclasses (OutOfMemoryError, "
            "StackOverflowError) signal JVM-level problems an application should not catch. "
            "Exception is the application channel. Checked exceptions - IOException, SQLException, "
            "InterruptedException - are Exception subclasses that are not RuntimeException: the "
            "compiler requires every method that can throw one to declare it or catch it. Unchecked "
            "exceptions are RuntimeException and its subclasses (NullPointerException, "
            "IllegalArgumentException, IllegalStateException) plus Error: they are not enforced and "
            "usually mean a bug. Checked-ness is a compile-time property; at runtime every exception "
            "is just an object with a message, a cause and a stack trace."
        ),
        "why": (
            "The distinction is a design decision, not a law of nature. A checked exception tells "
            "the caller 'this can fail for a reason outside your control, and you can plausibly "
            "recover' - a timeout, a missing file, bad user input. An unchecked exception says 'the "
            "program has a bug' - a null dereference, a broken index, a violated invariant. Getting "
            "the category wrong is expensive: a checked exception for a bug forces every caller to "
            "write a meaningless catch, while an unchecked exception for a recoverable failure means "
            "callers forget to handle it. Interviews test whether you can justify the choice and "
            "keep the cause chain, not whether you can recite the hierarchy."
        ),
        "where": [
            "I/O and network clients where the remote side can fail",
            "Service layers that translate database errors into domain errors",
            "HTTP boundaries that map domain errors to status codes",
            "Retry loops around transient operations",
            "Resource cleanup with files, sockets and transactions",
        ],
        "how": [
            "Throw IllegalArgumentException for a violated precondition, IllegalStateException for a wrong object state, and a domain exception for a business rule.",
            "Declare a checked exception on the method that can actually fail; let callers decide to retry, fall back or surface it.",
            "Catch the most specific type you can handle - never Throwable - and use multi-catch when the handling is identical.",
            "Prefer try-with-resources to try/finally: resources close in reverse order and a close failure is attached as suppressed instead of lost.",
            "When wrapping, always pass the cause: throw new RecordException(message, cause).",
            "Translate at layer boundaries: SQLException -> repository error -> domain error -> HTTP 404/409/500.",
            "Retry only transient, idempotent failures, with a bound, backoff and jitter; never retry validation errors or non-idempotent writes without an idempotency key.",
            "Log once, at the boundary that handles the exception; rethrow after adding context instead of logging and swallowing.",
            "Handle InterruptedException by restoring the flag (Thread.currentThread().interrupt()) and returning, not by ignoring it.",
            "Keep finally for cleanup only - never return or throw from it.",
        ],
        "tradeoffs": [
            "Checked vs unchecked: checked documents recoverability and is enforced, but pollutes signatures, leaks through lambdas and tempts callers to swallow; unchecked keeps APIs clean but relies on discipline and docs.",
            "try-with-resources vs finally: the former handles suppression and reverse order for free; the latter is only needed for non-AutoCloseable cleanup.",
            "Wrap vs propagate: wrapping adds a domain layer and context but creates long cause chains; propagating leaks implementation types to callers.",
            "Retry vs fail fast: retries hide blips but amplify load during an outage and can duplicate non-idempotent effects.",
            "Broad catch at the request boundary vs in library code: at the boundary it turns an unexpected error into a 500 with context; in a library it hides bugs.",
            "Log and rethrow duplicates logs across layers; log without rethrow loses the failure.",
        ],
        "architecture": [
            "Throwable -> Error (JVM failures) and Exception -> RuntimeException (unchecked)",
            "caller -> service -> repository: each layer handles, translates or declares",
            "retry policy wraps only transient operations",
            "HTTP boundary: domain error -> status code + error body",
            "resource scope: acquire -> use -> close, in reverse order, even on failure",
        ],
        "worked_example": (
            "The code fetches two records. 'ok' prints value: OK after one open/close pair. 'boom' "
            "opens conn1, closes it, catches TransientError, logs the retry, opens conn2, closes it, "
            "retries again, then raises RecordError chained from the last TransientError; the caller "
            "prints handled: ... and cause: TransientError. The close lines appear before the retry "
            "lines because the with block exits before the except body runs - exactly Java's "
            "try-with-resources plus catch order. Finally, parse('not-a-number') raises ValueError, "
            "which is not an AppError, so the first handler cannot catch it and the outer handler "
            "prints unchecked escaped: ValueError."
        ),
        "skeleton": '''class AppError(Exception):
    pass

class TransientError(AppError):
    pass

class RecordError(AppError):
    pass

class Resource:
    def __init__(self, name, log):
        ...
    def read(self, record):
        # TODO: raise TransientError for "boom", otherwise return record.upper()
        ...
    def __enter__(self):
        # TODO: log "open <name>" and return self
        ...
    def __exit__(self, exc_type, exc, tb):
        # TODO: log "close <name>"; do not suppress the exception
        ...

LOG = []

def fetch(record, attempts=2):
    # TODO: open a resource per attempt, catch ONLY TransientError,
    # keep the last error and raise RecordError(...) from it
    ...

def parse(record):
    return int(record)

# TODO: call fetch for "ok" and "boom", handle RecordError, print the cause;
# TODO: show that ValueError escapes an `except AppError` handler.
''',
        "implementation": '''# Java's exception model in Python form: a checked-style hierarchy,
# try-with-resources and exception chaining.


class AppError(Exception):
    """Checked-style base: callers are expected to handle it."""


class TransientError(AppError):
    """A recoverable failure: the same call may succeed later."""


class RecordError(AppError):
    """A failure with the context of the record that caused it."""


class Resource:
    def __init__(self, name, log):
        self.name = name
        self.log = log

    def read(self, record):
        if record == "boom":
            raise TransientError("socket reset")
        return record.upper()

    def __enter__(self):
        self.log.append(f"open {self.name}")
        return self

    def __exit__(self, exc_type, exc, tb):
        self.log.append(f"close {self.name}")
        return False


LOG = []


def fetch(record, attempts=2):
    last = None
    for attempt in range(1, attempts + 1):
        try:
            with Resource(f"conn{attempt}", LOG) as connection:
                return connection.read(record)
        except TransientError as error:
            last = error
            LOG.append(f"retry {record} after {error}")
    raise RecordError(f"record {record} failed after {attempts} attempts") from last


def parse(record):
    return int(record)  # ValueError is the unchecked analogue


for record in ("ok", "boom"):
    try:
        print("value:", fetch(record))
    except RecordError as error:
        print("handled:", error)
        print("cause:", type(error.__cause__).__name__)

try:
    parse("not-a-number")
except AppError:
    print("never printed")
except ValueError as error:
    print("unchecked escaped:", type(error).__name__)

print("log:")
for line in LOG:
    print(" ", line)''',
        "line_notes": [
            "class AppError(Exception) is the checked-style base; TransientError and RecordError are the recoverable branch.",
            "__enter__/__exit__ model AutoCloseable and try-with-resources; returning False from __exit__ means the exception keeps propagating.",
            "The with block closes the resource before the except body runs, the same order as try-with-resources followed by catch.",
            "fetch retries only TransientError; any other exception escapes immediately, which is the point of the narrow catch.",
            "raise RecordError(...) from last maps to Java's constructor cause: the original failure is preserved, not replaced.",
            "parse raises ValueError, the unchecked analogue: it passes straight through except AppError.",
            "type(error.__cause__).__name__ proves the chain survived the wrap.",
        ],
        "expected_output": """value: OK
handled: record boom failed after 2 attempts
cause: TransientError
unchecked escaped: ValueError
log:
  open conn1
  close conn1
  open conn1
  close conn1
  retry boom after socket reset
  open conn2
  close conn2
  retry boom after socket reset""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report says 'record 7 failed' with no useful detail. The usual cause is a catch that "
            "wraps without the cause: throw new RuntimeException(\"record failed\") drops the "
            "original stack trace. Diagnose by printing the cause chain (e.getCause() repeatedly) "
            "and by checking suppressed exceptions: in try-with-resources, if close() throws while "
            "the body already failed, the body exception is primary and the close exception is in "
            "getSuppressed() - losing it hides a leak. A second cause is a catch that is too broad: "
            "if the retry loop catches AppError instead of TransientError, a validation bug is "
            "retried and then reported as a transient failure, so the log says 'failed after 2 "
            "attempts' when retrying was pointless. In this lesson, change read() to raise "
            "ValueError for 'boom': the except TransientError no longer fires, so there is no retry "
            "and the ValueError reaches the caller. Fix by narrowing the catch, preserving the "
            "cause, and logging once at the boundary. For InterruptedException, never swallow it - "
            "restore the interrupt flag and return."
        ),
        "followups": [
            {
                "q": "When should a custom exception be checked and when unchecked?",
                "a": "Checked when the caller can recover or must make a policy decision - retry, ask the user, fall back to a cache. Unchecked when it signals a violated precondition or a bug, because catching it would only hide the defect. Many teams use unchecked domain exceptions plus a boundary that maps them to responses, since checked exceptions leak through layered APIs and lambdas.",
            },
            {
                "q": "Why does try-with-resources close before catch, and what is a suppressed exception?",
                "a": "The resource is closed as the try block exits, before the catch clause of the same statement handles the body exception. If close() also throws, the body exception stays primary and the close exception is attached with addSuppressed, retrievable by getSuppressed(). With try/finally you would have to preserve that yourself, and a naive finally loses the original.",
            },
            {
                "q": "Which exceptions are safe to retry?",
                "a": "Only transient, idempotent failures: timeouts, connection resets, 429 and 503. Never retry 4xx validation errors, and never retry a non-idempotent write without an idempotency key. Bound the attempts, add backoff with jitter, rethrow the last cause, and stop retrying when the operation is not safe to repeat.",
            },
            {
                "q": "What is wrong with catch (Exception e) { log.error(e); }?",
                "a": "It swallows the failure: the method returns as if it succeeded, the caller cannot react, and the log is written where the error was not handled. Either handle it - recover, fall back, return a typed failure - or rethrow after adding context. Log once at the boundary that actually decides the outcome.",
            },
            {
                "q": "What happens if finally returns or throws?",
                "a": "A return in finally discards the pending exception or return value, and a throw in finally replaces the original exception. That is how a cleanup bug hides the real failure. Keep finally to cleanup only, and prefer try-with-resources for anything closeable.",
            },
        ],
        "spoken_answer": (
            "Java separates failures into checked exceptions, which the compiler forces you to "
            "declare or catch, and unchecked ones - RuntimeException and Error - which signal bugs "
            "or JVM problems. My rule is checked for a recoverable external failure the caller can "
            "act on, unchecked for a broken precondition or invariant. The mechanics that matter are "
            "try-with-resources, which closes in reverse order and attaches a close failure as "
            "suppressed instead of losing the body exception, and chaining, so a wrap always keeps "
            "the cause. At layer boundaries I translate: a SQLException becomes a domain error, and "
            "the HTTP layer maps that to a status code. I retry only transient, idempotent failures "
            "with a bound and backoff, and I never catch Exception just to log and continue. In the "
            "lesson I modelled this in Python: a checked-style hierarchy, a resource context "
            "manager, a bounded retry that catches only the transient error, and a ValueError that "
            "escapes the domain handler - which is exactly the checked/unchecked split."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/ats.py _get_json retries up to RETRIES and classifies the status first: 401/403/404/410 return immediately, 429 and other errors are retried with a growing sleep. Why classify before retrying?",
                "a": "Retrying an unrecoverable 404 wastes time and hammers the board; 429 is explicitly transient. The function returns (payload, status, error) so a failure is data at this layer, and the caller decides. It is the same rule as retrying only TransientError.",
            },
            {
                "q": "In the same function the network call is wrapped in except Exception, but an HTTP 500 is not thrown - it becomes an error string. Why the asymmetry?",
                "a": "An exception from the HTTP client is an unexpected transport failure; an HTTP status is an expected protocol outcome. The broad catch converts the first into data for the caller, which then decides whether to retry or report. Catching the status as an exception would hide the classification logic.",
            },
            {
                "q": "app/pipeline.py catches errors per job and continues - 'one job must not kill the run'. Why is that catch inside the loop and not around the whole run?",
                "a": "Because the unit of recovery is one job: a failure should be recorded for that job while the remaining jobs still run. A top-level catch would abort the run and lose the rest, and it would also blur which job failed.",
            },
            {
                "q": "app/api/routes.py raises HTTPException(404) for a missing job and catches tracking.TransitionError to map it to a response. Why translate at the boundary?",
                "a": "The domain knows state transitions, not HTTP status codes. Keeping the mapping in the route means the service stays reusable from the CLI and tests, and the API owns its own error contract.",
            },
            {
                "q": "app/coach/coding.py distinguishes a Java compilation timeout (40s) from a run timeout (10s) and reports each. Why is that more useful than one generic failure?",
                "a": "They have different causes and fixes: a compile timeout usually means a huge generated program or a stuck compiler, while a run timeout means an infinite loop. The learner gets an actionable message, and the timeout is an operational failure, not a wrong answer.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set attempts=1 and predict the log before running. "
            "Finally make Resource.read raise ValueError instead of TransientError for 'boom' and "
            "explain why no retry happens."
        ),
        "common_errors": [
            "catch (Exception e) {} - swallowing the failure",
            "Logging and rethrowing the same exception at every layer",
            "Retrying every exception, including validation errors and 4xx",
            "Throwing a new exception without the cause",
            "Using exceptions for ordinary control flow",
            "Returning from finally, which discards a pending exception",
            "Declaring throws Exception instead of the specific type",
            "Ignoring InterruptedException",
        ],
        "modifications": [
            "Add a checked-style InvalidRecord(AppError) that fetch must declare and the caller must handle.",
            "Make Resource.__exit__ raise on close and print the suppressed exception to prove the body error survives.",
            "Add exponential backoff and a retryable(error) predicate; prove that a 404-style error is not retried.",
            "Add an HTTP-boundary function that maps RecordError to 503 and ValueError to 400.",
        ],
        "challenge": (
            "Implement fetch with a retryable predicate, exponential backoff in logical ticks "
            "(0.1, 0.2, 0.4 - no real sleeping) and a per-call attempt budget. Prove with the log "
            "that a non-retryable error is raised after exactly one attempt, and that the final "
            "RecordError still chains the first cause."
        ),
        "interview": [
            {"q": "Design an exception hierarchy for a payment service.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between checked and unchecked exceptions, and when do you choose each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle an exception that must not be retried?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-streams": {
        "depth": "full",
        "intro": (
            "In one sentence: a Java Stream is a lazy, one-shot pipeline that does no work until a "
            "terminal operation pulls it - and may stop pulling early. This topic covers "
            "intermediate versus terminal operations, fusion and short-circuiting, collectors and "
            "parallel streams, working code that implements the pipeline in Python, a 'my stream "
            "does nothing' debugging case and the follow-ups."
        ),
        "what": (
            "A Stream is a pipeline over a source: a sequence of elements supporting intermediate "
            "operations (map, filter, sorted, distinct, limit, peek) that return another stream, and "
            "a terminal operation (collect, reduce, forEach, count, anyMatch, findFirst) that "
            "consumes it and produces a result. Streams do not store elements; they describe work. "
            "Intermediate operations are lazy and fused into one pass, and short-circuit terminals "
            "stop pulling from the source as soon as the answer is known. A stream is single-use: "
            "once a terminal runs, it is consumed, and a second terminal throws "
            "IllegalStateException."
        ),
        "why": (
            "The value is composition and laziness: you say what, not how, and the library can "
            "short-circuit, fuse stages and avoid intermediate collections. The cost is that the "
            "work happens somewhere else - a pipeline without a terminal does nothing, a reused "
            "stream throws, side effects in peek are invisible until the terminal, and parallel "
            "streams bring their own hazards. Interviews test laziness, one-shot semantics and when "
            "a plain loop is clearer."
        ),
        "where": [
            "Transforming and filtering collections of DTOs",
            "Grouping and aggregating with Collectors",
            "Reading a file line by line with Files.lines",
            "Short-circuit searches (findFirst, anyMatch) over large or infinite sources",
            "Optional chains that return a stream of zero or one element",
        ],
        "how": [
            "Obtain a source: collection.stream(), Arrays.stream, Stream.of, Files.lines, IntStream.range.",
            "Intermediate operations build the pipeline; nothing runs yet.",
            "Stateless stages (map, filter) fuse; stateful stages (sorted, distinct) buffer.",
            "A terminal operation triggers the pull loop; short-circuit terminals stop early.",
            "Collect with Collectors.groupingBy, toMap, joining or counting.",
            "Use primitive streams (IntStream, mapToInt) to avoid boxing.",
            "Close I/O-backed streams with try-with-resources.",
            "parallel() splits the source via a spliterator and runs on the common ForkJoinPool; use it only for CPU-heavy, independent, stateless work.",
            "Keep side effects out of intermediate stages; collect the result instead.",
        ],
        "tradeoffs": [
            "Laziness: avoids work and memory, but hides when things run and makes debugging harder.",
            "Fused pipeline vs loop: streams read well for transformations; loops are easier to break, inspect and combine with checked exceptions.",
            "Parallel streams: easy to write, often slower for small data or I/O, and shared mutable state breaks; the common pool is shared with the rest of the JVM.",
            "peek: handy for debugging, wrong for business side effects because short-circuiting may skip it.",
            "Boxing: Stream<Integer> allocates; IntStream avoids it.",
            "Collectors: expressive, but toMap throws on duplicate keys and groupingBy downstreams get complex fast.",
            "One-shot: enforces the pipeline model but turns reuse into a runtime error.",
        ],
        "architecture": [
            "source (collection/array/IO) -> spliterator",
            "pipeline: a list of stages, each wrapping the previous spliterator",
            "terminal: pull loop, optionally short-circuiting",
            "collect: supplier + accumulator + combiner (the combiner matters only in parallel)",
            "parallel: split the spliterator, run fork-join, merge",
        ],
        "worked_example": (
            "The source is 1..7. map squares and filter evens build three stages; nothing is "
            "printed because there is no terminal. anyMatch(n > 20) pulls 1 (dropped), 4 (peeked), "
            "9 (dropped), 16 (peeked), 25 (dropped), 36 (peeked, matches) and stops - 7 is never "
            "pulled. The peek list is [4, 16, 36]. The second collect on the same stream throws "
            "because the first one consumed it. limit(3) over range(1, 100) pulls exactly 1, 2, 3."
        ),
        "skeleton": '''from itertools import islice


class StreamClosed(Exception):
    pass


class Stream:
    def __init__(self, iterable, ops=(), state=None):
        # TODO: store the source, the stages and a shared one-shot flag
        ...

    def map(self, fn):
        # TODO: return a new Stream with one lazy stage
        ...

    def filter(self, pred):
        ...

    def peek(self, fn):
        ...

    def limit(self, n):
        ...

    def _terminal(self):
        # TODO: raise StreamClosed on reuse; mark used; build the iterator
        ...

    def collect(self):
        # TODO: list(self._terminal())
        ...

    def any_match(self, pred):
        # TODO: short-circuit using any(...)
        ...


# TODO: build a pipeline, prove it is lazy, short-circuit it,
# TODO: reuse a consumed stream and show the error, and limit an infinite source.
''',
        "implementation": '''# A one-shot, lazy stream pipeline: the shape of Java's Stream API.

from itertools import islice


class StreamClosed(Exception):
    pass


class Stream:
    def __init__(self, iterable, ops=(), state=None):
        self._iterable = iterable
        self._ops = list(ops)
        self._state = state if state is not None else {"used": False}

    def _op(self, op):
        return Stream(self._iterable, self._ops + [op], self._state)

    def map(self, fn):
        def op(it):
            for x in it:
                yield fn(x)
        return self._op(op)

    def filter(self, pred):
        def op(it):
            for x in it:
                if pred(x):
                    yield x
        return self._op(op)

    def peek(self, fn):
        def op(it):
            for x in it:
                fn(x)
                yield x
        return self._op(op)

    def limit(self, n):
        return self._op(lambda it, n=n: islice(it, n))

    def _terminal(self):
        if self._state["used"]:
            raise StreamClosed("stream has already been operated upon or closed")
        self._state["used"] = True
        it = iter(self._iterable)
        for op in self._ops:
            it = op(it)
        return it

    def collect(self):
        return list(self._terminal())

    def any_match(self, pred):
        return any(pred(x) for x in self._terminal())

    def count(self):
        return sum(1 for _ in self._terminal())


seen = []
evens = (
    Stream([1, 2, 3, 4, 5, 6, 7])
    .map(lambda n: n * n)
    .filter(lambda n: n % 2 == 0)
    .peek(seen.append)
)
print("before terminal:", seen)
print("any > 20:", evens.any_match(lambda n: n > 20))
print("after short-circuit:", seen)

fresh = Stream([1, 2, 3]).map(lambda n: n + 10)
print("collect:", fresh.collect())
try:
    fresh.collect()
except StreamClosed as error:
    print("second terminal:", error)

pulled = []
short = Stream(range(1, 100)).peek(pulled.append).limit(3).collect()
print("limit:", short, "pulled:", pulled)

print("count:", Stream([1, 2, 3, 4]).filter(lambda n: n % 2).count())''',
        "line_notes": [
            "_op returns a new Stream that shares the same state dict - that shared dict is the one-shot flag.",
            "map, filter and peek are generator functions: each returns an iterator that pulls from upstream on demand.",
            "islice(it, n) stops pulling after n items, which is exactly limit's short-circuit.",
            "_terminal checks and sets used before building the pipeline, so the second terminal raises immediately.",
            "any_match uses Python's any, which stops at the first truthy predicate - the short-circuit terminal.",
            "collect is list(...), the eager terminal that drains the whole source.",
            "The pipeline holds no elements, only stages; the source is pulled once, at the terminal.",
        ],
        "expected_output": """before terminal: []
any > 20: True
after short-circuit: [4, 16, 36]
collect: [11, 12, 13]
second terminal: stream has already been operated upon or closed
limit: [1, 2, 3] pulled: [1, 2, 3]
count: 2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A developer reports 'my stream does nothing' - the code maps and filters but the list "
            "is unchanged. The pipeline has no terminal; intermediate operations are lazy. Add "
            "collect/toList and it runs. A second classic is IllegalStateException: stream has "
            "already been operated upon or closed - a stream stored in a field or reused in two "
            "methods; streams are one-shot, so create a fresh one from the source. A third: side "
            "effects in peek disappear when the terminal short-circuits (findFirst, anyMatch) - "
            "peek is for debugging, not business logic. A fourth: a parallel stream appending to an "
            "ArrayList gives missing or corrupt elements - collect instead, or use a thread-safe "
            "structure. Diagnose by replacing the pipeline with a for loop that prints each stage."
        ),
        "followups": [
            {
                "q": "Why doesn't a pipeline run until the terminal?",
                "a": "Because intermediate operations only record stages; the source is pulled by the terminal's loop. That is what allows fusion - one pass instead of one collection per stage - and short-circuiting: the terminal controls how many elements it requests.",
            },
            {
                "q": "Why is a stream one-shot?",
                "a": "It wraps a mutable iterator and a pipeline bound to it. Reusing it would return half-consumed results, so the library fails loudly instead. If you need the data twice, collect it or create a new stream from the source.",
            },
            {
                "q": "When is a parallel stream actually faster?",
                "a": "For large, CPU-bound, independent work with cheap splitting, no shared mutable state and no ordering requirement. It is usually slower for small data, I/O-bound work, ordered operations and boxing, and it shares the common ForkJoinPool with the rest of the JVM. Measure before and after.",
            },
            {
                "q": "peek vs forEach?",
                "a": "peek is an intermediate operation meant for debugging and may be skipped when a short-circuit terminal stops early, or when the implementation can prove it is unnecessary. forEach is terminal and runs for every element that reaches it. Neither should mutate business state.",
            },
            {
                "q": "Stream vs for loop?",
                "a": "Streams win for declarative transforms and aggregation - filter, group, join - and short-circuit searches. Loops win for complex early exits, checked exceptions, index manipulation and step-through debugging. Choose the one that makes the intent obvious.",
            },
        ],
        "spoken_answer": (
            "A Java Stream is a lazy pipeline over a source. Intermediate operations - map, filter, "
            "sorted, limit - return another stream and do no work; a terminal operation - collect, "
            "reduce, anyMatch, findFirst - pulls elements through the fused stages and produces the "
            "result. Because the terminal drives the pull, short-circuit terminals can stop early, "
            "and a stream is one-shot: after a terminal it is consumed and reuse throws. The main "
            "trade-offs are readability versus debuggability, laziness versus surprise, and "
            "parallel streams versus their overhead and safety requirements - parallel only pays "
            "for large, CPU-bound, independent work. Collectors make aggregation expressive, at the "
            "price of duplicate-key surprises in toMap. In the lesson I implemented the pipeline: "
            "generator stages sharing a one-shot flag, anyMatch stopping at 36, and a second "
            "terminal raising."
        ),
        "project_drill": [
            {
                "q": "app/discovery/jsonld.py _iter_nodes is a recursive generator using yield from. How is it a stream?",
                "a": "It traverses arbitrarily nested JSON-LD without building an intermediate list: each yield is one element pulled by the caller, and yield from delegates to the child iterator. find_job_postings can stop at the first matching JobPosting, so the rest of a large tree is never visited. That is the same lazy pull model as a Stream.",
            },
            {
                "q": "app/db/base.py session_scope is a generator-based context manager. What does each part correspond to?",
                "a": "Code before yield is setup (open the session), code after yield is the success path (commit), and the finally block is guaranteed cleanup (close), with the except doing rollback. It is the same acquire-use-release shape as a resource in a try-with-resources, expressed as a pull iterator.",
            },
            {
                "q": "app/coach/content/coding.py's py-batches exercise asks for a materialised list but says a generator variant matters in production. Why?",
                "a": "The list holds every batch at once, which is fine for small test cases and wrong for embedding a large corpus: batching exists to bound memory and API payloads. A generator version yields one batch at a time so only one batch is alive. The trade-off is that it can be consumed once - the same one-shot rule as a stream.",
            },
            {
                "q": "app/coach/content/__init__.py builds GENERATED_QUESTIONS eagerly at import from every topic. Why is eager correct here and lazy would be wrong?",
                "a": "The questions are a finite, small, shared registry that every request looks up by slug, and building them once at import makes lookups cheap and failures early. Laziness would save startup time only if most were never used, but the coach serves them all; eager also means a broken generator fails the test suite immediately.",
            },
            {
                "q": "app/coach/coding.py's equal() uses all(... for ...) to compare dicts and lists. Why is that short-circuiting useful?",
                "a": "all stops at the first false element, so a mismatch deep in a large expected value costs only the elements compared so far, and the generator never materialises the comparison list. It is anyMatch/ allMatch over the expected structure - the same lazy terminal pattern, applied to test judging.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move .limit(3) before .peek(...) and explain why the "
            "pulled list changes. Then remove the terminal from the first pipeline and explain why "
            "seen is still empty."
        ),
        "common_errors": [
            "Building a pipeline and forgetting the terminal operation",
            "Reusing a consumed stream",
            "Putting business logic in peek",
            "Assuming parallelStream is faster",
            "Sharing mutable state across a parallel stream",
            "Forgetting to close Files.lines",
            "Using toMap without a merge function and hitting duplicate keys",
            "Using a stream where a simple loop would be clearer",
        ],
        "modifications": [
            "Add distinct() and sorted(reverse=True) as stateful stages and observe when they buffer.",
            "Implement reduce(identity, accumulator) and compare it with count.",
            "Add a parallel flag that processes two batches with threads and see why shared-list appends break.",
            "Replace any_match with find_first returning the first matching element or None.",
        ],
        "challenge": (
            "Implement grouping_by(key_fn) and a simple collect that supports it, then feed it a "
            "lazy infinite source with limit. Prove that the grouping runs only once per element "
            "and that the source is never fully consumed."
        ),
        "interview": [
            {"q": "What is the difference between an intermediate and a terminal operation?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why can a stream be used only once, and how would you reuse the data?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you avoid parallel streams?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-async-await": {
        "depth": "full",
        "intro": (
            "In one sentence: async/await is syntax over promises - an async function always "
            "returns a promise, and await suspends that function until the promise settles without "
            "blocking the thread. This topic covers the mechanism, sequential versus concurrent "
            "awaits, rejection handling, cancellation, working code that models the scheduling in "
            "Python's asyncio, a 'why is my loop so slow' debugging case and the follow-ups."
        ),
        "what": (
            "An async function returns a promise immediately; its body runs synchronously up to the "
            "first await, then suspends. await unwraps a promise: it resumes with the fulfilled "
            "value or throws the rejection at that point, which is why ordinary try/catch works. "
            "The resumption is queued as a microtask, so the event loop keeps serving other work "
            "while the function is suspended. Promise.all starts independent work together; "
            "Promise.allSettled waits for all outcomes; async void is only for event handlers "
            "because the caller gets no promise to await or catch."
        ),
        "why": (
            "It makes asynchronous code read like synchronous code and lets try/catch handle "
            "rejections, which is why it replaced then-chains almost everywhere. But the syntax "
            "hides the scheduling: sequential awaits serialise independent work, a missing await "
            "drops errors into unhandled rejections, await inside forEach waits for nothing, and CPU "
            "work still blocks the loop. Interviews test whether you understand the promise "
            "underneath the sugar - including the microtask ordering."
        ),
        "where": [
            "fetch calls in the browser or Node",
            "DOM event handlers that trigger I/O",
            "React effects and data loaders",
            "Retry loops with backoff",
            "File and network operations with AbortController"
        ],
        "how": [
            "Declare async; every returned value is wrapped in a resolved promise.",
            "await a promise inside try/catch when a rejection is expected.",
            "Start independent promises first, then await Promise.all([...]).",
            "Keep dependent steps sequential: await one, pass its result to the next.",
            "Handle rejections locally with try/catch or at a boundary with .catch; never leave a floating promise.",
            "Cancel with AbortController: pass signal to fetch and abort on timeout or unmount.",
            "In loops, for...of with await is sequential; await Promise.all(items.map(...)) is concurrent; forEach is neither.",
            "Remember the body runs synchronously until the first await.",
            "Offload CPU-heavy work to a worker: await does not make it asynchronous."
        ],
        "tradeoffs": [
            "Sequential clarity vs latency: awaits are easy to read but serialise independent work.",
            "Promise.all fail-fast vs allSettled: the first rejects on one failure but loses the other results; the second gives every outcome.",
            "try/catch vs .catch: local handling keeps context; boundary handling centralises but loses detail.",
            "async/await vs callbacks: readability versus explicit control over scheduling.",
            "Microtask ordering: await continuations run before the next timer, which surprises people who expect setTimeout(0) to interleave.",
            "async void: convenient for events, impossible to await or catch.",
            "Cancellation: AbortController is explicit and composable but must be threaded through every call."
        ],
        "architecture": [
            "promise states: pending -> fulfilled or rejected, with then handlers queued",
            "microtask queue: then/await continuations, drained completely before the next macrotask",
            "macrotask queue: timers, I/O, events",
            "an async function is a generator plus a runner: each await yields a promise, the runner attaches then(resume)",
            "event loop: empty the call stack -> drain microtasks -> take the next macrotask"
        ],
        "worked_example": (
            "Sequential: job a runs to completion before job b starts, so the log is a1, a2, b1. "
            "With gather, both are scheduled; each await is a suspension point, so the log "
            "interleaves a1, b1, a2, b2 and the results come back in argument order. boom raises "
            "after an await, and the try/except catches it at the await point. gather with "
            "return_exceptions=True returns ['c done', RuntimeError] instead of rejecting. Calling an "
            "async function without awaiting returns a coroutine object - the analogue of a promise - "
            "and closing it means the body never runs."
        ),
        "skeleton": '''import asyncio

log = []

async def job(name, steps):
    # TODO: log each step, await a yield point, then return f"{name} done"
    ...

async def boom():
    # TODO: await once, then raise RuntimeError("HTTP 500")
    ...

async def main():
    # TODO: run two jobs sequentially and print the log
    # TODO: clear the log, run them with asyncio.gather and print the interleaving
    # TODO: catch boom with try/except
    # TODO: gather with return_exceptions=True and print the outcome types
    ...

asyncio.run(main())
''',
        "implementation": '''# async/await in Python form: one thread, a queue of ready callbacks,
# and every await a suspension point that lets another task run.

import asyncio

log = []


async def job(name, steps):
    for step in range(1, steps + 1):
        log.append(f"{name}{step}")
        await asyncio.sleep(0)  # yields to the event loop, like awaiting an I/O promise
    return f"{name} done"


async def boom():
    await asyncio.sleep(0)
    raise RuntimeError("HTTP 500")


async def main():
    print("-- sequential await --")
    first = await job("a", 2)
    second = await job("b", 1)
    print(first, "|", second)
    print(log)

    log.clear()
    print("-- Promise.all / gather --")
    results = await asyncio.gather(job("a", 2), job("b", 2))
    print(results)
    print(log)

    print("-- try/catch around await --")
    try:
        await boom()
    except RuntimeError as error:
        print("caught:", error)

    print("-- gather with a rejection --")
    results = await asyncio.gather(job("c", 1), boom(), return_exceptions=True)
    print([type(r).__name__ if isinstance(r, BaseException) else r for r in results])

    print("-- calling an async function returns a coroutine --")
    pending = job("z", 1)
    print(type(pending).__name__)
    pending.close()  # like an unawaited promise: the work never starts


asyncio.run(main())''',
        "line_notes": [
            "asyncio.sleep(0) yields to the loop - the analogue of awaiting an already-pending I/O promise.",
            "log.append happens before the await, which is why the interleaving is visible at all.",
            "await job(...) runs it to completion before the next statement: that is sequential awaiting.",
            "gather schedules both coroutines and returns their results in argument order, like Promise.all.",
            "boom raises after an await, so the caller's try/except sees the rejection at the await point.",
            "return_exceptions turns a rejection into a value in the result list, like Promise.allSettled.",
            "Calling job('z', 1) without awaiting returns a coroutine object; close() is the analogue of a promise whose work never starts. Note the difference: JS starts the body synchronously up to the first await, while Python starts it only when awaited.",
        ],
        "expected_output": """-- sequential await --
a done | b done
['a1', 'a2', 'b1']
-- Promise.all / gather --
['a done', 'b done']
['a1', 'b1', 'a2', 'b2']
-- try/catch around await --
caught: HTTP 500
-- gather with a rejection --
['c done', 'RuntimeError']
-- calling an async function returns a coroutine --
coroutine""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An endpoint got slower after 'adding parallelism': the awaits sit inside a for loop, "
            "so each request starts only after the previous one finishes. Diagnose by timing each "
            "leg and the total; if the total is about the sum, it is sequential. Fix with "
            "Promise.all over mapped promises, keeping dependency order where it is real. A second "
            "bug: an async callback passed to setTimeout or forEach is never awaited by its caller, "
            "so its rejection becomes an unhandled rejection - forEach ignores the returned promise "
            "entirely; use for...of or Promise.all. A third: await fetchData (without parentheses) "
            "awaits the function object, which is not a promise, and silently resolves to it; log "
            "the type of the awaited value. A fourth: a CPU-heavy loop inside an async function - "
            "await does not yield during synchronous code, so the event loop is blocked anyway; move "
            "it to a worker."
        ),
        "followups": [
            {
                "q": "What is the difference between microtasks and macrotasks?",
                "a": "Promise continuations, including the code after await, are microtasks; timers, I/O and events are macrotasks. The event loop drains the entire microtask queue before taking the next macrotask, which is why a resolved promise logs before setTimeout(0), and why a chain of awaits can starve timers if it keeps queueing microtasks.",
            },
            {
                "q": "Promise.all vs Promise.allSettled?",
                "a": "all rejects as soon as one promise rejects - the other results are lost - and otherwise resolves an array in input order. allSettled always resolves, with {status, value} or {status, reason} per input, so it is the right choice when partial success is meaningful, such as loading several independent widgets.",
            },
            {
                "q": "Why is async void only for event handlers?",
                "a": "Because the caller gets no promise: it cannot await completion or catch a rejection, so errors escape to the global handler or crash the process. Event systems ignore return values anyway, so an event handler is the one place where nothing is lost - and even there the handler should catch its own errors.",
            },
            {
                "q": "Does await block the main thread?",
                "a": "No. It suspends the async function and returns control to the event loop, which runs other work. It blocks the logical flow of that one function, not the thread. Synchronous CPU work between awaits still blocks everything.",
            },
            {
                "q": "How do you run independent requests concurrently?",
                "a": "Create the promises first - const a = fetch(urlA); const b = fetch(urlB); - then await Promise.all([a, b]). Awaiting each call immediately serialises them, which is the most common performance bug in async code.",
            },
        ],
        "spoken_answer": (
            "async/await is sugar over promises. An async function always returns a promise, and "
            "await suspends that function until the awaited promise settles, then resumes it as a "
            "microtask with the value or throws the rejection, which is why try/catch works. It does "
            "not block the thread: the event loop keeps running other tasks. The two practical "
            "rules are: start independent work before awaiting it - Promise.all - and never leave a "
            "floating promise, because its rejection becomes unhandled. forEach is the classic trap: "
            "it ignores the promise, so await inside it waits for nothing. Cancellation is explicit "
            "with AbortController, and CPU work is not helped by await at all. In the lesson I "
            "modelled the scheduling with asyncio: sequential awaits log a1 a2 b1, gather "
            "interleaves a1 b1 a2 b2, and gather with return_exceptions turns a rejection into a "
            "value."
        ),
        "project_drill": [
            {
                "q": "app/api/static/app.js's click listener is `async (event) => { ... await navigator.clipboard.writeText(value) ... }` with a try/catch. Why is it async, and what happens without the await?",
                "a": "The handler needs to wait for the clipboard promise before showing 'Copied', and the try/catch only catches the rejection if the promise is awaited. Without await, the write is fire-and-forget: the UI says 'Copied' even when the write rejects, and the catch never runs. The fallback to window.prompt is the recovery path for a denied clipboard.",
            },
            {
                "q": "app/api/static/app.js registers the service worker with `.catch(() => {})`. When is a deliberately silent floating promise acceptable?",
                "a": "When nothing depends on the result and the app works without it: the service worker only adds offline caching, and a failure is not actionable for the user. The clipboard path is the opposite - failure changes behaviour, so it is caught and handled. Silencing a promise is a decision that must be justified by the consequence, not a default.",
            },
            {
                "q": "app/coach/routes.py's api_answer is `async def` and awaits `request.json()`, then calls synchronous session.get and evaluate_answer. What is the scheduling consequence?",
                "a": "Awaiting the body is genuinely async. The DB read and evaluation are synchronous, and in an async endpoint they run on the event loop, so a slow evaluation delays every other request served by that loop. FastAPI runs plain `def` endpoints in a threadpool; for a local single-user dashboard the cost is small, but heavy CPU work inside an async endpoint is exactly the 'await does not help CPU' trap.",
            },
            {
                "q": "app/api/main.py's access_guard middleware does `return await call_next(request)`. Why must it await instead of returning the call?",
                "a": "call_next returns a coroutine that runs the rest of the request and produces the response. Returning it unawaited would hand a coroutine object to the framework instead of a response, so it must be awaited; the middleware is itself async because of that. It is the same rule as an async function that forgets to await its own call.",
            },
            {
                "q": "app/coach/static/coach.js schedules the countdown with window.setTimeout(tick, 1000) rather than an async loop. Why is a timer the right primitive there?",
                "a": "The countdown is a repeating side effect with no promise to await - the callback runs as a macrotask once per second. An async loop with await sleep would also work but adds nothing: there is no value to return and no rejection to catch. Knowing when a timer is enough and when you need a promise is part of understanding the event loop.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the gather call to two sequential awaits and "
            "compare the logs. Finally remove the try/except around boom() and observe the "
            "exception terminate main."
        ),
        "common_errors": [
            "Awaiting each request in a loop instead of Promise.all",
            "Using await inside forEach and expecting it to wait",
            "Forgetting await on a call that returns a promise",
            "Leaving a floating promise without a catch",
            "Using async void for anything but event handlers",
            "Assuming await makes CPU work faster",
            "Mixing .then and await inconsistently",
            "Ignoring cancellation, so requests keep running after unmount"
        ],
        "modifications": [
            "Replace gather with sequential awaits and print the elapsed logical steps.",
            "Use return_exceptions=False and catch the rejection from gather.",
            "Add a timeout around boom with asyncio.wait_for and catch the timeout.",
            "Add a third job that depends on the result of the first and keep the others concurrent."
        ],
        "challenge": (
            "Implement a retry helper with exponential backoff that retries only transient errors, "
            "logs each attempt, and stops on the first non-retryable one. Prove with the log that "
            "two independent calls run concurrently while each retries independently."
        ),
        "interview": [
            {"q": "What does await do under the hood?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does await inside forEach not work?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle errors and cancellation in async code?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-this": {
        "depth": "full",
        "intro": (
            "In one sentence: in JavaScript `this` is decided by how a function is called, not "
            "where it was defined - except for arrow functions, which capture it lexically. This "
            "topic covers the binding rules in precedence order, the detached-callback bug, strict "
            "versus sloppy mode, working code that models each rule in Python, a lost receiver "
            "debugging case and the follow-ups."
        ),
        "what": (
            "Every non-arrow function gets `this` at call time. The rules, strongest first: `new` "
            "binds a fresh object; call/apply/bind set it explicitly; a method call binds the "
            "receiver before the dot; a plain call binds undefined in strict mode or the global "
            "object in sloppy mode. Arrow functions have no own binding at all - they read `this` "
            "from the enclosing lexical scope and ignore call/apply. Class bodies are always "
            "strict, so a detached class method loses its instance."
        ),
        "why": (
            "The receiver is implicit, so simply moving a function - into setTimeout, an event "
            "listener, a promise callback, a destructured variable - changes what `this` means. That "
            "is the classic bug interviewers love, and it explains React class components, bind, "
            "and why arrows are the default for callbacks. Understanding the call site is also the "
            "fastest way to read unfamiliar code."
        ),
        "where": [
            "Event handlers and setTimeout callbacks",
            "Promise and array callbacks",
            "React class components and their bind in the constructor",
            "Library callbacks that set this to an element or an options object",
            "Prototype methods reused across instances"
        ],
        "how": [
            "Find the call expression, not the definition: what is before the dot, or how is it invoked?",
            "Apply the precedence: new, explicit, method, plain, arrow lexical.",
            "In strict mode a plain call gives undefined; in sloppy mode it gives the global object.",
            "Use bind or an arrow wrapper when passing a method as a callback.",
            "Use call/apply for borrowing a method or forwarding an explicit receiver.",
            "Prefer arrows for callbacks and regular functions for methods.",
            "Avoid `const self = this` unless you cannot use an arrow; it can capture stale state."
        ],
        "tradeoffs": [
            "Dynamic `this` enables prototype methods and method reuse, but makes methods fragile when detached.",
            "Arrow functions fix callbacks but cannot be methods, constructors, or have their own arguments.",
            "bind returns a new function: it fixes the receiver but changes identity and cannot be rebound again.",
            "`const self = this` is simple but can capture stale state in async code; arrows capture lexically too but stay readable.",
            "Explicit receiver parameters are unambiguous but verbose and non-idiomatic in JS."
        ],
        "architecture": [
            "call expression form -> this resolution (new | call/apply/bind | receiver | undefined/global)",
            "arrow functions -> no own this -> lexical environment chain",
            "prototype chain resolves the method, not `this`",
            "strict mode changes only the plain-call default"
        ],
        "worked_example": (
            "The model prints: a method call gives this=ada; a strict plain call gives undefined; a "
            "sloppy call substitutes window; a detached function gives undefined; call sets ada; "
            "bind returns a new function fixed to ada; an arrow ignores the receiver passed to call "
            "and still sees ada; a detached tick callback raises TypeError when it indexes None; "
            "bind fixes it and the counter becomes 1."
        ),
        "skeleton": '''GLOBAL = {"name": "window"}


def describe(this, label):
    # TODO: print "undefined" when this is None, else this["name"]
    ...


def greet(this):
    return describe(this, "greet")


def call(fn, this, *args):
    # TODO: invoke fn with the explicit receiver
    ...


def bind(fn, this):
    # TODO: return a new function with this fixed
    ...


person = {"name": "ada"}
# TODO: method call, strict plain call, sloppy call, detached call, call, bind,
# TODO: an arrow that ignores its receiver, and a detached counter callback.
''',
        "implementation": '''# The binding rules of JS `this`, modelled explicitly as a receiver argument.

GLOBAL = {"name": "window"}


def describe(this, label):
    who = "undefined" if this is None else this["name"]
    return f"{label}: this={who}"


def greet(this):
    return describe(this, "greet")


def call(fn, this, *args):
    """Function.prototype.call: set the receiver explicitly."""
    return fn(this, *args)


def bind(fn, this):
    """Function.prototype.bind: a new function with `this` fixed."""
    def bound(*args):
        return fn(this, *args)
    return bound


person = {"name": "ada"}

print("method call:", greet(person))
print("plain call (strict):", greet(None))
print("plain call (sloppy):", call(lambda this: describe(this or GLOBAL, "greet"), None))

detached = greet
print("detached, no receiver:", detached(None))
print("call:", call(detached, person))

bound = bind(detached, person)
print("bind:", bound())
print("bind returns a new function:", bound is not detached)

# An arrow function captures `this` from where it is written and ignores call/apply.
arrow = lambda this: describe(person, "arrow")
print("arrow:", arrow(None))
print("arrow ignores call:", call(arrow, {"name": "other"}))

# The classic bug: a method passed as a callback loses its receiver.
def tick(this):
    this["count"] += 1
    return this["count"]


counter = {"count": 0, "tick": tick}
callback = counter["tick"]
try:
    callback(None)
except TypeError as error:
    print("detached callback:", type(error).__name__)

print("fixed with bind:", bind(callback, counter)())
print("counter:", counter["count"])''',
        "line_notes": [
            "describe takes the receiver explicitly because Python has no implicit this.",
            "Dict indexing stands in for JS property lookup.",
            "call(fn, this, ...) is Function.prototype.call; apply would take a list of arguments.",
            "bind returns a new closure and leaves the original function untouched - exactly what bind does.",
            "arrow ignores its this argument and reads person from the enclosing scope; that is lexical this.",
            "callback(None) raises TypeError at this['count'] += 1; JS would raise 'Cannot read properties of undefined (reading count)'.",
            "bind(callback, counter)() supplies the receiver, so the counter increments.",
        ],
        "expected_output": """method call: greet: this=ada
plain call (strict): greet: this=undefined
plain call (sloppy): greet: this=window
detached, no receiver: greet: this=undefined
call: greet: this=ada
bind: greet: this=ada
bind returns a new function: True
arrow: arrow: this=ada
arrow ignores call: arrow: this=ada
detached callback: TypeError
fixed with bind: 1
counter: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A handler works when called directly but breaks in setTimeout: 'Cannot read properties "
            "of undefined (reading count)'. Diagnose: log `this` at the top of the function, then "
            "inspect the call site - passing obj.method extracts the function without its receiver, "
            "and setTimeout invokes it as a plain call. Fix with an arrow wrapper () => obj.method(), "
            "obj.method.bind(obj), or a closure over obj. Do not 'fix' it by relying on sloppy mode: "
            "this becomes window and you silently mutate globals. In React class components the same "
            "bug appears when an onClick handler is passed unbound; in arrow functions written "
            "inside the method it cannot happen. A second variant: an arrow at the top level "
            "captures undefined or global, not the object you expected."
        ),
        "followups": [
            {
                "q": "What are the this binding rules, in precedence order?",
                "a": "new binds a fresh object; call/apply/bind set it explicitly; a method call binds the receiver; a plain call binds undefined in strict mode or the global object otherwise; arrow functions skip all of this and use the enclosing lexical this.",
            },
            {
                "q": "Why do arrow functions ignore call/apply/bind?",
                "a": "They have no own this binding - `this` resolves through the lexical scope where they were created. call/apply can still pass arguments, and bind can fix arguments, but none of them can change the this an arrow reads.",
            },
            {
                "q": "Why does a detached class method break?",
                "a": "Class bodies are strict, so a plain call gives undefined, and methods live on the prototype rather than being bound per instance. Extracting `instance.method` loses the instance; bind it, wrap it in an arrow, or define the handler as an arrow field.",
            },
            {
                "q": "What does const self = this solve, and what does it cost?",
                "a": "It captures the receiver for use inside callbacks, which predates arrows. The cost is staleness: self is a snapshot, and in long-lived async code it can outlive the state you meant. Arrows capture the same way but are local and cannot be accidentally rebound.",
            },
            {
                "q": "When is call/apply still useful?",
                "a": "Borrowing methods across types - Array.prototype.slice.call(arguments) - forwarding a variadic argument list, or invoking a function with an explicit receiver in a utility or decorator. In everyday code, bind and arrows cover most needs.",
            },
        ],
        "spoken_answer": (
            "In JavaScript `this` is decided at the call site, not at definition. The rules in "
            "precedence order are: new binds a fresh object, call/apply/bind set it explicitly, a "
            "method call binds the receiver, and a plain call binds undefined in strict mode or the "
            "global object otherwise. Arrow functions are the exception - they have no own this and "
            "capture it lexically, which is why they are the default for callbacks. The classic bug "
            "is passing a method as a callback: the receiver is lost, and in strict mode this is "
            "undefined. I fix that with bind or an arrow wrapper, and I never rely on the sloppy-"
            "mode global. In the lesson I modelled the rules explicitly with a receiver argument, so "
            "the detached callback raises TypeError until it is bound."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js wraps everything in an IIFE with 'use strict', and the countdown callback `tick` closes over node and remaining instead of using this. What would this be if tick used it, and why is the closure safer?",
                "a": "In strict mode a plain call from setTimeout gives undefined, so this would fail. The closure captures the node and the remaining count directly, so it does not depend on how the timer invokes it. That is the same reason arrows are preferred for callbacks.",
            },
            {
                "q": "The same file passes `tick` to window.setTimeout(tick, 1000). If tick were a method of an object, what would break?",
                "a": "The timer calls the function with no receiver, so this would be undefined and any this.remaining would throw. It works here only because tick uses closed-over variables. Passing obj.tick instead would need bind or an arrow.",
            },
            {
                "q": "app/api/static/app.js's listeners are arrows: `document.addEventListener('click', async (event) => {...})`. What is this inside the arrow, and how do you get the clicked element?",
                "a": "The arrow has no own this; it inherits from the enclosing module scope - undefined in a module. The element comes from event.target (or currentTarget for the listener's element), which is exactly why the code uses event.target.closest('[data-copy]') rather than this.",
            },
            {
                "q": "coach.js line 41 uses `answer.addEventListener('input', function () { dirty = true; })` - a classic function. When would this matter?",
                "a": "In a classic function listener, this is the element that received the event (answer). The code does not need it because it closes over `dirty` and `answer`, but if it wanted to read the field it could use this.value - unlike an arrow, where this would be the outer scope.",
            },
            {
                "q": "The beforeunload handler in coach.js reads `answer` from the closure. What would break if it were a method passed around later?",
                "a": "Detaching it would lose whatever receiver it was supposed to have, and it would no longer see the current answer unless bound. The closure keeps the live element reference, which is why it can check answer.value at unload time.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then delete the bind around the counter callback and explain "
            "the TypeError. Finally replace the arrow with a normal function that uses its this "
            "argument and observe how call changes the result."
        ),
        "common_errors": [
            "Assuming this refers to the object where the method was defined",
            "Passing obj.method as a callback without bind or a wrapper",
            "Using an arrow as a prototype method and expecting the instance",
            "Relying on sloppy mode and mutating the global object",
            "Losing this in nested functions inside a method",
            "Rebinding a bound function and expecting it to change",
            "Using this in a standalone function in strict mode"
        ],
        "modifications": [
            "Add a Counter class analogue where each instance owns its count and a bound tick.",
            "Show that bind twice keeps the first receiver.",
            "Replace the arrow with a function that ignores its this argument and observe call.",
            "Add a callback that uses `this` correctly when invoked as obj.callback()."
        ],
        "challenge": (
            "Implement a tiny event emitter where listeners are called with the emitter as this, "
            "and prove that an arrow listener ignores it while a classic function sees it. Then add "
            "an `once` listener and a removal path."
        ),
        "interview": [
            {"q": "What is this inside a regular function versus an arrow?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a callback lose this, and how do you fix it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Implement a polyfill for bind.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-context": {
        "depth": "full",
        "intro": (
            "In one sentence: context.Context carries cancellation, an optional deadline and "
            "request-scoped values across API boundaries and goroutines, and cancelling a parent "
            "cancels every child. This topic covers the four-method interface, the cancel "
            "contract, values done right and wrong, working code that rebuilds the tree in "
            "Python, a 'goroutine keeps running after disconnect' debugging case and the "
            "follow-ups."
        ),
        "what": (
            "Context is a small interface: Deadline reports when work must stop, Done returns a "
            "channel closed on cancellation, Err explains why (context.Canceled or "
            "context.DeadlineExceeded), and Value walks a chain for request-scoped data. Roots are "
            "context.Background and TODO; children come from WithCancel, WithTimeout, WithDeadline "
            "and WithValue. Cancelling a parent cancels every child; the cancel function releases "
            "the timer and references and must always be called, usually with defer."
        ),
        "why": (
            "Every blocking call - HTTP, SQL, RPC, a worker - needs a way to stop when the caller "
            "disappears. Passing a context threads that signal through all of them uniformly "
            "instead of every library inventing its own stop channel. Misuse causes leaks (a timer "
            "alive until its deadline), requests that keep running after the client left, and "
            "hidden dependencies smuggled through values. Interviews test propagation, the cancel "
            "contract and the value anti-pattern."
        ),
        "where": [
            "HTTP handlers using r.Context()",
            "Database queries with QueryContext",
            "Outbound HTTP with NewRequestWithContext",
            "gRPC and microservice calls",
            "Worker pools that must stop on shutdown",
            "CLI commands using signal.NotifyContext"
        ],
        "how": [
            "Take ctx as the first parameter and never store it in a struct.",
            "Create the root in main with context.Background().",
            "Derive per request with WithCancel, WithTimeout or WithDeadline, and defer cancel() immediately.",
            "Pass the same or a derived context into every blocking call.",
            "In loops and selects, check ctx.Done() and return ctx.Err().",
            "Distinguish cancellation from deadline exceeded via the error.",
            "Put only request-scoped data in values - request id, auth principal, trace - under an unexported key type.",
            "Never pass nil; use context.TODO() when the right context is not available yet.",
            "Remember the deadline is absolute wall-clock time and only propagates if every hop honours it.",
            "Remember cancel is idempotent: the first reason wins."
        ],
        "tradeoffs": [
            "Cooperative cancellation is cheap and composable, but code that ignores Done cannot be stopped.",
            "Values are untyped and invisible in signatures: convenient for cross-cutting data, terrible for optional parameters or required dependencies.",
            "Per-call timeout vs whole-request budget: nested timeouts can each be shorter yet the total exceed the parent's deadline.",
            "WithCancel costs an allocation and a propagation path; not calling cancel leaks until the parent is cancelled.",
            "Storing a context in a struct is convenient but couples the object to one request and hides the dependency.",
            "Deadlines across services assume roughly synced clocks and deadline propagation headers."
        ],
        "architecture": [
            "parent -> child tree; Done is a channel closed on cancel",
            "WithValue wraps the parent and affects only Value lookups",
            "WithDeadline starts a timer that cancels the child",
            "cancel removes the child from the parent and closes its channel",
            "values flow up the chain; cancellation flows down the tree"
        ],
        "worked_example": (
            "request carries request_id r-42 and two children read it through the parent chain. "
            "Cancelling request flips done on all three contexts and the child sees the reason. A "
            "later cancel on the cache child is a no-op: the first reason wins. A child created "
            "after the cancel starts already cancelled. The deadline worker stops at step 3 because "
            "the step reaches the deadline, and the fetch helper cancels its context in finally on "
            "the success path, which is defer cancel()."
        ),
        "skeleton": '''class Context:
    def __init__(self, parent=None, name="root", values=None):
        # TODO: link to the parent, inherit cancellation, init state
        ...
    def value(self, key):
        # TODO: walk the parent chain
        ...
    def cancel(self, reason):
        # TODO: idempotent; set the error once; propagate to children
        ...
    @property
    def done(self):
        ...


def with_timeout(parent, deadline):
    # TODO: a child context carrying the deadline value
    ...

# TODO: build a request tree, read a value, cancel the root, check children.
# TODO: run a worker loop that stops at the deadline.
# TODO: show defer cancel with try/finally.
''',
        "implementation": '''# Go's context tree in miniature: cancellation flows down, values flow up.


class Context:
    def __init__(self, parent=None, name="root", values=None):
        self.name = name
        self.parent = parent
        self.values = values or {}
        self.children = []
        self._done = False
        self._error = None
        if parent is not None:
            parent.children.append(self)
            if parent.done:  # a child of a cancelled parent starts cancelled
                self._done = True
                self._error = parent.error

    def value(self, key):
        ctx = self
        while ctx is not None:
            if key in ctx.values:
                return ctx.values[key]
            ctx = ctx.parent
        return None

    def cancel(self, reason):
        if self._done:
            return
        self._done = True
        self._error = reason
        for child in self.children:
            child.cancel(reason)

    @property
    def done(self):
        return self._done

    @property
    def error(self):
        return self._error


def with_timeout(parent, deadline):
    return Context(parent, name=f"timeout({deadline})", values={"deadline": deadline})


request = Context(name="request", values={"request_id": "r-42"})
db = Context(request, name="db query")
cache = Context(request, name="cache fetch")
print("value from the parent chain:", db.value("request_id"))
print("before cancel:", request.done, db.done, cache.done)

request.cancel("client disconnected")
print("after cancel:", request.done, db.done, cache.done)
print("reason seen by the child:", db.error)
cache.cancel("too late")
print("first reason wins:", cache.error)
late = with_timeout(request, deadline=9)
print("child created after cancel:", late.done, late.error)

# A deadline is a cancel that the worker checks.
job = with_timeout(Context(name="worker", values={"trace": "t-1"}), deadline=3)
for step in range(1, 5):
    if job.done:
        break
    if step >= job.value("deadline"):
        job.cancel("deadline exceeded")
        print(f"step {step}: cancelled")
        break
    print(f"step {step}: ok")
print("job done:", job.done, job.error)

# defer cancel(): always call the cancel function, even on the success path.
def fetch(url, parent):
    ctx = with_timeout(parent, deadline=5)
    try:
        return f"fetched {url} in {ctx.name}"
    finally:
        ctx.cancel("done")

print(fetch("/jobs", Context(name="http")))''',
        "line_notes": [
            "value() walks the parent chain - WithValue is a wrapper, not a copied map.",
            "cancel() is idempotent: the first reason wins and later calls do nothing.",
            "Children are cancelled recursively, mirroring the shared done channel.",
            "The constructor inherits an already-cancelled parent, as WithCancel does.",
            "The worker loop checks done before doing more work - cancellation is cooperative.",
            "finally: ctx.cancel(...) is defer cancel(): release even on success.",
        ],
        "expected_output": """value from the parent chain: r-42
before cancel: False False False
after cancel: True True True
reason seen by the child: client disconnected
first reason wins: client disconnected
child created after cancel: True client disconnected
step 1: ok
step 2: ok
step 3: cancelled
job done: True deadline exceeded
fetched /jobs in timeout(5)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A goroutine keeps running after the client disconnects. Check in order: does the "
            "worker select on ctx.Done() at every blocking point? Did the handler pass "
            "r.Context() or context.Background()? Is cancel deferred? Is a value lookup using the "
            "right key type? The subtle case is a blocking call that is not context-aware - "
            "time.Sleep, a bare channel receive, a driver without QueryContext - because context "
            "only signals; it cannot interrupt code that never looks. Fix by propagating ctx into "
            "every blocking API, selecting on Done, and adding a test that cancels and asserts the "
            "worker returns. Also watch for a context stored in a struct and reused across "
            "requests: it may already be cancelled or carry another request's values."
        ),
        "followups": [
            {
                "q": "Why is context the first parameter instead of a struct field?",
                "a": "Because it is request-scoped, not object state. As a parameter it is visible at every call site, can be swapped per request and cannot be accidentally shared across requests. Storing it couples the object to one request and hides the dependency - the Go wiki explicitly advises against it.",
            },
            {
                "q": "WithCancel vs WithTimeout vs WithDeadline?",
                "a": "WithCancel gives manual cancellation; WithTimeout is a relative duration; WithDeadline is an absolute time. All three return a child and a cancel function. Call cancel in every case - for the timeout versions it releases the timer early.",
            },
            {
                "q": "Do values stop working when the context is cancelled?",
                "a": "No. Values and cancellation are independent: Value still walks the chain after Done is closed. That is also why values are a poor place to signal state - readers cannot tell whether the context was cancelled without checking Done.",
            },
            {
                "q": "Why only request-scoped data in values?",
                "a": "Because values are untyped, unchecked and invisible in signatures. Required parameters belong in the signature, optional behaviour belongs in options or config. Values are for cross-cutting facts - request id, auth principal, trace - under an unexported key type to avoid collisions.",
            },
            {
                "q": "Does cancelling the parent stop a goroutine?",
                "a": "No. It closes the Done channel; the goroutine must observe it and return. Cancellation is cooperative, which is why every blocking operation in the goroutine must be context-aware or select on Done.",
            },
        ],
        "spoken_answer": (
            "Context is Go's standard way to carry cancellation, a deadline and request-scoped "
            "values across API boundaries. It has four methods: Deadline, Done, Err and Value. You "
            "derive children with WithCancel, WithTimeout, WithDeadline or WithValue, pass the "
            "context as the first parameter into every blocking call, and defer cancel "
            "immediately. Cancellation flows down the tree and is cooperative - cancelling closes "
            "the Done channel, and the code has to check it. Values flow up the chain and should "
            "only hold request-scoped data like a request id or auth principal, never required "
            "parameters. The trade-offs are per-call timeouts versus a whole-request budget, the "
            "convenience of values versus hidden dependencies, and forgetting cancel, which leaks "
            "the timer. In the lesson I rebuilt the tree: cancel propagated to both children, the "
            "first reason won, and a deadline loop stopped at step 3."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py get_session is a FastAPI dependency that yields a session and closes it in finally. How is that a context lifetime?",
                "a": "It is request-scoped: setup before yield, use during the request, and guaranteed cleanup in finally, with rollback on exception. That is the same acquire-use-release contract as a context passed through a request, just expressed as a Python generator instead of a Go interface.",
            },
            {
                "q": "app/api/main.py lifespan runs startup code before yield and shutdown after. Why is that scope not a value bag?",
                "a": "It defines a lifetime - resources opened at startup stay valid until shutdown - rather than carrying data. Putting mutable request state there would share it across all requests; context values, likewise, are for facts scoped to one request, not global configuration.",
            },
            {
                "q": "app/coach/coding.py runs submissions with subprocess.run(timeout=...). How is that different from cooperative context cancellation?",
                "a": "It is enforced from outside: when the timeout expires the child process is killed whether or not it cooperates. Context cancellation only closes a channel and waits for the code to notice. That is why process timeouts are a safety net for untrusted code, while context deadlines are a protocol between well-behaved functions.",
            },
            {
                "q": "app/config.py exposes ollama_timeout as a setting passed to httpx. What is the difference between a per-call timeout and a request budget?",
                "a": "A per-call timeout bounds one HTTP request; a budget bounds the whole operation. Five calls with 90s each can take 7.5 minutes even though no single call exceeds its limit. Go's context deadline is a budget because children inherit the parent's deadline; a bare httpx timeout is per call.",
            },
            {
                "q": "app/integrations/gmail.py passes timeout=20 to each httpx call. What would you change to bound a whole Gmail sync?",
                "a": "Derive one deadline for the sync and pass it down - in Go with context.WithTimeout, in Python by computing an absolute deadline and giving each call the remaining time. Per-call timeouts alone let a long sequence exceed any overall limit.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then cancel the cache child before the root and observe which "
            "reason the root reports. Finally remove the finally in fetch and explain what leaks "
            "on the success path."
        ),
        "common_errors": [
            "Storing a context in a struct",
            "Forgetting defer cancel()",
            "Passing context.Background() inside a request",
            "Checking ctx.Err() but never ctx.Done() in a loop",
            "Putting optional parameters or required dependencies in values",
            "Using a string key that collides with another package",
            "Treating cancellation as preemptive - it only signals",
            "Ignoring the deadline inherited from the parent"
        ],
        "modifications": [
            "Add a value with an unexported key type and show a colliding string key.",
            "Make the deadline loop finish successfully before the deadline.",
            "Add a child whose cancel is called in a finally and print the parent's state.",
            "Add a worker that ignores Done to show it cannot be stopped."
        ],
        "challenge": (
            "Implement select-like waiting: given several contexts and a list of pending jobs, "
            "run until the first one is cancelled and report which one and why. Then add a "
            "remaining-time calculation so a nested timeout never exceeds its parent's deadline."
        ),
        "interview": [
            {"q": "What problem does context solve, and what does it not do?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why must the cancel function always be called?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "When is context.Value appropriate?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-raii": {
        "depth": "full",
        "intro": (
            "In one sentence: RAII ties a resource's lifetime to an object's lifetime, so the "
            "destructor releases it deterministically - and smart pointers encode who owns it. "
            "This topic covers scope-bound cleanup, unique/shared/weak ownership, reference "
            "cycles, working code that rebuilds the model in Python, a leaked-connection debugging "
            "case and the follow-ups."
        ),
        "what": (
            "RAII means Resource Acquisition Is Initialisation: the constructor acquires and the "
            "destructor releases. C++ guarantees destructors at scope exit, including stack "
            "unwinding during exceptions, so files, locks and memory close deterministically. "
            "unique_ptr is exclusive and movable, shared_ptr shares ownership through a "
            "reference-counted control block, and weak_ptr observes without extending lifetime. "
            "The same idea appears as Python context managers, Rust Drop and Go defer."
        ),
        "why": (
            "Manual new/delete leaks on early returns and exceptions. RAII makes cleanup automatic "
            "and exception-safe, and ownership types document intent: unique_ptr says one owner at "
            "zero cost, shared_ptr says a genuinely shared lifetime with atomic-count overhead, "
            "weak_ptr says observe without keeping alive. Interviews test when shared_ptr is wrong, "
            "why cycles leak, and how Python's with relates to C++ destructors."
        ),
        "where": [
            "File handles and network sockets",
            "Mutexes via lock_guard",
            "Database connections and transactions",
            "GPU or native buffers",
            "Python context managers, Rust Drop, Go defer"
        ],
        "how": [
            "Wrap each resource in an object: acquire in the constructor, release in the destructor.",
            "Rely on scope: locals are destroyed at block exit in reverse construction order.",
            "Rely on unwinding: an exception destroys already-constructed locals, so cleanup runs.",
            "Use make_unique for exclusive ownership and move to transfer it; never copy it.",
            "Use make_shared for shared ownership; the control block holds a strong and a weak count.",
            "The resource is destroyed when the strong count hits zero; the block when the weak count does.",
            "Use weak_ptr for caches, observers and back-references; lock() to obtain a temporary shared_ptr.",
            "Follow the rule of zero or five: let members own resources; define all of destructor, copy and move together if you define one.",
            "In Python use with and contextlib.contextmanager; in Rust use Drop; in Go use defer."
        ],
        "tradeoffs": [
            "Deterministic RAII vs tracing GC: deterministic release is predictable but you must reason about ownership; GC is simpler but non-deterministic.",
            "unique_ptr vs shared_ptr: zero overhead and clear ownership vs a control block, atomic refcounts and blurred lifetime.",
            "shared_ptr cycles leak; weak_ptr breaks them at the cost of a lock check that can fail.",
            "Move vs copy: transfer is cheap but leaves a moved-from object that must not be used.",
            "Long-lived shared ownership extends a resource's life unpredictably.",
            "In Python, cleanup depends on the with block, not on __del__ timing."
        ],
        "architecture": [
            "stack frame owns locals; destruction is reverse order of construction",
            "control block: strong count -> resource, weak count -> block",
            "reference counting is not tracing GC: cycles need weak edges or a collector",
            "exception unwinding walks scopes and destroys locals"
        ],
        "worked_example": (
            "A unique owner is moved, the source becomes empty, and reset closes the connection. A "
            "with block closes at its end. A shared connection has count 2, drops to 1 when one "
            "handle is released, and a weak lock still succeeds while alive, then returns None after "
            "the last release. With a weak back edge, releasing the handles frees left then right; "
            "with a strong cycle both counts stay at 1 and nothing is freed until an edge is broken "
            "manually, which then frees q then p."
        ),
        "skeleton": '''class Connection:
    ...  # TODO: open prints, close is idempotent

class ControlBlock:
    ...  # TODO: strong count, resource, release_strong closes at zero

class Unique:
    ...  # TODO: move, reset, __enter__/__exit__

class Shared:
    ...  # TODO: clone increments, release decrements

class Weak:
    ...  # TODO: lock returns a Shared or None

# TODO: show unique move/reset, a with block, shared counts and a weak lock.
# TODO: build a strong cycle that leaks and a weak edge that breaks it.
''',
        "implementation": '''# Ownership in Python form: deterministic release instead of destructor timing.


class Connection:
    def __init__(self, name):
        self.name = name
        self.closed = False
        print(f"open {name}")

    def close(self):
        if not self.closed:
            self.closed = True
            print(f"close {self.name}")


class ControlBlock:
    def __init__(self, resource):
        self.resource = resource
        self.strong = 0
        self.weak = 0

    def add_strong(self):
        self.strong += 1

    def release_strong(self):
        self.strong -= 1
        if self.strong == 0 and self.resource is not None:
            resource, self.resource = self.resource, None
            resource.close()


class Unique:
    """unique_ptr: one owner, movable, never copied."""

    def __init__(self, resource):
        self.resource = resource

    def move(self):
        resource, self.resource = self.resource, None
        return Unique(resource)

    def reset(self):
        if self.resource is not None:
            resource, self.resource = self.resource, None
            resource.close()

    def __enter__(self):
        return self.resource

    def __exit__(self, *exc):
        self.reset()


class Shared:
    """shared_ptr: a strong count kept in a control block."""

    def __init__(self, resource=None, block=None):
        self.block = block or ControlBlock(resource)
        self.block.add_strong()

    def clone(self):
        return Shared(block=self.block)

    def release(self):
        block, self.block = self.block, None
        block.release_strong()

    @property
    def count(self):
        return self.block.strong

    def use(self):
        return self.block.resource.name


class Weak:
    """weak_ptr: observes a control block without owning the resource."""

    def __init__(self, shared):
        self.block = shared.block
        self.block.weak += 1

    def lock(self):
        if self.block.strong == 0:
            return None
        return Shared(block=self.block)


print("-- unique_ptr --")
owner = Unique(Connection("db"))
moved = owner.move()
print("source empty after move:", owner.resource is None)
moved.reset()

with Unique(Connection("tx")) as tx:
    print("using", tx.name)
print("closed at the end of the with block")

print("-- shared_ptr --")
a = Shared(Connection("cache"))
b = a.clone()
weak = Weak(a)
print("strong count:", a.count)
b.release()
print("after one release:", a.count)
locked = weak.lock()
print("weak lock while alive:", locked.use(), locked.count)
locked.release()
a.release()
print("weak lock after the last release:", weak.lock())


print("-- weak_ptr breaks a cycle --")


class Node:
    def __init__(self, name):
        self.name = name
        self.next = None
        self.back = None

    def close(self):
        print(f"free {self.name}")
        edge, self.next = self.next, None
        if edge is not None:
            edge.release()


left_node, right_node = Node("left"), Node("right")
left, right = Shared(left_node), Shared(right_node)
left_node.next = right.clone()   # strong edge
right_node.back = Weak(left)     # weak back edge
right.release()
left.release()

print("-- a strong cycle leaks --")
p_node, q_node = Node("p"), Node("q")
p, q = Shared(p_node), Shared(q_node)
p_node.next = q.clone()
q_node.next = p.clone()
p.release()
q.release()
print("counts while the cycle owns itself:", p_node.next.count, q_node.next.count)
edge = p_node.next
p_node.next = None
edge.release()''',
        "line_notes": [
            "Connection.close is idempotent, like a well-written destructor.",
            "release_strong closes the resource at zero - that method is the destructor.",
            "Unique.move nulls the source: move semantics, not a copy.",
            "__exit__ calls reset, so the with block is scope-bound cleanup.",
            "Shared.clone increments the strong count; plain Python assignment would alias the handle, not copy ownership.",
            "Weak.lock checks strong > 0 and temporarily increments, exactly like weak_ptr::lock.",
            "Node.close releases the edge it owns, which cascades into the next destructor.",
            "The strong cycle keeps both counts at 1 - a leak caused by shared ownership, not a bug in the counts.",
        ],
        "expected_output": """-- unique_ptr --
open db
source empty after move: True
close db
open tx
using tx
close tx
closed at the end of the with block
-- shared_ptr --
open cache
strong count: 2
after one release: 1
weak lock while alive: cache 2
close cache
weak lock after the last release: None
-- weak_ptr breaks a cycle --
free left
free right
-- a strong cycle leaks --
counts while the cycle owns itself: 1 1
free q
free p""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service leaks database connections after exceptions. In C++, a raw handle closed "
            "after the work is skipped by an early return or a throw; the fix is a scoped guard or "
            "unique_ptr. In Python, session_scope commits or rolls back and closes in finally; a "
            "missing finally leaks on the error path. Diagnose with a connection-count metric and a "
            "test that raises inside the block. For shared_ptr, a cycle keeps use_count above zero: "
            "inspect it with weak_ptr or a heap dump and break the edge. Do not use use_count for "
            "program logic - it is a diagnostic, and other threads can change it between reads."
        ),
        "followups": [
            {
                "q": "unique_ptr vs shared_ptr?",
                "a": "unique_ptr is exclusive ownership with no overhead beyond the pointer, movable but not copyable. shared_ptr adds a control block and atomic reference counting so several owners can share one lifetime. Default to unique_ptr; reach for shared only when the lifetime is genuinely shared, because it blurs who is responsible for release.",
            },
            {
                "q": "Why does a shared_ptr cycle leak?",
                "a": "Each object's strong count is kept above zero by the other object's shared_ptr, so neither destructor runs and neither count reaches zero. weak_ptr does not increment the strong count, so replacing one edge with weak lets the cycle unwind.",
            },
            {
                "q": "When is weak_ptr the right tool?",
                "a": "For non-owning observations whose lifetime should not extend the resource: caches, parent/child back-references, observers and cycle breaking. lock() gives a temporary shared_ptr that is safe to use; always check it, because the object may already be gone.",
            },
            {
                "q": "How does RAII interact with exceptions?",
                "a": "Stack unwinding destroys every fully constructed local, so destructors run and resources release - that is why lock_guard unlocks on throw. The consequence is that destructors must not throw: during unwinding a second exception terminates the program. Cleanup that can fail belongs in an explicit method.",
            },
            {
                "q": "How do Python context managers relate to RAII?",
                "a": "with calls __enter__ and guarantees __exit__ even on exception, which is the same acquire/release contract. @contextmanager turns a generator into one: setup before yield, cleanup in finally. The difference is that Python does not guarantee object destruction at scope exit - the with block, not __del__, is what provides determinism.",
            },
        ],
        "spoken_answer": (
            "RAII means a resource's lifetime is tied to an object's lifetime: the constructor "
            "acquires, the destructor releases, and C++ guarantees the destructor at scope exit, "
            "including during exception unwinding. That makes cleanup deterministic and "
            "exception-safe. Smart pointers encode ownership: unique_ptr is exclusive, movable and "
            "free; shared_ptr is reference-counted through a control block, with atomic increments "
            "and a real cost; weak_ptr observes without extending life and breaks cycles. The "
            "trade-offs are deterministic cleanup versus GC convenience, unique versus shared "
            "ownership clarity, and the risk of cycles or unexpectedly long lifetimes with shared. "
            "Python's with and Rust's Drop are the same idea in other languages. In the lesson I "
            "rebuilt it: a moved unique handle empties its source, a shared count dropped from two "
            "to one, a weak lock expired, and a strong cycle stayed at one-one until I broke an "
            "edge."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope is a context manager that commits, rolls back on exception and always closes. Which RAII pieces does it map to?",
                "a": "The session is the resource, acquired when the context starts; commit is the success path, rollback the exception path, and finally close is the destructor that always runs. It is exactly a scoped guard - the same shape as lock_guard plus a transaction, expressed with @contextmanager.",
            },
            {
                "q": "app/api/main.py lifespan runs startup before yield and shutdown after. How is that shared ownership of the app's lifetime?",
                "a": "The app holds the scope for its whole lifetime: resources acquired at startup live until shutdown, like a long-lived shared_ptr owned by the process. The difference is that there is exactly one owner, so a scope guard is the right model - not a reference-counted handle.",
            },
            {
                "q": "app/tracking/reports.py uses `with smtplib.SMTP(...) as smtp:` and then catches exceptions as best effort. What does the with guarantee when send_message raises?",
                "a": "The SMTP connection is closed on the way out even when send_message raises, which is the RAII guarantee; the except then treats the notification failure as non-fatal and returns False. Without the with, the socket would leak on every failed send.",
            },
            {
                "q": "app/integrations/gmail.py save_token writes a temp file, chmods it to 0600, then replaces the target. Why write-then-replace instead of writing the token path directly?",
                "a": "os.replace is atomic on the same filesystem: a reader sees either the old file or the complete new one, never a half-written token. The chmod before the replace also means the token is never briefly world-readable. It is RAII thinking applied to a file: prepare fully, then publish.",
            },
            {
                "q": "app/coach/coding.py calls subprocess.run with a timeout. What resource does that call manage for you, and what would leak with Popen?",
                "a": "subprocess.run waits for the child, kills it on timeout and reaps it, so no zombie or stray process remains. With Popen you must wait or kill and then wait yourself; forgetting that leaks a process handle and can leave an infinite loop running. It is the same acquire/release discipline with the OS process as the resource.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the weak back edge and watch the cycle leak. "
            "Finally make Shared.release raise when called twice and add a guard that makes the "
            "second release a clear error instead of an AttributeError."
        ),
        "common_errors": [
            "Using shared_ptr everywhere instead of unique_ptr",
            "Creating shared_ptr cycles and never using weak_ptr",
            "Two shared_ptr control blocks for one raw pointer (double free)",
            "Using a moved-from unique_ptr",
            "Letting a destructor throw",
            "Relying on __del__ timing in Python",
            "Forgetting to release a manual handle on the error path",
            "Holding a long-lived shared_ptr and extending a resource's life"
        ],
        "modifications": [
            "Add a Weak.expired property and use it before lock.",
            "Make Node's back edge strong and show the leak, then switch back.",
            "Add a move-only File wrapper with a with block and a use-after-move check.",
            "Add a cache that holds weak references and evicts when the object is gone."
        ],
        "challenge": (
            "Implement an object pool with RAII: checkout returns a handle that returns the "
            "connection to the pool on release, even on exception. Then add a weak registry so the "
            "pool can report how many handles are still alive without owning them."
        ),
        "interview": [
            {"q": "What is RAII and why does C++ rely on it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you use weak_ptr instead of shared_ptr?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you avoid a memory leak from a shared_ptr cycle?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
