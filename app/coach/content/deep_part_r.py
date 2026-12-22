"""Deep interview blueprints, batch R.

Six hand-written topics from the Java, JavaScript, Go and systems tracks:
JVM memory and garbage collection, the Java collections framework, the
JavaScript event loop, closures, Go channels and select, and Rust ownership.
``deep_topics`` imports this module and merges ``DEEP_BLUEPRINTS`` into its
registry, so this file imports nothing from the app and can be verified on
its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-memory": {
        "depth": "full",
        "intro": (
            "In one sentence: objects live on the shared heap, the references that keep them "
            "alive live in per-thread stack frames and static fields, and the collector frees "
            "only what no root can reach - so a Java 'memory leak' is always an unintended "
            "strong reference. This topic covers the memory areas, reachability, collectors, "
            "a leak you can reproduce, the measurement workflow, working code, a real "
            "OutOfMemoryError debugging case and the follow-ups."
        ),
        "what": (
            "The JVM's memory model at runtime: each thread has a stack of frames holding "
            "locals (primitives and references) that die with the method; a shared heap holds "
            "every object and array; metaspace holds class metadata. The garbage collector "
            "traces roots - stack locals, static fields, JNI handles, live threads - marks "
            "everything reachable and reclaims the rest. Collectors such as G1 (the default "
            "since JDK 9), ZGC and Shenandoah are generational: most objects die young and are "
            "reclaimed cheaply, survivors are promoted to the old generation."
        ),
        "why": (
            "Java backend interviews use this as a proxy for production judgement: can you tell "
            "a leak from an undersized heap, do you measure before tuning, do you know why a "
            "static cache keeps a session alive after the request ends? Most 'the GC is "
            "broken' reports turn out to be unbounded caches, listeners that are never "
            "removed, or ThreadLocals left behind on pooled threads. Understanding the "
            "mechanism turns that guessing into a heap dump with a path to GC roots, a fix and "
            "a soak test."
        ),
        "where": [
            "Diagnosing OutOfMemoryError or long GC pauses in a backend service",
            "Reviewing a cache, listener registry or ThreadLocal for retention",
            "Choosing heap size and a collector from measured pause and live-set numbers",
            "Explaining stack vs heap, StackOverflowError vs OutOfMemoryError in interviews",
        ],
        "how": [
            "Frames: every thread owns a stack; a frame holds locals (primitives and references), the operand stack and the return address. Primitives and references live in the frame; the objects they point to do not.",
            "Allocation: `new` places an object on the heap, usually in Eden via a thread-local allocation buffer; the object is a header (mark word, class pointer) plus fields, and arrays are contiguous.",
            "Roots: collection starts from live stack slots, static fields, JNI references, monitors and live threads and class loaders - not from every object that exists.",
            "Mark and reclaim: references are traced to a fixed point; unreachable objects are garbage. Weak, soft and phantom references are cleared at defined points instead of keeping the referent alive.",
            "Young collection: when Eden fills, a minor GC copies survivors into a survivor space, ages them, and promotes objects that survive enough cycles. Most objects die in the first collection.",
            "Old collection: long-lived objects end up in the old generation; a full GC or a G1 mixed collection reclaims them. G1 splits the heap into regions and treats large arrays as humongous objects.",
            "Leak: a path from a root keeps an object alive after the application will never use it again - the collector is correct, the reference is the bug.",
            "Diagnose: confirm with GC logs (allocation rate, heap after full GC, pause times), take a heap dump, find the dominator tree and the path to GC roots, fix the reference, then verify with a soak test.",
            "Measure before tuning: live set decides -Xmx, allocation rate decides collection frequency, pause goals decide the collector. Never tune from a guess.",
        ],
        "tradeoffs": [
            "Throughput vs pause time: a parallel collector uses more threads and delivers higher throughput with longer pauses; ZGC and Shenandoah cut pauses further at some CPU and throughput cost.",
            "Heap size: a larger heap collects less often but makes a full collection longer and raises the machine footprint; a smaller heap collects more often but keeps the live set honest.",
            "Generational vs region-based: the generational design exploits the weak generational hypothesis (most objects die young); G1 adds regions and pause prediction without giving up the young collection.",
            "Cache vs leak: they are the same data structure. A cache with a bound and an eviction policy is a cache; the same map without either is a leak that happens to return values.",
            "Weak vs strong references: weak references free memory early but make values disappear unpredictably; strong references are predictable but must be managed by the owner.",
            "Measuring vs guessing: profiling costs time up front, but tuning without allocation, live-set and pause numbers usually makes one number better and two worse.",
        ],
        "architecture": [
            "per thread: stack -> frames -> locals (primitives + references) -> GC roots",
            "shared: heap (young: Eden + survivor spaces, old generation, G1 regions) + metaspace for class metadata",
            "collector: roots -> mark -> sweep or evacuate -> compact; weak/soft/phantom references cleared at defined points",
            "diagnosis: GC logs -> heap dump -> dominator tree -> path to GC roots -> fix -> soak test",
        ],
        "worked_example": (
            "Trace a session object through one request. The heap holds User (8 bytes), Listener "
            "(5 bytes) pointing at User, and Session (40 bytes) pointing at Listener - 53 bytes "
            "in all. The running method's frame holds Session, and a static cache also holds "
            "Session. When the method returns the frame is cleared, but a collection frees "
            "nothing: the static cache is still a root, and Session reaches Listener and User "
            "transitively. That is the whole leak: 53 bytes retained per entry, multiplied by "
            "every session ever cached. Only after the cache entry is removed does one "
            "collection free all three objects. Notice what did not matter: the objects were "
            "unreachable from the application's point of view long before they were unreachable "
            "from the collector's."
        ),
        "skeleton": """class Obj:
    # TODO: name, size, refs; a to() helper that links objects
    ...


class Heap:
    # TODO: allocate() keeps allocation order; collect(roots) marks
    # reachable objects and returns the freed names; retained() sums sizes
    ...


frame = []          # locals of the running method: a GC root
static_cache = []   # a static field: a GC root for the process lifetime

user = heap.allocate(Obj("User", 8))
listener = heap.allocate(Obj("Listener", 5).to(user))
session = heap.allocate(Obj("Session", 40).to(listener))
frame.extend([session, listener])
static_cache.append(session)

# TODO: show that clearing the frame frees nothing while the cache holds
# the session, and that clearing the cache frees the whole chain.
""",
        "implementation": """class Obj:
    def __init__(self, name, size=1):
        self.name = name
        self.size = size
        self.refs = []

    def to(self, *others):
        self.refs.extend(others)
        return self


class Heap:
    def __init__(self):
        self.objects = []

    def allocate(self, obj):
        self.objects.append(obj)
        return obj

    def retained(self):
        return sum(obj.size for obj in self.objects)

    def collect(self, roots):
        marked = set()
        stack = [obj for obj in roots if obj is not None]
        while stack:
            obj = stack.pop()
            if id(obj) in marked:
                continue
            marked.add(id(obj))
            stack.extend(obj.refs)
        freed = [obj for obj in self.objects if id(obj) not in marked]
        self.objects = [obj for obj in self.objects if id(obj) in marked]
        return [obj.name for obj in freed]


heap = Heap()
frame = []          # locals of the running method: a GC root
static_cache = []   # a static field: a GC root for the process lifetime

user = heap.allocate(Obj("User", 8))
listener = heap.allocate(Obj("Listener", 5).to(user))
session = heap.allocate(Obj("Session", 40).to(listener))
frame.extend([session, listener])
static_cache.append(session)  # a cache entry that never evicts

print("allocated:", [obj.name for obj in heap.objects], "retained:", heap.retained(), "bytes")
print("collect with frame + cache ->", heap.collect(frame + static_cache) or "nothing freed")

frame.clear()  # the method returned: its locals die with the frame
print("after frame clear        ->", heap.collect(frame + static_cache) or "nothing freed")
print("live:", [obj.name for obj in heap.objects], "retained:", heap.retained(), "bytes")

static_cache.clear()  # the cache entry is finally removed
print("after cache clear        ->", heap.collect(frame + static_cache))
print("live:", [obj.name for obj in heap.objects], "retained:", heap.retained(), "bytes")
""",
        "line_notes": [
            "collect(roots) starts only from the roots: everything else must be reachable from them, which is exactly the JVM's definition of liveness.",
            "The visited set uses id(obj) because object identity - not equality - is what the collector follows; two equal objects are two different allocations.",
            "Session -> Listener -> User is a directed graph: marking walks edges forward, so retaining one node retains everything below it.",
            "frame.clear() models a method returning: locals are gone, but that alone frees nothing while another root still points at the object.",
            "The static cache is the leak: it is a root for the whole process lifetime and nothing ever evicts it.",
            "retained() is the 'live set' number you compare across requests; a leak is a live set that grows monotonically after full GC.",
        ],
        "expected_output": """allocated: ['User', 'Listener', 'Session'] retained: 53 bytes
