"""Deep-topic blueprints, batch L: DSA, advanced DSA and CS fundamentals.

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
    "dsa-linked-list": {
        "depth": "full",
        "intro": (
            "In one sentence: a linked list trades random access for cheap rewiring - "
            "reaching index i costs O(n), but once you hold a node, inserting or deleting "
            "it costs O(1). This lesson covers the pointer mechanics, the dummy-head trick, "
            "cycle detection, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "A linked list is a chain of nodes, each holding a value and a reference to the "
            "next node (and optionally a previous one). The list is identified by its head "
            "pointer; the last node points to None. A doubly linked list adds a prev pointer "
            "so a node can be unlinked in O(1) without scanning for its predecessor."
        ),
        "why": (
            "Arrays shift O(n) elements on a middle insert or delete. When you already hold "
            "the node and the order is maintained by links, rewiring is O(1). That property "
            "is exactly what an LRU cache needs: a hash map finds the node, and the list "
            "moves it to the front or evicts the tail without touching the other entries."
        ),
        "where": [
            "LRU cache internals: a hash map plus a doubly linked list",
            "Merge k sorted lists and merge two sorted lists",
            "Hash table buckets with chaining",
            "Undo stacks, adjacency lists and free-list allocators",
        ],
        "how": [
            "A node stores a value and a next reference; the list is just the head pointer.",
            "Traversal follows next until None - O(n), with no index arithmetic.",
            "Reversal keeps three pointers: save next, flip curr to point at prev, then advance prev and curr.",
            "The order matters: save next before overwriting it, or the rest of the list is lost.",
            "A dummy head node removes the special case of deleting or inserting at the head.",
            "Fast/slow pointers: slow moves one node, fast moves two; if they meet there is a cycle.",
            "For a doubly linked list, unlink with node.prev.next = node.next and node.next.prev = node.prev.",
        ],
        "tradeoffs": [
            "Access: O(n) to reach index i, versus O(1) for an array - the list cannot do binary search.",
            "Insert/delete: O(1) with a node reference, versus O(n) shifting in an array.",
            "Memory: every node pays for one or two pointers plus allocator overhead.",
            "Cache locality: nodes are scattered in memory, so traversal is much slower in practice than an array scan.",
            "Dummy heads and sentinels cost one node but remove many edge cases.",
            "A doubly linked list doubles pointer memory but makes deletion O(1) without a predecessor scan.",
        ],
        "architecture": [
            "node: value + next (+ prev) -> head pointer -> None terminates the chain",
            "singly linked: forward traversal only; doubly linked: unlink in O(1) from the node itself",
            "fast/slow pointers: two walkers over the same chain, one at double speed",
        ],
        "worked_example": (
            "Reversing 1 -> 2 -> 3: start prev=None, curr=1. Save next=2, set 1.next=None, "
            "then prev=1, curr=2. Save next=3, set 2.next=1, then prev=2, curr=3. Save next=None, "
            "set 3.next=2, then prev=3, curr=None. The loop ends and prev=3 is the new head: "
            "3 -> 2 -> 1. At every step the list behind prev is already reversed and the list "
            "from curr onward is untouched."
        ),
        "skeleton": """class Node:
    def __init__(self, value, nxt=None):
        self.value = value
        self.next = nxt

def from_list(values):
    # TODO: build the chain back to front
    ...

def to_list(head):
    # TODO: follow next and collect values
    ...

def reverse(head):
    # TODO: prev / curr / next
    ...

def remove(head, target):
    # TODO: try it with and without a dummy head
    ...

def has_cycle(head):
    # TODO: slow and fast pointers
    ...
""",
        "implementation": """class Node:
    def __init__(self, value, nxt=None):
        self.value = value
        self.next = nxt


def from_list(values):
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head


def to_list(head):
    out = []
    while head:
        out.append(head.value)
        head = head.next
    return out


def reverse(head):
    prev = None
    while head:
        nxt = head.next      # save before overwriting
        head.next = prev     # flip the pointer
        prev = head          # advance prev
        head = nxt           # advance head
    return prev


def remove(head, target):
    dummy = Node(0, head)     # dummy removes the delete-the-head edge case
    prev = dummy
    while prev.next:
        if prev.next.value == target:
            prev.next = prev.next.next
        else:
            prev = prev.next
    return dummy.next


def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


print("built:", to_list(from_list([1, 2, 3, 4])))
print("reversed:", to_list(reverse(from_list([1, 2, 3, 4]))))
print("remove 2:", to_list(remove(from_list([1, 2, 3, 2, 4]), 2)))

head = from_list([1, 2, 3])
print("cycle before:", has_cycle(head))
head.next.next.next = head.next      # node 3 points back to node 2
print("cycle after:", has_cycle(head))""",
        "line_notes": [
            "from_list walks the values in reverse so each new node becomes the new head - O(n) with no tail pointer.",
            "reverse saves head.next first: overwrite it too early and the rest of the list is unreachable.",
            "The three assignments are a rotation: save, flip, advance. Tuple assignment does the same because the right side is evaluated first.",
            "remove uses a dummy node so deleting the first element is the same code as deleting a middle one.",
            "has_cycle checks fast and fast.next before dereferencing: a one-node list must not crash.",
            "The identity check `slow is fast` is correct because there is one node object per position, not one per value.",
        ],
        "expected_output": """built: [1, 2, 3, 4]
