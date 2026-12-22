"""Deep interview blueprints for DSA and CS-fundamentals topics (batch AH).

Hand-written lessons for topics in the dsa, advanced_dsa and cs_fundamentals
tracks. Each entry follows the deep-topic contract in ``deep_topics``: a full
mechanism, trade-offs, runnable code with its exact expected output, a real
debugging case, exactly five answered follow-ups and a project drill grounded
in files that exist in this repository.

No app imports at import time: this module only defines data.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "dsa-trees-traversal": {
        "depth": "full",
        "intro": (
            "In one sentence: a tree traversal is a decision about when to visit a node - before, "
            "between or after its children - and that single choice gives sorted order on a BST, "
            "structural order for copying, and dependency order for evaluation. This lesson runs all "
            "four orders, writes in-order iteratively, and shows why the obvious BST validator is wrong."
        ),
        "what": (
            "A binary tree is a hierarchical structure where each node has at most two children, left "
            "and right. A traversal visits every node exactly once. The four classic orders are "
            "pre-order (node, left, right), in-order (left, node, right), post-order (left, right, node) "
            "and level order (breadth-first with a queue). The three depth-first orders differ only in "
            "where the visit sits relative to the two recursive calls."
        ),
        "why": (
            "The order encodes information. In-order on a BST is sorted; pre-order preserves structure "
            "so it can serialise and rebuild a tree; post-order processes children before the parent, "
            "which is what evaluation, deletion and bottom-up aggregation need; level order exposes "
            "layers and shortest paths in an unweighted tree. Choosing the wrong order is a silent "
            "logic bug, not a crash - the tree is fully visited either way."
        ),
        "where": [
            "File-system and document trees (XML, JSON, DOM)",
            "Expression evaluation: post-order is reverse-Polish evaluation",
            "Serialising and deserialising data structures",
            "Dependency resolution where children must finish first",
            "Rendering nested UI components",
            "BST operations that rely on sorted in-order output",
        ],
        "how": [
            "A node holds a value plus optional left and right children.",
            "Pre-order visits the node first: copy, serialise, or print structure.",
            "In-order visits between children: on a BST it emits values in sorted order.",
            "Post-order visits children first: free, evaluate, or aggregate bottom-up.",
            "Level order uses a FIFO queue and visits one depth at a time.",
            "The recursive in-order is three lines; the iterative version pushes the whole left spine, pops, then moves right.",
            "Height is 1 + max(height(left), height(right)), with the empty tree returning 0.",
            "Validating a BST needs an interval (low, high): a node must beat every left ancestor, not just its parent.",
        ],
        "tradeoffs": [
            "Recursion is the clearest code but consumes one stack frame per level; a degenerate tree of n nodes hits Python's recursion limit.",
            "Iterative traversal is unbounded in depth but needs an explicit stack and more code.",
            "DFS uses O(height) memory; BFS uses O(width) - for a balanced tree the last level is about n/2, so BFS can be far more expensive.",
            "Materialising a list is convenient but O(n); a generator yields nodes lazily when you only need a stream.",
            "In-order gives sorted output from a BST in O(n), but sorted output alone does not validate a BST unless you also track the previous value.",
            "Parent pointers make traversal easy but must be maintained on every mutation.",
        ],
        "architecture": [
            "Node: value, left, right",
            "DFS: the call stack (recursive) or an explicit stack (iterative)",
            "BFS: collections.deque as a FIFO queue",
            "Visit position: pre (before children), in (between), post (after)",
            "BST invariant: every node lies inside an open interval (low, high) inherited from ancestors",
        ],
        "worked_example": (
            "For the tree 4(2(1,3),6(5,7)): in-order gives 1 2 3 4 5 6 7, pre-order 4 2 1 3 6 5 7, "
            "post-order 1 3 2 5 7 6 4 and level order 4 2 6 1 3 5 7 - same nodes, four different orders. "
            "Height is 3. The sneaky tree 10(5(_,12),15) is not a BST: 12 sits in 10's left subtree but "
            "is greater than 10. The naive validator compares only a parent with its children (5 < 12 is "
            "fine), so it returns True; the bounds validator carries the interval down and returns False."
        ),
        "skeleton": """class Node:
    __slots__ = ("value", "left", "right")

    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def inorder(node):
    # TODO: left + [value] + right
    ...


def preorder(node):
    # TODO: visit before children
    ...


def postorder(node):
    # TODO: visit after children
    ...


def level_order(root):
    # TODO: FIFO queue, one level at a time
    ...


def inorder_iterative(root):
    # TODO: push the left spine, pop, move right
    ...


def is_bst(node, low=float("-inf"), high=float("inf")):
    # TODO: narrow the interval at every step
    ...
""",
        "implementation": """class Node:
    __slots__ = ("value", "left", "right")

    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def inorder(node):
    if node is None:
        return []
    return inorder(node.left) + [node.value] + inorder(node.right)


def preorder(node):
    if node is None:
        return []
    return [node.value] + preorder(node.left) + preorder(node.right)


def postorder(node):
    if node is None:
        return []
    return postorder(node.left) + postorder(node.right) + [node.value]


def inorder_iterative(root):
    out, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.value)
        node = node.right
    return out


def level_order(root):
    from collections import deque

    out, queue = [], deque([root] if root else [])
    while queue:
        node = queue.popleft()
        out.append(node.value)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return out


def height(node):
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))


