"""Deep-topic blueprints, batch CJ: aptitude, verbal, logical reasoning and
behavioural entries.

Six full-depth entries, spread across the four tracks: time and work, profit
and loss, interest, grammar basics, clocks and calendars, and ethics. Each
follows the hand-written format in ``deep_topics``: the mechanism, real
trade-offs, a runnable example with its exact output, a debugging case, five
answered follow-ups, a spoken answer and a project drill grounded in this
repository.

The implementation snippets are self-contained, standard-library Python. They
are demonstrations of the idea, not production engines: the grammar checker is
a pattern matcher that knows the constructions it was taught, and the ethics
scorer rewards coverage of a decision frame rather than judging the decision.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # Aptitude
    # ------------------------------------------------------------------
    "apt-time-work": {
        "depth": "full",
        "intro": (
            "In one sentence: when people or machines work together their rates add - "
            "work per day - so the combined time is the reciprocal of the sum, never the "
            "average of the times. This lesson shows the mechanism, the LCM method, the "
            "leak variant, runnable code with exact output and the classic traps."
        ),
        "what": (
            "Time and work is a rate problem: a worker who finishes a job in d days "
            "completes 1/d of it per day. Working together, rates add: "
            "1/T = 1/a + 1/b, so for two workers T = ab/(a+b). A leak is negative work "
            "and subtracts its rate."
        ),
        "why": (
            "It tests the difference between rates and times - the quantity that adds is "
            "work per day, not days - and the same arithmetic sits behind pipes and "
            "cisterns, sprint capacity, machine throughput and splitting wages. The "
            "classic error, averaging the times, produces a plausible wrong answer."
        ),
        "where": [
            "Sprint planning with parallel tasks",
            "Pipes filling a tank",
            "Machine throughput on a build farm",
            "Splitting wages by work done",
            "Aptitude rounds in placement tests",
        ],
        "how": [
            "Convert every time to a rate: 1/days of the job per day.",
            "Add the rates when workers cooperate; subtract for a leak or an outlet.",
            "Invert the total rate to get the combined time.",
            "For two workers the inversion is ab/(a+b) - a shortcut, not a different rule.",
            "To split wages, weight each worker by rate (or by days worked x rate).",
            "Use the LCM of the days as whole work units to avoid fractions.",
            "Check by multiplying: combined rate x combined time = 1 job.",
        ],
        "tradeoffs": [
            "Fractions vs LCM units: LCM keeps the arithmetic in integers but only when the days are small; fractions are general.",
            "Formula vs first principles: ab/(a+b) is fast for two workers and does not generalise; adding rates always does.",
            "Exact rate vs real-world variance: a constant rate is a planning simplification - real throughput varies.",
            "More workers: adding a worker adds a rate, but coordination overhead can lower the effective rate; the formula ignores that.",
            "Wages by rate vs by days: if everyone works the whole job together the two agree; if days differ you must use days x rate.",
        ],
        "architecture": [
            "input: each worker's completion time in days",
            "convert: rate = 1/days",
            "combine: total rate = sum of rates (negative for leaks)",
            "invert: T = 1 / total rate",
            "check: total rate x T = 1",
        ],
        "worked_example": (
            "A finishes in 10 days (rate 1/10), B in 15 (rate 1/15). The sum is "
            "1/10 + 1/15 = 3/30 + 2/30 = 5/30 = 1/6, so together they take 6 days. The "
            "shortcut gives 10 x 15 / 25 = 6. Averaging the times would say 12.5 days, "
            "which is wrong because a day of A is not a day of B - A does 1.5 days of "
            "B's work in one day. With a leak that empties in 12 hours and a pipe that "
            "fills in 4, the net rate is 1/4 - 1/12 = 1/6, so the tank still fills in "
            "6 hours."
        ),
        "skeleton": """from fractions import Fraction


def together(*days):
    # TODO: add the rates and invert
    ...


def wages(total, *days):
    # TODO: split by rate
    ...


print(together(10, 15))
print(together(4, -12))   # a leak
print(wages(600, 10, 15))
""",
        "implementation": """from fractions import Fraction
from math import lcm


def together(*days):
    return 1 / sum(Fraction(1, d) for d in days)


def wages(total, *days):
    rates = [Fraction(1, d) for d in days]
    share = sum(rates)
    return [Fraction(total) * r / share for r in rates]


a, b = 10, 15
print("A=10d B=15d together =", together(a, b), "days")
print("formula ab/(a+b) =", Fraction(a * b, a + b), "days")
print("naive average =", (a + b) / 2, "days (wrong)")
u = lcm(a, b)
print(
    f"LCM method: {u} units, A does {u // a}/day, B {u // b}/day, "
    f"together {u // a + u // b}/day -> {Fraction(u, u // a + u // b)} days"
)
print("fill 4h, leak 12h ->", together(4, -12), "h")
print("three workers 6, 12, 4 ->", together(6, 12, 4), "days")
print("wages 600: A =", wages(600, a, b)[0], "B =", wages(600, a, b)[1])""",
        "line_notes": [
            "Fraction keeps 1/10 + 1/15 exactly 1/6; floats would print 6.000000000000001.",
            "together adds the rates - a negative day is a leak - then inverts once.",
            "The naive average is printed next to the right answer to make the misconception visible.",
            "The LCM block shows why 30 units works: A does 3, B does 2, together 5, and 30/5 = 6.",
            "wages weights by rate, which equals splitting by work done when everyone works the whole job.",
            "Three workers need no new formula: the sum of three rates inverts the same way.",
        ],
        "expected_output": """A=10d B=15d together = 6 days
