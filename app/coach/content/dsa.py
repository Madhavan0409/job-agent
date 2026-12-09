"""DSA foundation labs: what it is, why it exists, how it works, how to code it.

Every topic carries a ``meta`` block with the practical teaching sections:
what / why / how / mnemonic / trace / three-language implementations and
interview prompts with an explicit evidence label. Only the Python
implementation runs in this environment; C++ is shown for review (no
compiler installed) and Java is shown alongside.
"""

from __future__ import annotations

from typing import Any


def T(
    slug: str,
    title: str,
    level: str,
    summary: str,
    explanation: str,
    points: list[str],
    mistakes: list[str],
    expectations: list[str],
    real_world: list[str],
    *,
    meta: dict[str, Any],
    prereqs: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "track": "dsa",
        "slug": slug,
        "title": title,
        "level": level,
        "summary": summary,
        "explanation": explanation,
        "key_points": points,
        "misconceptions": mistakes,
        "expectations": expectations,
        "real_world": real_world,
        "prerequisites": prereqs or [],
        "meta": meta,
        "est_minutes": 25,
    }


def M(what: str, why: str, how: str, mnemonic: str, trace: list[list[str]],
      implementations: list[dict[str, Any]], interview: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "what": what,
        "why": why,
        "how": how,
        "mnemonic": mnemonic,
        "trace": trace,
        "implementations": implementations,
        "interview": interview,
    }


