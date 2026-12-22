"""Deep-topic batch E: the six core DSA patterns.

Arrays and prefix sums, hash maps, two pointers, sliding window, binary search
and stacks. Each blueprint follows the topic's existing explanation in
``dsa.py``; every ``implementation`` is standard-library Python whose exact
stdout is stored in ``expected_output``.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "dsa-arrays": {
        "depth": "full",
        "intro": (
            "In one sentence: an array is contiguous indexed storage, so access is O(1) - and a "
            "prefix-sum array turns any range sum into a single subtraction after one O(n) pass. "
            "This lesson covers the invariant, the update trade-off, working code and the "
            "off-by-one bug that quietly corrupts range queries."
        ),
        "what": (
            "An array is a contiguous block of elements addressed by index arithmetic. A prefix "
            "sum is an auxiliary array P where P[i] is the sum of the first i elements, so the sum "
            "of a[l:r] is P[r] - P[l]."
        ),
        "why": (
            "Range queries are everywhere - dashboards, sliding windows, image processing, score "
            "aggregation. Recomputing a range is O(n) each time; a prefix array pays O(n) once and "
            "answers every later query in O(1). The trade-off is that a point update invalidates "
            "all later prefixes, which is exactly why Fenwick and segment trees exist."
        ),
        "where": [
            "Analytics over time-series windows",
            "Subarray-sum interview questions",
            "Integral images in computer vision",
            "Rolling totals and running averages",
            "Score aggregation over leaderboard slices",
        ],
        "how": [
            "An array is contiguous memory: the address of a[i] is base + i * element_size, so indexing is O(1).",
            "Insertion or deletion in the middle shifts every later element: O(n). Appending is amortised O(1).",
            "Build the prefix array with P[0] = 0 and P[i + 1] = P[i] + a[i].",
            "The invariant after every step is P[i] == sum(a[0:i]).",
            "A range sum is P[r] - P[l]: the shared prefix cancels, which is why the answer is O(1).",
            "An empty range l == r gives P[l] - P[l] = 0 with no special case - a benefit of P[0] = 0.",
            "A point update shifts every P[j] with j > i, so the array version is O(n) per update; a Fenwick tree makes both update and query O(log n).",
            "Prefix counts plus a hash map generalise the idea to counting subarrays whose sum equals k, and that version still works with negative numbers.",
        ],
        "tradeoffs": [
            "Build once vs query many: O(n) preprocessing pays off after a couple of range queries.",
            "O(1) query vs O(n) update: the plain prefix array is one-sided; a Fenwick tree balances both at O(log n) with more code.",
            "Memory: the prefix array costs O(n) extra - normally worth it, but not for a single one-shot query.",
            "Negative values: prefix counts handle them; a sliding window does not, because validity stops being monotonic.",
            "Half-open [l, r) vs inclusive [l, r]: half-open composes with slicing and needs P[r] - P[l]; inclusive needs P[r + 1] - P[l].",
            "Fixed-width integers can overflow on large sums; Python ints are arbitrary precision, but the habit matters when the code is ported.",
        ],
        "architecture": [
            "array: contiguous memory -> base + i * size -> O(1) index, cache friendly iteration",
            "prefix: one pass -> P[i] = sum(a[:i]) -> invariant checked at every step",
            "query: P[r] - P[l] -> O(1), empty range returns 0",
            "update: rebuild O(n), or Fenwick / segment tree O(log n)",
            "prefix counts + dict -> count of subarrays with sum k, including negatives",
        ],
        "worked_example": (
            "a = [3, 1, 4, 2, 5]. P = [0, 3, 4, 8, 10, 15]. The sum of a[1:4] is 1 + 4 + 2 = 7 and "
            "P[4] - P[1] = 10 - 3 = 7. The sum of a[0:5] is 15, and the empty range a[2:2] is "
            "P[2] - P[2] = 0. Now change a[0] to 10: every entry of P from index 1 onward shifts, "
            "which is the O(n) update. If instead you need many updates, a Fenwick tree keeps "
            "O(log n) by storing partial sums in a tree over the same array."
        ),
        "skeleton": """from collections import Counter


def prefix(a):
    # TODO: start at [0] and append running totals
    ...


def range_sum(p, l, r):
    # TODO: sum of a[l:r], half-open
    ...


def count_subarrays(a, k):
    # TODO: seed the empty prefix, count running - k, then record running
    ...
""",
        "implementation": """from collections import Counter


def prefix(a):
    out = [0]
    for value in a:
        out.append(out[-1] + value)
    return out


def range_sum(p, l, r):
    # sum of a[l:r], half-open
    return p[r] - p[l]


a = [3, 1, 4, 2, 5]
p = prefix(a)
print("a      =", a)
print("prefix =", p)
print("sum a[1:4] =", range_sum(p, 1, 4))
print("sum a[0:5] =", range_sum(p, 0, 5))
print("empty a[2:2] =", range_sum(p, 2, 2))


def count_subarrays(a, k):
    seen = Counter({0: 1})
    total = running = 0
    for value in a:
        running += value
        total += seen[running - k]
        seen[running] += 1
    return total


print("subarrays summing to 5:", count_subarrays([1, 2, 3, 2], 5))
print("subarrays summing to 0:", count_subarrays([1, -1, 1, -1], 0))""",
        "line_notes": [
            "P starts with a single 0 so P[i] is the sum of the first i elements and no range needs a special case.",
            "range_sum is half-open [l, r): the element at r is excluded, matching Python slicing.",
            "a[1:4] prints 7, not 9: P[4] includes indices 0..3 and P[1] removes index 0.",
            "Counter({0: 1}) seeds the empty prefix, so a subarray starting at index 0 is counted.",
            "running - k asks whether an earlier prefix equalled running - k: exactly the subarrays ending here with sum k.",
            "The last test has negative values and still works, because the prefix method only needs equality, not monotonicity.",
        ],
        "expected_output": """a      = [3, 1, 4, 2, 5]
