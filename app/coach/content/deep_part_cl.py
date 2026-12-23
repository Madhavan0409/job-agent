"""Deep-topic blueprints, batch CL: Java, JavaScript, Go and systems topics.

Six full-depth entries. Each follows the hand-written format used across
``deep_part_*``: mechanism, trade-offs, a runnable pure-Python lesson with its
exact output, a debugging case, five answered follow-ups, a spoken answer and a
project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-executor": {
        "depth": "full",
        "intro": (
            "In one sentence: an ExecutorService is a work queue plus reusable workers, so every surprise - "
            "tasks that never run, memory that climbs under load, a process that will not exit - comes from the "
            "queue, the rejection policy or the shutdown state, not from the threads themselves. This lesson "
            "simulates a bounded pool and makes those three decisions visible."
        ),
        "what": (
            "ExecutorService separates task submission from execution: you hand it a Runnable or Callable, it "
            "returns a Future, and a pool of threads executes the work. ThreadPoolExecutor is the real engine: "
            "corePoolSize, maximumPoolSize, keepAliveTime, a BlockingQueue, a ThreadFactory and a "
            "RejectedExecutionHandler. The Executors factories are presets: newFixedThreadPool(n) sets core = max "
            "= n with an unbounded LinkedBlockingQueue; newCachedThreadPool() sets core 0 and max Integer.MAX_VALUE "
            "with a SynchronousQueue; newSingleThreadExecutor() is one worker with an unbounded queue."
        ),
        "why": (
            "A thread per task does not scale: each thread has a stack (committed lazily, but still costly), a "
            "scheduling cost on every context switch, and creation cost. A pool reuses workers and, more "
            "importantly, bounds concurrency so the next resource - CPU, database connections, sockets - is not "
            "overwhelmed. The queue is the buffer that absorbs bursts, but an unbounded buffer turns a burst into "
            "unbounded latency and memory instead of an honest rejection. Understanding the pool is really "
            "understanding back-pressure: who waits, who is rejected, and what the caller sees."
        ),
        "where": [
            "Server request handling (though virtual threads change the calculus on Java 21+)",
            "Fan-out I/O: calling several services or feeds in parallel and joining the results",
            "Background jobs and scheduled retries in the same process",
            "Batch processing with a bounded number of database connections",
            "This repository's daily pipeline, which mixes network I/O with one SQLite writer",
        ],
        "how": [
            "submit() wraps the task in a FutureTask and asks the pool to execute it.",
            "If fewer than corePoolSize workers are running, a new worker is started, even if others are idle.",
            "Otherwise the task goes into the work queue; if that queue is bounded and full, the pool tries to add workers up to maximumPoolSize.",
            "If the queue is full and the pool is at max, the rejection handler decides: throw, run in the caller, discard, or discard the oldest.",
            "Each worker loops: take a task, run it, record the result in its Future, then take the next task; a failed task stores the exception in the Future instead of killing the worker.",
            "Future.get() blocks and rethrows the task's exception wrapped in ExecutionException; cancel() interrupts.",
            "shutdown() stops accepting new tasks but drains the queue; shutdownNow() interrupts workers and returns the queued tasks; awaitTermination() waits.",
            "Pool sizing follows the workload: CPU-bound near the number of cores, I/O-bound from Little's Law (concurrency = throughput x latency), measured rather than guessed.",
        ],
        "tradeoffs": [
            "Fixed pool with an unbounded queue: stable threads, but the queue hides overload until memory or latency explodes. Bounded queue: overload becomes a rejection or caller-runs back-pressure.",
            "Cached pool: great for short bursts of blocking I/O, dangerous when tasks are slow - it can create thousands of threads.",
            "Single-thread executor: serialises work and keeps submission order, but one slow task starves everything behind it.",
            "AbortPolicy (default) surfaces overload as an exception; CallerRunsPolicy slows the producer instead; DiscardPolicy silently loses work - only acceptable for metrics or best-effort tasks.",
            "One shared pool couples unrelated workloads: a slow report can starve request handling. Dedicated pools cost threads but isolate failure.",
            "Task-per-connection pools bounded by the database's connection limit are safer than a huge pool that queues on the database instead.",
            "Virtual threads (Java 21) make blocking cheap, but pools still matter for bounded resources and for CPU-bound parallelism.",
            "ThreadLocal state lives as long as the worker thread: in a pool it leaks across tasks unless removed in a finally block.",
        ],
        "architecture": [
            "caller -> ExecutorService.submit(task) -> Future",
            "pool state: core workers + work queue + max workers + rejection handler",
            "worker loop: take task -> run -> store result in Future -> repeat",
            "lifecycle: RUNNING -> SHUTDOWN (drain) or STOP (interrupt) -> TERMINATED",
        ],
        "worked_example": (
            "With core=1, max=2 and a queue of capacity 2: A starts a core worker, B and C fill the queue, and D "
            "gets a second worker because the queue is full. E is rejected because both workers are busy. When A "
            "finishes it takes B, so E can queue; the same happens after D finishes and takes C. After shutdown, "
            "E and F still run but H is rejected. With an unbounded queue, B and C merely queue and the pool never "
            "grows past one worker, no matter how large the maximum is."
        ),
        "skeleton": """class Rejected(Exception):
    pass


class BoundedPool:
    def __init__(self, core, maximum, capacity, policy="abort"):
        # TODO: keep running tasks, the queue, completed and rejected tasks
        ...

    def submit(self, task):
        # TODO: core worker, then queue, then max worker, then the policy
        ...

    def finish(self, task):
        # TODO: a worker finishes and picks the next queued task
        ...

    def shutdown(self):
        # TODO: reject new work but let the queue drain
        ...


# TODO: run A-D, finish A and D, submit E and F, then shutdown and drain
""",
        "implementation": """class Rejected(Exception):
    pass


class BoundedPool:
    # A deterministic stand-in for ThreadPoolExecutor(core, max, queue).

    def __init__(self, core, maximum, capacity, policy="abort"):
        self.core, self.maximum, self.capacity, self.policy = core, maximum, capacity, policy
        self.running, self.queue, self.done, self.rejected = [], [], [], []
        self.closed = False

    def submit(self, task):
        if self.closed:
            self.rejected.append(task)
            raise Rejected(task + ": pool is shut down")
        if len(self.running) < self.core:
            self.running.append(task)
            return task + ": new core worker"
        if len(self.queue) < self.capacity:
            self.queue.append(task)
            return task + f": queued ({len(self.queue)}/{self.capacity})"
        if len(self.running) < self.maximum:
            self.running.append(task)
            return task + ": new max worker"
        if self.policy == "caller-runs":
            self.done.append(task)
            return task + ": caller runs (back-pressure)"
        self.rejected.append(task)
        if self.policy == "abort":
            raise Rejected(task + ": RejectedExecutionException")
        return task + ": discarded silently"

    def finish(self, task):
        self.running.remove(task)
        self.done.append(task)
        if self.queue:
            nxt = self.queue.pop(0)
            self.running.append(nxt)
            return task + " done -> worker takes " + nxt
        return task + " done -> worker idle"

    def shutdown(self):
        self.closed = True
        return "shutdown: queued tasks " + str(self.queue) + " still run"


print("-- bounded queue, core=1 max=2 capacity=2 --")
pool = BoundedPool(core=1, maximum=2, capacity=2)
for task in "ABCD":
    try:
        print(pool.submit(task))
    except Rejected as exc:
        print("E rejected:", exc)
print(pool.finish("A"))
print(pool.submit("E"))
print(pool.finish("D"))
print(pool.submit("F"))
try:
    pool.submit("G")
except Rejected as exc:
    print("G rejected:", exc)
print(pool.shutdown())
try:
    pool.submit("H")
except Rejected as exc:
    print("H rejected:", exc)
print(pool.finish("B"))
print(pool.finish("C"))
print(pool.finish("E"))
print(pool.finish("F"))
print("done order:", pool.done)

print("-- unbounded queue: max is never reached --")
unbounded = BoundedPool(core=1, maximum=8, capacity=10 ** 9)
for task in "ABC":
    print(unbounded.submit(task))
print("running:", unbounded.running, "queued:", len(unbounded.queue))

print("-- caller-runs gives back-pressure --")
caller = BoundedPool(core=1, maximum=1, capacity=1, policy="caller-runs")
print(caller.submit("A"))
print(caller.submit("B"))
print(caller.submit("C"))
print("completed:", caller.done)""",
        "line_notes": [
            "submit() checks in the same order as ThreadPoolExecutor: core, queue, maximum, rejection.",
            "The core check uses the number of running workers, not the number of idle ones - that is why a pool can start a new thread while another is idle.",
            "The queue is checked against its capacity: an unbounded queue has effectively infinite capacity, so the max-workers branch is unreachable.",
            "CallerRunsPolicy moves work back to the producer: the caller is busy, so it cannot submit faster - that is back-pressure.",
            "finish() keeps the worker alive and hands it the next queued task, which is why thread identity is reused across tasks.",
            "shutdown() sets a flag instead of killing workers: queued tasks still run, but new submits are rejected.",
            "The done order shows completion, not submission order: A and D finished first because B and C were waiting in the queue.",
            "The unbounded section prints one running worker despite maximum=8: the queue absorbed B and C first.",
        ],
        "expected_output": """-- bounded queue, core=1 max=2 capacity=2 --