def is_bst(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    if not low < node.value < high:
        return False
    return is_bst(node.left, low, node.value) and is_bst(node.right, node.value, high)


def is_bst_naive(node):
    # Compares each parent with its direct children only - the classic bug.
    if node is None:
        return True
    if node.left and node.left.value > node.value:
        return False
    if node.right and node.right.value < node.value:
        return False
    return is_bst_naive(node.left) and is_bst_naive(node.right)


tree = Node(4, Node(2, Node(1), Node(3)), Node(6, Node(5), Node(7)))
print("inorder         :", inorder(tree))
print("preorder        :", preorder(tree))
print("postorder       :", postorder(tree))
print("level order     :", level_order(tree))
print("inorder iterative:", inorder_iterative(tree))
print("height          :", height(tree))

sneaky = Node(10, Node(5, None, Node(12)), Node(15))
print("naive validator :", is_bst_naive(sneaky), "<- wrong")
print("bounds validator:", is_bst(sneaky), "<- right")""",
        "line_notes": [
            "Each recursive order is the same three ingredients rearranged; the visit position is the whole algorithm.",
            "level_order seeds the deque only when the root exists, so an empty tree returns [] instead of crashing.",
            "The iterative in-order pushes every left descendant before visiting, so the stack holds the path plus pending right turns.",
            "height returns 0 for None - the empty tree - and otherwise 1 + the taller child.",
            "is_bst passes node.value as the new high bound to the left child and the new low bound to the right child.",
            "is_bst_naive only compares a node with its direct children, which is why it accepts 10(5(_,12),15).",
        ],
        "expected_output": """inorder         : [1, 2, 3, 4, 5, 6, 7]
preorder        : [4, 2, 1, 3, 6, 5, 7]
postorder       : [1, 3, 2, 5, 7, 6, 4]
level order     : [4, 2, 6, 1, 3, 5, 7]
inorder iterative: [1, 2, 3, 4, 5, 6, 7]
height          : 3
naive validator : True <- wrong
bounds validator: False <- right""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A search returns nothing for a value that exists. A print shows the tree is not a BST: 12 "
            "sits in 10's left subtree. The old validator only compared parent with child, so the bad "
            "insert passed review. Diagnose by traversing in-order and checking that the output is sorted "
            "- the first descent where it is not names the offending node pair. Fix the validator to "
            "carry (low, high) bounds (or validate in-order with a previous value), then fix the insert "
            "that placed 12 under 5. Re-run the sorted check and a search for every value. Do not 'fix' "
            "it by sorting the in-order output - that hides the structural bug."
        ),
        "followups": [
            {
                "q": "Why does in-order traversal of a BST return sorted values?",
                "a": "Because every node is visited after its entire left subtree and before its right subtree. By the BST invariant all left descendants are smaller and all right descendants larger, so the sequence is non-decreasing. That property is also a validation tool: in-order must be sorted.",
            },
            {
                "q": "How do you validate a BST with O(1) extra space?",
                "a": "Morris traversal temporarily threads each node's right pointer to its in-order successor, then restores it, giving in-order without a stack. Alternatively, an in-order pass that keeps only the previous value is O(h) stack but O(1) extra data. The interval method is O(h) stack and easier to get right.",
            },
            {
                "q": "Recursive or iterative - when does the recursive version fail?",
                "a": "On a skewed tree the recursion depth equals n. Python's default limit is 1000 frames, so a 10,000-node chain raises RecursionError. Iterative traversal with an explicit stack, Morris, or BFS has no such limit.",
            },
            {
                "q": "Can you rebuild a tree from its traversals?",
                "a": "Pre-order plus in-order is unique: pre-order gives the root, in-order splits left and right. Post-order plus in-order works the same way. Pre-order plus post-order is not unique for a node with one child, because you cannot tell whether the child was left or right.",
            },
            {
                "q": "What are the time and space complexities?",
                "a": "Every traversal is O(n) time because each node is visited once, and deque operations are O(1). Space is O(h) for DFS - the stack - and O(w) for BFS, where w is the maximum width. Building the output list adds O(n).",
            },
        ],
        "spoken_answer": (
            "A binary tree traversal is defined by when you visit the node relative to its children. "
            "Pre-order visits first and is used for copying or serialising; in-order visits between the "
            "children and on a BST gives sorted output; post-order visits last and is used when children "
            "must be processed first, like evaluation or deletion; level order uses a queue and walks "
            "depth by depth. The recursive versions are three lines each, and the iterative in-order is "
            "the one interviewers ask for: push the left spine, pop and visit, then move to the right "
            "child. Space is the height for DFS and the width for BFS. The classic trap is validating a "
            "BST by comparing each node with its children - it passes an invalid tree - so you carry an "
            "interval or check that in-order is sorted. On a skewed tree recursion can overflow, so I "
            "would switch to an iterative version for large inputs."
        ),
        "project_drill": [
            {
                "q": "app/discovery/feeds.py parses RSS with xml.etree.ElementTree. Is root.findall('.//item') a traversal, and in which order?",
                "a": "Yes - './/item' is a descendant search over the whole element tree, and ElementTree visits elements in document order, which is pre-order: parent before children. It is not level order. For feeds that order is what you want because items appear in document order and you only need the item elements, not their ancestors.",
            },
            {
                "q": "Why does the same file search both './/item' and './/{http://www.w3.org/2005/Atom}entry'?",
                "a": "RSS uses unqualified item tags, while Atom puts entry inside a namespace, and ElementTree matches tags as exact '{namespace}local' strings. A plain findall('entry') finds nothing in an Atom feed, so the code tries the namespaced form after the RSS one. The same reason explains why find() tries item.find(name) and then the namespaced variant.",
            },
            {
                "q": "item.find('title') vs root.findall('.//item') - what is the difference in the tree?",
                "a": "findall('.//item') is a descendant axis from the root; item.find('title') looks at direct children of that item only. That is why the nested find helper is called per item: it resolves the item's own child elements, not some title elsewhere in the document.",
            },
            {
                "q": "Why does the code check node.text before using it?",
                "a": "An element can exist with no text - <description/> - and node.text is then None; calling .strip() on None crashes. The traversal finds structure, but the data still needs validating. The categories line does the same with `if c.text`.",
            },
            {
                "q": "Where would a level-order traversal be more useful than ElementTree's document order?",
                "a": "When you care about depth: rendering a nested outline, limiting parse work to the first two levels, or measuring the widest level of a deeply nested XML document. RSS parsing only needs to find item elements anywhere, so pre-order descendant search is simpler.",
            },
        ],
        "exercise": (
            "Run the code unchanged and match each line to the tree. Then write level_order_by_level "
            "that returns [[4], [2, 6], [1, 3, 5, 7]], and explain why the strict bounds in is_bst "
            "already reject duplicate values."
        ),
        "common_errors": [
            "Mixing up the visit position between pre-, in- and post-order",
            "Forgetting the None base case, so the recursion crashes on leaves",
            "Validating a BST by comparing only parent and child",
            "Recursing on a skewed tree and hitting the recursion limit",
            "Mutating the tree while traversing it",
        ],
        "modifications": [
            "Return nodes level by level instead of one flat list.",
            "Implement Morris in-order traversal and prove it restores the tree.",
            "Serialise with pre-order plus a None marker, then deserialise.",
            "Count nodes at each level with a single BFS pass.",
        ],
        "challenge": (
            "Given a BST with exactly two nodes swapped, find and restore them in O(n) time and O(h) "
            "space, then prove with in-order that the tree is sorted again."
        ),
        "interview": [
            {"q": "Validate a BST without using extra space.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Maximum depth of a binary tree.", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-dynamic-programming": {
        "depth": "full",
        "intro": (
            "In one sentence: dynamic programming solves each subproblem once and reuses the answer, "
            "turning an exponential recursion into a polynomial table. This lesson follows the six-step "
            "recipe - state, recurrence, base cases, order, answer, space - on five problems, and shows "
            "where greedy quietly loses."
        ),
        "what": (
            "DP is a method for problems with optimal substructure (an optimal answer contains optimal "
            "answers to subproblems) and overlapping subproblems (the same state is needed many times). "
            "You define a state precisely, write a transition from smaller states, set base cases, choose "
            "an evaluation order, read the answer from a known cell, and then reduce space if only a few "
            "rows are needed. Memoisation is top-down and mirrors the recursion; tabulation is bottom-up "
            "and controls memory."
        ),
        "why": (
            "Plain recursion re-solves the same subproblems exponentially often: naive Fibonacci makes "
            "465 calls for n=12 and grows by roughly 1.6x per step. DP stores each answer once, so the "
            "same computation becomes linear. The discipline matters more than the trick: a vague state "
            "produces a wrong recurrence, and a wrong iteration order silently reads unset cells."
        ),
        "where": [
            "Edit distance in spell check, diffing and fuzzy matching",
            "Resource allocation and knapsack-style budgeting",
            "Sequence alignment in bioinformatics",
            "Shortest paths with negative edges (Bellman-Ford)",
            "Text segmentation and word break",
            "Any optimisation where the same prefix state repeats",
        ],
        "how": [
            "Define the state in one sentence: 'dp[i] is the best ... ending at i'.",
            "Write the transition by asking which smaller states can precede this one.",
            "Set base cases by hand for the smallest inputs and check them against brute force.",
            "Choose the order so every dependency is computed before it is read.",
            "Identify where the final answer lives - often max over the table, not the last cell.",
            "Reduce space when a row only depends on the previous one or two.",
            "Reconstruct the solution with a parent array if you need the choices, not just the value.",
        ],
        "tradeoffs": [
            "Memoisation is easier to derive from a recursion but pays hash and call overhead and can hit the recursion limit.",
            "Tabulation computes every state, including unreachable ones, but has predictable memory and no recursion.",
            "Rolling arrays save O(n) memory but lose the full table you need to reconstruct choices.",
            "A richer state can capture more constraints at the cost of a bigger table - state size is the real complexity.",
            "DP vs greedy: greedy is faster when it is correct, but the coin change [1,3,4] counterexample shows it often is not.",
            "O(n^2) DP is often the right first answer; optimising to O(n log n) (LIS with patience sorting) adds real complexity.",
        ],
        "architecture": [
            "state -> a node in a DAG of subproblems",
            "transition -> directed edges to smaller states",
            "base cases -> the sources of the DAG",
            "iteration order -> a topological order of that DAG",
            "table or memo cache -> one value per state",
            "answer -> a specific state, or an aggregate over all of them",
        ],
        "worked_example": (
            "Knapsack with items (weight, value) = (2,3), (3,4), (4,5), (5,6) and capacity 8 ends with "
            "best[8] = 10: take the weight-3 and weight-5 items. Coin change for [1,3,4] and amount 6 "
            "gives 2 (3+3) while greedy gives 3 (4+1+1) - a concrete counterexample. Edit distance "
            "between 'kitten' and 'sitting' is 3. And naive fib(12) makes 465 calls where the loop needs 12."
        ),
        "skeleton": """def climb(n):
    # TODO: ways to climb n stairs with 1 or 2 steps - two rolling variables
    ...


def lis(nums):
    # TODO: dp[i] = best subsequence ending at i
    ...


def knapsack(items, capacity):
    # TODO: 1D table, reverse the capacity loop
    ...


def edit_distance(a, b):
    # TODO: two rows instead of a full matrix
    ...


def coin_change(coins, amount):
    # TODO: dp[x] = fewest coins for x
    ...
""",
        "implementation": """def climb(n):
    # Ways to climb n stairs taking 1 or 2 steps: only the last two states are needed.
    one, two = 1, 1
    for _ in range(n):
        one, two = two, one + two
    return one


def lis(nums):
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp, default=0), dp


def knapsack(items, capacity):
    best = [0] * (capacity + 1)
    for weight, value in items:
        for cap in range(capacity, weight - 1, -1):  # reverse: each item at most once
            best[cap] = max(best[cap], best[cap - weight] + value)
    return best


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        current = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost))
        previous = current
    return previous[-1]


def coin_change(coins, amount):
    dp = [0] + [float("inf")] * amount
    for value in range(1, amount + 1):
        for coin in coins:
            if coin <= value:
                dp[value] = min(dp[value], dp[value - coin] + 1)
    return dp[amount]


def greedy_coins(coins, amount):
    count = 0
    for coin in sorted(coins, reverse=True):
        count += amount // coin
        amount %= coin
    return count


calls = 0


def fib_naive(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)


def fib_dp(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


print("climb(5):", climb(5))
print("lis([3,1,4,2]):", lis([3, 1, 4, 2]))
print("knapsack:", knapsack([(2, 3), (3, 4), (4, 5), (5, 6)], 8))
print("edit_distance(kitten, sitting):", edit_distance("kitten", "sitting"))
print("coin_change([1,3,4], 6):", coin_change([1, 3, 4], 6))
print("greedy_coins([1,3,4], 6):", greedy_coins([1, 3, 4], 6), "<- not optimal")
print("naive fib(12):", fib_naive(12), "calls:", calls)
print("dp fib(12):", fib_dp(12), "calls: 12")""",
        "line_notes": [
            "climb keeps only the last two states, so the table never exists - the recurrence is Fibonacci.",
            "lis returns both the length and the dp array so the state definition is visible, not just the answer.",
            "The knapsack loop goes from capacity down to weight: going up would let the same item be taken twice.",
            "edit_distance keeps one previous row and one current row - O(len(b)) space instead of a full matrix.",
            "coin_change initialises unreachable amounts to infinity so min() ignores them.",
            "greedy_coins is correct only for some coin systems; [1,3,4] and 6 is the counterexample.",
        ],
        "expected_output": """climb(5): 8
lis([3,1,4,2]): (2, [1, 1, 2, 2])
knapsack: [0, 0, 3, 4, 5, 7, 8, 9, 10]
edit_distance(kitten, sitting): 3
coin_change([1,3,4], 6): 2
greedy_coins([1,3,4], 6): 3 <- not optimal
naive fib(12): 144 calls: 465
dp fib(12): 144 calls: 12""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A 0/1 knapsack returns too much: with one item of weight 2 and value 10, capacity 4 gives "
            "20 instead of 10. The capacity loop runs upward, so best[4] reads best[2] that already "
            "includes the same item - it became an unbounded knapsack. Diagnose by printing the table "
            "after each item and noticing the same item's value doubling. Fix: iterate capacity "
            "downward from the limit to weight. Re-test with one item, then two items, then compare "
            "against a brute-force subset enumeration for small inputs. Do not patch the final answer - "
            "the bug is the iteration order, and it also affects coin change variants where order "
            "matters in the opposite direction."
        ),
        "followups": [
            {
                "q": "How do you decide the state?",
                "a": "Ask what changes between subproblems: the index, the remaining capacity, the last chosen element. The state must contain everything the future depends on and nothing more. Write it in a sentence - 'dp[i][c] is the best value using the first i items with capacity c' - then the transition almost writes itself. If two problems need the same state, it is well designed.",
            },
            {
                "q": "Memoisation or tabulation - when do you use each?",
                "a": "Memoisation when the recursion is natural and only reachable states matter, or when you are still discovering the recurrence. Tabulation when you need predictable memory, no recursion limit, or rolling-array space optimisation. Both have the same state graph; only the evaluation strategy differs.",
            },
            {
                "q": "Why does the 0/1 knapsack capacity loop run in reverse?",
                "a": "So that the update for capacity c reads the value from before this item was considered. Going upward, best[c - weight] may already include the current item, which turns the problem into unbounded knapsack. The reverse loop keeps each item used at most once.",
            },
            {
                "q": "How do you reconstruct the chosen items, not just the best value?",
                "a": "Keep a parent or a decision table, or walk the full 2D table backwards: if dp[i][c] differs from dp[i-1][c], item i was taken, then subtract its weight and continue with i-1. Rolling arrays lose that information, which is the real cost of the space optimisation.",
            },
            {
                "q": "When is DP the wrong tool?",
                "a": "When greedy is provably correct (activity selection, MST), when there are no overlapping subproblems (plain divide and conquer like merge sort), or when the state space explodes (TSP with n=30). Also when a closed form or binary search on the answer is simpler. DP is a tool for a particular structure, not a default.",
            },
        ],
        "spoken_answer": (
            "DP applies when a problem has optimal substructure and overlapping subproblems. I define "
            "the state precisely, write the recurrence from smaller states, set base cases, pick an "
            "iteration order that respects dependencies, decide where the answer lives, and only then "
            "write code. Memoisation mirrors the recursion; tabulation gives me memory control and "
            "rolling arrays. For example, 0/1 knapsack is a 1D table with the capacity loop reversed so "
            "each item is used once, and edit distance keeps two rows instead of the full matrix. I "
            "always compare against a brute force on small inputs, because a DP bug usually looks "
            "plausible. And I check whether greedy is actually correct - coin change [1,3,4] shows it "
            "is not - and whether the state is small enough to be worth it."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has the exercise nlp-edit-distance. Why does its reference solution keep only two rows?",
                "a": "Because the recurrence for row i reads only row i-1 and the current row. Keeping the previous row and building the current one gives O(len(b)) space instead of the full O(len(a) * len(b)) matrix. The trade-off is that you can no longer reconstruct the edit script without extra parent pointers.",
            },
            {
                "q": "The py-climb-stairs exercise uses two variables instead of a table. What does that assume about the recurrence?",
                "a": "That dp[n] depends only on dp[n-1] and dp[n-2], so after each step the older states can never be needed again. If the recurrence reached further back, two variables would be wrong. It is the same rolling-array idea as knapsack, at its smallest.",
            },
            {
                "q": "py-coin-change's interview note asks why greedy fails for [1,3,4] and 6. What does the DP do differently?",
                "a": "dp[x] considers every coin as the last one: 1 + min(dp[x - coin]). Greedy commits to the largest coin (4) and cannot undo it, ending with 4+1+1. DP evaluates 3+3 and keeps the better value. The state is the amount, the transition is over coins, and the order is increasing amount so x - coin is already solved.",
            },
            {
                "q": "py-lis is O(n^2), but its note mentions a patience-sorting variant. What changes?",
                "a": "Instead of dp[i] = 1 + max over all earlier smaller values, you maintain a tails array where tails[k] is the smallest possible tail of an increasing subsequence of length k+1. Each value replaces the first tail greater than it via binary search, giving O(n log n). The state is compressed differently: the dp array keeps an answer per index, tails keeps the best tail per length.",
            },
            {
                "q": "Why do the coach's DP exercises seed cases with empty inputs as well as typical ones?",
                "a": "Because base cases are where DP breaks: empty list, zero stairs, impossible amount, equal strings. Each case in coding.py (for example edit distance with an empty string) forces the base row and column to be right before the recurrence is trusted. A DP that works on the example but crashes on [] is not finished.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the knapsack capacity loop to run upward and predict "
            "which numbers grow before you run it. Finally explain why coin_change and the upward "
            "knapsack are different problems even though both loop over values."
        ),
        "common_errors": [
            "Defining the state vaguely, then writing a recurrence that does not match it",
            "Iterating in the wrong direction and reusing an item",
            "Forgetting base cases for empty input",
            "Reading a cell that has not been computed yet",
            "Assuming DP is always faster than greedy instead of proving which applies",
        ],
        "modifications": [
            "Reconstruct the knapsack items from a full 2D table and compare with the rolling version.",
            "Replace the LIS table with the patience-sorting O(n log n) version.",
            "Make edit_distance weighted: insertion 1, deletion 1, substitution 2.",
            "Add a memoised version of climb and compare the call count with the loop.",
        ],
        "challenge": (
            "Given a list of jobs with start, end and profit, implement weighted interval "
            "scheduling twice - by brute force, by DP with binary search - and prove they agree on "
            "random small inputs."
        ),
        "interview": [
            {"q": "0/1 knapsack - what is the state and why the reverse loop?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Edit distance recurrence.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-fenwick": {
        "depth": "full",
        "intro": (
            "In one sentence: a Fenwick tree keeps prefix sums under point updates in O(log n) by "
            "storing each index's partial sum over the range its lowest set bit describes. This lesson "
            "derives the lowbit, builds the tree in O(n), counts inversions with it, and shows the "
            "off-by-one that hangs a program."
        ),
        "what": (
            "A Binary Indexed Tree is an array tree[1..n] where tree[i] holds the sum of the original "
            "array over (i - lowbit(i), i]. Update(i, delta) walks upward to i + lowbit(i); prefix(i) "
            "walks downward to i - lowbit(i). Both paths have at most log2(n) steps, and the structure "
            "uses exactly n slots - less memory and smaller constants than a segment tree."
        ),
        "why": (
            "A prefix-sum array answers range sums in O(1) but pays O(n) for every update because every later prefix changes. A Fenwick tree balances both at O(log n) with tiny constants and O(n) memory, which is why it is the default for running totals, counters and order statistics. The limit is real: it works for invertible aggregates (sum, xor, counts), not for minimum."
        ),
        "where": [
            "Running totals with corrections (dashboards, counters)",
            "Counting inversions and smaller-or-equal elements",
            "Order statistics over a compressed value domain",
            "Online ranking and leaderboards",
            "Competitive programming range queries",
            "Difference-array tricks for range updates",
        ],
        "how": [
            "Index from 1: tree[i] covers the range ending at i with lowbit(i) elements.",
            "lowbit(i) = i & -i isolates the lowest set bit.",
            "update(i, delta): while i <= n, tree[i] += delta; i += lowbit(i).",
            "prefix(i): while i > 0, total += tree[i]; i -= lowbit(i).",
            "range(l, r) = prefix(r) - prefix(l - 1).",
            "Build in O(n): set tree[i] = value, then push tree[i] to parent i + lowbit(i).",
            "For inversions, compress values to ranks and count seen - prefix(rank) per element.",
            "For range update + point query, store the difference array in the Fenwick.",
        ],
        "tradeoffs": [
            "Fenwick vs prefix array: O(log n) update vs O(n), same O(1)-style query idea.",
            "Fenwick vs segment tree: Fenwick is smaller (n vs 4n), faster in practice and simpler, but only for invertible operations.",
            "No lazy propagation: range updates need the difference-array trick, not arbitrary lazy tags.",
            "Coordinate compression costs O(n log n) once and caps the index domain at the number of distinct values.",
            "1-based indexing is error-prone at the boundary; index 0 loops forever.",
            "A Fenwick does not support splitting or merging like a balanced BST; order statistics need binary lifting on the tree.",
        ],
        "architecture": [
            "values[0..n-1] -> the logical array",
            "tree[1..n] -> partial sums; tree[i] covers (i - lowbit(i), i]",
            "update path: i, i + lowbit(i), ... <= n",
            "query path: i, i - lowbit(i), ..., 0",
            "range sum: prefix(r) - prefix(l - 1)",
            "inversion counting: rank compression + count of seen values greater than the current one",
        ],
        "worked_example": (
            "For [3, 2, -1, 6] the tree is [0, 3, 5, -1, 10]: tree[2] = 3 + 2, tree[4] = 3 + 2 - 1 + 6. "
            "prefix(3) = tree[3] + tree[2] = -1 + 5 = 4. After add(2, +2) the array is [3, 4, -1, 6] "
            "and the tree is [0, 3, 7, -1, 12], because index 2 propagates to 4. On [3, 1, 2, 5, 4] the "
            "inversion count is 3: (3,1), (3,2) and (5,4)."
        ),
        "skeleton": """class Fenwick:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (self.n + 1)
        # TODO: O(n) build by pushing each node into its parent

    def add(self, i, delta):
        # TODO: walk upward with lowbit
        ...

    def prefix(self, i):
        # TODO: walk downward with lowbit
        ...


def count_inversions(nums):
    # TODO: compress values to ranks, then count seen - prefix(rank)
    ...
""",
        "implementation": """class Fenwick:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (self.n + 1)
        for i, value in enumerate(values, start=1):
            self.tree[i] += value
            parent = i + (i & -i)
            if parent <= self.n:
                self.tree[parent] += self.tree[i]

    def add(self, i, delta):
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i

    def prefix(self, i):
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & -i
        return total

    def range_sum(self, left, right):
        return self.prefix(right) - self.prefix(left - 1)


def count_inversions(nums):
    ranks = {value: rank for rank, value in enumerate(sorted(set(nums)), start=1)}
    fw = Fenwick([0] * len(ranks))
    seen, inversions = 0, 0
    for value in nums:
        rank = ranks[value]
        inversions += seen - fw.prefix(rank)  # already-seen values greater than this one
        fw.add(rank, 1)
        seen += 1
    return inversions


values = [3, 2, -1, 6]
fw = Fenwick(values)
print("array:", values)
print("tree :", fw.tree)
print("prefix(3):", fw.prefix(3))
fw.add(2, 2)
values[1] += 2
print("after add(2, +2), array:", values)
print("tree :", fw.tree)
print("brute prefixes:", [sum(values[:i]) for i in range(len(values) + 1)])
print("fenwick prefixes:", [fw.prefix(i) for i in range(len(values) + 1)])
print("range_sum(2, 4):", fw.range_sum(2, 4))
print("inversions([3,1,2,5,4]):", count_inversions([3, 1, 2, 5, 4]))
print("inversions([5,4,3,2,1]):", count_inversions([5, 4, 3, 2, 1]))""",
        "line_notes": [
            "The build pushes tree[i] into i + lowbit(i), so every parent is correct when it is reached.",
            "add walks upward: each index that covers i must see the delta.",
            "prefix walks downward: the ranges of the visited indices tile [1, i] without overlap.",
            "range_sum subtracts two prefixes - the same P[r] - P[l] idea as a prefix array.",
            "count_inversions compresses values first, because the Fenwick indexes ranks, not values.",
            "seen - prefix(rank) counts earlier values strictly greater than the current one.",
        ],
        "expected_output": """array: [3, 2, -1, 6]
tree : [0, 3, 5, -1, 10]
prefix(3): 4
after add(2, +2), array: [3, 4, -1, 6]
tree : [0, 3, 7, -1, 12]
brute prefixes: [0, 3, 7, 6, 12]
fenwick prefixes: [0, 3, 7, 6, 12]
range_sum(2, 4): 9
inversions([3,1,2,5,4]): 3
inversions([5,4,3,2,1]): 10""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service hangs the moment it records its first event. The Fenwick was fed 0-based "
            "indices, so add(0, 1) ran `i += i & -i` with i = 0 forever - lowbit(0) is 0, so i never "
            "changes. Diagnose by printing i inside the loop before assuming the data is wrong. The "
            "fix is to shift every index by one at the boundary, or wrap the tree in an API that takes "
            "0-based indices and converts once. Add a guard that rejects i < 1 loudly, and a test that "
            "updates index 0 through the wrapper. The same hang appears in prefix(0), which is legal "
            "and should return 0 - so the guard belongs only on update, not on query."
        ),
        "followups": [
            {
                "q": "Why does i & -i isolate the lowest set bit?",
                "a": "In two's complement, -i is ~i + 1. Flipping the bits turns the trailing zeros into ones and the lowest set bit into 0; adding 1 carries back to that bit and clears everything below it. ANDing with i keeps only that bit. Example: 12 = 1100, -12 = ...0100, AND = 0100 = 4.",
            },
            {
                "q": "Why can't a Fenwick tree answer range minimum directly?",
                "a": "Because prefix(min) cannot be undone: the query path combines overlapping ranges, and min has no inverse to subtract the part outside [l, r]. Sum and xor are invertible. A segment tree stores disjoint canonical ranges, so it handles min and max naturally.",
            },
            {
                "q": "How do you do range update and range query with a Fenwick?",
                "a": "For range add + point query, store the difference array d in the Fenwick: add(l, +v), add(r+1, -v), and a point value is prefix(i). For range add + range sum you need two Fenwicks storing d[i] and d[i] * (i - 1), then prefix formulas combine them. It is the difference array plus prefix sums, done online.",
            },
            {
                "q": "Why is the build O(n) instead of n updates?",
                "a": "Each index is touched once as a node and pushed once to its parent. Summing over all i, the number of parent pushes is at most n, so the total is linear. n separate updates would each walk a logarithmic path, O(n log n) - correct but slower.",
            },
            {
                "q": "When would you choose a segment tree instead?",
                "a": "When the aggregate is not invertible (min, max, gcd), when you need lazy range updates, when you need to descend to find the k-th element with custom logic, or when the operation is a custom monoid. For plain sums and counts, Fenwick is smaller and faster.",
            },
        ],
        "spoken_answer": (
            "A Fenwick tree is an array-backed structure for prefix sums with point updates. Index i "
            "covers the range determined by its lowest set bit, so an update climbs i + lowbit(i) and "
            "a prefix query descends i - lowbit(i), both O(log n). It uses exactly n slots and has "
            "small constants, which is why it beats a segment tree for sums. I use it for running "
            "totals, counters, and - after coordinate compression - inversion counting or order "
            "statistics. It only works for invertible operations, so min and max need a segment "
            "tree. The classic bug is 0-based indexing: lowbit(0) is 0, so update(0) loops forever; "
            "the fix is to shift indices at the boundary."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/dsa.py teaches prefix sums for dsa-arrays and says 'For updates, use a Fenwick tree instead.' Why?",
                "a": "Because a prefix array answers range sums in O(1) after O(n) preprocessing but every element change invalidates all later prefixes - an O(n) rebuild. A Fenwick keeps the same range-sum interface with O(log n) updates, which is exactly the gap the lesson names.",
            },
            {
                "q": "app/coach/progress.py computes week_minutes as SUM(LearningProgress.minutes) over a date range while record_activity adds minutes to one day's row. Which Fenwick operations does that map to?",
                "a": "Point update (add today's minutes to one index) and range query (sum over the last seven days) - the exact pair a Fenwick balances. At this scale SQL is the right tool: the data is on disk, the query is occasional, and the database already indexes activity_date. A Fenwick would only win if the series were hot in memory with frequent interleaved updates and queries.",
            },
            {
                "q": "progress.py's streak is 'consecutive calendar days with any recorded minutes'. Is a Fenwick the right structure for that?",
                "a": "No. A streak is a sequential scan backwards from today until the first empty day - not a range aggregate - so a Fenwick adds nothing. It is a good reminder that the structure must match the query: point-update range-sum is Fenwick-shaped, a run-length scan is not.",
            },
            {
                "q": "Where in this repo would counting inversions be a realistic feature rather than an exercise?",
                "a": "Ranking: if you wanted to measure how far a job's match order is from relevance order, inversions count pairwise disagreements and a Fenwick computes them in O(n log n) instead of O(n^2). It is also the standard order-statistics trick for 'how many earlier values were greater', which is what count_inversions does.",
            },
        ],
        "exercise": (
            "Run the code. Then change add(2, 2) to add(0, 2) and observe the hang - interrupt it and "
            "explain why i never changes. Finally make range_sum handle l = 1 and r = n correctly."
        ),
        "common_errors": [
            "Passing a 0-based index into a 1-based tree (infinite loop)",
            "Confusing prefix(i), which includes i, with the sum up to i - 1",
            "Using a Fenwick for min or max",
            "Rebuilding with n updates instead of the O(n) build",
            "Forgetting coordinate compression before inversion counting",
        ],
        "modifications": [
            "Add a find_kth(k) that returns the smallest index whose prefix is at least k.",
            "Support range add + point query with the difference-array trick.",
            "Extend to range add + range sum with two trees.",
            "Use xor instead of sum and verify it is still invertible.",
        ],
        "challenge": (
            "Implement an online median structure: values arrive one at a time and each insert must "
            "answer the current median. Use two heaps first, then a compressed Fenwick with order "
            "statistics, and compare the constants on 100,000 inserts."
        ),
        "interview": [
            {"q": "Count inversions with a Fenwick tree.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you need a segment tree instead?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Range sum query with updates - which structure?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-segment-tree": {
        "depth": "full",
        "intro": (
            "In one sentence: a segment tree stores the aggregate of every interval in a binary tree, "
            "so a range query combines O(log n) canonical nodes and a point update repairs O(log n) "
            "ancestors - and a lazy tag extends the same idea to range updates. This lesson builds one, "
            "updates it, then adds lazy range-add."
        ),
        "what": (
            "A segment tree is a binary tree over an array's intervals: each node covers [lo, hi], "
            "stores the aggregate of that range, and its children split the range at the midpoint "
            "until a leaf is a single element. A query decomposes [l, r] into disjoint canonical nodes "
            "and combines their values; an update changes one leaf and recomputes its ancestors. A lazy "
            "tag stores a pending update on a node so a range update can stop early and push the work "
            "down only when a later operation actually needs the children."
        ),
        "why": (
            "A plain array answers a range query in O(n) and an update in O(1); a prefix array flips "
            "that for sums. A segment tree gives O(log n) for both, for any associative operation with "
            "an identity - sum, min, max, gcd, counts - and lazy propagation makes range updates "
            "O(log n) too. That generality is what a Fenwick tree cannot give: min has no inverse."
        ),
        "where": [
            "Range minimum or maximum queries with updates",
            "Stock or metric range statistics over time",
            "Counting intervals and sweep-line problems",
            "Order statistics over a value domain",
            "Game boards and state ranges",
            "Any dashboard that needs p95 or min over an arbitrary window"
        ],
        "how": [
            "Build recursively: a leaf stores a[i], an internal node combines its two children.",
            "Query: no overlap returns the identity; full cover returns the node; otherwise combine the two halves.",
            "Point update: descend to the leaf, change it, then recompute each ancestor on the way back up.",
            "Lazy range add: apply the delta to the node's aggregate and record it in lazy[node].",
            "apply(node, delta) adds delta * (hi - lo + 1) for sums and lazy[node] += delta.",
            "push(node) forwards the tag to both children and clears it before any partial descent.",
            "Every operation touches O(log n) nodes on one root-to-leaf path plus their siblings.",
            "Size the array at 4n to be safe with the 1-indexed recursive layout.",
        ],
        "tradeoffs": [
            "4n recursive array is simple and general; the iterative 2n version is faster but harder with lazy propagation.",
            "Lazy tags add real power but also real bugs: forgetting a push corrupts every later query.",
            "Segment tree vs Fenwick: generality and lazy updates vs half the memory and better constants.",
            "Non-invertible operations (min, max) require a segment tree; sums do not.",
            "The operation must be associative with an identity - subtraction is not a monoid.",
            "Recursion costs time and stack depth; n can be large before it matters.",
        ],
        "architecture": [
            "node -> interval [lo, hi] -> aggregate of that interval",
            "children -> [lo, mid] and [mid + 1, hi]",
            "query -> identity outside, node inside, combine on partial overlap",
            "lazy[node] -> a delta owed to both children",
            "tree[4n] + lazy[4n] -> two parallel arrays",
        ],
        "worked_example": (
            "For [5, 2, 9, 1, 7, 3]: sum(1, 3) = 2 + 9 + 1 = 12, matching the brute force. After "
            "updating index 2 to 4 the array is [5, 2, 4, 1, 7, 3] and sum(0, 5) = 22. With lazy "
            "range-add on [1, 2, 3, 4, 5], adding 10 to indices 1..3 gives [1, 12, 13, 14, 5] and "
            "sum(0, 4) = 45; a point query at index 2 returns 13. Adding -2 everywhere then gives "
            "sum = 35. Every one of those numbers is checked against the brute force in the output."
        ),
        "skeleton": """class SumTree:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (4 * self.n)
        # TODO: build

    def update(self, index, value):
        # TODO: descend to the leaf, recompute ancestors
        ...

    def query(self, left, right):
        # TODO: no overlap -> identity, full cover -> node, else combine
        ...


class LazyTree:
    def __init__(self, values):
        self.tree = [0] * (4 * len(values))
        self.lazy = [0] * (4 * len(values))
        # TODO: build

    def add(self, left, right, delta):
        # TODO: apply on full cover, push before descending
        ...

    def query(self, left, right):
        # TODO: push before descending
        ...
""",
        "implementation": """class SumTree:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (4 * self.n)
        self._build(values, 1, 0, self.n - 1)

    def _build(self, a, node, lo, hi):
        if lo == hi:
            self.tree[node] = a[lo]
            return
        mid = (lo + hi) // 2
        self._build(a, 2 * node, lo, mid)
        self._build(a, 2 * node + 1, mid + 1, hi)
        self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def update(self, index, value):
        self._update(1, 0, self.n - 1, index, value)

    def _update(self, node, lo, hi, index, value):
        if lo == hi:
            self.tree[node] = value
            return
        mid = (lo + hi) // 2
        if index <= mid:
            self._update(2 * node, lo, mid, index, value)
        else:
            self._update(2 * node + 1, mid + 1, hi, index, value)
        self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def query(self, left, right):
        return self._query(1, 0, self.n - 1, left, right)

    def _query(self, node, lo, hi, left, right):
        if right < lo or hi < left:      # no overlap -> identity
            return 0
        if left <= lo and hi <= right:   # full cover -> the node's aggregate
            return self.tree[node]
        mid = (lo + hi) // 2
        return self._query(2 * node, lo, mid, left, right) + self._query(
            2 * node + 1, mid + 1, hi, left, right
        )


class LazyTree:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (4 * self.n)
        self.lazy = [0] * (4 * self.n)
        self._build(values, 1, 0, self.n - 1)

    def _build(self, a, node, lo, hi):
        if lo == hi:
            self.tree[node] = a[lo]
            return
        mid = (lo + hi) // 2
        self._build(a, 2 * node, lo, mid)
        self._build(a, 2 * node + 1, mid + 1, hi)
        self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def _apply(self, node, lo, hi, delta):
        self.tree[node] += delta * (hi - lo + 1)
        self.lazy[node] += delta

    def _push(self, node, lo, hi):
        if self.lazy[node] and lo != hi:
            mid = (lo + hi) // 2
            delta = self.lazy[node]
            self._apply(2 * node, lo, mid, delta)
            self._apply(2 * node + 1, mid + 1, hi, delta)
            self.lazy[node] = 0

    def add(self, left, right, delta):
        self._add(1, 0, self.n - 1, left, right, delta)

    def _add(self, node, lo, hi, left, right, delta):
        if right < lo or hi < left:
            return
        if left <= lo and hi <= right:
            self._apply(node, lo, hi, delta)
            return
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        self._add(2 * node, lo, mid, left, right, delta)
        self._add(2 * node + 1, mid + 1, hi, left, right, delta)
        self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def query(self, left, right):
        return self._query(1, 0, self.n - 1, left, right)

    def _query(self, node, lo, hi, left, right):
        if right < lo or hi < left:
            return 0
        if left <= lo and hi <= right:
            return self.tree[node]
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        return self._query(2 * node, lo, mid, left, right) + self._query(
            2 * node + 1, mid + 1, hi, left, right
        )


values = [5, 2, 9, 1, 7, 3]
st = SumTree(values)
print("values:", values)
print("sum(1, 3):", st.query(1, 3), "brute:", sum(values[1:4]))
st.update(2, 4)
values[2] = 4
print("after update index 2 to 4:", values)
print("sum(0, 5):", st.query(0, 5), "brute:", sum(values))

lazy = LazyTree([1, 2, 3, 4, 5])
model = [1, 2, 3, 4, 5]
lazy.add(1, 3, 10)
for i in range(1, 4):
    model[i] += 10
print("after add(1, 3, +10):", model)
print("lazy sum(0, 4):", lazy.query(0, 4), "brute:", sum(model))
print("lazy sum(2, 2):", lazy.query(2, 2), "brute:", model[2])
lazy.add(0, 4, -2)
model = [v - 2 for v in model]
print("after add(0, 4, -2):", model)
print("lazy sum(0, 4):", lazy.query(0, 4), "brute:", sum(model))""",
        "line_notes": [
            "The no-overlap branch returns the identity, not zero-as-a-guess: for sum it is 0, for min it would be infinity.",
            "Full cover returns the stored aggregate immediately - that is what makes the query O(log n).",
            "A point update recomputes every ancestor after the recursion, keeping the invariant node = left + right.",
            "_apply updates the aggregate by delta times the interval length and records the tag.",
            "_push forwards the tag to both children before any partial descent; skipping it is the classic lazy bug.",
            "The brute-force comparisons in the output make the invariant checkable, not just plausible.",
        ],
        "expected_output": """values: [5, 2, 9, 1, 7, 3]
sum(1, 3): 12 brute: 12
after update index 2 to 4: [5, 2, 4, 1, 7, 3]
sum(0, 5): 22 brute: 22
after add(1, 3, +10): [1, 12, 13, 14, 5]
lazy sum(0, 4): 45 brute: 45
lazy sum(2, 2): 13 brute: 13
after add(0, 4, -2): [-1, 10, 11, 12, 3]
lazy sum(0, 4): 35 brute: 35""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "After a range add, a point query returns the old value. The tag was applied to an ancestor "
            "but never pushed down, and the query descended without checking lazy. Diagnose by printing "
            "tree and lazy after the update and comparing the query with a brute-force model. Fix: call "
            "push before descending in both _query and _add (a full-cover query may return the node "
            "directly). Then run an interleaved random sequence of adds and queries against the model - "
            "a single operation hides the bug because the stale value is only visible after a partial "
            "descent. Do not clear lazy at the root without propagating it; that loses the update."
        ),
        "followups": [
            {
                "q": "Why is the no-overlap value the identity?",
                "a": "Because combine(identity, x) must equal x for every x. For sum the identity is 0, for min it is +infinity, for max -infinity, for gcd 0. Returning 0 from a min tree would make every query that touches no-overlap return 0, silently wrong for positive arrays.",
            },
            {
                "q": "How does lazy propagation work, and when is it valid?",
                "a": "A range update that fully covers a node updates its aggregate and stores the pending delta instead of descending. Before any later operation needs the children, push applies the tag to both children and clears it. It is valid when the tag composes with the aggregate - add over sum is distributive: (sum + delta * length). Assignment needs care because a later assignment overwrites an earlier tag instead of adding to it.",
            },
            {
                "q": "Segment tree or Fenwick?",
                "a": "Fenwick for invertible aggregates like sum and xor: n memory, tiny constants, less code. Segment tree when the operation is not invertible (min, max, gcd), when you need lazy range updates, or when you need to descend the tree for order statistics. For plain prefix sums the Fenwick is the better engineering choice.",
            },
            {
                "q": "Why 4n memory, and what is the alternative?",
                "a": "The recursive layout uses node indices 2i and 2i+1, and for non-power-of-two n the deepest level can index near 4n; 4n is the safe bound. The iterative bottom-up version stores leaves at [n, 2n) in a 2n array - less memory and faster - but lazy propagation is harder to express there.",
            },
            {
                "q": "Can a segment tree handle non-invertible operations?",
                "a": "Yes - that is its main advantage over a Fenwick tree. Range min works because the query combines disjoint canonical nodes rather than subtracting a prefix. The requirement is that the operation is associative with an identity, not that it is invertible.",
            },
        ],
        "spoken_answer": (
            "A segment tree stores the aggregate of every interval: the root is the whole array, each "
            "node splits its range in half, and a leaf is one element. A range query decomposes the "
            "range into O(log n) disjoint nodes - no overlap returns the identity, full cover returns "
            "the node, partial overlap combines both children. A point update descends to the leaf and "
            "recomputes the ancestors. Lazy propagation extends it to range updates: apply the delta to "
            "a fully covered node and store it as a tag, then push the tag down only when a later "
            "operation needs the children. That gives O(log n) for query, point update and range "
            "update, with O(n) build and O(4n) memory. I choose it over a Fenwick tree when the "
            "operation is not invertible - min, max, gcd - or when I need lazy updates."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/advanced_dsa.py implements the segment tree's query with `if right < lo or hi < left: return 0`. What breaks if you change it to a min tree without changing that line?",
                "a": "Every partial query would combine real minima with 0, and for positive values the result is always 0 - the no-overlap branch must return the identity of the operation (+infinity for min), not a neutral-looking 0. It is the most common segment-tree bug because the sum version is correct and the copied version looks correct too.",
            },
            {
                "q": "app/coach/progress.py computes week_minutes with a SQL SUM over a date range. Why is a segment tree overkill there, and when would it stop being overkill?",
                "a": "The rows live in SQLite, queries are occasional, and the database aggregates in C over an indexed date column - no in-memory structure beats that for correctness or simplicity. A segment tree would pay off only if the minute series were hot in memory with frequent interleaved point updates and arbitrary range queries, or if the dashboard needed min/max/p95 over the same window, which SUM cannot express.",
            },
            {
                "q": "app/coach/content/deep_part_ac.py defines percentile by sorting the values. What would an order-statistics segment tree change?",
                "a": "Sorting is O(n log n) per call; a segment tree over the value domain answers the k-th smallest in O(log n) and supports point updates as new latencies arrive. That matters for a live latency monitor with a sliding window. For a handful of values the sort is clearer and fast enough - the structure should match the query rate.",
            },
            {
                "q": "LearningProgress rows in app/coach/models.py are one per profile per day. Which operations on that series are segment-tree shaped?",
                "a": "Point update (a day's minutes change) and range aggregate (this week's total), which is exactly the prefix-sum problem - so a Fenwick would be enough. A segment tree is justified only if you also ask for the minimum day, the maximum day, or a percentile over an arbitrary window, because those operations have no inverse.",
            },
        ],
        "exercise": (
            "Run the code and match every lazy query to its brute-force check. Then convert SumTree "
            "to a MinTree: change the build and update combines to min, and make the no-overlap branch "
            "return float('inf'). Find a range where sum and min disagree."
        ),
        "common_errors": [
            "Returning 0 instead of the identity for min/max",
            "Forgetting to recompute the parent after an update",
            "Descending without pushing a lazy tag",
            "Allocating exactly 2n for the recursive layout",
            "Treating [left, right] as half-open when the code is inclusive",
        ],
        "modifications": [
            "Turn SumTree into a MinTree and verify against min(slice).",
            "Add find_first(prefix) that descends to the first index where a running sum crosses a target.",
            "Rewrite the sum tree iteratively with the 2n layout.",
            "Add a lazy assignment tag and explain why it overwrites instead of adding.",
        ],
        "challenge": (
            "Implement range add plus range maximum with lazy propagation, then fuzz it against a "
            "brute-force list over 1,000 random operations and report the first divergence."
        ),
        "interview": [
            {"q": "Range minimum query with point updates.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does lazy propagation change the query?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Segment tree or Fenwick - how do you choose?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-os-memory": {
        "depth": "full",
        "intro": (
            "In one sentence: every process runs on its own virtual address space that the MMU "
            "translates to physical frames through page tables, with a TLB caching translations - so "
            "isolation is real, but translation is not free. This lesson simulates translation, shows "
            "a TLB, a page fault and FIFO eviction, and connects them to thrashing."
        ),
        "what": (
            "Virtual memory gives each process a contiguous-looking address space of pages (typically "
            "4 KiB), mapped by per-process page tables to physical frames. The MMU splits an address "
            "into a virtual page number and an offset, translates the page, and leaves the offset "
            "untouched. A TLB caches recent translations. When a page is not resident, a page fault "
            "traps to the OS, which picks a frame, loads the page, updates the table and restarts the "
            "instruction."
        ),
        "why": (
            "Without it, every process would need its own physical region, addresses would leak hardware details, and one buggy program could overwrite another. Virtual memory gives isolation, memory over-subscription (virtual can exceed physical), sharing (copy-on-write after fork), and simple allocation. The cost is one or more page-table walks per access - hidden by the TLB when locality is good, and catastrophic when it is not."
        ),
        "where": [
            "Every process and thread's address space",
            "mmap for files and shared memory",
            "The page cache behind file I/O",
            "Containers and the JVM's heap reservation",
            "Database buffer pools and swap",
            "Copy-on-write after fork"
        ],
        "how": [
            "Split the address: page = address // PAGE_SIZE, offset = address % PAGE_SIZE.",
            "The TLB is checked first; a hit skips the page-table walk.",
            "On a miss, the page table maps the virtual page to a frame.",
            "If the entry is not present, a page fault traps to the OS.",
            "The OS chooses a frame (FIFO, LRU, clock), writes back if dirty, reads the page, and updates the PTE.",
            "The faulting instruction restarts; the offset is unchanged.",
            "The TLB is flushed or tagged on a context switch.",
            "The working set is the pages a program actually uses; if it exceeds available frames, the system thrashes."
        ],
        "tradeoffs": [
            "Small pages waste less memory but need more entries, more faults and more TLB pressure; huge pages do the opposite.",
            "TLB reach = entries * page size; huge pages cover more memory with the same entries.",
            "LRU approximates the future well but costs bookkeeping; FIFO is cheap and can evict a hot page.",
            "Overcommit keeps utilisation high but risks the OOM killer under pressure.",
            "Swap extends memory but at disk latency - fine for cold pages, disastrous for hot ones.",
            "mmap avoids copies but faults per page; read() copies but is sequential and simple."
        ],
        "architecture": [
            "CPU -> virtual address -> MMU",
            "MMU -> TLB (fast cache of VPN -> frame)",
            "TLB miss -> page table walk (multi-level)",
            "PTE not present -> page-fault trap -> OS handler",
            "OS -> frame allocator + replacement policy -> disk/SSD backing store",
            "Physical address -> RAM; the offset is never translated"
        ],
        "worked_example": (
            "0x1ABC = 6844: page 1, offset 2748 = 0xABC. A 32-bit address space is 4 GiB per process - "
            "1,048,576 pages of 4 KiB - regardless of installed RAM. In the simulation with 2 frames, "
            "the accesses 0x0000, 0x0004, 0x1000, 0x0008, 0x2000, 0x0000 produce 2 TLB hits, 4 faults "
            "and 2 evictions: page 0 is evicted to make room for page 2, so returning to page 0 faults "
            "again. That single number is the thrashing story in miniature."
        ),
        "skeleton": """PAGE_SIZE = 4096


class MMU:
    def __init__(self, frames):
        self.frames = frames
        self.page_table = {}
        self.tlb = {}
        # TODO: counters for tlb hits, misses, faults, evictions

    def translate(self, address):
        # TODO: split, check the TLB, walk the table, fault if absent
        ...

    def _load(self, page):
        # TODO: choose a free frame or evict with a policy
        ...
""",
        "implementation": """PAGE_SIZE = 4096


class MMU:
    \"\"\"A toy memory-management unit: page table + TLB + FIFO frame allocation.\"\"\"

    def __init__(self, frames):
        self.frames = frames
        self.page_table = {}   # virtual page -> physical frame
        self.tlb = {}          # a tiny translation cache
        self.loaded = []       # FIFO order of resident pages
        self.stats = {"tlb_hit": 0, "tlb_miss": 0, "page_fault": 0, "evicted": 0}

    def translate(self, address):
        page, offset = divmod(address, PAGE_SIZE)
        if page in self.tlb:
            self.stats["tlb_hit"] += 1
            frame = self.tlb[page]
        else:
            self.stats["tlb_miss"] += 1
            if page not in self.page_table:
                self.stats["page_fault"] += 1
                frame = self._load(page)
            else:
                frame = self.page_table[page]
            self.tlb[page] = frame
        return frame * PAGE_SIZE + offset

    def _load(self, page):
        if len(self.page_table) < self.frames:
            frame = len(self.page_table)
        else:
            victim = self.loaded.pop(0)          # FIFO: the oldest resident page goes
            frame = self.page_table.pop(victim)
            self.tlb.pop(victim, None)
            self.stats["evicted"] += 1
        self.page_table[page] = frame
        self.loaded.append(page)
        return frame


print("virtual address 0x1ABC =", 0x1ABC)
page, offset = divmod(0x1ABC, PAGE_SIZE)
print("page:", page, "offset:", offset, "=", hex(offset))
print("32-bit address space per process:", 2**32 // (1024**3), "GiB")
print("pages in it:", 2**32 // PAGE_SIZE)

mmu = MMU(frames=2)
# Locality: repeats hit, a new page faults, and the third distinct page evicts page 0.
for address in (0x0000, 0x0004, 0x1000, 0x0008, 0x2000, 0x0000):
    physical = mmu.translate(address)
    print(f"virtual {address:#06x} -> physical {physical:#06x}")

print("page table:", mmu.page_table)
print("tlb:", mmu.tlb)
print("stats:", mmu.stats)""",
        "line_notes": [
            "divmod(address, PAGE_SIZE) gives the virtual page and the offset in one step.",
            "The offset is added to frame * PAGE_SIZE unchanged: translation only replaces the page number.",
            "A TLB hit skips the page-table lookup entirely - locality is what makes it hit.",
            "A missing page-table entry is a page fault; _load is the OS's replacement decision.",
            "FIFO pops the oldest loaded page, so a hot page can be evicted - LRU would not have evicted page 0 here.",
            "The stats dictionary is the observability you would want in a real kernel: hit rate, faults, evictions.",
        ],
        "expected_output": """virtual address 0x1ABC = 6844
page: 1 offset: 2748 = 0xabc
32-bit address space per process: 4 GiB
pages in it: 1048576
virtual 0x0000 -> physical 0x0000
virtual 0x0004 -> physical 0x0004
virtual 0x1000 -> physical 0x1000
virtual 0x0008 -> physical 0x0008
virtual 0x2000 -> physical 0x0000
virtual 0x0000 -> physical 0x1000
page table: {2: 0, 0: 1}
tlb: {2: 0, 0: 1}
stats: {'tlb_hit': 2, 'tlb_miss': 4, 'page_fault': 4, 'evicted': 2}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service becomes mysteriously slow: CPU is low, latency is high, and the disk is busy. "
            "vmstat shows continuous swap-in and swap-out (si/so), and /proc/<pid>/stat shows major "
            "page faults climbing. The working set of active requests exceeds the physical memory "
            "available, so every request evicts pages another request is about to need - thrashing. "
            "Diagnose by comparing resident set size with the working set and watching fault rates, "
            "not by profiling CPU. Fixes, cheapest first: cap concurrency so the working set fits, "
            "stream large inputs instead of loading them, fix the leak, add memory, and only then "
            "tune the swap policy. Do not 'fix' it by disabling swap - that turns slow into OOM kills."
        ),
        "followups": [
            {
                "q": "Why doesn't a process see physical addresses?",
                "a": "The MMU translates every access, so the process can be written as if it owns a contiguous space while the OS places frames anywhere. That indirection gives isolation (one process cannot name another's frames), over-subscription (swap and file-backed pages), sharing (copy-on-write) and simple allocation. Physical addresses would leak hardware layout and break all of that.",
            },
            {
                "q": "What happens on a page fault, step by step?",
                "a": "The MMU finds a PTE that is not present and traps. The OS looks up the virtual page in the process's VMA, chooses a victim frame if none is free (writing it back if dirty), reads the page from disk or a file, updates the PTE, and returns. The instruction restarts and this time the translation succeeds. A minor fault needs no I/O (page already in cache); a major fault does.",
            },
            {
                "q": "What is thrashing, and how do you detect it?",
                "a": "Thrashing is when the total working set exceeds physical memory, so pages are evicted just before they are needed and the system spends most of its time paging. Detect it by high major-fault rates, heavy swap I/O, low CPU utilisation and rising latency. Fix the working set or add memory; reducing concurrency is often the fastest mitigation.",
            },
            {
                "q": "Why does locality matter for the TLB?",
                "a": "The TLB has only tens to a few thousand entries. A program that touches a small set of pages repeatedly keeps them translated; a random walk over a huge array misses almost every time and pays a page-table walk per access. That is why loop order in matrix code changes performance by multiples even with the same operation count.",
            },
            {
                "q": "Does more virtual memory mean more RAM?",
                "a": "No. Virtual size is address-space reservation; RSS is the physical pages actually resident. A process can reserve 4 GiB and touch 10 MiB. The JVM, for example, reserves a large heap address range, while -Xmx caps what it can use - and RSS still includes stacks, metaspace and native allocations outside that cap.",
            },
        ],
        "spoken_answer": (
            "Virtual memory gives each process its own address space. The MMU splits an address into "
            "a page number and an offset, translates the page through the page table, and leaves the "
            "offset alone. A TLB caches recent translations, so locality determines whether "
            "translation is cheap. If the page is not resident, a page fault traps to the OS, which "
            "picks a frame - FIFO or LRU - loads the page, updates the table and restarts the "
            "instruction. This gives isolation, over-subscription and sharing, but when the working "
            "set exceeds memory the system thrashes: faults and swap I/O dominate and CPU sits idle. "
            "I detect that with fault rates and swap I/O, not CPU profiles, and I fix it by reducing "
            "the working set or adding memory. And I never confuse virtual size with RSS."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py runs each submission in a subprocess (sys.executable -I _harness.py). Why does that matter for memory safety?",
                "a": "Each subprocess gets its own address space, page tables and heap. A runaway allocation or a crash can be killed and its pages reclaimed when the process exits, without corrupting the API server's memory. Running untrusted code in-process would share one address space - a single bad pointer or an unbounded list could take the whole service down.",
            },
            {
                "q": "The Java path passes -Xmx256m. What exactly does that cap, and what does it not?",
                "a": "It caps the Java heap - objects and arrays. It does not cap the whole process: metaspace, thread stacks, JIT code, direct byte buffers and the JVM itself live outside the heap, so RSS can exceed 256 MiB. That is the virtual-memory distinction in practice: a heap limit is one region of the address space, not the process total.",
            },
            {
                "q": "SQL exercises in app/coach/coding.py use sqlite3.connect(':memory:'). What is the memory model?",
                "a": "An in-memory SQLite database is private to the connection, lives in the process's heap, and disappears when it closes - no file, no cross-run state, and its page cache is bounded by process memory. It is the database analogue of a scratch address space: cheap to create, isolated, and gone on exit.",
            },
            {
                "q": "The runner writes the submission to a temp directory and deletes it in a finally block. How is that different from what happens to the memory?",
                "a": "The temp directory is explicit lifecycle management on disk - created, used, removed. Memory is implicit: the subprocess's pages are reclaimed by the OS when it exits, which is why the finally block only needs to clean the files. Leaking either one is a bug; the OS reclaims memory for you, but it cannot know which files you meant to keep.",
            },
            {
                "q": "Does the Python runner have a hard memory cap like the JVM's -Xmx?",
                "a": "From the code, the Python path relies on a separate process with a timeout (-I isolates imports), while the Java path passes -Xmx256m. A timeout limits time, not memory, so a fast allocation bomb is a real risk in the Python path - a good example of why a comment that says 'best-effort isolation' should be read literally.",
            },
        ],
        "exercise": (
            "Run the code. Then change frames=2 to frames=3 and predict the stats before running: how "
            "many faults and evictions should the same six accesses produce? Finally reorder the "
            "accesses to be fully sequential over two pages and explain the TLB hit rate."
        ),
        "common_errors": [
            "Equating virtual memory with RAM (or virtual size with RSS)",
            "Translating the offset as well as the page number",
            "Assuming the TLB is shared across processes without tagging",
            "Treating FIFO as LRU - they differ exactly when a hot page is oldest",
            "Ignoring page size when reasoning about fragmentation and TLB reach",
        ],
        "modifications": [
            "Replace FIFO with LRU and compare fault counts on the same access trace.",
            "Add a two-level page table and count the extra memory accesses per miss.",
            "Run a sequential trace and a random trace over the same pages and compare TLB hits.",
            "Add dirty bits and count write-backs on eviction.",
        ],
        "challenge": (
            "Simulate thrashing: generate a working set of W pages accessed with locality, run it "
            "with F frames for F from 2 to W+2, and plot fault counts for FIFO vs LRU. Explain the "
            "knee."
        ),
        "interview": [
            {"q": "Walk me through page-fault handling.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is thrashing and how do you fix it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does the TLB do, and why does locality matter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-dbms-normalization": {
        "depth": "full",
        "intro": (
            "In one sentence: normalisation moves each fact into exactly one relation, so an update "
            "cannot leave two rows disagreeing - 2NF removes partial dependencies on a composite key, "
            "3NF removes transitive ones, and BCNF insists every determinant is a candidate key. This "
            "lesson shows the anomaly, decomposes, and proves the join is lossless."
        ),
        "what": (
            "Normalisation is the process of structuring relations around functional dependencies "
            "(FDs) - rules like customer -> city. 1NF requires atomic values; 2NF forbids a non-key "
            "attribute depending on part of a composite key; 3NF forbids a non-key attribute depending "
            "on another non-key attribute; BCNF requires that for every non-trivial FD X -> Y, X is a "
            "superkey. Decomposition replaces one relation with several, ideally lossless and "
            "dependency-preserving."
        ),
        "why": (
            "Redundancy causes anomalies. If a customer's city is stored with every order line, an "
            "update can change one row and leave the rest stale - the database now holds two truths. "
            "Inserts need a fake order to record a product, and deletes can lose the only record of a "
            "customer. Normal forms remove each class of anomaly by construction, and keys let the "
            "database enforce the rule instead of trusting application code."
        ),
        "where": [
            "OLTP schema design and migrations",
            "ORM models such as the SQLAlchemy tables in app/coach/models.py",
            "Analytics star schemas (deliberately denormalised)",
            "JSON columns that hold semi-structured extras",
            "Data cleaning before loading a warehouse",
            "Anywhere a 'single source of truth' is claimed"
        ],
        "how": [
            "List the attributes and the functional dependencies you can defend.",
            "Compute the attribute closure of candidate keys: if closure(X) is everything, X determines the row.",
            "Find all candidate keys - minimal sets that determine everything.",
            "Check each FD: does its left side determine a part of a key (2NF), a non-key through a non-key (3NF), or is it not a superkey (BCNF)?",
            "Decompose so each determinant becomes a key of its own relation.",
            "Verify the join is lossless: the common attributes must contain a key of at least one side.",
            "Check dependency preservation - BCNF can lose an FD, which is why 3NF is sometimes the practical target.",
            "Denormalise only with a documented rebuild path and one source of truth."
        ],
        "tradeoffs": [
            "Normalised writes are safe but reads need joins; a dashboard over five tables can be slow.",
            "Denormalised copies are fast to read but need triggers, rebuild jobs or discipline to stay consistent.",
            "BCNF removes every FD anomaly but can lose dependency preservation; 3NF keeps dependencies with some redundancy.",
            "JSON columns are flexible and avoid migrations but cannot be constrained or joined cheaply.",
            "A star schema is deliberately denormalised for analytics - correctness is handled at load time.",
            "More normal forms mean more tables and more joins; the right level depends on read/write ratios."
        ],
        "architecture": [
            "universe of attributes -> rows of a relation",
            "functional dependencies -> constraints the data must satisfy",
            "candidate keys -> minimal determinants",
            "normal form -> a statement about every FD's left side",
            "decomposition -> several relations whose join must rebuild the original",
            "lossless join + dependency preservation -> quality checks on the decomposition"
        ],
        "worked_example": (
            "Orders(order, customer, city, product, price) with Asha in Pune and Ravi in Delhi: Asha's "
            "city is stored twice. Editing one Ravi row to Mumbai leaves another saying Delhi - the "
            "anomaly, visible in the output. The FDs are order -> customer, customer -> city, "
            "product -> price and (order, product) -> everything. Closure of (order, product) is all "
            "five attributes, while order alone gives only order, customer, city and product alone "
            "gives product, price - so (order, product) is the candidate key. Decomposing into "
            "customers, products, orders and line items rebuilds the original rows exactly."
        ),
        "skeleton": """def closure(attributes, fds):
    # TODO: repeatedly apply FDs until nothing changes
    ...


def candidate_keys(attributes, fds):
    # TODO: minimal determinants of everything
    ...


def normal_form_violations(attributes, fds, key):
    # TODO: classify partial vs transitive dependencies
    ...


def decompose(rows):
    # TODO: customers, products, orders, line items
    ...
""",
        "implementation": """ORDERS = [
    # order, customer, city, product, price
    (1, "Asha", "Pune", "Pen", 10),
    (1, "Asha", "Pune", "Book", 250),
    (2, "Ravi", "Delhi", "Pen", 10),
    (2, "Ravi", "Delhi", "Book", 250),
]

print("unnormalised rows:")
for row in ORDERS:
    print(" ", row)
print("Asha's city is stored", sum(1 for row in ORDERS if row[1] == "Asha"), "times")

# Update anomaly: rename the customer in one row only.
broken = list(ORDERS)
broken[2] = (2, "Ravi", "Mumbai", broken[2][3], broken[2][4])
cities = {(row[1], row[2]) for row in broken}
print("after editing one Ravi row, (customer, city) pairs:", sorted(cities), "<- two cities for Ravi")

# 3NF/BCNF decomposition.
customers = {(customer, city) for _, customer, city, _, _ in ORDERS}
products = {(product, price) for _, _, _, product, price in ORDERS}
orders = {(order, customer) for order, customer, _, _, _ in ORDERS}
line_items = [(order, product) for order, _, _, product, _ in ORDERS]

print("customers :", sorted(customers))
print("products  :", sorted(products))
print("orders    :", sorted(orders))
print("line items:", sorted(line_items))

city_of = dict(customers)
price_of = dict(products)
customer_of = dict(orders)
rebuilt = [
    (order, customer_of[order], city_of[customer_of[order]], product, price_of[product])
    for order, product in line_items
]
print("lossless join rebuilds the rows:", sorted(rebuilt) == sorted(ORDERS))

SCHEMA = {"order", "customer", "city", "product", "price"}
FDS = [
    ({"order"}, {"customer"}),
    ({"customer"}, {"city"}),
    ({"product"}, {"price"}),
    ({"order", "product"}, {"customer", "city", "price"}),
]


def closure(attributes, fds):
    result = set(attributes)
    changed = True
    while changed:
        changed = False
        for left, right in fds:
            if left <= result and not right <= result:
                result |= right
                changed = True
    return result


key = {"order", "product"}
print("closure(order, product):", sorted(closure(key, FDS)))
print("closure(order):", sorted(closure({"order"}, FDS)), "<- not all attributes")
print("closure(product):", sorted(closure({"product"}, FDS)), "<- not all attributes")
print("candidate key:", sorted(key), "(minimal and determines everything)")

for left, right in FDS[:-1]:
    if right <= left:
        continue
    is_superkey = closure(left, FDS) == SCHEMA
    kind = "partial" if left < key else "transitive"
    print(f"FD {sorted(left)} -> {sorted(right)}: superkey={is_superkey}, {kind} dependency")""",
        "line_notes": [
            "The four rows repeat customer and city: redundancy is visible before any theory.",
            "Editing one row creates two cities for one customer - the update anomaly in one line.",
            "Each relation from the decomposition holds one kind of fact: customer-city, product-price, order-customer, order-product.",
            "The rebuild joins the pieces back and compares with the original - a lossless-join check by example.",
            "closure repeatedly applies FDs until a fixed point; it is the workhorse for keys.",
            "order and product alone do not reach every attribute, which is what makes (order, product) minimal.",
            "left < key tests proper subset: a partial dependency hangs off part of a composite key; otherwise it is transitive."
        ],
        "expected_output": """unnormalised rows:
  (1, 'Asha', 'Pune', 'Pen', 10)
  (1, 'Asha', 'Pune', 'Book', 250)
  (2, 'Ravi', 'Delhi', 'Pen', 10)
  (2, 'Ravi', 'Delhi', 'Book', 250)
Asha's city is stored 2 times
after editing one Ravi row, (customer, city) pairs: [('Asha', 'Pune'), ('Ravi', 'Delhi'), ('Ravi', 'Mumbai')] <- two cities for Ravi
customers : [('Asha', 'Pune'), ('Ravi', 'Delhi')]
products  : [('Book', 250), ('Pen', 10)]
orders    : [(1, 'Asha'), (2, 'Ravi')]
line items: [(1, 'Book'), (1, 'Pen'), (2, 'Book'), (2, 'Pen')]
lossless join rebuilds the rows: True
closure(order, product): ['city', 'customer', 'order', 'price', 'product']
closure(order): ['city', 'customer', 'order'] <- not all attributes
closure(product): ['price', 'product'] <- not all attributes
candidate key: ['order', 'product'] (minimal and determines everything)
FD ['order'] -> ['customer']: superkey=False, partial dependency
FD ['customer'] -> ['city']: superkey=False, transitive dependency
FD ['product'] -> ['price']: superkey=False, partial dependency""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report shows one customer in two cities. The orders table stored the city with every "
            "line, and a correction updated only the rows someone remembered. Diagnose with a query "
            "like SELECT customer, COUNT(DISTINCT city) FROM orders GROUP BY customer HAVING "
            "COUNT(DISTINCT city) > 1 - the anomaly names itself. Fix the schema, not the rows: move "
            "city into a customer table keyed by customer, update it once, and join for display. If a "
            "denormalised copy must stay for read speed, rebuild it from the source (or maintain it "
            "with a trigger) and add a test asserting no customer has two cities. Then re-run the "
            "query and the lossless-join check."
        ),
        "followups": [
            {
                "q": "3NF or BCNF - when do you stop?",
                "a": "BCNF removes every FD anomaly but can lose dependency preservation, forcing joins to re-check a constraint. 3NF is dependency-preserving with at most a little redundancy, and it is often the practical target. Stop when the remaining anomaly is acceptable and the constraints can be enforced - not at a form number for its own sake.",
            },
            {
                "q": "What anomaly does each form prevent?",
                "a": "1NF: repeating groups make a single fact unaddressable. 2NF: a partial dependency lets one fact about part of the key be repeated or contradicted. 3NF: a transitive dependency (customer -> city) repeats a fact about a non-key. BCNF: a determinant that is not a key, like a lecturer -> course where a student can take several courses from that lecturer.",
            },
            {
                "q": "Is normalisation always right?",
                "a": "No. Read-heavy analytics, star schemas, materialised views and cached aggregates are deliberately denormalised because joins cost more than the redundancy they remove. The condition is that the denormalised copy has a single source of truth and a rebuild path, and that you know which anomalies you are accepting.",
            },
            {
                "q": "How do you prove a decomposition is lossless?",
                "a": "For a binary decomposition of R into R1 and R2: the common attributes R1 ∩ R2 must contain a key of R1 or R2. For more relations, use the chase test or verify the natural join rebuilds exactly R - which is what the code does by comparing sorted rows. Dependency preservation is a separate check: can every original FD be enforced within one decomposed relation?",
            },
            {
                "q": "Are JSON columns a 1NF violation?",
                "a": "Strictly, a JSON array in a column is a non-atomic value, so yes under the classical definition. In practice databases treat it as an atomic opaque type: fine for display data, bad for anything you need to join, constrain or aggregate - which is exactly the trade-off app/coach/models.py makes with its JSON columns. The relational core stays normalised; the JSON holds lists that are read as a unit.",
            },
        ],
        "spoken_answer": (
            "Normalisation is about one fact in one place. I start from functional dependencies: "
            "customer determines city, order plus product determines the line. Attribute closure "
            "gives me candidate keys, and then I check each FD: does it hang off part of a composite "
            "key (2NF violation), off another non-key (3NF), or is its left side not a superkey at "
            "all (BCNF)? I decompose so each determinant becomes a key of its own relation, and I "
            "check the join is lossless and that dependencies are preserved. The payoff is that "
            "update, insert and delete anomalies disappear - no customer can have two cities. The "
            "cost is joins, which is why analytics deliberately denormalises with a rebuild path. "
            "I denormalise only when I can name the anomaly I am accepting."
        ),
        "project_drill": [
            {
                "q": "app/coach/models.py stores prompt in interview_answers even though question_bank also has the prompt. Is that a normalisation mistake?",
                "a": "Not necessarily - it is a deliberate snapshot. The answer records what was actually asked at that moment, so later edits to the question bank cannot rewrite history. That is controlled redundancy with a reason, unlike repeating a customer's city. The test is whether the copy has a different lifecycle from the source; here it does.",
            },
            {
                "q": "knowledge_scores has UniqueConstraint(profile_id, topic_id). What does that enforce relationally?",
                "a": "That (profile_id, topic_id) is a key: one score row per profile-topic pair. Without it, two rows could hold different scores for the same pair and every average would double-count. It is the schema enforcing a fact instead of application code hoping for it.",
            },
            {
                "q": "question_bank has topic_id as a foreign key to curriculum_topics. What redundancy does that avoid?",
                "a": "Without the FK, every question row would repeat the topic's title, track and level. With it, topic facts live once in curriculum_topics and questions reference them - the classic 3NF shape: non-key attributes depend on the key, not on a copy of another table's attributes.",
            },
            {
                "q": "company_question_bank.company duplicates company_research.company while also holding company_research_id. What is the risk?",
                "a": "Two copies can disagree: rename the company in research and the questions still show the old name. The FK gives the truth; the string is a display/query convenience (and it survives if the research row is deleted, since the FK is nullable with SET NULL). A trigger or a single write path must keep them consistent - or the column should be dropped and joined.",
            },
            {
                "q": "Why are interview answers a separate table instead of a JSON list on interview_sessions?",
                "a": "Because answers are queried, scored and deleted independently: the model has per-answer indexes, a cascade delete from the session, and columns like score and evaluator. A JSON list would hide them from SQL aggregation and constraints. The transcript column stays JSON because it is read as a whole document - the boundary between relational and opaque data is drawn per use, not per table.",
            },
        ],
        "exercise": (
            "Run the code. Then add a fifth row (2, 'Ravi', 'Mumbai', 'Pen', 10) and watch the "
            "decomposition keep only one city for Ravi - explain which value wins and why that is a "
            "constraint problem, not a set problem. Finally write the closure for {customer, product}."
        ),
        "common_errors": [
            "Stopping at 1NF and calling a table normalised",
            "Confusing 2NF with 'the table has two columns'",
            "Assuming BCNF is always better than 3NF",
            "Denormalising without a single source of truth",
            "Forgetting dependency preservation when splitting a table",
        ],
        "modifications": [
            "Add a supplier attribute and re-check 3NF.",
            "Implement a loop that finds one BCNF violation and decomposes until none remain.",
            "Construct a lossy decomposition and show the join produces extra rows.",
            "Compare the normalised schema with a star schema for the same data.",
        ],
        "challenge": (
            "Given a relation and a set of FDs, write a function that finds a BCNF violation, "
            "decomposes, and repeats until the schema is in BCNF, checking losslessness at every "
            "step and reporting whether dependencies were preserved."
        ),
        "interview": [
            {"q": "Explain normal forms with an anomaly example.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you deliberately denormalise?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "3NF vs BCNF - what is the difference?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
