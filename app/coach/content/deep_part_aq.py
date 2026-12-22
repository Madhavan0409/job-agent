"""Deep blueprints for DSA and CS-fundamentals topics (batch AQ).

Each blueprint is merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when this
module is imported, so this file imports nothing from the app at import time.
The implementations are stdlib-only and their stored expected output was
captured from an actual run.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "dsa-recursion-backtracking": {
        "depth": "full",
        "intro": (
            "In one sentence: recursion solves a smaller copy of the problem and trusts the "
            "result, and backtracking is recursion over choices where each choice is undone "
            "before the next one. This lesson shows the call stack, the choose-explore-unchoose "
            "cycle, pruning, and the bug where a recursive result is silently thrown away."
        ),
        "what": (
            "A recursive function calls itself on a smaller input, with a base case that stops "
            "the descent and a step that guarantees progress toward it. Backtracking is "
            "recursion over a decision tree: at each level you choose a value, explore that "
            "branch, then unchoose so the next branch starts from the same state. The call "
            "stack is the data structure that stores the pending work."
        ),
        "why": (
            "Many structures are recursive - trees, nested lists, parsers - and a recursive "
            "solution mirrors their shape. Backtracking reuses one mutable path buffer instead "
            "of copying the state at every branch, keeping memory at O(depth) plus the output. "
            "Pruning infeasible branches early is what turns an exponential search into "
            "something usable on real inputs."
        ),
        "where": [
            "Generating combinations and permutations",
            "Sudoku, N-Queens and puzzle solvers",
            "Parsing nested expressions and JSON-like data",
            "Tree traversals and dependency ordering",
            "Flattening nested lists from a document",
        ],
        "how": [
            "Write the base case first: what is the smallest input, and what does it return?",
            "Prove progress: every recursive call gets a strictly smaller problem (shorter list, smaller target, deeper index).",
            "Backtracking shape: choose (append), explore (recurse), unchoose (pop) - and the pop must run even when the branch fails.",
            "Record a copy of the path at a solution, never the live path itself.",
            "Prune before recursing: with sorted candidates, `value > remaining` means every later value is worse.",
            "Test the empty input and the deepest input; deep recursion ends in RecursionError, not a wrong answer.",
        ],
        "tradeoffs": [
            "Clarity vs depth: recursion reads like the definition, but Python's default recursion limit is about 1000 frames.",
            "Mutating one path vs copying at every branch: mutation is O(1) per choice but one missing undo corrupts every later branch; copying is safe but costs O(depth) per node.",
            "Pruning costs a check per branch and saves whole subtrees; it is only worth it when the check is cheap and the cut is large.",
            "Iterative stacks avoid the recursion limit but move the state bookkeeping into your code.",
            "The worst case stays exponential for subsets and permutations; pruning improves constants and typical cases, not the bound.",
        ],
        "architecture": [
            "call stack: one frame per level holding locals (start, remaining, path reference)",
            "decision tree: each node is a partial path, each edge is a choice",
            "choose -> explore -> unchoose: the invariant is that path is restored after every call",
            "pruning: a constraint checked before the recursive call removes a whole subtree",
            "output: a copy of path at every leaf that satisfies the goal",
        ],
        "worked_example": (
            "In the code, combinations([2, 3, 6, 7], 7) records [[2, 2, 3], [7]] and counts "
            "10 calls. Without the prune it records the same answer but makes 28 calls: the "
            "extra 18 walk branches whose remaining target is already negative, because the "
            "loop no longer breaks. The second pair of lines shows the aliasing half of the "
            "story: flatten recurses and extends the parent with the child's list, while "
            "flatten_bug calls the child and discards its return value, so [1, [2, [3, 4]], 5] "
            "becomes [1, 5]."
        ),
        "skeleton": """def combinations(candidates, target):
    out, path = [], []

    def walk(start, remaining):
        # TODO: base case for remaining == 0 and remaining < 0
        # TODO: loop from start, prune when value > remaining
        # TODO: choose, recurse with the same index, unchoose
        ...

    walk(0, target)
    return out


def flatten(items):
    # TODO: recurse into lists and extend the parent result
    ...
""",
        "implementation": """def combinations(candidates, target, prune=True):
    out, path = [], []
    calls = 0

    def walk(start, remaining):
        nonlocal calls
        calls += 1
        if remaining == 0:
            out.append(list(path))
            return
        if remaining < 0:
            return
        for index in range(start, len(candidates)):
            value = candidates[index]
            if prune and value > remaining:
                break
            path.append(value)            # choose
            walk(index, remaining - value)  # explore (index: reuse allowed)
            path.pop()                    # unchoose

    walk(0, target)
    return out, calls


def flatten(items):
    out = []
    for item in items:
        if isinstance(item, list):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out


def flatten_bug(items):
    out = []
    for item in items:
        if isinstance(item, list):
            flatten_bug(item)          # result thrown away
        else:
            out.append(item)
    return out


print("combinations:", combinations([2, 3, 6, 7], 7))
print("without prune:", combinations([2, 3, 6, 7], 7, prune=False))
print("flatten:", flatten([1, [2, [3, 4]], 5]))
print("flatten bug:", flatten_bug([1, [2, [3, 4]], 5]))
""",
        "line_notes": [
            "`nonlocal calls` is needed because the integer is rebound, not mutated - only the enclosing frame owns it.",
            "`walk(index, remaining - value)` keeps the same index because a candidate may be reused; `index + 1` would give combinations without repetition.",
            "`path.pop()` is the unchoose step. If it is skipped, later branches see the previous branch's values.",
            "`if prune and value > remaining: break` is only valid when candidates are sorted ascending, as they are in this lesson.",
            "`out.append(list(path))` snapshots the path; appending `path` would store a reference that later pops empty.",
            "`flatten` extends the parent with the child's returned list - the result of recursion must be used, not just called.",
        ],
        "expected_output": """combinations: ([[2, 2, 3], [7]], 10)
