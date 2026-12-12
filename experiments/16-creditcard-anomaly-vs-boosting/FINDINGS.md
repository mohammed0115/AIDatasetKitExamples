# Experiment 16: findings

AIDatasetKit branch `gen2-w13` (Gen II W13), run on 2026-12-12. Data: the credit-card fraud table of experiment 02
(Kaggle mlg-ulb), the same deterministic 50% sample: 142,404 rows, 243 frauds (0.17%). Not committed.
Unsupervised detectors see no label; supervised models use 3 stratified folds. Run time 307 s, peak RSS 1.3 GB.

| Approach | ROC-AUC | Average precision | Other |
|---|---:|---:|---|
| Isolation Forest (no labels) | 0.946 | 0.141 | top 1% of scores holds 55% of the frauds (precision 9.4%); 4.8 s |
| Autoencoder (no labels, 30 epochs) | 0.915 | 0.075 | top 1% holds 42% of the frauds (precision 7.2%); 177 s |
| logistic regression | 0.969 ± 0.010 | 0.725 | F1 0.702 |
| HistGradientBoosting, defaults | 0.642 ± 0.088 | 0.341 | F1 0.476 |
| HistGradientBoosting, lr 0.05, 15 leaves, balanced | 0.963 ± 0.017 | 0.705 | F1 0.419 (balanced weights move the threshold) |
| XGBoost | 0.973 ± 0.012 | 0.830 | F1 0.835 |
| LightGBM, defaults | **0.454** ± 0.085 | 0.037 | F1 0.112 |
| CatBoost | **0.974** ± 0.007 | **0.833** | F1 **0.840** |

| ID | Kind | Finding | Status |
|---|---|---|---|
| U1 | result | Without any label, Isolation Forest ranks frauds well (ROC-AUC 0.946) but its average precision (0.14) is a fifth of any working supervised model: useful to triage, not to decide. Its top column for flagged frauds is `V17` (79 of them), a known fraud signal in this data. | CORRECT (the finding says "review", not "fraud") |
| U2 | result | The autoencoder trails Isolation Forest here (0.915 vs 0.946, AP 0.075 vs 0.141) and takes 37x longer. On the planted synthetic set it won (1.000 vs 0.958) because the anomalies broke a correlation; here the frauds are more likely extreme in a few single columns (V17, V14), which the forest isolates directly (a reading of the contributing columns, not a proof). Both numbers are reported; neither detector is "better" in general. | CORRECT (documented in D-151 and limitations) |
| U3 | defect | 02-F4 reproduced and extended: HistGradientBoosting at its defaults scored ROC-AUC 0.64 against 0.97 for logistic regression; the advice (D-155) fired and named `optimize()`; following it (lr 0.05, 15 leaves, balanced) restored 0.963. LightGBM at its defaults was **below chance** (0.454) and got no advice, because the advice listed the scikit-learn boosters only. | FIXED (advice extended to lightgbm, xgboost, catboost; D-155) |
| U4 | correct | XGBoost and CatBoost at their defaults are the best models (AP 0.83, F1 0.84), beating the logistic regression baseline of 02 by 0.11 AP. | CORRECT |
| U5 | friction | The balanced HGB has the second-best ROC-AUC but the worst F1 (0.42): balanced weights push probabilities up, so the default 0.5 threshold flags too many. `select_threshold` exists for this; the cross-validation guidance does not mention it after a class-weighted run. | OPEN-FRICTION |

## Re-runs after fixes
| Date | AIDatasetKit commit | U3 | U5 | Notes |
|---|---|---|---|---|
| 2026-12-12 | gen2-w13 `6e23249` | ❌ (LightGBM unadvised) | ❌ | first run |
| 2026-12-12 | gen2-w13 final | ✅ | ❌ | advice covers the external boosters (unit test; the run itself is unchanged) |
