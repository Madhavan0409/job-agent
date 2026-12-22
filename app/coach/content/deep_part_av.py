"""Deep-topic blueprints, batch AV: CS fundamentals.

Six hand-written entries for the cs_fundamentals track - arrays, linked
lists, stacks and queues, binary search, sorting and binary search trees.
Each entry follows the deep-topic format: mechanism, trade-offs, a runnable
example with its exact output, a debugging case, five answered follow-ups, a
spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "cs-arrays": {
        "depth": "full",
        "intro": (
            "In one sentence: an array is one contiguous block of memory, so indexing is "
            "pointer arithmetic in O(1) while inserting in the middle shifts everything after "
            "it - and a dynamic array hides that shifting behind amortised O(1) append. This "
            "lesson goes past 'lists are fast': the doubling argument, the copy cost, cache "
            "locality, a real capacity bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A fixed-size array maps index i to address base + i * element_size, so access is "
            "one multiply and one add. A dynamic array (Python list, Java ArrayList, C++ "
            "vector) wraps a fixed buffer plus a size and a capacity: it writes into the "
            "buffer while there is room and reallocates a larger buffer (usually doubling) "
            "when full, copying the old elements once."
        ),
        "why": (
            "The index arithmetic is why arrays are the default sequence: O(1) random access, "
            "no per-element pointer, and contiguous memory that the CPU prefetches. The "
            "amortised argument is why they are also the default for building: with doubling, "
            "the copies before a resize total 1 + 2 + 4 + ... + n/2 < n, so n appends do O(n) "
            "copy work in total - O(1) on average - even though one append can be O(n). "
            "Knowing when the average hides a spike is exactly what latency-sensitive "
            "interviews probe."
        ),
        "where": [
            "Lookup tables and byte buffers",
            "Dynamic arrays backing Python lists, JSON arrays and dataframe columns",
            "Prefix sums over metrics for O(1) range queries",
            "Matrix rows and image pixels",
            "Sliding windows over a list",
        ],
        "how": [
            "Indexing: address = base + i * width - one multiply and one add, O(1).",
            "Search: with no order, compare every element, O(n); if sorted, binary search is O(log n).",
            "Append: if size < capacity, write at size; otherwise allocate double, copy, then write.",
            "Amortised cost: doubling makes total copy work over n appends O(n), so O(1) per append.",
            "Insert or delete in the middle: shift the tail by one, O(n) writes.",
            "Delete at the end: O(1) - the buffer and the size just shrink by one.",
        ],
        "tradeoffs": [
            "Doubling wastes up to half the buffer; a gentler factor such as CPython's ~1.125x wastes less but copies more often.",
            "Contiguous layout is cache friendly for iteration, but reallocation can invalidate references and iterators into the buffer.",
            "Fixed arrays are compact and predictable; dynamic arrays trade memory slack for flexible size.",
            "Append at the end is O(1) amortised; insert at the front is O(n) because the whole tail moves.",
            "A linked list inserts in O(1) given a node but loses random access and locality.",
            "A sorted array makes search O(log n) but insertion O(n); an unsorted array is the opposite.",
        ],
        "architecture": [
            "dynamic array = buffer pointer + size (used slots) + capacity (allocated slots)",
            "append: size < capacity ? write : grow (allocate 2x, copy, free old, then write)",
            "index: bounds check -> base + i * width",
            "middle insert: grow if needed -> shift [index, size) right -> write -> size += 1",
            "prefix sums: preprocess O(n) -> range sum O(1) as p[r] - p[l]",
        ],
        "worked_example": (
            "Nine appends into a doubling array resize at sizes 1, 2, 4 and 8, copying "
            "1 + 2 + 4 + 8 = 15 elements for nine stores, and leave capacity at 16: the total copy "
            "work stayed linear in n. Inserting 99 at index 0 shifts all nine stored elements "
            "right, which is why front insertion is O(n). In the final line values[3] is one "
            "address computation, while `40 in values` compares four elements and `41 in values` "
            "compares all five: indexing and search have different complexity in the same array."
        ),
        "skeleton": """class DynamicArray:
    def __init__(self):
        self.data = [None]
        self.size = 0
        self.capacity = 1

    def append(self, value):
        # TODO: grow when full, then write at self.size
        ...

    def __getitem__(self, index):
        # TODO: bounds check, then return the slot
        ...

    def insert(self, index, value):
        # TODO: make room, shift right, write
        ...


array = DynamicArray()
for value in range(9):
    array.append(value)
# TODO: print the contents, the size and the capacity
# TODO: insert at the front and print again
""",
        "implementation": """class DynamicArray:
    def __init__(self):
        self.data = [None]
        self.size = 0
        self.capacity = 1
        self.copied = 0

    def append(self, value):
        if self.size == self.capacity:
            self.capacity *= 2
            self.data.extend([None] * (self.capacity - len(self.data)))
            self.copied += self.size
        self.data[self.size] = value
        self.size += 1

    def __getitem__(self, index):
        if not 0 <= index < self.size:
            raise IndexError(index)
        return self.data[index]

    def insert(self, index, value):
        self.append(None)                    # make room: O(1) amortised
        for i in range(self.size - 1, index, -1):
            self.data[i] = self.data[i - 1]   # shift right: O(n)
        self.data[index] = value


array = DynamicArray()
for value in range(9):
    array.append(value)
print([array[i] for i in range(9)])
print("size:", array.size, "capacity:", array.capacity, "copied:", array.copied)

array.insert(0, 99)
print([array[i] for i in range(array.size)])

values = [10, 20, 30, 40, 50]
print(values[3], 40 in values, 41 in values)""",
        "line_notes": [
            "`self.data[self.size] = value` writes one past the last element: size is the count and also the next free index.",
            "`self.capacity *= 2` happens before the copy, but the copy source is the old buffer whose length still equals the old capacity.",
            "`extend` keeps the already stored elements; rebuilding with `[None] * capacity` would drop them.",
            "`self.copied += self.size` counts exactly the elements moved by resizes - the numerator of the amortised argument.",
            "`insert` reuses append to grow, then shifts from the back so no element is overwritten.",
            "`__getitem__` raises IndexError instead of returning None: a silent None hides bugs.",
        ],
        "expected_output": """[0, 1, 2, 3, 4, 5, 6, 7, 8]
