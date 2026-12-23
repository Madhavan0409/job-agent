"""Deep-topic blueprints, batch CM: counting, series, articles, word senses, triage and offers.

Six full-depth entries for curriculum topics that had none: two aptitude
(permutation/probability, number series), two verbal (articles and
prepositions, synonyms and antonyms) and two behavioural (working under
pressure, salary expectations). Each follows the hand-written format - the
mechanism, real trade-offs, a runnable example with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project
drill grounded in this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "apt-permutation-probability": {
        "depth": "full",
        "intro": (
            "In one sentence: count arrangements when order matters, selections when it does not, "
            "and divide favourable outcomes by total outcomes to get a probability. This lesson goes "
            "past the formulas - the order test, the repeated-item division, why the complement is "
            "usually faster, and a runnable counter that checks every formula against brute force."
        ),
        "what": (
            "nPr counts ordered arrangements of r items from n; nCr counts unordered selections. "
            "Probability is favourable outcomes over total outcomes when the outcomes are equally "
            "likely. The hard part is not the arithmetic: it is deciding whether order matters, "
            "whether items are distinct and whether every outcome was counted exactly once."
        ),
        "why": (
            "Placement tests and interviews use these to check whether you can model a situation "
            "before calculating. The same decision - ordered or not, with or without replacement - "
            "decides whether a sampling or A/B-test argument is correct. Getting it wrong is rarely "
            "a small slip: it doubles or halves the answer, or counts one outcome twice."
        ),
        "where": [
            "Aptitude rounds in placement tests (TCS, Infosys, Wipro)",
            "Lottery odds and card questions",
            "Sampling and A/B testing intuition",
            "Word-arrangement questions with repeated letters",
            "Probability sanity checks in data work",
        ],
        "how": [
            "Read the question and apply the order test: does swapping two chosen items give a different outcome?",
            "If order matters, multiply n x (n-1) x ... for r factors: nPr.",
            "If order does not matter, divide nPr by r! because every selection was counted r! times: nCr.",
            "If repetition is allowed, every position has n choices: n^r.",
            "If items are identical (repeated letters), divide by the factorial of each repeat count.",
            "For probability, count total equally likely outcomes and favourable ones, then divide.",
            "For 'at least one', compute 1 - P(none) instead of adding the many cases.",
            "Sanity-check: 0 <= P <= 1, nCr <= nPr, and a small case by enumeration.",
        ],
        "tradeoffs": [
            "Formula vs enumeration: the formula is fast but hides mistakes; enumeration is slow but catches double counting.",
            "Ordered vs unordered: dividing by r! is cheap, but only valid if every selection was counted exactly r! times.",
            "With vs without replacement: replacement keeps n constant per step; without it the pool shrinks and the denominator changes.",
            "Complement vs direct: the complement is one case for 'at least one', but direct counting is better when 'none' is complicated.",
            "Identical items: dividing by repeat factorials is correct only when the copies are truly indistinguishable.",
            "Equally likely: P = favourable/total fails the moment outcomes have different weights - check the assumption first.",
        ],
        "architecture": [
            "question -> order? -> replacement? -> distinct items? -> count",
            "nPr = n!/(n-r)! = n x (n-1) x ... x (n-r+1)",
            "nCr = nPr/r! = n!/(r!(n-r)!)",
            "word arrangements = n! / product(repeat counts!)",
            "P(at least one) = 1 - P(none) = 1 - (1-p)^trials for independent trials",
            "check: enumerate a small version and compare",
        ],
        "worked_example": (
            "Two coins: the sample space is HH, HT, TH, TT. P(at least one head) = 1 - P(TT) = "
            "3/4. The direct count would add HH, HT and TH and must not add HH twice. LEVEL: five "
            "letters with L twice and E twice, so 5!/(2!2!) = 30, not 120. Captain and vice-captain "
            "from 10: 10 x 9 = 90 because the roles differ; a team of two: 90/2! = 45 because the "
            "pair was counted twice. Same numbers, one order decision."
        ),
        "skeleton": """from math import factorial


def nPr(n, r):
    # TODO: ordered arrangements
    ...


def nCr(n, r):
    # TODO: unordered selections
    ...


def at_least_one(p, trials):
    # TODO: use the complement
    ...


print(nPr(3, 2))
print(nCr(3, 2))
print(at_least_one(1 / 6, 2))
# TODO: cross-check with itertools.permutations and combinations
""",
        "implementation": """from itertools import combinations, permutations
from math import factorial


def nPr(n, r):
    return factorial(n) // factorial(n - r)


def nCr(n, r):
    return factorial(n) // (factorial(r) * factorial(n - r))


def at_least_one(p, trials):
    return 1 - (1 - p) ** trials


