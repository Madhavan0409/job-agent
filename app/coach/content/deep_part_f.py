"""Deep-topic blueprints, batch F: the machine-learning track.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
this module is importable. Each entry follows the hand-written format: the
mechanism, real trade-offs, a runnable example with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ml-linear-regression": {
        "depth": "full",
        "intro": (
            "In one sentence: linear regression fits the weighted sum that minimises squared error, "
            "and every later model in the track is measured against it. This lesson covers the "
            "closed form, gradient descent, regularisation, the trade-offs, working code and the "
            "follow-ups."
        ),
        "what": (
            "A model ``y_hat = w . x + b``: each feature is multiplied by a learned coefficient, "
            "the products are summed with an intercept, and the result is the prediction of a "
            "continuous target. Training means choosing ``w`` and ``b`` to minimise mean squared "
            "error (MSE) on the training rows."
        ),
        "why": (
            "It is the baseline every regression problem starts from, it is fast, and its coefficients "
            "are readable. More importantly it is the simplest place where the whole vocabulary shows "
            "up in one model: a loss function, a closed-form solution, gradient descent, "
            "regularisation, residuals and the bias-variance trade-off. If you cannot explain this "
            "model, a gradient-boosting answer sounds like memorised vocabulary."
        ),
        "where": [
            "Predicting delivery time from distance and traffic",
            "A baseline before trying gradient boosting on tabular data",
            "Estimating a price, a demand or a salary from numeric features",
            "The final layer of a neural network (a linear model over learned features)",
            "Explaining which factors move an outcome, when the assumptions hold",
        ],
        "how": [
            "Define the hypothesis: y_hat = w . x + b, one weight per feature plus an intercept.",
            "Choose the loss: MSE = mean((y_hat - y)^2); squaring makes it smooth and punishes large errors.",
            "Closed form for one feature: slope = cov(x, y) / var(x), intercept = mean(y) - slope * mean(x).",
            "In matrix form the least-squares solution solves the normal equations (X^T X) w = X^T y.",
            "When the matrix is large or ill-conditioned, descend the gradient instead: dL/dw = 2 * mean(error * x), dL/db = 2 * mean(error).",
            "Scale features before regularising; the penalty is applied per coefficient and is not scale-invariant.",
            "Ridge adds L2: minimise MSE + lambda * sum(w^2), which shrinks coefficients smoothly.",
            "Lasso adds L1: minimise MSE + lambda * sum(|w|), which can set coefficients exactly to zero.",
            "Check residuals: mean zero (the intercept), no funnel (heteroscedasticity), no curve (missed non-linearity).",
        ],
        "tradeoffs": [
            "MSE vs MAE: MSE is smooth and penalises outliers quadratically; MAE is robust but not differentiable at zero and fits a median rather than a mean.",
            "Closed form vs gradient descent: the normal equations are exact in one shot but cost O(p^3) in the number of features and dislike collinearity; descent scales to large data but needs a learning rate and iterations.",
            "Ridge vs Lasso: Ridge shrinks correlated features together and keeps all of them; Lasso selects but breaks down when features are correlated and it arbitrarily picks one.",
            "Interpretability vs flexibility: coefficients are readable only if features are scaled and not collinear; adding polynomial features improves fit and destroys the reading.",
            "Bias vs variance: more features and less penalty lower bias and raise variance; regularisation does the reverse.",
            "Intercept: never penalise it - it only centres the data and shrinking it makes the model depend on the feature scale.",
        ],
        "architecture": [
            "input features -> (optional scaler) -> linear score w . x + b -> prediction",
            "loss: MSE -> gradients (or normal equations) -> weights",
            "regulariser: L2 (Ridge) or L1 (Lasso) -> shrunk weights",
            "diagnostics: residuals -> assumption checks -> feature changes",
        ],
        "worked_example": (
            "Five points: x = 1..5, y = [2.1, 3.9, 6.2, 8.1, 9.8]. mean_x = 3, mean_y = 6.02, "
            "var_x = 10, cov = 19.6, so slope = 19.6 / 10 = 1.96 and intercept = 6.02 - 1.96 * 3 = 0.14. "
            "The residuals are [0, -0.16, 0.18, 0.12, -0.14], they sum to zero, and MSE = 0.0184. "
            "Ridge with lambda = 1 gives slope = 19.6 / 11 = 1.7818: a smaller coefficient and a larger "
            "MSE (0.0819) - that is the bias-for-variance trade. Gradient descent reaches 1.9599 and "
            "0.1404: almost the same answer, without solving any system."
        ),
        "skeleton": """x = [1.0, 2.0, 3.0, 4.0, 5.0]
y = [2.1, 3.9, 6.2, 8.1, 9.8]


def mse(w, b):
    # TODO: mean of (w * xi + b - yi) ** 2
    ...


def fit_closed_form(x, y):
    # TODO: slope = cov(x, y) / var(x); intercept = mean(y) - slope * mean(x)
    ...


def fit_gradient_descent(x, y, lr=0.01, epochs=2000):
    # TODO: start at w = b = 0, subtract lr * gradient every epoch
    ...
""",
        "implementation": """x = [1.0, 2.0, 3.0, 4.0, 5.0]
y = [2.1, 3.9, 6.2, 8.1, 9.8]

n = len(x)
mean_x = sum(x) / n
mean_y = sum(y) / n
sxx = sum((xi - mean_x) ** 2 for xi in x)
sxy = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
w = sxy / sxx
b = mean_y - w * mean_x


def mse(w, b):
    return sum((w * xi + b - yi) ** 2 for xi, yi in zip(x, y)) / n


print("closed form  w:", round(w, 4), "b:", round(b, 4), "MSE:", round(mse(w, b), 4))

w_gd = b_gd = 0.0
lr = 0.01
for _ in range(2000):
    errors = [w_gd * xi + b_gd - yi for xi, yi in zip(x, y)]
    w_gd -= lr * 2 * sum(e * xi for e, xi in zip(errors, x)) / n
    b_gd -= lr * 2 * sum(errors) / n
print("grad descent w:", round(w_gd, 4), "b:", round(b_gd, 4), "MSE:", round(mse(w_gd, b_gd), 4))

w_ridge = sxy / (sxx + 1.0)
b_ridge = mean_y - w_ridge * mean_x
print("ridge (L2=1) w:", round(w_ridge, 4), "MSE:", round(mse(w_ridge, b_ridge), 4))

ss_res = sum((w * xi + b - yi) ** 2 for xi, yi in zip(x, y))
ss_tot = sum((yi - mean_y) ** 2 for yi in y)
print("R^2:", round(1 - ss_res / ss_tot, 4))
print("mean residual:", abs(round(sum(yi - (w * xi + b) for xi, yi in zip(x, y)) / n, 4)))
""",
        "line_notes": [
            "The slope is a covariance divided by a variance: how much x and y move together, per unit of x movement.",
            "The intercept is forced through the mean point (mean_x, mean_y) - that is why the residuals sum to zero.",
            "The gradient step uses the whole batch; each update needs the current errors, not the previous ones.",
            "Ridge is the same formula with lambda added to the denominator: more penalty, smaller slope.",
            "R^2 compares the residual sum with the total variation around the mean; 0.9976 means almost all of it is explained.",
            "The mean residual is exactly zero for least squares with an intercept - a one-line sanity check.",
        ],
        "expected_output": """closed form  w: 1.96 b: 0.14 MSE: 0.0184