collect with frame + cache -> nothing freed
after frame clear        -> nothing freed
live: ['User', 'Listener', 'Session'] retained: 53 bytes
after cache clear        -> ['User', 'Listener', 'Session']
live: [] retained: 0 bytes""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a service runs fine for three days, then throws OutOfMemoryError: Java "
            "heap space; GC logs show full collections every few seconds with almost nothing "
            "reclaimed, and latency collapses before the crash. First rule: this is not "
            "automatically a leak - check the heap after a full GC. If the post-GC live set "
            "keeps climbing with uptime while traffic is flat, it is a leak. Take two heap dumps "
            "ten minutes apart, open them in a heap analyser, sort classes by retained size and "
            "walk the dominator tree. The usual finding is a static Map, a listener list, a "
            "ThreadLocal on a pooled thread or a classloader holding everything. Read the path "
            "to GC roots on the biggest objects: if a static field is on the path, you have "
            "found the owner. Fix the reference (evict, remove on close, weak keys, bounded "
            "cache), then prove it: a soak test with the same load must show a flat live set. "
            "Do not start by raising -Xmx: it only buys days."
        ),
        "followups": [
            {
                "q": "If the collector frees unreachable objects, how can Java have memory leaks?",
                "a": "Because 'unreachable' means unreachable from GC roots, not 'useless to the application'. A static collection, a listener registry, a ThreadLocal on a pooled thread or a classloader keeps an object reachable long after the code will ever use it again. The collector is doing its job; the bug is a reference that outlives its purpose. That is why leak hunting is a search for paths to GC roots, not a search for broken GC.",
            },
            {
                "q": "What exactly lives on the stack and what lives on the heap?",
                "a": "Each thread has its own stack of frames. A frame holds locals - primitives and references - plus the operand stack and return address, and it dies when the method returns. Objects and arrays live on the shared heap. So the stack holds the pointer, the heap holds the object: a local reference disappearing does not free the object if another root still points at it. Deep recursion exhausts the stack (StackOverflowError); too many live objects exhaust the heap (OutOfMemoryError).",
            },
            {
                "q": "How do you distinguish a leak from an undersized heap?",
                "a": "Measure the live set after a full GC. If it is stable across hours and traffic but close to -Xmx, the heap is undersized - raise it (or reduce the live set) and watch pause times. If it grows monotonically with uptime, it is a leak regardless of heap size - raising -Xmx only delays the crash. Allocation rate is a third, separate number: a high rate with a small live set means frequent young collections, not a leak.",
            },
            {
                "q": "When would you use a weak reference instead of a strong one?",
                "a": "When the association should not keep the key or value alive: canonicalising maps, listener registries, metadata attached to objects you do not own. A WeakHashMap entry disappears when the key becomes otherwise unreachable; weak listeners stop retaining their owner. The cost is unpredictability - the value can vanish at the next GC - so never use a weak reference for something you still need. Soft references are cleared under memory pressure and are a poor cache policy in modern JVMs; prefer a bounded cache with explicit eviction.",
            },
            {
                "q": "Does the garbage collector prevent all memory leaks?",
                "a": "No - it prevents leaks of unreachable memory, which is most of what C programmers call leaks, but not logical leaks: objects that remain reachable through stale references. It also does not free native memory held by direct buffers, file handles or JNI code unless those are released. And it does not decide when an object is no longer needed; the application must drop its references. The common misconception is that GC equals automatic memory management; it is automatic reclamation of what is provably unreachable.",
            },
        ],
        "spoken_answer": (
            "In the JVM every thread has a stack of frames holding locals - primitives and "
            "references - and objects live on a shared heap. The collector starts from roots: "
            "live stack slots, static fields, JNI references and threads. It marks everything "
            "reachable and reclaims the rest, usually in generations because most objects die "
            "young. So a Java leak is not garbage the collector missed; it is an object the "
            "application no longer needs but a root still reaches - a static cache, a listener, "
            "a ThreadLocal on a pooled thread. I diagnose it by checking the heap after a full "
            "GC: if the live set climbs with uptime, it is a leak, and I take a heap dump, look "
            "at the dominator tree and walk the path to GC roots. Then I fix the reference and "
            "prove it with a soak test. I measure before tuning: live set for heap size, "
            "allocation rate for collection frequency, pauses for the collector choice."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py gives every SQLite session its own connection with NullPool instead of a fixed pool of 15. What is the memory/lifetime argument, and what would a module-level list of open sessions do?",
                "a": "A Session owns a database connection and must be closed; NullPool means each session opens and closes its own cheap SQLite connection instead of waiting for a bounded pool slot. The comment at lines 26-32 explains that several background workers plus dashboard requests exhausted the fixed pool and later requests timed out. If sessions were appended to a module-level list instead of being closed in session_scope's finally block, every request would leave a reachable session - the exact static-collection leak from the lesson - and the connection count would grow with uptime.",
            },
            {
                "q": "app/config.py marks get_settings with @lru_cache(maxsize=1). Why is that a cache and not a leak?",
                "a": "Because it is bounded and intentional: at most one Settings object is retained for the process lifetime, and it is immutable configuration that is expensive to reload. Compare it with the lesson's static_cache, which is unbounded and has no eviction. The distinction is not 'static field bad' - it is boundedness plus intent. A maxsize=1 cache cannot grow with traffic; an unbounded map keyed by request can.",
            },
            {
                "q": "app/coach/routes.py keeps _llm_cache as a module-level dict with a timestamp and refreshes it after 300 seconds. What retention risk does that pattern carry as it evolves?",
                "a": "Today it holds one short string, so it is bounded by construction. The risk is evolution: the same pattern becomes a leak the moment someone caches a client, a session or a per-request value in it, or adds keys without eviction. The timestamp check is also a check-then-act across threads - two requests can both refresh - which is harmless for a status string but not for an owning resource. app/api/routes.py has the same structure with a 120-second window at _model_status.",
            },
            {
                "q": "app/coach/coding.py creates a temp directory per submission and removes it in a finally block. How does that relate to GC roots?",
                "a": "Filesystem resources are not managed by the garbage collector: the directory stays until something deletes it. The finally block is deterministic cleanup - the analogue of Rust's Drop or Java's try-with-resources - and it runs on the timeout path too, because the except branch returns before finally still executes. If it were replaced by a finalizer or left to GC, a timeout-heavy workload would accumulate directories exactly like a heap leak accumulates objects.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then comment out static_cache.append(session) and predict the "
            "output before running: how many collections free something now? Then re-add it, but "
            "clear the cache before the frame - explain why the order of the two clears does not "
            "matter. Finally, make the cache weak by storing only the id of the session instead of "
            "the object and explain what changes."
        ),
        "common_errors": [
            "Raising -Xmx to 'fix' a leak instead of measuring the live set after a full GC.",
            "Assuming a local variable going out of scope frees the object it referenced.",
            "Keeping caches, listeners or ThreadLocals without a bound or a removal path.",
            "Reading GC logs without a heap dump, then guessing at the culprit class.",
            "Confusing StackOverflowError (stack frames) with OutOfMemoryError (heap).",
        ],
        "modifications": [
            "Add a weak_cache that does not count as a root and confirm the session is freed after the frame clears.",
            "Give the static cache a bound of one entry with LRU eviction and show the retained set stays flat across ten sessions.",
            "Add a second thread with its own frame and show that each thread's locals are separate roots for the same heap.",
        ],
        "challenge": (
            "Model a generational collector: allocate a stream of short-lived objects plus a "
            "few long-lived ones, promote after two survivals, and report how many bytes the "
            "young generation frees versus the old generation. Then explain which number you "
            "would use to size -Xmx."
        ),
        "interview": [
            {"q": "Walk me through what happens from `new` to an object being collected.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you debug an OutOfMemoryError in production?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can a static collection cause a memory leak if Java has GC?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-collections": {
        "depth": "full",
        "intro": (
            "In one sentence: the Java collections framework is a small set of interfaces - List, "
            "Set, Map, Queue - with implementations that trade access pattern, ordering, "
            "duplicates and thread safety, so the interview is really about choosing one and "
            "knowing what it costs. This topic covers the contracts, the complexity table, "
            "working equivalents of HashMap resizing and LRU eviction, a real ConcurrentModificationException "
            "case and the follow-ups."
        ),
        "what": (
            "The standard containers: Collection is the root of List (ordered, duplicates "
            "allowed), Set (no duplicates), Queue/Deque (processing order); Map is a separate "
            "hierarchy of key to value. Implementations fill in the strategy: ArrayList is a "
            "resizable array, LinkedList a doubly linked list, HashSet is a HashMap with a dummy "
            "value, TreeMap a sorted red-black tree, ArrayDeque a circular array, "
            "ConcurrentHashMap a thread-safe hash table. Choosing is matching the access "
            "pattern to the implementation, not picking a favourite."
        ),
        "why": (
            "Nearly every Java interview asks you to map a use case to an interface and justify it "
            "with complexity, and nearly every production bug in this area is a wrong choice or a "
            "broken equals/hashCode contract: a HashMap key that mutates after insertion, a "
            "synchronized list iterated without the lock, a LinkedList used for random access. If "
            "you know the data structures behind the names, both the interview answer and the bug "
            "fix follow from the same reasoning."
        ),
        "where": [
            "Pagination caches and LRU caches for pages or sessions",
            "Deduplicating request ids or seen URLs with a Set",
            "Queues for background work and processing order",
            "Grouping query results by key with a Map",
        ],
        "how": [
            "Pick the interface from the contract: List keeps order and duplicates, Set enforces uniqueness, Map maps keys to values, Queue is for processing order, Deque is both ends.",
            "ArrayList is a resizable array: O(1) random access, amortised O(1) append, O(n) insert or remove in the middle; growth is 1.5x (oldCapacity + (oldCapacity >> 1)) so appends amortise.",
            "LinkedList is a doubly linked list: O(1) at the ends, O(n) to index, a node object per element and poor cache locality; it implements both List and Deque.",
            "HashMap is an array of bins: spread the hash (h ^ (h >>> 16)), mask with capacity - 1, chain collisions, treeify a bin at 8 entries when capacity is at least 64, resize at a 0.75 load factor.",
            "HashSet is HashMap with a shared dummy value; LinkedHashMap keeps a doubly linked order over entries - insertion order by default, access order on request - so overriding removeEldestEntry gives an LRU.",
            "TreeMap is a red-black tree: sorted iteration and NavigableMap queries at O(log n); PriorityQueue is a binary heap with O(log n) offer/poll but unsorted iteration.",
            "Honour the contracts: equals and hashCode must agree, Comparable must be consistent with equals, and a key must not mutate while it is in a hash-based map.",
            "Iterators are fail-fast: modifying a collection structurally while iterating throws ConcurrentModificationException (a best-effort check, not a guarantee). Use iterator.remove() or a different collection.",
            "Choose concurrency deliberately: ConcurrentHashMap for concurrent reads and writes with atomic compound operations, CopyOnWriteArrayList for read-heavy listener lists, BlockingQueue for producer/consumer.",
        ],
        "tradeoffs": [
            "ArrayList vs LinkedList: ArrayList wins for random access, iteration and memory; LinkedList only wins for frequent insertion/removal at the ends through a Deque-style API - and ArrayDeque usually beats it there too.",
            "HashMap vs TreeMap vs LinkedHashMap: HashMap is fastest but unordered; TreeMap adds sorting and range queries at O(log n); LinkedHashMap adds predictable insertion or access order, which is why it powers LRU caches.",
            "HashSet vs TreeSet: HashSet for membership at O(1) average; TreeSet when you need sorted iteration, ceiling/floor or range views at O(log n).",
            "synchronizedMap vs ConcurrentHashMap: the wrapper locks the whole map and still requires manual synchronisation while iterating; ConcurrentHashMap permits concurrent reads and writes and weakly consistent iteration, but rejects null keys and values.",
            "Boxing: Map<Integer, Integer> allocates wrapper objects and costs cache locality; arrays or primitive-specialised collections are faster in hot paths.",
            "Mutable keys: using an object whose equals/hashCode depend on mutable fields as a key silently loses entries - the bucket was computed from the old hash.",
        ],
        "architecture": [
            "interfaces: Collection <- List, Set, Queue <- Deque; Map is a separate hierarchy",
            "strategies: array-backed (ArrayList, ArrayDeque, HashMap bins) vs node-backed (LinkedList, TreeMap, LinkedHashMap)",
            "contracts: equals/hashCode, Comparable/Comparator, fail-fast iterators, optional operations",
            "concurrency: synchronized wrappers, java.util.concurrent collections, blocking queues",
        ],
        "worked_example": (
            "Put four keys into a MiniHashMap with capacity 4 and load factor 0.75. The first three "
            "entries fit (size 3 is not greater than 3); the fourth pushes size to 4 > 3, so the "
            "table doubles to 8 and rehashes every pair - the printed bucket sizes go from a "
            "crowded 4-slot table to 8 slots with one entry each. get('c') recomputes the same "
            "index and compares keys with equals until it finds 'c'. Overwriting 'a' updates the "
            "pair in place and does not resize. The LRU half shows the LinkedHashMap access-order "
            "trick: get('page1') removes and re-inserts the entry so it becomes the newest, then "
            "put('page3') evicts the eldest, which is now 'page2'."
        ),
        "skeleton": """def stable_hash(key):
    # TODO: deterministic stand-in for String.hashCode
    ...


class MiniHashMap:
    # TODO: buckets, size, resizes; put/get; resize at load factor
    ...


class LRUCache:
    # TODO: dict + pop/reinsert for access order; evict the eldest
    ...


m = MiniHashMap()
for key in ["a", "b", "c", "d"]:
    # TODO: print the action, size and capacity after each put
    ...
""",
        "implementation": """def stable_hash(key):
    # Deterministic stand-in for String.hashCode; Python's str hash is salted.
    return sum((i + 1) * ord(ch) for i, ch in enumerate(str(key)))


class MiniHashMap:
    \"\"\"Separate chaining plus load-factor resize, like java.util.HashMap.\"\"\"

    def __init__(self, capacity=4, load_factor=0.75):
        self.capacity = capacity
        self.load_factor = load_factor
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0
        self.resizes = 0

    def _index(self, key):
        return stable_hash(key) & (self.capacity - 1)  # power-of-two masking

    def put(self, key, value):
        bucket = self.buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return "update"
        bucket.append([key, value])
        self.size += 1
        if self.size > self.capacity * self.load_factor:
            self._resize()
            return "resize"
        return "insert"

    def get(self, key):
        for stored_key, value in self.buckets[self._index(key)]:
            if stored_key == key:
                return value
        return None

    def _resize(self):
        pairs = [pair for bucket in self.buckets for pair in bucket]
        self.capacity *= 2
        self.resizes += 1
        self.buckets = [[] for _ in range(self.capacity)]
        for key, value in pairs:
            self.buckets[self._index(key)].append([key, value])


class LRUCache:
    \"\"\"LinkedHashMap(accessOrder=true) + removeEldestEntry, in miniature.\"\"\"

    def __init__(self, capacity):
        self.capacity = capacity
        self.data = {}
        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.data:
            self.misses += 1
            return None
        value = self.data.pop(key)  # remove ...
        self.data[key] = value     # ... and re-insert: moves to the end
        self.hits += 1
        return value

    def put(self, key, value):
        self.data.pop(key, None)
        self.data[key] = value
        if len(self.data) > self.capacity:
            eldest = next(iter(self.data))
            del self.data[eldest]
            return eldest
        return None


m = MiniHashMap()
for key in ["a", "b", "c", "d"]:
    action = m.put(key, "value-" + key)
    print(f"put {key}: {action}, size={m.size}, capacity={m.capacity}")
print("bucket sizes:", [len(bucket) for bucket in m.buckets])
print("get c ->", m.get("c"), "| get z ->", m.get("z"))
print("overwrite a ->", m.put("a", "value-a-2"), "size:", m.size, "resizes:", m.resizes)
print("buckets:", [[(key, value) for key, value in bucket] for bucket in m.buckets])

request_ids = ["r1", "r2", "r1", "r3", "r2"]
seen, unique = set(), []
for request_id in request_ids:
    if request_id not in seen:
        seen.add(request_id)
        unique.append(request_id)
print("unique requests:", unique)

lru = LRUCache(2)
lru.put("page1", 1)
lru.put("page2", 2)
print("get page1 ->", lru.get("page1"))
print("evicted:", lru.put("page3", 3))
print("keys:", list(lru.data), "hits:", lru.hits, "misses:", lru.misses)
print("get page2 ->", lru.get("page2"), "misses:", lru.misses)
""",
        "line_notes": [
            "_index uses hash & (capacity - 1) instead of % - valid only because capacity is a power of two, which is why HashMap rounds capacity up.",
            "put scans the bucket with equals before appending: an equal key updates in place, so the size does not grow on overwrite.",
            "The resize threshold is capacity * load_factor: a lower factor costs memory and buys shorter chains; 0.75 is the JDK default.",
            "_resize rebuilds every bucket from scratch: rehashing is O(n), which is why capacity planning matters for large maps.",
            "The LRU get pops and re-inserts the entry; in a LinkedHashMap(accessOrder=true) the same effect is a built-in side effect of get.",
            "The Set dedupe loop is the whole reason Set exists: membership at average O(1) without preserving duplicates.",
        ],
        "expected_output": """put a: insert, size=1, capacity=4
put b: insert, size=2, capacity=4
put c: insert, size=3, capacity=4
put d: resize, size=4, capacity=8
bucket sizes: [0, 1, 1, 1, 1, 0, 0, 0]
get c -> value-c | get z -> None
overwrite a -> update size: 4 resizes: 1
buckets: [[], [('a', 'value-a-2')], [('b', 'value-b')], [('c', 'value-c')], [('d', 'value-d')], [], [], []]
unique requests: ['r1', 'r2', 'r3']
get page1 -> 1
evicted: page2
keys: ['page1', 'page3'] hits: 1 misses: 0
get page2 -> None misses: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: under load, a dashboard throws ConcurrentModificationException from a loop "
            "over a shared ArrayList, and occasionally the same list loses entries. The "
            "exception means one thread iterated while another structurally modified the list - "
            "the iterator's modCount check caught it, best effort. Diagnose by finding every "
            "writer of that collection: the exception's stack trace names the reader, but the "
            "bug is the unsynchronised writer. Fixes in order of honesty: do not share mutable "
            "state (build the list per request), use a concurrent collection "
            "(CopyOnWriteArrayList for a read-heavy listener list, ConcurrentHashMap for a map), "
            "or guard both reads and writes with the same lock - and remember that a "
            "synchronizedList still needs the lock held while iterating. Then there is the "
            "silent cousin: a HashMap key that mutates after insertion. The entry is still in "
            "the table but get() looks in a different bucket, so it is 'lost' forever. Write a "
            "test that asserts equals/hashCode stability, and never use mutable objects as keys."
        ),
        "followups": [
            {
                "q": "ArrayList or LinkedList - when does LinkedList actually win?",
                "a": "Almost never for List use. ArrayList wins random access, iteration, memory per element and cache locality; LinkedList wins only when you insert and remove at the ends through the Deque interface, and even there ArrayDeque is usually faster because it is array-backed and has no node allocation. The honest interview answer is: pick ArrayList by default, ArrayDeque for queue/stack behaviour, and LinkedList only when a problem specifically needs O(1) removal of an arbitrary node you already hold.",
            },
            {
                "q": "Why must equals and hashCode be consistent?",
                "a": "A hash-based map finds a key by computing its hash to pick a bucket, then comparing with equals inside that bucket. Equal objects must have equal hash codes, or two 'equal' keys land in different buckets and the map cannot find the second. The reverse is not required: unequal objects may share a hash (a collision) and still work, just slower. The classic bugs are overriding equals without hashCode, using mutable fields in either, and inheriting identity equals from Object so two equal-looking keys are distinct.",
            },
            {
                "q": "How do you choose between HashMap, TreeMap and LinkedHashMap?",
                "a": "HashMap when you only need lookup by key and no ordering - O(1) average. TreeMap when you need sorted keys or range/ordered queries (firstKey, ceilingKey, subMap) - O(log n). LinkedHashMap when you need predictable iteration order: insertion order for stable output, or access order for an LRU cache by overriding removeEldestEntry. In interviews say the access pattern first, then the complexity, then the ordering requirement - that ordering is exactly the reasoning an interviewer wants to hear.",
            },
            {
                "q": "ConcurrentHashMap or Collections.synchronizedMap?",
                "a": "ConcurrentHashMap unless you need null keys/values or must lock the whole map for a compound invariant. It allows concurrent readers and writers with fine-grained locking and CAS, provides atomic compound operations (computeIfAbsent, merge), and its iterators are weakly consistent - no ConcurrentModificationException. synchronizedMap wraps every method in one lock: correct for single operations, but iteration still needs manual synchronisation, and throughput collapses under contention. CopyOnWriteArrayList is a third option for read-mostly lists.",
            },
            {
                "q": "What does 'fail-fast iterator' actually guarantee?",
                "a": "Very little - it is a best-effort bug detector, not a concurrency guarantee. The iterator compares the collection's modCount with its own and throws ConcurrentModificationException on a structural modification, but there is no happens-before promise and a racing writer may or may not be observed. It protects you from your own single-threaded bug (modifying while iterating); it does not make a non-thread-safe collection safe. For actual concurrency, use a concurrent collection or external locking.",
            },
        ],
        "spoken_answer": (
            "The collections framework is interfaces plus strategies. List is ordered with "
            "duplicates, Set rejects duplicates, Map is key to value, Queue is processing order, "
            "and each has implementations with different complexity: ArrayList is an array with "
            "O(1) access and amortised append, LinkedList is nodes with O(1) ends but O(n) index, "
            "HashMap is a bucketed hash table with chaining, treeified bins and a 0.75 load "
            "factor, TreeMap is a red-black tree, LinkedHashMap adds predictable order - which "
            "is how you get an LRU by overriding removeEldestEntry. I choose by access pattern "
            "first, then ordering, then thread safety. The bugs come from the contracts: equals "
            "without hashCode, mutable keys, iterating a shared list and getting a "
            "ConcurrentModificationException. For concurrency I reach for ConcurrentHashMap or a "
            "copy-on-write list rather than a synchronized wrapper."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py builds _existing_columns as a set and checks `if name in existing` for every column migration. Why is that the right collection?",
                "a": "The only operation is membership, repeated once per column per startup, so a Set gives average O(1) lookup and natural deduplication; a list would be O(n) per check and could silently contain duplicates. The set is also the natural return type of the PRAGMA table_info comprehension. See _existing_columns and _apply_column_migrations in app/db/base.py (lines 112-136).",
            },
            {
                "q": "app/coach/content/__init__.py validate() finds duplicate slugs with `{v for v in values if values.count(v) > 1}`. What is the complexity and what would you use instead?",
                "a": "values.count(v) scans the whole list for every v, so the comprehension is O(n^2) - fine for a few hundred topics, but it is the wrong shape for a hot or growing collection. A single pass with a Counter, or a set of seen values, is O(n) and also reports how many times each duplicate occurred. The set comprehension does deduplicate the reported duplicates, which is the one thing it does well. See validate() in app/coach/content/__init__.py.",
            },
            {
                "q": "app/api/routes.py and app/coach/routes.py both keep a module-level _llm_cache dict with a timestamp. Which Map guarantees does that pattern need under a threaded server?",
                "a": "It needs safe publication of one small dict across threads, and today it relies on the GIL plus atomic individual dict operations - but the check-then-act sequence (read the timestamp, call the model, write both fields) is not atomic, so two threads can refresh at once. That is harmless for a status string, but the same pattern in a ConcurrentHashMap with computeIfAbsent would be the correct shape. It is also a useful reminder that HashMap is fine when writes are single-threaded and a compound operation is not needed. See _model_status in app/api/routes.py (lines 130-137) and app/coach/routes.py (lines 96-104).",
            },
            {
                "q": "app/coach/coverage.py defines ROADMAP as a dict of category to a list of strings. Which Java collections would you map it to, and why?",
                "a": "A LinkedHashMap<String, List<String>> if the category order matters for display (insertion order), or a plain HashMap if only lookup by category matters; the lists are ArrayList because they are append-only and iterated in order. The coverage code then does membership checks against the set of roadmap items, where a HashSet is the right tool. The mapping exercise is the interview answer: interface from usage, implementation from ordering and complexity. See ROADMAP in app/coach/coverage.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a fifth key and watch one more resize; predict the "
            "new capacity first. Then build a key whose stable_hash collides with an existing one "
            "and show both entries living in one bucket. Finally, change the load factor to 1.0 "
            "and explain the memory/lookup trade-off you just made."
        ),
        "common_errors": [
            "Overriding equals without hashCode (or the reverse) and losing map entries.",
            "Using a mutable object as a HashMap key, then mutating it.",
            "Iterating a shared ArrayList while another thread writes to it.",
            "Using LinkedList for random access, or Stack instead of ArrayDeque.",
            "Assuming Collections.synchronizedMap makes iteration safe without the lock.",
        ],
        "modifications": [
            "Treeify the longest bucket at 8 entries and compare lookup steps before and after.",
            "Replace the LRU dict trick with an explicit doubly linked list plus a dict of nodes and compare complexity.",
            "Wrap the map in a lock and run two simulated threads to show why individual method locks do not make a compound operation atomic.",
        ],
        "challenge": (
            "Implement a bounded LRU cache with O(1) get and put from scratch (hash map plus "
            "doubly linked list), then prove with a trace that eviction order matches access "
            "order. Finally, say what changes if you need thread safety."
        ),
        "interview": [
            {"q": "How do you choose between the List, Set and Map implementations?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What happens inside HashMap when a key is put?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Why is ConcurrentHashMap preferred over synchronizedMap?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-event-loop": {
        "depth": "full",
        "intro": (
            "In one sentence: JavaScript runs one task at a time on a single stack, and the event "
            "loop decides what runs next - draining every microtask after each task - so ordering "
            "puzzles and frozen UIs are the same mechanism seen from two sides. This topic covers "
            "the queues and render steps, a runnable loop model, the classic ordering traces, a "
            "real starvation freeze and the follow-ups."
        ),
        "what": (
            "The scheduling model of a JavaScript runtime: one call stack, a heap, host APIs "
            "(timers, DOM, network), a task (macrotask) queue and a microtask queue. The loop "
            "picks one task, runs it to completion, then drains the microtask queue until it is "
            "empty - including microtasks queued by other microtasks - and only then may render "
            "or pick the next task. Promises, await continuations and queueMicrotask are "
            "microtasks; setTimeout, I/O and user events are tasks; requestAnimationFrame runs "
            "in the rendering steps before paint."
        ),
        "why": (
            "It explains two things people usually learn separately: why async code orders the "
            "way it does (the ordering puzzle in every frontend interview) and why a heavy loop "
            "freezes clicks, animations and timers (same single stack). It also tells you which "
            "primitive to use for what: a microtask to finish a consistency-critical step, a "
            "task to yield to rendering, rAF to run before paint, a worker for CPU work. Node's "
            "phases and process.nextTick are the same idea with different names."
        ),
        "where": [
            "Ordering logs from promises, await and setTimeout in an interview",
            "A UI freeze caused by a heavy loop or a microtask chain",
            "Batching DOM updates or yielding between chunks of work",
            "Node services reasoning about I/O phases and setImmediate",
        ],
        "how": [
            "Run the script: the whole file is the first task and runs synchronously to completion - synchronous code always wins.",
            "setTimeout hands the callback to the host; when the delay expires it is enqueued as a task. Delays are minimums, nested timers are clamped (about 4 ms after five levels) and background tabs are throttled.",
            "Promise.then, await continuations, queueMicrotask and MutationObserver enqueue microtasks. `await` always suspends and resumes as a microtask, even for a non-promise value.",
            "When the stack empties, run a microtask checkpoint: pop and run microtasks until the queue is empty, including any they enqueue.",
            "Only then take the next task. Each task is followed by another checkpoint, so one timer callback never runs in the middle of another task's microtasks.",
            "Rendering happens in the update-the-rendering steps between tasks when the browser chooses: rAF callbacks, then style, layout, paint. A microtask drain blocks rendering just as a long task does.",
            "Timers are ordered by due time, not by call order: a 0 ms timer scheduled after a 10 ms timer runs first.",
            "Starvation: a microtask that keeps enqueueing microtasks prevents tasks and rendering forever, because the checkpoint never ends.",
            "Blocking: a long synchronous loop is one task, so nothing else - clicks, timers, paint - can run until it finishes.",
            "Node adds phases (timers, poll, check, close) and a process.nextTick queue that runs before promise microtasks; setImmediate is the check phase.",
        ],
        "tradeoffs": [
            "setTimeout vs queueMicrotask: a task yields to rendering and other tasks; a microtask runs immediately after the current task and is right for consistency, wrong for long work.",
            "requestAnimationFrame vs setTimeout: rAF is aligned with the frame and pauses in background tabs; timers are for time, not for paint.",
            "Yield vs worker: chunking with tasks keeps the main thread responsive at the cost of latency and complexity; a Web Worker moves CPU work off the thread but requires message passing and no DOM access.",
            "Batch vs render immediately: batching DOM writes once per frame avoids layout thrash; rendering on every microtask is both slower and invisible.",
            "Debounce vs throttle: debounce waits for quiet (search input), throttle guarantees a rate (scroll handlers). Both are task-based scheduling decisions.",
            "Node nextTick vs setImmediate: nextTick runs before I/O and microtasks (and can starve them); setImmediate runs after the poll phase.",
        ],
        "architecture": [
            "runtime: call stack + heap + host APIs (timers, DOM, network, filesystem)",
            "queues: microtasks (promises, await, queueMicrotask) drained after every task; tasks (timers, I/O, events) picked one at a time",
            "render: between tasks - rAF callbacks -> style -> layout -> paint",
            "Node: nextTick queue -> promise microtasks -> phases (timers, poll, check, close)",
        ],
        "worked_example": (
            "Trace the classic puzzle: `console.log('script start'); setTimeout(() => log('timeout'), 0); "
            "Promise.resolve().then(() => log('promise 1')).then(() => log('promise 2')); "
            "log('script end')`. The script logs start and end synchronously, queues the timer task "
            "and the first promise microtask. At the checkpoint promise 1 runs and queues promise 2, "
            "which runs before the checkpoint ends. Only then does the timer task run: start, end, "
            "promise 1, promise 2, timeout. Add an async function: `f start` logs before the await, "
            "the rest of f is a microtask queued at that moment, so it runs before a promise queued "
            "after the call and long before the timer. The model in the code reproduces exactly "
            "this: microtasks first, one task at a time, timers by due time."
        ),
        "skeleton": """class Loop:
    # TODO: tasks, microtasks, timers; setTimeout/then;
    # run() drains microtasks, then runs one task, then drains again
    ...


loop = Loop()
loop.record("script start")
loop.setTimeout(lambda: loop.record("timeout"), 0)
loop.then(lambda: loop.record("promise 1"))
loop.then(lambda: loop.record("promise 2"))
loop.record("script end")
# TODO: print the order and explain why promise 1 beats timeout
""",
        "implementation": """from collections import deque
import heapq


class Loop:
    \"\"\"A tiny model of the JS event loop: task queue, microtasks, timers.\"\"\"

    def __init__(self):
        self.tasks = deque()       # macrotasks (timers, I/O callbacks)
        self.microtasks = deque()  # promise callbacks, await continuations
        self.timers = []           # heap of (due, sequence, callback)
        self.clock = 0
        self.sequence = 0
        self.log = []
        self.starved = False

    def record(self, name):
        self.log.append(name)

    def setTimeout(self, callback, delay):
        self.sequence += 1
        heapq.heappush(self.timers, (self.clock + delay, self.sequence, callback))

    def then(self, callback):
        self.microtasks.append(callback)

    def _due_timers(self):
        while self.timers and self.timers[0][0] <= self.clock:
            self.tasks.append(heapq.heappop(self.timers)[2])

    def _drain_microtasks(self, limit=20):
        count = 0
        while self.microtasks and count < limit:
            self.microtasks.popleft()()
            count += 1
        if self.microtasks:
            self.starved = True
            self.record("microtask limit reached: the timer is starved")

    def run(self, limit=60):
        self._drain_microtasks()  # the synchronous script has finished
        while not self.starved and (self.tasks or self.microtasks or self.timers) and limit:
            limit -= 1
            self._due_timers()
            if not self.tasks and not self.microtasks and self.timers:
                self.clock = self.timers[0][0]  # jump to the next due timer
                self._due_timers()
            if self.tasks:
                self.tasks.popleft()()
            self._drain_microtasks()
        return self.log


loop = Loop()
loop.record("script start")
loop.setTimeout(lambda: loop.record("timeout"), 0)
loop.then(lambda: loop.record("promise 1"))
loop.then(lambda: loop.record("promise 2"))
loop.record("script end")
print("A:", " -> ".join(loop.run()))

loop = Loop()


def async_f():
    loop.record("f start")
    loop.then(lambda: loop.record("f resumes after await"))


loop.record("script start")
loop.setTimeout(lambda: loop.record("timeout"), 0)
async_f()
loop.then(lambda: loop.record("promise"))
loop.record("script end")
print("B:", " -> ".join(loop.run()))

loop = Loop()
loop.setTimeout(lambda: loop.record("10ms"), 10)
loop.setTimeout(lambda: loop.record("0ms"), 0)
loop.setTimeout(lambda: loop.record("5ms"), 5)
print("C:", " -> ".join(loop.run()))

loop = Loop()
loop.setTimeout(lambda: loop.record("timer"), 0)
loop.record("blocking loop start")
for _ in range(3):
    loop.record("...still blocking")
loop.record("blocking loop end")
print("D:", " -> ".join(loop.run()))

loop = Loop()
loop.setTimeout(lambda: loop.record("timeout"), 0)


def chain():
    loop.then(chain)


loop.then(chain)
print("E:", " -> ".join(loop.run()))
""",
        "line_notes": [
            "Two separate queues are the model: after each task the microtask deque is drained completely, including newly queued entries.",
            "Timers live in a heap keyed by due time then sequence, which reproduces both '0ms before 10ms' and FIFO for equal delays.",
            "The clock only jumps when nothing is ready - that is the browser waiting for the next timer, not busy-spinning.",
            "run() drains microtasks before the first task: this is the checkpoint at the end of the synchronous script.",
            "The microtask limit is a teaching device: a real chain like that never ends, so the timer never runs - that is starvation, not a slow timer.",
            "The blocking scenario is not async at all: the loop records synchronously, so the timer can only run after the whole script.",
        ],
        "expected_output": """A: script start -> script end -> promise 1 -> promise 2 -> timeout
B: script start -> f start -> script end -> f resumes after await -> promise -> timeout
C: 0ms -> 5ms -> 10ms
D: blocking loop start -> ...still blocking -> ...still blocking -> ...still blocking -> blocking loop end -> timer
E: microtask limit reached: the timer is starved""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a search box freezes the page for two seconds and the spinner never animates, "
            "yet the network is idle. Reproduce while recording a performance profile: you see one "
            "long task wrapping the filter and render, and no frames painted during it. Two "
            "different causes hide behind the same symptom. First, CPU-bound work: a 50k-row "
            "filter plus a full re-render is one task, so clicks, timers and paint all wait - fix "
            "it by reducing the work, chunking it with setTimeout or requestAnimationFrame, or "
            "moving it to a Web Worker. Second, a microtask chain: code like "
            "`Promise.resolve().then(function again() { ... then(again) })` never lets the "
            "checkpoint end, so timers and rendering starve forever - the profile shows "
            "microtasks, not one long function. In both cases the fix starts by identifying "
            "which queue is saturated, not by adding a debounce on top."
        ),
        "followups": [
            {
                "q": "Why does setTimeout(0) run after a resolved promise?",
                "a": "Because they are in different queues. The timer callback becomes a task after at least the delay; the promise callback is a microtask. After the current task the event loop drains the microtask queue completely before picking any task, so the promise callback always wins - even if the timer was scheduled first. The 0 in setTimeout(0) is a minimum delay, not 'immediately', and nested timers are clamped to about 4 ms.",
            },
            {
                "q": "Is `await` a microtask?",
                "a": "The continuation after an await is a microtask. `await value` wraps the value in a resolved promise and suspends the async function; when the promise settles, the rest of the function is queued as a microtask. This happens even for a non-promise value - await 1 still yields. That is why code after an await runs after the synchronous script finishes but before timers, and why an await inside a loop interleaves with other microtasks rather than blocking.",
            },
            {
                "q": "Does the event loop make CPU-bound code faster?",
                "a": "No - it makes I/O-bound code overlap. There is one thread and one stack: while a synchronous loop runs, nothing else runs, including timers, input and paint. The event loop is concurrency without parallelism, and only for work that yields (I/O, timers). For CPU work you need a Worker or another process; the event loop can only decide when to hand over, and a single long task never hands over. That distinction - concurrency vs parallelism - is the interview answer.",
            },
            {
                "q": "Task or microtask - when do you use queueMicrotask instead of setTimeout?",
                "a": "Use queueMicrotask when the work must happen immediately after the current operation but before anything else observes the DOM or another task - batching notifications, finalising state, ordering callbacks consistently. Use setTimeout when you want to yield: let the browser render, let other tasks run, or defer work that is expensive. The risk of microtasks is starvation - a chain of them blocks rendering - so never put a loop's worth of work in them. requestAnimationFrame is the third option when you specifically want to run before the next paint.",
            },
            {
                "q": "How do you keep a long computation from freezing the page?",
                "a": "First measure whether it is one long task or a starved microtask queue. Then reduce the work (better algorithm, less DOM), chunk it into tasks that yield (setTimeout 0, rAF, or scheduler.yield where available), or move it to a Web Worker with structured-clone or transferable data. Keep DOM writes batched per frame to avoid layout thrash. Debouncing input is an addition, not the fix: it reduces how often the freeze happens, not how long each one lasts.",
            },
        ],
        "spoken_answer": (
            "JavaScript has one call stack, so it runs one task at a time to completion. The "
            "runtime has two queues: tasks - timers, I/O, user events - and microtasks - promise "
            "callbacks and await continuations. After every task the event loop drains the "
            "microtask queue completely, including microtasks queued by microtasks, and only "
            "then takes the next task; rendering happens between tasks, with requestAnimationFrame "
            "before paint. That single rule explains both ordering puzzles and freezes: "
            "setTimeout(0) loses to any resolved promise, and a long task or an endless "
            "microtask chain blocks clicks, timers and paint alike. In Node the same model adds "
            "phases and process.nextTick, which runs before promise microtasks. In practice I "
            "choose the primitive by intent: microtask for consistency, task to yield, rAF to "
            "paint, Worker for CPU."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js runs the interview countdown as `remaining -= 1; window.setTimeout(tick, 1000)`. What does the event loop do to that countdown over a long interview?",
                "a": "Each tick is a separate task, and setTimeout is a minimum delay: if the callback is late (a busy main thread, a background tab, a long render) the countdown loses that time and drifts behind the wall clock. It also keeps ticking only while the closure's `remaining` is positive, so throttled background timers make it very wrong after tab switches. The fix is to compute from a deadline (Date.now() + remaining * 1000) on every tick instead of decrementing, and optionally use requestAnimationFrame for display. See the countdown block in app/coach/static/coach.js (lines 5-23).",
            },
            {
                "q": "app/api/static/app.js copies a value, sets the button text to 'Copied', then restores it with setTimeout after 1200 ms. What goes wrong if the user clicks twice quickly?",
                "a": "The second click captures original as 'Copied' - the text the first timer will restore - so when both timers fire, the button ends up permanently reading 'Copied'. It is a classic stale-closure plus timer bug: each handler closes over its own `original`, and the two timers race. Fix it by storing the true original on the element (data attribute) or by clearing the previous timer id. The await on the clipboard write is a microtask boundary and does not change the ordering of the two timers. See the click handler in app/api/static/app.js (lines 2-15).",
            },
            {
                "q": "app/coach/static/coach.js sets `dirty = true` on input and reads it in a beforeunload handler. Why does that work without promises or timers?",
                "a": "Because input events and beforeunload are both tasks, and the shared `dirty` variable is updated synchronously within the input task before the unload task is ever dispatched. There is no race: the event loop runs one task at a time. The closure is what makes the flag visible across tasks - both handlers capture the same variable. If the flag were written in a microtask that awaited something, beforeunload could observe the old value. See lines 37-49 of app/coach/static/coach.js.",
            },
            {
                "q": "app/server.py starts uvicorn in a background thread and start() polls `self.server.started` while sleeping 0.2 s. How is that different from the JS event loop model?",
                "a": "It is real parallelism with a shared flag: the server thread runs while the main thread polls, and the flag is read without a lock (a benign race today because a bool read/write is atomic under the GIL). JS has no second thread to poll from - waiting in JS means queuing a callback, which is why server startup in Node is await/event-based. The Python pattern is closest to a Go done channel plus a select timeout, and it is exactly the kind of shared-state polling a channel would replace. See ServerThread.start in app/server.py (lines 27-39).",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then schedule the timeout before the two promises in scenario "
            "A and confirm the order does not change - explain why. Then replace one promise "
            "callback with a microtask that schedules another timer and predict the new order "
            "before running it. Finally, lower the microtask limit to 5 in scenario E and explain "
            "why the output is the same."
        ),
        "common_errors": [
            "Believing setTimeout(0) runs before promise callbacks.",
            "Treating async as parallel - CPU work still blocks everything.",
            "Using a microtask chain for long work and starving rendering.",
            "Reading timer order as call order instead of due-time order.",
            "Assuming a 1-second timer fires exactly after one second.",
        ],
        "modifications": [
            "Add requestAnimationFrame as a separate queue that runs before each simulated paint and show where it slots between tasks.",
            "Model Node's nextTick queue with higher priority than promise microtasks and reproduce a nextTick starvation.",
            "Split the blocking scenario into chunks scheduled with setTimeout and show the timer interleaving between chunks.",
        ],
        "challenge": (
            "Build a scheduler that yields to the event loop every N steps of a long loop, "
            "keeping each task under the 50 ms long-task budget, and report how many yields a "
            "10,000-step job needs. Then explain what changes if the job is moved to a worker."
        ),
        "interview": [
            {"q": "What is the output of this promises-and-timers snippet, and why?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Why does a long loop freeze the UI, and how do you fix it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between a microtask and a macrotask?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-closures": {
        "depth": "full",
        "intro": (
            "In one sentence: a closure is a function together with the environment it was "
            "created in, so it can read and write bindings that outlive the call that created "
            "them - the source of private state, callbacks and memoisation, and also of most "
            "surprising retention. This topic covers the mechanism, the loop bug, working "
            "analogues, a real debounce failure and the follow-ups."
        ),
        "what": (
            "A function object that keeps a reference to its lexical environment: the bindings "
            "visible where it was defined, not where it is called. Every call of an enclosing "
            "function creates a fresh environment, so two counters from one factory do not share "
            "state, while two functions created in the same call do. The closure captures the "
            "binding - the variable itself - so later mutations are visible through it."
        ),
        "why": (
            "Closures explain callbacks, event handlers, memoisation, debounce and the module "
            "pattern, and they explain two famous bugs: the loop that logs the final index three "
            "times, and the listener that keeps a large object alive. Interviews use them because "
            "a correct answer needs the environment model, not just the word 'closure'. The same "
            "idea exists in every language - Python cells, Java lambdas capturing effectively "
            "final locals, Go func literals - so the reasoning transfers."
        ),
        "where": [
            "Debounce and throttle helpers around event handlers",
            "A counter factory or private-state module",
            "Memoisation caches keyed by arguments",
            "Callbacks and listeners that remember their component state",
        ],
        "how": [
            "Lexical scope: a name resolves to the nearest enclosing binding at the place the function is defined, not at the call site.",
            "When a function is created it captures a reference to that environment record; the function object is code plus environment.",
            "Calling the outer function creates a new environment, so each call owns independent state - two counters from one factory never share a count.",
            "The closure sees bindings, not snapshots: if the outer variable changes after creation, the closure reads the new value.",
            "The loop case: `var` declares one function-scoped binding shared by every iteration, while `let` creates a fresh per-iteration binding whose value is copied forward.",
            "Returning an inner function keeps the environment alive: private state that only the returned functions can touch (the module pattern).",
            "Retention: as long as the function object is reachable - a listener, a timer, a global - its captured bindings are reachable too, even if the outer call ended long ago.",
            "Release: remove listeners, clear timers, drop caches; engines may optimize unused captures, but you cannot rely on that.",
        ],
        "tradeoffs": [
            "Closures vs classes for private state: closures are simpler and compose well, classes are easier to inspect and to have many instances of; both encapsulate, differently.",
            "Capture by reference vs copying: the default (binding) is what you want for counters and caches, but it is exactly what causes the loop bug - copy deliberately with `let`, a factory or a default parameter.",
            "Memoisation: speed on repeated arguments versus unbounded memory and stale results when the inputs mutate; every memo needs an eviction story.",
            "Debounce vs throttle: debounce delays until quiet, throttle caps the rate; both are closures holding a timer id, and both change perceived latency.",
            "Closures vs explicit parameters: capturing is convenient but hides dependencies, which makes functions harder to test - pass what the function needs when it matters.",
            "Per-iteration bindings cost a little memory per iteration; that is negligible compared with the bug they prevent.",
        ],
        "architecture": [
            "environment: a scope chain of records mapping names to bindings (cells)",
            "function object: code + a reference to the environment where it was created",
            "lifetime: closure reachable -> its environment reachable -> captured values reachable",
            "patterns: factory (private state), module (IIFE + returned API), decorator (memo, debounce)",
        ],
        "worked_example": (
            "The counter factory returns `increment`, which captures the `count` binding. Calling it "
            "twice gives 1 and 2; a second factory call creates a new environment, so its first "
            "call is 1 again - the printed 1 2 1. In the loop, `var`-style lambdas all share one "
            "binding that ends at 2, so every call prints 2 (the 2 2 2 line); the `let`-style "
            "factory gives each lambda its own captured value (0 1 2). The memo wrapper closes "
            "over `cache`: slow_double(4) is computed once, the second call returns the cached 8, "
            "and only 4 and 5 appear in the computed list. Finally the holder closure keeps a "
            "1000-row payload alive - the weak reference is still valid - and deleting the only "
            "function releases it: the reference turns None."
        ),
        "skeleton": """import weakref


def counter_factory():
    # TODO: return a function that increments and returns private state
    ...


shared = []
for i in range(3):
    shared.append(lambda: i)
# TODO: compare with a per-iteration capture and a default-argument fix

# TODO: a memo() decorator whose cache lives in the closure
# TODO: show a closure retaining an object, then release it
""",
        "implementation": """import weakref


def counter_factory():
    count = 0

    def increment():
        nonlocal count
        count += 1
        return count

    return increment


first = counter_factory()
second = counter_factory()
print("counters:", first(), first(), second())  # each factory call owns its state

# var-style: one shared binding, read when the callback finally runs.
shared = []
for i in range(3):
    shared.append(lambda: i)
print("var-style:", [fn() for fn in shared])

# let-style: a fresh binding per iteration.
per_iteration = []
for i in range(3):
    per_iteration.append((lambda captured: lambda: captured)(i))
print("let-style:", [fn() for fn in per_iteration])

default_arg = [lambda i=i: i for i in range(3)]
print("default-arg fix:", [fn() for fn in default_arg])


calls = []


def memo(fn):
    cache = {}  # captured: lives as long as the returned wrapper

    def wrapper(n):
        if n not in cache:
            calls.append(n)
            cache[n] = fn(n)
        return cache[n]

    return wrapper


@memo
def slow_double(n):
    return n * 2


print("memo:", slow_double(4), slow_double(4), slow_double(5), "computed:", calls)


class Payload:
    def __init__(self, rows):
        self.rows = rows


def make_holder():
    data = Payload([0] * 1000)
    ref = weakref.ref(data)

    def size():
        return len(data.rows)

    return size, ref


size, ref = make_holder()
print("alive while the closure exists:", ref() is not None, "size:", size())
del size
print("alive after the closure is dropped:", ref() is not None)
""",
        "line_notes": [
            "nonlocal is the explicit statement that increment writes the enclosing binding instead of creating a local.",
            "The two factory calls return two functions with two separate environments - that is why the third printed number is 1.",
            "The var-style lambda reads `i` when called, so it sees the final value; the binding, not the value, was captured.",
            "The lambda factory creates a new scope per call, so each inner lambda captures a different binding - the same mechanism as let.",
            "The default argument `i=i` evaluates at definition time and copies the current value into a fresh per-function binding.",
            "memo's cache is reachable only through wrapper, and wrapper is reachable through the module-level name - the closure is the cache's owner.",
            "The weak reference proves retention: while `size` exists, the payload exists; after `del size`, the environment is freed.",
        ],
        "expected_output": """counters: 1 2 1
var-style: [2, 2, 2]
let-style: [0, 1, 2]
default-arg fix: [0, 1, 2]
memo: 8 8 10 computed: [4, 5]
alive while the closure exists: True size: 1000
alive after the closure is dropped: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a search box fires a request on every keystroke even though it is wrapped "
            "in a debounce. Read the helper: `function debounce(fn, ms) { return (...args) => "
            "{ let timer; clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); }; }`. "
            "The bug is a scope bug, not a timer bug: `let timer` is declared inside the returned "
            "function, so every call gets a fresh binding, clearTimeout receives undefined and "
            "nothing is ever cancelled. Diagnose by logging the timer id per call - they are all "
            "different - then move the declaration outside the returned function so all calls "
            "share one captured binding. A second, quieter closure bug in the same file: "
            "`element.addEventListener('click', () => render(hugeState))` is added on every "
            "render and never removed, so every listener keeps its own captured hugeState alive. "
            "Keep a reference to the handler, or use an AbortController, and remove it on cleanup. "
            "Both bugs are fixed by asking 'which binding does this function capture, and how "
            "long does it live?', not by staring at the timer."
        ),
        "followups": [
            {
                "q": "Does a closure copy the value at creation time?",
                "a": "No - it captures the binding, the variable itself. If the outer code assigns a new value later, the closure reads the new value when it runs. That is why the var-loop prints the final index and why a debounce timer id works at all: every call sees the same variable. When you want a snapshot, copy deliberately: a per-iteration `let`, a factory call, a default parameter, or a local const. The misconception 'closures copy values' is exactly the bug in the loop question.",
            },
            {
                "q": "Why does a var loop print 3 3 3 while let prints 0 1 2?",
                "a": "`var` is function-scoped: one binding exists for the whole loop, and each callback captures that same binding, so when the callbacks run after the loop they all read the final value. `let` in a loop header gets a fresh binding per iteration - the spec copies the previous value into the new environment at the start of each iteration - so each callback captures its own. The pre-let fixes are the same idea: an IIFE or a default parameter creates a fresh binding per iteration. This is the canonical demonstration that closures capture variables, not values.",
            },
            {
                "q": "How can a closure leak memory?",
                "a": "A closure keeps its whole environment reachable as long as the function object is reachable. A listener added on every render, a setInterval whose callback captures a large array, or a global cache of memoised functions all pin their captured data. The leak is not the closure itself but an unintended long-lived reference to it. Fixes: remove listeners (keeping the handler reference or using AbortController), clear timers, bound caches, and null out large captures when done. Engines can optimise unused captures, but that is an implementation detail you must not rely on.",
            },
            {
                "q": "What is the module pattern?",
                "a": "An IIFE that creates a private environment and returns an object exposing only the functions that should be public: `const counter = (() => { let n = 0; return { inc: () => ++n, get: () => n }; })();`. The returned methods share the private binding, and nothing else can touch it - encapsulation without classes. ES modules are the modern successor for file-level privacy, but the pattern is still the clearest small example of closures as state containers, and it appears in every 'implement a private counter' interview question.",
            },
            {
                "q": "Implement debounce and explain what the closure holds.",
                "a": "`function debounce(fn, ms) { let timer; return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); }; }`. The returned function closes over one `timer` binding shared by all calls: each call cancels the previous timer and schedules a new one, so fn runs only after ms of quiet. It also closes over fn and ms. The classic bug is declaring timer inside the returned function, which makes it per-call and cancels nothing. Variations: leading/trailing options, a cancel method exposing clearTimeout, and flushing the pending call.",
            },
        ],
        "spoken_answer": (
            "A closure is a function plus the lexical environment it was defined in. Because the "
            "function keeps a reference to that environment, it can read and write variables that "
            "outlive the call - that is how a counter factory keeps private state, how memoisation "
            "keeps a cache and how debounce keeps a timer id. The important subtlety is that it "
            "captures bindings, not values: if the variable changes later, the closure sees the "
            "new value, which is exactly why a var loop prints the final index three times while "
            "let gives each iteration its own binding. The cost is retention - as long as the "
            "function is reachable, everything it captured is reachable too, so listeners and "
            "timers must be cleaned up. In Python I hit the same thing with late binding and fix "
            "it with a default argument or a factory."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js wraps everything in an IIFE and the countdown closure captures `remaining` and `node`. Why per node, and what happens to that state when the interview page navigates?",
                "a": "forEach over [data-countdown] creates one environment per element, so two countdown widgets on one page do not share `remaining` - the same independence as two counter factories. On navigation the whole document is torn down, the timer is cancelled with it and the closure becomes unreachable; the only leak risk is a long-lived interval that captures a removed DOM node, which does not happen here because each tick schedules exactly one successor and stops at zero. See lines 5-23 of app/coach/static/coach.js.",
            },
            {
                "q": "The character counter in app/coach/static/coach.js defines `update` inside forEach and passes it to addEventListener. What exactly does `update` capture, and why is a second counter unaffected?",
                "a": "It captures `node` and `target` from the per-element iteration scope, so each listener writes to its own counter element and reads its own textarea. If `update` were defined once outside the loop, both counters would point at the last pair - the var-loop bug in a different costume. The initial `update()` call also shows that the closure runs correctly before any input event. See the counter block at lines 51-60.",
            },
            {
                "q": "app/api/static/app.js registers an async click handler with `event.target.closest('[data-copy]')` and an await inside. Is `event` still valid after the await?",
                "a": "In this handler yes, because it only reads `event.target` before the await and uses `target` afterwards - the closure captured the element, not the event. But `event` objects can be reused or invalidated by the browser after dispatch, so relying on `event` after an await is a real hazard; copy the fields you need before awaiting. This is the closure-plus-async version of the stale-value problem. See lines 2-15 of app/api/static/app.js.",
            },
            {
                "q": "app/coach/static/coach.js uses one `dirty` variable shared by an input listener, a submit listener and beforeunload. Why is a shared closure binding the right choice here, and what would a per-call copy break?",
                "a": "The three listeners must observe the same state: input sets it, submit clears it, unload reads it. A single binding in the IIFE is exactly that shared cell. If each handler captured a copy (a value passed at registration time), the unload handler would forever see dirty=false and never warn - the same capture-by-value mistake as the loop bug, but silent instead of loud. See lines 37-49 of app/coach/static/coach.js.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then delete `nonlocal count` and predict both the error and "
            "why it happens before running. Convert the var-style loop to an IIFE fix and compare "
            "it with the default-argument version. Finally, give the memo wrapper a maxsize and "
            "evict the oldest entry - explain why the eviction must live inside the closure."
        ),
        "common_errors": [
            "Saying a closure 'copies the value' instead of capturing the binding.",
            "Declaring a debounce timer inside the returned function so it is per call.",
            "Adding listeners in a render function without removing them.",
            "Memoising on mutable arguments and serving stale results.",
            "Assuming unused captured variables are always garbage-collected by the engine.",
        ],
        "modifications": [
            "Add a reset() method to the counter that shares the same binding, proving two functions can close over one environment.",
            "Make the memo cache bounded and show which entry is evicted after four distinct arguments.",
            "Rewrite the retention demo with an event-listener style registry and release it explicitly.",
        ],
        "challenge": (
            "Implement a once(fn) helper, a debounce with a cancel method and a throttle with "
            "leading and trailing options, all sharing one small utility that holds the timer - "
            "and write a test for each that proves the closure state is shared across calls."
        ),
        "interview": [
            {"q": "What is a closure, and what does it capture?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does this loop print the same number three times?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Implement debounce and explain how it remembers the timer.", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-channels": {
        "depth": "full",
        "intro": (
            "In one sentence: a channel is a typed, synchronising queue - an unbuffered send "
            "rendezvous with a receiver, a buffered send decouples up to capacity - and select is "
            "how one goroutine waits on several at once, which is why ownership and closing rules "
            "matter more than syntax. This topic covers the semantics, a cooperative scheduler "
            "model, real rendezvous and timeout traces, a goroutine-leak debugging case and the "
            "follow-ups."
        ),
        "what": (
            "Go's built-in concurrency primitives. A channel carries values of one type between "
            "goroutines and synchronises them: a send blocks until the value is received (or "
            "buffered), a receive blocks until a value is available. close signals that no more "
            "values will be sent. select waits on several send/receive cases, picks uniformly at "
            "random among the ready ones, and supports a default for non-blocking checks. "
            "Directional types (chan<-, <-chan) encode who may send and who may receive."
        ),
        "why": (
            "Channels are the 'share memory by communicating' half of Go's concurrency story and "
            "the source of its most common production incidents: goroutines blocked forever on a "
            "send nobody receives, a send on a closed channel, a timeout that leaks timers. "
            "Interviews probe the semantics - what blocks, who closes, what select chooses - "
            "because using channels correctly requires an ownership model, not just syntax. The "
            "same reasoning maps to queues, backpressure and cancellation in any language."
        ),
        "where": [
            "Worker pools consuming a jobs channel",
            "Timeouts and cancellation with select and a timer",
            "Fan-in and fan-out between pipeline stages",
            "A semaphore or bounded buffer via a buffered channel",
        ],
        "how": [
            "Create with make(chan T) or make(chan T, n): capacity is fixed at creation and never changes.",
            "Unbuffered send: both sides must meet - the sender blocks until a receiver is ready, so the send is also a synchronisation point.",
            "Buffered send: succeeds while the buffer has room; blocks when full. Receive takes from the buffer; blocks when empty.",
            "close(ch): the receiver gets the zero value with ok=false, and range ends. Sending on a closed channel panics; closing twice panics; receiving from a closed channel is fine.",
            "Only the sender closes, because only the sender knows no more values are coming - the ownership rule that prevents double close and send-after-close.",
            "select: evaluates every case, runs one ready case; if several are ready it picks uniformly at random; with no ready case it blocks, or runs default when present.",
            "A nil channel blocks forever, so a select case on a nil channel is effectively disabled - useful to turn a timeout or done case off.",
            "Memory visibility: a send happens-before the corresponding receive completes, so the value and everything written before the send is visible after the receive.",
            "Cancellation: a done channel or context closes to broadcast 'stop' to every goroutine; the usual pattern is `select { case <-ctx.Done(): return; case jobs <- job: }`.",
            "Leaks: a goroutine blocked on a send forever is unreachable and never freed - give the channel a buffer, drain it, or cancel it.",
        ],
        "tradeoffs": [
            "Unbuffered vs buffered: unbuffered gives strict rendezvous and natural backpressure; buffered absorbs bursts and decouples lifetimes, but a large buffer hides backpressure and retains memory. Start unbuffered unless you can name why the buffer is needed.",
            "Channel vs mutex: a channel models ownership transfer and pipelines; a mutex models guarding shared state. For a simple counter, a mutex is simpler; for 'hand this work to that goroutine', a channel is clearer.",
            "close vs done vs context: close broadcasts and is one-shot; a done channel is the same idea; context adds deadlines and request values. Use context for request cancellation and a closed channel for pipeline completion.",
            "select timeout vs context deadline: time.After is one line but allocates a timer per call; a context or a reusable time.Timer is cheaper in loops.",
            "Buffer size: too small blocks producers, too large turns a bug into a memory problem. Measure; a buffer of 1 is often just enough to avoid a leak.",
            "Random select: ready cases are chosen at random by design (no starvation guarantee needed by the program), so never rely on a priority order - use nested selects if you need one.",
        ],
        "architecture": [
            "goroutines: independent stacks, cooperatively scheduled by the Go runtime onto OS threads",
            "channel: buffer ring + blocked sender queue + blocked receiver queue + closed flag",
            "select: a wait on multiple channel operations; ready cases chosen at random, nil cases disabled, default when none are ready",
            "ownership: sender closes; receivers range; done/context broadcasts cancellation; WaitGroup waits for completion",
        ],
        "worked_example": (
            "The rendezvous trace: the sender logs and yields a send on an unbuffered ping; with no "
            "receiver waiting it blocks. The receiver logs, then receives - the scheduler hands "
            "the value directly from the blocked sender, resumes both, and the log shows "
            "'direct from blocked sender' before 'sender: after send'. With capacity 2 the same "
            "producer completes two sends without blocking ('buffered 1/2', '2/2') and blocks on "
            "the third; when the consumer takes one value, the blocked value is moved into the "
            "freed slot ('unblocked into buffer'). After close, a buffered value is still received "
            "first, and only then does the reader see the zero value with ok=false and stop."
        ),
        "skeleton": """from collections import deque


class Channel:
    # TODO: capacity, buffer, senders, receivers, closed
    ...


class Scheduler:
    # TODO: ready queue, send()/recv()/close() with blocking,
    # and select() over cases
    ...


# TODO: run the same producer/consumer with capacity 0 and 2,
# and a select with a timeout channel
""",
        "implementation": """from collections import deque


class Channel:
    def __init__(self, name, capacity=0):
        self.name = name
        self.capacity = capacity
        self.buffer = deque()
        self.closed = False
        self.senders = deque()    # (goroutine, value) blocked on a send
        self.receivers = deque()  # goroutines blocked on a receive
        self.selectors = []      # ids of goroutines blocked in select on this channel


class Scheduler:
    def __init__(self):
        self.ready = deque()
        self.inbox = {}   # id(goroutine) -> value to send on resume
        self.selects = {}  # id(goroutine) -> (goroutine, cases, has_default)
        self.log = []

    def spawn(self, goroutine):
        self.ready.append(goroutine)

    def resume(self, goroutine, value=None):
        self.inbox[id(goroutine)] = value
        self.ready.append(goroutine)

    def _recv_now(self, ch):
        if ch.buffer:
            value = ch.buffer.popleft()
            self.log.append(f"recv {value} from {ch.name}: from buffer")
            if ch.senders:
                sender, pending = ch.senders.popleft()
                ch.buffer.append(pending)
                self.log.append(f"send {pending} on {ch.name}: unblocked into buffer")
                self.resume(sender, True)
            return (value, True)
        if ch.senders:
            sender, value = ch.senders.popleft()
            self.log.append(f"recv {value} from {ch.name}: direct from blocked sender")
            self.resume(sender, True)
            return (value, True)
        if ch.closed:
            self.log.append(f"recv from {ch.name}: closed, zero value")
            return (None, False)
        return None

    def _send_now(self, ch, value):
        if ch.closed:
            raise RuntimeError(f"send on closed channel {ch.name}")
        if ch.receivers:
            receiver = ch.receivers.popleft()
            self.log.append(f"send {value} on {ch.name}: rendezvous with waiting receiver")
            self.resume(receiver, (value, True))
            return True
        if len(ch.buffer) < ch.capacity:
            ch.buffer.append(value)
            self.log.append(f"send {value} on {ch.name}: buffered ({len(ch.buffer)}/{ch.capacity})")
            return True
        return None

    def recv(self, goroutine, ch):
        result = self._recv_now(ch)
        if result is not None:
            self.resume(goroutine, result)
        else:
            ch.receivers.append(goroutine)
            self.log.append(f"recv on {ch.name}: blocked")
        self._wake_selects(ch)

    def send(self, goroutine, ch, value):
        if self._send_now(ch, value):
            self.resume(goroutine, True)
        else:
            ch.senders.append((goroutine, value))
            self.log.append(f"send {value} on {ch.name}: blocked")
        self._wake_selects(ch)

    def close(self, ch):
        ch.closed = True
        self.log.append(f"close {ch.name}")
        while ch.receivers:
            self.resume(ch.receivers.popleft(), (None, False))
        self._wake_selects(ch)

    def _ready(self, case):
        kind, ch = case[0], case[1]
        if kind == "recv":
            return bool(ch.buffer or ch.senders or ch.closed)
        return not ch.closed and (bool(ch.receivers) or len(ch.buffer) < ch.capacity)

    def _perform(self, goroutine, index, cases):
        kind, ch = cases[index][0], cases[index][1]
        if kind == "recv":
            payload = self._recv_now(ch)
        else:
            payload = (True,) if self._send_now(ch, cases[index][2]) else (False,)
        self.resume(goroutine, (index, payload))
        self._wake_selects(ch)

    def select(self, goroutine, cases, has_default):
        for index, case in enumerate(cases):
            if self._ready(case):
                self._perform(goroutine, index, cases)
                return
        if has_default:
            self.resume(goroutine, (None, None))
            return
        self.selects[id(goroutine)] = (goroutine, cases, has_default)
        for case in cases:
            case[1].selectors.append(id(goroutine))
        self.log.append("select: blocked on all cases")

    def _wake_selects(self, ch):
        for gid in list(ch.selectors):
            if gid not in self.selects:
                continue
            goroutine, cases, has_default = self.selects.pop(gid)
            for case in cases:
                if gid in case[1].selectors:
                    case[1].selectors.remove(gid)
            for index, case in enumerate(cases):
                if self._ready(case):
                    self._perform(goroutine, index, cases)
                    break
            else:
                self.selects[gid] = (goroutine, cases, has_default)
                for case in cases:
                    case[1].selectors.append(gid)

    def run(self, limit=100):
        start = len(self.log)
        while self.ready and limit:
            limit -= 1
            goroutine = self.ready.popleft()
            try:
                if id(goroutine) in self.inbox:
                    op = goroutine.send(self.inbox.pop(id(goroutine)))
                else:
                    op = next(goroutine)
            except StopIteration:
                continue
            kind = op[0]
            if kind == "send":
                self.send(goroutine, op[1], op[2])
            elif kind == "recv":
                self.recv(goroutine, op[1])
            elif kind == "close":
                self.close(op[1])
            elif kind == "log":
                self.log.append(op[1])
                self.resume(goroutine)
            elif kind == "select":
                self.select(goroutine, op[1], op[2])
        return self.log[start:]


print("--- unbuffered rendezvous ---")
s = Scheduler()
ping = Channel("ping")


def sender():
    yield ("log", "sender: before send")
    yield ("send", ping, "hello")
    yield ("log", "sender: after send")


def receiver():
    yield ("log", "receiver: before recv")
    value, ok = yield ("recv", ping)
    yield ("log", f"receiver: got {value!r} ok={ok}")


s.spawn(sender())
s.spawn(receiver())
print("\\n".join(s.run()))

print("--- buffered capacity 2 ---")
s = Scheduler()
jobs = Channel("jobs", 2)


def producer():
    for i in range(3):
        yield ("send", jobs, i)
    yield ("log", "producer: done")


def consumer():
    for _ in range(3):
        value, ok = yield ("recv", jobs)
        yield ("log", f"consumer: got {value}")


s.spawn(producer())
print("\\n".join(s.run()))
print("-- producer blocked; now the consumer arrives --")
s.spawn(consumer())
print("\\n".join(s.run()))

print("--- close signals completion ---")
s = Scheduler()
done = Channel("done", 1)


def one_writer():
    yield ("send", done, 1)
    yield ("close", done)


def reader_until_closed():
    while True:
        value, ok = yield ("recv", done)
        if not ok:
            yield ("log", "reader: closed, stop")
            return
        yield ("log", f"reader: {value}")


s.spawn(one_writer())
s.spawn(reader_until_closed())
print("\\n".join(s.run()))

print("--- select with timeout ---")
s = Scheduler()
job_ch = Channel("jobs")
timeout = Channel("timeout", 1)  # buffered so the timer never leaks on timeout


def worker():
    index, payload = yield ("select", [("recv", job_ch), ("recv", timeout)], False)
    if index == 0:
        yield ("log", f"worker: got job {payload[0]}")
    else:
        yield ("log", "worker: timed out")


def timer():
    yield ("log", "timer: firing")
    yield ("send", timeout, True)


s.spawn(worker())
s.spawn(timer())
print("\\n".join(s.run()))

print("--- select with default ---")
s = Scheduler()
empty = Channel("empty")


def poller():
    index, _ = yield ("select", [("recv", empty)], True)
    yield ("log", f"poller: nothing ready, index={index}")


s.spawn(poller())
print("\\n".join(s.run()))
""",
        "line_notes": [
            "A send only becomes a ready case when a receiver waits (unbuffered) or the buffer has room - the two rules at the heart of the model.",
            "The blocked-sender queue is why close/recv can hand a value straight to the receiver: the sender is parked with its value.",
            "Moving a blocked sender's value into a freed buffer slot is exactly what the Go runtime does on a buffered receive.",
            "close wakes every blocked receiver with the zero value and ok=False; ranging over a channel is this loop.",
            "select registers the goroutine on all cases and re-checks readiness when any channel changes - the model of waiting on several operations at once.",
            "The timeout channel is buffered (capacity 1): a timer that fires after the select chose another case can still complete its send instead of leaking forever.",
            "run() returns only the new log lines so each scenario can be printed separately while the scheduler keeps its state.",
        ],
        "expected_output": """--- unbuffered rendezvous ---
sender: before send
receiver: before recv
send hello on ping: blocked
recv hello from ping: direct from blocked sender
sender: after send
receiver: got 'hello' ok=True
--- buffered capacity 2 ---
send 0 on jobs: buffered (1/2)
send 1 on jobs: buffered (2/2)
send 2 on jobs: blocked
-- producer blocked; now the consumer arrives --
recv 0 from jobs: from buffer
send 2 on jobs: unblocked into buffer
producer: done
consumer: got 0
recv 1 from jobs: from buffer
consumer: got 1
recv 2 from jobs: from buffer
consumer: got 2
--- close signals completion ---
send 1 on done: buffered (1/1)
recv 1 from done: from buffer
close done
reader: 1
recv from done: closed, zero value
reader: closed, stop
--- select with timeout ---
select: blocked on all cases
timer: firing
send True on timeout: buffered (1/1)
recv True from timeout: from buffer
worker: timed out
--- select with default ---
poller: nothing ready, index=None""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a worker service stops making progress; memory climbs, CPU is flat, and "
            "requests hang. Send SIGQUIT or fetch the goroutine profile: hundreds of goroutines "
            "are parked at `chan send` on the same unbuffered results channel. The consumer "
            "returned early on the first error, so nobody receives, and every worker that "
            "finished is blocked forever holding its job and its payload - a goroutine leak, not "
            "a deadlock of the whole program. The fix is ownership and cancellation: the consumer "
            "must keep draining until producers finish, or the producers must select on a done "
            "channel and return, or the results channel gets enough buffer for the worst case. "
            "Then prove it with a test that checks runtime.NumGoroutine returns to baseline after "
            "the error path. A second classic: a receiver closes the channel 'when it is done', "
            "and the next producer send panics - only the sender may close, and only when no more "
            "sends are possible."
        ),
        "followups": [
            {
                "q": "Buffered or unbuffered - how do you decide?",
                "a": "Start unbuffered: it gives a rendezvous, so the sender knows the receiver has the value and backpressure is immediate. Add a buffer only for a stated reason: absorbing a burst, avoiding a goroutine leak when the receiver may exit, or decoupling producer and consumer lifetimes. Each slot is memory and each extra slot delays backpressure, which can hide a slow consumer until the queue is huge. If you cannot say why the buffer is 10, it should be 0 or 1.",
            },
            {
                "q": "Who should close a channel, and why can it not be the receiver?",
                "a": "The sender - or a single coordinator after all senders finish. Closing means 'no more values will be sent', and only the sending side knows that. A receiver closing is a race: another sender may send after the close and panic. That is why the common worker-pool shape is: producers send, a closer goroutine waits on a WaitGroup and closes, consumers range until the channel closes. Never close from both sides, never close twice, and never send on a channel you do not own.",
            },
            {
                "q": "What does select do when several cases are ready?",
                "a": "It picks one uniformly at random. That is deliberate: it gives no case priority, so a busy channel cannot starve the others, but it also means you cannot rely on an order - a select with both a job and a done ready may take either. If you need priority, nest: first a non-blocking select on the high-priority case, then the blocking select. A default case runs only when nothing else is ready, and a nil channel case is never ready.",
            },
            {
                "q": "How do you implement a timeout, and what leaks with time.After in a loop?",
                "a": "`select { case v := <-ch: ...; case <-time.After(d): ... }`. time.After creates a timer that fires even if the select took the other case, and its channel and timer are retained until it fires - in a hot loop with a long timeout that is a lot of retained timers. Use time.NewTimer, call Stop() (and drain when needed) on the other branch, or use a context with a deadline that is cancelled when the work completes. The second half of the answer - measuring the leak - is what distinguishes a memorised idiom from understanding.",
            },
            {
                "q": "How do you prevent goroutine leaks?",
                "a": "Every goroutine needs a way to exit: a done/context channel it selects on, a channel that will be closed, or a bounded amount of work. The classic leak is a send nobody receives; give the channel a buffer or make the sender select on cancellation. Close what you own, drain what you must, and test with runtime.NumGoroutine or goleak after the error paths. In reviews, grep for `go func` and ask of each one: what makes this stop?",
            },
        ],
        "spoken_answer": (
            "A channel is a typed queue that also synchronises. Unbuffered means the sender and "
            "receiver rendezvous; buffered means the sender can run ahead up to capacity and then "
            "blocks. Sends block when full or unready, receives block when empty, and close "
            "broadcasts completion: receivers get the zero value with ok=false and range ends. "
            "Only the sender closes, because only it knows no more values will come. select waits "
            "on several operations at once, picks randomly among the ready ones, supports default "
            "for non-blocking checks, and disables nil cases. A send happens-before the matching "
            "receive, which gives memory visibility. In practice I use channels for ownership "
            "transfer, pipelines and cancellation, and a mutex for guarding a simple counter. The "
            "bug I always check for is the blocked sender nobody receives - that goroutine is "
            "leaked forever, so every send needs a buffer, a drainer or a done case."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py guards _run_state with a threading.Lock and checks is_running() before starting a BackgroundTasks job. What race remains, and how would a channel-based design differ?",
                "a": "The check and the set are not one atomic operation: two requests can both see running=False before the background job sets it, so two daily runs start. The lock only protects the individual reads/writes inside job(). A Go fix would be a single owner goroutine receiving start commands on a channel - the actor pattern - or an atomic compare-and-swap on the state. The channel version serialises the decision by construction instead of by remembering to hold a lock. See _run_state, _run_lock and trigger_run in app/api/routes.py (lines 66-68 and 605-628).",
            },
            {
                "q": "app/server.py starts uvicorn in a daemon thread, polls `self.server.started`, and stop() sets should_exit then joins with a timeout. What are the Go analogues?",
                "a": "The started flag is a one-shot readiness signal - a done channel closed when the server is up - and should_exit is a cancellation channel or context. thread.join(timeout) is a WaitGroup wait with a timeout, or a select on a done channel plus time.After. The Python code polls with time.sleep(0.2) because it has no select over 'thread finished' and 'timeout'; Go would select on both directly. The context-manager __enter__/__exit__ is the ownership boundary, analogous to defer cancel() plus defer wg.Wait(). See ServerThread in app/server.py (lines 15-51).",
            },
            {
                "q": "app/coach/coding.py runs a submission with a subprocess timeout and cleans up in finally. Which channel/context idea does the timeout implement?",
                "a": "It is a deadline: the parent waits for the child up to a limit, then abandons it - the same shape as select on a result channel and <-ctx.Done(). The finally block is the guaranteed cleanup that Go's defer gives you. The subtle difference: Python kills the process and reaps it; a Go implementation must also ensure the goroutine reading the pipe can exit, or it leaks - which is exactly the 'blocked sender' lesson. See _run_python in app/coach/coding.py (lines 211-290).",
            },
            {
                "q": "app/api/routes.py runs run_daily inside a background task with its own session_scope. Why does that ownership boundary matter for cancellation?",
                "a": "The background job owns a database session for its whole lifetime, and session_scope commits or rolls back then closes it in finally - the same 'one owner, deterministic release' rule as closing a channel from the sender. If the job were cancelled without unwinding through the context manager, the session and connection would leak. In Go this would be a goroutine with defer cancel() and defer rows.Close(); in Python the context manager is the defer. See trigger_run's job() in app/api/routes.py (lines 611-625) and session_scope in app/db/base.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the buffered channel to capacity 1 and predict "
            "every log line before running. Then make the timer fire before the worker selects - "
            "it should choose the timeout case - and finally remove the buffer from the timeout "
            "channel and explain the leak you created."
        ),
        "common_errors": [
            "Closing a channel from the receiver, then panicking on the next send.",
            "Assuming a send on a closed channel returns an error instead of panicking.",
            "Using select when a plain receive would do, and adding default as a busy loop.",
            "Leaking a goroutine blocked on a send nobody will ever receive.",
            "Using time.After in a hot loop and retaining timers.",
        ],
        "modifications": [
            "Add a done channel and make the producer select between sending and cancellation.",
            "Implement a worker pool with two consumers and a WaitGroup-style closer.",
            "Give select two ready cases and run it several times to show the random choice.",
        ],
        "challenge": (
            "Build a fan-out/fan-in pipeline: one producer, three workers, one collector, with "
            "cancellation on the first error. Prove no goroutine is left blocked by checking the "
            "scheduler's queue after the run, and explain who closes each channel."
        ),
        "interview": [
            {"q": "What is the difference between a buffered and an unbuffered channel?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Who closes a channel, and what happens if you send on a closed one?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you implement a timeout with select?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-rust-ownership": {
        "depth": "full",
        "intro": (
            "In one sentence: every Rust value has exactly one owner, assignment and calls "
            "transfer ownership instead of copying, and the value is dropped deterministically "
            "when its owner leaves scope - a compile-time discipline that replaces a garbage "
            "collector. This topic covers the rules, moves vs copies vs clones, drop order, a "
            "runnable ownership tracker, a real 'use of moved value' debugging case and the "
            "follow-ups."
        ),
        "what": (
            "Rust's memory model: each value has one owner; when the owner goes out of scope the "
            "value is dropped (its destructor runs, then its memory is released). Passing a value "
            "to a function or assigning it moves it - the source binding becomes invalid at "
            "compile time. Types that are cheap to copy bitwise implement Copy and are copied "
            "instead; anything with a heap buffer (String, Vec, Box) moves unless you call "
            "clone explicitly. Borrowing (&T, &mut T) lets code use a value without taking "
            "ownership."
        ),
        "why": (
            "Ownership is the answer to 'how do you get memory safety without a GC?', and it is "
            "the first thing a Rust interview probes: why this program does not compile, when to "
            "clone, who frees the buffer, what Drop guarantees. It also explains the ergonomics: "
            "most friction in Rust is a real ownership question the compiler is forcing you to "
            "answer. The same reasoning - who owns this resource, when is it released - applies "
            "in every language, which is why the concept transfers even if the syntax does not."
        ),
        "where": [
            "Passing a String to a function and using it afterwards",
            "Returning a newly built struct from a constructor",
            "Collections that own their elements",
            "Shared configuration behind Rc or Arc",
        ],
        "how": [
            "Each value has exactly one owner binding; there is no second alias that can free it.",
            "Assignment, passing by value and pushing into a collection move the value - the original binding is invalid afterwards, checked at compile time.",
            "Copy types (integers, bool, char, floats, shared references) are copied bitwise; the original stays usable because there is no heap resource to double-free.",
            "Clone is explicit: String::clone allocates and copies the buffer, while Rc::clone only increments a reference count - same method name, very different cost.",
            "When the owner leaves scope, Drop runs (files close, locks release, memory frees), then the stack slot goes away.",
            "Drop order: local variables in reverse declaration order; struct fields in declaration order; early drop(x) runs it immediately.",
            "Functions can take ownership (String), borrow (&str, &String, &mut T) or return ownership - the signature is the contract.",
            "Shared ownership is opt-in: Rc<T> (single-threaded) or Arc<T> (thread-safe) keep a count; interior mutability (Cell, RefCell, Mutex) allows mutation through shared ownership.",
            "Rc cycles leak because each node keeps the other's count above zero - use Weak for back edges; mem::forget also leaks, safely.",
        ],
        "tradeoffs": [
            "Move vs clone: moving is free but ends the source's life; cloning is explicit cost (allocation and copy) but keeps both. Clone to satisfy the borrow checker is usually a design smell to investigate, not the first fix.",
            "Borrow vs own in APIs: taking &str or &T is more flexible for callers and avoids copies; taking ownership is right when the function stores or consumes the value. Choose by what the function does with it.",
            "Box vs Rc vs Arc: Box is unique heap ownership, Rc is shared single-threaded, Arc is shared across threads with atomic counts. Arc costs atomics; Rc is not Send.",
            "Deterministic drop vs GC: Rust frees exactly at scope end (predictable, RAII), while a tracing GC frees eventually and handles cycles automatically. Rust's price is annotation and compile errors; its reward is no pause and no cycles-by-accident.",
            "Compile-time checks vs runtime checks: RefCell moves the borrow rule to runtime (panic on violation) to allow interior mutability; the Mutex does the same with blocking.",
            "Ownership ergonomics vs safety: the compiler rejects aliasing plus mutation, which is frustrating in graph and GUI code - the escape hatches (indices, Rc/RefCell, arenas) each trade safety or clarity.",
        ],
        "architecture": [
            "stack: a binding owns either an inline value or a pointer to a heap allocation",
            "heap: String/Vec/Box buffers, reference-counted Rc/Arc control blocks",
            "move: bitwise copy of the value into the new slot plus invalidation of the source (the compiler may elide the copy)",
            "scope exit: drop glue runs in reverse declaration order; Drop implementations release external resources",
        ],
        "worked_example": (
            "Trace the ownership tracker. main creates String#1 and uses it - fine. The move to "
            "greet changes the owner, so main's next borrow fails with 'borrow of moved value "
            "(owner is greet)' - in real Rust that is a compile error, not a runtime one. When "
            "greet's scope ends, String#1 is dropped. Then main clones Config#2 into "
            "Config.clone#3: two independent owners, and when main returns both are dropped in "
            "reverse order (clone#3 first, then #2). A separate scope allocates First, Second, "
            "Third and drops them Third, Second, First - exactly the reverse of declaration. The "
            "lesson: the lifetime of a value is a property of its owner's scope, not of the "
            "variable name."
        ),
        "skeleton": """class Tracker:
    # TODO: new(owner, name), use(id, owner), move(id, from, to),
    # clone(id, owner), drop_scope(owner), live()
    ...


t = Tracker()
name = t.new("main", "String")
# TODO: move it to greet, show the borrow error, drop greet's scope
# TODO: clone a Config and drop main's scope
# TODO: show reverse drop order
""",
        "implementation": """class Tracker:
    \"\"\"A tiny model of Rust's ownership rules checked at compile time.\"\"\"

    def __init__(self):
        self.values = {}
        self.next_id = 1

    def new(self, owner, name):
        vid = self.next_id
        self.next_id += 1
        self.values[vid] = {"name": name, "owner": owner, "alive": True}
        return vid

    def use(self, vid, owner):
        value = self.values[vid]
        if not value["alive"]:
            raise RuntimeError(f"borrow of dropped value {value['name']}#{vid}")
        if value["owner"] != owner:
            raise RuntimeError(
                f"borrow of moved value {value['name']}#{vid} (owner is {value['owner']})"
            )
        return value["name"]

    def move(self, vid, from_owner, to_owner):
        self.use(vid, from_owner)
        self.values[vid]["owner"] = to_owner
        return f"move {self.values[vid]['name']}#{vid}: {from_owner} -> {to_owner}"

    def clone(self, vid, owner):
        name = self.use(vid, owner)
        copy = self.new(owner, name + ".clone")
        return copy, f"clone {name}#{vid} -> {name}.clone#{copy}"

    def drop_scope(self, owner):
        dropped = []
        for vid in sorted(self.values, reverse=True):  # reverse declaration order
            value = self.values[vid]
            if value["alive"] and value["owner"] == owner:
                value["alive"] = False
                dropped.append(f"{value['name']}#{vid}")
        return dropped

    def live(self):
        return [f"{v['name']}#{vid}" for vid, v in self.values.items() if v["alive"]]


t = Tracker()
name = t.new("main", "String")
print("used in main:", t.use(name, "main"))
print(t.move(name, "main", "greet"))
try:
    t.use(name, "main")
except RuntimeError as exc:
    print("compile error modelled:", exc)
print("dropped when greet returns:", t.drop_scope("greet"))
print("live:", t.live())

config = t.new("main", "Config")
copy, message = t.clone(config, "main")
print(message)
print("dropped when main returns:", t.drop_scope("main"))
print("live:", t.live())

t2 = Tracker()
t2.new("scope", "First")
t2.new("scope", "Second")
t2.new("scope", "Third")
print("locals drop in reverse order:", t2.drop_scope("scope"))
""",
        "line_notes": [
            "use() raises when the owner differs - the model of the compiler's 'borrow of moved value' error, which in Rust happens before the program runs.",
            "move() checks the source owner first: you cannot move a value you no longer own.",
            "clone() allocates a new id, so the two values have independent lifetimes - unlike Rc::clone, which would share one allocation.",
            "drop_scope() iterates ids in reverse: Rust drops locals in reverse declaration order.",
            "A dropped value stays in the table but alive=False, which is why a later use raises 'borrow of dropped value'.",
            "live() is the retained set: exactly what a heap profiler would show.",
        ],
        "expected_output": """used in main: String
move String#1: main -> greet
compile error modelled: borrow of moved value String#1 (owner is greet)
dropped when greet returns: ['String#1']
live: []
clone Config#2 -> Config.clone#3
dropped when main returns: ['Config.clone#3', 'Config#2']
live: []
locals drop in reverse order: ['Third#3', 'Second#2', 'First#1']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: `error[E0382]: borrow of moved value` inside a loop - the code worked once "
            "and stopped compiling when the loop was added. Read the compiler's full message: it "
            "names the move (into process(item) on the first iteration) and the later use. The "
            "value was moved on iteration one, so iteration two has nothing. Decide what the "
            "function really needs: if it only reads, change the parameter to &str or &T; if it "
            "must store the value, move it deliberately and stop using it afterwards; if both "
            "sides need it, clone once at the boundary and measure the cost. A second ownership "
            "bug is silent: an Rc cycle - parent holds Rc to child, child holds Rc to parent - "
            "so strong_count never reaches zero and the memory leaks. Diagnose with "
            "Rc::strong_count, fix with Weak on the back edge. The compiler catches the first; "
            "only a profiler or the count catches the second."
        ),
        "followups": [
            {
                "q": "Is a Rust move the same as a C++ move?",
                "a": "No. A C++ move calls a move constructor and leaves the source in a valid but unspecified state - using it afterwards compiles and may be wrong. A Rust move is (conceptually) a bitwise copy into the new location plus invalidation of the source at compile time: any later use is a compile error, and the compiler may elide the copy entirely. Rust has no move constructor; Drop runs on the destination at the end of its scope. The shared word hides different guarantees - that distinction is exactly what an interviewer wants.",
            },
            {
                "q": "When should you clone and when should you borrow?",
                "a": "Borrow when the function only reads or temporarily mutates: &T or &mut T costs nothing and keeps ownership at the call site. Clone when the callee must own the value for longer than the call - storing it, sending it to another thread, returning it - and the original is still needed. Cloning just to silence the borrow checker is a smell: it often hides a design where the ownership should move, or where the function should take a reference. When you do clone, know the cost: String clones allocate, Rc::clone is an increment.",
            },
            {
                "q": "What is Drop, and in what order does it run?",
                "a": "Drop is Rust's destructor trait: when an owner goes out of scope the value's drop glue runs, then its memory is released. Locals drop in reverse declaration order, struct fields in declaration order, and tuple elements in order; drop(x) runs it immediately. This determinism is the point: a MutexGuard unlocks at the end of its scope, a File closes then, without a finally block or a GC. It is the same RAII idea behind Python's context managers, enforced by the compiler rather than by convention.",
            },
            {
                "q": "Does Rust have a garbage collector?",
                "a": "No tracing collector. It has compile-time ownership plus deterministic Drop, and opt-in reference counting (Rc/Arc) that frees when the count reaches zero. The misconception - 'there must be a GC hidden behind the compiler' - is understandable because memory safety usually implies one. Reference counting is not a tracing GC: it cannot collect cycles, it costs an atomic increment for Arc, and it frees exactly at the last drop. That is why Rc cycles leak and why Weak exists.",
            },
            {
                "q": "What is the difference between Copy and Clone?",
                "a": "Copy is a marker for types whose duplication is just a bitwise copy - integers, bool, char, floats, arrays of Copy types, shared references - so assignment copies silently and the source stays usable. Clone is a method that may allocate and can be implemented by anyone: String::clone copies the heap buffer, Rc::clone bumps a count. Every Copy type implements Clone, but not the reverse. Types that manage a heap resource or a destructor cannot be Copy, because two owners would double-free.",
            },
        ],
        "spoken_answer": (
            "Rust's ownership model: every value has exactly one owner, and when that owner "
            "leaves scope the value is dropped - destructor then memory. Assigning or passing by "
            "value moves it and invalidates the source at compile time; small plain types are "
            "Copy and copy instead, and heap-owning types like String move unless you clone "
            "explicitly. You can borrow with &T or &mut T when you only need temporary access, "
            "and returning a value transfers ownership back out. Drop order is deterministic - "
            "locals in reverse declaration order - which is RAII: locks unlock and files close at "
            "scope end. Shared ownership is opt-in through Rc or Arc, with interior mutability "
            "through RefCell or Mutex, and Rc cycles leak. There is no garbage collector; the "
            "compiler proves the single-owner discipline, and the cost is that ownership "
            "questions surface as compile errors instead of runtime bugs."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope opens a Session, commits on success, rolls back on error and closes in finally. Map it onto Rust ownership and Drop.",
                "a": "The context manager is the owner: one Session per with-block, released deterministically on every exit path - the exact RAII contract of Drop. commit and rollback are explicit state transitions before release, like a value's Drop implementation doing work before freeing memory. If the session were stored in a module-level list instead, it would be an Rc-like shared owner that never drops - the leak from the Java topic. Rust would encode this as a guard type whose Drop closes the session. See session_scope in app/db/base.py (lines 48-58).",
            },
            {
                "q": "app/coach/coding.py creates a temp directory, runs a submission and removes the directory in a finally block. What is the Rust equivalent, and what happens on the timeout path?",
                "a": "It is exactly a Drop guard: a TempDir-like type whose destructor removes the directory. On the timeout path the function returns a RunResult from the except branch, and finally still runs - deterministic cleanup regardless of the exit path, which is the whole argument for RAII over manual cleanup. In Rust the tempdir crate's TempDir does this with Drop, and the subprocess handle closes on drop too. See _run_python in app/coach/coding.py (lines 216-290).",
            },
            {
                "q": "app/config.py caches one Settings object with @lru_cache(maxsize=1) and hands the same instance to every caller. Which Rust ownership type matches that, and what is the danger?",
                "a": "Rc<Settings> for shared single-threaded ownership, or Arc<Settings> across threads - many owners, one allocation, freed when the last handle drops. The danger is interior mutability: if callers can mutate the shared Settings, you need RefCell/Mutex (or Python's equivalent discipline), and the cache never reloads. The current code treats Settings as effectively immutable configuration, which is what makes sharing safe. See get_settings in app/config.py (lines 176-178).",
            },
            {
                "q": "app/server.py ServerThread is used with `with ServerThread(...) as server:` and __exit__ stops the thread. How is that ownership boundary different from just calling start() and stop() by hand?",
                "a": "The context manager guarantees stop() runs on every exit path, including an exception in the body - the same guarantee Drop gives a Rust guard, and the same reason MutexGuard exists instead of lock/unlock calls. Manual start/stop relies on the programmer remembering, and an exception between them leaks the thread. Rust makes the guarantee unconditional; Python makes it a convention that __exit__ implements. See ServerThread.__enter__/__exit__ in app/server.py (lines 45-51).",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the move and borrow from main after greet's "
            "scope - show it now succeeds. Add a second use of Config after its clone and explain "
            "why both ids are alive. Finally, make clone share the same id (an Rc instead of a "
            "deep copy) and describe what drop_scope should do differently."
        ),
        "common_errors": [
            "Believing Rust moves leave a usable-but-empty source, as in C++.",
            "Cloning everywhere to silence the borrow checker.",
            "Assuming Rc frees cycles automatically.",
            "Taking String instead of &str in a read-only function signature.",
            "Thinking ownership implies a hidden garbage collector.",
        ],
        "modifications": [
            "Model a borrow (&T) that does not change the owner, and show a use after move still fails.",
            "Add Rc with a reference count and demonstrate a parent/child cycle that never drops.",
            "Add a Copy type (an int) and show that assignment leaves both bindings usable.",
        ],
        "challenge": (
            "Model the drop order of a struct with three fields and a local Vec of structs, "
            "predict the exact order on scope exit, then verify against the real rustc "
            "behaviour in a playground and explain any difference."
        ),
        "interview": [
            {"q": "What are Rust's ownership rules and what do they buy you?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain a 'use of moved value' error and how you fix it.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you use Rc, Arc or Box?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
}
