"""Deep-topic blueprints, batch BF: recursion, backtracking, tries, greedy,
OOP and processes/threads.

Six full-depth entries, all from the cs_fundamentals track. Each follows the
hand-written format: the mechanism, real trade-offs, a runnable example with
its exact output, a debugging case, five answered follow-ups, a spoken answer
and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "cs-recursion": {
        "depth": "full",
        "intro": (
            "In one sentence: recursion solves a problem by solving a strictly smaller instance of "
            "it and combining the result, with a base case that stops the descent. This lesson goes "
            "past the definition: the call stack, why fibonacci explodes without a cache, how an "
            "explicit stack replaces the call stack, and a runnable example with its exact output."
        ),
        "what": (
            "A recursive function calls itself on a smaller input. Three parts make it correct: a "
            "base case that returns without recursing, a recursive case that calls the function, and "
            "progress - every call must be closer to the base case. Each call gets a stack frame "
            "holding its arguments, locals and return address; frames are pushed on the way down and "
            "popped on the way back up, and the returned values are combined while unwinding."
        ),
        "why": (
            "Many structures are recursive by nature: trees, nested JSON, MIME parts, expressions, "
            "prerequisite graphs. Writing the recursion matches the shape of the data and makes "
            "divide-and-conquer (merge sort, quicksort, binary search) and backtracking readable. "
            "The costs are real: the call stack is bounded memory, naive recursion can repeat "
            "exponential work, and Python has no tail-call elimination. Knowing when to memoise or "
            "to switch to an explicit stack is the actual skill."
        ),
        "where": [
            "Tree and graph traversal, and nested structures such as JSON-LD or MIME parts",
            "Divide and conquer: merge sort, quicksort, binary search",
            "Backtracking: permutations, combinations, N-queens",
            "Parsing and evaluating nested expressions",
            "Deep-merging configuration trees",
            "Prerequisite ordering and filesystem walks",
        ],
        "how": [
            "Write the base case first: the smallest input that can be answered without recursing.",
            "State the recursive case in terms of a strictly smaller input - that is the progress guarantee.",
            "Each call allocates a frame: arguments, locals, and the return address. The stack grows with depth.",
            "When the base case returns, the caller combines the result and its frame is popped.",
            "Python raises RecursionError when the depth exceeds sys.getrecursionlimit(); raising the limit risks a C-stack crash.",
            "Memoisation stores argument -> result so repeated subproblems are answered from the cache.",
            "An explicit stack replaces the call stack: push the work a frame would have done, loop until empty.",
            "Python does not optimise tail calls, so even `return f(n - 1)` grows the stack.",
        ],
        "tradeoffs": [
            "Clarity vs overhead: recursion expresses tree-shaped problems directly but pays a frame and a call per level.",
            "Depth vs memory: the stack is bounded; iteration with an explicit list is heap-allocated and can grow much further.",
            "Naive vs memoised: exponential time and O(depth) space versus O(states) time and O(states) space.",
            "Immutability vs mutation: passing copies is easier to reason about; passing one mutable buffer is faster but needs careful undo.",
            "Recursion vs iteration: iteration avoids stack limits and is often faster, but an explicit stack can be harder to read.",
            "Python vs languages with tail-call optimisation: a tail-recursive loop is still a stack loop here.",
        ],
        "architecture": [
            "call: arguments -> new frame -> execute -> recursive calls -> combine -> return",
            "stack: frames pushed on descent, popped on unwind; depth = maximum nesting",
            "base case: terminates the descent",
            "memo table: argument tuple -> cached result",
            "explicit stack: list of pending frames or work items, processed until empty",
        ],
        "worked_example": (
            "`permutations(['a', 'b', 'c'])` returns six lists - one per ordering - because the base "
            "case is a single item and each level fixes one item and permutes the rest. For four items "
            "the count is 24 = 4!. `fib_naive(10)` makes 177 calls to return 55, while `fib_memo(10)` "
            "makes 19 calls for the same answer: the cache removes the repeated subtrees, not the "
            "recursion. Flattening a list nested 5000 deep raises RecursionError, while the explicit "
            "stack version returns [0] - the depth limit is the call stack, not the data. A function "
            "with no base case recurses until RecursionError, which is caught here; in production it "
            "would kill the request."
        ),
        "skeleton": """def permutations(items):
    # TODO: base case for 0 or 1 items
    ...


def fib_naive(n):
    # TODO: one line, exponential
    ...


cache = {}


def fib_memo(n):
    # TODO: consult and fill the cache
    ...


def flatten(nested):
    # TODO: recurse into lists
    ...


def flatten_iter(nested):
    # TODO: use an explicit stack instead of the call stack
    ...


def no_base(n):
    # TODO: show what happens without a base case
    ...

# TODO: print permutations, fib calls, a 5000-deep flatten and the RecursionError
""",
        "implementation": """def permutations(items):
    if len(items) <= 1:              # base case: nothing left to permute
        return [list(items)]
    result = []
    for index, item in enumerate(items):
        rest = items[:index] + items[index + 1:]
        result += [[item] + tail for tail in permutations(rest)]
    return result


print(permutations(["a", "b", "c"]))
print("count:", len(permutations(list(range(4)))))

calls = {"naive": 0, "memo": 0}


def fib_naive(n):
    calls["naive"] += 1
    return n if n < 2 else fib_naive(n - 1) + fib_naive(n - 2)


cache = {}


def fib_memo(n):
    calls["memo"] += 1
    if n < 2:
        return n
    if n not in cache:
        cache[n] = fib_memo(n - 1) + fib_memo(n - 2)
    return cache[n]


print(fib_naive(10), fib_memo(10))
print("calls:", calls["naive"], calls["memo"])


def flatten(nested):
    if not isinstance(nested, list):
        return [nested]
    out = []
    for item in nested:
        out.extend(flatten(item))
    return out


def flatten_iter(nested):
    out, stack = [], [nested]
    while stack:
        item = stack.pop()
        if isinstance(item, list):
            stack.extend(reversed(item))
        else:
            out.append(item)
    return out


print(flatten([1, [2, [3, 4]], 5]))
print(flatten_iter([1, [2, [3, 4]], 5]))

deep = 0
for _ in range(5000):
    deep = [deep]
try:
    flatten(deep)
except RecursionError:
    print("recursive flatten: RecursionError")
print("iterative flatten:", flatten_iter(deep) == [0])


def no_base(n):
    return no_base(n - 1)


try:
    no_base(0)
except RecursionError:
    print("no base case: RecursionError")""",
        "line_notes": [
            "The `len(items) <= 1` check is the base case; without it the empty list would recurse forever.",
            "`items[:index] + items[index + 1:]` is the smaller instance - one item shorter, so progress is guaranteed.",
            "The list comprehension combines the current item with every permutation of the rest on unwind.",
            "`calls` is a mutable dict captured by the closure, so both functions can report their own call count.",
            "The memo check sits before the recursive calls: a cached answer returns without descending.",
            "`flatten` recurses per nested list; `flatten_iter` pushes reversed children so pop yields left-to-right order.",
            "The 5000-deep list exceeds the default recursion limit; the iterative version has no such limit.",
            "`no_base` demonstrates the failure mode: the RecursionError is the interpreter's guard, not a fix.",
        ],
        "expected_output": """[['a', 'b', 'c'], ['a', 'c', 'b'], ['b', 'a', 'c'], ['b', 'c', 'a'], ['c', 'a', 'b'], ['c', 'b', 'a']]
