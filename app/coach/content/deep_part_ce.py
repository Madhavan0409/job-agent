"""Deep-topic blueprints, batch CE: Java, JavaScript, Go and systems.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable pure-Python analogue with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-concurrency": {
        "depth": "full",
        "intro": (
            "In one sentence: threads share the heap, so a write is only guaranteed visible to another "
            "thread when a happens-before edge connects them - `synchronized` gives mutual exclusion and "
            "those edges, `volatile` gives only the edges. This lesson runs a deterministic scheduler to "
            "show a lost update, fixes it with a monitor, then shows why a volatile counter is still wrong."
        ),
        "what": (
            "A Java thread is a unit of execution inside one JVM. Each thread has its own stack for locals "
            "and call frames, but objects live on the shared heap, so instance and static fields are how "
            "threads communicate. The Java Memory Model defines visibility: if action A happens-before B, "
            "then B sees A's writes. Edges come from program order within a thread, monitor unlock -> later "
            "lock, volatile write -> later volatile read, thread start and thread join (transitively). "
            "`synchronized` is an intrinsic monitor: one owner at a time, reentrant, and release "
            "happens-before the next acquire. `volatile` forces each read and write to shared memory and "
            "forbids reordering around it, but does not make a read-modify-write compound atomic."
        ),
        "why": (
            "The counter example is the shortest proof that 'it looks atomic' is wrong: `count++` is read, "
            "add, write, and a context switch between them loses an update. The same shape causes a "
            "dashboard total lower than the rows processed, a cache that keeps refilling, or a stop flag "
            "that is never seen. Interviews use it to separate people who know the keywords from people "
            "who know the memory model: volatile fixes visibility, synchronized fixes both, atomics fix "
            "the compound operation, and immutability removes the problem."
        ),
        "where": [
            "Request handlers that mutate a shared counter or cache",
            "A background job guarded by a running flag",
            "Connection pools and bounded work queues",
            "Stop flags and graceful shutdown",
            "Counters and aggregates collected from several worker threads",
        ],
        "how": [
            "`start()` schedules a new thread; calling `run()` directly just executes on the caller.",
            "Locals live on the thread's stack; shared objects live on the heap, so only fields need coordination.",
            "Without a happens-before edge a read may return a stale value, and the JIT may keep it in a register.",
            "`synchronized` acquires the monitor on entry and releases it on exit, even on exception; one thread is inside.",
            "Unlock happens-before the next lock of the same monitor, so writes inside are visible after.",
            "`volatile` write happens-before a later volatile read of the same field: visibility and ordering, not atomicity.",
            "`count++` is three actions (read, add, write); two threads can both read the old value.",
            "Fix compound actions with a lock, `AtomicInteger` (compare-and-set), or per-thread values merged at the end.",
        ],
        "tradeoffs": [
            "Coarse locks are simple and correct but serialise unrelated work.",
            "Fine-grained locks raise throughput and the risk of deadlock and lock-order bugs.",
            "`volatile` is cheap and wait-free, but only for a single read or write and for flags.",
            "Atomics avoid blocking under low contention; under heavy contention CAS retries spin.",
            "Immutable objects need no locking at all - the cheapest concurrency is no sharing.",
            "`synchronized` is reentrant and simple; explicit locks add `tryLock` timeouts and conditions at the cost of `finally` discipline.",
            "More threads than cores add context switches, not CPU throughput.",
        ],
        "architecture": [
            "thread: its own stack (frames, locals) + the shared heap (objects, static fields)",
            "monitor: an owner plus an entry queue; a wait set for wait/notify",
            "volatile field: reads and writes go to shared memory with ordering barriers",
            "happens-before graph: program order, monitor edges, volatile edges, start/join",
            "scheduler: decides which runnable thread executes; preemptive on a real JVM",
        ],
        "worked_example": (
            "Two threads A and B both run count++ on a shared int that starts at 0. A reads 0, B reads 0, "
            "A writes 1, B writes 1: two increments, final value 1. With synchronized around the whole "
            "increment, B cannot read until A has written and released, so B reads 1 and writes 2. Now mark "
            "count volatile: A and B still both read before either writes - visibility is perfect and the "
            "result is still 1. The demo scheduler forces exactly this interleaving every time, which is "
            "the point: the bug is not rare because it is unlikely, it is rare because the window is small."
        ),
        "skeleton": """class Counter:
    # TODO: read and write a shared value
    ...

class Lock:
    # TODO: one owner; try_acquire and release
    ...

def increment(name, counter):
    # TODO: read, yield (the race window), write
    ...

# TODO: run two workers round-robin and print the final counter
# TODO: repeat with a lock and with a "volatile" counter
""",
        "implementation": """class Counter:
    def __init__(self):
        self.value = 0

    def read(self):
        return self.value

    def write(self, value):
        self.value = value


class Lock:
    # A Java intrinsic monitor: one owner at a time (reentrant in Java).
    def __init__(self):
        self.owner = None

    def try_acquire(self, name):
        if self.owner is None:
            self.owner = name
            return True
        return False

    def release(self, name):
        if self.owner != name:
            raise RuntimeError(f"{name} does not own the monitor")
        self.owner = None


def increment_racy(name, counter, log):
    before = counter.read()
    log.append(f"{name}: read {before}")
    yield                      # a context switch here loses the update
    counter.write(before + 1)
    log.append(f"{name}: wrote {before + 1}")


def increment_locked(name, counter, lock, log):
    while not lock.try_acquire(name):
        log.append(f"{name}: blocked on monitor")
        yield
    log.append(f"{name}: entered monitor")
    before = counter.read()
    log.append(f"{name}: read {before}")
    yield                      # still yields, but nobody else can enter
    counter.write(before + 1)
    log.append(f"{name}: wrote {before + 1}")
    lock.release(name)
    log.append(f"{name}: exited monitor")


def increment_visible(name, counter, log):
    before = counter.read()    # volatile read: always the latest value
    log.append(f"{name}: volatile read {before}")
    yield
    counter.write(before + 1)  # volatile write: immediately published
    log.append(f"{name}: volatile write {before + 1}")


def run(workers):
    live = list(workers)
    while live:
        for worker in list(live):
            try:
                next(worker)
            except StopIteration:
                live.remove(worker)


def report(title, counter, log, expected):
    print(title)
    for line in log:
        print("  " + line)
    print(f"  counter = {counter.value}, expected {expected}")
    print()


racy = Counter()
log = []
run([increment_racy("A", racy, log), increment_racy("B", racy, log)])
report("racy increments (no lock):", racy, log, 2)

locked = Counter()
log = []
monitor = Lock()
run([increment_locked("A", locked, monitor, log), increment_locked("B", locked, monitor, log)])
report("synchronized increments:", locked, log, 2)

visible = Counter()
log = []
run([increment_visible("A", visible, log), increment_visible("B", visible, log)])
report("volatile: visible reads and writes, still not atomic:", visible, log, 2)
""",
        "line_notes": [
            "The code is a Python model: generators are threads and `run` is a round-robin scheduler, so the interleaving is deterministic. The semantics being modelled are Java's, not Python's GIL.",
            "`Counter` is the shared heap object: both workers hold the same instance, just as two Java threads see the same field.",
            "The bare `yield` between read and write is exactly the preemption window that makes `count++` unsafe.",
            "`Lock.owner` models the monitor; `try_acquire` failing is a thread parked at the entry of a synchronized block.",
            "While A holds the monitor and yields, B still runs - and is refused - which is why the interleaving is blocked, not lost.",
            "`increment_visible` performs the same read and write as volatile does: every value is published, and the pair is still not atomic.",
        ],
        "expected_output": """racy increments (no lock):
  A: read 0
  B: read 0
  A: wrote 1
  B: wrote 1
  counter = 1, expected 2

synchronized increments:
  A: entered monitor
  A: read 0
  B: blocked on monitor
  A: wrote 1
  A: exited monitor
  B: entered monitor
  B: read 1
  B: wrote 2
  B: exited monitor
  counter = 2, expected 2

