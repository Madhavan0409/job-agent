"""Deep-topic batch AD: DSA, advanced DSA and CS fundamentals.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when the
package is imported. Nothing here imports the application at import time.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "dsa-heap": {
        "depth": "full",
        "intro": (
            "In one sentence: a heap is a complete binary tree stored in an array with a local "
            "order - every parent before its children - so peek is O(1) and push/pop are O(log n). "
            "This lesson builds one from scratch, explains why heapify is O(n), and uses the "
            "bounded-heap top-k pattern and a priority scheduler."
        ),
        "what": (
            "A heap is a complete binary tree stored level by level in an array, with the heap "
            "property: in a min-heap every parent is less than or equal to its children. The root is "
            "therefore the minimum, but the rest of the array is only partially ordered - not sorted."
        ),
        "why": (
            "You often need the minimum repeatedly while the set changes: a scheduler picks the next "
            "task, Dijkstra picks the nearest frontier node, top-k keeps the best k seen so far. A "
            "sorted list has O(1) peek but O(n) insert; a heap gives O(1) peek and O(log n) "
            "push/pop, which is the right trade when the set changes often. Heapify builds a heap "
            "in O(n) because most nodes are near the leaves and need almost no sifting."
        ),
        "where": [
            "Task schedulers and job queues",
            "Top-k / k smallest elements in a stream",
            "Dijkstra's frontier (a priority queue)",
            "Merging k sorted lists",
            "Event-loop timers ordered by due time",
            "Running median with two heaps",
        ],
        "how": [
            "Store the tree in a list: node i has children 2i+1 and 2i+2, and parent (i-1)//2.",
            "push: append at the end, then bubble up while the new value is smaller than its parent.",
            "pop: take the root, move the last element to the root, then sift down by swapping with the smaller child.",
            "The heap property is local: restoring it along the changed path restores it everywhere.",
            "heapify: sift down from the last internal node to index 0 - O(n) total, not O(n log n).",
            "For the k largest, keep a min-heap of size k: its root is the weakest survivor, so it is the one to evict.",
            "Iterating the array is not sorted; only repeated pop yields sorted order (heapsort).",
        ],
        "tradeoffs": [
            "Heap vs sorted list: O(log n) insert instead of O(n), but no binary search or ordered iteration.",
            "Heap vs balanced BST: the heap is simpler and cache-friendlier, but cannot search, delete an arbitrary key or iterate sorted.",
            "Bounded k-heap is O(n log k) time and O(k) memory vs a full sort at O(n log n) - it wins for small k.",
            "Lazy deletion (push duplicates, skip stale pops) is simpler and usually faster than decrease-key, at the cost of extra heap entries.",
            "heapify is O(n) only when all elements are known up front; streaming n pushes stays O(n log n).",
            "Python's heapq is min-only, so max-heaps need negated keys or a wrapper - readable loss for non-numeric keys.",
        ],
        "architecture": [
            "array storage -> index arithmetic -> parent/child relation",
            "push: append -> bubble up -> restore the path",
            "pop: root out -> last leaf to root -> sift down -> restore the path",
            "top-k: bounded min-heap -> evict the root when size > k",
            "priority queue: (priority, tiebreaker, payload) tuples so comparison never reaches the payload",
        ],
        "worked_example": (
            "Pushing 5, 1, 3, 9, 7 leaves the array [1, 5, 3, 9, 7]: 1 bubbled past 5, and 3, 9 and 7 "
            "never violated the property. pop returns 1, moves the last element 7 to the root and sifts "
            "it past 3, giving [3, 5, 7, 9]. Pushing 2 bubbles it all the way to the root: "
            "[2, 3, 7, 9, 5] - visibly not sorted, which is the whole point of the partial order. "
            "Repeated pop gives [2, 3, 5, 7, 9]. Top-3 of [4, 1, 7, 3, 9, 2]: the bounded min-heap ends "
            "as {4, 7, 9}, the root 4 being the next to evict."
        ),
        "skeleton": """import heapq


class MinHeap:
    def __init__(self):
        self.data = []

    def push(self, value):
        # TODO: append, then bubble up while smaller than the parent
        ...

    def pop(self):
        # TODO: take the root, move the last leaf up, then sift down
        ...


heap = MinHeap()
for value in [5, 1, 3, 9, 7]:
    heap.push(value)
# TODO: print the array, pop, print again, push 2, show that iteration is not sorted


def k_largest(values, k):
    # TODO: keep a min-heap of size k, evict the root when it grows
    ...


print("top-3:", k_largest([4, 1, 7, 3, 9, 2], 3))

tasks = [(2, "email"), (1, "deploy"), (3, "report")]
heapq.heapify(tasks)
# TODO: pop the tasks in priority order
""",
        "implementation": """import heapq


class MinHeap:
    def __init__(self):
        self.data = []

    def push(self, value):
        self.data.append(value)
        i = len(self.data) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.data[parent] <= self.data[i]:
                break
            self.data[parent], self.data[i] = self.data[i], self.data[parent]
            i = parent

    def pop(self):
        top, last = self.data[0], self.data.pop()
        if self.data:
            self.data[0] = last
            i = 0
            while True:
                left, right = 2 * i + 1, 2 * i + 2
                smallest = i
                if left < len(self.data) and self.data[left] < self.data[smallest]:
                    smallest = left
                if right < len(self.data) and self.data[right] < self.data[smallest]:
                    smallest = right
                if smallest == i:
                    break
                self.data[i], self.data[smallest] = self.data[smallest], self.data[i]
                i = smallest
        return top


heap = MinHeap()
for value in [5, 1, 3, 9, 7]:
    heap.push(value)
print("array after pushes:", heap.data)
print("pop:", heap.pop())
print("array after pop:", heap.data)
heap.push(2)
print("iterate (not sorted):", heap.data)
print("repeated pop (sorted):", [heap.pop() for _ in range(len(heap.data))])


def k_largest(values, k):
    small = []
    for value in values:
        heapq.heappush(small, value)
        if len(small) > k:
            heapq.heappop(small)
    return sorted(small, reverse=True)


print("top-3:", k_largest([4, 1, 7, 3, 9, 2], 3))

tasks = [(2, "email"), (1, "deploy"), (3, "report")]
heapq.heapify(tasks)
print("scheduler:", [heapq.heappop(tasks)[1] for _ in range(len(tasks))])
""",
        "line_notes": [
            "push appends first, so the new value is a leaf: only the path to the root can violate the property.",
            "Bubble-up stops at the first parent that is already smaller - everything above it was valid before.",
            "pop takes the root, then fills the hole with the last leaf instead of shifting the array.",
            "Sift-down swaps with the smaller child; swapping with the larger one would leave the smaller child above its new parent.",
            "The break when smallest == i is the local proof: both children are larger, and the rest of the heap was already valid.",
            "heapify is O(n) because the bottom half of the array are leaves and cost nothing.",
            "k_largest keeps a min-heap on purpose: the root is the weakest of the current best k, so it is the eviction candidate.",
            "The scheduler tuples compare priority first; the name is only compared on equal priorities.",
        ],
        "expected_output": """array after pushes: [1, 5, 3, 9, 7]
