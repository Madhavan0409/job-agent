"""Deep-topic batch CB: cloud, security, system design, testing and MLOps.

Hand-written lessons for six topics that had no deep blueprint: Redis,
privacy engineering, queues in system design, LLM-as-a-judge, data versioning
with DVC and prompt versioning. Each entry follows the schema in
``deep_topics``: prose, runnable code and the exact output that code produces.
The code is standard library only and simulates the systems it teaches;
nothing here touches the network, the filesystem or a real service.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-redis": {
        "depth": "full",
        "intro": (
            "In one sentence: Redis is an in-memory data-structure server whose speed comes from "
            "memory and whose correctness comes from TTL, eviction policy and atomic commands. "
            "This topic covers those three, working code for sessions, rate limits and locks, "
            "a real 'the counter never resets' bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Redis is a key-value store with data structures - strings, hashes, lists, sets, "
            "sorted sets, streams - held in memory, with optional persistence to disk. Commands "
            "execute one at a time on the main thread, so a single command is atomic. It is used "
            "as a cache, a counter store, a lock service, a queue and a rate limiter. It is not a "
            "durable primary database by default: RDB snapshots and AOF logs are configuration, "
            "and replication to replicas is asynchronous."
        ),
        "why": (
            "A disk-backed database is too slow for hot reads, per-request counters and "
            "coordination between workers, while memory is fast and the data structures are "
            "purpose-built. But memory is finite: without TTLs and an eviction policy the "
            "process grows until it is killed, and without atomic commands a counter or a lock "
            "has race windows that only appear under concurrency. Redis gives you the speed; "
            "you still own the policy."
        ),
        "where": [
            "Session and login state shared by several app workers",
            "Rate limiting per user or API key",
            "Distributed locks around a scheduled job",
            "Leaderboards and ranking with sorted sets",
            "Deduplication keys and short-lived idempotency tokens",
            "Hot-read cache in front of a relational database",
        ],
        "how": [
            "Choose the structure first: string for a counter, hash for an object, sorted set for a ranking, list or stream for a queue.",
            "Set a TTL on every cache entry and choose an eviction policy (allkeys-lru, volatile-lru, noeviction) deliberately.",
            "Watch used memory and evicted keys; maxmemory is a hard limit, not a suggestion.",
            "Make compound operations atomic: one command, a Lua script, or MULTI/EXEC - INCR followed by EXPIRE is two commands with a gap.",
            "For a lock: SET key owner NX EX seconds, and release with a compare-and-delete, never a bare DEL.",
            "For a rate limit: an atomic increment with the window expiry, or a sliding window in a sorted set.",
            "Decide the durability story: AOF everysec plus replicas plus backups, and accept the replication lag window.",
            "Plan invalidation: TTL as the backstop, explicit delete on write, and versioned keys when deletes race with reads.",
        ],
        "tradeoffs": [
            "Speed vs durability: memory is fast but a crash can lose the last writes unless AOF and replication are configured - and async replication can still lose them.",
            "TTL vs freshness: a longer TTL saves load but serves stale data; a shorter one is fresher but hammers the source.",
            "LRU vs LFU vs noeviction: LRU is simple but a scan of cold keys evicts hot ones; LFU protects frequent keys but adapts slowly; noeviction rejects writes instead of losing data.",
            "Cache-aside vs write-through: cache-aside is simple and tolerant of cache failure but has a stale window; write-through is fresher but couples writes to the cache.",
            "Single-command atomicity vs Lua: Lua makes a compound operation atomic but blocks the server while it runs and is harder to debug.",
            "RDB vs AOF: RDB is compact and fast to load but loses minutes; AOF is durable but larger and slower to replay.",
            "One node vs cluster: cluster shards memory but multi-key operations need hash tags and cross-slot commands fail.",
            "A lock with a TTL vs correctness: the holder can outlive the TTL, so real systems add fencing tokens at the resource.",
        ],
        "architecture": [
            "client -> connection -> command parser -> single-threaded command execution",
            "keyspace: dict of key -> value, plus expires: key -> deadline",
            "eviction: maxmemory policy -> LRU/LFU candidate pool -> evicted keys",
            "persistence: RDB child snapshot and/or AOF append + background rewrite",
            "replication: primary -> replicas (async); Sentinel or Cluster for failover and sharding",
            "clients: app workers, rate limiter, lock owner, cache-aside readers",
        ],
        "worked_example": (
            "A session set at t=0 with EX 5 returns 'asha' at t=4, is gone at t=5 and TTL reports "
            "-2 once the key is missing. A rate limiter does INCR then EXPIRE: if the process dies "
            "between them, TTL is -1 forever and the count keeps climbing (2, 3, 4, 5), so the user "
            "is blocked permanently. The atomic helper sets the expiry on the first increment, so "
            "the window resets: 1, 2, 3, then 1 again at t=3. A lock acquired with SET NX EX 2 by "
            "worker-a expires while it still works; worker-b acquires it; worker-a's naive DEL then "
            "deletes worker-b's lock, while compare-and-delete refuses because the owner differs. "
            "Finally, with maxmemory 2, reading 'a' before inserting 'c' makes 'b' the least "
            "recently used key, so 'b' is evicted."
        ),
        "skeleton": """class MiniRedis:
    def __init__(self, maxmemory=3, policy="allkeys-lru"):
        # TODO: store, expires, access clock, evicted list
        ...

    def set(self, key, value, ex=None, nx=False, now=0):
        # TODO: expire first, honour nx, enforce maxmemory, set the TTL
        ...

    def get(self, key, now=0):
        # TODO: expire, then return the value or None
        ...

    def incr(self, key, now=0):
        # TODO: integer increment
        ...

    def ttl(self, key, now=0):
        # TODO: -2 missing, -1 no expiry, else seconds left
        ...

def incr_window(r, key, window, now):
    # TODO: make INCR + EXPIRE one atomic unit
    ...

def release(r, key, owner, now):
    # TODO: compare-and-delete, not a bare DEL
    ...
""",
        "implementation": r"""class MiniRedis:
    # A deterministic single-node stand-in: dict store, TTL clock, LRU eviction.

    def __init__(self, maxmemory=3, policy="allkeys-lru"):
        self.maxmemory = maxmemory
        self.policy = policy
        self.store = {}
        self.expires = {}
        self.access = {}
        self.clock = 0
        self.evicted = []

    def _tick(self, now):
        self.clock = max(self.clock, now)
        for key in [k for k, at in self.expires.items() if at <= self.clock]:
            self.store.pop(key, None)
            self.expires.pop(key, None)
            self.access.pop(key, None)

    def _room_for(self, key):
        if key in self.store:
            return
        while len(self.store) >= self.maxmemory:
            if self.policy == "noeviction":
                raise MemoryError("OOM command not allowed when used memory > 'maxmemory'")
            victim = min(self.access, key=lambda k: (self.access[k], k))
            del self.store[victim]
            self.expires.pop(victim, None)
            del self.access[victim]
            self.evicted.append(victim)

    def set(self, key, value, ex=None, nx=False, now=0):
        self._tick(now)
        if nx and key in self.store:
            return False
        self._room_for(key)
        self.store[key] = value
        self.access[key] = self.clock
        if ex is None:
            self.expires.pop(key, None)
        else:
            self.expires[key] = self.clock + ex
        return True

    def get(self, key, now=0):
        self._tick(now)
        if key not in self.store:
            return None
        self.access[key] = self.clock
        return self.store[key]

    def incr(self, key, now=0):
        self._tick(now)
        self._room_for(key)
        value = int(self.store.get(key, 0)) + 1
        self.store[key] = value
        self.access[key] = self.clock
        return value

    def expire(self, key, seconds, now=0):
        self._tick(now)
        if key not in self.store:
            return False
        self.expires[key] = self.clock + seconds
        return True

    def ttl(self, key, now=0):
        self._tick(now)
        if key not in self.store:
            return -2
        if key not in self.expires:
            return -1
        return self.expires[key] - self.clock


def incr_window(r, key, window, now):
    # One atomic server-side unit: INCR and set the window only on the first hit.
    count = r.incr(key, now=now)
    if count == 1:
        r.expire(key, window, now=now)
    return count


def release(r, key, owner, now):
    # Compare-and-delete: only the owner may release the lock.
    r._tick(now)
    if r.store.get(key) == owner:
        del r.store[key]
        r.expires.pop(key, None)
        r.access.pop(key, None)
        return True
    return False


r = MiniRedis(maxmemory=5)
r.set("session:1", "asha", ex=5, now=0)
print("ttl at 0:", r.ttl("session:1", now=0))
print("get at 4:", r.get("session:1", now=4))
print("get at 5:", r.get("session:1", now=5))
print("ttl at 5:", r.ttl("session:1", now=5))

r2 = MiniRedis(maxmemory=10)
r2.incr("rate:8", now=10)
print("the process died before EXPIRE")
for now in (11, 12, 13, 20):
    print("stuck", now, r2.incr("rate:8", now=now), r2.ttl("rate:8", now=now))

r3 = MiniRedis(maxmemory=10)
for now in (0, 1, 2, 3, 4):
    print("atomic", now, incr_window(r3, "rate:9", 3, now), r3.ttl("rate:9", now=now))

r4 = MiniRedis(maxmemory=10)
print("acquire a:", r4.set("lock:job", "worker-a", ex=2, nx=True, now=0))
print("acquire b while held:", r4.set("lock:job", "worker-b", ex=2, nx=True, now=1))
print("after expiry, b acquires:", r4.set("lock:job", "worker-b", ex=2, nx=True, now=2))
del r4.store["lock:job"]  # worker-a's late naive DEL
print("after naive delete:", r4.get("lock:job", now=2))

r5 = MiniRedis(maxmemory=10)
r5.set("lock:job", "worker-b", ex=2, now=2)
print("late release by a:", release(r5, "lock:job", "worker-a", now=2))
print("still held by b:", r5.get("lock:job", now=2))
print("correct release by b:", release(r5, "lock:job", "worker-b", now=2))
print("after release:", r5.get("lock:job", now=2))

r6 = MiniRedis(maxmemory=2)
r6.set("a", "1", now=0)
r6.set("b", "2", now=1)
r6.get("a", now=2)
r6.set("c", "3", now=3)
print("keys:", sorted(r6.store), "evicted:", r6.evicted)

r7 = MiniRedis(maxmemory=2, policy="noeviction")
r7.set("a", "1", now=0)
r7.set("b", "2", now=0)
try:
    r7.set("c", "3", now=0)
except MemoryError as exc:
    print("write rejected:", exc)
print("keys:", sorted(r7.store))""",
        "line_notes": [
            "The fake clock makes expiry deterministic; a real Redis node uses its own server clock, which is why TTL is approximate across replicas.",
            "_tick removes expired keys lazily on access; Redis also runs an active expiry cycle in the background, so a key can occupy memory a little longer than its TTL.",
            "INCR followed by EXPIRE is two commands: the crash between them is the classic rate-limit leak, and no amount of retrying fixes a key whose TTL is -1.",
            "incr_window models one server-side atomic unit - a Lua script or a single command - not two round trips from the client.",
            "SET NX EX is one command, so lock acquisition is atomic; the owner token stored as the value is what makes release safe.",
            "Compare-and-delete is the release half. A bare DEL can delete a lock that a different worker now owns after the TTL expired.",
            "LRU eviction picks the least recently accessed key. allkeys-lru may evict anything; volatile-lru only evicts keys that have a TTL.",
            "noeviction refuses the write instead of dropping data - the right default when Redis holds something you cannot reconstruct.",
        ],
        "expected_output": r"""ttl at 0: 5