volatile: visible reads and writes, still not atomic:
  A: volatile read 0
  B: volatile read 0
  A: volatile write 1
  B: volatile write 1
  counter = 1, expected 2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly report's processed counter is about 2% lower than the number of rows, only under "
            "load. Reproduce with a stress test first - do not stare at the code. Take a thread dump "
            "(jstack) during the run: several request threads are inside the same increment block with no "
            "monitor held. Inspect the code and find `processed++` on a volatile field, or "
            "`if (!done) { processed++; }`. Both are non-atomic: a compound action or a check-then-act. "
            "Confirm by logging reads and writes with thread names around the counter. Fix with the whole "
            "read-modify-write under one lock, `AtomicInteger.incrementAndGet()`, or a per-thread counter "
            "merged at the end (the fastest). Rerun the same stress test and compare totals. Do not 'fix' it "
            "by making the counter volatile - that removes neither the lost update nor the check-then-act race."
        ),
        "followups": [
            {
                "q": "Does volatile make count++ thread-safe?",
                "a": "No. volatile guarantees visibility and ordering for each read and each write, but count++ is read, add, write - two threads can read the same value before either writes. Use synchronized, an atomic compare-and-set (AtomicInteger), or per-thread counters merged at the end.",
            },
            {
                "q": "What does synchronized actually guarantee?",
                "a": "Mutual exclusion (one thread in the monitor at a time), happens-before visibility (unlock before a later lock), and reentrancy. It does not make the guarded object immutable or prevent deadlock. An instance method locks `this`; a static method locks the Class object - two different monitors.",
            },
            {
                "q": "Why is a volatile flag a good way to stop a thread?",
                "a": "Because a flag is a single read or write, exactly what volatile handles, and the loop observes it without a lock. For blocking calls prefer interrupt(): sleep and wait throw InterruptedException. Never use Thread.stop - it can leave shared state inconsistent.",
            },
            {
                "q": "What is a deadlock and how do you diagnose one?",
                "a": "Two threads each hold a lock the other wants, so neither can proceed. Take a jstack thread dump: it prints 'Found one Java-level deadlock' with the owning threads and the locks. Prevent it with a global lock order, by avoiding nested locks, or with tryLock and a timeout.",
            },
            {
                "q": "Why use ConcurrentHashMap instead of synchronizing a HashMap?",
                "a": "ConcurrentHashMap allows concurrent reads and writes with finer-grained control and offers atomic compound operations such as putIfAbsent and compute. A synchronized map takes one lock for every operation, and iteration still needs external synchronisation. ConcurrentHashMap also rejects null keys and values.",
            },
        ],
        "spoken_answer": (
            "Java threads share the heap but each has its own stack, so thread safety is about shared "
            "fields. The memory model gives visibility through happens-before: program order, monitor "
            "unlock to lock, volatile write to read, start and join. synchronized gives mutual exclusion "
            "plus those edges; volatile gives only the edges. That is why a volatile counter still loses "
            "updates: count++ is read, add, write, and two threads can interleave. I fix compound actions "
            "with a lock, an atomic, or per-thread values, and I prefer immutable state because it needs no "
            "coordination. I debug these with a stress test and a thread dump, not by guessing."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py checks is_running() at line 608, then the background job sets _run_state under _run_lock. What race remains?",
                "a": "A check-then-act race: two POSTs can both see running=False before either job sets it, so two daily runs start. The lock makes the flag update atomic, not the check plus update. The fix is to set the flag under the lock at request time (compare-and-set), or to serialise starts through a single owner such as a queue or a database row. The existing lock also only guards this process - a second worker has its own copy of _run_state.",
            },
            {
                "q": "app/coach/routes.py:168-171 checks out_of_sync() before and inside _seed_lock. Why twice?",
                "a": "That is double-checked locking: the outer check avoids taking the lock on every request, and the inner check is required because another thread may have seeded while this one waited for the lock. Without the second check, both threads would run seed_all. It also relies on seed_all being idempotent, which is the safety net if the check is still imperfect.",
            },
            {
                "q": "app/server.py runs uvicorn in a daemon thread and stop() sets should_exit then joins. What do start and join give you?",
                "a": "start() publishes the new thread and its initial state; join() establishes happens-before with the thread's termination, so after stop() returns the server is really down and the port can be reused. The daemon flag means the interpreter may exit with the thread still alive, but stop() still asks for a clean shutdown instead of relying on that.",
            },
            {
                "q": "app/db/base.py sets check_same_thread=False for SQLite. What does that change, and what does it not?",
                "a": "It lets one SQLite connection be used from several threads instead of raising immediately. SQLite still serialises writers - one write transaction at a time - so WAL (readers proceed during a write) and busy_timeout (wait instead of failing at once) are what keep concurrent requests from erroring. It does not make an application-level read-modify-write atomic: that still needs a transaction or a lock.",
            },
            {
                "q": "app/pipeline.py commits at step boundaries. Why does transaction scope matter for concurrency?",
                "a": "A long transaction holds SQLite's write lock and blocks the dashboard and other writers, so committing per step releases it. It also bounds the work lost on a crash. The cost is that the whole run is no longer atomic: a failed later step leaves earlier commits in place, which is why each step must be idempotent or resumable.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a third worker and predict the racy result before running. "
            "Then remove the yield inside the locked version and explain why the final counter is unchanged "
            "but the 'blocked on monitor' line disappears. Finally, replace the lock with a compare-and-set "
            "counter and confirm the result is 2 without blocking."
        ),
        "common_errors": [
            "Thinking volatile makes i++ atomic.",
            "Guarding the write but not the read.",
            "Holding a lock while doing I/O or calling user code.",
            "Using a non-thread-safe collection across threads.",
            "Blaming the database for a counter mismatch caused by a lost update.",
        ],
        "modifications": [
            "Add a third worker and compare the racy total with the locked total.",
            "Replace the lock with an atomic compare-and-set counter and re-run.",
            "Make the counter immutable: each worker returns its own count and the driver sums them.",
        ],
        "challenge": (
            "Implement a bounded producer/consumer with a condition variable (Java's wait/notify, or a "
            "Queue plus Condition) and prove with the deterministic scheduler that no item is lost, none is "
            "consumed twice and no worker spins forever."
        ),
        "interview": [
            {"q": "Why is count++ unsafe even when count is volatile?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does synchronized guarantee beyond mutual exclusion?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you stop a worker thread cleanly?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-interfaces": {
        "depth": "full",
        "intro": (
            "In one sentence: an interface is a contract a class can implement many times over, an "
            "abstract class is a partial implementation a class can extend only once - and default "
            "methods were added so interfaces could evolve without breaking implementers. This lesson "
            "builds a template method and a diamond, and shows where Python's MRO differs from Java's rules."
        ),
        "what": (
            "An interface declares a capability: abstract methods, constants, and since Java 8 default and "
            "static methods (private ones since 9). It has no instance fields and no constructor. A class "
            "can implement many interfaces. An abstract class can hold state, a constructor, and a mix of "
            "abstract and concrete methods; a class extends exactly one. A default method supplies an "
            "implementation that implementers inherit unless they override it; when two interfaces "
            "conflict, the class must override, and `X.super.method()` selects one explicitly."
        ),
        "why": (
            "The two exist for different reasons. Interfaces decouple a caller from an implementation and "
            "let unrelated classes share a type - a repository interface, a listener, a functional "
            "interface for a lambda. Abstract classes share a skeleton and state - a template method that "
            "fixes the algorithm and leaves hooks. Default methods solved a real problem: adding a method "
            "to a published interface used to break every implementer, so library authors could evolve "
            "Collection only because of defaults. Choosing wrongly either loses the ability to implement "
            "another type or drags unrelated classes into an inheritance hierarchy."
        ),
        "where": [
            "Repository and service contracts in Spring",
            "Listener and callback interfaces",
            "Functional interfaces such as Runnable, Comparator and Function",
            "An abstract base for HTTP handlers with shared request logic",
            "Sealed hierarchies of domain events",
            "Test doubles that implement the same interface as the real dependency",
        ],
        "how": [
            "Declare the capability in an interface; implementers must provide every abstract method.",
            "A default method provides an implementation; a class inherits it unless it overrides.",
            "With two unrelated defaults the compiler forces an override; `X.super.m()` picks one.",
            "If one interface extends the other, the more specific default wins - the 'class wins, then most specific interface' rule.",
            "An abstract class adds state and a constructor and can define a template method that calls abstract hooks.",
            "A class extends at most one class but implements any number of interfaces: type inheritance is multiple, implementation inheritance is single.",
            "A functional interface has exactly one abstract method, so a lambda or method reference can implement it.",
            "Program to the interface at call sites; instantiate the concrete class at the edge (dependency injection does this for you).",
        ],
        "tradeoffs": [
            "Interface: multiple inheritance of type, no state, excellent for decoupling; cannot share state.",
            "Abstract class: shares code and state, but uses the single inheritance slot and couples the subclass to the parent's evolution (the fragile base class problem).",
            "Default methods let APIs evolve, but add diamond-resolution complexity and can hide a missing implementation.",
            "Template method enforces an order but inheritance is rigid; composition with a strategy is more flexible and easier to test.",
            "Constants in interfaces leak into every implementer; an enum or a final class is cleaner.",
            "Fat interfaces force implementers to stub methods they do not need; split them by capability (interface segregation).",
            "A class hierarchy is discoverable; a web of tiny interfaces is decoupled but harder to follow.",
        ],
        "architecture": [
            "interface: a method table plus constants; default methods since Java 8",
            "class: one superclass chain plus every implemented interface",
            "dispatch: invokeinterface for interface calls, invokevirtual for class methods",
            "default conflict: class wins over interface; the most specific interface wins; otherwise an explicit override",
            "functional interface: one abstract method -> a lambda or method reference",
        ],
        "worked_example": (
            "In the demo, Report is abstract: it has rows, a constructor and render(), which calls the two "
            "abstract hooks header() and format(). CsvReport and MarkdownReport supply only those hooks and "
            "share the algorithm. Greeter and Named both define greet(); Both(Greeter, Named) resolves to "
            "Greeter because Python's C3 MRO is Both, Greeter, Named, object. Java would refuse to compile "
            "the same diamond and demand an override. Explicit calls both implementations, the analogue of "
            "Greeter.super.greet() plus Named.super.greet(). Finally AdHoc has the right shape but no "
            "inheritance at all: Python's duck typing accepts it, while Java would need it to implement the "
            "interface nominally."
        ),
        "skeleton": """from abc import ABC, abstractmethod

class Report(ABC):
    # TODO: state (rows), a constructor and a template method render()
    # TODO: abstract hooks header() and format(row)
    ...

class Greeter:
    # TODO: a default method greet()
    ...

class Named:
    # TODO: the same method name with a different message
    ...

class Both(Greeter, Named):
    # TODO: what does Python resolve, and what would Java do?
    ...

# TODO: a duck-typed class that never inherits Report
""",
        "implementation": """from abc import ABC, abstractmethod


class Report(ABC):
    # Abstract class: state, a constructor and a template method.
    def __init__(self, rows):
        self.rows = rows

    def render(self):
        lines = [self.header()]
        lines.extend(self.format(row) for row in self.rows)
        return "\\n".join(lines)

    @abstractmethod
    def header(self):
        ...

    @abstractmethod
    def format(self, row):
        ...


class CsvReport(Report):
    def header(self):
        return "name,score"

    def format(self, row):
        return f"{row[0]},{row[1]}"


class MarkdownReport(Report):
    def header(self):
        return "| name | score |"

    def format(self, row):
        return f"| {row[0]} | {row[1]} |"


rows = [("ada", 10), ("bob", 7)]

try:
    Report(rows)
except TypeError:
    print("abstract class instantiation: TypeError")

print("csv:")
print(CsvReport(rows).render())
print("markdown:")
print(MarkdownReport(rows).render())


class Greeter:
    def greet(self):
        return "hello from Greeter"


class Named:
    def greet(self):
        return "hello from Named"


class Both(Greeter, Named):
    pass


print("diamond MRO:", [cls.__name__ for cls in Both.__mro__])
print("Both.greet:", Both().greet())


class Explicit(Greeter, Named):
    def greet(self):
        return Greeter.greet(self) + " + " + Named.greet(self)


print("explicit:", Explicit().greet())


class Polite(Greeter):
    def greet(self):
        return super().greet() + ", please"


print("default via super:", Polite().greet())


class AdHoc:
    # Never inherits Report; it only matches its shape.
    def __init__(self, rows):
        self.rows = rows

    def header(self):
        return "adhoc"

    def format(self, row):
        return f"{row[0]}={row[1]}"


def render(report):
    return "\\n".join([report.header()] + [report.format(row) for row in report.rows])


print("duck typed:")
print(render(AdHoc(rows)))
""",
        "line_notes": [
            "`@abstractmethod` moves the error to instantiation; Java would enforce the same at compile time.",
            "`render` is a template method: it fixes the algorithm and calls the hooks a subclass must supply.",
            "`Both(Greeter, Named)` resolves greet to Greeter because the MRO is Both, Greeter, Named, object - Java's rule is different: ambiguous defaults are a compile error.",
            "`Greeter.greet(self)` is the analogue of `Greeter.super.greet()`; Python makes the choice explicit by naming the class.",
            "`super()` in Polite walks the MRO - the analogue of a default method calling a more specific one, but with Python's resolution rules.",
            "`AdHoc` never inherits Report, yet `render(AdHoc(...))` works: structural duck typing where Java would require a nominal `implements`.",
        ],
        "expected_output": """abstract class instantiation: TypeError
csv:
name,score
ada,10
bob,7
markdown:
| name | score |
| ada | 10 |
| bob | 7 |
diamond MRO: ['Both', 'Greeter', 'Named', 'object']
Both.greet: hello from Greeter
explicit: hello from Greeter + hello from Named
default via super: hello from Greeter, please
duck typed:
adhoc
ada=10
bob=7""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service class implements two interfaces that both gained a default `close()` in an upgrade; "
            "the build now fails with 'inherits unrelated defaults for close()'. That is the diamond rule "
            "working: the compiler will not guess. Diagnose by reading the full error - it names both "
            "interfaces - and decide what the class should do: override close() and call one with "
            "`First.super.close()`, call both in a defined order, or delegate to a field. Never delete one "
            "interface just to silence the compiler; that changes the type. A second classic: an abstract "
            "class was chosen for a mixin, the subclass now cannot extend the real base - fix by making the "
            "mixin an interface with a default method, or by composing instead. After the fix, add a test "
            "that calls close() once and asserts the effect happened exactly once."
        ),
        "followups": [
            {
                "q": "When do you choose an interface over an abstract class?",
                "a": "Choose an interface when you are describing a capability, expect several unrelated implementations, or need multiple inheritance of type. Choose an abstract class when implementations share state and a skeleton, such as a template method. Both is normal: a small interface for the contract plus an abstract base with the shared code.",
            },
            {
                "q": "What are the diamond rules for default methods?",
                "a": "A class method always wins over a default. Otherwise the most specific interface wins: if B extends A, B's default beats A's. If two unrelated interfaces both provide a default, the class must override it and can call one explicitly with InterfaceName.super.method().",
            },
            {
                "q": "Can an interface have state?",
                "a": "Only constants: fields are implicitly public static final. There are no instance fields and no constructors. If you need per-object state, that is an abstract class (or a field in the implementing class).",
            },
            {
                "q": "Why were default methods added, and what is the cost?",
                "a": "To evolve published interfaces without breaking existing implementers - Java 8 could add forEach to Iterable precisely because of defaults, and they also enable lambdas on functional interfaces. The costs are diamond conflicts, a subtler API, and the risk that a default silently masks an implementation that should have been supplied.",
            },
            {
                "q": "What is a functional interface?",
                "a": "An interface with exactly one abstract method, so a lambda or method reference can implement it - Runnable, Comparator, Function. Default and static methods do not count. @FunctionalInterface makes the compiler check the shape, which is worth adding because a second abstract method breaks every lambda silently otherwise.",
            },
        ],
        "spoken_answer": (
            "Interfaces and abstract classes answer different questions. An interface is a contract - what "
            "an object can do - and a class can implement many, which is multiple inheritance of type. An "
            "abstract class is a partial implementation - shared state, a constructor, a template method - "
            "and a class can extend only one. Default methods were added so interfaces could evolve without "
            "breaking implementers, at the price of diamond rules: a class wins, then the most specific "
            "interface, otherwise you must override and pick with X.super. I use interfaces for the type at "
            "the call site, an abstract base when subclasses share a skeleton, and composition when "
            "inheritance would just be for reuse. In Python the same ideas appear as ABCs, mixins and duck "
            "typing, but the MRO silently resolves diamonds that Java would reject."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py SourceAdapter.fetch raises NotImplementedError while collect() is concrete. Why is that an abstract class rather than a pure interface?",
                "a": "Because it mixes a contract with shared implementation and state: __init__ stores settings, an HttpClient and notes, and collect() is a template method that dedupes and filters. In Java terms you would write interface Fetcher { List<RawJob> fetch(); } and abstract class SourceAdapter implements Fetcher with collect(). Python keeps the class instantiable and dependency-free instead of using ABC, so a broken subclass fails at call time rather than construction.",
            },
            {
                "q": "feeds.py defines seven SourceAdapter subclasses, each overriding only fetch(). What does that show about the contract?",
                "a": "That the base owns the algorithm and the subclasses own one capability. Every adapter inherits dedupe and validation from collect() and cannot forget them; it only has to produce raw jobs. The cost is that a missing fetch is not caught until it is called - the argument for @abstractmethod or a Protocol if you want earlier failure.",
            },
            {
                "q": "app/discovery/base.py HttpClient implements __enter__ and __exit__. Is that an interface or RAII?",
                "a": "Both in shape: it is Python's context-manager protocol (structural), and it is resource-ownership (RAII) because __exit__ closes the client. Java would express the contract nominally with AutoCloseable and try-with-resources. Python accepts any class with those two methods, which is duck typing - the same flexibility that makes the SourceAdapter hierarchy a convention rather than a compiler-checked contract.",
            },
            {
                "q": "app/db/base.py get_session is a generator dependency with try/finally. How is that a template method?",
                "a": "The framework calls it, receives the yielded session, and resumes it after the request: the finally is the exit hook. It fixes commit on success, rollback on error and close always, while the route supplies whatever work happens in between. That is exactly an abstract class template method with the request as the hook - except the hook is a function parameter, not a subclass.",
            },
            {
                "q": "Why might seven subclasses sharing one SourceAdapter base become a problem in Java that Python hides?",
                "a": "The fragile base class problem: a change to collect() or to a protected field affects every adapter, and the single extends slot is consumed. Java forces that trade-off to be visible at compile time; Python's multiple inheritance and monkeypatching make it easier to paper over. Composition - a shared FeedCollector plus small fetchers - is usually the better answer once the hierarchy grows.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then give Both its own greet() that calls only Named.greet(self) and "
            "explain what the MRO would have done without the override. Then delete @abstractmethod from "
            "header and show that Report becomes instantiable, and what fails later instead. Finally, "
            "convert Report to an interface plus a free function and compare the call sites."
        ),
        "common_errors": [
            "Believing interfaces cannot have any implementation (default and static methods exist since Java 8).",
            "Using an abstract class for a capability, then losing the extends slot.",
            "Forgetting to override a conflicting default and blaming the compiler.",
            "Putting mutable state in an interface via constants.",
            "Confusing Python's MRO resolution with Java's compile-time diamond error.",
        ],
        "modifications": [
            "Add a third interface with a greet() default and watch Python resolve while Java would not compile.",
            "Make Report a Protocol and check what mypy would accept that Java would not.",
            "Replace the Report hierarchy with composition: a Formatter passed to one Report class.",
        ],
        "challenge": (
            "Design a small plugin system: an interface for the capability, an abstract base for shared "
            "boilerplate, and a registry. Then justify every interface-versus-abstract-class choice in one "
            "sentence each, and write a test that proves a plugin missing a hook fails loudly."
        ),
        "interview": [
            {"q": "Interface or abstract class - how do you decide?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How are conflicting default methods resolved?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why were default methods added to Java 8?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-types": {
        "depth": "full",
        "intro": (
            "In one sentence: JavaScript converts values to booleans, numbers or strings at the edges of "
            "operators - and `+` is the only arithmetic operator that may concatenate - so `===` plus "
            "explicit conversion at boundaries is the predictable default. This lesson implements the "
            "abstract operations ToPrimitive, ToNumber, ToString and loose equality, then runs the classic "
            "surprises through them."
        ),
        "what": (
            "JavaScript is dynamically typed. There are seven primitive types - string, number, bigint, "
            "boolean, symbol, undefined and null - and everything else is an object. Operators do not "
            "refuse mismatched operands; they coerce them with abstract operations (ToPrimitive, ToNumber, "
            "ToString, ToBoolean). `==` applies the coercion algorithm, `===` requires the same type first. "
            "`+` is overloaded: after ToPrimitive, if either operand is a string it concatenates, otherwise "
            "it adds numbers. `-`, `*` and `/` always convert to number. `typeof` inspects a value, but "
            "returns 'object' for null and does not separate arrays from objects."
        ),
        "why": (
            "Most 'JavaScript is weird' bugs are coercion at a boundary: form values are always strings, "
            "JSON has numbers, and a total becomes \"510\" instead of 15 when one operand is a string. "
            "`0 == ''` treats a real zero as missing, `NaN !== NaN` breaks naive comparisons, and "
            "[10, 9, 1].sort() sorts lexicographically. Knowing the algorithm turns each surprise into a "
            "predictable rule, and makes strict equality plus explicit conversion a deliberate choice "
            "instead of a style habit."
        ),
        "where": [
            "Form and query-string input, which is always a string",
            "API payloads validated at the boundary",
            "Totals and prices computed from mixed JSON values",
            "Sorting numbers with the default comparator",
            "Truthiness checks for optional configuration",
            "Comparing null-or-undefined fields from a database",
        ],
        "how": [
            "Every value has a type: a primitive or an object.",
            "ToBoolean: only false, 0, -0, 0n, \"\", null, undefined and NaN are falsy; [] and \"0\" are truthy.",
            "ToPrimitive: objects are asked for a primitive via valueOf, then toString (arrays join with commas; plain objects give \"[object Object]\").",
            "ToNumber: \"\" and whitespace become 0, null becomes 0, undefined becomes NaN, an invalid numeric string becomes NaN, arrays go through ToPrimitive.",
            "ToString: numbers have edge cases (NaN, Infinity, -0 becomes \"0\"); arrays join; objects give \"[object Object]\".",
            "`+`: ToPrimitive both operands; if either result is a string, concatenate; otherwise add as numbers.",
            "`==`: null and undefined equal only each other; booleans and strings convert to numbers; an object against a primitive converts the object.",
            "`===`: compare type, then value; objects by reference; NaN is equal to nothing.",
            "Convert once at the boundary (Number(value)) and keep the core of the program consistently typed.",
        ],
        "tradeoffs": [
            "Strict equality is predictable but needs an explicit null check instead of `x == null`.",
            "Coercion is concise in throwaway scripts and hides type errors in real code.",
            "Number() is strict (whole string must be numeric); parseInt is lenient (stops at the first invalid character).",
            "TypeScript catches type mistakes at compile time, but the types are erased at runtime - validate anyway.",
            "`x == null` is the one widely accepted loose comparison: it accepts null or undefined in one test.",
            "Truthiness tests conflate 0, \"\" and missing; `value == null` or Number.isFinite is more precise.",
            "Implicit concatenation is convenient for display strings and dangerous for arithmetic.",
        ],
        "architecture": [
            "value -> type: one of the primitives, or object",
            "operator -> abstract operation(s) -> coerced operands -> result",
            "ToPrimitive: hint-dependent, valueOf then toString (Date is the exception)",
            "conversion families: ToBoolean, ToNumber, ToString",
            "== algorithm: the type pair decides which side converts",
            "===: no conversion, type first, then value or reference",
        ],
        "worked_example": (
            "`[] + {}`: [] becomes \"\", {} becomes \"[object Object]\", one string operand is enough, so the "
            "result is \"[object Object]\". `0 == \"\"`: the string converts to 0, so it is true, while "
            "`0 === \"\"` is false because the types differ. `[1] == 1`: [1] becomes \"1\", then 1, so true. "
            "`null == 0` is false despite both looking empty: null only equals undefined. The demo prints "
            "each of these from the implemented algorithm, so the surprises are derived, not memorised."
        ),
        "skeleton": """# TODO: implement typeof
# TODO: implement to_boolean, to_number, to_string, to_primitive
# TODO: implement js_add (string concatenation vs numeric addition)
# TODO: implement strict_equal and loose_equal
# TODO: print the classic surprises and explain each one
""",
        "implementation": """class Undefined:
    def __repr__(self):
        return "undefined"


UNDEFINED = Undefined()


def js_typeof(value):
    if value is UNDEFINED:
        return "undefined"
    if value is None:
        return "object"          # the historical typeof null bug
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    return "object"


def to_boolean(value):
    if value is UNDEFINED or value is None:
        return False
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return not (value == 0 or value != value)     # 0, -0 and NaN are falsy
    if isinstance(value, str):
        return value != ""
    return True                                      # every object is truthy


def to_primitive(value):
    if isinstance(value, list):
        return ",".join(to_string(item) for item in value)
    if isinstance(value, dict):
        return "[object Object]"
    return value


def to_number(value):
    # A simplified ToNumber: decimal strings only (no hex, binary or Infinity).
    if value is UNDEFINED:
        return float("nan")
    if value is None:
        return 0
    if isinstance(value, bool):
        return 1 if value else 0
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        text = value.strip()
        if text == "":
            return 0
        try:
            return int(text)
        except ValueError:
            try:
                return float(text)
            except ValueError:
                return float("nan")
    return to_number(to_primitive(value))


def to_string(value):
    if value is UNDEFINED:
        return "undefined"
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        if value != value:
            return "NaN"
        if value == float("inf"):
            return "Infinity"
        if value == float("-inf"):
            return "-Infinity"
        if value == int(value):
            return str(int(value))
        return str(value)
    if isinstance(value, str):
        return value
    return to_string(to_primitive(value))


def js_add(left, right):
    a, b = to_primitive(left), to_primitive(right)
    if isinstance(a, str) or isinstance(b, str):
        return to_string(a) + to_string(b)
    return to_number(a) + to_number(b)


def strict_equal(left, right):
    left_type, right_type = js_typeof(left), js_typeof(right)
    if left_type != right_type:
        return False
    if left_type == "number" and (left != left or right != right):
        return False
    if left_type == "object":
        return left is right
    return left == right


def loose_equal(left, right):
    if left is None and right is None:
        return True
    if left is UNDEFINED and right is UNDEFINED:
        return True
    if (left is None and right is UNDEFINED) or (left is UNDEFINED and right is None):
        return True
    if left is None or left is UNDEFINED or right is None or right is UNDEFINED:
        return False
    if isinstance(left, bool):
        return loose_equal(to_number(left), right)
    if isinstance(right, bool):
        return loose_equal(left, to_number(right))
    if isinstance(left, (int, float)) and isinstance(right, str):
        return loose_equal(left, to_number(right))
    if isinstance(left, str) and isinstance(right, (int, float)):
        return loose_equal(to_number(left), right)
    if isinstance(left, (list, dict)) and not isinstance(right, (list, dict)):
        return loose_equal(to_primitive(left), right)
    if isinstance(right, (list, dict)) and not isinstance(left, (list, dict)):
        return loose_equal(left, to_primitive(right))
    return strict_equal(left, right)


print("typeof null:", js_typeof(None))
print("typeof undefined:", js_typeof(UNDEFINED))
print("truthy [] and '0', falsy 0 and '':", to_boolean([]), to_boolean("0"), to_boolean(0), to_boolean(""))
print("'5' + 2 =", js_add("5", 2))
print("1 + 2 =", js_add(1, 2))
print("[] + {} =", js_add({}, []))
print("'12px' as a number:", to_string(to_number("12px")))
print("' 12 ' as a number:", to_string(to_number(" 12 ")))
print("null == undefined:", loose_equal(None, UNDEFINED))
print("null == 0:", loose_equal(None, 0))
print("0 == '' :", loose_equal(0, ""))
print("0 === '':", strict_equal(0, ""))
print("[] == false:", loose_equal([], False))
print("[1] == 1:", loose_equal([1], 1))
print("NaN == NaN:", loose_equal(float("nan"), float("nan")))
""",
        "line_notes": [
            "`js_typeof` returns 'object' for null because the spec says so - a historical tag, not because null is an object.",
            "`to_boolean` is the falsy list in code: [] and '0' are truthy, which surprises people.",
            "`to_primitive` on an array is join(','): [] becomes '' and [1] becomes '1'.",
            "`js_add` decides after ToPrimitive - one string operand is enough to concatenate.",
            "`strict_equal` compares type first, so 0 and '' never match: the default you want.",
            "`loose_equal` handles null/undefined first, then booleans, then strings and numbers, then objects to primitives - the spec order.",
            "`to_number` is deliberately a subset: decimal strings only, so the lesson never claims hex or Infinity without showing them.",
        ],
        "expected_output": """typeof null: object
typeof undefined: undefined
truthy [] and '0', falsy 0 and '': True True False False
'5' + 2 = 52
1 + 2 = 3
[] + {} = [object Object]
'12px' as a number: NaN
' 12 ' as a number: 12
null == undefined: True
null == 0: False
0 == '' : True
0 === '': False
[] == false: True
[1] == 1: True
NaN == NaN: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A cart total shows '510' instead of 15. The price and quantity come from input fields, so they "
            "are strings: '5' + 10 concatenates to '510', and every later addition keeps concatenating. "
            "Diagnose with typeof at the point of use - not by reading the template - and log the operands. "
            "Fix it at the boundary: const price = Number(input.value), const quantity = Number(qty.value), "
            "then validate with Number.isFinite before using them. Do not sprinkle Number() at every "
            "operator; convert once where data enters and keep the core typed. Two related symptoms: "
            "[10, 9, 1].sort() returns [1, 10, 9] because the default comparator compares strings - pass "
            "(a, b) => a - b; and `if (!value)` treats a legitimate 0 as missing - use value == null for "
            "absence. Add a test with a zero-priced item so the falsy-zero bug cannot return."
        ),
        "followups": [
            {
                "q": "Why does typeof null return \"object\"?",
                "a": "Because the first implementation represented values with a type tag and null used the tag for a null pointer, which read back as object. Fixing it would break existing code, so the spec kept it. Check null explicitly with value === null instead of trusting typeof.",
            },
            {
                "q": "When is == acceptable?",
                "a": "For `x == null`, which is true for both null and undefined and is a compact absence check. Everywhere else prefer === and convert explicitly, because the loose algorithm has many special cases (0 == '', [] == false) that hide real type errors.",
            },
            {
                "q": "Why is NaN !== NaN, and how do you test for it?",
                "a": "IEEE 754 defines NaN as unordered: it compares unequal to everything, including itself, and that propagates through == and ===. Use Number.isNaN(value), which checks the number type without coercing - the global isNaN first converts its argument, so isNaN(\"abc\") is true for a string.",
            },
            {
                "q": "What are the falsy values?",
                "a": "false, 0, -0, 0n, \"\", null, undefined and NaN. Everything else is truthy, including \"0\", \"false\", [] and {} - the last two are the usual source of truthiness bugs.",
            },
            {
                "q": "How do you convert values safely?",
                "a": "Number(value) for a whole numeric string (and it rejects '12px'), parseInt(text, 10) when you want a numeric prefix, String(value) for display, Boolean(value) for truthiness. Validate the result with Number.isFinite, and convert at the boundary so the rest of the code keeps one type.",
            },
        ],
        "spoken_answer": (
            "JavaScript coerces operands instead of rejecting them. `+` first converts both sides to a "
            "primitive, then concatenates if either is a string, otherwise adds numbers; the other "
            "arithmetic operators always produce numbers. Equality has two algorithms: `==` converts by a "
            "fixed rule, while `===` compares type then value. The falsy set is exactly false, 0, -0, 0n, "
            "empty string, null, undefined and NaN, so [] and '0' are truthy. I default to ===, convert "
            "explicitly where data enters the program, and validate numbers with Number.isFinite. When "
            "something looks weird I ask which abstract operation ran and what type each operand had."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js:7 does parseInt(node.getAttribute(\"data-countdown\"), 10) and then guards with Number.isFinite. Why both?",
                "a": "getAttribute returns a string or null; parseInt parses a numeric prefix and returns NaN for a missing attribute. The guard rejects NaN (and Infinity) before `remaining <= 0` and the arithmetic, otherwise the countdown would render 'NaN:NaN'. The radix 10 also prevents surprises with leading zeros or '0x' prefixes.",
            },
            {
                "q": "coach.js:19 uses remaining -= 1. What would remaining += 1 do differently?",
                "a": "`-=` always converts to number, so remaining decreases. `+=` is the overloaded operator: if remaining were still a string, '60' + 1 would be '601' and the countdown would never end. That single line is the whole string-versus-number rule, which is why remaining is kept numeric after parseInt.",
            },
            {
                "q": "coach.js:56 builds target.value.trim().length + \" characters\". Is that a bug?",
                "a": "No - it is intentional display concatenation: a number plus a string produces a string. The trap is reusing the result for math later. The safer habit is to compute the number, then format: `${count} characters`, so the type change is explicit and visible.",
            },
            {
                "q": "app/api/static/app.js:6 reads target.getAttribute(\"data-copy\") and passes it straight to clipboard.writeText. What is the type, and why does it work?",
                "a": "getAttribute is typed string | null because an attribute may be absent. Here the click handler only matches elements with [data-copy], so the value exists at runtime and the DOM API accepts a string. A defensive version would check for null (or use value ?? \"\") instead of trusting the selector - TypeScript would flag it, but the JS file gets no check.",
            },
            {
                "q": "app.js:19 guards with `if (message && !window.confirm(message))`. What does that treat as missing?",
                "a": "Both null (no attribute) and the empty string, because both are falsy. For a confirm message that is fine - an empty prompt should be skipped. It would be wrong if \"\" were meaningful, which is the general hazard of truthiness; explicit `message !== null` distinguishes absence from an empty value.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make `to_number` also accept hex strings and re-check every printed "
            "line. Then add `[] == ![]` to the demo, derive it by hand from the algorithm, and see whether the "
            "output matches your prediction. Finally, replace `loose_equal` with `strict_equal` in the last "
            "three lines and explain each flip."
        ),
        "common_errors": [
            "Using + on a value that may be a string.",
            "Assuming typeof null or typeof [] tells you what you want.",
            "Comparing NaN with == or === and expecting true.",
            "Treating 0 or \"\" as missing with a truthiness check.",
            "Sorting numbers without a comparator.",
        ],
        "modifications": [
            "Add bigint-like handling for integer strings and see which conversions change.",
            "Implement Object.is and compare it with === on NaN and -0.",
            "Replace the array ToPrimitive with an explicit join change and re-run the [] + {} line.",
        ],
        "challenge": (
            "Implement a small type-checked boundary: a parse function that accepts unknown input, returns "
            "either a number or a descriptive error, and never returns NaN. Then prove with tests that '12', "
            "' 12 ', '12px', '', null and [] each get the right outcome."
        ),
        "interview": [
            {"q": "Why does 0 == '' evaluate to true?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between == and ===?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is typeof null 'object'?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-prototypes": {
        "depth": "full",
        "intro": (
            "In one sentence: property access walks from an object to its [[Prototype]] and onward until "
            "null, and `new` only wires an instance to a function's `.prototype` - so methods are shared, "
            "own properties shadow, and `class` is syntax over the same chain. This lesson implements the "
            "lookup, shadowing, for-in enumeration and the instanceof check, and contrasts it with Python's "
            "class MRO."
        ),
        "what": (
            "Every JavaScript object has an internal [[Prototype]] link, either null or another object. "
            "Property lookup checks the object's own properties, then its prototype, then that prototype's "
            "prototype, ending at null. Functions are objects with a public `.prototype` object that `new` "
            "uses as the [[Prototype]] of instances. `Object.create(proto)` builds a chain directly. Own "
            "properties shadow inherited ones; the `in` operator checks the whole chain; "
            "`Object.keys`/`hasOwnProperty` check only own properties; `for...in` enumerates own and "
            "inherited enumerable keys. `class` and `extends` desugar to this, with methods placed on the "
            "prototype as non-enumerable properties."
        ),
        "why": (
            "The prototype chain explains where methods actually live: every array does not carry map and "
            "filter, they come from Array.prototype. It explains monkeypatching, `this` inside inherited "
            "methods, `for...in` surprises and why changing a prototype affects existing instances. It is "
            "the classic interview distinction between `F.prototype` and `obj.__proto__`, and between "
            "`class` and \"real\" inheritance. Once you can sketch the chain, `instanceof`, mixins and "
            "`Object.create(null)` stop being trivia."
        ),
        "where": [
            "Array, String and DOM methods that every instance shares",
            "Class-based application code before and after ES6",
            "Libraries that extend or patch built-in prototypes",
            "Object.create(null) lookup tables",
            "Shared defaults that must not be copied per instance",
            "Framework objects where methods come from a chain of base classes",
        ],
        "how": [
            "Each object has a [[Prototype]]: another object or null.",
            "Lookup: own property first, then the prototype, recursively, then undefined.",
            "A function gets a `.prototype` object at creation; `new F()` creates an object whose [[Prototype]] is F.prototype.",
            "`new` runs F with the new object as `this` and returns it - unless F returns a non-null object, which wins.",
            "Assignment creates or updates an own property; it does not normally write through the chain (an inherited setter can run).",
            "Shadowing: an own property hides an inherited one with the same name.",
            "`in` walks the chain; hasOwnProperty and Object.keys do not.",
            "`for...in` enumerates own plus inherited enumerable keys, which is why arrays can pick up library additions.",
            "`instanceof C` walks the left operand's chain looking for C.prototype.",
            "`class` is sugar: prototype methods, non-enumerable, strict mode inside, `extends` wires both the constructor and the instance chain.",
        ],
        "tradeoffs": [
            "Prototype methods save memory by sharing, but the sharing is global - monkeypatching one prototype affects every object.",
            "Deep chains are powerful and slow to look up, and hard to debug; flat objects and composition are easier.",
            "`for...in` sees inherited keys; Object.keys is safer but own-enumerable only.",
            "`class` is readable but hides the mechanics; the prototype is still there when you debug.",
            "`Object.create(null)` has no inherited methods (safer as a dictionary) but also no hasOwnProperty - call Object.prototype.hasOwnProperty.call.",
            "Extending built-ins such as Array is fragile when methods return `this.constructor`; composition avoids it.",
            "`__proto__` is a legacy accessor with performance costs; use Object.getPrototypeOf/setPrototypeOf.",
        ],
        "architecture": [
            "object: own property table + [[Prototype]] pointer",
            "lookup: own -> prototype -> ... -> null",
            "function: a callable object with `.prototype` and its own [[Prototype]] = Function.prototype",
            "new F: create {}, set [[Prototype]] to F.prototype, call F, return the result or the object",
            "class: sugar over the same chain; methods non-enumerable",
            "instanceof: walk the left object's chain looking for the right constructor's .prototype",
        ],
        "worked_example": (
            "In the demo, rex has its own name, dog_proto has speak, and animal has eats, legs and speak. "
            "rex.get('speak') finds dog_proto's function first - shadowing - and the same function object is "
            "returned for every instance, proving methods are shared, not copied. for-in lists name, then "
            "speak, eats and legs by walking the chain, while Object.keys lists only name. Adding legs to "
            "animal after rex was created is visible immediately, because the chain is live. Setting speak "
            "on rex creates an own property that hides the prototype's version without changing it."
        ),
        "skeleton": """class ProtoObject:
    # TODO: a prototype link, an own property table
    # TODO: get(key) walks the chain, has(key) for the in operator
    # TODO: own_keys() and for_in_keys()
    ...

# TODO: build animal -> dog -> rex and show sharing, shadowing and for-in
# TODO: show that a later change to a prototype is visible to old instances
""",
        "implementation": """class Undefined:
    def __repr__(self):
        return "undefined"


UNDEFINED = Undefined()


class ProtoObject:
    def __init__(self, proto=None):
        self.proto = proto          # [[Prototype]]
        self.own = {}

    def set(self, key, value):
        self.own[key] = value       # assignment creates an own property
        return value

    def get(self, key):
        obj = self
        while obj is not None:
            if key in obj.own:
                return obj.own[key]
            obj = obj.proto
        return UNDEFINED

    def has(self, key):
        obj = self
        while obj is not None:
            if key in obj.own:
                return True
            obj = obj.proto
        return False

    def own_keys(self):
        return list(self.own)

    def for_in_keys(self):
        keys, seen = [], set()
        obj = self
        while obj is not None:
            for key in obj.own:
                if key not in seen:
                    seen.add(key)
                    keys.append(key)
            obj = obj.proto
        return keys

    def is_prototype_of(self, other):
        obj = other.proto
        while obj is not None:
            if obj is self:
                return True
            obj = obj.proto
        return False


def make(proto, **own):
    obj = ProtoObject(proto)
    for key, value in own.items():
        obj.set(key, value)
    return obj


animal = make(None, eats=True)
animal.set("speak", lambda self: f"{self.get('name')} makes a sound")
animal.set("legs", None)

dog_proto = make(animal)
dog_proto.set("speak", lambda self: f"{self.get('name')} barks")

rex = make(dog_proto, name="Rex")

print("rex.name =", rex.get("name"))
print("rex.eats =", rex.get("eats"))
print("missing =", rex.get("flies"))
print("rex.speak() =", rex.get("speak")(rex))
print("speak shared with prototype:", rex.get("speak") is dog_proto.get("speak"))
print("own keys:", rex.own_keys())
print("for...in:", rex.for_in_keys())
print("'eats' in rex:", rex.has("eats"))
print("animal is a prototype of rex:", animal.is_prototype_of(rex))

animal.set("legs", 4)
print("rex.legs after animal.legs = 4:", rex.get("legs"))

rex.set("speak", lambda self: f"{self.get('name')} whispers")
print("rex.speak() after own override:", rex.get("speak")(rex))
print("animal still has its own speak:", animal.get("speak")(make(animal, name="Cat")))
""",
        "line_notes": [
            "`proto` is the [[Prototype]] link; `own` is the property table - two separate things in the model, as in the spec.",
            "`get` is the lookup algorithm: check own, move up, return undefined at the end of the chain.",
            "`set` only touches the receiver's own properties - shadowing without mutating the prototype.",
            "`has` is the `in` operator: it deliberately walks the chain, unlike own_keys.",
            "`for_in_keys` deduplicates so a shadowed inherited key appears once.",
            "`is_prototype_of` is instanceof in disguise: walk the left object's chain looking for the right prototype.",
            "Adding legs to animal after rex exists is visible through rex: the chain stores references, not copies.",
        ],
        "expected_output": """rex.name = Rex
rex.eats = True
missing = undefined
rex.speak() = Rex barks
speak shared with prototype: True
own keys: ['name']
for...in: ['name', 'speak', 'eats', 'legs']
'eats' in rex: True
animal is a prototype of rex: True
rex.legs after animal.legs = 4: 4
rex.speak() after own override: Rex whispers
animal still has its own speak: Cat makes a sound""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Two carts share their items: `function Cart() {}; Cart.prototype.items = [];` then "
            "`new Cart()` twice. Adding an item to one cart shows it in both, because the array lives on the "
            "prototype and both instances inherit the same object. Diagnose by logging "
            "`first.items === second.items` - true - and the array contents after each push. Do not fix it by "
            "clearing the array at the end; that keeps the sharing. Fix it by initialising per instance in "
            "the constructor (`this.items = []`), or with a factory that returns a fresh object. A second "
            "classic symptom: `for (const key in array)` suddenly lists a `last` function because a library "
            "added Array.prototype.last - use for...of or Object.keys for arrays. After either fix, add a "
            "test that creates two instances and asserts their state is independent."
        ),
        "followups": [
            {
                "q": "What is the difference between F.prototype and obj.__proto__?",
                "a": "F.prototype is an ordinary object property on the constructor, used as the [[Prototype]] of objects created with new F. obj.__proto__ (a legacy accessor inherited from Object.prototype) exposes the object's own [[Prototype]]. For an instance, instance.__proto__ === F.prototype - they are linked but are different objects, and reassigning one does not automatically reassign the other.",
            },
            {
                "q": "What exactly does new do?",
                "a": "It creates a new object, sets its [[Prototype]] to F.prototype, calls F with that object as this, and returns the object - unless F returns a non-null object, which replaces it. That last rule explains why a constructor returning an object breaks the usual expectation, and why arrow functions (no prototype, no this) cannot be constructed.",
            },
            {
                "q": "Is class different from prototypes?",
                "a": "At runtime it is the same mechanism: methods live on the prototype (non-enumerable), `extends` wires the instance chain and the constructor chain, and `super` calls the parent. The differences are syntax and small semantics: class bodies are strict mode, methods are non-enumerable, and the class binding is not hoisted to a usable value (TDZ).",
            },
            {
                "q": "How does instanceof work?",
                "a": "It walks the left operand's [[Prototype]] chain looking for the right operand's `.prototype`. It checks the chain, not the constructor that actually created the object, so it can be fooled by reassigning prototypes - and Symbol.hasInstance lets a class customise it.",
            },
            {
                "q": "How do you create an object without a prototype, and why?",
                "a": "Object.create(null). The result inherits nothing - no toString, no hasOwnProperty - so it is a clean dictionary that cannot collide with Object.prototype keys such as 'constructor'. The cost is that you must call Object.prototype.hasOwnProperty.call(obj, key) or use Object.hasOwn when you need those methods.",
            },
        ],
        "spoken_answer": (
            "JavaScript inheritance is delegation: every object has an internal prototype link, and property "
            "lookup walks it until it finds the key or reaches null. A function's `.prototype` is the object "
            "that `new` assigns as the instance's prototype, so methods are shared instead of copied per "
            "object. Own properties shadow inherited ones; `in` and for...in see the chain, Object.keys and "
            "hasOwnProperty do not. `class` is syntax over exactly this mechanism. The practical rules: keep "
            "chains shallow, initialise mutable state per instance in the constructor, use Object.keys or "
            "for...of instead of for...in on arrays, and remember that mutating a prototype affects every "
            "existing instance."
        ),
        "project_drill": [
            {
                "q": "app/api/static/app.js:3 calls event.target.closest(\"[data-copy]\"). Where does closest come from?",
                "a": "Element.prototype. Every element inherits it through the chain - the element itself has no closest property. The same is true for getAttribute (Element.prototype) and textContent (an accessor on Node.prototype). That is why the DOM feels rich without each node being huge: the methods exist once, on prototypes.",
            },
            {
                "q": "coach.js:17 uses String(m).padStart(2, \"0\"). Why does a primitive string have a method?",
                "a": "Property lookup on a primitive auto-boxes it to the corresponding wrapper object, so padStart is found on String.prototype. The primitive is not an object, but the lookup is delegated to the wrapper's prototype - the same chain mechanism, one layer of magic. Number methods and array methods work the same way.",
            },
            {
                "q": "coach.js:6 calls forEach on the result of querySelectorAll. Is that Array.prototype.forEach?",
                "a": "No - it is NodeList.prototype.forEach. A NodeList is array-like but not an Array, so it has its own prototype with its own forEach. That distinction is why older browsers supported array forEach but not NodeList forEach, and why Array.from(nodeList) is a common conversion when you need array methods like map or filter.",
            },
            {
                "q": "app.js:27 checks `\"serviceWorker\" in navigator`. What does `in` do here that a property read would not?",
                "a": "`in` walks the prototype chain, so it detects the serviceWorker property inherited from Navigator.prototype, and it works even when the value is undefined or falsy. A truthiness check would fail if the property existed but was null; `navigator.serviceWorker !== undefined` is the closest alternative. The guard exists because the API is simply absent in non-supporting browsers.",
            },
            {
                "q": "Why does for...in over an array sometimes list extra keys, and what should you use instead?",
                "a": "for...in enumerates every enumerable property, including ones a library added to Array.prototype, and it iterates keys as strings. For arrays use for...of (values) or a classic index loop; for object property names use Object.keys when you want own keys only. In this repo, coach.js uses forEach over static NodeLists rather than for...in, which sidesteps the issue.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a method to animal after rex is created and confirm rex sees it. "
            "Then reassign rex.proto to a new object and explain why rex loses the old chain. Finally, convert "
            "the model to Python classes and show that rex.get would become attribute lookup, and where the "
            "two models differ (no own-property table, class MRO instead of a single chain)."
        ),
        "common_errors": [
            "Confusing F.prototype with the instance's [[Prototype]].",
            "Putting mutable state on a prototype.",
            "Using for...in on arrays or objects that inherit enumerable properties.",
            "Assuming class is not prototype-based.",
            "Extending built-in prototypes and breaking other code.",
        ],
        "modifications": [
            "Add a constructor-like factory that sets .constructor on the prototype and check instanceof.",
            "Build an Object.create(null)-style table and show which method calls now fail.",
            "Add a second prototype layer and measure how many lookups a missing key costs.",
        ],
        "challenge": (
            "Implement a minimal `class` desugaring: given a base prototype and a subclass with methods, "
            "produce the same prototype chain ES6 would, including constructor wiring and instanceof, and "
            "prove it with assertions on getPrototypeOf."
        ),
        "interview": [
            {"q": "Explain the prototype chain and property lookup.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does new actually do?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is ES6 class real inheritance or sugar?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-maps": {
        "depth": "full",
        "intro": (
            "In one sentence: a Go map is a hash table whose zero value is nil - readable, deletable, "
            "ranged over, but not writable - and its comma-ok form is how you tell a missing key from a "
            "stored zero. This lesson rebuilds those semantics in Python, including reference sharing and "
            "the nil write panic, then shows why iteration order is deliberately random."
        ),
        "what": (
            "A Go map is `map[K]V`, an unordered hash table from comparable keys to values. The zero value "
            "is nil: `len` is 0, reads return the zero value of V, `delete` is a no-op, `range` does nothing, "
            "but assignment panics with 'assignment to entry in nil map'. `v, ok := m[k]` reports whether the "
            "key is present, which matters because a stored zero and a missing key return the same v. Maps "
            "are reference types: assigning or passing one copies a header that points at the same table. "
            "Keys must be comparable (no slices, maps or functions). Iteration order is randomized by the "
            "runtime, and a map is not safe for concurrent use."
        ),
        "why": (
            "Maps are the default lookup structure in Go, and their sharp edges are exactly where bugs "
            "live. The nil write is a panic on an uninitialised field; the missing-versus-zero confusion "
            "silently treats a real 0 as absent; the shared header means a function can mutate the "
            "caller's map; a concurrent write is a fatal runtime error, not a recoverable panic. Knowing "
            "the zero value and comma-ok turns each of these from a mystery into a rule, and the random "
            "iteration order teaches you not to depend on something the language deliberately refuses to "
            "guarantee."
        ),
        "where": [
            "Caches and memo tables",
            "Word or event counters",
            "Sets: map[T]struct{}",
            "Adjacency lists for graphs",
            "Per-tenant or per-key configuration",
            "JSON-like lookups before decoding into a struct",
        ],
        "how": [
            "Create a map with `make(map[K]V)` or a literal; a declaration alone leaves it nil.",
            "Read `m[k]`: the value plus a second result that says whether the key exists.",
            "Write `m[k] = v`: it needs a non-nil table, otherwise the runtime panics.",
            "Delete `delete(m, k)`: safe even when the key or the map is nil.",
            "Range `for k, v := range m`: unordered, and the value is a copy.",
            "Assign or pass a map: the header is copied, so both names share the entries.",
            "Guard shared maps with a mutex (or sync.Map where its access pattern fits) - concurrent writes are fatal.",
            "Preallocate with `make(map[K]V, n)` when the size is known; maps grow but do not shrink.",
        ],
        "tradeoffs": [
            "Map vs slice: a linear scan over a small slice is faster and allocates less; maps win as n grows.",
            "Map vs struct: fixed fields belong in a struct - typed, cheaper and clearer; maps are for dynamic keys.",
            "sync.Mutex vs sync.Map: the mutex is general; sync.Map fits read-mostly or disjoint-key workloads.",
            "Value vs pointer values: struct values are copied on read, so mutate via `m[k] = v`; pointers share but escape.",
            "Preallocation saves growth but over-allocating wastes memory that a map never returns.",
            "Deleting keys does not shrink the table, so a long-lived cache can keep memory after its keys are gone.",
            "Sorting keys to get a stable order costs O(n log n) - the price of the runtime's deliberate randomness.",
        ],
        "architecture": [
            "map value: a header (pointer to the runtime table) - copying the map copies the header",
            "runtime table: count, hash seed, buckets; a bucket holds several key/value slots plus an overflow pointer",
            "lookup: hash(key) -> bucket -> compare keys -> value or zero",
            "nil map: the header is nil; reads return the zero value, writes panic",
            "comma-ok: the second result distinguishes absent from stored zero",
            "range: starts at a random bucket and offset, which is why order changes between runs",
        ],
        "worked_example": (
            "Counting ['go', 'map', 'go']: for 'go' the read returns (0, false), so 0 + 1 is stored; 'map' "
            "stores 1; the second 'go' reads (1, true) and stores 2. Reading a missing key afterwards returns "
            "(0, false) - the same 0 a stored zero would return, which is exactly why the ok flag exists. "
            "`alias := counts` copies the header, so `alias['rust'] = 1` appears in counts. A nil map prints "
            "length 0 and reads fine, but the first write raises the panic message, and a list used as a key "
            "is rejected just as a Go slice key would not compile."
        ),
        "skeleton": """class GoMap:
    # TODO: a zero value, and data=None for the nil map
    # TODO: get(key) -> (zero, ok); set(key, value) panics when nil
    # TODO: delete(key) no-op when nil; __len__
    ...

# TODO: show missing vs zero, alias sharing, nil read/write, range order
""",
        "implementation": """class GoMap:
    # A map[K]V: a header pointing at a hash table, or nil.
    def __init__(self, zero, data=None):
        self.zero = zero
        self.data = data            # None models the nil map

    @classmethod
    def make(cls, zero):
        return cls(zero, {})

    def get(self, key):
        if self.data is None or key not in self.data:
            return self.zero, False
        return self.data[key], True

    def set(self, key, value):
        if self.data is None:
            raise RuntimeError("assignment to entry in nil map")
        self.data[key] = value

    def delete(self, key):
        if self.data is not None:
            self.data.pop(key, None)

    def __len__(self):
        return 0 if self.data is None else len(self.data)

    def range(self):
        # Go randomises iteration order on purpose; sorted here for reproducibility.
        if self.data is None:
            return []
        return sorted(self.data.items(), key=lambda pair: str(pair[0]))


scores = GoMap.make(0)
scores.set("ada", 10)
scores.set("bob", 7)
print("len:", len(scores))
print("ada:", scores.get("ada"))
print("missing key:", scores.get("eve"))
scores.delete("eve")
print("len after deleting an absent key:", len(scores))

alias = scores
alias.set("ada", 11)
print("ada through the alias:", scores.get("ada"))

var_nil = GoMap(0)
print("nil map len:", len(var_nil))
print("read from nil map:", var_nil.get("x"))
var_nil.delete("x")
print("delete on nil map is fine, len:", len(var_nil))
try:
    var_nil.set("x", 1)
except RuntimeError as exc:
    print("write to nil map:", exc)

counts = GoMap.make(0)
for word in ["go", "map", "go"]:
    current, _ = counts.get(word)
    counts.set(word, current + 1)
print("range (sorted for the lesson):", counts.range())

grid = GoMap.make(None)
grid.set(("row", 3, 4), "wall")
print("struct key:", grid.get(("row", 3, 4)))

try:
    GoMap.make(0).set(["not", "comparable"], 1)
except TypeError as exc:
    print("slice key:", type(exc).__name__)
""",
        "line_notes": [
            "`data=None` is the nil map: length 0, reads return the zero value, delete is a no-op, and only `set` refuses.",
            "`get` returns the comma-ok pair, so a stored zero and an absent key are distinguishable.",
            "`alias = scores` copies the header (here, the same object), so writes through either name are visible in both.",
            "`set` is the only method that cares whether the map is nil - matching Go's panic on assignment.",
            "`range` sorts because Go deliberately randomises order; the lesson must be reproducible.",
            "Tuple keys are comparable like a Go struct; a list is rejected as a key just as a Go slice is not comparable.",
        ],
        "expected_output": """len: 2
ada: (10, True)
missing key: (0, False)
len after deleting an absent key: 2
ada through the alias: (11, True)
nil map len: 0
read from nil map: (0, False)
delete on nil map is fine, len: 0
write to nil map: assignment to entry in nil map
range (sorted for the lesson): [('go', 2), ('map', 1)]
struct key: ('wall', True)
slice key: TypeError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service panics at startup with 'assignment to entry in nil map'. The code declared "
            "`var cache map[string]int` as a struct field and wrote to it before any `make`. Diagnose from "
            "the stack trace: the line that writes is the panic site, but the bug is the missing "
            "initialisation - fix the constructor (or the field tag) with `cache: make(map[string]int)`. "
            "A second symptom is subtler: under load the process dies with 'concurrent map read and map "
            "write' or 'concurrent map writes'. That is a fatal runtime error, not a panic you can recover. "
            "Find the shared map, protect it with sync.RWMutex (or use sync.Map where appropriate), and "
            "prove it with `go test -race`. A third classic: `if m[k] == 0` treats a stored 0 as missing - "
            "use `v, ok := m[k]`. After each fix, run the race detector and a test that stores an explicit "
            "zero."
        ),
        "followups": [
            {
                "q": "Why can you read from a nil map but not write to it?",
                "a": "A read needs only the zero value of V and a length check, which works with no table. A write needs buckets to allocate into, so the runtime panics instead of silently dropping the value. That makes a nil map a usable empty read-only map and turns an uninitialised write into a loud failure.",
            },
            {
                "q": "Why is map iteration order random?",
                "a": "The runtime deliberately randomizes the start bucket and offset so programs cannot depend on an order that would change anyway with growth, hashing or the seed. If order matters, collect the keys into a slice and sort them - never assume insertion order.",
            },
            {
                "q": "Are maps passed by reference in Go?",
                "a": "The map value is a header pointing at the table, so copying it (assignment or a function argument) shares the entries. Mutations through any copy are visible everywhere. But reassigning one copy to a new map does not affect the other - it is a reference-like value, not a C++ reference.",
            },
            {
                "q": "How do you use a map as a set?",
                "a": "map[T]struct{}: the value carries no information and struct{} takes no space. Check membership with the comma-ok form, add with m[v] = struct{}{}, remove with delete. It is the idiomatic Go set.",
            },
            {
                "q": "How do you make a map safe for concurrent use?",
                "a": "Guard it with sync.Mutex or sync.RWMutex - the general answer. sync.Map is worth it for read-mostly caches or goroutines that touch disjoint keys, but it is not a drop-in replacement. Plain maps have no internal locking, and concurrent writes are a fatal runtime error.",
            },
        ],
        "spoken_answer": (
            "A Go map is a hash table with a useful zero value: nil. You can read from it - you get the "
            "zero value - range over it and delete from it, but writing panics, so you make it first. Reads "
            "come with a comma-ok pair that distinguishes a missing key from a stored zero, which is the "
            "subtle bug I watch for. Assignment copies a header, so two names share the same entries. "
            "Iteration order is intentionally random, so I sort keys whenever order matters. And plain maps "
            "are not safe for concurrent use, so shared ones get a mutex or sync.Map, verified with the race "
            "detector."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py keeps `_robots` as a dict and checks `if base not in self._robots` before reading it. Why not just `.get(base)`?",
                "a": "Because a stored None means 'fetched, there was no robots.txt, allow everything', which must be distinguished from 'not fetched yet'. `.get` returns None for both cases and would refetch forever or wrongly allow. That is exactly Go's comma-ok distinction: `parser, ok := m[base]` and then `if !ok { fetch }`.",
            },
            {
                "q": "collect() in the same file keeps a `seen` set while building the output list. What would it be in Go?",
                "a": "map[string]struct{} - a set keyed by the url hash, with membership via comma-ok and insertion by assigning struct{}{}. The set gives O(1) duplicate detection; the list preserves order, which a map cannot. The two structures together are the standard dedupe pattern.",
            },
            {
                "q": "TRACKING_PARAMS is a set tested for every query parameter. Why does that matter?",
                "a": "Membership in a hash set is average O(1), while scanning a list would be O(n) per parameter and O(n*m) per URL. It is the same choice as a Go map used as a set. The set is also the single source of truth for which parameters get stripped, which keeps canonicalize_url and any future code consistent.",
            },
            {
                "q": "app/api/routes.py keeps `_llm_cache` as a module-level dict. What are the map semantics, and what breaks with two workers?",
                "a": "Every request in one process sees the same header and entries - reference sharing, like goroutines sharing a map. With several worker processes each has its own copy, so the 'cache' is per process, not global, and a cold worker recomputes. The unsynchronised dict is also a race in Go terms; CPython's GIL makes single operations atomic but not a read-then-write pair.",
            },
            {
                "q": "Why does the lesson's range() sort instead of returning insertion order?",
                "a": "Because Go's order is deliberately random and the lesson must be reproducible. Python's dict would preserve insertion order and hide the very bug Go exposes - code that assumes an order the language never promised. A Go test that asserts range output without sorting is flaky by construction.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then store an explicit 0 in the counter map and show why `m[k] == 0` is "
            "ambiguous while comma-ok is not. Then make two GoMap objects share a backing dict, write through "
            "one, and explain the header model. Finally, replace the sorted range with a random shuffle and "
            "describe what a flaky test would look like."
        ),
        "common_errors": [
            "Writing to a nil map (a declared but unmade map).",
            "Treating a stored zero as a missing key.",
            "Assuming insertion order when ranging.",
            "Sharing a map across goroutines without a lock.",
            "Using a slice or map as a key (they are not comparable).",
        ],
        "modifications": [
            "Turn the counter into a set with struct-like empty values and show membership.",
            "Add a second alias to a nil map, initialise one, and check whether the other sees it.",
            "Replace the sorted range with sorting by value and compare the outputs.",
        ],
        "challenge": (
            "Implement a tiny concurrent-safe map with a mutex and a race test in the lesson's scheduler: "
            "two workers read-modify-write the same key, and prove that the locked version loses no "
            "increments while the unlocked one does."
        ),
        "interview": [
            {"q": "What happens when you write to a nil map?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you check whether a key exists?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is map iteration order random?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-move": {
        "depth": "full",
        "intro": (
            "In one sentence: `std::move` moves nothing - it casts an object to an rvalue reference so a "
            "move constructor can steal its resources and leave the source valid but unspecified. This "
            "lesson models that cast, the copy-versus-move overload, and the const surprise, then contrasts "
            "it with Python, where assignment only adds a reference and copying is always explicit."
        ),
        "what": (
            "Move semantics in C++ let a value transfer its resources instead of duplicating them. "
            "`std::move(x)` is `static_cast<T&&>(x)`: it changes the value category, nothing else. Overload "
            "resolution then prefers a move constructor or move assignment when the argument is an rvalue. "
            "A move constructor typically steals pointers or swaps handles and resets the source, which is "
            "left in a valid but unspecified state - safe to destroy or reassign, not to read. Copying "
            "duplicates, moving transfers. Python has no counterpart: assignment binds another name to the "
            "same object, lifetime is reference counting plus GC, and a copy happens only when you ask "
            "(copy.copy, copy.deepcopy, list(...))."
        ),
        "why": (
            "Moving is how C++ returns a million-element vector for the price of a pointer, how "
            "unique_ptr expresses sole ownership, and how vector reallocation stays cheap. Misunderstanding "
            "it produces three classic bugs: reading a moved-from object, `std::move` on a const object "
            "that silently copies, and `return std::move(local);` that disables return-value optimisation. "
            "Python's aliasing has the mirror-image bug: two names for one mutable object, so a mutation "
            "through one is a surprise in the other. Learning them together makes clear what each language "
            "automates and what it makes you write explicitly."
        ),
        "where": [
            "Returning large containers from functions",
            "Vector growth and reallocation",
            "unique_ptr and other move-only owners",
            "Sorting or swapping heavy objects",
            "Python APIs that hand back shared mutable state",
            "ORM attributes where in-place mutation is invisible",
        ],
        "how": [
            "Value categories: an lvalue has identity and cannot move implicitly; an rvalue (temporary, xvalue) can.",
            "Overload resolution picks T(T&&) for rvalues and T(const T&) for lvalues.",
            "`std::move(x)` is a cast to T&& - it performs no work and names no destination.",
            "The move constructor steals the resource and resets the source to a valid empty state.",
            "Moved-from objects may only be destroyed or reassigned; reading their value is a bug.",
            "Returning a local is already a move (and usually elided by RVO) - adding std::move can prevent elision.",
            "A const object cannot be moved from: const T&& binds to the copy constructor.",
            "Python's `b = a` binds a reference; `copy.copy`/`deepcopy` are the explicit copy constructors; `with` releases resources deterministically.",
        ],
        "tradeoffs": [
            "Move is cheaper than copy but leaves a source that is easy to misuse.",
            "Marking moves noexcept lets vector reallocate by moving; otherwise it copies for exception safety.",
            "Rule of zero (let members manage themselves) avoids bugs; rule of five is needed when you own a resource.",
            "`std::move` in a return statement can disable RVO - never do it for a local you return.",
            "Python's shared references are cheap and never dangle, but aliasing hides mutations; deep copies are expensive.",
            "unique_ptr encodes ownership in the type; shared_ptr adds a refcount and can leak through cycles.",
            "Python context managers give deterministic release, but ownership itself is a convention, not a type.",
        ],
        "architecture": [
            "C++ object -> owns resources; copy duplicates them; move transfers them and resets the source",
            "value categories (lvalue / prvalue / xvalue) -> overload resolution -> copy or move",
            "std::move: a static_cast<T&&> with zero runtime work",
            "move constructor: steal handles, null the source; noexcept affects container behaviour",
            "RVO: construct directly in the caller's storage - no move at all",
            "Python: name -> object reference; assignment adds a reference; refcount/GC frees at zero; `with` for release",
        ],
        "worked_example": (
            "`b = a` in Python does not copy: appending through b changes a, because both names point at one "
            "list. `construct(a)` with a plain argument runs the copy path - a deep copy - so mutating the "
            "result leaves a untouched. `construct(move(a))` runs the move path: the destination takes the "
            "same list object and a is set to None, which is valid but no longer readable. Finally "
            "`move(e, const=True)` still takes the copy path, because const T&& cannot bind to T&& and the "
            "copy constructor is chosen - the C++ surprise reproduced exactly."
        ),
        "skeleton": """class Buffer:
    # TODO: a label and some data
    ...

class MoveRef:
    # TODO: std::move is a cast that tags an object as movable
    ...

def construct(source):
    # TODO: MoveRef -> move (steal + reset source); otherwise copy
    ...

# TODO: show b = a aliasing, then copy, then move, then move(const)
""",
        "implementation": """import copy


class Buffer:
    def __init__(self, label, data):
        self.label = label
        self.data = data

    def __repr__(self):
        return f"Buffer({self.label!r}, {self.data!r})"


class MoveRef:
    # std::move is a cast to an rvalue reference - it does not move by itself.
    def __init__(self, obj):
        self.obj = obj


class ConstMoveRef(MoveRef):
    # std::move(const x) is const T&&: it binds to the copy constructor.
    pass


def move(obj, const=False):
    return ConstMoveRef(obj) if const else MoveRef(obj)


def construct(source):
    # Overload resolution: MoveRef -> move ctor, plain -> copy ctor.
    if isinstance(source, MoveRef) and not isinstance(source, ConstMoveRef):
        print(f"move ctor from {source.obj.label}")
        target = Buffer(source.obj.label, source.obj.data)
        source.obj.data = None          # valid but unspecified: we choose empty
        return target
    original = source.obj if isinstance(source, MoveRef) else source
    print(f"copy ctor from {original.label}")
    return Buffer(original.label, copy.deepcopy(original.data))


a = Buffer("a", [1, 2, 3])
b = a                       # a reference copy, not a C++ copy
b.data.append(4)
print("after b = a and b.data.append(4): a.data =", a.data)

c = construct(a)
c.data.append(5)
print("after mutating the copy: a.data =", a.data, "c.data =", c.data)

moved = construct(move(a))
print("moved-from a.data =", a.data, "destination =", moved.data)

e = Buffer("e", [7])
copied = construct(move(e, const=True))
print("const 'move' left e.data =", e.data, "destination =", copied.data)
""",
        "line_notes": [
            "`b = a` is a reference copy: Python never copies on assignment, so appending through b changes a.",
            "`copy.deepcopy` is the explicit copy-constructor analogue - Python makes the copy visible at the call site.",
            "`MoveRef` models the cast: it carries the same object and only marks it as movable.",
            "`construct` models overload resolution: MoveRef selects the move path, everything else copies.",
            "`ConstMoveRef` reproduces the classic surprise - std::move on a const object still copies.",
            "The source is set to None after the move: valid but unspecified, and here we choose empty.",
        ],
        "expected_output": """after b = a and b.data.append(4): a.data = [1, 2, 3, 4]
copy ctor from a
after mutating the copy: a.data = [1, 2, 3, 4] c.data = [1, 2, 3, 4, 5]
move ctor from a
moved-from a.data = None destination = [1, 2, 3, 4]
copy ctor from e
const 'move' left e.data = [7] destination = [7]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A hot function returns a large vector and someone 'helps' with `return std::move(local);`. "
            "Performance gets worse: the move cast turns the return expression into a reference to a local, "
            "which disables named return value optimisation, so the compiler must actually move instead of "
            "constructing in place. Diagnose with move/copy constructor counters or a profiler - you see one "
            "extra move per call. Fix: `return local;` and let RVO do its job. A second bug: a unique_ptr is "
            "moved into a function and used afterwards - the source is now null, so the dereference crashes. "
            "Rule: after a move, only assign or destroy. The Python mirror is the aliasing bug: "
            "`history = application.status_history; history.append(...)` mutates the ORM's list in place, so "
            "SQLAlchemy never marks the attribute dirty; app/tracking/service.py copies first and reassigns. "
            "Same lesson: know who owns the value and whether you are copying, moving or aliasing."
        ),
        "followups": [
            {
                "q": "Does std::move actually move anything?",
                "a": "No. It is a static_cast to T&&, a compile-time cast with no runtime effect. The move happens in the move constructor or move assignment that overload resolution selects afterwards. Writing std::move without a consuming operation does nothing at all.",
            },
            {
                "q": "What is a moved-from object's state?",
                "a": "Valid but unspecified. You may destroy it or assign a new value; you may not assume its contents. Standard library types usually leave it empty (an empty string, a null unique_ptr), but that is a convention, not a guarantee - a custom type may leave anything valid.",
            },
            {
                "q": "Why does std::move on a const object copy instead?",
                "a": "Because std::move(const T&) yields const T&&, and a const rvalue cannot bind to T&&, so the copy constructor T(const T&) is selected. It compiles and silently copies - a real performance trap in code that receives const references.",
            },
            {
                "q": "Why should move constructors be noexcept?",
                "a": "Because vector reallocation must keep the strong exception guarantee: if a move might throw mid-reallocation, the elements already moved could be lost, so the standard library copies instead when the type is copyable. Marking the move noexcept (when it truly cannot throw) is what makes containers actually use it.",
            },
            {
                "q": "Does Python have move semantics?",
                "a": "No. Assignment binds a reference, and the object lives until the last reference is gone. There is no cast that transfers ownership and no moved-from state. Copies are explicit (copy, deepcopy, slicing, list()), and resource release is expressed with context managers or finally, not destructors at the end of a scope.",
            },
        ],
        "spoken_answer": (
            "std::move is a cast, not an operation: it converts an lvalue to an rvalue reference so overload "
            "resolution picks the move constructor. The move constructor then steals the resource and "
            "leaves the source valid but unspecified - usually empty - so after a move you only reassign or "
            "destroy. Copying duplicates, moving transfers. A const object cannot be moved from, so "
            "std::move(const x) quietly copies; and returning std::move(local) can disable RVO. Python has "
            "no move semantics: assignment aliases the same object, copies are explicit, and lifetime is "
            "reference counting plus GC. In Python I watch for shared mutable state; in C++ I watch for "
            "reading a moved-from value."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope yields a session and commits, rolls back or closes in finally. How is that RAII, and where is the \"move\"?",
                "a": "The context manager owns a resource for exactly one scope: acquire on entry, release on exit, even on exception - the deterministic part of RAII. There is no move: the session is a shared reference passed to the caller, and the finally is the destructor-like release. In C++ you would hold the session in a local and rely on its destructor; in Python you must write the finally because destruction timing is not scope-based.",
            },
            {
                "q": "app/discovery/base.py HttpClient defines __exit__ that closes the client. What happens if a caller forgets `with`?",
                "a": "The httpx client stays open until garbage collection; CPython's refcounting may close it soon after the last reference, but that is an implementation detail, and on another runtime it may be much later. The `with` makes release deterministic - the same argument as RAII in C++, where the destructor runs at scope exit by language rule.",
            },
            {
                "q": "app/tracking/service.py:112 does `history = list(application.status_history or [])` before appending and reassigning. Why not append in place?",
                "a": "SQLAlchemy tracks attribute assignment, not mutation inside a JSON list: appending to the existing list would not mark the attribute dirty, so the change could never be flushed. Copying and reassigning makes a new value - the analogue of constructing a moved-to object instead of mutating through a shared alias. It also avoids mutating a list that another object may still reference.",
            },
            {
                "q": "app/domain/matching.py:36 builds `tags=list(job.tags or [])`. What aliasing bug does the copy prevent?",
                "a": "If the derived object held the same list, any later append through it would change the stored job's tags - a mutation visible through two owners. The copy gives the derived value its own storage. In C++ the choice is a value member (copy) versus a reference member (alias); here `list(...)` is the explicit value copy.",
            },
            {
                "q": "app/server.py ServerThread.stop sets should_exit and joins the thread. How is that ownership?",
                "a": "The ServerThread object owns the thread's lifecycle: start creates it, stop signals it and join waits until it is finished - the equivalent of destroying an owning object and waiting for cleanup. Leaving a daemon thread unjoined is like leaking a resource: the process can exit, but you cannot reason about whether the server released its port and files.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the `source.obj.data = None` line and explain how the "
            "moved-from guarantee is weakened (and why the destination still works). Then make `construct` "
            "move only when the data is large and copy otherwise, and measure the difference with a counter "
            "instead of a timer. Finally, rewrite the aliasing demo in C++-style terms: which line is a "
            "reference, which is a copy, which is a move?"
        ),
        "common_errors": [
            "Thinking std::move performs the move.",
            "Reading a moved-from object.",
            "Using std::move in a return statement.",
            "Expecting a move from a const object.",
            "Assuming Python assignment copies.",
        ],
        "modifications": [
            "Add a move-assignment path and show what happens when the target already owns data.",
            "Count copies and moves with a global counter and compare RVO with an explicit move.",
            "Replace the deep copy with a shallow copy and show the aliasing that returns.",
        ],
        "challenge": (
            "Implement a move-only owner (a unique_ptr analogue) with explicit transfer, use-after-move "
            "detection and a context-manager release; then port the same tiny program to a shared-ownership "
            "version and list the trade-offs in one line each."
        ),
        "interview": [
            {"q": "What does std::move actually do?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What can you do with a moved-from object?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does std::move on a const object copy?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