size: 9 capacity: 16 copied: 15
[99, 0, 1, 2, 3, 4, 5, 6, 7, 8]
40 True False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A batch buffer grew by one slot per append (`self.capacity += 1`) and a job got "
            "slower as the batch grew. Each append still wrote one element, but it also copied "
            "the whole buffer: n appends cost n(n-1)/2 copies, O(n^2). Diagnose by printing the "
            "copy counter at two input sizes - doubling n quadruples the copies - before "
            "touching the code. Fix: geometric growth. A second bug in the same method: "
            "`extend([None] * self.capacity)` instead of `capacity - len(self.data)` makes the "
            "buffer larger than the declared capacity, and the waste compounds at every resize. "
            "Check the invariant len(data) == capacity after each grow."
        ),
        "followups": [
            {
                "q": "Why is append called amortised O(1) if one append can copy the whole array?",
                "a": "Because the expensive appends are rare. With doubling, n appends perform fewer than 2n copies in total, so the average per append is constant. Amortised is a statement about a sequence, not about any single call: the worst case for one call stays O(n), which matters for latency spikes and real-time systems.",
            },
            {
                "q": "Why does inserting at index 0 cost O(n) when indexing is O(1)?",
                "a": "Indexing only computes an address. Insertion must preserve contiguity: every element from the index to the end moves one slot right, so the work is proportional to n - index. A linked list trades that shift for pointer chasing, which is O(1) given the node but O(n) to find it.",
            },
            {
                "q": "If a linked list inserts in O(1) given a node, why is it usually slower in practice?",
                "a": "Cache locality. Iterating an array streams contiguous cache lines with hardware prefetching; a linked list follows pointers to scattered heap objects, so most steps can be a cache miss. Big-O hides the constants that dominate on modern CPUs. Python makes it worse: each node object carries a reference count and a type pointer.",
            },
            {
                "q": "What growth factor should a dynamic array use?",
                "a": "Any factor greater than 1 gives amortised O(1); the constants differ. Doubling performs the fewest copies but can waste up to half the memory. CPython grows by roughly 1.125x to limit waste, Java ArrayList uses 1.5x. The right choice depends on whether memory or copy time dominates the workload.",
            },
            {
                "q": "When would you preallocate instead of appending?",
                "a": "When the final size is known or cheaply bounded: `[0] * n` and fill by index avoids resizes and copies entirely. It is common in numeric code and in reusable buffers where you reset a size counter instead of allocating again. The cost is committing the memory up front.",
            },
        ],
        "spoken_answer": (
            "An array is contiguous memory, so indexing is base plus i times width - O(1) - and "
            "iteration is cache friendly. A dynamic array adds size and capacity and doubles when "
            "full; the copies over n appends sum to less than 2n, so append is amortised O(1) even "
            "though one append can be O(n). The weak operations are the ones that break "
            "contiguity: insert or delete in the middle is O(n) because the tail shifts. Compared "
            "with a linked list, arrays win on access and locality and lose on splicing. In "
            "practice I preallocate when the size is known and otherwise rely on doubling, and I "
            "check the copy count when something gets slower as data grows."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's DynamicArray doubles with `self.capacity *= 2` and extends data by `capacity - len(data)`. What does the second part prevent?",
                "a": "Reallocating as `[None] * capacity` would throw away every stored element. Extending only the difference keeps the old values and restores the invariant len(data) == capacity that the rest of the class relies on.",
            },
            {
                "q": "app/coach/content/dsa.py's prefix-sum implementation starts `out = [0]` and appends `out[-1] + value`. Why does the leading zero make range_sum(p, l, r) = p[r] - p[l] work without special cases?",
                "a": "With p[i] = sum of the first i elements, the range [l, r) is p[r] - p[l]. The leading zero is p[0] = 0, so a range starting at index 0 needs no branch. Without it every formula becomes an off-by-one and the empty prefix is not representable.",
            },
            {
                "q": "app/coach/content/coding.py's sliding-window-maximum exercise uses a deque rather than a list. Which array operation forces that choice?",
                "a": "Expiring the front index: `queue.popleft()` is O(1) on a deque, while `list.pop(0)` shifts the rest of the window. The deque also pops dominated values from the back, so both ends are hot and a list would be O(n) on one of them.",
            },
            {
                "q": "app/cli.py's cmd_report ends with `latest = reports[-1]` after globbing daily reports. What is the cost of that negative index?",
                "a": "O(1): Python adds len(list) to the index and does one lookup. It is not a scan from the end - only the last element is read - which is why taking the latest report this way is fine even for many files.",
            },
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key from discovered_jobs. What does that have in common with a prefix sum?",
                "a": "Both do the minimum work the consumer needs: the report reads three columns instead of whole rows, and a prefix sum answers a range query with one subtraction instead of re-summing the slice. Materialising more than you use is the same waste in both cases, whether it is columns or elements.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the growth factor to 1.5 and print "
            "the copy counter for nine appends; explain the difference. Finally, predict the "
            "capacity after 17 appends before running it."
        ),
        "common_errors": [
            "Assuming append is always O(1) rather than amortised",
            "Growing the capacity by one instead of geometrically",
            "Forgetting that middle insertion shifts the tail",
            "Rebuilding the buffer with [None] * capacity and losing stored values",
            "Using a list as a queue because it 'works'",
        ],
        "modifications": [
            "Grow by 1.5x instead of 2x and compare the copy counts.",
            "Add pop() with a shrink policy (halve when size is below a quarter) and explain why shrinking late avoids thrashing.",
            "Replace the insert shift loop with slice assignment `self.data[index:index] = [value]` and check the output still matches.",
            "Time a sum over a Python list versus a hand-built linked list of the same size with time.perf_counter.",
        ],
        "challenge": (
            "Implement a fixed-capacity ring buffer with append, popleft and indexing, state the "
            "complexity of each operation, and decide when a ring buffer beats a deque."
        ),
        "interview": [
            {"q": "Why is Python list append O(1) amortised?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Array versus linked list: when is each faster?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you implement a dynamic array from scratch?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-linked-list": {
        "depth": "full",
        "intro": (
            "In one sentence: a linked list stores each element in a node that points to the "
            "next, so access is O(n) pointer-chasing while splicing is O(1) once you already hold "
            "the node. This lesson covers singly versus doubly linked lists, reversal, cycle "
            "detection, the LRU-cache motivation and the bug where a local variable does not "
            "update the caller's list."
        ),
        "what": (
            "A sequence of nodes, each holding a value and a reference to the next node (and the "
            "previous one in a doubly linked list), plus a head pointer. There is no index "
            "arithmetic: reaching element i means following i links. The structure trades random "
            "access for cheap local rewiring."
        ),
        "why": (
            "It is the structure that gives O(1) insert and remove given a node reference, which "
            "is why it backs LRU caches, hash-table chains, free lists and deques. It also teaches "
            "pointer discipline: the order of assignments in a rewiring is the entire correctness "
            "argument. And it is the standard interview ground for reverse, merge, cycle "
            "detection, the middle node and the LRU design."
        ),
        "where": [
            "LRU cache: hash map plus a doubly linked list",
            "Hash table bucket chains for collision resolution",
            "Queue and deque internals",
            "Free lists and memory allocators",
            "Adjacency lists and undo stacks",
        ],
        "how": [
            "Node = value + next ( + prev ). The head points at the first node, the tail's next is None.",
            "Traverse: follow next until None - O(n) time, O(1) space.",
            "Prepend: new.next = head, then head = new - O(1).",
            "Insert or remove given a node: rewire its neighbours - O(1), but removal needs the predecessor unless the list is doubly linked.",
            "Reverse: walk once, redirecting each next at the previous node; keep the old next before overwriting it.",
            "Cycle detection: Floyd's slow (one step) and fast (two steps) pointers meet inside a cycle.",
            "Middle: slow one step, fast two steps; when fast ends, slow is at the middle.",
        ],
        "tradeoffs": [
            "O(1) splicing versus O(n) access: arrays win most workloads.",
            "Pointer chasing is cache-hostile: every node can be a cache miss, so a list can be slower even for iteration.",
            "Per-node overhead: one pointer per element plus allocator metadata - a Python node object is far heavier than an int slot in a list.",
            "Singly linked saves memory but cannot remove a node without its predecessor; doubly linked adds a pointer and buys O(1) removal and backward iteration.",
            "Cycles are possible and need detection; an array cannot have them.",
            "Concurrent splicing needs locking, while an array can be partitioned by index without pointer races.",
        ],
        "architecture": [
            "Node { value, next } or Node { value, prev, next }",
            "head -> node -> node -> ... -> None",
            "reverse: previous = None; while head: save next, point head.next at previous, advance",
            "LRU: dict key -> node; move to front on get/put; evict the tail",
            "cycle: slow/fast pointers; entry point by resetting one pointer to head",
        ],
        "worked_example": (
            "build([1, 2, 3, 4]) walks the input in reverse so each new node points at the "
            "previous head, giving 1 -> 2 -> 3 -> 4. reverse walks it once: after the first "
            "iteration node 1 points at None and previous is 1; after the last, previous is 4 and "
            "node 1 points at None, so to_list prints [4, 3, 2, 1]. For the three-node list whose "
            "last next points back at the first, Floyd's pointers first meet after the slow one "
            "entered the cycle; for [1, 2] the fast pointer reaches None and the answer is False."
        ),
        "skeleton": """class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next


def build(values):
    # TODO: prepend in reverse order
    ...


def to_list(head):
    # TODO: walk and collect the values
    ...


def reverse(head):
    # TODO: redirect each next at the previous node
    ...


def has_cycle(head):
    # TODO: Floyd's slow and fast pointers
    ...
""",
        "implementation": """class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next


def build(values):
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
    previous = None
    while head:
        head.next, previous, head = previous, head, head.next
    return previous


def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False


head = build([1, 2, 3, 4])
print(to_list(head))
print(to_list(reverse(head)))

looped = build([1, 2, 3])
looped.next.next.next = looped          # 3 points back at 1
print(has_cycle(looped), has_cycle(build([1, 2])))""",
        "line_notes": [
            "`build` walks `reversed(values)` so the head ends up as the first value: prepending reverses the input.",
            "`head.next, previous, head = previous, head, head.next` evaluates the right side first: the old next is read before it is overwritten.",
            "Splitting that tuple assignment into separate statements in the wrong order loses the rest of the list - the classic bug.",
            "`has_cycle` compares `slow is fast`: identity, not equality; two nodes with equal values are not a cycle.",
            "`to_list` materialises a list, while the repo's mentor implementation yields: same order, different memory.",
        ],
        "expected_output": """[1, 2, 3, 4]
[4, 3, 2, 1]
True False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Reversing a list with `head = head.next` written before saving `head.next` loses the "
            "tail: after one iteration the rest is unreachable. Diagnose by printing the list "
            "after every iteration, or draw three nodes labelled prev/current/next. The invariant "
            "to check: before each iteration, `previous` is the reversed prefix and `head` is the "
            "unreversed suffix. Tuple assignment preserves the old values; separate statements "
            "need a temporary. A second classic: removing a node without updating the "
            "predecessor, so the removed node stays reachable. And in Python, forgetting that "
            "`head` is a local name - reassigning it inside a function does not change the "
            "caller's head, so the function must return the new one."
        ),
        "followups": [
            {
                "q": "Why does `head.next, previous, head = previous, head, head.next` work?",
                "a": "Python evaluates the whole right side first, then assigns left to right. The old head.next is read before head.next is overwritten. Written as three separate statements in the wrong order, you need an explicit `nxt = head.next` temporary.",
            },
            {
                "q": "How do you remove a node from a singly linked list without its predecessor?",
                "a": "You cannot in O(1) - the predecessor's next must be rewired. The trick of copying the next node's value into this node and deleting the next node works only when the node is not the tail and no external references to the next node matter. A doubly linked list removes in O(1) given the node.",
            },
            {
                "q": "Why does an LRU cache use a doubly linked list rather than a singly linked one?",
                "a": "Eviction removes the tail and every get moves a node to the front. A singly linked list cannot remove the tail or move an arbitrary node in O(1) without its predecessor. A dict from key to node plus a doubly linked list gives O(1) get, put and evict - exactly what the LRU exercise in app/coach/content/coding.py describes.",
            },
            {
                "q": "How do you find the middle of a list in one pass?",
                "a": "Slow pointer one step, fast pointer two steps. When fast reaches the end, slow is at the middle. For even length slow lands on the second middle; adjust the start or the stopping condition depending on which middle you want.",
            },
            {
                "q": "How do you detect a cycle and then find its start?",
                "a": "Floyd's two pointers detect the meeting point. Reset one pointer to head and advance both one step at a time; they meet at the cycle entry. The proof is that the distance from head to the entry equals the distance from the meeting point to the entry, modulo the cycle length.",
            },
        ],
        "spoken_answer": (
            "A linked list is nodes plus next pointers, with a head. Access is O(n) because there "
            "is no index arithmetic, but given a node, insertion and removal are O(1) - O(1) "
            "removal needs a doubly linked list or the predecessor. Reversal is one pass with "
            "three pointers: save next, point current at previous, advance. Cycle detection is "
            "Floyd's slow and fast pointers. The practical caveat is locality: following "
            "pointers can miss the cache on every node, so arrays often beat lists even for "
            "iteration. The killer app is the LRU cache - a dict for lookup plus a doubly linked "
            "list for ordering and O(1) eviction. In interviews I always ask which operations "
            "the structure must make O(1) before choosing it."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py's LRU cache exercise says to use OrderedDict or a dictionary plus a doubly linked list. Why does the list version need both structures?",
                "a": "The dict gives O(1) lookup from key to node; the list gives O(1) order updates (move to front) and eviction (pop the tail). Neither alone works: a list alone is O(n) lookup, a dict alone has no order. OrderedDict packages exactly that pair.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's `to_list` yields values instead of building a list. What does that change?",
                "a": "It returns a generator: O(1) memory and lazy traversal, but single use. Building a list is O(n) memory and re-iterable. For a linked list the walk is O(n) time either way; only the memory profile changes.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's reverse relies on `head.next, previous, head = previous, head, head.next`. Why is the right side evaluated as a unit?",
                "a": "The right side is computed before any assignment, so head.next still refers to the old next node. If `head.next = previous` ran first as a separate statement, the old next would be gone and the rest of the list unreachable.",
            },
            {
                "q": "app/coach/content/extended.py's cs-linked-list summary says pointer chasing hurts cache locality. What does that mean for a benchmark?",
                "a": "Iterating nodes follows pointers to scattered heap objects, so each step can miss the cache, while an array streams contiguous memory. The linked list can lose even though both are O(n). Benchmark with realistic sizes and report the machine, because the gap depends on the cache hierarchy.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then call to_list(head) twice in a row on the original "
            "list and explain why both calls print the same thing even though the function "
            "reassigns head internally. Finally write remove(head, value) that returns the new "
            "head and test removing the first, a middle and the last element."
        ),
        "common_errors": [
            "Losing the rest of the list by overwriting next before saving it",
            "Forgetting to return the new head after reversal",
            "Assuming reassigning head inside a function updates the caller",
            "Comparing node values instead of identity in cycle detection",
            "Removing a node without fixing the predecessor's next",
        ],
        "modifications": [
            "Add a tail pointer and make append O(1).",
            "Convert to a doubly linked list and add O(1) remove(node).",
            "Implement merge of two sorted linked lists.",
            "Add find_middle with slow/fast pointers and test odd and even lengths.",
        ],
        "challenge": (
            "Implement an LRU cache from scratch with a dict plus a doubly linked list (get, put, "
            "eviction), compare it with the OrderedDict version in app/coach/content/coding.py, "
            "and argue why every operation is O(1)."
        ),
        "interview": [
            {"q": "Reverse a linked list iteratively and recursively.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Detect a cycle and find its entry point.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Design an LRU cache with O(1) operations.", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-stack-queue": {
        "depth": "full",
        "intro": (
            "In one sentence: a stack adds and removes at the same end (LIFO) while a queue adds "
            "at the back and removes from the front (FIFO), and the structure you pick decides "
            "whether the hot operation is O(1) or O(n). This lesson shows both with real code, "
            "the list-as-queue trap, the deque fix, and where each structure appears in this "
            "repository."
        ),
        "what": (
            "A stack is a LIFO collection: push and pop at one end. A queue is FIFO: enqueue at "
            "the back, dequeue at the front. A deque (double-ended queue) supports both ends in "
            "O(1) and can implement either. In Python a list is a fine stack but a bad queue; "
            "collections.deque is the right queue."
        ),
        "why": (
            "They are the two simplest restricted structures, and the restriction is the point: a "
            "stack encodes 'the most recent unfinished thing' (recursion, parsing, undo), a queue "
            "encodes 'fair, level by level' (BFS, scheduling, buffering). The pop(0) trap is also "
            "one of the most common performance bugs in Python code - an O(n) operation hiding "
            "behind a one-character change."
        ),
        "where": [
            "Bracket matching and expression parsing (stack)",
            "The function call stack and recursion (stack)",
            "BFS frontiers and task queues (queue)",
            "Sliding-window maximum (deque)",
            "Undo history (stack)",
            "Print and job queues (queue)",
        ],
        "how": [
            "Stack: append and pop at the end of a list - both O(1) amortised.",
            "Queue: deque.append at the back, deque.popleft at the front - both O(1).",
            "list.pop(0) shifts every remaining element: O(n) per pop, O(n^2) to drain.",
            "Balanced brackets: push openers; on a closer pop and compare; end with an empty stack.",
            "BFS: popleft from the front, append neighbours at the back - the queue is the frontier.",
            "Monotonic deque: keep indices with decreasing values for sliding-window maximum.",
        ],
        "tradeoffs": [
            "list versus deque: lists are faster for random access and iteration; deques are the only sane queue.",
            "deque random access in the middle is O(n) (block walk), list is O(1): choose by which end is hot.",
            "A stack is simpler and cheaper than a queue - one end - but its order is the opposite of fair.",
            "Unbounded queues hide overload; bounded queues apply backpressure but block producers.",
            "Recursion is a stack you do not manage - and cannot inspect when it overflows.",
            "Two stacks implement a queue with amortised O(1) operations but a worst-case O(n) pop.",
        ],
        "architecture": [
            "stack: [ ... , top ] - push and pop at the end",
            "queue: front [ ... ] back - popleft at the front, append at the back",
            "deque: a doubly linked list of fixed-size blocks - O(1) at both ends",
            "bracket matcher: stack of openers + a closer-to-opener map",
            "BFS: queue frontier + visited set",
        ],
        "worked_example": (
            "balanced('{[()]}') pushes {, [ and ( and each closer pops the matching opener, ending "
            "empty: True. balanced('(]') pops '(' against ']': False immediately. balanced('((') "
            "never closes and ends with a non-empty stack: False. The deque starts as ['job-1', "
            "'job-2']; appending gives ['job-1', 'job-2', 'job-3'], popleft returns 'job-1' and "
            "leaves ['job-2', 'job-3']. Draining a four-element list with pop(0) shifts "
            "3 + 2 + 1 + 0 = 6 elements, while a deque moves none."
        ),
        "skeleton": """from collections import deque


def balanced(text):
    # TODO: push openers, pop and compare on closers,
    # and return whether the stack ends empty
    ...


queue = deque()
# TODO: enqueue two jobs, dequeue one, show what remains

items = list(range(1000))
# TODO: drain with pop(0), count the shifts
""",
        "implementation": """from collections import deque


def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for char in text:
        if char in "([{":
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False
    return not stack


print(balanced("{[()]}"), balanced("(]"), balanced("(("))

queue = deque(["job-1", "job-2"])
queue.append("job-3")
print(queue.popleft(), list(queue))

items = ["a", "b", "c", "d"]
shifts = 0
while items:
    items.pop(0)              # every remaining element moves left
    shifts += len(items)
print("list shifts:", shifts)

dq = deque(["a", "b", "c", "d"])
drained = [dq.popleft() for _ in range(len(dq))]   # O(1) per removal
print("drained:", drained)""",
        "line_notes": [
            "`pairs` maps closers to openers, so one lookup checks the pair instead of a chain of ifs.",
            "`stack.pop()` runs only after `not stack` is checked: short-circuit evaluation prevents an IndexError.",
            "`return not stack` treats leftover openers as unbalanced - an empty stack is the success condition.",
            "`deque.popleft()` is O(1); the list loop's shift counter shows why: every pop moves the tail.",
            "The list as a stack is fine because both push and pop touch the end, where nothing shifts.",
        ],
        "expected_output": """True False False
job-1 ['job-2', 'job-3']
list shifts: 6
drained: ['a', 'b', 'c', 'd']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A log pipeline used `buffer = []` with `buffer.pop(0)` in a loop. Small inputs "
            "passed; on 50,000 lines it took minutes. Profile first: cProfile shows the time inside "
            "list.pop, not in parsing. The fix is one line: deque plus popleft. A subtler bug: a "
            "bracket matcher that only compares counts, so '(]' passes - compare the pair, not "
            "just the balance. And a stack-based parser that reads tokens from the end without "
            "reversing them produces mirrored results; print the stack after each token to see it."
        ),
        "followups": [
            {
                "q": "Why is a Python list a good stack but a bad queue?",
                "a": "Both stack operations touch the end, where a list is O(1). Queue removal touches the front, where a list must shift every remaining element: O(n). deque gives O(1) at both ends.",
            },
            {
                "q": "Implement a queue with two stacks - what is the complexity?",
                "a": "Push onto in_stack. On pop, if out_stack is empty, move every element from in to out (reversing the order), then pop. Each element moves at most twice, so it is amortised O(1), with a single O(n) worst-case pop.",
            },
            {
                "q": "What is a monotonic stack used for?",
                "a": "Next greater element, daily temperatures, largest rectangle in a histogram. Keep indices whose values are increasing (or decreasing); when a new value arrives, pop everything it dominates. Each index is pushed and popped once, so the total is O(n).",
            },
            {
                "q": "When is recursion preferable to an explicit stack?",
                "a": "When the nesting is natural and shallow - tree traversals, parsers - recursion is clearer. Use an explicit stack when depth depends on input (and can overflow), when you need to pause or resume, or when you want to inspect the state.",
            },
            {
                "q": "Why does a deque support O(1) at both ends but O(n) in the middle?",
                "a": "CPython's deque is a doubly linked list of fixed-size blocks: the ends touch the first and last blocks, while the middle requires walking blocks. A list is the opposite: O(1) index, O(n) front operations.",
            },
        ],
        "spoken_answer": (
            "A stack is LIFO and a queue is FIFO. In Python a list is a perfect stack - append and "
            "pop at the end are O(1) - but a terrible queue, because pop(0) shifts everything: "
            "draining n elements is O(n squared). collections.deque fixes that with O(1) at both "
            "ends. The two structures are the backbone of parsing, recursion, BFS and scheduling, "
            "and the deque doubles as the monotonic structure for sliding-window problems. The "
            "classic interview traps are the pop(0) queue, a bracket matcher that compares counts "
            "instead of pairs, and forgetting that the queue in BFS is what makes it "
            "level-by-level. In my own code I check which end of a sequence is hot before choosing "
            "the container."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py implements `balanced` with a list for the stack but `deque` for the queue. Justify each choice.",
                "a": "The stack only appends and pops at the end, so a list is O(1) and cheap. The queue removes from the front, where a list is O(n), so deque is required. Same file, two structures, chosen by which end is hot.",
            },
            {
                "q": "app/coach/content/coding.py's sliding-window maximum keeps indices in a deque. Why store indices instead of values?",
                "a": "Indices let you expire entries: when queue[0] <= i - k the index has left the window. With values you could not tell which occurrence expired. The deque also keeps values decreasing, so the front is always the current maximum.",
            },
            {
                "q": "app/coach/content/advanced_dsa.py's topological sort uses a deque for the zero-indegree frontier. Why is a queue natural for Kahn's algorithm?",
                "a": "Any order of ready nodes is a valid topological order, and FIFO discovery order gives a level-by-level one. It also makes cycle detection easy: if the output length is less than the number of nodes, some nodes never reached indegree zero, so there is a cycle.",
            },
            {
                "q": "app/coach/content/advanced_dsa.py's Dijkstra uses heapq rather than a deque. What does that say about FIFO versus priority queues?",
                "a": "BFS with a deque is correct only when every edge has the same cost: discovery order equals distance order. Dijkstra must pop the minimum tentative distance, which is a heap's job. A deque would finalise a node too early whenever weights differ.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then replace the deque with a plain list in the queue "
            "section (append and pop(0)) and confirm the output is identical - the difference is "
            "cost, not behaviour. Finally add a max_depth counter to `balanced` to see how deep "
            "the stack gets."
        ),
        "common_errors": [
            "Using list.pop(0) as a queue dequeue",
            "Popping an empty stack without checking",
            "Comparing only counts of brackets, so '(]' passes",
            "Using a stack where BFS needs a queue",
            "Assuming recursion never overflows because the logic is correct",
        ],
        "modifications": [
            "Implement a queue with two stacks and print the cost of each pop.",
            "Add a min_stack that returns the minimum in O(1) without removing anything.",
            "Implement BFS on a small graph with the deque and print the levels.",
            "Make `balanced` report the index of the first mismatch.",
        ],
        "challenge": (
            "Implement the monotonic deque for sliding-window maximum and prove that each index "
            "enters and leaves the deque at most once, giving O(n)."
        ),
        "interview": [
            {"q": "Implement a queue with two stacks.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is list.pop(0) slow and what do you use instead?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Design a stack that supports getMin in O(1).", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-binary-search": {
        "depth": "full",
        "intro": (
            "In one sentence: binary search halves a sorted (or monotonic) search space on every "
            "step, so it is O(log n) - but the details are in the invariant: get the boundaries "
            "wrong and it loops forever or misses the answer. This lesson shows exact search, "
            "lower bound, predicate search and the off-by-one bugs that make it infamous."
        ),
        "what": (
            "A search over a totally ordered array, or more generally over a monotonic predicate, "
            "that discards half the candidates per comparison. Two common shapes: the inclusive "
            "interval [low, high] with `while low <= high`, and the half-open interval [low, high) "
            "with `while low < high`."
        ),
        "why": (
            "log2(1e9) is 30: a billion candidates in 30 comparisons. It is also the skeleton of "
            "'first value that satisfies X' problems (ship capacity, minimum speed, kth element) "
            "where no array is given but the predicate is monotonic. And it is notoriously easy "
            "to write wrong - the invariant is the real content, not the idea."
        ),
        "where": [
            "Searching sorted arrays and B-tree pages inside a database",
            "git bisect and debugging by bisection",
            "Rate limiting: first timestamp inside the window",
            "Allocation problems: minimum capacity, kth smallest",
            "Version rollback: first bad commit",
        ],
        "how": [
            "State the invariant: the answer is inside [low, high] (or [low, high)).",
            "Compute mid, compare, and move the boundary past mid: low = mid + 1 or high = mid - 1 in the inclusive form.",
            "Half-open lower bound: if a[mid] < target then low = mid + 1 else high = mid; the answer is low.",
            "Termination: every branch must strictly shrink the interval.",
            "For a monotonic predicate, replace the comparison with predicate(mid).",
            "Never write high = mid in the inclusive form - the interval can stay unchanged.",
        ],
        "tradeoffs": [
            "Sorted precondition: O(n log n) sort once versus O(n) linear search - only worth it for many queries or already-sorted data.",
            "Inclusive versus half-open: inclusive is intuitive; half-open composes better (lower_bound returns the insertion point) and has fewer off-by-ones.",
            "Random access: binary search on an array is O(log n) probes but each can be a cache miss; a linear scan can beat it for small arrays.",
            "Branch misses: the branchy version can lose to branchless variants for small n; interpolation helps on uniform data.",
            "Hash maps give O(1) exact lookup but no order: binary search wins for ranges, nearest and prefix queries.",
        ],
        "architecture": [
            "sorted array -> low/high -> mid -> compare -> discard half -> repeat",
            "monotonic predicate f: False ... False True ... True -> find the first True",
            "lower_bound: first index with a[i] >= target",
            "invariant: the answer stays inside the current interval; terminate when it is empty",
        ],
        "worked_example": (
            "On [1, 3, 5, 7, 9, 11], searching 7 probes mid 2 (value 5 < 7), then [3, 5] with mid 4 "
            "(value 9 > 7), then [3, 3] with mid 3 (value 7): three probes for six elements. "
            "Searching 8 follows the same path until the interval is empty: -1. lower_bound(8) "
            "returns 4, the insertion point; lower_bound(12) returns 6, one past the end. For the "
            "predicate x*x >= 50 the answer is 8: 7*7 = 49 fails while 8*8 = 64 passes."
        ),
        "skeleton": """def binary_search(items, target):
    low, high = 0, len(items) - 1
    while ???:
        mid = (low + high) // 2
        # TODO: compare and move one boundary past mid
    return -1


def lower_bound(items, target):
    low, high = 0, len(items)          # half-open
    while ???:
        mid = (low + high) // 2
        # TODO: keep mid when it may be the answer
    return low


# TODO: reuse the lower_bound loop with a monotonic predicate
""",
        "implementation": """def binary_search(items, target):
    low, high = 0, len(items) - 1        # inclusive bounds
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def lower_bound(items, target):
    low, high = 0, len(items)            # half-open [low, high)
    while low < high:
        mid = (low + high) // 2
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid                  # mid may be the answer: keep it
    return low


data = [1, 3, 5, 7, 9, 11]
print(binary_search(data, 7), binary_search(data, 8))
print(lower_bound(data, 7), lower_bound(data, 8), lower_bound(data, 12))
print(lower_bound(data, -1), lower_bound(data, 0))


def square_at_least(x):
    return x * x >= 50


low, high = 0, 100
while low < high:
    mid = (low + high) // 2
    if square_at_least(mid):
        high = mid
    else:
        low = mid + 1
print(low, low * low)""",
        "line_notes": [
            "`while low <= high` plus `low = mid + 1` / `high = mid - 1` keeps the interval strictly shrinking.",
            "`mid = (low + high) // 2` overflows in fixed-width languages; `low + (high - low) // 2` is the portable form (Python ints do not overflow).",
            "`lower_bound` uses `high = mid`, not `mid - 1`, because mid itself may be the answer.",
            "`lower_bound` returns `low == high`: the insertion point, even when the value is absent.",
            "The predicate loop is the same code with `square_at_least(mid)` in place of a comparison.",
        ],
        "expected_output": """3 -1
3 4 6
0 0
8 64""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The classic infinite loop: `while low < high: mid = (low + high) // 2; if a[mid] < "
            "target: low = mid else: high = mid - 1`. When low == mid the interval does not "
            "shrink. Diagnose by printing (low, high, mid) each iteration and asserting that "
            "high - low decreases. Second bug: `high = len(items)` in the inclusive form, which "
            "probes past the end. Third: returning mid when equal but forgetting the -1 path. "
            "Fourth: running it on unsorted data, which silently returns a wrong index - the "
            "property test is `result == -1 or a[result] == target` plus a sortedness check. Fix "
            "the invariant, not the symptoms."
        ),
        "followups": [
            {
                "q": "Why use the half-open interval [low, high)?",
                "a": "It removes the <= versus < special case: high is exclusive, so high = mid is always safe, the loop ends when low == high, and low is both the answer and the insertion point. The inclusive form needs mid +/- 1 and is easier to get wrong at the boundaries.",
            },
            {
                "q": "How does binary search find the first true of a monotonic predicate?",
                "a": "Treat False as 'go right' and True as 'this might be the first, keep it': if predicate(mid) then high = mid else low = mid + 1. The invariant is that the first True is in [low, high]. The same code solves minimum capacity, kth smallest and allocation problems.",
            },
            {
                "q": "When is binary search not the right tool?",
                "a": "Unsorted data for a single query (sorting costs more than a scan), tiny arrays where constants and cache misses dominate, or exact lookup where a hash map is O(1). It also needs random access - binary search on a linked list is O(n) just to reach mid.",
            },
            {
                "q": "Why can binary search be slow in practice despite O(log n)?",
                "a": "Each probe is a random memory access, so cache misses dominate for large arrays, and branches mispredict. Options: cache-friendly layouts (Eytzinger order), branchless variants, interpolation for uniform data, or a linear scan for small n.",
            },
            {
                "q": "How do you test a binary search implementation?",
                "a": "Property tests against a reference: for random sorted arrays and targets, assert result == -1 or a[result] == target, and that lower_bound equals the first index >= target. Include duplicates, the empty array, one element, and targets below and above everything. Add a loop-count bound to catch non-termination.",
            },
        ],
        "spoken_answer": (
            "Binary search maintains an interval that is guaranteed to contain the answer and "
            "halves it per probe, so it is O(log n). There are two idioms: inclusive with "
            "low <= high and mid +/- 1, or half-open with low < high and high = mid. The half-open "
            "one generalises to lower_bound - the first index where the predicate becomes true - "
            "which is the form that solves 'minimum capacity' and other answer-space problems. "
            "The bugs are always boundary bugs: an interval that does not shrink, an off-by-one "
            "probe past the end, or unsorted input. I verify it with property tests against a "
            "reference and a bound on the iteration count. In practice cache misses make it "
            "slower than the logarithm suggests on large arrays."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's cs-binary-search uses the inclusive form `while low <= high` with `high = mid - 1`. Why would `high = mid` be wrong there?",
                "a": "With mid = (low + high) // 2, when low == high mid equals low, so `high = mid` leaves the interval unchanged and the loop never terminates. The -1 guarantees progress. In the half-open form `high = mid` is correct precisely because mid < high there.",
            },
            {
                "q": "app/coach/content/extended.py's cs-binary-search summary recommends 'a half-open interval [lo, hi) to avoid off-by-one errors'. What is the catch when searching a list of length n?",
                "a": "hi must start at n, not n - 1, and items[hi] is never probed. Starting at n - 1 silently excludes the last element. The half-open form is only simpler if you commit to the exclusive upper bound everywhere.",
            },
            {
                "q": "app/coach/content/coding.py's kth-largest exercise is solved with heapq.nlargest. When would binary search on the value range beat the heap?",
                "a": "When the value range is bounded and you need streaming with tiny memory, or when k is close to n and a size-k heap is wasteful. Binary search on the answer also works when you cannot materialise all the values. For typical small k the heap is simpler and faster.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then break lower_bound on purpose by writing "
            "`high = mid - 1` and find an input where it returns the wrong insertion point. "
            "Finally add a probe counter and compare the probes for n = 6 and n = 1000."
        ),
        "common_errors": [
            "An interval that does not strictly shrink (infinite loop)",
            "high = len(items) with an inclusive loop (index error)",
            "Mixing the inclusive and half-open idioms in one function",
            "Searching unsorted data and trusting the result",
            "Returning mid for equality but forgetting the not-found path",
        ],
        "modifications": [
            "Return the first and last occurrence of a duplicate value.",
            "Implement 'minimum ship capacity' with the predicate form.",
            "Compare probes for binary search versus a linear scan on small arrays.",
            "Use bisect_left and bisect_right from the standard library and match your outputs.",
        ],
        "challenge": (
            "Given a rotated sorted array with duplicates, find a target in O(log n) average time "
            "and state the worst case honestly."
        ),
        "interview": [
            {"q": "Find the first and last position of a target in a sorted array.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the kth smallest element in a sorted matrix?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can binary search be O(n) on a linked list?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-sorting": {
        "depth": "full",
        "intro": (
            "In one sentence: comparison sorts cannot beat O(n log n), but the constant, "
            "stability, memory and worst case differ so much that 'which sort' is a real "
            "engineering decision - Python's Timsort is a stable hybrid with a great best case, "
            "while a naive quicksort is O(n^2) on already-sorted input. This lesson shows merge "
            "sort, quicksort, stability and the step counts that prove the difference."
        ),
        "what": (
            "A sorting algorithm rearranges elements into order. Comparison sorts learn only from "
            "pairwise comparisons, which gives the n log n lower bound (log2(n!) comparisons are "
            "needed to distinguish n! orders). Non-comparison sorts (counting, radix) exploit "
            "bounded keys. What matters: time (best, average, worst), extra space, stability "
            "(equal keys keep input order) and adaptivity (Timsort exploits existing runs)."
        ),
        "why": (
            "Sorting is the preprocessing step for binary search, merge joins, deduplication and "
            "interval sweeps. Stability matters whenever you sort by several keys or ties carry "
            "meaning. The worst case matters for adversarial or already-sorted input. And merge "
            "sort's recurrence is the standard example of divide-and-conquer analysis."
        ),
        "where": [
            "Database ORDER BY and merge joins",
            "Deduplication and grouping",
            "Interval scheduling by end time",
            "Top-k via partial sort (heapq.nlargest)",
            "Python's sorted for stable multi-key ordering",
        ],
        "how": [
            "Merge sort: split in half, sort each, merge two runs with two pointers - always O(n log n), stable, O(n) extra.",
            "Merge tie-break: take from the left on `<=` to keep stability.",
            "Quicksort: pick a pivot, partition into smaller and larger, recurse - average O(n log n), worst O(n^2), in-place, unstable.",
            "Pivot choice decides the worst case: the first element is O(n^2) on sorted input; median-of-three or random reduces the chance.",
            "Insertion sort is O(n^2) but fast on small or nearly sorted arrays - which is why hybrid sorts switch to it for small runs.",
            "Timsort detects runs, extends them and merges - O(n) best, O(n log n) worst, stable.",
        ],
        "tradeoffs": [
            "Merge sort: guaranteed O(n log n) and stable, but O(n) extra memory; excellent for linked lists (merge is O(1) space there) and external sorting.",
            "Quicksort: in-place and cache friendly, usually fastest in practice, but O(n^2) worst and unstable.",
            "Heapsort: in-place O(n log n) worst, but poor locality and unstable.",
            "Timsort: stable, adaptive O(n) on runs, O(n) worst extra - the default in Python and for Java objects.",
            "Counting/radix: O(n + k) for small integer keys, no comparisons, useless for arbitrary objects.",
            "Stability costs memory or comparisons; skip it only when ties are indistinguishable.",
        ],
        "architecture": [
            "comparison sort -> decision tree -> n! leaves -> height >= log2(n!) = O(n log n)",
            "merge sort: split -> recurse -> merge (two pointers, O(n)) -> T(n) = 2T(n/2) + O(n)",
            "quicksort: pivot -> partition -> recurse; cost depends on pivot balance",
            "Timsort: find a run -> extend it -> merge runs according to a stack invariant",
        ],
        "worked_example": (
            "merge_sort on the four records sorts by the whole tuple, so names decide: ada, bob, "
            "cy, dan. sorted(key=score) keeps input order among equal scores because Timsort is "
            "stable: bob before dan (both 80), ada before cy (both 90). Negating the key reverses "
            "the score order but keeps stability inside equal scores. quick_sort([5, 3, 8, 1]) "
            "takes pivot 5: [3, 1] + [5] + [8] gives [1, 3, 5, 8]. Counting comparisons on "
            "range(8) gives 7 + 6 + ... + 1 = 28 - the O(n^2) shape - while a balanced-ish input "
            "needs 10."
        ),
        "skeleton": """def merge_sort(items):
    # TODO: split, recurse, merge with two pointers
    ...


def quick_sort(items):
    # TODO: pivot, partition, recurse
    ...


def quick_steps(items):
    # TODO: count comparisons to expose the worst case
    ...


records = [("bob", 80), ("ada", 90), ("dan", 80), ("cy", 90)]
# TODO: sort by tuple, by score, by -score
# TODO: compare quick_steps on sorted vs shuffled input
""",
        "implementation": """def merge_sort(items):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left, right = merge_sort(items[:mid]), merge_sort(items[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:       # <= keeps equal keys in input order
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]


def quick_sort(items):
    if len(items) <= 1:
        return items
    pivot, rest = items[0], items[1:]
    smaller = [x for x in rest if x <= pivot]
    larger = [x for x in rest if x > pivot]
    return quick_sort(smaller) + [pivot] + quick_sort(larger)


def quick_steps(items):
    if len(items) <= 1:
        return 0
    pivot, rest = items[0], items[1:]
    smaller = [x for x in rest if x <= pivot]
    larger = [x for x in rest if x > pivot]
    return len(rest) + quick_steps(smaller) + quick_steps(larger)


records = [("bob", 80), ("ada", 90), ("dan", 80), ("cy", 90)]
print(merge_sort(records))
print(sorted(records, key=lambda r: r[1]))
print(sorted(records, key=lambda r: -r[1]))
print(quick_sort([5, 3, 8, 1]))
print(quick_sort([]) == [])
print(merge_sort([3, 1, 2]) == [1, 2, 3])
print(sorted([3, 1, 2]))
print("sorted input steps:", quick_steps(list(range(8))))
print("balanced-ish steps:", quick_steps([4, 2, 6, 1, 3, 5, 7]))""",
        "line_notes": [
            "`left[i] <= right[j]` takes the left on ties: equal keys keep their relative order - stability.",
            "`out + left[i:] + right[j:]` appends the leftovers; one side is always empty.",
            "`pivot, rest = items[0], items[1:]` makes the first element the pivot - simple, and the worst case on sorted input.",
            "The list comprehensions partition in O(n) per level but allocate two new lists per call.",
            "`quick_steps` counts len(rest) comparisons per call - the cost model behind the O(n^2) demonstration.",
        ],
        "expected_output": """[('ada', 90), ('bob', 80), ('cy', 90), ('dan', 80)]
[('bob', 80), ('dan', 80), ('ada', 90), ('cy', 90)]
[('ada', 90), ('cy', 90), ('bob', 80), ('dan', 80)]
[1, 3, 5, 8]
True
True
[1, 2, 3]
sorted input steps: 28
balanced-ish steps: 10""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A pipeline sorted records by score, then by name, and got names alphabetical but "
            "scores scrambled. The cause: sorting by score first and name second with a "
            "non-stable sort - or with a stable sort but the keys in the wrong order. Stable "
            "sorts compose when you sort the least significant key first. Diagnose by checking a "
            "tie group: is the secondary order preserved? Second classic: `list.sort()` returns "
            "None, so `records = records.sort()` sets records to None. Third: sorting mixed "
            "types raises TypeError in Python 3 - fix with an explicit key. Fourth: assuming "
            "quicksort is always faster; on sorted input with a first-element pivot it is "
            "quadratic - count comparisons to prove it."
        ),
        "followups": [
            {
                "q": "Why is comparison sorting lower-bounded by O(n log n)?",
                "a": "A comparison sort's behaviour is a binary decision tree: each input permutation must reach a distinct leaf, so n! leaves need height at least log2(n!) = Theta(n log n). Non-comparison sorts avoid the bound by exploiting key structure instead.",
            },
            {
                "q": "What does stability mean and when does it matter?",
                "a": "Equal keys keep their input relative order. It matters when sorting by one key after another (sort by score, then by name) or when ties carry meaning. Timsort and merge sort are stable; quicksort and heapsort are not.",
            },
            {
                "q": "Why is Timsort the default in Python?",
                "a": "Real data is often partially ordered: Timsort detects ascending and descending runs and merges them, giving O(n) on sorted input and O(n log n) worst case, stable, with good constants. It is a hybrid of merge sort and insertion sort.",
            },
            {
                "q": "When is quicksort the right choice?",
                "a": "When memory is tight (in-place), locality matters, and you can mitigate the worst case (random or median pivot). It is usually the fastest generic in-place comparison sort; std::sort is introsort, which falls back to heapsort if quicksort recurses too deeply.",
            },
            {
                "q": "How do you sort a huge file that does not fit in memory?",
                "a": "External merge sort: read chunks that fit, sort each in memory, write runs to disk, then k-way merge the runs with a heap. The merge is I/O-bound, so the design is about sequential reads and writes and buffer sizes, not the in-memory sort.",
            },
        ],
        "spoken_answer": (
            "Comparison sorting is bounded by n log n because the decision tree must distinguish "
            "n factorial orders. Merge sort achieves the bound in every case and is stable, at the "
            "cost of O(n) extra memory. Quicksort is usually faster in practice - in-place, cache "
            "friendly - but it is unstable and O(n squared) in the worst case, which a bad pivot "
            "choice makes likely on sorted input. Python uses Timsort: a stable hybrid that "
            "exploits runs, so it is O(n) on nearly sorted data. Stability is the property I "
            "reach for when sorting by multiple keys, and for huge data I would use an external "
            "merge sort. I always ask about the data before choosing: size, order, duplicates and "
            "memory."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py's merge sort takes `left[i] <= right[j]` with the comment 'keeps it stable'. What would `<` change?",
                "a": "On ties it would take from the right half first, reversing the relative order of equal keys across halves - the sort would no longer be stable. The output is still sorted, so only a test with distinguishable equal keys catches it.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's cs-sorting quick_sort picks items[0] as pivot and builds two lists. Which two properties does it lose compared with merge sort?",
                "a": "Stability (the partitions mix equal keys) and the guaranteed bound: a first-element pivot is O(n^2) on sorted input. It gains average-case speed and simple partition code, but as written it is not in-place either - it allocates two lists per call.",
            },
            {
                "q": "app/api/routes.py sorts applications with `values.sort(key=lambda rec: -(rec.score.total_score if rec.score else 0))`. Why negate the score instead of using reverse=True?",
                "a": "With a negated key the sort stays stable in input order for equal scores; reverse=True would also reverse the order of ties. Python's sort is stable, so the key should encode exactly the desired order.",
            },
            {
                "q": "app/coach/content/coding.py's kth-largest exercise uses heapq.nlargest(k, nums)[-1]. When is that better than sorting?",
                "a": "nlargest is O(n log k) time and O(k) memory, versus O(n log n) and O(n) for a full sort. For small k on large input it wins; for k close to n the sort is simpler and faster.",
            },
            {
                "q": "app/coach/content/advanced_dsa.py's Dijkstra pushes tentative distances into a heap. What heap property does it rely on?",
                "a": "heappop returns the minimum, so the next finalised node is the closest unsettled one. The stale-entry check discards outdated pushes - a heap is lazy and does not decrease keys in place.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the quicksort pivot to items[len(items) // 2] "
            "and re-run quick_steps on the sorted input; explain the new count. Finally, sort the "
            "records by score with a stable sort and by name, in that order, and check the tie "
            "order."
        ),
        "common_errors": [
            "Assuming quicksort is always faster than merge sort",
            "Using a non-stable sort for multi-key ordering",
            "records = records.sort() instead of records.sort()",
            "Comparing mixed types without a key",
            "Forgetting the leftover run when merging"
        ],
        "modifications": [
            "Implement in-place quicksort with Lomuto partition and compare step counts.",
            "Add a stability test with records whose keys tie.",
            "Replace merge sort with insertion sort for runs smaller than 8 and benchmark.",
            "Implement counting sort for scores 0-100 and compare with Timsort."
        ],
        "challenge": (
            "Given a stream of numbers and a window size k, keep the k largest in order with a "
            "heap and argue the O(n log k) bound; then do it with a sorted list and compare."
        ),
        "interview": [
            {"q": "Why is comparison sorting O(n log n) at best?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which sort is stable and when does it matter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Sort 10 GB of records with 8 GB of RAM.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-bst": {
        "depth": "full",
        "intro": (
            "In one sentence: a binary search tree stores keys so that every left descendant is "
            "smaller and every right descendant larger, making search, insert and delete "
            "O(height) - O(log n) only when balanced and O(n) when degenerate. This lesson shows "
            "the invariant, in-order traversal, the degenerate case, and why self-balancing "
            "trees exist."
        ),
        "what": (
            "A binary tree with the BST invariant: for every node, all keys in the left subtree "
            "are smaller and all keys in the right subtree larger. Operations follow one "
            "root-to-leaf path: compare, go left or right. In-order traversal visits keys in "
            "sorted order."
        ),
        "why": (
            "It maintains sorted order under insertion and deletion - something a sorted array "
            "cannot do cheaply (O(n) insert) and a hash table cannot do at all. Height decides "
            "the cost, so the real engineering is keeping it small: AVL, red-black, B-trees. It "
            "is also the canonical recursion and pointer exercise, and the basis for ordered "
            "maps, range queries and database indexes."
        ),
        "where": [
            "Ordered maps and sets (std::map, Java TreeMap)",
            "Database indexes: B-trees are multi-way search trees",
            "Range queries and nearest-neighbour search",
            "Autocomplete and prefix structures (tries are a variant)",
            "Interval trees and file-system metadata",
        ],
        "how": [
            "Invariant: left subtree < node < right subtree, recursively.",
            "Search: compare at each node, go left or right, stop at None or equal - O(h).",
            "Insert: same walk, attach the new leaf at the empty child - O(h).",
            "In-order traversal: left, node, right - yields sorted keys.",
            "Delete: leaf -> remove; one child -> splice; two children -> copy the successor (minimum of the right subtree), then delete it.",
            "Height h ranges from log n (balanced) to n (sorted insertion).",
        ],
        "tradeoffs": [
            "O(h) versus hash O(1) average: a BST keeps order (ranges, successor, sorted iteration), a hash map does not.",
            "An unbalanced BST is as bad as a linked list; balancing adds rotation logic and constants.",
            "AVL: stricter balance, faster reads, more rotations on writes; red-black: fewer rotations, slightly taller.",
            "Arrays: binary search O(log n) read but O(n) insert; a BST is O(h) for both.",
            "B-trees: fewer levels, ideal for disk; binary trees: simpler in memory.",
            "Recursive operations are elegant but use O(h) stack - a degenerate tree can overflow.",
        ],
        "architecture": [
            "Node { key, left, right } ( + parent / color / height in variants)",
            "invariant: for every node, max(left) < key < min(right)",
            "search path: one root-to-leaf walk",
            "in-order: left -> node -> right",
            "balance: rotations restore height after insert and delete",
        ],
        "worked_example": (
            "Inserting 8, 3, 10, 1, 6, 14, 13 gives in-order [1, 3, 6, 8, 10, 13, 14] - sorted, "
            "because in-order is the invariant's payoff. Height is 4 (8 -> 10 -> 14 -> 13). "
            "contains(6) walks 8, 3, 6: three comparisons, returning (True, 3); contains(7) walks "
            "8, 3, 6 and falls off, returning (False, 3). Inserting 1..7 in order builds a right "
            "chain: height 7 for 7 keys, and contains(7) needs 7 comparisons - the same as "
            "scanning a list. A balanced tree with 7 keys has height 3."
        ),
        "skeleton": """class Node:
    def __init__(self, value):
        self.value, self.left, self.right = value, None, None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, value):
        # TODO: walk down and attach a leaf
        ...

    def contains(self, value):
        # TODO: walk down, count comparisons
        ...

    def inorder(self):
        # TODO: left, node, right - sorted output
        ...
""",
        "implementation": """class Node:
    def __init__(self, value):
        self.value, self.left, self.right = value, None, None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, value):
        self.root = self._insert(self.root, value)

    def _insert(self, node, value):
        if node is None:
            return Node(value)
        if value < node.value:
            node.left = self._insert(node.left, value)
        elif value > node.value:
            node.right = self._insert(node.right, value)
        return node

    def contains(self, value):
        node, steps = self.root, 0
        while node:
            steps += 1
            if value == node.value:
                return True, steps
            node = node.left if value < node.value else node.right
        return False, steps

    def inorder(self):
        out, stack, node = [], [], self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append(node.value)
            node = node.right
        return out

    def height(self):
        def walk(node):
            if node is None:
                return 0
            return 1 + max(walk(node.left), walk(node.right))
        return walk(self.root)


balanced = BST()
for value in [8, 3, 10, 1, 6, 14, 13]:
    balanced.insert(value)
print(balanced.inorder())
print("height:", balanced.height())
print("find 6:", balanced.contains(6))
print("find 7:", balanced.contains(7))

degenerate = BST()
for value in range(1, 8):
    degenerate.insert(value)
print(degenerate.inorder())
print("degenerate height:", degenerate.height())
print("find 7:", degenerate.contains(7))""",
        "line_notes": [
            "`_insert` returns the (possibly new) subtree root; assigning `node.left = ...` is what links the new leaf.",
            "Duplicates are ignored by `elif value > node.value`: equal keys keep the first copy.",
            "`contains` is iterative - O(1) stack space; a recursive version is O(h) frames.",
            "`inorder` uses an explicit stack: same order as recursion, no recursion limit.",
            "`height` returns node count, not edges: empty is 0, one node is 1.",
        ],
        "expected_output": """[1, 3, 6, 8, 10, 13, 14]
height: 4
find 6: (True, 3)
find 7: (False, 3)
[1, 2, 3, 4, 5, 6, 7]
degenerate height: 7
find 7: (True, 7)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A range query returned wrong results on a tree built by inserting sorted ids. The "
            "tree was a chain of height n, so the query was O(n) and a recursive walk hit "
            "Python's recursion limit. Diagnose: print the height every 100 inserts - it grows "
            "linearly - and confirm the in-order sequence is sorted. Fixes: shuffle the input, use "
            "random priorities (a treap), or a balanced tree. Second bug: validating a BST by "
            "checking only parent-child pairs - that accepts a node whose grandparent violates the "
            "range. Validate with (min, max) bounds passed down, or check that the in-order "
            "sequence is strictly increasing. Third: deleting a two-child node by copying the "
            "successor but forgetting to delete the successor from the right subtree, which "
            "duplicates keys."
        ),
        "followups": [
            {
                "q": "Why is BST search O(h) and not O(log n)?",
                "a": "Each comparison descends one level, so the cost is the height. h is log n only when balanced; inserting sorted keys makes h = n. The bound is on height, and balancing is what decides height.",
            },
            {
                "q": "How do you validate a BST?",
                "a": "Not with parent-child comparisons alone: pass down allowed (low, high) bounds and check every node, or do an in-order traversal and assert it is strictly increasing. Both are O(n); the in-order check is easier to reason about.",
            },
            {
                "q": "Why does in-order traversal return sorted keys?",
                "a": "By the invariant, everything in the left subtree is smaller and everything in the right is larger; visiting left, node, right yields ascending order. It is the induction proof of the BST property.",
            },
            {
                "q": "What is the difference between a BST and a heap?",
                "a": "A BST orders left < node < right and supports search and sorted iteration; a heap only guarantees parent <= children and supports O(1) min with O(log n) push/pop. A heap is a complete tree stored in an array; a BST is not.",
            },
            {
                "q": "When would you use a hash map instead?",
                "a": "For exact-key lookup with no ordering needs: average O(1), simpler, no balancing. Use a BST when you need ranges, successor/predecessor, sorted iteration, or worst-case O(log n) guarantees from a balanced tree.",
            },
        ],
        "spoken_answer": (
            "A BST keeps the invariant that everything left of a node is smaller and everything "
            "right is larger, so search, insert and delete follow one path and cost O(height). "
            "In-order traversal gives sorted keys - that is the invariant paying off. The catch "
            "is height: insert sorted data and the tree is a linked list with O(n) operations, so "
            "real systems use balanced variants - AVL or red-black - or multi-way B-trees for "
            "disk. Compared with a hash map we lose O(1) average lookup but gain order: ranges, "
            "successors and sorted iteration. The bugs I watch for are invalid parent-child-only "
            "validation and deleting a two-child node without removing the successor."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's cs-bst stores nodes as tuples `(value, left, right)` and `_insert` returns a new tuple instead of mutating. What does that buy and cost?",
                "a": "Persistence: old trees stay valid, so structural sharing is safe and reasoning is simple. Cost: every insert copies the path, O(h) allocation, versus pointer surgery in a mutable tree. It is the same idea as immutable data structures in functional languages.",
            },
            {
                "q": "In the same file, `contains` is a while loop while `_insert` is recursive. Why is that split reasonable?",
                "a": "Search needs no rebuilding and is the deepest path in a degenerate tree, so iteration avoids recursion limits. Insert must reconstruct the ancestors, so recursion is natural. In a balanced tree both are O(log n); in a chain, search stays safe but insert recursion can overflow.",
            },
            {
                "q": "The same demo prints `tree.root[1][2][0]`. What does that expression mean in the tuple representation?",
                "a": "root is (8, left, right); root[1] is the left subtree rooted at 3; [2] is its right child 6; [0] is the value 6. It is a direct index into the structure - clear for a demo, unreadable in production, which is why real code names fields.",
            },
            {
                "q": "app/coach/content/extended.py's cs-bst summary says a degenerate tree is a linked list at O(n). What is the practical consequence for a database index?",
                "a": "Inserting sorted keys gives height n, so every lookup walks the whole chain - the same as a full scan. That is why databases use balanced multi-way trees (B-trees) that keep height logarithmic regardless of insertion order.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then insert the values in random order and print "
            "the height; compare with the sorted insertion. Finally implement delete(value) and "
            "test the three cases: leaf, one child, two children."
        ),
        "common_errors": [
            "Validating a BST with parent-child comparisons only",
            "Inserting sorted data and expecting O(log n)",
            "Deleting a two-child node without removing the successor",
            "Forgetting that duplicates need a policy",
            "Using a recursive operation on a degenerate tree and overflowing"
        ],
        "modifications": [
            "Add min() and max() by walking left and right.",
            "Implement delete with the three cases and print in-order before and after.",
            "Add a range(low, high) query using in-order traversal with pruning.",
            "Shuffle the insertion order and compare heights across ten runs.",
        ],
        "challenge": (
            "Implement a treap: a BST by key with a random heap priority, and show that the "
            "expected height is O(log n) regardless of insertion order."
        ),
        "interview": [
            {"q": "Validate a binary search tree.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a BST degenerate and how do you prevent it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "BST versus hash map: when do you choose each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
