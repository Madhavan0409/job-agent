"""Deep-topic batch AM: dsa, advanced_dsa and cs_fundamentals.

Each blueprint follows the schema in ``deep_topics.py``: full depth, a
mechanism, trade-offs, a runnable standard-library implementation with its
exact expected output, a debugging case, five answered follow-ups, a spoken
answer and project drills grounded in this repository's real files.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # dsa-complexity-invariants
    # ------------------------------------------------------------------
    "dsa-complexity-invariants": {
        "depth": "full",
        "intro": (
            "In one sentence: Big-O tells you how the work grows with input size, and a loop "
            "invariant tells you why the loop is correct - this lesson proves both on the same "
            "prefix-sum code, then measures the difference between O(n*k) and O(n)."
        ),
        "what": (
            "Big-O is an asymptotic bound on the dominant operation as the input grows; it drops "
            "constants and lower-order terms. A loop invariant is an assertion that is true before "
            "the loop, preserved by every iteration, and true at termination - together with "
            "termination it implies the postcondition."
        ),
        "why": (
            "Without complexity you cannot predict a timeout or choose between two correct "
            "solutions; without an invariant you cannot argue that a loop is right, and a loop that "
            "looks right can be off by one. Interviews usually test both implicitly: 'what is the "
            "complexity' and 'why does this work'."
        ),
        "where": [
            "Code review of a hot loop",
            "Prefix sums and range queries",
            "Sliding windows and two pointers",
            "Binary search boundaries",
            "Accumulators in reports and scoring code",
        ],
        "how": [
            "Write the postcondition first: what must be true when the loop ends.",
            "Choose the invariant: the partial result equals the result on the processed prefix, P[i] == sum(a[:i]).",
            "Base case: before the first iteration i=0 and P[0]=0 equals the sum of the empty prefix.",
            "Preservation: the body appends P[i-1] + a[i-1], which is exactly sum(a[:i]).",
            "Termination: i advances by one per iteration, so at i=n the invariant is the postcondition.",
            "Count the dominant operation per iteration, multiply by the iterations, and sum nested loops.",
            "Separate worst, average and amortized cases, and count auxiliary space too.",
        ],
        "tradeoffs": [
            "Asymptotics vs constants: O(n^2) with a tiny constant can beat O(n log n) for small n - measure before switching.",
            "Time vs space: prefix sums make range queries O(1) but cost O(n) memory.",
            "Worst case vs average: a hash map is O(1) average and O(n) worst case.",
            "Amortized vs per operation: list.append is O(1) amortized with an occasional O(n) resize.",
            "Checking an invariant costs time: re-summing the prefix to verify it turns an O(n) loop into O(n^2).",
            "Correctness vs speed: assertions can be stripped with python -O, so do not put side effects in them.",
        ],
        "architecture": [
            "contract: precondition -> loop -> invariant -> termination -> postcondition",
            "cost model: count the dominant operation, not every bytecode",
            "evidence: operation counter first, wall-clock timing only after the growth is understood",
            "regression: assert the invariant and the postcondition in tests, not only in the loop",
        ],
        "worked_example": (
            "For n=200 and k=20 the naive window sum performs (200-20+1)*20 = 3620 additions; the "
            "prefix version performs 200 additions to build the array plus 181 subtractions = 381. "
            "The answer is identical and the gap grows linearly with k. The checked prefix sum "
            "performs 1+2+...+200 = 20100 additions: the verification itself is quadratic, which is "
            "why invariants are argued on paper and only spot-checked in code."
        ),
        "skeleton": """def prefix_sums(values):
    out = [0]
    for value in values:
        # TODO: append the running total
        # invariant: out[-1] == sum of the values processed so far
        ...
    return out


def window_naive(values, k):
    # TODO: sum each window separately
    ...


def window_prefix(values, k):
    # TODO: build the prefix array once, then use two entries per window
    ...
""",
        "implementation": """def prefix_sums(values, steps):
    out = [0]
    for value in values:
        steps.append(1)
        out.append(out[-1] + value)  # invariant: out[-1] == sum(values[:len(out) - 1])
    return out


def checked_prefix_sums(values, steps):
    out = [0]
    for i, value in enumerate(values):
        out.append(out[-1] + value)
        for _ in values[: i + 1]:
            steps.append(1)
        assert out[-1] == sum(values[: i + 1]), f"invariant broken at {i}"
    return out


def window_naive(values, k, steps):
    best = None
    for start in range(len(values) - k + 1):
        total = 0
        for value in values[start:start + k]:
            steps.append(1)
            total += value
        if best is None or total > best:
            best = total
    return best


def window_prefix(values, k, steps):
    sums = prefix_sums(values, steps)
    best = None
    for start in range(len(values) - k + 1):
        steps.append(1)
        total = sums[start + k] - sums[start]
        if best is None or total > best:
            best = total
    return best


def buggy_prefix_sums(values):
    out = [0]
    for value in values[:-1]:  # bug: the last value is never added
        out.append(out[-1] + value)
    return out


small = [3, 1, 4, 1, 5]
print("prefix:", prefix_sums(small, []))
print("checked:", checked_prefix_sums(small, []))

n, k = 200, 20
values = [(i * 7) % 11 for i in range(n)]
naive_steps, prefix_steps, check_steps = [], [], []
assert window_naive(values, k, naive_steps) == window_prefix(values, k, prefix_steps)
checked_prefix_sums(values, check_steps)
print("same answer:", True)
print("naive adds:", len(naive_steps))
print("prefix adds:", len(prefix_steps))
print("checked adds:", len(check_steps))

buggy = buggy_prefix_sums(small)
print("buggy:", buggy)
print("stored entries correct:", all(total == sum(small[:i]) for i, total in enumerate(buggy)))
print(f"length: expected {len(small) + 1}, got {len(buggy)}")
""",
        "line_notes": [
            "steps.append(1) is the cost model: one entry per addition, so len(steps) is the operation count.",
            "The comment is the invariant: out[-1] equals the sum of the processed prefix, so after the loop it equals the total.",
            "window_naive rebuilds every window, O(k) per window and O(n*k) overall.",
            "window_prefix pays O(n) once and then O(1) per window.",
            "checked_prefix_sums re-sums the prefix to verify the invariant - correct, but O(n^2): verification is not free.",
            "buggy_prefix_sums stores only correct prefixes, so a pointwise check passes; only the length postcondition exposes the bug.",
        ],
        "expected_output": """prefix: [0, 3, 4, 8, 9, 14]