count: 24
55 55
calls: 177 19
[1, 2, 3, 4, 5]
[1, 2, 3, 4, 5]
recursive flatten: RecursionError
iterative flatten: True
no base case: RecursionError""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A JSON cleanup job flattens API responses recursively and dies with RecursionError on one "
            "vendor's payload while every other vendor works. The traceback shows the same few frames "
            "repeated hundreds of times - that repetition is the signature of recursion, and the depth "
            "is data-driven. Diagnose by printing the nesting depth as you descend (or `len(traceback.extract_tb(...))`), "
            "then inspecting that vendor's payload: deeply nested wrappers, or a self-referencing structure "
            "if the JSON was built in memory. Do not start by raising sys.setrecursionlimit() - it converts "
            "a clean exception into a possible C-stack crash. Fix by using an explicit stack, or by "
            "iterative-descent with a depth cap that returns a friendly error. A second classic: a missing "
            "base case where `n` never reaches 0 because the recursive call passes `n` instead of `n - 1` - "
            "the traceback shows a constant argument. Add an assertion that the argument strictly "
            "decreases, and a test with the smallest input."
        ),
        "followups": [
            {
                "q": "Why does Python raise RecursionError instead of just crashing?",
                "a": "CPython counts recursion depth and compares it to sys.getrecursionlimit() (1000 by default), raising before the C stack overflows. Raising the limit trades a clean Python exception for the risk of a hard crash or corrupted state. The right fix is usually an explicit stack or a shallower algorithm.",
            },
            {
                "q": "Is recursion always slower than iteration?",
                "a": "No - that is the misconception. Recursion pays a call and a frame per level, but for tree-shaped problems it often avoids more expensive bookkeeping, and memoisation usually dominates the difference. Iteration wins when the recursion is a simple loop in disguise or when depth is large.",
            },
            {
                "q": "Does Python optimise tail recursion?",
                "a": "No. A tail call is still a call: `return f(n - 1)` pushes a frame and Python keeps it. Languages with tail-call elimination reuse the frame; Python does not, which is why tail-recursive loops still hit RecursionError.",
            },
            {
                "q": "When does memoisation change the complexity?",
                "a": "When the recursion has overlapping subproblems - the same argument tuple is reached by different paths. Fibonacci drops from exponential to O(n) time with O(n) space. It does nothing for permutations, where every call has a distinct input, and it costs memory when the state space is large.",
            },
            {
                "q": "How do you convert a recursion to iteration mechanically?",
                "a": "Identify what a frame holds (arguments, loop position, partial result), create an explicit stack of those states, and loop while it is non-empty. Pre-order work happens on push; post-order work happens when you pop a state marked 'done'. For flatten, the pending items themselves are the stack.",
            },
        ],
        "spoken_answer": (
            "Recursion is a function solving a smaller instance of the same problem, with two obligations: "
            "a base case and progress toward it. Each call gets a frame on the call stack, so depth costs "
            "memory and Python raises RecursionError at the limit - raising the limit is not a fix. Naive "
            "recursion can repeat the same subproblem exponentially, so I memoise when subproblems overlap: "
            "fibonacci went from 177 calls to 19 for n=10. When depth is data-driven, I convert to an explicit "
            "stack, which is heap-allocated and unbounded in practice. Python has no tail-call optimisation, "
            "so even tail recursion grows the stack. I test the base case, the smallest input, and a deeply "
            "nested input, and I assert that every recursive call moves strictly closer to the base."
        ),
        "project_drill": [
            {
                "q": "app/domain/profile.py has `_merge(base, extra)` - what are its base and recursive cases?",
                "a": "The base case is the `return extra` when either side is not a dict: a scalar or a list simply overrides. The recursive case runs when both are dicts: it copies base and re-merges each key with `_merge(base.get(key), value)`. The recursion matches the shape of the YAML config tree, which can nest arbitrarily, so a fixed-depth loop would not do.",
            },
            {
                "q": "app/discovery/jsonld.py `_iter_nodes` is a recursive generator - what makes it terminate?",
                "a": "It descends only into lists and into three known dict keys (@graph, itemListElement, mainEntity). JSON-LD from a page is a finite tree, so each yield-from handles a strictly smaller subtree and the walk ends. There is no depth guard, so a pathologically nested document could raise RecursionError; the importer bounds page size, not nesting.",
            },
            {
                "q": "app/integrations/gmail.py `message_body` defines `walk(part)` inside the function. Why is recursion the natural fit?",
                "a": "A MIME message is a tree: a part can contain a list of child parts, each of which can contain more. `walk` decodes a part, appends plain or HTML text, then recurses over `part['parts']`. Depth is bounded by the message structure, and the collector lists (`plain`, `rich`) are shared across the recursion, which is exactly what a closure gives you.",
            },
            {
                "q": "app/coach/prep.py `_prereq_order` uses a nested `visit(topic)`. What stops it looping on a cycle?",
                "a": "`seen` is added to before recursing, so a repeated slug returns immediately - the base case is 'already visited'. That is a DFS post-order: prerequisites are appended before the topic. On a cycle it terminates but the order cannot satisfy every edge, which is a good reason to validate the prerequisite graph separately.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py stores a permutations example under cs-recursion. How does this lesson extend it?",
                "a": "The stored example shows the recursion and the base case. This lesson adds the things an interview checks: the measured call counts with and without memoisation, the explicit-stack rewrite of a depth-unbounded problem, and the no-base-case failure - so you can explain not just 'it works' but when it costs too much or overflows.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then predict the call counts for fib_naive(6) before "
            "running, and check them by changing the argument. Finally change the deep list from 5000 "
            "to 500 and explain why the RecursionError disappears without any change to `flatten`."
        ),
        "common_errors": [
            "Missing or unreachable base case",
            "Recursing on the same input instead of a strictly smaller one",
            "Sharing a mutable accumulator across branches without copying or undoing",
            "Recording a result list by reference instead of copying it",
            "Raising the recursion limit instead of removing the deep recursion",
            "Recomputing exponential subproblems without memoisation",
        ],
        "modifications": [
            "Decorate fib_memo with functools.lru_cache and compare the call count.",
            "Rewrite permutations as a generator (`yield`) and count items lazily.",
            "Add a depth argument to flatten that raises a friendly ValueError past a limit.",
            "Convert `_prereq_order`'s idea to an explicit stack and keep the same output order.",
            "Measure fib_naive(30) - it takes seconds - and then fib_memo(30)."
        ],
        "challenge": (
            "Write a recursive-descent parser for a tiny arithmetic grammar (numbers, +, *, parentheses) "
            "that returns an AST, then rewrite it with an explicit stack and show both parse the same "
            "inputs. Explain where the recursive version could overflow."
        ),
        "interview": [
            {"q": "What are the parts of a correct recursive function?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Memoisation vs tabulation - when do you use which?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you detect and fix a stack overflow in production?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-backtracking": {
        "depth": "full",
        "intro": (
            "In one sentence: backtracking is depth-first search over a decision tree where each choice "
            "is applied, explored and then undone, and pruning cuts branches that cannot succeed. This "
            "lesson works through N-queens and subset-sum with exact node counts, so the prune is "
            "measured, not assumed."
        ),
        "what": (
            "Backtracking builds a solution incrementally. At each node of the search tree you enumerate "
            "candidate values, reject the ones that violate a constraint, apply one, recurse, and undo it "
            "before trying the next. The state is a partial solution plus whatever bookkeeping the "
            "constraints need (sets of used columns, a running sum, a visited grid). It is exhaustive "
            "search with early rejection - complete if the pruning is sound, exponential in the worst case."
        ),
        "why": (
            "A whole class of problems has no closed form: constraint satisfaction (N-queens, sudoku), "
            "enumeration (permutations, combinations), parsing, path search with constraints. Backtracking "
            "is the general, correct baseline, and the design work is the pruning: a check that costs O(1) "
            "at each node can remove whole subtrees. It is also the honest way to generate a brute-force "
            "oracle for testing a faster algorithm on small inputs."
        ),
        "where": [
            "Puzzle solvers: N-queens, sudoku, crosswords",
            "Combination and permutation generation, including combination-sum",
            "Parsing and regular-expression engines",
            "Planning and game-tree search with constraints",
            "Path finding with visited sets and resource limits",
        ],
        "how": [
            "Represent the partial solution as mutable state (a path list, sets of used resources).",
            "At each level enumerate the candidates for the next position.",
            "Reject a candidate as early as possible - the constraint check is the prune.",
            "Choose: apply the candidate to the state.",
            "Explore: recurse to the next level.",
            "Unchoose: undo the mutation exactly, in reverse order.",
            "Base cases: a complete solution (record a copy), or a dead end (return).",
            "The search tree has branching^depth leaves in the worst case; pruning removes subtrees, and good ordering finds solutions sooner.",
        ],
        "tradeoffs": [
            "Pruning power vs check cost: a stronger check removes more nodes but runs at every node.",
            "Mutate-and-undo vs copy: mutation is faster and memory-flat but a missed undo corrupts every later branch; copying is safe but expensive.",
            "Candidate ordering: heuristics like minimum-remaining-values change time-to-first-solution, not the worst case.",
            "Completeness vs heuristics: a heuristic guided search may miss solutions unless the bound stays admissible.",
            "Memoisation: overlapping states can be cached, but the state is often too large to key cheaply.",
            "Recursion depth equals the solution length - deep puzzles need care.",
        ],
        "architecture": [
            "decision tree: node = partial assignment, edge = candidate choice",
            "state: path + constraint bookkeeping (sets, sums, grid)",
            "choose -> explore -> unchoose: the invariant is that state is restored exactly",
            "prune: feasibility check before descending",
            "accept: base case records a copy of the solution",
            "bound: worst case O(branching^depth), reduced by pruning",
        ],
        "worked_example": (
            "N-queens places one queen per row. After placing a queen, its column and both diagonals are "
            "unavailable, so the check is three set lookups: O(1). The counts are 2, 4 and 92 solutions "
            "for n = 4, 6 and 8. At n=6 the search rejects 742 (row, column) attempts - each one is a "
            "pruned branch that would otherwise have expanded to a full subtree. For subset-sum on "
            "[2, 3, 5, 7, 11] with target 25, the naive tree visits 63 nodes (every subset of five "
            "items), while adding the bound 'remaining target > sum of the rest' visits only 25 and "
            "still finds [2, 5, 7, 11]. The prune is correct because all values are positive: the "
            "remaining sum can only shrink."
        ),
        "skeleton": """def n_queens(n):
    solutions = []

    def place(row, columns, diagonals, anti_diagonals):
        # TODO: base case when row == n, recording columns[:]
        ...
        # TODO: for each column, prune, choose, explore, unchoose
        ...

    place(0, [], set(), set())
    return solutions


print(len(n_queens(4)), len(n_queens(6)), len(n_queens(8)))


def subset_sum(values, target, prune):
    # TODO: suffix sums, explore(index, remaining, chosen), undo chosen
    ...
""",
        "implementation": """def n_queens(n, stats=None):
    solutions = []

    def place(row, columns, diagonals, anti_diagonals):
        if row == n:                       # every row has a queen: record it
            solutions.append(columns[:])
            return
        for column in range(n):
            if column in columns or row - column in diagonals or row + column in anti_diagonals:
                if stats is not None:
                    stats["pruned"] += 1
                continue                    # prune: this branch cannot succeed
            columns.append(column)          # choose
            diagonals.add(row - column)
            anti_diagonals.add(row + column)
            place(row + 1, columns, diagonals, anti_diagonals)
            columns.pop()                   # unchoose
            diagonals.remove(row - column)
            anti_diagonals.remove(row + column)

    place(0, [], set(), set())
    return solutions


for n in (4, 6, 8):
    print(n, "queens ->", len(n_queens(n)), "solutions")

stats = {"pruned": 0}
n_queens(6, stats)
print("pruned branches at n=6:", stats["pruned"])


def subset_sum(values, target, prune):
    suffix = [0] * (len(values) + 1)
    for index in range(len(values) - 1, -1, -1):
        suffix[index] = suffix[index + 1] + values[index]
    found = []
    nodes = {"visited": 0}

    def explore(index, remaining, chosen):
        nodes["visited"] += 1
        if remaining == 0:
            found.append(chosen[:])
            return
        if index == len(values):
            return
        if prune and remaining > suffix[index]:   # even taking everything left cannot reach it
            return
        chosen.append(values[index])
        explore(index + 1, remaining - values[index], chosen)
        chosen.pop()
        explore(index + 1, remaining, chosen)

    explore(0, target, [])
    return found, nodes["visited"]


values = [2, 3, 5, 7, 11]
print("no prune:", subset_sum(values, 25, False))
print("prune:   ", subset_sum(values, 25, True))""",
        "line_notes": [
            "`row == n` is the accept case: all rows are filled, so the partial solution is complete.",
            "`columns[:]` copies the solution - the list is mutated after returning, so storing it by reference would keep only the last state.",
            "The three set memberships are the constraint check: column, main diagonal (row - column), anti-diagonal (row + column).",
            "`continue` prunes before any mutation - the cheapest possible place to reject.",
            "The choose block mutates three structures; the unchoose block restores them in reverse.",
            "`suffix[index]` is the maximum additional sum available from index onward, so remaining > suffix is an admissible prune.",
            "Both subset-sum variants return the same solution; only the visited count differs.",
        ],
        "expected_output": """4 queens -> 2 solutions
6 queens -> 4 solutions
8 queens -> 92 solutions
pruned branches at n=6: 742
no prune: ([[2, 5, 7, 11]], 63)
prune:    ([[2, 5, 7, 11]], 25)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A sudoku solver returns zero solutions on a puzzle that has one, or returns the same grid "
            "for every solution. Both are classic backtracking bugs. For the first, check the prune: a "
            "constraint that is too strict (or a candidate check that assumes sorted input when it is "
            "not) removes the only viable branch. Log at each depth the chosen cell, candidate and "
            "remaining options - the branch where the log stops is the wrong prune. For the second, the "
            "solver appends `grid` instead of a copy, so every entry aliases the same list. Diagnose "
            "with `len({id(solution) for solution in solutions})` - it is 1. The fix is `append([row[:] "
            "for row in grid])`. Never fix either bug by shuffling candidates or retrying: the search "
            "is deterministic, so a non-deterministic result means state was not restored. Add an "
            "assertion right after the recursive call that the state equals the state before it."
        ),
        "followups": [
            {
                "q": "Is backtracking always faster than brute force?",
                "a": "No - backtracking is brute force plus pruning. If the constraints never reject early, it explores the same tree and pays extra for the checks. Its advantage is that a sound prune removes whole subtrees; without that, the worst case stays exponential. The honest claim is 'same completeness, fewer nodes when the prune is informative'.",
            },
            {
                "q": "Why copy the solution at the accept step?",
                "a": "`chosen` is one mutable buffer reused by every branch. Appending it directly stores a reference, and later mutations change every recorded solution - you end up with N copies of the final state. `chosen[:]` (or a deep copy for nested structures) snapshots it.",
            },
            {
                "q": "How do you avoid duplicate results when the input has repeated values?",
                "a": "Sort the candidates first and skip a value equal to its predecessor at the same level, or store results in a set keyed by a canonical tuple. Deduplicating at the end works but wastes the search; deduplicating at the level saves the subtree.",
            },
            {
                "q": "When is dynamic programming better than backtracking?",
                "a": "When different paths reach the same state. Backtracking re-explores that state per path; DP computes it once and reuses it. If the state can be keyed compactly (index, remaining sum), memoise or tabulate; if every partial solution is distinct (permutations, N-queens), backtracking is the right tool.",
            },
            {
                "q": "How do you choose the next variable in a constraint problem?",
                "a": "Minimum remaining values (MRV): pick the cell with the fewest legal candidates, so failures surface immediately. Add forward checking - remove the chosen value from neighbours' domains - and constraint propagation. Ordering does not change completeness, but it changes the explored tree by orders of magnitude.",
            },
        ],
        "spoken_answer": (
            "Backtracking is DFS over a decision tree with three operations per node: choose a candidate, "
            "explore recursively, and unchoose to restore the state exactly. The constraints are checked "
            "before descending - that is the prune - and a sound prune can cut whole subtrees, while an "
            "unsound one silently removes solutions. The worst case is still exponential in the depth, "
            "which is why candidate ordering and propagation matter. The two bugs I look for are a missed "
            "undo (state leaks into sibling branches) and recording a solution by reference instead of a "
            "copy. In this repo the N-queens example prunes 742 branch attempts at n=6, and an admissible "
            "bound cuts subset-sum from 63 visited nodes to 25 on the same input."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py stores an N-queens example under cs-backtracking. Where exactly are choose and unchoose?",
                "a": "Choose is `columns.append(column)` plus the two set adds; unchoose is the matching `pop` and `remove` calls after the recursive `place(...)`. The prune is the `continue` when the column or either diagonal is taken, and the accept case is `row == n`. That is the canonical template this lesson measures.",
            },
            {
                "q": "app/coach/content/coding.py defines the py-combination-sum exercise. How does its `walk` prune?",
                "a": "It sorts the candidates implicitly by contract and breaks out of the loop when `value > remaining` - since every later value is at least as large, none can fit. It reuses a candidate by recursing with the same `index`, and undoes with `path.pop()`. The stored cases ([2,3,6,7] target 7, [2,3,5] target 8) are the oracle for a solution.",
            },
            {
                "q": "app/discovery/jsonld.py `_iter_nodes` is also depth-first. Why is it not backtracking?",
                "a": "There is no choice to undo: it walks every branch of a finite tree, collects every dict node, and never rejects a candidate. Backtracking needs a decision, a constraint and a restoration step; pure traversal has none of those. Recognising the difference keeps the term honest.",
            },
            {
                "q": "app/apply/adapters/generic_form.py tries selectors in `_check_page_state` with try/except around each. Is that backtracking?",
                "a": "It is bounded trial-and-error, not backtracking: there is no state to restore and no combinatorially branching search - each selector is independent and the loop stops at the first hit. The same code shows the useful part of the idea, 'try, fail, continue', without the exponential tree.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then remove the anti-diagonal set from the N-queens prune "
            "and print the n=4 count - the extra solutions attack each other. Finally restore it and add "
            "a node counter to compare the two versions."
        ),
        "common_errors": [
            "Forgetting to undo one of several mutated structures",
            "Undoing in the wrong order (or popping the wrong element)",
            "Recording the solution list by reference instead of copying",
            "Pruning too aggressively with an unsound feasibility check",
            "Not checking constraints before recursing",
            "Copying the whole state at each branch when mutate-and-undo would do",
        ],
        "modifications": [
            "Count every node visited for n=8, not only the pruned attempts.",
            "Add symmetry breaking: fix the first queen to the first half of the row.",
            "Order sudoku candidates by MRV and compare node counts with naive order.",
            "Convert N-queens to an iterative stack version with the same output.",
            "Replace the upper-bound prune with a simple 'remaining < 0' prune and compare node counts."
        ],
        "challenge": (
            "Solve sudoku with backtracking, then add MRV and forward checking. Instrument visited nodes "
            "for a hard puzzle in all three versions and explain where the pruning gains come from - and "
            "what stays exponential."
        ),
        "interview": [
            {"q": "Explain the choose-explore-unchoose template.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prune a search without losing solutions?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is backtracking exponential, and when does memoisation help?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-tries": {
        "depth": "full",
        "intro": (
            "In one sentence: a trie is a tree keyed by characters where each node is a prefix, so lookup "
            "costs O(m) for a word of length m regardless of how many words are stored. This lesson builds "
            "one with autocomplete, measures the memory trade-off against a hash map, and connects it to "
            "the longest-suffix matching in this repo."
        ),
        "what": (
            "A trie (prefix tree) stores keys as paths from the root: the edge for each character leads to "
            "a node representing that prefix, and a terminal marker records that a prefix is a complete "
            "key. Children are dictionaries or fixed-size arrays. Because words with the same prefix share "
            "the path, lookup is O(m) and prefix queries are natural - a property a hash map does not have, "
            "since hashing the whole key destroys prefix structure."
        ),
        "why": (
            "Autocomplete, spell check, word games, IP routing (longest prefix match) and dictionaries all "
            "need prefix queries. A trie answers them in time proportional to the query, supports ordered "
            "enumeration of completions, and inserts incrementally. The catch is memory: every unique "
            "prefix is a node, and per-node dictionaries are heavy - which is why radix/compressed tries "
            "exist."
        ),
        "where": [
            "Autocomplete and search suggestions",
            "Spell check and dictionary word lists",
            "IP routing: longest prefix match on binary addresses",
            "Word games and pattern matching",
            "Domain-suffix policy matching",
            "Phone keypads (T9) and fuzzy prefix lookup",
        ],
        "how": [
            "The root is the empty prefix.",
            "Insert walks the word, creating a child per missing character, then marks the final node terminal.",
            "Search walks the characters and fails as soon as one is missing.",
            "starts_with is the same walk without requiring the terminal marker.",
            "Autocomplete walks the prefix, then depth-first collects every terminal word below it.",
            "Memory is one node per distinct prefix: prefix sharing is exactly what saves work.",
            "Compressed (radix) tries collapse single-child chains into one edge labelled with a string.",
            "Array children trade memory for speed; dict children trade speed for flexibility.",
        ],
        "tradeoffs": [
            "Lookup: O(m) for a trie vs O(1) expected for a hash map - but the trie bounds the worst case and needs no hash of the whole key.",
            "Memory: a hash map stores each key once; a trie stores every prefix with per-node overhead, so it can easily use more memory.",
            "Prefix queries: the trie's reason to exist; a hash map must scan every key.",
            "Array vs dict children: 26 slots per node is fast but huge for sparse alphabets; dicts are compact but slower and memory-heavy per node.",
            "Compressed tries reduce memory and node count at the cost of more complex insert/split logic.",
            "Static sets may prefer a sorted array plus binary search: less memory, better locality, prefix range by bisect.",
        ],
        "architecture": [
            "root: empty prefix",
            "node: children map + terminal flag",
            "insert: walk or create -> mark terminal",
            "search: walk -> terminal check",
            "starts_with: walk -> node exists",
            "autocomplete: walk prefix -> DFS collect terminals",
            "radix layer: edge label strings instead of single characters",
        ],
        "worked_example": (
            "Inserting cat, car, card, dog and do builds nine nodes: root, c-a, then t/r/d shared under "
            "'car', and d-o with g under 'do'. `contains('car')` is True; `contains('ca')` is False even "
            "though `starts_with('ca')` is True - 'ca' is a prefix, not an inserted word. Completions of "
            "'ca' are ['car', 'card', 'cat'] in sorted order because the collection sorts child keys; "
            "completions of 'd' are ['do', 'dog']; 'z' returns [] because the walk fails immediately. "
            "Nine nodes versus fifteen characters shows sharing: the prefixes c, ca, car, do are stored once."
        ),
        "skeleton": """class Trie:
    def __init__(self):
        # TODO: root node
        ...

    def insert(self, word):
        # TODO: create children, mark the end
        ...

    def contains(self, word):
        # TODO: walk, then check the terminal marker
        ...

    def starts_with(self, prefix):
        # TODO: walk only
        ...

    def completions(self, prefix):
        # TODO: walk, then collect every terminal below
        ...

# TODO: insert words, print lookups, completions and a node count
""",
        "implementation": """class Trie:
    def __init__(self):
        self.root = {}

    def _walk(self, prefix):
        node = self.root
        for char in prefix:
            if char not in node:
                return None
            node = node[char]
        return node

    def insert(self, word):
        node = self.root
        for char in word:
            node = node.setdefault(char, {})
        node["#"] = True                  # terminal marker

    def contains(self, word):
        node = self._walk(word)
        return bool(node) and "#" in node

    def starts_with(self, prefix):
        return self._walk(prefix) is not None

    def completions(self, prefix):
        node = self._walk(prefix)
        if node is None:
            return []
        out = []

        def collect(node, suffix):
            if "#" in node:
                out.append(prefix + suffix)
            for char in sorted(key for key in node if key != "#"):
                collect(node[char], suffix + char)

        collect(node, "")
        return out


words = ["cat", "car", "card", "dog", "do"]
trie = Trie()
for word in words:
    trie.insert(word)

print(trie.contains("car"), trie.contains("ca"), trie.starts_with("ca"))
print(trie.completions("ca"))
print(trie.completions("d"))
print(trie.completions("z"))


def count_nodes(node):
    return 1 + sum(count_nodes(child) for key, child in node.items() if key != "#")


print("nodes:", count_nodes(trie.root), "chars in words:", sum(len(word) for word in words))""",
        "line_notes": [
            "Each dict is a node: keys are characters plus the terminal marker '#'.",
            "`setdefault(char, {})` returns the existing child or creates it - insert is one pass.",
            "The terminal marker sits after the loop, on the node for the complete word.",
            "`contains` needs the marker; `starts_with` only needs the node, which is why 'ca' differs.",
            "`completions` reuses `_walk`, then collects every terminal in the subtree.",
            "Sorting child keys makes completions deterministic and alphabetically ordered.",
            "`count_nodes` ignores '#' because it is a flag, not a child.",
        ],
        "expected_output": """True False True
['car', 'card', 'cat']
['do', 'dog']
[]
nodes: 9 chars in words: 15""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Autocomplete suggests 'card' and 'cat' but never the exact word 'car', even though searching "
            "for 'car' finds it. The prefix walk is fine; the terminal marker is wrong - it was set on the "
            "node before the last character (or overwritten by a later insert that passed through the "
            "node). Diagnose by walking to the node for 'car' and printing its keys: '#' is missing or "
            "sits on the parent. A second bug: `contains` returns True for any prefix because it returns "
            "`node is not None` instead of checking '#'. Fix the marker logic, then add a test for every "
            "inserted word: `all(trie.contains(word) for word in words)` - and a test that a strict "
            "prefix of a word is not contained unless it was inserted. A memory incident is the other "
            "classic: 26-slot arrays per node blow up on a large dictionary; measure node count before "
            "switching representation."
        ),
        "followups": [
            {
                "q": "Is a trie always more memory-efficient than a hash map?",
                "a": "No - often the opposite. A hash map stores each key once; a trie stores every distinct prefix, and each node carries a dict or array. Sharing helps only when prefixes are heavily reused. Tries win on prefix queries, worst-case lookup and ordered enumeration; compressed tries and sorted arrays close the memory gap.",
            },
            {
                "q": "When would you use a sorted array and binary search instead of a trie?",
                "a": "For a static key set where you need range/prefix queries: sort the keys, use bisect to find the prefix range, and scan it. That is less memory and much better cache locality than pointer-chasing a trie. A trie wins when inserts are frequent, keys stream character by character, or the alphabet is small and dense.",
            },
            {
                "q": "How does IP routing use a trie?",
                "a": "The routing table maps address prefixes to next hops; a lookup needs the longest matching prefix. A binary trie over address bits walks the address and remembers the last node with a route - Patricia/radix compression collapses the sparse chains. That is the same longest-suffix idea as domain policy matching, on bits instead of labels.",
            },
            {
                "q": "How do you make autocomplete fast at scale?",
                "a": "Cache top-k completions per node (computed on insert or lazily), or return a heap of k during the DFS instead of collecting everything. For heavy traffic, serve from a compressed trie in memory or a precomputed prefix index, and rank by popularity rather than alphabetically.",
            },
            {
                "q": "What are the time and space complexities?",
                "a": "Insert and lookup are O(m) time for a key of length m - independent of the number of keys. Space is O(total distinct prefix characters), which is between the total key length and the sum over keys of their length. Completions cost O(prefix + output size).",
            },
        ],
        "spoken_answer": (
            "A trie is a tree where each edge is a character and each node is a prefix, with a terminal "
            "marker for complete words. That makes lookup O(m) in the key length, independent of the "
            "number of stored keys, and it makes prefix queries natural - autocomplete is walk the "
            "prefix, then depth-first collect terminals. The price is memory: every prefix is a node and "
            "per-node dicts are heavy, so a trie is not automatically more memory-efficient than a hash "
            "map - often it is worse. I choose a trie when prefix structure is the query, a hash map for "
            "exact lookups, and a sorted array plus bisect for static prefix ranges. In this repo, "
            "longest-suffix domain matching is implemented with a sorted dict scan; a reversed-label "
            "trie would make it O(length of host) instead of sorting the domain list on every call."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py stores a Trie under cs-tries. What is its terminal marker?",
                "a": "The string key '#' set on the final node (`node['#'] = True`). Child keys are single characters, so '#' cannot collide with a character. `starts_with` never checks it, which is exactly the prefix-vs-word distinction.",
            },
            {
                "q": "app/apply/policy.py `policy_for` matches domains by longest suffix. How would a trie change it?",
                "a": "Today it sorts every domain key by length on each call and scans until `host == candidate` or `host.endswith('.' + candidate)`. Reversing the labels ('in.indeed.com' -> 'com.indeed.in') and storing them in a trie makes lookup O(len(host)): walk the host labels and remember the last node that holds a policy. Same semantics, no per-call sort, and the dot-boundary check becomes structural.",
            },
            {
                "q": "app/recruitment/query.py `expand_role` builds prefix/suffix modifier combinations. Where is the trie-shaped cost?",
                "a": "Every candidate is checked with `candidate not in patterns`, which is a linear scan of a growing list - O(n^2) over the combination count. A set (or a trie of patterns) makes membership O(1)/O(m). The prefix structure is real here: titles share modifiers, which is exactly what a trie shares.",
            },
            {
                "q": "app/coach/skills.py `extract_skills` scans every canonical skill and alias with regex. Why is that not a trie?",
                "a": "It is a flat dictionary of aliases matched anywhere in the text, not a prefix query - 'machine learning' and 'deep learning' share no useful path for the queries made. A trie would help if the query were 'which skills start with this text' (interactive autocomplete); for full-text mention scanning, the alias table is the right structure.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add `longest_prefix(word)` that returns the longest "
            "inserted prefix of a word ('carpet' -> 'car'), and explain why `starts_with` alone cannot "
            "answer it."
        ),
        "common_errors": [
            "Forgetting the terminal marker, so every prefix counts as a word",
            "Marking the parent node instead of the final node",
            "Confusing contains with starts_with",
            "Using 26-slot arrays for a sparse alphabet and blowing up memory",
            "Unbounded DFS in completions on a huge dictionary",
            "Assuming a trie always beats a hash map on memory",
        ],
        "modifications": [
            "Add a `remove(word)` that prunes empty nodes on the way back.",
            "Add `longest_prefix(word)` and test it on 'carpet', 'dogma' and 'zebra'.",
            "Count the nodes for a 1000-word list and compare with a dict of the same words.",
            "Store a frequency per terminal and return completions ranked by it.",
            "Compress single-child chains and recount the nodes."
        ],
        "challenge": (
            "Implement a radix trie (compressed edges) with insert, contains and completions, then compare "
            "node counts and code complexity against the uncompressed version on the same word list."
        ),
        "interview": [
            {"q": "Trie vs hash map - when would you choose each?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Design autocomplete for a search box.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you implement longest-prefix matching for routing?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-greedy": {
        "depth": "full",
        "intro": (
            "In one sentence: a greedy algorithm takes the locally best choice at each step and never "
            "reconsiders, which is correct only when an exchange argument proves the choice is safe. This "
            "lesson runs interval scheduling, breaks it with a plausible wrong rule, and shows greedy coin "
            "change losing to dynamic programming on the same amount."
        ),
        "what": (
            "Greedy builds a solution one decision at a time, always taking the best immediate option, "
            "without backtracking. Correctness needs two properties: the greedy-choice property (some "
            "optimal solution contains the greedy choice) and optimal substructure (after the choice, "
            "the remainder is an independent subproblem). The code is usually a sort plus a single pass; "
            "the proof is the hard part."
        ),
        "why": (
            "When it applies, greedy is simple, fast and memory-light: O(n log n) dominated by sorting for "
            "interval scheduling, Huffman coding and Kruskal's MST. It is also the engine inside exact "
            "algorithms (Dijkstra, branch-and-bound bounds) and a common heuristic when a proof is absent "
            "- but then it is a heuristic, and a small counterexample can destroy it. Knowing which one "
            "you have is the interview point."
        ),
        "where": [
            "Interval/activity scheduling",
            "Huffman coding",
            "Minimum spanning trees: Kruskal and Prim",
            "Dijkstra's shortest path (greedy with a priority queue)",
            "Fractional knapsack",
            "Coin change in canonical currency systems",
        ],
        "how": [
            "Define the candidate set and the local selection rule.",
            "Prove the greedy-choice property with an exchange argument: swap the greedy choice into an optimal solution without making it worse.",
            "Check optimal substructure: after the choice, the rest is the same problem on the remainder.",
            "Sort if the rule depends on order (earliest finish, smallest weight, best ratio).",
            "Scan, keeping only choices that preserve feasibility.",
            "Attack the algorithm with small counterexamples before trusting it - brute force is the oracle.",
            "If no proof exists, treat it as a heuristic and keep the exact fallback.",
        ],
        "tradeoffs": [
            "Speed vs optimality: one pass is cheap, but without a proof you may silently lose the optimum.",
            "Sorting dominates at O(n log n); the scan is O(n).",
            "Proof effort: the exchange argument can take longer than the code.",
            "Tie-breaking can hide a wrong rule - test ties explicitly.",
            "Greedy inside search: good bounds prune, but an inadmissible bound can cut the optimum.",
            "Coin systems: greedy is optimal for many real currencies but not for arbitrary denominations.",
        ],
        "architecture": [
            "candidates -> selection rule -> feasibility check -> commit -> repeat",
            "proof: exchange argument (replace an optimal solution's first choice with the greedy one)",
            "oracle: brute force on small inputs to falsify the rule",
            "greedy as a subroutine: Dijkstra, MST, Huffman, bounds in branch-and-bound",
        ],
        "worked_example": (
            "Four meetings [(1,4), (0,2), (2,3), (3,5)]: sorting by earliest finish and taking every "
            "compatible one books [(0,2), (2,3), (3,5)] - three. Sorting by shortest duration books "
            "[(2,3), (3,5)] - two, because the one-hour meeting blocks two two-hour ones. The greedy "
            "rule was wrong, not the code. The exchange argument for earliest finish: let O be optimal "
            "and g the greedy first choice; O's first interval ends no earlier than g, so replacing it "
            "with g keeps O feasible and no shorter - repeat. For coins, [1, 3, 4] and amount 6: greedy "
            "takes 4+1+1 (three coins), the optimum is 3+3 (two). For [1, 5, 10] and 30 both give three "
            "- the system, not the algorithm, decides."
        ),
        "skeleton": """def schedule(intervals):
    # TODO: sort by finish, keep compatible intervals
    ...


def schedule_shortest(intervals):
    # TODO: the plausible but wrong rule
    ...


def greedy_coins(coins, amount):
    # TODO: largest coin first
    ...


def best_coins(coins, amount):
    # TODO: dynamic programming minimum
    ...

# TODO: print both schedules, both coin answers
""",
        "implementation": """def schedule(intervals):
    chosen, end = [], float("-inf")
    for start, stop in sorted(intervals, key=lambda pair: pair[1]):
        if start >= end:                 # compatible with the last choice
            chosen.append((start, stop))
            end = stop
    return chosen


def schedule_shortest(intervals):
    chosen, end = [], float("-inf")
    for start, stop in sorted(intervals, key=lambda pair: pair[1] - pair[0]):
        if start >= end:
            chosen.append((start, stop))
            end = stop
    return chosen


meetings = [(1, 4), (0, 2), (2, 3), (3, 5)]
print("earliest finish:", schedule(meetings))
print("count:", len(schedule(meetings)))
print("shortest first: ", schedule_shortest(meetings))
print("count:", len(schedule_shortest(meetings)))


def greedy_coins(coins, amount):
    used = []
    for coin in sorted(coins, reverse=True):
        while amount >= coin:
            amount -= coin
            used.append(coin)
    return used


def best_coins(coins, amount):
    best = [0] + [float("inf")] * amount
    for value in range(1, amount + 1):
        best[value] = min(
            (best[value - coin] + 1 for coin in coins if coin <= value),
            default=float("inf"),
        )
    return best[amount]


print("greedy [1,3,4] for 6: ", greedy_coins([1, 3, 4], 6))
print("optimal [1,3,4] for 6:", best_coins([1, 3, 4], 6))
print("greedy [1,5,10] for 30: ", greedy_coins([1, 5, 10], 30))
print("optimal [1,5,10] for 30:", best_coins([1, 5, 10], 30))""",
        "line_notes": [
            "Sorting by finish time is the greedy rule: the meeting that frees the room earliest leaves the most room.",
            "`start >= end` allows back-to-back meetings; strict `>` would reject touching intervals.",
            "`end = stop` commits the choice - greedy never revisits it.",
            "The shortest-first variant differs only in the sort key, which is enough to lose a meeting.",
            "`greedy_coins` takes the largest coin while it fits - the canonical greedy.",
            "`best_coins` is the DP oracle: best[value] = 1 + min over coins of best[value - coin].",
            "Comparing the two coin systems shows the algorithm's correctness depends on the denominations.",
        ],
        "expected_output": """earliest finish: [(0, 2), (2, 3), (3, 5)]
count: 3
shortest first:  [(2, 3), (3, 5)]
count: 2
greedy [1,3,4] for 6:  [4, 1, 1]
optimal [1,3,4] for 6: 2
greedy [1,5,10] for 30:  [10, 10, 10]
optimal [1,5,10] for 30: 3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A meeting-room allocator silently drops bookings: it sorts by start time and keeps a booking "
            "only if it starts after the previous one ends, so one long early meeting blocks several "
            "short later ones. Nothing crashes - the count is just lower. Diagnose by comparing against "
            "brute force on a handful of intervals: enumerate every compatible subset and find the true "
            "maximum; the gap is the counterexample, and the smallest one names the broken rule. Do not "
            "patch with tie-breaking or a retry. Replace the rule with earliest finish, write the "
            "exchange argument, and add the brute-force comparison as a property test for small random "
            "inputs. The same shape of bug appears in coin change: a currency where greedy is not "
            "canonical returns more coins than needed, and the DP oracle is the detector."
        ),
        "followups": [
            {
                "q": "Is greedy always faster and correct?",
                "a": "Faster, usually - a sort plus a pass - but correct only with a proof. General knapsack and arbitrary coin systems are counterexamples, and the shortest-first schedule above loses a meeting. Treat an unproven greedy as a heuristic and keep an oracle.",
            },
            {
                "q": "Sketch the exchange argument for interval scheduling.",
                "a": "Let O be an optimal set and g the interval with earliest finish. O's first interval f finishes at or after g. Replace f with g: g starts after the previous choice (none initially) and finishes earlier, so it conflicts with no more of O's remaining intervals. The result is still optimal, now containing g. Repeat on the remainder - by induction the greedy set is optimal.",
            },
            {
                "q": "Why does greedy work for fractional knapsack but fail for 0/1 knapsack?",
                "a": "Fractional knapsack can take part of an item, so value density orders everything exactly: taking the densest first never wastes capacity. With 0/1, taking a dense item may block a better combination - capacity 10, items (6, 6), (5, 5), (5, 5): greedy takes 6 then nothing (11 > 10), optimal is 10 from the two 5s.",
            },
            {
                "q": "How do you falsify a greedy rule cheaply?",
                "a": "Write the brute-force optimum for small inputs, generate random or exhaustive small cases, and diff. The first mismatch is the counterexample; shrink it by removing elements until it is minimal. That is faster and more convincing than staring at the proof.",
            },
            {
                "q": "Where is greedy used inside exact algorithms?",
                "a": "Dijkstra settles the nearest unsettled node (greedy with a priority queue), Kruskal takes the cheapest edge that does not cycle, Huffman merges the two lightest, and branch-and-bound uses a greedy solution as an upper bound. In each, the greedy step is justified by a specific proof, not by hope.",
            },
        ],
        "spoken_answer": (
            "Greedy makes the locally best choice and never looks back. That is correct only if the problem "
            "has the greedy-choice property - provable by an exchange argument - and optimal substructure. "
            "Interval scheduling by earliest finish is the clean example: any optimal solution can be "
            "swapped to start with the earliest-finishing interval without becoming worse. The same code "
            "with a shortest-interval rule books fewer meetings, which is the lesson: the rule needs the "
            "proof. Coin change shows the same split - greedy is optimal for [1,5,10] but gives three coins "
            "for 6 with [1,3,4] where two suffice. When I cannot prove the rule, I write a brute-force "
            "oracle, search small counterexamples, and treat greedy as a heuristic."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py stores interval scheduling under cs-greedy. What is the exchange argument in one line?",
                "a": "The earliest-finishing interval leaves at least as much room as any other, so swapping it into an optimal solution keeps the solution optimal - then induct on the remainder. The stored code sorts by `pair[1]` and commits with `end = stop`.",
            },
            {
                "q": "app/apply/policy.py `policy_for` takes the longest matching domain suffix. Why is that greedy choice safe?",
                "a": "Every matching domain is a suffix of the host on a dot boundary, so if two match, the shorter is a suffix of the longer - they are nested, not independent. The longest match is therefore the most specific policy and dominates the rest; sorting by length descending and taking the first match is correct, not heuristic.",
            },
            {
                "q": "app/recruitment/service.py sorts jobs before verification. Is that greedy optimal?",
                "a": "It is a budgeted heuristic: sort by (title match, verification level) and verify at most `options.verify_top`, then stop. It maximises nothing provably - a better global choice would need to know verification outcomes in advance - but it spends a scarce budget on the most promising candidates first, which is exactly what greedy heuristics are for.",
            },
            {
                "q": "app/recruitment/query.py `expand_role` picks the preference family with the largest token overlap. What kind of choice is that?",
                "a": "A greedy best-match: it scores each family once and keeps the maximum, with no attempt to consider combinations. It is cheap and explainable, and the comments are explicit that nothing is invented beyond token overlap and modifiers - a heuristic whose rule is documented rather than proven.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the schedule sort to earliest start and find "
            "a four-interval counterexample where it books fewer meetings; confirm with a brute-force "
            "maximum over all compatible subsets."
        ),
        "common_errors": [
            "Assuming a greedy rule is correct without a proof or an oracle",
            "Choosing the wrong sort key (start instead of finish, largest instead of best ratio)",
            "Ignoring ties and letting input order decide",
            "Assuming coin change is greedy for every currency",
            "Applying greedy to 0/1 knapsack",
            "Forgetting that a greedy heuristic inside a search needs an admissible bound",
        ],
        "modifications": [
            "Write a brute-force interval scheduler and compare on random small inputs.",
            "Add a Huffman coding example with heapq and decode a string.",
            "Implement fractional knapsack by value density and a 0/1 DP oracle.",
            "Replace the coin DP with a coin system where greedy is optimal and one where it is not.",
            "Make the schedule return the total busy time as well as the meetings."
        ],
        "challenge": (
            "Implement Huffman coding (build the tree with a heap, encode, decode), then prove by exchange "
            "that merging the two least frequent symbols is safe. Measure the encoded length against "
            "fixed-width encoding on a sample text."
        ),
        "interview": [
            {"q": "How do you prove a greedy algorithm correct?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Give a counterexample where greedy coin change fails.", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "Interval scheduling vs weighted interval scheduling - what changes?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-oop": {
        "depth": "full",
        "intro": (
            "In one sentence: OOP organises code around objects that own state and the methods that keep that state valid, with encapsulation, abstraction, inheritance and polymorphism as the mechanisms. This lesson builds a polymorphic shape hierarchy, an encapsulated account and a composed service, and shows where each principle earns its keep."
        ),
        "what": (
            "Object-oriented programming groups state with the behaviour allowed to touch it. Encapsulation "
            "hides representation behind a stable interface so invariants are enforced in one place; "
            "abstraction exposes intent rather than detail; inheritance reuses and subtypes; polymorphism "
            "lets a caller depend on an interface while implementations vary. Classes are one mechanism - "
            "dataclasses, protocols and plain functions also express these ideas."
        ),
        "why": (
            "The goal is managing change: a well-encapsulated object can change internally without breaking "
            "callers, and a polymorphic interface lets new implementations slot in without editing call "
            "sites. That is how the repo swaps job sources and ATS adapters. The failure modes are equally "
            "real: deep hierarchies couple everything to a fragile base, and an anemic class with public "
            "fields provides none of the promised protection."
        ),
        "where": [
            "Domain models and value objects (dataclasses)",
            "Strategy/adapter families: job sources, ATS platforms",
            "Service objects encapsulating a workflow",
            "Framework layers: SQLAlchemy models, FastAPI dependencies",
            "Resource-owning objects with context managers",
        ],
        "how": [
            "Encapsulation: keep state private, expose methods that preserve the invariant.",
            "Abstraction: declare an interface (ABC or Protocol) that names what callers need.",
            "Inheritance: a subclass reuses and specialises a base, and must remain substitutable.",
            "Polymorphism: the caller calls `shape.area()`; the concrete class decides what runs.",
            "Composition: an object holds collaborators instead of inheriting their behaviour.",
            "Liskov substitution: a subclass accepts the same inputs and honours the base's promises.",
            "SOLID is guidance: single responsibility, open/closed, substitution, small interfaces, dependency inversion - apply where coupling hurts.",
        ],
        "tradeoffs": [
            "Inheritance reuses code but couples the subclass to the base's implementation (the fragile base class problem).",
            "Composition is flexible and testable but adds wiring and indirection.",
            "Polymorphism removes type-switching at call sites but can hide control flow from a reader.",
            "Abstraction too early is worse than duplication: an interface with one implementation and no test double may be speculative.",
            "Dataclasses are concise but their generated __init__ bypasses invariants unless you add __post_init__ or properties.",
            "Frozen value objects are safe to share and hash but awkward when something legitimately mutates.",
            "OOP vs functional: use objects when state and invariants travel together, functions when the data is plain.",
        ],
        "architecture": [
            "interface (ABC/Protocol) -> concrete implementations -> caller depends on the interface",
            "object: identity + encapsulated state + methods",
            "inheritance: base -> subclass (is-a, substitutable)",
            "composition: owner -> collaborator (has-a, injectable)",
            "value object: immutable data + equality (dataclass frozen)",
            "entity: identity + lifecycle (SQLAlchemy model)",
        ],
        "worked_example": (
            "`Shape` declares the abstract `area` and a concrete `describe` that calls it - the template "
            "method. Rectangle and Circle implement area, so `[shape.area() for shape in shapes]` returns "
            "[12, 12.57] without any isinstance check, and every element satisfies `isinstance(shape, "
            "Shape)`: substitutability in practice. Instantiating Shape raises TypeError because the "
            "abstract method is unimplemented. BankAccount keeps `_balance` private and rejects a "
            "negative deposit in the method, so the invariant holds no matter who calls it. Service holds "
            "a Logger instead of inheriting one: composition makes the logger replaceable, and the output "
            "is ['work done']."
        ),
        "skeleton": """from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self):
        ...


class Rectangle(Shape):
    # TODO: store width/height, implement area
    ...


class Circle(Shape):
    # TODO: store radius, implement area
    ...


class BankAccount:
    # TODO: private balance, property, deposit that rejects invalid amounts
    ...


class Logger:
    # TODO: collect lines
    ...


class Service:
    # TODO: take a logger (composition), use it
    ...

# TODO: print areas, substitutability, the rejected deposit and the log
""",
        "implementation": """from abc import ABC, abstractmethod
from dataclasses import dataclass, field


class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        ...

    def describe(self) -> str:
        return f"{type(self).__name__}: {self.area()}"


@dataclass(frozen=True)
class Rectangle(Shape):
    width: float
    height: float

    def area(self) -> float:
        return self.width * self.height


@dataclass(frozen=True)
class Circle(Shape):
    radius: float

    def area(self) -> float:
        return round(3.14159 * self.radius ** 2, 2)


shapes = [Rectangle(3, 4), Circle(2)]
print([shape.area() for shape in shapes])
print([shape.describe() for shape in shapes])
print("total:", round(sum(shape.area() for shape in shapes), 2))
print("all substitutable:", all(isinstance(shape, Shape) for shape in shapes))

try:
    Shape()
except TypeError:
    print("Shape is abstract: TypeError")


class BankAccount:
    def __init__(self) -> None:
        self._balance = 0                # encapsulated: only these methods touch it

    @property
    def balance(self) -> int:
        return self._balance

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount


account = BankAccount()
account.deposit(50)
try:
    account.deposit(-10)
except ValueError as exc:
    print("rejected:", exc)
print("balance:", account.balance)


@dataclass
class Logger:
    lines: list[str] = field(default_factory=list)

    def log(self, message: str) -> None:
        self.lines.append(message)


class Service:
    def __init__(self, logger: Logger) -> None:
        self.logger = logger             # composition: Service has-a Logger

    def work(self) -> None:
        self.logger.log("work done")


logger = Logger()
Service(logger).work()
print("log:", logger.lines)""",
        "line_notes": [
            "`@abstractmethod` with no body makes Shape unimplementable - the contract, not a helper.",
            "`describe` is concrete and calls the abstract `area`: the template method pattern in three lines.",
            "`frozen=True` makes the value objects immutable and hashable, so sharing them is safe.",
            "The list comprehension is polymorphism: no type checks, each object answers for itself.",
            "`isinstance(shape, Shape)` holds for both subclasses - the substitutability check.",
            "`_balance` is convention-private, and `deposit` is the only mutator, so the invariant is enforced in one place.",
            "`Service.__init__` takes the Logger instead of inheriting it: dependency injection through composition.",
        ],
        "expected_output": """[12, 12.57]
['Rectangle: 12', 'Circle: 12.57']
total: 24.57
all substitutable: True
Shape is abstract: TypeError
rejected: deposit must be positive
balance: 50
log: ['work done']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A new adapter subclass ships, and one caller starts crashing with AttributeError far from the "
            "adapter: the subclass overrode `fetch` but skipped `super().__init__`, so `self.http` never "
            "exists. Diagnose by tracing the attribute to the object and checking `isinstance` and the "
            "base's invariants - the bug is a broken contract, not a bad line. The durable fix is to make "
            "the contract explicit (an abstract method, required attributes in the base __init__) and to "
            "run the same contract test against every subclass. A second classic: `balance = 0` defined at "
            "class level instead of in __init__, so every instance shares one counter - the symptom is "
            "two accounts showing the same value. Fix by assigning instance attributes in __init__, and "
            "prefer a test that creates two instances and asserts independence."
        ),
        "followups": [
            {
                "q": "Does OOP mean using classes everywhere?",
                "a": "No - that is the misconception. OOP is a design approach around objects and invariants; a class with only static methods is a namespace, and plain functions over dataclasses are often clearer. The four principles can be expressed with protocols, dataclasses or modules - classes are just the most common mechanism.",
            },
            {
                "q": "Inheritance or composition?",
                "a": "Composition by default: a service that holds a logger can swap it, test it and avoid inheriting its internals. Inherit when the subtype genuinely is substitutable for the base and you want the caller to treat both the same - a Rectangle is not always a Square when setters exist, which is the classic LSP trap.",
            },
            {
                "q": "What does the Liskov substitution principle require concretely?",
                "a": "A subclass must accept the same inputs (no stricter preconditions), deliver at least what the base promises (no weaker postconditions), preserve invariants, and not raise surprises the base did not declare. If a caller written against the base breaks on the subclass, the hierarchy is wrong - that is an is-a failure, not a coding style issue.",
            },
            {
                "q": "Why is encapsulation more than an underscore prefix?",
                "a": "The underscore is a convention Python does not enforce. Encapsulation is the design guarantee that the state is only changed through paths that preserve the invariant - properties, validated methods, frozen dataclasses. If anything can assign `account._balance = -5`, the invariant is documentation, not a guarantee.",
            },
            {
                "q": "When is a dataclass the right tool?",
                "a": "When the type is mostly data with structural equality and little invariant-guarding behaviour. Use frozen=True for value objects, field(default_factory=...) for mutable containers, and __post_init__ or a property when validation is needed. Once behaviour and hidden state dominate, a hand-written class is clearer than fighting the generated methods.",
            },
        ],
        "spoken_answer": (
            "OOP is about keeping state and the behaviour that protects it together. Encapsulation makes an "
            "invariant enforceable in one place; abstraction names what callers need; inheritance reuses and "
            "subtypes; polymorphism lets a caller depend on the interface while implementations vary. The "
            "principles are means, not rules: composition is the default because inheritance couples you to "
            "a base class, and SOLID is guidance to apply where the coupling actually hurts. A subclass must "
            "be substitutable - same contract, no surprise exceptions. I judge a design by whether a change "
            "stays local: a new job source should be one new class, not edits scattered through if-chains. "
            "That is the real benefit, and it is testable."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py defines SourceAdapter and app/discovery/feeds.py has seven subclasses. Which principles are at work?",
                "a": "Polymorphism: every subclass overrides `fetch` and the caller treats them as SourceAdapter. Template method: the base __init__ builds the HttpClient and `collect` dedupes by url hash while subclasses only fetch. Composition: an adapter has-a HttpClient (injected), rather than inheriting HTTP behaviour. That is the whole toolkit on real code.",
            },
            {
                "q": "app/discovery/base.py HttpClient is a context manager. What does that encapsulate?",
                "a": "It owns the httpx client, the throttle timestamp and the robots.txt cache, and hides them behind get/get_json/post_json. `__enter__`/`__exit__` guarantee `close()` runs, so connection cleanup cannot be forgotten. Callers never touch the underlying client - the invariant (one client, throttled, robots-respecting) is enforced in one class.",
            },
            {
                "q": "app/apply/policy.py AutomationDecision is a dataclass with a default field. Why a value object instead of returning a tuple?",
                "a": "The decision is (workflow, can_submit, reason, policy, requires_approval) - a tuple would be order-dependent and unreadable at the call site. The dataclass names each field, gives a default for the common case, and can gain behaviour later. `decide_workflow` centralises the policy logic so callers cannot re-derive it differently.",
            },
            {
                "q": "app/coach/evaluation.py Evaluation uses dataclass defaults and as_dict. What design does that represent?",
                "a": "A data-carrying object with per-instance mutable containers via `field(default_factory=list)` and an explicit serialisation boundary in `as_dict`. It is not an anemic record in a bad sense: the fields are the evaluation result, and as_dict is the contract with the API layer. app/db/models.py does the same for persistence, inheriting Base and TimestampMixin for shared columns.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a Triangle shape and a withdraw method that "
            "rejects overdrafts. Finally make Square a Rectangle subclass with setters and write the test "
            "that breaks substitutability."
        ),
        "common_errors": [
            "Mutable class attributes shared across instances",
            "Inheriting from a concrete class just to reuse a method",
            "Breaking Liskov substitution with stricter preconditions or surprise exceptions",
            "Exposing public fields that let invariants be violated",
            "God classes mixing domain, persistence and presentation",
            "Deep hierarchies where composition would be one collaborator",
        ],
        "modifications": [
            "Replace Shape's ABC with a typing.Protocol and check that the list still type-checks conceptually.",
            "Add __post_init__ validation to Rectangle so negative dimensions raise.",
            "Make BankAccount support withdraw with the same invariant style.",
            "Add a FileLogger subclass and swap it into Service without changing Service.",
            "Turn the Evaluation dataclass into a frozen one and see what breaks."
        ],
        "challenge": (
            "Refactor a small god class - for example a job pipeline step that fetches, parses, scores and "
            "persists - into collaborating objects with one reason to change each, and write the contract "
            "tests that would have caught the shared-class-attribute bug."
        ),
        "interview": [
            {"q": "Explain the four OOP principles with an example from your code.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Inheritance vs composition - how do you decide?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is LSP and can you give a violation?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-os-processes": {
        "depth": "full",
        "intro": (
            "In one sentence: a process owns an address space and threads share it, so processes isolate and threads coordinate cheaply. This lesson demonstrates the sharing with real threads, simulates the isolation boundary with a deep copy, and shows why crossing it costs serialisation."
        ),
        "what": (
            "A process is a running program with its own virtual address space, file descriptors, security "
            "context and at least one thread. A thread is an execution stream inside that process: it "
            "shares the heap, globals and open files with its siblings, but has its own stack, registers "
            "and program counter. The OS scheduler interleaves both, and context switches save and restore "
            "the machine state. Processes talk through IPC (pipes, sockets, shared memory), threads talk "
            "through shared memory - with locks when they mutate it."
        ),
        "why": (
            "The choice shapes correctness and performance. Processes give crash containment, memory "
            "isolation and real CPU parallelism; threads are cheaper to create and avoid serialisation, "
            "but any shared mutation needs synchronisation and a bug in one thread can corrupt the whole "
            "process. In CPython the GIL also means threads do not parallelise CPU-bound work. Knowing "
            "the trade-off is what lets you put a code runner in a subprocess, a dev server in a thread, "
            "and a browser in its own process."
        ),
        "where": [
            "Web servers: workers/processes vs threads/async tasks",
            "Running a dev server in the background of a demo or test",
            "Sandboxed code execution and timeouts",
            "Browser automation (the browser is a separate process)",
            "Background jobs, worker pools and queues",
            "Databases and connection pools",
        ],
        "how": [
            "A process starts with its own address space; fork/spawn creates another, and copy-on-write keeps it cheap until a page is written.",
            "Threads are created inside a process and share its heap, globals and file descriptors.",
            "The scheduler switches execution: save registers and stack, restore the other's, with cache and TLB side effects.",
            "Shared mutable state needs synchronisation (locks, queues) or immutability.",
            "IPC moves bytes across the boundary: pipe/socket or shared memory; structured data must be serialised (pickle/JSON) and deserialised.",
            "Isolation bounds failure: a crashed or hung child can be killed without taking the parent down.",
            "In CPython the GIL serialises bytecode execution, so threads help I/O-bound work and processes help CPU-bound work.",
        ],
        "tradeoffs": [
            "Isolation vs coordination: processes are safer but every shared datum pays IPC; threads coordinate for free but race.",
            "Startup and memory: a process duplicates the interpreter/address space; a thread costs a stack.",
            "Crash containment: a child process dying is an event; a thread dying can corrupt the process.",
            "Context switches cost registers plus cache/TLB pollution - batching and async reduce them.",
            "The GIL blocks CPU parallelism for threads but not processes.",
            "Threads + async: async scales I/O on one thread, but one blocking call stalls the loop; threads run blocking code but multiply stacks and races.",
        ],
        "architecture": [
            "process: virtual address space + file descriptors + security context + threads",
            "thread: stack + registers + program counter, sharing the process heap",
            "scheduler: time-slices runnable threads/processes on cores",
            "IPC: pipe/socket/shared memory + serialisation boundary",
            "synchronisation: lock, semaphore, condition, queue, atomics",
            "isolation boundary: a crash or memory bug stays in its process",
        ],
        "worked_example": (
            "Three threads append their names to one list and all report the same `os.getpid()` - they share "
            "both the heap and the process identity. A `copy.deepcopy` of that list stands in for another "
            "process's address space: appending 'child-only' there leaves the parent's list untouched, "
            "which is exactly what process isolation guarantees. Crossing the boundary needs bytes: "
            "`pickle.dumps`/`loads` round-trips the payload to an equal dict, but the deserialised object "
            "is not the original (`is` is False) - that is the serialisation cost and why shared memory "
            "exists as a escape hatch."
        ),
        "skeleton": """import threading


shared = []


def worker(name):
    # TODO: append the name, record the pid
    ...


# TODO: run three threads, join them, print the shared list and pid equality

# TODO: deep-copy the list and show the child's mutation is invisible

# TODO: pickle a payload, show round-trip equality but not identity
""",
        "implementation": """import copy
import os
import pickle
import threading

main_pid = os.getpid()
seen_pids = []
shared = []


def worker(name):
    seen_pids.append(os.getpid())         # threads share one process
    shared.append(name)


threads = [threading.Thread(target=worker, args=(f"thread-{i}",)) for i in range(3)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

print("threads share memory:", sorted(shared))
print("all in one process:", all(pid == main_pid for pid in seen_pids))

child_memory = copy.deepcopy(shared)      # a process would start from a copy
child_memory.append("child-only")
print("parent view:", sorted(shared))
print("child view: ", sorted(child_memory))

payload = {"jobs": list(range(5))}
wire = pickle.dumps(payload)              # crossing a process boundary needs bytes
print("serialised to bytes:", isinstance(wire, bytes))
print("round trip equal:", pickle.loads(wire) == payload)
print("same object after round trip:", pickle.loads(wire) is payload)""",
        "line_notes": [
            "`os.getpid()` is per process: every thread records the same value, which is the sharing proof.",
            "`shared.append` from three threads is visible to all of them - one heap, no serialisation.",
            "`copy.deepcopy` models the isolation boundary: the child gets its own object graph.",
            "The parent list is unchanged after the child appends - isolation in one line.",
            "`pickle.dumps` turns the dict into bytes: the only thing that can cross a process boundary.",
            "The round-trip dict is equal but not identical - serialisation copies, it cannot preserve identity.",
        ],
        "expected_output": """threads share memory: ['thread-0', 'thread-1', 'thread-2']
all in one process: True
parent view: ['thread-0', 'thread-1', 'thread-2']
child view:  ['child-only', 'thread-0', 'thread-1', 'thread-2']
serialised to bytes: True
round trip equal: True
same object after round trip: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An API endpoint that runs a heavy report in a thread makes every other request slow, and a "
            "second complaint is that a runaway report cannot be cancelled. The thread holds the GIL for "
            "CPU work and shares the server's memory, so there is no safe way to stop it - Python cannot "
            "kill a thread. Diagnose with faulthandler.dump_traceback or py-spy: all workers are in the "
            "same process and the report thread is burning CPU. Fix by moving the work to a process pool "
            "or a queue-backed worker process: the OS can terminate a process, the GIL stops blocking the "
            "API, and a crash cannot corrupt the server. Keep the thread only for I/O that releases the "
            "GIL. A second classic: `subprocess.run(..., timeout=...)` kills the direct child but leaves "
            "grandchildren running - use a process group (start_new_session=True) and kill the group."
        ),
        "followups": [
            {
                "q": "Are threads always faster than processes?",
                "a": "No - that is the misconception. Threads are cheaper to create and share memory without serialisation, but in CPython the GIL blocks CPU parallelism, races can corrupt correctness, and one thread's crash can take the process down. Processes pay startup and IPC but run truly parallel and isolate failures.",
            },
            {
                "q": "When do you choose a process over a thread?",
                "a": "CPU-bound work (to escape the GIL), untrusted or crash-prone code (isolation and a killable timeout), and cases needing per-worker memory isolation. Choose threads for I/O-bound work that benefits from sharing one address space, or async when the I/O is non-blocking.",
            },
            {
                "q": "What is the real cost of IPC?",
                "a": "Serialising and deserialising (pickle/JSON), copying through kernel buffers, context switches between the processes, and the latency of the pipe or socket. Shared memory avoids the copy but reintroduces synchronisation problems. That is why process boundaries are placed at coarse granularity, not per object.",
            },
            {
                "q": "What does a context switch cost?",
                "a": "Saving and restoring registers and the stack pointer, switching address space for processes (TLB effects), and polluting CPU caches. The direct cost is microseconds; the indirect cache cost is often larger. Async and batching reduce the number of switches.",
            },
            {
                "q": "What exactly does the GIL change?",
                "a": "In CPython, only one thread executes Python bytecode at a time, so CPU-bound threads do not scale with cores - processes do. I/O releases the GIL, so threads still help network and disk waits. It does not make compound operations atomic: races still happen, which is why locks are needed.",
            },
        ],
        "spoken_answer": (
            "A process is an isolated execution environment: its own address space, file descriptors and at "
            "least one thread. Threads live inside it and share the heap, which makes coordination cheap but "
            "mutation racy. The choice is isolation versus coordination: a process boundary costs "
            "serialisation and startup but survives crashes and runs in parallel; a thread shares for free "
            "but needs locks and cannot be killed safely. In CPython the GIL means threads help I/O, not CPU. "
            "In this repo the dev server runs in a thread because it shares the process with the demo client, "
            "while submitted code runs in a subprocess because it must be timeout-killed and must not corrupt "
            "the API. I place the boundary where the failure or the CPU cost is, not around every object."
        ),
        "project_drill": [
            {
                "q": "app/server.py ServerThread runs uvicorn in a thread. Why is that safe and convenient here?",
                "a": "The server and the client live in one process, so the CLI can poll /health and shut it down without IPC. `start` polls `self.server.started` and the health endpoint; `stop` sets `should_exit` and joins. It is a daemon thread, so it cannot keep the process alive. The shared `uvicorn.Server` object is the coordination point - a deliberate, small shared state.",
            },
            {
                "q": "app/coach/coding.py runs submissions in a subprocess. Why not a thread?",
                "a": "Untrusted code must be bounded: a subprocess gets a timeout (`PYTHON_TIMEOUT`), a scratch environment, and can be terminated by the OS. A thread shares memory with the API, cannot be killed safely, and a crash could take the server down. The Java path goes further with `-Xmx256m` and a per-run classpath. This is process isolation doing real work, not theory.",
            },
            {
                "q": "app/cli.py starts the API with ServerThread for the demo. What does that buy?",
                "a": "One command runs the server and the client against it: the CLI imports ServerThread, starts it, calls the endpoints over HTTP on localhost, and stops it. No child-process management, no orphan server, and the same code path as the tests. The trade-off is shared memory and the GIL - fine because the main thread mostly waits on I/O.",
            },
            {
                "q": "app/apply/adapters/generic_form.py launches Chromium through Playwright. Where is the process boundary?",
                "a": "The Python process launches the browser binary as a separate process and talks to it over a pipe - the browser renders the page, Python sends commands and reads replies. That is why a browser crash is recoverable (`browser.close()` in the finally block) and why the automation cannot corrupt the API's memory. The adapter is the IPC client, not the browser.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then replace the deep copy with a plain alias and show "
            "the parent view changing; explain which line models the process boundary and why an alias "
            "models a thread instead."
        ),
        "common_errors": [
            "Assuming shared memory makes threads safe without locks",
            "Using threads for CPU-bound work and blaming the machine for no speedup",
            "Using a process per item and drowning in startup and IPC costs",
            "Forgetting that a thread cannot be killed safely",
            "Leaving child processes or grandchildren running after a timeout",
            "Serialising huge objects across a process boundary on every call",
        ],
        "modifications": [
            "Run the worker in a ThreadPoolExecutor and compare the shared list.",
            "Use multiprocessing with a Queue and observe the pickling in both directions.",
            "Time a CPU-bound loop on threads vs processes (report the shape, not a fixed number).",
            "Use shared memory for a large payload and explain when it is worth the synchronisation.",
            "Read app/server.py and app/coach/coding.py and classify each boundary as thread or process."
        ],
        "challenge": (
            "Build a small worker pool: processes consume tasks from a queue, return results, and a timeout "
            "kills a stuck worker. Explain where the serialisation happens and why a thread pool cannot "
            "enforce the same timeout."
        ),
        "interview": [
            {"q": "Process vs thread - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does the GIL mean for multithreading?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does IPC work and what does it cost?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
        ],
    },
}