pop: 1
array after pop: [3, 5, 7, 9]
iterate (not sorted): [2, 3, 7, 9, 5]
repeated pop (sorted): [2, 3, 5, 7, 9]
top-3: [9, 7, 4]
scheduler: ['deploy', 'email', 'report']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A scheduler starts returning tasks in the wrong order after a new task type is added. "
            "The heap is a min-heap of (priority, name) tuples, but one call site pushes "
            "(priority, task_dict): with equal priorities Python compares the dicts and raises "
            "TypeError, and with an object that defines __lt__ it silently compares payloads "
            "instead of priorities. Diagnose by printing the heap array and the type of every "
            "element, and by grepping every push site for the tuple shape - the heap cannot tell you "
            "which element is malformed. Fix by pushing one uniform shape, "
            "(priority, sequence, payload), where sequence is a monotonically increasing int: ties "
            "become FIFO and the payload is never compared. A second bug: mutating an element that "
            "is already in the heap (changing its priority field) does not re-sift it - remove and "
            "re-push, or use a wrapper with an index and decrease-key. Verify with a test that pushes "
            "equal priorities and asserts insertion order."
        ),
        "followups": [
            {
                "q": "Why is heapify O(n) when n pushes cost O(n log n)?",
                "a": "Sift-down cost is proportional to the height of the node. About n/2 nodes are leaves at height 0, n/4 have height 1, n/8 height 2, and so on: the total is sum h/2^h, which converges to a constant, so O(n). Repeated push pays O(log n) per element because each bubble-up can climb the full height. heapify exploits that most nodes are already near the bottom.",
            },
            {
                "q": "Why does top-k largest use a min-heap, not a max-heap?",
                "a": "The heap holds the k best seen so far, and you need the weakest survivor at the root to decide whom to evict when a better element arrives. In a min-heap over the k largest, the root is the smallest of them. A max-heap puts the best at the root, so you cannot cheaply find what to discard.",
            },
            {
                "q": "What is the difference between a heap and a priority queue?",
                "a": "A priority queue is the abstract data type - insert with a priority, extract the highest priority. A heap is one implementation; a sorted list, a balanced BST or a bucket queue are others. Python's heapq is a heap; queue.PriorityQueue wraps it with locking for threads.",
            },
            {
                "q": "How do you implement a max-heap in Python?",
                "a": "heapq is min-only, so negate numeric keys, push a wrapper with reversed __lt__, or use (-priority, ...) tuples. Negation does not work for strings; a wrapper or a small class is cleaner. Never reverse-sort after every push - that throws away the O(log n) property.",
            },
            {
                "q": "Why can iterating a heap give an unsorted sequence?",
                "a": "The heap property orders each parent against its children only - not siblings or cousins - and the array is a level-order layout of that partial order. Only repeatedly popping the root maintains the invariant and yields sorted output, which is exactly heapsort.",
            },
        ],
        "spoken_answer": (
            "A heap is a complete binary tree in an array with the heap property - each parent before "
            "its children - so the minimum is at the root in O(1), while push and pop restore the "
            "property along one path in O(log n). Push bubbles up; pop moves the last leaf to the root "
            "and sifts down with the smaller child. heapify is O(n) because most nodes are leaves, and "
            "the work sums to a constant per level. The classic applications are top-k with a bounded "
            "min-heap - O(n log k) - Dijkstra's frontier and schedulers. The traps are assuming "
            "iteration is sorted, mutating an element already in the heap, and comparing tuples that "
            "fall through to an unorderable payload, so I always push (priority, sequence, payload). "
            "In Python heapq is min-only; a max-heap is negated keys or a wrapper."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py's dsa-heap implementation keeps a min-heap of size k for the k largest, then returns sorted(heap, reverse=True). Why is the final sort needed?",
                "a": "The heap only guarantees that its root is the smallest survivor; the internal order of the k elements is arbitrary. The set is correct, the order is not, so the final sort restores descending order at O(k log k) - negligible next to the O(n log k) scan. See dsa-heap.",
            },
            {
                "q": "app/coach/content/deep_part_r.py's event-loop timers push (due, sequence, callback). Why the sequence field?",
                "a": "Two timers with the same due time would otherwise compare callbacks, and functions are not orderable, so heapq raises TypeError. The monotonically increasing sequence makes ties FIFO and keeps tuple comparison from ever reaching the payload. It is the stable-priority-queue pattern. See deep_part_r.py, key js-event-loop.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's cs-heap example negates values in k_smallest. What does the negation change?",
                "a": "heapq is a min-heap, so -value turns it into a max-heap: the root is the largest of the kept values, which is exactly the one to evict when keeping the k smallest. The sign is flipped again on output. It is the mirror image of the k-largest lesson. See cs-heap.",
            },
            {
                "q": "app/coach/content/coding.py's kth-largest exercise solves with heapq.nlargest(k, nums)[-1]. Why is that correct and what is its complexity?",
                "a": "nlargest returns the k largest in descending order, so index k-1 is the k-th largest. It runs in O(n log k) with a bounded heap (falling back to a full sort for small n). The naive sorted(nums)[-k] is O(n log n); for small k the heap is better. See the exercise py-kth-largest.",
            },
            {
                "q": "The dsa-heap trace says top-2 largest of [1, 9, 3, 7] keeps [7, 9] with the min at 7. Walk the heap.",
                "a": "1 -> [1]; 9 -> [1, 9]; 3 -> push [1, 3, 9], pop 1 -> [3, 9]; 7 -> push [3, 7, 9], pop 3 -> [7, 9]. The root 7 is the smallest survivor and the next to be evicted. See dsa-heap.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the heap.push(2) line and predict the "
            "next two prints before running. Then replace the bounded heap in k_largest with "
            "sorted(values, reverse=True)[:k] and compare both the result and the complexity."
        ),
        "common_errors": [
            "Iterating a heap and expecting sorted order",
            "Assuming the array is sorted after heapify",
            "Using a max-heap where a bounded min-heap is needed for top-k",
            "Mutating an element already inside the heap",
            "Comparing tuples that fall through to an unorderable payload",
        ],
        "modifications": [
            "Replace heapq in k_largest with your MinHeap and confirm the same output.",
            "Implement heappushpop and use it to halve the operations in top-k.",
            "Add a task with the same priority as another and check the tie order.",
            "Implement heapsort with MinHeap and compare with sorted().",
        ],
        "challenge": (
            "Implement a running median with two heaps - a max-heap for the lower half and a "
            "min-heap for the upper half - keeping their sizes within one. Prove that each push is "
            "O(log n) and explain why a sorted list is O(n) per push."
        ),
        "interview": [
            {"q": "Why is heapify O(n) but n pushes O(n log n)?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Merge k sorted lists - which structure?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Find the k-th largest element in a stream.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-graph-bfs-dfs": {
        "depth": "full",
        "intro": (
            "In one sentence: BFS and DFS visit every reachable vertex and edge once in O(V+E) - "
            "BFS with a queue gives shortest unweighted paths, DFS with a stack gives depth order, "
            "components and cycle structure. This lesson implements both iteratively, then applies "
            "them to a grid."
        ),
        "what": (
            "A graph is vertices plus edges. Traversing it means visiting every reachable vertex "
            "exactly once. BFS uses a FIFO queue and expands level by level, so the first time it "
            "reaches a vertex it is via a path with the fewest edges. DFS uses a stack or recursion "
            "and goes as deep as possible before backtracking."
        ),
        "why": (
            "Many problems are graphs in disguise - dependency graphs, grids, state machines, "
            "social networks - and O(V+E) traversal with adjacency lists is the primitive under "
            "shortest paths, cycle detection, topological order and connectivity. The visited set "
            "is the difference between a correct traversal and an infinite loop on a cycle."
        ),
        "where": [
            "Shortest path in an unweighted graph or maze",
            "Number of islands / flood fill on a grid",
            "Dependency ordering (topological sort)",
            "Cycle detection in directed and undirected graphs",
            "Connected components and clustering",
            "Web crawling and friend-of-friend suggestions",
        ],
        "how": [
            "Represent the graph as adjacency lists: dict[node, list[node]] - O(V+E) memory for sparse graphs.",
            "BFS: queue, mark a node when you enqueue it, and record distance as parent distance + 1.",
            "DFS: stack (or recursion), mark when you pop/enter, and push neighbours in reverse for natural order.",
            "Both are O(V+E) with adjacency lists; a matrix representation costs O(V^2) to scan.",
            "Components: run the traversal from every unvisited node and count the starts.",
            "A grid is a graph: each cell is a vertex with up to four neighbours, and out-of-bounds is the edge check.",
            "Kahn's algorithm is BFS over in-degrees - topological order falls out of the same loop.",
        ],
        "tradeoffs": [
            "Adjacency list vs matrix: the list is O(V+E) memory with fast neighbour iteration; the matrix gives O(1) edge lookup and wins for dense graphs.",
            "BFS vs DFS: BFS gives shortest unweighted paths and uses O(width) memory; DFS gives depth order and paths with O(depth) memory.",
            "Mark on enqueue vs dequeue: enqueue is required for BFS distances and avoids duplicates; dequeue marking still visits correctly but can enqueue a node once per edge.",
            "Recursive DFS is concise but hits the recursion limit on deep graphs; iterative has no such limit.",
            "Neighbour order changes traversal order but not correctness - unless something depends on the order.",
            "BFS on a weighted graph is wrong; that is Dijkstra's job.",
        ],
        "architecture": [
            "graph: adjacency list (or grid with implicit neighbours)",
            "frontier: deque for BFS, stack for DFS",
            "visited: set, or a distance dict that doubles as one",
            "BFS loop: pop -> relax neighbours -> enqueue",
            "DFS loop: pop -> visit -> push neighbours",
            "components: outer loop over all vertices",
        ],
        "worked_example": (
            "Graph {1: [2, 3], 2: [4], 3: [4], 4: [], 7: []} traversed from 1: BFS gives "
            "{1: 0, 2: 1, 3: 1, 4: 2} - the first path to 4 is 1-2-4 or 1-3-4, both two edges. "
            "Iterative DFS pushes neighbours reversed, so it visits 1, 2, 4, 3: deep before wide. "
            "Vertex 7 is never reached from 1, so the outer component loop counts a second start: "
            "components = 2. On the grid ['11000', '11010', '00110'] the row-2 cells at columns 2 "
            "and 3 connect upward to the row-1 cell at column 3, so there are exactly two islands."
        ),
        "skeleton": """from collections import deque


def bfs(graph, start):
    # TODO: distance dict doubles as visited; mark on enqueue
    ...


def dfs(graph, start, seen=None):
    # TODO: explicit stack, skip nodes already seen
    ...


def components(graph):
    # TODO: count how many times a traversal starts
    ...


graph = {1: [2, 3], 2: [4], 3: [4], 4: [], 7: []}
print("BFS distances:", bfs(graph, 1))
print("DFS order:", dfs(graph, 1))
print("components:", components(graph))

GRID = ["11000", "11010", "00110"]


def islands(grid):
    # TODO: BFS from every unseen land cell, mark cells when enqueued
    ...


print("islands:", islands(GRID))
""",
        "implementation": """from collections import deque


def bfs(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbour in graph.get(node, []):
            if neighbour not in dist:
                dist[neighbour] = dist[node] + 1
                queue.append(neighbour)
    return dist


def dfs(graph, start, seen=None):
    seen = set() if seen is None else seen
    stack, order = [start], []
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        order.append(node)
        stack.extend(reversed(graph.get(node, [])))
    return order


def components(graph):
    seen, count = set(), 0
    for node in graph:
        if node not in seen:
            count += 1
            dfs(graph, node, seen)
    return count


graph = {1: [2, 3], 2: [4], 3: [4], 4: [], 7: []}
print("BFS distances:", bfs(graph, 1))
print("DFS order:", dfs(graph, 1))
print("components:", components(graph))

GRID = ["11000", "11010", "00110"]


def islands(grid):
    rows, cols = len(grid), len(grid[0])
    seen, count = set(), 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1" or (r, c) in seen:
                continue
            count += 1
            queue = deque([(r, c)])
            seen.add((r, c))
            while queue:
                x, y = queue.popleft()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == "1" and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        queue.append((nx, ny))
    return count


print("islands:", islands(GRID))
""",
        "line_notes": [
            "dist doubles as the visited set: a node in dist has been discovered, so it is never enqueued twice.",
            "Marking on enqueue, not on dequeue, is what keeps BFS distances correct and the queue small.",
            "popleft on a deque is O(1); list.pop(0) would make BFS O(V^2).",
            "The distance is written from the parent at discovery time - BFS discovers in nondecreasing order.",
            "The iterative DFS uses an explicit stack, so a deep graph cannot hit the recursion limit.",
            "reversed(neighbours) makes the stack visit them in the order written - it changes the output, not correctness.",
            "seen is passed in, so the component loop reuses one set across starting points.",
            "In the grid, each cell is a vertex and the four offsets are edges; marking on enqueue stops the same island being counted twice.",
        ],
        "expected_output": """BFS distances: {1: 0, 2: 1, 3: 1, 4: 2}
DFS order: [1, 2, 4, 3]
components: 2
islands: 2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A number-of-islands function returns 3 instead of 2 on a grid where one island has a "
            "narrow connection. The code marks a cell visited only when it is dequeued, and the "
            "outer loop checks the visited set before starting a new BFS - so a cell enqueued from "
            "two directions is processed twice and its neighbours counted under two starts. "
            "Diagnose by printing the grid with the visit order per island, or by counting enqueues "
            "against unique cells. Fix by marking on enqueue and testing the visited set before "
            "enqueue, then property-test BFS distances against brute force on tiny graphs. A second "
            "classic: recursive DFS without a visited set loops forever on a cycle - print the path "
            "stack to see the repeat, and mark on entry. For a directed graph, remember that "
            "'visited' alone cannot detect cycles; you need the on-the-path state."
        ),
        "followups": [
            {
                "q": "Why does BFS give shortest paths only when edges are unweighted?",
                "a": "BFS visits vertices in nondecreasing distance order: the queue holds distance d vertices before any d+1. So the first discovery of a vertex is minimal in edge count. With weights, a path with more edges can be cheaper, and the frontier order no longer matches cost - that is exactly what Dijkstra's priority queue fixes.",
            },
            {
                "q": "Why mark visited on enqueue instead of dequeue in BFS?",
                "a": "Marking on enqueue guarantees each vertex enters the queue at most once, so the queue stays O(V) and the distance is set exactly when discovered. Marking on dequeue still visits correctly if duplicates are skipped, but a vertex can be enqueued once per incoming edge - O(E) extra memory and work - and writing the distance on dequeue can overwrite a good value with a worse one.",
            },
            {
                "q": "Recursive DFS vs iterative - when does it matter?",
                "a": "Recursion depth equals the longest path, so a chain of 100k vertices exceeds Python's default limit of about 1000. The iterative version has no such limit and makes the grey/black states explicit for cycle detection. Recursion is clearer for trees and small graphs.",
            },
            {
                "q": "How do you detect a cycle in a directed graph?",
                "a": "DFS with three colours: white unvisited, grey on the current path, black finished. An edge to a grey node is a back edge and proves a cycle. In an undirected graph, a revisit that is not the parent proves a cycle. Kahn's algorithm is the alternative: if the topological order has fewer than V vertices, a cycle remains.",
            },
            {
                "q": "When do you use a matrix representation instead of adjacency lists?",
                "a": "When the graph is dense (E close to V^2), when you need O(1) edge existence checks, or when the algorithm is naturally matrix-based, like Floyd-Warshall or transitive closure. For sparse graphs the list saves memory and iteration time; a grid is effectively a matrix with implicit neighbours.",
            },
        ],
        "spoken_answer": (
            "BFS and DFS are the two ways to traverse a graph in O(V+E) with adjacency lists. BFS uses "
            "a FIFO queue, expands level by level and therefore finds shortest paths in edge count - "
            "marking on enqueue is what makes that correct. DFS uses a stack or recursion, goes deep "
            "first, and is the natural tool for components, paths, cycle detection and topological "
            "order via post-order. The visited set is mandatory: without it a cycle loops forever. "
            "Grids are graphs in disguise - cells are vertices and the four offsets are edges - so "
            "number-of-islands is just BFS with a two-dimensional key. The trade-offs are memory "
            "O(width) for BFS versus O(depth) for DFS, and recursion depth for DFS, which is why the "
            "iterative stack version matters. On weighted graphs BFS is simply wrong - that is "
            "Dijkstra."
        ),
        "project_drill": [
            {
                "q": "app/coach/prep.py's _prereq_order is a DFS that appends a topic after visiting its prerequisites. Why does that produce a valid order?",
                "a": "A node is emitted only after all its prerequisites are emitted, which is exactly the post-order property. The seen set is marked at entry, so a shared prerequisite is visited once. Note it silently tolerates cycles - the seen set stops the recursion - so it produces an order but not a proof that one exists. See app/coach/prep.py.",
            },
            {
                "q": "app/coach/content/__init__.py's validate() runs a DFS with separate visiting and visited sets over prerequisites. What does the visiting set catch that a plain visited set would not?",
                "a": "visiting holds the nodes on the current path: meeting one again means a cycle. visited holds finished nodes, which are safe to skip. A single visited set cannot distinguish on-the-path from done, so it would either miss the cycle or re-walk shared subgraphs exponentially. See app/coach/content/__init__.py.",
            },
            {
                "q": "app/coach/content/advanced_dsa.py's adv-topological-sort uses Kahn's algorithm with a deque. Why does it check len(order) == len(indegree)?",
                "a": "Kahn repeatedly removes zero in-degree vertices. In a cycle every vertex keeps a positive in-degree, so it never enters the queue and the order comes out short - returning [] signals the cycle. It is BFS-based cycle detection. See adv-topological-sort.",
            },
            {
                "q": "app/coach/content/coding.py's course-schedule exercise also uses Kahn's algorithm. Why is the leftover count the impossibility criterion?",
                "a": "A leftover course has a prerequisite chain that depends on itself - a cycle - so it can never be taken. seen == num_courses means every node was peeled off. See the exercise py-course-schedule.",
            },
            {
                "q": "dsa-graph-bfs-dfs declares dsa-queue-deque as a prerequisite. Why does BFS need the queue topic?",
                "a": "BFS is defined by FIFO order, and popleft on a deque is O(1). With list.pop(0) each dequeue shifts the rest of the list and the traversal degrades to O(V^2) in the worst case. See dsa-queue-deque.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change stack.extend(reversed(...)) to "
            "stack.extend(...) and predict the DFS order before running. Then add an edge 7-1 and "
            "explain why components drops to 1."
        ),
        "common_errors": [
            "Forgetting the visited set and looping forever on a cycle",
            "Marking visited after exploring neighbours instead of before",
            "Using BFS for shortest paths on a weighted graph",
            "Assuming DFS gives shortest paths",
            "Using a list as a queue with pop(0), which is O(n)",
        ],
        "modifications": [
            "Replace the iterative DFS with a recursive one and compare the orders.",
            "Add path reconstruction to BFS with a parent dict and print one shortest path.",
            "Add directed cycle detection with three colours.",
            "Turn the grid into an adjacency list and run the same BFS.",
        ],
        "challenge": (
            "Implement word ladder: the shortest transformation sequence between two words using a "
            "dictionary, and prove that the first time BFS reaches the target it is the shortest "
            "sequence."
        ),
        "interview": [
            {"q": "Number of islands in a grid - BFS or DFS?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Detect a cycle in a directed graph.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why does BFS find the shortest unweighted path?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-dijkstra": {
        "depth": "full",
        "intro": (
            "In one sentence: Dijkstra grows a settled set from the start, always finalising the "
            "unsettled vertex with the smallest known distance and relaxing its edges - correct "
            "because non-negative weights mean the smallest frontier distance can never improve. "
            "This lesson implements it with a heap, reconstructs the path, and shows the exact "
            "counterexample where a negative edge breaks it."
        ),
        "what": (
            "Dijkstra computes single-source shortest paths on a graph with non-negative edge "
            "weights. It maintains a tentative distance for every vertex, repeatedly settles the "
            "smallest one, and relaxes its outgoing edges. With a binary heap the cost is "
            "O((V+E) log V)."
        ),
        "why": (
            "BFS only counts edges; when edges carry costs - latency, distance, price - the "
            "fewest-edge path is not the cheapest. The key insight is that with non-negative weights "
            "the smallest frontier distance is provably final: any other route to that vertex must "
            "pass through a vertex with an even larger distance and then add weight. That greedy "
            "invariant turns a heap into a correct shortest-path engine."
        ),
        "where": [
            "Routing and maps",
            "Network latency paths",
            "Cost minimisation in logistics",
            "Flight and connection search",
            "Game pathfinding on weighted terrain",
            "Cheapest next step in resource allocation",
        ],
        "how": [
            "dist[start] = 0, every other vertex is infinity, and push (0, start).",
            "Pop the smallest (distance, vertex) from the heap.",
            "If the popped distance is greater than the stored one, it is a stale entry - skip it.",
            "Otherwise the vertex is settled: no later path can improve it, because weights are non-negative.",
            "For each neighbour, relax: if dist[u] + w < dist[v], update dist[v] and push (dist[v], v).",
            "Store prev[v] = u on every successful relaxation to reconstruct the path.",
            "Stop early when the target is popped, if only one target matters.",
            "Negative edges break the invariant - switch to Bellman-Ford, which also detects negative cycles.",
        ],
        "tradeoffs": [
            "Binary heap: O((V+E) log V) and simple; a Fibonacci heap is O(E + V log V) in theory but rarely worth it in practice.",
            "Lazy deletion (push duplicates, skip stale) is simpler than decrease-key and usually faster in Python - the cost is memory for duplicates.",
            "Early exit saves work for one target but not for all-pairs.",
            "On dense graphs an O(V^2) array implementation can beat the heap by avoiding log factors.",
            "Dijkstra fails on negative edges; Bellman-Ford is O(VE) and also detects negative cycles.",
            "On a DAG, topological order plus one relaxation pass is O(V+E) and even handles negative edges.",
        ],
        "architecture": [
            "dist: best known distance per vertex",
            "prev: parent pointers for path reconstruction",
            "pq: min-heap of (distance, vertex) - may contain stale entries",
            "settled: vertices whose distance is final",
            "relax(u, v, w): dist[u] + w < dist[v] -> update and push",
        ],
        "worked_example": (
            "Graph A->B 2, A->C 5, B->C 1, B->D 7, C->D 2. Pop A(0): B=2, C=5. Pop B(2): C=3, D=9. "
            "Pop C(3): D=5. Pop D(5). The C entry at distance 5, pushed from A, is popped later and "
            "skipped as stale - twice in total, C and D - the price of lazy deletion. The shortest "
            "path A->D is A, B, C, D. Now add a -4 edge: S->A 2, S->B 5, B->A -4, A->T 2. Textbook "
            "Dijkstra settles A at 2, then T at 4, then B at 5 improves A to 1 - but A is already "
            "settled, so T stays 4. Bellman-Ford relaxes V-1 times and finds T = 3."
        ),
        "skeleton": """import heapq


def dijkstra(graph, start):
    dist = {start: 0}
    prev = {}
    pq = [(0, start)]
    while pq:
        d, node = heapq.heappop(pq)
        # TODO: skip stale entries
        # TODO: relax each neighbour and record prev
        ...
    return dist, prev


def path(prev, start, target):
    # TODO: walk prev backwards, then reverse
    ...


graph = {
    "A": [("B", 2), ("C", 5)],
    "B": [("C", 1), ("D", 7)],
    "C": [("D", 2)],
    "D": [],
}
dist, prev = dijkstra(graph, "A")
print("distances:", dist)
print("path A->D:", path(prev, "A", "D"))
""",
        "implementation": """import heapq


def dijkstra(graph, start):
    dist = {start: 0}
    prev = {}
    pq = [(0, start)]
    settled, stale = [], 0
    while pq:
        d, node = heapq.heappop(pq)
        if d > dist.get(node, float("inf")):
            stale += 1
            continue
        settled.append(node)
        for neighbour, weight in graph.get(node, []):
            candidate = d + weight
            if candidate < dist.get(neighbour, float("inf")):
                dist[neighbour] = candidate
                prev[neighbour] = node
                heapq.heappush(pq, (candidate, neighbour))
    return dist, prev, settled, stale


def path(prev, start, target):
    out = [target]
    while out[-1] != start:
        out.append(prev[out[-1]])
    return out[::-1]


graph = {
    "A": [("B", 2), ("C", 5)],
    "B": [("C", 1), ("D", 7)],
    "C": [("D", 2)],
    "D": [],
}
dist, prev, settled, stale = dijkstra(graph, "A")
print("distances:", dist)
print("settled order:", settled)
print("stale pops skipped:", stale)
print("path A->D:", path(prev, "A", "D"))


def dijkstra_settled(graph, start):
    dist = {start: 0}
    done = set()
    pq = [(0, start)]
    while pq:
        d, node = heapq.heappop(pq)
        if node in done:
            continue
        done.add(node)
        for neighbour, weight in graph.get(node, []):
            candidate = d + weight
            if candidate < dist.get(neighbour, float("inf")):
                dist[neighbour] = candidate
                heapq.heappush(pq, (candidate, neighbour))
    return dist


def bellman_ford(graph, start):
    nodes = list(graph)
    for edges in graph.values():
        for node, _ in edges:
            if node not in nodes:
                nodes.append(node)
    dist = {node: float("inf") for node in nodes}
    dist[start] = 0
    for _ in range(len(nodes) - 1):
        for node, edges in graph.items():
            for neighbour, weight in edges:
                if dist[node] + weight < dist[neighbour]:
                    dist[neighbour] = dist[node] + weight
    return dist


bad = {"S": [("A", 2), ("B", 5)], "A": [("T", 2)], "B": [("A", -4)], "T": []}
print("dijkstra with a -4 edge:", dijkstra_settled(bad, "S"))
print("bellman-ford:", bellman_ford(bad, "S"))
""",
        "line_notes": [
            "The heap holds tentative distances: the same vertex can appear several times.",
            "The stale check replaces decrease-key: an outdated entry has d larger than the current best.",
            "A pop that survives the check is final - the greedy invariant holds only for non-negative weights.",
            "Relaxation compares against dist.get(neighbour, inf), so unseen vertices need no initialisation.",
            "prev is overwritten only on a strict improvement, so it ends as a shortest-path tree.",
            "path walks prev backwards and reverses - it assumes the target was reachable.",
            "dijkstra_settled is the textbook version with a done set; the -4 edge shows why a finalised vertex cannot be re-opened.",
        ],
        "expected_output": """distances: {'A': 0, 'B': 2, 'C': 3, 'D': 5}
settled order: ['A', 'B', 'C', 'D']
stale pops skipped: 2
path A->D: ['A', 'B', 'C', 'D']
dijkstra with a -4 edge: {'S': 0, 'A': 1, 'B': 5, 'T': 4}
bellman-ford: {'S': 0, 'A': 1, 'B': 5, 'T': 3}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A routing service returns a path that is not the cheapest, only for graphs with "
            "discount edges that can be negative. The code uses Dijkstra with a settled set, so a "
            "vertex popped early is never revisited even when a later negative edge lowers its "
            "distance - distances look plausible, which is why it hides in review. Diagnose by "
            "comparing against Bellman-Ford on the same small graph: the first vertex whose two "
            "distances differ is the one that was settled too early. Do not fix it by re-pushing "
            "and hoping: with a settled set the answer stays wrong, and without one a negative "
            "cycle makes it loop. Fix by validating the input weights and switching to Bellman-Ford "
            "(or Johnson's algorithm for all pairs), and add a test with a known negative edge. A "
            "second bug: the stale check compares against dist[node] but the relaxation uses d - "
            "with duplicates, that mixes an old distance with a new one."
        ),
        "followups": [
            {
                "q": "Why can Dijkstra settle a vertex once it is popped?",
                "a": "At pop time d is the minimum in the heap. Any undiscovered route to that vertex must pass through some unsettled vertex w with dist[w] >= d, and with non-negative edges the rest of the route only adds weight - so it cannot be cheaper than d. That is the greedy proof, and a negative edge breaks exactly the 'only adds weight' step.",
            },
            {
                "q": "Why doesn't the stale-entry check need a decrease-key operation?",
                "a": "Pushing a duplicate whenever a distance improves means the heap holds old and new entries. The old one, when popped, has d greater than dist[v] and is skipped. You trade memory for simplicity: at most O(E) entries, with no index bookkeeping to reorder in place. Python's heapq does not support decrease-key anyway.",
            },
            {
                "q": "What changes if you only need the shortest path to one target?",
                "a": "Stop when the target is popped - it is settled at that moment. Worst-case nothing changes, but on average you explore less. Path reconstruction still walks prev from the target back to the start.",
            },
            {
                "q": "When is Bellman-Ford the right choice?",
                "a": "When edges can be negative - currency arbitrage, difference constraints, some DP-on-graph formulations - or when you need negative-cycle detection: after V-1 rounds, any edge that can still relax proves a negative cycle. It costs O(VE), so use it only when Dijkstra's precondition fails.",
            },
            {
                "q": "How do you reconstruct the path, not just the distance?",
                "a": "Keep prev[v] = u on every successful relaxation. At the end, walk back from the target through prev until the start and reverse. Because prev is overwritten only by a strictly better distance, the chain is the final shortest-path tree - and if the target is unreachable, prev has no entry and you report that instead.",
            },
        ],
        "spoken_answer": (
            "Dijkstra finds single-source shortest paths when edge weights are non-negative. It "
            "keeps tentative distances in a min-heap, pops the smallest, settles it - and that "
            "settlement is final because any other route would pass through a vertex at least as far "
            "away and then add non-negative weight. From the settled vertex it relaxes neighbours: if "
            "the new distance is smaller, update and push. Stale heap entries are skipped by "
            "comparing the popped distance with the stored one, which is lazy decrease-key. With a "
            "binary heap it is O((V+E) log V); path reconstruction uses a prev map. The precondition "
            "is the whole story: one negative edge and a settled vertex can still improve, so the "
            "answer is wrong - Bellman-Ford, O(VE), is the fallback and also detects negative cycles. "
            "On a DAG, topological order gives O(V+E) even with negative edges."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/advanced_dsa.py's dijkstra skips entries with d > dist.get(node, inf). What bug does that prevent?",
                "a": "Without it a stale heap entry would relax neighbours using an outdated, larger distance. With non-negative weights that cannot improve anything, but it wastes work and in the settled-set variant would process the vertex twice. The check is the lazy-deletion contract. See adv-dijkstra.",
            },
            {
                "q": "app/coach/prep.py's _prereq_order uses DFS topological order, not Dijkstra. Why is that right here?",
                "a": "The prerequisite graph is a DAG with no costs to minimise - you need a valid order, not shortest paths. Topological sort is O(V+E) and produces exactly that; Dijkstra would be O((V+E) log V) for nothing. On a weighted DAG, processing in topological order and relaxing once is the O(V+E) shortest-path algorithm. See app/coach/prep.py.",
            },
            {
                "q": "app/coach/content/deep_part_r.py's event-loop timers use a heap keyed by (due, sequence). How is that the same structure as Dijkstra's frontier?",
                "a": "Both are priority queues of 'next thing to process' ordered by a numeric key - due time versus tentative distance. Both need deterministic tie-breaking and both tolerate stale entries when a key improves after insertion. The difference: timers are popped once when due, while Dijkstra may pop an outdated copy. See deep_part_r.py, key js-event-loop.",
            },
            {
                "q": "app/coach/content/dsa.py's dsa-graph-bfs-dfs calls BFS 'shortest unweighted'. What exactly does Dijkstra add?",
                "a": "A priority queue keyed by accumulated weight instead of a FIFO queue keyed by edge count. BFS is Dijkstra when every weight is 1: the heap degenerates to a queue. That is why the graph topic is the prerequisite - the frontier idea is identical, only the ordering rule changes. See dsa-graph-bfs-dfs.",
            },
            {
                "q": "adv-dijkstra declares dsa-queue-deque as a prerequisite even though it uses a heap. Why?",
                "a": "The frontier abstraction comes from BFS: pop the frontier, relax neighbours, push. Dijkstra swaps the deque for a heap but keeps the loop. The prerequisite captures the shared algorithm shape, not the data structure. See dsa-queue-deque.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add an edge D->B of weight 1 and predict all distances "
            "before running. Then remove the stale-entry check and explain why the distances still "
            "happen to be correct here while the settled list is not."
        ),
        "common_errors": [
            "Using Dijkstra with negative edges",
            "Forgetting the stale-entry check",
            "Relaxing with the stale distance d instead of dist[node]",
            "Assuming the heap gives sorted final distances without popping",
            "Using BFS distances on a weighted graph",
        ],
        "modifications": [
            "Replace the heap with a sorted list and compare asymptotics on a denser graph.",
            "Add early exit for a target and report how many vertices were settled.",
            "Run Bellman-Ford on a graph with a negative cycle and show the detection step.",
            "Process a DAG in topological order and compare with Dijkstra.",
        ],
        "challenge": (
            "Given cities with flight prices, return the cheapest path and its price. Then handle a "
            "negative price edge by switching to Bellman-Ford - and detect when a negative cycle "
            "makes the answer meaningless."
        ),
        "interview": [
            {"q": "Why does Dijkstra fail with a negative edge?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you reconstruct the path, not just the distance?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Dijkstra vs Bellman-Ford vs BFS - when do you use each?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-kmp": {
        "depth": "full",
        "intro": (
            "In one sentence: KMP searches a pattern in a text in O(n + m) by precomputing the "
            "pattern's longest prefix-suffix table and falling back to the longest border on a "
            "mismatch - never re-reading a text character. This lesson builds the table, runs the "
            "search, compares with naive matching, and reuses the table to find the shortest "
            "repeating unit."
        ),
        "what": (
            "KMP finds every occurrence of a pattern in a text in O(n + m). For every prefix of the "
            "pattern it precomputes the length of the longest proper prefix that is also a suffix - "
            "the LPS or prefix function. On a mismatch it falls back to that border instead of "
            "restarting at the next text position."
        ),
        "why": (
            "The naive search compares the pattern at every text position, which is O(n*m) on "
            "adversarial input like 'aaaa...a' with pattern 'aaab'. The wasted work is re-comparing "
            "characters already known to match. The border table captures exactly how much of the "
            "current match survives a mismatch, so each text character is read at most once and the "
            "pattern index only moves backward along borders - amortised O(1) per character."
        ),
        "where": [
            "Log pattern search",
            "DNA and protein sequence matching",
            "Text editors and grep-family tools",
            "Plagiarism and similarity checks",
            "Shortest repeating unit / period of a string",
            "Streaming pattern detection",
        ],
        "how": [
            "Build lps for the pattern: lps[i] is the longest proper prefix of pattern[0..i] that is also its suffix.",
            "Construction: i scans forward and length tracks the current border; on a match both advance.",
            "On a table mismatch, fall back length = lps[length - 1] until it is 0, then advance i.",
            "Search: i over the text, j over the pattern; while j and text[i] != pattern[j], j = lps[j - 1].",
            "On equality advance j; when j == m, record i - m + 1 and set j = lps[j - 1] to keep overlaps.",
            "Total is linear because i never decreases and every j decrease is bounded by a previous increase.",
            "The table depends only on the pattern, so it is reused across many texts.",
            "The last LPS value gives the longest border; n - border is the period when it divides n.",
        ],
        "tradeoffs": [
            "O(m) preprocessing pays off for long texts or a reused pattern; for one short search Python's built-in find, written in C, wins in practice.",
            "KMP guarantees worst-case linear time; Rabin-Karp is simpler but has hash collisions and expected-case timing.",
            "The Z-algorithm gives the same complexity with a different table; KMP's prefix function is also useful on its own for borders and periods.",
            "The LPS table is O(m) memory - fine for patterns, wasteful for very large needles.",
            "Boyer-Moore-Horspool often skips characters and is faster on natural text, but needs more rules for a good worst case.",
        ],
        "architecture": [
            "pattern -> prefix-function table lps[0..m-1]",
            "search state: i (text index), j (matched prefix length)",
            "mismatch: j -> lps[j-1] (next-longest border)",
            "match: j += 1; if j == m: report i-m+1, then j -> lps[j-1]",
            "reuse: build once per pattern, search per text",
        ],
        "worked_example": (
            "Pattern 'abab' has lps [0, 0, 1, 2]: at index 3 the string 'abab' has border 'ab' of "
            "length 2. In text 'abababcabab' the first match is at 0; after it j falls back to 2, so "
            "the overlapping match at 2 is found without re-reading the text, and then the one at 7. "
            "The naive search agrees here but re-compares from scratch at every start. For "
            "'abcabcabc' the last LPS is 6, so period = 9 - 6 = 3 and the shortest repeating unit is "
            "'abc'."
        ),
        "skeleton": """def lps_table(pattern):
    lps = [0] * len(pattern)
    length, i = 0, 1
    while i < len(pattern):
        # TODO: on match extend the border; on mismatch fall back
        ...
    return lps


def kmp_positions(text, pattern):
    # TODO: j matched so far; fall back on mismatch; report overlaps
    ...


text, pattern = "abababcabab", "abab"
print("lps:", lps_table(pattern))
print("kmp:", kmp_positions(text, pattern))

unit = "abcabcabc"
border = lps_table(unit)[-1]
period = len(unit) - border
# TODO: print the shortest repeating unit
""",
        "implementation": """def lps_table(pattern):
    lps = [0] * len(pattern)
    length, i = 0, 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length:
            length = lps[length - 1]
        else:
            i += 1
    return lps


def kmp_positions(text, pattern):
    if not pattern:
        return []
    lps = lps_table(pattern)
    out, j = [], 0
    for i, ch in enumerate(text):
        while j and ch != pattern[j]:
            j = lps[j - 1]
        if ch == pattern[j]:
            j += 1
        if j == len(pattern):
            out.append(i - j + 1)
            j = lps[j - 1]
    return out


def naive_positions(text, pattern):
    return [i for i in range(len(text) - len(pattern) + 1) if text[i:i + len(pattern)] == pattern]


text, pattern = "abababcabab", "abab"
print("lps:", lps_table(pattern))
print("kmp:", kmp_positions(text, pattern))
print("naive:", naive_positions(text, pattern))

unit = "abcabcabc"
border = lps_table(unit)[-1]
period = len(unit) - border
print("longest border:", border)
print("shortest repeating unit:", unit[:period] if len(unit) % period == 0 else unit)
""",
        "line_notes": [
            "lps[0] is always 0: a single character has no proper border.",
            "length is the current border length and i is the next character to place.",
            "On a mismatch length = lps[length - 1] tries the next-longest border instead of restarting at zero.",
            "The table depends only on the pattern, so one build serves many texts.",
            "j is the number of matched characters, so a full match starts at i - j + 1.",
            "After a match j = lps[j - 1] keeps the longest overlap instead of discarding it.",
            "The while guard 'j and ...' is mandatory: at j == 0 there is no border and the text pointer must advance.",
            "period = n - lps[-1] is the shortest period, but it is a full repetition only when it divides n.",
        ],
        "expected_output": """lps: [0, 0, 1, 2]
kmp: [0, 2, 7]
naive: [0, 2, 7]
longest border: 6
shortest repeating unit: abc""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A log search returns fewer matches than grep. The KMP loop records a match and then "
            "sets j = 0 instead of j = lps[j - 1], so overlapping matches are lost - 'abab' in "
            "'ababab' finds only position 0, not 2. Diagnose by comparing with the naive "
            "implementation on the same input and printing j after every step. A second bug: the "
            "mismatch loop is written while text[i] != pattern[j] without the j guard, so at j == 0 "
            "it indexes lps[-1], the last border, and loops instead of advancing the text pointer. "
            "That is the classic KMP index bug. Fix both, then test with a pattern whose first "
            "character never occurs in the text, an empty pattern, a pattern longer than the text, "
            "and a highly repetitive text where every position overlaps."
        ),
        "followups": [
            {
                "q": "What exactly does lps[i] mean, and what does it not mean?",
                "a": "It is the length of the longest proper prefix of pattern[0..i] that is also a suffix. 'Proper' excludes the whole string, so lps[i] <= i. It is not the number of occurrences of the prefix, nor does it say where they are - it says how much of the match is still valid after a mismatch at i+1.",
            },
            {
                "q": "Why is the search O(n) when there is a nested while loop?",
                "a": "Amortised analysis: j increases by at most 1 per text character, and every execution of the while body decreases j to a strictly smaller border. Total decreases are bounded by total increases, which is at most n, and i only moves forward. The same argument gives O(m) for the table construction.",
            },
            {
                "q": "How is the LPS table used to find the shortest repeating unit?",
                "a": "If n - lps[n-1] divides n, the string is a repetition of its first n - lps[n-1] characters. The border is the longest prefix that is also a suffix, so the leftover suffix length is the period. If it does not divide n, the string is not a full repetition and the answer is the string itself.",
            },
            {
                "q": "KMP vs Rabin-Karp vs Boyer-Moore?",
                "a": "KMP: worst-case O(n+m), one pass, no hashing, O(m) table. Rabin-Karp: expected O(n+m), simple and good for multiple patterns via hashing, but O(nm) worst case on collisions and needs verification. Boyer-Moore: often sublinear on natural text by skipping, but needs extra rules for a worst-case guarantee. For many patterns at once, Aho-Corasick extends KMP to a trie with failure links.",
            },
            {
                "q": "Why does the naive search degrade on 'aaaa...a' with pattern 'aaab'?",
                "a": "Every start position matches three characters before failing on the fourth, so it does about 3n comparisons with no progress carried over. KMP, after the failure, falls back to the border 'aa' and continues from there - it never re-reads the text. That is the difference between O(nm) and O(n+m).",
            },
        ],
        "spoken_answer": (
            "KMP matches a pattern against a text in linear time by precomputing the pattern's "
            "longest prefix-suffix table - for each prefix, the longest proper prefix that is also a "
            "suffix. During the scan j is how much of the pattern is matched; on a mismatch I fall "
            "back to lps[j-1] instead of restarting, so the text pointer never goes back. After a "
            "match I also fall back, which is what catches overlapping matches. The table is built in "
            "O(m) with the same two-pointer idea, and the whole search is amortised O(n) because j "
            "can only decrease as often as it increased. The same table gives the shortest period: "
            "n minus the last border, when it divides n. The classic bugs are the missing j > 0 guard "
            "and resetting j to zero after a match. In practice, Python's built-in find is faster for "
            "one short search; KMP wins on guarantees and on reusable patterns."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/advanced_dsa.py's KMP implementation resets j = lps[j - 1] after recording a match. Why is that necessary for overlapping matches?",
                "a": "The next possible match can start inside the one just found. Falling back to the longest border keeps the maximum known match; resetting to 0 would miss overlaps like the 'abab' at position 2 of 'ababab'. See adv-kmp.",
            },
            {
                "q": "app/domain/text.py matches skills with compiled regexes and word boundaries, not KMP. Why is that the right choice there?",
                "a": "The terms are short, numerous and checked once per job description, so a precompiled regex searched at C speed is simpler and faster in practice than building an LPS table per term. KMP's advantage is worst-case linear time for one long pattern/text pair, which is not this workload. See app/domain/text.py.",
            },
            {
                "q": "app/coach/content/coding.py's word-break and longest-unique-substring exercises use a set and a sliding window. What makes them different from substring search?",
                "a": "They ask about properties of every substring - can this prefix be segmented, how long can the window be - rather than where one fixed pattern occurs. A prefix table answers 'where does this pattern match'; DP or a window answers 'what is the best split or window'. See the exercises py-word-break and py-longest-unique-substring.",
            },
            {
                "q": "adv-kmp declares dsa-strings as a prerequisite. What does KMP add to plain slicing?",
                "a": "Slicing comparison costs O(m) per position, so the naive search is O(nm). KMP reuses comparison work across positions through the border table. The prerequisite is the string indexing and slicing mental model - KMP is about never redoing those comparisons. See dsa-strings.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then search pattern 'aba' in 'ababa' and list every match, "
            "including overlaps. Then break the post-match fallback (j = 0) and re-run - which "
            "matches disappear?"
        ),
        "common_errors": [
            "Forgetting the j > 0 guard in the mismatch while loop",
            "Resetting j to 0 after a match and losing overlaps",
            "Building the LPS table from the text instead of the pattern",
            "Assuming KMP is always faster than Python's built-in find",
            "Off-by-one in the reported position (i - j + 1)",
        ],
        "modifications": [
            "Return match lengths or an overlap count instead of positions.",
            "Implement the Z-algorithm and compare tables on the same input.",
            "Find the shortest period for several strings with the same helper.",
            "Implement a simple Rabin-Karp and compare on random text.",
        ],
        "challenge": (
            "Implement contains_all(text, patterns) - true when every pattern occurs - and prove "
            "the cost stays linear per pattern. Then explain why Aho-Corasick wins when the number "
            "of patterns is large."
        ),
        "interview": [
            {"q": "Find the shortest repeating unit of a string.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How is the LPS table related to string borders?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is KMP linear despite the nested loop?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-os-threads": {
        "depth": "full",
        "intro": (
            "In one sentence: threads share a process's memory, so any unsynchronised read-modify-"
            "write on shared state can lose updates - a lock makes the critical section atomic, and "
            "a queue avoids sharing altogether. This lesson forces a lost update deterministically, "
            "fixes it with a lock, and hands data between threads safely."
        ),
        "what": (
            "A thread is an independent flow of execution inside one process. It shares the address "
            "space, heap and file descriptors with its siblings while having its own stack, "
            "registers and program counter. Sharing is what makes threads cheap - and what makes "
            "races possible, because there is no isolation boundary between them."
        ),
        "why": (
            "Concurrency is how a server overlaps I/O, a UI stays responsive and multiple cores get "
            "used. But shared mutable state accessed without synchronisation is a data race: "
            "undefined behaviour in memory-model terms and a lost update in practice. Locks fix the "
            "race but introduce deadlock, contention and non-determinism, so the real skill is "
            "choosing between locks, queues and immutability - and knowing that a test passing once "
            "proves nothing."
        ),
        "where": [
            "Web servers: a thread per request or a bounded pool",
            "Background jobs and the FastAPI sync endpoint threadpool",
            "UI event handling",
            "Parallel data processing and connection pools",
            "Producer/consumer pipelines",
            "Any check-then-act on shared state - counters, caches, singletons",
        ],
        "how": [
            "Threads share the process heap; each has its own stack and registers.",
            "The OS scheduler interleaves them at unpredictable points - in Python, between bytecodes.",
            "A data race is concurrent access to shared mutable state, at least one write, no synchronisation.",
            "counter += 1 is read, add, write - three steps that can interleave and lose an update.",
            "A lock makes a critical section mutually exclusive: acquire, read-modify-write, release.",
            "A queue transfers ownership of an item between threads without shared mutation.",
            "Immutability removes the write half of the race entirely.",
            "Deadlock needs a cycle; consistent lock ordering prevents it (see cs-deadlock).",
        ],
        "tradeoffs": [
            "Locks are correct but coarse locks kill concurrency, fine locks risk deadlock, and every shared access must be audited.",
            "Immutability is the safest fix but copies cost memory and time.",
            "Queues give clean ownership transfer but add a buffer and asynchronous failure modes.",
            "Threads share memory (fast, racy); processes isolate memory (safe, IPC cost).",
            "Threads vs async: async scales I/O on one thread but one blocking call stalls the loop; threads run blocking code but cost memory and context switches.",
            "In CPython the GIL serialises bytecode, so threads help I/O-bound work but not CPU-bound work - and passing tests under the GIL is not proof of thread safety on a free-threaded build.",
        ],
        "architecture": [
            "process: address space, heap, open files",
            "thread: stack, registers, program counter, shared heap",
            "scheduler: interleaves threads at arbitrary points",
            "shared state: heap objects reachable by both threads",
            "synchronisation: lock, semaphore, condition, queue, atomics",
            "race: interleaved read-modify-write on shared state",
        ],
        "worked_example": (
            "Two threads each run counter = counter + 1 starting from 0. With the interleaving "
            "forced by the barrier, both read 0, then both write 1: the final value is 1, not 2 - one "
            "update is lost. With a lock around the read-modify-write the second thread cannot read "
            "until the first has written, so the sum is exact. Four threads doing 1000 locked "
            "increments give 4000 every run; the same loop unlocked is usually smaller and different "
            "each run, which is exactly why a race cannot be asserted from a single run."
        ),
        "skeleton": """import threading

counter = 0


def racer():
    global counter
    # TODO: read, then write value + 1 - force the interleaving with
    # a Barrier so both threads read before either writes
    ...


a = threading.Thread(target=racer)
b = threading.Thread(target=racer)
a.start()
b.start()
a.join()
b.join()
print("lost update:", counter)

counter = 0
lock = threading.Lock()


def safe_worker():
    # TODO: 1000 increments inside the lock
    ...


workers = [threading.Thread(target=safe_worker) for _ in range(4)]
# TODO: start, join, print the total
""",
        "implementation": """import threading
import queue

counter = 0
both_read = threading.Barrier(2)
b_wrote = threading.Event()


def racer_a():
    global counter
    value = counter
    both_read.wait()
    b_wrote.wait()
    counter = value + 1


def racer_b():
    global counter
    value = counter
    both_read.wait()
    counter = value + 1
    b_wrote.set()


a = threading.Thread(target=racer_a)
b = threading.Thread(target=racer_b)
a.start()
b.start()
a.join()
b.join()
print("lost update:", counter)

counter = 0
lock = threading.Lock()


def safe_worker():
    global counter
    for _ in range(1000):
        with lock:
            counter += 1


workers = [threading.Thread(target=safe_worker) for _ in range(4)]
for worker in workers:
    worker.start()
for worker in workers:
    worker.join()
print("locked total:", counter)

items = queue.Queue()
consumed = []


def producer():
    for value in [3, 1, 2]:
        items.put(value)
    items.put(None)


def consumer():
    while True:
        value = items.get()
        if value is None:
            break
        consumed.append(value)


p = threading.Thread(target=producer)
c = threading.Thread(target=consumer)
p.start()
c.start()
p.join()
c.join()
print("consumed:", consumed)
""",
        "line_notes": [
            "Both threads read counter before either writes - the barrier forces the interleaving a scheduler would produce only by chance.",
            "The event makes the order deterministic: B writes first, then A overwrites with its stale value.",
            "The final 1 is a lost update, not a wrong sum: two increments, one effect.",
            "The lock makes read-modify-write one critical section, so the total is an invariant of the algorithm.",
            "Four threads x 1000 is 4000 every run - the lock removes the schedule dependence.",
            "The queue owns the items: put/get is a safe handoff with no shared mutation.",
            "The None sentinel is the shutdown signal; without it the consumer blocks forever on an empty queue.",
        ],
        "expected_output": """lost update: 1
locked total: 4000
consumed: [3, 1, 2]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard request count is sometimes low and never reproduces in tests. The handler "
            "does _count += 1 on a module global; under load two threads interleave read, add and "
            "write, and updates are lost. Tests pass because they are single-threaded. Diagnose by "
            "logging the value before and after the increment per thread, or stress it with N "
            "threads and compare against the expected total - the gap is the lost updates. Do not "
            "'fix' it with a retry or a sleep. Fix the check-then-act: guard the mutation with a lock "
            "or replace the counter with an atomic primitive, keep the critical section minimal, and "
            "add a multithreaded test that asserts the exact total. A second classic: a get-or-create "
            "cache without a lock creates two objects and one silently overwrites the other - the "
            "fix is a lock around the check and create, with the check repeated inside."
        ),
        "followups": [
            {
                "q": "Is counter += 1 atomic in Python?",
                "a": "No - and the GIL does not make it atomic. At bytecode level it is load, add, store, and the GIL can switch between them. Each bytecode is atomic, not the statement. That is why the lost update happens in CPython. Use a lock, itertools.count()'s next for a simple counter, or a queue.",
            },
            {
                "q": "If the GIL exists, why do races happen in Python?",
                "a": "The GIL guarantees one thread executes Python bytecode at a time, not that a sequence of bytecodes is atomic. A switch between two bytecodes of a read-modify-write loses an update, and I/O releases the GIL entirely. Free-threaded builds remove even the bytecode guarantee, so correct code must not depend on the GIL.",
            },
            {
                "q": "Lock vs queue - when do you prefer each?",
                "a": "A queue when data or work moves between threads: it encapsulates the lock, blocks when empty or full, and makes ownership explicit. A lock when several threads must read and write one shared structure in place - a cache, a counter, a config object. Prefer the narrower primitive, and the best is often not sharing at all.",
            },
            {
                "q": "What is a deadlock and how do you prevent it?",
                "a": "A cycle of threads each waiting for a resource another holds. Prevent it with a global lock order (removing circular wait), timeouts (turning a hang into a retryable failure), or by never holding one lock while acquiring another. cs-deadlock covers the four necessary conditions.",
            },
            {
                "q": "Why did the four-thread locked total equal 4000 every time?",
                "a": "The lock serialises the read-modify-write, so the interleavings that lose updates are impossible. The total is an invariant of the algorithm, not of the schedule. The unlocked version has no invariant - which is exactly why its output cannot be a stable expected_output in a lesson.",
            },
        ],
        "spoken_answer": (
            "Threads are execution streams inside one process: they share the heap and file "
            "descriptors but have their own stacks. Sharing is the point and the hazard - a data race "
            "is concurrent access to shared mutable state with at least one write and no "
            "synchronisation, and counter += 1 is the canonical example because it is three steps: "
            "load, add, store. The GIL does not save you: it serialises bytecodes, not statements. I "
            "fix it with a lock around the critical section, or better with a queue that transfers "
            "ownership, or with immutable data. Locks cost concurrency and invite deadlock, which "
            "needs a cycle - a global lock order prevents it. In CPython threads help I/O-bound "
            "work, not CPU-bound work. And because scheduling is nondeterministic, a race can only be "
            "demonstrated with forced interleavings or stress tests, never asserted from one lucky "
            "run."
        ),
        "project_drill": [
            {
                "q": "app/server.py starts uvicorn on a daemon thread and polls self.server.started from the main thread without a lock. Is that a race?",
                "a": "It is a benign one: a single boolean written by the server thread and read repeatedly inside a deadline loop. A stale read just costs one more 0.2s sleep, which the loop tolerates. There is no read-modify-write and no multi-field invariant, so a lock would add nothing. stop() also joins the thread, so shutdown is ordered. See app/server.py.",
            },
            {
                "q": "app/api/routes.py guards _run_state with _run_lock in trigger_run, but is_running() reads the flag without the lock. Why is the lock still there?",
                "a": "The lock makes the two-field update (running + started_at) one consistent snapshot and makes check-then-set atomic for the path that takes it. The unlocked read is a fast-path hint: two requests could both see False and queue two jobs, so the truly complete fix would move the is_running() check inside the lock. It is a good example of a lock that is correct but incomplete. See app/api/routes.py.",
            },
            {
                "q": "app/coach/routes.py seeds inside _seed_lock and re-checks out_of_sync() inside. Why the second check?",
                "a": "The outer check is an unlocked fast path; two requests can both pass it. The inner check makes check-then-act atomic, so only one request actually seeds - the classic double-checked pattern. Without it both would seed and collide on unique slugs. The lock is held only around the seeding block, not the whole request. See app/coach/routes.py.",
            },
            {
                "q": "app/coach/coding.py's sandbox blocks importing threading and Java's new Thread. Why does a code runner forbid threads?",
                "a": "A thread can outlive the request, keep running after the timeout, mutate shared state or spawn more work - the runner loses its ability to bound execution and clean up. The block is best-effort (a regex scan, not a sandbox), but it removes the obvious escape from the timeout model, just as subprocess and multiprocessing are blocked. See app/coach/coding.py.",
            },
            {
                "q": "app/cli.py runs the API through ServerThread. Why a thread rather than a subprocess for the demo?",
                "a": "The server and the client script live in one process, so the CLI can poll /health and shut it down deterministically without IPC or process management. The trade-off is shared memory and the GIL - acceptable because uvicorn's I/O releases the GIL while the main thread sleeps and polls. See app/cli.py and app/server.py.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then replace the barrier with nothing and run the "
            "lost-update part 20 times, collecting the distinct results. Then explain why the lesson "
            "needs the barrier to have a stable expected_output."
        ),
        "common_errors": [
            "Assuming the GIL makes compound operations atomic",
            "Testing a race single-threaded",
            "Holding a lock while doing I/O or calling arbitrary code",
            "Acquiring two locks in different orders",
            "Sharing a mutable object between threads without an ownership rule",
        ],
        "modifications": [
            "Remove the lock from safe_worker and collect the totals over 10 runs.",
            "Use queue.Queue(maxsize=1) and observe backpressure in the producer.",
            "Replace the lock with threading.Semaphore(2) and explain what changes.",
            "Run the locked worker with concurrent.futures.ThreadPoolExecutor.",
        ],
        "challenge": (
            "Implement a thread-safe bounded cache with get-or-create semantics: prove with a "
            "stress test that only one object is ever created per key, and explain why the naive "
            "check-then-act creates two."
        ),
        "interview": [
            {"q": "What is a race condition and how do you detect one?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Does the GIL make Python thread-safe?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Lock vs queue - which would you use?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-networks-http": {
        "depth": "full",
        "intro": (
            "In one sentence: HTTP is a stateless request/response protocol whose method, status "
            "code and headers are a contract that clients, caches and retries depend on. This "
            "lesson parses a raw request, classifies methods, routes with the right status codes and "
            "implements ETag validation."
        ),
        "what": (
            "HTTP is a stateless request/response protocol: a client sends a method, target and "
            "headers (optionally a body), and the server answers with a status code, headers and "
            "body. Statelessness means each request carries everything needed - auth, cookies, "
            "cache validators - which is what lets caches and horizontal scaling work."
        ),
        "why": (
            "Every API you build sits on these semantics. The method decides what a proxy or retry "
            "layer may safely do - GET is safe and idempotent, POST is neither - and the status code "
            "is part of the contract: a 404 is not a server failure, a 500 is. Getting them wrong "
            "breaks caches, retries and clients even when the JSON looks right."
        ),
        "where": [
            "REST and JSON APIs",
            "Browser navigation and caching",
            "Webhooks delivered by POST",
            "Health checks that answer 200",
            "OAuth token endpoints (form POST)",
            "Job-board scraping with User-Agent and robots.txt",
            "Conditional requests with ETag",
        ],
        "how": [
            "A request is a request line - METHOD /path?query HTTP/1.1 - then headers (Host is mandatory in 1.1), then an optional body.",
            "Methods have semantics: GET/HEAD/OPTIONS/TRACE are safe; GET/HEAD/PUT/DELETE are idempotent; POST and PATCH are neither by default.",
            "Status codes come in classes: 2xx success, 3xx redirect (or 304 cache hit), 4xx client error, 5xx server error.",
            "Headers carry metadata: Content-Type, Accept, Authorization, Cache-Control, ETag, If-None-Match, Location.",
            "Caching: a response with an ETag is revalidated with If-None-Match; 304 means keep the stored copy.",
            "Statelessness: the server should not need per-client memory between requests; sessions and caches are optimisations.",
            "HTTP/1.1 keeps connections alive; HTTP/2 multiplexes streams over one connection; HTTPS is HTTP over TLS.",
        ],
        "tradeoffs": [
            "POST vs PUT: POST creates at a server-chosen URL and is non-idempotent; PUT replaces at a known URL and is idempotent - choosing wrong breaks retries.",
            "302 vs 303 vs 307: 303 forces GET after a POST (the PRG pattern), 307 preserves the method, 302 is historically ambiguous.",
            "Caching saves latency and bandwidth but can serve stale data - ETag revalidation balances it, no-store is for secrets.",
            "Cookies ride along automatically (CSRF risk); tokens are explicit (XSS storage risk).",
            "Statelessness scales horizontally but pushes state to a database or token; server-side sessions are simpler but need shared storage.",
            "HTTP/2 multiplexing removes HTTP-level head-of-line blocking but not TCP loss recovery - HTTP/3 over QUIC addresses that.",
        ],
        "architecture": [
            "client -> request (method, target, headers, body)",
            "intermediaries: proxies, caches, gateways",
            "server -> route (method + path) -> handler -> status + headers + body",
            "cache: ETag / Cache-Control / conditional request",
            "connection: TCP (or TLS) carrying one or more HTTP exchanges",
        ],
        "worked_example": (
            "The raw request GET /jobs?page=2 with If-None-Match \"v42\" parses to method GET, path "
            "/jobs, query page=2 and the host and validator headers. The router has GET /jobs -> 200, "
            "POST /jobs -> 201 and DELETE /jobs -> 204. PATCH /jobs matches the path but not the "
            "method, so it is 405 - not 404, because the resource exists. /missing is 404. Because "
            "the ETag matches, the GET is answered 304 with no body and the client keeps its cached "
            "copy: that is the difference between a redirect (3xx with Location) and a validation "
            "(304 with no body)."
        ),
        "skeleton": """RAW = "GET /jobs?page=2 HTTP/1.1\\nHost: jobs.example\\nIf-None-Match: \\"v42\\"\\n"


def parse_request(raw):
    # TODO: request line + lowercase header names
    ...


SAFE = {"GET", "HEAD", "OPTIONS", "TRACE"}
IDEMPOTENT = SAFE | {"PUT", "DELETE"}
# TODO: print safe/idempotent for GET, POST, PUT, DELETE, PATCH

ROUTES = {
    ("GET", "/jobs"): (200, "list of jobs"),
    ("POST", "/jobs"): (201, "job created"),
}


def respond(method, path, headers=None):
    # TODO: 304 on matching ETag, 200/201 from the table,
    # 405 when the path exists with another method, else 404
    ...


# TODO: exercise the router and the conditional GET
""",
        "implementation": """RAW = "\\n".join([
    "GET /jobs?page=2 HTTP/1.1",
    "Host: jobs.example",
    "Accept: application/json",
    'If-None-Match: "v42"',
]) + "\\n"


def parse_request(raw):
    lines = raw.strip().splitlines()
    method, target, version = lines[0].split()
    headers = {}
    for line in lines[1:]:
        name, _, value = line.partition(":")
        headers[name.strip().lower()] = value.strip()
    return method, target, version, headers


method, target, version, headers = parse_request(RAW)
path, _, query = target.partition("?")
print("request:", method, path, version)
print("query:", dict(pair.split("=") for pair in query.split("&")))
print("host:", headers["host"])

SAFE = {"GET", "HEAD", "OPTIONS", "TRACE"}
IDEMPOTENT = SAFE | {"PUT", "DELETE"}
for verb in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
    print(f"{verb:6} safe={str(verb in SAFE):5} idempotent={verb in IDEMPOTENT}")

ROUTES = {
    ("GET", "/jobs"): (200, "list of jobs"),
    ("POST", "/jobs"): (201, "job created"),
    ("DELETE", "/jobs"): (204, ""),
}
ETAG = '"v42"'


def respond(method, path, headers=None, etag=ETAG):
    if (headers or {}).get("if-none-match") == etag and method == "GET":
        return 304, "Not Modified"
    if (method, path) in ROUTES:
        return ROUTES[(method, path)]
    if any(route_path == path for _, route_path in ROUTES):
        return 405, "Method Not Allowed"
    return 404, "Not Found"


for request in [("GET", "/jobs"), ("POST", "/jobs"), ("PATCH", "/jobs"), ("GET", "/missing")]:
    code, body = respond(*request)
    print(request, "->", code, body)

code, body = respond("GET", "/jobs", headers)
print("conditional GET ->", code, body)
""",
        "line_notes": [
            "The request line has exactly three parts, so splitting on whitespace is enough.",
            "Header names are case-insensitive, so they are lowercased at parse time.",
            "partition(':') splits on the first colon only - important for values like URLs or dates.",
            "The query is part of the target, not a separate field: the server splits it.",
            "Safe and idempotent are separate sets: safe implies idempotent here, but PUT and DELETE are idempotent and not safe.",
            "The router checks path existence separately from method - that is what makes 405 possible instead of 404.",
            "ETag validation runs before routing: a 304 has no body and reuses the cached representation.",
            "The routes dict is a tiny dispatch table - FastAPI is the same idea with typed parameters.",
        ],
        "expected_output": """request: GET /jobs HTTP/1.1
query: {'page': '2'}
host: jobs.example
GET    safe=True  idempotent=True
POST   safe=False idempotent=False
PUT    safe=False idempotent=True
DELETE safe=False idempotent=True
PATCH  safe=False idempotent=False
('GET', '/jobs') -> 200 list of jobs
('POST', '/jobs') -> 201 job created
('PATCH', '/jobs') -> 405 Method Not Allowed
('GET', '/missing') -> 404 Not Found
conditional GET -> 304 Not Modified""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A webhook receiver processes every delivery twice. The provider retries because the "
            "endpoint answered 500 after doing the work, and the handler is not idempotent. "
            "Diagnose by logging the delivery id and the response code per attempt - the same id "
            "appears twice. Fix by returning 200 as soon as the delivery is accepted (or 409/200 for "
            "a duplicate), storing the delivery id, and making the side effect idempotent. Do not "
            "disable retries - that loses real deliveries. A second classic: a GET endpoint that "
            "mutates state, so a browser prefetch or a retry changes data; or a 200 returned with an "
            "error body, so clients cannot tell success from failure. The status code is the "
            "contract: put the error in the 4xx/5xx class and the detail in the body."
        ),
        "followups": [
            {
                "q": "Why is GET required to be safe, and what breaks if it is not?",
                "a": "Proxies, caches, browsers and crawlers may repeat or prefetch safe requests. If GET mutates, a cache hit can skip the mutation, a prefetch can perform it twice, and a retry after a timeout is unsafe. Use POST/PUT/DELETE for mutations; GET should only read.",
            },
            {
                "q": "PUT is idempotent but POST is not - why does that matter in practice?",
                "a": "Idempotent means repeating the request has the same effect as doing it once, so a client can retry after a timeout without risking duplicates. That is what makes PUT/DELETE safe to retry automatically and POST not - a POST retry can create a second order. If you need a retryable create, use an idempotency key or PUT at a client-chosen URL.",
            },
            {
                "q": "What is the difference between 401 and 403?",
                "a": "401 Unauthorized means authentication is missing or invalid - the client should authenticate and retry, and the response should carry WWW-Authenticate. 403 Forbidden means the client is authenticated but not allowed - retrying with the same credentials will not help. Confusing them makes clients retry forever or give up too early.",
            },
            {
                "q": "How does ETag-based caching save bandwidth?",
                "a": "The server sends an ETag with the response. The client stores the body and next time sends If-None-Match. If the resource is unchanged the server answers 304 with no body, so only headers cross the network. Cache-Control decides whether the client may skip the request entirely (max-age) or must revalidate.",
            },
            {
                "q": "What does HTTP/2 add over HTTP/1.1?",
                "a": "Binary framing, header compression and multiplexing many streams over one TCP connection, so a slow response no longer blocks the others at the HTTP level. It does not fix TCP head-of-line loss, hence HTTP/3 over QUIC. For application code the semantics - methods, status codes, headers - are unchanged.",
            },
        ],
        "spoken_answer": (
            "HTTP is a stateless request/response protocol: a method, target and headers go out; a "
            "status code, headers and body come back. The semantics are the contract. GET is safe "
            "and idempotent, PUT and DELETE are idempotent, POST and PATCH are neither - which is "
            "exactly what decides whether a proxy may cache or a client may retry. Status codes are "
            "classes: 2xx worked, 3xx look elsewhere or use your cache, 4xx the client is wrong, 5xx "
            "the server is wrong. In practice I lean on that: 201 for a create, 204 for a delete, 303 "
            "after a form POST, 304 for ETag revalidation, 404 vs 405 depending on whether the path "
            "exists. Headers carry the rest - content negotiation, auth, caching. HTTP/2 multiplexes "
            "and HTTP/3 fixes TCP loss, but the semantics I code against do not change."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py's _redirect returns RedirectResponse(url, status_code=303). Why 303 and not 302?",
                "a": "The route handles a POST, and 303 tells the client to follow with a GET - the Post/Redirect/Get pattern, so a refresh does not resubmit the form. 302 is historically ambiguous about preserving the method, and 307 would preserve the POST. 303 is the explicit 'see other'. See app/api/routes.py.",
            },
            {
                "q": "app/api/routes.py raises HTTPException(404, 'Job not found') for missing rows. What is the difference from returning 200 with an error message?",
                "a": "The status code is the machine-readable contract: clients, monitors and caches branch on 4xx vs 2xx. A 200 with an error body forces every client to parse the body to know whether it worked, and caches may store the error as success. The detail string is for humans; the code is for code. See app/api/routes.py.",
            },
            {
                "q": "app/notifications/telegram.py checks response.status_code >= 400 and returns False. Why not just catch exceptions?",
                "a": "httpx raises for transport errors by default, not for 4xx/5xx - a rejected request is still a response. The code checks the status explicitly, treats every >= 400 as failure, and remembers successful sends by key for deduplication. That is the correct split: exceptions for no response, status codes for a bad response. See app/notifications/telegram.py.",
            },
            {
                "q": "app/discovery/base.py sets a User-Agent and Accept headers and checks robots.txt before fetching. Why do those headers matter for a scraper?",
                "a": "The User-Agent identifies the client to servers and rate limiters, robots.txt is consulted with that same agent, and Accept declares which representations you can handle (JSON, RSS, HTML here). Being identifiable and polite is both an operational and an ethical requirement - and it reduces blocks. See app/discovery/base.py.",
            },
            {
                "q": "app/integrations/gmail.py POSTs form data to the OAuth token endpoint, then GETs with an Authorization header. Which HTTP properties is it relying on?",
                "a": "The token POST is form-encoded (application/x-www-form-urlencoded), per the OAuth2 spec, and must not be cached. The subsequent GET is safe and idempotent with a bearer token in the Authorization header - which is exactly why tokens do not go in the URL, where logs and caches would capture them. See app/integrations/gmail.py.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a PUT /jobs route returning 200 and "
            "explain why it is idempotent while POST is not. Then send a conditional GET with a "
            "wrong ETag and explain why it returns 200 instead of 304."
        ),
        "common_errors": [
            "Mutating state on GET",
            "Returning 200 with an error body",
            "Using 404 when the path exists but the method is wrong (405)",
            "Treating POST retries as safe",
            "Putting tokens in query strings where logs capture them",
        ],
        "modifications": [
            "Add a Location header to the 201 response and explain its role.",
            "Add Cache-Control: no-store to the POST and discuss what changes for caches.",
            "Return 409 for a duplicate create and compare with 201.",
            "Add a HEAD handler that returns headers with no body.",
        ],
        "challenge": (
            "Implement a tiny in-memory REST resource with correct method semantics, conditional "
            "GETs and idempotent PUTs, then write the retry policy a client should use for each "
            "endpoint."
        ),
        "interview": [
            {"q": "What is the difference between 401 and 403?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which HTTP methods are idempotent, and why does it matter?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain caching with ETag and Cache-Control.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