TOPICS: list[dict[str, Any]] = [
    T(
        "dsa-complexity-invariants",
        "Complexity and loop invariants",
        "beginner",
        "Big-O describes growth; an invariant describes what stays true.",
        "Big-O bounds how work grows with input size and ignores constants. An invariant is a statement that is true before and after every loop iteration; it is how you prove an algorithm correct instead of hoping. Together they answer 'will this scale' and 'is this right'.",
        ["state the invariant before writing the loop", "count the dominant operation for Big-O", "space counts auxiliary memory, not input"],
        ["Big-O measures seconds", "An invariant is optional theory"],
        ["Expect an invariant and a complexity for the main loop.", "Expect 'why this bound' rather than a memorised table."],
        ["Code review of a hot loop", "Explaining why a solution TLEs"],
        meta=M(
            what="A loop invariant is a property true at initialisation, preserved by each iteration, and true at termination. Big-O is the growth rate of the dominant operation.",
            why="Without an invariant you cannot argue correctness; without complexity you cannot argue feasibility. Interviews test both, usually implicitly.",
            how="Write the invariant in words, show it holds before the loop, show the body preserves it, and show termination gives the answer. Then count how many times the body runs and how much it does.",
            mnemonic="PICK: Precondition, Invariant, Check, Kill (termination).",
            trace=[
                ["0", "invariant: sum == sum of a[0:i]", "i = 0, empty sum"],
                ["1", "invariant holds after adding a[0]", "i = 1"],
                ["k", "invariant holds for a[0:k]", "by induction on the body"],
                ["n", "sum == sum of a[0:n] = total", "termination gives the answer"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def prefix_sums(a):\n    out = [0]\n    for value in a:          # invariant: out[-1] == sum of processed prefix\n        out.append(out[-1] + value)\n    return out\n\n# O(n) time, O(n) output space",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "std::vector<long long> prefixSums(const std::vector<int>& a) {\n    std::vector<long long> out{0};\n    for (int value : a) out.push_back(out.back() + value);\n    return out;  // O(n)\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static long[] prefixSums(int[] a) {\n    long[] out = new long[a.length + 1];\n    for (int i = 0; i < a.length; i++) out[i + 1] = out[i] + a[i];\n    return out;  // O(n)\n}",
                },
            ],
            interview=[
                {"q": "Why is O(n log n) sort preferred over O(n^2) for large inputs?",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
                {"q": "Prove this loop computes the correct prefix sums.",
                 "company": "Microsoft", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-arrays",
        "Arrays and prefix sums",
        "beginner",
        "Contiguous storage with O(1) indexing; prefix sums turn range queries into subtraction.",
        "An array stores elements contiguously, so index access is O(1) and iteration is cache friendly. A prefix-sum array stores cumulative totals, so the sum of any slice is prefix[r] - prefix[l] in O(1) after O(n) preprocessing. That trade - preprocess once, answer many - is the core pattern behind many range problems.",
        ["random access is O(1)", "prefix sums answer range sums in O(1)", "middle insertion is O(n)"],
        ["Prefix sums update in O(1) after an element changes", "Arrays are always faster than linked lists"],
        ["Expect the preprocessing/query trade-off.", "Expect edge cases for empty ranges."],
        ["Analytics over time-series windows", "Subarray-sum interview questions"],
        prereqs=["dsa-complexity-invariants"],
        meta=M(
            what="An array is indexed contiguous memory. A prefix sum is an auxiliary array where P[i] = sum of the first i elements.",
            why="Range queries are everywhere (metrics, sliding windows, 2D images). Recomputing each range is O(n); prefix sums make it O(1) after one O(n) pass.",
            how="Build P[0]=0 and P[i+1]=P[i]+a[i]. Then sum(a[l:r]) = P[r]-P[l]. The invariant is P[i] == sum of a[0:i]. For updates, use a Fenwick tree instead.",
            mnemonic="Pre-compute once, subtract twice: sum(l..r) = P[r] - P[l].",
            trace=[
                ["a = [3, 1, 4, 2]", "P = [0, 0, 0, 0, 0]", "initialise"],
                ["i=0", "P = [0, 3, 0, 0, 0]", "P[1] = P[0] + 3"],
                ["i=1", "P = [0, 3, 4, 0, 0]", "P[2] = P[1] + 1"],
                ["i=2", "P = [0, 3, 4, 8, 0]", "P[3] = P[2] + 4"],
                ["sum(1..3)", "P[3] - P[1] = 8 - 3 = 5", "a[1] + a[2] = 1 + 4"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def prefix(a):\n    out = [0]\n    for value in a:\n        out.append(out[-1] + value)\n    return out\n\ndef range_sum(p, l, r):   # sum of a[l:r]\n    return p[r] - p[l]",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "std::vector<long long> prefix(const std::vector<int>& a) {\n    std::vector<long long> p(a.size() + 1, 0);\n    for (size_t i = 0; i < a.size(); ++i) p[i + 1] = p[i] + a[i];\n    return p;\n}\nlong long rangeSum(const std::vector<long long>& p, size_t l, size_t r) {\n    return p[r] - p[l];\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static long[] prefix(int[] a) {\n    long[] p = new long[a.length + 1];\n    for (int i = 0; i < a.length; i++) p[i + 1] = p[i] + a[i];\n    return p;\n}\nstatic long rangeSum(long[] p, int l, int r) { return p[r] - p[l]; }",
                },
            ],
            interview=[
                {"q": "Find the subarray with sum k (handle negatives).",
                 "company": "Infosys", "evidence": "COMMON PATTERN"},
                {"q": "Range-sum query with updates - which structure?",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-hash-maps",
        "Hash maps and sets",
        "beginner",
        "Average O(1) lookup by key, at the cost of memory and ordering.",
        "A hash map hashes a key to a bucket and resolves collisions by chaining or open addressing. It gives average O(1) insert, lookup and delete, but loses order and can degrade to O(n) with bad hashing. Sets are maps without values. The main interview use is trading memory for time: seen-sets, frequency counts, and complement lookups.",
        ["average O(1), worst O(n)", "keys must be immutable/hashable", "trade memory for time"],
        ["Hash maps keep sorted order", "A mutable key is fine"],
        ["Expect the two-sum complement pattern.", "Expect collision and ordering awareness."],
        ["Rate limiting counters", "Deduplicating events"],
        prereqs=["dsa-arrays"],
        meta=M(
            what="A key-value structure backed by a hash table: hash the key, pick a bucket, compare keys inside.",
            why="Linear search is O(n); balanced trees are O(log n). Hashing gives O(1) average when you only need equality, which is most lookups.",
            how="Insert: compute h(key), go to bucket, append or probe. Lookup: same bucket, compare keys. Resize when the load factor gets high. Duplicates are resolved by equality after hashing.",
            mnemonic="Hash, bucket, compare - and remember order is not guaranteed.",
            trace=[
                ["insert 10", "bucket 10 % 5 = 0", "[10, -, -, -, -]"],
                ["insert 15", "bucket 0", "[10, 15, -, -, -] collision chained"],
                ["find 15", "bucket 0, compare 10 then 15", "found"],
                ["find 12", "bucket 2 empty", "not found in O(1)"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def two_sum(nums, target):\n    seen = {}                 # value -> index\n    for i, value in enumerate(nums):\n        need = target - value\n        if need in seen:      # O(1) average\n            return [seen[need], i]\n        seen[value] = i\n    return []",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "std::vector<int> twoSum(const std::vector<int>& nums, int target) {\n    std::unordered_map<int, int> seen;\n    for (int i = 0; i < (int)nums.size(); ++i) {\n        auto it = seen.find(target - nums[i]);\n        if (it != seen.end()) return {it->second, i};\n        seen[nums[i]] = i;\n    }\n    return {};\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static int[] twoSum(int[] nums, int target) {\n    Map<Integer, Integer> seen = new HashMap<>();\n    for (int i = 0; i < nums.length; i++) {\n        Integer j = seen.get(target - nums[i]);\n        if (j != null) return new int[]{j, i};\n        seen.put(nums[i], i);\n    }\n    return new int[]{};\n}",
                },
            ],
            interview=[
                {"q": "Design a rate limiter keyed by user.",
                 "company": "Accenture", "evidence": "COMMON PATTERN"},
                {"q": "Why can a hash map lookup degrade to O(n)?",
                 "company": "TCS", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-two-pointers",
        "Two pointers",
        "beginner",
        "Move two indices under an invariant to avoid a nested loop.",
        "Two pointers replaces O(n^2) pair enumeration with O(n) when a monotonic property lets you discard options. On a sorted array, if the current sum is too small you must increase the left pointer; if too large, decrease the right. The invariant is that no discarded pair can be the answer. It also covers fast/slow pointers and merging.",
        ["requires a monotonic property", "the invariant justifies each move", "sorted input is the classic case"],
        ["Two pointers work on unsorted arrays for every problem", "Both pointers always move together"],
        ["Expect the invariant and when a pointer may move.", "Expect a counterexample if the property is not monotonic."],
        ["Merging sorted streams", "Palindromic checks and dedupe"],
        prereqs=["dsa-arrays"],
        meta=M(
            what="Two indices traversing a sequence (or two sequences) with a rule that decides which one moves.",
            why="The brute force checks every pair. If moving one pointer can only improve or worsen the objective monotonically, whole regions of pairs are provably useless.",
            how="State the invariant, decide the move from the comparison, and stop when the pointers cross. Each pointer moves at most n times, so the total is O(n).",
            mnemonic="Sorted? Sum too small → left++; too big → right--. Each step discards a row.",
            trace=[
                ["[1, 2, 4, 7, 11], target 9", "l=0 r=4 sum=12", "too big, r--"],
                ["same", "l=0 r=3 sum=8", "too small, l++"],
                ["same", "l=1 r=3 sum=9", "found (2, 7)"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def pair_sum_sorted(a, target):\n    l, r = 0, len(a) - 1\n    while l < r:\n        total = a[l] + a[r]\n        if total == target:\n            return (a[l], a[r])\n        if total < target:\n            l += 1      # every pair with this l is too small\n        else:\n            r -= 1      # every pair with this r is too big\n    return None",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "std::optional<std::pair<int,int>> pairSum(const std::vector<int>& a, int target) {\n    int l = 0, r = (int)a.size() - 1;\n    while (l < r) {\n        int total = a[l] + a[r];\n        if (total == target) return std::pair{a[l], a[r]};\n        if (total < target) ++l; else --r;\n    }\n    return std::nullopt;\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static int[] pairSum(int[] a, int target) {\n    int l = 0, r = a.length - 1;\n    while (l < r) {\n        int total = a[l] + a[r];\n        if (total == target) return new int[]{a[l], a[r]};\n        if (total < target) l++; else r--;\n    }\n    return null;\n}",
                },
            ],
            interview=[
                {"q": "Container with most water - why do two pointers work?",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
                {"q": "Remove duplicates from a sorted array in place.",
                 "company": "Wipro", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-sliding-window",
        "Sliding window",
        "intermediate",
        "Maintain a window that expands and shrinks while a condition holds.",
        "A sliding window is two pointers over a contiguous range with incremental state. Expand the right edge, update the state, and while the state is invalid shrink from the left. Because each element enters and leaves once, the cost is O(n) rather than O(n^2). It works when adding/removing elements updates the state cheaply - sums, counts, distinct counts.",
        ["each element enters and leaves once", "the window state updates incrementally", "needs a monotonic validity condition"],
        ["It works for any predicate", "You can always recompute the window from scratch"],
        ["Expect the expand/shrink invariant.", "Expect the counter-based distinct window."],
        ["Rate windows over logs", "Longest substring without repeats"],
        prereqs=["dsa-two-pointers"],
        meta=M(
            what="A contiguous range [l, r) with maintained state, moved forward without ever moving l or r backwards.",
            why="Checking every subarray is O(n^2). If validity is monotonic in window size, once a window is invalid, growing it cannot make it valid again, so l can move forward permanently.",
            how="For each r: add a[r], while invalid: remove a[l], l++. Record the answer after each step. The state must support O(1) add and remove.",
            mnemonic="Expand right, fix left, never go back. Each element enters and leaves once.",
            trace=[
                ["s = abcabcbb", "r=0 window 'a'", "len 1"],
                ["r=1", "window 'ab'", "len 2"],
                ["r=2", "window 'abc'", "len 3"],
                ["r=3 'a'", "shrink to 'bca'", "len 3, l=1"],
                ["r=6", "window 'cb'", "len 2, best stays 3"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def longest_unique(s):\n    last = {}\n    best = l = 0\n    for r, ch in enumerate(s):\n        if ch in last and last[ch] >= l:\n            l = last[ch] + 1\n        last[ch] = r\n        best = max(best, r - l + 1)\n    return best",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "int longestUnique(const std::string& s) {\n    std::unordered_map<char,int> last;\n    int best = 0, l = 0;\n    for (int r = 0; r < (int)s.size(); ++r) {\n        auto it = last.find(s[r]);\n        if (it != last.end() && it->second >= l) l = it->second + 1;\n        last[s[r]] = r;\n        best = std::max(best, r - l + 1);\n    }\n    return best;\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static int longestUnique(String s) {\n    Map<Character,Integer> last = new HashMap<>();\n    int best = 0, l = 0;\n    for (int r = 0; r < s.length(); r++) {\n        char ch = s.charAt(r);\n        if (last.getOrDefault(ch, -1) >= l) l = last.get(ch) + 1;\n        last.put(ch, r);\n        best = Math.max(best, r - l + 1);\n    }\n    return best;\n}",
                },
            ],
            interview=[
                {"q": "Longest substring with at most k distinct characters.",
                 "company": "Microsoft", "evidence": "COMMON PATTERN"},
                {"q": "Minimum window substring - why is the shrink condition different?",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-binary-search",
        "Binary search and its variants",
        "intermediate",
        "Halve a monotonic search space in O(log n), on an array or on an answer.",
        "Binary search maintains a range where the answer must lie, and an invariant such as 'lo is always a candidate lower bound'. The classic off-by-one bugs come from mixing closed and half-open ranges. The same idea applies to answer-space search: if a predicate is monotonic in a candidate value, binary search the smallest value that satisfies it.",
        ["write the invariant before the loop", "use a half-open range consistently", "works on monotonic predicates, not only sorted arrays"],
        ["The array must always be sorted for any binary search", "mid = (lo + hi) / 2 is enough in every language"],
        ["Expect lower_bound/upper_bound distinctions.", "Expect an answer-space example."],
        ["Finding the first failing build", "Capacity planning with a monotonic check"],
        prereqs=["dsa-arrays"],
        meta=M(
            what="Repeatedly halve a range that is guaranteed to contain the answer, using a monotonic predicate.",
            why="Linear scan is O(n). If the predicate is monotone (false...false,true...true), each comparison discards half, giving O(log n).",
            how="Keep lo as the first possible answer and hi as one past the last. While lo < hi: mid = lo + (hi-lo)//2; if predicate(mid): hi = mid else lo = mid+1. Return lo. The invariant is predicate(hi) is true or hi is out of range, and predicate(lo-1) is false.",
            mnemonic="Half-open, find the FIRST true: hi = mid, else lo = mid + 1.",
            trace=[
                ["a = [1,3,5,7,9], target 7", "lo=0 hi=5", "mid=2 value 5 < 7"],
                ["", "lo=3 hi=5", "mid=4 value 9 >= 7"],
                ["", "lo=3 hi=4", "mid=3 value 7 >= 7"],
                ["", "lo=3 hi=3", "return 3"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def lower_bound(a, target):\n    lo, hi = 0, len(a)          # answer in [lo, hi]\n    while lo < hi:\n        mid = lo + (hi - lo) // 2\n        if a[mid] < target:\n            lo = mid + 1           # mid cannot be the answer\n        else:\n            hi = mid               # mid may be the answer\n    return lo",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "int lowerBound(const std::vector<int>& a, int target) {\n    int lo = 0, hi = (int)a.size();\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] < target) lo = mid + 1; else hi = mid;\n    }\n    return lo;  // std::lower_bound does the same\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static int lowerBound(int[] a, int target) {\n    int lo = 0, hi = a.length;\n    while (lo < hi) {\n        int mid = lo + (hi - lo) / 2;\n        if (a[mid] < target) lo = mid + 1; else hi = mid;\n    }\n    return lo;\n}",
                },
            ],
            interview=[
                {"q": "Find the minimum capacity that ships all packages in D days.",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
                {"q": "Why does mid = lo + (hi - lo) / 2 matter in Java/C++?",
                 "company": "Infosys", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-stack",
        "Stacks and monotonic stacks",
        "intermediate",
        "LIFO with O(1) push/pop; a monotonic stack finds next-greater style answers in O(n).",
        "A stack is last-in-first-out, used for recursion, parsing and undo. A monotonic stack keeps its elements ordered by popping anything that violates the order; each element is pushed and popped once, so the total is O(n). It answers 'next greater element', 'largest rectangle', and daily-temperature style questions.",
        ["each element is pushed and popped once", "the stack holds unresolved candidates", "great for next-greater/previous-smaller"],
        ["A monotonic stack sorts the array", "Stacks and queues are interchangeable"],
        ["Expect the amortised O(n) argument.", "Expect the pop condition explained."],
        ["Balanced brackets and expression parsing", "Stock span and histogram area"],
        prereqs=["dsa-arrays"],
        meta=M(
            what="LIFO collection. A monotonic stack is a stack with the extra invariant that values are increasing or decreasing from bottom to top.",
            why="Nested structures (brackets, calls, expression trees) need the most recent item first. Next-greater problems compare each element with unresolved earlier ones; the monotonic stack keeps exactly those.",
            how="For next greater: iterate left to right; while the stack is non-empty and the current value is greater than the top, pop and record the answer; push the current index. Each index is pushed and popped at most once.",
            mnemonic="While top is beaten, pop and answer. Then push. Once each, O(n).",
            trace=[
                ["[2, 1, 2, 4, 3]", "i=0 push 0", "stack [0]"],
                ["i=1 v=1", "1 < 2, push 1", "stack [0,1]"],
                ["i=2 v=2", "pop 1 (ans 2), 2 >= 2 stop", "stack [0,2]"],
                ["i=3 v=4", "pop 2, pop 0", "stack [3]"],
                ["i=4 v=3", "push 4", "stack [3,4]"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def next_greater(a):\n    out = [-1] * len(a)\n    stack = []                     # indices with no answer yet\n    for i, value in enumerate(a):\n        while stack and a[stack[-1]] < value:\n            out[stack.pop()] = value\n        stack.append(i)\n    return out",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "std::vector<int> nextGreater(const std::vector<int>& a) {\n    std::vector<int> out(a.size(), -1), st;\n    for (int i = 0; i < (int)a.size(); ++i) {\n        while (!st.empty() && a[st.back()] < a[i]) { out[st.back()] = a[i]; st.pop_back(); }\n        st.push_back(i);\n    }\n    return out;\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static int[] nextGreater(int[] a) {\n    int[] out = new int[a.length], st = new int[a.length];\n    java.util.Arrays.fill(out, -1);\n    int top = 0;\n    for (int i = 0; i < a.length; i++) {\n        while (top > 0 && a[st[top - 1]] < a[i]) out[st[--top]] = a[i];\n        st[top++] = i;\n    }\n    return out;\n}",
                },
            ],
            interview=[
                {"q": "Largest rectangle in a histogram.",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
                {"q": "Validate balanced parentheses with multiple bracket types.",
                 "company": "TCS", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-linked-list",
        "Linked lists",
        "beginner",
        "Nodes connected by pointers: O(1) rewiring, O(n) access.",
        "A linked list stores each element in a node with a pointer to the next (and optionally previous) node. Insertion and deletion given a node are O(1), but reaching index i is O(n) and cache locality is poor. The classic techniques are dummy heads, fast/slow pointers, and reversal with three pointers.",
        ["O(1) insert/delete with a node reference", "O(n) access", "dummy head removes edge cases"],
        ["Linked lists are always faster for insertion than arrays", "You can index a linked list in O(1)"],
        ["Expect pointer-rewiring order to be explained.", "Expect the cycle-detection argument."],
        ["LRU cache internals", "Merge k sorted lists"],
        prereqs=["dsa-arrays"],
        meta=M(
            what="A chain of nodes, each holding a value and a reference to the next node.",
            why="Arrays shift O(n) elements on middle insert/delete. When you already hold the node and the order is maintained by links, rewiring is O(1). LRU caches exploit this.",
            how="Reversal: keep prev, curr, next; save next, point curr to prev, advance. Fast/slow: slow moves one, fast two; if they meet there is a cycle.",
            mnemonic="Save next, flip, advance. Dummy head for deletes.",
            trace=[
                ["1 -> 2 -> 3", "prev=None curr=1", "save 2"],
                ["", "prev=1 curr=2", "1 -> None"],
                ["", "prev=2 curr=3", "2 -> 1"],
                ["", "prev=3 curr=None", "3 -> 2 -> 1"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "class Node:\n    def __init__(self, value, nxt=None):\n        self.value, self.next = value, nxt\n\ndef reverse(head):\n    prev = None\n    while head:\n        head.next, prev, head = prev, head, head.next\n    return prev\n\ndef has_cycle(head):\n    slow = fast = head\n    while fast and fast.next:\n        slow, fast = slow.next, fast.next.next\n        if slow is fast:\n            return True\n    return False",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "ListNode* reverse(ListNode* head) {\n    ListNode* prev = nullptr;\n    while (head) {\n        ListNode* next = head->next;\n        head->next = prev;\n        prev = head;\n        head = next;\n    }\n    return prev;\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static ListNode reverse(ListNode head) {\n    ListNode prev = null;\n    while (head != null) {\n        ListNode next = head.next;\n        head.next = prev;\n        prev = head;\n        head = next;\n    }\n    return prev;\n}",
                },
            ],
            interview=[
                {"q": "Detect and find the start of a cycle.",
                 "company": "Microsoft", "evidence": "COMMON PATTERN"},
                {"q": "Merge two sorted linked lists without extra space.",
                 "company": "Wipro", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
    T(
        "dsa-recursion-backtracking",
        "Recursion and backtracking",
        "intermediate",
        "Solve a smaller instance, combine, and undo choices when exploring.",
        "Recursion needs a base case and progress toward it; the call stack stores state. Backtracking is recursion over choices with pruning: make a choice, recurse, undo, try the next. It explores a decision tree, and pruning constraints early is what makes it usable.",
        ["base case plus progress", "undo state after each branch", "prune early to stay feasible"],
        ["Recursion is always slower than loops", "Backtracking is the same as brute force"],
        ["Expect the state to be restored correctly.", "Expect a pruning argument."],
        ["Generating combinations and permutations", "Sudoku and N-Queens"],
        prereqs=["dsa-stack"],
        meta=M(
            what="A function calling itself on a smaller problem; backtracking adds choose/explore/unchoose over a search tree.",
            why="Many problems have a recursive structure (trees, permutations, parsing). Backtracking reuses one state buffer instead of copying at every branch.",
            how="Identify the decision at each level, the base case, and the constraint that prunes. Mutate a shared state, recurse, then restore it exactly.",
            mnemonic="Base, choose, explore, unchoose. If it can't work, prune before recursing.",
            trace=[
                ["subsets of [1,2]", "[]", "start"],
                ["choose 1", "[1]", "recurse"],
                ["choose 2", "[1,2]", "record"],
                ["unchoose 2", "[1]", "backtrack"],
                ["unchoose 1", "[]", "next branch"],
            ],
            implementations=[
                {
                    "language": "Python",
                    "runs": "True",
                    "code": "def subsets(nums):\n    out, path = [], []\n    def walk(i):\n        if i == len(nums):\n            out.append(path.copy())\n            return\n        walk(i + 1)              # skip\n        path.append(nums[i])     # choose\n        walk(i + 1)\n        path.pop()               # unchoose\n    walk(0)\n    return out",
                },
                {
                    "language": "C++",
                    "runs": "False",
                    "code": "void walk(const std::vector<int>& a, int i, std::vector<int>& path, std::vector<std::vector<int>>& out) {\n    if (i == (int)a.size()) { out.push_back(path); return; }\n    walk(a, i + 1, path, out);\n    path.push_back(a[i]);\n    walk(a, i + 1, path, out);\n    path.pop_back();\n}",
                },
                {
                    "language": "Java",
                    "runs": "False",
                    "code": "static void walk(int[] a, int i, List<Integer> path, List<List<Integer>> out) {\n    if (i == a.length) { out.add(new ArrayList<>(path)); return; }\n    walk(a, i + 1, path, out);\n    path.add(a[i]);\n    walk(a, i + 1, path, out);\n    path.remove(path.size() - 1);\n}",
                },
            ],
            interview=[
                {"q": "N-Queens - where do you prune?",
                 "company": "Amazon", "evidence": "COMMON PATTERN"},
                {"q": "Permutations with duplicates - how do you avoid repeats?",
                 "company": "Cognizant", "evidence": "COMMON PATTERN"},
            ],
        ),
    ),
]
