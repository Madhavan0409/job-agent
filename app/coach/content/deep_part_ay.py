"""Deep-topic batch AY: SQL, data science, maths and data engineering.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
the package imports. This module imports nothing from the app at import time,
so it can be loaded and verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ds-visualization": {
        "depth": "full",
        "intro": (
            "In one sentence: a chart is an argument - the choice of mark, scale and colour "
            "decides which comparison the reader can make, and a dishonest scale can turn an "
            "8% difference into a 5x picture. This topic covers the encoding decisions, the "
            "honest-scale rules, working code, a real misleading-chart debugging case and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "A data visualisation maps a tidy table onto visual channels: position, length, "
            "angle, colour, size. Position and length are read far more accurately than area "
            "or angle, so the question decides the chart: distribution (histogram, box), "
            "comparison (bar or dot plot), relationship (scatter), trend over time (line), "
            "composition (stacked bar). A chart is an interface for a decision, not decoration."
        ),
        "why": (
            "Tables are precise but slow to compare; charts are fast but can lie. The same 8% "
            "difference between months looks trivial on a zero-based axis and dramatic on a "
            "truncated one. Most readers take the picture and skip the table, so the chart "
            "author is responsible for keeping the visual ratio proportional to the data "
            "ratio, labelling units and showing the denominator. A dashboard that looks good "
            "but misleads is worse than a plain table."
        ),
        "where": [
            "Month-end reports where a small change must not look like a collapse",
            "EDA: spotting distributions, outliers and relationships before modelling",
            "Power BI or notebook dashboards with filters",
            "Model evaluation plots: confusion matrix, calibration curve, residuals",
            "Communicating an A/B result together with its uncertainty",
        ],
        "how": [
            "Write the question as a sentence: 'Which month has the highest sales, and by how much?'",
            "Choose the mark and channel by the question type: bar/length for comparison, line/position for trend, scatter/position for relationship, histogram/area for distribution.",
            "Aggregate and tidy first: one row per mark, a denominator column, and an explicit order (sort categories by value unless the category has a natural order).",
            "Pick the scale honestly: bars must start at zero because length encodes the value; lines may use a focused range because slope encodes change.",
            "Label axes with units; state the time window and the denominator in the title or subtitle.",
            "Use colour for one purpose (highlight, group or magnitude) and never as the only encoding - around 8% of men have a colour-vision deficiency.",
            "Reduce chartjunk: no 3D, no gradients, no gridline noise; the data-ink ratio is a budget.",
            "Review the rendered chart against the question: can the reader answer it in five seconds, and would a different axis change their conclusion?",
        ],
        "tradeoffs": [
            "Zero baseline vs focus: bars need zero to keep length proportional; lines can zoom because the reader reads slope, but a zoomed line can still exaggerate noise.",
            "Bar vs dot plot: bars use a heavy mark that dominates the frame; a dot plot on a shared axis is just as honest and handles many categories better.",
            "Colour vs position: colour is preattentive but imprecise and inaccessible alone; position is accurate but needs space.",
            "One chart per question vs a dashboard: a dashboard shows context but invites cherry-picking and makes any single comparison smaller.",
            "Linear vs log scale: log reveals growth rates and compresses outliers but makes equal vertical distances mean ratios, which most readers misread.",
            "Static vs interactive: filters let the reader explore but multiply the number of views you must check for honesty.",
        ],
        "architecture": [
            "data layer: the tidy table (one row per observation, one column per variable)",
            "transform layer: aggregation, denominators, ordering, binning",
            "encoding layer: mark + channel + scale + colour + labels",
            "review layer: the question checklist (accurate, honest, accessible, answers the question)",
            "delivery layer: notebook, dashboard or report, all showing the same numbers",
        ],
        "worked_example": (
            "Four months of sales: 102, 105, 110, 108. On a zero-based axis the bars are 28, 29, "
            "30 and 29 cells: the ranking is visible and the differences look small - which is "
            "honest, because the true max/min ratio is 110/102 = 1.078. Truncate the axis at 100 "
            "and the same data draws 6, 15, 30 and 24 cells: March now looks five times January, "
            "a visual ratio of 5.0 for a 7.8% difference. The visual ratio should track the data "
            "ratio; a truncated bar chart is exactly where that contract breaks."
        ),
        "skeleton": """SALES = {"Jan": 102, "Feb": 105, "Mar": 110, "Apr": 108}


def bar_chart(values, width=30, baseline=0):
    # TODO: compute the span from the baseline and draw one bar per value
    # TODO: print the axis range underneath so the reader knows the scale


def ratio_check(values, baseline):
    # TODO: return (max/min of the data, max/min of the drawn lengths)
    ...


print("honest: zero baseline")
bar_chart(SALES)
print()
print("misleading: truncated baseline")
bar_chart(SALES, baseline=100)
data_ratio, visual_ratio = ratio_check(SALES, 100)
print(f"data ratio {data_ratio:.3f} vs visual ratio {visual_ratio:.1f}")
""",
        "implementation": """SALES = {"Jan": 102, "Feb": 105, "Mar": 110, "Apr": 108}


def bar_chart(values, width=30, baseline=0):
    top = max(values.values())
    span = top - baseline
    for label, value in values.items():
        filled = round((value - baseline) / span * width)
        print(f"{label:>3} | {'#' * filled:<{width}} {value}")
    print(f"axis: {baseline}..{top}")


def ratio_check(values, baseline):
    top, low = max(values.values()), min(values.values())
    return top / low, (top - baseline) / (low - baseline)


print("honest: zero baseline")
bar_chart(SALES)
print()
print("misleading: truncated baseline")
bar_chart(SALES, baseline=100)
data_ratio, visual_ratio = ratio_check(SALES, 100)
print(f"data ratio {data_ratio:.3f} vs visual ratio {visual_ratio:.1f}")
""",
        "line_notes": [
            "The baseline is a parameter: the dishonesty is a choice in the code, not a rendering accident.",
            "Bars are lengths from the baseline, so baseline=0 keeps length proportional to the value.",
            "The label column and the width are fixed so the two charts are comparable by eye.",
            "ratio_check computes both ratios: the data speaks 1.078, the truncated picture shouts 5.0.",
            "Nothing here needs a plotting library: the encoding rule is the lesson, not the renderer.",
        ],
        "expected_output": """honest: zero baseline
Jan | ############################   102
Feb | #############################  105
Mar | ############################## 110
Apr | #############################  108
axis: 0..110