letters = "ABC"
print("ordered 2 of 3:", nPr(3, 2), len(list(permutations(letters, 2))))
print("unordered 2 of 3:", nCr(3, 2), len(list(combinations(letters, 2))))
print("word LEVEL arrangements:", factorial(5) // (factorial(2) * factorial(2)))
print("two coins, at least one head:", round(at_least_one(1 / 2, 2), 2))

p_none = (5 / 6) ** 2
p_exactly_one = 2 * (1 / 6) * (5 / 6)
p_two = (1 / 6) ** 2
print("two dice, none:", round(p_none, 4))
print("two dice, at least one six:", round(at_least_one(1 / 6, 2), 4))
print("exactly one six:", round(p_exactly_one, 4))
print("two sixes:", round(p_two, 4))
print("partition sums to:", round(p_none + p_exactly_one + p_two, 4))""",
        "line_notes": [
            "nPr is a falling product; factorial(n) // factorial(n - r) cancels exactly.",
            "nCr divides nPr by r! because each unordered choice has r! orderings.",
            "itertools is the independent check: the formula and the brute force must agree.",
            "LEVEL divides by 2! twice because L and E each repeat.",
            "The dice outcomes form a partition: none + exactly one + two sixes = 1.",
            "The complement 1 - P(none) replaces adding the at-least-one cases one by one.",
        ],
        "expected_output": """ordered 2 of 3: 6 6
unordered 2 of 3: 3 3
word LEVEL arrangements: 30
two coins, at least one head: 0.75
two dice, none: 0.6944
two dice, at least one six: 0.3056
exactly one six: 0.2778
two sixes: 0.0278
partition sums to: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A student computes P(at least one six in two rolls) as 1/6 + 1/6 = 1/3. Enumerate all "
            "36 ordered pairs and you get 11/36 = 0.3056. The events overlap at (6,6), so adding "
            "counts it twice: P(A or B) = P(A) + P(B) - P(A and B) = 1/6 + 1/6 - 1/36 = 11/36. The "
            "same double count appears when 'choose 2 of 5' is computed as 5 x 4: every pair is "
            "counted twice, so divide by 2!. Diagnose by writing the sample space for a small case "
            "and ticking each counted outcome; any tick twice means the count is wrong. Never start "
            "by changing the formula - start by listing what it is counting."
        ),
        "followups": [
            {
                "q": "When do you use nPr instead of nCr?",
                "a": "When swapping two chosen items produces a different outcome. Choosing a captain and a vice-captain from 10 is 10 x 9 = 90 because the roles differ; choosing a team of two is 90/2! = 45 because the same pair was counted twice. The test is the swap, not the words 'choose' or 'arrange' in the question.",
            },
            {
                "q": "Why is P(A or B) not always P(A) + P(B)?",
                "a": "Because the events can overlap, and the overlap is then counted twice. Subtract it: P(A or B) = P(A) + P(B) - P(A and B). With one die, P(even or greater than 4) = 3/6 + 2/6 - 1/6 = 4/6, because 6 is both even and greater than 4. Only mutually exclusive events add cleanly.",
            },
            {
                "q": "How do repeated letters change a word arrangement count?",
                "a": "Each arrangement is counted once per ordering of the identical copies, so divide by the factorial of each repeat count. LEVEL has L twice and E twice: 5!/(2!2!) = 30. Treating the copies as distinct gives 120, which overcounts by exactly 4.",
            },
            {
                "q": "Why does 'with replacement' change the formula?",
                "a": "Because the pool does not shrink: each of r positions has all n choices, giving n^r. Without replacement the second choice has n-1 options, and so on down to n-r+1. The difference explodes quickly: from 10 items, 3 picks are 1000 with replacement but 720 without.",
            },
            {
                "q": "How would you check a combinatorics answer under time pressure?",
                "a": "Use three cheap checks: bounds (0 <= P <= 1 and nCr <= nPr), a tiny case you can enumerate by hand (two coins, three letters), and symmetry (choosing r is the same as leaving out n-r). If the formula and the small case disagree, the formula was applied to the wrong model - fix the model first.",
            },
        ],
        "spoken_answer": (
            "I decide the model before the arithmetic. Does swapping two chosen items change the "
            "outcome? If yes I count ordered arrangements, nPr; if no I divide by r!, giving nCr. "
            "Then I ask whether repetition is allowed, because that decides between a shrinking pool "
            "and n^r per position. For probability I count equally likely outcomes and take "
            "favourable over total, and for 'at least one' I use the complement because the direct "
            "cases overlap. I always sanity-check with a small enumeration - two coins or three "
            "letters - because a double count is the error the formula cannot see. The order test is "
            "the whole skill; the formulas are just the bookkeeping."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/aptitude.py, apt-perm-4: why is P(at least one head) explained as 1 - P(no head) rather than by adding the cases?",
                "a": "Because the at-least-one cases overlap: HH appears in both 'first coin head' and 'second coin head'. The complement has exactly one case, TT, so 1 - 1/4 = 3/4. Adding the cases works only if you subtract the overlap, the same fix as P(A or B) = P(A) + P(B) - P(A and B). The lesson's at_least_one line is that shortcut generalised to independent trials.",
            },
            {
                "q": "apt-perm-5 asks for the distinct arrangements of LEVEL and divides 5! by 2!2!. Why is that division necessary?",
                "a": "Because 5! treats the two Ls as different objects and the two Es as different objects, so each visible arrangement is counted 2! x 2! times. Dividing removes the overcount and gives 30. The lesson's factorial(5) // (factorial(2) * factorial(2)) line is the same calculation, and the enumeration of ABC shows why formula and brute force should agree on a small case.",
            },
            {
                "q": "app/coach/content/aptitude.py, Q() stores options and correct_index, and routes.py grades with chosen_index == question.correct_index. Why an index rather than the answer text?",
                "a": "Because option text can repeat or be edited, while the index identifies exactly one option; the comparison is O(1) and cannot match the wrong duplicate. It also keeps the explanation and the correct option tied to the same list. The cost: reordering options without updating correct_index silently breaks the question, which is why the pair must be authored together.",
            },
            {
                "q": "app/coach/routes.py, _aptitude_set returns the first 10 questions by id. What is the trade-off for a probability topic?",
                "a": "The same set every attempt makes progress comparable and the page cheap, but it also means you can memorise the order, and one bad question keeps appearing. It is not a random sample of your ability. For probability - where one question can hinge on a subtle order decision - a fixed set is a weak measurement; shuffling or sampling by topic would trade comparability for coverage.",
            },
            {
                "q": "app/coach/content/math_stats.py, math-probability lists 'complement for at least one' and 'independence is a product'. Why are those different tools?",
                "a": "The complement handles overlapping 'at least one' events; the product handles independent joint events. Confusing them is the classic error: P(at least one six in two rolls) is not (1/6)^2 - that is P(two sixes). The complement answer is 1 - (5/6)^2 = 11/36, while the product of the two sixes is 1/36. Same sample space, different question.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then change the dice block to three rolls and predict "
            "P(at least one six) before running; compare with 1 - (5/6)^3. Finally explain why "
            "3 x 1/6 overcounts, using the same overlap argument as the two-roll case."
        ),
        "common_errors": [
            "Adding probabilities of events that can happen together.",
            "Using nCr when order matters, or nPr when it does not.",
            "Forgetting to divide by the factorials of repeated letters.",
            "Treating outcomes as equally likely when they are not.",
            "Reporting a probability above 1 or below 0 after an arithmetic slip.",
        ],
        "modifications": [
            "Add P(exactly k successes) for two dice and check that the three values sum to 1.",
            "Add a with-replacement counter n^r and compare it with nPr for the same n and r.",
            "Enumerate set(permutations('LEVEL')) and confirm it matches the 30 from the formula.",
        ],
        "challenge": (
            "Write a function that decides ordered vs unordered from a plain-English question by "
            "extracting phrases such as 'arranged', 'team', 'choose' and 'password', then test it "
            "on five questions and report exactly where it fails."
        ),
        "interview": [
            {"q": "How many ways can 4 people be arranged in a row, and how is that different from choosing 4?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Two coins are tossed. What is the probability of at least one head?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How many distinct arrangements of the letters of LEVEL are there?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "apt-series": {
        "depth": "full",
        "intro": (
            "In one sentence: a number series is a rule hiding in plain sight, and the reliable way "
            "to find it is to write the differences before guessing. This lesson covers the rule "
            "ladder (differences, second differences, ratios, alternating, squares and primes), why "
            "the first visible pattern can be wrong, and a small detector you can run."
        ),
        "what": (
            "A sequence of numbers generated by a rule: arithmetic (add a constant), quadratic "
            "(constant second difference), geometric (multiply by a constant), alternating (two "
            "rules taking turns), or a familiar family such as squares, cubes, primes or Fibonacci. "
            "The task is to identify the rule and extend it by one term."
        ),
        "why": (
            "Placement tests use it to measure pattern recognition under time, and the same skill "
            "shows up in data work: spotting a trend, a seasonal flip or a broken series of ids. "
            "Guessing from the first three terms is fast but unreliable; writing differences turns "
            "a guess into a hypothesis you can test against every term."
        ),
        "where": [
            "Aptitude rounds and contests",
            "Spotting a trend or an anomaly in a metric",
            "Debugging a sequence of ids, timestamps or log counts",
            "Estimating the next value before a full model is available",
        ],
        "how": [
            "Write the series and the first differences underneath it.",
            "If the first differences are constant, the rule is arithmetic.",
            "If not, write the second differences; constant means quadratic.",
            "If terms grow fast, check ratios instead: constant ratio means geometric.",
            "If signs or magnitudes alternate, split into odd and even positions.",
            "Compare terms with squares, cubes and primes (n^2 + k, n^3 + k).",
            "Test the candidate rule on every term, not just the first few.",
            "Extend one term and state the rule in words; if two rules fit, say so.",
        ],
        "tradeoffs": [
            "More rule families means more coverage, but any finite series can be fit by some polynomial - flexibility is also a trap.",
            "The simplest rule is usually intended, but 'simplest' is a judgement, not a proof.",
            "Speed comes from checking differences first; verifying against every term costs seconds and catches most wrong guesses.",
            "Integer arithmetic is fast but fails on decreasing series; fractions keep 81, 27, 9, 3 exact.",
            "Alternating rules are common in tests but invisible to a single-rule detector - the detector should say 'unknown' rather than force an answer.",
        ],
        "architecture": [
            "terms -> d1 -> d2 -> candidate rule -> verify on all terms -> next term",
            "rule families: arithmetic, quadratic, geometric, alternating, squares/cubes/primes, Fibonacci-like",
            "guard: a finite series admits many rules, so state the simplest hypothesis and its assumption",
        ],
        "worked_example": (
            "2, 6, 12, 20, 30: differences 4, 6, 8, 10 are not constant, but second differences "
            "2, 2, 2 are - so it is quadratic, and the next first difference is 12, giving 42. It "
            "is also n(n+1): 1x2, 2x3, 3x4, 4x5, 5x6. 100, 96, 88, 76: differences -4, -8, -12, "
            "so the next is -16 and the term is 60. 81, 27, 9, 3: ratios 1/3, so the next is 1. "
            "5, 10, 8, 13, 11 has no single rule: it alternates +5, -2, +5, -2, so the next is 16."
        ),
        "skeleton": """def diffs(values):
    # TODO: pairwise differences
    ...


def detect(values):
    # TODO: arithmetic, quadratic, geometric
    ...


def next_term(values, kind, step):
    # TODO: extend by the detected rule
    ...


print(detect([3, 7, 11, 15]))
""",
        "implementation": """from fractions import Fraction


def diffs(values):
    return [b - a for a, b in zip(values, values[1:])]


def detect(values):
    d1 = diffs(values)
    if len(set(d1)) == 1:
        return "arithmetic", d1[0]
    d2 = diffs(d1)
    if len(set(d2)) == 1:
        return "quadratic", d2[0]
    if all(a for a in values[:-1]):
        ratios = {Fraction(b, a) for a, b in zip(values, values[1:])}
        if len(ratios) == 1:
            return "geometric", ratios.pop()
    return "unknown", None


def next_term(values, kind, step):
    if kind == "arithmetic":
        return values[-1] + step
    if kind == "quadratic":
        return values[-1] + diffs(values)[-1] + step
    if kind == "geometric":
        return values[-1] * step
    return None


for series in ([3, 7, 11, 15], [2, 6, 12, 20, 30], [81, 27, 9, 3]):
    kind, step = detect(series)
    print(f"{series} -> {kind} {step} next: {next_term(series, kind, step)}")

trap = [5, 10, 8, 13, 11]
kind, _ = detect(trap)
if kind == "unknown":
    print(f"{trap} -> no single rule: check the alternating +5, -2")
else:
    print(f"{trap} -> {kind}")""",
        "line_notes": [
            "The first difference level is the cheapest hypothesis; check it before anything fancier.",
            "A constant second difference means the rule is quadratic, not arithmetic.",
            "Ratios are Fractions so 1/3 stays exact instead of becoming 0.333... or 0.",
            "next_term recomputes the last difference for the quadratic case, so it does not depend on stale state.",
            "The trap series is reported as unknown on purpose: a detector that always answers is lying.",
            "A finite series can be fit by infinitely many rules; this detector states only the simplest it knows.",
        ],
        "expected_output": """[3, 7, 11, 15] -> arithmetic 4 next: 19
[2, 6, 12, 20, 30] -> quadratic 2 next: 42
[81, 27, 9, 3] -> geometric 1/3 next: 1
[5, 10, 8, 13, 11] -> no single rule: check the alternating +5, -2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A student sees 1, 4, 9, 16 and jumps to 'squares' - fine, the next term is 25. But "
            "the failure is stopping at the first rule that fits the first few terms: test it on "
            "every term. 2, 6, 12, 20, 30 has two true descriptions, differences 4, 6, 8, 10 and "
            "n(n+1), and both give 42 - which is a check, not a conflict. For 100, 96, 88, 76 the "
            "differences -4, -8, -12 are easy to misread as the terms themselves; write the next "
            "difference -16 explicitly. And when a series has no single rule (5, 10, 8, 13, 11), "
            "say so and write the alternating pattern instead of forcing one. Diagnose by writing "
            "two levels of differences and checking each candidate against all terms."
        ),
        "followups": [
            {
                "q": "Why write differences before looking for a pattern?",
                "a": "Because differences turn a vague hunch into a testable claim. Most common rules - arithmetic, quadratic, alternating - become visible immediately, and a claim that fails on one term is rejected before you waste time extending it. It also stops you from pattern-matching on the first three numbers, which is where most wrong answers come from.",
            },
            {
                "q": "When do you switch from differences to ratios?",
                "a": "When the terms grow multiplicatively rather than by addition - 2, 6, 18, 54 has differences 4, 12, 36 that themselves look structured, but ratios 3, 3, 3 settle it in one line. Try ratios whenever the later terms are much larger than the earlier ones, and use fractions so a decreasing series like 81, 27, 9, 3 is handled exactly.",
            },
            {
                "q": "Can two rules fit the same series?",
                "a": "Yes - any finite series can be interpolated by a polynomial, so ambiguity is inherent. 2, 6, 12, 20, 30 is both 'differences 4, 6, 8, 10' and n(n+1); they agree on the next term, so the answer is safe. When two rules disagree, state the assumption or ask for more terms. The honest move is to name the simplest rule and admit it is a hypothesis.",
            },
            {
                "q": "How do you handle a decreasing series like 81, 27, 9, 3?",
                "a": "Use ratios as fractions: 27/81 = 9/27 = 3/9 = 1/3, so the next term is 1. Integer division would give 0 for 27 // 81 and destroy the pattern. The same caution applies to any series that shrinks: write the ratio, not the quotient.",
            },
            {
                "q": "What is the fastest way to recognise squares and cubes?",
                "a": "Memorise squares to 30, cubes to 15 and primes to 50, then check whether the terms sit near one of them (n^2 + k, n^3 - k). 2, 5, 10, 17, 26 is n^2 + 1; 1, 4, 9, 16 is n^2; 2, 3, 5, 7, 11 is primes. Recognising the family is faster than differencing when the gaps themselves are irregular.",
            },
        ],
        "spoken_answer": (
            "I write the terms and the first differences underneath. If the differences are constant "
            "it is arithmetic. If not, I write second differences - constant means quadratic - or "
            "switch to ratios when the terms grow fast, using fractions so a decreasing series stays "
            "exact. Then I check alternating patterns by splitting odd and even positions, and compare "
            "with squares, cubes and primes. Whatever rule I find, I test it against every term before "
            "extending, because the first visible pattern is often only a coincidence on the first "
            "three terms. If no single rule fits, I say so and give the alternating description "
            "instead of forcing one. That is the same discipline I use on a metric that looks like a "
            "trend but might be a seasonal flip."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/aptitude.py, apt-series stores d1, d2, d3 as its formulas. Why does the lesson detector stop at d2?",
                "a": "Because a constant second difference already identifies a quadratic; d3 would only be needed for a cubic. The topic lists d1 to d3 as a general ladder, not a requirement. Each extra level costs arithmetic and increases the chance of fitting noise, so stop at the first level that is constant across all terms.",
            },
            {
                "q": "apt-series-1 explains 2, 6, 12, 20, 30 as differences 4, 6, 8, 10, 12 and also as n(n+1). Why give two rules?",
                "a": "Because both explain every term and agree on the next value; showing both is a check, not confusion. When two rules disagree, the series is ambiguous and you need a stated assumption or more terms. The repo's explanation models the honest habit: name the rule, name the alternative, confirm where they agree.",
            },
            {
                "q": "apt-series-5 explains 81, 27, 9, 3 by ratio 1/3. Why is a fractional ratio better than 'divide by 3'?",
                "a": "They are the same operation, but a fractional ratio generalises: it composes, it stays exact, and it detects the rule with the same code as a growing series. Integer division would turn 27 // 81 into 0 and destroy the pattern, which is exactly the bug the lesson's Fraction lines avoid.",
            },
            {
                "q": "app/coach/routes.py, _aptitude_set orders by id and limits to 10. Why does that matter for practising series?",
                "a": "Because the same ten questions appear in the same order on every attempt, so your score measures memory of the set as much as pattern skill. It is deterministic and cheap - and comparable across attempts - but it is not a sample of your ability. Shuffling would trade that comparability for coverage, which is a reasonable trade for a timed aptitude topic.",
            },
            {
                "q": "app/coach/progress.py, grade_revision resets a failed item to a one-day interval and lowers its ease. Why is that the right response to a wrong series answer?",
                "a": "Because a wrong answer is evidence that retrieval failed, and a long interval would let the rule fade further. Resetting repetitions and scheduling tomorrow forces a short relearning cycle; once the answer is correct and confident, the interval climbs 1 day, 3 days, then multiplies by ease up to a 120-day cap. The ease penalty means a topic you keep missing keeps coming back faster.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then add 1, 1, 2, 3, 5, 8 to the series list and explain why "
            "the detector prints unknown - the Fibonacci rule is not one of its families. Finally "
            "add a rule for it and check that the other three verdicts do not change."
        ),
        "common_errors": [
            "Stopping at the first pattern that fits the first few terms.",
            "Assuming every series is arithmetic when the differences are irregular.",
            "Using integer division on a decreasing series and losing the ratio.",
            "Ignoring alternating rules because odd and even positions were never split.",
            "Extending a rule that was never checked against the last term.",
        ],
        "modifications": [
            "Add a Fibonacci-style rule (each term is the sum of the two before) and re-run.",
            "Add a check for n^2 + k: subtract the nearest square and see whether the remainder is constant.",
            "Print all candidate rules that fit, not only the first, and flag ambiguity.",
        ],
        "challenge": (
            "Take five series questions from the aptitude bank, hide the explanations, and solve "
            "each by writing two levels of differences. Then compare your rule with the stored "
            "one; for every disagreement, decide whether the series was ambiguous or your rule was "
            "wrong."
        ),
        "interview": [
            {"q": "Find the next term: 2, 6, 12, 20, 30, ?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Find the next term: 3, 6, 11, 18, 27, ?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What comes next: 81, 27, 9, 3, ?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "verbal-prepositions-articles": {
        "depth": "full",
        "intro": (
            "In one sentence: a/an follows the sound of the next word, the marks something specific, "
            "and prepositions are chunks you memorise rather than translate. This lesson covers the "
            "exception lists that matter, why translation is the main source of error, and a small "
            "checker that tests articles and verb-preposition chunks."
        ),
        "what": (
            "Article choice (a, an, the, or none) and preposition choice at fixed collocations. "
            "Sound: 'a, no - an hour' versus 'a university'. Specificity: 'the report I sent' versus "
            "'reports are useful'. Chunks: good at, responsible for, depend on, engaged in. The "
            "grammar is small; the idiomatic list is long."
        ),
        "why": (
            "These are high-frequency, low-ambiguity marks in placement tests, and they decide "
            "whether a cover letter or a document reads as careless. Translation from your first "
            "language is the main source of error because prepositions rarely map one-to-one - "
            "'good in maths' sounds right if your language uses 'in' for skill."
        ),
        "where": [
            "Placement-test grammar sections",
            "Cover letters and email",
            "Technical documentation ('depends on', 'responsible for')",
            "Spoken interviews, where the wrong preposition costs a beat",
        ],
        "how": [
            "Say the phrase aloud: a/an follows the sound (an hour, a university, an MBA).",
            "Ask whether the noun is specific or already mentioned: use the.",
            "For a general plural or an uncountable, use no article.",
            "Learn whole preposition chunks, not isolated words.",
            "When unsure, recall a full sentence that contains the chunk.",
            "Do not translate the preposition from your first language.",
            "Check the verb's pattern: discuss the issue, explain the result (no about).",
        ],
        "tradeoffs": [
            "Sound rule vs spelling: the exception list is short but must be memorised - 'an hour' and 'a university' are both contrary to the written vowel.",
            "Specific vs general: 'the cats in the yard' names a specific group, while 'cats are independent' is a general claim.",
            "Idiom vs logic: 'good at' is not more logical than 'good in' - usage wins, and logic is a poor guide.",
            "Dialect variation: 'on the weekend' (American) vs 'at the weekend' (British); pick one and be consistent.",
            "Over-correction: dropping articles everywhere is as wrong as adding them everywhere.",
            "Fixed chunks vs productive rules: memorising 'responsible for' is reliable, inferring it from 'responsibility' is not.",
        ],
        "architecture": [
            "phrase -> sound of the first word -> a/an; specificity -> the/zero",
            "preposition -> head word (verb or adjective) -> stored chunk",
            "error -> translation from L1 -> wrong chunk -> fix by recalling the chunk",
            "test -> MCQ options -> one intended rule per option set",
        ],
        "worked_example": (
            "'an hour' because the h is silent; 'a university' because it starts with the 'y' "
            "sound; 'an MBA' because M is pronounced 'em'; 'a European' because it is 'yoo'. "
            "'good at', not 'good in'; 'responsible for'; 'depend on'; 'engaged in' a task. The "
            "repo's own rule line states it exactly: an + vowel sound (an hour, an MBA); a + "
            "consonant sound (a university)."
        ),
        "skeleton": """VOWEL_SOUND = ("hour", "honest", "mba")
CONSONANT_SOUND = ("university", "user", "european")


def article(word):
    # TODO: sound first, spelling second
    ...


CHUNKS = {"good": "at", "responsible": "for", "depend": "on"}


def check(head, used):
    # TODO: compare with the stored chunk
    ...


for word in ("hour", "university", "MBA"):
    print(article(word), word)
print(check("good", "in"))
""",
        "implementation": """VOWEL_SOUND = ("hour", "honest", "honour", "heir", "mba", "fbi", "x-ray")
CONSONANT_SOUND = ("university", "user", "useful", "european", "one", "uniform")


def article(word):
    w = word.lower()
    if w.startswith(VOWEL_SOUND):
        return "an"
    if w.startswith(CONSONANT_SOUND):
        return "a"
    return "an" if w[0] in "aeiou" else "a"


CHUNKS = {
    "good": "at",
    "responsible": "for",
    "depend": "on",
    "engaged": "in",
}


def check(head, used):
    expected = CHUNKS.get(head)
    if expected is None:
        return f"{head} {used}: no chunk stored"
    return f"{head} {used}: ok" if used == expected else f"{head} {used}: use {expected}"


for word in ("hour", "university", "MBA", "European", "apple", "one-off"):
    print(article(word) + " " + word)
for head, used in (("good", "in"), ("responsible", "of"), ("depend", "in"), ("engaged", "in")):
    print(check(head, used))""",
        "line_notes": [
            "startswith takes a tuple, which keeps the exception lists readable.",
            "The sound lists win before the spelling heuristic: hour starts with h but has a vowel sound.",
            "The fallback checks the first letter only because no exception matched.",
            "The chunk table is keyed by the head word you already said, not by a translation.",
            "check() prints the expected chunk, so a wrong answer teaches the right one.",
            "The pairs include three wrong prepositions and one right one, so the output shows both the correction and the confirmation.",
        ],
        "expected_output": """an hour
a university
an MBA
a European
an apple
a one-off
good in: use at
responsible of: use for
depend in: use on
engaged in: ok""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A learner writes 'an university' and 'discuss about the issue'. Both are "
            "translation-driven: the article follows the written vowel, and the preposition "
            "follows the verb's meaning in the first language. Diagnose by saying the phrase aloud "
            "(yoo-niversity, so 'a') and by checking the verb's pattern - discuss takes an object "
            "directly, and the repo's own grammar rules flag 'explain about'. Fix by storing the "
            "whole chunk ('a university', 'discuss the issue', 'explain the result'), not the "
            "isolated word, and re-test inside a full sentence, because that is where the error "
            "appears."
        ),
        "followups": [
            {
                "q": "Why is it 'an hour' but 'a university'?",
                "a": "Because the choice follows the sound, not the spelling. 'Hour' begins with a vowel sound (the h is silent), so 'an'; 'university' begins with the 'y' sound, so 'a'. The same logic gives 'an MBA' (M is 'em') and 'a European' ('yoo'). Say it aloud before deciding.",
            },
            {
                "q": "When do you use 'the' and when no article?",
                "a": "Use 'the' for something specific or already mentioned: 'the report I sent'. Use no article for a general plural or an uncountable: 'reports are useful', 'water boils at 100 degrees'. 'A/an' introduces one unspecified item. If you can point at it, use 'the'; if you mean the category, drop the article.",
            },
            {
                "q": "Why 'good at' and not 'good in'?",
                "a": "Because English stores it as a chunk: good at a skill, good in a place or field ('good in the interview' is about the situation). There is no semantic rule that predicts it - usage does. Learn the whole phrase and recall a sentence that contains it rather than translating from your first language.",
            },
            {
                "q": "How do you handle 'discuss about'?",
                "a": "Drop 'about': discuss is transitive, so 'discuss the issue'. The same pattern applies to 'explain the result' (not 'explain about'), 'enter the room' (not 'enter into' for a physical room), and 'emphasise the point'. The repo's grammar rules flag 'explain about' explicitly because it is a frequent, high-precision error.",
            },
            {
                "q": "Is it 'in the weekend' or 'on the weekend'?",
                "a": "Neither 'in' in standard usage: American English says 'on the weekend', British English says 'at the weekend'. This is dialect, not logic - pick the variant of your audience and stay consistent. Interview answers are spoken, so the safe move is to say 'this weekend' and avoid the preposition entirely.",
            },
        ],
        "spoken_answer": (
            "For articles I go by sound first: an hour, an MBA, but a university and a European. "
            "Then I ask whether the noun is specific - the report I sent - or general - reports are "
            "useful - and only use an article in the first case. For prepositions I do not reason "
            "from meaning, because English stores them as chunks: good at, responsible for, depend "
            "on, engaged in. I recall a full sentence with the chunk and check the verb's pattern - "
            "discuss the issue, not discuss about it. The main error source is translating from my "
            "first language, so I never trust the literal mapping. In a document I read the sentence "
            "aloud, because the wrong article or preposition is usually audible before it is "
            "explainable."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/verbal.py stores rules such as 'an + vowel sound (an hour, an MBA); a + consonant sound (a university)'. Why keep rules separate from the explanation?",
                "a": "The explanation is prose for a human reading the topic; rules are short checkable lines the page can show as a checklist and other code can reuse. They also make the exception explicit instead of burying it. It is the same split the lesson uses: a sound list for the exceptions and one heuristic for the rest.",
            },
            {
                "q": "app/coach/evaluation.py, GRAMMAR_RULES includes the regex for 'explain about' with the message 'Use explain without about'. Why is that a grammar signal rather than a content signal?",
                "a": "It is a fixed local pattern - the verb's subcategorisation - so it can be checked without understanding the answer. The list is deliberately small: each rule is a high-precision error, not a style preference. It costs a few clarity points, but it never decides technical correctness, which is exactly the right scope for a surface rule.",
            },
            {
                "q": "verbal.py lists the misconception 'An hour uses a because h is a consonant letter'. Why state the wrong belief in full instead of just the rule?",
                "a": "Because the learner's error is a wrong reason, not a missing fact; naming the reason lets them recognise it in their own thinking. The correction then replaces it: h is a letter, not a sound. A misconception list is more useful than a second statement of the rule because it predicts which sentence will trip you up.",
            },
            {
                "q": "app/coach/routes.py, verbal_submit labels an unanswered question 'Not answered' but still counts it as incorrect in the score. Why both?",
                "a": "The score is correct over total, so an unattempted question cannot be credited as correct. But the review page must distinguish a wrong choice from no choice, or a test where you skipped a question would look like a deliberate answer. The explicit chosen_index is not None guard documents that intent, and the display branch is what the student actually reads.",
            },
            {
                "q": "verbal.py's Q() sets must_mention to the exact correct option text. What does that assume about a free-text answer?",
                "a": "It assumes you will use the option's wording. A correct answer phrased with a different word may miss the required phrase - which is the synonym problem in evaluation.py: _phrase_present handles morphology (grounding/grounded) but not different roots. The rubric is a floor, not a judge of meaning; the human or the model still has to decide whether the idea is there.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then add 'hotel' and 'umbrella' to the article loop and "
            "predict them before running - both are regular vowel sounds, so the fallback should "
            "handle them. Finally add 'herb' and explain why it depends on dialect: 'an herb' in "
            "American English, 'a herb' in British English, because the h is silent in one and not "
            "the other."
        ),
        "common_errors": [
            "Choosing a/an by spelling instead of sound.",
            "Adding 'the' to general plurals and uncountables.",
            "Translating the preposition from your first language.",
            "Using 'discuss about' or 'explain about'.",
            "Being inconsistent with dialect variants such as on/at the weekend.",
        ],
        "modifications": [
            "Add a sentence-level check: find the article before each noun and report it.",
            "Expand CHUNKS with ten verb-preposition pairs you have actually got wrong.",
            "Add a dialect flag so 'at the weekend' and 'on the weekend' are both accepted but reported.",
        ],
        "challenge": (
            "Take one page of your own writing, mark every article and preposition, and justify each "
            "one by sound, specificity or chunk. For every mark you cannot justify, look up the "
            "chunk and rewrite the sentence."
        ),
        "interview": [
            {"q": "Fill in: I waited ___ an hour for ___ university bus.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Which is correct: good in maths or good at maths?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Correct the sentence: She is responsible of the deployment.", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    "verbal-synonyms-antonyms": {
        "depth": "full",
        "intro": (
            "In one sentence: a synonym is not a word with the same dictionary entry - it is a word "
            "that fits the exact sense, register and context of the sentence. This lesson covers "
            "polysemy, gradable vs absolute opposites, and a small sense-chooser that shows why "
            "'fine' and 'bank' cannot be replaced blindly."
        ),
        "what": (
            "Choosing synonyms and antonyms by sense. Many words have several senses ('fine' can be "
            "excellent or a penalty), so the context decides which meaning is active. Antonyms come "
            "in kinds: gradable pairs have a middle (hot/cold, with warm between), absolute pairs do "
            "not (alive/dead, true/false). Register - formal, casual, technical - is part of meaning."
        ),
        "why": (
            "Placement tests use it to check whether you read the whole sentence or just match a "
            "familiar word. The same skill matters in technical writing: 'notorious' is not a neutral "
            "substitute for 'famous', and 'cheap' has two different opposites depending on whether "
            "you mean price or quality. A thesaurus without context produces sentences that are "
            "grammatical and wrong."
        ),
        "where": [
            "Placement-test vocabulary sections",
            "Reading a technical article precisely",
            "Writing documentation and review comments",
            "Interview answers, where the wrong word changes what you claim",
        ],
        "how": [
            "Read the whole sentence and identify the sense of the target word.",
            "Replace the word with each option and reread - the sentence must still mean the same thing.",
            "Check register: does the option sound inflated or too casual for the context?",
            "For antonyms, ask whether the pair is gradable or absolute.",
            "Remember that negating a gradable word does not give the opposite: not hot can be warm.",
            "Eliminate options that change the topic, the tone or the strength of the claim.",
            "When two options survive, choose the one that keeps the original sentence's implication.",
        ],
        "tradeoffs": [
            "Exact synonym vs near synonym: the exact one preserves the sentence, the near one sounds right but shifts the claim.",
            "Context vs dictionary: the dictionary lists senses; only the sentence selects one.",
            "Gradable vs absolute: treating 'not happy' as 'sad' is wrong when the neutral middle is available.",
            "Register vs simplicity: a fancier word can be correct but out of place; plain words are safer in an interview.",
            "One-word opposite vs phrase: sometimes the honest antonym is a phrase ('not yet decided'), not a single word.",
            "Memorising pairs vs learning sentences: pairs are fast to revise but fragile; sentences transfer.",
        ],
        "architecture": [
            "sentence -> sense of the target word -> candidate options -> replace and reread -> register check",
            "antonym -> pair type (gradable/absolute) -> does negation entail the opposite?",
            "word -> multiple senses -> context clues select one",
        ],
        "worked_example": (
            "'The food was fine' selects the quality sense - fine means acceptable or good - so "
            "'excellent' is closer than 'penalty'. 'He paid a fine' selects the noun sense, so "
            "'penalty' is right and 'excellent' is nonsense. 'Hot' and 'cold' are gradable: warm "
            "sits between, so 'not hot' does not mean 'cold'. 'Alive' and 'dead' are absolute: "
            "'not alive' does mean 'dead'. Same word pair on paper, different logic."
        ),
        "skeleton": """SENSE_CLUES = {
    "fine": {"excellent": ("great", "good", "food"), "penalty": ("paid", "court")},
    "bank": {"river": ("river", "water"), "finance": ("loan", "account")},
}


def choose_sense(word, sentence):
    # TODO: score each sense by clue words found in the sentence
    ...


for word, sentence in (("fine", "The food was fine."), ("fine", "He paid a fine.")):
    print(word, sentence, choose_sense(word, sentence))
""",
        "implementation": """SENSE_CLUES = {
    "fine": {
        "excellent": ("great", "good", "okay", "food"),
        "penalty": ("paid", "court", "money", "ticket"),
    },
    "bank": {
        "river": ("river", "water", "boat"),
        "finance": ("loan", "account", "money"),
    },
}


def choose_sense(word, sentence):
    words = set(sentence.lower().replace(".", "").split())
    scores = {sense: len(words & set(clues)) for sense, clues in SENSE_CLUES[word].items()}
    best = max(scores.values())
    if best == 0:
        return "unknown"
    return sorted(s for s, score in scores.items() if score == best)[0]


for word, sentence in (
    ("fine", "The food was fine."),
    ("fine", "He paid a fine at court."),
    ("bank", "We sat by the river bank."),
    ("bank", "The bank approved the loan."),
):
    print(f"{word} | {sentence} -> {choose_sense(word, sentence)}")

GRADABLE = {frozenset({"hot", "cold"}), frozenset({"happy", "sad"})}
ABSOLUTE = {frozenset({"alive", "dead"}), frozenset({"true", "false"})}


def antonym_kind(a, b):
    pair = frozenset({a, b})
    if pair in GRADABLE:
        return "gradable (middle ground exists)"
    if pair in ABSOLUTE:
        return "absolute (no middle ground)"
    return "unclassified"


for a, b in (("hot", "cold"), ("happy", "sad"), ("alive", "dead"), ("true", "false")):
    print(f"{a} / {b} -> {antonym_kind(a, b)}")
print("not hot does not mean cold: it can be warm")""",
        "line_notes": [
            "The clue lists are a toy model of context - each sense owns the words that tend to appear with it.",
            "Scoring by intersection is deliberately simple; real sense disambiguation needs far more.",
            "sorted() makes ties deterministic and alphabetical instead of depending on dict order.",
            "The unknown branch is honest: no clue is not evidence for the first sense.",
            "frozenset makes an antonym pair order-independent: hot/cold and cold/hot are one pair.",
            "Gradable and absolute differ in whether negation entails the opposite - the last line states the consequence.",
        ],
        "expected_output": """fine | The food was fine. -> excellent
fine | He paid a fine at court. -> penalty
bank | We sat by the river bank. -> river
bank | The bank approved the loan. -> finance
hot / cold -> gradable (middle ground exists)
happy / sad -> gradable (middle ground exists)
alive / dead -> absolute (no middle ground)
true / false -> absolute (no middle ground)
not hot does not mean cold: it can be warm""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A student replaces 'notorious' with 'famous' because a thesaurus gave it as a synonym. "
            "Both mean well known, but notorious carries disapproval - the sentence now praises "
            "where it meant to warn. Diagnose by rereading the whole sentence after the swap and "
            "asking what it now implies, not just what it now denotes. The same test catches "
            "'cheap' (price vs quality: opposite 'expensive' vs 'well-made') and 'fine' (quality vs "
            "penalty). For antonyms, check the pair type: if a middle exists, negating one side does "
            "not give the other. Fix by choosing the sense first, then the word."
        ),
        "followups": [
            {
                "q": "Why is 'fine' a good example of polysemy?",
                "a": "Because one spelling carries unrelated senses - an adjective meaning acceptable or excellent, a noun meaning a penalty, and a verb meaning to charge someone. The sentence selects the sense: 'the food was fine' versus 'he paid a fine'. A synonym chosen for one sense is nonsense in the other, which is exactly why the sense-chooser scores clue words instead of the word alone.",
            },
            {
                "q": "What is the difference between a gradable and an absolute antonym?",
                "a": "Gradable pairs have a middle and accept degree words: hot/cold (warm between, 'very hot'), happy/sad (neutral between). Absolute or complementary pairs have no middle: alive/dead, true/false - something is one or the other, and 'very dead' is a joke, not a degree. The practical consequence: negating a gradable word does not entail the opposite, while negating an absolute one usually does.",
            },
            {
                "q": "Why can 'not happy' not be treated as 'sad'?",
                "a": "Because 'not happy' includes the neutral middle - you can be neither happy nor sad. Treating the negation as the opposite is the same error as assuming 'not hot' means 'cold'. In an interview answer, this matters: 'not satisfied with the result' is weaker than 'disappointed', and the difference changes how your claim reads.",
            },
            {
                "q": "How do you use a thesaurus without getting a wrong synonym?",
                "a": "Use it as a candidate list, not an answer key: look up the word, take the options that belong to the same sense, then replace and reread the whole sentence. Check register (formal/casual), strength (like/dislike/loathe) and connotation (famous/notorious). If the sentence's implication changes, the synonym is wrong even if the dictionary lists it.",
            },
            {
                "q": "What makes a synonym pair 'good enough' for a multiple-choice question?",
                "a": "The pair must share one sense in the sentence's context, the same register, and the same strength - and the distractors must fail for exactly one clear reason. If two options are both defensible, the item is ambiguous, not clever. Good test items have one option that survives the reread and others that fail on sense, register or polarity.",
            },
        ],
        "spoken_answer": (
            "I treat a synonym as a word that fits the sentence, not as a word with the same "
            "dictionary entry. First I identify the sense - 'fine' in 'the food was fine' is "
            "quality, in 'he paid a fine' it is a penalty - then I replace the word and reread the "
            "whole sentence to see whether the meaning survived. I check register and strength too, "
            "because 'famous' and 'notorious' differ in connotation even though both mean well "
            "known. For antonyms I ask whether the pair is gradable or absolute: with hot and cold "
            "there is warm in between, so 'not hot' is not 'cold'; with alive and dead there is no "
            "middle, so negation does give the opposite. And I eliminate any option that changes the "
            "topic or the tone, even if it looks like the biggest word."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/verbal.py lists the misconception 'Two synonyms are interchangeable everywhere'. Why store a misconception as content instead of only correcting it in prose?",
                "a": "The misconception is the trap itself - a short, memorable wrong belief - and the explanation corrects it. In the mentor blueprint these entries become the trade-offs and common errors, so the data structure drives teaching, not just storage. Naming the wrong belief is more useful than repeating the right one because it predicts which sentence will trip you up.",
            },
            {
                "q": "app/coach/evaluation.py, _phrase_present stems words before comparing. How does that help with synonyms, and where does it stop?",
                "a": "It normalises morphology: grounding/grounded and cite/citations count as the same idea because the stem matches. It cannot map different roots - 'reference' and 'cite' stay different - and it does not know register or sense. So it is a light tolerance for word forms, not a thesaurus; that is why the rubric still lists must_mention phrases explicitly.",
            },
            {
                "q": "verbal.py's Q() sets must_mention to the exact answer text and keywords to [answer, topic]. What does that assume about a free-text answer?",
                "a": "It assumes you will use the option's wording. A correct answer phrased with a synonym may miss the required phrase - exactly the interchangeability myth the topic warns about. The rubric is a floor, not a judge of meaning; a human or a model still has to decide whether the idea is present, and the value of must_mention is that it is cheap and predictable.",
            },
            {
                "q": "evaluation.py, _negated_claim checks whether a phrase appears inside a negated clause. Why does that matter for antonyms?",
                "a": "Because 'it does not eliminate hallucination' contains the phrase 'eliminate hallucination' but asserts the opposite. Without the negation window, an honest limitation would be scored as an overclaim - punishing a candidate for being precise. It is the code-level version of the antonym lesson: the same words with 'not' flip polarity, and a matcher that ignores polarity gets the meaning exactly backwards.",
            },
            {
                "q": "verbal.py's topic says 'register matters'. What is register, concretely?",
                "a": "The formality and audience fit of a word: 'kids', 'children' and 'minors' denote young people but suit a blog, a report and a legal text respectively. A synonym that changes register can be grammatically right and pragmatically wrong - 'utilise' where 'use' is natural sounds inflated in an interview. Sense, register and strength are three separate checks, and the sentence is the only place where all three are visible.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then add the sentence 'The ticket was fine.' and predict "
            "which sense wins: 'ticket' is a clue for penalty, while the quality sense has no clue "
            "word in that sentence. Explain the verdict from the clue counts, then add a "
            "tie-breaking rule and show what changes."
        ),
        "common_errors": [
            "Matching the topic of the sentence instead of the exact sense.",
            "Ignoring connotation: famous vs notorious.",
            "Treating 'not X' as the antonym of a gradable X.",
            "Choosing a synonym that changes the strength of the claim.",
            "Using an inflated word in a casual register.",
        ],
        "modifications": [
            "Add a third 'fine' sentence with no clue words and check that it prints unknown.",
            "Add a register tag to each synonym and reject options whose tag does not match the sentence.",
            "Add a strength score (mild/neutral/strong) and show how 'dislike' differs from 'loathe'.",
        ],
        "challenge": (
            "Take ten words you have actually misused, write one sentence per sense, and build a "
            "small sense table like the lesson's. Then have a friend write sentences you have not "
            "seen and check which ones your table gets wrong."
        ),
        "interview": [
            {"q": "Give a synonym for 'fine' in: The food was fine.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What is the opposite of 'hot', and why is it not always 'cold'?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Choose the correctly used word: famous / notorious in a sentence about trust.", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-deadline": {
        "depth": "full",
        "intro": (
            "In one sentence: working under pressure is triage and communication, not overtime - you "
            "rank by impact, fit the work to real capacity, cut scope deliberately and say what you "
            "cut. This lesson covers the triage decision, a runnable capacity planner, and the "
            "follow-ups an interviewer uses to check whether you actually did it."
        ),
        "what": (
            "A structured answer about a deadline: how you triaged (impact and deadline), what you "
            "communicated and to whom, what you deliberately cut, and how you protected correctness. "
            "It is a story with a decision and an outcome, not a claim that you thrive on pressure."
        ),
        "why": (
            "Because every team has more work than capacity, and the interviewer wants to see that you "
            "make the trade-off visible instead of hiding it in longer hours. Overtime is not a "
            "strategy: it delays the decision, burns people and usually trades correctness for the "
            "appearance of speed. A clear triage story shows judgement you can repeat."
        ),
        "where": [
            "Shipping before a demo or a release",
            "A production incident with a clock running",
            "Coursework and placement season running in parallel",
            "Any sprint where the requested hours exceed the available ones",
        ],
        "how": [
            "List the tasks with an impact estimate, an effort estimate and a deadline.",
            "Rank by impact first, deadline as a tiebreak - then challenge the ranking.",
            "Compute requested hours against real capacity, not the hours you wish you had.",
            "Fit tasks until capacity is full; the rest is explicitly not planned.",
            "Communicate early: what will ship, what slips, and the new date.",
            "Cut scope before cutting quality: a smaller correct feature beats a broken full one.",
            "End with the outcome and what you would do differently.",
        ],
        "tradeoffs": [
            "Impact-first can starve a hard deadline; deadline-first can polish a demo while a login stays broken.",
            "Doing everything means dropping correctness or health - the cost is real even when it is invisible.",
            "Cutting scope needs stakeholder agreement; silently dropping a task destroys trust.",
            "Communicating early costs a hard conversation now and saves a much harder one later.",
            "Overtime can rescue one short crunch, but as a habit it makes estimates meaningless.",
            "A simple impact score is transparent but subjective; a precise score is not more objective, just harder to argue with.",
        ],
        "architecture": [
            "tasks -> (impact, hours, deadline) -> ordered list -> capacity cut -> planned + dropped",
            "communication: planned, dropped, new date, reason",
            "quality guard: what is tested before shipping, what is explicitly deferred",
            "retro: estimate vs actual, which cut was right",
        ],
        "worked_example": (
            "Four tasks request 14 hours and you have 6. Ranked by impact, the login bug (3h), "
            "demo slides (2h) and code review (1h) fill the capacity exactly; the refactor (8h) is "
            "dropped and must be negotiated, not silently forgotten. Notice that the refactor is "
            "not urgent, but if it had a hard deadline the ranking would need to change - which is "
            "why the ranking is a decision to defend, not a formula to trust."
        ),
        "skeleton": """TASKS = [
    {"name": "login bug", "impact": 5, "hours": 3, "deadline": 1},
    {"name": "demo slides", "impact": 3, "hours": 2, "deadline": 1},
]
CAPACITY = 6


def triage(tasks, capacity):
    # TODO: order, fill, track dropped
    ...


# TODO: print requested vs capacity and the plan
""",
        "implementation": """TASKS = [
    {"name": "login bug", "impact": 5, "hours": 3, "deadline": 1},
    {"name": "demo slides", "impact": 3, "hours": 2, "deadline": 1},
    {"name": "code review", "impact": 3, "hours": 1, "deadline": 2},
    {"name": "refactor", "impact": 2, "hours": 8, "deadline": 5},
]
CAPACITY = 6


def triage(tasks, capacity):
    ordered = sorted(tasks, key=lambda t: (-t["impact"], t["deadline"], t["name"]))
    planned, dropped, used = [], [], 0
    for task in ordered:
        if used + task["hours"] <= capacity:
            planned.append(task["name"])
            used += task["hours"]
        else:
            dropped.append(task["name"])
    return planned, dropped, used


requested = sum(task["hours"] for task in TASKS)
planned, dropped, used = triage(TASKS, CAPACITY)
print("requested hours:", requested, "capacity:", CAPACITY)
print("planned:", planned, "used:", used)
print("dropped:", dropped)
print("negotiate:", ", ".join(dropped) or "nothing")""",
        "line_notes": [
            "The sort is impact-first with deadline as a tiebreak - a policy, not a law, and it should be challenged.",
            "The capacity check is per task, so a large task can be dropped while a smaller one fits.",
            "used tracks the filled capacity and is printed to show that the plan is exactly full, not over.",
            "dropped is a separate list so the cut is explicit and can be negotiated.",
            "The last line turns a silent drop into a conversation.",
        ],
        "expected_output": """requested hours: 14 capacity: 6
planned: ['login bug', 'demo slides', 'code review'] used: 6
dropped: ['refactor']
negotiate: refactor""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A student's answer is 'we shipped it because I worked 80 hours'. That is not a "
            "triage story, and the interviewer hears that the plan was unreliable. Diagnose by "
            "asking what would have been cut if the hours were not available - if there is no "
            "answer, no decision was made. The second failure is the silent drop: the refactor "
            "disappeared from the plan without telling anyone, so a stakeholder discovers it later. "
            "Fix by printing the dropped list and negotiating it explicitly. The third failure is "
            "cutting quality instead of scope: tests removed to make the demo - which is exactly "
            "the trade the topic says to avoid."
        ),
        "followups": [
            {
                "q": "How do you decide what to cut when everything is urgent?",
                "a": "I rank by impact - what breaks or blocks the most people - and use the deadline as a tiebreak, then I show the ranking to the person who owns the outcome so they can overrule it. Cutting is a decision with an owner, not a private guess. If two tasks are genuinely equal, I prefer the one that unblocks someone else, and I say why.",
            },
            {
                "q": "What do you communicate, and when?",
                "a": "Early: the new plan, what slipped, the new date and the reason. I would rather send a short message when the mismatch is clear than a long apology later. The message names the trade-off ('the demo will have the login fix but not the refactor') so the stakeholder can choose differently, and I keep a record so the same surprise does not repeat.",
            },
            {
                "q": "How do you protect correctness under a deadline?",
                "a": "By cutting scope, not verification: ship fewer things, but test the things you ship. I keep the smallest meaningful test for the critical path, review the risky diff, and write down what was deliberately deferred. If the only way to hit the date is to skip testing the risky part, that is a decision to escalate, not to make quietly.",
            },
            {
                "q": "What if the deadline is impossible even after triage?",
                "a": "Then I say so with numbers: requested hours, available capacity, and the consequence of each option - ship partial, ship late, or add people (which may slow things down at first). The point is to convert 'impossible' into a choice with costs. Staying silent and burning out is the one option that hides the decision from the people who can change it.",
            },
            {
                "q": "How do you answer 'how do you handle pressure' without a rehearsed script?",
                "a": "I tell one real story with the triage visible: the situation, the list, what I cut, who I told, what shipped, and what I would change. Specifics - 'we had 14 hours of work and 6 hours' - beat adjectives. And I am honest about the cost: if the crunch was badly planned, I say what process change followed, because 'I thrive under pressure' invites exactly the follow-up that exposes it.",
            },
        ],
        "spoken_answer": (
            "Under pressure I triage instead of staying late. I list the work with an impact "
            "estimate, an effort estimate and a deadline, rank by impact with the deadline as a "
            "tiebreak, and compare the requested hours with real capacity. Then I communicate early: "
            "what ships, what slips, the new date. I cut scope before quality - fewer things, tested "
            "- and I keep the dropped list visible so it is a negotiation, not a silent failure. For "
            "example, with 14 hours of work and 6 hours available before a demo, I would keep the "
            "login fix and the demo path, drop the refactor, and tell the team the same day. The "
            "dropped task is a conversation with a date, not a silent disappearance. Overtime is not "
            "the strategy; the decision is."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py, hr-deadline, says triage by impact and deadline, cut scope deliberately and protect correctness; its misconception is 'I just work longer hours'. Why does the lesson model capacity as a hard number?",
                "a": "Because overtime hides the trade-off instead of making it: with 14 requested hours and 6 available, something must be dropped or negotiated no matter how late you stay. Modelling capacity forces the cut to be explicit, so you can name the task and defend the choice. The topic's misconception is exactly the failure mode this removes.",
            },
            {
                "q": "app/coach/schedule.py, normalise_schedule clamps each block to 5-180 minutes and rejects a total outside 2-5 hours by falling back to the default. How is that the same triage problem?",
                "a": "It is a capacity budget with a floor and a ceiling: blocks cannot grow without taking minutes from elsewhere, and a schedule that exceeds five hours is not accepted at all. The fallback is a deliberate refusal to pretend an impossible plan is valid - the same honesty the triage story needs when the deadline does not fit.",
            },
            {
                "q": "app/coach/evaluation.py counts ORDER_MARKERS such as 'first', 'then', 'finally' and 'however' for structure. Why does a pressure answer need those markers?",
                "a": "Because under pressure the answer tends to become a stream of events; markers force an explicit order and a reason, which is what an interviewer needs to follow the triage. They are cheap to detect and easy to hear. But a marker is not proof - saying 'first' does not mean the priority was real - so the human still judges the decision, not the vocabulary.",
            },
            {
                "q": "app/coach/progress.py, record_activity tracks minutes and a consecutive-day streak. What does that measure well, and what does it miss for 'working under pressure'?",
                "a": "It measures effort and consistency, which is robust across tasks and rewards showing up. It cannot see whether the minutes were well spent - and it would reward exactly the overtime the topic warns against. A better signal for this topic would pair planned-vs-shipped work with a correctness check, so a long day that shipped the wrong thing does not look like progress.",
            },
            {
                "q": "app/coach/prep.py, _add_behavioural_questions builds behavioural questions such as prioritisation from templates with source_kind 'behavioural_template'. Why templates rather than only company-specific questions?",
                "a": "Because behavioural questions are generic by design - every company asks a version of 'a deadline you missed' - and templates guarantee coverage across roles. Company-specific questions add flavour, not new structure. The risk is a generic script; the fix is grounding each answer in your own project facts, which the template's generated answer explicitly says it cannot do for you.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then change the refactor's deadline to 0 and the login "
            "bug's impact to 2, re-run, and explain which task now ships. Is the new plan better? "
            "Argue both sides - the ranking is a policy, and you should be able to defend it."
        ),
        "common_errors": [
            "Answering with overtime ('I just work longer hours') instead of a decision.",
            "Dropping a task silently instead of negotiating it.",
            "Cutting tests or review to make the date.",
            "Ranking by urgency alone and shipping nothing that matters.",
            "No outcome - the story ends at the deadline, not at the result.",
        ],
        "modifications": [
            "Add a deadline-first ranking and compare which tasks ship.",
            "Add a 'blocked by' field so a task that unblocks others gets a bonus.",
            "Print a one-line stakeholder message from the plan and the dropped list.",
        ],
        "challenge": (
            "Take a real deadline you have faced, reconstruct the task list with honest estimates, "
            "and write the message you should have sent on day one. Then compare it with what you "
            "actually did and name the one decision you would change."
        ),
        "interview": [
            {"q": "Tell me about a time you worked under pressure.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "How do you prioritise when everything is urgent?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Describe a deadline you missed. What did you do?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-salary": {
        "depth": "full",
        "intro": (
            "In one sentence: salary is a researched range anchored on the role, separated into base "
            "and total, with your flexibility stated honestly - and never an invented offer. This "
            "lesson covers what to say, a runnable comparison of two offers, and the follow-ups that "
            "separate preparation from a number you made up."
        ),
        "what": (
            "The salary-expectations conversation: research the market for the role and location, "
            "give a range with a reason, distinguish fixed pay from bonus, equity and one-time "
            "joining, ask for the company's band when you can, and be honest about what is flexible. "
            "For a fresher, saying you are open and prioritise learning is valid only if it is true."
        ),
        "why": (
            "Because a single number anchors the whole conversation and a low number is hard to undo. "
            "Total compensation is not base salary: a higher base with no bonus can lose to a lower "
            "base with equity and a joining bonus in year one, and win in year two. Inventing a "
            "competing offer to raise the number is a bluff that destroys trust when it is checked."
        ),
        "where": [
            "Campus and fresher hiring discussions",
            "The offer call after the final round",
            "Comparing two offers with different structures",
            "Post-interview feedback and rejection loops",
        ],
        "how": [
            "Research a range for the role, city and level from real postings, not one number.",
            "Separate the components: base, variable bonus, equity, joining, benefits.",
            "State a range with a reason: 'based on the role and location, I am looking at X to Y'.",
            "Ask for their band if they will share it; it is better information than your guess.",
            "Anchor on the role and market, not on your previous pay or an invented offer.",
            "Say what is actually flexible - joining date, learning - without pretending the number is not.",
            "Compare offers on annual total and first-year cash, and say which one you are optimising.",
        ],
        "tradeoffs": [
            "Range vs single number: a range invites negotiation but can still anchor low; a single number is clear but rigid.",
            "Base vs total: base is stable and compounds with raises; bonus and equity are variable and may not pay.",
            "Equity vs cash: equity is upside with vesting, dilution and illiquidity; cash is certain now.",
            "Joining bonus vs salary: a one-time payment can make year one look better than the steady state.",
            "Flexibility vs leverage: saying 'open' keeps the conversation alive but gives away information.",
            "Honesty vs polish: a researched range is credible; an invented offer is a risk with no real upside.",
        ],
        "architecture": [
            "research -> range for role/city/level",
            "components -> base + bonus + equity + joining + benefits",
            "metrics -> annual total (steady state) vs first-year cash",
            "conversation -> ask their band -> state range with reason -> negotiate components",
            "after rejection -> ask for feedback -> convert it into a study task",
        ],
        "worked_example": (
            "Offer A: base 1,200,000, 10% bonus, equity 100,000 a year, joining 50,000 - annual "
            "1,420,000, first year 1,470,000. Offer B: base 1,300,000, no bonus or equity, joining "
            "250,000 - annual 1,300,000, first year 1,550,000. B wins on base and on year one; A "
            "wins on steady state. Which is better depends on whether the equity vests and what "
            "you value - so the answer is a question, not a number."
        ),
        "skeleton": """OFFERS = [
    {"name": "A", "base": 1200000, "bonus_pct": 10, "equity": 100000, "joining": 50000},
    {"name": "B", "base": 1300000, "bonus_pct": 0, "equity": 0, "joining": 250000},
]


def annual(offer):
    # TODO: base + bonus + equity
    ...


def first_year(offer):
    # TODO: annual + joining
    ...


# TODO: compare the two metrics and print the winner for each
""",
        "implementation": """OFFERS = [
    {"name": "A", "base": 1_200_000, "bonus_pct": 10, "equity": 100_000, "joining": 50_000},
    {"name": "B", "base": 1_300_000, "bonus_pct": 0, "equity": 0, "joining": 250_000},
]


def annual(offer):
    return offer["base"] * (1 + offer["bonus_pct"] / 100) + offer["equity"]


def first_year(offer):
    return annual(offer) + offer["joining"]


for offer in OFFERS:
    print(
        f"{offer['name']}: base {offer['base']:,} | annual {annual(offer):,.0f} "
        f"| first year {first_year(offer):,.0f}"
    )

print("best by base:", max(OFFERS, key=lambda o: o["base"])["name"])
print("best by annual total:", max(OFFERS, key=annual)["name"])
print("best by first year:", max(OFFERS, key=first_year)["name"])""",
        "line_notes": [
            "annual() adds the bonus as a percentage of base plus equity - a simplification of a real package.",
            "first_year() adds the one-time joining bonus, which is exactly why the two metrics can disagree.",
            "The comma formatting makes the difference between components readable instead of a wall of digits.",
            "max() with a key function shows that 'best' is relative to the metric, not a property of an offer.",
            "Base alone picks B; annual total picks A - the same two offers, two defensible answers.",
        ],
        "expected_output": """A: base 1,200,000 | annual 1,420,000 | first year 1,470,000
B: base 1,300,000 | annual 1,300,000 | first year 1,550,000
best by base: B
best by annual total: A
best by first year: B""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate compares two offers by base salary only and takes B, then discovers A's "
            "equity and bonus would have been worth more in steady state. Diagnose by writing each "
            "component in a table - base, bonus, equity, joining, benefits - and computing both "
            "annual total and first-year cash. The bug is not arithmetic; it is choosing the wrong "
            "metric for the question. A second failure: treating unvested equity as cash, or "
            "forgetting that a bonus may be discretionary. The fix is to label each number as "
            "certain, likely or upside, and to decide which one you are optimising before comparing."
        ),
        "followups": [
            {
                "q": "What number do you say when asked for expectations?",
                "a": "A researched range with a reason, after asking for their band if possible: 'based on the role and location, I am looking at X to Y; I am flexible on structure'. As a fresher, if it is true, I say I am open and prioritising learning. I never give a single invented number, and I never quote a previous salary that does not exist.",
            },
            {
                "q": "Why is base salary not the same as total compensation?",
                "a": "Because a package includes variable bonus, equity, joining bonus and benefits, and they behave differently: base is stable and compounds with raises, a bonus may be discretionary, equity vests over years and carries dilution and liquidity risk, a joining bonus is one-time. Two offers can differ by lakhs in year one and reverse in year two - the lesson's A and B are exactly that case.",
            },
            {
                "q": "Should you ever say 'open' or 'negotiable'?",
                "a": "Yes, if it is true and if you follow it with something useful - a range or a question about their band. 'Open' alone gives away all information and can make you sound unprepared. The topic's point is honesty about flexibility, not refusing to name a number: say what is flexible (joining date, structure) and what is not.",
            },
            {
                "q": "How do you handle rejection after an interview?",
                "a": "Ask for specific feedback in one short, calm message, note what was missing, and turn it into a revision plan - the topic pairs rejection with salary for exactly this reason. Do not argue or send an emotional reply. Keep a record so patterns become visible: three rejections at the same stage is data about the stage, not about your worth.",
            },
            {
                "q": "Why is inventing a competing offer a bad idea?",
                "a": "Because it is a bluff that can be called - they may ask for proof or know the other company - and when it collapses you lose the offer and the trust. Even when it works, you have taught the employer that your word is conditional. The honest alternative is to say you are interviewing or comparing if you are, and to negotiate on the role and market range otherwise.",
            },
        ],
        "spoken_answer": (
            "I research a range for the role, city and level before the conversation, and I separate "
            "base from bonus, equity and joining. If I can, I ask for their band first, because that "
            "is better information than my guess. Then I give a range with a reason and say what is "
            "actually flexible - joining date, structure - without pretending the number is not. I "
            "never invent a competing offer; it is a bluff with no real upside. When comparing, I "
            "compute annual total and first-year cash separately, because a joining bonus can make "
            "one offer win year one while the other wins steady state. As a fresher, if it is true, "
            "I say I am open and prioritise learning - but I still bring a researched range when "
            "pressed."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/projects.py, hr-salary-rejection, says to research a range and be flexible rather than quote a number. Why a range?",
                "a": "A range carries information about your research and leaves room to negotiate, while a single number anchors hard and can undersell or disqualify you. It also forces you to separate the components, which is where candidates usually conflate fixed pay with total. The range is a conversation opener with evidence, not a demand.",
            },
            {
                "q": "The same topic says never invent a previous offer. Why is that worse than simply being vague?",
                "a": "Vagueness is recoverable; a lie is not. An invented offer can be checked - proof, a call to the other company - and when it fails you lose the offer and the trust. Even if it works, it makes your word conditional, which is a bad foundation for a working relationship. Being vague ('I am comparing a few conversations') is honest if it is true.",
            },
            {
                "q": "In the lesson, offer B wins on base and first year but loses on annual total. What does that say about 'the best offer'?",
                "a": "That 'best' is relative to a metric and a time horizon. B is better if you optimise immediate cash or if the equity never vests; A is better if you stay and the equity pays. The right move is to compute both, label the uncertain components, and decide which metric matches your actual plan - not to let a single number decide for you.",
            },
            {
                "q": "app/coach/evaluation.py weights technical 0.35 and structure 0.10. A salary answer is mostly structure and honesty, not technical correctness - how does that weighting treat it?",
                "a": "Poorly if taken literally: a well-structured, honest answer is underweighted compared with a fact-dense one. The weights are tuned for technical questions, so for an HR answer you should use the five dimensions as a checklist rather than trust the composite. A good salary answer scores on clarity and structure while saying almost nothing 'technical' - so the global score should never be the only signal you read.",
            },
            {
                "q": "app/coach/schedule.py's revision block says 'Clear due revision items, then practise one behavioural answer'. Why does behavioural practice get its own slot?",
                "a": "Because it is easy to postpone indefinitely - there is always a technical topic that feels more urgent. A fixed 30-minute block makes it a habit, and pairing it with due revisions keeps the two low-urgency activities in one slot instead of competing with coding. Salary and pressure answers improve with spoken repetition, not with reading one more article.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then change B's joining bonus to 0 and re-run: which metrics "
            "flip? Finally add a third offer with a high base but no joining, and decide which offer "
            "you would take - then write the one sentence you would say to negotiate the one you "
            "actually want."
        ),
        "common_errors": [
            "Quoting a single number with no research.",
            "Comparing offers by base salary only.",
            "Treating unvested equity as cash.",
            "Inventing a competing offer to negotiate.",
            "Refusing to discuss salary at all.",
            "Anchoring on previous pay instead of the role and market.",
        ],
        "modifications": [
            "Add a 'vesting years' field and show the equity's value per year.",
            "Add a certainty label (certain/likely/upside) to each component and print two totals.",
            "Add a rejection branch: given a reason, map it to one study task.",
        ],
        "challenge": (
            "Build your own comparison sheet for three real postings you can actually see: base, "
            "bonus, equity, joining, benefits, and a certainty label per component. Compute annual "
            "and first-year totals, then write the range and one-sentence reason you would say in "
            "the interview."
        ),
        "interview": [
            {"q": "What are your salary expectations?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "How do you compare two offers?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "You were rejected after the final round. What now?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
}
