"""Data Science curriculum and interview questions."""

from __future__ import annotations

from typing import Any

from app.coach.content.python import Q, T


def topic(**kw: Any) -> dict[str, Any]:
    return T(**kw) | {"track": "data_science"}


TOPICS: list[dict[str, Any]] = [
    topic(
        slug="ds-descriptive-statistics",
        title="Descriptive statistics",
        level="beginner",
        summary="Descriptive statistics summarise the centre, spread and shape of a dataset.",
        explanation="Mean, median and mode describe centre. Variance and standard deviation describe "
        "spread. Quartiles and the interquartile range describe spread robustly. Skewness and kurtosis "
        "describe shape. The mean is sensitive to outliers; the median is not. Always report spread with "
        "centre, because an average alone hides risk and variation.",
        key_points=[
            "Mean is sensitive to outliers; median is robust.",
            "Standard deviation is in the original units; variance is squared.",
            "IQR = Q3 - Q1 and pairs with box plots.",
            "Report n, missingness and units with any summary.",
        ],
        misconceptions=[
            "Reporting only the mean for skewed data.",
            "Thinking standard deviation measures bias.",
            "Comparing groups with very different sample sizes without uncertainty.",
        ],
        expectations=[
            "Choose mean or median based on the distribution.",
            "Explain spread in business terms.",
        ],
        real_world=[
            "Salaries in a company are skewed by a few executives, so median is more representative.",
            "Response times have a long tail, so p95 matters more than the mean.",
        ],
    ),
    topic(
        slug="ds-probability",
        title="Probability fundamentals",
        level="beginner",
        summary="Probability quantifies uncertainty; conditional probability updates it with evidence.",
        explanation="Probability is a number between 0 and 1. Independent events do not affect each "
        "other. Conditional probability P(A|B) asks about A given B, and Bayes' theorem relates P(A|B) "
        "to P(B|A). The base rate matters: a rare condition produces many false positives even with an "
        "accurate test. Random variables map outcomes to numbers.",
        key_points=[
            "P(A and B) = P(A) × P(B) only when independent.",
            "Bayes: P(A|B) = P(B|A)P(A) / P(B).",
            "Base rates dominate false-positive rates.",
            "Expected value is the probability-weighted average.",
        ],
        misconceptions=[
            "Assuming independence without justification.",
            "Ignoring the base rate in medical or fraud examples.",
            "Confusing P(A|B) with P(B|A).",
        ],
        expectations=[
            "Reason about conditional probability with a concrete example.",
            "Explain why a 99% accurate test can still produce many false positives.",
        ],
        real_world=[
            "Fraud detection: fraud is rare, so precision is hard.",
            "RAG evaluation: a retrieved chunk may be relevant but not sufficient.",
        ],
    ),
    topic(
        slug="ds-distributions",
        title="Distributions",
        level="beginner",
        summary="Distributions describe how values are spread; the shape determines which methods are valid.",
        explanation="The normal distribution is symmetric and defined by mean and standard deviation. "
        "The binomial models a count of successes in fixed trials. Poisson models counts in a time or "
        "space interval. Exponential models waiting times. Real data is often skewed or has heavy tails, "
        "so check the shape before applying tests that assume normality.",
        key_points=[
            "Normal: symmetric, 68-95-99.7 rule within 1/2/3 standard deviations.",
            "Binomial: fixed number of independent trials with two outcomes.",
            "Poisson: count of rare events in a fixed interval.",
            "Skewed data often needs a log transform or non-parametric test.",
        ],
        misconceptions=[
            "Assuming every dataset is normally distributed.",
            "Applying a t-test to heavily skewed small samples without thought.",
            "Confusing the distribution of data with the sampling distribution.",
        ],
        expectations=[
            "Check distribution shape before choosing a test.",
            "Explain the central limit theorem correctly.",
        ],
        real_world=[
            "Visit counts per hour follow a Poisson-like distribution.",
            "Income is right-skewed, so log transforms are common.",
        ],
    ),
    topic(
        slug="ds-hypothesis-testing",
        title="Hypothesis testing",
        level="intermediate",
        summary="A hypothesis test asks whether observed data is unlikely under a null hypothesis.",
        explanation="The null hypothesis usually states no effect or no difference. The p-value is the "
        "probability of data at least as extreme as observed, assuming the null is true. It is not the "
        "probability that the null is true. Alpha is the threshold for rejecting the null, and it "
        "controls Type I error. Power is the probability of detecting a real effect. Multiple "
        "comparisons inflate false positives unless corrected.",
        key_points=[
            "p-value is P(data | null), not P(null | data).",
            "Type I error: false positive; Type II: false negative.",
            "Statistical significance is not practical significance.",
            "Multiple testing needs correction (Bonferroni, FDR).",
        ],
        misconceptions=[
            "Saying p < 0.05 proves the alternative hypothesis.",
            "Treating p = 0.06 as proof of no effect.",
            "Ignoring effect size and confidence intervals.",
        ],
        expectations=[
            "State the null and alternative clearly.",
            "Interpret a p-value without overclaiming.",
        ],
        real_world=[
            "A/B testing a new onboarding flow.",
            "Checking whether a model change improves accuracy beyond noise.",
        ],
    ),
    topic(
        slug="ds-correlation",
        title="Correlation and causation",
        level="beginner",
        summary="Correlation measures linear association; causation requires design or strong evidence.",
        explanation="Pearson correlation measures linear association between -1 and 1 and is sensitive "
        "to outliers. Spearman measures monotonic association using ranks. A correlation of zero does "
        "not rule out a non-linear relationship. Confounders, reverse causation and selection bias can "
        "create apparent effects. Only randomised experiments or strong causal designs justify causal "
        "claims.",
        key_points=[
            "Pearson: linear; Spearman: monotonic rank-based.",
            "Correlation is not causation.",
            "A confounder affects both variables.",
            "Always plot the data; Anscombe's quartet shows why.",
        ],
        misconceptions=[
            "Interpreting correlation as a causal effect.",
            "Assuming r = 0 means no relationship at all.",
            "Ignoring outliers when using Pearson.",
        ],
        expectations=[
            "Distinguish association from causation.",
            "Name a plausible confounder in an example.",
        ],
        real_world=[
            "Ice-cream sales correlate with drowning, but heat is the confounder.",
            "Feature correlation can indicate redundancy or leakage.",
        ],
    ),
    topic(
        slug="ds-regression",
        title="Regression basics",
        level="intermediate",
        summary="Regression models the relationship between inputs and a continuous outcome.",
        explanation="Linear regression fits coefficients that minimise squared error. Coefficients are "
        "interpreted as the expected change in the outcome for a one-unit change in a feature, holding "
        "others constant. R² is the fraction of variance explained, but it always rises with more "
        "features, so adjusted R² and out-of-sample error matter. Assumptions include linearity, "
        "independence, homoscedasticity and no severe multicollinearity.",
        key_points=[
            "Coefficients are conditional associations, not proof of causation.",
            "R² does not measure predictive accuracy on new data.",
            "Multicollinearity makes coefficients unstable.",
            "Residual plots reveal non-linearity and heteroscedasticity.",
        ],
        misconceptions=[
            "Claiming a high R² means the model is good.",
            "Interpreting a coefficient causally from observational data.",
            "Ignoring the scale of features when comparing coefficients.",
        ],
        expectations=[
            "Interpret a coefficient and R² correctly.",
            "Know the main assumptions and how to check them.",
        ],
        real_world=[
            "Estimating house prices from area and location.",
            "Explaining which factors relate to delivery delay.",
        ],
    ),
    topic(
        slug="ds-data-cleaning",
        title="Data cleaning",
        level="beginner",
        summary="Cleaning makes data consistent, typed, complete enough and trustworthy before analysis.",
        explanation="Typical steps: inspect shape and dtypes, standardise column names, parse dates, "
        "handle duplicates, fix inconsistent categories, treat missing values, and check ranges. Decide "
        "whether missing data is random or informative. Keep a record of every transformation so results "
        "are reproducible. Never silently drop rows.",
        key_points=[
            "Profile before transforming.",
            "Document every dropped row or filled value.",
            "Distinguish missing at random from informative missingness.",
            "Validate ranges and category sets after cleaning.",
        ],
        misconceptions=[
            "Dropping every row with a missing value.",
            "Filling numeric missing values with zero without a reason.",
            "Cleaning data in place with no audit trail.",
        ],
        expectations=[
            "Describe a repeatable cleaning checklist.",
            "Explain the impact of a cleaning decision on the result.",
        ],
        real_world=[
            "Standardising 'Bengaluru', 'Bangalore' and 'BLR' before grouping.",
            "Removing duplicate applications by URL hash.",
        ],
    ),
    topic(
        slug="ds-eda",
        title="Exploratory data analysis",
        level="beginner",
        summary="EDA builds understanding through summaries, distributions, relationships and anomalies.",
        explanation="Start with shape, types and missingness. Then univariate distributions, then "
        "bivariate relationships, then time patterns and outliers. Use groupby summaries, histograms, "
        "box plots and scatter plots. EDA is hypothesis generation, not confirmation. Record findings as "
        "you go, because the story matters as much as the chart.",
        key_points=[
            "Univariate → bivariate → multivariate, in that order.",
            "Always look at the distribution, not just the mean.",
            "Investigate outliers instead of deleting them by reflex.",
            "Write down hypotheses and how you would test them.",
        ],
        misconceptions=[
            "Jumping to modelling before understanding the data.",
            "Treating EDA charts as proof of causation.",
            "Ignoring missingness patterns that correlate with the target.",
        ],
        expectations=[
            "Walk through a structured EDA plan.",
            "Turn a finding into a testable hypothesis.",
        ],
        real_world=[
            "Finding that applications drop sharply after 14 days.",
            "Discovering a date column stored in two formats.",
        ],
    ),
    topic(
        slug="ds-feature-engineering",
        title="Feature engineering",
        level="intermediate",
        summary="Feature engineering creates informative inputs from raw data without leaking future information.",
        explanation="Techniques include encoding categoricals, scaling numerics, binning, date features, "
        "aggregations, interactions and text features. Fit preprocessing on training data only, then "
        "apply it to validation and test data. Leakage occurs when information from the target or the "
        "future enters training features. Domain knowledge usually beats generic transformations.",
        key_points=[
            "Fit encoders and scalers on train only.",
            "One-hot for low cardinality; target or frequency encoding for high cardinality with care.",
            "Time-based features must not use future data.",
            "Keep transformations reproducible in a pipeline.",
        ],
        misconceptions=[
            "Scaling before the train/test split.",
            "Using the target to build a feature and evaluating on the same rows.",
            "Assuming more features always help.",
        ],
        expectations=[
            "Design features from a business question.",
            "Explain and prevent leakage.",
        ],
        real_world=[
            "Days since application as a churn feature.",
            "Aggregating past orders per customer without using future orders.",
        ],
    ),
    topic(
        slug="ds-visualization",
        title="Data visualisation",
        level="beginner",
        summary="A good chart answers one question clearly and honestly.",
        explanation="Choose the chart by the question: distribution (histogram, box), comparison (bar), "
        "relationship (scatter), trend (line), composition (stacked bar). Label axes with units, start "
        "bar charts at zero, avoid misleading dual axes, and use colour purposefully. In Power BI, "
        "design for the decision the viewer must make, not for decoration.",
        key_points=[
            "One chart, one message.",
            "Bars compare categories; lines show trends over time.",
            "Label units and keep scales honest.",
            "Avoid chartjunk and rainbow palettes.",
        ],
        misconceptions=[
            "Using pie charts for many categories.",
            "Truncating a bar chart's y-axis to exaggerate differences.",
            "Assuming a dashboard is self-explanatory without titles.",
        ],
        expectations=[
            "Justify a chart choice for a given question.",
            "Spot a misleading visualisation.",
        ],
        real_world=[
            "A hospital dashboard showing occupancy trend and department comparison.",
            "A sales dashboard with brand, model and period filters.",
        ],
    ),
    topic(
        slug="ds-pandas-numpy",
        title="Pandas and NumPy for analysis",
        level="beginner",
        summary="NumPy provides fast arrays; Pandas adds labelled, tabular data operations.",
        explanation="A NumPy array is homogeneous and vectorised. A Pandas Series is a labelled array; a "
        "DataFrame is a table of aligned Series. Use vectorised operations instead of Python loops. "
        "`groupby` splits, applies and combines. `merge` joins like SQL. Watch for SettingWithCopy "
        "warnings, index misalignment and object dtypes that hide missing values.",
        key_points=[
            "Vectorised operations are faster than row-wise loops.",
            "`loc` is label-based; `iloc` is position-based.",
            "`groupby().agg()` replaces many manual loops.",
            "Check dtypes and memory with `info()`.",
        ],
        misconceptions=[
            "Iterating over DataFrame rows for everything.",
            "Chaining indexing assignments and mutating a copy.",
            "Assuming NaN and None behave identically in every dtype.",
        ],
        expectations=[
            "Write a groupby aggregation from memory.",
            "Explain the difference between a view and a copy.",
        ],
        real_world=[
            "Computing average interview score per topic with groupby.",
            "Merging jobs with applications on job_id.",
        ],
    ),
    topic(
        slug="ds-statistical-interpretation",
        title="Statistical interpretation and communication",
        level="intermediate",
        summary="Interpretation turns a number into a defensible statement with scope and uncertainty.",
        explanation="A statistic needs a denominator, a time window and a comparison. Report confidence "
        "intervals where possible. Distinguish statistical significance from practical importance. "
        "Beware of survivorship bias, Simpson's paradox and regression to the mean. A good answer states "
        "what the data supports, what it does not, and what decision follows.",
        key_points=[
            "Always state the denominator and the time period.",
            "Use confidence intervals, not just point estimates.",
            "Check for confounding and selection bias.",
            "Connect the finding to a decision.",
        ],
        misconceptions=[
            "Presenting a percentage without a base.",
            "Treating a small difference as meaningful because it is significant.",
            "Ignoring how the sample was selected.",
        ],
        expectations=[
            "Qualify a claim with its scope and uncertainty.",
            "Recognise Simpson's paradox in a grouped comparison.",
        ],
        real_world=[
            "Conversion rose 2 points overall but fell in every segment (Simpson's paradox).",
            "A model is 90% accurate but the base rate is 5%, so precision is poor.",
        ],
    ),
]


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "ds-p-value",
        "ds-hypothesis-testing",
        "What is a p-value, and what does p = 0.03 mean?",
        "intermediate",
        "A p-value is the probability of seeing data at least as extreme as ours if the null hypothesis "
        "were true. p = 0.03 means that would be unlikely, so we have evidence against the null, but it "
        "does not prove the alternative.",
        "The p-value is calculated assuming the null hypothesis is true. It is the probability of "
        "observing a result at least as extreme as the one in the sample. A value of 0.03 means that if "
        "there were truly no effect, we would see data this extreme about 3% of the time. At a "
        "conventional alpha of 0.05 we would reject the null. It is not the probability that the null is "
        "true, and it says nothing about effect size or practical importance. I would also report the "
        "confidence interval and the actual difference.",
        "Formally, p = P(T ≥ t_obs | H0) for a chosen test statistic. It is a measure of compatibility "
        "between the data and the null, not evidence for a specific alternative. A small p-value can "
        "come from a tiny effect in a huge sample, so significance and importance diverge. The "
        "probability that H0 is true requires a Bayesian prior and is not what p measures. Multiplicity "
        "inflates false positives, which is why pre-registration, correction (Bonferroni, Benjamini-"
        "Hochberg) and replication matter. In A/B testing I care about the minimum detectable effect and "
        "power before running the test.",
        "Whether you interpret uncertainty correctly, which is where most candidates overclaim.",
        ["null hypothesis", "extreme", "alpha", "effect size", "confidence interval", "not probability of null"],
        ["null", "extreme", "not the probability"],
        ["p is the probability the null is true", "p < 0.05 proves causation"],
        [
            "Saying there is a 97% chance the alternative is true.",
            "Treating p = 0.05 as a binary truth machine.",
        ],
        "A/B test: +1.2% conversion, p = 0.03, 95% CI [0.1%, 2.3%] — significant and plausibly positive, but check cost.",
        ["What is statistical power?", "Why does multiple testing matter?"],
    ),
    Q(
        "ds-mean-vs-median",
        "ds-descriptive-statistics",
        "When would you report the median instead of the mean?",
        "beginner",
        "Use the median when the data is skewed or has outliers, because it is not pulled by extreme "
        "values. Use the mean when the distribution is roughly symmetric and the total matters.",
        "The mean uses every value, so a few extreme values can pull it far from the typical case. The "
        "median is the middle value and is robust to outliers. For salaries, house prices or response "
        "times, the distribution is usually right-skewed, so the median describes the typical experience "
        "better. I would report both plus the interquartile range and the sample size. If the business "
        "question is about total cost, the mean is still relevant because totals are sums.",
        "The choice is about the loss function: the mean minimises squared error, the median minimises "
        "absolute error. For heavy-tailed data the mean may not even be stable across samples. In "
        "performance engineering, p50 and p95 tell different stories: a good median can hide a terrible "
        "tail. For revenue, total and mean are meaningful because they aggregate; for latency, the tail "
        "is what users feel. A complete summary includes centre, spread, shape and n, not a single "
        "number.",
        "Whether you connect a statistic to the decision it supports.",
        ["skewed", "outliers", "robust", "median", "mean", "iqr"],
        ["skewed", "outliers", "median"],
        ["median is always better", "mean and median are the same"],
        [
            "Saying the median is always more accurate.",
            "Failing to mention spread or sample size.",
        ],
        "Salaries: mean 12 LPA, median 6 LPA, max 80 LPA — the median is the typical employee.",
        ["What does p95 latency tell you that the mean does not?", "How does an outlier affect variance?"],
    ),
    Q(
        "ds-correlation-causation",
        "ds-correlation",
        "A dashboard shows a strong correlation between two metrics. How do you decide whether one causes the other?",
        "intermediate",
        "Correlation alone cannot establish causation. I would look for a plausible mechanism, check for "
        "confounders, and ideally run a controlled experiment or use a causal design.",
        "A strong correlation means the variables move together, not that one produces the other. There "
        "are at least four explanations: A causes B, B causes A, a third variable C causes both, or the "
        "relationship is coincidental or due to selection. For example, ice-cream sales and drowning "
        "correlate because hot weather increases both. To move toward causation I would check temporal "
        "order, control for confounders, look for a dose-response relationship, and ideally run a "
        "randomised experiment. If randomisation is impossible, quasi-experimental methods such as "
        "difference-in-differences or instrumental variables can help, with assumptions stated.",
        "Causal inference requires a design, not a correlation coefficient. A directed acyclic graph "
        "makes assumptions explicit and identifies which variables to adjust for; adjusting for a "
        "collider can create bias rather than remove it. Randomisation balances unobserved confounders "
        "in expectation. Observational methods (propensity scores, fixed effects, regression "
        "discontinuity) rely on untestable assumptions such as no unmeasured confounding. In a business "
        "setting I would also ask whether the decision requires causality at all: for forecasting, "
        "predictive association may be enough; for deciding whether to change a process, it is not.",
        "Whether you resist overclaiming and can name a concrete way to test the claim.",
        ["confounder", "reverse causation", "experiment", "temporal order", "causal design"],
        ["confounder", "experiment", "not causation"],
        ["correlation proves causation", "more data fixes confounding"],
        [
            "Suggesting a bigger sample solves confounding.",
            "Ignoring reverse causation.",
        ],
        "Ice-cream sales and drowning both rise in summer; temperature is the confounder.",
        ["What is a collider?", "When is a predictive association enough?"],
    ),
    Q(
        "ds-missing-data",
        "ds-data-cleaning",
        "How do you handle missing data in a dataset?",
        "intermediate",
        "First understand why it is missing. Then choose deletion, imputation or a missing indicator based "
        "on the mechanism and how much is missing, and document the decision.",
        "I start by measuring missingness per column and checking whether it is related to the target or "
        "to other variables. If only a few rows are affected and they look random, dropping them may be "
        "acceptable. If a column is largely missing, it may be better to drop the column. For numeric "
        "data I might impute the median, and for categorical data the mode or a new 'Unknown' category. "
        "When missingness itself is informative, I add a binary missing indicator. Crucially, imputation "
        "statistics are learned on the training set only to avoid leakage.",
        "The statistical framing is MCAR, MAR and MNAR. MCAR means missingness is independent of "
        "everything; MAR means it depends on observed variables, where multiple imputation or model-based "
        "methods are appropriate; MNAR means it depends on the unobserved value itself, which requires "
        "sensitivity analysis. Simple mean imputation shrinks variance and distorts correlations, so "
        "multiple imputation or iterative imputers are better when the analysis matters. For trees, "
        "some libraries handle missing values natively. The decision should be reported alongside "
        "results, because it changes the population being described.",
        "Whether you treat missingness as information rather than an inconvenience.",
        ["MCAR", "MAR", "MNAR", "imputation", "missing indicator", "leakage"],
        ["why missing", "impute", "indicator"],
        ["always drop rows", "always fill with zero"],
        [
            "Filling numeric missing values with zero and ignoring the distortion.",
            "Computing imputation values on the full dataset before splitting.",
        ],
        "A missing 'interview_date' often means 'not scheduled yet', not 'unknown'.",
        ["What is multiple imputation?", "How can missingness leak the target?"],
    ),
    Q(
        "ds-r-squared",
        "ds-regression",
        "What does R² tell you, and what does it not tell you?",
        "intermediate",
        "R² is the proportion of variance in the target explained by the model. It does not tell you "
        "whether the model is correct, causal, or good at predicting new data.",
        "R² compares the model's squared error with the error of always predicting the mean. A value of "
        "0.8 means the model explains 80% of the variance in the sample. It always increases when "
        "features are added, even useless ones, so adjusted R² penalises extra parameters. It says "
        "nothing about causality, and a high R² can coexist with biased predictions if the functional "
        "form is wrong. For predictive quality I care about out-of-sample error such as RMSE or MAE on "
        "held-out data.",
        "R² = 1 - SSE/SST, so it is relative to the variance of the target and not comparable across "
        "different datasets. Negative R² on a test set means the model is worse than predicting the "
        "training mean. It is scale-free, which helps communication, but it hides the size of errors in "
        "the original units. Residual diagnostics reveal non-linearity, heteroscedasticity and "
        "influential points that R² cannot. For model selection, cross-validated error and domain cost "
        "are better criteria.",
        "Whether you know the limits of a headline metric.",
        ["variance explained", "adjusted r2", "out-of-sample", "rmse", "not causal"],
        ["variance", "out-of-sample", "not causal"],
        ["high r2 means a good model", "r2 proves causation"],
        [
            "Saying R² measures prediction accuracy directly.",
            "Ignoring that R² rises with more features.",
        ],
        "R² 0.95 in-sample but RMSE 40k on holdout means the model is overfit or the split is wrong.",
        ["Why can R² be negative?", "When would MAE be better than RMSE?"],
    ),
]
