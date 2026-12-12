# Experiment 17: findings

AIDatasetKit branch `gen2-w13` (Gen II W13), run on 2026-12-12. Data: the HAR smartphone data of experiment 06
(10,299 rows x 561 features, 30 subjects, 6 activities), not committed. Every supervised run uses 5 folds grouped
by subject. Whole run 1,950 s, peak RSS 1.1 GB, 4 cores.

| Run | Macro F1 (mean ± std) | Accuracy | Time |
|---|---:|---:|---:|
| logistic regression | 0.957 ± 0.015 | 0.958 | 116 s |
| logistic regression on PCA 95% (fitted per fold, 103 components) | 0.935 ± 0.024 | 0.936 | 116 s |
| SVC (RBF, calibrated) | 0.932 ± 0.030 | 0.935 | 218 s |
| linear SVC (calibrated) | **0.960** ± 0.015 | **0.961** | 296 s |
| HistGradientBoosting | 0.951 ± 0.021 | 0.952 | 230 s |
| LightGBM | 0.951 ± 0.023 | 0.952 | 319 s |
| XGBoost | 0.945 ± 0.021 | 0.946 | 447 s |

| ID | Kind | Finding | Status |
|---|---|---|---|
| H1 | result | PCA on the 561 standardised features: the first component carries 50.7%, the second 6.2%; 65 components reach 90% and 104 reach 95%. The 2-D PCA map does not separate the activities (silhouette of the true labels 0.017); UMAP (0.241) and t-SNE (0.239) do, on a 3,000-row sample, in 27 s and 23 s. Scatter plots written beside the data, not committed. | CORRECT |
| H2 | result | Reducing to 95% variance inside each fold costs 0.022 F1 with logistic regression and saves no time here (the fit is cheap next to per-fold profiling). PCA is a tool for wide, slow models, not a free gain. | CORRECT (documented) |
| H3 | result | Linear models win on this data: linear SVC 0.960, logistic regression 0.957; the boosters 0.945-0.951 and the RBF SVC 0.932 trail. The features are already engineered signal statistics, which favours linear decision boundaries. | CORRECT |
| H4 | defect | `cross_validate(n_jobs=4)` gave folds 4 and 5 different from the sequential run in the third digit (F1 0.9639 vs 0.9619, 0.9367 vs 0.9371; mean 0.9573 vs 0.9570). Loky workers get a reduced BLAS thread share, and lbfgs sums in a thread-dependent order. The unit test (random forest) had not caught it. | FIXED (`5b5a15b`: workers keep the parent's BLAS/OpenMP thread counts; the HAR folds are now identical; unit test with lbfgs; D-152) |
| H5 | performance | 06-H6 on this data: bare scikit-learn (scaler + logistic regression on the same folds) 88.7 s, the kit 116 s: **1.31x** (the 06-H6 target is 1.3x). With `n_jobs=4` the kit took 55 s before the H4 fix and 154 s after it (4 workers x 4 BLAS threads on 4 cores): for a BLAS-heavy model on a small machine, parallel folds now cost time instead of saving it. | PARTLY FIXED (the ratio is met for a fit-dominated model; `n_jobs` speeds up single-threaded models only; documented in limitations) |
| H6 | friction | Calibrated SVMs are slow on 8,000-row folds: RBF SVC 218 s, linear SVC 296 s (the calibration fits the SVM three times per fold, and liblinear needed many iterations on 561 features). | OPEN-FRICTION (documented; the 50k-row guard stays) |

## Re-runs after fixes
| Date | AIDatasetKit commit | H4 | H5 | Notes |
|---|---|---|---|---|
| 2026-12-12 | gen2-w13 `2f675b4` | ❌ | 1.31x / n_jobs 55 s (not identical) | first run |
| 2026-12-12 | gen2-w13 `5b5a15b` | ✅ | 1.31x / n_jobs 154 s (identical) | n_jobs re-measured alone |