misleading: truncated baseline
Jan | ######                         102
Feb | ###############                105
Mar | ############################## 110
Apr | ########################       108
axis: 100..110
data ratio 1.078 vs visual ratio 5.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A stakeholder says 'March sales exploded'. The chart was made by pointing a bar "
            "chart at a filtered month range and letting the tool auto-scale. Diagnose in this "
            "order: (1) print the underlying numbers and the axis range - if a bar chart's "
            "y-axis does not start at zero, the picture is a length lie; (2) check the filter: "
            "did the range exclude a high month? (3) check the aggregation: sum vs mean changes "
            "the story when the number of orders differs; (4) check the denominator: 'sales' "
            "might be revenue, orders or units. Fix the scale first (zero for bars, or switch "
            "to a dot plot), then re-check the aggregation and the filter, and only then talk "
            "about the story. Never 'fix' it by choosing the axis that supports the conclusion."
        ),
        "followups": [
            {
                "q": "Why must bar charts start at zero but line charts need not?",
                "a": "A bar encodes value as length, so cutting the baseline changes the encoded value. A line encodes change as slope, so a focused range is legitimate - but the axis must be labelled and the range stated, because slope magnifies noise.",
            },
            {
                "q": "When is a pie chart acceptable?",
                "a": "Almost only for a single part-to-whole question with two or three slices and a rough impression is enough. Angle is read imprecisely, many slices become indistinguishable, and comparing similar slices is nearly impossible; a sorted bar chart answers the same question better.",
            },
            {
                "q": "What is wrong with dual y-axes?",
                "a": "Two scales let you make any two series cross wherever you like by choosing the scales; the crossing looks meaningful but is an artefact. If the relationship matters, plot one series against the other (scatter) or index both to a common base.",
            },
            {
                "q": "How do you choose bins for a histogram?",
                "a": "By the question and the sample size: too few bins hide shape, too many show noise; try several and state the choice. For comparisons keep the same bins across groups, and prefer a dot or strip plot when n is small.",
            },
            {
                "q": "How do you make a chart accessible?",
                "a": "Never encode meaning in colour alone; use labels, direct text, patterns or position. Keep contrast high, provide a table or alt text with the key numbers, and check the chart in grayscale.",
            },
        ],
        "spoken_answer": (
            "I start from the question, not the chart type: comparison wants length, trend wants "
            "position over time, relationship wants a scatter, distribution wants a histogram. "
            "Then I tidy and aggregate first, keep the scale honest - zero for bars, a labelled "
            "focused range for lines - label units and denominators, and use colour for one "
            "purpose only. The check I care most about is the lie factor: does the visual ratio "
            "match the data ratio? A 7.8% difference drawn as a 5x difference is a bug in the "
            "chart, even when the numbers are correct. I finish by asking whether the reader can "
            "answer the original question in five seconds, and whether the chart would still be "
            "honest in grayscale or with a different filter."
        ),
        "project_drill": [
            {
                "q": "The daily report renders the funnel as a Markdown table rather than a bar chart. Why is a table the honest choice there?",
                "a": "Each stage is a different count with a different denominator, and the reader needs the exact numbers to decide where the funnel leaks. A table cannot distort lengths, needs no rendering dependency, and preserves the 'honest shortfall' line that states the target explicitly. See app/tracking/reports.py.",
            },
            {
                "q": "app/coach/progress.py stores avg_score as a running mean. What does one average hide that a plot of per-question scores would show?",
                "a": "The running mean keeps only ((avg * (n - 1)) + score) / n: it hides the spread, the order and the outliers. A line or dot plot of each attempt would show improvement over time, a single bad question dragging the mean, and whether variance is shrinking - none of which the mean can recover. See app/coach/progress.py, record_activity.",
            },
            {
                "q": "app/domain/scoring.py sub_scores maps verdicts to fixed numbers (100/60/40/0) for the report. What is misleading if you plot those on a 0-100 axis as measured values?",
                "a": "They are ordinal labels mapped to numbers, not measurements: the gaps between ELIGIBLE, POTENTIALLY ELIGIBLE, INSUFFICIENT and NOT ELIGIBLE are arbitrary. A bar chart implies an interval scale that does not exist; a categorical badge or colour is the honest encoding. See app/domain/scoring.py, ScoreBreakdown.sub_scores.",
            },
            {
                "q": "score bands are cut at 85 and 70 in band_for. If you plot a histogram of total scores with a line at 85, what should you check before calling the cut good?",
                "a": "The mass of the distribution on either side of the cut, how many jobs sit just below it, and whether the threshold is a business decision rather than a visual one. Bins chosen to flatter the cut can make any threshold look natural; plot the raw distribution and the count of jobs near the boundary. See app/domain/scoring.py, band_for and _thresholds.",
            },
            {
                "q": "Why does the report label a shortfall 'honest shortfall' instead of leaving it out?",
                "a": "Because omitting it removes the denominator: '12 prepared' looks fine until you know the target is 20. The report states target, prepared and the gap, which is the comparison a reader needs. A chart that only shows the achieved bar is a missing-comparison bug. See app/tracking/reports.py, daily_report.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the truncated baseline from 100 to 95 and "
            "explain why the visual ratio changes even though the data did not. Finally, make "
            "the comparison honest without changing the data: draw both months on one "
            "zero-based dot plot and state the actual ratio."
        ),
        "common_errors": [
            "Truncating a bar chart's axis to exaggerate differences.",
            "Using a pie chart for eight categories.",
            "Encoding the same quantity with area, angle and colour at once.",
            "Leaving units and the time window off the axes.",
            "Choosing the chart before writing the question.",
        ],
        "modifications": [
            "Sort the months by value and see how much easier the ranking is to read.",
            "Add a horizontal line for the average and decide whether it helps or distracts.",
            "Redraw with matplotlib and check whether the zero baseline survives the default settings.",
            "Simulate a skewed metric (one huge month) and compare linear with log scale.",
        ],
        "challenge": (
            "Write a function audit_chart(spec) that takes a small spec - chart type, baseline, "
            "units, series count - and returns warnings such as 'bar chart with non-zero "
            "baseline', 'missing unit', 'dual axis' and 'more than five pie slices'. Test it on "
            "both charts in this lesson."
        ),
        "interview": [
            {"q": "How would you visualise conversion before and after a change?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A dashboard shows a metric up 40%. How do you check it is not misleading?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you use a log scale?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ds-statistical-interpretation": {
        "depth": "full",
        "intro": (
            "In one sentence: interpretation turns a number into a defensible claim by attaching "
            "a denominator, a time window, an uncertainty interval and a scope - and by checking "
            "whether the comparison is confounded. This topic shows Simpson's paradox, a "
            "confidence interval, working code, a real 'the metric went up' debugging case and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "Statistical interpretation is the step between computing a statistic and making a "
            "claim. A statistic is a summary of a sample; an interpretation names the population, "
            "the comparison, the uncertainty and the decision it supports. It also separates "
            "statistical significance (unlikely under the null) from practical importance (large "
            "enough to change a decision), and it checks whether the pooled comparison agrees "
            "with the stratified ones."
        ),
        "why": (
            "Most bad analytics decisions are not arithmetic errors - they are missing context. "
            "A percentage without a denominator, a difference without an interval, or a pooled "
            "rate that reverses inside every segment can each send a team the wrong way. "
            "Uncertainty is also information: two overlapping intervals mean the data do not "
            "establish a winner, even if the point estimates differ. The interpreter's job is to "
            "say what the data support, what they do not, and what follows."
        ),
        "where": [
            "A/B test readouts and product decisions",
            "Model metrics: accuracy vs precision at a base rate",
            "Business dashboards where segment mix changes month to month",
            "Clinical or policy comparisons stratified by severity",
            "Any report that says 'up 2 points' without a scope",
        ],
        "how": [
            "State the question and the estimand: which quantity, in which population, over which window?",
            "Name the denominator and the time window before quoting any percentage.",
            "Report a point estimate with an interval, not a lone number.",
            "Stratify by the plausible confounder and compare the stratum results with the pooled result.",
            "Distinguish significance (evidence against the null), effect size (magnitude) and importance (does it change a decision).",
            "Check selection: who entered the sample, who dropped out, and whether the groups are comparable.",
            "Say explicitly what the data cannot establish, then state the decision and its cost.",
        ],
        "tradeoffs": [
            "Pooled vs stratified: pooled is precise but can be confounded; stratified is valid per group but noisier and needs more data.",
            "Confidence interval vs p-value: the interval carries the effect size and the uncertainty in one object; the p-value answers only the null question.",
            "Analytic vs bootstrap interval: analytic is fast and assumption-dependent; bootstrap is assumption-light but needs compute and a representative sample.",
            "Simplicity vs nuance in communication: one headline is memorable but drops scope; a full caveat list is honest but unread.",
            "Standardised rates vs raw strata: standardisation enables comparison but depends on the chosen reference population.",
        ],
        "architecture": [
            "question -> estimand (a number plus a population plus a window)",
            "design and sample -> what was measured, what was selected",
            "estimate -> point estimate + uncertainty interval",
            "sensitivity -> stratification, alternative denominators, bootstrap",
            "decision -> what the evidence supports, what it does not, what it costs",
        ],
        "worked_example": (
            "Two treatments, stratified by stone size. In the small-stone stratum A succeeds 81/87 "
            "(93.1%) vs B 234/270 (86.7%); in the large-stone stratum A 192/263 (73.0%) vs B 55/80 "
            "(68.8%). A wins in both strata. Pooled, though, A is 273/350 (78.0%) and B is 289/350 "
            "(82.6%) - B looks better - because B was mostly given the easy small stones (270 of "
            "350) while A mostly saw the hard large ones (263 of 350). The pooled comparison is "
            "confounded by severity; the stratified one answers the clinical question. The 95% "
            "Wilson intervals for the pooled rates overlap, so even the pooled difference is not "
            "established."
        ),
        "skeleton": """import math

STRATA = {
    "small": {"A": (81, 87), "B": (234, 270)},
    "large": {"A": (192, 263), "B": (55, 80)},
}


def wilson(successes, n, z=1.96):
    # TODO: centre and margin for the Wilson score interval
    ...


for name, groups in STRATA.items():
    for group, (successes, n) in groups.items():
        print(f"{name:>5} {group}: {successes}/{n} = {successes / n:.3f}")

# TODO: pool each group across strata and print rate with its interval
# TODO: report the pooled winner, the per-stratum winners and whether intervals overlap
""",
        "implementation": """import math

# Two treatments, stratified by severity: A looks better in each stratum,
# B looks better when the strata are pooled (Simpson's paradox).
STRATA = {
    "small": {"A": (81, 87), "B": (234, 270)},
    "large": {"A": (192, 263), "B": (55, 80)},
}


def wilson(successes, n, z=1.96):
    p = successes / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return centre - margin, centre + margin


for name, groups in STRATA.items():
    for group, (successes, n) in groups.items():
        print(f"{name:>5} {group}: {successes}/{n} = {successes / n:.3f}")

pooled = {}
for group in ("A", "B"):
    successes = sum(groups[group][0] for groups in STRATA.values())
    n = sum(groups[group][1] for groups in STRATA.values())
    low, high = wilson(successes, n)
    pooled[group] = (successes / n, low, high)
    print(f"pooled {group}: {successes}/{n} = {successes / n:.3f} CI [{low:.3f}, {high:.3f}]")

winner = max(pooled, key=lambda group: pooled[group][0])
stratum_winners = {
    name: max(groups, key=lambda group: groups[group][0] / groups[group][1])
    for name, groups in STRATA.items()
}
overlap = pooled["A"][1] <= pooled["B"][2] and pooled["B"][1] <= pooled["A"][2]
print("pooled point-estimate winner:", winner)
print("stratum winners:", stratum_winners)
print("95% CIs overlap:", overlap)
""",
        "line_notes": [
            "STRATA keeps the numerator and denominator together: a rate without its n is not a fact.",
            "Wilson is used instead of the normal approximation because it behaves sanely for rates near 0 or 1 and small n.",
            "The centre pulls the raw rate toward 0.5 by a factor that shrinks as n grows.",
            "Pooling adds numerators and denominators across strata - which mixes the severity distributions, the confounder.",
            "The stratum winners are computed from the same data as the pooled winner; when they disagree, the pooled number is the one that needs explaining.",
            "Overlapping intervals are a conservative warning, not a formal test: non-overlap implies a difference, overlap does not prove none.",
        ],
        "expected_output": """small A: 81/87 = 0.931
small B: 234/270 = 0.867
large A: 192/263 = 0.730
large B: 55/80 = 0.688
pooled A: 273/350 = 0.780 CI [0.734, 0.820]
pooled B: 289/350 = 0.826 CI [0.782, 0.862]
pooled point-estimate winner: B
stratum winners: {'small': 'A', 'large': 'A'}
95% CIs overlap: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A product report says 'conversion rose 2 points overall' but every segment fell. "
            "That is Simpson's paradox: the mix shifted toward a high-converting segment (for "
            "example more desktop traffic), so the pooled rate rose while each segment got "
            "worse. Diagnose by (1) recomputing the pooled rate from the segment table, (2) "
            "checking the segment composition before and after, and (3) computing a standardised "
            "rate with a fixed reference mix. If the standardised rate falls, the 'improvement' "
            "was composition. Fix the report - show strata and the standardised number - before "
            "fixing the product. A second classic: a model is 90% accurate but the base rate is "
            "5%, so precision can be around a third; always ask 'accurate relative to what?'."
        ),
        "followups": [
            {
                "q": "What is the difference between statistical significance and practical importance?",
                "a": "Significance is evidence that the effect is unlikely under the null; importance is whether the effect is large enough to change a decision. A huge sample makes a tiny, useless effect significant; a small sample can hide a large effect. Report the effect size and its interval, then argue about importance in domain terms.",
            },
            {
                "q": "Why report a confidence interval instead of just a p-value?",
                "a": "The interval carries the effect size, its uncertainty and the units in one object, and non-overlap with a decision threshold is directly readable. A p-value collapses all of that into one number and invites the binary 'significant / not' mistake.",
            },
            {
                "q": "How do you detect Simpson's paradox before it embarrasses you?",
                "a": "Stratify every pooled comparison by the plausible confounder and compare the stratum direction with the pooled direction. Also check whether the group sizes or mix changed between the periods being compared; a large composition shift is the usual warning sign.",
            },
            {
                "q": "A test is 99% sensitive and 5% false positive at 1% prevalence. What is P(sick | positive)?",
                "a": "About 16.7%: P(positive) = 0.99 * 0.01 + 0.05 * 0.99 = 0.0594, and P(sick and positive) = 0.0099, so 0.0099 / 0.0594 = 0.167. Most positives come from the large healthy group - the base rate dominates, which is why prevalence must be stated with any test metric.",
            },
            {
                "q": "What does 'the data cannot establish a winner' mean, and when do you say it?",
                "a": "It means the uncertainty is larger than the observed difference: overlapping intervals, a wide interval spanning zero, or a small sample. You say it when the decision would flip under a plausible different sample - and then propose what would settle it: more data, a paired design or a stratified analysis.",
            },
        ],
        "spoken_answer": (
            "A statistic becomes an interpretation only when I attach a population, a denominator, "
            "a time window and an uncertainty interval. Then I check the comparison itself: is it "
            "pooled or stratified, and do the two agree? Simpson's paradox is the standard trap - "
            "a treatment can win in every severity stratum and lose overall because the mix of "
            "patients differs. So I report the strata, a standardised rate and the interval. I "
            "separate significance from importance: with enough data a 0.1-point lift is "
            "significant, but if nobody would change a decision it is not important. Finally I "
            "state what the data cannot say and what it would cost to find out."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py weights five rubric dimensions and recomputes the final score from them. Why does that make the score interpretable?",
                "a": "Because the weights are explicit (technical 0.35, conceptual 0.20, practical 0.20, clarity 0.15, structure 0.10) and the final score is always recomputed rather than trusted from the LLM. A reader can decompose it: which dimension moved the number? An opaque single score cannot be argued with. See app/coach/evaluation.py, WEIGHTS.",
            },
            {
                "q": "app/domain/scoring.py caps the total at 40 when any blocker exists. What is the interpretation of that cap - and what is it not?",
                "a": "It is a decision rule: a blocker means the listing cannot enter the approval queue regardless of the weighted average. It is not a probabilistic statement about the job - the score is a ranking heuristic, not a calibrated probability of success. Saying '95% match' would overclaim; the score orders candidates, the eligibility verdict gates them. See app/domain/scoring.py, score_job.",
            },
            {
                "q": "app/domain/matching.py aggregates counts by band (high, approval, low) after scoring. What should you check before comparing those counts across two runs?",
                "a": "The denominators: how many jobs were scored, and whether the source mix changed. A run that scored 200 jobs and one that scored 40 have incomparable counts; compare rates with their uncertainty, and stratify by source, or the mix shift will read as an improvement. See app/domain/matching.py, run_matching.",
            },
            {
                "q": "app/coach/progress.py uses PASS_SCORE = 60, WEAK_SCORE = 55 and RESOLVE_SCORE = 70. What is the risk of three fixed cutoffs like that?",
                "a": "They are policy thresholds, not measurements: a learner at 59 is not meaningfully different from one at 61, yet the labels flip. The 55/70 gap also creates a band where a topic is weak but not resolvable, which can trap a learner. It is fine as a product rule if the labels are presented as coarse categories, not as precise ability estimates. See app/coach/progress.py.",
            },
            {
                "q": "tests/test_scoring_regressions.py pins specific score outcomes. Why is a regression test part of statistical interpretation, not just engineering?",
                "a": "Because weights, caps and thresholds encode decisions, and a small code change can silently flip many verdicts. Pinned cases make the decision rule explicit and force the author to argue for a change instead of drifting. It is the same discipline as reporting the estimand: define exactly what the number means, then test that it still means it. See tests/test_scoring_regressions.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then edit one cell so the pooled winner matches the stratum "
            "winners, and explain which number (n, rate, or mix) made the paradox disappear. "
            "Finally, compute the standardised rate for A and B using the pooled stratum sizes as "
            "the reference mix and compare it with the raw pooled rate."
        ),
        "common_errors": [
            "Quoting a percentage without its denominator.",
            "Treating p < 0.05 as proof of importance - or of causation.",
            "Comparing pooled rates when the group mix changed.",
            "Reading overlapping intervals as proof of no difference.",
            "Reporting 'accuracy' for an imbalanced classifier without precision and recall.",
        ],
        "modifications": [
            "Add a precision function for a 90%-accurate test at 5% prevalence and see how far it is from 90%.",
            "Replace the Wilson interval with a bootstrap and compare the endpoints.",
            "Standardise both treatments to the pooled stone-size mix and print the adjusted rates.",
            "Halve every numerator and denominator and watch the intervals widen.",
        ],
        "challenge": (
            "Write a two-page decision memo from the lesson output: the claim, the stratified "
            "evidence, the uncertainty, the confounder, the recommendation, and the one additional "
            "measurement that would most reduce the uncertainty."
        ),
        "interview": [
            {"q": "How would you explain Simpson's paradox with an example?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Your A/B test is significant but the effect is tiny. What do you recommend?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you communicate uncertainty to a non-technical stakeholder?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "math-probability": {
        "depth": "full",
        "intro": (
            "In one sentence: a probability is a measure on a sample space, and every rule - "
            "complement, addition, multiplication, conditioning - is bookkeeping over that space. "
            "This topic covers the rules, the two classic traps (double counting and assuming "
            "independence), working code, a real conditional-probability bug and the follow-ups "
            "an interviewer will ask."
        ),
        "what": (
            "A probability space is a set of outcomes (the sample space), a set of events "
            "(subsets), and a measure P with P(space) = 1, P(A) >= 0 and P(A or B) = P(A) + P(B) "
            "for disjoint events. A random variable assigns a number to each outcome; its "
            "expectation is the probability-weighted average. Conditional probability restricts "
            "the space to B: P(A | B) = P(A and B) / P(B), which is the definition behind Bayes' "
            "theorem."
        ),
        "why": (
            "Metrics are expectations, sampling is probability, and uncertainty reasoning is "
            "unavoidable in models and experiments. The complement rule turns 'at least one' "
            "from a messy union into a single subtraction; the addition rule must subtract the "
            "intersection or it double counts; independence must be checked, not assumed, "
            "before multiplying. These three mistakes account for most wrong answers in "
            "interviews and in dashboards."
        ),
        "where": [
            "Evaluation metrics: accuracy is an expectation over a test distribution",
            "Sampling and generation: temperature, top-p, rejection sampling",
            "A/B testing and confidence intervals",
            "Hash collisions, birthday paradox, load balancing",
            "Base rates in classifier precision and medical tests",
        ],
        "how": [
            "Define the sample space explicitly, and decide whether outcomes are equally likely.",
            "Express the event as a subset, then count it (enumeration) or decompose it using the rules.",
            "Prefer the complement for 'at least one': P(not A) = 1 - P(A).",
            "Use the addition rule with the intersection: P(A or B) = P(A) + P(B) - P(A and B).",
            "Check independence before multiplying: P(A and B) = P(A) * P(B) only if the events are independent.",
            "For dependent events use the general product: P(A and B) = P(A) * P(B | A).",
            "Condition by restricting the space, not by multiplying probabilities: P(A | B) = count(A and B) / count(B).",
            "Cross-check an analytic answer with a full enumeration or a seeded simulation.",
        ],
        "tradeoffs": [
            "Exhaustive enumeration vs simulation: enumeration is exact but only for small, discrete spaces; simulation scales but adds sampling error and needs a seed for reproducibility.",
            "Direct counting vs complement: direct is intuitive for small events; the complement wins for 'at least one', where the direct union has many overlapping pieces.",
            "Marginal vs conditional: the marginal answers 'how often overall', the conditional answers 'given what I now know' - they can differ a lot and both can be correct for different questions.",
            "Exact rules vs independence assumptions: assuming independence simplifies enormously but is exactly the assumption that fails in practice.",
            "A probability vs a calibrated score: a model score is only a probability if it has been calibrated; otherwise it is an ordering.",
        ],
        "architecture": [
            "experiment or data-generating process",
            "sample space of outcomes",
            "events as subsets (and their intersections and complements)",
            "probability measure via counting, rules or simulation",
            "random variable and expectation for metrics",
            "conditional space for evidence-based updates",
        ],
        "worked_example": (
            "Two dice, 36 equally likely outcomes. P(sum = 7) = 6/36 = 0.167 because there are six "
            "favourable pairs. P(at least one 6) = 11/36 = 0.306 by the complement (36 - 25 pairs "
            "with no 6). Doubles are independent per die, so P(6 then 6) = 1/36 = 0.028. But the "
            "events are not independent when conditioned: given at least one 6, only 11 outcomes "
            "remain and 2 of them sum to 7, so P(sum = 7 | at least one 6) = 2/11 = 0.182 - larger "
            "than the marginal 0.167. The birthday check shows the same style of counting in a "
            "bigger space: 23 people give P(shared birthday) = 1 - 365*364*.../365^23 = 0.507."
        ),
        "skeleton": """from itertools import product

die = range(1, 7)
space = list(product(die, die))


def p(event, outcomes=space):
    # TODO: count outcomes satisfying event and divide by len(outcomes)
    ...


print("sample space:", len(space))
# TODO: print P(sum=7), P(at least one 6), its complement, P(6 then 6)
# TODO: print P(sum=7 | at least one 6) by restricting the space
# TODO: birthday probability for 23 people using the complement
""",
        "implementation": """from itertools import product

die = range(1, 7)
space = list(product(die, die))


def p(event, outcomes=space):
    return sum(1 for outcome in outcomes if event(outcome)) / len(outcomes)


print("sample space:", len(space))
print("P(sum=7):", round(p(lambda o: sum(o) == 7), 4))
print("P(at least one 6):", round(p(lambda o: 6 in o), 4))
print("complement P(no 6):", round(1 - p(lambda o: 6 in o), 4))
print("P(6 then 6):", round(p(lambda o: o == (6, 6)), 4), "product:", round((1 / 6) * (1 / 6), 4))
print("P(sum=7 | at least one 6):", round(p(lambda o: sum(o) == 7, [o for o in space if 6 in o]), 4))

people = 23
p_all_different = 1.0
for k in range(people):
    p_all_different *= (365 - k) / 365
print("birthday n=23, P(shared):", round(1 - p_all_different, 4))
""",
        "line_notes": [
            "space is the whole sample space: every rule below is counting inside it.",
            "p takes the outcome set as a parameter, which is exactly what conditioning does - it swaps the space.",
            "The complement is not extra counting: 1 - P(hit) is the cleanest route for 'at least one'.",
            "P(6 then 6) is compared with the product 1/6 * 1/6 to demonstrate independence rather than assume it.",
            "Conditioning on 'at least one 6' shrinks the space to 11 outcomes, so the conditional probability is not the marginal one.",
            "The birthday loop multiplies 'all different' probabilities step by step; the answer is the complement.",
        ],
        "expected_output": """sample space: 36
P(sum=7): 0.1667
P(at least one 6): 0.3056
complement P(no 6): 0.6944
P(6 then 6): 0.0278 product: 0.0278
P(sum=7 | at least one 6): 0.1818
birthday n=23, P(shared): 0.5073""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate computes P(at least one 6 in two rolls) as 1/6 + 1/6 = 1/3. The correct "
            "answer is 11/36 = 0.306. The additions double-count the outcome (6, 6), which is in "
            "both events: the addition rule needs - P(A and B) = - 1/36. Diagnose by enumerating "
            "the space and counting the union by hand (11 outcomes), or by using the complement "
            "(25 outcomes with no 6). A second classic: P(sum = 7 | at least one 6) computed as "
            "P(sum = 7) because the events are 'obviously independent' - they are not: conditioning "
            "restricts the space to 11 outcomes, 2 of which sum to 7. Always write the restricted "
            "space explicitly when the question says 'given'."
        ),
        "followups": [
            {
                "q": "What is the difference between mutually exclusive and independent?",
                "a": "Mutually exclusive means they cannot both happen: P(A and B) = 0. Independent means one happening does not change the other's probability: P(A and B) = P(A)P(B). If A and B are mutually exclusive and both have positive probability, they are strongly dependent - knowing A happened tells you B did not.",
            },
            {
                "q": "Why does the birthday paradox feel wrong?",
                "a": "Because people compare with themselves: 'someone shares MY birthday' is about 23/365. The event counted is any pair sharing a birthday, and there are 23*22/2 = 253 pairs, each with probability 1/365 - so collisions become likely fast. The complement product makes it exact: 0.507 at 23 people.",
            },
            {
                "q": "How would you estimate a probability by simulation, and how do you know it is close?",
                "a": "Draw many independent samples, count the event, and divide. The standard error of the estimate is sqrt(p(1-p)/n), so with n = 10,000 and p = 0.3 it is about 0.0046 - report an interval. Seed the generator so the run is reproducible, and cross-check a small case against exhaustive enumeration.",
            },
            {
                "q": "A model outputs 0.9. What would you check before calling that a probability?",
                "a": "Calibration: across all cases scored around 0.9, is the observed frequency about 0.9? Check a reliability diagram and the base rate of the evaluation set. If it is uncalibrated, 0.9 is only a ranking score - fine for ordering, wrong for expected-value or threshold decisions.",
            },
            {
                "q": "What is an expectation, and why do metrics use it?",
                "a": "The probability-weighted average of a random variable, E[X] = sum x P(x) for discrete cases. A metric on a sampled test set is an estimate of it, which is why it should be reported with an interval - the point estimate alone hides sampling error.",
            },
        ],
        "spoken_answer": (
            "I reason about a probability by writing down the sample space first, then expressing "
            "the event as a subset. For 'at least one' I use the complement; for a union I subtract "
            "the intersection; before multiplying I check independence, and if the events are "
            "dependent I condition instead. Conditioning is literally replacing the space - that "
            "is why P(sum=7 | at least one 6) is 2/11, not 6/36. I cross-check with enumeration "
            "or a seeded simulation, and when a number comes from a model I ask whether it is "
            "calibrated before treating it as a probability rather than a score."
        ),
        "project_drill": [
            {
                "q": "The six weights in app/domain/scoring.py sum to 1.0. Why is the weighted total an expectation?",
                "a": "Each component score is weighted by its share and summed: total = sum(w_k * x_k) with weights summing to 1, which is exactly E[X] for a random variable taking x_k with probabilities w_k. That makes the weights interpretable as a budget of attention across signals. See app/domain/scoring.py, score_job.",
            },
            {
                "q": "band_for cuts at 85 and 70. Given a distribution of job scores, how would you compute the probability of landing in each band?",
                "a": "Integrate (or count) the score distribution over each interval: P(high) = P(score >= 85), P(approval) = P(70 <= score < 85), P(low) = P(score < 70). With an empirical sample that is just the fraction of jobs in each band - which is what run_matching counts. The threshold is a decision rule; the band probabilities describe how many decisions it produces. See app/domain/scoring.py and app/domain/matching.py.",
            },
            {
                "q": "The eligibility verdict in app/domain/eligibility.py is a rule-based label, not a probability. Why does that distinction matter when you report 'potentially eligible'?",
                "a": "Because a verdict is a three-valued decision over known criteria (ELIGIBLE, NOT ELIGIBLE, INSUFFICIENT INFORMATION, POTENTIALLY), while a probability would require a calibrated model over a population. Saying '70% eligible' without calibration would invent precision. The honest statement is the verdict plus the reasons that produced it. See app/domain/eligibility.py.",
            },
            {
                "q": "app/coach/progress.py updates avg_score incrementally as ((avg * (n - 1)) + score) / n. Show that this equals the mean, and say what it assumes.",
                "a": "By induction: after n scores the estimate is the sum of the first n divided by n, and adding one more gives ((S/n) * n + x) / (n + 1) = (S + x) / (n + 1). It assumes every observation gets equal weight - there is no decay, so an old bad question drags the average forever, and no variance estimate is kept. See app/coach/progress.py, record_activity.",
            },
            {
                "q": "run_matching counts a job as 'potentially eligible' in the else branch. What does that default hide?",
                "a": "It merges POTENTIALLY and INSUFFICIENT INFORMATION into one bucket, so a job with missing requirements and a job with real partial evidence look identical in the stats. That is a three-valued-logic problem: unknown is not the same as maybe. Keep the verdict itself in the output and treat 'unknown' as a separate count. See app/domain/matching.py, run_matching.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the complement and compute P(at least one 6) "
            "directly with the addition rule - including the intersection - and confirm the number "
            "matches. Finally, condition on 'sum is even' and compare P(at least one 6 | sum even) "
            "with the marginal."
        ),
        "common_errors": [
            "Adding probabilities of overlapping events without subtracting the intersection.",
            "Multiplying probabilities without checking independence.",
            "Confusing P(A | B) with P(B | A) - the prosecutor's fallacy.",
            "Treating a model score as a calibrated probability.",
            "Forgetting that 'at least one' is usually a complement problem.",
        ],
        "modifications": [
            "Change the die to a loaded die (weights 1..6) and recompute every probability.",
            "Replace the exact birthday loop with a seeded simulation of 10,000 groups and compare.",
            "Add P(sum = 7 or at least one 6) using inclusion-exclusion and verify by counting.",
            "Compute P(at least one 6) for three rolls and check it against 1 - (5/6)^3.",
        ],
        "challenge": (
            "Implement a seeded Monte Carlo estimator for P(shared birthday) with a standard error, "
            "run it for n = 10, 23 and 50, and compare each estimate with the exact formula in an "
            "interval."
        ),
        "interview": [
            {"q": "Two dice are rolled; at least one is 6. What is the probability the sum is 7?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain the difference between independent and mutually exclusive events.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "A test is 99% accurate and the disease is rare. Interpret a positive result.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-lakehouse": {
        "depth": "full",
        "intro": (
            "In one sentence: a lakehouse is cheap object storage plus a table-format metadata "
            "layer that gives ACID commits, schema evolution and time travel over ordinary "
            "Parquet files. This topic covers the file-and-snapshot model, compaction and vacuum, "
            "working code, a real time-travel-after-maintenance bug and the follow-ups an "
            "interviewer will ask."
        ),
        "what": (
            "A data lake stores raw files in object storage. A lakehouse adds a table format - "
            "Delta Lake, Apache Iceberg or Hudi - whose metadata records the schema, the set of "
            "data files belonging to each snapshot, and the commit history. Readers resolve the "
            "current snapshot instead of listing the directory; writers commit new files plus a "
            "metadata update atomically. The data stays in open columnar files; the table "
            "semantics live in the metadata."
        ),
        "why": (
            "Object storage is cheap, durable and decoupled from compute, but a bare directory of "
            "files has no transactions, no schema, no isolation between readers and writers, and "
            "no way to ask what the table looked like yesterday. The lakehouse restores those "
            "database properties without giving up cheap storage - so one copy of data can serve "
            "BI, ML and batch jobs, and a failed job can be rolled back by moving a pointer "
            "instead of deleting files."
        ),
        "where": [
            "A history table that must be queried as of a date for an audit",
            "ML feature stores reading one consistent snapshot while training runs",
            "Raw event storage where batch and streaming writers land the same table",
            "Cheap long-term storage with warehouse-style SQL on top",
            "Regulated data where deletion and retention must be provable",
        ],
        "how": [
            "Write data files (usually Parquet) into object storage; they are immutable once written.",
            "Write a manifest or metadata file listing the files, schema and statistics for the new snapshot.",
            "Commit atomically by swapping the table's current metadata pointer - readers see the old or the new snapshot, never a half-written one.",
            "Enforce the schema on write; evolve it by changing metadata, not by rewriting old files.",
            "Read by resolving a snapshot to its file list, then scanning only those files (partition pruning skips more).",
            "Compact small files into larger ones and write a new snapshot that references the compacted files.",
            "Expire old snapshots and vacuum unreferenced files according to a retention policy.",
            "Register the table in a catalogue so engines and people can find it, with ownership and freshness metadata.",
        ],
        "tradeoffs": [
            "Lakehouse vs warehouse: open storage and cheap separation of compute vs a managed, fast, but proprietary system; lakehouse operations (compaction, vacuum, catalogues) are your job.",
            "Copy-on-write vs merge-on-read: copy-on-write keeps reads fast but rewrites files on every update; merge-on-read writes deletes/updates cheaply but reads must merge them.",
            "Many small files vs few large ones: small files give fast incremental writes and high parallelism but hurt scan and metadata overhead; compaction trades write cost for read speed.",
            "Long retention vs storage cost: time travel and audit need old snapshots; vacuum reclaims space but destroys history.",
            "Open table format vs built-in formats: interoperability and no lock-in vs fewer moving parts and vendor optimisation.",
            "Partitioning vs clustering: partitions prune by directory but over-partition into small files; clustering sorts within files and needs a table format that supports it.",
        ],
        "architecture": [
            "object storage: immutable data files (Parquet) + metadata files",
            "table metadata: schema, current snapshot pointer, snapshot log, manifests of data files",
            "writer: create data files -> write metadata -> atomic commit",
            "reader: resolve snapshot -> manifest -> prune -> scan files",
            "maintenance: compaction (small files), expire snapshots, vacuum (unreferenced files)",
            "catalogue: table names, owners, descriptions, freshness, access policies",
        ],
        "worked_example": (
            "The lesson's MiniTable starts empty. Appending part-1 with two rows commits snapshot "
            "v0 containing [part-1]; appending part-2 commits v1 [part-1, part-2]. A reader at v0 "
            "still sees one row after v1 exists - that is time travel. Compaction writes one file "
            "with all three rows and commits v2 whose file list is only [part-compacted]; old "
            "snapshots still point at the old files, so v0 keeps working. Vacuum with keep=1 drops "
            "every file not referenced by the latest snapshot and trims the history to one "
            "snapshot: the table is smaller, and v0 is gone. That is exactly the retention "
            "trade-off a lakehouse administrator manages."
        ),
        "skeleton": """class MiniTable:
    # TODO: schema, files dict, snapshots list
    def append(self, file_name, rows):
        # TODO: split rows into accepted/rejected by schema
        # TODO: store accepted rows and commit a new snapshot
        ...
    def read(self, version=None):
        # TODO: resolve the snapshot (latest by default) and read its files
        ...
    def compact(self, file_name):
        # TODO: rewrite all live rows into one file and commit
        ...
    def vacuum(self, keep=1):
        # TODO: delete files not referenced by the kept snapshots and trim history
        ...


table = MiniTable(["id", "city"])
# TODO: two appends, a time-travel read, a compaction, a vacuum
""",
        "implementation": """class MiniTable:
    \"\"\"A toy lakehouse table: immutable data files plus snapshot metadata.\"\"\"

    def __init__(self, schema):
        self.schema = list(schema)
        self.files = {}       # file name -> immutable list of rows
        self.snapshots = []   # each snapshot: {"version", "files", "op"}

    def _commit(self, files, op):
        self.snapshots.append({"version": len(self.snapshots), "files": list(files), "op": op})

    def append(self, file_name, rows):
        good = [row for row in rows if all(column in row for column in self.schema)]
        bad = [row for row in rows if any(column not in row for column in self.schema)]
        if good:
            self.files[file_name] = good
            current = self.snapshots[-1]["files"] if self.snapshots else []
            self._commit([*current, file_name], f"append {file_name}")
        return len(good), len(bad)

    def read(self, version=None):
        snapshot = self.snapshots[-1] if version is None else self.snapshots[version]
        return [row for name in snapshot["files"] for row in self.files[name]]

    def compact(self, file_name):
        rows = self.read()
        self.files[file_name] = rows
        self._commit([file_name], f"compact into {file_name}")
        return len(rows)

    def vacuum(self, keep=1):
        live = set(self.snapshots[-keep]["files"])
        dropped = sorted(name for name in self.files if name not in live)
        for name in dropped:
            del self.files[name]
        self.snapshots = self.snapshots[-keep:]
        return dropped


table = MiniTable(["id", "city"])
print("append 1:", table.append("part-1.parquet", [{"id": 1, "city": "Pune"}, {"id": 2}]))
print("append 2:", table.append("part-2.parquet", [{"id": 2, "city": "Delhi"}, {"id": 3, "city": "Kochi"}]))
print("latest files:", table.snapshots[-1]["files"])
print("latest rows:", table.read())
print("time travel v0:", table.read(0))
print("compacted rows:", table.compact("part-compacted.parquet"))
print("latest files after compaction:", table.snapshots[-1]["files"])
print("time travel v0 still works:", table.read(0))
print("vacuumed files:", table.vacuum(keep=1))
print("files after vacuum:", sorted(table.files))
print("snapshots after vacuum:", len(table.snapshots))
""",
        "line_notes": [
            "Data files are immutable: a commit only adds a name to a snapshot's file list.",
            "A snapshot is a file list, not a copy of the data - which is why time travel is cheap.",
            "append enforces the schema at the door and returns accepted/rejected counts instead of silently dropping rows.",
            "read resolves a snapshot first; version=None means the latest pointer.",
            "compact writes a new file containing the live rows and commits a snapshot that references only it.",
            "vacuum deletes files no kept snapshot references - and trims the snapshot history, so old versions stop resolving.",
        ],
        "expected_output": """append 1: (1, 1)
append 2: (2, 0)
latest files: ['part-1.parquet', 'part-2.parquet']
latest rows: [{'id': 1, 'city': 'Pune'}, {'id': 2, 'city': 'Delhi'}, {'id': 3, 'city': 'Kochi'}]
time travel v0: [{'id': 1, 'city': 'Pune'}]
compacted rows: 3
latest files after compaction: ['part-compacted.parquet']
time travel v0 still works: [{'id': 1, 'city': 'Pune'}]
vacuumed files: ['part-1.parquet', 'part-2.parquet']
files after vacuum: ['part-compacted.parquet']
snapshots after vacuum: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A time-travel query that worked yesterday now fails with 'file not found' after a "
            "maintenance job. Cause: vacuum deleted data files that old snapshots still "
            "reference, because the file-retention window was shorter than the snapshot-retention "
            "window. Diagnose by listing the snapshots and the files each one references, then "
            "comparing with what is on disk - the missing files will belong to snapshots you are "
            "still querying. Fix by aligning the two retention settings (expire snapshots first, "
            "then vacuum), and never delete files by hand. A second lakehouse classic: queries "
            "slow down as thousands of tiny files accumulate; check the file count per snapshot "
            "and run compaction instead of increasing the cluster size."
        ),
        "followups": [
            {
                "q": "What does a table format actually add over a directory of Parquet files?",
                "a": "A schema, a snapshot history, ACID commits, isolation between readers and writers, and statistics for pruning. The files are the same; the metadata turns a folder into a table that a database can query safely.",
            },
            {
                "q": "Why is time travel cheap?",
                "a": "Because a snapshot is a pointer to a file list, and data files are immutable. Reading an old version means resolving an old file list - no copy of the data is made. It becomes expensive only in storage, because old files must be retained, and it disappears after vacuum.",
            },
            {
                "q": "When would you choose merge-on-read over copy-on-write?",
                "a": "When updates or deletes are frequent or touch many rows and write latency matters: merge-on-read writes small delete/update files instead of rewriting whole files. The cost moves to readers, which must merge them - so it suits write-heavy, read-occasionally workloads. Copy-on-write suits read-heavy tables with rare updates.",
            },
            {
                "q": "What is the small-file problem and how do you manage it?",
                "a": "Many tiny files mean many open operations, metadata overhead and poor scan throughput - a streaming writer can create thousands per hour. Compact periodically into target-size files, tune the writer's file size and trigger interval, and monitor file count per partition rather than only total bytes.",
            },
            {
                "q": "How does the lakehouse relate to a data warehouse?",
                "a": "Both answer analytical SQL. A warehouse couples storage and compute in one managed product with strong performance and governance; a lakehouse keeps data in open files on object storage and puts the table semantics in an open format. In practice many warehouses can query lakehouse tables, so the boundary is the table format, not the SQL engine.",
            },
        ],
        "spoken_answer": (
            "A lakehouse is object storage plus a table format. The data files are immutable "
            "Parquet; the metadata records the schema and, for each snapshot, the list of files. "
            "A writer commits new files and a new metadata pointer atomically, so readers see a "
            "consistent snapshot and can also read an old one - that is time travel. Operations "
            "are the price: compaction to fix small files, snapshot expiry and vacuum to reclaim "
            "storage, and a catalogue for ownership and discovery. The trade-offs are "
            "copy-on-write versus merge-on-read, retention versus cost, and open interoperability "
            "versus the operational burden you now own."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py keeps MIGRATIONS and COLUMN_MIGRATIONS instead of rewriting the database. How is that like a table format's metadata layer?",
                "a": "Schema evolution is recorded as ordered metadata and applied only when missing, exactly as a table format changes its schema in metadata while leaving old data files untouched. init_db checks schema_migrations for applied versions, so the operation is idempotent - the same discipline as resolving a snapshot instead of replaying every write. See app/db/base.py.",
            },
            {
                "q": "app/db/base.py sets PRAGMA journal_mode=WAL and busy_timeout=30000 for SQLite. Why does that matter for concurrent readers while a writer commits?",
                "a": "WAL keeps the last committed state readable while a writer appends to the log, so readers are not blocked by the writer - the same isolation a lakehouse snapshot gives between a reader resolving v1 and a writer committing v2. The busy timeout handles the remaining contention instead of failing immediately. See app/db/base.py, the connect hook.",
            },
            {
                "q": "app/tracking/service.py keeps status_history as JSON on each application. What is the difference between that and a lakehouse snapshot?",
                "a": "status_history is an audit trail inside a mutable row: it records transitions for one entity but there is no consistent table-wide version to query 'as of' a time, and the row can be updated in place. A lakehouse snapshot versions the whole table's file list atomically. The row history is good for explaining one application; the snapshot is what gives reproducible table reads. See app/tracking/service.py, get_or_create_application.",
            },
            {
                "q": "The job agent stores requirements and eligibility reasons in JSON columns. What breaks when you export one JSON file per job per day to a lake?",
                "a": "You get the small-file problem: thousands of tiny JSON files, slow listings and poor scan throughput, plus schema drift because JSON is untyped. The lakehouse answer is to land raw JSON as an immutable bronze layer, then compact into partitioned Parquet with a declared schema for silver/gold. See app/db/models.py and app/db/base.py, COLUMN_MIGRATIONS.",
            },
            {
                "q": "app/pipeline.py writes a daily Markdown report to documents_dir/reports while the rows stay in the database. Why keep both instead of one file?",
                "a": "They serve different access patterns: the database supports filtering, joins and re-rendering any date, while the report is a derived, human-readable artefact for one run. Keeping raw data authoritative and reports derived is the same bronze/gold separation as a lakehouse - the report can always be rebuilt from the source of truth. See app/pipeline.py and app/tracking/reports.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then comment out the vacuum call and show that time travel "
            "to v0 still works after compaction. Finally, add a retention parameter so vacuum "
            "keeps the last two snapshots and describe which files survive and why."
        ),
        "common_errors": [
            "Treating a lakehouse as 'a data lake with a new name' - the table format is the point.",
            "Running vacuum while long-running readers still pin old snapshots.",
            "Ignoring small files until queries time out.",
            "Assuming object storage is a filesystem with atomic renames - commits must be designed.",
            "Skipping the catalogue, so nobody knows who owns a table or whether it is fresh.",
        ],
        "modifications": [
            "Add an update operation that rewrites only the affected file (copy-on-write) and compare with a merge-on-read delete file.",
            "Add a partition key so read() can prune files by city.",
            "Add a second table and a join that resolves each table's latest snapshot.",
            "Make vacuum keep two snapshots and verify both still resolve.",
        ],
        "challenge": (
            "Implement a retention policy: expire snapshots older than N versions, vacuum files no "
            "remaining snapshot references, and print a report of bytes retained vs bytes "
            "reclaimed. Then show that every remaining snapshot still resolves."
        ),
        "interview": [
            {"q": "What is a lakehouse and how is it different from a data lake?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does time travel work, and what limits it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Copy-on-write vs merge-on-read: when do you pick each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-spark": {
        "depth": "full",
        "intro": (
            "In one sentence: Spark is a lazy distributed dataflow engine - you describe "
            "transformations, an action triggers a job, and every shuffle between stages moves "
            "data across the network. This topic covers the DAG, narrow versus wide "
            "transformations, shuffle and skew, working code that models them, a real stuck-job "
            "debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Spark represents a computation as a DAG of resilient distributed datasets or "
            "DataFrames, partitioned across executors. Transformations (map, filter, select) are "
            "lazy: they build the plan. Actions (count, collect, write) trigger a job, which the "
            "optimiser turns into stages split at shuffle boundaries and tasks per partition. The "
            "driver coordinates; executors do the work; a shuffle writes intermediate data to "
            "disk or a shuffle service and reads it back partitioned by key."
        ),
        "why": (
            "The engine lets one job scale past a single machine's memory by streaming partitions "
            "through a cluster, and laziness lets the optimiser combine and prune work before it "
            "runs. But the network is the bottleneck: narrow transformations keep data local, "
            "while every groupBy, join or repartition materialises a shuffle. That is why job cost "
            "is dominated by a handful of wide operations, why a hot key can hold 199 tasks idle,"
            "and why broadcasting a small dimension table often beats a shuffle join."
        ),
        "where": [
            "Batch ETL over terabytes of event logs",
            "Feature engineering for ML before training",
            "Joining a huge fact table with a small dimension table",
            "Streaming micro-batches with structured streaming",
            "Data quality scans and aggregation across a lake",
        ],
        "how": [
            "Write the query as transformations; check the logical plan and the optimised physical plan with explain().",
            "Identify the wide operations: groupBy/aggregate, join, distinct, repartition, sort - each forces a shuffle.",
            "Choose the join strategy: broadcast the small side, or accept a shuffle and watch the key distribution.",
            "Tune partition count to data size and cores: too few underuses the cluster, too many creates tiny tasks and scheduling overhead.",
            "Cache only a DataFrame reused by several actions; otherwise it just consumes memory.",
            "Handle skew: inspect per-partition row counts, then salt hot keys, split them, or enable adaptive skew-join handling.",
            "Avoid Python UDFs in hot loops; built-in column expressions run in the JVM and can be optimised.",
            "Measure stages in the UI: task duration max vs median, shuffle read/write bytes, spill - not just total wall time.",
        ],
        "tradeoffs": [
            "Broadcast join vs shuffle join: broadcasting copies the small table to every executor (memory) but avoids moving the big side; a shuffle join scales to two large sides but pays the network.",
            "More partitions vs fewer: more give parallelism and smaller tasks but add scheduling and small-file overhead; fewer reduce overhead but risk skew and spilling.",
            "Cache vs recompute: caching saves repeated work but can evict and serialise to memory/disk; recomputing is often cheaper for one-shot pipelines.",
            "Columnar DataFrame API vs RDDs: DataFrames get Catalyst optimisation; RDDs give control but no automatic planning.",
            "Repartition vs coalesce: repartition shuffles for even distribution; coalesce merges partitions cheaply but can inherit skew.",
            "UDF vs built-in function: UDF expresses arbitrary logic but is opaque to the optimiser and crosses the JVM boundary.",
        ],
        "architecture": [
            "driver: builds the logical plan, schedules stages, tracks tasks",
            "logical plan -> Catalyst optimiser (prune, push filters, choose joins)",
            "physical plan -> stages split at shuffle boundaries",
            "tasks: one per partition per stage, run on executors",
            "shuffle: map-side writes partitioned by key, reduce-side reads",
            "storage: cached DataFrames, spilled files and the output sink",
        ],
        "worked_example": (
            "The lesson's 7-row fact has keys c1 x4, c2 x2, c3 x1. Hashing by key into 3 "
            "partitions gives sizes [1, 4, 2]: one task does four rows while another does one, so "
            "the stage waits for the slowest task. ReduceByKey still totals c1 = 44 across all "
            "partitions. Salting c1 into c1-0 and c1-1 splits its four rows into two partitions of "
            "two, producing partial sums 26 and 18 that merge back to 44. On a real cluster the "
            "same numbers decide whether the stage takes seconds or minutes: the hot key is the "
            "critical path."
        ),
        "skeleton": """from collections import defaultdict

FACT = [("c1", 10), ("c2", 20), ("c1", 5), ("c3", 7), ("c2", 1), ("c1", 3), ("c1", 4)]
DIM = {"c1": "Ada", "c2": "Bob", "c3": "Cy"}


def partition_of(key, parts):
    # TODO: deterministic hash of the key into a partition
    ...


def shuffle(rows, parts):
    # TODO: return one bucket per partition, rows distributed by key
    ...


def narrow(rows, fn):
    # TODO: apply fn row by row with no data movement
    ...


# TODO: narrow map, shuffle, reduceByKey
# TODO: compare shuffle join cost with broadcast join cost
# TODO: show skew, salt the hot key, merge the partial sums
""",
        "implementation": """from collections import defaultdict

FACT = [("c1", 10), ("c2", 20), ("c1", 5), ("c3", 7), ("c2", 1), ("c1", 3), ("c1", 4)]
DIM = {"c1": "Ada", "c2": "Bob", "c3": "Cy"}


def partition_of(key, parts):
    return sum(map(ord, key)) % parts


def shuffle(rows, parts):
    buckets = [[] for _ in range(parts)]
    for key, value in rows:
        buckets[partition_of(key, parts)].append((key, value))
    return buckets


def narrow(rows, fn):
    return [fn(row) for row in rows]  # same partition, no network


doubled = narrow(FACT, lambda row: (row[0], row[1] * 2))
print("narrow output:", doubled)

parts = shuffle(doubled, 3)
print("shuffle partition sizes:", [len(bucket) for bucket in parts])

totals = defaultdict(int)
for bucket in parts:
    for key, value in bucket:
        totals[key] += value
print("reduceByKey:", dict(sorted(totals.items())))

print("shuffle join moves fact rows:", len(doubled), "+ dim rows:", len(DIM))
print("broadcast join copies dim per partition:", len(DIM), "x 3 =", len(DIM) * 3)

hot = [(key, value) for key, value in doubled if key == "c1"]
salted = [(f"{key}-{index % 2}", value) for index, (key, value) in enumerate(hot)]
print("hot key rows:", len(hot), "of", len(doubled))
print("salted hot-key partition sizes:", [len(bucket) for bucket in shuffle(salted, 3)])

partial = defaultdict(int)
for bucket in shuffle(salted, 3):
    for key, value in bucket:
        partial[key] += value
merged = defaultdict(int)
for key, value in partial.items():
    merged[key.split("-")[0]] += value
print("salted partials:", dict(sorted(partial.items())))
print("merged c1:", merged["c1"])
""",
        "line_notes": [
            "partition_of is a deterministic stand-in for Spark's hash partitioning - the same key always lands in the same bucket.",
            "narrow() moves no data: each partition is transformed in place, like map/filter/select.",
            "shuffle() is the network boundary: every row is regrouped by key, which is what groupBy and join do internally.",
            "The partition sizes are the skew signal: [1, 4, 2] means one task does four times the work of another.",
            "The broadcast cost (dim rows x partitions) is paid in memory but avoids moving the large fact side.",
            "Salting appends a suffix so one hot key becomes several keys; the partial sums must be merged afterwards.",
        ],
        "expected_output": """narrow output: [('c1', 20), ('c2', 40), ('c1', 10), ('c3', 14), ('c2', 2), ('c1', 6), ('c1', 8)]
shuffle partition sizes: [1, 4, 2]
reduceByKey: {'c1': 44, 'c2': 42, 'c3': 14}
shuffle join moves fact rows: 7 + dim rows: 3
broadcast join copies dim per partition: 3 x 3 = 9
hot key rows: 4 of 7
salted hot-key partition sizes: [0, 2, 2]
salted partials: {'c1-0': 26, 'c1-1': 18}
merged c1: 44""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A job is stuck at 199/200 tasks for forty minutes. That pattern almost always means "
            "skew: one partition holds a hot key and the other 199 finished long ago. Diagnose "
            "with the Spark UI stage page - compare max task duration with median, and max "
            "shuffle-read size with median - then confirm by counting rows per key for the join "
            "or group key. Fixes in order of cost: (1) if one side is small, broadcast it; (2) if "
            "the hot key is a handful of values, salt or split them and union the result back; "
            "(3) enable adaptive query execution's skew-join handling; (4) repartition by a better "
            "key only if the business logic allows it. Do not 'fix' it by adding executors: the "
            "slow task still has to read its partition alone."
        ),
        "followups": [
            {
                "q": "Why are transformations lazy in Spark?",
                "a": "Laziness lets the optimiser see the whole plan before running it: it can push filters down, prune columns, reorder joins and combine narrow operations. It also avoids materialising intermediates nobody asked for. The cost is that errors appear at the action, not where you wrote the transformation - so read the plan, not just the code.",
            },
            {
                "q": "What exactly is a shuffle, and why is it expensive?",
                "a": "A shuffle re-partitions rows by key across the network: the map side writes intermediate files grouped by destination partition, and the reduce side fetches them. It is expensive because it serialises to disk, crosses the network, and forms a stage barrier - every downstream task waits for the shuffle to complete.",
            },
            {
                "q": "How do you decide the join strategy?",
                "a": "If one side fits comfortably in executor memory (after filtering and column pruning), broadcast it: the large side then streams partition by partition with no shuffle. Otherwise use a shuffle join and check the key distribution; with skew, salt or split the hot keys, or rely on adaptive execution. Check the physical plan to see which one the optimiser chose.",
            },
            {
                "q": "What is the right number of partitions?",
                "a": "Enough to keep every core busy, small enough that tasks are not tiny: a common heuristic is 2-4 tasks per core, or targeting 100-200 MB per partition. Measure instead of guessing - partition size shows up as task duration, spill and shuffle read size. Repartition to fix distribution; coalesce to merge without a shuffle when reducing output files.",
            },
            {
                "q": "Why is a Python UDF often slower than the built-in expression?",
                "a": "Because each row is serialised out of the JVM, executed in Python and serialised back, which defeats code generation and blocks the optimiser from reasoning about the expression. Built-ins run in the JVM with vectorised execution. Prefer built-ins; if you need a UDF, keep it out of the hot path or use pandas/Arrow vectorised UDFs.",
            },
        ],
        "spoken_answer": (
            "Spark is a lazy DAG engine: transformations build a plan, an action launches a job, "
            "and the plan is split into stages at shuffles. Narrow operations keep data local; "
            "wide ones - groupBy, join, repartition - move rows across the network, so that is "
            "where cost and failure live. I inspect the physical plan, check partition sizes, and "
            "choose joins deliberately: broadcast the small side, otherwise shuffle and watch for "
            "skew. If a stage hangs at 199/200 I look at max versus median task time, confirm the "
            "hot key, and fix it by broadcasting, salting or adaptive execution - not by adding "
            "executors. Caching and partition counts are measured decisions, not defaults."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py _candidates joins DiscoveredJob with JobMatchScore and filters before limiting. In Spark terms, which part is narrow and which is wide?",
                "a": "Filtering and column pruning on each side are narrow - they run per partition. The join on job_id is wide unless one side is small enough to broadcast, and the final order by total_score plus limit is also wide because it needs a global ordering. The SQL gives you the same plan questions the DataFrame API would. See app/pipeline.py, _candidates.",
            },
            {
                "q": "app/domain/matching.py commits every commit_every scored jobs to release the SQLite write lock. What is the distributed analogue of that boundary?",
                "a": "It is a batching decision: commit per batch instead of per run, so other writers are not blocked for the whole job. On a cluster the analogue is writing per partition or per micro-batch with idempotent upserts - a shuffle boundary is where you would naturally checkpoint, because all upstream work is complete. See app/domain/matching.py, run_matching.",
            },
            {
                "q": "app/db/base.py uses NullPool for SQLite because a fixed pool of 15 connections runs out under background workers. What is the Spark parallel of that sizing decision?",
                "a": "Executor slots and partitions: too few and work queues behind a bottleneck, too many and you pay contention and scheduling overhead. The comment's reasoning - measure the workload, then size - is exactly how you should pick partition counts instead of copying a default. See app/db/base.py.",
            },
            {
                "q": "If you ported score_job to Spark, which parts would be map-only and which would require a shuffle?",
                "a": "score_job per listing is map-only: it reads one row and produces one breakdown. Counting results by band is a reduceByKey/groupBy on band - a shuffle. Persisting scores by job id is a write keyed by job id; an upsert needs either partitioning by that key or an idempotent merge, which is the distributed version of the SQLite write lock. See app/domain/scoring.py, score_job.",
            },
            {
                "q": "tests/test_scoring.py runs many small local cases. Why is local correctness still the first line of defence before a cluster run?",
                "a": "Because a cluster debugs scale, not logic: a wrong score is just wrong, only slower. Unit tests pin the deterministic function on tiny inputs, so a failed cluster job points at data volume, skew or partitioning instead of arithmetic. Debugging logic on a cluster wastes hours and money. See tests/test_scoring.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change partition_of to use a key with a single hot "
            "value and watch the partition sizes collapse. Restore it, then salt the hot key into "
            "four parts instead of two and verify the merged total is unchanged."
        ),
        "common_errors": [
            "Assuming more partitions always means faster.",
            "Caching everything 'just in case' and spilling instead.",
            "Using a shuffle join when one side easily fits in memory.",
            "Debugging by adding executors instead of reading task-level metrics.",
            "Writing Python UDFs for operations that have built-in expressions.",
        ],
        "modifications": [
            "Sort the shuffle output within each partition to model a sort-merge join.",
            "Replace the deterministic partition function with a skewed one and compare max vs median partition size.",
            "Add a cache flag to narrow() and count how many times the transformation is recomputed.",
            "Model a 3-way join and count the shuffles for each join order.",
        ],
        "challenge": (
            "Write a tiny scheduler that takes a DAG of tasks, splits it into stages at shuffle "
            "boundaries, and reports the critical path. Feed it a plan with one skewed stage and "
            "show how salting changes the maximum stage width."
        ),
        "interview": [
            {"q": "Explain narrow vs wide transformations with examples.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A Spark job is stuck at one remaining task. How do you debug it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Broadcast join vs shuffle join: how do you choose?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "de-lineage": {
        "depth": "full",
        "intro": (
            "In one sentence: lineage is the graph from source column to model to consumer, and a "
            "catalogue is the metadata that makes the graph useful - ownership, freshness, "
            "classification. This topic covers column-level lineage, impact analysis, working "
            "code that parses it from SQL, a real 'dashboard went null after a rename' debugging "
            "case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Data lineage records how data flows: table-level lineage links datasets, "
            "column-level lineage links a source column through transformations to an output "
            "column and finally to a consumer such as a dashboard or model. A data catalogue "
            "stores that graph together with descriptions, owners, tags, freshness and "
            "classification. Lineage answers 'where did this come from' and 'what breaks if I "
            "change it'; the catalogue answers 'who owns it, is it fresh, is it sensitive, who "
            "reads it'."
        ),
        "why": (
            "Without lineage, impact analysis is a search through chat history: a column rename "
            "silently breaks a dashboard, a PII field reaches a dev environment, or a deprecated "
            "table is still read by a model nobody remembers. Column-level lineage turns those "
            "questions into a graph query in seconds, makes incident response trace upstream to "
            "the bad source, and lets a governance policy attach to a column once instead of being "
            "re-checked by hand. Manual documentation rots; lineage generated from code stays "
            "honest."
        ),
        "where": [
            "Deprecating or renaming a column safely",
            "Incident response: which dashboard is wrong and which source caused it",
            "PII audits: where does an email column flow",
            "dbt or SQL model documentation and CI checks",
            "Onboarding: understanding a warehouse without tribal knowledge",
        ],
        "how": [
            "Collect the SQL or lineage metadata for each model - parse the SELECT list and the FROM/JOIN tables.",
            "Resolve table aliases to real tables, then map each output column to the source columns it reads.",
            "Store edges source_column -> output_column in a graph keyed by model.",
            "Answer impact questions by traversing downstream from a node; answer root-cause questions by traversing upstream.",
            "Attach catalogue metadata: owner, description, freshness, classification, consumers.",
            "Generate lineage from code or query logs in CI, and fail the build when a referenced column disappears.",
            "Review the graph after changes; a parser that misses join keys or unqualified columns is worse than no graph because it looks complete.",
        ],
        "tradeoffs": [
            "Column-level vs table-level: column-level gives precise impact analysis but needs a real parser and more storage; table-level is easy and too coarse to catch a rename.",
            "Static parsing vs runtime lineage: static analysis sees code before it runs but misses dynamic SQL; runtime query logs see what actually ran but only after the fact.",
            "Automated vs manual documentation: automated stays current but captures only what the parser understands; manual is rich but rots.",
            "Freshness metadata vs cost: collecting timestamps and row counts costs queries; without it the catalogue cannot warn anyone.",
            "Central catalogue vs per-tool metadata: central gives one graph across tools but integration is work; per-tool is immediate but siloed.",
        ],
        "architecture": [
            "sources: databases, files, APIs",
            "models: SQL or code that transforms columns",
            "lineage graph: nodes (table.column) and directed edges (source -> output)",
            "catalogue: ownership, descriptions, freshness, classification, consumers",
            "consumers: dashboards, models, reports, exports",
            "impact query: downstream/upstream traversal from any node",
        ],
        "worked_example": (
            "The lesson parses four models. raw_orders.amount flows to stg_orders.amount, then "
            "orders.amount, then revenue.revenue, which feeds revenue_dashboard: four hops, so a "
            "rename of raw_orders.amount breaks the dashboard. raw_orders.id flows only to "
            "stg_orders.order_id and orders.order_id - no dashboard consumes it, so its impact set "
            "is smaller even though it is a primary key. That is the point of column-level "
            "lineage: the impact of a change depends on the column, not on the table."
        ),
        "skeleton": """import re

MODELS = {
    "stg_orders": "SELECT o.id AS order_id, o.customer_id, o.amount FROM raw_orders AS o",
    # ... more models ...
}


def parse_model(name, sql):
    # TODO: resolve aliases from FROM/JOIN
    # TODO: for each SELECT item, find source columns and the output alias
    ...


edges = []
for model, sql in MODELS.items():
    edges.extend(parse_model(model, sql))

# TODO: print edges
# TODO: downstream(node) closure over the edges
# TODO: map affected nodes to dashboard consumers
""",
        "implementation": """import re

MODELS = {
    "stg_orders": "SELECT o.id AS order_id, o.customer_id, o.amount FROM raw_orders AS o",
    "stg_customers": "SELECT c.id AS customer_id, c.name AS customer_name FROM raw_customers AS c",
    "orders": (
        "SELECT s.order_id, s.amount, c.customer_name "
        "FROM stg_orders AS s JOIN stg_customers AS c ON s.customer_id = c.customer_id"
    ),
    "revenue": "SELECT o.customer_name, SUM(o.amount) AS revenue FROM orders AS o GROUP BY o.customer_name",
}

CONSUMERS = {"revenue": ["revenue_dashboard"]}


def parse_model(name, sql):
    aliases = {}
    for table, alias in re.findall(r"(?:FROM|JOIN)\\s+(\\w+)(?:\\s+AS\\s+(\\w+))?", sql):
        aliases[alias or table] = table
    select_list = re.search(r"SELECT (.*?) FROM", sql, re.I).group(1)
    edges = []
    for item in select_list.split(","):
        item = item.strip()
        match = re.search(r"AS\\s+(\\w+)$", item, re.I)
        output = match.group(1) if match else item.split(".")[-1]
        for alias, column in re.findall(r"\\b(\\w+)\\.(\\w+)\\b", item):
            if alias in aliases:
                edges.append((f"{aliases[alias]}.{column}", f"{name}.{output}"))
    return edges


edges = []
for model, sql in MODELS.items():
    edges.extend(parse_model(model, sql))

for source, output in edges:
    print(f"{source} -> {output}")


def downstream(node, edges):
    reached = {node}
    changed = True
    while changed:
        changed = False
        for source, output in edges:
            if source in reached and output not in reached:
                reached.add(output)
                changed = True
    return sorted(reached - {node})


for column in ("raw_orders.id", "raw_orders.amount"):
    affected = downstream(column, edges)
    dashboards = sorted(
        {consumer for node in affected for consumer in CONSUMERS.get(node.split(".")[0], [])}
    )
    print(f"downstream of {column}: {affected}")
    print(f"  dashboards affected: {dashboards}")
""",
        "line_notes": [
            "Aliases are resolved from FROM and JOIN first: without them s.amount cannot be attributed to stg_orders.",
            "Each SELECT item produces an output node named model.column, even when the expression is an aggregate.",
            "The edges are column-to-column, which is what makes a rename detectable; table-level lineage would miss it.",
            "downstream is a closure: start from the node and keep adding outputs whose source is already reached.",
            "Consumers are attached at the model level, so the graph can answer 'which dashboard' and not just 'which table'.",
            "The parser is deliberately small: it does not read join keys or unqualified columns, which is exactly the limitation to know about.",
        ],
        "expected_output": """raw_orders.id -> stg_orders.order_id
raw_orders.customer_id -> stg_orders.customer_id
raw_orders.amount -> stg_orders.amount
raw_customers.id -> stg_customers.customer_id
raw_customers.name -> stg_customers.customer_name
stg_orders.order_id -> orders.order_id
stg_orders.amount -> orders.amount
stg_customers.customer_name -> orders.customer_name
orders.customer_name -> revenue.customer_name
orders.amount -> revenue.revenue
downstream of raw_orders.id: ['orders.order_id', 'stg_orders.order_id']
  dashboards affected: []
downstream of raw_orders.amount: ['orders.amount', 'revenue.revenue', 'stg_orders.amount']
  dashboards affected: ['revenue_dashboard']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A revenue dashboard shows nulls after a source rename from amount to order_amount. "
            "The lineage graph still says the dashboard depends on revenue.revenue <- "
            "orders.amount <- stg_orders.amount <- raw_orders.amount, so the renamed upstream node "
            "is the suspect. Diagnose by walking upstream from the dashboard and comparing the "
            "declared schema at each node with the actual one - the first mismatch is the break. "
            "Fix by aliasing the old name in the staging model and backfilling, not by patching the "
            "dashboard. Then note the parser's blind spot: it does not track join keys, so a "
            "renamed customer_id would look harmless in this graph even though it breaks the join. "
            "Treat generated lineage as evidence to verify, not as complete truth."
        ),
        "followups": [
            {
                "q": "How would you generate lineage automatically instead of maintaining it by hand?",
                "a": "Parse the code: SQL ASTs for models, dbt's manifest for refs and columns, orchestration metadata for task dependencies, and query logs for what actually ran. Store the graph in a catalogue, regenerate in CI, and diff it on every change. Hand-written docs can add owners and descriptions, but the edges should be generated.",
            },
            {
                "q": "What is the difference between lineage and a data catalogue?",
                "a": "Lineage is the graph of dependencies; a catalogue is the inventory of assets with metadata - owner, description, tags, freshness, classification - that stores and serves that graph. You can have lineage without a catalogue, but discovery and governance need both.",
            },
            {
                "q": "How does column-level lineage change a deprecation workflow?",
                "a": "Instead of asking around, you query the downstream set for the column, notify exactly those consumers, and can block the change if a critical dashboard still depends on it. It also lets you deprecate one unused column while keeping the table, which table-level lineage cannot distinguish.",
            },
            {
                "q": "What are the failure modes of a SQL lineage parser?",
                "a": "Dynamic SQL and templated models, unqualified columns resolved to the wrong table, star expansions, CTEs shadowing names, unions, and join keys that are part of the dependency but not the select list. Each one argues for testing the parser against real queries and for treating its output as a review aid.",
            },
            {
                "q": "How does lineage help an incident, and what does it not tell you?",
                "a": "It tells you which downstream assets could be affected and which upstream sources the bad value could have come from, so you can prioritise checks. It does not tell you whether the value is actually wrong, when it changed, or who is consuming an export nobody registered - that needs data-quality checks and a catalogue with consumers.",
            },
        ],
        "spoken_answer": (
            "Lineage is a directed graph from source columns through models to consumers. I "
            "generate it from code - SQL parsing, dbt manifests, query logs - rather than "
            "documenting it by hand, because hand-written lineage rots silently. At column level "
            "it answers two questions fast: what breaks downstream if I change this, and where "
            "upstream could this wrong number have come from. The catalogue adds owner, freshness "
            "and classification so the graph is actionable. The important limitation is that a "
            "parser has blind spots - join keys, dynamic SQL, star selects - so I verify the graph "
            "when the stakes are high instead of trusting it blindly."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py records schema changes in MIGRATIONS and COLUMN_MIGRATIONS. Why is that a form of lineage?",
                "a": "It records what changed the schema over time and in what order - the provenance of each column. That is what lets init_db reason about a database created before a column existed: it checks the existing columns and applies only the missing ones. It is lineage at the schema level, not the data level. See app/db/base.py.",
            },
            {
                "q": "app/db/models.py declares foreign keys such as JobMatchScore.job_id -> discovered_jobs.id. How is that a table-level lineage graph?",
                "a": "Each foreign key is a directed edge from a child table to a parent: scores and applications derive from jobs, logs derive from applications. Deleting a job cascades to its scores, which is the graph enforcing itself. What it cannot tell you is which dashboard reads the score column - that needs consumers, not keys. See app/db/models.py.",
            },
            {
                "q": "app/tracking/service.py writes ApplicationLog rows for every event. What does that give you that automated lineage usually lacks?",
                "a": "A per-entity audit trail: event, level, message and a JSON meta payload tied to the application. It answers 'what happened to this application and in what order', which column lineage cannot. It is provenance of actions rather than of data, and it is only as good as the discipline of logging at every transition. See app/tracking/service.py, log_event.",
            },
            {
                "q": "app/coach/content/__init__.py builds TOPICS from the track modules, then GENERATED_QUESTIONS from TOPICS, and validate() checks that every question points at a known topic. How is that a lineage system?",
                "a": "It is a generated DAG: topics are sources, questions are derived nodes, and validate() is the referential-integrity check that catches a broken edge - a question whose topic was renamed or removed. Regenerating instead of hand-maintaining is exactly the catalogue principle that generated metadata stays honest. See app/coach/content/__init__.py.",
            },
            {
                "q": "app/pipeline.py runs discover -> verify -> match -> prepare -> apply -> report and writes a daily report. If the report is wrong, how does that chain help you debug?",
                "a": "It gives you an ordered set of stages to bisect: check the counts each stage passed on, starting from the matching stats and the application ids in the report, and walk upstream until the first stage whose output disagrees with what the next stage received. The report is a consumer; the lineage from report to run to jobs to sources is what turns a vague 'the numbers look off' into a specific stage. See app/pipeline.py and app/tracking/reports.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a model that consumes revenue.revenue and confirm "
            "it appears in the downstream set for raw_orders.amount. Finally, rename amount in "
            "stg_orders and explain what the graph reports versus what actually breaks."
        ),
        "common_errors": [
            "Maintaining lineage by hand and assuming it stays current.",
            "Stopping at table-level lineage and missing a column rename.",
            "Resolving unqualified columns to the wrong table silently.",
            "Forgetting that join keys create dependencies too.",
            "Treating the catalogue as documentation instead of as an operational tool.",
        ],
        "modifications": [
            "Handle unqualified columns by resolving them against the single FROM table.",
            "Add a CTE to one model and teach the parser to resolve it.",
            "Add PII classification per column and list every downstream node of a PII source.",
            "Add a cycle to the graph and make downstream() detect it.",
        ],
        "challenge": (
            "Extend the parser to include join-key dependencies from ON clauses, then compare the "
            "downstream set for raw_orders.customer_id before and after. Explain which consumers "
            "the weaker parser was missing."
        ),
        "interview": [
            {"q": "How would you build column-level lineage for a warehouse?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A dashboard is wrong. How does lineage help you find the cause?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What belongs in a data catalogue besides lineage?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