reversed: [4, 3, 2, 1]
remove 2: [1, 3, 4]
cycle before: False
cycle after: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A reversal returns a one-element list. The buggy loop set `head.next = prev` before "
            "saving `nxt = head.next`, so after the first iteration the rest of the chain was "
            "unreachable - no exception, just silently lost nodes. Diagnose it by printing the list "
            "from the new head after each iteration: it should grow by one node each time, and a "
            "stuck list of length one proves the link was overwritten. Fix the order: save next, "
            "flip, advance. A second classic symptom is an infinite loop in cycle detection when "
            "the loop tests `fast.next` after `fast` is already None - check the guard order. "
            "After the fix, re-run the original list and the one-node list; the one-node case is "
            "where the guard bug shows."
        ),
        "followups": [
            {
                "q": "How do you find the start of a cycle, not just detect it?",
                "a": "After slow and fast meet, reset one pointer to the head and move both one step at a time; they meet at the cycle entry. The argument: if the tail length is L and the cycle length is C, the meeting point is L steps into the cycle, so the distance from the meeting point to the entry is C - L, which equals the distance from the head to the entry.",
            },
            {
                "q": "Why is a dummy head worth the extra node?",
                "a": "It makes the head a normal node with a predecessor, so insert-at-head and delete-at-head are the same code as anywhere else. Without it every operation needs an `if prev is None` branch, and those branches are where off-by-one bugs live.",
            },
            {
                "q": "How would you merge k sorted lists?",
                "a": "Put the k heads in a min-heap and repeatedly pop the smallest, append it, and push its successor. That is O(N log k) for N total nodes. Merging pairwise divide-and-conquer is also O(N log k) with less constant overhead. A naive merge-one-at-a-time is O(N k).",
            },
            {
                "q": "When is an array the better choice?",
                "a": "Almost always, unless you need frequent middle insertion/deletion with a stable reference to the node. Arrays win on iteration, cache locality, index access and memory overhead; Python's list is an array. The linked list earns its place when the algorithm is built around rewiring, like LRU or intrusive free lists.",
            },
            {
                "q": "Why does fast/slow terminate, and what is its complexity?",
                "a": "Without a cycle, fast reaches None in about n/2 steps. With a cycle, once both pointers are inside it, fast gains one node per step on slow, so they must meet within one cycle length. Time O(n), space O(1) - the reason it beats the visited-set version when memory matters.",
            },
        ],
        "spoken_answer": (
            "A linked list is a chain of nodes where each node holds a value and a pointer to the "
            "next one, so the structure is defined by the head pointer rather than by contiguous "
            "memory. The trade-off is the whole topic: reaching index i is O(n), but once you hold "
            "a node, insertion and deletion are O(1) pointer rewires, which arrays cannot do without "
            "shifting. The two techniques I use constantly are a dummy head, which removes the "
            "special case at the front, and fast/slow pointers, which detect a cycle in O(1) space "
            "because the fast one gains a step per iteration inside the loop. Reversal is three "
            "pointers - save next, flip, advance - and the order is not optional: overwrite next "
            "before saving it and you silently lose the tail. In my project the LRU cache exercise "
            "is exactly this: a hash map for lookup plus a doubly linked list for recency."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has the py-lru-cache exercise tagged `linked list`. Why does an O(1) LRU need both a hash map and a doubly linked list?",
                "a": "The map gives O(1) lookup from key to node; the list gives O(1) unlink and relink when a key becomes most-recent or the tail is evicted. With only a map you cannot order recency cheaply; with only a list every lookup is O(n). The doubly linked part matters because eviction must unlink the tail and promote must unlink a middle node without a predecessor scan.",
            },
            {
                "q": "The py-lru-cache cases expect [1, None] for capacity 2 with put(1), put(2), get(1), put(3), get(2). Why does get(2) miss?",
                "a": "get(1) made key 1 most-recent, so inserting key 3 evicts the least-recent key, which is 2. The expected list is exactly the observable consequence of the recency invariant - if your output is [1, 2] the list order is wrong even though the map is correct.",
            },
            {
                "q": "The reference solution in coding.py uses OrderedDict instead of a hand-rolled list. What does OrderedDict hide?",
                "a": "It hides the doubly linked list inside a C-implemented dict with move_to_end and popitem(last=False). The complexity is the same, but an interviewer asking for the mechanism wants the map-to-node plus list-node invariant; OrderedDict is the Python shortcut, which the exercise's own hint says explicitly.",
            },
            {
                "q": "Where does the dummy-head idea reappear in this repo's exercise set?",
                "a": "In py-lru-cache's eviction: a sentinel head and tail make promote and evict branch-free, exactly like the dummy node in remove(). In both cases the sentinel means every real node has neighbours, so no operation special-cases the boundary. See app/coach/content/coding.py, exercise py-lru-cache.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then rewrite remove() without the dummy node and "
            "make it delete the first element; note how many special cases appear. Then reverse a "
            "one-node list and an empty list and explain why the loop returns None/prev correctly."
        ),
        "common_errors": [
            "Overwriting next before saving it during reversal",
            "Dereferencing fast.next without checking fast is not None",
            "Assuming O(1) access by index",
            "Forgetting to return the new head after reversal",
            "Comparing node values instead of identities when detecting a cycle",
        ],
        "modifications": [
            "Make the list doubly linked and delete a node given only that node.",
            "Merge two sorted linked lists without allocating new nodes.",
            "Reverse in groups of k and explain where the pointers must be saved.",
        ],
        "challenge": (
            "Implement an LRU cache twice - once with OrderedDict, once with a dict plus a "
            "hand-rolled doubly linked list - and prove both against the same operation trace."
        ),
        "interview": [
            {"q": "Detect and find the start of a cycle.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Merge two sorted linked lists without extra space.", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "Design an LRU cache with O(1) get and put.", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-sorting": {
        "depth": "full",
        "intro": (
            "In one sentence: merge sort splits the array, sorts each half and merges two sorted "
            "runs in linear time - O(n log n) in every case, stable, and predictable. This lesson "
            "covers the recurrence, the merge invariant, stability, the trade-offs against "
            "quicksort, working code and the follow-ups."
        ),
        "what": (
            "Merge sort is a divide-and-conquer comparison sort. It splits at the midpoint, "
            "recursively sorts both halves, then merges them with two pointers into a temporary "
            "buffer. The recurrence T(n) = 2T(n/2) + O(n) solves to O(n log n) in the best, "
            "average and worst case."
        ),
        "why": (
            "Comparison sorting has an O(n log n) lower bound - there are n! possible orders and "
            "each comparison has two outcomes, so a decision tree needs at least log2(n!) = "
            "Theta(n log n) comparisons. Merge sort achieves that bound with a simple, "
            "predictable structure, and because the merge takes the left run on ties, it is stable: "
            "records with equal keys keep their input order."
        ),
        "where": [
            "Sorting records by several keys, where stability preserves earlier orderings",
            "External sorting of files too large for memory: sorted runs are merged on disk",
            "Computing inversions or counting smaller elements during the merge",
            "Stable library sorts for objects, as in Python's Timsort which exploits runs",
        ],
        "how": [
            "Base case: an array of length 0 or 1 is already sorted.",
            "Split at mid = len(a) // 2 and recurse on both halves.",
            "Merge with two pointers i and j into a fresh buffer.",
            "Take the smaller head; on a tie take from the left run to stay stable.",
            "When one run is exhausted, copy the remainder of the other.",
            "The recursion tree has log2(n) levels and each level does O(n) merge work, giving O(n log n).",
            "Extra O(n) memory for the buffer - the main cost against in-place sorts.",
        ],
        "tradeoffs": [
            "Worst case: guaranteed O(n log n), unlike quicksort's O(n^2) on adversarial or already-sorted-with-bad-pivot input.",
            "Memory: O(n) buffer; quicksort and heapsort are in-place (heapsort O(1) auxiliary).",
            "Practical speed: quicksort usually wins on arrays due to locality and fewer moves; Timsort beats both on real data with runs.",
            "Stability: merge sort is naturally stable; quicksort is not unless you work at it.",
            "Linked lists: merge sort is the natural choice because merging relinks nodes without random access.",
            "Parallelism: the two halves are independent, so merge sort parallelises cleanly.",
        ],
        "architecture": [
            "split: index range -> two ranges of about half the size",
            "recurse: each range returns sorted",
            "merge: two sorted runs + buffer -> one sorted run",
            "recursion tree: log n levels, O(n) work per level",
        ],
        "worked_example": (
            "[5, 2, 9, 1] splits into [5, 2] and [9, 1]. Each half sorts to [2, 5] and [1, 9]. "
            "The merge compares 2 vs 1, takes 1; 2 vs 9, takes 2; 5 vs 9, takes 5; then copies 9 - "
            "result [1, 2, 5, 9]. On the tie case [(1, 'a'), (1, 'b')] the left run is taken first, "
            "so 'a' stays before 'b'. Reverse the comparison to `<` and the output becomes "
            "[(1, 'b'), (1, 'a')]: same keys, wrong order, which is exactly the stable-sort bug."
        ),
        "skeleton": """def merge_sort(items):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid])
    right = merge_sort(items[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # TODO: compare, take from the left on ties
        ...
    # TODO: copy the remainder
    return merged
""",
        "implementation": """def merge_sort(items):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid])
    right = merge_sort(items[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:     # <= takes the left on ties: stable
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


records = [(2, "b"), (1, "a"), (1, "b"), (2, "a")]
print("input:  ", records)
print("by key: ", merge_sort(records))
print("ties:   ", [name for key, name in merge_sort(records) if key == 1])
print("matches sorted(key=):", merge_sort(records) == sorted(records, key=lambda r: r[0]))

for n in (4, 8, 16):
    levels = 0
    size = n
    while size > 1:
        size //= 2
        levels += 1
    print(f"n={n}: levels={levels}, total merge work<= {n * levels}")""",
        "line_notes": [
            "The base case returns the same list for length 0 or 1 - no allocation and no comparison.",
            "mid = len(items) // 2 makes the halves differ by at most one, which keeps the depth at ceil(log2 n).",
            "The `<=` is the stability decision: on equal keys the left run, which came earlier in the input, wins.",
            "The two extend calls copy whatever remains; one of them is always a no-op.",
            "Slicing allocates new lists at every level - clear, but a real library sort uses indices to avoid it.",
            "The level counter doubles as a proof of the recurrence: log2(n) levels times O(n) per level.",
        ],
        "expected_output": """input:   [(2, 'b'), (1, 'a'), (1, 'b'), (2, 'a')]
by key:  [(1, 'a'), (1, 'b'), (2, 'b'), (2, 'a')]
ties:    ['a', 'b']
matches sorted(key=): True
n=4: levels=2, total merge work<= 8
n=8: levels=3, total merge work<= 24
n=16: levels=4, total merge work<= 64""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report that sorts jobs by company and then by score comes out with scores scrambled "
            "inside each company. The second sort used quicksort, which is not stable, so equal "
            "company keys lost the score order from the first pass. Diagnose by tagging each record "
            "with its input index before sorting and printing the tags of equal-key runs: unstable "
            "sorting permutes them. Fixes: sort once with a tuple key (-score, company) instead of two "
            "passes, or switch the second pass to a stable sort. A second classic bug is an infinite "
            "recursion when mid is computed as len(items) // 2 but the split uses mid + 1 on one side "
            "and the base case only checks len == 1 - an empty half never shrinks. Print the ranges at "
            "entry to see the repeated pair."
        ),
        "followups": [
            {
                "q": "Why is the comparison lower bound n log n, and when can you beat it?",
                "a": "A comparison sort is a decision tree over n! permutations; its height is at least log2(n!) = Theta(n log n). You beat it only by not comparing - counting sort, radix sort or bucket sort when keys are bounded integers, at the cost of O(k) or O(n + k) extra space and assumptions about the key domain.",
            },
            {
                "q": "When does stability actually matter?",
                "a": "When you sort by several keys in separate passes: sort by the least significant key first, then the more significant one, and stability preserves the earlier order inside ties. Database ORDER BY a, b and UI tables that re-sort by a column both rely on it. If you use one tuple key, stability stops mattering.",
            },
            {
                "q": "Quicksort vs merge sort in practice?",
                "a": "Quicksort is usually faster on in-memory arrays: fewer moves, better locality, in-place. Merge sort gives a guaranteed bound and stability, and is better for linked lists and external sorting. Many standard libraries combine ideas - introsort switches to heapsort when quicksort degrades, Timsort merges runs.",
            },
            {
                "q": "How would you make merge sort in-place?",
                "a": "Classic in-place merging (rotate blocks, gap method) is O(n log n) comparisons but adds quadratic moves in the naive version, losing the advantage. Practically, you keep the O(n) buffer or use a linked list, where merging is pure relinking. The honest answer: allocate the buffer unless memory is the constraint.",
            },
            {
                "q": "What is the space complexity and how do you reduce it?",
                "a": "O(n) for the merge buffer at the top level; the recursion stack is O(log n). You can merge into a single reusable buffer instead of allocating per level, or sort a linked list where no buffer is needed. The stack can be bounded by recursing on the smaller half first.",
            },
        ],
        "spoken_answer": (
            "Merge sort is divide and conquer: split at the midpoint, sort both halves, merge two "
            "sorted runs with two pointers. The recurrence is T(n) = 2T(n/2) + O(n), which by the "
            "master theorem is O(n log n) - and unlike quicksort, that bound holds in every case, "
            "because the split is always balanced. The merge is where stability is won or lost: "
            "taking the left run on ties preserves input order, which matters when you sort by "
            "several keys in successive passes. The costs are O(n) extra memory and usually higher "
            "constants than quicksort on arrays; it shines for linked lists and external sorting. "
            "In my project the interesting part was that the repo's ranking code does not use merge "
            "sort explicitly at all - it uses Python's sorted with tuple keys, which is Timsort, "
            "stable merge sort over runs."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/service.py ranks jobs with sorted(..., key=lambda job: (...), reverse=True). Why is a key function preferable to sorting and then reversing the list?",
                "a": "sorting then reversing flips ties as well as the main order, and it is two passes. A key function computes the comparison value once per element and reverse=True reverses the final order while keeping the sort's own stability semantics. It also makes the priority explicit: title match and verified level first, everything else second.",
            },
            {
                "q": "app/coach/company.py sorts questions by (order.get(q.evidence, 9), q.difficulty, q.id). Why include q.id as the last component?",
                "a": "The first two components are not unique, so without the id the order of equal questions would depend on the database's row order - stable but arbitrary. The id tie-breaker makes the output deterministic, which matters for tests and pagination. It is the tuple-key version of the stability discussion.",
            },
            {
                "q": "app/recruitment/report.py's sort() uses a tuple key (-fresh, -score). Why negate instead of passing reverse=True?",
                "a": "Because the two components want different directions - freshness descending and score descending - and actually both are descending here, so reverse=True would work. The negation pattern matters when one component is ascending: (-score, company) mixes directions in one stable pass, which is exactly the multiple-key use case merge sort's stability exists for.",
            },
            {
                "q": "The py-merge-intervals exercise in app/coach/content/coding.py sorts intervals before merging. Why does sorting turn the merge into one linear pass?",
                "a": "After sorting by start, any interval that overlaps the current merged block must come next - there can be no later interval that starts before the current one but was skipped. That invariant lets you keep one running block and compare only its end with the next start, O(n log n) for the sort plus O(n) for the scan.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change `<=` to `<` and predict the `ties` line "
            "before running. Then sort a list that is already sorted and a reverse-sorted list and "
            "explain why merge sort's time does not change while quicksort's can."
        ),
        "common_errors": [
            "Using `<` instead of `<=` and silently losing stability",
            "Forgetting to copy the remainder of one run",
            "Computing mid such that one side can equal the whole list, causing infinite recursion",
            "Claiming quicksort is always faster because it is in-place",
            "Sorting twice when one tuple key would do",
        ],
        "modifications": [
            "Count inversions during the merge and return them with the sorted list.",
            "Merge-sort a linked list without any extra buffer.",
            "Compare merge sort and sorted() on one million random integers and explain the gap.",
            "Add a key parameter to the implementation instead of hard-coding tuples.",
        ],
        "challenge": (
            "Write a stable sort that sorts records by (department, -salary) in one pass, then prove "
            "it is equivalent to sorting by salary and re-sorting by department with a stable sort."
        ),
        "interview": [
            {"q": "Why is comparison sorting bounded by O(n log n)?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When does stability matter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you sort a huge file that does not fit in memory?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-union-find": {
        "depth": "full",
        "intro": (
            "In one sentence: Union-Find (Disjoint Set Union) maintains a partition of elements "
            "under merges, with path compression and union by rank giving amortised inverse-Ackermann "
            "time - effectively O(1). This lesson covers the two optimisations, the amortised "
            "argument, Kruskal's algorithm, working code and the follow-ups."
        ),
        "what": (
            "A forest of trees where each set has a representative (root). find(x) walks to the root "
            "and compresses the path; union(a, b) links the two roots, attaching the lower-rank tree "
            "under the higher-rank one. The operations are on a partition: elements are never split "
            "from a set, only merged."
        ),
        "why": (
            "Recomputing connected components after every edge is O(V+E) each time - quadratic over "
            "a whole edge list. DSU makes each merge and query almost free, which turns Kruskal's "
            "minimum spanning tree and incremental connectivity into near-linear work. It is also the "
            "cleanest way to detect a cycle in an undirected graph while building a spanning forest."
        ),
        "where": [
            "Kruskal's minimum spanning tree",
            "Cycle detection in undirected graphs",
            "Connected components and grouping duplicate records",
            "Detecting redundant network cables",
            "Image segmentation and percolation",
        ],
        "how": [
            "parent[x] starts as x: every element is its own set.",
            "find(x) follows parent links to the root; path halving sets parent[x] = parent[parent[x]] on the way.",
            "union(a, b) finds both roots and returns False if they are already equal.",
            "Otherwise attach the lower-rank root under the higher-rank root.",
            "If the ranks are equal, attach and increment the winner's rank.",
            "Track components: decrement on every successful union.",
            "Amortised cost: O(alpha(n)) per operation, where alpha grows so slowly it is under 5 for any real n.",
        ],
        "tradeoffs": [
            "Path compression alone gives O(log n) amortised; union by rank alone gives O(log n); together they give inverse-Ackermann.",
            "Compression mutates the structure, which is fine for offline use but complicates persistence or rollback.",
            "Union by rank needs an extra array; union by size reuses the same idea with the size stored on roots.",
            "DSU answers connectivity, not the path - if you need the actual route, use BFS/DFS or keep a spanning forest.",
            "No deletions: once sets merge they cannot split without a much heavier structure (rollback DSU or link-cut trees).",
            "Recursive find is short but can hit the recursion limit on a long chain; the iterative version is safer.",
        ],
        "architecture": [
            "partition: elements -> disjoint sets, each with one representative root",
            "parent array: a forest where each root points to itself",
            "rank or size array: bounds the height of the trees",
            "find: walk + compress; union: find both roots + link by rank",
        ],
        "worked_example": (
            "Six elements, edges (0,1), (2,3), (0,2): after the first two unions the sets are "
            "{0,1} and {2,3}; union(0,2) makes {0,1,2,3} and rank[0] becomes 2 while 2 points to 0. "
            "find(3) walks 3 -> 2 -> 0 and rewrites parent[3] to 0, so the next find is one step. "
            "The edge (1,3) then returns False - both endpoints already share a root - which in "
            "Kruskal means discard it, and in cycle detection means this edge closes a cycle."
        ),
        "skeleton": """class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x):
        # TODO: walk to the root, compressing
        ...

    def union(self, a, b):
        # TODO: find roots, link by rank, update components
        ...
""",
        "implementation": """class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                    # already connected: this edge is redundant
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra                 # attach the shorter tree under the taller one
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.components -= 1
        return True


dsu = DSU(6)
for a, b in [(0, 1), (2, 3), (0, 2)]:
    merged = dsu.union(a, b)
    print(f"union({a},{b}) -> {merged} components={dsu.components}")
print("parent:", dsu.parent)
print("rank:  ", dsu.rank)
print("find(3):", dsu.find(3))
print("parent after find:", dsu.parent)
print("union(1,3) ->", dsu.union(1, 3), "components:", dsu.components)
print("union(4,5) ->", dsu.union(4, 5), "components:", dsu.components)
print("same set 1,3:", dsu.find(1) == dsu.find(3))
print("same set 1,4:", dsu.find(1) == dsu.find(4))""",
        "line_notes": [
            "parent = list(range(n)) makes every element its own root - the identity partition.",
            "Path halving points each node at its grandparent, halving the path in one pass without recursion.",
            "The early return False is the cycle check: an edge inside one set would close a cycle.",
            "Swapping ra and rb keeps the code branch-free: after the swap ra is always the higher rank.",
            "Rank increments only on a tie - that is what bounds the height at O(log n) even without compression.",
            "components is the number of distinct sets, useful for counting connected components or Kruskal's edge count.",
            "find(3) prints 0 and rewrites parent[3] from 2 to 0: the compression is visible in the next line.",
        ],
        "expected_output": """union(0,1) -> True components=5
union(2,3) -> True components=4
union(0,2) -> True components=3
parent: [0, 0, 0, 2, 4, 5]
rank:   [2, 0, 1, 0, 0, 0]
find(3): 0
parent after find: [0, 0, 0, 0, 4, 5]
union(1,3) -> False components: 3
union(4,5) -> True components: 2
same set 1,3: True
same set 1,4: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A Kruskal implementation returns a spanning tree that is not minimal. The DSU itself "
            "is correct, but the edge list was never sorted by weight - union-find only decides "
            "whether an edge is redundant, the greedy choice is what makes it Kruskal. Diagnose by "
            "printing the edges in the order they are considered and the running total weight: an "
            "unsorted order shows a heavy edge accepted before a light one. A second real bug is "
            "in find: a recursive version on a 10^6-element chain raises RecursionError, and a "
            "version that forgets to return the root makes union link a non-root, which silently "
            "corrupts the forest. Add an assertion after union that parent[rb] == ra and that "
            "find(rb) == ra; it catches both."
        ),
        "followups": [
            {
                "q": "Why is union by rank needed if path compression already flattens the tree?",
                "a": "Compression only shortens paths that are actually walked; a union that always attaches the tall tree under a leaf creates a bad chain before anyone queries it. Rank bounds the height at construction, compression cleans up afterwards. Each alone gives O(log n) amortised; together they give O(alpha(n)).",
            },
            {
                "q": "What does inverse Ackermann actually mean in practice?",
                "a": "alpha(n) is at most 4 for any n that could fit in the universe's atoms - it grows absurdly slowly. So the honest statement is 'amortised effectively constant', not O(1) worst case: a single find can still be O(log n) before compression.",
            },
            {
                "q": "How do you use DSU to detect a cycle in an undirected graph?",
                "a": "Process edges one by one: if union(u, v) returns False, u and v were already connected, so this edge closes a cycle. In Kruskal the same test discards the edge. For a directed graph DSU does not work - use topological sort or DFS colours.",
            },
            {
                "q": "Can DSU support deletions or rollback?",
                "a": "Not plain DSU: a union destroys the previous roots. Rollback DSU keeps the union history on a stack and skips path compression (only union by rank), so undo is O(1) - useful for offline dynamic connectivity. Full deletions need a different structure like link-cut trees.",
            },
            {
                "q": "What is the difference between quick-find and quick-union, and where does DSU sit?",
                "a": "Quick-find keeps a flat id array: find O(1), union O(n) because every member must be relabelled. Quick-union is the parent forest: union O(1) given roots, find O(height) - O(n) worst case. DSU with rank and compression gets both near O(1), which is why the naive versions are only teaching steps.",
            },
        ],
        "spoken_answer": (
            "Union-Find maintains a partition under merges. Each set is a tree with a root as its "
            "representative: find walks to the root, union links one root under the other. The two "
            "optimisations are what make it interesting - union by rank keeps the height O(log n), "
            "and path compression flattens whatever path you walk, so together each operation is "
            "amortised inverse-Ackermann, effectively constant. The canonical uses are Kruskal's "
            "MST, where union returning false means the edge would form a cycle, and connected "
            "components, where the component count is decremented on each successful union. It "
            "only merges - no splits - which is the limitation to state honestly. In the repo, the "
            "islands exercise mentions it as the alternative to flood fill, and the dedupe code is "
            "the hash-set cousin: exact-key equality versus transitive grouping."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py's py-number-of-islands note says union-find is an alternative to flood fill. When is DSU actually preferable?",
                "a": "When the land arrives incrementally - edges or cells added over time - and you need the component count after each addition. Flood fill is O(rows*cols) per full sweep; DSU is near O(1) per union amortised. For one static grid, flood fill wins on constants and memory; for streaming updates, DSU wins. That is the honest trade-off the note hints at.",
            },
            {
                "q": "app/discovery/base.py's collect() deduplicates with a seen set. Why is that not a union-find problem?",
                "a": "A set answers 'have I seen this exact key before' - it is equality, not connectivity. DSU answers 'are these two elements in the same group' after transitive merges, which is what you need when two records that are not identical should still be grouped (same company with two URL spellings, say). The set is the O(1)-average cousin with a much narrower relation.",
            },
            {
                "q": "The DSU optimization in this repo's SQL topic keeps a unique url_hash index on discovered_jobs. How is that the database analogue of DSU's early return?",
                "a": "Both make 'this thing already exists' a cheap check instead of a scan: the unique index makes the insert fail fast on a duplicate, exactly as union returns False when the endpoints share a root. The difference is that the index only handles exact duplicates, while DSU would merge into groups. See app/db/models.py for the indexed url_hash column.",
            },
            {
                "q": "app/coach/gaps.py groups skills with Counter and defaultdict(set). Could DSU replace it, and would that be better?",
                "a": "No: the grouping key is the exact skill string, and nothing merges two different skills transitively. DSU would add rank and parent arrays for no benefit. It would only help if you first had a relation like 'these two skill names are the same skill' and needed its transitive closure - which is exactly the duplicate-record problem DSU is for.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add the edge (4,5) before the find(3) call and "
            "predict every line. Then delete path halving and measure how deep the tree gets on "
            "10,000 sequential unions - print the maximum parent-chain length."
        ),
        "common_errors": [
            "Assuming find is O(1) worst case rather than amortised",
            "Believing rank equals the set size",
            "Forgetting to compress, then blaming the recursion limit",
            "Using DSU for directed cycle detection",
            "Linking nodes instead of roots in union",
        ],
        "modifications": [
            "Replace rank with union by size and compare the final tree heights.",
            "Implement rollback DSU without path compression and undo the last union.",
            "Run Kruskal on a small weighted graph using this class.",
            "Count connected components in the repo's topic prerequisite graph.",
        ],
        "challenge": (
            "Given a stream of undirected edges, report after each edge whether it connects two new "
            "components, closes a cycle, or is redundant, and prove the component count invariant."
        ),
        "interview": [
            {"q": "Detect a cycle in an undirected graph with DSU.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is union by rank needed if you already compress paths?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does Kruskal's algorithm use union-find?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-topological-sort": {
        "depth": "full",
        "intro": (
            "In one sentence: a topological order lists a DAG's vertices so every edge points "
            "forward, and the fact that no such order exists is exactly how you detect a cycle. "
            "This lesson covers Kahn's algorithm, the DFS post-order alternative, tie-breaking, "
            "working code and the follow-ups."
        ),
        "what": (
            "A linear order of a directed acyclic graph's vertices consistent with every directed "
            "edge: if u -> v then u appears before v. It exists if and only if the graph has no "
            "directed cycle. Kahn's algorithm builds it by repeatedly taking zero in-degree "
            "vertices; DFS builds it by reversing post-order."
        ),
        "why": (
            "Dependencies must run before dependants: package installs, build targets, course "
            "prerequisites, migration order, spreadsheet cells. A cycle means no valid order - and "
            "reporting that clearly is as valuable as the order itself, because it names the "
            "unsatisfiable dependency instead of looping forever."
        ),
        "where": [
            "Build systems and package managers",
            "Course prerequisite planning",
            "Task and migration ordering",
            "Spreadsheet or DAG execution engines",
            "Detecting cycles in dependency graphs",
        ],
        "how": [
            "Compute the in-degree of every vertex (count incoming edges).",
            "Queue all vertices with in-degree zero - they have no unmet dependencies.",
            "Pop a vertex, append it to the order and remove its outgoing edges.",
            "Each removal decrements a neighbour's in-degree; enqueue it when it hits zero.",
            "If the emitted count is less than the vertex count, the remaining vertices form cycles.",
            "DFS alternative: visit depth-first, append on exit, then reverse the list.",
            "Tie-breaking: the queue order decides among valid orders; use a sorted structure for a deterministic smallest-first order.",
        ],
        "tradeoffs": [
            "Kahn is iterative, detects cycles naturally and is easy to reason about; it needs an in-degree array.",
            "DFS post-order is shorter and can produce lexicographic orders with a sorted adjacency list, but cycle detection needs colours, not just a visited set.",
            "The order is not unique: any valid linearisation is correct, so tests should assert the edge invariant, not one exact list.",
            "Queue tie-breaking changes output; a heap gives the lexicographically smallest order at O((V+E) log V).",
            "Only defined for directed graphs without cycles; an undirected 'ordering' is BFS/DFS layering, a different problem.",
        ],
        "architecture": [
            "graph: adjacency list node -> successors",
            "in-degree: one counter per node, the number of unmet dependencies",
            "frontier: queue (or heap) of ready nodes",
            "output: the linear order; its length is the cycle test",
        ],
        "worked_example": (
            "Prerequisites: intro before algebra and writing; algebra and writing before advanced; "
            "advanced before capstone. Reversing the edges into 'course -> courses that need it' "
            "gives intro -> {algebra, writing}, algebra -> advanced, writing -> advanced, "
            "advanced -> capstone. in-degree: intro 0, algebra 1, writing 1, advanced 2, capstone 1. "
            "The queue starts [intro]; it emits algebra and writing, which drops advanced to 0, then "
            "capstone. The depth is 1, 2, 2, 3, 4 - the longest prerequisite chain, computed in the "
            "same pass because a topological order visits every prerequisite first."
        ),
        "skeleton": """from collections import deque

def topo_order(graph):
    # TODO: build in-degree, queue zeros
    ...
    # TODO: pop, append, decrement neighbours
    ...
    # TODO: return [] when a cycle remains
    ...
""",
        "implementation": """from collections import deque


def topo_order(graph):
    indegree = {node: 0 for node in graph}
    for node, neighbours in graph.items():
        for neighbour in neighbours:
            indegree[neighbour] = indegree.get(neighbour, 0) + 1
    queue = deque(node for node, degree in indegree.items() if degree == 0)
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour in graph.get(node, []):
            indegree[neighbour] -= 1
            if indegree[neighbour] == 0:
                queue.append(neighbour)
    return order if len(order) == len(indegree) else []   # [] means a cycle


def order_prereqs(prereqs):
    graph = {course: [] for course in prereqs}
    for course, needs in prereqs.items():
        for need in needs:
            graph.setdefault(need, []).append(course)
    return topo_order(graph)


prereqs = {
    "intro": [],
    "algebra": ["intro"],
    "writing": ["intro"],
    "advanced": ["algebra", "writing"],
    "capstone": ["advanced"],
}
order = order_prereqs(prereqs)
print("prereq order:", order)
depth = {}
for course in order:
    depth[course] = 1 + max((depth[need] for need in prereqs[course]), default=0)
print("depth:", depth)

build = {
    "config": ["db", "llm"],
    "db": ["app"],
    "llm": ["app"],
    "app": ["tests"],
    "tests": [],
}
print("build order:", topo_order(build))
print("all tasks emitted:", len(topo_order(build)) == len(build))
print("cyclic:", topo_order({"a": ["b"], "b": ["c"], "c": ["a"]}))
print("self-loop:", topo_order({"a": ["a"]}))""",
        "line_notes": [
            "The in-degree loop also registers neighbours that never appear as keys - a graph can be given as edges only.",
            "deque is the right queue: popleft is O(1), unlike list.pop(0).",
            "Each edge is processed exactly once, when its source is emitted: total O(V+E).",
            "A neighbour enqueues only when its in-degree reaches exactly zero, never earlier.",
            "The length check is the cycle test: a cycle keeps every member's in-degree above zero forever.",
            "order_prereqs reverses the edges because a prerequisite list is course -> needs, while Kahn needs need -> course.",
            "The depth pass is valid because every prerequisite appears before its dependant in the order.",
        ],
        "expected_output": """prereq order: ['intro', 'algebra', 'writing', 'advanced', 'capstone']
depth: {'intro': 1, 'algebra': 2, 'writing': 2, 'advanced': 3, 'capstone': 4}
build order: ['config', 'db', 'llm', 'app', 'tests']
all tasks emitted: True
cyclic: []
self-loop: []""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A build planner emits only half the targets and then exits silently. The output list was "
            "returned without checking its length against the node count, so a dependency cycle looked "
            "like a short but valid plan. Diagnose by comparing len(order) with len(indegree) and by "
            "printing the nodes with in-degree > 0 at the end - they are exactly the cycle members. "
            "A second common bug: the in-degree dict is built only from keys, so a neighbour that "
            "appears solely as a target raises KeyError; iterate the adjacency values as well, as the "
            "implementation does. A third: using a visited set instead of in-degree and enqueueing a "
            "node twice when two parents release it - the in-degree counter is what makes exactly-once "
            "correct."
        ),
        "followups": [
            {
                "q": "Why is a topological order not unique, and does it matter?",
                "a": "Any linear extension of the partial order is valid - independent nodes can be in any order. It matters for determinism (tests, reproducible builds) and for quality (lexicographically smallest, or shortest critical path first). Use a heap or sort the frontier when you need a canonical order; otherwise assert the edge invariant instead of one exact list.",
            },
            {
                "q": "How does the DFS version detect a cycle?",
                "a": "With three colours: white unvisited, grey on the recursion stack, black finished. A back edge to a grey node is a cycle. Plain post-order reversal without colours would produce an order even when a cycle exists, so the colour check is not optional. Kahn gets the same answer more cheaply here: a short output is the proof.",
            },
            {
                "q": "What is the difference between topological sort and a shortest path in a DAG?",
                "a": "The order is the prerequisite: once you have it, you can process nodes left to right and relax edges, which gives single-source shortest paths on a DAG with negative weights in O(V+E) - no Dijkstra needed. That is the standard 'critical path' or DP-on-DAG pattern, and the depth computation in the example is its simplest form.",
            },
            {
                "q": "How would you find the lexicographically smallest topological order?",
                "a": "Replace the queue with a min-heap of ready nodes and always emit the smallest. The result is the smallest valid order. Cost: O((V+E) log V) instead of O(V+E). With multiple workers you instead want the critical path: schedule ready nodes by longest remaining chain, not by name.",
            },
            {
                "q": "Can you use it on an undirected graph?",
                "a": "No - topological order is defined for directed edges. An undirected graph has no notion of 'before' that survives a cycle-free traversal; you get a BFS/DFS tree or a bipartition instead. If you have undirected dependencies, model each relationship as a directed edge first.",
            },
        ],
        "spoken_answer": (
            "Topological sort linearises a DAG so every edge points forward. I describe Kahn's "
            "algorithm: compute in-degrees, queue the zeros, repeatedly pop and decrement the "
            "neighbours, enqueueing when a neighbour hits zero. If the output is shorter than the "
            "vertex count, the leftover nodes form cycles - that length check is the cycle detector, "
            "which is why the same code answers 'can all courses be finished'. The DFS alternative "
            "appends nodes on exit and reverses, but needs three colours to detect cycles honestly. "
            "The order is not unique, so I break ties deliberately when determinism matters. In my "
            "project, app/coach/prep.py uses exactly this idea - a DFS post-order over curriculum "
            "prerequisites - and app/coach/content/coding.py's course-schedule exercise is Kahn's "
            "algorithm with the leftover-count criterion."
        ),
        "project_drill": [
            {
                "q": "app/coach/prep.py has _prereq_order, a DFS post-order over topic prerequisites. Why does appending on exit produce a topological order?",
                "a": "A node is appended only after every prerequisite reachable from it has been fully visited and appended. So each edge prerequisite -> topic points forward in the output. Reversing a pre-order would not work: a node could be emitted before a prerequisite discovered later. The post-order plus reverse (here the recursion naturally appends after the loop) is the invariant.",
            },
            {
                "q": "_prereq_order marks `seen` on entry and never reports a cycle. What is the consequence on cyclic input, and is that acceptable here?",
                "a": "A cycle is silently ignored - the back edge sees a seen node and returns - so the output is a valid order of a DAG-ish approximation, not an error. For authored curriculum data that is acceptable and keeps prep from crashing; for user-supplied dependency data you would want Kahn's length check or DFS colours to report the cycle. That is exactly the difference between the two variants.",
            },
            {
                "q": "app/coach/content/coding.py's py-course-schedule returns seen == num_courses. Why is that the correct cycle criterion?",
                "a": "Kahn only emits a node when all its prerequisites are emitted. If a set of courses depends cyclically on itself, none of them ever reaches in-degree zero, so fewer than num_courses are emitted. The equality is necessary and sufficient: any emitted order is valid, and any leftover set must contain a directed cycle. The exercise's own explanation says a leftover node has a prerequisite that depends on it.",
            },
            {
                "q": "The deep_topics aggregator imports deep_part_*.py files sorted by name. Is that a dependency order?",
                "a": "No - it is just deterministic file ordering, and each part is independent because they only contribute distinct blueprint keys. If two files defined the same slug, dict update order would decide the winner, which is exactly why sorted() keeps it reproducible. That is the tie-breaking point from the topic applied to a real import loop, not a topological one.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then swap the queue for a heap and predict the new "
            "order. Then add the prerequisite cycle intro -> capstone -> intro and confirm the "
            "output becomes empty instead of raising."
        ),
        "common_errors": [
            "Declaring a graph sortable when the output is short",
            "Building in-degree only from dict keys and crashing on a target-only node",
            "Assuming the order is unique",
            "Using a visited set instead of in-degree and enqueueing a node twice",
            "Forgetting that Kahn needs a queue, not a stack, for its usual order (a stack gives another valid order, though)",
        ],
        "modifications": [
            "Return the lexicographically smallest order with a heap.",
            "Compute the longest path (critical path) in the same pass as depth.",
            "Feed it the real prerequisite graph from app/coach/content and count layers.",
            "Add cycle reporting: return the actual leftover nodes, not just an empty list.",
        ],
        "challenge": (
            "Implement parallel build scheduling: given a DAG and a worker count, produce the order of "
            "starts respecting dependencies and compute the makespan with per-task durations."
        ),
        "interview": [
            {"q": "Course schedule: can all courses be finished?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which topological order does Kahn produce on ties?", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "How do you detect a cycle in a dependency graph?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-hash-table": {
        "depth": "full",
        "intro": (
            "In one sentence: a hash table maps keys to buckets with a hash function, giving average "
            "O(1) lookup - but collisions, a bad hash and mutable keys can degrade it to O(n). This "
            "lesson covers chaining, load factor, the worst case, working code and the follow-ups."
        ),
        "what": (
            "A key-value structure backed by an array of buckets. The hash function turns a key into "
            "an integer, the modulo picks a bucket, and collisions are resolved by chaining (a list "
            "per bucket) or open addressing (probe the next slot). Order is not part of the abstract "
            "contract; Python's dict happens to preserve insertion order, but a hash table's job is "
            "lookup, not ordering."
        ),
        "why": (
            "Linear search is O(n) and a balanced tree is O(log n); hashing can be O(1) average, which "
            "is what makes dictionaries, sets, caches, de-duplication and frequency counting practical. "
            "The catch is that the bound is average, not worst case: adversarial or broken hashing "
            "collapses every key into one chain and you are back to a linked-list scan."
        ),
        "where": [
            "Dictionaries and sets in every language",
            "De-duplication and membership tests",
            "Frequency counting with Counter",
            "Caches keyed by URL or request parameters",
            "Database hash indexes for equality lookups",
        ],
        "how": [
            "Allocate an array of buckets.",
            "Hash the key and take it modulo the bucket count.",
            "Insert: scan the bucket for the key; replace if found, otherwise append.",
            "Lookup: scan the bucket comparing keys for equality.",
            "Resize when the load factor (entries / buckets) crosses a threshold, rehashing every key.",
            "Average cost is O(1 + load); worst case O(n) when all keys collide.",
            "Keys must be hashable and their hash must not change while stored.",
        ],
        "tradeoffs": [
            "Time vs memory: more buckets lower the load factor but waste space.",
            "Chaining handles high load gracefully but adds pointer overhead; open addressing is cache-friendly but degrades sharply near 1.0 load.",
            "Hash quality vs cost: a strong hash is slower per key but avoids clustering.",
            "Resizing is O(n) occasionally; amortised over inserts it is still O(1).",
            "No ordering: range queries and sorted iteration need a tree or an explicit sort.",
            "Mutable keys break lookups silently - the entry is in a bucket you will never probe again.",
        ],
        "architecture": [
            "key -> hash(key) -> bucket index (hash % m)",
            "bucket -> chain of (key, value) pairs or probe sequence",
            "load factor = entries / buckets -> resize policy",
            "equality check disambiguates colliding keys",
        ],
        "worked_example": (
            "In the code below, the polynomial hash spreads 'the', 'cat' and 'dog' across four "
            "buckets, so each lookup compares once: three lookups cost three comparisons. Then a "
            "subclass returns 0 for every key: all four entries land in one bucket, and looking up "
            "the last one scans all four pairs. Same table, same operations, O(1) versus O(n) - the "
            "only difference is the hash function."
        ),
        "skeleton": """class HashMap:
    def __init__(self, buckets=4):
        self.buckets = [[] for _ in range(buckets)]
        self.size = 0

    def _hash(self, key):
        # TODO: deterministic hash
        ...

    def _bucket(self, key):
        # TODO: hash % len(buckets)
        ...

    def put(self, key, value):
        # TODO: replace or append
        ...

    def get(self, key, default=None):
        # TODO: scan the chain
        ...
""",
        "implementation": """class HashMap:
    def __init__(self, buckets=4):
        self.buckets = [[] for _ in range(buckets)]
        self.size = 0
        self.comparisons = 0

    @staticmethod
    def _hash(key):
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % 1_000_000_007
        return h

    def _bucket(self, key):
        return self.buckets[self._hash(key) % len(self.buckets)]

    def put(self, key, value):
        for pair in self._bucket(key):
            self.comparisons += 1
            if pair[0] == key:
                pair[1] = value
                return
        self._bucket(key).append([key, value])
        self.size += 1

    def get(self, key, default=None):
        for stored, value in self._bucket(key):
            self.comparisons += 1
            if stored == key:
                return value
        return default


class ConstantHash(HashMap):
    @staticmethod
    def _hash(key):
        return 0                     # every key collides: the worst case


words = "the cat the dog the".split()
good = HashMap(buckets=4)
for word in words:
    good.put(word, good.get(word, 0) + 1)
good.comparisons = 0
counts = {word: good.get(word) for word in sorted(set(words))}
print("counts:", counts)
print("comparisons for 3 lookups:", good.comparisons)
print("chain lengths:", [len(bucket) for bucket in good.buckets])

bad = ConstantHash(buckets=4)
for word in ("aa", "bb", "cc", "dd"):
    bad.put(word, 1)
before = bad.comparisons
print("found dd:", bad.get("dd"), "comparisons for one lookup:", bad.comparisons - before)
print("chain lengths:", [len(bucket) for bucket in bad.buckets])
print("load factor:", bad.size / len(bad.buckets))""",
        "line_notes": [
            "The custom polynomial hash is deliberate: Python's hash() for strings is randomised per process, so output would not be reproducible.",
            "Each bucket is a plain list of [key, value] pairs - chaining in its simplest form.",
            "put scans before appending: that is both the update path and the equality disambiguation for collisions.",
            "get returns the first matching key; with a correct hash a chain has one element on average.",
            "comparisons counts the real work - it is the honest measure of collision cost, unlike wall-clock time.",
            "ConstantHash overrides only the hash, proving that every other line is unchanged when performance collapses.",
            "Load factor 1.0 is where open addressing would be in serious trouble; chaining merely gets slower.",
        ],
        "expected_output": """counts: {'cat': 1, 'dog': 1, 'the': 3}
comparisons for 3 lookups: 3
chain lengths: [1, 1, 1, 0]
found dd: 1 comparisons for one lookup: 4
chain lengths: [4, 0, 0, 0]
load factor: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A cache works in tests and misses constantly in production. The keys were mutable: a list "
            "was passed where a tuple was expected, or a custom object's hash depended on a field that "
            "was updated after insertion. The entry is still in the table, but under the old hash, so "
            "lookup probes a different bucket and misses. Diagnose by asserting that hash(key) is the "
            "same before and after the mutation, and by checking that get(k) is not None for every "
            "stored k. The fix is to make keys immutable (tuple, frozenset, frozen dataclass) or to "
            "key by an id that never changes. A second classic is a hash function that ignores part "
            "of the key - then distinct keys overwrite each other, and the symptom is a size smaller "
            "than the number of inserts."
        ),
        "followups": [
            {
                "q": "Why is the average O(1) but the worst case O(n)?",
                "a": "With a uniform hash and load factor bounded by a constant, the expected chain length is constant, so a lookup is O(1) in expectation. In the worst case every key hashes to one bucket: the table degenerates into a linked list and each lookup scans n entries. Adversarial input can force that, which is why some libraries randomise the seed or switch to a tree at high load.",
            },
            {
                "q": "Chaining vs open addressing?",
                "a": "Chaining stores collisions in a list: simple, tolerant of load above 1, extra pointer memory. Open addressing probes the table itself (linear, quadratic, double hashing): better locality, no pointers, but performance collapses near load 1 and deletions need tombstones. Python's dict uses open addressing with perturbed probing; Java's HashMap uses chaining plus a tree at high collision.",
            },
            {
                "q": "What makes a key usable in a hash table?",
                "a": "Hashable and stable: __hash__ must be consistent with __eq__ (equal objects, equal hashes) and must not change while the key is stored. Immutable types qualify. A list does not because it is mutable; a tuple does only if all its elements are. A custom class with identity hash works but then equal-but-distinct objects do not collide as you expect.",
            },
            {
                "q": "How does resizing work and what does it cost?",
                "a": "When the load factor crosses a threshold (0.66 in Python, 0.75 in Java), allocate a larger array and rehash every entry, because bucket = hash % m depends on m. One insert is O(n) during a resize, but the doubling argument makes the amortised cost O(1). Resizing to a prime or power of two matters for how well the low bits of the hash spread.",
            },
            {
                "q": "Is a hash table ordered?",
                "a": "The abstract data type has no order. Python's dict preserves insertion order as a language guarantee, and Java's LinkedHashMap adds it explicitly, but those are additions, not properties of hashing. If you need order, sort the keys or use a tree - never rely on bucket order.",
            },
        ],
        "spoken_answer": (
            "A hash table turns a key into a bucket index with a hash function, then resolves "
            "collisions - chaining with a list per bucket, or open addressing. Average lookup is "
            "O(1) because a good hash spreads keys uniformly and the load factor is bounded; the "
            "worst case is O(n) when every key collides, so the complexity claim is average-case and "
            "I say so. Keys must be immutable and their hash consistent with equality: a mutated key "
            "is the classic silent miss. Resizing rehashes everything, but doubling makes it "
            "amortised O(1). In my project, deduplication in the discovery collector is a set - the "
            "pure membership use case - and gaps.py uses Counter and defaultdict for frequency and "
            "grouping. The demo I ran shows the whole spectrum: four buckets, three comparisons for "
            "three lookups with a good hash, four comparisons for one lookup with a deliberately bad "
            "one."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py's collect() deduplicates with a seen set keyed by url_hash or dedupe_key(). Why a set rather than checking a list?",
                "a": "Membership in a set is average O(1), so total dedupe is O(n); a list check is O(n) per item, O(n^2) overall. The key is stable and hashable by construction, which is exactly the contract the topic describes. The same code also shows the failure mode: if a job's url changed after insertion, the key would be stale - here keys are computed once from immutable fields.",
            },
            {
                "q": "app/coach/gaps.py counts required skills with Counter and groups companies with defaultdict(set). What does each buy?",
                "a": "Counter is a dict subclass with O(1) increments and a most_common() that sorts by count - frequency counting without manual get(key, 0) + 1. defaultdict(set) removes the 'if key not in dict' branch when collecting a set per skill. Both are hash tables specialised for one pattern; using a plain dict would work but add boilerplate.",
            },
            {
                "q": "app/api/routes.py deduplicates the latest activity rows with a seen set before sorting. Why check membership before adding?",
                "a": "The rows are ordered newest first, so the first row of each kind is the latest; `if row.kind in seen: continue` keeps exactly that one and drops older duplicates. The set is the O(1) record of kinds already kept, and the subsequent sort by kind order makes the final list deterministic. Remove the seen check and every historical row survives.",
            },
            {
                "q": "app/db/models.py gives discovered_jobs.url_hash a unique index. How is a hash index different from this Python hash table?",
                "a": "The database index is persistent, disk-based and transactional, and a hash index only supports equality - no ranges. The Python table is in-memory, per process and gone on exit. Both trade space for O(1)-ish equality lookup, but the database adds durability, concurrency and a query planner. In the repo the url_hash is computed once from the canonical URL, which also makes it a stable key - the immutability rule.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the bucket count from 4 to 2 and predict "
            "the chain lengths and comparison counts before running. Then give ConstantHash a resize "
            "to 8 buckets and explain why the lookup still scans all four entries."
        ),
        "common_errors": [
            "Mutating a key after insertion, then wondering why lookup misses",
            "Assuming hash tables keep insertion order by default",
            "Forgetting the equality check after a hash collision",
            "Using a list or dict as a key",
            "Claiming O(1) worst case instead of average",
            "Ignoring the resize cost or the load factor",
        ],
        "modifications": [
            "Add resize() that doubles the buckets and rehashes, and show the amortised argument.",
            "Implement open addressing with linear probing and compare collisions with chaining.",
            "Instrument the average chain length for 1,000 random words at load 0.5 and 2.0.",
            "Break it deliberately with a key class whose hash changes after insertion.",
        ],
        "challenge": (
            "Build a small cache that combines a dict with an LRU list, then measure hit rate and "
            "lookup cost under a skewed key distribution."
        ),
        "interview": [
            {"q": "How do you handle collisions, and what is the worst case?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What happens if a key is mutated after insertion?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Design a data structure for O(1) get and put with eviction.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-deadlock": {
        "depth": "full",
        "intro": (
            "In one sentence: a deadlock needs four conditions at once - mutual exclusion, "
            "hold-and-wait, no preemption and circular wait - so prevention means breaking one of "
            "them, and detection means finding a cycle in the wait-for graph. This lesson covers "
            "all four, the graph model, working code and the follow-ups."
        ),
        "what": (
            "A deadlock is a set of threads each waiting for a resource held by another in the set, so "
            "none can proceed. The four Coffman conditions are necessary and sufficient together: "
            "mutual exclusion (a resource is held exclusively), hold-and-wait (a thread holds one and "
            "waits for another), no preemption (resources are not forcibly taken) and circular wait "
            "(a cycle of waiting)."
        ),
        "why": (
            "Deadlocks hang services with no exception and no stack trace pointing at the cause. "
            "Understanding the four conditions turns a mysterious freeze into a checkable list: find "
            "which condition you can break and the cycle cannot form. The wait-for graph makes it "
            "concrete - a deadlock is exactly a cycle in that graph."
        ),
        "where": [
            "Two locks acquired in inconsistent order",
            "Database transactions waiting for each other's rows",
            "SQLite write locks under concurrent writers",
            "Connection pools exhausted by threads that wait for a second connection",
            "Thread join cycles and background job locks",
        ],
        "how": [
            "Model each thread as a node and each 'waits for a resource owned by' relation as a directed edge.",
            "A deadlock exists exactly when that wait-for graph contains a cycle.",
            "Detect the cycle with DFS colours (grey on the current path) or Kahn's leftover check.",
            "Prevent by breaking one condition: global lock order removes circular wait.",
            "Or use timeouts, which convert a deadlock into a retryable failure.",
            "Or request all resources at once, removing hold-and-wait.",
            "Recovery: kill one participant or roll back a transaction so the cycle breaks.",
        ],
        "tradeoffs": [
            "Lock ordering is cheap and complete but requires discipline across the whole codebase.",
            "Timeouts are easy and local but turn deadlock into retries, which need idempotency.",
            "Detection is precise but needs a trigger (timeout) and a recovery policy anyway.",
            "Avoidance (banker's algorithm) needs maximum claims up front and is rarely practical.",
            "Coarse locks reduce deadlock risk but kill concurrency; fine locks invert it.",
            "A deadlock is not always visible in a stack trace - threads may simply be parked waiting.",
        ],
        "architecture": [
            "resources: locks, rows, connections",
            "owners: resource -> thread holding it",
            "waiters: thread -> resources it wants",
            "wait-for graph: thread -> thread, an edge per blocked request",
            "detector: cycle search, run on timeout or periodically",
        ],
        "worked_example": (
            "T1 holds A and wants B; T2 holds B and wants A. The owner map is {A: T1, B: T2}, so the "
            "wait-for graph has T1 -> T2 and T2 -> T1 - a cycle, deadlock. If T2 wants nothing, the "
            "graph is just T1 -> T2: T1 waits but nobody waits on T1, so progress is possible once T2 "
            "releases B. If both threads acquire in the global order A then B, the second one blocks "
            "on A instead of holding B, and the graph stays acyclic - circular wait was broken."
        ),
        "skeleton": """def wait_for_graph(holds, waits):
    # holds: thread -> resources it owns
    # waits: thread -> resources it wants
    ...

def has_cycle(graph):
    # TODO: DFS with a grey/black colouring
    ...

holds = {"T1": ["A"], "T2": ["B"]}
waits = {"T1": ["B"], "T2": ["A"]}
graph = wait_for_graph(holds, waits)
print("wait-for:", graph)
print("deadlock:", has_cycle(graph))
""",
        "implementation": """def wait_for_graph(holds, waits):
    owner = {resource: task for task, resources in holds.items() for resource in resources}
    graph = {}
    for task, wanted in waits.items():
        targets = [owner[resource] for resource in wanted if resource in owner]
        if targets:
            graph[task] = sorted(targets)
    return graph


def has_cycle(graph):
    GREY, BLACK = 1, 2
    colour = {}

    def visit(node):
        colour[node] = GREY
        for nxt in graph.get(node, []):
            if colour.get(nxt) == GREY:
                return True
            if colour.get(nxt) != BLACK and visit(nxt):
                return True
        colour[node] = BLACK
        return False

    return any(colour.get(node) is None and visit(node) for node in graph)


holds = {"T1": ["A"], "T2": ["B"]}
waits = {"T1": ["B"], "T2": ["A"]}
graph = wait_for_graph(holds, waits)
print("wait-for:", graph)
print("deadlock:", has_cycle(graph))

one_way = wait_for_graph(holds, {"T1": ["B"], "T2": []})
print("wait-for:", one_way)
print("deadlock:", has_cycle(one_way))

ordered = wait_for_graph({"T1": ["A"], "T2": []}, {"T1": ["B"], "T2": ["A"]})
print("wait-for:", ordered)
print("deadlock:", has_cycle(ordered))""",
        "line_notes": [
            "The owner map inverts holds: a resource is owned by exactly one thread, which is the mutual exclusion assumption.",
            "Only owned resources create an edge - waiting for a free resource is not a wait-for relationship.",
            "sorted(targets) makes the graph's adjacency deterministic for printing.",
            "Grey means 'on the current DFS path'; a back edge to grey is the cycle, which is exactly a deadlock.",
            "Black means fully explored and safe - skipping it prevents exponential re-walks.",
            "The outer any() starts a DFS from every unvisited node, because the graph may be disconnected.",
            "The third scenario shows that even with a wait edge T2 -> T1, no cycle means no deadlock.",
        ],
        "expected_output": """wait-for: {'T1': ['T2'], 'T2': ['T1']}
deadlock: True
wait-for: {'T1': ['T2']}
deadlock: False
wait-for: {'T2': ['T1']}
deadlock: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service hangs: two requests stop responding and no exception is logged. Take a stack "
            "dump of every thread - two of them are blocked inside acquire, each holding a lock the "
            "other wants. Build the wait-for graph from the dump: Thread A holds the coach lock and "
            "wants the DB lock; Thread B holds the DB lock and wants the coach lock - a cycle. "
            "Diagnose before fixing: identify the two acquisition sites and their order. Then fix by "
            "imposing one global order, or by narrowing one critical section so it does not hold a "
            "lock while acquiring another. Restart, reproduce under load, and re-dump to confirm the "
            "cycle is gone. Never conclude 'it is just slow' from a hang without a thread dump: a "
            "deadlock has no timer to save it."
        ),
        "followups": [
            {
                "q": "Which of the four conditions is easiest to break, and why?",
                "a": "Circular wait, because it needs only a consistent global order on lock acquisition: if every thread takes A before B, a cycle cannot form. Mutual exclusion is often inherent in the resource, hold-and-wait is hard to remove without dropping progress, and no preemption is a policy decision. That is why lock ordering is the standard fix.",
            },
            {
                "q": "How does a timeout help, and what does it cost?",
                "a": "A timeout converts an indefinite hang into a failed acquire you can retry or report, which breaks no-preemption in practice by giving up. The cost: the operation may have partially completed, so retries need idempotency or a rollback, and a timeout that is too short causes spurious failures under load.",
            },
            {
                "q": "Deadlock vs livelock vs starvation?",
                "a": "Deadlock: nothing progresses because of a wait cycle. Livelock: threads keep changing state in response to each other but do no useful work - both retry forever. Starvation: progress happens globally but one thread never gets scheduled or gets the lock. Only deadlock is a cycle in the wait-for graph; the others need fairness or backoff.",
            },
            {
                "q": "Can a single lock deadlock?",
                "a": "Not with plain acquire/release by one thread - a cycle needs at least two waiters on two resources. But a non-reentrant lock acquired twice by the same thread self-deadlocks, which is a one-node cycle. That is why RLock exists, and why 'I only use one lock' is not automatically safe.",
            },
            {
                "q": "How do databases handle deadlocks?",
                "a": "They detect the cycle in the lock manager's wait-for graph and abort one transaction with a deadlock error, letting it retry. Applications must treat that error as retryable. Consistent row access order and short transactions reduce the frequency. SQLite is different: it is not row-locking, and a write transaction that waits too long surfaces 'database is locked'.",
            },
        ],
        "spoken_answer": (
            "A deadlock is a cycle of threads each waiting for a resource another holds. The four "
            "Coffman conditions - mutual exclusion, hold-and-wait, no preemption and circular wait - "
            "must all hold; break one and it cannot happen. In practice circular wait is the easiest "
            "to break with a global lock order, and timeouts are the pragmatic fallback that turn a "
            "hang into a retry. For detection I build the wait-for graph from owners and waiters: an "
            "edge from each thread to the owner of what it wants, and a cycle is the deadlock. DFS "
            "with grey and black colours finds it in O(V+E). In my project, the run and seed locks in "
            "the API routes are single locks, so they cannot deadlock with each other unless someone "
            "nests them; the SQLite write lock is the realistic contention point, which is why the "
            "pipeline commits in batches instead of holding one long transaction."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py has _run_lock around the _run_state mutation, and app/coach/routes.py has _seed_lock around seeding. Why can these two locks not deadlock as written?",
                "a": "Deadlock needs a cycle, and each critical section acquires only one lock - a single lock acquired once cannot form a cycle. The risk appears only if one section ever acquires the other while holding its own. The discipline to preserve is exactly that: never nest them, or if you must, define one order and document it.",
            },
            {
                "q": "The seeding code in app/coach/routes.py checks out_of_sync() again inside the lock. Why is that double check the point of the lock?",
                "a": "The first check is an unlocked fast path; two requests can both pass it. Inside the lock the second check means only one of them actually seeds - the classic double-checked locking pattern. Without the recheck, both would seed and one would hit duplicate inserts. The lock's real job is making 'check then act' atomic, which is also why it is held only around that block and not the whole request.",
            },
            {
                "q": "The deep_topics SQL lesson says the pipeline started committing every 100 jobs because scoring blocked dashboard approvals with 'database is locked'. How does that relate to the four conditions?",
                "a": "SQLite's write lock is mutual exclusion and hold-and-wait: one long write transaction holds the database while the dashboard waits. There is no circular wait, so it is contention, not a classic deadlock - but the symptom (waiting forever) is the same. Batched commits release the resource periodically, which is the same instinct as narrowing a critical section to prevent lock cycles.",
            },
            {
                "q": "app/server.py runs the HTTP server on a daemon thread. Does that create a join-cycle risk?",
                "a": "No: the server thread is never joined in a cycle; daemon=True means it does not block interpreter exit. The classic deadlock would be two threads each joining the other - impossible here because only one thread is started and the main thread controls it. If you add a shutdown path that joins from the server thread itself, that is where a self-join deadlock would appear.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a third thread T3 that waits for a resource "
            "held by T2, and predict whether the deadlock verdict changes. Then remove the cycle by "
            "giving T2 the A-then-B order and re-run."
        ),
        "common_errors": [
            "Expecting a stack trace to point at a deadlock",
            "Acquiring two locks in different orders in different code paths",
            "Holding a lock while doing I/O or waiting on another thread",
            "Treating a timeout as a complete fix without idempotent retries",
            "Checking only one direction of the wait relation",
        ],
        "modifications": [
            "Add a resource with two owners and show why the owner map must be one-to-one.",
            "Use Kahn's algorithm instead of DFS to detect the cycle and print the leftover nodes.",
            "Simulate two threads with threading.Lock and reproduce the hang under a timeout.",
            "Add a global lock-order rule and prove the graph stays acyclic.",
        ],
        "challenge": (
            "Write a lock-order checker: given every lock acquisition site with its stack of held "
            "locks, build the order graph and report any cycle as a potential deadlock."
        ),
        "interview": [
            {"q": "What are the four conditions for deadlock, and how do you break one?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Detect a deadlock from thread dumps.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Deadlock vs livelock vs starvation.", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
}