A: new core worker
B: queued (1/2)
C: queued (2/2)
D: new max worker
A done -> worker takes B
E: queued (2/2)
D done -> worker takes C
F: queued (2/2)
G rejected: G: RejectedExecutionException
shutdown: queued tasks ['E', 'F'] still run
H rejected: H: pool is shut down
B done -> worker takes E
C done -> worker takes F
E done -> worker idle
F done -> worker idle
done order: ['A', 'D', 'B', 'C', 'E', 'F']
-- unbounded queue: max is never reached --
A: new core worker
B: queued (1/1000000000)
C: queued (2/1000000000)
running: ['A'] queued: 2
-- caller-runs gives back-pressure --
A: new core worker
B: queued (1/1)
C: caller runs (back-pressure)
completed: ['C']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the dashboard gets slower all day, memory climbs, and the process will not exit after the "
            "server stops. The code uses Executors.newFixedThreadPool(8) and submits one task per request. "
            "Diagnosis, in order: take a thread dump (jcmd <pid> Thread.print or jstack) and look at the worker "
            "states; print the executor's queue size, active count and completed count; check for tasks that block "
            "on other tasks submitted to the same pool (that deadlocks even a large pool); check for ThreadLocal "
            "caches and unclosed resources. What you will usually find: an unbounded queue absorbing overload, so "
            "latency grows without bound while the pool looks 'busy but fine', and non-daemon workers keeping the "
            "JVM alive because nobody called shutdown(). Fixes: a bounded queue plus CallerRunsPolicy or a clear "
            "503 on rejection, separate pools per workload, timeouts on every blocking call, metrics on queue "
            "depth and latency, and an explicit shutdown hook with awaitTermination. Do not 'fix' it by raising the "
            "thread count first - that just moves the overload to the database or the CPU."
        ),
        "followups": [
            {
                "q": "Why does maximumPoolSize not help with newFixedThreadPool?",
                "a": "newFixedThreadPool sets core and max to the same n and uses an unbounded LinkedBlockingQueue. ThreadPoolExecutor only grows past the core size when the queue rejects a task, and an unbounded queue never does. So the max is never exercised and overload shows up as queue growth, latency and memory. Use an explicit ThreadPoolExecutor with a bounded queue if you want the max to mean something.",
            },
            {
                "q": "What does CallerRunsPolicy do and when is it right?",
                "a": "It runs the rejected task in the thread that submitted it. That thread is then busy, so it cannot submit more work - natural back-pressure that slows the producer instead of dropping work. It is right when tasks must not be lost and the producer can afford to block (a batch loader). It is wrong for an HTTP request thread under load, because you have just made the request slower and the queue is still full.",
            },
            {
                "q": "shutdown() versus shutdownNow()?",
                "a": "shutdown() stops accepting new tasks and lets already submitted tasks, including queued ones, finish. shutdownNow() tries to interrupt running tasks, returns the queued tasks and leaves cancellation to the tasks' interrupt handling. Neither kills a task that ignores interrupts. Always follow with awaitTermination(), and close the pool in a finally block or a shutdown hook.",
            },
            {
                "q": "How do you size a pool for I/O-bound work?",
                "a": "Start from Little's Law: concurrency = throughput x latency. If you need 200 requests per second and each request waits 100 ms on I/O, you need about 20 in flight; add headroom for variance. Then cap by the next scarce resource (database connections, sockets). Measure queue wait time, not just CPU. Virtual threads can replace the pool for blocking I/O, but the resource caps still apply.",
            },
            {
                "q": "What is a ThreadLocal leak in a pool and how do you prevent it?",
                "a": "Pool threads are reused, so a ThreadLocal set by one task stays attached to the thread and is visible to the next task (and keeps its value alive). In a web app this can leak a user identity or a large buffer across requests. Always remove() in a finally block, or avoid ThreadLocal in pooled code. The same reasoning applies to MDC logging context.",
            },
        ],
        "spoken_answer": (
            "An ExecutorService is a queue with a set of reusable workers, and I reason about it as three "
            "decisions: how many workers, how big the queue is, and what happens when both are full. Submit "
            "first fills the core workers, then the queue, then grows to max, then invokes the rejection handler - "
            "which is why a fixed pool with an unbounded queue never grows past core and hides overload as "
            "latency. For a server I want a bounded queue, a policy that either rejects visibly or slows the "
            "producer, and metrics on queue depth and wait time. I size CPU-bound pools near the core count and "
            "I/O-bound pools from Little's Law, capped by the database or socket limit. And I always own the "
            "lifecycle: shutdown, awaitTermination, no ThreadLocal leftovers."
        ),
        "project_drill": [
            {
                "q": "app/server.py runs uvicorn in a background thread. What is that thread's role, and what would an ExecutorService add?",
                "a": "ServerThread runs the whole server in one daemon thread named job-agent-server, and stop() sets server.should_exit then joins with a timeout. That is a lifecycle thread, not a pool: there is exactly one long-lived task. An executor would only help if the app submitted many independent short tasks - for example parallel feed fetches - and then I would want a bounded pool sized by the network and SQLite writer, not an unbounded one.",
            },
            {
                "q": "app/api/routes.py keeps _run_state and _run_lock. Why is a lock needed at all if only one run should happen at a time?",
                "a": "The lock makes the check-and-set of the running flag one critical section. Without it, two requests can both read 'not running' and both start the pipeline. The subtlety is that the check itself must happen inside the same critical section as the update; if is_running() is read before the lock is taken, the race is narrowed but not removed. That is the same distinction as an atomic counter: the atomic operation is safe, the check-then-act around it is not.",
            },
            {
                "q": "The daily pipeline in app/pipeline.py does network discovery and SQLite writes. How would you split executors, and why not one big pool?",
                "a": "I would keep one serialised writer for SQLite - it is effectively single-writer, so parallel writes just produce 'database is locked' and retries - and use a bounded I/O pool for discovery and fetching, capped by the source rate limits. One shared pool would let a slow network task hold a worker needed by a write, and it would blur the metrics: I could not tell whether latency came from the network or the database. Separate pools also let each be sized and shut down independently.",
            },
            {
                "q": "app/config.py exposes host and port for the dashboard. What does that imply for thread pools in this app?",
                "a": "It is a single-process desktop-style server bound to 127.0.0.1 by default, so the pool is mostly competing with itself, not with thousands of users. That argues for small, bounded pools and for keeping long browser-automation work off the request path. If the host is changed to expose the UI, the concurrency assumptions change completely - many clients, one SQLite file - and the pools become a load-shedding decision, not a performance tweak.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set capacity=3 and predict every line before re-running. "
            "Finally change the policy to caller-runs and explain which submit call changes its return value and "
            "why the producer is slower."
        ),
        "common_errors": [
            "Assuming newFixedThreadPool(n) can ever use more than n threads.",
            "Using an unbounded queue and calling the resulting memory growth 'a thread problem'.",
            "Forgetting shutdown(), so non-daemon workers keep the JVM alive.",
            "Submitting a task that waits on another task in the same pool - a self-deadlock.",
            "Caching ThreadLocal values in pooled threads without removing them.",
            "Sizing by guess instead of measuring queue wait and the downstream resource limit.",
        ],
        "modifications": [
            "Set capacity=3 and confirm D is queued instead of starting a second worker.",
            "Change the policy to caller-runs and observe done=['C'] while the queue stays full.",
            "Make core=2 and watch both A and B start immediately, then see the queue order change.",
            "Add a keepAlive rule: when the queue is empty and a non-core worker finishes, remove it - and print the worker count.",
        ],
        "challenge": (
            "Extend the simulation with per-task timeouts and metrics: a task that runs longer than its deadline "
            "is cancelled (removed from running, recorded as timed out) and its worker moves on; track queue wait "
            "time and completion time for each task. Then prove that a greedy unbounded queue never times out a "
            "task that is merely waiting, which is exactly the production failure you are modelling."
        ),
        "interview": [
            {"q": "Walk me through what happens when you submit a task to a ThreadPoolExecutor.", "company": "Oracle", "evidence": "COMMON PATTERN"},
            {"q": "How would you handle a burst of requests with a bounded pool?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can a thread pool deadlock, and how do you detect it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-records": {
        "depth": "full",
        "intro": (
            "In one sentence: a record is a final, shallowly immutable data carrier whose equals, hashCode, "
            "toString, constructor and accessors are generated from its components - which makes it perfect for "
            "DTOs and value objects and wrong for mutable entities. This lesson shows value equality, the "
            "shallow-immutability trap, compact-constructor validation and a HashMap key that disappears."
        ),
        "what": (
            "A record declaration names components: record Point(int x, int y) {}. The compiler produces a final "
            "class extending java.lang.Record with private final fields, a canonical constructor, accessors named "
            "x() and y() (no get prefix), and equals/hashCode/toString over all components. Records can implement "
            "interfaces, declare static fields and methods, add instance methods, and use a compact constructor for "
            "validation or normalisation. They cannot extend another class, be extended, or add extra instance "
            "fields. The immutability is shallow: final references, not immutable objects."
        ),
        "why": (
            "Boilerplate DTOs and value objects invite bugs: a hand-written equals that forgets a field, a "
            "hashCode that disagrees with equals, a toString that leaks nothing useful. A record makes the data "
            "shape the declaration, gives correct value semantics by default, and signals intent - this is a value, "
            "not an entity with identity. It also enables record patterns and exhaustive switch over sealed "
            "hierarchies, where the shape is checked by the compiler."
        ),
        "where": [
            "API request and response DTOs",
            "Value objects: money, coordinates, ranges, ids",
            "Composite map keys and set elements",
            "Multiple return values from a method",
            "Members of a sealed interface for a sum type (Ok/Err, shape variants)",
            "Immutable configuration snapshots",
        ],
        "how": [
            "Declare the components; the compiler generates the class, fields and members.",
            "The canonical constructor assigns each component; a compact constructor runs your code before that implicit assignment.",
            "equals compares every component (== for primitives, equals for references); hashCode combines them; toString prints name[component=value, ...].",
            "Accessors return the field directly - if the field is a mutable object, the caller gets the same object.",
            "Implement an interface to participate in polymorphism; use sealed interfaces plus records for closed sum types.",
            "Record patterns deconstruct in instanceof and switch, matching components positionally.",
            "For deep immutability, copy defensively in the constructor and override the accessor to return a copy or an unmodifiable view.",
        ],
        "tradeoffs": [
            "Records remove boilerplate but cannot be tailored: no extra instance fields, no inheritance, and generated equals/hashCode can only be overridden, not selectively generated.",
            "Records are excellent DTOs and terrible JPA entities: an entity has identity, mutable state and needs a no-arg constructor for the persistence provider.",
            "Shallow immutability is cheap and predictable; deep immutability costs copies and surprises callers who expected the original list.",
            "Array components break value equality (arrays use reference equals) and mutability - prefer List or override equals/hashCode.",
            "Components become part of the API: renaming one breaks accessors, constructor calls and pattern matches.",
            "Lombok @Value gives similar ergonomics without a language feature but adds a processor dependency and does not participate in record patterns.",
            "A record as a map key is safe only if every component is immutable; a mutable component silently corrupts the map.",
        ],
        "architecture": [
            "boundary: request/response DTO records -> validation in the compact constructor",
            "domain: value records (Money, Range) -> used as keys and in collections",
            "sum types: sealed interface Verdict permits record Eligible(...), record Rejected(reason) -> exhaustive switch",
            "persistence edge: records stop at the ORM boundary; entities stay mutable classes",
        ],
        "worked_example": (
            "Point(1, 2) equals Point(1, 2) and hashes the same, but assigning p.x fails because fields are "
            "final. Tags(['python']) is frozen, yet tags.values.append('java') succeeds - the field is final, "
            "the list is not - so a defensive copy is needed. Range validates in a compact constructor and "
            "rejects Range(7, 3). Finally, a key whose list component changes moves from bucket 1 to bucket 3, so "
            "the map entry is stranded: the value is still in the map but the key can no longer find it."
        ),
        "skeleton": """from dataclasses import dataclass, field


# record Point(int x, int y)
@dataclass(frozen=True)
class Point:
    x: int
    y: int


# TODO: show equality, hashing and the failed assignment

# record Tags(List<String> values)
@dataclass(frozen=True)
class Tags:
    values: list = field(default_factory=list)


# TODO: mutate the list through the frozen record

# record Range(int start, int end) with a compact constructor
@dataclass(frozen=True)
class Range:
    start: int
    end: int

    # TODO: validate end >= start


# TODO: use Point as a dict key; then corrupt a key with a list component
""",
        "implementation": """from dataclasses import dataclass, field


# record Point(int x, int y): final fields, equals, hashCode, toString.
@dataclass(frozen=True)
class Point:
    x: int
    y: int


p, q = Point(1, 2), Point(1, 2)
print("toString:", p)
print("equals:", p == q, "| hash:", hash(p) == hash(q))
try:
    p.x = 10
except Exception as exc:
    print("immutable field:", type(exc).__name__)

# A record is only shallowly immutable: the reference is final, the list is not.
@dataclass(frozen=True)
class Tags:
    values: list = field(default_factory=list)


tags = Tags(["python"])
tags.values.append("java")
print("shallow record:", tags)

# The fix is a defensive copy in the compact constructor.
@dataclass(frozen=True)
class SafeTags:
    values: tuple = ()

    def __post_init__(self):
        object.__setattr__(self, "values", tuple(self.values))


source = ["python"]
safe = SafeTags(source)
source.append("java")
print("defensive copy:", safe.values, "| source:", source)

# A compact constructor validates before the object exists.
@dataclass(frozen=True)
class Range:
    start: int
    end: int

    def __post_init__(self):
        if self.end < self.start:
            raise ValueError(f"end {self.end} < start {self.start}")

    def length(self):
        return self.end - self.start


r = Range(3, 7)
print("range:", r, "| length:", r.length())
try:
    Range(7, 3)
except ValueError as exc:
    print("compact constructor:", exc)

# Records are good map keys when their components are immutable.
grid = {Point(0, 0): "origin", Point(1, 0): "east"}
print("record key:", grid[Point(0, 0)])

# hashCode is computed from the components, so a mutable component corrupts a key.
# A deterministic stand-in for HashMap: hashCode chooses the bucket.
def hash_code(values, buckets=8):
    return sum(sum(map(ord, value)) for value in values) % buckets


@dataclass(frozen=True)
class Key:
    values: list


key = Key(["a"])
table = {hash_code(key.values): ["first"]}
print("bucket before mutation:", hash_code(key.values))
key.values.append("b")  # frozen protects the field, not the object it points at
print("bucket after mutation:", hash_code(key.values))
print("stranded entry:", table[hash_code(["a"])])
print("lookup after mutation:", table.get(hash_code(key.values)))""",
        "line_notes": [
            "frozen=True is the closest analogue to a record's final fields: assignment to the attribute fails.",
            "The generated __eq__ and __hash__ mirror record equals/hashCode, which is why the two Points compare equal.",
            "The exception name differs from Java (FrozenInstanceError, not a checked compile error), but the rule is the same.",
            "Tags shows shallow immutability: only the reference is frozen, so the list contents can change.",
            "SafeTags copies in __post_init__ via object.__setattr__, the analogue of a compact constructor that normalises a component.",
            "Range validates before construction completes, exactly as a compact constructor does before the implicit field assignment.",
            "hash_code models the part of HashMap that matters: hashCode picks a bucket, and lookup starts from the current hashCode.",
            "After the mutation the entry is still in the map but unreachable from the key - the classic mutable-key bug.",
        ],
        "expected_output": """toString: Point(x=1, y=2)
equals: True | hash: True
immutable field: FrozenInstanceError
shallow record: Tags(values=['python', 'java'])
defensive copy: ('python',) | source: ['python', 'java']
range: Range(start=3, end=7) | length: 4
compact constructor: end 3 < start 7
record key: origin
bucket before mutation: 1
bucket after mutation: 3
stranded entry: ['first']
lookup after mutation: None""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a value is put into a HashMap (or HashSet) and later get(key) returns null even though the "
            "key object is 'the same'. If the key is a record, the usual cause is a mutable component: equals "
            "and hashCode are derived from the components, so mutating a List inside the record changes the hash "
            "and the entry is stranded in its old bucket. The same class of bug appears with array components: "
            "record Pair(int[] xs) compares arrays with reference equality, so two records holding equal contents "
            "are not equal and never hash the same. Diagnose by printing hashCode before and after the mutation, "
            "then inspecting each component's mutability. Fixes: copy defensively (List.copyOf, arrays to List), "
            "prefer immutable components, and never use a record with mutable state as a key. A second trap: using "
            "a record as a JPA entity - Hibernate needs a mutable class with a no-arg constructor and proxies, "
            "which a final record cannot provide."
        ),
        "followups": [
            {
                "q": "Are records deeply immutable?",
                "a": "No. The fields are final, so the references cannot change, but the objects they point to can. A record holding a List is only shallowly immutable: the list can be mutated by anyone who has it. For deep immutability, copy mutable components in the constructor (List.copyOf) and return defensive copies or unmodifiable views from accessors. Records make the shallow part automatic; the deep part is still your design decision.",
            },
            {
                "q": "Can a record extend a class or be extended?",
                "a": "Neither. Every record already extends java.lang.Record, and Java has no multiple class inheritance, so a record cannot extend another class. Records are final, so nothing can extend them. They can implement interfaces. That is why records fit sealed hierarchies as leaf types, and why they cannot be JPA entities that rely on a proxy subclass.",
            },
            {
                "q": "Record versus a Lombok @Value class?",
                "a": "Both give immutable data with generated equals/hashCode/toString. A record is a language feature: it participates in record patterns, is understood by the compiler and reflection as a record, and adds no processor dependency. Lombok can generate builders and customise more, but it depends on annotation processing and is invisible to pattern matching. For a plain value object I choose a record; for something needing a builder or extra fields, a class.",
            },
            {
                "q": "Why are records useful with sealed interfaces?",
                "a": "A sealed interface plus records gives an algebraic data type: the permitted variants are closed, each variant carries exactly its data, and switch can be exhaustive without a default. That is the idiomatic Java 21 way to model a Result, a shape, or an eligibility verdict. Records supply the data semantics and the compiler supplies exhaustiveness checking.",
            },
            {
                "q": "What is wrong with an array component in a record?",
                "a": "Two things. equals and hashCode use the array's reference identity, not its contents, so two records with equal elements are unequal. And the array is mutable, so the record's hash can change after it is used as a key. If you must store an array, override equals and hashCode with Arrays.equals/hashCode, copy defensively, and do not use it as a key unless you have proven it is never mutated.",
            },
        ],
        "spoken_answer": (
            "A record is a compact declaration of an immutable data carrier: the compiler generates the "
            "constructor, accessors, equals, hashCode and toString from the components, and the class is final. "
            "I use it for DTOs, value objects and map keys, and with sealed interfaces for sum types. The caveat "
            "I always mention is shallow immutability: final references, not immutable contents - a record "
            "holding a List can still have that list mutated, so I copy defensively if I need deep immutability. "
            "I also avoid records for JPA entities, because persistence needs mutability and a no-arg constructor. "
            "Used with that boundary in mind, a record is the least code for the most correct value semantics."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py declares JudgeConfig as a frozen dataclass. Is that record-like, and why is freezing right there?",
                "a": "Yes: it is a small value object with five scalar components, built once from environment variables by judge_config(). Freezing makes accidental mutation of a shared config a loud error instead of a silent behaviour change. A Java record would fit exactly: no identity, no extra state, just values. The one thing to watch is that freezing is shallow - if a component were a dict, its contents would still be mutable - which is why keeping the components scalar matters.",
            },
            {
                "q": "app/pipeline.py's RunOptions is a dataclass with a list field default. Why is that not a record?",
                "a": "RunOptions is a mutable request bag: callers set fields and the pipeline reads them, and job_ids is a list that may be appended to. A record would make the field reference final but not the list, so it would give a false sense of immutability - the shallow-immutability trap. If I wanted a record-like version I would make it frozen and copy job_ids in the constructor, then pass it read-only through the pipeline. As it stands, mutability is intentional, so a plain dataclass is honest.",
            },
            {
                "q": "app/domain/eligibility.py's EligibilityResult is a dataclass with add() and finalise(). Why must it not be a record?",
                "a": "Because it is an accumulator: each check appends to reasons and checks, and finalise() computes the verdict from what was collected. Records are values, not mutable builders. The interesting design point is that the verdict is a string constant rather than a closed type - a sealed interface with record variants would make the four verdicts exhaustive in a switch, which is exactly where records shine. The accumulation itself belongs in a builder, not a record.",
            },
            {
                "q": "app/config.py's Settings is a dataclass holding nested dicts. What would a record buy, and what would it not?",
                "a": "It would buy generated equality, hashing and a clear value-object intent for the scalar fields. It would not buy immutability of the nested profile, preferences and sources dicts - those are mutable and shared. Since Settings is loaded once and then read, a frozen dataclass with defensive copies of the dicts would be the record-like choice; the current mutable dataclass is simpler but lets any code mutate global configuration. That is a design trade-off, not a bug.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a third component to Point and predict which printed "
            "lines change. Finally replace Tags with a record that copies its list in the constructor and show "
            "that the external mutation no longer appears."
        ),
        "common_errors": [
            "Expecting deep immutability because the fields are final.",
            "Using an array component and expecting content equality.",
            "Using a record with a mutable component as a HashMap key.",
            "Trying to make a record a JPA entity.",
            "Declaring an extra instance field inside a record.",
            "Calling getX() out of habit - record accessors are x().",
        ],
        "modifications": [
            "Add a compact constructor to Point that rejects negative coordinates.",
            "Replace the Tags list with a tuple and show that the external mutation no longer leaks in.",
            "Model a sealed Verdict interface with record Eligible(score) and record Rejected(reason) and switch exhaustively.",
            "Add an array component and prove that two records with equal contents compare unequal.",
        ],
        "challenge": (
            "Design a small Result<T, E> as a sealed interface with record Ok<T>(T value) and record Err<E>(E error): "
            "implement map, flatMap and orElse, then write an exhaustive switch without a default. Finally add a "
            "List<T> component to Ok and decide where the defensive copy belongs - constructor, accessor, or both."
        ),
        "interview": [
            {"q": "What does a record generate, and what can you customise?", "company": "Oracle", "evidence": "COMMON PATTERN"},
            {"q": "When would you not use a record?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Are records immutable? Explain shallow versus deep.", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-modules": {
        "depth": "full",
        "intro": (
            "In one sentence: an ES module is evaluated once, its exports are live read-only bindings, and the import graph is fixed before any code runs - which explains caching, circular-import errors and why tree shaking is possible at all. This lesson loads real modules in miniature and contrasts them with CommonJS."
        ),
        "what": (
            "ES modules (ESM) are the standard JavaScript module system: static import and export declarations, "
            "one module instance per resolved specifier, strict mode by default, top-level await, and dynamic "
            "import() for code splitting. CommonJS (CJS) is the older Node model: require() is a synchronous "
            "function call, exports is a plain object, and the module is cached after the first execution. "
            "Bundlers (Vite, webpack, esbuild) consume both and emit chunks."
        ),
        "why": (
            "Modules give encapsulation (nothing leaks unless exported), a static dependency graph (bundlers can "
            "analyse it, drop unused exports and preload chunks), a single shared instance (state in a module is a "
            "singleton per specifier), and well-defined cycle semantics. Without them, scripts share a global "
            "namespace and load order becomes the dependency system. The subtleties - live bindings, default "
            "exports, CJS interop - are exactly where production bugs live."
        ),
        "where": [
            "Browser code loaded with <script type=\"module\">",
            "Node packages with \"type\": \"module\" or .mjs files",
            "Bundled front-end apps (React, Vue) where every component is a module",
            "Dynamic import() for route-level code splitting",
            "Shared libraries that must support both ESM and CJS consumers",
            "Service workers and their separate global scope",
        ],
        "how": [
            "Parsing builds a module graph from static import declarations; specifiers are resolved to URLs or paths.",
            "Instantiation creates a module environment for each module and links imports to the exporter's bindings - imports point at the binding, not at a copied value.",
            "Evaluation runs dependencies first, depth-first: a module's body runs only after its dependencies have been evaluated.",
            "Modules are cached by resolved specifier, so a second import returns the same instance and the body does not run twice.",
            "A cycle is allowed: the in-progress module's bindings exist but may be uninitialised (temporal dead zone), so reading a const early throws.",
            "Function declarations are hoisted during instantiation, which is why a cyclic import can call a function but not read a const.",
            "CommonJS wraps each file in a function(require, module, exports) and caches module.exports after the first run; a cycle gets the partial exports object.",
            "Dynamic import() loads and evaluates a module lazily and returns a promise for its namespace.",
        ],
        "tradeoffs": [
            "ESM is static and tree-shakeable; CJS is dynamic and hard to analyse - require can hide in a function.",
            "Named exports are rename-friendly and easier to tree-shake; default exports are concise but hide the name and blur the API.",
            "Barrel files (index re-exports) give a clean import surface but can pull in the whole graph and defeat tree shaking when modules have side effects.",
            "Native ESM avoids a bundler but means many requests and no bare-specifier resolution in browsers; bundling costs a build step.",
            "Top-level await is convenient but delays every importer's evaluation - it turns a module into an async dependency.",
            "Dual ESM/CJS packages risk the dual-package hazard: two instances of the same library with separate state.",
            "Live bindings are powerful but surprise people who expect a snapshot; CJS copying via destructuring is the opposite convention.",
        ],
        "architecture": [
            "entry -> static import graph -> resolved module records (namespace, bindings, evaluation state) -> depth-first evaluation",
            "module record: export cells (live), import links (read-only), a cache key, and a state (unlinked -> linking -> evaluating -> evaluated)",
            "CommonJS: file -> wrapper function -> module.exports object -> require cache",
            "bundler: graph -> scope hoisting / chunking -> emitted chunks with a runtime module registry",
        ],
        "worked_example": (
            "counter.js exports a count cell and an increment function. An importer that holds the cell sees 0, "
            "then 1 after increment; if it copies the value first, the copy stays 1 while the live binding becomes 2. "
            "The module loads once, so the same cell is shared. In a cycle a.js declares const a, imports b, and "
            "b.js reads a during its own evaluation: the binding exists but is uninitialised, so it throws a "
            "ReferenceError. Swap the const for a hoisted function declaration and the same cycle works. With "
            "CommonJS, destructuring the exports object at require time gives a stale copy - the object updates, "
            "the variable does not."
        ),
        "skeleton": """class Binding:
    # TODO: a cell with a value and an initialized flag
    ...


class Module:
    # TODO: name -> export cells; a namespace() view that is read-only
    ...


REGISTRY = {}


def load(name, factory):
    # TODO: cache before evaluating so cycles see a partial module
    ...


def counter(module):
    # TODO: export a live count cell and an increment function
    ...


# TODO: import count, increment, show the live binding versus a snapshot
# TODO: build a cycle and show the TDZ error, then a hoisted function that works
""",
        "implementation": """class Binding:
    # A live export cell. Importers hold the cell, never a copy.

    def __init__(self, value=None, initialized=True):
        self.value, self.initialized = value, initialized

    def get(self):
        if not self.initialized:
            raise RuntimeError("ReferenceError: cannot access before initialization")
        return self.value

    def set(self, value):
        self.value, self.initialized = value, True


class ReadOnlyBinding:
    # What an importer sees: reading is live, writing is illegal.

    def __init__(self, cell):
        self.cell = cell

    def get(self):
        return self.cell.get()

    def set(self, value):
        raise TypeError("Assignment to constant variable")


class Module:
    def __init__(self, name):
        self.name, self.exports, self.loaded = name, {}, False

    def namespace(self):
        return {name: ReadOnlyBinding(cell) for name, cell in self.exports.items()}


REGISTRY = {}


def load(name, factory):
    if name in REGISTRY:
        return REGISTRY[name]  # one instance per resolved specifier
    module = Module(name)
    REGISTRY[name] = module  # cached before evaluation: a cycle sees a partial module
    factory(module)
    module.loaded = True
    return module


def counter(module):
    count = Binding(0)
    module.exports["count"] = count
    module.exports["increment"] = Binding(lambda: count.set(count.get() + 1))
    module.exports["default"] = Binding("counter-module")


print("-- ES modules: live bindings --")
counter_mod = load("counter.js", counter)
imported = counter_mod.namespace()["count"]  # the binding, not a snapshot
print("live before:", imported.get())
counter_mod.exports["increment"].get()()
print("live after:", imported.get())
snapshot = imported.get()  # destructuring copies the value
counter_mod.exports["increment"].get()()
print("snapshot:", snapshot, "| live:", imported.get())
print("same module instance:", load("counter.js", counter) is counter_mod)
print("export names:", sorted(counter_mod.exports))
print("default is a normal key:", counter_mod.namespace()["default"].get())
try:
    imported.set(99)
except TypeError as exc:
    print("rebinding an import:", exc)


print("-- circular imports --")


def module_a(mod):
    mod.exports["a"] = Binding(initialized=False)  # const a: TDZ until the body runs
    load("b.js", module_b)  # dependencies evaluate before this module's body
    mod.exports["a"].set("A")


def module_b(mod):
    a = load("a.js", module_a)  # cycle: a is still mid-evaluation
    try:
        print("b sees a:", a.namespace()["a"].get())
    except RuntimeError as exc:
        print("b sees a:", exc)


load("a.js", module_a)


def module_c(mod):
    mod.exports["greet"] = Binding(lambda: "hello from c")  # function declarations hoist
    load("d.js", module_d)


def module_d(mod):
    c = load("c.js", module_c)
    print("d calls c:", c.namespace()["greet"].get()())


load("c.js", module_c)


print("-- CommonJS: an exports object --")
CJS_CACHE = {}


def require(name, factory):
    if name not in CJS_CACHE:
        mod = {"exports": {}}
        CJS_CACHE[name] = mod
        factory(mod)
    return CJS_CACHE[name]["exports"]


def counter_cjs(mod):
    count = 0

    def increment():
        nonlocal count
        count += 1
        mod["exports"]["count"] = count  # reassign the property

    mod["exports"]["count"] = count
    mod["exports"]["increment"] = increment


cjs = require("counter.cjs", counter_cjs)
snapshot = cjs["count"]
cjs["increment"]()
print("cjs snapshot:", snapshot, "| exports now:", cjs["count"])""",
        "line_notes": [
            "A Binding is the export cell: the module body writes it, importers read the same object.",
            "ReadOnlyBinding wraps the cell for importers - there is no setter path, mirroring the immutable import binding.",
            "load() inserts into the registry before running the factory, which is what makes a cycle return a partial module instead of recursing forever.",
            "The namespace is computed from the export table, so it reflects every export, including default.",
            "default is stored under the key 'default': it is a convention, not a separate mechanism.",
            "In the const cycle, the cell exists but initialized=False, so reading it raises the TDZ error.",
            "The function export is initialised at declaration time, which models function-declaration hoisting.",
            "The CommonJS counter reassigns the exports property; the earlier destructured snapshot cannot see that reassignment.",
        ],
        "expected_output": """-- ES modules: live bindings --
live before: 0
live after: 1
snapshot: 1 | live: 2
same module instance: True
export names: ['count', 'default', 'increment']
default is a normal key: counter-module
rebinding an import: Assignment to constant variable
-- circular imports --
b sees a: ReferenceError: cannot access before initialization
d calls c: hello from c
-- CommonJS: an exports object --
cjs snapshot: 0 | exports now: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the app works in dev but a production chunk throws 'Cannot access X before initialization' "
            "or a named import is undefined. In dev the bundler may pre-bundle or evaluate modules in a different "
            "order; in production the chunk order exposes a cycle. Diagnose by drawing the import graph (madge, "
            "or the bundler's stats file), finding the cycle, and checking which binding is read during "
            "evaluation. Common fixes: move shared constants into a leaf module that imports nothing, replace a "
            "const read with a function call (function declarations hoist), or break the cycle with dynamic "
            "import(). For a CJS/ESM mismatch, check the interop convention: default import of a CJS module gets "
            "module.exports, while named imports depend on the bundler's static analysis. Never 'fix' it by "
            "reordering imports by hand - the order is a property of the graph, not of the file."
        ),
        "followups": [
            {
                "q": "Named versus default export - is there a real difference?",
                "a": "Semantically default is just an export named 'default'; an importer can rename it freely. The practical differences are ergonomic and static: named exports are easier to rename at the declaration, give better autocomplete, and are easier for bundlers to tree-shake. Default exports hide the name and can be imported under any name, which makes refactors and tooling weaker. Prefer named exports for libraries; a default for a single main thing is fine.",
            },
            {
                "q": "Why can I not reassign an imported binding?",
                "a": "An import creates a read-only view of the exporter's binding. The exporter may rebind it (let count = 1; count++), and every importer sees the new value, but the importer cannot assign to the name - modules are strict mode, so it throws a TypeError. This is why 'live binding' does not mean shared mutable variable: the mutation must happen in the exporting module.",
            },
            {
                "q": "What does tree shaking actually require?",
                "a": "It requires the bundler to prove that an export is unused and that evaluating the module has no side effects that must be preserved. That is why ESM helps (static imports and exports), why barrel files can hurt (they re-export everything and may execute every module), and why package.json has a sideEffects field. Pure functions and explicit named exports shake well; top-level mutations, polyfills and CSS imports do not.",
            },
            {
                "q": "What happens in a circular import?",
                "a": "The modules are instantiated first, so both modules' bindings exist, then evaluation proceeds depth-first. The cycle is not an error by itself; the error comes from reading a binding before its declaration has run - a const or let in the TDZ. Function declarations are hoisted and initialised during instantiation, so calling one across the cycle works. CommonJS behaves differently: require returns the partial exports object, so you may see missing properties instead of a TDZ error.",
            },
            {
                "q": "How do ESM and CommonJS interoperate in Node?",
                "a": "An ESM file can import a CJS module: the default export is module.exports, and Node may expose statically detected named exports. A CJS file cannot require() an ESM module synchronously - it must use dynamic import(), because ESM evaluation can be async (top-level await). The dual-package hazard is that a package shipping both builds can be loaded twice, giving two copies of its state. Check \"exports\" in package.json and prefer one format per dependency.",
            },
        ],
        "spoken_answer": (
            "ES modules are a static graph of module records: each module is evaluated once, its exports are live "
            "read-only bindings, and evaluation is depth-first with dependencies first. That explains the three "
            "things interviewers probe: caching (same specifier, same instance), cycles (bindings exist but const "
            "may be in the TDZ, while hoisted functions work), and default exports (just an export named "
            "default). CommonJS is the older synchronous model, where require returns module.exports and a cycle "
            "gives you a partial object. In practice I care about tree shaking - which needs pure, statically "
            "analysable modules - and about the dev/prod difference where a cycle only surfaces after bundling."
        ),
        "project_drill": [
            {
                "q": "app/api/templates/base.html loads app.js with a plain script tag. What changes if it becomes type=\"module\"?",
                "a": "A module script is deferred by default, runs in strict mode, has its own top-level scope (no global var leakage, top-level this is undefined instead of window), and can use import/export. The current plain script runs immediately where it appears and shares the global scope. Converting means auditing app.js for implicit globals, window assumptions and inline handlers - the HTML may call functions that were global. The benefit is that the file could then be split into real modules. The service worker registration inside app.js is separate: /sw.js runs in its own worker global scope, not as a module of the page.",
            },
            {
                "q": "app/api/static/app.js registers /sw.js. Why is a service worker not just another imported module?",
                "a": "A service worker is a separate worker global scope with its own lifecycle (install, activate, fetch), no DOM access, and its own cache. It is registered by URL, not imported into the page's module graph, and it can intercept network requests only for scopes it controls. That isolation is the point: a bug in the page cannot corrupt the worker's cache, and the worker survives page reloads. In module terms, it is a different realm with a message-passing boundary, not a shared binding.",
            },
            {
                "q": "app/coach/content/__init__.py imports every content pack eagerly and merges them into TOPICS. What is the JavaScript analogue, and how does it interact with tree shaking?",
                "a": "It is a barrel file with side effects: every module is imported at startup, so nothing can be dropped. In a JS bundle that is exactly what defeats tree shaking - a barrel that re-exports all packs and runs their top-level code. The fix in JS would be deep imports at the use site plus a sideEffects declaration; in Python the cost is import time and memory, which is acceptable for a content registry that the coach needs as a whole. The design question is whether all packs are always needed - not whether the barrel is pretty.",
            },
            {
                "q": "app/coach/content/deep_topics.py globs deep_part_*.py and merges their DEEP_BLUEPRINTS. How is that like a dynamic import graph?",
                "a": "The glob discovers modules at runtime, like a bundler's dynamic import with a variable: the graph is not fully static, so nothing can be pruned or type-checked ahead of time. Each part file must expose DEEP_BLUEPRINTS, and the merge is last-writer-wins across sorted file names. The JS equivalent would be import.meta.glob in Vite - convenient, but it pulls every matching module into the bundle. A static list would be more analysable; the glob is chosen so batches can be added independently.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then make module_b read the binding after module_a finishes "
            "(store the cell, read it later) and explain why the error disappears. Finally change the CommonJS "
            "counter to return a getter function and show that the snapshot problem goes away."
        ),
        "common_errors": [
            "Thinking a default export is a different mechanism from a named one.",
            "Expecting an imported value to be a snapshot - or expecting to be able to assign to it.",
            "Assuming a circular import always fails; it only fails when a TDZ binding is read too early.",
            "Reordering imports to fix a cycle instead of breaking the cycle.",
            "Barrel-importing a whole library and wondering why the bundle grew.",
            "Mixing require() and import in ways that load two copies of a package.",
        ],
        "modifications": [
            "Keep the const cycle but move the read into a function called after evaluation - it prints A.",
            "Make the CommonJS export a getter and show the snapshot updates.",
            "Add a second importer of counter.js and prove it shares the same cell.",
            "Add a module with a top-level await analogue (an uninitialised binding completed later) and show importers see it after evaluation.",
        ],
        "challenge": (
            "Build a tiny bundler for these modules: walk the static import graph, assign each module an id, "
            "concatenate them into one runtime registry, and rewrite import references to ids. Then support a "
            "cycle and prove the evaluation order matches the depth-first rule. Finally add a 'used exports' "
            "analysis that drops an export nobody imports."
        ),
        "interview": [
            {"q": "What is a live binding in ES modules?", "company": "Shopify", "evidence": "COMMON PATTERN"},
            {"q": "Why does a circular import sometimes throw a ReferenceError?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How does tree shaking work and what breaks it?", "company": "Vercel", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-generics": {
        "depth": "full",
        "intro": (
            "In one sentence: a Go type parameter is checked against a constraint - an interface whose type set is the intersection of its methods and its union terms - and that type set, not the generic syntax, is what decides which operations are legal. This lesson implements the constraint check and a generic Set so the compile errors become predictable."
        ),
        "what": (
            "Go 1.18 added type parameters: func Map[T, U any](xs []T, f func(T) U) []U. A constraint is an "
            "interface; any is the empty interface, comparable is predeclared, and union terms such as ~int | "
            "~float64 describe the allowed underlying types. A type argument must be in the constraint's type "
            "set. Instantiation can be explicit (Map[int, string](...)) or inferred from arguments. Generic "
            "types are declared as type Set[T comparable] struct{ ... }. Methods may use their receiver's type "
            "parameters but cannot declare new ones."
        ),
        "why": (
            "Before generics, reusable containers either used interface{} with type assertions at every use, or "
            "were generated/copied per type. Type parameters give compile-time safety and no assertion, express "
            "algorithms over a family of types (min, sum, map/filter), and let the standard library ship slices "
            "and maps helpers. They do not replace interfaces: an interface is a runtime value with dynamic "
            "dispatch over heterogeneous types; a type parameter is resolved at compile time and every value in "
            "one call has the same T."
        ),
        "where": [
            "Generic containers: Set[T], Cache[K, V], Stack[T]",
            "Functional helpers: Map, Filter, Reduce over slices",
            "Numeric code: Sum, Min, Max over ordered types",
            "Result-style types and optional wrappers",
            "The standard library slices and maps packages",
            "Concurrent data structures parameterised by element type",
        ],
        "how": [
            "Declare the constraint as an interface: methods describe required operations, union terms describe allowed types.",
            "A type set is the intersection of the interface's method set and its union terms - a type must satisfy all of it.",
            "~T admits every type whose underlying type is T, including named types; plain T admits exactly T.",
            "Check each type argument against the constraint at compile time; operators such as + and < are only allowed if every member of the type set supports them.",
            "Infer type arguments from function arguments where possible; pass them explicitly when inference has nothing to work with (for example an empty slice).",
            "Instantiate: the compiler generates code per GC shape (types with the same underlying representation share one instantiation) and passes a dictionary for methods and type-specific operations.",
            "Use the generic type or function like any other: methods on generic types use the receiver's parameters.",
        ],
        "tradeoffs": [
            "Generics versus interfaces: use a type parameter when one algorithm works uniformly over a family of types and the element type is fixed per call; use an interface for heterogeneous values and runtime polymorphism.",
            "The implementation is not 'free monomorphisation' like C++ templates: GC shape stenciling plus dictionaries can add indirection and allocations, so benchmark before assuming generics are faster than interface{}.",
            "No operator overloading: arithmetic requires union terms with underlying numeric types; you cannot ask for an arbitrary method named Add unless it is in the constraint.",
            "No generic methods: only functions and types can declare parameters, which sometimes forces a free function instead of a method.",
            "Complex constraints raise the cost of reading an API; simple containers are the sweet spot.",
            "Instantiating one type parameter for many types can increase binary size, though shapes limit that.",
            "comparable is not orderable: it permits == and map keys, not <.",
        ],
        "architecture": [
            "generic function/type -> constraint interface -> type set (methods ∩ union terms) -> type-argument checking",
            "instantiation: GC shape (underlying representation) -> shared code + dictionary for type-specific operations",
            "call site: inferred or explicit type arguments -> concrete signature -> ordinary compiled call",
        ],
        "worked_example": (
            "Sum[T ~int | ~float64] accepts [1, 2, 3] and [1.5, 2.5] because both int and float64 are in the "
            "type set. It rejects bool: bool is a distinct type, not an int subtype in Go, so it is not in ~int. "
            "It rejects a mixed [1, 2.5] because T is inferred once for the call - there is no common type. "
            "Set[T comparable] accepts strings and tuples but rejects a slice: slices are not comparable. "
            "Meanwhile an interface-based total_area can sum a Circle and a Square in one list, which the generic "
            "version cannot do because one T cannot be two different types."
        ),
        "skeleton": """class Constraint:
    # TODO: a name plus a predicate over types
    ...


ANY = Constraint("any", lambda typ: True)
NUMBER = Constraint("~int | ~float64", lambda typ: typ in (int, float))


def check_args(values, constraint):
    # TODO: all values must share one type that satisfies the constraint
    ...


def sum_all(values, constraint=NUMBER):
    # TODO: check, then add
    ...


class Set:
    # TODO: Set[T comparable] backed by a dict
    ...
""",
        "implementation": """class Constraint:
    # A Go constraint: a name plus the set of types that satisfy it.

    def __init__(self, name, admits):
        self.name, self._admits = name, admits

    def admits(self, typ):
        return self._admits(typ)

    def check(self, typ):
        if not self.admits(typ):
            raise TypeError(f"{typ.__name__} does not satisfy {self.name}")


ANY = Constraint("any", lambda typ: True)
NUMBER = Constraint("~int | ~float64", lambda typ: typ in (int, float))
ORDERED = Constraint("~int | ~float64 | ~string", lambda typ: typ in (int, float, str))
COMPARABLE = Constraint("comparable", lambda typ: typ not in (list, dict, set))


def check_args(values, constraint):
    # One type argument T for the whole call, checked against the constraint.
    if not values:
        return None
    first = type(values[0])
    for value in values:
        if type(value) is not first:
            raise TypeError(
                f"{type(value).__name__} and {first.__name__} are different type arguments"
            )
        constraint.check(type(value))
    return first


def sum_all(values, constraint=NUMBER):
    check_args(values, constraint)
    total = 0
    for value in values:
        total += value
    return total


def max_all(values, constraint=ORDERED):
    check_args(values, constraint)
    best = values[0]
    for value in values[1:]:
        if value > best:
            best = value
    return best


print("sum ints:", sum_all([1, 2, 3]))
print("sum floats:", sum_all([1.5, 2.5]))
print("max strings:", max_all(["go", "generics", "interfaces"]))
try:
    sum_all(["1", "2"])
except TypeError as exc:
    print("constraint violation:", exc)
try:
    sum_all([True, False])
except TypeError as exc:
    print("bool is not ~int:", exc)
try:
    sum_all([1, 2.5])
except TypeError as exc:
    print("mixed arguments:", exc)


class Set:
    # A generic container: Set[T comparable].

    def __init__(self, constraint=COMPARABLE):
        self.constraint = constraint
        self.items = {}

    def add(self, item):
        self.constraint.check(type(item))
        self.items[item] = True

    def contains(self, item):
        return item in self.items


s = Set()
s.add("go")
s.add(("key", 1))
print("set keys:", sorted(s.items, key=repr), "| contains go:", s.contains("go"))
try:
    s.add(["not", "comparable"])
except TypeError as exc:
    print("container constraint:", exc)


class Circle:
    def area(self):
        return 3


class Square:
    def area(self):
        return 4


def total_area(shapes):
    # An interface: heterogeneous types, one dynamic method call each.
    return sum(shape.area() for shape in shapes)


print("interface total:", total_area([Circle(), Square()]))
print("generic total:", sum_all([3, 4]))""",
        "line_notes": [
            "A Constraint is a name plus a predicate - the analogue of an interface's type set.",
            "NUMBER uses a Python tuple of exact types; bool is a subclass of int but type(True) is bool, so it is correctly excluded, matching Go where bool is not in ~int.",
            "COMPARABLE excludes list, dict and set because they are unhashable - the analogue of Go's non-comparable slices and maps.",
            "check_args enforces one T per call: mixing int and float is an inference error, not two instantiations.",
            "sum_all only uses +, which is legal because every member of ~int | ~float64 supports it.",
            "max_all needs <, so its constraint is wider (ORDERED) - the operation decides the constraint, not the function name.",
            "Set.add checks the constraint before inserting into the dict, just as a map key requires comparable.",
            "total_area needs no type parameter: the list is heterogeneous and each element dispatches dynamically - the interface case.",
        ],
        "expected_output": """sum ints: 6
sum floats: 4.0
max strings: interfaces
constraint violation: str does not satisfy ~int | ~float64
bool is not ~int: bool does not satisfy ~int | ~float64
mixed arguments: float and int are different type arguments
set keys: ['go', ('key', 1)] | contains go: True
container constraint: list does not satisfy comparable
interface total: 7
generic total: 7""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: code that worked with int fails to compile after it is made generic. The messages are the "
            "diagnosis: 'invalid operation: operator < not defined on T' means the constraint does not guarantee "
            "< - add cmp.Ordered or a ~int | ~float64 | ~string union; '[]string does not satisfy comparable' "
            "means a slice can never be a map key - wrap it in a string or use a different key; 'cannot infer T' "
            "happens when no argument mentions T, for example an empty slice - pass the type argument explicitly. "
            "A subtler one: the code compiles but allocates, because a value is stored through an interface or a "
            "dictionary in the instantiated generic path - measure with a benchmark and pprof before blaming "
            "generics. Finally check the constraint itself: an interface with a method and a union term is an "
            "intersection, so adding a union can make the set empty and every call fail."
        ),
        "followups": [
            {
                "q": "When do you choose generics over interfaces?",
                "a": "When one algorithm is identical for every type and the element type is fixed for the whole call: containers (Set[T], Cache[K, V]), slice helpers, numeric functions. Choose an interface when values of different types must coexist and dispatch dynamically - a list of shapes with different area implementations. The test is whether you need one T per call or a heterogeneous collection. Generics also give compile-time safety without assertions, which interfaces alone cannot.",
            },
            {
                "q": "What is the difference between ~int and int in a constraint?",
                "a": "int admits exactly the predeclared type int. ~int admits every type whose underlying type is int, including named types like type Count int. Without ~, a named type would not satisfy the constraint even though it behaves exactly like int. Most numeric constraints in the standard library use tilde forms for that reason, and it is why cmp.Ordered works with your own named string type.",
            },
            {
                "q": "Why can't Go have generic methods?",
                "a": "Methods cannot declare their own type parameters - only the receiver's type parameters are in scope. The workaround is a generic free function (Map[T, U]) or a generic type with a method that uses the type's parameters. This keeps interface satisfaction decidable: a method's signature cannot vary per call, so a type still implements an interface in a fixed way. It is a deliberate design constraint, not an oversight.",
            },
            {
                "q": "Does comparable mean orderable?",
                "a": "No. comparable means the type supports == and !=, so it can be used as a map key. It says nothing about <, which is why sorting needs cmp.Ordered or an explicit less function. Another subtlety: comparable is satisfied by structs of comparable fields and by interfaces at runtime (with a possible panic if the dynamic value is not comparable), which is exactly why the compiler cannot guarantee map keys at runtime for interfaces.",
            },
            {
                "q": "How are generics implemented, and what does that mean for performance?",
                "a": "The Go compiler uses GC shape stenciling: types with the same underlying representation share one instantiation, and a dictionary supplies type-specific operations such as method calls. It is not C++-style full monomorphisation. That keeps binary size down but can add indirection and force values into interfaces or heap allocations. The practical rule: do not assume generics are slower or faster - benchmark the real workload, and prefer a concrete type on a hot path if the profile says so.",
            },
        ],
        "spoken_answer": (
            "In Go, generics are type parameters constrained by interfaces. The constraint's type set is the "
            "intersection of its methods and its union terms, so ~int | ~float64 admits int, float64 and any named "
            "type whose underlying type is one of those, while comparable admits anything usable as a map key. "
            "The compiler checks the type set, infers type arguments from the call, and instantiates using GC "
            "shape stenciling plus dictionaries. I reach for generics for containers and uniform algorithms, and "
            "I keep interfaces for heterogeneous values and dynamic dispatch. The mistakes I see are over-generic "
            "APIs, assuming comparable means orderable, and assuming generics are automatically faster."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/__init__.py builds TOPICS as a list of dicts with many different shapes. Would a Go-style generic help there?",
                "a": "No - and that is the lesson. A type parameter is one type T for the whole call or container; TOPICS mixes topics with different optional fields (prerequisites, real_world, meta) and consumers read them by key. A generic would force a single element type and buy nothing over dict[str, Any], while an interface or a typed dataclass hierarchy would actually model the variation. This is the 'do not genericise prematurely' case: the heterogeneity is real, so dynamic typing or an interface is the honest tool.",
            },
            {
                "q": "DEEP_BLUEPRINTS in app/coach/content/deep_topics.py is dict[str, dict[str, Any]]. Is that already generic?",
                "a": "Yes in spirit: a map from slug to blueprint payload is exactly a generic map instantiated at K=string, V=dict. Go's type parameters would let you write Registry[K comparable, V any] with methods Get, Put and Merge, and the call site would fix K and V. Python's dict is that generic container already. Adding a custom generic Registry would only be worth it if Merge had real invariants to enforce - for example rejecting duplicate slugs - which the current update silently allows.",
            },
            {
                "q": "app/domain/eligibility.py represents verdicts as string constants. What would Go do instead, and are generics involved?",
                "a": "Go would define type Verdict string with constants, or a sealed-ish interface with concrete variants, so a switch is explicit and the compiler catches typos. Generics are not the tool for a sum type - type parameters abstract over element types, not over variants. The Python strings work because they are constants compared by value, but a Literal type or an enum would give the same safety without generics.",
            },
            {
                "q": "app/coach/judge.py's JudgeConfig is a frozen dataclass of scalars. What is the generic analogue, if any?",
                "a": "There is a weak one: a generic Result[T, E] or Option[T] around configuration lookups, so a missing key is explicit instead of a default string. JudgeConfig itself is a concrete product type - generics add nothing to a struct of five fields. The useful generic in that area would be a typed config accessor: get[T](key, default: T) -> T, with the type parameter tying the key to the returned type. Even that needs care, because the type is only as honest as the default.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a Min function with the ORDERED constraint and call it "
            "with ints, floats and strings. Finally pass a bool to Min and explain the error in terms of the type "
            "set, not in terms of Python's class hierarchy."
        ),
        "common_errors": [
            "Writing a constraint with `any` and expecting arithmetic operators to work.",
            "Assuming bool satisfies ~int because it does in some other languages.",
            "Forgetting that slices and maps are not comparable map keys.",
            "Trying to declare a generic method instead of a generic function.",
            "Over-genericising business code that would be clearer with an interface or concrete types.",
            "Assuming generics are automatically faster than interface{} - measure instead.",
        ],
        "modifications": [
            "Add Min with the ORDERED constraint and call it for int, float and string.",
            "Add a Cache[K, V] class with get/put and a comparable key constraint.",
            "Try a mixed [1, 2.5] call with an explicit common constraint and show it still fails because T is one type.",
            "Write a constraint with a method requirement (an interface with area()) and a generic total_area that needs it.",
        ],
        "challenge": (
            "Implement a generic priority queue as a small type with a Less method supplied by the caller "
            "(a comparator), then show why the constraint cannot express '<' without a union of underlying types. "
            "Finally implement the same API with an interface and compare call sites: which errors are compile "
            "time, which are runtime, and which version reads better?"
        ),
        "interview": [
            {"q": "When would you use generics instead of an interface in Go?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What does ~int mean in a constraint?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does Go implement generics under the hood?", "company": "Uber", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-concurrency": {
        "depth": "full",
        "intro": (
            "In one sentence: a mutex protects an invariant, an atomic protects one operation, and a channel transfers ownership - confusing those three is how you get lost updates, oversubscribed limits and ABBA deadlocks. This lesson reproduces all three bugs deterministically and then fixes them."
        ),
        "what": (
            "Concurrency primitives are the tools for coordinating threads or tasks: mutexes and read-write locks for mutual exclusion, condition variables and semaphores for waiting, atomics for lock-free single-word operations, and channels/queues for message passing. Languages differ in how much they enforce: Rust encodes thread safety in Send and Sync and prevents data races at compile time; C++, C# and Java leave it to discipline plus tools such as ThreadSanitizer, sanitizers and thread dumps."
        ),
        "why": (
            "Two threads touching shared mutable state without synchronisation is a data race - undefined behaviour in C++ and Rust, and merely unpredictable in most runtimes. The consequences are lost updates, torn reads, deadlocks and heisenbugs that vanish under the debugger. Understanding the primitives means knowing which invariant each one protects: a lock can make a compound check-then-act atomic, an atomic cannot, and a channel can make ownership explicit so sharing disappears. That distinction is the difference between a correct program and one that works in testing."
        ),
        "where": [
            "Worker pools and request handlers",
            "Database access (SQLite has one writer; connection pools are shared state)",
            "Producer/consumer pipelines with bounded buffers",
            "UI main threads that must not be blocked",
            "Background servers and daemon threads (app/server.py)",
            "Any in-process flag that two requests can read and write (app/api/routes.py)",
        ],
        "how": [
            "Identify the invariant, then choose the primitive: a lock for a multi-step invariant, an atomic for one word, a channel for ownership transfer.",
            "Acquire the lock before reading the shared state and hold it across the whole read-modify-write, not just the write.",
            "Release in a finally/defer/RAII guard so an exception cannot leak the lock.",
            "Keep critical sections short and never hold a lock while doing I/O or waiting on another lock held by someone else.",
            "For multiple locks, impose one global order and take them in that order everywhere; or use try-lock with backoff; or collapse them into one lock.",
            "Use atomics only for single operations (fetch_add, compare_exchange); a check-then-act needs a lock or a CAS loop.",
            "Use bounded channels for back-pressure: a full buffer blocks the producer instead of growing memory.",
            "Use sanitizers and race detectors in tests, then reason about the memory model for the cases they miss.",
        ],
        "tradeoffs": [
            "Locks are simple and protect compound invariants but serialise and risk deadlock; fine-grained locks scale but multiply the invariants you must reason about.",
            "Atomics avoid blocking for a single word but are hard to compose and easy to use for the wrong thing; a CAS loop is effectively a hand-written lock.",
            "Channels make ownership explicit and compose well (select, timeouts, close), but add copies and can deadlock when full; unbuffered channels are rendezvous points.",
            "Coarse lock: fewer bugs, less parallelism. Fine lock: more parallelism, more deadlock surface.",
            "Blocking threads are simple but cost memory per thread; async tasks scale better but colour the whole call stack and can starve on blocking calls.",
            "Rust's Send/Sync turns races into compile errors but pushes the design toward ownership; C#/C++/Java allow shared mutable state and rely on discipline.",
            "Buffered channels trade memory for decoupling; unbuffered give precise back-pressure and deterministic handoff.",
        ],
        "architecture": [
            "shared state -> mutex -> critical section (read + decide + write) -> release",
            "producer -> bounded channel -> consumer(s): ownership moves with the item",
            "thread pool: submissions -> queue -> workers -> results; concurrency bounded by workers",
            "memory model: lock acquire/release and channel send/receive establish happens-before edges",
        ],
        "worked_example": (
            "Two workers each read counter=0 before either writes, so both write 1 and one update is lost. "
            "With a mutex, the second worker waits, reads 1 and writes 2. An atomic counter still oversubscribes "
            "a limit of 1: both tasks read 0 in the check before either increments, so two reservations are made. "
            "Finally, A holds left and wants right while B holds right and wants left - a wait-for cycle - and "
            "the deadlock is detected as A -> B -> A. Giving both workers the same lock order removes the cycle."
        ),
        "skeleton": """class Mutex:
    # TODO: owner + waiters
    ...


def run(tasks, mutexes=()):
    # TODO: round-robin the generators, detect a wait-for cycle
    ...


counter = 0
# TODO: two unlocked workers lose an update
# TODO: two locked workers do not

slot = 0
# TODO: an atomic check-then-act oversubscribes the limit

left, right = Mutex("left"), Mutex("right")
# TODO: ABBA deadlock, then the same order fixes it
""",
        "implementation": """class Mutex:
    def __init__(self, name):
        self.name, self.owner, self.waits = name, None, []

    def acquire(self, task):
        if self.owner is None or self.owner == task:
            self.owner = task
            return True
        self.waits.append((task, self.owner))
        return False

    def release(self, task):
        if self.owner != task:
            raise RuntimeError(task + " does not own " + self.name)
        self.owner = None


def run(tasks, mutexes=()):
    active = list(tasks)
    while active:
        for task in list(active):
            try:
                print("  " + next(task))
            except StopIteration:
                active.remove(task)
        cycle = find_cycle(waits_for(mutexes)) if mutexes else None
        if cycle:
            print("  deadlock:", " -> ".join(cycle))
            return


def waits_for(mutexes):
    graph = {}
    for mutex in mutexes:
        for task, owner in mutex.waits:
            graph.setdefault(task, set()).add(owner)
    return graph


def find_cycle(graph):
    for start in sorted(graph):
        path, node, seen = [start], start, set()
        while node in graph and graph[node]:
            node = sorted(graph[node])[0]
            if node == start:
                return path + [start]
            if node in seen:
                break
            seen.add(node)
            path.append(node)
    return None


print("-- race: read-modify-write --")
counter = 0


def worker_a():
    global counter
    tmp = counter
    yield f"A reads {tmp}"
    counter = tmp + 1


def worker_b():
    global counter
    tmp = counter
    yield f"B reads {tmp}"
    counter = tmp + 1


run([worker_a(), worker_b()])
print("counter:", counter, "(one update was lost)")


print("-- mutex: the invariant holds --")
counter = 0
lock = Mutex("counter")


def worker_locked(name):
    global counter
    while not lock.acquire(name):
        yield f"{name} waits for {lock.name}"
    tmp = counter
    yield f"{name} holds the lock, reads {tmp}"
    counter = tmp + 1
    lock.release(name)


run([worker_locked("A"), worker_locked("B")])
print("counter:", counter)


print("-- atomic is not a transaction --")
class Atomic:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value

    def add(self, step):
        self.value += step


slot = Atomic(0)
LIMIT = 1


def reserve(name):
    if slot.get() < LIMIT:  # check
        yield f"{name} sees {slot.get()} < {LIMIT}"
        slot.add(1)  # act, but the pair is not atomic


run([reserve("A"), reserve("B")])
print("reserved:", slot.get(), "limit:", LIMIT)


print("-- deadlock: ABBA --")
left, right = Mutex("left"), Mutex("right")


def worker_abba(name, first, second):
    while not first.acquire(name):
        yield f"{name} waits for {first.name}"
    yield f"{name} holds {first.name}"
    while not second.acquire(name):
        yield f"{name} waits for {second.name}"
    yield f"{name} holds {second.name}"
    second.release(name)
    first.release(name)


run([worker_abba("A", left, right), worker_abba("B", right, left)], (left, right))


print("-- fix: one global lock order --")
left2, right2 = Mutex("left"), Mutex("right")
finished = []


def worker_ordered(name):
    for mutex in (left2, right2):  # everyone takes left before right
        while not mutex.acquire(name):
            yield f"{name} waits for {mutex.name}"
        yield f"{name} holds {mutex.name}"
    right2.release(name)
    left2.release(name)
    finished.append(name)


run([worker_ordered("A"), worker_ordered("B")], (left2, right2))
print("finished:", finished)


print("-- channel: a bounded buffer is back-pressure --")
class Channel:
    def __init__(self, capacity):
        self.capacity, self.buffer = capacity, []

    def send(self, item):
        if len(self.buffer) >= self.capacity:
            return False
        self.buffer.append(item)
        return True

    def recv(self):
        return self.buffer.pop(0) if self.buffer else None


channel = Channel(2)
for item in ["job-1", "job-2", "job-3"]:
    accepted = channel.send(item)
    print("send", item + ":", "buffered" if accepted else "blocked (buffer full)", "| buffer:", channel.buffer)
print("recv:", channel.recv(), "| buffer:", channel.buffer)
print("send job-3:", channel.send("job-3"), "| buffer:", channel.buffer)
print("drain:", channel.recv(), channel.recv())""",
        "line_notes": [
            "The scheduler runs one generator step per task per round, which makes the interleaving deterministic and the race reproducible.",
            "worker_a and worker_b both read before either writes: the lost update is a property of the interleaving, not of the += syntax.",
            "Mutex.acquire records who is waiting for whom - that wait-for data is what makes deadlock detection possible.",
            "In the locked version the lock is held across read, decision and write; releasing after the read would reintroduce the race.",
            "Atomic.get() and Atomic.add() are each safe, but the if between them is not: the pair needs a lock or a CAS loop.",
            "worker_abba takes locks in opposite orders, creating the cycle A -> B -> A that find_cycle reports.",
            "worker_ordered takes left before right for both tasks, so one task waits at the first lock instead of holding one and waiting for the other.",
            "The bounded channel blocks the producer when full: that block is back-pressure, not a bug.",
        ],
        "expected_output": """-- race: read-modify-write --
  A reads 0
  B reads 0
counter: 1 (one update was lost)
-- mutex: the invariant holds --
  A holds the lock, reads 0
  B waits for counter
  B holds the lock, reads 1
counter: 2
-- atomic is not a transaction --
  A sees 0 < 1
  B sees 0 < 1
reserved: 2 limit: 1
-- deadlock: ABBA --
  A holds left
  B holds right
  A waits for right
  B waits for left
  deadlock: A -> B -> A
-- fix: one global lock order --
  A holds left
  B waits for left
  A holds right
  B waits for left
  B holds left
  B holds right
finished: ['A', 'B']
-- channel: a bounded buffer is back-pressure --
send job-1: buffered | buffer: ['job-1']
send job-2: buffered | buffer: ['job-1', 'job-2']
send job-3: blocked (buffer full) | buffer: ['job-1', 'job-2']
recv: job-1 | buffer: ['job-2']
send job-3: True | buffer: ['job-2', 'job-3']
drain: job-2 job-3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a counter is occasionally short, a limit is occasionally exceeded, and the bug disappears "
            "when you add prints or run under a debugger. That is the signature of a data race. Triage: (1) find "
            "every access to the shared value and mark which are reads and which are writes; (2) check whether "
            "every read-modify-write is inside one critical section - a lock around only the assignment is not "
            "enough; (3) check for check-then-act patterns even when each operation is atomic; (4) run "
            "ThreadSanitizer (C++/Go/Rust nightly) or the Rust compiler, which rejects the race at compile time; "
            "(5) for a hang, take a thread dump and look for a wait-for cycle. Do not 'fix' it by adding sleep or "
            "by making the variable volatile: volatile fixes visibility, not atomicity. Fix the invariant, then "
            "add a stress test that fails without the fix."
        ),
        "followups": [
            {
                "q": "Mutex, atomic or channel - when do you use each?",
                "a": "A mutex when the invariant spans multiple operations or multiple fields: check-then-act, two counters that must agree, a data structure. An atomic when a single word is the whole invariant: a statistic, a flag, a reference count, or a CAS loop you have proven correct. A channel when the data has an owner and you want to transfer it - producer/consumer, worker pools, cancellation - because then sharing disappears instead of being guarded. If you find yourself holding a lock while sending on a channel, stop and rethink the ownership.",
            },
            {
                "q": "What do Send and Sync mean in Rust?",
                "a": "Send means a value can be moved to another thread; Sync means a reference &T can be shared across threads. Most types are Send; Rc is not (its count is not atomic), while Arc is Send and Sync when T is. RefCell is Send but not Sync (interior mutability without a lock), Mutex<T> is Sync if T is Send. These are marker traits the compiler checks, so a data race becomes a compile error instead of a runtime surprise. That is a different guarantee from C++ or C#, where the same bug compiles.",
            },
            {
                "q": "Why is i++ not atomic even with an atomic load?",
                "a": "i++ is read, add, write - three operations. An atomic load makes the read safe and an atomic store makes the write safe, but another thread can interleave between them, so two increments can produce one net change. You need an atomic fetch_add (one hardware operation) or a lock. The same reasoning applies to if (x < limit) x++: even with atomic get and add, the check and the act are two operations.",
            },
            {
                "q": "How do you prevent deadlocks?",
                "a": "First remove the hold-and-wait: acquire all locks at once, or use one lock. Second impose a global order on every lock and take them in that order everywhere. Third use try-lock with a timeout and back off, releasing what you hold. Fourth never hold a lock while calling code you do not control (I/O, callbacks, another lock). Then test with a stress harness and inspect thread dumps for wait-for cycles. A deadlock detector like this lesson's finds cycles from the wait-for graph, which is exactly what a thread dump gives you for real threads.",
            },
            {
                "q": "Does ThreadSanitizer prove that there are no races?",
                "a": "No. It detects races that actually happen in the observed execution, using happens-before tracking. A race on a rarely taken path, or one hidden by timing, can pass. It also has false positives for custom synchronisation it cannot see (annotations help). TSan proves presence, never absence; the absence argument must come from the design - ownership, immutable data, or a lock protecting a stated invariant - plus tests.",
            },
        ],
        "spoken_answer": (
            "I think about concurrency in terms of invariants, not primitives. A mutex protects an invariant across "
            "several operations, an atomic protects exactly one operation, and a channel transfers ownership so "
            "there is no shared state to protect. The classic bug is using the wrong one: an atomic counter is "
            "safe, but checking it and then acting is not, and two locks taken in different orders deadlock. I "
            "keep critical sections short, never hold a lock across I/O, impose a global lock order, and prefer "
            "message passing when the data has one owner. For debugging I reproduce the interleaving, check every "
            "access to the shared value, use sanitizers where available, and read thread dumps for wait-for cycles "
            "- while remembering that a race detector proves presence, never absence."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py uses _run_lock around _run_state. What exactly does the lock protect, and what race can remain?",
                "a": "It protects the running flag and start time so two writers cannot interleave and the next reader sees a consistent state. What can remain is the check-then-act: if a request checks is_running() before acquiring the lock, two requests can both see false, then both queue a background run. The fix is to do the check and the set inside one critical section, or to use compare-and-swap on an atomic state. This is the lesson's 'atomic is not a transaction' point in the repo's own code.",
            },
            {
                "q": "app/server.py starts uvicorn in a daemon thread. Why is join() in stop() important?",
                "a": "join() waits for the thread to finish, which establishes happens-before: the stopping thread sees everything the server thread did before it exited. Without it, the process could exit (or the next test could start) while the server is still shutting down. should_exit is the cooperative signal; the daemon flag means the JVM/Python process will not be kept alive if shutdown is forgotten, which is a safety net, not a substitute for join(). It is the same pattern as shutdown() plus awaitTermination() in the Java executor lesson.",
            },
            {
                "q": "The app stores data in SQLite (app/config.py). How does the single-writer rule change your concurrency design?",
                "a": "SQLite allows many readers but one writer at a time, so parallel writes do not scale - they produce 'database is locked' and retries. The clean design is one writer (a serialised queue or executor with one worker) and many readers, with short write transactions and WAL mode for reader/writer concurrency. The pipeline already mixes network work with database writes; the network part can be parallel, the database part should be serialised. A bounded channel from fetch workers to the writer is the same producer/consumer shape as the lesson.",
            },
            {
                "q": "The daily pipeline in app/pipeline.py runs inside the web process. Which shared state would you audit first?",
                "a": "The run state and lock in app/api/routes.py, the SQLAlchemy session and the SQLite file, and any caches such as _llm_cache. The first question for each is who writes it, who reads it, and whether a read-modify-write spans more than one operation. The second is whether a long-running pipeline holds a lock while doing network I/O - it must not. If the app ever runs multiple worker processes, the in-process lock stops protecting anything and the state must move to the database or a single owner process.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then remove the mutex from worker_locked and confirm the counter "
            "drops to 1. Finally change the ABBA tasks to both take left first and show that the deadlock section "
            "prints a completion instead of a cycle."
        ),
        "common_errors": [
            "Locking only the write half of a read-modify-write.",
            "Using volatile or an atomic load to fix a compound operation.",
            "Holding a lock while doing I/O or calling a callback that takes another lock.",
            "Acquiring two locks in different orders in different code paths.",
            "Treating a thread-safe collection as making the whole workflow atomic.",
            "Assuming a bug that disappears under the debugger was fixed.",
        ],
        "modifications": [
            "Move the lock release in worker_locked to just after the read and observe the lost update return.",
            "Replace the atomic check-then-act with a CAS loop or a mutex and show the limit is respected.",
            "Create a three-lock cycle (A->B->C->A) and check that the detector reports it.",
            "Change the channel capacity to 1 and watch the producer block one item earlier.",
        ],
        "challenge": (
            "Implement a bounded work queue with N workers, a shutdown signal and a deadlock-free design: workers "
            "consume from a channel, a producer blocks when it is full, and shutdown drains the queue without "
            "dropping items. Then inject a worker that panics and decide whether the queue should poison, retry or "
            "record the failure - and justify the choice in terms of the invariant."
        ),
        "interview": [
            {"q": "What is the difference between a mutex, an atomic and a channel?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How can a program deadlock, and how do you diagnose it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does Rust's Send and Sync prevent?", "company": "Mozilla", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-rust-result": {
        "depth": "full",
        "intro": (
            "In one sentence: Result makes failure part of the return type, and the ? operator is sugar for 'match, convert the error with From, and return early' - so error handling becomes a data flow you can see, compose and test. This lesson builds Ok/Err, ? and a two-layer error type, and shows where short-circuiting is wrong."
        ),
        "what": (
            "Result<T, E> is Ok(T) or Err(E); Option<T> is Some(T) or None. ? on a Result evaluates to the value or returns Err(From::from(e)) from the enclosing function; on an Option it returns None. Combinators - map, and_then, map_err, ok_or, unwrap_or, collect - compose without matching. Error types are usually enums with Display and std::error::Error (thiserror derives them) at library level, and anyhow or Box<dyn Error> with context at the application edge. Panic is for bugs and violated invariants, not expected failures."
        ),
        "why": (
            "Exceptions hide control flow in the type system's blind spot: a signature says it returns a string but it can throw anything. Result makes every failure visible in the signature, forces the caller to decide, and composes through combinators. ? keeps the happy path linear without losing the error. Layering - a precise library error, a domain error, an application context - lets each caller see the detail it needs and the user see a useful message. And #[must_use] means ignoring a failure is a warning, not a silent default."
        ),
        "where": [
            "Parsing and validation (config, user input, model output)",
            "I/O and network calls that can fail",
            "API boundaries that map domain errors to HTTP status codes",
            "Library APIs that must not panic on user input",
            "CLI mains that return Result<(), E>",
            "Fallible lookups where Option is converted with ok_or",
        ],
        "how": [
            "Define the success and error types; prefer a specific error enum for a library.",
            "Use match for the first version, then replace the boilerplate with ? once the error conversion is clear.",
            "Implement From<LowerError> for UpperError so ? can convert at the boundary.",
            "Use map/and_then for the happy path, map_err to translate, ok_or to turn Option into Result.",
            "Use collect::<Result<Vec<_>, _>>() to turn many Results into one, stopping at the first error.",
            "Add context at the application edge (anyhow::Context) so the message says what failed, not just why.",
            "Return Result from main if the CLI should print the error and exit non-zero.",
            "Reserve unwrap/expect for tests and proven invariants; never for user input.",
        ],
        "tradeoffs": [
            "A concrete error enum is precise and matchable but verbose; anyhow is ergonomic at the edge but loses type-level matching. Use both: enum in the library, anyhow in main.",
            "? is concise but hides where the error came from; add context when the call site is not obvious.",
            "Result versus panic: expected failures (missing file, bad input) are Results; bugs (index out of bounds, broken invariant) are panics.",
            "Option versus Result: absence is not failure - use Option for 'not found', Result when the caller needs to know why.",
            "Short-circuiting with ? is wrong when you need all errors (form validation, eligibility checks); collect or accumulate instead.",
            "Boxing a large error type keeps Result small; an inline error avoids allocation but can bloat every return value.",
            "Error strings are easy but unparseable; typed errors cost boilerplate but let the caller react.",
        ],
        "architecture": [
            "library: specific error enum (ParseError) + From conversions",
            "domain: domain error type (ConfigError) that wraps lower errors with context",
            "application edge: anyhow context or a typed AppError -> HTTP status / CLI exit code",
            "call site: Option at lookup edges -> ok_or -> Result -> ? -> one boundary match",
        ],
        "worked_example": (
            "load_config('8080', 'localhost') returns Ok(('localhost', 8080)) after checking both fields. "
            "load_config('nope', ...) returns Err(ConfigError('bad port: invalid digit in 'nope'')) with an "
            "empty checked list - the host was never touched, because ? returned early. load_config('8080', '') "
            "has checked ['port'] and fails on the host. collect([Ok(1), Ok(2), Err('boom'), Ok(4)]) returns "
            "Err('boom'), dropping the later values. unwrap on an Err raises, which is exactly why it belongs in "
            "tests."
        ),
        "skeleton": """class Result:
    # TODO: ok flag + value; map, and_then, map_err, unwrap, unwrap_or
    ...


def Ok(value):
    ...


def Err(error):
    ...


def question(result):
    # TODO: the ? operator - return early with the error value
    ...


def parse_int(text):
    # TODO: Ok(int) or Err(message)
    ...


def load_port(text):
    # TODO: use question(parse_int(text)), convert the error to ConfigError
    ...


# TODO: load_config with a checked list to show short-circuiting
# TODO: collect, map_err, unwrap_or and an unwrap panic
""",
        "implementation": """class Result:
    # Ok(value) or Err(error): failure is a value, not an exception.

    def __init__(self, ok, value):
        self.ok, self.value = ok, value

    def map(self, fn):
        return Ok(fn(self.value)) if self.ok else self

    def and_then(self, fn):
        return fn(self.value) if self.ok else self

    def map_err(self, fn):
        return self if self.ok else Err(fn(self.value))

    def unwrap(self):
        if not self.ok:
            raise RuntimeError(f"called unwrap on Err({self.value!r})")
        return self.value

    def unwrap_or(self, default):
        return self.value if self.ok else default

    def __repr__(self):
        return f"Ok({self.value!r})" if self.ok else f"Err({self.value!r})"


def Ok(value):
    return Result(True, value)


def Err(error):
    return Result(False, error)


class EarlyReturn(Exception):
    def __init__(self, error):
        self.error = error


def question(result):
    # The ? operator: on Err, leave the whole function with that error.
    if not result.ok:
        raise EarlyReturn(result.value)
    return result.value


class ConfigError(Exception):
    @classmethod
    def from_(cls, context, cause):
        return cls(f"{context}: {cause}")


def parse_int(text):
    try:
        return Ok(int(text))
    except ValueError:
        return Err(f"invalid digit in {text!r}")


def load_port(text):
    try:
        number = question(parse_int(text))  # ? converts the parse error into ConfigError
    except EarlyReturn as early:
        return Err(ConfigError.from_("bad port", early.error))
    if not 0 <= number <= 65535:
        return Err(ConfigError(f"port {number} out of range"))
    return Ok(number)


def load_host(text):
    return Err("host is empty") if not text else Ok(text)


def load_config(port_text, host_text):
    checked = []
    try:
        port = question(load_port(port_text))
        checked.append("port")
        host = question(load_host(host_text))
        checked.append("host")
    except EarlyReturn as early:
        return Err(early.error), checked
    return Ok((host, port)), checked


print("config ok:", load_config("8080", "localhost"))
print("bad port:", load_config("nope", "localhost"))
print("bad host:", load_config("8080", ""))


def find_even(numbers):
    for number in numbers:
        if number % 2 == 0:
            return Ok(number)
    return Err("no even number")


print("find even:", find_even([1, 3, 4]))
print("find none:", find_even([1, 3]))


def collect(results):
    values = []
    for result in results:
        if not result.ok:
            return Err(result.value)  # the first error short-circuits
        values.append(result.value)
    return Ok(values)


print("collect:", collect([Ok(1), Ok(2), Err("boom"), Ok(4)]))
print("and_then:", parse_int("21").and_then(lambda n: Ok(n * 2)))
print("and_then err:", parse_int("x").and_then(lambda n: Ok(n * 2)))
print("map_err:", load_port("nope").map_err(lambda error: f"HTTP 400: {error}"))
print("unwrap_or:", load_port("nope").unwrap_or(80))
try:
    load_port("nope").unwrap()
except RuntimeError as exc:
    print("unwrap:", exc)


def to_http(result):
    return (200, result.value) if result.ok else (400, str(result.value))


print("http ok:", to_http(load_port("8080")))
print("http bad:", to_http(load_port("-1")))""",
        "line_notes": [
            "Result carries an explicit ok flag, so Ok(None) and Err(None) remain distinguishable - the tag matters, not the payload.",
            "map and and_then only run the function on Ok; map_err only on Err - each combinator preserves the other branch untouched.",
            "unwrap raises with the error value in the message: convenient in tests, a production incident on user input.",
            "question is ? - it throws a private EarlyReturn carrying the error, which the enclosing function catches.",
            "load_port catches the early return and converts the parse error into ConfigError, mirroring From-based conversion at a boundary.",
            "load_config appends to checked only after each ? succeeds, so the list is a log of what actually ran - the short-circuit made visible.",
            "collect returns on the first Err instead of collecting all errors - right for 'all or nothing', wrong for form validation.",
            "to_http is the application edge: a typed domain error becomes a status code and a message exactly once.",
        ],
        "expected_output": """config ok: (Ok(('localhost', 8080)), ['port', 'host'])
bad port: (Err(ConfigError("bad port: invalid digit in 'nope'")), [])
bad host: (Err('host is empty'), ['port'])
find even: Ok(4)
find none: Err('no even number')
collect: Err('boom')
and_then: Ok(42)
and_then err: Err("invalid digit in 'x'")
map_err: Err("HTTP 400: bad port: invalid digit in 'nope'")
unwrap_or: 80
unwrap: called unwrap on Err(ConfigError("bad port: invalid digit in 'nope'"))
http ok: (200, 8080)
http bad: (400, 'port -1 out of range')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a request fails with 'No such file or directory' and nothing else, or the process panics "
            "with 'called `Result::unwrap()` on an `Err` value'. First reproduce with RUST_BACKTRACE=1 to find the "
            "line; then walk the error's source chain - the Display message of each layer, not just the top - to "
            "see which layer dropped the context. The usual causes: unwrap or expect on user-controlled input; "
            "`let _ = result;` silently discarding a #[must_use] value; map_err that replaces the original error "
            "instead of wrapping it; and ? in a function whose error type is too generic, so the concrete cause is "
            "erased. Fixes: add context at each boundary, keep the source error as a cause, replace unwrap with "
            "ok_or/context, map to an HTTP response once at the edge, and add a test for the error path - not just "
            "the happy path."
        ),
        "followups": [
            {
                "q": "? versus unwrap versus expect?",
                "a": "? propagates the error to the caller, converting its type with From - it is the production default. unwrap panics with a generic message and is for tests or proven invariants. expect panics with your message and is for invariants you can state ('config was validated at startup'). Neither unwrap nor expect is an error-handling strategy for input you do not control.",
            },
            {
                "q": "Option or Result - how do you choose?",
                "a": "Option when absence is the whole story: a lookup that may not find a row, a parse that has nothing to report. Result when the caller needs a reason: why it failed, so it can retry, log, return a status code or try a fallback. Convert with ok_or/ok_or_else when a missing value becomes an error, and transpose when you have Option<Result<T, E>> or Result<Option<T>, E>.",
            },
            {
                "q": "thiserror or anyhow?",
                "a": "thiserror in libraries and domain crates: it derives Display and Error for a concrete enum, so callers can match variants. anyhow at the application edge: it erases the type but adds context and a source chain, which is what a CLI or a request handler needs. Mixing is normal: the library returns a typed error, the handler wraps it in anyhow with context, and the edge maps it to a response.",
            },
            {
                "q": "What exactly does ? do to the error type?",
                "a": "It matches the Result: on Ok it yields the value, on Err it returns Err(From::from(e)) from the enclosing function. That From conversion is why a function returning AppError can use ? on a function returning IoError - as long as AppError implements From<IoError>. If no conversion exists, the compiler tells you. On Option, ? returns None instead, which only works in a function returning Option (or a type implementing the try trait).",
            },
            {
                "q": "When is panic acceptable?",
                "a": "For bugs and impossible states: an index out of bounds, a violated invariant after validation, a poisoned lock, a failed assertion in tests. It is not acceptable for expected failures - bad user input, a missing file, a network timeout - because the caller cannot recover and the whole task unwinds. In a server, a panic in a request handler should be caught at the runtime boundary, but that is a safety net, not a design.",
            },
        ],
        "spoken_answer": (
            "Result makes failure visible in the type: Ok(value) or Err(error), and the caller must handle both. "
            "The ? operator is the key ergonomic piece - it returns early on Err and converts the error with "
            "From, so a function can mix error types as long as the boundary defines the conversion. I use a "
            "concrete error enum in library code, add context at the application edge, and map to HTTP or an "
            "exit code exactly once. Option is for absence, Result for failure with a reason, and ok_or bridges "
            "them. I reserve unwrap and expect for tests and proven invariants, because a panic on user input is "
            "not error handling. And I watch for the cases where ? is wrong: validation that should report all "
            "errors, not just the first."
        ),
        "project_drill": [
            {
                "q": "app/domain/eligibility.py's evaluate_eligibility returns an EligibilityResult with a verdict and reasons. Would Result be a better signature?",
                "a": "Only for the 'no usable input' case. The function deliberately accumulates every criterion and returns one of four verdicts with all reasons - it is not fail-fast, and ? would throw away the later checks after the first failure. A Rust design would model the verdict as an enum and the reasons as a Vec, which is what EligibilityResult already is, and reserve Result for genuine errors (unreadable profile, invalid requirements). The lesson is that Result is for failure, not for every outcome that is not 'happy'.",
            },
            {
                "q": "app/api/routes.py renders templates from domain outcomes. Where would the Rust 'application edge' error mapping live in that flow?",
                "a": "Exactly at the route: the domain returns a typed outcome or raises a domain error, and the route decides the status code and template once. In Rust that is the match at the edge that converts AppError into (StatusCode, Json) or an error page; everything below returns Result and uses ?. Doing the mapping in several places is how the same error becomes a 500 in one route and a 400 in another. The eligibility verdict strings are already close to that idea, but they are presentation values, not error types.",
            },
            {
                "q": "app/config.py's _load_yaml returns {} when the file is missing. Is that Ok, Err, or Option?",
                "a": "It is a silent default - effectively unwrap_or(empty). That is reasonable for optional config files, because absence is a valid state, but it would be wrong for a required file: a typo in the path would silently run with defaults. In Rust I would model optional files as Option and required files as Result, with context naming the path. The distinction is whether absence is expected or a mistake, and the current code assumes the former for every file.",
            },
            {
                "q": "app/coach/judge.py asks a model for JSON and parses the reply. How would Result change that code?",
                "a": "The parse is a fallible step: JSON decoding can fail, and the decoded shape can be wrong even when the JSON is valid. A Result<Judgement, JudgeError> with variants InvalidJson, MissingPoints and ModelError forces the caller to decide - retry, fall back to a heuristic, or show the raw reply. Today an exception or a silent default would hide which of those happened. The ? operator would let the happy path read linearly while the error enum keeps the distinctions.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change collect to accumulate every error into a list instead "
            "of stopping at the first, and explain which use cases want each behaviour. Finally make load_host "
            "return a ConfigError and watch the checked list still print ['port']."
        ),
        "common_errors": [
            "Using unwrap on user input or network results.",
            "Silently ignoring a Result with let _ =.",
            "Using ? in validation code that should report all errors.",
            "map_err that discards the original error instead of wrapping it.",
            "Returning Option where the caller needs to know why it failed.",
            "Panicking for an expected failure, or returning Err for a programming bug.",
        ],
        "modifications": [
            "Add a ConfigError enum-like variant for a missing host and match on it at the edge.",
            "Make collect keep every error and return (Vec<int>, Vec<str>) instead.",
            "Add context to load_port so the message names the field and the bad text.",
            "Turn to_http into a match that returns 400 for parse errors and 422 for range errors.",
        ],
        "challenge": (
            "Design a small application error type for a CLI that reads a config, parses a port and connects to a "
            "database: specific source errors, a context layer, and one top-level match that prints a message and "
            "returns an exit code. Prove with tests that each failure produces a different exit code and that the "
            "source chain is preserved."
        ),
        "interview": [
            {"q": "What does the ? operator do, and when would you not use it?", "company": "Mozilla", "evidence": "COMMON PATTERN"},
            {"q": "Option versus Result - how do you decide?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you structure errors in a library versus an application?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
}