without prune: ([[2, 2, 3], [7]], 28)
flatten: [1, 2, 3, 4, 5]
flatten bug: [1, 5]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A student's flatten returns [1, 5] for [1, [2, [3, 4]], 5]. Reproduce it first, then "
            "print the child's return value and the parent's out before the recursive call: the "
            "child returns [2, 3, 4] but the parent never extends it. The cause is calling "
            "flatten(item) for a side effect when the function is pure - its result is a new "
            "list that gets discarded. Fix: out.extend(flatten(item)). The second classic in "
            "this lesson: combinations returns duplicate paths or stale values. Print path at "
            "each leaf; if the same list object is recorded twice the fix is list(path), and if "
            "values from a previous branch appear, a path.pop() is missing on some branch. "
            "Change one thing at a time and re-run the same input."
        ),
        "followups": [
            {
                "q": "Why does a recursive function need both a base case and progress toward it?",
                "a": "The base case stops the descent; progress guarantees the base case is reached. Without progress - or with a branch that can skip the base case - the stack grows until RecursionError, or the process crashes in a language without the check.",
            },
            {
                "q": "Why is backtracking more than brute force?",
                "a": "It enumerates the same decision tree in the worst case, but it prunes subtrees that cannot satisfy the constraints and reuses one path buffer. In practice that is the difference between N-Queens finishing and not.",
            },
            {
                "q": "Why record list(path) instead of path?",
                "a": "path is one object that keeps mutating. Storing a reference means every recorded solution ends up empty after the pops, or all entries identical. A copy snapshots the state at that leaf, O(length) per solution.",
            },
            {
                "q": "How do you avoid duplicate results in permutations or subsets with repeated values?",
                "a": "Sort first, then at the same tree level skip a value equal to its left sibling - duplicates always come from equal choices at the same depth, not from different depths.",
            },
            {
                "q": "When would you convert the recursion to an explicit stack?",
                "a": "When depth is data-dependent and can exceed the recursion limit (a deeply nested list, a long chain), when you need to pause and resume the traversal, or when profiling shows frame overhead matters. The iterative version keeps the same choose/unchoose invariant with an explicit list.",
            },
        ],
        "spoken_answer": (
            "Recursion solves a smaller instance and trusts the result, with a base case and a "
            "step that makes progress. Backtracking is recursion over a decision tree: choose a "
            "value, explore, unchoose, and prune branches that cannot satisfy the constraints. "
            "The invariant is that the shared path is restored after every call, and the two "
            "classic bugs are exactly its violations: a missing pop and a recorded reference "
            "instead of a copy. I use the recursive form for clarity and move to an explicit "
            "stack when depth is data-dependent. In this repo the prerequisite ordering in "
            "app/coach/prep.py is the same pattern with a seen set instead of a path."
        ),
        "project_drill": [
            {
                "q": "In app/coach/prep.py, _prereq_order marks a topic seen before recursing into its prerequisites. Why there and not after?",
                "a": "Marking before the recursive calls is what makes a cycle terminate: a prerequisite that points back to a topic on the current path is already seen, so visit returns instead of overflowing. It also makes a diamond (two topics sharing a prerequisite) visit the shared node once. The post-order append then puts every prerequisite before the topic that needs it.",
            },
            {
                "q": "app/coach/content/__init__.py validate() uses visit() with two sets, visiting and visited. Why two instead of one?",
                "a": "visiting is the current recursion stack - hitting a node there is a cycle. visited is finished work - hitting a node there is a harmless diamond. With a single set, every shared prerequisite would be reported as a cycle, and with no sets a real cycle would recurse forever.",
            },
            {
                "q": "The combination-sum exercise in app/coach/content/coding.py recurses with walk(index, ...) and then path.pop(). Why the same index and why the pop?",
                "a": "The same index allows reusing a candidate (2 + 2 + 3), while index + 1 would forbid repeats. The pop restores the path before the next candidate is tried - without it, every later combination would carry values from earlier branches.",
            },
            {
                "q": "That same solution breaks out of the loop when value > remaining, but never sorts candidates first. Is that a bug?",
                "a": "Yes, for unsorted input. The break is only safe when candidates ascend: with [3, 2] and target 5, the walk that has chosen 3 needs 2 more, sees 3 > 2 and breaks - never reaching the 2 later in the list - so [3, 2] is missed. The shipped cases are all sorted, so the tests pass. Fix: sort candidates before walk, or use continue instead of break.",
            },
            {
                "q": "The flatten exercise (py-flatten) recurses and its notes mention an iterative stack. When does the stack version win?",
                "a": "For very deep nesting: each recursive level is a Python frame, and around a thousand levels raises RecursionError. An explicit stack stores the pending lists on the heap, so it is limited by memory, not by the interpreter's frame limit. The recursive version is shorter and O(n) time either way.",
            },
        ],
        "exercise": (
            "Small step: run it unchanged. Then flip prune=False and explain the call counts. "
            "Finally delete path.pop(), run it, and describe exactly what goes wrong before fixing it."
        ),
        "common_errors": [
            "Missing base case, or a branch that never shrinks the input",
            "Forgetting the unchoose step",
            "Appending the live path instead of a copy",
            "Pruning on unsorted input",
            "Assuming recursion is O(1) space - the stack is O(depth)",
        ],
        "modifications": [
            "Handle duplicate candidates so each combination appears once.",
            "Return the maximum recursion depth reached as well as the results.",
            "Rewrite flatten with an explicit stack and compare readability.",
            "Memoise a recursive function and show which calls disappear.",
        ],
        "challenge": (
            "Generate every unique permutation of a list with duplicates and count the calls with "
            "and without the sibling-skip prune. Prove the skip is correct by showing where "
            "duplicates come from in the decision tree."
        ),
        "interview": [
            {"q": "N-Queens - where do you prune?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Permutations with duplicates - how do you avoid repeats?", "company": "Cognizant", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-strings": {
        "depth": "full",
        "intro": (
            "In one sentence: a string is an indexed sequence, and most string interview problems "
            "are two pointers, a read/write compaction or a split-and-rejoin. This lesson runs all "
            "three and shows why len(s) is not the number of characters a user sees."
        ),
        "what": (
            "A character sequence with indexing and slicing. In Python, Java and C# strings are "
            "immutable, so every edit builds a new string. Many problems reduce to two pointers "
            "(symmetry or filtering) or a small state machine."
        ),
        "why": (
            "Text is everywhere and the naive nested approach is O(n^2). Two pointers exploit "
            "symmetry (palindrome) or monotonicity (window) for O(n). Knowing what a 'character' "
            "means - code point, grapheme, byte - prevents off-by-one and matching bugs."
        ),
        "where": [
            "Log parsing and validation",
            "User input validation and normalisation",
            "Search and matching (skills, names, error codes)",
            "Tokenising and reversing words",
            "Unicode-safe URL and form handling",
        ],
        "how": [
            "Palindrome: left = 0, right = n - 1; skip non-alphanumeric on both sides; compare lowercased; move inward.",
            "Compaction: one read pointer scans, one write pointer advances only when the item is kept; truncate at the end.",
            "Reverse words: split on whitespace (which collapses runs), reverse the list, join with a single space.",
            "Normalise deliberately: case and whitespace are decisions, not accidents.",
            "Remember the layers: bytes, code points (len), grapheme clusters (what a user sees).",
        ],
        "tradeoffs": [
            "Immutability: repeated concatenation copies, so build a list and join once.",
            "Two pointers are O(1) space, but a reversed copy is simpler to read for a one-off.",
            "Slicing s[::-1] is clear but allocates a second string.",
            "Regex is concise and can be slow or catastrophic on adversarial input; a manual scan is linear and explicit.",
            "Normalising changes meaning (case folding, stripping accents) - only normalise when the comparison needs it.",
            "Python indexes by code point: fast, but not grapheme-safe for emoji or combined accents.",
        ],
        "architecture": [
            "input text -> normalise (case, whitespace, unicode form) -> algorithm -> output",
            "two ends: left/right indices for symmetry checks",
            "read/write: read scans, write keeps - in place for a list of characters",
            "split -> transform -> join when the unit is a word, not a character",
        ],
        "worked_example": (
            "The four phrases show the normalisation story: 'A man, a plan, a canal: Panama' and "
            "'No lemon, no melon' are True only because punctuation, spaces and case are "
            "skipped; 'abca' matches the outer a's and fails on b vs c. compact([0, 1, 0, 2, 3, 0]) "
            "returns [1, 2, 3] with the write pointer at 3 before the truncation. reverse_words "
            "collapses the double spaces and returns 'fox brown quick the'. The last lines show "
            "that a composed e-acute is len 1 and 2 UTF-8 bytes, while e plus a combining accent "
            "is len 2 and 3 bytes - equal to a human, unequal to ==."
        ),
        "skeleton": """def is_palindrome(text):
    # TODO: two pointers, skip non-alphanumeric, compare lowercase
    ...


def compact(values, keep):
    # TODO: read pointer scans, write pointer keeps, then truncate
    ...


print(is_palindrome("A man, a plan, a canal: Panama"))
print(compact([0, 1, 0, 2, 3, 0], lambda value: value != 0))
""",
        "implementation": r"""def is_palindrome(text):
    left, right = 0, len(text) - 1
    while left < right:
        while left < right and not text[left].isalnum():
            left += 1
        while left < right and not text[right].isalnum():
            right -= 1
        if text[left].lower() != text[right].lower():
            return False
        left, right = left + 1, right - 1
    return True


def compact(values, keep):
    write = 0
    for read in range(len(values)):
        if keep(values[read]):
            values[write] = values[read]
            write += 1
    del values[write:]
    return values


def reverse_words(sentence):
    return " ".join(reversed(sentence.split()))


for phrase in ["A man, a plan, a canal: Panama", "racecar", "No lemon, no melon", "abca"]:
    print(f"{phrase!r:38} -> {is_palindrome(phrase)}")

values = [0, 1, 0, 2, 3, 0]
print("compact:", compact(values, lambda value: value != 0))
print("reverse words:", reverse_words("  the quick   brown fox  "))

composed = "\u00e9"        # e-acute as one code point
decomposed = "e\u0301"     # e + combining accent
print("len:", len(composed), len(decomposed), "equal:", composed == decomposed)
print("code points:", [hex(ord(ch)) for ch in decomposed])
print("utf-8 bytes:", len(composed.encode("utf-8")), len(decomposed.encode("utf-8")))
""",
        "line_notes": [
            "`left < right` is the invariant: the loop stops when the pointers meet, so an odd-length string's middle is never compared with itself.",
            "`isalnum()` skips punctuation and spaces instead of pre-cleaning the string - no allocation, one pass.",
            "`del values[write:]` completes the compaction; without it the tail still holds stale values.",
            "`sentence.split()` with no argument collapses runs of whitespace and drops leading/trailing ones - `split(' ')` would keep empty words.",
            "`len` counts code points: composed e-acute is 1, e + accent is 2; UTF-8 bytes are yet another number.",
        ],
        "expected_output": """'A man, a plan, a canal: Panama'       -> True
'racecar'                              -> True
'No lemon, no melon'                   -> True
'abca'                                 -> False
compact: [1, 2, 3]
reverse words: fox brown quick the
len: 1 2 equal: False
code points: ['0x65', '0x301']
utf-8 bytes: 2 3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate writes `return s == s[::-1]`; it passes 'racecar' but fails 'A man, a "
            "plan, a canal: Panama'. Diagnose by printing s[::-1] - the reversed string keeps "
            "punctuation in different positions, so the comparison is really asking whether the "
            "raw strings are equal, which is stricter than palindrome. Decide what counts as "
            "equal first (case? punctuation? unicode form?), then normalise once and compare. "
            "The second classic: compaction with `write += 1` outside the if - the kept values "
            "get holes and the length is wrong; print the list after every iteration to see it. "
            "Never fix a two-pointer bug by adding +1 at random; state the invariant and check "
            "it at the loop boundary."
        ),
        "followups": [
            {
                "q": "Why is s += c in a loop potentially O(n^2)?",
                "a": "Strings are immutable: each += allocates a new string and copies the old contents, so n appends copy 1 + 2 + ... + n = O(n^2) characters. CPython has an in-place optimisation for some cases, but it is not guaranteed - build a list and ''.join it.",
            },
            {
                "q": "Why two pointers instead of reversing the string?",
                "a": "Reversing allocates a second string and then compares all of it; two pointers compare only what is needed, stop at the first mismatch, and use O(1) extra space. The reversed copy is easier to read for a one-off, which is the honest trade.",
            },
            {
                "q": "What is the difference between len(s), grapheme count and byte length?",
                "a": "len counts code points (fast, not what a user sees), grapheme clusters count what a user perceives as characters (e + accent is one), and byte length depends on encoding (UTF-8 uses 1-4 bytes per code point). Choose by whether you are indexing, displaying or storing.",
            },
            {
                "q": "When is regex the right tool?",
                "a": "When the pattern is fixed and declarative - validation, extraction of a known shape, tokenising. It is the wrong tool for anything that needs running state, nested structure or backtracking over the text, and a badly written pattern can be catastrophic (exponential) on adversarial input.",
            },
            {
                "q": "How do you reverse the words in a sentence with O(1) extra space?",
                "a": "If the buffer is mutable (a list of characters or a bytearray): reverse the whole buffer, then reverse each word in place, then squeeze the extra spaces. In Python strings are immutable, so the honest answer is that O(1) needs a mutable buffer; split/reverse/join is O(n) space.",
            },
        ],
        "spoken_answer": (
            "Strings are indexed sequences, immutable in Python, so the cost model is copies. My "
            "three tools are two pointers for symmetry, a read/write pair for filtering in "
            "place, and split-transform-join when the unit is a word. Before comparing I decide "
            "what equality means: case, punctuation and Unicode form are explicit choices, and "
            "forgetting that is why s[::-1] fails on real sentences. I also keep the layers "
            "straight: bytes for storage, code points for len, grapheme clusters for users. In "
            "this repo the skill extractor shows the normalisation habit - lower and collapse "
            "whitespace once, then match with escaped, boundary-aware patterns."
        ),
        "project_drill": [
            {
                "q": "In app/coach/skills.py, extract_skills lowercases and collapses whitespace before matching. Why is that normalisation necessary?",
                "a": "Aliases like 'deep learning' contain a single space, so a tab or double space in a job description would otherwise miss the match. Lowercasing makes 'Python' and 'python' the same token. Doing it once at the top keeps every alias comparison simple.",
            },
            {
                "q": "The same function wraps each alias in (?<![a-z0-9]) ... (?![a-z0-9]) and calls re.escape. Why both?",
                "a": "re.escape keeps aliases containing regex metacharacters literal - 'c++', 'ci/cd', 'node.js' would otherwise be patterns. The lookarounds require the alias to be a whole token without consuming a boundary character: 'go' should not match inside 'google' or 'django'. Plain \\b is not enough because it behaves differently next to non-word characters like '+'.",
            },
            {
                "q": "positions collects every alias hit but the code keeps min(positions) and then sorts by it. What is that ordering for?",
                "a": "min gives the first mention of the canonical skill in the text, and sorting by it preserves document order in the returned list. With the slice [:limit], the most relevant (earliest) skills survive the cap instead of an arbitrary subset.",
            },
            {
                "q": "In app/apply/policy.py, host_of lowercases the hostname. Which specific bug would appear without it?",
                "a": "DNS names are case-insensitive and the policy keys are lowercase, so 'IN.Indeed.com' would compare unequal to 'indeed.com' and fall through to the default manual-only policy. Lowercasing at the boundary makes every downstream endswith comparison correct.",
            },
            {
                "q": "app/coach/evaluation.py _stem only strips a suffix when the remainder is at least 3 characters. Why the guard?",
                "a": "Without it, stripping 's' from 'is' leaves 'i', 'ed' from 'red' leaves 'r', and unrelated short words collapse together, inflating keyword coverage. The guard keeps the stem recognisable; the later trailing-'e' rule has the same length concern.",
            },
        ],
        "exercise": (
            "Run it. Then add 'Was it a car or a cat I saw?' to the palindrome list, change "
            "compact to keep even numbers, and predict the reversed-words result for a sentence "
            "with tabs and newlines."
        ),
        "common_errors": [
            "Using s[::-1] as the whole answer without normalising",
            "Comparing case-sensitively by accident",
            "Building strings with += in a loop",
            "Assuming len equals the number of visible characters",
            "Missing the left < right guard inside the skip loops (index out of range on all-punctuation input)",
        ],
        "modifications": [
            "Make the palindrome check ignore accents by normalising with unicodedata.",
            "Compact in place on a string by converting to a list and back.",
            "Reverse the words but keep the original runs of whitespace.",
            "Replace the regex-based normalisation with a manual character loop and compare readability.",
        ],
        "challenge": (
            "Implement longest palindromic substring with expand-around-centre, explain why it "
            "is O(n^2) worst case but fast in practice, then discuss what Manacher adds to make "
            "it O(n)."
        ),
        "interview": [
            {"q": "Reverse words in a sentence without extra space.", "company": "Wipro", "evidence": "COMMON PATTERN"},
            {"q": "Longest palindromic substring - how would you improve O(n^2)?", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-matrix": {
        "depth": "full",
        "intro": (
            "In one sentence: a matrix is a list of rows, and every matrix question is index "
            "discipline - which half you iterate, which boundary you shrink, and when you must "
            "copy. This lesson runs transpose, rotation, spiral order and the in-place trap."
        ),
        "what": (
            "A 2D grid addressed as m[row][col]. Traversal is row-major by default. Transpose "
            "swaps row and column; rotating 90 degrees clockwise is transpose plus reversing "
            "each row; spiral order is four shrinking boundaries."
        ),
        "why": (
            "Images, boards, distance tables and DP tables are matrices, and interviewers use "
            "them to test whether you reason about indices and boundaries instead of memorising "
            "code. Non-square inputs expose whether you really understand the bounds."
        ),
        "where": [
            "Image and pixel transforms",
            "Grid BFS/DFS (islands, shortest path)",
            "Dynamic-programming tables",
            "Spreadsheet-like data",
            "Game boards (tic-tac-toe, sudoku)",
        ],
        "how": [
            "transpose: result[c][r] = m[r][c] - loop columns outside, rows inside.",
            "rotate 90 clockwise: transpose, then reverse every row (reverse row order then transpose for counter-clockwise).",
            "spiral: keep top, bottom, left, right; walk each side; shrink the side you just walked.",
            "Guard the bottom and left walks with top <= bottom / left <= right, or a non-square matrix emits the middle twice.",
            "in-place transpose: swap (i, j) with (j, i) only for j > i - each pair exactly once.",
        ],
        "tradeoffs": [
            "New matrix: simple, O(rows*cols) extra space; in place: O(1) space but trickier indices.",
            "Row-major lists are cache-friendly; column-wise access on a list of rows jumps memory.",
            "Spiral with boundaries is O(m*n); a visited matrix is simpler but costs O(m*n) space.",
            "In-place rotation only works for square matrices; rectangular rotation changes shape and needs allocation.",
            "Tuples are hashable and immutable; lists are mutable and comparable - choose by use.",
        ],
        "architecture": [
            "storage: list of rows, m[r][c]",
            "coordinate transform: (r, c) -> (c, r) for transpose; (r, c) -> (c, n-1-r) for rotate",
            "traversal: row-major, column-major, spiral (four boundaries)",
            "in-place: one triangle of swaps, guarded by j > i",
        ],
        "worked_example": (
            "For the 3x3 square, transpose gives [[1, 4, 7], [2, 5, 8], [3, 6, 9]] and reversing "
            "each row gives [[7, 4, 1], [8, 5, 2], [9, 6, 3]] - the 1 moves from top-left to "
            "top-right. The spiral of the same matrix walks the top row, right column, bottom "
            "row and left column inward: [1, 2, 3, 6, 9, 8, 7, 4, 5]. The 2x3 spiral is the "
            "boundary test: [1, 2, 3, 6, 5, 4], with the bottom row walked right-to-left and the "
            "final left column skipped because top > bottom. The last two lines are the "
            "in-place trap: iterating all j swaps every pair twice, so the matrix comes back "
            "unchanged; iterating j > i transposes it."
        ),
        "skeleton": """def transpose(matrix):
    # TODO: result[c][r] = matrix[r][c]
    ...


def rotate90(matrix):
    # TODO: transpose then reverse each row
    ...


def spiral(matrix):
    # TODO: four boundaries, shrink after each side, guard the last two
    ...


square = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print(transpose(square))
print(rotate90(square))
print(spiral(square))
""",
        "implementation": """def transpose(matrix):
    rows, cols = len(matrix), len(matrix[0])
    return [[matrix[r][c] for r in range(rows)] for c in range(cols)]


def rotate90(matrix):
    return [row[::-1] for row in transpose(matrix)]


def spiral(matrix):
    out = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                out.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                out.append(matrix[r][left])
            left += 1
    return out


def transpose_in_place(matrix, only_triangle=True):
    n = len(matrix)
    for i in range(n):
        start = i + 1 if only_triangle else 0
        for j in range(start, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    return matrix


square = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print("transpose:", transpose(square))
print("rotate90:", rotate90(square))
print("spiral 3x3:", spiral(square))
print("spiral 2x3:", spiral([[1, 2, 3], [4, 5, 6]]))
print("in place full:", transpose_in_place([row[:] for row in square], only_triangle=False))
print("in place half:", transpose_in_place([row[:] for row in square]))
""",
        "line_notes": [
            "`transpose` loops columns outside and rows inside because the output has cols rows.",
            "`row[::-1]` after transpose turns a clockwise rotation into one extra pass.",
            "`top += 1` happens immediately after walking the top row - shrink what you consumed.",
            "`if top <= bottom` guards the bottom row; without it a 2x3 matrix repeats the middle row.",
            "`start = i + 1` is the whole in-place trick: each pair is swapped exactly once.",
        ],
        "expected_output": """transpose: [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
rotate90: [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
spiral 3x3: [1, 2, 3, 6, 9, 8, 7, 4, 5]
spiral 2x3: [1, 2, 3, 6, 5, 4]
in place full: [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
in place half: [[1, 4, 7], [2, 5, 8], [3, 6, 9]]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The in-place transpose that returns the original matrix is the canonical bug: the "
            "double loop swaps (i, j) with (j, i), and when it later reaches (j, i) it swaps them "
            "back. Diagnose by printing the matrix after each outer iteration - it changes and "
            "then undoes itself. Fix: j starts at i + 1. The spiral variant: on a 2x3 matrix the "
            "output repeats values; print the boundaries (top, bottom, left, right) after each "
            "side and notice the bottom walk runs when top > bottom. Add the two guards and "
            "re-test square, portrait and landscape shapes - a square test alone never catches it."
        ),
        "followups": [
            {
                "q": "Why does rotating 90 degrees equal transpose plus reversing each row?",
                "a": "Transpose maps (r, c) to (c, r), which reflects across the main diagonal. A clockwise rotation maps (r, c) to (c, n-1-r): the column becomes the row, and the row index is reversed. So rotation = transpose followed by reversing the order inside every row (equivalently, reverse row order then transpose).",
            },
            {
                "q": "How do you rotate counter-clockwise?",
                "a": "Reverse the order of the rows first, then transpose - or transpose then reverse the order of the rows. Both give (r, c) -> (n-1-c, r). Trying it on a labelled 2x2 is the fastest way to confirm the direction instead of guessing.",
            },
            {
                "q": "Why is in-place rotation only for square matrices?",
                "a": "A 90-degree rotation of an m x n matrix is n x m - a different shape, which cannot fit in the original storage. In-place swapping also assumes m[i][j] and m[j][i] exist for every pair, which needs the same number of rows and columns.",
            },
            {
                "q": "How do you traverse a matrix diagonally?",
                "a": "Group cells by r + c (anti-diagonals) or by r - c (main-diagonal direction). Iterate the group index and, for each, the valid r range max(0, group - cols + 1) .. min(rows - 1, group); alternate the direction per group to zig-zag. Getting the bounds from the two constraints is more reliable than hand-written ifs.",
            },
            {
                "q": "When do you use a matrix instead of a dict keyed by (r, c)?",
                "a": "A matrix when the grid is dense, rectangular and indexed by integer coordinates - O(1) access and cache-friendly. A dict when coordinates are sparse, unbounded or non-integer, or when you only touch a few cells of a huge space.",
            },
        ],
        "spoken_answer": (
            "A matrix is a list of rows, so everything is index arithmetic. Transpose swaps the "
            "indices and must iterate one triangle in place, or the double swap cancels itself. "
            "Rotation is transpose plus reversing rows. Spiral traversal keeps four boundaries "
            "and shrinks each after walking it, with guards for the last row and column so "
            "non-square inputs do not repeat. In interviews I ask about rectangular inputs and "
            "ragged rows explicitly, because square examples hide the boundary bugs. In this "
            "repo the SQL harness compares result sets as matrices of rows, which is the same "
            "shape discipline applied to data rather than indices."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py _rows_equal normalises every cell before comparing. Why round floats to 6 decimals?",
                "a": "SQLite aggregates produce binary floats, so mathematically equal results can differ in the last bits (0.1 + 0.2 != 0.3 exactly). Rounding to 6 dp compares what the exercise means while still catching a genuinely wrong value. It also decodes bytes so a BLOB cell compares as text.",
            },
            {
                "q": "For unordered SQL results the same function compares sorted(map(repr, a)) with sorted(map(repr, e)). Why repr and not just sorted(a) or a set?",
                "a": "Rows are lists: unhashable (so no set) and not always mutually comparable when cells mix numbers and strings (so sorting them directly can raise TypeError). repr turns each row into one comparable string. Sorting rather than a set keeps duplicates - a wrong answer missing a repeated row must still fail.",
            },
            {
                "q": "The SQL runner calls fetchmany(1000) instead of fetchall(). What does that bound?",
                "a": "Memory, and the blast radius of a runaway query. The comparison only uses the result rows, but a careless cross join can return millions; fetching a bounded page keeps the process responsive and the feedback small. The exercise contract is small result sets, so 1000 is generous.",
            },
            {
                "q": "Why does the runner serialise rows with json.dumps(...)[:3000] for output?",
                "a": "The pass/fail decision uses the Python rows, never the text. The dump is for the learner to see what the query returned, and the 3000-char cap keeps the API response and UI readable. Display and decision are deliberately separate.",
            },
            {
                "q": "Expected rows come from JSON (lists) while SQLite returns tuples. Why does _rows_equal rebuild both as lists of lists?",
                "a": "Because (1, 2) != [1, 2] in Python, so comparing raw shapes would fail every correct query. Normalising both sides to list-of-lists makes the comparison about values, not about which container the driver happened to use.",
            },
        ],
        "exercise": (
            "Run it. Then change the square to a 2x3 matrix, call rotate90 on it, and explain "
            "the shape. Finally, make spiral print each side's name and watch the boundaries move."
        ),
        "common_errors": [
            "Iterating the whole matrix for an in-place transpose",
            "Using n for both dimensions on a non-square matrix",
            "Forgetting to guard the last two spiral walks",
            "Mutating a matrix while a loop is still reading it",
            "Confusing transpose+reverse with reverse+transpose (rotation direction)",
        ],
        "modifications": [
            "Rotate 90 counter-clockwise and verify it is the inverse of the clockwise version.",
            "Decide what spiral should mean for a ragged input and implement it.",
            "Set matrix zeroes in place and compare with the O(m+n) version.",
        ],
        "challenge": (
            "Implement set-matrix-zeroes in place: use the first row and column as markers, "
            "handle the first row/column separately, and prove with a matrix whose first cell "
            "is zero that the two passes are ordered correctly."
        ),
        "interview": [
            {"q": "Set matrix zeroes in place.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Number of islands on a grid.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-bit-manipulation": {
        "depth": "full",
        "intro": (
            "In one sentence: an integer is a vector of bits, and AND, OR, XOR and shifts are set "
            "operations on it. This lesson runs XOR pair-cancelling, lowbit tricks, subset "
            "enumeration and permission flags - and shows where Python's unbounded integers "
            "differ from C++ and Java."
        ),
        "what": (
            "Operating directly on the binary representation: AND masks, OR combines, XOR "
            "toggles and cancels equal pairs, and shifts move bits left or right."
        ),
        "why": (
            "Some problems collapse with the right bit trick (find the unique value in O(1) "
            "space, count set bits), and bitmask DP represents subsets compactly. Bit flags also "
            "encode independent options in one integer."
        ),
        "where": [
            "Permissions and feature flags",
            "Compact sets and bitmask DP",
            "Finding the odd one out or two uniques",
            "Low-level protocols, hashes and chessboards",
            "Fenwick trees (lowbit navigation)",
        ],
        "how": [
            "a ^ a = 0 and a ^ 0 = a, so XOR over all values leaves the unpaired one.",
            "x & (x - 1) clears the lowest set bit; repeat to count set bits.",
            "x & -x isolates the lowest set bit (the Fenwick tree's engine).",
            "Subset enumeration: mask from 0 to (1 << n) - 1; bit i means item i is in.",
            "Flags: READ | WRITE sets, flags & READ tests, flags & ~WRITE clears, flags ^ EXEC toggles.",
            "Watch precedence: `x & 1 == 0` parses as `x & (1 == 0)`; write `(x & 1) == 0`.",
        ],
        "tradeoffs": [
            "Bitmasks are compact and fast but readable only with named constants.",
            "Python ints are unbounded; C++/Java ints are fixed width and overflow or sign-extend.",
            "Sets of arbitrary strings cannot be bitmasks - you need dense integer ids.",
            "Bit tricks optimise constants; they rarely change the asymptotic class.",
            "Negative numbers in two's complement make x & (x-1) a different operation than for positives.",
        ],
        "architecture": [
            "integer -> binary representation (two's complement for negatives)",
            "mask: AND selects, OR sets, XOR toggles, shifts position",
            "lowbit: x & -x isolates; x & (x-1) clears",
            "bitmask over n items: 2^n subsets, each an integer",
            "flags: independent powers of two combined into one integer",
        ],
        "worked_example": (
            "single_number([4, 1, 2, 1, 2]) XORs to 4 because the 1s and 2s cancel. "
            "two_singles([4, 1, 2, 1, 2, 6]) XORs to 2 (4 ^ 6); the lowest set bit of 2 is 2, and "
            "4 & 2 = 0 while 6 & 2 = 2, so the two values land in different buckets and each "
            "bucket XORs to its single: (6, 4). popcount(255) is 8 because the loop clears one "
            "bit per iteration. The subset line enumerates masks 0..7 and prints [] through "
            "['a', 'b', 'c'] in mask order. permissions starts at READ | WRITE = 3, tests true "
            "for READ and false for EXEC, then clears WRITE with &= ~WRITE leaving 1 (0b1)."
        ),
        "skeleton": """def single_number(values):
    # TODO: XOR everything - pairs cancel
    ...


def popcount(value):
    # TODO: clear the lowest set bit until zero
    ...


READ, WRITE, EXEC = 1 << 0, 1 << 1, 1 << 2
# TODO: combine, test and clear flags
""",
        "implementation": """def single_number(values):
    result = 0
    for value in values:
        result ^= value      # pairs cancel: a ^ a == 0
    return result


def two_singles(values):
    xor = 0
    for value in values:
        xor ^= value
    low = xor & -xor         # a bit where the two singles differ
    a = b = 0
    for value in values:
        if value & low:
            a ^= value
        else:
            b ^= value
    return a, b


def popcount(value):
    count = 0
    while value:
        value &= value - 1   # clears the lowest set bit
        count += 1
    return count


READ, WRITE, EXEC = 1 << 0, 1 << 1, 1 << 2
items = ["a", "b", "c"]

print("single:", single_number([4, 1, 2, 1, 2]))
print("two singles:", two_singles([4, 1, 2, 1, 2, 6]))
print("popcount:", [popcount(x) for x in (0, 7, 12, 255)])
print("masked negative:", popcount(-1 & 0xFF))
print("subsets:", [[items[i] for i in range(len(items)) if mask & (1 << i)]
                   for mask in range(1 << len(items))])
permissions = READ | WRITE
print("permissions:", permissions, "read:", bool(permissions & READ),
      "exec:", bool(permissions & EXEC))
permissions &= ~WRITE
print("without write:", permissions, bin(permissions))
""",
        "line_notes": [
            "`result ^= value` relies on XOR being associative and each pair cancelling - order does not matter.",
            "`xor & -xor` isolates the lowest bit where the two uniques differ; any set bit of xor partitions them, the lowest is just easy.",
            "`value &= value - 1` drops one set bit per iteration, so the loop runs popcount times, not 32 or 64.",
            "`mask & (1 << i)` is the membership test for item i in the subset encoded by mask.",
            "`permissions &= ~WRITE` clears a flag: AND with the complement. Subtraction would borrow across flags.",
            "`-1 & 0xFF` is the masking habit Python needs: without a width, a negative value never reaches zero.",
        ],
        "expected_output": """single: 4
two singles: (6, 4)
popcount: [0, 3, 2, 8]
masked negative: 8
subsets: [[], ['a'], ['b'], ['a', 'b'], ['c'], ['a', 'c'], ['b', 'c'], ['a', 'b', 'c']]
permissions: 3 read: True exec: False
without write: 1 0b1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "popcount(-1) hangs. In Python -1 is an infinite two's-complement ...1111: "
            "-1 & -2 is -2, then -4, -8 - it never becomes 0. In C++ or Java the same loop "
            "terminates after 32 or 64 iterations because the integer is fixed width. Diagnose "
            "by printing value each iteration in a scratch copy with a counter limit, and watch "
            "it grow more negative instead of shrinking to zero. Fixes: mask to a width first "
            "(value & 0xFFFFFFFF), use bin(value).count('1') for non-negative values, or reject "
            "negatives at the boundary. The other classic: `if x & 1 == 0` never behaves as it "
            "looks - comparison binds tighter than &, so write `if (x & 1) == 0`."
        ),
        "followups": [
            {
                "q": "Why does XOR find the single number but not the two singles?",
                "a": "XOR of all values leaves a ^ b for the two uniques - a value, not either answer. But a ^ b has a set bit exactly where they differ, so partitioning the input by that bit puts each unique in its own bucket, where the pair-cancelling argument works again.",
            },
            {
                "q": "Why does x & -x isolate the lowest set bit?",
                "a": "In two's complement, -x is ~x + 1: all bits above the lowest set bit flip, and that bit stays set after the carry. ANDing x with -x keeps exactly the lowest set bit. It is also the basis of the Fenwick tree's navigation.",
            },
            {
                "q": "What changes between Python and C++/Java for bit operations?",
                "a": "Python integers are arbitrary precision, so there is no overflow and no sign extension - but negative values have infinitely many leading 1 bits, which breaks loops that expect a fixed width. C++ and Java ints are 32/64-bit: shifts past the width are undefined or masked, and signed shifts can surprise you.",
            },
            {
                "q": "When is a bitmask a bad representation?",
                "a": "When the universe is sparse, unbounded or not integer-indexed (strings, UUIDs), when you need per-flag metadata, or when readability matters more than bytes. A Python set or a small dataclass is usually the right call; bitmasks shine in hot loops, DP over subsets and wire formats.",
            },
            {
                "q": "How do you iterate all submasks of a mask?",
                "a": "`sub = mask; while sub: ...; sub = (sub - 1) & mask` visits every non-zero submask in decreasing order; handle 0 separately. The & mask is what skips integers that are not subsets, and the loop is O(2^popcount) total.",
            },
        ],
        "spoken_answer": (
            "Bits are a compact set representation: AND tests, OR combines, XOR toggles and "
            "cancels pairs, shifts position. I reach for them for flags, bitmask DP and the "
            "classic tricks - XOR for the unpaired value, x & (x-1) to count set bits, x & -x to "
            "isolate the low bit. The two traps are precedence and width: comparison binds "
            "tighter than &, and Python has no fixed width, so negative values never shrink to "
            "zero in a clear-the-low-bit loop. In this repo the Fenwick tree is the best real "
            "example: i += i & -i and i -= i & -i navigate the index tree with lowbit arithmetic."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/advanced_dsa.py implements Fenwick trees with i += i & -i on update and i -= i & -i on query. Why does that work?",
                "a": "tree[i] stores the sum of the range (i - lowbit(i), i]. Update must feed every node whose range contains i, and those are reached by adding lowbit; the prefix query decomposes [1, i] by subtracting lowbit, peeling one range per step. Both walk O(log n) nodes because each step removes or adds one bit.",
            },
            {
                "q": "app/coach/company.py compiles patterns with re.I | re.S. Why is | the right combiner for flags?",
                "a": "Regex flags are bit flags - independent powers of two. OR is set union: both bits end up set. Addition happens to give the same number for disjoint flags, but | states the intent and stays correct even if two flags ever share a bit.",
            },
            {
                "q": "app/discovery/jsonld.py writes re.S | re.I while company.py writes re.I | re.S. Does the order matter?",
                "a": "No - OR is commutative, so both give the same integer. The inconsistent order is pure style. It is worth knowing because it shows the flags really are bits in one integer, not a list of options.",
            },
            {
                "q": "app/db/models.py stores application statuses as strings with a dict of transition sets, not as bit flags. Why is that the right representation?",
                "a": "A status is one value from mutually exclusive states, not a combination of independent flags. A bitmask would make 'which status' require extraction and make the database column unreadable. Sets of allowed next states model a state machine directly; bits model independent booleans.",
            },
            {
                "q": "app/coach/skills.py merges synonym lists with set unions instead of bitmasks. Why?",
                "a": "Skills are strings with no dense integer universe, so there is nothing stable to assign bit positions to. A Python set gives the same union semantics with readable values; a bitmask would need a registry and would break whenever a new skill appears.",
            },
        ],
        "exercise": (
            "Run it. Then add a third unique number to two_singles' input and watch it fail - "
            "explain why the partition only works for exactly two. Toggle EXEC with ^= and print "
            "each state."
        ),
        "common_errors": [
            "Forgetting that Python ints have no fixed width",
            "Calling popcount on a negative number",
            "Using + to combine flags",
            "Missing parentheses around x & 1 in a comparison",
            "Assuming XOR finds more than one unique value",
        ],
        "modifications": [
            "Find the single number when every other value appears three times (count bits mod 3).",
            "Replace the subset comprehension with a submask loop and compare output order.",
            "Implement a 64-bit bitset class with add, remove, contains and count.",
        ],
        "challenge": (
            "Implement a 64-bit bitset for values 0..63 with add, remove, contains and count, "
            "compare its memory with a Python set using sys.getsizeof, and explain when the "
            "bitset actually wins."
        ),
        "interview": [
            {"q": "Two numbers appear once; all others twice. Find both.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Generate all subsets with a bitmask.", "company": "Cognizant", "evidence": "COMMON PATTERN"},
        ],
    },
    "dsa-greedy-intervals": {
        "depth": "full",
        "intro": (
            "In one sentence: greedy always takes the locally best choice and never looks back - "
            "and it is only correct when an exchange argument proves it. This lesson schedules "
            "intervals, merges them, and shows a case where the obvious greedy is wrong."
        ),
        "what": (
            "Building a solution by always taking the locally best feasible choice. For maximum "
            "non-overlapping intervals the rule is: sort by finish time and take an interval if "
            "it starts at or after the last chosen end."
        ),
        "why": (
            "Some problems have the greedy-choice property, so one sorted pass replaces "
            "exponential search. But greedy without a proof is a guess: sorting by start looks "
            "just as reasonable and is wrong."
        ),
        "where": [
            "Meeting-room and train-platform allocation",
            "CPU and job scheduling",
            "Merging calendar events",
            "Selecting tasks under a deadline",
            "Minimum arrows or rooms variants",
        ],
        "how": [
            "State the choice rule precisely (earliest finish, shortest job, best value/weight).",
            "Prove it with an exchange argument: any optimal solution can swap its first choice for the greedy one without getting worse.",
            "Implement: sort once, one pass, keep the last end (or the running end for merges).",
            "For merging: sort by start and extend the current end while the next start <= end.",
            "For minimum rooms: sweep by start and reuse the earliest freed room (a heap).",
            "Test ties and touching intervals: does [1, 3] conflict with [3, 5]? Decide explicitly (>= vs >).",
        ],
        "tradeoffs": [
            "Speed vs proof: the O(n log n) sort dominates, but you must know when greedy is valid.",
            "Sort by end maximises count; sort by start plus a heap minimises rooms - different objectives need different rules.",
            "Weighted intervals break the greedy (one heavy interval can beat many light ones); DP with binary search is needed.",
            "Greedy is simple to implement and audit; DP is more general but more code and memory.",
            "Tie-breaking changes which optimal solution you get, not the count - but it matters for downstream output.",
        ],
        "architecture": [
            "intervals: [(start, finish)]",
            "sort key: finish for max count, start for merging, start plus heap for rooms",
            "state: last chosen end (or current merged end / heap of ends)",
            "decision: feasible if start >= last end",
            "proof: exchange argument, not intuition",
        ],
        "worked_example": (
            "For [(1, 3), (2, 4), (3, 5), (5, 6)] sorted by finish, the greedy takes (1, 3), "
            "skips (2, 4) because 2 < 3, then takes (3, 5) and (5, 6): three meetings. Sorting by "
            "start happens to give the same three here - which is exactly why the counterexample "
            "matters. On [(0, 10), (1, 2), (2, 3)] start-order takes the 10-hour meeting and "
            "stops at 1, while finish-order takes the two short ones for 2. The merge line "
            "shows the other interval pattern: sorted by start, overlapping ranges extend the "
            "current end to [1, 6], then [8, 10] and [15, 18] start fresh."
        ),
        "skeleton": """def max_meetings(intervals):
    # TODO: sort by finish, take when start >= last end
    ...


def merge(intervals):
    # TODO: sort by start, extend the last end on overlap
    ...


print(max_meetings([(1, 3), (2, 4), (3, 5), (5, 6)]))
print(merge([[1, 3], [2, 6], [8, 10], [15, 18]]))
""",
        "implementation": """def max_meetings(intervals):
    end = float("-inf")
    chosen = []
    for start, finish in sorted(intervals, key=lambda pair: pair[1]):
        if start >= end:            # the earliest finish leaves the most room
            chosen.append((start, finish))
            end = finish
    return chosen


def greedy_by_start(intervals):
    end = float("-inf")
    chosen = []
    for start, finish in sorted(intervals):
        if start >= end:
            chosen.append((start, finish))
            end = finish
    return chosen


def merge(intervals):
    out = []
    for start, finish in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], finish)
        else:
            out.append([start, finish])
    return out


meetings = [(1, 3), (2, 4), (3, 5), (5, 6)]
print("by end:", max_meetings(meetings))
print("by start:", greedy_by_start(meetings))

counterexample = [(0, 10), (1, 2), (2, 3)]
print("by end:", max_meetings(counterexample))
print("by start:", greedy_by_start(counterexample))
print("merge:", merge([[1, 3], [2, 6], [8, 10], [15, 18]]))
""",
        "line_notes": [
            "`sorted(intervals, key=lambda pair: pair[1])` sorts by finish - the greedy choice is the earliest end.",
            "`if start >= end` allows back-to-back intervals; `>` would reject a meeting that starts exactly when the last ends.",
            "`end = finish` is the only state carried; the path itself is just the answer.",
            "`greedy_by_start` is the same loop with a different sort key - one line is the whole bug.",
            "`merge` sorts by start because it reasons about the current interval's end, not a chosen set.",
        ],
        "expected_output": """by end: [(1, 3), (3, 5), (5, 6)]
by start: [(1, 3), (3, 5), (5, 6)]
by end: [(1, 2), (2, 3)]
by start: [(0, 10)]
merge: [[1, 6], [8, 10], [15, 18]]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Someone implements the scheduler by sorting on start and it fails on "
            "[(0, 10), (1, 2), (2, 3)]: the greedy commits to the long meeting because it starts "
            "first, while the optimum is the two short ones. Diagnose by writing a brute-force "
            "maximum for n <= 8 and comparing the greedy count with it on random intervals - "
            "the mismatch proves the choice rule is wrong, not the code. Fix the key to finish "
            "time and re-run the same random comparison; it should agree everywhere now. The "
            "merge variant has its own classic: forgetting to sort by start before merging, so "
            "[2, 6] then [1, 3] produce two intervals instead of one. Sort first, always."
        ),
        "followups": [
            {
                "q": "Why does earliest finish maximise the number of intervals?",
                "a": "Exchange argument: take an optimal solution and look at its first interval. The earliest-finishing interval ends no later, so replacing the optimal first with it frees at least as much room for the rest. By induction the greedy is at least as good as any optimum.",
            },
            {
                "q": "Why does sorting by start fail?",
                "a": "It optimises the wrong criterion: starting early says nothing about how long the interval lasts. The counterexample [(0, 10), (1, 2), (2, 3)] is enough - start-order gets 1, finish-order gets 2 - and a single counterexample disproves the rule.",
            },
            {
                "q": "When does greedy fail, and what do you use instead?",
                "a": "When the local choice can block a much better global one: weighted interval scheduling (one heavy interval vs several light ones), 0/1 knapsack (value/weight ratio is not optimal), coin change with arbitrary denominations. Use DP with binary search or a full DP table, and prove the greedy only for the unweighted case.",
            },
            {
                "q": "How do you find the minimum number of rooms?",
                "a": "Sort by start and keep a min-heap of end times: free every room whose end <= start, then reuse the earliest, otherwise add one. The heap size is the answer. Sweeping sorted starts and sorted ends with two pointers gives the same count with less code.",
            },
            {
                "q": "Is [1, 3] and [3, 5] a conflict?",
                "a": "It depends on the contract: closed intervals share the point 3, so they conflict; half-open [start, end) intervals do not. The code uses start >= end, which treats them as compatible - decide it explicitly and keep the comparison consistent in both the test and the greedy.",
            },
        ],
        "spoken_answer": (
            "Greedy is a proof obligation, not a vibe. For interval scheduling the safe rule is "
            "earliest finish: an exchange argument shows swapping in the earliest-ending "
            "interval never reduces what remains. Sorting by start feels similar and is wrong - "
            "one long early interval can block many short ones. I implement it as one sorted "
            "pass carrying the last end, and I use a heap when the question is rooms rather "
            "than count. When weights enter, greedy dies and weighted interval scheduling "
            "takes over. In this repo the automation policy does a correct greedy: it tries "
            "the longest matching domain first so a specific policy cannot be shadowed."
        ),
        "project_drill": [
            {
                "q": "app/apply/policy.py policy_for sorts the configured domains by length, descending, before matching. Why is that greedy correct?",
                "a": "Every matching policy is a suffix of the host, and the longest matching suffix is the most specific one. Any shorter candidate that also matches is less specific; sorting by length guarantees the first match is the longest. This is the interval-style exchange argument in a different domain: the local best (most specific) is globally best.",
            },
            {
                "q": "The same code checks host == candidate or host.endswith('.' + candidate). Why the dot?",
                "a": "Plain endswith would match 'notindeed.com' against 'indeed.com'. Requiring a dot makes the match align to a DNS label boundary, so the policy applies to subdomains of the domain and not to lookalike names.",
            },
            {
                "q": "app/coach/schedule.py normalise_schedule keeps the first block per key, clamps minutes to 5..180, appends missing default blocks and finally rejects totals outside 120..300. Why that order?",
                "a": "Deduplicating by key prevents the same block being counted twice; clamping keeps a single absurd value from discarding all the user's other edits; appending defaults makes the schedule complete; the total check is the final feasibility gate and falls back to defaults. Each step makes the next one meaningful.",
            },
            {
                "q": "app/recruitment/service.py sorts candidates and then breaks once verify_top jobs are verified. Why not verify in query order?",
                "a": "The verification budget is limited, so it should be spent on the most promising candidates: title match and secondary-level rows first. Sorting turns a budget into a greedy selection. Note the sort is O(n log n) - fine here, and replaceable with heapq.nlargest if the candidate set ever gets large.",
            },
            {
                "q": "app/coach/company.py sorts questions by (evidence priority, difficulty, id). Why include id?",
                "a": "The first two keys tie often, and without a final unique key the order would depend on the database's arbitrary row order - the same query could return questions in different orders. id makes the sort total and the output reproducible, which is the same determinism argument the meeting greedy gets from sorting by finish.",
            },
        ],
        "exercise": (
            "Run it. Then change >= to > and see which meeting disappears. Add a weighted "
            "version [start, finish, value] and show a set where the unweighted greedy is no "
            "longer optimal."
        ),
        "common_errors": [
            "Sorting by start and assuming it is equivalent",
            "Using > instead of >= without deciding the overlap contract",
            "Forgetting to sort before merging",
            "Applying greedy to weighted intervals",
            "Treating a working test set as a proof of correctness",
        ],
        "modifications": [
            "Compute the minimum number of meeting rooms with a heap.",
            "Implement weighted interval scheduling with DP plus bisect.",
            "Return the chosen intervals as well as the count in both greedy variants.",
        ],
        "challenge": (
            "Prove or disprove: sorting by earliest start and taking the shortest interval "
            "among those that start now is optimal for maximising count. Find a counterexample "
            "if it is false."
        ),
        "interview": [
            {"q": "Minimum platforms for trains.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why does sorting by end time succeed where start time fails?", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
    "cs-complexity": {
        "depth": "full",
        "intro": (
            "In one sentence: Big-O describes how work grows with input size, not how many "
            "seconds it takes. This lesson counts operations instead of timing them, shows an "
            "O(n) loop with a hidden O(n) inside becoming O(n^2), and separates time from "
            "auxiliary space."
        ),
        "what": (
            "Big-O is an asymptotic upper bound: f(n) = O(g(n)) if f grows no faster than a "
            "constant times g. Constants and lower-order terms are dropped. Space complexity "
            "usually means peak auxiliary memory, not the input itself."
        ),
        "why": (
            "Hardware, languages and warm-up make seconds unreliable; growth class predicts "
            "behaviour at scale. It also tells you which optimisation matters: a better "
            "algorithm beats micro-tuning - but only once n is large enough that the constant "
            "stops dominating."
        ),
        "where": [
            "Choosing a data structure (list vs set membership)",
            "Reading a query plan (index seek vs full scan)",
            "Estimating whether a job will finish",
            "Interview whiteboard analysis",
            "Spotting accidental quadratic loops",
        ],
        "how": [
            "Count the dominant operation as a function of n (comparisons, iterations, memory cells).",
            "Keep the fastest-growing term; drop constants: 3n^2 + 5n + 7 is O(n^2).",
            "Loops multiply: a loop of n containing a scan of n is n * n.",
            "Halving the range each step is log n (binary search, balanced tree height).",
            "Space: count the largest extra structure alive at once, not the sum of allocations.",
            "Distinguish worst, average and amortised: append to a dynamic array is worst O(n) once, amortised O(1).",
        ],
        "tradeoffs": [
            "Asymptotics vs constants: an O(n) pass with a huge constant can lose to O(n^2) for small n - measure the crossover.",
            "Time vs space: prefix sums answer range queries in O(1) but cost O(n) memory; recomputing costs O(n) per query and O(1) memory.",
            "Average vs worst: hash tables are average O(1), worst O(n) under collisions.",
            "Amortised cheap is not always cheap: one slow resize can still blow a latency budget.",
            "Readability: an O(n log n) sort plus a clean loop often beats a hand-rolled O(n) nobody can maintain.",
        ],
        "architecture": [
            "input size n -> count operations -> dominant term -> O(...)",
            "loop nesting multiplies; halving adds a log",
            "recursion: T(n) = aT(n/b) + f(n) (merge sort: 2T(n/2) + O(n) = O(n log n))",
            "space: call stack plus auxiliary structures vs input",
            "measurement: count, or benchmark the same input repeatedly - never a single timing",
        ],
        "worked_example": (
            "The dedupe pair is the whole lesson. `value not in out` scans the kept list, so with "
            "n distinct values the list version performs 0 + 1 + ... + (n-1) = n(n-1)/2 "
            "comparisons: 4,950 at n=100 and 1,999,000 at n=2,000. The set version does one hash "
            "lookup per value, n memberships. The ratio is exactly (n-1)/2 - 49.5, 499.5, 999.5 - "
            "and it grows with n, which is what O(n^2) vs O(n) means. The log line: 1024 halved "
            "ten times reaches 1, so log2(1024) = 10. The prefix sums and the running total "
            "return the same numbers; the difference is that one keeps a list of n totals and "
            "the other keeps one integer."
        ),
        "skeleton": """def dedupe_list(values):
    # TODO: track how many comparisons the list membership costs
    ...


def dedupe_set(values):
    # TODO: same result with a set
    ...


for n in (100, 1000, 2000):
    # TODO: print both counts and the ratio
    ...
""",
        "implementation": """def dedupe_list(values):
    out = []
    comparisons = 0
    for value in values:
        comparisons += len(out)     # `value not in out` scans every kept item
        if value not in out:
            out.append(value)
    return out, comparisons


def dedupe_set(values):
    seen = set()
    out = []
    for value in values:
        if value not in seen:       # average O(1) membership
            seen.add(value)
            out.append(value)
    return out, len(values)


def prefix_sums(values):
    rows, total = [], 0
    for value in values:
        total += value
        rows.append(total)          # O(n) auxiliary memory
    return rows


def running_total(values):
    total = 0
    for value in values:
        total += value              # O(1) auxiliary memory
    return total


for n in (100, 1000, 2000):
    values = list(range(n))
    _, slow = dedupe_list(values)
    _, fast = dedupe_set(values)
    print(f"n={n:5d}  list comparisons={slow:8d}  set memberships={fast:5d}  ratio={slow / fast:6.1f}")

steps, size = 0, 1024
while size > 1:
    size //= 2
    steps += 1
print("log2(1024):", steps)
print("prefix sums:", prefix_sums([1, 2, 3, 4]))
print("running total:", running_total([1, 2, 3, 4]))
""",
        "line_notes": [
            "`comparisons += len(out)` makes the hidden scan visible: `value not in out` costs one comparison per kept item.",
            "`len(out)` is not the cost of the set version - a hash lookup is average O(1), so the denominator is n.",
            "`slow / fast` is (n-1)/2 here only because all values are distinct; duplicates change the constant, not the class.",
            "`while size > 1: size //= 2` is the log n pattern - count the halvings, not the final size.",
            "`rows.append(total)` is O(n) auxiliary memory; `running_total` returns the same sum with O(1).",
        ],
        "expected_output": """n=  100  list comparisons=    4950  set memberships=  100  ratio=  49.5
n= 1000  list comparisons=  499500  set memberships= 1000  ratio= 499.5
n= 2000  list comparisons= 1999000  set memberships= 2000  ratio= 999.5
log2(1024): 10
prefix sums: [1, 3, 6, 10]
running total: 10""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A function is reported as slow at 50k rows and someone assumes the sort is the "
            "problem. Instrument it: count calls per line with a Counter in a wrapper, or run "
            "progressively larger n and plot the counts. In the dedupe example the inner "
            "`not in` on a list is the quadratic term - invisible in the source because it looks "
            "like one operation. The fix is a set, or a Counter when you need counts, and the "
            "proof is the ratio: double n and a quadratic cost quadruples while a linear one "
            "doubles. The second trap is timing: a single benchmark on a warm cache can make "
            "O(n^2) look fine at small n. Use the same input, repeat, and compare growth, not "
            "absolute seconds."
        ),
        "followups": [
            {
                "q": "Why drop constants and lower-order terms?",
                "a": "Because Big-O describes growth, and at large n the dominant term decides the shape. Constants still matter: 100n beats n^2 only for n > 100, and a cache-friendly O(n^2) can beat a pointer-chasing O(n) on small inputs - which is why you measure the crossover instead of quoting the class alone.",
            },
            {
                "q": "Why is set membership average O(1) but worst O(n)?",
                "a": "A good hash distributes keys across buckets so a lookup examines about one slot. Collisions - from a weak hash, many equal buckets or adversarial keys - degrade it to scanning a chain. Python's set is open-addressed, so clustering and resizing also affect the constant.",
            },
            {
                "q": "What is the difference between time and space complexity?",
                "a": "Time counts the operations executed; space counts the memory alive at peak (usually auxiliary, excluding the input). They trade off: prefix sums buy O(1) queries with O(n) memory, while recomputing buys O(1) memory with O(n) per query. The recursion stack counts as space too.",
            },
            {
                "q": "Explain worst, average and amortised with list.append.",
                "a": "Append is usually O(1), but when the array is full it reallocates and copies all n elements - worst O(n) for that call. Average over random inputs is O(1). Amortised is O(1): geometric growth means k appends copy at most 2k elements in total, so the cost per append is constant even though individual calls are not.",
            },
            {
                "q": "When is O(n^2) the right choice?",
                "a": "When n is small or bounded by the domain, when the constant is far better (tight loops, cache locality), or when the O(n log n) alternative is too complex to maintain. Sorting a handful of policy domains per request is quadratic-ish and completely fine; the same code on a million rows is not.",
            },
        ],
        "spoken_answer": (
            "Big-O is about growth: count the dominant operation, keep the fastest-growing term "
            "and drop constants. That predicts scaling but hides constants, so I always name "
            "both - asymptotics to choose the algorithm, measurement to choose at realistic n. "
            "The classic trap is a hidden linear scan inside a loop, like `not in` on a list: "
            "the source looks O(n), the cost is O(n^2), and the ratio doubling when n doubles is "
            "the proof. Space is peak auxiliary memory, and it trades against time - prefix "
            "sums are the standard example. I also distinguish worst, average and amortised, "
            "because dynamic-array append is only amortised O(1)."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/__init__.py validate() computes duplicates = sorted({v for v in values if values.count(v) > 1}) for topic, question and exercise slugs. What is its complexity, and does it matter?",
                "a": "values.count(v) scans the whole list for every v, so it is O(n^2) per list. With a few hundred slugs it is microseconds and runs only in tests or at startup, so clarity wins. At millions it would matter and a Counter (one pass, O(n)) is the drop-in fix - the same hidden-scan lesson as the dedupe example.",
            },
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key from discovered_jobs. Why does that help performance?",
                "a": "It avoids materialising full ORM rows (every column, plus object overhead) for every active job: less I/O, less memory, less Python work per row. It is the query-level version of dropping lower-order terms - do only the work the answer needs - and it is the same idea a covering index gives a database.",
            },
            {
                "q": "app/recruitment/service.py sorts the candidate jobs and then breaks after verify_top verifications. What is the complexity, and when would you change it?",
                "a": "Sorting is O(n log n) and the break makes the verification pass O(verify_top) plus skipped rows. If the candidate set grew very large and verify_top stayed small, heapq.nlargest(verify_top, ...) is O(n log k) with less memory; today n is small, so the readable sort wins.",
            },
            {
                "q": "app/coach/mentor.py explain_lines classifies each line with a chain of startswith checks and one regex for functions. What is the complexity of the chain?",
                "a": "O(lines) with a constant number of pattern checks per line - the chain length is fixed, so it does not grow with input. The regex is compiled once at module level, which is the part that would otherwise be a hidden per-line cost. For a lesson-sized input this is more than fast enough; ast parsing would be more precise but lose the per-line display mapping.",
            },
            {
                "q": "app/apply/policy.py policy_for sorts the configured domains on every call. Is that wasteful?",
                "a": "It is O(d log d) with d being the handful of configured platform domains, so the constant is tiny next to URL parsing and a dict lookup. Caching the sorted list would save almost nothing and add invalidation risk when settings change. Measure before optimising - a real n here is 5, not 5 million.",
            },
        ],
        "exercise": (
            "Run it. Then change dedupe_list to check membership with a dict (keeping order) "
            "and explain which line stops being the cost. Double n and check that the list "
            "comparisons quadruple while the set memberships double."
        ),
        "common_errors": [
            "Measuring seconds instead of growth",
            "Counting only the outer loop",
            "Forgetting that `in` on a list is O(n)",
            "Confusing space with input size",
            "Assuming the average case is the worst case",
        ],
        "modifications": [
            "Replace dedupe_list's scan with a dict and compare counts.",
            "Add an O(n log n) function and show the counts at each n.",
            "Measure peak memory with tracemalloc for prefix_sums vs running_total.",
        ],
        "challenge": (
            "Given a function that finds all pairs summing to a target in O(n^2), rewrite it in "
            "O(n) with a set, prove the counts on random inputs, and explain what you traded "
            "away (extra memory, and the ability to count duplicates)."
        ),
        "interview": [
            {"q": "Compare list membership with set membership.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is appending to a dynamic array amortised O(1)?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "An algorithm is O(n log n) - where does the log come from?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
