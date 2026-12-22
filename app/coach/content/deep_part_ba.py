"""Deep-topic blueprints, batch BA: trees, heaps, graphs, BFS/DFS, dynamic
programming and TCP/IP.

Six full-depth entries from the ``cs_fundamentals`` track. Each follows the
hand-written format: the mechanism, real trade-offs, a runnable example with
its exact output, a debugging case, five answered follow-ups, a spoken answer
and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "cs-trees": {
        "depth": "full",
        "intro": (
            "In one sentence: a tree is a connected acyclic graph with a root, and every traversal "
            "is the same visit decision made at a different moment relative to the children. This "
            "lesson builds the four traversals on one small tree, measures its height, and shows what "
            "each order is actually for."
        ),
        "what": (
            "A tree is a connected graph with no cycles, which means exactly one path between any two "
            "nodes and exactly n-1 edges for n nodes. A rooted tree names one node the root, so every "
            "other node has exactly one parent. A binary tree limits each node to at most two children. "
            "The vocabulary - root, leaf, parent, child, subtree, depth, height - is shared by every "
            "tree question you will be asked."
        ),
        "why": (
            "Because traversal order is the whole game: pre-order copies structure, in-order sorts a "
            "BST, post-order aggregates or frees bottom-up and level order measures distance. "
            "Recursion is the natural implementation, and its depth equals the tree height - so a "
            "skewed tree is a stack-overflow waiting to happen. Trees are also the shape behind file "
            "systems, the DOM, JSON, database indexes and decision trees, so the vocabulary pays off "
            "everywhere."
        ),
        "where": [
            "File systems and directory listings",
            "HTML/XML DOM and JSON documents",
            "Database B-tree indexes",
            "Compiler syntax trees",
            "Decision trees in machine learning",
            "Org charts and category hierarchies",
        ],
        "how": [
            "A tree with n nodes has exactly n-1 edges; adding any edge creates exactly one cycle.",
            "Pre-order visits node, left, right - the node before its children; it copies or serialises a tree.",
            "In-order visits left, node, right - on a binary search tree that is sorted order.",
            "Post-order visits left, right, node - children before parent; it frees or aggregates bottom-up.",
            "Level order is BFS with a queue: it visits all nodes at depth d before any node at depth d+1.",
            "Height is 1 + max(height(left), height(right)), with 0 for an empty child; it costs O(n).",
            "Each node is visited once, so every traversal is O(n) time and O(h) stack or O(width) queue space.",
        ],
        "tradeoffs": [
            "Recursion is short and readable but uses O(height) call stack and fails on degenerate depth (CPython defaults to about 1000 frames).",
            "BFS (queue) finds nearest nodes first and costs O(width) memory; DFS (stack) costs O(height) and goes deep.",
            "Object nodes with child references are flexible; array-backed trees are compact and cache-friendly but fixed-shape.",
            "A plain BST is simple but can degenerate to a list; AVL/red-black trees bound height to O(log n) at the cost of rotations on writes.",
            "Storing parent pointers speeds some queries and complicates every mutation.",
            "In-order is sorted only for a BST - using it as a sort on a general tree is a silent bug.",
        ],
        "architecture": [
            "node: a value plus references to children (left/right or a list)",
            "traversal: pre/in/post-order are DFS variants; level order is BFS",
            "recursion: the call stack is the implicit stack; iteration makes it explicit",
            "metrics: height, size, depth and diameter all come from the same walk",
            "balanced BST: ordering invariant plus a height bound gives O(log n) search/insert/delete",
        ],
        "worked_example": (
            "Take the tree root(a(a1, a2), b(-, b1)). Pre-order emits root, a, a1, a2, b, b1 because "
            "the node comes before its children. In-order emits a1, a, a2, root, b, b1. Post-order "
            "emits a1, a2, a, b1, b, root because children come before their parent. Level order "
            "emits [root], [a, b], [a1, a2, b1] - one row per depth. The in-order list is not sorted: "
            "that guarantee belongs to a BST, and this tree is not one. The height is 3, which is also "
            "the maximum recursion depth of the traversals."
        ),
        "skeleton": """TREE = (
    "root",
    ("a", ("a1", None, None), ("a2", None, None)),
    ("b", None, ("b1", None, None)),
)


def preorder(node):
    # TODO: node, then left, then right
    ...


def inorder(node):
    # TODO: left, then node, then right
    ...


def postorder(node):
    # TODO: left, then right, then node
    ...


def level_order(node):
    # TODO: one list per level using a queue
    ...


def height(node):
    # TODO: 0 for None, otherwise 1 + max of the children
    ...


# TODO: print all five results and the node count
""",
        "implementation": """TREE = (
    "root",
    ("a", ("a1", None, None), ("a2", None, None)),
    ("b", None, ("b1", None, None)),
)


def preorder(node):
    if node is None:
        return []
    value, left, right = node
    return [value] + preorder(left) + preorder(right)


def inorder(node):
    if node is None:
        return []
    value, left, right = node
    return inorder(left) + [value] + inorder(right)


def postorder(node):
    if node is None:
        return []
    value, left, right = node
    return postorder(left) + postorder(right) + [value]


def level_order(node):
    levels = []
    queue = [node] if node else []
    while queue:
        levels.append([item[0] for item in queue])
        queue = [child for item in queue for child in (item[1], item[2]) if child]
    return levels


def height(node):
    if node is None:
        return 0
    return 1 + max(height(node[1]), height(node[2]))


print(f"preorder:  {preorder(TREE)}")
print(f"inorder:   {inorder(TREE)}")
print(f"postorder: {postorder(TREE)}")
print(f"levels:    {level_order(TREE)}")
print(f"height:    {height(TREE)}")
print(f"nodes:     {len(preorder(TREE))}")
""",
        "line_notes": [
            "Each node is a tuple (value, left, right); None is the empty child, so the base case is one line.",
            "Pre-order concatenates node, left, right - the order of the three expressions is the whole algorithm.",
            "In-order swaps the node into the middle; on a BST that produces sorted output.",
            "Post-order puts the node last, which is why it is used to free or aggregate children first.",
            "Level order processes a whole row before building the next one, so each list is one depth.",
            "The queue is rebuilt per level here for clarity; a deque does the same work in place.",
            "Height recurses into both children and adds one for the current node - O(n) calls.",
            "The node count reuses a traversal instead of writing a second recursive function.",
        ],
        "expected_output": """preorder:  ['root', 'a', 'a1', 'a2', 'b', 'b1']