get at 4: asha
get at 5: None
ttl at 5: -2
the process died before EXPIRE
stuck 11 2 -1
stuck 12 3 -1
stuck 13 4 -1
stuck 20 5 -1
atomic 0 1 3
atomic 1 2 2
atomic 2 3 1
atomic 3 1 3
atomic 4 2 2
acquire a: True
acquire b while held: False
after expiry, b acquires: True
after naive delete: None
late release by a: False
still held by b: worker-b
correct release by b: True
after release: None
keys: ['a', 'c'] evicted: ['b']
write rejected: OOM command not allowed when used memory > 'maxmemory'
keys: ['a', 'b']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A rate limiter blocks a user forever. The code does INCR then EXPIRE on the first hit; "
            "a deploy or a timeout between the two leaves the counter with TTL -1, so it never "
            "resets and the user is locked out. Diagnose with TTL rate:user (returns -1 instead of "
            "seconds), then watch the count climb across requests with MONITOR or by printing it; "
            "do not start by raising the limit. The fix is one atomic unit - a Lua script that "
            "increments and sets the expiry together, or SET key 0 EX window NX followed by INCR - "
            "plus a repair path for keys that already have TTL -1. Re-run the same request sequence "
            "and confirm the window resets. A second failure mode: maxmemory with noeviction makes "
            "writes fail with OOM while reads still work, which looks like a broken feature rather "
            "than a full cache; check INFO memory and the evicted_keys counter before blaming code."
        ),
        "followups": [
            {
                "q": "Why is SET key value NX EX seconds preferred over SET then EXPIRE for a lock?",
                "a": "Because acquisition becomes one atomic command. With two commands, a crash between them leaves a lock with no expiry - a permanent deadlock - or sets an expiry on a lock someone else already owns. NX also makes the 'only if absent' check atomic, which a GET-then-SET cannot be.",
            },
            {
                "q": "What happens if the lock holder runs longer than the TTL?",
                "a": "The lock expires and another worker acquires it, so two workers hold it at once. A heartbeat can extend the TTL, but it can still fail. The robust fix is a fencing token: the lock service hands out a monotonically increasing number and the protected resource rejects writes with an older token.",
            },
            {
                "q": "When does LRU eviction hurt, and what do you use instead?",
                "a": "A scan of many cold keys pushes hot keys out of the LRU set, even though they are used constantly. LFU counts accesses so frequently used keys survive the scan; the cost is slower adaptation to changing workloads and extra per-key counters. volatile-lru limits eviction to keys with a TTL, which protects durable keys.",
            },
            {
                "q": "What do you need before treating Redis as the source of truth?",
                "a": "A durability story: AOF with an explicit fsync policy, at least one replica, backups, and an accepted replication-lag window where a failover can lose recent writes. Plus a decision about what happens when memory fills - noeviction and alerting, rather than silently evicting the data you promised to keep.",
            },
            {
                "q": "How do you invalidate a cache without serving stale data forever?",
                "a": "Use TTL as the backstop and delete the key on write, not only update it. Version the key (user:42:v7) when a delete could race with a concurrent read that repopulates old data. Accept that a cache miss and a source read are not atomic; if the data must be exact, do not cache it, or read through a single writer.",
            },
        ],
        "spoken_answer": (
            "Redis is an in-memory data-structure server: strings, hashes, sorted sets and so on, "
            "with optional persistence. Commands run one at a time, so a single command is atomic - "
            "that is the basis for counters and locks. Memory is the limit, so every cache entry needs "
            "a TTL and the eviction policy has to be chosen: allkeys-lru for a pure cache, noeviction "
            "when data cannot be dropped. The classic bugs are compound operations that are not "
            "atomic - INCR then EXPIRE - and locks released with a bare DEL after the TTL expired. I "
            "would use SET NX EX for acquisition, compare-and-delete for release, and a fencing token "
            "if the critical section can outlive the lock. For durability I would configure AOF and a "
            "replica, and still accept a small data-loss window on failover."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/service.py keeps _CACHE with CACHE_TTL_SECONDS = 600 and a clear_cache() function. Why both a TTL and an explicit clear?",
                "a": "The TTL bounds staleness when nothing changes, and clear_cache handles the known change immediately. It is also an in-process dict: per worker, lost on restart, and not shared. A Redis cache would give the same policy but across processes - which matters because each uvicorn worker has its own copy.",
            },
            {
                "q": "app/api/routes.py caches the model status in _llm_cache for 120 seconds. What does that buy, and what does it cost?",
                "a": "It avoids probing Ollama on every page render, which would add latency to every request. The cost is that the dashboard can show 'ready' for up to two minutes after the model dies. That is the TTL-versus-freshness trade-off in one variable - and app/coach/routes.py uses 300 seconds for the same idea, a different policy.",
            },
            {
                "q": "app/config.py marks get_settings with @lru_cache(maxsize=1). How is that different from Redis?",
                "a": "It is process-local memoisation of an immutable Settings object: no TTL, no network, no eviction, and it lives only as long as the process. It is the right tool for configuration. The shared-state problems - sessions, counters, locks - are exactly where an LRU dict stops being enough and Redis starts.",
            },
            {
                "q": "app/api/routes.py keeps _run_state and _run_lock as module globals for the daily run. What breaks with two workers?",
                "a": "Each process has its own lock and its own state, so both can decide no run is in progress and start the daily job twice. SQLite then serialises the writes and one run waits or fails with 'database is locked'. Moving the lock and state to Redis (or a database row) makes the check shared; the in-process lock is only correct for a single-process dashboard.",
            },
            {
                "q": "app/notifications/telegram.py remembers sent keys in telegram_state.json capped at MAX_REMEMBERED = 300. Why is that not a Redis cache?",
                "a": "It is a durable dedupe log on disk, not an expiring cache: it survives restarts and has no TTL. The bound is an honest limit - after 300 keys the oldest are forgotten and an old vacancy could be notified again. Redis would give shared state across processes plus a TTL, at the cost of a network dependency.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change ex=5 to ex=1 in the session example and predict "
            "every line before running. Finally add EXPIRE on every INCR in the naive limiter (not "
            "just the first) and explain why the fixed window can still allow a double burst at the "
            "boundary."
        ),
        "common_errors": [
            "Running INCR and EXPIRE as two non-atomic commands",
            "Releasing a lock with a bare DEL instead of compare-and-delete",
            "Treating Redis as durable without AOF, replicas and backups",
            "Writing keys with no TTL and no eviction policy",
            "Caching per-user secrets without a TTL and an invalidation rule",
            "Using KEYS in production - it blocks the single command thread",
            "Assuming eviction only removes expired keys",
            "Using a lock TTL shorter than the critical section without a fencing token",
        ],
        "modifications": [
            "Switch the eviction policy to volatile-lru and show which keys are now evictable.",
            "Add a del(key, owner) method that refuses to delete someone else's lock.",
            "Implement a sliding-window limiter with a list of timestamps and compare its burst behaviour with the fixed window.",
            "Add incrby and show a counter that overshoots the limit under a race.",
        ],
        "challenge": (
            "Implement a sliding-window rate limiter that stores timestamps and prunes them on each "
            "call, then compare its burst behaviour with the fixed window. Explain which one you "
            "would put in front of a login endpoint and why."
        ),
        "interview": [
            {"q": "How do you implement a distributed lock?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you design a rate limiter with Redis?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
            {"q": "What happens when Redis runs out of memory?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-privacy": {
        "depth": "full",
        "intro": (
            "In one sentence: privacy engineering is making the data you hold match the purpose you "
            "told people you would use it for - minimise, classify, protect, retain and delete. This "
            "topic covers those controls as code, a deletion bug that leaves data in a search index, "
            "and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Privacy engineering is the technical half of data protection: a data map of where each "
            "field is collected, stored and copied; classification (public, internal, PII, "
            "sensitive); minimisation so only what a purpose needs is collected; purpose limitation "
            "and consent checks; access control and audit logging; masking in non-production and in "
            "logs; retention schedules with deletion; and a deletion path that reaches every store, "
            "including derived ones. Regulations such as India's DPDP Act or the GDPR set the "
            "obligations - the engineering decides whether they actually hold."
        ),
        "why": (
            "You cannot protect a field you never classified, delete a record you never mapped, or "
            "prove consent for a copy that was exported to analytics. Privacy failures are rarely a "
            "single missing control; they are copies outliving their purpose - in logs, search "
            "indexes, caches and backups. Doing it as engineering means the controls are testable "
            "and the deletion claim is verifiable instead of a policy sentence."
        ),
        "where": [
            "Request logs and error trackers that capture bodies or query strings",
            "Analytics exports and data-warehouse tables",
            "Non-production copies used for debugging or demos",
            "A user deletion endpoint and the derived stores behind it",
            "Backups, search indexes, caches and ML training sets",
            "Support tooling and admin dashboards",
        ],
        "how": [
            "Inventory: for each field, where it is collected, why, and every store that receives a copy.",
            "Classify each field (public, internal, PII, sensitive) and record an owner.",
            "Minimise: only collect what the purpose needs, and project only needed fields downstream.",
            "Check purpose and consent at the boundary where data is used, not only where it is collected.",
            "Control access per class and role; log who read what (the audit log is sensitive too).",
            "Protect: TLS in transit, encryption at rest, tokenisation, masking in logs and non-production.",
            "Define retention per dataset, purge on schedule, and make legal holds explicit and expiring.",
            "Delete by fan-out: primary store, replicas, search, cache, derived exports; verify each one.",
            "Prove it: a test that a deleted id is absent everywhere, plus a scan for PII in logs.",
        ],
        "tradeoffs": [
            "Minimisation vs analytics utility: fewer fields means weaker models and reports, but every extra field is a liability with a purpose you must justify.",
            "Masking vs debuggability: masked logs are safer but harder to debug; a token that maps back in a controlled tool is the compromise.",
            "Retention vs cost and legal holds: long retention helps investigations and costs storage and exposure; holds must override deletion deliberately and expire.",
            "Encryption at rest vs key management: encryption is only as strong as the key process - a key next to the data is theatre.",
            "Pseudonymisation vs anonymisation: hashed identifiers can often be re-identified by dictionary attack; true anonymisation is hard and should be measured.",
            "Consent vs legitimate interest: legal theory aside, code needs a purpose tag and a check either way.",
            "Deletion vs backups: immutable backups cannot be edited cheaply; crypto-shredding (destroy the per-user key) is often the honest answer.",
            "Audit logging vs its own PII: the log that proves who accessed data is itself sensitive and needs retention.",
        ],
        "architecture": [
            "sources -> ingestion (classify, validate purpose) -> operational store (access control, audit)",
            "derived stores: analytics export, search index, cache, logs - each a copy that must be purged",
            "non-production: masked snapshots, not copies of real data",
            "retention job -> delete by age; deletion request -> fan-out purge across every store",
            "backups: encrypted; deletion via key destruction with a documented window",
            "audit trail: who accessed or exported which class, kept separately with its own retention",
        ],
        "worked_example": (
            "A customer table has id and city (public), email and phone (PII), and a marketing consent "
            "flag. A support role may see PII; analytics may not, so its projection drops email and "
            "phone entirely. Logs keep only a masked email (a***@example.com) and the last four phone "
            "digits - enough to correlate an incident, not enough to contact the person. The marketing "
            "export selects only rows that consented. The retention job drops the 200-day-old record "
            "while keeping the three within 90 days. Then a deletion request removes id 2 from the "
            "database - but the search index still holds it, which is exactly the failure a privacy "
            "review looks for; the purge has to touch every derived store."
        ),
        "skeleton": """RECORDS = [
    {"id": 1, "email": "asha@example.com", "phone": "+91-9876543210", "city": "Bengaluru", "consent_marketing": True, "created": 430},
]
CLASS = {"id": "public", "email": "pii", "phone": "pii", "city": "public", "consent_marketing": "public", "created": "public"}
POLICY = {"support": {"public", "pii"}, "analytics": {"public"}}

def mask_email(value):
    # TODO: keep the domain, hide the name
    ...

def mask_phone(value):
    # TODO: keep the last four digits
    ...

# TODO: minimise the analytics projection
# TODO: check consent before the marketing export
# TODO: retention: drop rows older than RETENTION_DAYS
# TODO: deletion must purge every derived store, not just the database
""",
        "implementation": r"""NOW = 500
RETENTION_DAYS = 90

RECORDS = [
    {"id": 1, "email": "asha@example.com", "phone": "+91-9876543210", "city": "Bengaluru", "consent_marketing": True, "created": 430},
    {"id": 2, "email": "ravi@example.com", "phone": "+91-9123456780", "city": "Pune", "consent_marketing": False, "created": 420},
    {"id": 3, "email": "meera@example.com", "phone": "+91-9000011112", "city": "Delhi", "consent_marketing": True, "created": 480},
    {"id": 4, "email": "old@example.com", "phone": "+91-9999988887", "city": "Chennai", "consent_marketing": True, "created": 300},
]
CLASS = {"id": "public", "email": "pii", "phone": "pii", "city": "public", "consent_marketing": "public", "created": "public"}
POLICY = {"support": {"public", "pii"}, "analytics": {"public"}}


def mask_email(value):
    name, domain = value.split("@")
    return f"{name[0]}***@{domain}"


def mask_phone(value):
    digits = "".join(ch for ch in value if ch.isdigit())
    return f"***{digits[-4:]}"


print("classes:", sorted(set(CLASS.values())))
print("pii fields:", [k for k, v in CLASS.items() if v == "pii"])
print("support sees email:", CLASS["email"] in POLICY["support"])
print("analytics sees email:", CLASS["email"] in POLICY["analytics"])

analytics = [{k: row[k] for k in row if CLASS[k] == "public"} for row in RECORDS]
print("analytics row 0:", analytics[0])

for row in RECORDS[:2]:
    print(f"log: user={mask_email(row['email'])} phone={mask_phone(row['phone'])}")

marketing = [row["id"] for row in RECORDS if row["consent_marketing"]]
print("marketing ids:", marketing)

kept = [row for row in RECORDS if NOW - row["created"] <= RETENTION_DAYS]
print("retention kept:", [row["id"] for row in kept])
print("retention deleted:", [row["id"] for row in RECORDS if row not in kept])

DB = {row["id"]: dict(row) for row in kept}
SEARCH_INDEX = {row["id"]: dict(row) for row in kept}
DB.pop(2)
print("db holds 2:", 2 in DB, "| search index holds 2:", 2 in SEARCH_INDEX)
for store in (DB, SEARCH_INDEX):
    store.pop(2, None)
print("after purge:", 2 in DB, 2 in SEARCH_INDEX)""",
        "line_notes": [
            "Classification is data-driven: POLICY asks 'may this role see this class', so a new PII field is covered by the class rather than by a new per-field rule.",
            "Masking preserves the shape - the domain and the last four digits - so support can correlate an incident without holding the value.",
            "Minimisation is a projection: the analytics row cannot leak a field it never selects, which is stronger than trusting every downstream query.",
            "Consent is checked at the purpose boundary (the export), not only at collection; a flag collected and never checked protects nobody.",
            "Retention is a predicate over age, and the deleted rows must also leave every derived store.",
            "The DB/search split is the whole lesson: deletion is a fan-out, not one DELETE, and the index is where it silently fails.",
        ],
        "expected_output": r"""classes: ['pii', 'public']
pii fields: ['email', 'phone']
support sees email: True
analytics sees email: False
analytics row 0: {'id': 1, 'city': 'Bengaluru', 'consent_marketing': True, 'created': 430}
log: user=a***@example.com phone=***3210
log: user=r***@example.com phone=***6780
marketing ids: [1, 3, 4]
retention kept: [1, 2, 3]
retention deleted: [4]
db holds 2: False | search index holds 2: True
after purge: False False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user asks for deletion; the endpoint returns 200, but their email still appears in "
            "search and in logs. Diagnose from the data map, not from the endpoint: list every store "
            "that receives the record - primary database, replica, search index, cache, analytics "
            "export, logs, backups - and check the id in each. Common causes, in order: the code sets "
            "a deleted flag but queries forget the filter; only the primary table is deleted; an ETL "
            "job re-imports the row from an older snapshot; log retention is longer than data "
            "retention; the search index has its own async pipeline that never got the event. Fix by "
            "emitting one deletion event that every consumer handles, redacting at log-write time, "
            "and adding a test that asserts absence in every store. Never claim deletion from one "
            "table's row count."
        ),
        "followups": [
            {
                "q": "Is hashing an email column anonymisation?",
                "a": "Usually not. An unsalted or static-salt hash can be reversed by hashing a dictionary of likely emails - the space of emails is small enough. It is pseudonymisation: still personal data, still in scope for deletion and access control. A keyed HMAC with a properly managed key is stronger, but the honest framing is 'pseudonymised, re-identification possible', not 'anonymous'.",
            },
            {
                "q": "How do you delete data from backups?",
                "a": "Often you cannot rewrite immutable backups cheaply, so say what is true. Options: short backup retention plus a documented restore-and-purge procedure; per-user encryption keys where destroying the key makes the backup ciphertext useless (crypto-shredding); or accepting a stated window during which the data can reappear. The deletion SLA must match the mechanism you actually have.",
            },
            {
                "q": "Where does masking belong - the application or the database?",
                "a": "Both, for different reasons. The database should enforce column privileges and masked views for non-production access, so an analyst with a SQL client cannot bypass the app. The application must redact at the logging boundary, because logs are written before any database sees them. Defence in depth: the mask closest to the data protects against everyone, and the one at write time protects the log pipeline.",
            },
            {
                "q": "What is purpose limitation in code terms?",
                "a": "A purpose tag attached to a data flow, and a check at the point of use: the marketing export filters on consent, the analytics job selects only non-PII columns, the support tool shows PII only to the support role. Tests assert that a purpose cannot read a field it is not allowed to. It is an authorisation problem with a legal motivation.",
            },
            {
                "q": "How do you measure whether privacy work is effective?",
                "a": "Leading indicators: percentage of fields classified and mapped, retention jobs succeeding on schedule, deletion requests completed across all stores within SLA, PII found in logs by automated scanning, access reviews completed, and non-production using masked data. A policy document is not a measurement; a test that a deleted id is absent from every store is.",
            },
        ],
        "spoken_answer": (
            "Privacy engineering is making data handling match the purpose we promised. I start with "
            "a data map: every field, where it is collected, and every store that gets a copy. Then "
            "I classify fields and enforce access by class, minimise what is collected and projected "
            "downstream, check purpose and consent where the data is used, mask PII in logs and "
            "non-production, and set retention with scheduled deletion. The part people underestimate "
            "is deletion: it has to fan out to the database, replicas, search index, cache, exports and "
            "backups, and 'deleted = true' is not deletion. I would prove it with a test that the id is "
            "absent everywhere, and treat the audit log as sensitive data too. Regulation sets the "
            "obligations; these controls decide whether they hold."
        ),
        "project_drill": [
            {
                "q": "docs/SECURITY.md says runtime data defaults to %LOCALAPPDATA%\\job-agent, outside the repo and OneDrive. Why does location matter for privacy?",
                "a": "Because the real data is a CV, contact details and job applications. Keeping it out of the repo directory prevents accidental Git commits, and keeping it out of OneDrive prevents silent cloud sync - .gitignore does not stop OneDrive from uploading untracked files. Location is a privacy control, not just tidiness.",
            },
            {
                "q": "app/materials/answers.py marks background_check_consent, gender, category, disability and veteran_status as needs_approval or unknown. What is the privacy control there?",
                "a": "Sensitive attributes and consent are never inferred or auto-filled: a human supplies or approves them. That is purpose limitation and consent enforced in code, and it matches docs/SECURITY.md's 'always-human questions'. The agent drafting 'why this company' is allowed; deciding a disability status is not.",
            },
            {
                "q": "app/integrations/gmail.py sends prompt=consent in the OAuth URL. What does that do for privacy?",
                "a": "It forces the consent screen so the user re-approves the scopes instead of being silently re-authorised. The scope list is the purpose boundary for mailbox access, and access_type=offline requests a refresh token - which is why the token file is gitignored in .gitignore.",
            },
            {
                "q": "docs/SECURITY.md's threat model says logs exclude cookies, headers, tokens and full page bodies. Why is that boundary better than cleaning logs later?",
                "a": "Because you cannot un-leak what already reached the log pipeline, and logs are copied, shipped and retained. Redacting at write time keeps secrets and personal data out of every downstream copy. The same document lists the OneDrive sync risk - both are about copies outliving their purpose.",
            },
            {
                "q": ".gitignore ignores *.pdf, *.docx, /documents/ and *.db under 'Generated artefacts that may contain personal data'. Why ignore rather than encrypt?",
                "a": "Keeping them out of version control is the first and cheapest control: a generated CV committed once is in history forever, even if deleted later. Encryption matters for where the data must exist - the runtime directory and backups - while Git should simply never hold it.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set RETENTION_DAYS to 30 and see which records disappear. "
            "Add a third store (a cache) and show that the purge must include it. Finally add a "
            "'purpose' field and a check that the marketing export refuses a row without consent for "
            "that purpose."
        ),
        "common_errors": [
            "Treating deleted = true as deletion",
            "Deleting only from the primary table and forgetting derived stores",
            "Logging full request bodies, query strings or headers",
            "Using real personal data in development or demos",
            "Putting PII into metric labels or URLs",
            "Hashing with a static salt and calling it anonymous",
            "Indefinite retention because no one owns the dataset",
            "Collecting a field 'just in case' with no purpose",
        ],
        "modifications": [
            "Add a cache store and show the deletion fan-out across three stores.",
            "Mask city as well, then argue whether that is useful or security theatre.",
            "Add a consent purpose for support and test that marketing cannot read it.",
            "Print a data map {store: fields} before deleting and after.",
        ],
        "challenge": (
            "Design a deletion pipeline covering the primary database, a search index, a cache and "
            "backups. State exactly what 'deleted' can mean for each, and write the test that proves "
            "the claim you are willing to make."
        ),
        "interview": [
            {"q": "How would you implement a user deletion request across systems?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent PII from leaking into logs?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Anonymisation versus pseudonymisation - what is the difference?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-queues": {
        "depth": "full",
        "intro": (
            "In one sentence: a queue decouples a producer from a consumer and buffers work, but its "
            "delivery semantics decide which guarantees you can honestly promise. This topic covers "
            "at-least-once delivery, idempotent consumers, poison messages, partition ordering and "
            "backlog, with working code and the duplicate-email bug."
        ),
        "what": (
            "A queue is a durable buffer between a producer and a consumer with an acknowledgement "
            "protocol. The broker stores messages, consumers pull them, and an ack marks completion. "
            "The three delivery modes are at-most-once (may lose), at-least-once (may duplicate) and "
            "the marketing term 'exactly-once'. End-to-end exactly-once is not generally achievable; "
            "effectively-once processing comes from idempotent consumers on top of at-least-once "
            "delivery."
        ),
        "why": (
            "A queue absorbs spikes, lets the consumer work at its own rate, retries without blocking "
            "the request, and isolates a failure so one slow dependency does not take the API down. "
            "The price is eventual consistency, duplicates, lost ordering and a new operational surface "
            "- lag, dead letters, poison messages and redelivery. Interviewers care less about the "
            "product name than about whether you know what the broker does and does not guarantee."
        ),
        "where": [
            "Sending email or notifications after a request returns",
            "Video transcoding and other slow CPU work",
            "Payment webhooks and retryable callbacks",
            "Fan-out of events to several consumers",
            "Ingesting events into a data pipeline",
            "Background jobs behind a dashboard",
        ],
        "how": [
            "Publish with a stable message id and, when ordering matters, a partition key.",
            "Store durably: replication factor and retention are the broker's job, not the producer's.",
            "Consume, do the work, and ack only after the side effect is complete.",
            "Use a visibility timeout or lease: no ack means redelivery, so a crash is retried.",
            "Make the consumer idempotent: a dedupe key, a unique constraint, or an upsert.",
            "Retry with backoff and a maximum attempt count; route exhausted messages to a dead-letter queue.",
            "Order per key by partitioning; one consumer per partition preserves that order.",
            "Track lag (produced minus consumed), alert on it, and autoscale consumers from it.",
        ],
        "tradeoffs": [
            "At-most-once vs at-least-once: faster and simpler, but you lose messages - acceptable for metrics, not for payments.",
            "Exactly-once claims vs reality: you can get effectively-once with idempotency, at the cost of designing every side effect to be repeatable.",
            "Ordering vs throughput: one partition and one consumer per key preserves order but caps parallelism.",
            "Push vs pull: pull gives backpressure and scaling on lag; push gives lower latency but needs flow control.",
            "Visibility timeout: short means duplicate work, long means a failed message waits before retry.",
            "Batch size vs latency: larger batches are cheaper per message but add delay and rework on failure.",
            "DLQ vs infinite retry: a DLQ isolates poison messages but needs alerting and a replay path, or it is a graveyard.",
            "Managed queue (SQS) vs replayable log (Kafka): operations and retention differ more than the API does.",
        ],
        "architecture": [
            "producer -> broker (partitions, replication, retention) -> consumer group",
            "consumer group: one partition per consumer at a time, offsets or acks stored by the broker",
            "retry: visibility timeout/lease -> redelivery; attempts -> dead-letter queue",
            "observability: consumer lag, redelivery count, DLQ depth, processing latency",
            "autoscaler: lag per consumer -> desired replicas; replay: rewind offsets or drain the DLQ",
        ],
        "worked_example": (
            "Four messages are queued: three emails and one poison payload. Job 2 performs its side "
            "effect and then crashes before acking; the broker redelivers it, and the consumer's "
            "processed set turns the second delivery into a no-op instead of a second email. The "
            "poison job fails on every attempt; after three nacks it lands in the DLQ instead of "
            "blocking the queue forever. Lag goes 3 -> 3 -> 2 -> 2 -> 1 -> 1 -> 0. For ordering, a "
            "round-robin assignment splits key 'a' across two workers (a1 on worker 0, a2 on worker 1) "
            "so a1 and a2 can race, while hashing by key keeps both 'a' messages on one worker."
        ),
        "skeleton": """class Broker:
    def __init__(self):
        # TODO: ready queue, attempts, dlq
        ...

    def publish(self, message):
        ...

    def consume(self):
        ...

    def nack(self, message):
        # TODO: retry, then dead-letter after max attempts
        ...

class Consumer:
    def handle(self, message):
        # TODO: idempotency check, side effect, ack or no-ack
        ...

# TODO: show lag and a poison message reaching the DLQ
# TODO: show per-key ordering versus round robin
""",
        "implementation": r"""from collections import deque


class Broker:
    def __init__(self):
        self.ready = deque()
        self.attempts = {}
        self.dlq = []

    def publish(self, message):
        self.ready.append(message)

    def consume(self):
        return self.ready.popleft() if self.ready else None

    def ack(self, message):
        pass

    def nack(self, message):
        tries = self.attempts.get(message["id"], 0) + 1
        self.attempts[message["id"]] = tries
        if tries >= 3:
            self.dlq.append(message)
        else:
            self.ready.append(message)

    def lag(self):
        return len(self.ready)


class Consumer:
    def __init__(self):
        self.processed = set()
        self.sent = []
        self.crash_once = {2}

    def handle(self, message):
        if message["id"] in self.processed:
            print(f"duplicate {message['id']} skipped")
            return True
        if message["kind"] == "poison":
            print(f"failed {message['id']}: bad payload")
            return False
        self.processed.add(message["id"])
        self.sent.append(message["id"])
        if message["id"] in self.crash_once:
            self.crash_once.discard(message["id"])
            print(f"side effect {message['id']} then crash before ack")
            return False
        print(f"processed {message['id']}")
        return True


broker = Broker()
for job_id in (1, 2, 3):
    broker.publish({"id": job_id, "kind": "email"})
broker.publish({"id": 4, "kind": "poison"})

consumer = Consumer()
for round_no in range(1, 8):
    message = broker.consume()
    ok = consumer.handle(message)
    if ok:
        broker.ack(message)
    else:
        broker.nack(message)
    print(f"round {round_no}: id={message['id']} lag={broker.lag()} dlq={len(broker.dlq)}")

print("sent:", consumer.sent)
print("dlq:", [m["id"] for m in broker.dlq])

MESSAGES = [("a", 1), ("b", 1), ("b", 2), ("a", 2)]


def round_robin(messages, workers=2):
    queues = [[] for _ in range(workers)]
    for index, message in enumerate(messages):
        queues[index % workers].append(message)
    return queues


def by_key(messages, workers=2):
    queues = [[] for _ in range(workers)]
    for message in messages:
        queues[ord(message[0]) % workers].append(message)
    return queues


print("round robin:", round_robin(MESSAGES))
print("by key:", by_key(MESSAGES))""",
        "line_notes": [
            "An ack means 'done', not 'received'; the crash after the side effect and before the ack is the duplicate window every queue has.",
            "The processed set is the idempotency key in miniature. In production it is a unique constraint, an upsert, or a dedupe table - not an unbounded in-memory set.",
            "nack increments attempts and requeues; the maximum attempt count is what turns an infinite retry into a DLQ entry.",
            "lag is the backlog signal: ready length here, consumer-group lag in Kafka or approximate messages in SQS. It drives alerts and autoscaling.",
            "Partitioning by key keeps per-key order because one consumer owns a partition; round robin splits a key and lets its messages race.",
            "The DLQ is a quarantine, not a graveyard: it needs an alert and a replay path after the bug is fixed.",
        ],
        "expected_output": r"""processed 1
round 1: id=1 lag=3 dlq=0
side effect 2 then crash before ack
round 2: id=2 lag=3 dlq=0
processed 3
round 3: id=3 lag=2 dlq=0
failed 4: bad payload
round 4: id=4 lag=2 dlq=0
duplicate 2 skipped
round 5: id=2 lag=1 dlq=0
failed 4: bad payload
round 6: id=4 lag=1 dlq=0
failed 4: bad payload
round 7: id=4 lag=0 dlq=1
sent: [1, 2, 3]
dlq: [4]
round robin: [[('a', 1), ('b', 2)], [('b', 1), ('a', 2)]]
by key: [[('b', 1), ('b', 2)], [('a', 1), ('a', 2)]]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The queue is backed up and users get duplicate emails. Diagnose in order: first lag and "
            "consumer throughput - is it a backlog or a stuck consumer? If one partition's lag grows "
            "while others drain, a poison message is blocking it: check attempts and DLQ depth. If "
            "duplicates appear after a deploy, the visibility timeout is probably shorter than "
            "processing time, or the ack is lost after the side effect; compare redelivery counts "
            "with processing p99. Fixes: an idempotency key in the consumer, a longer visibility "
            "timeout or heartbeat for long jobs, a DLQ with an alert, autoscaling on lag, and batch "
            "tuning. Do not 'fix' duplicates by disabling retries - you will drop messages instead."
        ),
        "followups": [
            {
                "q": "Can a queue give exactly-once delivery?",
                "a": "Not end to end in the general case. The broker can dedupe within its own boundary, but the side effect (send email, charge card, write database) is outside it, and a crash between the side effect and the ack always opens a duplicate window. The practical answer is at-least-once delivery plus idempotent consumers, which gives effectively-once processing.",
            },
            {
                "q": "How do you preserve ordering?",
                "a": "Partition by a key and let one consumer own each partition, so all messages for that key are processed in order. Global ordering requires a single partition and kills parallelism. Also remember that retries reorder: a failed message redelivered later can overtake newer ones, so per-key ordering may still need sequence numbers or a blocking retry.",
            },
            {
                "q": "What is a poison message and what do you do with it?",
                "a": "A message that fails deterministically on every retry - malformed payload, a bug, a deleted referenced row. It blocks its partition and burns retries. Route it to a DLQ after a bounded attempt count, alert, inspect the payload, fix the consumer or the data, then replay. Silently dropping it loses work; retrying forever stops the queue.",
            },
            {
                "q": "Push or pull?",
                "a": "Pull: the consumer asks for work, so it can apply backpressure and you can scale by lag - the default for queues. Push: the broker delivers to the consumer, lower latency but it needs flow control or it overwhelms slow consumers. Kafka and SQS are pull; webhooks and Telegram are push.",
            },
            {
                "q": "How do you choose the visibility timeout?",
                "a": "Longer than the p99 processing time plus a margin, often with a heartbeat for long jobs. Too short and a still-working consumer gets a duplicate delivery; too long and a genuinely failed message waits ages before retry. Measure processing time distribution, do not guess from the average.",
            },
        ],
        "spoken_answer": (
            "A queue is a durable buffer between a producer and a consumer with an ack protocol. It "
            "decouples rate and availability, absorbs spikes and isolates failures, but the guarantees "
            "are at-most-once or at-least-once - end-to-end exactly once is not real. Duplicates are "
            "handled by idempotent consumers: a unique key, an upsert, a dedupe table. Poison messages "
            "need bounded retries and a dead-letter queue with an alert and a replay path. Ordering "
            "comes from partitioning by key and one consumer per partition, which trades throughput "
            "for order. Operationally I watch lag, redelivery counts and DLQ depth, and scale on lag. "
            "In this repo the daily run is a background task with an in-process lock, which is fine "
            "for one user but would need a real queue and a shared lock if the dashboard ran as "
            "multiple workers."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py trigger_run uses FastAPI BackgroundTasks plus _run_lock and _run_state. Why is that not a durable queue?",
                "a": "The task runs inside the web process: a restart loses it, there is no retry, no dead-letter path and no cross-worker state. It is a reasonable choice for a single-user local dashboard, but for work you cannot lose you need a broker that persists the message and ack. The code even serialises the run under a lock rather than letting two runs overlap.",
            },
            {
                "q": "In the same file, `if is_running(): return _redirect(...)` guards the run. What is the race?",
                "a": "It is check-then-act: two requests (or two workers) can both see running=False before either sets it. The threading lock protects the assignment inside the job, but _run_state is per process, so two uvicorn workers each have their own. A single-consumer queue or a shared lock in the database or Redis removes the race.",
            },
            {
                "q": "app/notifications/telegram.py keeps sent keys in telegram_state.json with MAX_REMEMBERED = 300. How is that a dedupe store?",
                "a": "It records idempotency keys so the same vacancy or digest is not notified twice, and it survives restarts. The 300-entry cap is an honest limit: older keys are forgotten and an old item could be sent again. A queue would do the same job with delivery semantics and a TTL instead of a bounded file.",
            },
            {
                "q": "app/tracking/service.py writes ApplicationLog rows and creates ApplicationApproval rows. Why is an approval queue-like even though it is a table?",
                "a": "Pending approvals are work items: they wait, get claimed by a human, can be retried or superseded, and must be acked with a decision. Status transitions plus the audit log give the same ack and idempotency discipline as a broker. The database is the queue - which is often the right choice when you need transactions with the rest of the state.",
            },
            {
                "q": "docs/SCHEDULING.md installs a Windows scheduled task with StartWhenAvailable and a two-hour limit. What does that give you over BackgroundTasks?",
                "a": "A durable trigger outside the web process: it survives restarts, catches up after sleep, and has an execution limit. What it still lacks is per-job retry, a DLQ and lag metrics - the queue lesson remains relevant, it is just a simpler queue.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the DLQ threshold from 3 attempts to 2 and predict "
            "the final dlq count. Add a second poison message and watch both land in the DLQ. "
            "Finally remove the processed-set check and observe the duplicate side effect for job 2."
        ),
        "common_errors": [
            "Assuming exactly-once delivery end to end",
            "Acking before the work is finished",
            "No idempotency key on the consumer side effect",
            "Retrying forever and blocking a partition",
            "A visibility timeout shorter than the work",
            "No lag alert, so the backlog is noticed by users",
            "A DLQ with no alert or replay path",
            "Assuming global ordering with multiple consumers",
        ],
        "modifications": [
            "Add a max_attempts parameter to the broker and test it.",
            "Add a second consumer and show that per-key ordering breaks under round robin.",
            "Add a bounded dedupe store and show an old key falling out.",
            "Add a replay function that drains the DLQ back to the ready queue after a fix.",
        ],
        "challenge": (
            "Implement a small worker pool with per-key ordering, bounded retries and a dead-letter "
            "queue, then prove with a test that a consumer crashing after its side effect does not "
            "send the same notification twice."
        ),
        "interview": [
            {"q": "Design a notification system that sends email and SMS.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle duplicate messages?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Kafka versus SQS - when would you use each?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
            {"q": "How do you scale consumers when the queue backs up?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "eval-llm-judge": {
        "depth": "full",
        "intro": (
            "In one sentence: an LLM judge is a model prompted to grade another model's answer "
            "against a rubric - a measuring instrument that must be calibrated, not an oracle. This "
            "topic covers rubric design, position and verbosity bias, pairwise versus pointwise, "
            "human calibration, working code and the 'the judge prefers the new model' bug."
        ),
        "what": (
            "LLM-as-a-judge uses a model to evaluate free-text output. Pointwise: score one answer "
            "against explicit criteria. Pairwise: choose the better of two answers. Reference-based: "
            "grade against a gold answer and known wrong claims. The judge returns a structured "
            "verdict - ideally per rubric point, with a short reason - which is aggregated into a "
            "score or a preference and validated against human labels."
        ),
        "why": (
            "Exact-match metrics fail on free text: a correct paraphrase scores zero, and a fluent "
            "wrong answer can score high on overlap. Human review is the ground truth but is slow and "
            "expensive, so a judge lets you evaluate thousands of examples, gate prompt changes and "
            "triage failures. The catch is that a judge carries biases - position, verbosity, "
            "self-preference - and a judge score is only meaningful after calibration against humans."
        ),
        "where": [
            "RAG answer quality: grounded, relevant, cited",
            "A/B tests between models or prompt versions",
            "Regression gates in a prompt-deployment pipeline",
            "Summarisation and extraction quality at scale",
            "Red-team triage before human review",
            "Agent trajectory grading: did it use the right tool",
        ],
        "how": [
            "Define the rubric: explicit criteria, a scale, and what counts as failure.",
            "Include a reference answer and known wrong claims when you have them.",
            "Ask for per-point verdicts (correct, wrong, missing) with a reason before any aggregate.",
            "Use pairwise for preferences; randomise or swap the order and check consistency.",
            "Calibrate on a human-labelled sample: exact agreement, per-class errors, kappa.",
            "Control verbosity: test with padded answers, normalise length or score content only.",
            "Control self-preference: use a judge from a different model family than the candidate.",
            "Keep a human-reviewed sample, re-calibrate when the judge model or prompt changes, and log the judge version with every score.",
        ],
        "tradeoffs": [
            "Pointwise vs pairwise: pointwise is cheap and absolute but drifts; pairwise is more reliable for preference but is O(n^2) and position-biased.",
            "Big judge vs small judge: better judgement and more cost/latency versus cheap and noisy, with stronger self-preference.",
            "Rubric detail vs holistic: detailed points are comparable and checkable but can overfit wording; holistic captures quality but is unverifiable.",
            "Reference-based vs reference-free: a reference gives clear ground truth but is only as good as the reference; no reference scales but correlates less with humans.",
            "Single judge vs panel: a panel reduces variance and bias but multiplies cost.",
            "Judge as gate vs dashboard: a gate blocks regressions but produces false positives; a dashboard observes but gets ignored.",
            "Human sample size vs cost: calibration is only as good as the labels.",
        ],
        "architecture": [
            "eval set: inputs + references + human labels",
            "candidate outputs from one or more model versions",
            "judge prompt = rubric + reference + answer (+ swapped order for pairwise)",
            "structured verdict -> aggregation -> calibration report (agreement, confusion per class)",
            "gate or dashboard; judge prompt/model version pinned with every score",
        ],
        "worked_example": (
            "Five answers are scored against a three-point rubric: A and D cover retrieval, grounding "
            "and citation (5), B and C cover only retrieval (2), and E is D plus 20 filler words - so "
            "a length bonus gives it 6 even though its content is identical. Pairwise B versus C picks "
            "B, and C versus B picks C: the same two answers, opposite winners, because ties go to the "
            "first position. Removing the length bonus makes the short and padded answers equal and "
            "raises agreement with the human labels from 4/5 to 5/5; a deterministic tie-break by id "
            "makes the pair consistent."
        ),
        "skeleton": """RUBRIC = {"retrieval": 2, "grounding": 2, "citation": 1}
KEYWORDS = {"retrieval": ["retriev"], "grounding": ["context"], "citation": ["cite", "source"]}

def score(answer, length_bonus=True):
    # TODO: covered points, rubric sum, optional length bonus
    ...

def pair(first, second):
    # TODO: show the position bias on ties
    ...

# TODO: calibrate against HUMAN labels
# TODO: remove the length bonus and re-calibrate
# TODO: swap the order and check that the winner is stable
""",
        "implementation": r"""RUBRIC = {"retrieval": 2, "grounding": 2, "citation": 1}
KEYWORDS = {
    "retrieval": ["retriev"],
    "grounding": ["context", "grounded"],
    "citation": ["cite", "source"],
}

ANSWERS = {
    "A": "RAG retrieves chunks and puts them in the prompt as context. The answer cites the source.",
    "B": "RAG retrieves the model's own memory and writes a long answer.",
    "C": "RAG retrieves chunks into the prompt.",
    "D": "The answer is grounded in context because it retrieves chunks and cites the source.",
}
ANSWERS["E"] = ANSWERS["D"] + " " + " ".join(["again"] * 20)


def score(answer, length_bonus=True):
    text = answer.lower()
    covered = [p for p, words in KEYWORDS.items() if any(w in text for w in words)]
    points = sum(RUBRIC[p] for p in covered)
    if length_bonus:
        points += len(answer.split()) // 20
    return covered, points


def pair(first, second):
    # Returns the position that won: the first answer wins ties.
    if score(first)[1] >= score(second)[1]:
        return "first"
    return "second"


for name, answer in ANSWERS.items():
    covered, points = score(answer)
    print(name, covered, points)

print("B vs C:", "B" if pair(ANSWERS["B"], ANSWERS["C"]) == "first" else "C")
print("C vs B:", "C" if pair(ANSWERS["C"], ANSWERS["B"]) == "first" else "B")

SHORT = ANSWERS["C"]
LONG = SHORT + " " + " ".join(["really"] * 30)
print("short:", score(SHORT)[1], "long:", score(LONG)[1])
print("without length bonus:", score(SHORT, False)[1], score(LONG, False)[1])

HUMAN = {"A": 5, "B": 2, "C": 2, "D": 5, "E": 5}
judge = {name: score(answer)[1] for name, answer in ANSWERS.items()}
fixed = {name: score(answer, False)[1] for name, answer in ANSWERS.items()}
print("human:", HUMAN)
print("judge:", judge)
print("exact agreement with length bonus:", sum(HUMAN[k] == judge[k] for k in HUMAN), "/", len(HUMAN))
print("judge without length bonus:", fixed)
print("exact agreement without length bonus:", sum(HUMAN[k] == fixed[k] for k in HUMAN), "/", len(HUMAN))


def pair_fixed(first_name, second_name):
    a, b = fixed[first_name], fixed[second_name]
    if a == b:
        return min(first_name, second_name)
    return first_name if a > b else second_name


print("fixed B vs C:", pair_fixed("B", "C"))
print("fixed C vs B:", pair_fixed("C", "B"))""",
        "line_notes": [
            "The rubric maps each point to its evidence, so a verdict can name the point instead of a vibe.",
            "The length bonus simulates verbosity bias: a real judge rewards padding even when nobody coded an explicit bonus.",
            "pair() returns the first answer on ties - that single >= is position bias in one line.",
            "Swapping the order is the cheapest bias test: a consistent judge names the same winner both times.",
            "Calibration is the only defence against a judge that looks reasonable: compare with human labels, per class.",
            "The fixed judge is pointwise with a deterministic tie-break by id, so order cannot change the verdict.",
            "Agreement is a blunt metric - it hides which class is confused - but it immediately shows the length effect.",
        ],
        "expected_output": r"""A ['retrieval', 'grounding', 'citation'] 5
B ['retrieval'] 2
C ['retrieval'] 2
D ['retrieval', 'grounding', 'citation'] 5
E ['retrieval', 'grounding', 'citation'] 6
B vs C: B
C vs B: C
short: 2 long: 3
without length bonus: 2 2
human: {'A': 5, 'B': 2, 'C': 2, 'D': 5, 'E': 5}
judge: {'A': 5, 'B': 2, 'C': 2, 'D': 5, 'E': 6}
exact agreement with length bonus: 4 / 5
judge without length bonus: {'A': 5, 'B': 2, 'C': 2, 'D': 5, 'E': 5}
exact agreement without length bonus: 5 / 5
fixed B vs C: B
fixed C vs B: B""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The judge says the new model is better, but users disagree. Diagnose in this order: "
            "(1) swap A/B - if the verdict flips with the order, it is position bias; (2) pad the "
            "winning answer with filler - if it still wins, verbosity bias; (3) have the judge score "
            "outputs from its own model family - if those win, self-preference; (4) check agreement "
            "with the human-labelled sample and look at which class it confuses; (5) read the rubric "
            "for a point that rewards wording rather than substance. Fix with per-point verdicts, "
            "order randomisation, length controls, a different judge family and re-calibration. Never "
            "tune the judge until it agrees with the result you wanted - that is overfitting the metric."
        ),
        "followups": [
            {
                "q": "Why ask for per-point verdicts instead of one overall score?",
                "a": "Because a verdict per reference point is local and checkable: a human can agree or disagree with each claim, and the missing points become the follow-up question. One aggregate number hides which part failed and rewards fluency. It is the evaluation equivalent of per-class metrics instead of accuracy.",
            },
            {
                "q": "How do you calibrate a judge?",
                "a": "Build a human-labelled sample covering the classes you care about (correct, wrong, keyword dump, too short), run the judge on it, and measure agreement plus the confusion per class. Re-run whenever the judge model or prompt changes, because a judge change is a metric change. Keep a human-reviewed sample permanently.",
            },
            {
                "q": "When is pairwise evaluation better than pointwise?",
                "a": "For preferences between two outputs: relative judgement is easier and more stable than absolute scoring, and it avoids scale drift. The costs are O(n^2) comparisons, position bias (swap orders), and no absolute quality number. Use pairwise for 'which is better', pointwise for 'is it good enough' and for per-point diagnostics.",
            },
            {
                "q": "Can you use a judge to grade another judge?",
                "a": "Only with human anchors, or you are measuring correlated errors. Two models of the same family can share the same bias, and a stronger judge grading a weaker one mostly measures style. The reliable chain ends in human labels; a judge can triage which examples deserve them.",
            },
            {
                "q": "How does this apply to RAG answers specifically?",
                "a": "Separate the failure modes in the rubric: retrieval miss (the evidence is absent), hallucination (claims not in the context), unsupported citation (the cited chunk does not contain the claim) and incomplete answer. A pointwise rubric with the reference chunks can mark each separately, which tells you whether to fix the retriever or the generator - the same split as recall@k versus faithfulness.",
            },
        ],
        "spoken_answer": (
            "An LLM judge is a model that grades free-text output against a rubric - pointwise, "
            "pairwise or against a reference. It scales evaluation where exact match fails and human "
            "review is too expensive, but it is an instrument with biases: it prefers the first "
            "answer, longer answers, and its own style. So I treat the judge like a metric that needs "
            "calibration: per-point verdicts rather than one number, swapped orders for pairwise, "
            "length-controlled tests, a judge from a different family than the candidate, and "
            "agreement measured on a human-labelled sample. I pin the judge's version with every "
            "score, because changing the judge changes the metric. In a RAG system I would separate "
            "retrieval failures from unsupported claims in the rubric, so the score tells me what to "
            "fix."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py asks for one verdict per reference point (correct, wrong or missing) instead of an overall score. Why?",
                "a": "Each verdict names the claim it judges, so a human can agree or disagree locally and the missing points become the follow-up. An aggregate number is unverifiable and rewards fluency. It is the same reason the repo reports per-class metrics rather than accuracy alone.",
            },
            {
                "q": "app/coach/judge.py truncates the candidate answer at 6000 characters and the model answer at 1500. What evaluation error does that create?",
                "a": "A correct point made after the cut is judged missing, so the score depends on where the answer was cut rather than on its content. Mitigations: log when truncation happened, ask for concise answers, summarise before judging, or move the important content earlier. The limit is acceptable but must be visible.",
            },
            {
                "q": "app/coach/evaluation.py computes base = 100 * covered / (covered + missing) and then subtracts 30 per factual error. Why penalise errors so heavily?",
                "a": "Because a contradiction is worse than an omission: a fluent answer that says RAG retrains the weights should not score well just because it mentions many keywords. The 30-point weight is a policy choice, not a natural constant - it is documented and tested in tests/test_coach_evaluation.py, where the retraining claim must lose to the correct answer.",
            },
            {
                "q": "In app/coach/evaluation.py, _style_dimensions scores clarity and structure separately from correctness. Why keep them separate?",
                "a": "Style must never decide correctness: a well-formatted wrong answer should not pass, and a clumsy correct one should not fail. Reporting them as separate dimensions keeps the technical score honest while still giving feedback on clarity and structure. The WEIGHTS dict is the explicit policy for how they combine.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py labels answers correct, wrong, keyword_dump and too_short, and the pass condition is that every correct answer outscores every bad one. Why that condition rather than an absolute threshold?",
                "a": "It tests discrimination, not the scale: a judge that gives everything 90 still fails because the ordering is broken. Absolute thresholds drift when the judge or rubric changes; the ordering property is what you actually rely on. scripts/run_answer_set.py runs it against a real judge, while the unit test uses a fake judge to check only the plumbing.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Add an answer F that contains all three keywords but states a "
            "wrong claim (for example that RAG updates the weights) and explain why the rubric gives "
            "it full marks - then add a wrong-claim penalty. Finally change the length bonus to one "
            "point per five words and re-check agreement with the human labels."
        ),
        "common_errors": [
            "Treating one judge score as ground truth",
            "Not swapping the order in pairwise evaluation",
            "Calibrating on the same examples used to tune the judge",
            "Ignoring length bias and rewarding padding",
            "Using the same model family for candidate and judge",
            "No pinned judge version, so scores drift silently",
            "A rubric that rewards keywords rather than the mechanism",
            "Averaging away a critical failure",
        ],
        "modifications": [
            "Add a wrong-claim penalty to score() and re-run the calibration.",
            "Add a third judge and take the majority verdict.",
            "Compute a simple Cohen's kappa instead of exact agreement.",
            "Make the judge order-independent by sorting answers by id before pairing.",
        ],
        "challenge": (
            "Build a judge calibration report: per-point verdicts, swapped-order consistency, "
            "length-controlled pairs and agreement with a human-labelled set - then decide whether "
            "to ship the judge or the prompt it is meant to grade."
        ),
        "interview": [
            {"q": "How do you validate an LLM judge?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a RAG system end to end?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What biases does LLM-as-a-judge have?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mlops-dvc": {
        "depth": "full",
        "intro": (
            "In one sentence: DVC versions data and models by content hash while Git holds only the "
            "pointers, so a commit identifies both the code and the exact bytes - and pipeline stages "
            "re-run only when their declared inputs change. This topic covers the cache/pointer split, "
            "stage caching, a stale-cache bug and the follow-ups."
        ),
        "what": (
            "DVC (Data Version Control) is a layer over Git for large files and ML pipelines. "
            "`dvc add data.csv` stores the file in a content-addressed cache and writes a small "
            "`data.csv.dvc` pointer (hash and size) that Git commits. A remote stores the cache for "
            "other machines. `dvc.yaml` declares stages (command, dependencies, outputs) and "
            "`dvc.lock` pins the hashes of a run, so `dvc repro` rebuilds only stages whose inputs "
            "changed. Git versions the recipe and the pointers; DVC versions the ingredients."
        ),
        "why": (
            "Git stores full snapshots of binaries and bloats history, but an experiment is only "
            "reproducible if you can name the exact dataset, code, config and weights behind it. "
            "DVC lets one commit identify all of them, deduplicates identical content, and avoids "
            "re-running unchanged pipeline stages. It also makes 'which data trained this model?' a "
            "hash lookup instead of a guess."
        ),
        "where": [
            "Datasets too large for Git",
            "Model checkpoints and fine-tuned adapters",
            "Evaluation sets and prompt datasets",
            "Pipeline stages: prepare, train, evaluate",
            "Sharing a cache across a team or CI",
        ],
        "how": [
            "dvc init in a Git repo.",
            "dvc add data/ -> pointer committed, data ignored by Git.",
            "dvc remote add and dvc push / dvc pull to move the cache.",
            "Declare stages in dvc.yaml: cmd, deps, outs.",
            "dvc repro runs the graph and skips stages whose dependency hashes match.",
            "Commit dvc.lock so a run is pinned to exact hashes.",
            "dvc checkout restores the data version that matches the commit.",
            "Prune or back up the cache deliberately - it is the history.",
        ],
        "tradeoffs": [
            "DVC vs Git LFS: LFS versions big files but has no pipeline cache or lockfile; DVC adds stage caching and remotes. LFS is simpler if you only need storage.",
            "Cache vs remote: the local cache is fast, the remote is the source of truth for other machines - a pointer without a pushed remote is useless.",
            "File vs directory granularity: a directory hash changes if any file changes, which is either exactly what you want or too coarse.",
            "Pipeline caching vs correctness: an undeclared dependency makes a stale stage look cached - the most dangerous failure mode.",
            "Storage cost vs reproducibility: every version stays until pruned; pruning the wrong thing breaks an old experiment.",
            "Lockfile conflicts: dvc.lock is generated and should be regenerated by a run, not merged by hand.",
        ],
        "architecture": [
            "workspace file -> dvc add -> .dvc pointer (md5, size) committed to Git",
            "bytes -> .dvc/cache/xx/yyyy (content-addressed, deduplicated)",
            "remote (S3/GCS/Azure/local) -> dvc push / dvc pull",
            "dvc.yaml stage graph + dvc.lock hashes -> dvc repro -> cache hit or command",
            "git checkout commit -> dvc checkout -> exact data version in the workspace",
        ],
        "worked_example": (
            "A 17-byte file hashes to ad917433 and is stored once; the pointer is all Git sees. "
            "Checkout works from the local cache. On another machine with an empty cache it fails "
            "with 'missing object ad917433: push the cache to a remote'; after pushing, the same "
            "pointer restores the exact bytes. In the pipeline, the first run executes all three "
            "stages, an identical second run reports all cached, changing the raw data reruns all "
            "three because each depends on the previous output, and changing src/train.py skips "
            "prepare but reruns train and evaluate. The bug: when train secretly reads src/train.py "
            "without declaring it, a code change prints 'cached' and returns the old model."
        ),
        "skeleton": """import hashlib

class Cache:
    def __init__(self):
        self.objects = {}

    def add(self, data):
        # TODO: content hash, store once
        ...

    def get(self, digest):
        ...

def run_pipeline(files, stages):
    # TODO: stage key = hash(stage name + deps)
    # TODO: on hit restore outputs; on miss run and store
    ...
""",
        "implementation": r"""import hashlib


class Cache:
    def __init__(self):
        self.objects = {}

    def add(self, data):
        digest = hashlib.sha256(data).hexdigest()[:8]
        self.objects.setdefault(digest, data)
        return digest

    def get(self, digest):
        return self.objects.get(digest)


CACHE = Cache()
REMOTE = {}


def make_pointer(path, data):
    digest = CACHE.add(data)
    return {"path": path, "md5": digest, "size": len(data)}


def push(ptr):
    REMOTE[ptr["md5"]] = CACHE.get(ptr["md5"])


def checkout(ptr, cache, remote):
    data = cache.get(ptr["md5"]) or remote.get(ptr["md5"])
    if data is None:
        raise FileNotFoundError(f"missing object {ptr['md5']}: push the cache to a remote")
    if len(data) != ptr["size"]:
        raise ValueError(f"object {ptr['md5']} is corrupt")
    return data


raw = b"raw,features\n1,2\n"
ptr = make_pointer("data/raw.csv", raw)
print("git sees:", ptr)
print("cache objects:", len(CACHE.objects))
print("checkout local:", checkout(ptr, CACHE, {}))

other = Cache()
try:
    checkout(ptr, other, {})
except FileNotFoundError as exc:
    print("error:", exc)

push(ptr)
print("remote objects:", len(REMOTE))
print("checkout remote:", checkout(ptr, other, REMOTE))
print("dedupe:", ptr["md5"] == CACHE.add(raw), "objects:", len(CACHE.objects))

STAGES = [
    {"name": "prepare", "deps": ["data/raw.csv"], "outs": ["data/clean.csv"]},
    {"name": "train", "deps": ["data/clean.csv", "src/train.py"], "outs": ["model.bin"]},
    {"name": "evaluate", "deps": ["model.bin", "data/clean.csv"], "outs": ["metrics.json"]},
]


def prepare(deps):
    return {"data/clean.csv": deps["data/raw.csv"].replace(b"raw", b"clean")}


def train(deps):
    return {"model.bin": b"model(" + deps["data/clean.csv"] + b")@" + deps["src/train.py"]}


def evaluate(deps):
    return {"metrics.json": f"score={len(deps['model.bin']) % 7}".encode()}


FUNCS = {"prepare": prepare, "train": train, "evaluate": evaluate}
STAGE_CACHE = {}
OUT_CACHE = {}


def digest(blob):
    return hashlib.sha256(blob).hexdigest()[:8]


def run_pipeline(files, stages=STAGES):
    files = dict(files)
    for stage in stages:
        key = digest(stage["name"].encode() + b"|" + b"|".join(files[d] for d in stage["deps"]))
        if STAGE_CACHE.get(stage["name"]) == key:
            files.update(OUT_CACHE[stage["name"]])
            print(f"{stage['name']}: cached")
            continue
        outs = FUNCS[stage["name"]]({d: files[d] for d in stage["deps"]})
        files.update(outs)
        STAGE_CACHE[stage["name"]] = key
        OUT_CACHE[stage["name"]] = outs
        print(f"{stage['name']}: ran -> {sorted(outs)}")
    return files


FILES = {"data/raw.csv": b"raw,features\n1,2\n", "src/train.py": b"fit()"}
print("--- first run ---")
FILES = run_pipeline(FILES)
print("--- same inputs ---")
FILES = run_pipeline(FILES)
print("--- raw data changed ---")
FILES["data/raw.csv"] = b"raw,features\n1,2\n3,4\n"
FILES = run_pipeline(FILES)
print("--- training code changed ---")
FILES["src/train.py"] = b"fit(max_iter=10)"
FILES = run_pipeline(FILES)

print("--- undeclared dependency ---")
BAD = [{"name": "train", "deps": ["data/clean.csv"], "outs": ["model.bin"]}]
SECRET_READS = {"src/train.py": b"fit()"}


def bad_train(deps):
    return {"model.bin": b"model(" + deps["data/clean.csv"] + b")@" + SECRET_READS["src/train.py"]}


FUNCS["train"] = bad_train
STAGE_CACHE.clear()
files = {"data/clean.csv": b"clean,features\n1,2\n", "src/train.py": b"fit()"}
print("before:", run_pipeline(files, BAD)["model.bin"])
SECRET_READS["src/train.py"] = b"fit(max_iter=10)"
print("after code change:", run_pipeline(files, BAD)["model.bin"])""",
        "line_notes": [
            "The pointer is tiny and Git-friendly; the bytes are content-addressed and deduplicated.",
            "Dedupe falls out of hashing: identical content has the same digest and is stored once.",
            "Checkout needs the object itself - a pointer without a pushed remote is a dead reference.",
            "The stage key is a hash of the stage name and its declared dependencies; that is dvc.lock's role in miniature.",
            "A cache hit must restore the outputs, not merely skip the command - otherwise downstream stages see missing files.",
            "The undeclared dependency is invisible: the stage key did not include the file the function actually read.",
            "Pipeline caching is only as correct as the dependency list, which is why dvc.lock is reviewed with the code.",
        ],
        "expected_output": r"""git sees: {'path': 'data/raw.csv', 'md5': 'ad917433', 'size': 17}
cache objects: 1
checkout local: b'raw,features\n1,2\n'
error: missing object ad917433: push the cache to a remote
remote objects: 1
checkout remote: b'raw,features\n1,2\n'
dedupe: True objects: 1
--- first run ---
prepare: ran -> ['data/clean.csv']
train: ran -> ['model.bin']
evaluate: ran -> ['metrics.json']
--- same inputs ---
prepare: cached
train: cached
evaluate: cached
--- raw data changed ---
prepare: ran -> ['data/clean.csv']
train: ran -> ['model.bin']
evaluate: ran -> ['metrics.json']
--- training code changed ---
prepare: cached
train: ran -> ['model.bin']
evaluate: ran -> ['metrics.json']
--- undeclared dependency ---
train: ran -> ['model.bin']
before: b'model(clean,features\n1,2\n)@fit()'
train: cached
after code change: b'model(clean,features\n1,2\n)@fit()'""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "dvc repro says everything is up to date, but the model changed. Diagnose: (1) read "
            "dvc.lock - which dependencies are recorded? (2) compare dvc status with what the stage "
            "command actually reads: grep the script for open, read, import and config lookups; (3) "
            "check whether the code file, config or environment variable is a declared dep; (4) run "
            "dvc repro -f to force and see whether the output actually changes. Common causes: a "
            "script imports a module or reads a config not listed in deps, an env var changes "
            "behaviour, a directory dep hides a gitignored file, or a stage has no declared outs. "
            "Fix by declaring every input (directory deps for data dirs) and reviewing dvc.lock in "
            "PRs. Never 'fix' it by deleting the cache - you lose reproducibility."
        ),
        "followups": [
            {
                "q": "Does DVC replace Git?",
                "a": "No. It layers on Git: Git versions the code, the .dvc pointers and dvc.lock, while DVC versions the bytes in its cache and remote. You still commit, branch and review with Git; DVC just keeps large content out of it.",
            },
            {
                "q": "Is Git LFS enough instead?",
                "a": "For pure big-file storage, maybe: LFS replaces large blobs with pointers. But LFS has no pipeline stage cache, no lockfile of run hashes, and no built-in data-graph. If you only need to store weights, LFS is simpler; if you need reproducible pipelines and 'why did this stage rerun', DVC does more.",
            },
            {
                "q": "Where does the data actually live?",
                "a": "In the local cache (.dvc/cache) after dvc add, and in a remote after dvc push. The working copy is a checkout from the cache. That is why a fresh clone needs dvc pull before the data exists, and why the remote must outlive any one machine.",
            },
            {
                "q": "How do you reproduce an experiment from six months ago?",
                "a": "Check out the commit (code + pointers + dvc.lock), dvc pull or dvc checkout to restore the exact data, then re-run with the pinned environment. It only works if the remote still has the objects and the environment is pinned too - DVC does not version your Python packages.",
            },
            {
                "q": "What breaks reproducibility even with DVC?",
                "a": "Missing remote objects after pruning, undeclared dependencies, mutable external data (a live API or database), unpinned environment, secrets in the cache, and hand-edited lockfiles. DVC versions data; it does not make a pipeline deterministic by itself.",
            },
        ],
        "spoken_answer": (
            "DVC versions large data and models without putting them in Git. The bytes go into a "
            "content-addressed cache and a remote; Git commits only a small pointer with the hash "
            "and size, so a commit identifies the exact data. On top of that, dvc.yaml declares "
            "pipeline stages with dependencies and outputs, and dvc.lock records the hashes of a "
            "run, so dvc repro skips stages whose inputs are unchanged. The main failure mode is an "
            "undeclared dependency: the stage reads a config or code file that is not in its deps, "
            "so it reports 'cached' after the change and quietly returns stale output. I would "
            "review dvc.lock with the code, declare directory dependencies deliberately, and always "
            "push the cache to a remote - a pointer without the object is useless on another "
            "machine."
        ),
        "project_drill": [
            {
                "q": ".gitignore ignores /data/* except /data/labs/, plus *.db, /documents/ and /screenshots/. What versioning policy does that express?",
                "a": "Runtime data and generated artefacts stay out of Git; only small lab fixtures are tracked. That is exactly the Git/DVC boundary: if any of those ignored artefacts ever became necessary to reproduce a result, they would be DVC-versioned rather than committed. As it stands, the repo has nothing large enough to need DVC.",
            },
            {
                "q": "data/labs/dummy_handbook.md is a small markdown fixture. Would you put it in DVC? Why not?",
                "a": "No. A few KB of text diffs well and deduplicates in Git; DVC would add a pointer, a cache and a remote for no benefit. DVC earns its keep with large binaries - model weights, multi-GB datasets - not with a handbook fixture.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py is a labelled evaluation set stored in code. Is that a versioned artefact too?",
                "a": "Yes - it decides judge calibration, so changing it changes the metric. Git is the right store while it is small text labels (you can diff and review it); DVC would be right once it grows into a large dataset or includes generated outputs. The principle is the same: the artefact behind a number must be identifiable.",
            },
            {
                "q": "app/domain/llm.py calls Ollama instead of storing weights in the repo. What does that mean for DVC here?",
                "a": "There are no model weights to version - the model is an external service. If you fine-tuned an adapter, DVC would version the adapter weights while Git kept the training code, config and eval set. The repo's choice to depend on an external model removes the largest binary artefact, which is why DVC is not part of this setup.",
            },
            {
                "q": "docs/ARCHITECTURE.md says SQLite is the source of truth and runtime data lives in %LOCALAPPDATA%. Why is a database not a Git/DVC artefact?",
                "a": "A live database is mutable state, not a versioned input: you migrate and back it up, you do not commit it. If an experiment needs a snapshot, export it and version the export. DVC is for inputs and outputs of pipelines, not for the running system's state - and the .gitignore for *.db says the same thing.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the stage key to omit the stage name and explain "
            "what collision could happen. Add a config file to train's deps and watch the stage "
            "rerun when it changes."
        ),
        "common_errors": [
            "Committing the data directory instead of the pointer",
            "A pointer whose objects were never pushed to a remote",
            "Forgetting to declare a code or config file as a dependency",
            "Hand-editing dvc.lock",
            "Pruning the cache for an experiment you still need",
            "Treating dvc status as proof that a stage is correct",
            "Putting secrets in the data cache or remote",
        ],
        "modifications": [
            "Add a failing stage and show that downstream stages do not run.",
            "Include the function source in the stage key and show the stale bug disappear.",
            "Simulate a remote that lost an object and report the error.",
            "Add a second file with identical content and show deduplication.",
        ],
        "challenge": (
            "Design the versioning layout for a fine-tuning workflow - dataset, prompt set, adapter "
            "weights, eval metrics. Decide what goes in Git, what in DVC and what in a model "
            "registry, and how you would reproduce a run from a commit."
        ),
        "interview": [
            {"q": "How do you reproduce an experiment from six months ago?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "DVC versus Git LFS - when would you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What artefacts do you version in an ML project?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mlops-prompt-versioning": {
        "depth": "full",
        "intro": (
            "In one sentence: a prompt is code - template, model and settings together - so it needs "
            "an id, a regression set and a gate before it reaches production. This topic covers the "
            "version tuple, per-slice evaluation, a prompt change that improves the average while "
            "breaking one case, and the follow-ups."
        ),
        "what": (
            "Prompt versioning is treating each prompt template as an immutable artefact with an id, "
            "alongside the model name and inference settings that change its behaviour. It includes "
            "the regression set built from real inputs and expected properties, the offline "
            "evaluation run on every change, the per-slice comparison, the deployment gate, and "
            "logging the version with every production response so a quality change can be "
            "attributed and rolled back."
        ),
        "why": (
            "A prompt edit is a behaviour change - often larger than a code change - but it is easy "
            "to make in a text field with no review, no test and no rollback. Without a version id in "
            "the logs you cannot even tell which prompt produced a bad answer, and without a "
            "regression set you cannot see that a 'minor wording improvement' broke a case the "
            "average hides. The average is a summary; the decision needs per-slice evidence."
        ),
        "where": [
            "RAG answer prompts",
            "Tool-call and JSON formatting prompts",
            "Extraction and classification",
            "Agent system prompts and planning instructions",
            "Summarisation and rewriting",
            "Judge prompts used for evaluation - they are prompts too",
        ],
        "how": [
            "Store templates in Git or a registry with an id; hash the content if you want tamper evidence.",
            "Define a version as template + model + settings (temperature, top_p, tools). Log all of it.",
            "Build a regression set from real failures, with expected properties rather than exact strings for free text.",
            "Run the offline evaluation on every change and report per slice, not only the average.",
            "Gate: do not ship if a previously passing critical case regresses.",
            "Shadow or canary the change and compare logs by version.",
            "Roll back by deploying the previous version id - no data migration needed.",
            "Re-run the set when the judge, model or rubric changes, because the metric changed too.",
        ],
        "tradeoffs": [
            "Prompt as code vs config/database: code gives review, diff and rollback; config gives fast edits and no deploy, at the cost of drift and no review.",
            "Exact assertions vs judge-based checks: exact is crisp and brittle; a judge is flexible and noisy - use both where each fits.",
            "Average vs per-slice: a better average can hide a critical regression, but slicing multiplies comparisons and can manufacture noise.",
            "Bigger regression set vs fast feedback: more coverage catches more, but slow sets get skipped.",
            "One global prompt vs per-task prompts: shared improvements vs coupled regressions.",
            "Pinned model vs latest model: reproducibility vs capability - changing the model is a version change either way.",
        ],
        "architecture": [
            "prompt registry (id, template, metadata) -> renderer -> model + settings -> response",
            "response logger: prompt id, model, settings, input hash",
            "eval harness: regression set, slice tags, assertions or judge -> per-slice report",
            "gate: ship only if no passing case regressed; shadow comparison before full rollout",
            "regression set fed by production failures",
        ],
        "worked_example": (
            "v1 passes 2 of 4 cases: it hallucinates when the context is missing and returns prose "
            "when JSON was asked. v2 adds 'use only the context', 'say you do not know' and 'answer in "
            "one short sentence' - it fixes both, so the average rises to 3 of 4. But the multi-fact "
            "case flips from pass to fail: the one-sentence rule truncates a two-item answer. The "
            "multi-fact slice goes 1/1 -> 0/1, the regression gate blocks v2, and the case joins the "
            "regression set. The version tuple is {prompt: v2, model: fake-1, temperature: 0}; "
            "changing the temperature makes it a different version even with the same template."
        ),
        "skeleton": """PROMPTS = {
    "v1": "Answer the question using the context. Be brief.",
    "v2": "Answer using only the context. If it is missing, say you do not know.",
}
CASES = [
    {"id": "two-facts", "must": ["casual", "sick"], "slice": "multi-fact"},
]

def evaluate(version):
    # TODO: render, call the model, check the expected properties
    ...

# TODO: per-slice pass rates
# TODO: regression gate: ship only if no passing case broke
# TODO: log the version tuple with every response
""",
        "implementation": r"""import hashlib

PROMPTS = {
    "v1": "Answer the question using the context. Be brief.",
    "v2": (
        "Answer the question using only the context. "
        "If the context is missing, say you do not know. "
        "Answer in one short sentence."
    ),
}

CASES = [
    {"id": "rag-basic", "question": "What is RAG?", "context": "RAG retrieves documents and grounds the answer.", "must": ["retriev"], "slice": "normal"},
    {"id": "missing-context", "question": "What is RAG?", "context": "", "must": ["do not know"], "slice": "missing-evidence"},
    {"id": "two-facts", "question": "What are the leave types?", "context": "Casual leave is 12 days. Sick leave is 10 days.", "must": ["casual", "sick"], "slice": "multi-fact"},
    {"id": "json-format", "question": "Return the leave count as JSON.", "context": "Casual leave is 12 days.", "must": ['{"days": 12}'], "slice": "format"},
]


def model(prompt, case):
    context = case["context"]
    if not context:
        if "do not know" in prompt:
            return "I do not know based on the context."
        return "RAG is retrieval augmented generation."
    if "JSON" in case["question"]:
        return '{"days": 12}' if "only the context" in prompt else "The count is twelve."
    if "leave types" in case["question"]:
        if "one short sentence" in prompt:
            return "Casual leave is 12 days."
        return "Casual leave is 12 days and sick leave is 10 days."
    return "RAG retrieves documents and grounds the answer."


def evaluate(version):
    prompt = PROMPTS[version]
    results = []
    for case in CASES:
        answer = model(prompt, case)
        passed = all(token.lower() in answer.lower() for token in case["must"])
        results.append({"id": case["id"], "slice": case["slice"], "passed": passed, "answer": answer})
    return results


for version in PROMPTS:
    results = evaluate(version)
    print(f"{version}: {sum(r['passed'] for r in results)}/{len(results)}")
    for r in results:
        print(f"  {r['id']:16} {r['slice']:17} {'pass' if r['passed'] else 'FAIL'}  {r['answer']}")


def by_slice(version):
    out = {}
    for r in evaluate(version):
        ok, total = out.get(r["slice"], (0, 0))
        out[r["slice"]] = (ok + r["passed"], total + 1)
    return out


print("v1 slices:", by_slice("v1"))
print("v2 slices:", by_slice("v2"))

before = {r["id"]: r["passed"] for r in evaluate("v1")}
after = {r["id"]: r["passed"] for r in evaluate("v2")}
regressions = [cid for cid in before if before[cid] and not after[cid]]
print("regressions:", regressions)
print("ship v2:", not regressions)

DEPLOYMENT = {"prompt": "v2", "model": "fake-1", "temperature": 0}
print("log with every response:", DEPLOYMENT)
print("same prompt, different settings is a new version:", {**DEPLOYMENT, "temperature": 0.7} != DEPLOYMENT)

prompt_ids = {name: hashlib.sha256(text.encode()).hexdigest()[:8] for name, text in PROMPTS.items()}
print("content ids:", prompt_ids)""",
        "line_notes": [
            "A 'minor wording' change is a behaviour change: v2's extra instructions fix missing-context and JSON but truncate multi-fact.",
            "The average is a summary, not a decision: 3/4 beats 2/4 yet hides the regression.",
            "Slices show which capability moved - the multi-fact slice flipped even though the total rose.",
            "The gate is a rule, not a dashboard: ship = no passing case broke.",
            "A version includes model and settings, not just the template text.",
            "Content hashes catch an edit that keeps the display name 'v2'.",
            "Logging the version with each response is what makes attribution and rollback possible.",
        ],
        "expected_output": r"""v1: 2/4
  rag-basic        normal            pass  RAG retrieves documents and grounds the answer.
  missing-context  missing-evidence  FAIL  RAG is retrieval augmented generation.
  two-facts        multi-fact        pass  Casual leave is 12 days and sick leave is 10 days.
  json-format      format            FAIL  The count is twelve.
v2: 3/4
  rag-basic        normal            pass  RAG retrieves documents and grounds the answer.
  missing-context  missing-evidence  pass  I do not know based on the context.
  two-facts        multi-fact        FAIL  Casual leave is 12 days.
  json-format      format            pass  {"days": 12}
v1 slices: {'normal': (1, 1), 'missing-evidence': (0, 1), 'multi-fact': (1, 1), 'format': (0, 1)}
v2 slices: {'normal': (1, 1), 'missing-evidence': (1, 1), 'multi-fact': (0, 1), 'format': (1, 1)}
regressions: ['two-facts']
ship v2: False
log with every response: {'prompt': 'v2', 'model': 'fake-1', 'temperature': 0}
same prompt, different settings is a new version: True
content ids: {'v1': '3764aa8d', 'v2': '62dfa653'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Quality dropped after a prompt tweak, but nobody changed the code. Diagnose: (1) find "
            "the prompt version in the response logs - if it is not logged, adding it is the first "
            "fix; (2) replay stored inputs against the old and new version; (3) diff per slice, not "
            "the average; (4) rule out confounders: model version, temperature, retrieval index, "
            "context length; (5) check whether the regression set covers the failing slice - if not, "
            "add the production failure to it. Fix by reverting to the last good version, keeping "
            "the failure as a permanent test, and shipping only when the gate passes. Never tune the "
            "prompt on the same examples you report."
        ),
        "followups": [
            {
                "q": "What exactly counts as a prompt version?",
                "a": "The template plus everything that changes its behaviour: model name, temperature, top_p, max tokens, tool schema and any retrieval settings baked into the prompt. A template id alone is not enough - the same text with a different model or temperature is a different version, and the log must record the whole tuple.",
            },
            {
                "q": "Why build the regression set from failures instead of synthetic cases?",
                "a": "Because real failures encode the distribution you actually serve and the mistakes you actually made. Synthetic cases test what you imagined; a production failure tests what happened. Every bug becomes a permanent test, so the set grows into a memory of regressions rather than a guess.",
            },
            {
                "q": "Can an LLM judge gate prompt changes?",
                "a": "Yes, if it is calibrated and the rubric is per point - but keep deterministic assertions where possible (JSON valid, required key present, citation exists) and a human-reviewed sample. A judge is itself a prompt: changing it changes the metric, so pin it and re-calibrate.",
            },
            {
                "q": "How do you roll back a bad prompt?",
                "a": "Deploy the previous version id - that is the whole benefit of a registry. Because the id is logged with every response, you can measure the recovery instead of hoping. No data migration is involved, which is why prompt rollback should be faster than code rollback.",
            },
            {
                "q": "What is the risk of comparing many slices?",
                "a": "Multiple comparisons: with enough slices, some will regress by chance and you will chase noise. Pre-register the critical slices, use enough cases per slice, and treat a regression as a reason to look, not an automatic block, except for slices you declared critical.",
            },
        ],
        "spoken_answer": (
            "I treat a prompt as code: the template, the model and the settings together are one "
            "version with an id, and every production response logs that tuple. Before shipping a "
            "change I run a regression set built from real failures, with expected properties rather "
            "than exact strings for free text, and I compare per slice rather than only the average. "
            "The gate is simple: if a case that passed now fails, do not ship - even if the average "
            "improved. A prompt change can fix two cases and break one, and only the slice view shows "
            "it. I also pin a content hash so an edit cannot hide behind the same name, keep the "
            "failing case in the set forever, and roll back by redeploying the old id. In this repo "
            "the judge prompt is already a reviewed constant; what is missing is the id in the "
            "verdict log and the regression gate."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py keeps SYSTEM_RULES and the judge_prompt format as module constants. Why is that already a primitive prompt registry?",
                "a": "The prompt is code: reviewed, diffed and deployed with the judge. What is missing is the rest of the discipline - an id logged with every verdict, a regression set and a gate. A constant is versioned by Git, but a running response cannot say which version produced it.",
            },
            {
                "q": "app/coach/evaluation.py has a second judge prompt inside _refine_with_llm, separate from app/coach/judge.py. What is the versioning risk?",
                "a": "Two prompts for related tasks drift: a fix in one is invisible to the other, and their scores are not comparable. A registry with ids and one owner for the rubric prevents that. It is the same problem as two copies of a config file.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py is a labelled set of correct, wrong, keyword_dump and too_short answers. How does it act as a regression set?",
                "a": "It encodes the properties you demand - every correct answer must beat every bad one - so a prompt or judge change can be scored against it. scripts/run_answer_set.py runs it with a real judge; the unit test uses a fake judge for the plumbing. That is exactly the regression-set pattern, just small.",
            },
            {
                "q": "tests/test_coach_evaluation.py uses a FakeJudge with fixed verdicts. Why keep a fake judge in the unit tests?",
                "a": "It makes the test deterministic: a real judge is non-deterministic and would make the suite flaky. The fake checks the plumbing (score math, missing points, follow-up), while judge quality is checked separately by the calibration set and a real judge. Separating 'does the code work' from 'is the judge good' is the same separation as unit versus eval.",
            },
            {
                "q": "app/coach/prep.py builds prompts from templates with .format(...). What should be logged when one of those templates changes?",
                "a": "The template id or version and a hash of the rendered prompt, so a quality change can be attributed. A missing placeholder should be a hard error, not a silent empty string - quoting matters less than knowing which prompt produced which question.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Remove 'one short sentence' from v2 and confirm the multi-fact "
            "case passes again. Then add a case where v2 is better than v1 and decide with the gate "
            "rather than the average."
        ),
        "common_errors": [
            "Editing a prompt in production with no version id",
            "Logging the template name but not the model or settings",
            "Judging on the average and missing a slice regression",
            "Tuning and reporting on the same cases",
            "A regression set that is never updated from failures",
            "Exact-string assertions on free text",
            "Shipping a prompt without a rollback path",
        ],
        "modifications": [
            "Add temperature to the version tuple and a case that changes with it.",
            "Make the gate require no regression only in a declared critical slice.",
            "Add a content hash column and show an edit that keeps the name 'v2'.",
            "Add a fifth case taken from a 'production failure' and make it pass.",
        ],
        "challenge": (
            "Design a prompt release process for a team: registry, ids, per-slice gates, shadow "
            "traffic and rollback - and specify exactly what is logged for every response."
        ),
        "interview": [
            {"q": "How do you evaluate a prompt change?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you roll back a bad prompt?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you build a regression set for an LLM application?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