checked: [0, 3, 4, 8, 9, 14]
same answer: True
naive adds: 3620
prefix adds: 381
checked adds: 20100
buggy: [0, 3, 4, 8, 9]
stored entries correct: True
length: expected 6, got 5""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A range-sum helper returns a wrong total for the last query. Write down the invariant "
            "(out[i] == sum(values[:i])) and the postcondition (len(out) == len(values) + 1) before "
            "touching the code. Print both at the end: every stored entry is correct but the length is "
            "one short, so the loop ran over values[:-1] - an off-by-one in the range, not in the "
            "addition. That is the classic failure mode: an invariant that holds pointwise cannot "
            "detect a missing case; the postcondition can. Fix the range, re-run the failing query and "
            "the empty-input edge case, and add an assertion so it cannot regress."
        ),
        "followups": [
            {
                "q": "Why is Big-O not a measure of seconds?",
                "a": "It describes a growth class and deliberately ignores constants, hardware, language and input distribution. Two O(n log n) sorts can differ by 10x in wall time. Use Big-O to choose the regime, then measure on realistic sizes to choose the implementation.",
            },
            {
                "q": "What is the difference between an invariant and a postcondition?",
                "a": "The invariant holds at every iteration boundary; the postcondition only has to hold at termination. Invariant plus termination implies the postcondition. The buggy prefix sum shows they are not the same statement: the pointwise invariant held while the postcondition on length failed.",
            },
            {
                "q": "What is amortized complexity, and where did we meet it?",
                "a": "The average cost per operation over a sequence, even if one operation is expensive. list.append is O(1) amortized because the occasional resize doubles capacity, so the total copying over n appends is O(n). A deque popleft is O(1) worst case because no shifting happens at all.",
            },
            {
                "q": "How do you derive the complexity of the naive versus the prefix window sum?",
                "a": "Naive: n-k+1 windows, each summing k elements, O(n*k) time and O(1) extra space. Prefix: O(n) to build the array, O(1) per window, so O(n) time and O(n) space. When k is a constant both are O(n); when k grows with n the difference is quadratic vs linear.",
            },
            {
                "q": "When would you still prefer the naive version?",
                "a": "For a one-off query on a small array, when memory is tight, or when k is tiny - the prefix build costs O(n) even if you need one window. Asymptotics decide the regime; constants and allocation decide the small case.",
            },
        ],
        "spoken_answer": (
            "Big-O describes how the dominant operation grows with input size; an invariant describes "
            "what stays true while a loop runs. I prove a loop by stating the postcondition, choosing "
            "an invariant that is true before the loop, showing the body preserves it, and arguing "
            "termination - then the invariant at exit gives the postcondition. For cost, I count the "
            "dominant operation: the naive window sum is O(n*k) because it re-adds each window, while "
            "prefix sums pay O(n) once and answer each window in O(1) with two lookups. I also count "
            "the check itself: verifying the prefix invariant by re-summing is O(n^2), so I argue "
            "invariants on paper and spot-check them in tests. Big-O is not seconds - constants and "
            "hardware matter - so I choose the regime with asymptotics and the implementation with "
            "measurements."
        ),
        "project_drill": [
            {
                "q": "app/coach/skills.py extract_skills loops over canonical skills and aliases with a regex search per alias. What is its complexity?",
                "a": "For S canonical skills, A aliases each and text length n, it is O(S*A*n) character work per call, not O(n): every alias re-scans the whole lowered text. With about 30 skills and 2 aliases it is fine, but the shape matters if the synonym table or the text grows. The invariant is that `found` holds one (canonical, earliest position) pair per matched skill; the final sort by position turns it into document order.",
            },
            {
                "q": "app/coach/skills.py topics_for_skills recomputes \" \".join(lowered_skills) inside the keyword loop. Is that a complexity bug?",
                "a": "It is a constant-factor bug, not a class change: the join is inside the per-topic, per-keyword loop, so it is repeated T*K times instead of once. The overall cost is still O(T*(K + skills*keywords)). Hoisting the join is the right cheap fix, and a reminder that Big-O hides constants that profiling does not.",
            },
            {
                "q": "What invariant does app/coach/schedule.py normalise_schedule enforce before returning?",
                "a": "`seen` guarantees each known block key appears at most once, every block is copied from by_key (so unknown keys are dropped), and each minutes value is clamped to [5, 180]. The final total check - total == sum of block minutes and 120 <= total <= 300 - is the postcondition: if the edited schedule violates it, the function returns the defaults instead of an invalid schedule.",
            },
            {
                "q": "app/coach/mentor_routing.py find_topics loads every topic and scores it. What is the cost, and why is that acceptable here?",
                "a": "O(T*K) scoring over T topics and K subject tokens, plus O(T) to load the table and O(T log T) to sort. The curriculum has a few dozen topics, so the full load is trivial; for a large catalogue the filter should move into SQL instead of loading everything into Python.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set k=1 and k=200 and predict the naive and prefix "
            "operation counts before running. Then break the prefix invariant on purpose (drop one "
            "value) and see which check catches it first - the pointwise one or the length one."
        ),
        "common_errors": [
            "Counting lines instead of operations when deriving Big-O",
            "Ignoring the cost of the invariant check itself",
            "Confusing the invariant with the postcondition",
            "Assuming O(n) always beats O(n^2) at realistic n",
            "Forgetting auxiliary space: the prefix array is O(n)",
        ],
        "modifications": [
            "Replace the prefix array with a running sum for fixed k and compare operation counts.",
            "Make checked_prefix_sums O(n) by carrying the expected sum instead of recomputing it.",
            "Add an assertion on the window maximum: best is the max over all examined windows.",
        ],
        "challenge": (
            "Prove in writing that the monotonic-deque sliding maximum is amortised O(n) (each index "
            "is pushed once and popped once), then confirm it by counting pushes and pops on arrays "
            "with duplicates and on sorted arrays."
        ),
        "interview": [
            {"q": "Prove this loop computes the correct prefix sums.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is an O(n log n) sort preferred over O(n^2) for large inputs?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the space complexity of your solution?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # dsa-queue-deque
    # ------------------------------------------------------------------
    "dsa-queue-deque": {
        "depth": "full",
        "intro": (
            "In one sentence: a queue is FIFO with O(1) ends, a deque adds the second end, and the "
            "choice of container decides both the traversal order and the complexity - this lesson "
            "shows BFS order, the list.pop(0) trap and the monotonic deque behind sliding-window "
            "maximum."
        ),
        "what": (
            "A queue inserts at the back and removes from the front (FIFO). A deque (double-ended "
            "queue) supports O(1) insertion and removal at both ends; Python's collections.deque is a "
            "doubly linked list of fixed-size blocks. BFS uses a queue to visit nodes in discovery "
            "order, and a monotonic deque keeps a sliding window's maximum in amortised O(1) per step."
        ),
        "why": (
            "Order is the algorithm in BFS: level order and shortest unweighted paths depend on FIFO. "
            "And the wrong container silently changes complexity - list.pop(0) shifts every remaining "
            "element, so a BFS on a list is O(V^2) instead of O(V+E). The same deque pattern turns an "
            "O(n*k) window maximum into O(n)."
        ),
        "where": [
            "BFS and level-order traversal",
            "Sliding-window maximum and minimum",
            "Task and job queues",
            "Undo history and recent-items buffers",
            "Scheduler run queues and message queues",
        ],
        "how": [
            "Enqueue with append (right), dequeue with popleft (left); both are O(1) on a deque.",
            "Never index into the middle of a deque in a loop - that is O(n).",
            "BFS: seed the queue, mark visited on enqueue, pop left, push unvisited neighbours.",
            "Sliding-window maximum: store indices, pop the front while expired, pop the back while dominated.",
            "The front is always the maximum; each index enters once and leaves once, so the total is O(n).",
            "deque(maxlen=k) silently drops from the opposite end when full - useful for history, dangerous for data.",
        ],
        "tradeoffs": [
            "deque vs list: O(1) at both ends vs O(1) random access; a deque's middle access is O(n) and a list's front removal is O(n).",
            "Memory: a deque stores block pointers with per-element overhead, but it never shifts elements.",
            "Queue vs stack: FIFO gives shortest unweighted paths, LIFO gives DFS with less memory on wide graphs.",
            "Window maximum: monotonic deque O(n) vs heap O(n log k) with lazy deletion vs re-sorting each window O(n*k).",
            "Bounded vs unbounded: maxlen protects memory but discards silently; an unbounded queue hides backpressure until the process runs out of memory.",
            "Marking visited on enqueue vs dequeue: enqueue is required for correct BFS distances and a smaller queue.",
        ],
        "architecture": [
            "producer -> append right -> [front ... back] -> popleft -> consumer",
            "BFS: frontier queue + visited set + optional distance map",
            "sliding window: deque of indices with strictly decreasing values",
            "bounded buffer: maxlen deque or an explicit full/empty protocol",
        ],
        "worked_example": (
            "For values [1, 3, -1, -3, 5, 3, 6, 7] and k=3 the maxima are [3, 3, 5, 5, 6, 7]. At i=4 "
            "(value 5) the entries for 3, -1 and -3 are dominated and popped from the back, so the "
            "window holds a single index. Over the whole run each index is appended once and popped at "
            "most once: O(n) total. For n=1000, list.pop(0) shifts 999+998+...+1 = 499500 references, "
            "while deque.popleft performs 1000 constant-time operations."
        ),
        "skeleton": """from collections import deque


def window_max(values, k):
    window = deque()  # indices, values decreasing
    out = []
    for i, value in enumerate(values):
        # TODO: drop expired indices from the front
        # TODO: drop dominated indices from the back
        # TODO: append i, record values[window[0]] once the window is full
        ...
    return out
""",
        "implementation": """from collections import deque


def window_max(values, k):
    window = deque()  # indices, values strictly decreasing
    out = []
    for i, value in enumerate(values):
        while window and window[0] <= i - k:
            window.popleft()  # expired from the front
        while window and values[window[-1]] <= value:
            window.pop()  # dominated from the back
        window.append(i)
        if i >= k - 1:
            out.append(values[window[0]])
    return out


values = [1, 3, -1, -3, 5, 3, 6, 7]
print("window maxima:", window_max(values, 3))

n = 1000
plain = list(range(n))
shifts = 0
while plain:
    plain.pop(0)
    shifts += len(plain)
print("list.pop(0) element shifts:", shifts)

fast = deque(range(n))
pops = 0
while fast:
    fast.popleft()
    pops += 1
print("deque popleft operations:", pops)
""",
        "line_notes": [
            "window holds indices, not values, so expiry is a comparison against i - k.",
            "Expired entries leave from the front (popleft); dominated ones leave from the back (pop) - two ends, one structure.",
            "Appending the index after the pops keeps the remaining values strictly decreasing.",
            "out is appended only once the first full window exists (i >= k - 1).",
            "plain.pop(0) counts every shifted element; deque.popleft never shifts.",
        ],
        "expected_output": """window maxima: [3, 3, 5, 5, 6, 7]
list.pop(0) element shifts: 499500
deque popleft operations: 1000""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The window maximum returns 5 for a window that no longer contains 5. Print "
            "(i, list(window), [values[j] for j in window]) at each step: the front index is older "
            "than i-k, so the expiry check is missing or compares values instead of indices. Fix: pop "
            "the front while window[0] <= i - k before reading the maximum. A second classic: popping "
            "the back with < instead of <= keeps equal values, which is still correct but uses O(k) "
            "space per run of duplicates; either is fine, but know which you chose. Re-run the sample "
            "and an all-equal array - the worst case for the strict comparison."
        ),
        "followups": [
            {
                "q": "Why is deque.popleft O(1) while list.pop(0) is O(n)?",
                "a": "A deque is a linked structure of fixed-size blocks: removing the front adjusts a block pointer and an index. A list is contiguous memory, so removing index 0 shifts every later reference left by one - the 499500 shifts in the demo.",
            },
            {
                "q": "Why not a heap for the sliding-window maximum?",
                "a": "A heap gives O(n log k) and needs lazy deletion because the maximum may have expired - you pop until the top is inside the window. The monotonic deque is O(n) and handles expiry directly at the front. The heap is the better tool when you need the top m elements, not just the maximum.",
            },
            {
                "q": "Why mark visited on enqueue rather than dequeue in BFS?",
                "a": "Marking on enqueue guarantees each vertex enters the queue at most once, so the queue stays O(V) and its distance is final when discovered. Marking on dequeue can enqueue a vertex once per incoming edge - O(E) duplicates - and writing distances on dequeue can overwrite a good distance with a worse one.",
            },
            {
                "q": "What does deque(maxlen=3) do when you append a fourth item?",
                "a": "It silently discards from the opposite end - the oldest item when you append right. That is exactly right for recent-history buffers and dangerous for data you expect to keep; if overflow is an error, use a plain deque and check len() yourself.",
            },
            {
                "q": "Queue or stack for DFS, and why?",
                "a": "A stack (LIFO), because DFS must continue from the most recently discovered vertex. The frontier container decides the traversal order: queue for BFS, stack for DFS, deque when both ends matter. Recursion is an implicit stack with the same order and a call-stack limit.",
            },
        ],
        "spoken_answer": (
            "A queue is FIFO with O(1) ends, and a deque adds O(1) operations at both ends. In Python "
            "I always use collections.deque for FIFO work, because list.pop(0) shifts every remaining "
            "element and turns BFS from O(V+E) into O(V^2). BFS seeds the queue, marks visited when "
            "enqueuing, pops from the left and pushes unvisited neighbours - that order is what gives "
            "level order and shortest unweighted paths. The second use is the monotonic deque: for a "
            "sliding-window maximum I keep indices with decreasing values, pop expired indices from "
            "the front and dominated ones from the back, so each index enters and leaves once and the "
            "whole scan is O(n). The trade-offs are memory layout - a deque has no O(1) middle access "
            "- and the FIFO versus LIFO choice, which changes the traversal, not just the speed."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py trigger_run queues the daily run with BackgroundTasks. Why is that a FIFO queue, and what does it not give you?",
                "a": "add_task appends the callable to a list that Starlette runs in order after the response is sent, so the client gets its redirect immediately and two queued runs execute in submission order. What it does not give you: concurrency - the tasks run sequentially in the same worker - or preemption, so a long CPU-bound run delays everything queued behind it. _run_lock and _run_state are the guard against starting twice, though is_running() is checked before the lock is taken, so two simultaneous POSTs can both pass the check - a small TOCTOU window.",
            },
            {
                "q": "app/coach/content/advanced_dsa.py adv-topological-sort uses a deque for Kahn's algorithm. Why does it check len(order) == len(indegree)?",
                "a": "Kahn's queue holds only nodes with indegree zero. If the graph has a cycle, those nodes never reach zero and are never appended, so the processed order is shorter than the node set. The length check is the cycle detector: equal means a valid topological order, shorter means a cycle. popleft is O(1), which is why the traversal is O(V+E) instead of O(V^2).",
            },
            {
                "q": "app/coach/content/coding.py has a sliding-window-maximum exercise tagged deque. Why is the deque solution O(n) and the heap solution O(n log k)?",
                "a": "Each index enters the deque once and leaves once - at most 2n operations - so the scan is amortised O(n). The heap pushes every element O(log k) and lazily discards expired maxima, so O(n log k) with O(k) memory. For k close to n the deque wins by a lot; for a one-off top element on a small window either is fine.",
            },
            {
                "q": "app/api/main.py access_guard is HTTP middleware. Why is middleware a stack (onion) rather than a queue?",
                "a": "A request enters the outermost middleware, which may do work before calling the next one, and the response unwinds in reverse order - LIFO, not FIFO. Starlette composes them so the last added middleware is the outermost. That is why ordering matters: a guard that must reject before anything else should be outermost, and a middleware that needs to see the final response must be inner.",
            },
        ],
        "exercise": (
            "Run the code. Then replace the deque in window_max with a plain list and popleft with "
            "pop(0); confirm the output is identical but the operation count is not. Then set all "
            "values equal and check whether the deque stays size 1 (with <=) or grows to k (with <)."
        ),
        "common_errors": [
            "Using list.pop(0) as a queue",
            "Marking visited on dequeue in BFS",
            "Indexing the middle of a deque inside a loop",
            "Forgetting to expire the front of the monotonic deque",
            "Assuming a deque is always faster - indexed access is O(n)",
        ],
        "modifications": [
            "Replace the monotonic deque with a heap and lazy deletion; compare operation counts.",
            "Use a stack instead of a queue in BFS and observe the order change.",
            "Bound the history deque with maxlen and show exactly what gets dropped.",
        ],
        "challenge": (
            "Implement an O(1) amortised min-queue (push, pop, min) with two stacks or a monotonic "
            "deque, and prove that each element is moved or compared a bounded number of times."
        ),
        "interview": [
            {"q": "Sliding window maximum - why a deque?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is list.pop(0) slow in Python?", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "Implement BFS without recursion.", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # dsa-trie
    # ------------------------------------------------------------------
    "dsa-trie": {
        "depth": "full",
        "intro": (
            "In one sentence: a trie stores strings one character per edge so lookup costs O(word "
            "length) regardless of how many words are stored, and shared prefixes are stored once - "
            "this lesson builds one, shows where it beats a hash map, and where it loses."
        ),
        "what": (
            "A trie (prefix tree) is a tree where each node represents a prefix, each edge a "
            "character, and a terminal flag marks where a stored word ends. Insert, exact search and "
            "prefix search are all O(L) in the word length. Enumerating completions costs the size of "
            "the subtree plus the output."
        ),
        "why": (
            "A hash map answers 'is this exact key present' but not 'which keys start with this "
            "prefix' without scanning every key. Tries share prefixes, which is exactly what "
            "autocomplete, spell check and longest-prefix routing need, and they make the prefix "
            "query a walk instead of a full scan."
        ),
        "where": [
            "Autocomplete and search suggestions",
            "Spell check and word games",
            "IP routing tables (longest prefix match)",
            "T9 and mobile keyboards",
            "Dictionary compression and the base of Aho-Corasick",
        ],
        "how": [
            "Node = children map + end flag; the root represents the empty prefix.",
            "insert: for each character, get or create the child; mark end at the last node.",
            "search: walk the characters and require end at the final node.",
            "starts_with: walk the characters and only require that the path exists.",
            "completions: walk to the prefix, then DFS the subtree collecting terminal nodes.",
            "Deletion: unset end and prune nodes with no children and no terminal descendants.",
        ],
        "tradeoffs": [
            "Memory: a dict per node is heavy in Python; an array for a fixed alphabet is faster but wide; a radix/compressed trie removes long single-child chains.",
            "Exact lookup: a hash map is usually faster and smaller; a trie wins when prefix enumeration matters.",
            "Sorted vs insertion-ordered children: sorted gives lexicographic completions for free at a small insert cost.",
            "Deletion needs pruning, otherwise memory never shrinks.",
            "Unicode alphabets force dict children; fixed ASCII allows arrays.",
            "Frequency-ranked completions need counts at terminal nodes - extra memory and update work per insert.",
        ],
        "architecture": [
            "root -> one edge per character -> shared prefix nodes -> terminal flags",
            "insert: walk or create; search: walk + flag; starts_with: walk only",
            "completions: walk to prefix, DFS the subtree, collect terminal words",
            "memory accounting: nodes = distinct prefixes, not total characters",
        ],
        "worked_example": (
            "Inserting cat, car, card, care, dog creates 10 nodes, not 17 (one per character): 'ca' "
            "is shared by all four c-words, 'car' by card and care, and dog shares nothing. "
            "completions('ca') returns ['car', 'card', 'care', 'cat'] because the DFS visits sorted "
            "children. search('ca') is False even though the path exists - no word ends there - while "
            "starts_with('ca') is True. That pair of answers is the whole end-flag lesson."
        ),
        "skeleton": """class Trie:
    def __init__(self):
        self.children = {}
        self.end = False

    def insert(self, word):
        # TODO: walk or create a child per character, then mark the end
        ...

    def search(self, word):
        # TODO: walk, then require the end flag
        ...

    def starts_with(self, prefix):
        # TODO: walk only
        ...
""",
        "implementation": """class Trie:
    def __init__(self):
        self.children = {}
        self.end = False

    def insert(self, word):
        node = self
        for ch in word:
            node = node.children.setdefault(ch, Trie())
        node.end = True

    def _walk(self, prefix):
        node = self
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word):
        node = self._walk(word)
        return bool(node and node.end)

    def starts_with(self, prefix):
        return self._walk(prefix) is not None

    def completions(self, prefix):
        node = self._walk(prefix)
        if node is None:
            return []
        out = []

        def dfs(word, current):
            if current.end:
                out.append(word)
            for ch in sorted(current.children):
                dfs(word + ch, current.children[ch])

        dfs(prefix, node)
        return out


def count_nodes(node):
    return 1 + sum(count_nodes(child) for child in node.children.values())


words = ["cat", "car", "card", "care", "dog"]
trie = Trie()
for word in words:
    trie.insert(word)

print("search cat:", trie.search("cat"))
print("search ca:", trie.search("ca"))
print("starts_with ca:", trie.starts_with("ca"))
print("completions ca:", trie.completions("ca"))
print("completions z:", trie.completions("z"))
print("nodes:", count_nodes(trie), "for", sum(len(w) for w in words), "characters")
""",
        "line_notes": [
            "setdefault both looks up and inserts, so insert is a single pass per character.",
            "_walk returns None on a missing edge; search and starts_with both reuse it.",
            "search requires the end flag; starts_with must not check it.",
            "completions is a DFS that collects only terminal nodes; sorted children give lexicographic order.",
            "count_nodes exposes the sharing: 10 nodes for 17 characters.",
        ],
        "expected_output": """search cat: True
search ca: False
starts_with ca: True
completions ca: ['car', 'card', 'care', 'cat']
completions z: []
nodes: 10 for 17 characters""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "search('ca') returns True even though 'ca' was never inserted. The path c-a exists as a "
            "prefix of cat and car, so the bug is that search returns as soon as the walk succeeds and "
            "never checks end. Diagnose with a small table: search('cat') True, search('ca') True "
            "(wrong), starts_with('ca') True. Fix: search returns node.end, starts_with keeps the "
            "path-only check. Then decide the empty-string contract - search('') is False unless '' "
            "was inserted, starts_with('') is True - and test it. If you add deletion, test that "
            "clearing end is not enough when the node still has terminal descendants."
        ),
        "followups": [
            {
                "q": "Trie vs hash map - when does each win?",
                "a": "Hash map for exact lookup, small memory and simple code. Trie for prefix enumeration, longest-prefix matching and shared prefixes: listing every key with a prefix in a hash map costs O(n*L) because you must scan all keys. In Python the dict-based trie is memory-hungry, so the win is capability, not always size.",
            },
            {
                "q": "How would you return the top 3 completions by frequency instead of alphabetically?",
                "a": "Store a count at terminal nodes and either keep a heap of candidates during the subtree DFS or maintain a precomputed top-k list at each node. Precomputing makes queries O(prefix + k) but every insert must update every ancestor's list - update cost traded for query speed.",
            },
            {
                "q": "How do you support '.' wildcards in search?",
                "a": "A '.' branches over all children, so the walk becomes a DFS over (node, index) states. Worst case that is the whole subtree, O(number of nodes). Memoise failed (node, index) pairs to avoid exponential re-visits on repeated wildcards.",
            },
            {
                "q": "How do you delete a word?",
                "a": "Unset the terminal flag, then prune bottom-up while a node has no children and is not terminal. Without pruning the skeleton stays forever; with it, deleting 'car' keeps the node because 'card' and 'care' descend from it.",
            },
            {
                "q": "Where does the memory go in Python, and how do you reduce it?",
                "a": "Every node is an object with a dict - an empty dict alone is about 64 bytes - plus character keys. Options: one flat dict keyed by (node_id, char), array children for a fixed alphabet, a radix tree that merges single-child chains, or a DAWG that shares suffixes. Measure nodes first: sharing prefixes is exactly what the count shows.",
            },
        ],
        "spoken_answer": (
            "A trie stores strings character by character: each node is a prefix, each edge a "
            "character, and a terminal flag marks a stored word. Insert, search and starts_with are "
            "O(length) regardless of the number of words, and prefixes are shared - cat, car, card, "
            "care and dog take 10 nodes, not 17 characters. The flag is the subtle part: search('ca') "
            "is false even though the path exists, because no word ends there; starts_with only needs "
            "the path. The price is memory: a dict per node in Python is heavy, so I would compress "
            "single-child chains or use array children for a fixed alphabet. I reach for a trie when "
            "the question is about prefixes - autocomplete, spell check, longest-prefix routing - and "
            "for a hash map when it is about exact keys."
        ),
        "project_drill": [
            {
                "q": "app/coach/mentor_routing.py parse scans INTENTS with startswith in list order. What would a trie change?",
                "a": "The scan is O(P*L) worst case for P prefixes and input length L, and it is order-sensitive: a prefix that is a prefix of another would shadow it, so the list order is part of the contract (today no entry is a prefix of another, so it is safe). A trie over the prefixes dispatches in O(L) and removes the ordering hazard - the same walk the trie lesson implements, with the intent stored at terminal nodes.",
            },
            {
                "q": "app/coach/mentor_routing.py find_topics uses `subject.lower() in topic.title.lower()` and token membership. Why is a trie the wrong structure there?",
                "a": "Those are substring tests anywhere in the haystack, not prefix tests. A trie only follows prefixes from the start of a string, so it cannot answer 'contains this token'. The right shape is a tokenised inverted index - token -> topics - which is a dict of postings, or an automaton like Aho-Corasick if the patterns are many. Knowing when not to use a trie is part of the topic.",
            },
            {
                "q": "app/coach/skills.py extract_skills runs one regex per alias over the whole text. How could a trie-family structure help?",
                "a": "Aho-Corasick is a trie plus failure links: it scans the text once and reports every alias match, O(n + matches), instead of O(A*n) for A separate regex passes. The trie supplies the shared-prefix walk; the failure links make mismatches cheap. That is the production version of this lesson's completions DFS.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Insert 'cab' and explain which nodes are created and how "
            "count_nodes changes. Then delete 'car' (unset end, prune) and confirm completions('ca') "
            "loses 'car' while 'card' and 'care' survive."
        ),
        "common_errors": [
            "Returning True from search when the path exists but no word ends there",
            "Assuming a trie always saves memory",
            "Forgetting to mark the terminal node",
            "Iterating unsorted children and expecting lexicographic order",
            "Never pruning on delete",
        ],
        "modifications": [
            "Store a frequency at terminal nodes and return the top 3 completions.",
            "Add a '.' wildcard to search with a DFS and memoised failures.",
            "Replace dict children with a 26-slot list and compare memory and readability.",
        ],
        "challenge": (
            "Implement longest-prefix match for a routing table: each node may carry a value, and a "
            "lookup returns the value of the deepest prefix that matches - the same shape as IP "
            "routing."
        ),
        "interview": [
            {"q": "Autocomplete: return the top 3 completions for a prefix.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Trie vs hash map - when does each win?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Implement a word dictionary with wildcard search.", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # cs-dbms-indexes
    # ------------------------------------------------------------------
    "cs-dbms-indexes": {
        "depth": "full",
        "intro": (
            "In one sentence: an index is a sorted auxiliary structure that turns a predicate from "
            "a full scan into a seek plus a bounded range - but it taxes every write and the planner "
            "only uses it when the cost estimate says so. This lesson measures both sides."
        ),
        "what": (
            "An index maps indexed column values to row locations. A B-tree index keeps keys sorted, "
            "so it serves equality, range and ordered queries in O(log n + matches); a hash index "
            "serves equality only, in O(1) average. Composite indexes are sorted by their column "
            "list, so only a leftmost prefix of that list is usable for a seek."
        ),
        "why": (
            "Without an index a predicate is a full scan, O(n). With one it is a logarithm plus the "
            "matching rows. But every index costs storage and must be maintained on every insert, "
            "update and delete, and low-selectivity predicates stay scans anyway. So 'add an index' "
            "is a hypothesis to verify with a plan, never a reflex."
        ),
        "where": [
            "Deduplication by url_hash",
            "Foreign-key joins",
            "Dashboard filters by status",
            "ORDER BY created_at with a limit",
            "Unique constraints as correctness guarantees",
            "Covering indexes for index-only reads",
        ],
        "how": [
            "A B-tree stays balanced and sorted: internal nodes route, leaves hold keys and row ids, leaves are linked for range scans.",
            "Seek: compare down the tree, O(log n), then scan the matching leaf range.",
            "A composite key (a, b, c) sorts by a, then b, then c - equality on a with a range on b works; b alone cannot seek.",
            "A covering index contains every column the query touches, so the heap fetch disappears.",
            "The planner estimates cost from statistics: row count, distinct values, histograms; it compares a scan with a seek plus fetches.",
            "The write path updates every index on the table - more indexes, slower writes.",
            "Selectivity is the fraction of rows matched: high selectivity favours the index, low selectivity favours the scan.",
        ],
        "tradeoffs": [
            "Read speed vs write amplification and storage: each index is maintained on every write.",
            "Selectivity: a predicate matching most rows is cheaper as a scan.",
            "Covering index avoids random heap fetches but duplicates more data and widens the write cost.",
            "Composite column order decides which queries the index serves - a bad order serves almost none.",
            "Hash index: O(1) equality but no ranges, ordering or prefix scans.",
            "Too many indexes give the planner more options, including bad ones, and slow every write.",
            "Clustered vs non-clustered: clustered stores the rows in index order (one per table), non-clustered pays a fetch per match.",
        ],
        "architecture": [
            "heap/table: row pages",
            "index: B-tree of key -> row id (plus linked leaves for ranges)",
            "statistics: row counts, distinct values, histograms",
            "planner: estimates -> chosen plan (scan or seek)",
            "EXPLAIN ANALYZE: actual plan, rows and timing for the feedback loop",
        ],
        "worked_example": (
            "1000 rows, 10 tenants, tenant=7 matches 100 rows. The scan inspects all 1000 rows; the "
            "binary seek on the (tenant, created) index needs 10 comparisons and lands at position "
            "700. The range tenant=7 AND 400<=created<450 does two seeks (20 comparisons) and returns "
            "5 rows. A predicate on created alone cannot seek this index, because tuple comparison "
            "starts with tenant. Inserting 50 keys into the flat sorted index shifted 22180 entries - "
            "the O(n) write cost a B-tree exists to avoid."
        ),
        "skeleton": """rows = [(i % 10, (i * 37) % 1000, i) for i in range(1000)]  # (tenant, created, row_id)


def scan(rows, tenant):
    # TODO: count every row inspected
    ...


index = sorted(rows)  # the composite index


def lower_bound(index, key):
    # TODO: binary search and count comparisons
    ...


# TODO: equality, range, leftmost-prefix and insert-cost experiments
""",
        "implementation": """N = 1000
rows = [(i % 10, (i * 37) % 1000, i) for i in range(N)]  # (tenant, created, row_id)


def scan(rows, tenant):
    checks, hits = 0, []
    for row_tenant, _, row_id in rows:
        checks += 1
        if row_tenant == tenant:
            hits.append(row_id)
    return hits, checks


index = sorted(rows)  # (tenant, created, row_id)


def lower_bound(index, key):
    lo, hi, checks = 0, len(index), 0
    while lo < hi:
        mid = (lo + hi) // 2
        checks += 1
        if index[mid] < key:
            lo = mid + 1
        else:
            hi = mid
    return lo, checks


hits, scan_checks = scan(rows, 7)
start, index_checks = lower_bound(index, (7,))
print("equality: tenant = 7")
print("  scan checks:", scan_checks, "hits:", len(hits))
print("  index checks:", index_checks, "first position:", start)

left, left_checks = lower_bound(index, (7, 400))
right, right_checks = lower_bound(index, (7, 450))
print("range: tenant = 7 AND 400 <= created < 450")
print("  matches:", right - left, "seek checks:", left_checks + right_checks)

try:
    lower_bound(index, (None, 400))
except TypeError as exc:
    print("created-only key:", type(exc).__name__, "-", exc)

shifts = 0
for offset in range(50):
    key = (5, 500 + offset * 3, 10_000 + offset)
    position, _ = lower_bound(index, key)
    index.insert(position, key)
    shifts += len(index) - position
print("50 inserts shifted:", shifts, "entries")

by_tenant = {}
for tenant, _, row_id in rows:
    by_tenant.setdefault(tenant, []).append(row_id)
print("hash equality: tenant 7 has", len(by_tenant[7]), "rows; range query: not supported")
print("low selectivity: created = 42 matches", sum(1 for _, c, _ in rows if c == 42), "of", N, "rows")
""",
        "line_notes": [
            "rows is the heap: a scan must touch every row.",
            "index is the same rows sorted by the composite key (tenant, created, row_id).",
            "lower_bound is a B-tree seek in miniature: halve the range, count comparisons.",
            "The range query is two seeks; the matches are the gap between them.",
            "(None, 400) raises because tuple comparison starts with the first column - the leftmost-prefix rule in one line.",
            "index.insert shifts every entry after the position: exactly the write cost a B-tree avoids.",
        ],
        "expected_output": """equality: tenant = 7
  scan checks: 1000 hits: 100
  index checks: 10 first position: 700
range: tenant = 7 AND 400 <= created < 450
  matches: 5 seek checks: 20
created-only key: TypeError - '<' not supported between instances of 'int' and 'NoneType'
50 inserts shifted: 22180 entries
hash equality: tenant 7 has 100 rows; range query: not supported
low selectivity: created = 42 matches 1 of 1000 rows""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard endpoint gets slower as discovered_jobs grows. Check the predicate first: "
            "is it sargable? WHERE lower(title) = ... cannot use an index on title. Then the index "
            "order: a filter on created_at alone cannot use (tenant_id, created_at). Then the plan: "
            "EXPLAIN ANALYZE shows SCAN vs SEARCH and estimated vs actual rows - a big mismatch means "
            "stale statistics. Then whether the index is covering or every match costs a random heap "
            "fetch. Fix the cheapest cause and re-measure the same query with the same parameters. "
            "Never conclude 'the index made it slower' without the plan - and remember every added "
            "index taxes the write path."
        ),
        "followups": [
            {
                "q": "B-tree vs hash index?",
                "a": "B-tree for equality, ranges, ORDER BY and prefix scans at O(log n). Hash for equality only at O(1) average, with no ordering - so it cannot serve a range or a sort. Default to B-tree; a hash index only when every query on that column is equality.",
            },
            {
                "q": "Why does the leftmost-prefix rule exist?",
                "a": "A composite key is sorted lexicographically: by the first column, then the second within equal first values. Without a value for the first column there is no contiguous range to seek, so the engine cannot use the index. (a, b) serves a and a+b; it does not serve b alone.",
            },
            {
                "q": "What is a covering index, and what does it cost?",
                "a": "An index containing every column the query reads, so the engine answers from the index alone - an index-only scan with no heap fetch. The cost is a wider index, more storage, more write maintenance and duplicated data. It is worth it for a hot, narrow query.",
            },
            {
                "q": "When would you deliberately not add an index?",
                "a": "On a small table, on a low-selectivity column, on a write-heavy table where the column is rarely filtered, when it duplicates the prefix of an existing index, or when the query needs most rows anyway. Each index must earn its write cost.",
            },
            {
                "q": "Why a unique index on url_hash rather than a plain index?",
                "a": "Uniqueness is a correctness invariant enforced by the storage engine, not by application code: two concurrent discovery workers can both SELECT a miss and both INSERT, and only the unique constraint stops the duplicate. It is also the fast equality lookup the dedupe path needs. Index for speed, unique for integrity.",
            },
        ],
        "spoken_answer": (
            "An index is an auxiliary sorted structure - usually a B-tree - mapping column values "
            "to row locations. A B-tree serves equality, ranges and ordering in O(log n) plus the "
            "matches; a hash index serves only equality. Composite indexes are sorted by their "
            "column list, so only a leftmost prefix can be seeked, and a covering index avoids the "
            "heap fetch when it contains every column the query needs. The cost is real: every "
            "insert, update and delete maintains every index, and each index takes space. The "
            "planner decides from statistics whether the seek is cheaper than a scan, so a "
            "low-selectivity predicate stays a scan even with an index. My workflow is: find the "
            "slow query, read EXPLAIN ANALYZE, compare estimated and actual rows, check sargability "
            "and column order, then measure again before and after."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py declares DiscoveredJob.url_hash unique=True and index=True. Why both?",
                "a": "index=True makes the equality lookup in the dedupe path fast; unique=True is the integrity invariant. app/discovery/service.py selects by url_hash before inserting, but two concurrent workers can both see a miss - the unique constraint is the backstop that turns the race into a failed insert instead of a duplicate row. Speed and correctness are different jobs.",
            },
            {
                "q": "JobMatchScore has UniqueConstraint('job_id', 'profile_id', 'score_version'). Which lookups does it serve?",
                "a": "The composite unique index serves job_id alone (leftmost prefix), (job_id, profile_id), and the full triple - which is exactly the 'current score for this job and profile' lookup. A query filtering by profile_id alone is not served by this index; it would need its own index, which is why profile_id is also declared index=True separately.",
            },
            {
                "q": "app/api/routes.py /activity orders ApplicationLog by created_at desc with limit 150. Why does app/db/models.py index created_at?",
                "a": "Without the index SQLite must sort every log row to find the newest 150 - O(n log n) work growing with the table. With it the engine walks the B-tree backwards and stops after 150 rows, O(limit). The ordering is part of the query, so the index must match the sort direction or be scanned backwards.",
            },
            {
                "q": "JobApplication.status is indexed. What query shape is that for?",
                "a": "Dashboard filters and the state machine fetch applications by status ('awaiting_approval', 'submitted'), which is an equality predicate on a moderately selective column. The index turns the filter into a seek; the trade-off is that every status transition updates the index too - fine because writes are rare compared to reads here.",
            },
            {
                "q": "app/coach/models.py declares Index('ix_revision_due', 'profile_id', 'status', 'due_at'). Why that order?",
                "a": "The due-revision query filters by profile, then status ('due'), then orders by due_at - equality columns first, range/sort last, exactly the leftmost-prefix rule. The same index also serves profile-only queries. Reordering to (status, due_at, profile_id) would not serve 'due items for this profile' as well.",
            },
        ],
        "exercise": (
            "Run the code. Then query tenant=3 and compare the seek checks with tenant=7 - equal, "
            "because the seek is logarithmic, while the matches differ. Then build a second index "
            "sorted by (created, tenant) and show that the created-only predicate now seeks but the "
            "tenant-only predicate does not."
        ),
        "common_errors": [
            "Adding an index without reading the plan",
            "Wrapping the indexed column in a function",
            "Expecting an index on (a, b) to serve b alone",
            "Assuming indexes speed up writes",
            "Forgetting that a unique index is also a correctness constraint",
            "Ignoring low selectivity",
        ],
        "modifications": [
            "Make the index covering for the range query and count fewer row accesses.",
            "Insert keys at the front versus the middle and compare shift counts.",
            "Replace the flat sorted list with a dict and show that the range query becomes a scan.",
        ],
        "challenge": (
            "Implement a tiny B-tree (order 4) with insert and range search, and compare its insert "
            "work with the flat sorted list at 10k keys."
        ),
        "interview": [
            {"q": "How would you optimise a slow query?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can the database ignore your index?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Clustered vs non-clustered index?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # cs-os-scheduling
    # ------------------------------------------------------------------
    "cs-os-scheduling": {
        "depth": "full",
        "intro": (
            "In one sentence: the scheduler picks which runnable task gets the CPU next, and every "
            "policy is a trade between waiting time, response time and fairness - this lesson runs "
            "four policies on the same table and measures them."
        ),
        "what": (
            "CPU scheduling is the policy that chooses among ready tasks. FCFS runs in arrival order, "
            "SJF picks the shortest burst, round robin gives each task a time slice, and priority "
            "picks by importance with aging to prevent starvation. Metrics: waiting time, turnaround "
            "time, response time, throughput and utilisation."
        ),
        "why": (
            "Every multi-tenant system makes this trade-off - an OS, a web server, a thread pool, a "
            "job queue. The wrong quantum or priority policy shows up as latency spikes or "
            "starvation, and the metrics are what tell you which."
        ),
        "where": [
            "OS CPU scheduling and thread pools",
            "Web request workers and background tasks",
            "Job queues and batch pipelines",
            "Rate limiters and admission control",
            "Database write locks and critical sections",
        ],
        "how": [
            "Keep a ready queue of runnable tasks; on arrival, completion or quantum expiry pick the next one by policy.",
            "Preemptive policies (round robin, preemptive priority) interrupt a running task; non-preemptive ones (FCFS, SJF) wait for it to finish or block.",
            "Metrics: completion, turnaround = completion - arrival, waiting = turnaround - burst, response = first start - arrival.",
            "SJF picks the shortest burst among arrived tasks: optimal average waiting (non-preemptive) but needs burst estimates and starves long tasks.",
            "Round robin is FIFO with a quantum: it bounds response time; quantum -> infinity is FCFS, quantum -> 1 is processor sharing with maximum overhead.",
            "Priority picks the best priority number; aging improves effective priority with waiting time so old tasks eventually win.",
        ],
        "tradeoffs": [
            "Quantum size: small is responsive but context-switch heavy; large is FCFS-like.",
            "SJF: optimal average wait but unfair and needs burst prediction (exponential averaging).",
            "Round robin: fair latency, worse average turnaround than SJF.",
            "Priority: matches importance but starves; aging fixes it at the cost of weakening the priority order.",
            "Throughput vs latency vs fairness - you cannot optimise all three.",
            "Preemption buys responsiveness but costs cache locality and switch overhead.",
            "Cooperative (sleep/await) vs preemptive: Python threads yield at GIL boundaries, an OS can preempt at any instruction.",
        ],
        "architecture": [
            "task states: new -> ready -> running -> waiting/blocked -> terminated",
            "ready queue -> dispatcher -> CPU",
            "timer interrupt -> preempt -> back to ready queue",
            "metrics: wait, turnaround, response, utilisation, throughput",
        ],
        "worked_example": (
            "Four processes (P1 0/7/3, P2 2/4/1, P3 4/1/2, P4 5/4/4). FCFS average wait 4.75; SJF "
            "4.0 because the short P3 runs earlier; RR with q=2 waits 5.0 but responds in 1.5 - the "
            "best responsiveness, the worst turnaround; priority happens to match FCFS here. With "
            "eight one-tick high-priority arrivals, a low-priority job waits 8 ticks under strict "
            "priority and 4 with aging at 2 - same policy, one parameter, half the starvation."
        ),
        "skeleton": """from collections import deque

PROCESSES = [("P1", 0, 7, 3), ("P2", 2, 4, 1), ("P3", 4, 1, 2), ("P4", 5, 4, 4)]


def fcfs(procs):
    # TODO: run in arrival order, no preemption
    ...


def round_robin(procs, quantum):
    # TODO: ready deque, re-queue unfinished slices
    ...
""",
        "implementation": """from collections import deque

PROCESSES = [  # (name, arrival, burst, priority); lower priority number wins
    ("P1", 0, 7, 3),
    ("P2", 2, 4, 1),
    ("P3", 4, 1, 2),
    ("P4", 5, 4, 4),
]

STARVATION = [("low", 0, 3, 3)] + [(f"h{i}", i, 1, 1) for i in range(8)]


def metrics(rows):
    waits = [wait for wait, _, _ in rows.values()]
    turns = [turn for _, turn, _ in rows.values()]
    responses = [resp for _, _, resp in rows.values()]
    return (
        round(sum(waits) / len(waits), 2),
        round(sum(turns) / len(turns), 2),
        round(sum(responses) / len(responses), 2),
        max(waits),
    )


def show(name, rows):
    avg_wait, avg_turn, avg_resp, max_wait = metrics(rows)
    print(f"{name}: wait={avg_wait} turnaround={avg_turn} response={avg_resp} max_wait={max_wait}")


def fcfs(procs):
    rows, time = {}, 0
    for name, arrival, burst, _ in sorted(procs, key=lambda p: (p[1], p[0])):
        start = max(time, arrival)
        finish = start + burst
        rows[name] = (start - arrival, finish - arrival, start - arrival)
        time = finish
    return rows


def sjf(procs):
    rows, done, time = {}, set(), 0
    while len(rows) < len(procs):
        ready = [p for p in procs if p[1] <= time and p[0] not in done]
        if not ready:
            time = min(p[1] for p in procs if p[0] not in done)
            continue
        name, arrival, burst, _ = min(ready, key=lambda p: (p[2], p[1], p[0]))
        finish = time + burst
        rows[name] = (time - arrival, finish - arrival, time - arrival)
        done.add(name)
        time = finish
    return rows


def round_robin(procs, quantum=2):
    order = sorted(procs, key=lambda p: (p[1], p[0]))
    remaining = {name: burst for name, _, burst, _ in procs}
    arrival = {name: a for name, a, _, _ in procs}
    first, completed = {}, {}
    ready, time, i = deque(), 0, 0
    while len(completed) < len(procs):
        while i < len(order) and order[i][1] <= time:
            ready.append(order[i][0])
            i += 1
        if not ready:
            time = order[i][1]
            continue
        name = ready.popleft()
        first.setdefault(name, time)
        slice_ = min(quantum, remaining[name])
        time += slice_
        remaining[name] -= slice_
        while i < len(order) and order[i][1] <= time:
            ready.append(order[i][0])
            i += 1
        if remaining[name]:
            ready.append(name)
        else:
            completed[name] = time
    rows = {}
    for name, arrival_at, burst, _ in procs:
        turn = completed[name] - arrival_at
        rows[name] = (turn - burst, turn, first[name] - arrival_at)
    return rows


def priority(procs, aging_after=None):
    rows, done, time = {}, set(), 0
    while len(rows) < len(procs):
        ready = [p for p in procs if p[1] <= time and p[0] not in done]
        if not ready:
            time = min(p[1] for p in procs if p[0] not in done)
            continue

        def key(p):
            _, arrival, _, base = p
            waited = time - arrival
            boost = waited // aging_after if aging_after else 0
            return (base - boost, arrival, p[0])

        name, arrival, burst, _ = min(ready, key=key)
        finish = time + burst
        rows[name] = (time - arrival, finish - arrival, time - arrival)
        done.add(name)
        time = finish
    return rows


show("FCFS", fcfs(PROCESSES))
show("SJF", sjf(PROCESSES))
show("RR q=2", round_robin(PROCESSES))
show("priority", priority(PROCESSES))

strict = priority(STARVATION)
aged = priority(STARVATION, aging_after=2)
print("starvation: low waits", strict["low"][0], "strict,", aged["low"][0], "with aging")
""",
        "line_notes": [
            "rows maps name -> (wait, turnaround, response): the three metrics interviews ask for.",
            "FCFS keeps the CPU idle only until the next arrival via max(time, arrival).",
            "SJF re-scans the ready set - O(n^2) here, fine for a table, a heap in production.",
            "Round robin re-queues an unfinished process after its slice; new arrivals are appended before it, as an OS does.",
            "aging lowers the effective priority number as waited grows, so old tasks eventually win.",
            "The starvation pair is the point: same policy, one aging parameter, 8 vs 4.",
        ],
        "expected_output": """FCFS: wait=4.75 turnaround=8.75 response=4.75 max_wait=7
SJF: wait=4.0 turnaround=8.0 response=4.0 max_wait=7
RR q=2: wait=5.0 turnaround=9.0 response=1.5 max_wait=9
priority: wait=4.75 turnaround=8.75 response=4.75 max_wait=7
starvation: low waits 8 strict, 4 with aging""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report that dashboard clicks take seconds during the nightly scoring run. This is "
            "classic priority inversion: the interactive request (high priority) needs the SQLite "
            "write lock held by the long scoring transaction (low priority), and a medium-priority "
            "task keeps the CPU so the holder never finishes. Diagnose by tracing where the request "
            "blocks, not by blaming FastAPI. Fixes: shorten the critical section (commit every 100 "
            "jobs), give the holder priority inheritance, or move the heavy work off the request path. "
            "Watch response time, not throughput, and the wait time of the blocked high-priority task."
        ),
        "followups": [
            {
                "q": "Is SJF always optimal?",
                "a": "Non-preemptive SJF minimises average waiting time when bursts are known. With preemption, shortest-remaining-time-first is the optimal analogue. It is still unfair - long jobs starve - and bursts must be predicted, usually with exponential averaging of past bursts.",
            },
            {
                "q": "How do you choose the round-robin quantum?",
                "a": "Large enough that context-switch overhead is a small fraction of useful work, small enough that response time is acceptable - typically 10-100 ms in an OS. Measure both: response time improves as the quantum shrinks until switching dominates. Quantum -> infinity is FCFS.",
            },
            {
                "q": "How does aging prevent starvation?",
                "a": "Effective priority improves with waiting time (here base - waited//interval), so a starved task eventually outranks newcomers. The bound on waiting is roughly the aging interval times the priority span. The cost is that the original priority order is weakened.",
            },
            {
                "q": "Cooperative vs preemptive scheduling?",
                "a": "Cooperative tasks yield only at sleep, await or a syscall - a CPU-bound loop monopolises the thread. Preemptive scheduling uses a timer interrupt. asyncio is cooperative; OS threads are preemptive. In Python the GIL switches threads between bytecodes but does not run CPU-bound threads in parallel.",
            },
            {
                "q": "Why do the metrics disagree?",
                "a": "Each policy optimises something different: SJF the average wait, round robin the response time, priority the importance order. State the metric first, then the policy - in the demo SJF wins wait (4.0), round robin wins response (1.5), and FCFS is simple but suffers the convoy effect.",
            },
        ],
        "spoken_answer": (
            "CPU scheduling decides which ready task runs next. I compare policies on measurable "
            "metrics: waiting time, turnaround, response time and throughput. FCFS is simple but "
            "suffers the convoy effect; SJF minimises average waiting when bursts are known, but it "
            "needs estimates and starves long jobs; round robin bounds response time with a quantum, "
            "trading throughput for responsiveness; priority respects importance but can starve, so "
            "aging raises effective priority with waiting. In my demo SJF wins average wait at 4.0, "
            "round robin wins response at 1.5, and adding eight high-priority arrivals makes a "
            "low-priority job wait 8 ticks - aging halves that to 4. In real systems the same "
            "trade-off appears in thread pools, background tasks and rate limiters, and the first "
            "diagnostic is always which metric the user is actually complaining about."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py HttpClient._throttle sleeps until min_interval has passed. Is that a scheduler?",
                "a": "It is a rate limiter, not a scheduler: it enforces the invariant that consecutive requests are at least min_interval apart by sleeping the difference. Sleeping yields the CPU to the OS scheduler instead of busy-waiting. It is cooperative - nothing preempts it - and _last_request is unprotected, so if one HttpClient were shared across threads the read-modify-write would race and the limit could be exceeded.",
            },
            {
                "q": "app/server.py runs uvicorn in a daemon thread and start() polls /health with sleep(0.2). Why those choices?",
                "a": "A daemon thread does not keep the process alive at shutdown, which is right for a dev/demo server. start() must wait until the server is actually serving, so it polls with a deadline instead of guessing - a condition variable would react faster, but the HTTP probe has to retry anyway. stop() sets should_exit and joins, which is the orderly shutdown path rather than killing the thread.",
            },
            {
                "q": "app/api/routes.py trigger_run uses BackgroundTasks plus _run_lock and _run_state. What scheduling guarantees does it have?",
                "a": "Background tasks run after the response, sequentially, in the same worker - no preemption, no parallelism. _run_lock makes the running-flag update atomic and _run_state lets the next request see it, but is_running() is checked outside the lock, so two simultaneous POSTs can both pass the check before either sets the flag - a TOCTOU race. The redirect message is advisory; the real guarantee is that run_daily is serialised by the process, not by the check.",
            },
            {
                "q": "app/recruitment/ats.py retries with sleep(1.5 * (attempt + 1)). What is that in scheduling terms?",
                "a": "Voluntary yielding with backoff: the thread sleeps, releasing the CPU, and retries later. Without the sleep the retries would hammer a failing server. It is not priority or fairness - it is politeness and load control - but it is the same primitive (sleep and re-queue) that a scheduler uses.",
            },
        ],
        "exercise": (
            "Run the code. Then set the round-robin quantum to 1 and to 100 and compare average "
            "wait and response. Then remove aging from the starvation example and explain the "
            "8-tick wait."
        ),
        "common_errors": [
            "Optimising throughput when the complaint is latency",
            "Assuming SJF is fair",
            "Setting the quantum to 1 'for fairness'",
            "Forgetting context-switch cost",
            "Priority without aging",
            "Treating cooperative yielding as preemption",
        ],
        "modifications": [
            "Make priority preemptive (re-check on every arrival) and see who starves.",
            "Add a 1-tick context-switch cost to round robin and find where a smaller quantum stops helping.",
            "Replace the SJF re-scan with a heap and confirm the same rows.",
        ],
        "challenge": (
            "Build an event-driven scheduler with a timer interrupt, quantum expiry, priorities and "
            "aging, then report the metrics for a workload you design and argue which policy you "
            "would ship for a web server."
        ),
        "interview": [
            {"q": "Explain the trade-off between round robin and SJF.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does priority inversion happen and how do you fix it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What metrics do you use to compare schedulers?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # cs-networks-dns
    # ------------------------------------------------------------------
    "cs-networks-dns": {
        "depth": "full",
        "intro": (
            "In one sentence: DNS is a hierarchical, cached name-to-data system - a resolver walks "
            "root, TLD and authoritative servers, every layer caches for a TTL, and CNAMEs chain "
            "lookups - this lesson builds a tiny resolver to show exactly where the queries go."
        ),
        "what": (
            "DNS maps names to records through a hierarchy of servers: the stub resolver in the "
            "application asks a recursive resolver, which walks the root, the TLD and the "
            "authoritative server for the zone, caching each answer for its TTL. Records: A/AAAA "
            "(address), CNAME (alias), MX (mail), TXT (text), NS (delegation), SOA (zone metadata)."
        ),
        "why": (
            "Names decouple clients from addresses, let services move without changing links, and "
            "make email and TLS work. Caching is what makes it scale; TTL is the knob that trades "
            "freshness for load and failover speed. Misunderstanding TTL is the classic 'my change "
            "did not propagate' bug, and resolving a hostname is also a security boundary (SSRF)."
        ),
        "where": [
            "Browsing, APIs and TLS handshakes",
            "Email delivery via MX records",
            "SSRF protection: resolve and validate before fetching",
            "Service discovery and CDN geo-routing",
            "Domain verification via TXT records",
        ],
        "how": [
            "The stub resolver checks its local cache, then asks the configured recursive resolver.",
            "The recursive resolver asks a root server, which refers it to the TLD nameservers (NS records).",
            "Ask the TLD: it refers to the authoritative nameservers for the zone.",
            "Ask the authoritative server: it returns the answer (A or CNAME), cached at each layer for its TTL.",
            "A CNAME restarts the query for the target - same zone or another - and the chain must terminate.",
            "Negative answers (NXDOMAIN/NODATA) are cached too, bounded by the SOA minimum TTL.",
            "Record types map to purposes: A/AAAA address, CNAME alias, MX mail, TXT verification/SPF, NS delegation, PTR reverse.",
        ],
        "tradeoffs": [
            "TTL: low means fast failover but more queries and load; high means fewer queries but stale answers during a migration.",
            "Caching layers: browser, OS, resolver and ISP each serve their own copy until their own expiry - you cannot flush them all.",
            "CNAME: flexible aliasing but an extra lookup, and it cannot coexist with other records at the same name (especially the apex).",
            "UDP: cheap, but a truncated response forces a TCP retry; TCP adds handshake cost.",
            "Public resolvers: fast and simple, but concentrate visibility - a privacy choice as much as a performance one.",
            "Round-robin A records: simple load spreading with no health awareness.",
        ],
        "architecture": [
            "stub resolver (application) -> recursive resolver (cache) -> root -> TLD -> authoritative",
            "each layer: cache { (name, type) -> (records, expiry) }",
            "CNAME: alias -> target -> restart resolution",
            "negative cache: NXDOMAIN/NODATA stored with the SOA minimum TTL",
        ],
        "worked_example": (
            "With a TTL of 3 ticks, five lookups at t=0..4 hit the authority only at t=0 and t=3 - 2 "
            "queries instead of 5. www.example.com costs 2 queries the first time (an A miss, then "
            "the CNAME) and 0 afterwards. api.example.com costs 4 because it chains api -> edge -> "
            "example. A CNAME loop is stopped by the seen set after 2 queries, and the negative "
            "result is cached too. Changing the A record at the authority changes nothing until the "
            "TTL expires."
        ),
        "skeleton": """class Authority:
    # records: (name, type) -> list[str]
    ...


class Resolver:
    # cache: (name, type) -> (records, expiry)
    def resolve(self, name, rtype="A"):
        # TODO: cache hit? return it
        # TODO: ask the authority, follow CNAME, cache with the TTL
        ...
""",
        "implementation": """class Authority:
    def __init__(self):
        self.records = {
            ("example.com", "A"): ["93.184.216.34"],
            ("www.example.com", "CNAME"): ["example.com"],
            ("api.example.com", "CNAME"): ["edge.example.com"],
            ("edge.example.com", "CNAME"): ["example.com"],
            ("example.com", "MX"): ["10 mail.example.com"],
            ("example.com", "TXT"): ["v=spf1 -all"],
            ("loop.example.com", "CNAME"): ["loop.example.com"],
        }
        self.queries = 0

    def query(self, name, rtype):
        self.queries += 1
        return self.records.get((name.lower(), rtype), [])


class Resolver:
    def __init__(self, authority, ttl):
        self.authority = authority
        self.ttl = ttl
        self.cache = {}
        self.clock = 0

    def resolve(self, name, rtype="A", seen=()):
        if name.lower() in seen:
            return [], "loop"
        key = (name.lower(), rtype)
        cached = self.cache.get(key)
        if cached and cached[1] > self.clock:
            return cached[0], "cache"
        answers = self.authority.query(name, rtype)
        if not answers and rtype == "A":
            aliases = self.authority.query(name, "CNAME")
            if aliases:
                answers, status = self.resolve(aliases[0], "A", seen + (name.lower(),))
                self.cache[key] = (answers, self.clock + self.ttl)
                return answers, "CNAME" if status in {"cache", "authority"} else status
        self.cache[key] = (answers, self.clock + self.ttl)
        return answers, "authority" if answers else "nodata"


authority = Authority()
resolver = Resolver(authority, ttl=3)
for _ in range(5):
    answer, source = resolver.resolve("example.com")
    print(f"t={resolver.clock} example.com A -> {answer} ({source})")
    resolver.clock += 1
print("authority queries:", authority.queries)

for label, name, rtype in [
    ("www", "www.example.com", "A"),
    ("www again", "www.example.com", "A"),
    ("api", "api.example.com", "A"),
    ("loop", "loop.example.com", "A"),
    ("loop again", "loop.example.com", "A"),
    ("MX", "example.com", "MX"),
    ("TXT", "example.com", "TXT"),
]:
    before = authority.queries
    answer, source = resolver.resolve(name, rtype)
    count = authority.queries - before
    print(f"{label}: {name} {rtype} -> {answer} ({source}, {count} quer{'y' if count == 1 else 'ies'})")

resolver.clock += 3
before = authority.queries
answer, source = resolver.resolve("example.com")
count = authority.queries - before
print(f"after TTL expiry: example.com A -> {answer} ({source}, {count} quer{'y' if count == 1 else 'ies'})")
""",
        "line_notes": [
            "records is the authoritative zone: a (name, type) key and a list of values.",
            "Cache values carry an expiry, not just the answer - TTL is the whole point.",
            "The hit test is expiry > clock, so an entry at exactly its expiry is stale.",
            "A CNAME re-enters the same resolve path; `seen` stops loops.",
            "Negative answers are cached as [] - NXDOMAIN is an answer too.",
            "authority.queries is the metric: it counts real resolution work, not cache hits.",
        ],
        "expected_output": """t=0 example.com A -> ['93.184.216.34'] (authority)
t=1 example.com A -> ['93.184.216.34'] (cache)
t=2 example.com A -> ['93.184.216.34'] (cache)
t=3 example.com A -> ['93.184.216.34'] (authority)
t=4 example.com A -> ['93.184.216.34'] (cache)
authority queries: 2
www: www.example.com A -> ['93.184.216.34'] (CNAME, 2 queries)
www again: www.example.com A -> ['93.184.216.34'] (cache, 0 queries)
api: api.example.com A -> ['93.184.216.34'] (CNAME, 4 queries)
loop: loop.example.com A -> [] (loop, 2 queries)
loop again: loop.example.com A -> [] (cache, 0 queries)
MX: example.com MX -> ['10 mail.example.com'] (authority, 1 query)
TXT: example.com TXT -> ['v=spf1 -all'] (authority, 1 query)
after TTL expiry: example.com A -> ['93.184.216.34'] (authority, 1 query)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "You deploy a new server IP and some users still reach the old one for hours. That is "
            "expected DNS behaviour, not an app bug: the answer is cached by the browser, the OS, "
            "the resolver and possibly the ISP, each until its own TTL. Diagnose with `dig "
            "example.com` against the local resolver versus the authoritative server (`dig "
            "@ns1.example.com example.com`), and `dig +trace` to see the delegation path. If the "
            "authoritative answer is already new, the remaining staleness is TTL. For next time: "
            "lower the TTL a day before the migration, keep the old server warm until the maximum "
            "TTL passes, and never put a CNAME at the apex where MX and TXT must coexist. Also check "
            "that the client is not pinned by /etc/hosts or connection reuse."
        ),
        "followups": [
            {
                "q": "How do you choose a TTL?",
                "a": "Balance failover speed against query load: low (60-300s) for records that may change or fail over, high (hours to a day) for stable ones. Lower it before a planned migration so caches expire sooner, and remember every downstream cache obeys its own copy of the value.",
            },
            {
                "q": "Why can't a CNAME coexist with other records at the same name?",
                "a": "A CNAME says the name is an alias and nothing else may own it - any other record at that owner would be ambiguous. At the zone apex the SOA and NS must exist, so an apex CNAME is invalid; providers offer ALIAS/ANAME or flattened records instead.",
            },
            {
                "q": "Recursive vs iterative resolution?",
                "a": "The stub asks a recursive resolver and expects a final answer - recursion is the service. The resolver itself iterates: it queries root, TLD and authoritative servers, following referrals. A client does not walk the hierarchy itself.",
            },
            {
                "q": "What is DNS rebinding, and how does an SSRF check defend against it?",
                "a": "Attacker-controlled DNS returns a public address during the validation check and a private one when the client connects. Defences: resolve once and connect to the pinned address, validate at connect time in the transport, block private ranges in the HTTP client, or use a proxy that enforces the policy. A check-then-connect gap is exactly the race.",
            },
            {
                "q": "What does negative caching do?",
                "a": "It caches NXDOMAIN/NODATA for the SOA minimum TTL so repeated misses do not hammer the authority. The flip side: a newly created record can stay invisible until the negative entry expires - another 'propagation' delay that is really caching.",
            },
        ],
        "spoken_answer": (
            "DNS is a distributed hierarchical database. The application's stub resolver asks a "
            "recursive resolver, which walks the hierarchy: root refers to the TLD, the TLD refers "
            "to the authoritative server, and the authoritative server returns the record. Every "
            "layer caches for the TTL, which is why a change is not visible until caches expire - "
            "TTL trades freshness for load and failover speed. Records have purposes: A/AAAA "
            "addresses, CNAME aliases, MX mail, TXT verification, NS delegation. A CNAME restarts "
            "the lookup and cannot coexist with other records at the same name. In my demo, five "
            "lookups with TTL 3 cost two authority queries instead of five, and a chained CNAME "
            "costs one query per hop. The same resolution step is a security boundary: SSRF "
            "protection must validate the resolved address, not just the hostname string."
        ),
        "project_drill": [
            {
                "q": "app/coach/company.py _is_public_host calls getaddrinfo and rejects if any address is private. Why check every address instead of the first?",
                "a": "getaddrinfo returns all addresses (IPv4 and IPv6), and the HTTP client may connect to any of them. One private answer is enough to reach the internal network, so the check fails closed: private, loopback, link-local, reserved, multicast or unspecified anywhere means no. Checking only the first address would let a dual-homed name through.",
            },
            {
                "q": "app/coach/company.py fetch_page re-validates is_allowed_url on every redirect hop. Why?",
                "a": "A public URL can 302 to http://169.254.169.254/ (cloud metadata) or http://localhost:8077/ - the classic SSRF bypass. Validating only the original URL is useless because the client follows the redirect. The loop disables automatic redirects, resolves each location, and re-checks scheme, port and host before the next request.",
            },
            {
                "q": "What is the residual DNS risk in that check-then-fetch design?",
                "a": "The hostname is resolved during validation and resolved again by httpx when it connects. Between the two, DNS could return a private address (rebinding), so the check is TOCTOU. Closing it means pinning the validated address for the connection, enforcing the policy in the transport, or routing through a proxy that does. The current code narrows the window but does not eliminate it - knowing that is the difference between 'SSRF-safe' and 'SSRF-hardened'.",
            },
            {
                "q": "app/recruitment/companies.py _is_job_board_host checks any label against known brands. Why any label, and what is the false-positive risk?",
                "a": "Job boards use subdomains - jobs.linkedin.com, in.linkedin.com - so the brand is not always the first label; splitting on dots and testing every label catches them. The trade-off: a legitimate host like linkedin.example.com would be classified as a board. It is a heuristic for routing, not a security boundary, so a false positive costs a wrong classification, not access.",
            },
        ],
        "exercise": (
            "Run the code. Then set the TTL to 1 and to 10 and predict the authority query count "
            "for ten lookups before running. Then change the A record at the authority and show "
            "that the cache keeps serving the old one until expiry."
        ),
        "common_errors": [
            "Expecting DNS changes to be instant",
            "Putting a CNAME at the apex",
            "Assuming a resolver is authoritative",
            "Forgetting IPv6 (AAAA) in reachability checks",
            "Caching forever because 'it rarely changes'",
            "Trusting a hostname check without pinning the resolved address",
        ],
        "modifications": [
            "Add SOA-driven negative caching with its own shorter TTL.",
            "Add round-robin A records and show that clients see different orderings.",
            "Add LRU eviction and compare hit rates with TTL-only caching.",
        ],
        "challenge": (
            "Implement a resolver cache with TTL, negative caching and CNAME-chain caching, then "
            "argue where you would place each cache in a real deployment (browser, OS, resolver, "
            "CDN) and how much staleness each layer adds."
        ),
        "interview": [
            {"q": "What happens when you type a URL into a browser, DNS included?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does TTL affect caching and failover?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is SSRF and how do you prevent it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