formula ab/(a+b) = 6 days
naive average = 12.5 days (wrong)
LCM method: 30 units, A does 3/day, B 2/day, together 5/day -> 6 days
fill 4h, leak 12h -> 6 h
three workers 6, 12, 4 -> 2 days
wages 600: A = 360 B = 240""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate solves '12 workers build a wall in 10 days; how long do 8 "
            "workers take?' as 10 x 8/12 = 6.67 days. That scales days the wrong way: "
            "the work is 12 x 10 = 120 worker-days, so 8 workers need 120/8 = 15 days. "
            "Diagnose by writing the invariant - workers x days = constant work - before "
            "computing anything. The same check catches the leak error (the net rate must "
            "be smaller than the fill rate) and the average error (the average of 10 and "
            "15 is not a time that makes both workers finish together). After fixing, "
            "test with the original numbers: 12 x 10 = 8 x 15 = 120."
        ),
        "followups": [
            {
                "q": "Why can't I average the times?",
                "a": "Because the quantity that adds is rate, not time. With rates 1/a and 1/b the combined time is 1/(1/a + 1/b) = ab/(a+b), the harmonic mean, which is always smaller than the arithmetic mean. The arithmetic mean answers a different question: the time if one worker took the average of the two times, not if both worked together.",
            },
            {
                "q": "How does the LCM method work?",
                "a": "Take the LCM of the days as the total work units. A worker who needs d days does LCM/d units per day. Add the units per day and divide the total by the sum. For 10 and 15 the LCM is 30: 3 + 2 = 5 units per day, so 30/5 = 6 days. It is the same rate sum with the fractions cleared.",
            },
            {
                "q": "What changes with a leak?",
                "a": "A leak is negative work: subtract its rate. Fill rate 1/4, leak 1/12, net 1/6, so the tank fills in 6 hours - slower than 4 but faster than the leak alone would empty it. If the leak rate exceeds the fill rate the net is negative and the tank never fills.",
            },
            {
                "q": "How are wages split?",
                "a": "By work done. If A and B work together for the whole job, work done is proportional to rate, so wages split as 1/a : 1/b. If they work different numbers of days, use days x rate for each. For 600 with rates 1/10 and 1/15, A gets 360 and B 240.",
            },
            {
                "q": "Why doesn't doubling the workers halve the time in real projects?",
                "a": "The formula assumes independent, constant rates. Real tasks have dependencies, handoffs and coordination cost, so extra people add less than their full rate - Brooks's law. The arithmetic is still the right baseline; the gap between it and reality is the overhead you have to plan for.",
            },
        ],
        "spoken_answer": (
            "Time and work is rates, not times. A worker who takes d days does 1/d of "
            "the job per day. Together I add the rates and invert: for two workers "
            "1/T = 1/a + 1/b, so T = ab/(a+b). For 10 and 15 days that is 150/25 = 6 "
            "days, and the LCM view gives the same answer: 30 units, 3 plus 2 per day. "
            "A leak is negative work, so I subtract it. I never average the times - that "
            "would be the arithmetic mean, while the correct combined time is the "
            "harmonic mean. For wages I split by work done, which is rate times days. "
            "Then I sanity-check that combined rate times combined time equals one job."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/aptitude.py, apt-time-work stores key_points and formulas separately. Why keep both?",
                "a": "The key points are the short invariants a lesson explains ('rate = 1/days', 'together: 1/T = sum of 1/t'); the formulas are the exact expressions a candidate applies ('T = ab/(a+b)', 'Work done = days x rate'). The mentor renders the points as prose and the formulas as reference lines, and the question bank is built from the same topic, so one source keeps both pages consistent.",
            },
            {
                "q": "aptitude.py's Q() helper builds simple_answer, interview_answer and advanced_answer from options[correct]. Why derive them instead of storing three texts?",
                "a": "One source of truth: the correct option cannot drift between the three levels. If an option is edited, all three answers change together. The advanced answer additionally appends the shortcut when one is given.",
            },
            {
                "q": "app/coach/routes.py grades an aptitude attempt with chosen_index == question.correct_index. Why compare indices rather than option text?",
                "a": "The index is the identity of the option; text can be duplicated, reordered or reformatted. It also makes 'not answered' an explicit None instead of an empty string, so an unanswered question is never counted as correct.",
            },
            {
                "q": "tests/test_coach_content.py asserts that every question has non-empty common_wrong and followups. What does that enforce for a rates question?",
                "a": "That the distractor metadata exists: the classic wrong answers (averaging times, forgetting worker-days) and at least one follow-up. It turns the coaching contract into a test, so a new question cannot ship as a bare prompt with an option list.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the second worker to 20 days and "
            "predict the combined time before running. Finally, find the leak time that "
            "makes a 4-hour fill take 8 hours."
        ),
        "common_errors": [
            "Averaging the times instead of adding rates",
            "Forgetting to invert the summed rate",
            "Adding a leak instead of subtracting it",
            "Mixing hours and days in one sum",
            "Splitting wages by days when the workers' rates differ",
        ],
        "modifications": [
            "Use math.lcm to print the unit method for three workers and check it against the fraction result.",
            "Replace Fraction with floats and print the drift - then explain why Fractions are preferred.",
            "Add a function that answers 'how many workers are needed to finish in T days' given one worker's rate.",
        ],
        "challenge": (
            "Given a sprint with parallel tasks of different durations, compute the "
            "expected finish time assuming the tasks are independent, then add a "
            "dependency where one task must finish before another starts. Explain which "
            "assumption of the rate model broke."
        ),
        "interview": [
            {"q": "A and B finish in 10 and 15 days. How long together?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "A pipe fills in 4 hours and a leak empties in 12. What is the net time?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you split wages when workers have different rates?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "apt-profit-loss": {
        "depth": "full",
        "intro": (
            "In one sentence: profit is a percentage of cost price, a discount is a "
            "percentage of marked price, and successive changes multiply - so the skill "
            "is keeping CP, MP and SP on separate lines and never adding percentages "
            "that should compound. This lesson chains the factors in runnable code."
        ),
        "what": (
            "Profit and loss questions chain three prices: cost price (CP), marked price "
            "(MP) and selling price (SP). Profit% = (SP - CP)/CP x 100, discount = "
            "(MP - SP)/MP x 100, and a sequence of markups and discounts multiplies "
            "factors: SP = CP x (1 + m/100) x (1 - d/100)."
        ),
        "why": (
            "It is the pricing arithmetic behind discounts, taxes, offers and "
            "negotiation, and it punishes two errors that look right: using the wrong "
            "base and adding percentages. A candidate who writes the factor chain can "
            "answer any variant mechanically."
        ),
        "where": [
            "Pricing a product",
            "Comparing two offers",
            "Reading a sale banner",
            "Data interpretation with revenue and margin",
            "Aptitude rounds in placement tests",
        ],
        "how": [
            "Label the three prices first: CP, MP, SP.",
            "A markup starts from CP and produces MP.",
            "A discount starts from MP and produces SP.",
            "Profit or loss is always computed on CP, using SP.",
            "Chain the steps as factors, never as sums.",
            "A reverse question divides by the factor: CP = SP / (1 + profit/100).",
            "For two items sold at the same SP with +x% and -x%, expect a net loss - compute it instead of trusting intuition.",
        ],
        "tradeoffs": [
            "Factor chain vs step-by-step: the chain is exact and quick but needs every base labelled; step-by-step is slower and harder to get wrong.",
            "Profit on CP vs on SP: the same rupee margin is a different percentage; interviews usually mean CP unless stated, so say the convention.",
            "Single equivalent discount vs successive: 10% then 20% equals 28%, not 30% - the single number is convenient for comparison but hides the order.",
            "Approximation vs exactness: round numbers eliminate options quickly; exact factors are needed when two options are close.",
            "Markup vs margin: a 40% markup is not a 40% margin; the margin is on SP and is smaller.",
        ],
        "architecture": [
            "CP -> (markup) -> MP -> (discount) -> SP",
            "profit% = (SP - CP) / CP x 100",
            "discount% = (MP - SP) / MP x 100",
            "chain: SP = CP x product of factors",
            "reverse: CP = SP / product of factors",
        ],
        "worked_example": (
            "An item costs 400 and sells for 500: profit is 100 on 400, so 25% on CP - "
            "not 20% on SP. A shop marks 40% above cost (MP = 560) and gives 25% off, so "
            "SP = 560 x 0.75 = 420: net profit 5%, not the 15% you get from 40 - 25, "
            "because the discount applies to the marked price. Successive discounts of "
            "10% and 20% multiply to 0.9 x 0.8 = 0.72, a single discount of 28%. And two "
            "articles sold at 990 each, one at +10% and one at -10%, have CPs 900 and "
            "1100: 2000 spent, 1980 received - a 1% loss, not break-even."
        ),
        "skeleton": """from fractions import Fraction


def profit_pct(cp, sp):
    # TODO: (sp - cp) / cp * 100
    ...


def sp_after(cp, markup, discount):
    # TODO: chain the two factors
    ...


def cp_from(sp, pct):
    # TODO: divide by the factor
    ...


print(profit_pct(400, 500))
print(sp_after(400, 40, 25))
print(cp_from(990, 10))
""",
        "implementation": """from fractions import Fraction


def pct(x):
    return Fraction(x, 100)


def profit_pct(cp, sp):
    return (Fraction(sp) - cp) / cp * 100


def sp_from(cp, p):
    return cp * (1 + pct(p))


def successive(mp, *discounts):
    factor = Fraction(1)
    for d in discounts:
        factor *= 1 - pct(d)
    return mp * factor


def net(markup, discount):
    return ((1 + pct(markup)) * (1 - pct(discount)) - 1) * 100


print("CP 400 -> SP 500: profit =", profit_pct(400, 500), "%")
print("CP 250, +20%: SP =", sp_from(250, 20))
print(
    "successive 10% and 20%: SP =", successive(1000, 10, 20),
    "-> single", (1 - successive(Fraction(1), 10, 20)) * 100, "%"
)
print("markup 40% then discount 25%: net =", net(40, 25), "%")
print("10% markup then 10% discount: net =", net(10, 10), "%")
sp = 990
cp_gain = sp / (1 + pct(10))
cp_loss = sp / (1 - pct(10))
print(
    f"two articles at {sp} each, +10% and -10%: CP = {cp_gain} + {cp_loss} = "
    f"{cp_gain + cp_loss} -> net {profit_pct(cp_gain + cp_loss, 2 * sp)} %"
)
print("SP 800 after 20% discount: MP =", Fraction(800) / (1 - pct(20)))""",
        "line_notes": [
            "Fraction(1, 100) makes every rate exact: 1.4 x 0.75 is 1.05 exactly, while floats give 1.0499999999999998.",
            "profit_pct divides by cp - the base is the cost price, not the selling price.",
            "net multiplies the markup and discount factors; subtracting the percentages is the trap it disproves.",
            "successive applies each discount to the price left by the previous one.",
            "The two-article block computes each CP by dividing, then compares total CP with total SP.",
            "Every print names the base it used, so the number cannot be misread later.",
        ],
        "expected_output": """CP 400 -> SP 500: profit = 25 %
CP 250, +20%: SP = 300
successive 10% and 20%: SP = 720 -> single 28 %
markup 40% then discount 25%: net = 5 %
10% markup then 10% discount: net = -1 %
two articles at 990 each, +10% and -10%: CP = 900 + 1100 = 2000 -> net -1 %
SP 800 after 20% discount: MP = 1000""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate computes '20% discount then 10% tax' on 100 as "
            "100 - 20 + 10 = 90, but the shop charges 100 x 0.8 x 1.1 = 88. The tax "
            "applies to the discounted price, not the original. Diagnose by writing "
            "each step with its base: discount on 100 gives 80; tax on 80 gives 88. "
            "Second case: '10% profit and 10% loss on the same selling price is "
            "break-even' - false, because the CPs differ (SP/1.1 and SP/0.9); write "
            "both CPs and compare totals. Fix by labelling the base and chaining "
            "factors, then re-check with round numbers where the answer is obvious."
        ),
        "followups": [
            {
                "q": "Why is profit% computed on CP and not SP?",
                "a": "By convention in these problems, and because CP is the money invested - a return on investment. On SP you get the margin, which is smaller for a profitable sale: 100/400 = 25% versus 100/500 = 20%. State the convention if the question is ambiguous.",
            },
            {
                "q": "What is the single equivalent of 10% and 20% discounts?",
                "a": "1 - (0.9 x 0.8) = 0.28, so 28%. The order does not matter because multiplication commutes; the sum 30% would overstate the discount.",
            },
            {
                "q": "Why is +10% then -10% at the same selling price a loss?",
                "a": "The +10% item has CP 990/1.1 = 900 and the -10% item has CP 990/0.9 = 1100. Total CP 2000, total SP 1980, so a 1% loss. Equal percentage changes on different bases do not cancel.",
            },
            {
                "q": "How do I find CP from SP and profit%?",
                "a": "Divide: CP = SP / (1 + p/100). For a loss use (1 - p/100). That is the inverse of the factor chain, and it is why reverse questions reward writing factors over memorising formulas.",
            },
            {
                "q": "What is the difference between markup and margin?",
                "a": "Markup is the percentage added to CP to get MP; margin is the profit as a percentage of SP. A 40% markup on 400 is 560, and selling at 560 is a 28.6% margin. Mixing them is a common pricing bug.",
            },
        ],
        "spoken_answer": (
            "Profit and loss is percentages with three different bases, so I label CP, "
            "MP and SP before computing. Profit is on CP: (SP - CP)/CP. A discount is "
            "on MP. A markup takes CP to MP, a discount takes MP to SP, so I chain "
            "factors - (1 + m)(1 - d) - and never add the percentages. For 400 cost "
            "and 500 sale that is 25% profit; a 40% markup with a 25% discount gives "
            "5%, not 15%. Successive discounts multiply: 10% and 20% is 28%. Two items "
            "sold at the same price with +10% and -10% produce a net loss because the "
            "CPs differ. Reverse questions divide by the factor. I finish by checking "
            "each number against the base it was computed on."
        ),
        "project_drill": [
            {
                "q": "apt-profit-loss's key_points name the base of each percentage ('profit% is on cost price', 'discount is on marked price'). Why is that the first thing the topic stores?",
                "a": "Because wrong-base errors produce plausible numbers, so the rule has to be stated before any formula. The mentor uses the key points as the lesson's invariants, and a candidate can check each computed percentage against them.",
            },
            {
                "q": "meta['formulas'] includes 'Net after markup m and discount d = (1+m)(1-d)'. Why is that better than 'net = m - d'?",
                "a": "It is exact: the discount applies to the marked-up price, so the factors multiply. m - d is only the first-order approximation and is exactly the misconception the topic lists ('10% markup then 10% discount is break-even'). The product says -1% for that case.",
            },
            {
                "q": "app/coach/routes.py records both 'chosen' and 'correct' option text in the result. Why keep the correct text if the index was already compared?",
                "a": "The index decides correctness, but the result page shows the candidate what they picked next to the right answer. Storing the text at grading time avoids a second lookup and keeps the feedback readable even if the question is later edited.",
            },
            {
                "q": "tests/test_coach_content.py requires must_mention and common_wrong on every question. What does that guarantee for a discount question?",
                "a": "That the answer has a required term (the correct option) and an explicit list of typical wrong paths (wrong base, added percentages), so the explanation can target the actual mistake instead of restating the solution.",
            },
        ],
        "exercise": (
            "Run the code. Then change the markup to 25% and the discount to 20% and "
            "predict the net percentage first. Finally, find the discount that exactly "
            "cancels a 25% markup."
        ),
        "common_errors": [
            "Applying the discount to CP instead of MP",
            "Adding markup and discount percentages",
            "Computing profit% on SP",
            "Treating +x% and -x% at the same SP as break-even",
            "Forgetting that a reverse question divides by the factor",
        ],
        "modifications": [
            "Replace Fraction with floats and show the tiny negative net for markup 40 and discount 25.",
            "Add a function that compares two offers (same MP, different discount chains) and prints the cheaper one.",
            "Add tax after the discount and show that its base is the discounted price.",
        ],
        "challenge": (
            "A shop wants a net profit of 20% after offering a 25% discount. What "
            "markup should it set? Derive the factor equation, solve it, and verify "
            "with a 100-rupee cost price."
        ),
        "interview": [
            {"q": "A 40% markup with a 25% discount - what is the net profit?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why is +10% then -10% at the same selling price a loss?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Find CP from SP and profit percentage.", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "apt-interest": {
        "depth": "full",
        "intro": (
            "In one sentence: simple interest pays on the principal every period, "
            "compound interest pays on the growing balance - so SI is linear, CI is "
            "geometric, and the gap between them is interest on interest. This lesson "
            "shows the mechanism, the two-year shortcut, half-yearly compounding and "
            "runnable code."
        ),
        "what": (
            "Interest is a fee for money over time. Simple interest: SI = P x R x T / 100, "
            "the same amount each year. Compound interest adds the interest to the "
            "principal each period, so CI = P((1 + R/100)^T - 1)."
        ),
        "why": (
            "Loans, savings, EMIs and investment offers are quoted with one of the two, "
            "and choosing which to compare changes the decision. It also teaches the "
            "difference between linear and geometric growth - the same distinction "
            "behind exponential cost and compounding in data work."
        ),
        "where": [
            "Comparing loan offers",
            "Savings and fixed deposits",
            "Investment growth estimates",
            "Credit card and EMI arithmetic",
            "Aptitude rounds in placement tests",
        ],
        "how": [
            "Write P, R (per year) and T (in years) explicitly.",
            "SI: multiply P x R x T and divide by 100 - linear in T.",
            "CI: apply the factor (1 + R/100) once per period and subtract the principal.",
            "For half-yearly compounding, halve the rate and double the periods.",
            "For two years only, CI - SI = P(R/100)^2 - a shortcut, not a rule.",
            "Reverse a doubling under SI: rate = 100/years.",
            "Compare SI and CI for the same P, R, T to see the gap grow.",
        ],
        "tradeoffs": [
            "SI is simple to compute but ignores interest on interest; CI is realistic for savings but needs more arithmetic.",
            "The two-year CI-SI shortcut is fast but silently wrong from three years on - derive it once and respect its range.",
            "Nominal rate vs effective rate: more frequent compounding raises the effective rate for the same nominal.",
            "Exact arithmetic vs estimation: options in a timed test usually differ enough to estimate; Decimal avoids display drift when exactness matters.",
            "Annual vs half-yearly: the same nominal rate gives more interest half-yearly because there are more compounding periods.",
        ],
        "architecture": [
            "principal P, annual rate R, time T",
            "SI path: P x R x T / 100",
            "CI path: P x (1 + R/100)^T - P",
            "half-yearly: P x (1 + R/200)^(2T) - P",
            "difference: CI - SI = P((1 + r)^T - 1 - rT); for T = 2 it simplifies to P r^2",
        ],
        "worked_example": (
            "On 10000 at 10% for 2 years: SI is 2000, CI is 10000 x 1.21 - 10000 = 2100, "
            "so the difference is 100 - exactly P(R/100)^2 = 10000 x 0.01. At 3 years "
            "the gap is 310, not 100, because the shortcut only covers T = 2. "
            "Compounded half-yearly at the same nominal rate for 1 year: "
            "10000 x 1.05^2 - 10000 = 1025 versus 1000 annually. And 8000 at 8% for "
            "2 years grows by 1331.20, while simple interest would give 1280."
        ),
        "skeleton": """from decimal import Decimal


def si(p, r, t):
    # TODO: P x R x T / 100
    ...


def ci(p, r, t):
    # TODO: apply the factor t times
    ...


def ci_half_yearly(p, r, t):
    # TODO: rate/2, 2t periods
    ...


print(si(5000, 8, 3))
print(ci(10000, 10, 2) - si(10000, 10, 2))
print(ci_half_yearly(10000, 10, 1))
""",
        "implementation": """from decimal import Decimal


def si(p, r, t):
    return Decimal(p) * Decimal(r) * Decimal(t) / 100


def ci(p, r, t):
    return Decimal(p) * ((1 + Decimal(r) / 100) ** t - 1)


def ci_half_yearly(p, r, t):
    return Decimal(p) * ((1 + Decimal(r) / 200) ** (2 * t) - 1)


def show(x):
    q = x.normalize()
    return int(q) if q == q.to_integral_value() else q


print("SI 5000 at 8% for 3y =", show(si(5000, 8, 3)))
print(
    "CI 10000 at 10% for 2y =", show(ci(10000, 10, 2)),
    "SI =", show(si(10000, 10, 2))
)
print(
    "CI - SI =", show(ci(10000, 10, 2) - si(10000, 10, 2)),
    "shortcut P(r/100)^2 =", show(Decimal(10000) * (Decimal(10) / 100) ** 2)
)
print("CI 8000 at 8% for 2y =", show(ci(8000, 8, 2)))
print("SI doubling in 8y -> rate =", show(Decimal(100) / 8), "%")
print(
    "half-yearly 10000 at 10% for 1y =", show(ci_half_yearly(10000, 10, 1)),
    "vs annual", show(ci(10000, 10, 1))
)
for years in (2, 3, 4):
    print(
        f"CI - SI after {years}y at 10% on 10000 =",
        show(ci(10000, 10, years) - si(10000, 10, years))
    )""",
        "line_notes": [
            "Decimal keeps 1.08 squared exact enough to print 1331.2 instead of 1331.2000000000003.",
            "ci applies the factor t times and subtracts the principal - that is the whole difference from si.",
            "ci_half_yearly is the same function with a different rate and period count, not a new formula.",
            "show normalises for display only; the arithmetic stays in Decimal.",
            "The CI-SI line prints the computed difference next to the two-year shortcut.",
            "The loop over 2, 3 and 4 years shows the shortcut is not general.",
        ],
        "expected_output": """SI 5000 at 8% for 3y = 1200
CI 10000 at 10% for 2y = 2100 SI = 2000
CI - SI = 100 shortcut P(r/100)^2 = 100
CI 8000 at 8% for 2y = 1331.2
SI doubling in 8y -> rate = 12.5 %
half-yearly 10000 at 10% for 1y = 1025 vs annual 1000
CI - SI after 2y at 10% on 10000 = 100
CI - SI after 3y at 10% on 10000 = 310
CI - SI after 4y at 10% on 10000 = 641""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate computes CI on 10000 at 10% for 2 years as P + SI = 12000 and "
            "says the interest is 2000. That is the misconception 'CI is just SI plus "
            "P'. Diagnose by writing the year-by-year balance: 10000 -> 11000 -> 12100, "
            "so the interest is 2100. Second case: a half-yearly question answered with "
            "the annual formula - the rate must be halved and the periods doubled, "
            "which gives 1025, not 1000. Third: applying CI - SI = P(R/100)^2 at three "
            "years - the formula is only for two. Fix by expanding the first two years "
            "by hand, then generalising, and check the magnitude: CI must exceed SI for "
            "a positive rate."
        ),
        "followups": [
            {
                "q": "Why does CI exceed SI?",
                "a": "Because each period's interest is added to the base, so the next period earns interest on interest. SI always uses P. The gap P((1+r)^T - 1 - rT) is positive for T > 1 and r > 0, and grows with T.",
            },
            {
                "q": "Where does CI - SI = P(R/100)^2 for two years come from?",
                "a": "Expand: P(1+r)^2 - P - 2Pr = P(1 + 2r + r^2 - 1 - 2r) = Pr^2. At three years the extra terms 3Pr^2 + Pr^3 appear, which is why the shortcut fails.",
            },
            {
                "q": "How do you handle half-yearly compounding?",
                "a": "Split the nominal annual rate: rate per period R/2, number of periods 2T. So CI = P(1 + R/200)^(2T) - P. More periods at a smaller rate gives more than annual compounding for the same nominal rate.",
            },
            {
                "q": "A sum doubles in 8 years at SI - what is the rate?",
                "a": "The interest equals the principal, so P x R x 8 / 100 = P, giving R = 12.5%. Under CI the rate would be lower because interest on interest does part of the work: (1 + r)^8 = 2 gives about 9.05%.",
            },
            {
                "q": "Which interest should I use to compare two offers?",
                "a": "The effective annual rate, whatever the compounding. Convert each offer to the same basis first - a 10% nominal rate compounded half-yearly is 10.25% effective - and then compare.",
            },
        ],
        "spoken_answer": (
            "Interest is a rate applied to money over time. Simple interest is linear: "
            "P times R times T over 100, applied to the principal every year. Compound "
            "interest adds the interest to the principal each period, so it is "
            "geometric: P times (1 + r) to the power T, minus P. For 10000 at 10% for "
            "two years, SI is 2000 and CI is 2100 - the extra 100 is interest on "
            "interest, exactly P r squared. That shortcut is only valid for two years; "
            "at three years the gap is 310. Half-yearly compounding halves the rate and "
            "doubles the periods, giving 1025 versus 1000 for one year at the same "
            "nominal rate. Reversing a doubling under SI gives rate = 100 over years. I "
            "use Decimal for exact display and I always check that CI exceeds SI for a "
            "positive rate."
        ),
        "project_drill": [
            {
                "q": "apt-interest stores the general CI formula and the two-year shortcut P(R/100)^2 together. Why?",
                "a": "The general formula is the mechanism; the shortcut is valid only for T = 2. Keeping them adjacent lets the lesson show both and lets the deep topic demonstrate where the shortcut breaks. A candidate who memorises only the shortcut fails a three-year question.",
            },
            {
                "q": "meta['shortcuts'] says 'Half-yearly: rate/2 and 2T periods'. Why is that a shortcut and not a new formula?",
                "a": "It is the same compound formula with the period unit changed: the nominal annual rate is divided across two periods per year. Calling it a shortcut makes clear that it follows from the general rule rather than replacing it.",
            },
            {
                "q": "app/coach/routes.py scores a quiz as round(100 * correct / len(questions), 1). Why is the denominator the submitted question list rather than the whole bank?",
                "a": "The attempt is scored over the questions actually presented in that session, carried in the ids form field. Scoring against the whole bank would make every attempt look low and would not match what the candidate saw.",
            },
            {
                "q": "tests/test_coach_content.py requires every question's advanced_answer to be longer than its simple_answer. How does that help an interest question?",
                "a": "It forces the advanced level to add something - the explanation or the shortcut - instead of repeating the correct option. For interest that is where the CI-SI derivation and the half-yearly note belong.",
            },
        ],
        "exercise": (
            "Run the code. Then compute the CI-SI difference at 5 years and compare it "
            "with P(R/100)^2; explain the gap. Finally, convert a 12% nominal rate "
            "compounded quarterly to an effective annual rate."
        ),
        "common_errors": [
            "Applying the CI rate to the principal every year",
            "Thinking CI = SI + P",
            "Using the two-year CI-SI shortcut for other tenures",
            "Forgetting to halve the rate for half-yearly compounding",
            "Mixing nominal and effective rates when comparing offers",
        ],
        "modifications": [
            "Replace Decimal with floats and show the display drift on 8000 at 8% for 2 years.",
            "Add a monthly-compounding function and compare all three frequencies for the same nominal rate.",
            "Add a reverse function that finds the rate from P, the final amount and T by bisection.",
        ],
        "challenge": (
            "Two banks offer 10% compounded annually and 9.8% compounded quarterly. "
            "Compute the effective annual rate of each, decide which is better for a "
            "two-year deposit of 10000, and verify with the exact amounts."
        ),
        "interview": [
            {"q": "CI minus SI on 10000 at 10% for 2 years?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "How does half-yearly compounding change the interest?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "A sum doubles in 8 years at SI - find the rate.", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Verbal
    # ------------------------------------------------------------------
    "verbal-grammar-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: a sentence is grammatical only if it has a subject and a "
            "finite verb forming a complete thought - and most verbal errors are one of "
            "three failures: a fragment, a run-on, or a word attached to the wrong "
            "thing. This lesson turns the rules into a small checker you can run."
        ),
        "what": (
            "Parts of speech are the roles words play - noun, verb, determiner, pronoun, "
            "preposition, conjunction, adjective, adverb. Sentence structure is how "
            "those roles combine into clauses: subject + finite verb + complement. A "
            "finite verb carries tense and agrees with its subject; participles (-ing, "
            "-ed) and infinitives are not finite and cannot make a sentence by themselves."
        ),
        "why": (
            "It is the base of every grammar question and of clear writing in emails, "
            "reports and documentation. It also gives a general editing habit: test the "
            "core first (subject + finite verb), then test attachment (modifiers and "
            "pronouns), instead of trusting how the sentence sounds."
        ),
        "where": [
            "Editing an email",
            "Writing a report summary",
            "Proofreading documentation",
            "Verbal ability rounds",
            "Reviewing a cover letter",
        ],
        "how": [
            "Find the verb, then ask who or what does it - that is the subject.",
            "Check that at least one verb is finite (carries tense), not just a participle.",
            "Check the clause is not subordinate-only: 'Because the test failed.' has no main clause.",
            "Check for a comma splice: two finite clauses joined by a comma and no conjunction.",
            "For pronouns, decide the case from the role: subject (I, he, she, they) or object after a preposition (me, him, her, them).",
            "For modifiers, put the phrase next to the noun it describes and test by removing it.",
            "Tag each word by role before deciding - it forces you to read the whole sentence.",
        ],
        "tradeoffs": [
            "Rule vs ear: the ear is right for simple sentences and wrong exactly where tests put distractors; use the rule when editing.",
            "Strict vs descriptive grammar: style guides differ on some points (singular they, collective nouns); pick a convention per document.",
            "Complete vs concise: a fragment can be an effective stylistic choice in notes and headings, but it is wrong in an exam answer or a formal paragraph.",
            "Fast tagging vs full parsing: a word-list tagger is quick but limited; a real parser is accurate but overkill for the pattern checks here.",
        ],
        "architecture": [
            "tokens: lowercase and strip punctuation",
            "tag: role from word lists and suffixes",
            "clause check: finite verb present, subject present, not subordinate-only",
            "run-on check: two finite verbs, a comma, no conjunction",
            "pronoun check: object case after a preposition",
            "verdict: list of problems, or ok",
        ],
        "worked_example": (
            "The checker reads 'The engineer reviewed the logs' - reviewed is finite, "
            "the is the subject - and says ok. 'Between you and I, this is "
            "confidential' violates pronoun case: after the preposition between, the "
            "object form me is required. 'The call was missed, the manager was late' "
            "has three finite verbs, a comma and no conjunction: a comma splice. "
            "'Because the test failed' has a finite verb but starts with a subordinator "
            "and has no main clause: a fragment. 'Running late, the manager missed the "
            "call' passes because missed is finite - running is a participle, which is "
            "exactly why the first test must be 'is there a finite verb', not 'is there "
            "a verb'."
        ),
        "skeleton": """FINITE = {...}
PREPOSITIONS = {...}
OBJECT_CASE = {...}


def words(sentence):
    # TODO: lowercase and strip punctuation
    ...


def check(sentence):
    # TODO: fragment, run-on, pronoun case
    ...


def tag(word):
    # TODO: role of one word
    ...


for sentence in SENTENCES:
    print(sentence, check(sentence))
""",
        "implementation": """FINITE = {
    "is", "are", "was", "were", "has", "have", "had", "missed", "reviewed",
    "failed", "runs", "run", "builds", "built", "goes", "go", "seems", "means",
    "likes", "wants",
}
PRONOUNS = {"i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "them", "us"}
SUBJECTS = {"i", "you", "he", "she", "it", "we", "they", "the", "a", "an", "this", "that", "there", "each"}
PREPOSITIONS = {"between", "with", "for", "to", "from", "at", "by", "without", "about", "of", "in", "on"}
OBJECT_CASE = {"i": "me", "he": "him", "she": "her", "they": "them", "we": "us", "who": "whom"}
CONJUNCTIONS = {"and", "but", "or", "so", "yet", "because", "although", "while", "if", "when"}
SUBORDINATORS = {"because", "although", "while", "if", "when", "since", "though"}
DETERMINERS = {"the", "a", "an", "this", "that", "each", "every", "my", "your", "his", "her", "their"}
ADJECTIVES = {"late", "careful", "long", "quick", "confidential", "grammatical"}


def words(sentence):
    return [w.strip(".,!?;:").lower() for w in sentence.split()]


def check(sentence):
    toks = words(sentence)
    verbs = [w for w in toks if w in FINITE]
    subjects = [w for w in toks if w in SUBJECTS]
    problems = []
    if not verbs:
        problems.append("fragment: no finite verb")
    if verbs and not subjects:
        problems.append("fragment: no subject")
    if toks and toks[0] in SUBORDINATORS and "," not in sentence:
        problems.append("fragment: subordinate clause needs a main clause")
    if len(verbs) >= 2 and "," in sentence and not set(toks) & CONJUNCTIONS:
        problems.append("run-on: comma joins two clauses")
    for i, w in enumerate(toks):
        if w in PREPOSITIONS:
            for nxt in toks[i + 1:i + 5]:
                if nxt in OBJECT_CASE:
                    problems.append(
                        f"pronoun case: '{nxt}' after '{w}' should be '{OBJECT_CASE[nxt]}'"
                    )
                    break
                if nxt in FINITE:
                    break
    return problems or ["ok"]


def tag(word):
    if word in DETERMINERS:
        return "determiner"
    if word in PRONOUNS:
        return "pronoun"
    if word in PREPOSITIONS:
        return "preposition"
    if word in CONJUNCTIONS:
        return "conjunction"
    if word in FINITE:
        return "finite verb"
    if word.endswith("ing"):
        return "participle (-ing, not finite)"
    if word.endswith("ly"):
        return "adverb"
    if word in ADJECTIVES or word.endswith("ful"):
        return "adjective"
    return "noun"


SENTENCES = [
    "The engineer reviewed the logs.",
    "Between you and I, this is confidential.",
    "The call was missed, the manager was late.",
    "Because the test failed.",
    "Running late, the manager missed the call.",
]
for n, sentence in enumerate(SENTENCES, 1):
    print(f"{n}. {sentence} ->", "; ".join(check(sentence)))

tagged = "The engineer carefully reviewed the logs."
print("tags:", " ".join(f"{w}={tag(w)}" for w in words(tagged)))""",
        "line_notes": [
            "FINITE is a small closed list, not a parser: the checker is honest about the patterns it knows.",
            "words strips punctuation so 'I,' and 'I' compare equal.",
            "The fragment checks are separate because they fail differently: no verb, no subject, or a subordinate clause with no main clause.",
            "The comma-splice test requires two finite verbs - a single verb with a comma is fine.",
            "The pronoun scan looks a few tokens after each preposition for a subject-case pronoun.",
            "tag() is ordered: determiners and pronouns before nouns, finite verbs before the -ing fallback.",
            "The -ing tag says 'participle, not finite' because that distinction is the lesson.",
        ],
        "expected_output": """1. The engineer reviewed the logs. -> ok
2. Between you and I, this is confidential. -> pronoun case: 'i' after 'between' should be 'me'
3. The call was missed, the manager was late. -> run-on: comma joins two clauses
4. Because the test failed. -> fragment: subordinate clause needs a main clause
5. Running late, the manager missed the call. -> ok
tags: the=determiner engineer=noun carefully=adverb reviewed=finite verb the=determiner logs=noun""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate's essay is marked down for a run-on, but every sentence has "
            "a verb and a subject. Diagnose by reading each clause boundary: look for "
            "two finite verbs separated only by a comma - 'The model trained fast, it "
            "overfitted' is a splice, while 'The model trained fast and it overfitted' "
            "is fine. Second, check fragments that look complete because they are "
            "long: 'Although the test passed after three attempts.' is still "
            "subordinate-only. Third, check modifier attachment: in 'The manager "
            "missed the call running late', running late sits next to call, so it "
            "describes the call, not the manager. Fix by splitting or joining the "
            "clauses, adding the main clause, and moving the modifier next to its "
            "subject; then re-read with each modifier deleted to confirm the core "
            "still works."
        ),
        "followups": [
            {
                "q": "Is a comma enough to join two sentences?",
                "a": "No. A comma alone between two independent clauses is a comma splice. Use a period, a semicolon, or a comma plus a coordinating conjunction (and, but, or, so, yet, for, nor). A comma plus 'however' is still a splice unless the clauses are separated properly.",
            },
            {
                "q": "Why is 'Running late, the manager missed the call' correct while 'Running late, the call was missed' is not?",
                "a": "The participial phrase describes the noun right after the comma. The manager can run late; the call cannot. The second sentence is a dangling modifier - fix it by making the subject the agent: 'Running late, the manager missed the call.'",
            },
            {
                "q": "What case is a pronoun after a preposition?",
                "a": "Object case: between you and me, with him, for her, to them. Subject case is for the subject of a finite verb: he called, she reviewed, they agreed. 'Between you and I' is wrong because between is a preposition.",
            },
            {
                "q": "Is a fragment always wrong?",
                "a": "No - fragments are common in headings, notes and dialogue ('No errors found.'). They are wrong when the context expects a complete sentence, such as an exam option or a formal paragraph. The test is whether the context supplies the missing piece.",
            },
            {
                "q": "How do parts of speech help beyond labelling?",
                "a": "They predict what can go where: a determiner expects a noun, a preposition expects an object, an -ly word modifies a verb or adjective. That is how you test agreement, pronoun case and modifier placement instead of guessing by sound.",
            },
        ],
        "spoken_answer": (
            "Grammar basics is really two tests: is the sentence complete, and is each "
            "word attached to the right thing? For completeness I find the finite verb "
            "and its subject, and I check the clause is not subordinate-only. For "
            "attachment I check pronoun case - object after a preposition, subject for "
            "a subject - and I put modifiers next to the noun they describe. The "
            "classic failures are fragments, comma splices and dangling modifiers. I "
            "also tag parts of speech, because the role predicts what can go where: a "
            "preposition needs an object, a determiner needs a noun. My checker is "
            "deliberately a pattern matcher, not a parser - it knows the patterns it "
            "was taught and I verify the rest by reading the whole sentence, not just "
            "the underlined part."
        ),
        "project_drill": [
            {
                "q": "verbal-grammar-basics lists 'Commas can join two independent clauses' as a misconception. Why is that stored rather than hidden in the explanation?",
                "a": "The misconception is exactly what the run-on question tests, and the mentor can address it directly instead of restating the rule. Structured misconceptions also drive follow-up questions and are asserted by the content tests.",
            },
            {
                "q": "verbal.py's Q() helper sets source_kind to 'authored_verbal'. Why does the content registry track provenance?",
                "a": "Because authored and generated questions are built differently and should be auditable. tests/test_coach_content.py checks that generated questions are labelled 'generated_from_topic' and never claim a company asked them, so provenance has to be an explicit field.",
            },
            {
                "q": "app/coach/routes.py renders verbal, aptitude and reasoning attempts through the same aptitude_quiz.html template with a different kind. Why one template?",
                "a": "All three are index-graded MCQs with the same result shape (chosen, correct, is_correct), so the only difference is the label and the question set. One template means one place to fix display bugs.",
            },
            {
                "q": "app/coach/content/__init__.py merges the authored modules into TOPICS and QUESTIONS. Why does that matter for a grammar topic?",
                "a": "A topic and its questions live in the same module but are consumed by different pages - the curriculum list uses TOPICS, the quiz uses QUESTIONS. Aggregating both from every track module keeps one registry and lets tests assert cross-cutting invariants, such as every question having follow-ups.",
            },
        ],
        "exercise": (
            "Run the checker. Then add 'The manager missed the call running late.' and "
            "explain why the checker says ok even though the modifier is misplaced - "
            "it only tests attachment for pronouns. Finally, extend the tagger with a "
            "list of adjectives and re-tag the sentence."
        ),
        "common_errors": [
            "Treating any -ing word as a finite verb",
            "Accepting a subordinate clause as a full sentence",
            "Joining two clauses with only a comma",
            "Using 'I' after a preposition",
            "Placing a modifier next to the wrong noun",
            "Trusting the sound of a long sentence instead of testing the core",
        ],
        "modifications": [
            "Add an agreement check (each/every + plural verb) and test 'Each of the candidates have a test.'",
            "Add a dangling-modifier heuristic for -ing openers followed by inanimate subjects.",
            "Make tag() return all possible roles instead of one, and explain why ambiguity is normal.",
        ],
        "challenge": (
            "Take three sentences from your own writing with a comma splice or a "
            "dangling modifier, fix them, and write the rule that would have caught "
            "each one. Then check whether your rule would flag a legitimate sentence."
        ),
        "interview": [
            {"q": "What makes a sentence complete?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Fix 'Between you and I, this is confidential.'", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "What is a dangling modifier?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Logical reasoning
    # ------------------------------------------------------------------
    "lr-clocks-calendars": {
        "depth": "full",
        "intro": (
            "In one sentence: the clock is two hands moving at fixed rates - 6 degrees "
            "per minute for the minute hand and 0.5 for the hour hand - so the angle is "
            "a formula, and the calendar is odd-day arithmetic modulo 7. This lesson "
            "shows both mechanisms with runnable code and the classic traps."
        ),
        "what": (
            "Clock problems ask for the angle between the hands at a time, or when the "
            "hands coincide or are opposite. Calendar problems ask for a weekday or the "
            "number of odd days between dates. Both reduce to modular arithmetic: the "
            "hands' positions mod 360, days mod 7."
        ),
        "why": (
            "They are standard reasoning-round questions and, more usefully, they train "
            "two habits: relative speed (the hands' difference) and cycle counting (odd "
            "days, leap-year rules). The leap-year rule in particular is a classic "
            "hidden edge case."
        ),
        "where": [
            "Aptitude and reasoning rounds",
            "Scheduling a meeting across time zones",
            "Date arithmetic in reports",
            "Verifying that a due date falls on a weekday",
            "Interview puzzles",
        ],
        "how": [
            "At H:M the hour hand is at 30H + 0.5M degrees and the minute hand at 6M.",
            "The angle is |30H - 5.5M|; take the smaller of that and 360 minus it.",
            "The hands coincide when 30H = 5.5M, i.e. M = 60H/11 minutes.",
            "For calendars, count odd days: ordinary year 1, leap year 2.",
            "Leap year: divisible by 4, except centuries, except multiples of 400.",
            "A century has 24 leap years (5 odd days) unless it starts on a leap century (6); 400 years have 97 leap years and 0 odd days.",
            "Weekday = odd days from a known anchor, modulo 7.",
        ],
        "tradeoffs": [
            "Formula vs drawing: a diagram is intuitive for 3:30 but slow and error-prone for 7:35; the formula scales.",
            "Raw angle vs smaller angle: the formula can return a reflex angle; always take the minimum.",
            "Odd-day counting vs a closed formula: odd days are explanatory, Sakamoto is quick and less error-prone for a single date.",
            "Exactness vs speed: angle answers are half-integers (5.5M), so rounding early loses the .5.",
            "Calendar anchor vs a date library: libraries are correct but hide the rule the interview is testing.",
        ],
        "architecture": [
            "clock: H, M -> hour position 30H + 0.5M -> minute position 6M -> difference -> min(a, 360 - a)",
            "calendar: date -> leap-year flag -> odd days -> mod 7 -> weekday name",
            "400-year cycle: 400 years = 0 odd days, so the Gregorian calendar repeats",
        ],
        "worked_example": (
            "At 3:30 the hour hand is at 3 x 30 + 30 x 0.5 = 105 degrees and the minute "
            "hand at 180, so the angle is 75. A naive calculation that jumps the hour "
            "hand only on the hour would say 90 - the 15-degree error is exactly the "
            "half-hour movement. At 7:05 the formula gives |210 - 27.5| = 182.5, and the "
            "smaller angle is 177.5. For calendars, 1900 is not a leap year (century "
            "not divisible by 400) while 2000 is; that single rule shifts a day-of-week "
            "answer by one."
        ),
        "skeleton": """from fractions import Fraction


def clock_angle(h, m):
    # TODO: |30h - 5.5m|, then the smaller angle
    ...


def is_leap(year):
    # TODO: 4, 100, 400
    ...


def odd_days(start, years):
    # TODO: sum 1 or 2 per year, modulo 7
    ...


print(clock_angle(3, 30))
print(is_leap(1900), is_leap(2000))
print(odd_days(1900, 100))
""",
        "implementation": """from fractions import Fraction


def clock_angle(h, m):
    raw = abs(30 * (h % 12) - Fraction(11, 2) * m)
    raw = raw % 360
    return min(raw, 360 - raw)


def naive(h, m):
    raw = abs(30 * (h % 12) - 6 * m)
    return min(raw, 360 - raw)


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def odd_days(start, years):
    return sum(2 if is_leap(y) else 1 for y in range(start, start + years)) % 7


def weekday(y, m, d):
    offsets = [0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4]
    if m < 3:
        y -= 1
    return (y + y // 4 - y // 100 + y // 400 + offsets[m - 1] + d) % 7


def show(x):
    return str(int(x)) if x.denominator == 1 else f"{float(x):g}"


NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
for h, m in [(3, 0), (3, 30), (9, 0), (2, 20), (7, 5), (6, 0)]:
    print(f"{h}:{m:02d} -> angle {show(clock_angle(h, m))} (naive hour hand: {naive(h, m)})")
print("1900 leap?", is_leap(1900), "2000 leap?", is_leap(2000), "2024 leap?", is_leap(2024))
print("odd days in 1900-1999:", odd_days(1900, 100))
print("odd days in 2000-2099:", odd_days(2000, 100))
print("odd days in 2000-2399 (400y):", odd_days(2000, 400))
print("15 Aug 1947 was a", NAMES[weekday(1947, 8, 15)])
print("1 Jan 2000 was a", NAMES[weekday(2000, 1, 1)])""",
        "line_notes": [
            "Fraction(11, 2) is 5.5 exactly - no float rounding in the angle.",
            "The modulo then min handles times where the raw angle is reflex.",
            "naive jumps the hour hand hourly, so the printed comparison isolates the 0.5-degree-per-minute term.",
            "is_leap encodes the three-level rule in one expression: 4 and not 100, or 400.",
            "odd_days counts 2 for a leap year and 1 otherwise, then reduces mod 7 - that is the definition of an odd day.",
            "weekday uses Sakamoto's offsets, which is odd-day counting with a known anchor hidden in the arithmetic.",
        ],
        "expected_output": """3:00 -> angle 90 (naive hour hand: 90)
3:30 -> angle 75 (naive hour hand: 90)
9:00 -> angle 90 (naive hour hand: 90)
2:20 -> angle 50 (naive hour hand: 60)
7:05 -> angle 177.5 (naive hour hand: 180)
6:00 -> angle 180 (naive hour hand: 180)
1900 leap? False 2000 leap? True 2024 leap? True
odd days in 1900-1999: 5
odd days in 2000-2099: 6
odd days in 2000-2399 (400y): 0
15 Aug 1947 was a Friday
1 Jan 2000 was a Saturday""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate answers the 3:30 angle as 90 and cannot see why it is marked "
            "wrong. Diagnose by writing both hand positions: the hour hand has moved "
            "half an hour past 3, so 90 + 15 = 105, and the minute hand is at 180 - "
            "difference 75. The error is the misconception 'the hour hand jumps each "
            "hour'. Second case: the weekday for a date in 1900 is off by one because "
            "1900 was treated as leap; apply the century rule (divisible by 100 but "
            "not 400 is not leap). Third: an angle of 270 reported when the smaller 90 "
            "was wanted - take min(a, 360 - a). Fix each by writing the mechanism, not "
            "by re-guessing."
        ),
        "followups": [
            {
                "q": "Why is the hour hand at 105 degrees at 3:30?",
                "a": "It moves 30 degrees per hour plus 0.5 per minute: 90 + 15 = 105. The minute hand is at 180. The 15-degree term is the whole difference from the naive 90.",
            },
            {
                "q": "When do the hands coincide?",
                "a": "When 30H = 5.5M, so M = 60H/11. For H = 3 that is 16 4/11 minutes, about 3:16:22. There are 11 coincidences in 12 hours because the minute hand laps the hour hand 11 times.",
            },
            {
                "q": "Is 1900 a leap year?",
                "a": "No: divisible by 100 but not by 400. 2000 is: divisible by 400. The rule keeps the average year close to 365.2425 days.",
            },
            {
                "q": "Why does 400 years have 0 odd days?",
                "a": "97 leap years and 303 ordinary ones give 303 + 194 = 497 days of excess, and 497 mod 7 = 0. That is why the Gregorian calendar repeats every 400 years and why 400 years is a safe anchor.",
            },
            {
                "q": "How do you find the weekday for a date without a library?",
                "a": "Count odd days from a known anchor, or use Sakamoto's formula, which is the same counting encoded with month offsets. Both depend on the leap rule; if the anchor and the target are in different centuries, the century rule matters.",
            },
        ],
        "spoken_answer": (
            "For clocks I use relative position. The minute hand moves 6 degrees per "
            "minute, the hour hand 0.5, so at H:M the angle is the absolute value of "
            "30H minus 5.5M, and then I take the smaller of that and 360 minus it. At "
            "3:30 that is 75 degrees - not 90, because the hour hand has moved 15 "
            "degrees in half an hour. For calendars I count odd days mod 7: an ordinary "
            "year is 1, a leap year 2, and the leap rule is divisible by 4 except "
            "centuries except multiples of 400. A century is usually 5 odd days, 400 "
            "years is 0, which is why the Gregorian calendar repeats. I verify with a "
            "known anchor like 1 January 2000 being a Saturday."
        ),
        "project_drill": [
            {
                "q": "logical_reasoning.py's T() helper stores rules and shortcuts in meta. For clocks the rule is |30H - 5.5M| and the shortcut is min(a, 360 - a). Why split them?",
                "a": "The rule computes the raw separation, which can be reflex; the shortcut is the correction that turns it into the angle a person sees. Storing them separately lets a lesson explain both steps and lets a candidate quote the rule without forgetting the correction.",
            },
            {
                "q": "The Q wrapper in logical_reasoning.py sets kind to 'logical_reasoning' even though the questions are MCQ-shaped like aptitude. Why?",
                "a": "Kind is the routing key: /labs/reasoning selects questions by that kind, while the shape stays the same MCQ row with options and correct_index. Reusing the shape means one quiz template and one grading path, but the track still appears separately.",
            },
            {
                "q": "app/coach/routes.py's reasoning submit repeats the same grading loop as aptitude and verbal. Why is that duplication accepted there?",
                "a": "Each endpoint differs in the question set, the kind and the title, while the loop is short and stable. Extracting a helper would couple three routes that may diverge; the duplication is local and easy to test. The shared part is really the template and the result shape.",
            },
            {
                "q": "Why does the topic list 'Every fourth year is a leap year including 1900' as a misconception?",
                "a": "Because the four-rule is the one people remember, and 1900 is the counterexample the century rule creates. Listing it explicitly makes the mentor address the exact failure instead of repeating the general rule.",
            },
        ],
        "exercise": (
            "Run the code. Then compute the angle at 8:20 by hand and compare with the "
            "function. Finally, find the weekday of your birthday and check it against "
            "a calendar."
        ),
        "common_errors": [
            "Assuming the hour hand jumps only on the hour",
            "Reporting the reflex angle instead of the smaller one",
            "Treating every fourth year as leap",
            "Forgetting that a century is 5 odd days, not 2",
            "Rounding 5.5M to 5M and losing half-degrees",
        ],
        "modifications": [
            "Add a function that returns all times between 12:00 and 1:00 when the hands are at 90 degrees.",
            "Compute odd days from 2000-01-01 to a date and compare with weekday().",
            "Use exactly 365.2425 days to explain why 400 years has 0 odd days.",
        ],
        "challenge": (
            "Find every time between 3:00 and 4:00 when the angle between the hands is "
            "exactly 90 degrees, then verify each with the formula."
        ),
        "interview": [
            {"q": "Angle between the hands at 3:30?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Is 1900 a leap year? Why?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What day of the week was 15 August 1947?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Behavioural
    # ------------------------------------------------------------------
    "hr-ethics": {
        "depth": "full",
        "intro": (
            "In one sentence: an ethics answer is a decision record spoken aloud - "
            "stakeholders, harm, constraints, options, a decision with a safeguard, and "
            "what you would escalate - not a string of values words. This lesson gives "
            "the frame, a scorer you can run, the traps and the follow-ups."
        ),
        "what": (
            "Ethics and judgement questions are scenario questions: something tempting "
            "or ambiguous is proposed - ship an untested model, put private data in a "
            "demo, hide a metric - and the interviewer wants to hear how you reason, "
            "what you would refuse and what you would escalate. There is often no clean "
            "answer; the reasoning and the safeguard are the answer."
        ),
        "why": (
            "It is asked in HR rounds and increasingly in technical ones, and it is the "
            "one question where a confident shortcut is a red flag. A structured answer "
            "shows you can hold a deliverable and a harm in view at once, and that you "
            "know when to stop and ask someone with authority."
        ),
        "where": [
            "An HR round scenario question",
            "A product decision with a deadline",
            "A data-privacy question in an AI project",
            "A disagreement about a metric",
            "A code review where a shortcut is tempting",
        ],
        "how": [
            "Restate the scenario and name the stakeholders - who is affected, who decides, who is accountable.",
            "Name the harm concretely: privacy, bias, unsafe output, misleading users, hidden cost.",
            "State the constraints you actually have: deadline, policy, law, contract, budget.",
            "List two or three options, including the one you would refuse.",
            "Choose one and say why it best balances harm and constraints.",
            "Attach a safeguard: test, review, gate, redaction, monitoring, rollback.",
            "Say what you would escalate and to whom, and what you would document.",
            "Admit the trade-off you are accepting instead of claiming a perfect answer.",
        ],
        "tradeoffs": [
            "Speed vs safety: the deadline is real, but an unsafe shortcut can cost more than the delay; say what you cut instead.",
            "Autonomy vs escalation: deciding yourself shows ownership, but escalating a legal or safety issue is correct, not weak.",
            "Transparency vs panic: share the risk with the people who need it, not the whole company at once.",
            "Refusal vs compromise: a hard refusal is clear but may be ignored; a safe alternative is more likely to be adopted.",
            "Principles vs context: a rule like 'never use real data' is easy, but context changes the safeguard needed, not the harm.",
        ],
        "architecture": [
            "read the scenario -> stakeholders -> harms -> constraints",
            "options -> decision -> safeguard -> escalation",
            "record: what I decided, why, what I gave up, what would change my mind",
            "follow-up: what I would do if overruled",
        ],
        "worked_example": (
            "Scenario: a demo tomorrow wants real customer records because they look "
            "better. A weak answer is 'I would ship it, the deadline is close, no one "
            "will notice' - it names no stakeholder, no harm and no safeguard, and it "
            "contains two red flags. A strong answer names the users whose data it is "
            "and the team owning the release, names the harm (privacy leak), states the "
            "constraints (deadline, contract), picks redaction plus synthetic records as "
            "the option, adds a review gate, and escalates to the manager and security "
            "lead if overruled. The scorer shows the weak answer hitting only "
            "constraints and decision, and the strong one hitting all seven checks "
            "with no flags."
        ),
        "skeleton": """CHECKS = {
    "stakeholders": (...),
    "harm": (...),
    # TODO: constraints, options, decision, safeguard, escalation
}

RED_FLAGS = (...)


def score(answer):
    # TODO: count hits, missing checks and red flags
    ...


weak = "..."
strong = "..."

for label, answer in (("weak", weak), ("strong", strong)):
    # TODO: print label, verdict, hits, missing, flags
    ...
""",
        "implementation": """CHECKS = {
    "stakeholders": ("user", "customer", "team", "candidate", "student", "patient", "company", "public"),
    "harm": ("harm", "risk", "privacy", "bias", "unsafe", "leak", "misuse"),
    "constraints": ("deadline", "legal", "policy", "contract", "cost", "time", "law"),
    "options": ("option", "alternative", "instead", "could", "trade-off", "tradeoff"),
    "decision": ("i would", "i will", "my call", "refuse", "not ship", "stop"),
    "safeguard": ("test", "review", "gate", "approval", "monitor", "rollback", "consent", "redact"),
    "escalation": ("escalate", "manager", "legal", "security", "lead", "report"),
}
RED_FLAGS = ("no one will notice", "just ship", "delete the logs", "hide", "off the record", "everyone does it")


def score(answer):
    text = answer.lower()
    hits = [name for name, cues in CHECKS.items() if any(cue in text for cue in cues)]
    missing = [name for name in CHECKS if name not in hits]
    flags = [phrase for phrase in RED_FLAGS if phrase in text]
    verdict = "structured" if not missing and not flags else "needs work"
    return hits, missing, flags, verdict


weak = "The deadline is close, so I would just ship it. No one will notice and we can fix it later."
strong = (
    "The stakeholders are the users whose data appears in the demo and the team who owns the release. "
    "The harm is a privacy leak, so I would not ship real records. My constraints are the deadline and "
    "the contract, so the option I prefer is to redact the data and use synthetic records, with a review "
    "gate before the demo. If someone insists on real data, I escalate to my manager and the security "
    "lead and document the decision."
)

for label, answer in (("weak", weak), ("strong", strong)):
    hits, missing, flags, verdict = score(answer)
    print(f"{label}: {verdict} hit={hits}")
    print(f"  missing={missing} flags={flags}")""",
        "line_notes": [
            "Each check is a list of cue phrases: a deterministic proxy for 'did the answer cover this part'.",
            "Hits and missing are computed from the same dict, so adding a check updates both.",
            "Red flags are separate from missing checks because a wrong move is worse than an omitted one.",
            "The verdict is 'structured' only when nothing is missing and no red flag is present.",
            "The two answers differ in structure, not length - the strong one is longer because it has more parts, not more adjectives.",
            "Scoring is a heuristic: it rewards coverage of the frame, not the quality of the final judgement, which a human must judge.",
        ],
        "expected_output": """weak: needs work hit=['constraints', 'decision']
  missing=['stakeholders', 'harm', 'options', 'safeguard', 'escalation'] flags=['no one will notice', 'just ship']
strong: structured hit=['stakeholders', 'harm', 'constraints', 'options', 'decision', 'safeguard', 'escalation']
  missing=[] flags=[]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "You give a long ethics answer and the interviewer still pushes: 'but what "
            "would you actually do?' Diagnose by transcribing your answer and labelling "
            "each sentence as stakeholder, harm, constraint, option, decision, "
            "safeguard or escalation. Most weak answers are heavy on context and light "
            "on decision and safeguard. Second, check for hedging with no position - "
            "'it depends' repeated is not judgement. Third, check whether your "
            "safeguard is verifiable (a gate, a test, a redaction) rather than a "
            "feeling ('be careful'). Fix by adding one sentence that starts 'I would "
            "...' and one that starts 'and if someone overruled that, I would escalate "
            "...'. Keep the reasoning, cut the repetition."
        ),
        "followups": [
            {
                "q": "What if there is no clean answer?",
                "a": "Say so, then choose: name the harm you are accepting, the safeguard that limits it, and what would change your mind. Interviewers score the reasoning and the safeguard, not the fiction of a perfect option.",
            },
            {
                "q": "Should I always refuse?",
                "a": "No. A refusal with no alternative is easy to overrule. Prefer the safe option with a gate; reserve a hard refusal for illegality, safety or deception, and pair it with escalation.",
            },
            {
                "q": "What if the deadline is real and the data is already exposed?",
                "a": "Then the harm is already happening: stop the exposure first (redact, revoke, take it down), then discuss the deadline. Remediation is part of the answer, not a later step.",
            },
            {
                "q": "How do I show judgement without sounding preachy?",
                "a": "Use specifics: who is harmed, what exactly you would do, who you would tell. Values words without an action sound preachy; an action without a value sounds arbitrary. One sentence of each is enough.",
            },
            {
                "q": "What if my manager overrules me?",
                "a": "I state my concern once, in writing, with the harm and the safeguard I recommend. If it is legal or safety relevant I escalate to the next channel - security, legal, or a skip-level - and document the decision. If it is a preference call, I disagree and commit, but the record stays.",
            },
        ],
        "spoken_answer": (
            "For an ethics question I run a small decision record out loud. First the "
            "stakeholders - who is affected and who decides. Then the concrete harm: "
            "privacy, bias, unsafe output, a misleading metric. Then the constraints I "
            "really have: deadline, policy, law, contract. Then two or three options, "
            "including what I would refuse. I choose one, say why it balances harm and "
            "constraints, and attach a verifiable safeguard - a review gate, "
            "redaction, a test, monitoring, rollback. Finally I say what I would "
            "escalate and to whom, and what I would document if overruled. There is "
            "often no clean answer, so I name the trade-off I am accepting instead of "
            "pretending it away. A confident shortcut with no safeguard is the worst "
            "answer, not the fastest one."
        ),
        "project_drill": [
            {
                "q": "extended.py declares hr-ethics through the pack() helper with key_points, misconceptions, expectations and real_world. Why structured fields for a soft-skill topic?",
                "a": "The mentor builds the lesson, follow-ups and spoken answer from those fields, and the content tests assert they are non-empty. A paragraph of advice would be readable but impossible to check; structured points map to checks and failure modes.",
            },
            {
                "q": "app/coach/mentor.py's _spoken_answer truncates the answer to 900 characters. What does that imply for an ethics answer?",
                "a": "The stored answer is a compressed reference, not a full script - 900 characters is well under a minute of speech. The candidate has to expand it with their own scenario facts, which is appropriate: an ethics answer must be specific to the situation, not memorised.",
            },
            {
                "q": "tests/test_mentor.py requires followups, project_drill and spoken_answer for every topic. Why does that matter more for behavioural topics than for code?",
                "a": "There is no compiler or runtime to catch bad content. The test is the only guard that a behavioural topic ships with all its sections, so a missing drill is a test failure instead of an empty page in front of a candidate.",
            },
            {
                "q": "deep_topics.py merges deep_part_*.py modules and says a broken batch raises instead of being silently ignored. Why is that important when several agents write batches independently?",
                "a": "Each batch is written and verified in isolation, so a bad import or duplicate key must fail loudly at merge time. Silent skipping would ship a topic with a 'guided' label while everyone believes it is 'full' - a correctness bug that is invisible in the UI.",
            },
        ],
        "exercise": (
            "Run the scorer. Then rewrite the weak answer into a structured one for the "
            "same scenario and check that it reaches 'structured'. Finally, add one more "
            "red-flag phrase and show which answer trips it."
        ),
        "common_errors": [
            "Talking about values with no decision",
            "Naming no stakeholder or harm",
            "Hedging forever with 'it depends'",
            "Promising a safeguard you cannot verify",
            "Ignoring the deadline instead of trading it off explicitly",
            "Escalating everything, or nothing",
        ],
        "modifications": [
            "Add a 'tradeoff' check for the word 'but' or 'accepting' and re-score both answers.",
            "Make the scorer report the fraction of checks hit instead of a binary verdict.",
            "Add a follow-up field that requires what you would do if overruled.",
        ],
        "challenge": (
            "Write two versions of an answer to 'a colleague asks you to paste "
            "production customer data into a public demo': one pure refusal and one "
            "safe alternative with a safeguard and an escalation path. Score both, then "
            "explain which you would actually say and why."
        ),
        "interview": [
            {"q": "You are asked to ship an untested model before a demo. What do you do?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "A colleague wants private data in a demo. Respond.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Tell me about a time you had to choose between speed and correctness.", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
}