inorder:   ['a1', 'a', 'a2', 'root', 'b', 'b1']
postorder: ['a1', 'a2', 'a', 'b1', 'b', 'root']
levels:    [['root'], ['a', 'b'], ['a1', 'a2', 'b1']]
height:    3
nodes:     6""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A recursive traversal works on the test tree but raises RecursionError on a 10,000-node "
            "chain loaded from a file. Diagnose it by printing the height first: if height equals the "
            "node count, the 'tree' is a linked list in disguise. Then choose a fix: convert the "
            "traversal to an explicit stack (safe, O(h) memory), or fix the input if a balanced tree "
            "was intended (inserting sorted keys into a plain BST produces exactly this chain). "
            "Raising sys.setrecursionlimit is a band-aid: it can crash the interpreter with a real "
            "stack overflow. A second classic bug is a mutable default argument - def walk(node, "
            "out=[]) shares one list across every call, so results accumulate; use out=None and "
            "create the list inside."
        ),
        "followups": [
            {
                "q": "Why does in-order traversal of a BST return sorted keys?",
                "a": "Because of the BST invariant left < node < right: in-order visits every left subtree before its node and every right subtree after, so the output is non-decreasing. The corollary is a cheap validity check - an in-order walk of a claimed BST must be sorted (using strict comparisons where duplicates are disallowed).",
            },
            {
                "q": "Recursion or an explicit stack - when do you choose which?",
                "a": "Recursion when the height is small and clarity matters; an explicit stack when input depth is unbounded, such as user-supplied JSON or a pathological tree. CPython's default limit is about 1000 frames and raising it risks a C-stack crash. The iterative in-order also uses only O(h) extra memory.",
            },
            {
                "q": "How do you find the lowest common ancestor of two nodes?",
                "a": "In a binary tree, recurse: return the node if it is None or one of the targets; recurse both sides; if both sides return non-None the current node is the LCA, otherwise return whichever side is non-None. That is O(n) time and O(h) stack. In a BST you can walk iteratively in O(h) by going left or right according to the values.",
            },
            {
                "q": "What is the difference between a tree and a graph?",
                "a": "A tree is a connected acyclic graph: one unique path between nodes and n-1 edges. A general graph can have cycles, several paths and disconnected components, so its traversals need a visited set; a tree traversal does not. A DAG such as the topic prerequisite graph is not a tree either - a node can be reached by more than one path.",
            },
            {
                "q": "How do you serialise and deserialise a binary tree?",
                "a": "Pre-order with explicit None markers preserves structure uniquely: emit the value, then the left and right results, and record '#' for None. Deserialisation consumes the same stream in the same order. Level order with a queue also works and is easier to inspect. Without the None markers a single order is ambiguous.",
            },
        ],
        "spoken_answer": (
            "A tree is a connected acyclic graph, and a rooted binary tree is a value with at most two "
            "children. All four traversals are the same walk with a different visit point: pre-order "
            "before the children, in-order between them, post-order after them, and level order by "
            "queue. In-order on a BST is sorted; post-order is for freeing or aggregating; pre-order "
            "is for copying or serialising. The cost is O(n) visits with O(height) stack, which is why "
            "a degenerate tree overflows recursion - the fix is an explicit stack. In this repo the "
            "prerequisite ordering in prep.py is exactly a DFS over a DAG, and it needs a seen set "
            "that a tree traversal would not."
        ),
        "project_drill": [
            {
                "q": "app/coach/prep.py:157 `_prereq_order` walks prerequisites with a recursive `visit` and a `seen` set. Why is `seen` required there when a binary-tree traversal usually has no visited set?",
                "a": "Because prerequisites form a DAG, not a tree: a topic can be reachable by two paths, so without `seen` it is visited and appended twice, and a cycle would recurse forever. A tree's parent/child structure guarantees one path, so recursion on children cannot revisit. The seen set is the graph-traversal tax a tree does not pay.",
            },
            {
                "q": "app/coach/content/__init__.py `validate` uses two sets, `visiting` and `visited`, to reject prerequisite cycles. What do they correspond to in DFS terms?",
                "a": "`visiting` is the grey set - nodes on the current recursion stack - and `visited` is black - nodes fully finished. A prerequisite pointing at a grey node is a back edge and proves a cycle, while a black node is safe to skip. A single seen set could not tell a cross edge from a back edge.",
            },
            {
                "q": "app/coach/models.py:84 stores prerequisites as a JSON list per topic. Why is a tree column not enough?",
                "a": "Because a topic can have several prerequisites and be a prerequisite for several topics: that is a DAG. JSON keeps the small list simple; at scale a reverse query ('who depends on this topic?') would want an edges table or a closure table.",
            },
            {
                "q": "app/coach/prep.py orders selected topics by prerequisites before building a prep pack. Why does that order matter to a learner?",
                "a": "So a prerequisite concept is shown before the concept that depends on it - a topological order, which exists only if the graph is acyclic, the same property the content validator checks. It also makes the pack's narrative coherent: each topic assumes the earlier ones.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add count_leaves and predict its result before running: a "
            "leaf is a node whose two children are None. Then build a chain of 10,000 nodes and "
            "observe the RecursionError; fix it with an explicit stack."
        ),
        "common_errors": [
            "Assuming every tree is a binary tree - children may be an arbitrary list.",
            "Using a mutable default argument to collect traversal results.",
            "Forgetting the None base case and recursing on it.",
            "Confusing height (levels from the root to the deepest leaf) with depth (distance from the root) - and not saying whether you count nodes or edges.",
            "Treating in-order as sorted on any tree - it is sorted only for a BST.",
            "Comparing trees by traversal output alone when duplicate values can make two shapes equal.",
        ],
        "modifications": [
            "Change the node shape to a dict {'value': ..., 'children': [...]} and rewrite the traversals.",
            "Add iterative in-order with an explicit stack and compare with the recursive output.",
            "Add a diameter function (longest path between any two nodes) and test it on your own trees.",
        ],
        "challenge": (
            "Implement a serialiser/deserialiser pair for this tree and prove round-trip equality on "
            "three shapes: empty, single node and a skewed chain."
        ),
        "interview": [
            {"q": "Write pre-order, in-order and post-order traversal of a binary tree.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you find the height or the diameter of a tree?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Validate whether a binary tree is a binary search tree.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-heap": {
        "depth": "full",
        "intro": (
            "In one sentence: a binary heap is a complete tree stored in an array where every parent "
            "is ordered before its children, so the extreme element sits at index 0 and push/pop cost "
            "O(log n). This lesson implements a min-heap from scratch, compares it with heapq, and "
            "uses a bounded heap for top-k."
        ),
        "what": (
            "A heap is a complete binary tree with the heap property: in a min-heap every parent is "
            "less than or equal to its children (a max-heap reverses that). Completeness means the "
            "tree fills level by level, so it maps to a list with no gaps: the children of i are "
            "2i+1 and 2i+2, and the parent is (i-1)//2. The only element the structure guarantees is "
            "the root."
        ),
        "why": (
            "Priority queues are everywhere - schedulers, Dijkstra, top-k, merging streams, rate "
            "limiters, event simulation. A sorted list has O(1) peek but O(n) insertion; a heap gives "
            "O(1) peek and O(log n) insert/extract, the right balance when you repeatedly need the "
            "minimum. heapify also builds a heap in O(n), which beats n pushes, and the bounded-heap "
            "top-k pattern uses O(k) memory instead of sorting everything."
        ),
        "where": [
            "Task and OS schedulers",
            "Dijkstra and A* frontiers",
            "Top-k queries and leaderboards",
            "Running median with two heaps",
            "Merging k sorted streams",
            "Event simulation and rate limiting",
        ],
        "how": [
            "push: append at the end (completeness preserved), then sift up while the parent is larger - O(log n).",
            "pop: take the root, move the last element to the root, sift down choosing the smaller child - O(log n).",
            "peek: read index 0 without removing it - O(1).",
            "heapify: sift down from the last parent to the root; the total work sums to O(n), not O(n log n).",
            "top-k: keep a min-heap of size k, push every item and pop when size exceeds k; what remains is the k largest - O(n log k).",
            "Python's heapq operates on a plain list: heappush, heappop, heapify, nlargest.",
            "The array layout means no pointers: index arithmetic replaces child references.",
        ],
        "tradeoffs": [
            "Heap vs sorted list: the heap wins for repeated inserts and min extraction; the sorted list wins for random access and full-order iteration.",
            "heapq is a min-heap only; a max-heap needs negation or a wrapper - and negation of a tuple field is where bugs live.",
            "Top-k heap: O(k) memory and O(n log k) time, versus O(n log n) sort; sorting is simpler and faster when n is small or k is close to n.",
            "A heap is not a search structure: finding an arbitrary element or deleting it is O(n) without an index map.",
            "Heaps are not stable: equal keys come out in arbitrary order, so add a tiebreaker when order matters.",
            "heapify is O(n) but destroys the input order; a sorted view costs O(n log n).",
        ],
        "architecture": [
            "complete binary tree -> array layout (children 2i+1, 2i+2)",
            "heap property: parent <= children for a min-heap",
            "operations: push (sift up), pop (sift down), peek, heapify",
            "heapq: module-level functions over any plain list",
            "bounded heap: a size-k heap used as a filter for top-k",
        ],
        "worked_example": (
            "Push 5, 3, 8, 1, 9, 2 into a min-heap. After each push the array is 5 / 3,5 / 3,5,8 / "
            "1,3,8,5 / 1,3,8,5,9 / 1,3,2,5,9,8 - each new value climbs until its parent is smaller. "
            "peek returns 1. The first pop returns 1, moves 8 to the root and sifts down: 2,3,8,5,9. "
            "Four pops return 1, 2, 3, 5 and leave 8, 9. Notice that popping everything is what sorts "
            "the values; reading the array directly would not."
        ),
        "skeleton": """import heapq


class MinHeap:
    def __init__(self):
        self.data = []

    def push(self, value):
        # TODO: append, then sift up
        ...

    def pop(self):
        # TODO: root out, last element to the root, sift down
        ...

    def peek(self):
        # TODO: return the root without removing it
        ...


# TODO: push [5, 3, 8, 1, 9, 2], print peek, four pops and the rest
# TODO: compare heapq.heapify with repeated pushes
# TODO: keep the k largest from a stream with a bounded min-heap
""",
        "implementation": """import heapq


class MinHeap:
    def __init__(self):
        self.data = []

    def push(self, value):
        self.data.append(value)
        self._up(len(self.data) - 1)

    def pop(self):
        if not self.data:
            raise IndexError("pop from empty heap")
        top = self.data[0]
        last = self.data.pop()
        if self.data:
            self.data[0] = last
            self._down(0)
        return top

    def peek(self):
        if not self.data:
            raise IndexError("peek from empty heap")
        return self.data[0]

    def _up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.data[parent] <= self.data[i]:
                break
            self.data[parent], self.data[i] = self.data[i], self.data[parent]
            i = parent

    def _down(self, i):
        size = len(self.data)
        while True:
            smallest = i
            left, right = 2 * i + 1, 2 * i + 2
            if left < size and self.data[left] < self.data[smallest]:
                smallest = left
            if right < size and self.data[right] < self.data[smallest]:
                smallest = right
            if smallest == i:
                return
            self.data[i], self.data[smallest] = self.data[smallest], self.data[i]
            i = smallest


heap = MinHeap()
for value in [5, 3, 8, 1, 9, 2]:
    heap.push(value)
print(f"peek:      {heap.peek()}")
print(f"pop order: {[heap.pop() for _ in range(4)]}")
print(f"remaining: {heap.data}")

items = [7, 2, 9, 4, 1]
heapq.heapify(items)
print(f"heapified: {items}")
print(f"three smallest: {[heapq.heappop(items) for _ in range(3)]}")

stream = [10, 4, 15, 7, 3, 12]
k = 3
bounded = []
for value in stream:
    heapq.heappush(bounded, value)
    if len(bounded) > k:
        heapq.heappop(bounded)
print(f"top-{k} largest: {sorted(bounded)}")
""",
        "line_notes": [
            "push appends first: the array must stay complete, and sifting only swaps values.",
            "_up stops as soon as the parent is not larger - the rest of the path is already ordered.",
            "pop saves the root, removes the last element and puts it at the root before sifting down.",
            "The empty check after pop matters: popping the only element must not write to index 0.",
            "_down compares with both children and swaps with the smaller one; swapping with the larger breaks the heap.",
            "heapify takes an arbitrary list and repairs it from the bottom up in O(n).",
            "The bounded heap keeps the k largest because it evicts the smallest whenever it grows past k.",
        ],
        "expected_output": """peek:      1
pop order: [1, 2, 3, 5]
remaining: [8, 9]
heapified: [1, 2, 9, 4, 7]
three smallest: [1, 2, 4]
top-3 largest: [10, 12, 15]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service uses heapq for a priority queue of (priority, task) tuples and a "
            "high-priority task is starved. Diagnose by printing the heap array after every "
            "operation: heapq is a min-heap, so the smallest tuple wins, and tuples compare the "
            "second element when priorities tie - if tasks are not comparable you get TypeError, "
            "and if priorities are inverted you get the wrong task. Fix by storing (priority, "
            "sequence, task) with an increasing sequence as a tiebreaker, or by negating numeric "
            "priorities for a max-heap. A second classic: mutating a task's priority after it is in "
            "the heap breaks the invariant silently - the heap does not know. Push a new entry and "
            "skip stale ones on pop (lazy deletion)."
        ),
        "followups": [
            {
                "q": "Why is heapify O(n) when each sift-down is O(log n)?",
                "a": "Because most nodes are near the bottom. At height h there are about n/2^(h+1) nodes doing h work, and the sum over h is bounded by 2n. Only the root can do log n work and there is one root. Building by n pushes is O(n log n) because every insert can climb to the top.",
            },
            {
                "q": "Why does iterating a heap not produce sorted output?",
                "a": "The heap property constrains only parent versus child, not siblings or cousins. Sorted output requires repeated extraction, O(n log n) in total. sorted(heap) sorts the underlying array, but a for loop over it does not.",
            },
            {
                "q": "When is a heap the wrong tool?",
                "a": "When you need arbitrary lookup or deletion (O(n) in a heap - use an index map or a balanced tree), when the data is tiny (a sorted list is simpler), or when you need all elements in order (sort once instead of popping n times).",
            },
            {
                "q": "How does Dijkstra use a priority queue?",
                "a": "It repeatedly extracts the node with the smallest tentative distance, relaxes its edges and pushes improved distances. A heap makes each extract and push O(log V), for O((V+E) log V) overall. Lazy deletion - push duplicates and skip stale pops - avoids needing a decrease-key operation.",
            },
            {
                "q": "How would you compute a running median?",
                "a": "Two heaps: a max-heap for the lower half and a min-heap for the upper half, kept balanced within one element. Each insert is O(log n), and the median is one root (odd count) or the average of both roots (even count). This is the canonical 'heaps beyond top-k' answer.",
            },
        ],
        "spoken_answer": (
            "A heap is a complete binary tree stored in an array with the heap property - parent "
            "before children - so the minimum is always at index zero. Push sifts up, pop moves the "
            "last element to the root and sifts down, both O(log n); peek is O(1) and heapify is O(n) "
            "because most nodes are near the bottom. heapq is a min-heap over a plain list. The two "
            "interview traps are assuming iteration is sorted and using tuples without a tiebreaker. "
            "Top-k with a bounded min-heap is the pattern I use most: O(n log k) time and O(k) memory."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py:77 calls `required.most_common()` with no argument. What does Counter do, and when would heapq.nlargest be better?",
                "a": "most_common() with no n sorts every item by count, O(m log m) for m distinct skills. If you only wanted the top 10 of a large stream, heapq.nlargest(10, counts.items(), key=itemgetter(1)) is O(m log 10) and avoids the full sort. The repo takes all items because it builds a full report, so sorting is justified there - the drill is knowing when it would not be.",
            },
            {
                "q": "app/coach/interviewer.py:71 sorts questions by (evidence order, difficulty, id). Why is a full sort right there and a heap unnecessary?",
                "a": "The code needs every question in order once, not the minimum repeatedly: one O(n log n) sort gives an iterable list. A heap has the same asymptotic cost but only serves repeated min extraction, and you would still pop everything to get the final order.",
            },
            {
                "q": "app/coach/prep.py:157 `_prereq_order` could use a heap to break ties between ready topics. What would it gain and lose?",
                "a": "A min-heap of in-degree-zero topics would emit the alphabetically smallest ready topic at each step - a deterministic topological order - in O((V+E) log V). The current DFS is O(V+E) but its order depends on input order. A heap deliberately trades a log factor for a stable order, which for a learning path may be worth it.",
            },
        ],
        "exercise": (
            "Run unchanged. Then implement merge_streams(*iterables) that merges sorted iterators "
            "with a heap and test it against sorted(chain(...)). Then change top-k to return the k "
            "smallest by flipping the sign."
        ),
        "common_errors": [
            "Calling heappop on an empty heap and crashing with IndexError.",
            "Assuming heap[0] is the maximum in a min-heap.",
            "Pushing (priority, task) tuples where tasks are not comparable - ties raise TypeError.",
            "Mutating an element already in the heap instead of pushing a replacement.",
            "Expecting heap iteration to be sorted.",
            "Using a heap where a dict or a full sort is simpler.",
        ],
        "modifications": [
            "Turn MinHeap into a max-heap and re-run the same sequence.",
            "Add a delete(value) with an index map and discuss why heapq does not provide it.",
            "Replace the bounded top-k loop with heapq.nlargest and compare.",
        ],
        "challenge": (
            "Implement a k-way merge of k sorted lists with a heap and prove it returns the fully "
            "sorted concatenation for random inputs."
        ),
        "interview": [
            {"q": "Implement a min-heap or a priority queue from scratch.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Find the k largest elements in a stream.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Find the running median of a data stream.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-graphs": {
        "depth": "full",
        "intro": (
            "In one sentence: a graph is vertices plus edges, and the representation - adjacency list "
            "or matrix - decides which operations are cheap. This lesson builds both from one edge "
            "list, measures the space difference, and shows why 'the matrix has O(1) lookup' is not "
            "automatically better."
        ),
        "what": (
            "A graph G = (V, E) is vertices and edges, directed or undirected, weighted or not. The "
            "common representations are the edge list (pairs, good for Kruskal), the adjacency list "
            "(neighbours per vertex, O(V+E) space) and the adjacency matrix (a V x V table, O(V^2) "
            "space, O(1) edge test). A tree is a special graph; a DAG is directed and acyclic."
        ),
        "why": (
            "Most interview graph problems begin with 'choose a representation'. The wrong choice "
            "turns an O(V+E) walk into O(V^2) neighbour scans or wastes memory on a sparse graph. The "
            "choice also constrains the algorithm: Floyd-Warshall wants a matrix, Kruskal wants an "
            "edge list, and BFS or Dijkstra wants adjacency lists. Explaining the trade-off is often "
            "worth more than the algorithm itself."
        ),
        "where": [
            "Social and follower networks",
            "Maps and routing",
            "Dependency graphs: build systems, package and topic prerequisites",
            "Web link graphs and crawlers",
            "Recommendation and co-occurrence models",
            "State machines and workflow transitions",
        ],
        "how": [
            "Adjacency list: a dict or array of neighbour collections; iterating one vertex costs O(degree), all vertices O(V+E).",
            "Adjacency matrix: matrix[u][v] holds the weight or a sentinel; an edge test is O(1) but neighbour scan is O(V).",
            "Directed graphs store u->v once; undirected graphs store both directions (or a symmetric matrix).",
            "Weighted graphs store (v, w) pairs in the list or the weight in the matrix cell.",
            "Out-degree is len(adj[u]); in-degree counts entries pointing at u (a column in the matrix).",
            "Space: list O(V+E), matrix O(V^2) - for a sparse graph with E close to V the matrix is quadratic waste.",
            "Most algorithms accept either shape but the loop structure changes: neighbours versus columns.",
        ],
        "tradeoffs": [
            "List vs matrix: the list wins for sparse iteration and memory; the matrix wins for dense graphs and O(1) edge queries (Floyd-Warshall, transitive closure).",
            "Dict-keyed vs array-indexed vertices: a dict handles arbitrary names; arrays are faster and compact when vertices are 0..n-1.",
            "Duplicate edges: lists tolerate them (dedupe if needed); the matrix silently merges them.",
            "Undirected as two directed edges doubles storage but keeps one code path.",
            "An immutable edge list is easy to persist and sort; adjacency structures are derived indexes that must be rebuilt on change.",
            "A weight of 0 in a matrix is ambiguous with 'no edge' unless a sentinel is used - choose None or infinity deliberately.",
        ],
        "architecture": [
            "input: edge list (source, target, weight)",
            "derived indexes: adjacency list for traversal, matrix for dense lookup",
            "traversal layer: BFS/DFS over the adjacency structure",
            "algorithms: shortest path, components, topological sort, MST",
            "storage: JSON or database rows -> build the index at load time",
        ],
        "worked_example": (
            "The demo graph has 4 nodes and 5 edges, so the adjacency list holds 9 entries while the "
            "matrix holds 16 cells - close here. Scale it: V=1,000 and E=999 (a sparse graph) gives "
            "about 2,000 list entries versus 1,000,000 matrix cells. Edge C->A has weight 4 but A->D "
            "is 0, and a 0 cell cannot distinguish 'no edge' from 'weight 0' unless absence is None "
            "or infinity. That ambiguity is a real bug source in weighted matrices."
        ),
        "skeleton": """EDGES = [("A", "B", 3), ("A", "C", 1), ("B", "C", 2), ("C", "A", 4), ("D", "B", 5)]


def adjacency_list(edges):
    # TODO: source -> [(target, weight)], and keep target-only nodes
    ...


def adjacency_matrix(edges):
    # TODO: map nodes to positions, return nodes and a V x V table
    ...


# TODO: print both, an existing edge, a missing edge and the degrees
""",
        "implementation": """EDGES = [("A", "B", 3), ("A", "C", 1), ("B", "C", 2), ("C", "A", 4), ("D", "B", 5)]

adjacency = {}
for source, target, weight in EDGES:
    adjacency.setdefault(source, []).append((target, weight))
    adjacency.setdefault(target, [])

print("adjacency list:")
for node in sorted(adjacency):
    print(f"  {node} -> {sorted(adjacency[node])}")

nodes = sorted(adjacency)
position = {node: i for i, node in enumerate(nodes)}
matrix = [[0] * len(nodes) for _ in nodes]
for source, target, weight in EDGES:
    matrix[position[source]][position[target]] = weight

print(f"nodes: {nodes}")
for node, row in zip(nodes, matrix):
    print(f"  {node}: {row}")
print(f"edge C->A: {matrix[position['C']][position['A']]}")
print(f"edge A->D: {matrix[position['A']][position['D']]}")

out_degree = {node: len(adjacency[node]) for node in sorted(adjacency)}
print(f"out-degree: {out_degree}")
print(f"list space O(V+E): {len(nodes) + len(EDGES)} entries, matrix space O(V^2): {len(nodes) ** 2} cells")
""",
        "line_notes": [
            "setdefault(target, []) keeps vertices that only appear as targets - otherwise D vanishes.",
            "sorted() only makes the demo deterministic; adjacency order does not affect correctness.",
            "The matrix is indexed by position, not by node name: position maps names to 0..n-1.",
            "Directed edges are inserted once; an undirected graph would insert both directions.",
            "A 0 in this matrix means 'no edge' - a real weighted graph should use None or infinity.",
            "out-degree counts list entries; in-degree would count the column.",
            "The last line makes the density argument concrete instead of hand-wavy.",
        ],
        "expected_output": """adjacency list:
  A -> [('B', 3), ('C', 1)]
  B -> [('C', 2)]
  C -> [('A', 4)]
  D -> [('B', 5)]
nodes: ['A', 'B', 'C', 'D']
  A: [0, 3, 1, 0]
  B: [0, 0, 2, 0]
  C: [4, 0, 0, 0]
  D: [0, 5, 0, 0]
edge C->A: 4
edge A->D: 0
out-degree: {'A': 2, 'B': 1, 'C': 1, 'D': 1}
list space O(V+E): 9 entries, matrix space O(V^2): 16 cells""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A BFS returns nothing for a vertex that clearly has edges. The graph was built with "
            "adj = [[]] * n, which creates n references to the same list - adding a neighbour to one "
            "vertex adds it to all of them, and the 'empty' vertices are not empty. Diagnose by "
            "printing id(adj[0]) == id(adj[1]): it is True, before any algorithm runs. Fix it with "
            "adj = [[] for _ in range(n)]. A second classic: an undirected graph is built by inserting "
            "only u->v, so BFS from v cannot reach u - print both endpoints' adjacency. A third: a "
            "matrix indexed by node name instead of position, which raises KeyError or silently reads "
            "the wrong row - always map names to positions once."
        ),
        "followups": [
            {
                "q": "When would you choose a matrix over a list?",
                "a": "For dense graphs (E close to V^2), constant-time edge existence, and algorithms expressed over the whole matrix: Floyd-Warshall O(V^3), transitive closure, or bit-parallel methods. When V is small, a bitset row is also cache-friendly. For a sparse graph with millions of vertices the matrix is impossible.",
            },
            {
                "q": "How do you store weighted directed edges?",
                "a": "In a list: adj[u].append((v, w)); in a matrix: matrix[u][v] = w with a sentinel for absence. Keep the edge list too if an algorithm sorts edges - Kruskal wants exactly that.",
            },
            {
                "q": "What is the difference between a graph and a tree, and why does it matter for traversal?",
                "a": "A tree is connected and acyclic with n-1 edges, so a traversal never revisits a node except via its parent. A general graph can have cycles and multiple paths, so every traversal must carry a visited set or it loops forever. A DAG has no directed cycles but can still have several paths to one node.",
            },
            {
                "q": "How do you represent a graph with 100 million edges?",
                "a": "Compressed sparse row: one flat array of targets plus an offset per vertex - O(V+E) with better locality than a list of lists. Or keep the edges externally and process them in chunks. Weighted variants add a parallel weights array.",
            },
            {
                "q": "How do you test whether an edge already exists in an adjacency list?",
                "a": "Scan the neighbours: O(degree), O(V) worst case. If edge tests are hot, add a set per vertex or a matrix/bitset. That is the list-versus-matrix trade-off applied per operation rather than per graph.",
            },
        ],
        "spoken_answer": (
            "A graph is vertices and edges, and the representation is a design decision. An "
            "adjacency list is O(V+E) space and iterates neighbours in O(degree) - the default for "
            "sparse graphs and for BFS or Dijkstra. A matrix is O(V^2) space with O(1) edge lookup - "
            "right for dense graphs, Floyd-Warshall and bit tricks. Weighted directed edges are just "
            "(target, weight) pairs in the list or a number in the matrix, with a sentinel for "
            "absence. The bugs I watch for are aliased rows from [[]] * n, inserting only one "
            "direction for an undirected graph, and confusing 'weight 0' with 'no edge'."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/__init__.py `validate` checks that every prerequisite exists and that the graph has no cycle. What graph is that, and what would a matrix cost?",
                "a": "A directed graph with one vertex per topic and an edge from a topic to each prerequisite. V is the number of topics (dozens) and E is small, so the JSON prerequisite lists act as an adjacency list; a V x V matrix would be almost all zeros. The cycle check itself is a DFS with grey and black sets.",
            },
            {
                "q": "app/coach/models.py:84 stores prerequisites as a JSON list per topic. What is the in-memory graph shape after loading all topics?",
                "a": "An adjacency list keyed by slug, built in app/coach/prep.py:157 `_prereq_order` as by_slug plus each topic's prerequisite list. The database stores rows and the algorithm derives the index - the same edge-list-to-adjacency-list step as the lesson.",
            },
            {
                "q": "app/coach/skills.py maps skills to curriculum topics. Is that a graph, and what would the edges be?",
                "a": "Yes - a bipartite graph between skills and topics, with an edge when a topic's keywords or title match a skill alias. Matching walks that structure implicitly; making it explicit would allow queries like 'which skills have no topic?' (a coverage gap) with a simple set difference over the two vertex sets.",
            },
        ],
        "exercise": (
            "Run unchanged. Then make the graph undirected (insert both directions) and recompute "
            "the degrees. Then add a function edge_exists(u, v) for both representations and count "
            "how many steps each takes."
        ),
        "common_errors": [
            "Building an adjacency list with [[]] * n, which aliases every row.",
            "Inserting only one direction for an undirected edge.",
            "Indexing a matrix by vertex name instead of position.",
            "Using 0 as 'no edge' in a weighted matrix.",
            "Assuming a matrix is faster for every graph - its neighbour scan is O(V).",
            "Forgetting vertices that appear only as targets.",
        ],
        "modifications": [
            "Add a reverse adjacency list for in-degree and re-run the degree print.",
            "Store the graph as a dict of dicts (neighbour -> weight) and compare edge lookup.",
            "Make the matrix use None for absence and fix the edge prints.",
        ],
        "challenge": (
            "Compare the two representations on your own graph: measure the space for three "
            "densities and explain where the matrix stops being viable."
        ),
        "interview": [
            {"q": "Compare adjacency list and adjacency matrix representations.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you model a follower graph in a database?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Given a graph of dependencies, how do you store and query it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-bfs-dfs": {
        "depth": "full",
        "intro": (
            "In one sentence: BFS and DFS are the same traversal with a different frontier container "
            "- a queue explores in waves and finds shortest unweighted paths, a stack or recursion "
            "goes deep and suits cycles, components and topological order. This lesson runs both on "
            "one graph, computes distances, components and a cycle check."
        ),
        "what": (
            "Breadth-first search visits a node, enqueues its unvisited neighbours and repeats "
            "FIFO - so nodes are visited in order of distance. Depth-first search visits a node and "
            "fully explores one neighbour before the next - LIFO via an explicit stack or the call "
            "stack. On an adjacency list both are O(V+E), and on a general graph both need a visited "
            "set."
        ),
        "why": (
            "They are the base of most graph algorithms: BFS gives shortest paths in unweighted "
            "graphs, level order and bipartiteness; DFS gives cycle detection, topological sort, "
            "connected components and bridges. Interviewers care about the invariant (visited) and "
            "the cost (O(V+E)), and that BFS's shortest-path guarantee dies the moment edges have "
            "different weights."
        ),
        "where": [
            "Web crawling and link discovery",
            "Social network degrees of separation",
            "Maze and puzzle solving",
            "Dependency resolution and build order",
            "Garbage collection (mark and sweep)",
            "Flood fill and image regions",
        ],
        "how": [
            "BFS: queue = deque([start]); mark start seen; pop left; for each unseen neighbour, mark and enqueue.",
            "Mark on enqueue, not on dequeue: otherwise a node can enter the queue several times.",
            "Distances: distance[v] = distance[u] + 1 at discovery; FIFO order makes the first path shortest in edge count.",
            "DFS recursive: seen.add(node); for each unseen neighbour: recurse. The call stack is the frontier.",
            "DFS iterative: pop from a stack; mark; push unvisited neighbours (reverse the order to match recursion).",
            "Components: loop over every vertex and start a traversal from each unvisited one.",
            "Undirected cycle detection: pass the parent; a seen neighbour that is not the parent is a cycle.",
            "Directed cycle detection: three colours - grey on the current stack, black finished; an edge to grey is a back edge.",
            "Complexity: O(V+E) with adjacency lists, O(V^2) with a matrix.",
        ],
        "tradeoffs": [
            "BFS uses O(width) memory and DFS O(height): on a star BFS holds every leaf, DFS holds one path.",
            "BFS gives shortest unweighted paths; DFS does not - it may reach a node by a longer path first.",
            "Recursive DFS is short but overflows on deep graphs; iterative DFS is longer but safe.",
            "Marking on enqueue avoids duplicates in BFS; marking on push in DFS changes the visit order.",
            "Directed cycle detection needs colours; the undirected parent trick is wrong for directed graphs.",
            "For topological order, DFS post-order is simple but Kahn's BFS detects cycles more directly.",
        ],
        "architecture": [
            "input: adjacency list",
            "frontier: deque (BFS) or stack/recursion (DFS)",
            "bookkeeping: visited set plus distance, parent or colour",
            "outputs: visit order, distances, components, cycle flag, topological order",
            "variants: multi-source BFS, iterative deepening, colour DFS",
        ],
        "worked_example": (
            "The code graph has edges A-B, A-C, B-D, C-D, D-E and an isolated F. BFS from A visits "
            "A(0), B(1), C(1), D(2), E(3): D is discovered from B at distance 2 and the later C path "
            "cannot improve it. DFS from A with sorted neighbours visits A, B, D, C, E - D before C "
            "because it commits to B's subtree. Both visit the same five nodes in O(V+E); only the "
            "order and the distance guarantee differ. F needs a second traversal, which is exactly "
            "what components() does."
        ),
        "skeleton": """from collections import deque

GRAPH = {
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D"],
    "D": ["B", "C", "E"],
    "E": ["D"],
    "F": [],
}


def bfs(start):
    # TODO: queue + distance dict, return order and distances
    ...


def dfs(node, seen, order):
    # TODO: mark, append, recurse into unvisited neighbours
    ...


def components():
    # TODO: run dfs from every unvisited node
    ...


def has_cycle():
    # TODO: undirected DFS with a parent argument
    ...


# TODO: print the BFS order and distances from A, the DFS order,
# the components and whether there is a cycle
""",
        "implementation": """from collections import deque

GRAPH = {
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D"],
    "D": ["B", "C", "E"],
    "E": ["D"],
    "F": [],
}


def bfs(start):
    distance = {start: 0}
    order = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour in sorted(GRAPH[node]):
            if neighbour not in distance:
                distance[neighbour] = distance[node] + 1
                queue.append(neighbour)
    return order, distance


def dfs(node, seen, order):
    seen.add(node)
    order.append(node)
    for neighbour in sorted(GRAPH[node]):
        if neighbour not in seen:
            dfs(neighbour, seen, order)


def components():
    seen, groups = set(), []
    for node in sorted(GRAPH):
        if node not in seen:
            group = []
            dfs(node, seen, group)
            groups.append(group)
    return groups


def has_cycle():
    seen = set()

    def visit(node, parent):
        seen.add(node)
        for neighbour in GRAPH[node]:
            if neighbour not in seen:
                if visit(neighbour, node):
                    return True
            elif neighbour != parent:
                return True
        return False

    for node in GRAPH:
        if node not in seen and visit(node, None):
            return True
    return False


bfs_order, distances = bfs("A")
dfs_order = []
dfs("A", set(), dfs_order)
print(f"bfs order:  {bfs_order}")
print(f"distances:  {dict(sorted(distances.items()))}")
print(f"dfs order:  {dfs_order}")
print(f"components: {components()}")
print(f"cycle:      {has_cycle()}")
""",
        "line_notes": [
            "The distance dict doubles as the visited set in bfs - one structure instead of two.",
            "sorted(GRAPH[node]) is only for deterministic output; neighbour order does not affect correctness.",
            "dfs marks seen on entry; marking on exit would allow the same node to be visited twice.",
            "components loops over every vertex, not just the start - that is how F is found.",
            "has_cycle passes the parent so the edge back to it is not mistaken for a cycle.",
            "In an undirected graph any seen non-parent neighbour is a cycle; directed graphs need colours.",
            "bfs_order and dfs_order visit the same node set - the difference is only the order.",
        ],
        "expected_output": """bfs order:  ['A', 'B', 'C', 'D', 'E']
distances:  {'A': 0, 'B': 1, 'C': 1, 'D': 2, 'E': 3}
dfs order:  ['A', 'B', 'D', 'C', 'E']
components: [['A', 'B', 'D', 'C', 'E'], ['F']]
cycle:      True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A crawler using BFS never finishes on a two-page site where each page links to the "
            "other. The visited set is checked but never added, so A enqueues B and B enqueues A "
            "forever. Diagnose by logging the queue length per iteration - it grows instead of "
            "shrinking - and by printing whether a node was already seen when it was enqueued. Fix: "
            "mark on enqueue and check before enqueue. A second classic: using a list as a queue with "
            "pop(0), which is O(n) per pop and turns BFS into O(V^2); use collections.deque. A third: "
            "recursive DFS on a 100k-node path raises RecursionError - switch to an explicit stack."
        ),
        "followups": [
            {
                "q": "Why does BFS find shortest paths in an unweighted graph but DFS does not?",
                "a": "BFS dequeues nodes in non-decreasing distance: when a node is processed, every unvisited neighbour is at distance d+1 and no closer node can appear later. DFS dives to the end of one path before trying alternatives, so the first time it reaches a node may not be the shortest route.",
            },
            {
                "q": "Why is the visited set mandatory?",
                "a": "Without it any cycle makes the traversal revisit forever - the BFS queue grows and DFS recurses until the stack overflows. Even on a DAG with shared children, a node is visited once per path, which can be exponential. The set bounds each vertex to O(1) visits, giving O(V+E).",
            },
            {
                "q": "How do you detect a cycle in a directed graph?",
                "a": "Colour DFS: white unvisited, grey on the current stack, black finished. An edge to a grey node is a back edge and proves a cycle; an edge to black is a cross or forward edge and is safe. The undirected parent trick fails here because u->v and u->w->v are not cycles.",
            },
            {
                "q": "BFS or DFS for topological sort?",
                "a": "Both work: DFS post-order reversed is topological (only if acyclic), while Kahn's BFS repeatedly removes in-degree-zero nodes and detects a cycle if fewer than V are removed. Kahn's is easier to reason about and gives a natural level order.",
            },
            {
                "q": "When does BFS stop being the shortest-path algorithm?",
                "a": "As soon as edges have different weights - BFS minimises edge count, not total weight. Use Dijkstra with a heap for non-negative weights, Bellman-Ford for negative edges, and 0-1 BFS with a deque when weights are only 0 or 1.",
            },
        ],
        "spoken_answer": (
            "BFS and DFS are one traversal with two frontiers. BFS uses a queue, marks on enqueue "
            "and visits in waves, so in an unweighted graph the first time it reaches a node is the "
            "shortest path. DFS uses a stack or recursion and commits to a path, which is natural "
            "for components, cycle detection and topological order. Both are O(V+E) on adjacency "
            "lists and both are wrong without a visited set. The details that matter: mark on "
            "enqueue for BFS, use deque not list.pop(0), pass the parent for undirected cycles, and "
            "use three colours for directed ones."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/__init__.py `visit` marks `visiting` before recursing and moves the slug to `visited` afterwards. What breaks with a single `seen` set?",
                "a": "One set cannot distinguish a node on the current stack (grey) from one already finished (black). In a DAG with a shared prerequisite the second encounter is a cross edge and is safe to skip; in a cycle the encounter is a back edge. With one set you either report false cycles or miss real ones.",
            },
            {
                "q": "app/coach/prep.py:157 `_prereq_order` appends a topic after visiting its prerequisites. Why post-order rather than pre-order?",
                "a": "Post-order guarantees a prerequisite is appended before the topic that depends on it - exactly the topological order the prep pack needs. Pre-order would append the topic first and show it before its prerequisites. It is the same 'reverse the post-order' fact as topological sort.",
            },
            {
                "q": "The same function only recurses into a prerequisite found in `by_slug`. What does that mean for the traversal?",
                "a": "It traverses the induced subgraph of selected topics, not the full prerequisite graph: edges to unselected topics are ignored so the pack stays within its size budget. The order among selected topics is still valid, because a prerequisite that is not shown cannot be ordered anyway.",
            },
        ],
        "exercise": (
            "Run unchanged. Then make the graph directed and fix has_cycle with three colours, "
            "predicting what changes first. Then remove the visited set from BFS and observe the "
            "infinite loop on the A-B cycle with a small iteration guard."
        ),
        "common_errors": [
            "Forgetting the visited set, which loops forever on cycles.",
            "Marking visited on dequeue in BFS, allowing duplicate queue entries.",
            "Using list.pop(0) as a queue - O(n) per pop.",
            "Treating the first DFS path as the shortest.",
            "Using the parent trick for directed cycle detection.",
            "Recursive DFS on a deep graph causing RecursionError.",
        ],
        "modifications": [
            "Run BFS from D and compare distances with those from A.",
            "Make the graph directed, re-run has_cycle, then implement the colour version.",
            "Replace the adjacency list with a matrix and rewrite the neighbour loop.",
        ],
        "challenge": (
            "Implement Kahn's algorithm on the topic prerequisite graph and compare its order with "
            "app/coach/prep.py::_prereq_order."
        ),
        "interview": [
            {"q": "BFS versus DFS - how do you choose?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Detect a cycle in a directed graph.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Find the shortest path in a maze.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-dp": {
        "depth": "full",
        "intro": (
            "In one sentence: dynamic programming is recursion plus a cache over overlapping "
            "subproblems, or equivalently a table filled in dependency order. This lesson compares "
            "memoisation and tabulation on Fibonacci, shows greedy failing on coin change, and fills "
            "a two-dimensional LCS table."
        ),
        "what": (
            "DP applies when a problem has optimal substructure (the answer is built from answers to "
            "subproblems) and overlapping subproblems (the same subproblem recurs). There are two "
            "styles: top-down memoisation (recurse and cache by state) and bottom-up tabulation "
            "(define the order and fill a table). The hard part is the state and the recurrence, not "
            "the code."
        ),
        "why": (
            "Naive Fibonacci recursion is O(2^n) because it recomputes the same values; with a cache "
            "it is O(n). Interviews use DP to test whether you can define state precisely and justify "
            "a recurrence - the same skill as complexity analysis. It is also load-bearing in real "
            "systems: edit distance for spelling and diff, sequence alignment, resource allocation "
            "and shortest paths."
        ),
        "where": [
            "Edit distance, spell correction and diff",
            "Sequence alignment in bioinformatics",
            "Knapsack and resource allocation",
            "Shortest paths: Bellman-Ford, Floyd-Warshall",
            "Text segmentation and word breaking",
            "Scheduling and inventory optimisation",
        ],
        "how": [
            "Define the state: the parameters that fully describe a subproblem (index, remaining capacity, i/j positions).",
            "Write the recurrence from a choice: take or skip, match or edit, last coin.",
            "Write the base cases: empty prefix, zero capacity - values you can answer directly.",
            "Memoise: cache keyed by the state; it only works if the state is complete.",
            "Tabulate: order the loops so dependencies are computed first; the state dimensions become loop dimensions.",
            "Reduce space when a row depends only on the previous row (knapsack, LCS, edit distance).",
            "Reconstruct the solution by storing choices or walking the table backwards.",
        ],
        "tradeoffs": [
            "Memoisation: easy to derive from the recurrence and only computes reachable states, but pays recursion depth and hash overhead.",
            "Tabulation: no recursion, predictable memory and rollable arrays, but you must find the order and it computes every state, even unreachable ones.",
            "Space vs time: the full table enables reconstruction; two rolling rows save memory but lose the path unless you store choices.",
            "Greedy vs DP: greedy is faster but correct only with a proof; DP is safer but slower.",
            "State granularity: too little state is wrong, too much makes the table huge.",
            "Caching vs invalidation: a memo is only as correct as its key and its lifetime.",
        ],
        "architecture": [
            "problem -> state definition -> recurrence -> base cases",
            "top-down: recursion plus a memo dict or lru_cache",
            "bottom-up: a table plus the loop order",
            "reconstruction: parent pointers or a backward pass",
            "space optimisation: rolling array once dependencies are clear",
        ],
        "worked_example": (
            "Coin change with coins [1, 5, 6] and amount 10. Greedy takes 6 and then four 1s: five "
            "coins. The DP table computes best[10] = min(best[9], best[5], best[4]) + 1 = 2, from "
            "5+5. The greedy choice is locally best and globally wrong - the counterexample that "
            "proves greedy needs a proof. Fibonacci shows the second half: fib(10) = 55 from both "
            "memoisation and two rolling variables, the same recurrence with different memory."
        ),
        "skeleton": """from functools import lru_cache


def fib_memo(n):
    # TODO: inner recursive fib with @lru_cache
    ...


def fib_table(n):
    # TODO: two rolling variables
    ...


def coin_change(coins, amount):
    # TODO: best[amount] table over every value
    ...


def lcs(left, right):
    # TODO: (len(left)+1) x (len(right)+1) table
    ...


# TODO: print fib(10) both ways, coin_change([1, 5, 6], 10),
# coin_change([2], 7) and lcs("coach", "cache")
""",
        "implementation": """from functools import lru_cache


def fib_memo(n):
    @lru_cache(maxsize=None)
    def fib(k):
        if k < 2:
            return k
        return fib(k - 1) + fib(k - 2)

    return fib(n)


def fib_table(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def coin_change(coins, amount):
    best = [0] + [float("inf")] * amount
    for value in range(1, amount + 1):
        for coin in coins:
            if coin <= value:
                best[value] = min(best[value], best[value - coin] + 1)
    return -1 if best[amount] == float("inf") else best[amount]


def lcs(left, right):
    table = [[0] * (len(right) + 1) for _ in range(len(left) + 1)]
    for i in range(1, len(left) + 1):
        for j in range(1, len(right) + 1):
            if left[i - 1] == right[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])
    return table[-1][-1]


print(f"fib(10) memo:  {fib_memo(10)}")
print(f"fib(10) table: {fib_table(10)}")
print(f"coin change [1, 5, 6] -> 10: {coin_change([1, 5, 6], 10)}")
print(f"coin change [2] -> 7:       {coin_change([2], 7)}")
print(f"lcs('coach', 'cache'):      {lcs('coach', 'cache')}")
""",
        "line_notes": [
            "The cache key is the function argument - the state must include everything the result depends on.",
            "Base cases come first; without them the recursion never stops.",
            "The tabulated Fibonacci keeps only two values because each depends on the previous two.",
            "The coin loop tries every coin as the last one, so best[value - coin] is already computed.",
            "float('inf') is the unreachable sentinel; the final check converts it to -1.",
            "LCS rows are prefixes of left and columns prefixes of right.",
            "A match extends the diagonal; a mismatch takes the better of skipping left or right.",
            "table[-1][-1] is the answer for the full strings.",
        ],
        "expected_output": """fib(10) memo:  55
fib(10) table: 55
coin change [1, 5, 6] -> 10: 2
coin change [2] -> 7:       -1
lcs('coach', 'cache'):      4""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A 'make change' endpoint returns 5 coins for [1, 5, 6], 10 while the optimal answer is "
            "2. The code is greedy: take the largest coin that fits. Diagnose by brute-forcing all "
            "combinations for small amounts and comparing - the first mismatch is the counterexample. "
            "Fix it with DP over amounts (best[v] = 1 + min(best[v - c])) and add the counterexample as "
            "a test. A second classic: memoisation returns wrong answers because the key omits a "
            "parameter - caching knapsack by index only, ignoring capacity; reproduce by comparing "
            "memo and brute force on random small inputs. A third: the table is filled in the wrong "
            "order, so a cell reads a value that is not computed yet - print the table after each row."
        ),
        "followups": [
            {
                "q": "How do you know a problem is DP?",
                "a": "Two properties: optimal substructure (an optimal solution contains optimal solutions of subproblems) and overlapping subproblems (the same state recurs). If subproblems do not overlap, divide and conquer is enough - merge sort is the counterexample to 'recursion plus cache'. If a local choice can be proven, greedy is faster. Then define the state and the recurrence.",
            },
            {
                "q": "Memoisation or tabulation?",
                "a": "Memoisation when the recurrence is natural, the state space is sparse, or you want only reachable states. Tabulation when you need predictable memory, no recursion limit, rolling-array optimisation, or the full table for reconstruction. When every state is reached they have the same asymptotic complexity.",
            },
            {
                "q": "How do you reduce LCS space from O(n*m) to O(m)?",
                "a": "Row i depends only on row i-1 and the diagonal from it, so keep two rows and swap them. You lose the ability to reconstruct the subsequence from the table; keep the full table or store choices if you need the path.",
            },
            {
                "q": "Why does greedy fail for coin change but work for interval scheduling?",
                "a": "Greedy needs a proof that the local choice is safe. Interval scheduling has an exchange argument: the earliest-ending interval can replace the first interval of any optimal solution. Coin systems without that property - [1, 5, 6] - produce counterexamples. Greedy is a hypothesis until proven.",
            },
            {
                "q": "How do you reconstruct the chosen items, not just the optimal value?",
                "a": "Store a parent or choice per cell (took the item or not, matched or skipped) while filling, then walk backwards from the final state. Alternatively recompute: at each cell compare with the alternatives and follow the one that explains the value. Storing choices costs memory; recomputing costs time.",
            },
        ],
        "spoken_answer": (
            "Dynamic programming is for problems with optimal substructure and overlapping "
            "subproblems. I define the state, write the recurrence from the choice, set base cases, "
            "then either memoise the recursion or fill a table in dependency order. Memoisation is "
            "easier to derive; tabulation controls memory and allows rolling arrays. The classic "
            "traps are an incomplete state in the cache key and assuming greedy works without a "
            "proof - [1, 5, 6] for 10 is the counterexample. In real code, caches such as "
            "lru_cache in this repo are the same idea with a lifetime question attached."
        ),
        "project_drill": [
            {
                "q": "app/config.py:176 wraps get_settings in lru_cache(maxsize=1). Is that DP, and what is the state?",
                "a": "It is memoisation without overlapping subproblems in the DP sense: the state is empty (no arguments), so it caches one configuration object and avoids re-reading settings. The cache-key lesson still applies - if get_settings took an environment argument, maxsize=1 would be wrong because different arguments need different entries.",
            },
            {
                "q": "app/api/routes.py:66 keeps a manual `_llm_cache` with a timestamp and recomputes after 120 seconds. How is that different from lru_cache?",
                "a": "It is a one-entry time-based cache, not a size-based one: it trades freshness for latency. lru_cache would keep old values forever and evict by size. Choosing the cache policy is part of the design - the key, the lifetime and the invalidation - not just the dictionary.",
            },
            {
                "q": "app/coach/schedule.py:7 defines fixed learning blocks with minute counts. If you replaced that with an optimiser over a 300-minute budget, what would the DP state be?",
                "a": "A 0/1 knapsack: state (block index, minutes left), recurrence skip or take (expected value + best of the rest), table over minutes. The current code is a fixed list plus validation, so the DP would only be justified if a greedy allocation failed on a concrete counterexample - the same 'prove it before you optimise' rule as coin change.",
            },
        ],
        "exercise": (
            "Run unchanged. Then change the coin set to [1, 3, 4] with amount 6 and explain why "
            "greedy gives 3 coins (4+1+1) while DP gives 2 (3+3). Then turn the LCS table into a "
            "function that returns the actual subsequence."
        ),
        "common_errors": [
            "Defining a state that omits a parameter the answer depends on.",
            "Filling the table in the wrong order so cells read uncomputed values.",
            "Forgetting base cases or initialising the table with zeros when unreachable states matter.",
            "Assuming greedy is optimal without a counterexample search or proof.",
            "Confusing the number of states with the number of transitions when analysing complexity.",
            "Keeping the full table when only the previous row is needed (or the reverse - losing reconstruction).",
        ],
        "modifications": [
            "Rewrite coin_change with a memoised recursion and compare the number of calls.",
            "Reduce LCS to two rows and check that the length is unchanged.",
            "Add an edit-distance function reusing the LCS table shape.",
        ],
        "challenge": (
            "Implement edit distance with rolling rows and reconstruct the alignment (which characters "
            "were substituted, inserted or deleted)."
        ),
        "interview": [
            {"q": "Solve climbing stairs / Fibonacci with and without memoisation.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Solve 0/1 knapsack and state the recurrence.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Find the longest common subsequence of two strings.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-networks-tcp-ip": {
        "depth": "full",
        "intro": (
            "In one sentence: IP moves packets best-effort between hosts, and TCP turns that "
            "unreliable service into an ordered byte stream with acknowledgements, retransmission and "
            "flow control. This lesson builds and verifies an IPv4 header, simulates stop-and-wait "
            "delivery over a lossy link, and maps the layers."
        ),
        "what": (
            "The TCP/IP model has four practical layers: link (Ethernet/Wi-Fi), internet (IP), "
            "transport (TCP/UDP) and application (HTTP/DNS). IP is connectionless and best-effort: no "
            "ordering, no delivery guarantee, no duplicate suppression. TCP adds a connection "
            "(handshake), sequence numbers, cumulative acknowledgements, retransmission on timeout, "
            "flow control and congestion control. UDP keeps the datagram model and adds ports and an "
            "optional checksum."
        ),
        "why": (
            "Every backend bug involving timeouts, retries, partial reads or hanging connections is a "
            "layer question: DNS, TCP connect, TLS, the server, or the payload? Knowing what each "
            "layer does and does not guarantee tells you where to look - and why the application must "
            "still frame messages and be idempotent even though TCP is 'reliable'."
        ),
        "where": [
            "HTTP APIs and webhooks",
            "Database connections and pooling",
            "gRPC and streaming services",
            "Real-time media over UDP",
            "DNS lookups",
            "Load balancers and proxies",
            "Mobile and lossy networks",
        ],
        "how": [
            "Encapsulation: application bytes -> TCP segment (ports, seq, ack, flags, window) -> IP packet (addresses, ttl, protocol, checksum) -> link frame.",
            "The IPv4 header holds version/IHL, total length, ttl, protocol, header checksum and addresses; TTL decreases at every router.",
            "The checksum is the ones-complement sum of 16-bit words; a valid header verifies to zero.",
            "The TCP handshake is SYN (seq=x), SYN-ACK (seq=y, ack=x+1), ACK (ack=y+1) - it synchronises both sequence spaces.",
            "Data segments carry the next byte offset; the receiver ACKs the next expected byte (cumulative).",
            "Loss: no ACK before the timeout -> retransmit; duplicate ACKs hint at a gap and trigger fast retransmit.",
            "Flow control: the receiver advertises a window; congestion control additionally limits in-flight data.",
            "UDP adds ports and a checksum but no handshake and no retransmission - the application owns reliability.",
        ],
        "tradeoffs": [
            "TCP vs UDP: reliability and ordering versus latency and control. TCP for HTTP, databases and file transfer; UDP for media, games, DNS and QUIC, which rebuilds reliability in user space.",
            "Head-of-line blocking: one lost TCP segment delays everything after it, even data that arrived - HTTP/2 still suffers at the TCP layer; QUIC isolates streams.",
            "Retransmission timeout: too short wastes bandwidth, too long adds latency; RTT estimation adapts it.",
            "Nagle's algorithm batches small writes but adds latency; TCP_NODELAY trades bandwidth for responsiveness.",
            "The IPv4 header checksum is cheap but recomputed at every hop because TTL changes; IPv6 drops it.",
            "Application retries improve success but require idempotency - TCP cannot know whether the peer processed the bytes.",
        ],
        "architecture": [
            "application: HTTP, DNS, SMTP",
            "transport: TCP (reliable stream) or UDP (datagram)",
            "internet: IP addressing, routing, fragmentation",
            "link: Ethernet, Wi-Fi, ARP",
            "boundary: sockets expose the transport; the OS owns the TCP state machine",
        ],
        "worked_example": (
            "The header packs version 4 and IHL 5 into one byte, so the header is 20 bytes; the total "
            "length is 60 (20 header + 40 payload), TTL 64, protocol 6 (TCP), source 192.168.1.10 and "
            "destination 10.0.0.5. The checksum field is computed last and the whole header then "
            "verifies to zero. In the transfer, three segments with segment 1 lost once: seq 0, 1 and "
            "2 are delivered with ACKs 1, 2 and 3, and the retransmission makes four transmissions in "
            "total. UDP would deliver two of three and leave the gap to the application."
        ),
        "skeleton": """import struct


def checksum(data):
    # TODO: 16-bit ones-complement sum, then complement
    ...


def ipv4_header(source, target, payload_length, ttl=64, protocol=6):
    # TODO: pack version/IHL, total length, ttl, protocol and addresses
    # TODO: compute the checksum with the field zeroed, then write it back
    ...


def transfer(segments, lossy):
    # TODO: stop-and-wait: retransmit a lost segment after a timeout
    ...


# TODO: parse the header back, verify the checksum, run one lossy transfer
# TODO: print the four-layer table
""",
        "implementation": """import struct


def checksum(data):
    if len(data) % 2:
        data += b"\\x00"
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) + data[i + 1]
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def ipv4_header(source, target, payload_length, ttl=64, protocol=6):
    header = struct.pack(
        "!BBHHHBBH4s4s",
        (4 << 4) | 5,
        0,
        20 + payload_length,
        0,
        0,
        ttl,
        protocol,
        0,
        bytes(map(int, source.split("."))),
        bytes(map(int, target.split("."))),
    )
    return header[:10] + struct.pack("!H", checksum(header)) + header[12:]


packet = ipv4_header("192.168.1.10", "10.0.0.5", payload_length=40)
version, _, total, _, _, ttl, protocol, _, source, target = struct.unpack("!BBHHHBBH4s4s", packet)
print(f"version: {version >> 4}, header length: {(version & 0x0F) * 4} bytes")
print(f"total length: {total}, ttl: {ttl}, protocol: {protocol} (TCP)")
print(f"source: {'.'.join(map(str, source))}, destination: {'.'.join(map(str, target))}")
print(f"header checksum valid: {checksum(packet) == 0}")


def transfer(segments, lossy):
    pending_loss = set(lossy)
    seq = 0
    delivered = []
    transmissions = 0
    while seq < len(segments):
        transmissions += 1
        if seq in pending_loss:
            pending_loss.remove(seq)
            print(f"seq={seq} lost -> timeout, retransmit")
            continue
        print(f"seq={seq} delivered, ack={seq + 1}")
        delivered.append(segments[seq])
        seq += 1
    return delivered, transmissions


segments = ["hello ", "world", "!"]
delivered, attempts = transfer(segments, lossy={1})
print(f"delivered: {''.join(delivered)!r} in {attempts} transmissions")

print("layers:")
for name, examples in [
    ("application", "HTTP, DNS, SMTP"),
    ("transport", "TCP, UDP"),
    ("internet", "IP, ICMP"),
    ("link", "Ethernet, Wi-Fi"),
]:
    print(f"  {name:12} {examples}")
""",
        "line_notes": [
            "struct with ! is network byte order (big-endian), which is what TCP/IP headers use.",
            "version_ihl packs two 4-bit fields: version in the high nibble, header length in 32-bit words in the low one.",
            "The checksum field must be zero while computing, then written back at offset 10.",
            "Verifying a header means summing it including the checksum - a valid one complements to zero.",
            "bytes(map(int, '10.0.0.5'.split('.'))) builds the four address bytes.",
            "The stop-and-wait sender advances seq only after an ACK - the cumulative ack is the next expected byte.",
            "A lost segment is detected by timeout; the sender has no other signal.",
            "The layer table is the mental map for 'which layer is broken?'.",
        ],
        "expected_output": """version: 4, header length: 20 bytes
total length: 60, ttl: 64, protocol: 6 (TCP)
source: 192.168.1.10, destination: 10.0.0.5
header checksum valid: True
seq=0 delivered, ack=1
seq=1 lost -> timeout, retransmit
seq=1 delivered, ack=2
seq=2 delivered, ack=3
delivered: 'hello world!' in 4 transmissions
layers:
  application  HTTP, DNS, SMTP
  transport    TCP, UDP
  internet     IP, ICMP
  link         Ethernet, Wi-Fi""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An API client hangs on large POSTs while small GETs work and ping succeeds. Ping proves "
            "IP connectivity, small requests prove DNS, TCP and TLS; the difference is payload size, "
            "which points at MTU/fragmentation: the packet has DF set, a router drops it, and the ICMP "
            "'fragmentation needed' is filtered, so TCP never learns. Diagnose with a smaller payload "
            "or MSS clamping, and capture traffic to see retransmissions without ACKs. A second "
            "classic: a receiver assumes one recv() equals one message - TCP is a byte stream, so a "
            "10 KB JSON body can arrive in three pieces; fix it with length-prefix or delimiter "
            "framing and read until complete. A third: retrying a POST that was actually processed "
            "duplicates the action - use idempotency keys, not just TCP."
        ),
        "followups": [
            {
                "q": "TCP guarantees delivery - so why does my application still need retries?",
                "a": "TCP guarantees reliable, ordered bytes only while the connection is healthy. If the peer crashes, the network partitions, or the process dies after committing but before ACKing, the sender gets a reset or a timeout - and the first attempt may have succeeded. The application must retry and must be idempotent, because TCP cannot know whether the peer processed the bytes.",
            },
            {
                "q": "Why a three-way handshake and not two?",
                "a": "Both sides must agree on initial sequence numbers and confirm that the other can send and receive. SYN and SYN-ACK establish both directions; the final ACK confirms the client received the server's sequence number. With two steps the server could not know the client heard its ISN.",
            },
            {
                "q": "TCP or UDP for a video call?",
                "a": "UDP: media tolerates loss but not delay, and retransmitting an old frame is useless. The application adds jitter buffers, FEC and congestion control (RTP/WebRTC). TCP would stall the stream on a lost packet because of head-of-line blocking.",
            },
            {
                "q": "What is head-of-line blocking?",
                "a": "In TCP, bytes are delivered in order: a lost segment blocks delivery of every later byte until it is retransmitted, even bytes that already arrived. HTTP/2 multiplexing still sits on one TCP connection, which is why QUIC moved streams into user space over UDP to isolate losses per stream.",
            },
            {
                "q": "What does a socket actually give the application?",
                "a": "A file-descriptor-like handle to the OS's TCP or UDP state machine: send() appends bytes to a stream buffer, recv() returns whatever has arrived up to the size you ask for, connect() performs the handshake and accept() returns new connections. It is not a message API - framing is the application's job.",
            },
        ],
        "spoken_answer": (
            "IP is best-effort packet delivery with addressing and routing; TCP adds a connection, "
            "sequence numbers, cumulative ACKs, retransmission, flow control and congestion control "
            "on top. UDP keeps the datagram model with ports. Encapsulation explains the layers: "
            "HTTP bytes inside a TCP segment inside an IP packet inside a link frame. The header "
            "checksum verifies to zero, and a lost segment is retransmitted only after a timeout. "
            "The interview point is that reliability is scoped: TCP does not tell the application "
            "whether the peer processed the request, so framing, timeouts, retries and idempotency "
            "remain the application's job."
        ),
        "project_drill": [
            {
                "q": "app/server.py:33 probes http://127.0.0.1:8077/health with httpx before starting. Which layers does that one call exercise, even on localhost?",
                "a": "All of them except the physical link: DNS is skipped because it is a literal IP, then TCP connect to port 8077, an HTTP GET at the application layer, and the response status. It also explains why the loop catches exceptions - during startup the TCP connect can be refused until uvicorn is listening.",
            },
            {
                "q": "app/coach/company.py:65 calls socket.getaddrinfo(host, None) before fetching a page. Why separate DNS from the HTTP fetch?",
                "a": "getaddrinfo resolves names to addresses and raises gaierror on failure, which distinguishes 'the name does not resolve' from 'the server refused the connection'. That is the layer split in practice: DNS, TCP and HTTP failures need different messages and different retry decisions.",
            },
            {
                "q": "app/integrations/gmail.py:215 posts to a token endpoint with timeout=20. Why does an HTTP client still need a timeout if TCP is reliable?",
                "a": "TCP reliability is about bytes on an established connection, not about the peer answering. A server can accept the connection and never respond; without a timeout the client waits forever. Timeout plus retry plus idempotency is the application-level reliability layer on top of TCP.",
            },
        ],
        "exercise": (
            "Run unchanged. Then corrupt one byte of the header and watch the checksum check fail. "
            "Then change the lossy set to {0, 2} and count the transmissions, and compare with what "
            "UDP would have delivered."
        ),
        "common_errors": [
            "Believing TCP delivers messages rather than a byte stream.",
            "Assuming TCP means the application does not need retries or idempotency.",
            "Using little-endian packing for network headers.",
            "Forgetting that TTL changes at each hop and therefore the checksum must be recomputed.",
            "Treating a timeout as proof that the request did not happen.",
            "Debugging an application bug at the network layer (or the reverse).",
        ],
        "modifications": [
            "Add UDP-style delivery (no retransmission) to the transfer function and compare.",
            "Parse the header into a dict instead of a tuple and round-trip it.",
            "Add a three-way handshake print before the data transfer.",
        ],
        "challenge": (
            "Implement a tiny sliding-window sender: allow up to three unacknowledged segments and "
            "show how a single loss stalls only the window, not the whole transfer."
        ),
        "interview": [
            {"q": "TCP versus UDP - when do you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What happens when you type a URL and press Enter?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does HTTP need retries if TCP is reliable?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
