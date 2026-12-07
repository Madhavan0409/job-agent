"""Machine Learning curriculum and interview questions."""

from __future__ import annotations

from typing import Any

from app.coach.content.python import Q, T


def topic(**kw: Any) -> dict[str, Any]:
    return T(**kw) | {"track": "machine_learning"}


TOPICS: list[dict[str, Any]] = [
    topic(
        slug="ml-supervised-unsupervised",
        title="Supervised vs unsupervised learning",
        level="beginner",
        summary="Supervised learning learns from labelled examples; unsupervised learning finds structure without labels.",
        explanation="In supervised learning, each training example has a target, and the model learns a "
        "mapping from features to that target. Classification predicts categories; regression predicts "
        "numbers. Unsupervised learning has no target: clustering groups similar points, dimensionality "
        "reduction compresses features, and anomaly detection finds unusual points. Semi-supervised and "
        "self-supervised methods sit between them.",
        key_points=[
            "Labels decide the problem type.",
            "Classification vs regression is about the target, not the algorithm.",
            "Clustering is unsupervised even when it produces labels.",
            "The business question should drive the choice.",
        ],
        misconceptions=[
            "Calling clustering supervised because it outputs clusters.",
            "Assuming more labels always produce a better model.",
            "Confusing the algorithm with the task.",
        ],
        expectations=[
            "Classify a problem correctly from its data and goal.",
            "Give a realistic example of each.",
        ],
        real_world=[
            "Predicting whether an application leads to an interview is classification.",
            "Grouping customers by behaviour is clustering.",
        ],
    ),
    topic(
        slug="ml-linear-regression",
        title="Linear regression",
        level="beginner",
        summary="Linear regression fits a weighted sum of features to predict a continuous target.",
        explanation="The model is y = Xw + b, trained by minimising mean squared error. Closed-form "
        "least squares works for small problems; gradient descent scales better. Coefficients are "
        "interpretable only with careful scaling and no severe multicollinearity. Regularisation "
        "(Ridge L2, Lasso L1) controls overfitting and, for Lasso, performs feature selection.",
        key_points=[
            "MSE is the usual loss; MAE is more robust to outliers.",
            "Scale features before regularisation.",
            "Ridge shrinks coefficients; Lasso can zero them.",
            "Check residual plots for violated assumptions.",
        ],
        misconceptions=[
            "Assuming linear regression only works for linear relationships in the raw features.",
            "Comparing coefficients without scaling.",
            "Treating a fitted coefficient as a causal effect.",
        ],
        expectations=[
            "Explain the loss and how it is minimised.",
            "Know when to use Ridge or Lasso.",
        ],
        real_world=[
            "Predicting delivery time from distance and traffic.",
            "Baseline model before trying gradient boosting.",
        ],
    ),
    topic(
        slug="ml-logistic-regression",
        title="Logistic regression",
        level="intermediate",
        summary="Logistic regression models the probability of a class using a sigmoid over a linear score.",
        explanation="It predicts p(y=1|x) = sigmoid(w·x + b) and is trained by minimising log loss "
        "(cross-entropy), not MSE. The decision threshold converts probability into a class and should "
        "be chosen from the business cost, not always 0.5. Coefficients are log-odds, so exp(coefficient) "
        "is an odds ratio. It is a strong, interpretable baseline for binary and multi-class problems.",
        key_points=[
            "Output is a probability; the threshold is a separate decision.",
            "Log loss penalises confident wrong predictions heavily.",
            "Class weights help with imbalance.",
            "Regularisation is important with many features.",
        ],
        misconceptions=[
            "Saying logistic regression is a regression because of the name; it is a classifier.",
            "Using accuracy with imbalanced classes.",
            "Interpreting coefficients as probability changes directly.",
        ],
        expectations=[
            "Explain the sigmoid and log loss.",
            "Choose a threshold from precision/recall trade-offs.",
        ],
        real_world=[
            "Predicting interview conversion probability.",
            "Credit default risk with interpretable coefficients.",
        ],
    ),
    topic(
        slug="ml-decision-trees",
        title="Decision trees",
        level="beginner",
        summary="A decision tree splits data on feature thresholds to reduce impurity.",
        explanation="At each node the tree chooses a split that maximises impurity reduction, using Gini "
        "or entropy for classification and variance/MSE for regression. Trees are interpretable and "
        "capture non-linear relationships, but a deep tree memorises noise. Pre-pruning (max_depth, "
        "min_samples_leaf) and post-pruning control complexity. They are unstable: small data changes can "
        "produce a different tree.",
        key_points=[
            "Splits greedily maximise impurity reduction.",
            "Depth and leaf size control overfitting.",
            "Trees handle mixed feature types with little preprocessing.",
            "High variance motivates ensembles.",
        ],
        misconceptions=[
            "Thinking a deep tree is always more accurate.",
            "Assuming trees do not need validation.",
            "Believing a tree's feature importance is causal.",
        ],
        expectations=[
            "Explain how a split is chosen.",
            "Diagnose overfitting from train vs validation scores.",
        ],
        real_world=[
            "A rule-based churn tree that stakeholders can read.",
            "A base learner inside a random forest.",
        ],
    ),
    topic(
        slug="ml-random-forest",
        title="Random forests",
        level="intermediate",
        summary="A random forest averages many decorrelated decision trees to reduce variance.",
        explanation="Each tree is trained on a bootstrap sample and considers a random subset of "
        "features at each split. Averaging reduces variance while keeping bias low. More trees usually "
        "improve stability with diminishing returns. Out-of-bag error gives a free validation estimate. "
        "Feature importance can be measured by impurity decrease or, more reliably, permutation "
        "importance.",
        key_points=[
            "Bagging plus feature randomness decorrelates trees.",
            "More trees reduce variance, not bias.",
            "OOB score is useful but not a replacement for a held-out test.",
            "Impurity importance is biased toward high-cardinality features.",
        ],
        misconceptions=[
            "Saying a random forest cannot overfit at all.",
            "Trusting default feature importance without checking.",
            "Assuming more trees always improve test accuracy substantially.",
        ],
        expectations=[
            "Explain why randomness helps.",
            "Compare it with a single tree and with boosting.",
        ],
        real_world=[
            "Tabular baseline for conversion prediction.",
            "Permutation importance to explain drivers to stakeholders.",
        ],
    ),
    topic(
        slug="ml-knn",
        title="K-nearest neighbours",
        level="beginner",
        summary="KNN predicts from the labels of the nearest training points.",
        explanation="KNN is instance-based: it stores the training data and computes distances at "
        "prediction time. Choosing k trades bias and variance; small k is noisy, large k smooths "
        "boundaries. Features must be scaled, and distance metrics matter. Prediction cost grows with "
        "the dataset, and high-dimensional data suffers from the curse of dimensionality.",
        key_points=[
            "No training phase, expensive prediction.",
            "Scale features before computing distances.",
            "Small k = low bias, high variance.",
            "Curse of dimensionality weakens distance meaning.",
        ],
        misconceptions=[
            "Using KNN on unscaled features.",
            "Assuming KNN is always fast because training is instant.",
            "Choosing k without validation.",
        ],
        expectations=[
            "Explain the bias-variance effect of k.",
            "Know the computational limitations.",
        ],
        real_world=[
            "Small recommender prototypes based on similarity.",
            "A simple baseline before a learned model.",
        ],
    ),
    topic(
        slug="ml-svm",
        title="Support vector machines",
        level="intermediate",
        summary="An SVM finds the maximum-margin boundary between classes, with kernels for non-linear data.",
        explanation="The linear SVM maximises the margin around a separating hyperplane, using support "
        "vectors near the boundary. The soft-margin parameter C controls the trade-off between margin "
        "width and training errors. Kernels (polynomial, RBF) map data into a higher-dimensional space "
        "implicitly. SVMs work well on small, high-dimensional datasets but scale poorly to very large "
        "samples.",
        key_points=[
            "Maximise margin, not just separate points.",
            "C controls regularisation strength.",
            "Kernels handle non-linearity.",
            "Scaling is mandatory.",
        ],
        misconceptions=[
            "Thinking SVMs always beat tree ensembles on tabular data.",
            "Ignoring the O(n²)-ish training cost.",
            "Using an RBF kernel without tuning gamma.",
        ],
        expectations=[
            "Explain margin and support vectors.",
            "Know when an SVM is a poor choice.",
        ],
        real_world=[
            "Text classification with many features and modest sample size.",
            "Small medical datasets where margins matter.",
        ],
    ),
    topic(
        slug="ml-clustering",
        title="Clustering and K-means",
        level="intermediate",
        summary="Clustering groups similar points without labels; K-means minimises within-cluster variance.",
        explanation="K-means alternates assigning points to the nearest centroid and recomputing centroids. "
        "It assumes roughly spherical, similarly sized clusters and requires k in advance. Initialisation "
        "matters, so k-means++ is standard. Elbow and silhouette methods help choose k, but neither is "
        "definitive. DBSCAN finds arbitrary shapes and marks outliers but needs density parameters.",
        key_points=[
            "K-means minimises inertia; it is sensitive to scaling and initialisation.",
            "Silhouette measures separation and cohesion.",
            "DBSCAN handles noise and non-spherical clusters.",
            "Cluster labels need human interpretation.",
        ],
        misconceptions=[
            "Assuming the elbow always gives the true k.",
            "Treating clusters as ground-truth segments.",
            "Clustering unscaled features.",
        ],
        expectations=[
            "Explain the algorithm and its assumptions.",
            "Validate clusters beyond the algorithm's own objective.",
        ],
        real_world=[
            "Segmenting users by engagement behaviour.",
            "Grouping documents by topic before labelling.",
        ],
    ),
    topic(
        slug="ml-ensembles",
        title="Ensemble methods",
        level="intermediate",
        summary="Ensembles combine models to reduce variance (bagging) or bias (boosting).",
        explanation="Bagging trains models on bootstrap samples and averages them, reducing variance; "
        "random forests add feature randomness. Boosting trains models sequentially, each focusing on "
        "previous errors, reducing bias; gradient boosting (XGBoost, LightGBM) is strong on tabular data "
        "but needs careful regularisation. Stacking learns a meta-model over base predictions. Diversity "
        "among base models is what makes ensembles work.",
        key_points=[
            "Bagging reduces variance; boosting reduces bias.",
            "Boosting can overfit noisy data without regularisation.",
            "Stacking needs out-of-fold predictions to avoid leakage.",
            "Ensembles trade interpretability for accuracy.",
        ],
        misconceptions=[
            "Saying boosting is always better than bagging.",
            "Stacking with in-sample predictions and leaking the target.",
            "Averaging identical models and expecting a gain.",
        ],
        expectations=[
            "Pick bagging or boosting from the error profile.",
            "Explain diversity and leakage risks.",
        ],
        real_world=[
            "LightGBM for a tabular conversion model.",
            "Blending a linear model with a tree model for stability.",
        ],
    ),
    topic(
        slug="ml-overfitting",
        title="Overfitting and underfitting",
        level="beginner",
        summary="Overfitting memorises training noise; underfitting fails to capture the signal.",
        explanation="Overfitting shows low training error and much higher validation error. Underfitting "
        "shows high error on both. Remedies for overfitting: more data, simpler model, regularisation, "
        "early stopping, dropout, feature selection. Remedies for underfitting: a more expressive model, "
        "better features, less regularisation. Learning curves and validation curves diagnose which "
        "problem you have.",
        key_points=[
            "Compare train and validation error, not just one.",
            "More data helps variance; better features help bias.",
            "Regularisation and early stopping constrain capacity.",
            "A single split can mislead; use cross-validation.",
        ],
        misconceptions=[
            "Assuming low training error means a good model.",
            "Adding features to fix underfitting without checking leakage.",
            "Tuning on the test set.",
        ],
        expectations=[
            "Diagnose from evidence and propose a specific remedy.",
            "Explain the role of validation.",
        ],
        real_world=[
            "A deep tree with 99% train and 62% validation accuracy.",
            "Early stopping on a boosted model.",
        ],
    ),
    topic(
        slug="ml-bias-variance",
        title="Bias and variance",
        level="intermediate",
        summary="Bias is systematic error from a too-simple model; variance is sensitivity to the training sample.",
        explanation="Expected error decomposes into bias², variance and irreducible noise. A linear model "
        "on a curved relationship has high bias. A deep tree has high variance. Increasing model "
        "capacity lowers bias and raises variance. Ensembles and more data reduce variance; better "
        "features reduce bias. The goal is the best total error, not the lowest of one component.",
        key_points=[
            "Bias: wrong assumption; variance: unstable across samples.",
            "Total error = bias² + variance + noise.",
            "Complexity moves the trade-off.",
            "Bagging reduces variance; boosting reduces bias.",
        ],
        misconceptions=[
            "Thinking bias and variance can both always be minimised at once.",
            "Equating bias with fairness bias; they are different concepts.",
            "Ignoring irreducible error.",
        ],
        expectations=[
            "Explain the decomposition and connect it to model choice.",
            "Give a concrete high-bias and high-variance example.",
        ],
        real_world=[
            "A high-variance model changes predictions wildly when retrained on a new week of data.",
            "A high-bias model misses a non-linear seasonal pattern.",
        ],
    ),
    topic(
        slug="ml-cross-validation",
        title="Cross-validation",
        level="intermediate",
        summary="Cross-validation estimates generalisation by rotating validation folds.",
        explanation="K-fold splits data into k folds, trains on k-1 and validates on the remaining fold, "
        "then averages. Stratified k-fold preserves class proportions. Time-series data needs forward "
        "chaining, not random folds, to avoid looking into the future. Grouped data needs group splits "
        "so the same entity does not appear in train and validation. Nested cross-validation separates "
        "hyperparameter tuning from performance estimation.",
        key_points=[
            "Stratify for classification, especially with imbalance.",
            "Use TimeSeriesSplit for temporal data.",
            "Group by entity when rows are not independent.",
            "Tune inside the training folds to avoid optimistic bias.",
        ],
        misconceptions=[
            "Using random folds on time-series data.",
            "Tuning hyperparameters on the test set.",
            "Ignoring leakage across rows of the same user.",
        ],
        expectations=[
            "Choose a validation scheme from the data structure.",
            "Explain why random splits can leak.",
        ],
        real_world=[
            "GroupKFold by customer so the same customer is not in both splits.",
            "Forward-chaining validation for demand forecasting.",
        ],
    ),
    topic(
        slug="ml-evaluation-metrics",
        title="Evaluation metrics",
        level="intermediate",
        summary="The metric must reflect the cost of different errors.",
        explanation="Accuracy is misleading under imbalance. Precision is TP/(TP+FP); recall is "
        "TP/(TP+FN); F1 balances them. ROC-AUC measures ranking across thresholds; PR-AUC is better for "
        "rare positives. For regression, MAE is in original units and robust; RMSE penalises large errors; "
        "MAPE breaks with zero values. Confusion matrices show the actual error pattern.",
        key_points=[
            "Choose the metric from the business cost.",
            "Precision vs recall is a trade-off controlled by threshold.",
            "PR-AUC is more informative than ROC-AUC for rare classes.",
            "Report a baseline and a confusion matrix.",
        ],
        misconceptions=[
            "Using accuracy on a 95/5 imbalance.",
            "Comparing models on different test sets.",
            "Assuming a high AUC means a good calibrated probability.",
        ],
        expectations=[
            "Define precision and recall correctly.",
            "Choose a metric and defend it.",
        ],
        real_world=[
            "Fraud: high recall, accept lower precision.",
            "Spam filtering: high precision to avoid losing real mail.",
        ],
    ),
    topic(
        slug="ml-feature-selection",
        title="Feature selection",
        level="intermediate",
        summary="Feature selection keeps useful inputs and removes redundant or noisy ones.",
        explanation="Filter methods score features independently (correlation, chi-square, mutual "
        "information). Wrapper methods search subsets using model performance (RFE). Embedded methods "
        "select during training (Lasso, tree importance). Selection must happen inside cross-validation "
        "to avoid selection bias. Remove leakage features first; no selector can fix a target proxy.",
        key_points=[
            "Filter, wrapper and embedded approaches.",
            "Select inside the CV loop.",
            "Correlated features can split importance.",
            "Fewer features can improve speed and robustness.",
        ],
        misconceptions=[
            "Selecting features on the full dataset before splitting.",
            "Assuming importance equals causality.",
            "Keeping a leaky feature because it improves the score.",
        ],
        expectations=[
            "Pick a method for the data size and model.",
            "Explain the leakage risk in selection.",
        ],
        real_world=[
            "Removing a post-outcome field that would not exist at prediction time.",
            "RFE on a small clinical dataset.",
        ],
    ),
    topic(
        slug="ml-deployment",
        title="Model deployment and monitoring",
        level="advanced",
        summary="Deployment turns a trained model into a reliable service, then watches for drift and failure.",
        explanation="Persist the preprocessing pipeline with the model so training and serving match. "
        "Expose prediction through an API with validation, timeouts and versioning. Log inputs, outputs "
        "and latency, and monitor data drift, concept drift and performance where labels arrive later. "
        "Use canary or shadow deployment. Plan rollback and retraining triggers.",
        key_points=[
            "Save preprocessing and model together (joblib, MLflow).",
            "Version the model and the API contract.",
            "Monitor drift and delayed-label performance.",
            "Have a rollback and retraining policy.",
        ],
        misconceptions=[
            "Deploying only the estimator and re-implementing preprocessing in the API.",
            "Assuming a model stays accurate forever.",
            "Monitoring only uptime, not data quality.",
        ],
        expectations=[
            "Describe a minimal production path.",
            "Name the failure modes after deployment.",
        ],
        real_world=[
            "A FastAPI /predict endpoint loading a joblib pipeline.",
            "Alerting when the input distribution shifts after a policy change.",
        ],
    ),
]


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "ml-overfitting-diagnose",
        "ml-overfitting",
        "Your model gets 98% on training data and 64% on validation. What is happening and what would you do?",
        "beginner",
        "The model is overfitting: it memorised the training data and does not generalise. I would "
        "simplify the model, add regularisation, get more data, and validate properly.",
        "The gap between 98% training and 64% validation is the signature of overfitting, also called "
        "high variance. The model has enough capacity to memorise noise. First I would confirm the split "
        "is correct and there is no leakage, because a suspicious gap can also come from a broken "
        "validation setup. Then I would reduce capacity: lower tree depth or increase min_samples_leaf, "
        "add L2 regularisation, or use early stopping. More data or stronger augmentation would help. I "
        "would also check that preprocessing was fitted only on training data. Finally, I would use "
        "cross-validation to get a stable estimate instead of trusting one split.",
        "The diagnostic is the learning curve: training error low, validation error high, with a large "
        "gap that persists as data grows. That points to variance rather than bias. Remedies target "
        "capacity and sample size: regularisation, dropout, early stopping, feature selection, bagging, "
        "or more representative data. If both errors are high, the problem is bias and needs a richer "
        "model or better features. A third possibility is distribution shift between train and "
        "validation, which no amount of regularisation fixes. I would compare the two distributions and "
        "the split methodology before tuning.",
        "Whether you diagnose before prescribing, and whether you check for leakage and shift.",
        ["overfitting", "variance", "regularisation", "leakage", "cross-validation", "gap"],
        ["overfitting", "validation", "regularisation"],
        ["add more features", "the model is broken"],
        [
            "Immediately adding features, which usually increases variance.",
            "Ignoring a possible leakage or split bug.",
        ],
        "max_depth=30 tree: train 0.98, val 0.64. max_depth=4: train 0.78, val 0.74.",
        ["What would a learning curve show?", "How do you detect leakage?"],
    ),
    Q(
        "ml-bias-variance",
        "ml-bias-variance",
        "Explain the bias-variance trade-off in your own words.",
        "intermediate",
        "Bias is error from oversimplifying; variance is error from being too sensitive to the training "
        "sample. Total error balances the two, and model complexity shifts the balance.",
        "Bias is systematic error when the model's assumptions are too simple for the true relationship, "
        "so it is wrong in the same way across samples. Variance is error from sensitivity to the "
        "particular training sample, so the model changes a lot when retrained. A linear model on a "
        "curved relationship has high bias. A very deep tree has high variance. Expected squared error "
        "decomposes into bias² plus variance plus irreducible noise. Increasing capacity lowers bias and "
        "raises variance, so the best model is at the minimum of the total, not at either extreme.",
        "The decomposition assumes squared loss: E[(y - f̂(x))²] = bias² + variance + σ². Bagging "
        "reduces variance by averaging decorrelated models; boosting reduces bias by fitting residuals "
        "sequentially. More data reduces variance without changing bias. Regularisation is a constrained "
        "fit that trades a little bias for a larger variance reduction. In deep learning, the classical "
        "U-curve is complicated by double descent, where very overparameterised models can generalise "
        "well again; the practical lesson is still to measure validation error rather than assume.",
        "Whether you can connect the theory to model choice and a concrete remedy.",
        ["bias", "variance", "complexity", "bagging", "boosting", "irreducible"],
        ["bias", "variance", "complexity"],
        ["bias and variance are the same", "more complex is always better"],
        [
            "Saying bias is the same as fairness bias.",
            "Claiming you can always reduce both simultaneously.",
        ],
        "Linear regression on a sine wave: high bias. Unpruned tree: high variance. Random forest: lower variance.",
        ["How does bagging change variance?", "What is double descent?"],
    ),
    Q(
        "ml-precision-recall",
        "ml-evaluation-metrics",
        "When would you optimise for precision and when for recall?",
        "intermediate",
        "Optimise recall when missing a positive is costly, like fraud or disease screening. Optimise "
        "precision when a false alarm is costly, like blocking a legitimate payment or marking real mail as spam.",
        "Precision is the fraction of predicted positives that are correct; recall is the fraction of "
        "actual positives that were found. They trade off through the decision threshold. In fraud "
        "detection, missing fraud is expensive, so I would push recall high and accept more false "
        "positives, as long as manual review can absorb them. In spam filtering, marking a real email as "
        "spam is very costly, so I would favour precision. F1 balances the two when there is no clear "
        "asymmetry, and PR-AUC summarises performance across thresholds for rare classes.",
        "The choice is an expected-cost calculation: cost(FN) × P(FN) versus cost(FP) × P(FP). The "
        "optimal threshold is where the marginal costs balance, not necessarily 0.5. Precision and "
        "recall also depend on prevalence, which is why PR curves are more informative than ROC curves "
        "when positives are rare. For ranking problems, ROC-AUC measures the probability that a random "
        "positive outranks a random negative, which is threshold-free but ignores calibration. A "
        "production system may use different thresholds for different segments, and should report the "
        "confusion matrix so stakeholders can see the actual errors.",
        "Whether you can tie a metric to a real cost rather than quoting definitions.",
        ["precision", "recall", "threshold", "cost", "false positive", "false negative", "pr-auc"],
        ["precision", "recall", "threshold", "cost"],
        ["accuracy is enough", "always use f1"],
        [
            "Defining precision as TP/(TP+FN).",
            "Choosing a metric without discussing the cost of errors.",
        ],
        "Fraud at 1% prevalence: 90% precision still means many false alerts; recall matters more.",
        ["How do you pick a threshold?", "Why is PR-AUC better for rare classes?"],
    ),
    Q(
        "ml-cross-validation-time",
        "ml-cross-validation",
        "How would you validate a model on time-series data, and why not use random folds?",
        "advanced",
        "Use forward-chaining or rolling-origin validation: train on the past and validate on the future. "
        "Random folds leak future information into training.",
        "Random k-fold assumes rows are exchangeable, which is false for time series. If I shuffle, the "
        "model can train on data from next week and validate on last week, so it effectively sees the "
        "future. That inflates the score and fails in production. Instead I use expanding-window "
        "validation: train on months 1–3, validate on month 4; then train on 1–4, validate on 5, and so "
        "on. I also make sure feature engineering uses only past data, for example lagged values rather "
        "than future aggregates. The final test set should be the most recent period, untouched until the "
        "end.",
        "The correct scheme is rolling-origin cross-validation with a gap if the label horizon overlaps "
        "the forecast horizon. For a 7-day-ahead forecast, the training cut-off must be at least 7 days "
        "before the validation window to avoid target leakage. Grouped time series need GroupKFold by "
        "entity plus time ordering. Nested CV can tune hyperparameters inside each training window. I "
        "would also monitor performance by horizon, because a model can be good one step ahead and poor "
        "seven steps ahead.",
        "Whether you understand exchangeability and leakage in temporal data.",
        ["forward chaining", "rolling origin", "leakage", "exchangeable", "gap", "horizon"],
        ["time", "future", "gap"],
        ["random folds are fine", "use more data to fix leakage"],
        [
            "Using random k-fold and calling it validated.",
            "Ignoring the label horizon when creating the split.",
        ],
        "TimeSeriesSplit(n_splits=4) with a 7-day gap for a 7-day-ahead target.",
        ["What is a purge/embargo gap?", "How do you validate grouped panel data?"],
    ),
    Q(
        "ml-random-forest-vs-tree",
        "ml-random-forest",
        "Why does a random forest usually beat a single decision tree?",
        "intermediate",
        "A single tree has high variance: small data changes alter its structure. A forest averages many "
        "decorrelated trees, which reduces variance and generalises better.",
        "A decision tree is unstable because each split is chosen greedily; a small change in the data "
        "can produce a different tree. A random forest trains many trees on bootstrap samples and, at "
        "each split, considers only a random subset of features. That randomness decorrelates the trees, "
        "so averaging them cancels much of the variance without adding much bias. The result is usually "
        "more accurate and more stable than one tree. The cost is interpretability and compute: I lose "
        "the single readable path, and I need permutation importance or SHAP to explain drivers.",
        "The variance reduction comes from the correlation between trees: Var(mean) = ρσ² + "
        "(1-ρ)σ²/B. Bagging alone leaves ρ high; feature randomness lowers ρ, which is why the forest "
        "beats plain bagging. The forest does not reduce bias, so a very shallow forest can still "
        "underfit. Out-of-bag error estimates generalisation but can be optimistic under dependence. "
        "Impurity-based importance is biased toward high-cardinality features, so permutation importance "
        "on held-out data is a better check.",
        "Whether you can explain the mechanism, not just say 'more trees are better'.",
        ["variance", "bootstrap", "feature randomness", "decorrelate", "average", "interpretability"],
        ["variance", "bootstrap", "random features"],
        ["forests never overfit", "more trees always fix accuracy"],
        [
            "Saying a forest reduces bias.",
            "Claiming a forest is as interpretable as a single tree.",
        ],
        "One tree: 0.72 validation accuracy. 300-tree forest: 0.81, with lower variance across folds.",
        ["What does out-of-bag error measure?", "Why is impurity importance biased?"],
    ),
    Q(
        "ml-class-imbalance",
        "ml-evaluation-metrics",
        "You have a 98:2 class imbalance. How do you train and evaluate the model?",
        "intermediate",
        "Do not use accuracy. Use precision, recall, F1 or PR-AUC, resample or weight classes carefully, "
        "and choose a threshold from the business cost.",
        "With 98:2 imbalance, a model that predicts the majority class always gets 98% accuracy while "
        "being useless. I would first establish that baseline and then evaluate with a confusion matrix, "
        "precision, recall, F1 and PR-AUC. For training, class weights are often the simplest fix because "
        "they do not discard data. Oversampling the minority class or SMOTE can help, but only inside the "
        "training folds, never before splitting. Undersampling loses information. I would tune the "
        "threshold on validation data according to the cost of false positives versus false negatives, "
        "and report the chosen operating point.",
        "The core issue is that the loss and the metric must match the decision. Class weights modify "
        "the loss so errors on the minority class cost more; SMOTE synthesises minority points in "
        "feature space, which is questionable for categorical or text features. Resampling changes the "
        "prior, so predicted probabilities need recalibration if calibrated probabilities matter. PR-AUC "
        "is preferable to ROC-AUC because the false-positive rate is dominated by the large negative "
        "class. Stratified cross-validation preserves the ratio, and group splits prevent the same "
        "entity appearing in both folds. In production I would also monitor prevalence drift.",
        "Whether you avoid the accuracy trap and keep resampling inside the validation boundary.",
        ["imbalance", "class weights", "smote", "pr-auc", "threshold", "stratified"],
        ["imbalance", "precision", "recall", "pr-auc"],
        ["accuracy is fine", "smote before splitting"],
        [
            "Applying SMOTE to the whole dataset before splitting.",
            "Reporting only accuracy.",
        ],
        "98% majority baseline; the model at 0.80 recall and 0.35 precision may still be useful for review queues.",
        ["Why does SMOTE before splitting leak?", "When are calibrated probabilities required?"],
    ),
]