prefix = [0, 3, 4, 8, 10, 15]
sum a[1:4] = 7
sum a[0:5] = 15
empty a[2:2] = 0
subarrays summing to 5: 2
subarrays summing to 0: 4""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A revenue report replaced sum(a[l:r]) with p[r + 1] - p[l + 1], so every range silently "
            "dropped its first element; it was only noticed when a single-day range returned 0. "
            "Diagnose by writing a brute-force oracle: for every 0 <= l <= r <= n assert "
            "range_sum(p, l, r) == sum(a[l:r]). The first failing pair names the off-by-one exactly. "
            "Do not patch it by adding a[l] back - that hides the second bug. Fix the convention: "
            "document [l, r) at the function, keep P[i] = sum(a[:i]), rerun the oracle. Also check "
            "that building P does not mutate the input array in place: a caller that reuses a would "
            "see shifted data."
        ),
        "followups": [
            {
                "q": "Why is a prefix sum O(1) per query but O(n) per update?",
                "a": "P[i] depends on every element before i, so changing a[j] shifts every P[i] with i > j. Rebuilding is O(n). A Fenwick tree stores partial sums so only O(log n) nodes change, at the cost of a query that walks the tree instead of doing one subtraction.",
            },
            {
                "q": "When would you choose a Fenwick tree over a prefix array?",
                "a": "When updates and queries interleave. If you only query, the prefix array is simpler and faster. If you only update, keep the raw array. With both mixed, Fenwick gives O(log n) for each with tiny constants and O(n) memory; a segment tree is the choice when you need arbitrary range aggregates, not just sums.",
            },
            {
                "q": "Why does the subarray-sum-k trick need a hash map, and why does it survive negative numbers?",
                "a": "It counts earlier prefixes equal to running - k. That is an equality lookup, so a dict of prefix counts is the right structure. Negatives break sliding-window monotonicity but not prefix equality, which is why this version is the general one.",
            },
            {
                "q": "How do you extend prefix sums to 2D?",
                "a": "P[i][j] = a[i-1][j-1] + P[i-1][j] + P[i][j-1] - P[i-1][j-1]. A rectangle sum uses four terms by inclusion-exclusion: P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]. The same invariant, one dimension more.",
            },
            {
                "q": "When is an array the wrong data structure?",
                "a": "For frequent middle insertions and deletions (linked list or deque), for sparse integer keys (hash map), or for ordered range queries with interleaved updates (balanced tree). But for iteration, cache locality and index access, arrays usually win - which is why most structures are built on top of them.",
            },
        ],
        "spoken_answer": (
            "An array is contiguous memory with O(1) indexing, which makes it the default for ordered "
            "data. A prefix sum is a second array where P[i] is the sum of the first i elements, so any "
            "range sum a[l:r] is P[r] - P[l] in O(1) after one O(n) pass. The trade-off is updates: "
            "changing one element invalidates every later prefix, so if updates and queries interleave "
            "you move to a Fenwick or segment tree with O(log n) for both. I always use half-open ranges "
            "to match slicing, and I keep P[0] = 0 so empty ranges and ranges starting at zero need no "
            "special case. Prefix counts with a hash map extend the same idea to counting subarrays with "
            "a given sum, even with negative numbers."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py defines dsa-arrays with the Python implementation prefix + range_sum. Why is range_sum(p, l, r) documented as the sum of a[l:r] instead of a[l..r]?",
                "a": "Because half-open ranges match Python slicing and make the formula a single subtraction, p[r] - p[l]. An inclusive range would need p[r + 1] - p[l], and mixing the two conventions is exactly how off-by-one bugs appear. See dsa-arrays.",
            },
            {
                "q": "The same topic lists 'Prefix sums update in O(1) after an element changes' as a misconception. Why is it wrong?",
                "a": "A change at index i affects every prefix after i, so the update is O(n) unless you use a Fenwick or segment tree. The misconception confuses the O(1) query with the update. See dsa-arrays and adv-fenwick.",
            },
            {
                "q": "dsa-hash-maps declares dsa-arrays as a prerequisite. What does hashing borrow from arrays?",
                "a": "A hash table is an array of buckets: the hash picks an index and the array gives O(1) access to it. Collisions degrade to scanning a bucket, which is the array worst case. See dsa-hash-maps.",
            },
            {
                "q": "advanced_dsa.py defines adv-fenwick with dsa-arrays as a prerequisite. Why does a Fenwick tree depend on arrays?",
                "a": "It is an array-backed tree: tree[i] covers a range determined by the lowest set bit, updates climb i + (i & -i) and queries descend i - (i & -i). The prefix array is its simplest member, so understanding prefix sums is the prerequisite. See adv-fenwick.",
            },
            {
                "q": "dsa-binary-search also requires dsa-arrays. Why does binary search need an array specifically?",
                "a": "Because it indexes the middle element each step. That is O(1) in an array; in a linked list reaching the middle is O(n), which would erase the O(log n) gain. See dsa-binary-search.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change a[2] from 4 to 40 and predict every printed line "
            "before re-running - which prefix entries change, and which queries change with them?"
        ),
        "common_errors": [
            "Mixing inclusive and half-open ranges between build and query",
            "Forgetting P[0] = 0 and special-casing ranges that start at 0",
            "Assuming a prefix array supports cheap point updates",
            "Building the prefix array by mutating the input list",
        ],
        "modifications": [
            "Add a Fenwick-tree version that supports point updates and compare its answers with a rebuild on random data.",
            "Make range_sum inclusive and fix every caller, then rerun the brute-force oracle.",
            "Extend the idea to a 2D matrix and answer rectangle sums with inclusion-exclusion.",
        ],
        "challenge": (
            "Design a range-sum structure that supports both point updates and range queries in "
            "O(log n), and prove it with randomised tests against an O(n) rebuild."
        ),
        "interview": [
            {"q": "Find the subarray with sum k (handle negatives).", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Range-sum query with updates - which structure?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is prefix preprocessing worth it for many queries?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-hash-maps": {
        "depth": "full",
        "intro": (
            "In one sentence: a hash map hashes a key to a bucket, so average lookup is O(1) - and "
            "the interview depth is in collisions, resizing, and what you give up: ordering and a "
            "worst-case guarantee. This lesson shows the mechanism, working code, the mutable-key bug "
            "and the follow-ups."
        ),
        "what": (
            "A key-value structure backed by a hash table: hash the key, pick a bucket, compare keys "
            "inside. A set is the same table without values."
        ),
        "why": (
            "Linear search is O(n) and a balanced tree is O(log n). Hashing gives O(1) average when all "
            "you need is equality - which is most lookups. The price is memory, lost ordering, and a "
            "worst case that depends entirely on the hash function and the keys."
        ),
        "where": [
            "Seen-sets and duplicate detection",
            "Frequency counts over text or events",
            "Complement lookups such as two-sum",
            "Deduplicating URLs and events",
            "Rate-limiting counters per user",
            "Grouping rows by key",
        ],
        "how": [
            "Compute hash(key) -> an integer, then map it to a bucket index with a mask or modulo.",
            "The bucket holds entries; collisions are resolved by chaining (a list per bucket) or open addressing (probe the next slot).",
            "Lookup hashes the key, goes to the bucket and compares candidate keys with ==.",
            "Insert does the same: update if the key exists, otherwise append or probe.",
            "When entries / buckets (the load factor) crosses a threshold, resize and rehash everything.",
            "The contract: a == b implies hash(a) == hash(b). Equal hashes do not imply equal keys.",
            "Keys must be immutable in practice: if a key mutates, its hash changes and the entry is unreachable.",
            "Sets are maps without values; Python dicts preserve insertion order, which is not sorted order.",
        ],
        "tradeoffs": [
            "Memory: buckets and entries often cost more than the raw data; the load factor trades speed for space.",
            "Average O(1) vs worst O(n): adversarial collisions, a weak hash, or many equal hashes collapse to a list scan.",
            "Ordering: a dict iterates insertion order, not sorted order; sorting on demand is O(n log n).",
            "Only hashable keys: tuples, strings, ints, frozensets - not lists or dicts.",
            "Resizing is amortised O(1) but causes latency spikes; pre-size when the count is known.",
            "For ordered operations - min, max, range, predecessor - a balanced tree is O(log n) and correct where a hash map is not.",
        ],
        "architecture": [
            "key -> hash() -> bucket index (mask or modulo) -> bucket",
            "bucket -> entries -> key comparison with == -> value",
            "load factor -> resize -> rehash every entry",
            "dict (values, insertion order) / set (keys only) / frozenset (immutable, hashable)",
            "collision strategies: chaining vs open addressing",
        ],
        "worked_example": (
            "two_sum on [2, 7, 11, 15] with target 9: at index 0 the complement is 7 and it is not "
            "seen, so store {2: 0}; at index 1 the complement is 2 and it is seen at 0, so return "
            "[0, 1]. One pass instead of ten pairs. With [3, 3] and target 6 the second 3 finds the "
            "first, returning [0, 1] - that only works because the check happens before the insert. "
            "With [1, 2] and target 7 the complements are never present and the answer is []. And "
            "because 1 == 1.0 and their hashes are equal, {1: 'int', 1.0: 'float'} keeps one key: "
            "the first key object with the last value."
        ),
        "skeleton": """def two_sum(nums, target):
    # TODO: map value -> index, check the complement before inserting
    ...


words = "the cat and the dog and the cat".split()
counts = {}
# TODO: count with counts.get(word, 0) + 1
""",
        "implementation": """def two_sum(nums, target):
    seen = {}
    for i, value in enumerate(nums):
        need = target - value
        if need in seen:
            return [seen[need], i]
        seen[value] = i
    return []


print(two_sum([2, 7, 11, 15], 9))
print(two_sum([3, 3], 6))
print(two_sum([1, 2], 7))

words = "the cat and the dog and the cat".split()
counts = {}
for word in words:
    counts[word] = counts.get(word, 0) + 1
print(sorted(counts.items()))
print("most common:", max(counts, key=counts.get))

print("dedupe:", sorted(set([3, 1, 3, 2, 1])))

try:
    {[1, 2]: "list key"}
except TypeError:
    print("TypeError: a list is not hashable")

print("1 == 1.0:", 1 == 1.0, "| same hash:", hash(1) == hash(1.0))
print({1: "int", 1.0: "float"})""",
        "line_notes": [
            "seen maps value -> index, so the complement lookup is O(1) average instead of a scan.",
            "need is checked before inserting value: otherwise target 6 with [3] would return [0, 0].",
            "[3, 3] depends on that order - the second 3 sees the first in the map.",
            "counts.get(word, 0) + 1 is the counting idiom; collections.Counter is the shortcut.",
            "The TypeError is the hashability rule: a list cannot be a key because it can change.",
            "1 and 1.0 are equal with equal hashes, so the dict keeps the first key and the last value.",
        ],
        "expected_output": """[0, 1]
[0, 1]
[]
[('and', 2), ('cat', 2), ('dog', 1), ('the', 3)]
most common: the
dedupe: [1, 2, 3]
TypeError: a list is not hashable
1 == 1.0: True | same hash: True
{1: 'float'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A cache keyed by a mutable object loses entries. Passing a list as a key raises "
            "TypeError immediately - that is the lucky case. The silent version is a class that "
            "defines __hash__ over a field you later change: k = Key(1); cache[k] = 'a'; k.n = 2; "
            "cache[k] then raises KeyError even though it is the same object, because the hash "
            "changed and the lookup starts in a different bucket. Diagnose by printing hash(k) "
            "before and after the mutation. Fix: make keys immutable - a frozen dataclass, a tuple "
            "or a string - or key by a stable id. A second classic: deleting while iterating raises "
            "RuntimeError: dictionary changed size during iteration; iterate over list(d) instead."
        ),
        "followups": [
            {
                "q": "Why is a hash map O(1) on average but O(n) in the worst case?",
                "a": "Average assumes hashes spread keys evenly. If every key lands in one bucket - a bad hash, adversarial input, or many equal hashes - lookup scans a list of n entries. Open addressing also degrades as the load factor approaches 1. Python randomises string hashing partly to make adversarial collisions harder.",
            },
            {
                "q": "Why must keys be immutable?",
                "a": "The bucket is chosen from the hash at insert time. If the key mutates, its hash changes but the entry stays in the old bucket, so a lookup with the same object starts elsewhere and misses. Immutability keeps hash and equality stable for the entry's lifetime.",
            },
            {
                "q": "dict vs set vs frozenset - when do you use each?",
                "a": "A set when you only need membership or dedupe; a dict when each key carries a value or a count; a frozenset when the set itself must be a key in another map. They share the same hash table underneath.",
            },
            {
                "q": "Python dicts preserve insertion order - does that mean they are sorted?",
                "a": "No. They iterate in the order keys were inserted (and update in place), not by value or key. If you need sorted output, call sorted() - O(n log n) - or use a sorted container.",
            },
            {
                "q": "How would you design a rate limiter keyed by user?",
                "a": "Keep a dict from user id to a bounded structure - a deque of recent timestamps or a token bucket - and drop expired entries on access. Sliding windows need timestamps, token buckets need two numbers and are cheaper. In production the dict is per-process, so either use a shared store like Redis or accept approximate limits per instance, and bound the dict so it cannot grow forever.",
            },
        ],
        "spoken_answer": (
            "A hash map stores key-value pairs in an array of buckets. The key is hashed to a bucket, "
            "collisions are chained or probed, and lookup compares candidate keys with equality. "
            "Average insert, lookup and delete are O(1); the worst case is O(n) when everything "
            "collides. The load factor drives resizing, which rehashes everything but is amortised "
            "O(1). Keys must be immutable because their hash must not change while stored. The price "
            "is memory and lost ordering - a Python dict keeps insertion order, not sorted order. The "
            "classic uses are two-sum with a complement map, frequency counters, dedupe with sets, "
            "and caches or rate limiters keyed by user."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py lists 'Hash maps keep sorted order' as a misconception for dsa-hash-maps. How would you demonstrate it is wrong?",
                "a": "Insert the keys 3, 1, 2 and print the dict: the order is 3, 1, 2 - insertion order, not sorted order. Only sorted(d) gives 1, 2, 3. See dsa-hash-maps.",
            },
            {
                "q": "The dsa-hash-maps Python implementation uses seen = {} mapping value to index in two_sum. Why a dict instead of a set?",
                "a": "The answer must return indices, so the map stores where each value was seen. A set would answer existence but not location. See dsa-hash-maps.",
            },
            {
                "q": "dsa-hash-maps's interview list asks 'Why can a hash map lookup degrade to O(n)?' - answer it from the mechanism.",
                "a": "All keys in one bucket turns lookup into a linear scan; that happens with a weak hash, adversarial keys or a load factor near 1. Resizing and a good hash keep the average O(1). See dsa-hash-maps.",
            },
            {
                "q": "dsa-hash-maps declares dsa-arrays as a prerequisite. Why?",
                "a": "The table is an array of buckets; the hash only chooses an index. Without O(1) array access there is no O(1) bucket lookup. See dsa-hash-maps.",
            },
            {
                "q": "The dsa-sliding-window Python implementation in dsa.py uses a dict called last instead of a set. Why does the window need the index?",
                "a": "On a repeated character it jumps the left edge to last[ch] + 1 in one step. A set knows the character is present but not where, so it could only shrink one element at a time. See dsa-sliding-window.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then move seen[value] = i above the complement check and "
            "explain the new output for two_sum([3, 3], 6)."
        ),
        "common_errors": [
            "Using a mutable object as a key",
            "Inserting before checking the complement",
            "Assuming a dict is sorted and skipping sorted()",
            "Letting a cache or counter dict grow without bound",
        ],
        "modifications": [
            "Replace the manual counter with collections.Counter and compare the output.",
            "Implement a small LRU cache with dict and move_to_end.",
            "Write a key class with a deliberately poor hash, measure the collisions and then fix it.",
        ],
        "challenge": (
            "Design a rate limiter keyed by user with a sliding window and bounded memory: "
            "explain expiry, eviction and what changes with several processes."
        ),
        "interview": [
            {"q": "Design a rate limiter keyed by user.", "company": "Accenture", "evidence": "COMMON PATTERN"},
            {"q": "Why can a hash map lookup degrade to O(n)?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why must dict keys be immutable?", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-two-pointers": {
        "depth": "full",
        "intro": (
            "In one sentence: two pointers replace a nested loop over pairs with one pass when a "
            "monotonic property proves that whole regions of pairs can be discarded. This lesson "
            "states the invariant, shows three variants, and demonstrates the counterexample when "
            "the input is not ordered."
        ),
        "what": (
            "Two indices traversing one sequence or two sequences, with a rule that decides which "
            "one moves. Opposite-direction pointers shrink a range; same-direction pointers partition "
            "or dedupe; fast/slow pointers detect cycles."
        ),
        "why": (
            "Brute force checks every pair: O(n^2). If moving one pointer can only improve or worsen "
            "the objective monotonically, every pair in the discarded row or column is provably "
            "useless. That proof is what turns O(n^2) into O(n) with O(1) extra space."
        ),
        "where": [
            "Pair sum on sorted data",
            "Removing duplicates or elements in place",
            "Merging sorted streams",
            "Palindrome checks",
            "Partitioning (Dutch national flag, quicksort)",
            "Container with most water",
        ],
        "how": [
            "State the invariant first: every discarded pair cannot be the answer.",
            "For sorted pair sum, start l = 0 and r = n - 1.",
            "If a[l] + a[r] is too small, every pair with this l is at most this sum - so l += 1.",
            "If it is too large, every pair with this r is at least this sum - so r -= 1.",
            "Stop when l >= r: the range is empty and no pair is left.",
            "Same-direction variant: a read pointer scans, a write pointer stores the kept elements.",
            "Merge variant: advance the pointer at the smaller head of the two lists.",
            "Each pointer moves at most n times, so the total is O(n) with O(1) extra space.",
        ],
        "tradeoffs": [
            "Requires structure - sorted input or a monotonic property - so it is not a general pair search.",
            "O(1) space vs a hash map's O(n), but sorting first costs O(n log n) if the input is unsorted.",
            "Sorting discards the original indices; keep pairs (value, index) if the answer needs positions.",
            "A wrong branch fails silently by returning None - correctness needs the invariant, not intuition.",
            "Fast/slow detects a cycle, but finding where it starts needs a second phase.",
            "For unsorted pair-sum a hash map is O(n) expected and preserves order - often the better first answer.",
        ],
        "architecture": [
            "input must be ordered (or have a monotonic property)",
            "l, r -> compare -> move exactly one pointer",
            "invariant: every discarded pair is provably not the answer",
            "termination: l >= r, pointers only move inward",
            "variants: opposite direction, same direction (read/write), fast/slow, merge",
        ],
        "worked_example": (
            "[1, 2, 4, 7, 11] with target 9. l = 0, r = 4: 12 is too big, so r moves - every pair "
            "with 11 is too big. 1 + 7 = 8 is too small, so l moves - every pair with 1 is too "
            "small. 2 + 7 = 9: found in 3 comparisons instead of 10 pairs. Now the counterexample: "
            "[7, 1, 11, 2, 4] with target 5 returns None even though 1 + 4 = 5. At the first step "
            "7 + 4 = 11 is too big and r moves, discarding pairs with 4 - including 1 + 4. The "
            "invariant assumed 7 was the smallest remaining value, which is false because the "
            "input is unsorted."
        ),
        "skeleton": """def pair_sum_sorted(a, target):
    l, r = 0, len(a) - 1
    while l < r:
        # TODO: compare and move exactly one pointer
        ...
    return None


def dedupe_sorted(a):
    # TODO: read/write pointers in place
    ...
""",
        "implementation": """def pair_sum_sorted(a, target):
    l, r = 0, len(a) - 1
    steps = 0
    while l < r:
        steps += 1
        total = a[l] + a[r]
        if total == target:
            return (a[l], a[r]), steps
        if total < target:
            l += 1      # every pair with this l is too small
        else:
            r -= 1      # every pair with this r is too big
    return None, steps


print("pair 9:", pair_sum_sorted([1, 2, 4, 7, 11], 9))
print("pair 20:", pair_sum_sorted([1, 2, 4, 7, 11], 20))
print("empty:", pair_sum_sorted([], 3))


def dedupe_sorted(a):
    write = 0
    for read, value in enumerate(a):
        if read == 0 or value != a[read - 1]:
            a[write] = value
            write += 1
    return a[:write]


print("dedupe:", dedupe_sorted([1, 1, 2, 2, 2, 5]))


def merge(a, b):
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return out + a[i:] + b[j:]


print("merge:", merge([1, 4, 7], [2, 3, 9]))

# the invariant needs sorted input
print("unsorted target 5:", pair_sum_sorted([7, 1, 11, 2, 4], 5)[0])""",
        "line_notes": [
            "steps counts comparisons, which shows the scan is linear rather than quadratic.",
            "total < target -> l += 1 is safe only because a[l] is the smallest remaining value.",
            "total > target -> r -= 1 is the mirror argument for the largest remaining value.",
            "while l < r, not <=, forbids pairing an element with itself.",
            "dedupe uses read/write pointers: write is the next free slot, read scans everything.",
            "The unsorted call prints None although 1 + 4 = 5 exists: the invariant was violated.",
        ],
        "expected_output": """pair 9: ((2, 7), 3)
pair 20: (None, 4)
empty: (None, 0)
dedupe: [1, 2, 5]
merge: [1, 2, 3, 4, 7, 9]
unsorted target 5: None""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A pair-sum function returns None for targets that clearly have an answer. First check "
            "the input is sorted - print a and compare with sorted(a). If it is sorted, print l, r "
            "and the sum each step and compare with a brute-force oracle over all pairs on small "
            "random arrays; the first disagreeing case shows whether the branch or the loop bound "
            "is wrong. The other classic is an infinite loop: a branch that moves neither pointer, "
            "or l <= r with l = r allowing self-pairing. For container-with-most-water, the rule is "
            "to move the shorter side, not the taller: the width can only shrink, and the height is "
            "capped by the shorter line, so moving the taller side can never improve the area."
        ),
        "followups": [
            {
                "q": "In container with most water, why is it safe to move the shorter side?",
                "a": "The area is min(height[l], height[r]) * (r - l). If height[l] is the shorter, then for this l any r' < r has no more width and height at most height[l], so no pair with this l can beat the current area. Moving l discards only pairs that cannot win. The same argument applies symmetrically.",
            },
            {
                "q": "When does two pointers fail where a hash map works?",
                "a": "When the input has no monotonic structure. Unsorted pair-sum: the sorted-pointer rule discards real answers, while a hash map of complements is O(n) expected and needs no sort. Two pointers is the O(1)-space answer when sorting is acceptable.",
            },
            {
                "q": "What is the difference between opposite-direction and same-direction pointers?",
                "a": "Opposite-direction pointers shrink an interval and are driven by a comparison at both ends - pair sum, palindrome, container. Same-direction pointers partition a sequence: read/write for dedupe or filtering, fast/slow for cycles or finding a middle. Both keep an invariant; the moves differ.",
            },
            {
                "q": "Why is sliding window a special case of two pointers?",
                "a": "It is a contiguous range [l, r) with maintained state, where r expands and l shrinks while a validity condition fails. The monotonicity argument is the same - discarded windows cannot become valid again - plus the requirement that the state updates cheaply.",
            },
            {
                "q": "How do you prove two pointers correct in an interview?",
                "a": "State the invariant: every pair outside the current [l, r] was discarded by a comparison that proved it cannot be the answer. Show each move preserves it, show termination when l >= r, and count moves: each pointer moves at most n times, so O(n). Correctness and complexity fall out of the same argument.",
            },
        ],
        "spoken_answer": (
            "Two pointers replaces a nested loop over pairs with a single pass when a monotonic "
            "property lets me discard options. On sorted input, if a[l] + a[r] is too small, every "
            "pair with that l is too small, so l moves; if it is too large, every pair with that r "
            "is too large, so r moves. The invariant is that no discarded pair can be the answer - "
            "that is what makes each move safe and the total O(n), since each pointer moves at most "
            "n times. The same idea appears in three shapes: opposite-direction pointers for pair "
            "sums and palindromes, same-direction read/write pointers for dedupe and partition, and "
            "fast/slow pointers for cycles. It needs structure: on unsorted input it silently "
            "returns the wrong answer, which is why the counterexample matters."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py's dsa-two-pointers Python implementation returns the values (a[l], a[r]) rather than the indices. When would you change that?",
                "a": "When the caller needs positions - for example to remove or mark the pair in the original array. Return indices and derive values; if you sorted first, keep (value, original_index) pairs so the indices stay honest. See dsa-two-pointers.",
            },
            {
                "q": "dsa-two-pointers lists 'Two pointers work on unsorted arrays for every problem' as a misconception. Give the minimal counterexample.",
                "a": "[7, 1, 11, 2, 4] with target 5: the first comparison discards the 4 and loses 1 + 4. Sorting first, or a hash map, finds it. See dsa-two-pointers.",
            },
            {
                "q": "dsa-sliding-window declares dsa-two-pointers as a prerequisite. What exactly is added on top?",
                "a": "State maintained incrementally across the window plus the expand/shrink rule. Two pointers gives the movement invariant; sliding window adds the data structure for the window contents. See dsa-sliding-window.",
            },
            {
                "q": "The dsa-two-pointers interview list asks 'Container with most water - why do two pointers work?' Answer it in two sentences.",
                "a": "Area is capped by the shorter line, so moving the taller side can only shrink width without raising the cap. Moving the shorter side discards only pairs that cannot beat the current area. See dsa-two-pointers.",
            },
            {
                "q": "dsa-two-pointers also lists 'Both pointers always move together' as a misconception. Why does that matter for the complexity?",
                "a": "Exactly one pointer moves per comparison, and each moves at most n times, so the total work is bounded by 2n. Moving both would be a different algorithm and could skip valid ranges. See dsa-two-pointers.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then sort the last input and re-run the target-5 search; "
            "explain why it now finds 1 + 4 and how many comparisons it took."
        ),
        "common_errors": [
            "Applying the pointers to unsorted input",
            "Moving both pointers on one comparison",
            "Using l <= r and pairing an element with itself",
            "A branch that moves neither pointer, causing an infinite loop",
        ],
        "modifications": [
            "Return indices instead of values and keep them correct after sorting with (value, index) pairs.",
            "Extend merge to k sorted lists with a heap.",
            "Implement the Dutch national flag partition with three pointers.",
        ],
        "challenge": (
            "Prove or disprove the container-with-most-water rule: moving the shorter side is "
            "optimal. State the invariant and the complexity."
        ),
        "interview": [
            {"q": "Container with most water - why do two pointers work?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Remove duplicates from a sorted array in place.", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "Two-sum on unsorted data: hash map or sort first?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-sliding-window": {
        "depth": "full",
        "intro": (
            "In one sentence: a sliding window is a contiguous range with incrementally maintained "
            "state that expands right and shrinks left, giving O(n) when validity is monotonic. This "
            "lesson shows the expand/shrink invariant, fixed and variable windows, and the bugs that "
            "make a window silently invalid."
        ),
        "what": (
            "A contiguous range [l, r) plus state - a sum, a frequency map, a deque - updated on add "
            "and remove, where neither edge ever moves backwards."
        ),
        "why": (
            "Checking every subarray is O(n^2). If validity is monotonic in window size, an invalid "
            "window cannot be fixed by growing it, so l can move forward permanently. Each element "
            "then enters and leaves once, which is the whole amortised argument."
        ),
        "where": [
            "Longest substring without repeats",
            "At most k distinct characters",
            "Minimum window substring",
            "Rate windows over logs",
            "Moving averages and maximum in a window",
            "Maximum sum of a fixed-size window",
        ],
        "how": [
            "Keep a window [l, r) with state that supports O(1) add and remove.",
            "For each r: add a[r] to the state.",
            "While the window is invalid: remove a[l] and l += 1.",
            "Record the answer only while the window is valid.",
            "Each index enters once and leaves once, so the nested while is O(n) in total.",
            "Validity must be monotonic: if invalid, growing cannot make it valid (true for counts and for non-negative sums).",
            "Fixed-size windows are simpler: add the right element, remove the left element, no while.",
            "Minimum-window problems invert it: expand until valid, then shrink while valid and record inside the shrink.",
        ],
        "tradeoffs": [
            "O(n) instead of O(n^2), but only when validity is monotonic and the state is cheap to remove.",
            "A Counter for distinct counts must delete zero entries, or a set cannot handle duplicates at all.",
            "Fixed windows are simpler and faster; variable windows need while, not if.",
            "With negative numbers, sum-based validity stops being monotonic - use prefix sums instead.",
            "Maximum windows (shrink while invalid) and minimum windows (shrink while valid) record at different points.",
            "State memory is O(k) for k distinct elements; a deque for the maximum is also O(k).",
        ],
        "architecture": [
            "window [l, r) -> add a[r] -> state",
            "while invalid -> remove a[l] -> l += 1",
            "record answer -> r += 1",
            "amortised: each index enters once, leaves once -> O(n)",
            "variants: fixed size, longest valid, shortest valid, max in window",
        ],
        "worked_example": (
            "s = 'abcabcbb' for the longest unique substring. r = 0, 1, 2 give 'a', 'ab', 'abc', "
            "length 3. At r = 3 the second 'a' repeats, so l jumps to 1 and the window becomes "
            "'bca' - still 3. It continues 'cab', 'abc', then 'cb' at the end; the best stays 3. "
            "For 'eceba' with k = 2 distinct: 'ece' is length 3; at 'b' there are three distinct "
            "characters, so l removes 'e' and 'c' until only 'eb' remains, then 'ba' - best 3. "
            "The fixed-window maximum sum of 3 over [2, 1, 5, 1, 3, 2] walks 8, 7, 9, 6: add the "
            "right element, subtract the left one, best 9."
        ),
        "skeleton": """from collections import Counter


def longest_unique(s):
    last = {}
    best = l = 0
    for r, ch in enumerate(s):
        # TODO: jump l past the previous occurrence if it is inside the window
        ...
    return best


def longest_at_most_k(s, k):
    counts = Counter()
    # TODO: expand, while len(counts) > k shrink and delete zero counts
    ...
""",
        "implementation": """from collections import Counter


def longest_unique(s):
    last = {}
    best = l = 0
    for r, ch in enumerate(s):
        if ch in last and last[ch] >= l:
            l = last[ch] + 1
        last[ch] = r
        best = max(best, r - l + 1)
    return best


print("abcabcbb ->", longest_unique("abcabcbb"))
print("bbbbb ->", longest_unique("bbbbb"))
print("empty ->", longest_unique(""))


def longest_at_most_k(s, k):
    counts = Counter()
    best = l = 0
    for r, ch in enumerate(s):
        counts[ch] += 1
        while len(counts) > k:
            left = s[l]
            counts[left] -= 1
            if counts[left] == 0:
                del counts[left]
            l += 1
        best = max(best, r - l + 1)
    return best


print("eceba, k=2 ->", longest_at_most_k("eceba", 2))
print("aa, k=1 ->", longest_at_most_k("aa", 1))


def max_fixed_sum(a, k):
    window = sum(a[:k])
    best = window
    for r in range(k, len(a)):
        window += a[r] - a[r - k]
        best = max(best, window)
    return best


print("max sum of 3 ->", max_fixed_sum([2, 1, 5, 1, 3, 2], 3))""",
        "line_notes": [
            "The last[ch] >= l guard matters: a repeat before l is outside the window and must not move l backwards.",
            "l = last[ch] + 1 jumps past the previous occurrence instead of shrinking one by one.",
            "counts[left] == 0 -> del keeps len(counts) equal to the number of distinct characters actually in the window.",
            "while, not if: one addition can require several removals.",
            "window += a[r] - a[r - k] is the fixed-window update - add one element, remove one.",
            "sum(a[:k]) on a shorter list silently gives a smaller window, so guard len(a) >= k in real code.",
        ],
        "expected_output": """abcabcbb -> 3
bbbbb -> 1
empty -> 0
eceba, k=2 -> 3
aa, k=1 -> 2
max sum of 3 -> 9""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A 'longest substring with at most k distinct' window grew without bound. Two bugs "
            "together: the shrink used if instead of while, and zero-count keys were never deleted, "
            "so len(counts) kept counting characters that had already left. Diagnose by printing "
            "(l, r, dict(counts), len(counts)) each step and asserting "
            "len(counts) == len(set(s[l:r + 1])). Fix the shrink loop, delete zero entries (or track "
            "distinct separately), and record the best only after the window is valid. Then pin the "
            "edges with k = 1 on 'aa' and 'ab'. A separate family of bugs appears with negative "
            "numbers: removing an element can increase a sum, so monotonicity fails - use prefix "
            "sums for those problems."
        ),
        "followups": [
            {
                "q": "Why is the nested while still O(n)?",
                "a": "l only ever increases, so across the whole run it performs at most n removals - each element is removed once. The outer loop runs n times. Total O(n), even though a single r can trigger many removals.",
            },
            {
                "q": "When does a sliding window not work?",
                "a": "When validity is not monotonic (sums with negative numbers), when the state cannot be updated on removal (the maximum needs a monotonic deque), or when the answer is a subsequence rather than a contiguous subarray. Then use prefix sums, a different structure, or DP.",
            },
            {
                "q": "How do you find the minimum window instead of the maximum?",
                "a": "Expand until the window is valid, then shrink while it stays valid, recording the length inside the shrink loop - before each removal. The maximum version shrinks while invalid and records after. Same pointers, different record point.",
            },
            {
                "q": "How do you maintain the maximum inside a window?",
                "a": "A monotonic deque: push the new index, pop the back while its value is smaller, pop the front when it falls out of the window. The front is always the maximum - O(1) amortised per step. It is the monotonic stack of dsa-stack with a second removal point.",
            },
            {
                "q": "Fixed vs variable window - what changes in the code?",
                "a": "A fixed window adds one element and removes one per step - no while, constant length. A variable window expands while valid or shrinks while invalid, with the answer recorded at the matching moment. Fixed is a special case with the shrink condition r - l >= k.",
            },
        ],
        "spoken_answer": (
            "A sliding window is two pointers over a contiguous range with state maintained "
            "incrementally. I expand the right edge, update the state, and while the window is "
            "invalid I remove from the left and shrink. The key is monotonicity: if a window is "
            "invalid, growing it cannot make it valid, so the left edge never moves back. Each "
            "element enters and leaves once, so even with the inner while the cost is O(n). The "
            "state must support O(1) add and remove - a sum, a Counter of frequencies, a deque for "
            "the maximum. Fixed-size windows are the special case of add one and remove one. I use "
            "it for longest-substring problems, minimum window substring - where I shrink while "
            "valid and record inside the shrink - moving averages and rate windows."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py's dsa-sliding-window implementation uses last = {} instead of a set. Why?",
                "a": "On a repeat it needs the previous index to jump l in one step; a set could only shrink element by element. The dict is the window's index memory. See dsa-sliding-window.",
            },
            {
                "q": "The dsa-sliding-window trace shows r = 3 ('a') shrinking 'abc' to 'bca' with l = 1. Walk through why l becomes 1 and not 0.",
                "a": "last['a'] is 0 and 0 >= l = 0, so l = last['a'] + 1 = 1. The new window starts after the old 'a', keeping the longest suffix without repeats. See dsa-sliding-window.",
            },
            {
                "q": "dsa-sliding-window lists 'It works for any predicate' as a misconception. Give a predicate where it fails.",
                "a": "Longest subarray with sum <= 3 on [1, -1, 5]: removing the negative increases the sum, so shrinking can make an invalid window worse. Monotonicity is what breaks. See dsa-sliding-window.",
            },
            {
                "q": "dsa-sliding-window's interview list asks 'Minimum window substring - why is the shrink condition different?' Answer it.",
                "a": "You shrink while the window is valid to find the smallest valid window, recording inside the shrink, instead of shrinking while invalid to find the largest. The pointers are the same; the record point and the condition invert. See dsa-sliding-window.",
            },
            {
                "q": "dsa-sliding-window declares dsa-two-pointers as a prerequisite but not dsa-hash-maps, yet the distinct-count version uses a Counter. How do you explain that?",
                "a": "The pattern is two pointers plus window state; the Counter is an implementation detail of the state. A deque or a sum would serve other windows without any hashing. See dsa-sliding-window.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the while in longest_at_most_k to if and find an "
            "input where the answer becomes wrong - for example a window that needs two removals "
            "after one addition."
        ),
        "common_errors": [
            "Using if instead of while to shrink",
            "Forgetting to delete zero-count keys from the Counter",
            "Recording the answer before the window is valid",
            "Assuming monotonicity when negative numbers are present",
        ],
        "modifications": [
            "Use a deque to maintain the maximum in a window.",
            "Implement minimum window substring and record inside the shrink.",
            "Break the sum version deliberately with negatives and show that prefix sums fix it.",
        ],
        "challenge": (
            "Implement longest subarray with sum <= k for non-negative numbers, then explain "
            "exactly how negatives break it and what you would use instead."
        ),
        "interview": [
            {"q": "Longest substring with at most k distinct characters.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Minimum window substring - why is the shrink condition different?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a sliding window O(n) with an inner loop?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-binary-search": {
        "depth": "full",
        "intro": (
            "In one sentence: binary search halves a range that is guaranteed to contain the answer, "
            "using a monotonic predicate - on an array or on the answer itself. This lesson fixes one "
            "convention, derives lower_bound and upper_bound, and searches the answer space of a real "
            "packing problem."
        ),
        "what": (
            "Repeatedly halving a range [lo, hi) where the predicate is monotone: false before some "
            "point and true from it onward. The result is the first true position."
        ),
        "why": (
            "A linear scan is O(n). With a monotone predicate each comparison discards half the "
            "candidates, giving O(log n). The same argument applies when the candidates are not array "
            "indices but possible answers - capacity, speed, version - as long as feasibility is "
            "monotone in the candidate."
        ),
        "where": [
            "Finding the first failing build",
            "Capacity planning with a monotonic check",
            "Insertion position in sorted data",
            "Counting occurrences with lower and upper bound",
            "git bisect over commits",
            "Searching rotated sorted arrays",
        ],
        "how": [
            "Choose a half-open range [lo, hi): hi is one past the last candidate, so the answer can be n.",
            "State the invariant: everything before lo is false, everything from hi onward is true.",
            "mid = lo + (hi - lo) // 2 - the overflow-safe midpoint.",
            "If predicate(mid) is true, mid may be the answer: hi = mid.",
            "Otherwise mid cannot be the answer: lo = mid + 1.",
            "Loop while lo < hi; when they meet, lo is the first true position.",
            "lower_bound uses predicate a[mid] >= target; upper_bound uses a[mid] > target.",
            "Answer-space search uses the same loop with a greedy feasibility check, which must be O(n) or better.",
            "Test with duplicates, an empty array, a target below all values and one above all values.",
        ],
        "tradeoffs": [
            "O(log n) needs monotonicity; a wrong predicate returns a wrong answer with full confidence.",
            "Half-open has one exit condition and fewer branches, but needs hi = n as a sentinel.",
            "Sorting first is O(n log n) - only worth it when there are many queries.",
            "Answer-space search is O(n log range): each check is a greedy O(n) pass.",
            "mid = lo + (hi - lo) // 2 only matters for fixed-width integers; in Python it is portability, not necessity.",
            "Binary search jumps around memory; for tiny arrays a linear scan is often faster in practice.",
        ],
        "architecture": [
            "search space [lo, hi) -> invariant -> mid -> discard one half",
            "predicate: false ... false, true ... true",
            "lower_bound: first index with a[i] >= target",
            "upper_bound: first index with a[i] > target, count = upper - lower",
            "answer space: lo = minimum feasible, hi = maximum possible; check(mid) monotone",
        ],
        "worked_example": (
            "a = [1, 3, 5, 7, 9], target 7. lo = 0, hi = 5, mid = 2: 5 < 7, so lo = 3. mid = 4: "
            "9 >= 7, so hi = 4. mid = 3: 7 >= 7, so hi = 3. lo == hi == 3 - the first index whose "
            "value is at least 7. With duplicates [1, 3, 3, 3, 9]: lower_bound(3) = 1 and "
            "upper_bound(3) = 4, so the count is 3 - the reason both variants exist. The answer-space "
            "example: days_needed(15) = 5 for weights 1..10, and min_capacity(5) = 15 - the smallest "
            "capacity that still ships in 5 days, found by the same loop over [10, 55]."
        ),
        "skeleton": """def lower_bound(a, target):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        # TODO: if a[mid] < target: lo = mid + 1 else hi = mid
        ...
    return lo


def min_capacity(days):
    # TODO: lo = max(weights), hi = sum(weights); binary search a monotone check
    ...
""",
        "implementation": """def lower_bound(a, target):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def upper_bound(a, target):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return lo


a = [1, 3, 3, 5, 9]
print("a =", a)
print("lower_bound 3:", lower_bound(a, 3))
print("upper_bound 3:", upper_bound(a, 3))
print("count of 3:", upper_bound(a, 3) - lower_bound(a, 3))
print("lower_bound 4:", lower_bound(a, 4))
print("lower_bound 10:", lower_bound(a, 10))

WEIGHTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]


def days_needed(capacity):
    days, load = 1, 0
    for weight in WEIGHTS:
        if load + weight > capacity:
            days += 1
            load = 0
        load += weight
    return days


def min_capacity(days):
    lo, hi = max(WEIGHTS), sum(WEIGHTS)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if days_needed(mid) <= days:
            hi = mid
        else:
            lo = mid + 1
    return lo


print("days at 15:", days_needed(15))
print("min capacity for 5 days:", min_capacity(5))""",
        "line_notes": [
            "hi = len(a), not len(a) - 1: the answer may be n, meaning insert at the end.",
            "a[mid] < target -> lo = mid + 1 excludes mid, which is known to be too small.",
            "else hi = mid keeps mid as a candidate - it may be the first valid index.",
            "lo < hi terminates because every branch strictly shrinks the range.",
            "upper_bound flips < to <=; nothing else changes.",
            "days_needed is greedy and monotone: more capacity never needs more days.",
        ],
        "expected_output": """a = [1, 3, 3, 5, 9]
lower_bound 3: 1
upper_bound 3: 3
count of 3: 2
lower_bound 4: 3
lower_bound 10: 5
days at 15: 5
min capacity for 5 days: 15""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An endpoint hung: while lo <= hi with lo = mid when a[mid] < target. When hi == lo + 1, "
            "mid == lo and the range never shrinks. Diagnose by printing (lo, hi, mid) per iteration "
            "or asserting hi - lo decreases every loop. Fix by picking one convention - half-open "
            "[lo, hi), while lo < hi, hi = mid or lo = mid + 1 - and never mixing it with hi = mid - 1. "
            "Then property-test against a linear scan for every target on arrays with duplicates, an "
            "empty array and all-equal values. A second bug: returning mid on the first match when "
            "the caller needs the first occurrence - lower_bound is the correct primitive there."
        ),
        "followups": [
            {
                "q": "Why prefer a half-open range over an inclusive one?",
                "a": "One exit condition, no asymmetric mid - 1 / mid + 1 branches, and the answer can be n (insert at the end) without a special case. Inclusive ranges are correct too, but mixing the two conventions is the most common binary-search bug.",
            },
            {
                "q": "lower_bound vs upper_bound - when do you need each?",
                "a": "lower_bound is the first a[i] >= target: the insert position that keeps order, and the left edge of a run of duplicates. upper_bound is the first a[i] > target: the right edge. Their difference is the count of target, and upper_bound alone answers strictly greater.",
            },
            {
                "q": "Why does mid = lo + (hi - lo) // 2 matter?",
                "a": "In Java or C++, (lo + hi) can overflow a 32-bit int when both are large indices, producing a negative mid. In Python integers are arbitrary precision so it cannot overflow, but the habit ports to every language and costs nothing.",
            },
            {
                "q": "How do you binary search on the answer?",
                "a": "Define check(x): can we achieve the goal with capacity x? Prove it is monotone - if x works, every larger x works - and prove the bounds: lo = a known feasible minimum, hi = a known feasible maximum. Then run the same first-true loop. The check is usually greedy O(n), so total O(n log range).",
            },
            {
                "q": "How do you search in a rotated sorted array?",
                "a": "At each step one half is sorted: check a[lo] <= a[mid]. If the target lies in the sorted half's range, recurse there; otherwise search the other half. Duplicates can make both halves look equal, which degrades to O(n) unless you handle them explicitly.",
            },
        ],
        "spoken_answer": (
            "Binary search maintains a range guaranteed to contain the answer and halves it every "
            "step using a monotonic predicate. I use half-open [lo, hi): hi is one past the last "
            "candidate and the loop ends when lo == hi. The invariant is that everything before lo "
            "is false and everything from hi on is true. For lower_bound the predicate is "
            "a[mid] >= target; for upper_bound it is a[mid] > target; for answer-space search it is "
            "a feasibility check monotone in the candidate - capacity that ships everything in D "
            "days. The two classic bugs are mixing inclusive and half-open conventions and writing "
            "lo = mid in a way that never shrinks the range. mid = lo + (hi - lo) // 2 avoids "
            "overflow in fixed-width languages. Each step is O(1) or a greedy O(n) check, giving "
            "O(log n) or O(n log range)."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py's dsa-binary-search implementation uses hi = mid in the else branch. What would break with hi = mid - 1?",
                "a": "It would discard the first index that satisfies the predicate when mid is the answer, so lower_bound could return a later position. hi = mid keeps mid as a candidate. See dsa-binary-search.",
            },
            {
                "q": "The dsa-binary-search trace searches 7 in [1, 3, 5, 7, 9]. Walk the final three steps.",
                "a": "lo = 0, hi = 5, mid = 2 (5 < 7) -> lo = 3; mid = 4 (9 >= 7) -> hi = 4; mid = 3 (7 >= 7) -> hi = 3; lo == hi == 3. Every step moved one bound to mid or past it. See dsa-binary-search.",
            },
            {
                "q": "dsa-binary-search lists 'The array must always be sorted for any binary search' as a misconception. What is the accurate statement?",
                "a": "Binary search needs a monotone predicate over the search space. For a sorted array that predicate is on values; for answer-space search it is a feasibility check over candidate answers. The array is one instance, not the requirement. See dsa-binary-search.",
            },
            {
                "q": "dsa-binary-search declares dsa-arrays as a prerequisite. Why?",
                "a": "The loop indexes mid in O(1). On a linked list each mid is a traversal, so the O(log n) argument collapses. See dsa-binary-search.",
            },
            {
                "q": "The dsa-binary-search interview list includes 'Find the minimum capacity that ships all packages in D days.' How does your implementation answer it?",
                "a": "min_capacity binary-searches over [max(weight), sum(weights)] with the greedy days_needed check, which is monotone in capacity. It returns the first capacity that ships in at most the given days. See dsa-binary-search.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then set days to 6 and predict min_capacity before running - "
            "does the answer move down, and why?"
        ),
        "common_errors": [
            "Mixing inclusive and half-open range conventions",
            "Writing lo = mid in a branch that can leave the range unchanged",
            "Flipping the predicate and returning the last false instead of the first true",
            "Testing only a target that exists - missing duplicates, empty and out-of-range cases",
        ],
        "modifications": [
            "Compare your lower_bound with bisect_left and upper_bound with bisect_right from the standard library.",
            "Search a rotated sorted array.",
            "Find a peak element in a bitonic array.",
        ],
        "challenge": (
            "Write one binary-search template that expresses lower_bound, upper_bound and first-true "
            "predicate search, and test all three against linear oracles."
        ),
        "interview": [
            {"q": "Find the minimum capacity that ships all packages in D days.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does mid = lo + (hi - lo) / 2 matter in Java/C++?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "lower_bound vs upper_bound - when do you use each?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-stack": {
        "depth": "full",
        "intro": (
            "In one sentence: a stack is LIFO - the last thing pushed is the first popped - and a "
            "monotonic stack keeps unresolved candidates ordered so next-greater style answers cost "
            "O(n) amortised. This lesson covers the mechanism, bracket validation, the histogram and "
            "the pop-condition bugs."
        ),
        "what": (
            "A last-in-first-out collection with O(1) push and pop. A monotonic stack adds an "
            "invariant: values from bottom to top are strictly increasing or decreasing."
        ),
        "why": (
            "Nested structure - brackets, call frames, undo history - needs the most recent item "
            "first. Next-greater problems compare each element with earlier unresolved ones, and the "
            "monotonic stack holds exactly those. Each element is pushed once and popped once, so the "
            "whole scan is O(n) instead of O(n^2)."
        ),
        "where": [
            "Balanced brackets and expression parsing",
            "Undo history and the call stack",
            "Iterative DFS",
            "Next greater element and stock span",
            "Largest rectangle in a histogram",
            "Evaluating reverse Polish notation",
        ],
        "how": [
            "LIFO: push and pop at the same end, both O(1).",
            "Monotonic invariant: keep values increasing (or decreasing) from bottom to top.",
            "For next greater: iterate left to right; while the stack is non-empty and a[top] < a[i], pop and record a[i] as the answer.",
            "Push the current index after the pops.",
            "Each index is pushed once and popped at most once - the amortised O(n) argument.",
            "Leftovers in the stack have no greater element to the right: they keep the -1 default.",
            "Balanced brackets: push openers; on a closer pop and compare; the string is valid only if nothing mismatched and the stack ends empty.",
            "Histogram: keep increasing heights with indices; when a lower height arrives, pop and compute width to the previous smaller index; a sentinel 0 drains the stack at the end.",
        ],
        "tradeoffs": [
            "O(n) amortised vs O(n^2) brute force, at O(n) worst-case memory - a strictly decreasing array keeps everything on the stack.",
            "Increasing stack gives next smaller; decreasing gives next greater - easy to flip by mistake.",
            "Using <= merges equal elements (fewer pops, wider rectangles) while < keeps every index - be consistent with the width formula.",
            "Stack vs deque: LIFO for nesting, deque when you need both ends (sliding maximum).",
            "Recursion expresses the stack naturally but hits the recursion limit; an explicit stack is safe and debuggable.",
            "Bracket validation must check emptiness at the end - a mismatched check alone accepts '(('.",
        ],
        "architecture": [
            "LIFO: push/pop at one end -> O(1)",
            "monotonic stack: ordered bottom to top -> pop while the order is violated",
            "each index pushed once, popped once -> amortised O(n)",
            "next greater: answer written at pop time, -1 for leftovers",
            "histogram: indices + sentinel -> width = i - previous_index - 1",
        ],
        "worked_example": (
            "[2, 1, 2, 4, 3] for next greater. i = 0 pushes 0. i = 1: 1 < 2, push 1. i = 2: value 2 "
            "pops index 1 (answer 2); the top value 2 is not less than 2, so it stops and pushes 2. "
            "i = 3: value 4 pops 2 (answer 4) and pops 0 (answer 4), then pushes 3. i = 4: 3 < 4, "
            "push 4. Leftovers 3 and 4 have no greater element, so the result is [4, 2, 4, -1, -1]. "
            "Each index was pushed once and popped once - five pushes, four pops. For the histogram "
            "[2, 1, 5, 6, 2, 3], the sentinel 0 at the end drains everything and the best area is "
            "5 * 2 = 10."
        ),
        "skeleton": """def next_greater(a):
    out = [-1] * len(a)
    stack = []
    for i, value in enumerate(a):
        # TODO: pop while the top is beaten, record the answer, then push i
        ...
    return out


def balanced(s):
    # TODO: push openers, pop and compare closers, return stack emptiness
    ...
""",
        "implementation": """def next_greater(a):
    out = [-1] * len(a)
    stack = []
    for i, value in enumerate(a):
        while stack and a[stack[-1]] < value:
            out[stack.pop()] = value
        stack.append(i)
    return out


print("next greater:", next_greater([2, 1, 2, 4, 3]))
print("decreasing:", next_greater([5, 4, 3]))

PAIRS = {")": "(", "]": "[", "}": "{"}


def balanced(s):
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in PAIRS:
            if not stack or stack.pop() != PAIRS[ch]:
                return False
    return not stack


print("{[()]} ->", balanced("{[()]}"))
print("([)] ->", balanced("([)]"))
print("(( ->", balanced("(("))
print("a(b)c ->", balanced("a(b)c"))


def largest_rectangle(heights):
    stack = []
    best = 0
    for i, h in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            width = i if not stack else i - stack[-1] - 1
            best = max(best, height * width)
        stack.append(i)
    return best


print("largest rectangle:", largest_rectangle([2, 1, 5, 6, 2, 3]))""",
        "line_notes": [
            "The stack stores indices, not values: an index gives both a[i] and out[i].",
            "out = [-1] * len(a) encodes 'no greater element to the right'.",
            "The pop condition < means strictly greater; <= would also pop equal values.",
            "Each pop writes the answer exactly once - that is the amortised accounting.",
            "balanced returns not stack: an unclosed opener is a failure even if no closer mismatched.",
            "heights + [0] is a sentinel - zero height pops every leftover rectangle.",
            "width = i - stack[-1] - 1 because stack[-1] is the nearest smaller index on the left.",
        ],
        "expected_output": """next greater: [4, 2, 4, -1, -1]
decreasing: [-1, -1, -1]
{[()]} -> True
([)] -> False
(( -> False
a(b)c -> True
largest rectangle: 10""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A bracket validator accepted '((' because it only returned False on a mismatched closer "
            "and never checked that the stack was empty at the end. Diagnose with the smallest failing "
            "input, then assert stack == [] in the return. In the histogram, a version without a "
            "sentinel misses the rectangle of the final increasing run - drain the stack after the "
            "loop or append a 0. For monotonic-stack bugs, run a brute-force O(n^2) oracle on random "
            "small arrays and print the stack at every step; the first mismatch shows whether the "
            "bug is the pop condition, the width formula, or a forgotten drain. Duplicates are the "
            "usual culprit: switching < to <= changes which index owns a tied height."
        ),
        "followups": [
            {
                "q": "Why is the monotonic stack O(n) despite the while loop?",
                "a": "Each index is pushed exactly once and popped at most once, so across the entire run there are at most n pops. The inner while is bounded by that total, not by n per iteration - the standard amortised argument.",
            },
            {
                "q": "When do you use < vs <= in the pop condition?",
                "a": "It decides strictness. With <, equal values stay on the stack, so you get the next strictly greater element. With <=, equals are popped too, which yields next greater-or-equal and merges tied indices. For the histogram either can be correct if the width formula is consistent, but switching one without the other breaks the area.",
            },
            {
                "q": "How do you get the previous smaller element?",
                "a": "Scan left to right with an increasing stack: after popping everything >= a[i], the top is the nearest smaller element on the left; then push i. Scanning right to left gives next smaller. Two passes give both neighbours, which is exactly what the histogram needs.",
            },
            {
                "q": "How does the call stack relate to this data structure?",
                "a": "Each function call pushes a frame and returning pops it - LIFO - which is why recursion depth is limited and why an iterative rewrite needs an explicit stack. Backtracking adds undo: restore state when popping.",
            },
            {
                "q": "Stack vs queue vs deque - when do you use each?",
                "a": "Stack for nesting, undo, DFS and monotonic scans; queue for FIFO ordering and BFS; deque when both ends matter, such as the sliding-window maximum. All three are O(1) at the ends; the choice is which end the algorithm removes from.",
            },
        ],
        "spoken_answer": (
            "A stack is LIFO - push and pop at the same end - which is exactly what nested structure "
            "needs: brackets, call frames, undo, DFS. A monotonic stack adds an invariant: values "
            "from bottom to top stay increasing or decreasing. For next greater element I scan left "
            "to right, and while the current value beats the top I pop it and record the answer, then "
            "push the current index. Each index is pushed once and popped at most once, so the total "
            "is O(n) despite the inner while - amortised analysis. The same pattern gives previous "
            "smaller, stock span and the largest rectangle in a histogram, where an increasing stack "
            "plus a sentinel 0 drains at the end. The two things to get right are storing indices "
            "rather than values, and being consistent about < versus <= when duplicates matter."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py's dsa-stack implementation of next_greater stores indices in the stack. Why not values?",
                "a": "A popped index is where the answer must be written: out[stack.pop()] = value. With values you would have to search for the position, turning O(n) into O(n^2). See dsa-stack.",
            },
            {
                "q": "In the dsa-stack trace, i = 2 with value 2 pops index 1 but stops at index 0 whose value is also 2. What would <= change?",
                "a": "It would pop index 0 as well and set out[0] = 2: next greater-or-equal instead of strictly greater. The stack would keep only the newest equal index. See dsa-stack.",
            },
            {
                "q": "dsa-stack lists 'A monotonic stack sorts the array' as a misconception. Why is it wrong?",
                "a": "The stack keeps only unresolved candidates in order; the output is written at pop time in input order. It can answer next-greater without ever producing a sorted array. See dsa-stack.",
            },
            {
                "q": "dsa-stack's interview list asks you to 'Validate balanced parentheses with multiple bracket types'. How does balanced() handle that?",
                "a": "It pushes every opener, and on a closer it pops and compares against the matching opener from the PAIRS map - so '([)]' fails on the pop. It also requires the stack to be empty at the end, so '((' fails. See dsa-stack.",
            },
            {
                "q": "dsa.py declares dsa-stack as a prerequisite for dsa-recursion-backtracking. Why does backtracking need it?",
                "a": "Recursion is a stack: each call stores the current choice, and backtracking restores state on return. Understanding push/pop makes the choose-explore-unchoose cycle and the recursion limit explicit. See dsa-recursion-backtracking.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change < to <= in next_greater and explain the new "
            "output for [2, 1, 2, 4, 3] - which index gains an answer it should not have?"
        ),
        "common_errors": [
            "Forgetting the final emptiness check in bracket validation",
            "Not draining the stack at the end of the histogram",
            "Mixing < and <= with a width formula that assumes the other",
            "Storing values instead of indices when the answer needs positions",
        ],
        "modifications": [
            "Compute previous smaller and next smaller as well and print all four arrays.",
            "Implement a min-stack with O(1) minimum.",
            "Evaluate reverse Polish notation with a stack.",
        ],
        "challenge": (
            "Compute the largest rectangle in a histogram and the sum of subarray minimums with "
            "monotonic stacks, and explain the width formula in both."
        ),
        "interview": [
            {"q": "Largest rectangle in a histogram.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Validate balanced parentheses with multiple bracket types.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Next greater element in O(n).", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
}