grad descent w: 1.9599 b: 0.1404 MSE: 0.0184
ridge (L2=1) w: 1.7818 MSE: 0.0819
R^2: 0.9976
mean residual: 0.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A model is trained as y = w * x with no intercept. The predictions are systematically "
            "low at both ends of the range and the mean residual is 0.14, not zero. Diagnose it before "
            "touching the learning rate: for least squares with an intercept the residuals must average "
            "to zero, so a non-zero mean is proof that a constant is missing. Fix by adding b (or "
            "centring both x and y and fitting the slope on centred data). A second, more common case: "
            "the loss grows instead of shrinking because x ranges over thousands while lr is 0.01. "
            "Print the loss every epoch - divergence is visible immediately. Fix by standardising the "
            "features and only then choosing lr. Do not 'fix' divergence by shrinking lr if the real "
            "problem is that a feature is on a wildly different scale."
        ),
        "followups": [
            {
                "q": "Why squared error instead of absolute error?",
                "a": "Squaring makes the loss smooth and its derivative linear in the error, which gives a closed form and well-behaved gradients. It also punishes large errors much more, so the fit chases outliers. Absolute error is robust to outliers but non-differentiable at zero and estimates the conditional median, not the mean. Choose by what the target means: a mean for symmetric noise, a median when outliers are noise.",
            },
            {
                "q": "Why scale features before regularisation?",
                "a": "The penalty treats every coefficient equally, but a feature measured in thousands gets a tiny coefficient for the same effect as a feature measured in fractions. Without scaling, Ridge shrinks the small-unit feature much less and Lasso selects almost arbitrarily. Standardise first, then the penalty is fair and the coefficients comparable.",
            },
            {
                "q": "When would you use the closed form instead of gradient descent?",
                "a": "For a moderate number of features and a well-conditioned matrix, because it is exact and needs no learning rate. For large or sparse data, or when the loss is not quadratic (logistic regression), use gradient descent or a solver like L-BFGS. The normal equations also invite numerical trouble when features are collinear - that is one reason people regularise.",
            },
            {
                "q": "What does R^2 tell you, and when is it misleading?",
                "a": "The fraction of variance in the target explained by the model, 1 - SSE/SST. It is misleading when comparing models on different targets or data, when a held-out R^2 is negative (worse than predicting the mean), and because it rises monotonically with more features - use adjusted R^2 or cross-validation. It also says nothing about residual structure: a curved residual pattern means the model is wrong even with a high R^2.",
            },
            {
                "q": "How do you check the assumptions of linear regression?",
                "a": "Residual plots, not the raw data: a funnel shape means non-constant variance, a curve means a missing non-linear term or interaction, and ordered patterns against time mean autocorrelation. A Q-Q plot checks approximate normality for inference, variance inflation factors check multicollinearity, and mean residual zero checks the intercept. If the assumptions fail, fix the features or the loss before blaming the optimiser.",
            },
        ],
        "spoken_answer": (
            "Linear regression predicts a continuous target as a weighted sum of features plus an "
            "intercept, and it is trained by minimising mean squared error. With one feature there is a "
            "closed form - slope is covariance over variance, intercept passes through the means - and "
            "in general the normal equations solve it exactly. When the data is large or the matrix is "
            "ill-conditioned I use gradient descent, which needs scaled features and a sensible learning "
            "rate. Ridge adds an L2 penalty to shrink coefficients, Lasso adds L1 and can zero them out; "
            "both trade a little bias for much lower variance, and both require scaling and an "
            "unpenalised intercept. I check the fit with residuals: mean zero, no funnel, no curve. The "
            "classic failures are a missing intercept, unscaled features, and reading coefficients as "
            "causal effects."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py computes total = sum(component * weight) / total_weight * 100. What is that in regression terms?",
                "a": "It is a linear model with hand-set coefficients: skills 0.30, education 0.15, experience 0.15, projects 0.20, location 0.10, opportunity 0.10. Dividing by total_weight lets the weights be relative instead of forced to sum to one - exactly the normalisation you want before comparing coefficients. But the linear score is then multiplied by (0.6 + 0.4 * relevance) and capped when there are blockers, so the final number is not purely the weighted sum.",
            },
            {
                "q": "Why does score_job cap a job with blockers at 40.0 instead of letting the weighted sum decide?",
                "a": "Because a hard blocker - an ineligible degree, seniority, a disqualifying location - must dominate soft points. Without the cap a strong skills match could push an ineligible listing into the approval queue. This is a hand-written decision rule layered on top of the score, the same idea as a threshold on a probability: the continuous score ranks, the rule decides. See app/domain/scoring.py and app/domain/eligibility.py.",
            },
            {
                "q": "app/coach/content/mentor_code.py fits [1, 2, 3, 4] to [3, 5, 7, 9] and prints (2.0, 1.0). Why is that the least-squares answer?",
                "a": "The points lie exactly on y = 2x + 1. mean_x = 2.5, mean_y = 6, cov = 5, var = 1.25, so slope = 5 / 1.25 = 2 and intercept = 6 - 2 * 2.5 = 1. When the data is exactly linear every residual is zero and MSE = 0, so no other line can beat it. It is a good sanity check for any implementation: exact lines must come back exactly.",
            },
            {
                "q": "app/coach/content/machine_learning.py says coefficients are interpretable only with careful scaling and no severe multicollinearity. Why?",
                "a": "A coefficient means 'change in the prediction for a one-unit change in this feature, holding the others fixed'. If features use different units, the magnitudes are not comparable. Under multicollinearity the features move together, so 'holding the others fixed' describes a situation that barely exists in the data: coefficients become unstable, can flip sign, and their standard errors explode even when predictions are fine.",
            },
            {
                "q": "app/coach/content/data_science.py notes that R^2 always rises with more features. How do you handle that when comparing models?",
                "a": "Use adjusted R^2, which penalises the number of features, or better, compare held-out or cross-validated error. R^2 on the training data can only improve when a feature is added, even a random one, because least squares can always set its coefficient to zero or use it to fit noise. A model with a higher R^2 but worse validation error is overfitting.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the intercept from the closed form "
            "(use b = 0) and print the mean residual again - explain why it is no longer zero. "
            "Finally change the last y value to 20 and compare the MSE change with the MAE change."
        ),
        "common_errors": [
            "Forgetting the intercept, so the residuals do not sum to zero",
            "Regularising before scaling, or penalising the intercept",
            "Reading coefficients as causal effects",
            "Comparing coefficients across features with different units",
            "Running gradient descent on unscaled features and blaming the learning rate",
            "Extrapolating far outside the range of the training x",
        ],
        "modifications": [
            "Set lambda to 0, 1 and 100 for Ridge and tabulate the slope and MSE.",
            "Replace the closed form with a two-feature normal-equations solve using Cramer's rule.",
            "Standardise x and confirm that predictions are unchanged while w and b are not.",
            "Add one outlier and compare the fitted slope under MSE and MAE.",
        ],
        "challenge": (
            "Implement Ridge by gradient descent with the intercept left unpenalised, and show that "
            "it converges to the closed-form slope 1.7818. Then explain what happens if the intercept "
            "is penalised too."
        ),
        "interview": [
            {"q": "Derive the least-squares solution and explain each term.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Ridge or Lasso - how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you validate a regression model beyond R^2?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-logistic-regression": {
        "depth": "full",
        "intro": (
            "In one sentence: logistic regression puts a sigmoid on a linear score and trains it with "
            "log loss, so the output is a probability and the class is a separate, cost-driven decision. "
            "This lesson covers the mechanism, regularisation, calibration and the follow-ups."
        ),
        "what": (
            "A binary classifier of the form ``p(y=1|x) = sigmoid(w . x + b)``. The linear score is "
            "mapped into (0, 1); training minimises the negative log-likelihood (log loss, or "
            "cross-entropy); the threshold turns the probability into a label."
        ),
        "why": (
            "It is a strong, interpretable baseline: fast, linear in the number of features, and its "
            "coefficients are log-odds. It is also the standard place to learn three ideas that every "
            "classifier needs: a loss matched to the output, a threshold chosen from error costs, and "
            "the difference between a ranking score (AUC) and a calibrated probability. Neural network "
            "classifiers are this model with a learned feature layer on top."
        ),
        "where": [
            "Predicting interview conversion or application response probability",
            "Credit default risk with interpretable coefficients",
            "Spam and fraud scores where each feature's direction matters",
            "Text classification on TF-IDF features",
            "The output layer of a binary neural network",
        ],
        "how": [
            "Compute the linear score z = w . x + b.",
            "Apply the sigmoid 1 / (1 + exp(-z)) to get a probability.",
            "Write the likelihood of the observed labels; maximising it equals minimising -sum(y log p + (1-y) log(1-p)).",
            "Differentiate: the gradient with respect to w is mean((p - y) * x) - the same shape as linear regression with p instead of y_hat.",
            "Add an L2 penalty: the gradient gains 2 * lambda * w, but not for b.",
            "Iterate (or use a solver such as L-BFGS) until the loss stops improving.",
            "Choose a threshold from the cost of false positives versus false negatives on validation data.",
            "Evaluate at that threshold: confusion matrix, precision, recall, F1; and threshold-free: ROC-AUC and PR-AUC.",
        ],
        "tradeoffs": [
            "Threshold vs default 0.5: the probability is a model output, the threshold is a business decision; they must be chosen separately.",
            "Unregularised vs L2: on separable data the unregularised weights diverge and probabilities saturate; L2 keeps them finite at the cost of training loss.",
            "Class weights vs resampling vs threshold moving: weights keep all data, resampling changes the prior, threshold moving is cheapest but cannot create signal.",
            "Interpretability vs fit: odds ratios are readable but the boundary is linear; add features or interactions for a non-linear boundary and lose the clean reading.",
            "Discrimination vs calibration: ROC-AUC measures ranking, not whether p = 0.7 means 70%; calibration needs a reliability curve or Platt scaling.",
            "Accuracy vs imbalance: with 98:2 data, predicting the majority class alone gives 98% accuracy and is useless.",
        ],
        "architecture": [
            "features -> scaler -> linear score -> sigmoid -> probability",
            "probability -> threshold (cost-based) -> class label",
            "loss: log loss + L2 -> gradient -> optimiser -> weights",
            "evaluation: confusion matrix at the chosen threshold; AUC/PR-AUC across thresholds",
        ],
        "worked_example": (
            "Seven points from -3 to 3 with labels [0, 0, 0, 1, 1, 1, 1]. Without regularisation gradient "
            "descent reaches w = 8.9337 and b = 4.2612: the log loss is 0.0033 and the probabilities are "
            "saturated ([0.0, 0.0, 0.009, 0.986, 1.0, 1.0, 1.0]). With L2 = 0.1 the same data gives "
            "w = 1.0012 and b = 0.5318, log loss 0.2195 and probabilities from 0.078 to 0.972. The "
            "regularised model has a WORSE training loss and a better-behaved probability: exp(8.93) "
            "says one unit of x multiplies the odds by 7583, which seven points cannot support; "
            "exp(1.00) says 2.72. At threshold 0.7 the unregularised model still recalls everything, "
            "the regularised one misses one positive - the price of not being overconfident."
        ),
        "skeleton": """import math


def sigmoid(z):
    # TODO: 1 / (1 + math.exp(-z))
    ...


def log_loss(w, b, x, y):
    # TODO: -mean(y * log(p) + (1 - y) * log(1 - p)), clipped away from 0 and 1
    ...


def train(x, y, lam, epochs=3000, lr=0.5):
    # TODO: gradient of log loss + 2 * lam * w (do not penalise b)
    ...
""",
        "implementation": """import math

x = [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0]
y = [0, 0, 0, 1, 1, 1, 1]


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def log_loss(w, b):
    total = 0.0
    for xi, yi in zip(x, y):
        p = min(max(sigmoid(w * xi + b), 1e-12), 1 - 1e-12)
        total -= yi * math.log(p) + (1 - yi) * math.log(1 - p)
    return total / len(x)


def train(lam, epochs=3000, lr=0.5):
    w = b = 0.0
    for _ in range(epochs):
        gw = gb = 0.0
        for xi, yi in zip(x, y):
            error = sigmoid(w * xi + b) - yi
            gw += error * xi
            gb += error
        w -= lr * (gw / len(x) + 2 * lam * w)
        b -= lr * gb / len(x)
    return w, b


print("loss at start:", round(log_loss(0.0, 0.0), 4))
for lam in (0.0, 0.1):
    w, b = train(lam)
    print(f"L2={lam}: w {round(w, 4)} b {round(b, 4)} log loss {round(log_loss(w, b), 4)} odds ratio {round(math.exp(w), 3)}")
    probabilities = [round(sigmoid(w * xi + b), 3) for xi in x]
    print("  probabilities:", probabilities)
    for threshold in (0.3, 0.5, 0.7):
        predicted = [1 if sigmoid(w * xi + b) >= threshold else 0 for xi in x]
        tp = sum(p == 1 and t == 1 for p, t in zip(predicted, y))
        fp = sum(p == 1 and t == 0 for p, t in zip(predicted, y))
        fn = sum(p == 0 and t == 1 for p, t in zip(predicted, y))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        print(f"  threshold {threshold}: precision {precision:.2f} recall {recall:.2f}")
""",
        "line_notes": [
            "The starting loss is log(2) = 0.6931: with w = b = 0 every probability is 0.5, which is a coin flip.",
            "The gradient is (p - y) * x: the error scaled by the feature. Large when the model is confidently wrong.",
            "The L2 term 2 * lam * w is added to the weight gradient only; the intercept is not penalised.",
            "With lam = 0 on separable data the weights keep growing because a steeper boundary always lowers the loss a little.",
            "exp(w) converts the log-odds coefficient into an odds ratio - the interpretable unit.",
            "The threshold loop shows the same probabilities producing different precision and recall - the threshold is a separate decision.",
        ],
        "expected_output": """loss at start: 0.6931
L2=0.0: w 8.9337 b 4.2612 log loss 0.0033 odds ratio 7583.018
  probabilities: [0.0, 0.0, 0.009, 0.986, 1.0, 1.0, 1.0]
  threshold 0.3: precision 1.00 recall 1.00
  threshold 0.5: precision 1.00 recall 1.00
  threshold 0.7: precision 1.00 recall 1.00
L2=0.1: w 1.0012 b 0.5318 log loss 0.2195 odds ratio 2.721
  probabilities: [0.078, 0.187, 0.385, 0.63, 0.822, 0.926, 0.972]
  threshold 0.3: precision 0.80 recall 1.00
  threshold 0.5: precision 1.00 recall 1.00
  threshold 0.7: precision 1.00 recall 0.75""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fraud model reports a beautiful log loss but every probability is 0.0 or 1.0, and the "
            "downstream review queue is overwhelmed. Diagnose in this order: print the weight norm over "
            "epochs (is it still growing?), a histogram of predicted probabilities (bimodal at 0 and "
            "1?), and a reliability curve on validation data (do 0.9 predictions actually contain 90% "
            "positives?). Growing weights plus saturated probabilities on a separable or lightly "
            "overlapping dataset means there is no regularisation and no early stopping. Fix with L2, "
            "early stopping on validation log loss, or more data - in that order of cost. Do not lower "
            "the threshold to compensate: that hides the calibration problem and changes the trade-off "
            "you thought you had. A second, quieter bug: applying sigmoid twice, or training with MSE "
            "on sigmoid output - the loss decreases slowly and the gradients vanish when the model is "
            "confidently wrong."
        ),
        "followups": [
            {
                "q": "Why log loss instead of MSE?",
                "a": "MSE on a sigmoid output is non-convex and its gradient contains the sigmoid derivative, which is near zero exactly when the model is confidently wrong - so it learns slowest where it should learn most. Log loss is convex for logistic regression, its gradient is (p - y) * x with no vanishing sigmoid factor, and it is the proper scoring rule for a probability. Lower log loss means better calibrated probabilities, not just better ranking.",
            },
            {
                "q": "How do you choose the decision threshold?",
                "a": "From the expected cost of each error on validation data: for each threshold compute the confusion matrix and cost = cost_FP * FP + cost_FN * FN, then pick the minimum (or the point that meets a recall floor with the best precision). The default 0.5 is optimal only when false positives and false negatives cost the same and the classes are balanced. Report the operating point and the curve, and re-check prevalence drift in production, because a threshold tuned at one prevalence moves under another.",
            },
            {
                "q": "How do you interpret a coefficient?",
                "a": "It is a change in log-odds per one-unit increase in the feature, holding the others fixed: exp(coefficient) is the multiplicative change in odds. It is NOT a change in probability - the probability change depends on where you start, because the sigmoid is non-linear. In the regularised model above, w = 1.0012 means a one-unit x multiplies the odds by 2.72. With unscaled features the coefficient is per unit, so always state the unit.",
            },
            {
                "q": "How do you handle class imbalance?",
                "a": "First stop using accuracy. Train with class weights (which raise the loss of the minority class without discarding rows) or resample inside the training folds only. Then choose the threshold from costs and evaluate with precision, recall and PR-AUC, which is more informative than ROC-AUC when positives are rare. If calibrated probabilities matter, recalibrate after resampling, because changing the class prior changes the probabilities. Report the confusion matrix at the operating point.",
            },
            {
                "q": "When would you not use logistic regression?",
                "a": "When the boundary is genuinely non-linear and you cannot engineer good features or interactions, or when many correlated features make the coefficients unstable. Tree ensembles and gradient boosting usually beat it on raw tabular data; a neural network is better when the features are learned from unstructured input. It remains a strong choice for high-dimensional sparse text, for a first baseline, and whenever the odds-ratio interpretation is a requirement.",
            },
        ],
        "spoken_answer": (
            "Logistic regression models the probability of a class as a sigmoid over a linear score, "
            "and it is trained by minimising log loss, not MSE, because the sigmoid plus cross-entropy "
            "is convex and its gradient is (p - y) * x. The output is a probability; turning it into a "
            "class needs a threshold, and I choose that from the cost of false positives versus false "
            "negatives, not by habit at 0.5. Coefficients are log-odds, so exp(coefficient) is an odds "
            "ratio - not a probability change. I always regularise: on separable data the weights "
            "diverge and the probabilities saturate, and L2 keeps them honest even if the training "
            "loss goes up. I evaluate with the confusion matrix at the operating point plus ROC-AUC "
            "and PR-AUC, and I check calibration separately because a high AUC says nothing about "
            "whether 0.9 means 90%."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code.py trains a logistic model with the one-line update w - lr * (p - y) * x. Where does that update come from?",
                "a": "From differentiating log loss with a sigmoid: the derivative of the loss with respect to the score z is (p - y), and z = w . x, so dL/dw = (p - y) * x. It is the same shape as the linear-regression gradient with the prediction replaced by a probability. The coding exercise ml-logistic-step in app/coach/content/coding.py tests exactly this step - for weights [0, 0], x [1, 1], y = 1 and lr 0.1 the expected result is [0.05, 0.05].",
            },
            {
                "q": "app/domain/scoring.py turns a 0-100 score into bands and caps blocked jobs at 40. How is that the threshold idea?",
                "a": "The weighted score is continuous, but the product needs a decision: prepare, ask for approval, or drop. The band thresholds do what a classification threshold does - they trade false positives (wasted applications) against false negatives (missed jobs). The cap at 40 is a hard rule that overrides the ranking, like choosing a threshold that guarantees a recall floor for ineligible cases. See app/domain/scoring.py.",
            },
            {
                "q": "app/coach/content/machine_learning.py says the threshold should come from business cost. What is the cost asymmetry in job applications?",
                "a": "A false positive - applying to an ineligible or irrelevant job - costs time and may waste a limited application, while a false negative - skipping a good job - costs an opportunity. Neither dominates: that is why the repo keeps a review band instead of a single cut-off, and why the eligibility verdict is separate from the score. The threshold encodes that policy. See app/domain/scoring.py and app/domain/eligibility.py.",
            },
            {
                "q": "app/coach/content/machine_learning.py lists 'using accuracy with imbalanced classes' as a misconception. How imbalanced is the job-matching problem?",
                "a": "Most discovered listings are not a strong match - the positive class is the minority - so a model that says 'no' to everything can have high accuracy and no value. That is why the repo reports matched skills, reasons and bands, and why precision and recall at the operating point are the honest metrics. See app/coach/gaps.py for how the shortfall report is built.",
            },
            {
                "q": "app/coach/content/mentor_code.py prints the probability after training, not just the class. Why does the repo keep probabilities?",
                "a": "A probability carries uncertainty and can be thresholded later for a different cost policy; a hard class throws that away. The same reason the coach stores dimension scores in app/coach/evaluation.py and not only a pass/fail: the aggregate can be recomputed from the parts when weights change. Keep the probability, decide late.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set the L2 strength to 10 and compare the "
            "probabilities and the recall at threshold 0.7 with the 0.1 run - explain which error you "
            "bought with the stronger penalty."
        ),
        "common_errors": [
            "Reporting accuracy on imbalanced data",
            "Interpreting a coefficient as a direct probability change",
            "Using 0.5 as the threshold without checking costs",
            "Leaving the model unregularised on separable data",
            "Computing precision and recall on training data",
            "Scaling before the train/test split (leakage)",
        ],
        "modifications": [
            "Add a constant second feature and confirm the intercept absorbs it.",
            "Implement class weights by giving positives weight 3 and re-run the threshold table.",
            "Train with MSE on the sigmoid output and compare the convergence speed with log loss.",
            "Change one label and observe how much the unregularised weights move compared with the L2 model.",
        ],
        "challenge": (
            "Derive the gradient of log loss with class weights, implement it, and show that weighting "
            "each positive by 2 is equivalent to duplicating every positive row once."
        ),
        "interview": [
            {"q": "Why is log loss preferred to MSE for logistic regression?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Precision or recall - how do you decide?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Interpret this logistic coefficient for a stakeholder.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-decision-trees": {
        "depth": "full",
        "intro": (
            "In one sentence: a decision tree is a greedy sequence of yes/no questions chosen to "
            "reduce impurity the most at each step. This lesson covers the split criterion, recursion, "
            "pruning, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "A tree partitions the feature space with axis-aligned thresholds. Each internal node "
            "tests one feature against a cut, each leaf holds a prediction (the majority class or the "
            "mean target), and a prediction is the path from root to leaf. Training chooses the split "
            "that maximises impurity reduction, then recurses."
        ),
        "why": (
            "Trees capture non-linear relationships and interactions with almost no preprocessing, "
            "handle mixed feature types, and are readable as rules. They are also the base learner of "
            "every tree ensemble, so understanding why a single tree is high-variance is exactly what "
            "makes random forests and boosting make sense. And their failure mode - memorising noise - "
            "is the clearest example of overfitting you can show on a whiteboard."
        ),
        "where": [
            "A readable churn or credit rule that stakeholders can audit",
            "A base learner inside a random forest or gradient boosting",
            "Feature interactions that a linear model would miss",
            "Segmentation and rule extraction from tabular data",
            "A quick first model when features are mixed numeric and categorical",
        ],
        "how": [
            "Start with all rows at the root and compute the node impurity: Gini = 1 - sum(p_k^2) or entropy = -sum(p_k log2 p_k).",
            "For each feature, sort its distinct values and consider a cut between every adjacent pair.",
            "Score each candidate by the weighted impurity of its two children; the gain is the parent impurity minus that weighted impurity.",
            "Keep the best split, partition the rows, and recurse on each child.",
            "Stop when a node is pure, when no split has positive gain, or when a stopping rule fires (max_depth, min_samples_leaf, min_impurity_decrease).",
            "Predict by routing a row from the root until it reaches a leaf.",
            "For regression, replace impurity with the variance or MSE of the target in the node.",
            "Control overfitting after growth with cost-complexity pruning: penalise the number of leaves by alpha and cut weak subtrees.",
        ],
        "tradeoffs": [
            "Gini vs entropy: both measure impurity and usually give similar trees; Gini is cheaper (no log), entropy is more sensitive to small probability differences. Neither is 'correct'.",
            "Depth vs generalisation: deeper lowers bias and raises variance; a fully grown tree can reach zero training error and poor validation error.",
            "Pre-pruning vs post-pruning: stopping early is cheap but can miss splits that pay off later (the horizon effect); growing then pruning is better but more expensive.",
            "Interpretability vs accuracy: one tree is readable, an ensemble of them is not - the accuracy usually wins in production and the explanation is lost.",
            "Axis-aligned splits vs smooth boundaries: a diagonal boundary needs many staircase splits or a rotation of the features.",
            "No scaling needed, but high-cardinality features are favoured by impurity gains, which can be a bias rather than a real effect.",
        ],
        "architecture": [
            "rows -> candidate splits (feature, cut) -> impurity gain -> best split",
            "best split -> left/right partition -> recurse",
            "stopping rules (depth, leaf size, gain) -> leaf prediction",
            "validation curve -> prune or stop -> final tree",
        ],
        "worked_example": (
            "Nine rows with two features and labels. The root has five 0s and four 1s, so Gini = "
            "1 - (5/9)^2 - (4/9)^2 = 0.4938. The chosen split is feature 0 <= 1.5: the left child has "
            "three rows, all 0 (Gini 0); the right child has six rows, two 0s and four 1s, Gini = "
            "1 - (2/6)^2 - (4/6)^2 = 0.4444. Weighted impurity = (3/9) * 0 + (6/9) * 0.4444 = 0.2963, "
            "so the gain is 0.1975. Depth 1 (one split) classifies 7 of 9 rows correctly; depth 2 "
            "splits the right child again on feature 1 and gets 9 of 9. The full tree also gets 9 of 9 "
            "here - on this clean data extra depth buys nothing, which is exactly why depth must be "
            "chosen on validation data, not on training accuracy."
        ),
        "skeleton": """from collections import Counter

rows = [(1, 1, 0), (1, 2, 0), (1, 3, 0), (2, 1, 0), (2, 2, 1), (2, 3, 1), (3, 1, 0), (3, 2, 1), (3, 3, 1)]


def gini(labels):
    # TODO: 1 - sum((count / total) ** 2)
    ...


def best_split(data):
    # TODO: for every feature and every cut, compute weighted child gini; return the best gain
    ...


def build(data, depth=0, max_depth=2):
    # TODO: leaf when pure, at max_depth, or when no split improves
    ...


def predict(node, row):
    # TODO: route until a leaf
    ...
""",
        "implementation": """from collections import Counter

rows = [
    (1, 1, 0), (1, 2, 0), (1, 3, 0),
    (2, 1, 0), (2, 2, 1), (2, 3, 1),
    (3, 1, 0), (3, 2, 1), (3, 3, 1),
]


def gini(labels):
    counts = Counter(labels)
    total = len(labels)
    return 1 - sum((count / total) ** 2 for count in counts.values())


def best_split(data):
    base = gini([y for *_, y in data])
    best = None
    for feature in (0, 1):
        values = sorted({row[feature] for row in data})
        for low, high in zip(values, values[1:]):
            cut = (low + high) / 2
            left = [y for *xs, y in data if xs[feature] <= cut]
            right = [y for *xs, y in data if xs[feature] > cut]
            gain = base - (len(left) * gini(left) + len(right) * gini(right)) / len(data)
            if best is None or gain > best[0]:
                best = (gain, feature, cut)
    return best


def build(data, depth=0, max_depth=2):
    labels = [y for *_, y in data]
    node = {"counts": dict(sorted(Counter(labels).items()))}
    if (max_depth is not None and depth >= max_depth) or len(set(labels)) == 1:
        node["leaf"] = Counter(labels).most_common(1)[0][0]
        return node
    gain, feature, cut = best_split(data)
    if gain <= 0:
        node["leaf"] = Counter(labels).most_common(1)[0][0]
        return node
    node.update({
        "feature": feature,
        "cut": cut,
        "gain": round(gain, 4),
        "left": build([r for r in data if r[feature] <= cut], depth + 1, max_depth),
        "right": build([r for r in data if r[feature] > cut], depth + 1, max_depth),
    })
    return node


def predict(node, row):
    while "leaf" not in node:
        node = node["left"] if row[node["feature"]] <= node["cut"] else node["right"]
    return node["leaf"]


print("root gini:", round(gini([y for *_, y in rows]), 4))
for max_depth in (1, 2, None):
    tree = build(rows, max_depth=max_depth)
    correct = sum(predict(tree, (x1, x2)) == y for x1, x2, y in rows)
    print(f"max_depth={max_depth}: accuracy {correct}/{len(rows)}")

tree = build(rows, max_depth=2)
print("root: feature", tree["feature"], "<=", tree["cut"], "gain", tree["gain"])
print("left leaf:", tree["left"]["leaf"], tree["left"]["counts"])
print("right node: feature", tree["right"]["feature"], "<=", tree["right"]["cut"])
print("right children:", tree["right"]["left"]["leaf"], tree["right"]["right"]["leaf"])
print("predictions:", [predict(tree, (x1, x2)) for x1, x2, _ in rows])
""",
        "line_notes": [
            "Gini is highest at a 50/50 node (0.5 for two classes) and zero at a pure node.",
            "Only cuts between adjacent distinct values are considered - anything else partitions identically.",
            "The gain is the parent impurity minus the size-weighted child impurity; weighting matters because a tiny pure child proves little.",
            "Strict '>' when updating best means ties keep the earlier feature - a deterministic but arbitrary choice.",
            "The leaf stores the majority class; for regression it would store the mean.",
            "max_depth=None grows until every leaf is pure or no split has positive gain - the overfitting extreme.",
        ],
        "expected_output": """root gini: 0.4938
max_depth=1: accuracy 7/9
max_depth=2: accuracy 9/9
max_depth=None: accuracy 9/9
root: feature 0 <= 1.5 gain 0.1975
left leaf: 0 {0: 3}
right node: feature 1 <= 1.5
right children: 0 1
predictions: [0, 0, 0, 0, 1, 1, 0, 1, 1]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A tree gets 100% training accuracy and 62% validation accuracy. Diagnose before tuning: "
            "print the depth, the number of leaves and the samples per leaf - a full tree on a few "
            "hundred rows has many leaves with one or two rows each, which is memorisation. Plot a "
            "validation curve over max_depth or min_samples_leaf: if validation error falls then "
            "rises, the minimum is the useful depth. Also check for a leakage feature (an id, a "
            "post-outcome field) dominating the root split; a suspiciously perfect first split is "
            "usually leakage, not signal. Fix in order: remove leaky features, pre-prune with "
            "min_samples_leaf and max_depth, then cost-complexity prune, then add data. Do not "
            "conclude 'the tree is bad' from one split - a single tree is unstable, and a different "
            "seed can give a different tree with different accuracy."
        ),
        "followups": [
            {
                "q": "Gini or entropy - does it matter?",
                "a": "Usually very little: both are concave impurity measures and often select the same splits. Gini avoids the logarithm and is slightly faster; entropy punishes near-even mixes a bit more. On noisy data the difference in final accuracy is typically smaller than the difference from depth or leaf-size choices. Pick one, tune the pruning, and don't spend the interview on the choice.",
            },
            {
                "q": "Why is a single tree considered high variance?",
                "a": "Each split is chosen greedily from the data at that node, so a small change in the sample can change the root split, and everything below it changes. Different samples can produce very different trees with similar accuracy. That instability is what bagging and random forests fix by averaging many decorrelated trees - the variance of the average is much lower than the variance of one.",
            },
            {
                "q": "How do you control overfitting in a tree?",
                "a": "Pre-pruning: max_depth, min_samples_leaf, min_samples_split, min_impurity_decrease, max_leaf_nodes. Post-pruning: grow fully, then cut weak branches with cost-complexity pruning (ccp_alpha) chosen by cross-validation. Plus the data-level fixes: more rows, fewer leaky features, class weights for imbalance. The validation curve decides among them; training accuracy cannot.",
            },
            {
                "q": "How does a tree handle a categorical feature?",
                "a": "One-hot encoding for the standard axis-aligned tree, ordinal encoding only when the categories are ordered, or a native categorical split (LightGBM, CatBoost) that groups categories by target statistics. One-hotting a high-cardinality feature creates many sparse candidate splits and biases tree importance toward it, so grouping rare levels first is usually better.",
            },
            {
                "q": "What changes for a regression tree?",
                "a": "Impurity becomes variance (equivalently MSE) in the node, the split maximises the reduction in squared error, and each leaf predicts the mean target of its rows. The same overfitting story applies; the same ensembles are built from it. R^2 on training data is always optimistic for a fully grown regression tree because each leaf can fit its own mean.",
            },
        ],
        "spoken_answer": (
            "A decision tree recursively partitions the data with axis-aligned thresholds. At each node "
            "I score every candidate split by the drop in impurity - Gini or entropy for "
            "classification, variance for regression - and recurse on the best one. A fully grown tree "
            "has low bias and high variance: it can memorise noise, so I control it with max_depth, "
            "minimum leaf size or cost-complexity pruning chosen on validation data. Trees need little "
            "preprocessing and read as rules, but they are unstable and biased toward high-cardinality "
            "features. Their real importance in practice is as the base learner of forests and boosting, "
            "where that variance is exactly what the ensemble removes."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py has an ml-entropy exercise. Why does entropy return 0 for a pure node and 1.0 for two equally likely classes?",
                "a": "Entropy is -sum(p log2 p). A pure node has p = 1 for one class, and log2 1 = 0, so the sum is 0. Two equally likely classes give -2 * (0.5 * log2 0.5) = 1 bit. That is why a tree split is judged by the entropy it removes - information gain - and why a node that is already pure cannot be improved.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py prints export_text for a max_depth=2 tree on iris. Why cap the depth for a teaching example?",
                "a": "A fully grown iris tree is mostly readable but long, and its extra depth fits training noise: iris has overlapping classes. Depth 2 shows the mechanism - the root split, one refinement, and leaf predictions - in a handful of lines. The printed accuracy is on the training data, so it is a readability demo, not a validation result. See app/coach/content/mentor_code_ml.py.",
            },
            {
                "q": "app/coach/content/machine_learning.py says a deep tree memorises noise and is unstable. What in the repo shows both sides of that?",
                "a": "The ml-overfitting question (ml-overfitting-diagnose) gives a 98% train / 64% validation tree as the overfitting signature, while the ml-decision-trees topic lists high variance as the motivation for ensembles. The same property - a tree that fits its sample exactly - is a bug alone and a feature inside a forest. See app/coach/content/machine_learning.py.",
            },
            {
                "q": "app/domain/eligibility.py evaluates criteria as pass, fail or unknown and returns a verdict. How is that tree-like?",
                "a": "Each criterion is a question whose answer routes the decision: a disclosed fail leads to NOT ELIGIBLE, an unknown leads to VERIFY, and all passes lead to ELIGIBLE. That is a decision path with leaves, like a hand-written tree. Keeping unknown separate from pass is the same discipline as a tree leaf storing class counts rather than forcing a binary answer. See app/domain/eligibility.py.",
            },
            {
                "q": "app/coach/content/data_science.py covers regression basics. What impurity does a regression tree actually use?",
                "a": "Variance - equivalently mean squared error around the node mean. A split is good when the two child means explain more of the target's variation than the parent mean, which is the same sum-of-squares decomposition behind R^2. Classification uses Gini or entropy because labels have no meaningful distance; regression uses variance because the target does.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add one noisy row (2, 2, 0) and re-run: "
            "explain why the depth-2 tree loses accuracy and why even the fully grown tree cannot "
            "separate (2, 2, 0) from (2, 2, 1)."
        ),
        "common_errors": [
            "Judging the tree by training accuracy",
            "Tuning max_depth on the test set",
            "One-hotting a high-cardinality feature and trusting the importance",
            "Reading feature importance as a causal effect",
            "Forgetting class weights on an imbalanced tree",
            "Assuming a small data change gives the same tree",
        ],
        "modifications": [
            "Replace Gini with entropy and compare the root split and accuracy.",
            "Set min_samples_leaf to 3 and observe which branches disappear.",
            "Add a third feature that is pure noise and see whether it is ever chosen.",
            "Change the tie-break to prefer the later feature and diff the output.",
        ],
        "challenge": (
            "Implement cost-complexity pruning: grow a full tree, compute the weak link at each "
            "alpha, and show the training and validation accuracy as alpha increases."
        ),
        "interview": [
            {"q": "How does a decision tree choose a split?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why are trees high variance and how do you fix it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Gini vs entropy - any practical difference?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-random-forest": {
        "depth": "full",
        "intro": (
            "In one sentence: a random forest averages many trees trained on bootstrap samples with random feature subsets, cutting variance without adding bias. This lesson covers the mechanism, out-of-bag estimation, the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "An ensemble of decision trees. Each tree is grown on a bootstrap sample of the rows and, at each split, considers only a random subset of the features. Classification takes the majority vote (or the average probability), regression the average prediction."
        ),
        "why": (
            "One tree is unstable: change a few rows and the tree changes. Averaging many trees that make different errors cancels much of that instability. The mathematics is precise: for B trees with prediction variance sigma^2 and pairwise correlation rho, the variance of the average is rho * sigma^2 + (1 - rho) * sigma^2 / B. More trees shrink the second term to nothing, but only lowering rho - feature randomness - shrinks the first. That is why a forest is not just 'many trees'."
        ),
        "where": [
            "A strong tabular baseline for conversion or churn prediction",
            "Permutation importance to explain which drivers matter",
            "A robust model when features are on different scales and mixed types",
            "Filling missing values or ranking features before a cheaper model",
            "Anywhere a single tree's variance is the main problem",
        ],
        "how": [
            "For each tree, draw n rows with replacement - about 63% distinct rows, the rest out-of-bag.",
            "At each node of that tree, sample a feature subset (max_features) and pick the best split among them only.",
            "Grow the tree fully (or to a depth limit) on the bootstrap sample.",
            "Repeat B times with different bootstrap draws and feature subsets.",
            "Predict by averaging probabilities (or votes) across trees.",
            "Estimate error for free with out-of-bag rows: each row is predicted only by trees that never saw it.",
            "Explain with permutation importance on held-out data, not just impurity importance.",
        ],
        "tradeoffs": [
            "n_estimators: more trees reduce variance monotonically with diminishing returns; cost grows linearly, and it never overfits by adding trees (unlike boosting rounds).",
            "max_features: lower values decorrelate more (lower rho) but each tree is weaker; the default sqrt(p) for classification balances both.",
            "max_depth: full trees give low bias and high per-tree variance (which bagging handles); shallow trees reduce variance but raise bias and correlation may dominate.",
            "OOB vs held-out test: OOB is free but optimistic when rows are dependent (time, groups), so it is not a replacement for a proper split.",
            "Impurity importance vs permutation importance: impurity is biased toward high-cardinality and correlated features and is measured in-sample; permutation measures the real performance drop on held-out data but dilutes shared signal between correlated features.",
            "Random forest vs gradient boosting: the forest is parallel, robust and hard to overfit; boosting has lower bias, more tuning and can chase noise.",
        ],
        "architecture": [
            "training data -> bootstrap samples -> trees with random feature subsets at splits",
            "tree predictions -> average / vote -> forest prediction",
            "out-of-bag rows -> per-row votes -> OOB error estimate",
            "fitted forest -> permutation importance on validation data -> explanation",
        ],
        "worked_example": (
            "A synthetic grid of 100 rows: label 1 when x0 + x1 >= 10, with a deterministic label flip "
            "for a ninth of the points, split 70/30 after a fixed shuffle. One fully grown tree fits the "
            "training set perfectly (train 1.0) and scores 0.633 on the held-out rows - it memorised the "
            "flips. A forest of 150 bootstrapped trees, each split considering one random feature, gives "
            "train 0.929 and test 0.8: it deliberately fits the training data less and generalises "
            "better. Its OOB accuracy is 0.814, close to the 0.8 test estimate, and the root splits are "
            "shared 78/72 between the two real features - the trees are genuinely different. That "
            "difference is the decorrelation that makes the average work."
        ),
        "skeleton": """import random
from collections import Counter

# rows, gini, best_split as in the decision-tree lesson


def build(data, rng, n_features=None):
    # TODO: sample n_features at each node, split, recurse
    ...


def forest(train, n_trees=150, n_features=1):
    # TODO: bootstrap rows, build a tree, collect OOB votes
    ...
""",
        "implementation": """import random
from collections import Counter

rows = []
for x0 in range(10):
    for x1 in range(10):
        label = 1 if x0 + x1 >= 10 else 0
        if (x0 * 13 + x1 * 7) % 9 == 0:  # deterministic label noise
            label ^= 1
        rows.append((x0, x1, label))
order = list(range(len(rows)))
random.Random(0).shuffle(order)
train = [rows[i] for i in order[:70]]
test = [rows[i] for i in order[70:]]


def gini(labels):
    counts = Counter(labels)
    total = len(labels)
    return 1 - sum((c / total) ** 2 for c in counts.values())


def best_split(data, features):
    base = gini([row[-1] for row in data])
    best = None
    for feature in features:
        values = sorted({row[feature] for row in data})
        for low, high in zip(values, values[1:]):
            cut = (low + high) / 2
            left = [row[-1] for row in data if row[feature] <= cut]
            right = [row[-1] for row in data if row[feature] > cut]
            gain = base - (len(left) * gini(left) + len(right) * gini(right)) / len(data)
            if best is None or gain > best[0]:
                best = (gain, feature, cut)
    return best


def build(data, rng, max_depth=None, n_features=None):
    labels = [row[-1] for row in data]
    if max_depth == 0 or len(set(labels)) == 1:
        return {"leaf": Counter(labels)}
    k = n_features or len(data[0]) - 1
    features = rng.sample(range(len(data[0]) - 1), k=k)
    split = best_split(data, features)
    if split is None or split[0] <= 0:
        return {"leaf": Counter(labels)}
    _, feature, cut = split
    depth = None if max_depth is None else max_depth - 1
    return {
        "feature": feature,
        "cut": cut,
        "left": build([r for r in data if r[feature] <= cut], rng, depth, n_features),
        "right": build([r for r in data if r[feature] > cut], rng, depth, n_features),
    }


def predict(node, row):
    while "leaf" not in node:
        node = node["left"] if row[node["feature"]] <= node["cut"] else node["right"]
    counts = node["leaf"]
    return 1 if counts[1] >= sum(counts.values()) / 2 else 0


def accuracy(predict_fn, data):
    return sum(predict_fn(row) == row[-1] for row in data) / len(data)


rng = random.Random(7)
single = build(train, rng)
print("single tree: train", round(accuracy(lambda r: predict(single, r), train), 3),
      "test", round(accuracy(lambda r: predict(single, r), test), 3))

trees = []
oob = [[] for _ in train]
for _ in range(150):
    sample = [rng.randrange(len(train)) for _ in train]
    in_bag = set(sample)
    tree = build([train[i] for i in sample], rng, n_features=1)
    trees.append(tree)
    for i, row in enumerate(train):
        if i not in in_bag:
            oob[i].append(predict(tree, row))


def forest(row):
    return 1 if sum(predict(t, row) for t in trees) > len(trees) / 2 else 0


print("forest: train", round(accuracy(forest, train), 3), "test", round(accuracy(forest, test), 3))
pairs = [(sum(votes) / len(votes), row[-1]) for votes, row in zip(oob, train) if votes]
print("OOB accuracy:", round(sum((p > 0.5) == bool(y) for p, y in pairs) / len(pairs), 3))
roots = Counter(tree["feature"] for tree in trees if "feature" in tree)
print("root feature counts:", dict(sorted(roots.items())))
""",
        "line_notes": [
            "The deterministic noise flips make the task impossible to fit perfectly - which is the point: a single tree will try anyway.",
            "The shuffle and the RNG seeds are fixed so the demo is reproducible; in real work the split must be by time or group when rows are dependent.",
            "n_features=1 is the strongest decorrelation: every split sees exactly one random feature.",
            "Bootstrap indices can repeat, which is what makes some rows out-of-bag for that tree.",
            "OOB votes use only trees that never saw the row - a free validation estimate.",
            "The root counts show the trees are not identical; if one feature took every root, the forest would be close to plain bagging.",
        ],
        "expected_output": """single tree: train 1.0 test 0.633
forest: train 0.929 test 0.8
OOB accuracy: 0.814
root feature counts: {0: 78, 1: 72}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A random forest with excellent OOB accuracy fails in production. Diagnose in this order: "
            "(1) was the OOB computed on rows that are independent - if the data is time series or has "
            "repeated users, OOB leaks and is optimistic; rebuild with a time or group split. (2) Are "
            "the features available at prediction time - a post-outcome field makes the forest look "
            "brilliant and useless. (3) Did the input distribution shift - compare live feature means "
            "with training ones. (4) Is the importance being read as causation - permutation importance "
            "tells you what the model uses, not what the world does. Fixes follow the diagnosis: a "
            "proper split, dropping leaky features, monitoring drift, and explaining with held-out "
            "permutation importance. Do not 'fix' it by adding trees - more trees change nothing about "
            "leakage or shift."
        ),
        "followups": [
            {
                "q": "Why does bagging reduce variance but not bias?",
                "a": "For B trees with equal variance sigma^2 and pairwise correlation rho, Var(average) = rho * sigma^2 + (1 - rho) * sigma^2 / B. The average has the same expected prediction as one tree (bias unchanged) but much lower variance when rho is small. Bootstrap sampling alone lowers the second term; feature randomness lowers rho, which is the part that does not vanish with more trees.",
            },
            {
                "q": "What is out-of-bag error and when is it optimistic?",
                "a": "Each bootstrap sample leaves out about 36.8% of the rows; OOB error predicts each row using only the trees that did not see it. It is optimistic when rows are not independent: with time series or repeated users, an out-of-bag row is still highly correlated with in-bag rows, so it behaves like a random split that leaks. Use it for i.i.d. data, and a proper time/group split otherwise.",
            },
            {
                "q": "Why doesn't adding more trees make a random forest overfit?",
                "a": "Averaging more trees only reduces the variance term; it does not increase the capacity of the ensemble in the way boosting rounds do. The forest's bias is set by the depth and the strength of individual trees, not by their number. The curve of test error against n_estimators falls and then plateaus - more trees cost compute, not accuracy, which is why OOB can be monitored while adding them.",
            },
            {
                "q": "Impurity importance or permutation importance?",
                "a": "Impurity importance sums the impurity decrease of each feature over all trees: cheap, but measured in-sample and biased toward high-cardinality and correlated features. Permutation importance shuffles one feature on held-out data and measures the performance drop: it answers 'what does the model use', not 'what is important in the world', and correlated features split the drop between them. Prefer permutation on validation data, and report the correlation structure alongside.",
            },
            {
                "q": "Random forest or gradient boosting?",
                "a": "Random forest: parallel, few hyperparameters, robust to noise and outliers, hard to overfit, but higher bias on smooth relationships. Boosting: sequential residual fitting, lower bias, often better accuracy on tabular data, but it needs early stopping and regularisation because it can chase label noise. Start with the forest as a baseline, try boosting when the residual bias is the bottleneck, and always compare on the same validation split.",
            },
        ],
        "spoken_answer": (
            "A random forest is bagging of decision trees plus feature randomness. Each tree sees a "
            "bootstrap sample of rows and, at every split, only a random subset of features. Averaging "
            "reduces variance: with B trees of variance sigma^2 and correlation rho, the average's "
            "variance is rho * sigma^2 + (1 - rho) * sigma^2 / B - more trees kill the second term, "
            "feature randomness lowers rho, which bagging alone cannot. It does not reduce bias, so a "
            "shallow forest still underfits. Out-of-bag rows give a free error estimate, but it is "
            "optimistic under dependence, so I use a time or group split for that data. For explanation "
            "I prefer permutation importance on held-out data over impurity importance, which is biased "
            "toward high-cardinality features. In my demo, one fully grown tree got train 1.0 and test "
            "0.633; the forest traded train accuracy down to 0.929 and raised test to 0.8."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py builds a 50-tree forest on iris with random_state=0. Why fix the seed and why report test accuracy rather than train?",
                "a": "The seed makes the bootstrap draws and feature subsets reproducible, so the printed number can be trusted as an expected output. Test accuracy is the honest estimate because a fully grown tree fits the training set almost perfectly by construction - reporting train accuracy would measure memorisation, not generalisation. The snippet also prints the most important feature, which is an impurity importance and should be read with that bias in mind.",
            },
            {
                "q": "app/coach/content/machine_learning.py asks why a forest usually beats a single tree. What is the variance formula in the stored answer?",
                "a": "Var(mean) = rho * sigma^2 + (1 - rho) * sigma^2 / B. Bagging lowers the second term by averaging; feature randomness lowers rho, the correlation between trees, which is the term that does not shrink with more trees. That is the precise reason 'more trees' alone has diminishing returns and 'more decorrelation' is the real lever. See app/coach/content/machine_learning.py, question ml-random-forest-vs-tree.",
            },
            {
                "q": "app/coach/content/machine_learning.py lists OOB as useful but not a replacement for a held-out test. Why?",
                "a": "OOB is only valid when the left-out row is independent of the in-bag rows. For i.i.d. data it is a good free estimate; for time series, grouped users or duplicated rows it is optimistic because the OOB row is still correlated with its neighbours. It is also a single number with no view of the operating threshold. Keep a real held-out set for the final decision. See the ml-random-forest topic in app/coach/content/machine_learning.py.",
            },
            {
                "q": "app/coach/content/machine_learning.py distinguishes bagging from boosting in ml-ensembles. Which one is a random forest and when would you switch?",
                "a": "A random forest is bagging (parallel trees, averaged, variance reduction). Boosting fits trees sequentially on the residual errors, reducing bias, with more overfitting risk. I switch to boosting when the forest's validation error plateaus because the model is too simple for the signal, and back to the forest when the boosted model starts chasing noise or when I need robustness with little tuning. See app/coach/content/machine_learning.py.",
            },
            {
                "q": "app/coach/content/mentor_code_ml.py has a bias-variance snippet that estimates bias^2 and variance by resampling. How does it explain what the forest does?",
                "a": "It draws many training samples, fits the same model to each, and averages the predictions at each x: the gap between the average prediction and the true function is bias^2, the spread around that average is variance. A forest is that idea applied to trees - averaging many fits lowers the spread. The snippet shows the decomposition instead of asserting it, which is exactly why the forest works. See app/coach/content/mentor_code_ml.py.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change n_features from 1 to 2 (all features) "
            "and compare test and OOB accuracy - explain why the trees become more correlated and "
            "the gain shrinks."
        ),
        "common_errors": [
            "Saying a random forest cannot overfit at all",
            "Reporting training accuracy for a fully grown forest",
            "Trusting impurity importance without checking permutation importance",
            "Assuming more trees will fix a bad feature or a leak",
            "Using OOB error on time-series or grouped data",
            "Expecting a forest to reduce bias rather than variance",
        ],
        "modifications": [
            "Compare n_features = 1 and 2 at 150 trees.",
            "Drop to 10 trees and see how much the test accuracy moves between seeds.",
            "Add a pure-noise third feature and check whether it ever appears at the root.",
            "Limit max_depth to 2 and compare the forest with a single shallow tree.",
        ],
        "challenge": (
            "Implement permutation importance on the held-out rows for this forest, compare it with "
            "the root-split counts, and explain why they can disagree."
        ),
        "interview": [
            {"q": "Why does averaging trees reduce variance?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is OOB error and when does it mislead?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Random forest or gradient boosting - how do you choose?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-clustering": {
        "depth": "full",
        "intro": (
            "In one sentence: K-means alternates 'assign each point to the nearest centroid' and "
            "'move each centroid to the mean of its points' until nothing changes, minimising "
            "within-cluster variance. This lesson covers the mechanism, local optima, choosing k, "
            "the trade-offs, working code and the follow-ups."
        ),
        "what": (
            "An unsupervised algorithm that partitions n points into k clusters. It maintains k "
            "centroids, assigns every point to the nearest one (Euclidean), then recomputes each "
            "centroid as the mean of its assigned points. The objective is inertia: the sum of squared "
            "distances from each point to its centroid."
        ),
        "why": (
            "It is the fastest, most common way to find structure without labels: customer segments, "
            "document groups, image colour palettes, anomaly pre-screening. It is also a perfect case "
            "study in the difference between an algorithm's own objective and a real answer - K-means "
            "always decreases inertia, but that does not mean the clusters are meaningful, and the "
            "answer depends on the initialisation. Interviewers use it to see whether you validate "
            "clusters or just trust the labels."
        ),
        "where": [
            "Segmenting users by engagement behaviour",
            "Grouping documents or embeddings before labelling",
            "Colour quantisation and image compression",
            "Vector quantisation and codebook learning",
            "Anomaly pre-screening: points far from every centroid",
        ],
        "how": [
            "Choose k and initialise k centroids (random points, or k-means++ which spreads them out).",
            "Assignment step: for every point, compute the squared distance to each centroid and pick the nearest - O(n * k * d).",
            "Update step: replace each centroid with the mean of its assigned points; an empty cluster keeps its old centroid.",
            "Repeat until the assignments stop changing (not until an arbitrary epsilon).",
            "Each step cannot increase inertia: assignment minimises distances for fixed centers, update minimises for fixed assignments.",
            "Inertia is bounded below by zero, so the loop converges - to a local optimum, not necessarily the global one.",
            "Choose k with the elbow (inertia vs k), silhouette (cohesion vs separation) and the purpose of the analysis.",
            "Validate beyond the objective: stability under resampling, silhouette per cluster, and whether a human can name the clusters.",
        ],
        "tradeoffs": [
            "k: too small merges real groups, too large splits them into meaningless fragments; the elbow is a hint, not proof.",
            "Initialisation: random starts can land in bad local optima; k-means++ and several restarts (n_init) cost time and buy stability.",
            "Inertia vs silhouette: inertia always falls as k rises, so it cannot choose k alone; silhouette compares cohesion with separation but is unstable for tiny clusters.",
            "Speed vs quality: one run is O(n k d) per iteration; restarts multiply it but reduce the chance of a bad optimum.",
            "Spherical assumption: K-means with Euclidean distance favours round, similar-sized clusters; elongated or density-based groups are better served by GMM or DBSCAN.",
            "Scaling: Euclidean distance is dominated by large-unit features, so standardise unless the units are genuinely comparable.",
        ],
        "architecture": [
            "points -> scale -> choose k -> init centroids (k-means++)",
            "assignment -> update -> convergence check (repeat)",
            "inertia and silhouette per k -> choose k -> human interpretation",
        ],
        "worked_example": (
            "Seven 2-D points: three near (1.5, 1.3), three near (5.5, 5.3), one at (3.5, 3.5). Start "
            "with centroids (1, 1) and (5, 5): the middle point is closer to (5, 5) (4.5 vs 12.5 squared "
            "distance), so the update gives (1.5, 1.33) and (5.0, 4.88) and the next assignment is "
            "unchanged - inertia 7.21. A different initialisation strands the middle point with the "
            "left cluster and finishes at 8.21: same algorithm, same data, worse optimum. Over five "
            "seeds both values appear, which is why the demo takes the best run. Inertia by k is "
            "[49.72, 7.21, 1.69, 1.15]: the huge drop is from 1 to 2, the rest is small - the elbow. "
            "Silhouette agrees here (0.675 at k=2 vs 0.575 at k=3)."
        ),
        "skeleton": """import random


def assign(points, centers):
    # TODO: nearest center by squared distance
    ...


def update(points, labels, k, centers):
    # TODO: mean of members; keep the old center when a cluster is empty
    ...


def kmeans(points, k, seed):
    # TODO: init from a seeded sample, loop assign/update, return labels, inertia, iterations
    ...
""",
        "implementation": """import math
import random

points = [(1, 1), (1.5, 1.8), (2, 1.2), (5, 5), (5.5, 5.8), (6, 5.2), (3.5, 3.5)]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def assign(points, centers):
    return [min(range(len(centers)), key=lambda j: dist(p, centers[j]) ** 2) for p in points]


def inertia(points, labels, centers):
    return sum(dist(p, centers[label]) ** 2 for p, label in zip(points, labels))


def kmeans(points, k, seed, max_iter=50):
    rng = random.Random(seed)
    centers = rng.sample(points, k)
    for iteration in range(1, max_iter + 1):
        labels = assign(points, centers)
        new_centers = []
        for j in range(k):
            members = [p for p, label in zip(points, labels) if label == j]
            new_centers.append(
                (sum(p[0] for p in members) / len(members), sum(p[1] for p in members) / len(members))
                if members else centers[j]
            )
        if new_centers == centers:
            return labels, centers, iteration - 1, inertia(points, labels, centers)
        centers = new_centers
    return labels, centers, max_iter, inertia(points, labels, centers)


def best_kmeans(points, k, seeds=range(5)):
    return min((kmeans(points, k, seed) for seed in seeds), key=lambda run: run[3])


def silhouette(points, labels):
    total = 0.0
    for i, p in enumerate(points):
        own = [dist(p, q) for j, q in enumerate(points) if labels[j] == labels[i] and j != i]
        a = sum(own) / len(own) if own else 0.0
        b = min(
            sum(dist(p, q) for j, q in enumerate(points) if labels[j] == other)
            / sum(1 for label in labels if label == other)
            for other in set(labels) if other != labels[i]
        )
        total += (b - a) / max(a, b) if own and max(a, b) else 0.0
    return total / len(points)


print("seed inertia k=2:", [round(kmeans(points, 2, seed)[3], 2) for seed in range(5)])
labels, centers, iterations, score = best_kmeans(points, 2)
print("best k=2: labels", labels, "inertia", round(score, 2), "iterations", iterations)
print("elbow:", {k: round(best_kmeans(points, k)[3], 2) for k in (1, 2, 3, 4)})
for k in (2, 3):
    labels = best_kmeans(points, k)[0]
    print(f"silhouette k={k}:", round(silhouette(points, labels), 3))
""",
        "line_notes": [
            "Assignment recomputes every distance each iteration - the O(n k d) inner loop.",
            "The update keeps the old center for an empty cluster instead of dividing by zero.",
            "Comparing centers exactly works because once assignments stop changing the means are recomputed identically.",
            "The seed loop exposes local optima: 8.21 vs 7.21 on identical data.",
            "best_kmeans picks the lowest inertia, because K-means has no guarantee from one run.",
            "Inertia always falls as k rises, so the elbow and silhouette are the actual model-selection tools.",
            "A singleton cluster contributes nothing to silhouette - cohesion is undefined, so it scores 0, not 1.",
        ],
        "expected_output": """seed inertia k=2: [8.21, 8.21, 7.21, 8.21, 7.21]
best k=2: labels [1, 1, 1, 0, 0, 0, 0] inertia 7.21 iterations 1
elbow: {1: 49.72, 2: 7.21, 3: 1.69, 4: 1.15}
silhouette k=2: 0.675
silhouette k=3: 0.575""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A segmentation suddenly produces one giant cluster and three singletons. Diagnose before "
            "changing k: print cluster sizes, inertia per seed, and the scale of each feature. The "
            "usual causes, in order: an unscaled feature (revenue in lakhs dominates age in years, so "
            "everything lands in one cluster), a bad initialisation (one run at a local optimum - "
            "check the spread across seeds), or k too large for the data. Fix scaling first, then use "
            "k-means++ and several restarts, then re-check the elbow and silhouette. Do not 'fix' it by "
            "choosing the run whose labels look nicest - that is selecting on the answer. A second "
            "classic bug: comparing inertia across runs with different k, which always favours larger "
            "k; compare silhouette or a held-out objective instead."
        ),
        "followups": [
            {
                "q": "Why does K-means always converge?",
                "a": "Inertia cannot increase at either step: assignment chooses the nearest centroid for each point, and the update chooses the mean, which minimises the sum of squared distances for that cluster. A non-increasing sequence bounded below by zero converges. Because there are finitely many partitions, it reaches a fixed point in finite steps - but that fixed point is a local optimum, and different initialisations reach different ones, as the 8.21 vs 7.21 demo shows.",
            },
            {
                "q": "How do you choose k?",
                "a": "Never from inertia alone, since it always decreases. Use the elbow plot as a hint, silhouette (cohesion versus separation) per k, and above all the purpose: segments must be interpretable and actionable. Then validate stability by re-running on resamples - if k=3 dissolves into k=2 under a small perturbation, it was not a real structure. None of these is definitive, which is why the answer always combines a number and a human judgement.",
            },
            {
                "q": "What is k-means++ and why is it the default?",
                "a": "A seeding scheme that picks the first centroid uniformly, then each next centroid with probability proportional to its squared distance from the nearest chosen centroid. It spreads the starts out, which has a provable expected-inertia guarantee and in practice escapes many bad local optima. scikit-learn uses it by default and can run several restarts (n_init), keeping the best inertia, because even k-means++ is not a guarantee.",
            },
            {
                "q": "When does K-means fail, and what do you use instead?",
                "a": "It assumes roughly spherical, similar-sized clusters and Euclidean distance. It fails on two moons, on rings, on clusters of very different density, and on categorical data with a bad distance. Alternatives: DBSCAN for arbitrary shapes and noise, Gaussian mixtures for overlapping ellipses with soft assignments, hierarchical clustering when you need a dendrogram, and spectral clustering for non-convex structure. And scale the features first in every case.",
            },
            {
                "q": "Why scale features before K-means?",
                "a": "Euclidean distance sums squared differences across dimensions, so a feature in thousands dominates one in single digits - the clustering effectively ignores the small one. Standardising puts every feature on comparable footing. The exception is when the units are genuinely comparable and you mean the raw distance, for example x and y coordinates in metres.",
            },
        ],
        "spoken_answer": (
            "K-means partitions points into k clusters by alternating two steps: assign each point to "
            "the nearest centroid, then move each centroid to the mean of its points. It minimises "
            "within-cluster squared distance - inertia - and always converges, because neither step "
            "increases it, but only to a local optimum. Initialisation matters, so I use k-means++ "
            "with several restarts and keep the best inertia. I choose k with the elbow and "
            "silhouette plus the purpose of the analysis, and I validate the clusters for stability "
            "and interpretability rather than trusting the labels. I scale features first, because "
            "Euclidean distance is dominated by large-unit columns. When clusters are not round or "
            "similar-sized I reach for DBSCAN or a Gaussian mixture instead."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ml.py compares a hand-written K-means with sklearn's inertia on the same blobs. Why compare with the library instead of just trusting your loop?",
                "a": "Because inertia is an objective both implementations must agree on when the clusters match - it is the unit test for your implementation. A hand-written loop can look plausible and still have a bug in the update or the distance; matching sklearn on the same data proves the mechanics. The library also uses k-means++ and restarts, which is exactly the part your simple loop lacks. See app/coach/content/mentor_code_ml.py.",
            },
            {
                "q": "app/coach/content/mentor_code.py ml-kmeans does assign then update once. What is missing for a real K-means?",
                "a": "The loop and the convergence check: it performs exactly one Lloyd iteration and never re-assigns with the new centroids. It also has no initialisation strategy and no inertia. It is a readable snapshot of one step, not an implementation. The exercise ml-kmeans-step in app/coach/content/coding.py tests that same single iteration properly.",
            },
            {
                "q": "app/coach/content/coding.py ml-kmeans-step specifies ties go to the lower index and an empty cluster keeps its centroid. Why are those explicit?",
                "a": "Because both are arbitrary choices that change the answer: a tie broken differently reassigns a point, and an empty cluster divided by zero crashes or silently becomes NaN. Pinning them makes the expected output unambiguous - for points [[0,0],[10,0],[1,1]] and centroids [[0,0],[9,0]] the expected result is [[0.5, 0.5], [10.0, 0.0]]. Real libraries make the same decisions; reading them is part of understanding the algorithm.",
            },
            {
                "q": "app/coach/content/machine_learning.py says neither the elbow nor silhouette is definitive. What does the repo do when a choice is not definitive?",
                "a": "It reports the uncertainty instead of hiding it: the topic states the limitation, the gaps report lists what is missing, and the coverage map marks roadmap items as planned unless a real topic is evidence for them. That is the same discipline as clustering - a label is a hypothesis backed by evidence, not a fact. See app/coach/content/machine_learning.py and app/coach/coverage.py.",
            },
            {
                "q": "app/coach/coverage.py matches roadmap items to topics conservatively. How is that like clustering validation?",
                "a": "Both group things that are 'close' by some similarity, and both can produce confident-looking groups that are wrong. Coverage refuses to mark an item covered because the topic sounds vaguely related - it demands the topic slug as evidence. Clustering likewise needs stability and human interpretation before the labels mean anything; a low-inertia partition can still be nonsense. See app/coach/coverage.py.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then remove the middle point (3.5, 3.5) and re-run: "
            "explain why every seed now finds the same optimum and why the silhouette rises."
        ),
        "common_errors": [
            "Clustering unscaled features",
            "Treating the elbow as the true k",
            "Reading clusters as ground-truth segments",
            "Comparing inertia across different k",
            "Using one random initialisation and trusting the result",
            "Forgetting that an empty cluster needs a rule",
        ],
        "modifications": [
            "Standardise the points and compare the labels with the raw version.",
            "Set k = 3 and inspect which point becomes its own cluster.",
            "Use k-means++ style seeding (farthest-point) instead of random samples.",
            "Replace Euclidean with Manhattan distance and see what changes.",
        ],
        "challenge": (
            "Implement k-means++ seeding and repeated restarts, then measure how often the 8.21 "
            "local optimum is still reached compared with plain random initialisation."
        ),
        "interview": [
            {"q": "Explain K-means and prove it converges.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you choose k without ground truth?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you use DBSCAN instead?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ml-evaluation-metrics": {
        "depth": "full",
        "intro": (
            "In one sentence: a metric is a compressed statement about which errors you care about, "
            "so the metric must be chosen from the cost of those errors, not from habit. This lesson "
            "covers the confusion matrix, ROC vs PR curves, threshold choice, regression metrics, the "
            "trade-offs, working code and the follow-ups."
        ),
        "what": (
            "A number computed from predictions and labels (or from scores and labels) that summarises "
            "performance: accuracy, precision, recall, F1, ROC-AUC, PR-AUC for classification; MAE, "
            "RMSE, MAPE, R^2 for regression. Each encodes different assumptions about which errors "
            "matter."
        ),
        "why": (
            "The metric decides which model 'wins', so a bad metric silently optimises the wrong thing: accuracy under imbalance rewards the majority class, F1 assumes false positives and false negatives cost the same, MAPE silently drops zeros. Choosing and defending a metric is one of the few interview questions that separates someone who has shipped a model from someone who has only fitted one."
        ),
        "where": [
            "Fraud: high recall, accept lower precision",
            "Spam filtering: high precision to avoid losing real mail",
            "Job matching: a review band when both errors cost something",
            "Medical screening: recall first, then confirmatory tests",
            "Forecasting: MAE for the typical error, RMSE when big misses matter",
        ],
        "how": [
            "Fix the operating threshold, then fill the confusion matrix: TP, FP, FN, TN.",
            "Accuracy = (TP + TN) / all - only meaningful when classes and costs are balanced.",
            "Precision = TP / (TP + FP): of the predicted positives, how many are right.",
            "Recall = TP / (TP + FN): of the real positives, how many were found.",
            "F1 = harmonic mean of precision and recall: one number that ignores TN and assumes equal costs.",
            "Sweep the threshold to get the ROC curve (TPR vs FPR) and the PR curve (precision vs recall).",
            "ROC-AUC equals the probability that a random positive is scored above a random negative; it ignores prevalence.",
            "Average precision summarises the PR curve and is more sensitive to the rare class.",
            "For regression: MAE in original units, RMSE penalising large errors, MAPE only when the target is safely non-zero.",
            "Always report a baseline, the confusion matrix and per-slice metrics - an average can hide a broken segment.",
        ],
        "tradeoffs": [
            "Accuracy vs precision/recall: accuracy is one number that hides which class is failing; precision and recall expose the asymmetry but need a threshold.",
            "ROC-AUC vs PR-AUC: ROC's false-positive rate has the huge negative class in its denominator, so it stays high when positives are rare; PR-AUC focuses on the positive class and is brutally honest.",
            "F1 vs cost-based threshold: F1 assumes FP and FN cost the same; if they do not, optimise expected cost and report precision/recall at that point.",
            "Micro vs macro averaging: micro counts every row (dominated by frequent classes), macro averages classes equally (sensitive to rare ones) - report both when classes matter differently.",
            "Threshold-free vs thresholded: AUC ranks, but production runs at one threshold - report both the curve and the chosen point.",
            "MAE vs RMSE: MAE is robust and in units, RMSE punishes large errors; MAPE is scale-free but breaks near zero.",
            "One metric vs a dashboard: a metric can always be gamed; report the confusion matrix, calibration and slices alongside it.",
        ],
        "architecture": [
            "scores + labels -> threshold -> confusion matrix -> precision / recall / F1",
            "scores -> threshold sweep -> ROC curve (TPR vs FPR) and PR curve -> AUC / AP",
            "cost matrix -> expected cost per threshold -> operating point",
            "regression: residuals -> MAE / RMSE / MAPE / R^2 -> residual plot",
        ],
        "worked_example": (
            "20 rows, 5 positives. At threshold 0.5: TP = 3, FP = 2, FN = 2, TN = 13. Precision = "
            "0.6, recall = 0.6, F1 = 0.6, accuracy = 0.8 - but the majority-class baseline is already "
            "0.75, so accuracy says almost nothing. Pairwise ROC-AUC is 0.867: every positive outranks "
            "13 of the 15 negatives, so 65 of 75 pairs are correct. Average precision is only 0.563, "
            "because the two negatives with the highest scores (0.95, 0.70) sit above every positive: "
            "ROC barely notices two false positives among 15 negatives, PR feels them immediately. "
            "Moving the threshold from 0.4 to 0.6 changes precision 0.71 -> 0.33 while recall falls "
            "1.0 -> 0.2. Regression on the same page: MAE 0.6, RMSE 0.7071 (an outlier costs more), "
            "MAPE 0.3274 with one zero target silently dropped."
        ),
        "skeleton": """y_true = [0] * 15 + [1] * 5
y_score = [...]


def confusion(threshold):
    # TODO: return tp, fp, fn, tn
    ...


def precision_recall(threshold):
    # TODO: derive from the confusion matrix, guard zero denominators
    ...


def roc_auc():
    # TODO: pairwise - share of (positive, negative) pairs where the positive scores higher
    ...
""",
        "implementation": """import math

y_true = [0] * 15 + [1] * 5
y_score = [
    0.95, 0.70, 0.35, 0.30, 0.25, 0.20, 0.15, 0.10,
    0.05, 0.38, 0.28, 0.18, 0.08, 0.33, 0.12,
    0.40, 0.45, 0.50, 0.55, 0.60,
]


def confusion(threshold):
    tp = sum(1 for t, s in zip(y_true, y_score) if s >= threshold and t == 1)
    fp = sum(1 for t, s in zip(y_true, y_score) if s >= threshold and t == 0)
    fn = sum(1 for t, s in zip(y_true, y_score) if s < threshold and t == 1)
    tn = sum(1 for t, s in zip(y_true, y_score) if s < threshold and t == 0)
    return tp, fp, fn, tn


tp, fp, fn, tn = confusion(0.5)
precision = tp / (tp + fp)
recall = tp / (tp + fn)
f1 = 2 * precision * recall / (precision + recall)
print("at 0.5: TP", tp, "FP", fp, "FN", fn, "TN", tn)
print("precision:", round(precision, 3), "recall:", round(recall, 3), "F1:", round(f1, 3))
print("accuracy:", round((tp + tn) / len(y_true), 3), "majority baseline:", round(max(sum(y_true), len(y_true) - sum(y_true)) / len(y_true), 3))

pos_scores = [s for t, s in zip(y_true, y_score) if t == 1]
neg_scores = [s for t, s in zip(y_true, y_score) if t == 0]
wins = sum(1 for p in pos_scores for n in neg_scores if p > n)
print("ROC-AUC:", round(wins / (len(pos_scores) * len(neg_scores)), 3))

order = sorted(range(len(y_score)), key=lambda i: -y_score[i])
ap = 0.0
hits = 0
for rank, i in enumerate(order, start=1):
    if y_true[i] == 1:
        hits += 1
        ap += hits / rank
print("average precision:", round(ap / len(pos_scores), 3))

for threshold in (0.4, 0.5, 0.6):
    tp, fp, fn, _ = confusion(threshold)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    print(f"threshold {threshold}: precision {p:.2f} recall {r:.2f}")

actual = [3.0, -0.5, 2.0, 7.0, 0.0]
predicted = [2.5, 0.0, 2.0, 8.0, 1.0]
errors = [p - a for a, p in zip(actual, predicted)]
print("MAE:", round(sum(abs(e) for e in errors) / len(errors), 4))
print("RMSE:", round(math.sqrt(sum(e * e for e in errors) / len(errors)), 4))
pairs = [(a, p) for a, p in zip(actual, predicted) if a != 0]
mape = sum(abs((a - p) / a) for a, p in pairs) / len(pairs)
print("MAPE:", round(mape, 4), "dropped zeros:", len(actual) - len(pairs))
""",
        "line_notes": [
            "The confusion matrix is the source; every classification metric is a ratio over it.",
            "Accuracy 0.8 looks fine until the 0.75 majority baseline is printed next to it.",
            "ROC-AUC is computed pairwise: count positive-negative pairs in the right order - no rank-direction bug possible.",
            "Average precision is the mean precision at each positive hit in ranked order: it rewards finding positives early.",
            "The same probability vector gives very different precision and recall at 0.4, 0.5 and 0.6.",
            "RMSE >= MAE always, with equality only when all errors have the same magnitude - the gap measures outlier sensitivity.",
            "MAPE drops the zero target silently: always print how many rows were dropped.",
        ],
        "expected_output": """at 0.5: TP 3 FP 2 FN 2 TN 13
precision: 0.6 recall: 0.6 F1: 0.6
accuracy: 0.8 majority baseline: 0.75
ROC-AUC: 0.867
average precision: 0.563
threshold 0.4: precision 0.71 recall 1.00
threshold 0.5: precision 0.60 recall 0.60
threshold 0.6: precision 0.33 recall 0.20
MAE: 0.6
RMSE: 0.7071
MAPE: 0.3274 dropped zeros: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fraud model reports 95% accuracy but catches almost no fraud. Diagnose in order: print "
            "the confusion matrix - if TN is huge and TP tiny, the model predicts the majority class; "
            "print prevalence - at 5% positives, accuracy is a useless summary; check the threshold - "
            "0.5 may be far from the cost-optimal point; check the split - duplicate rows or a "
            "post-outcome feature inflate every metric. Fix the metric first (precision, recall, "
            "PR-AUC at the operating point), then the threshold or class weights, then the leakage. "
            "The reverse bug also happens: optimising PR-AUC and shipping the model at a threshold "
            "that was never evaluated. Always report the confusion matrix at the threshold you "
            "actually deploy."
        ),
        "followups": [
            {
                "q": "When do you optimise precision and when recall?",
                "a": "From the cost of the two errors. Optimise recall when a miss is expensive - fraud, disease screening, a safety check - and accept more false alarms if review can absorb them. Optimise precision when a false alarm is expensive - blocking a legitimate payment, marking real mail as spam. F1 is the compromise when there is no clear asymmetry, and PR-AUC summarises across thresholds. The threshold is where the policy lives; the model only supplies the ranking.",
            },
            {
                "q": "Why can ROC-AUC be high while PR-AUC is low?",
                "a": "ROC's false-positive rate divides false positives by the huge negative count, so a handful of negatives outranking positives barely moves it. PR's precision divides by the predicted-positive count, which is small when positives are rare, so the same false positives hurt much more. With 5 positives and 15 negatives above, AUC 0.867 but AP 0.563. For rare positives, PR-AUC tells you what will actually happen at a useful threshold.",
            },
            {
                "q": "Why is accuracy misleading under class imbalance?",
                "a": "Because the majority class dominates the count. At 98:2, always predicting negative gives 98% accuracy while being useless. Accuracy also weights both error types equally, which is rarely the real cost. Report the confusion matrix, precision/recall at the operating point, PR-AUC, and always the majority baseline next to accuracy.",
            },
            {
                "q": "How do you evaluate a regression model beyond R^2?",
                "a": "MAE in the target's units (typical error), RMSE when large errors matter more, MAPE only if the target is safely non-zero (it explodes near zero and silently drops zeros), and a residual plot to see bias, heteroscedasticity and curvature. R^2 is relative to the mean and rises with features; held-out MAE/RMSE is the honest comparison. Look at the worst residuals by segment - the average can hide a systematic failure on one slice.",
            },
            {
                "q": "What is calibration and why is AUC not enough?",
                "a": "Calibration is whether the probability means what it says: among all predictions of 0.8, are 80% positive? AUC only measures ranking, so a model can rank perfectly and still output 0.8 for a group that is 30% positive. If decisions use the probability itself - expected cost, risk scores - calibration matters: check a reliability curve and the Brier score, and fix it with Platt scaling or isotonic regression on validation data.",
            },
        ],
        "spoken_answer": (
            "A metric encodes which errors I care about, so I choose it from the cost of those errors. "
            "For classification I start from the confusion matrix: precision is how many predicted "
            "positives are right, recall is how many real positives I found, and F1 balances them when "
            "costs are symmetric. Accuracy only when classes and costs are balanced - at 5% positives "
            "the majority baseline is already 95%. Across thresholds I look at ROC-AUC for ranking and "
            "PR-AUC when positives are rare, because ROC's false-positive denominator hides errors. "
            "Then I pick an operating threshold from expected cost and report the matrix at that "
            "point. For regression I use MAE for the typical error, RMSE when big misses matter, and "
            "MAPE only away from zero. Finally I check calibration separately from discrimination, and "
            "slice the metrics - an average can hide a broken segment."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/machine_learning.py asks when to optimise precision vs recall. What is the stored answer's core?",
                "a": "Misses are expensive for fraud and disease screening, so recall first; false alarms are expensive for spam and payment blocking, so precision first. The choice is an expected-cost calculation, not a preference, and the threshold is the knob that moves you along the curve. See the ml-precision-recall question in app/coach/content/machine_learning.py.",
            },
            {
                "q": "The ml-class-imbalance question in app/coach/content/machine_learning.py covers 98:2 data. Which metric does it recommend and why?",
                "a": "PR-AUC over ROC-AUC, plus the confusion matrix, precision, recall and F1 at a chosen threshold. PR-AUC focuses on the rare positive class, while ROC's false-positive rate is dominated by the enormous negative class and looks flattering. The answer also warns that resampling must happen inside the training folds and that predicted probabilities need recalibration after resampling.",
            },
            {
                "q": "app/coach/content/mentor_code.py ml-evaluation-metrics computes precision, recall and F1 but not accuracy. Is that a deliberate omission?",
                "a": "It is the right default: for [1,0,1,1,0] vs [1,0,0,1,1] the model gets TP=2, FP=1, FN=1, so precision = recall = F1 = 0.667. Accuracy would be 3/5 = 0.6 - one number that hides which errors were made, and under imbalance it can look great while the model ignores the positive class. Returning the three ratios forces you to see the errors. See app/coach/content/mentor_code.py.",
            },
            {
                "q": "app/coach/evaluation.py scores answers on five weighted dimensions but refuses to let the LLM rescue a thin answer. How is that a metrics decision?",
                "a": "The weighted average is a metric, and an average can hide a zero: a strong clarity score could compensate for no technical content. The guard - the final score is always recomputed and the LLM cannot rescue a thin rubric result - is like adding a hard constraint or a per-class floor to a metric. It encodes the cost asymmetry: technical correctness matters more than polish. See app/coach/evaluation.py.",
            },
            {
                "q": "app/domain/scoring.py caps blocked jobs at 40 and then assigns bands. What does that say about averages vs decisions?",
                "a": "The weighted score ranks, but the band decides - and a single blocker overrides the ranking because a high average can hide a disqualifying fact. That is the same tension as precision/recall: one aggregate number (score, F1, accuracy) is convenient, but the decision needs the breakdown. The repo keeps both: the score for ordering, the blockers and band for the action. See app/domain/scoring.py.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then move the threshold from 0.5 to 0.4 and compute "
            "F1 by hand from the printed precision and recall - explain why recall rose to 1.0 while "
            "precision fell. Finally add a second zero target and watch MAPE drop more rows."
        ),
        "common_errors": [
            "Using accuracy on imbalanced data",
            "Comparing two models on different test sets",
            "Tuning the threshold on the test set",
            "Using F1 when the two errors have different costs",
            "Reporting MAPE with zeros in the target",
            "Reading AUC as calibration",
            "Forgetting micro vs macro averaging in multiclass",
        ],
        "modifications": [
            "Flip the labels (positive/opposite) and watch precision and recall swap.",
            "Compute F1 at every threshold and find the maximum.",
            "Add the Brier score and compare it with the log loss.",
            "Compute ROC-AUC by the rank formula and confirm it matches the pairwise result.",
        ],
        "challenge": (
            "Implement cost-based threshold selection with cost_FP = 1 and cost_FN = 10, find the "
            "optimal threshold, and compare it with the F1-optimal threshold - explain the difference "
            "in errors."
        ),
        "interview": [
            {"q": "Precision or recall - how do you choose for a fraud model?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is accuracy a bad metric here, and what replaces it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain ROC-AUC vs PR-AUC to a non-technical stakeholder.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
