# Experiment 02: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| F1 | bug (misleading report) | `calibration_report` on 28,481 validation rows with 30 frauds: Brier 0.001489 for the model vs 0.001052 for always predicting the base rate, so the model is 42% **worse** than the base rate. The summary prints "Brier score 0.001 against 0.001 for always predicting the base rate" and "(ECE; well calibrated)" for ECE 0.00166, which is larger than the prevalence (0.00105). Fixed 3-decimal formatting hides the comparison, and an absolute ECE threshold means nothing when the positive rate is 0.1%. Use significant digits, state the Brier skill score (1 − Brier/reference, here −0.42), and scale the ECE verdict by prevalence. | FIXED-BY-W10 (D-116; re-run: "poorly calibrated, and no better than the base rate", Brier 0.001489 vs 0.001052, skill score −0.415, "worse than (or equal to) always predicting the base rate") |
| F2 | missing | No precision–recall metric. The classification metrics are accuracy, precision, recall, F1 and ROC-AUC. With 0.17% positives ROC-AUC looks excellent (0.968) while precision at the default threshold is 0.87 and recall 0.58; average precision (`sklearn.metrics.average_precision_score`) is the usual threshold-free summary for this case and is not available in `cross_validate`, `metrics=` or the ranking. | OPEN-MISSING |
| F3 | severity (advice) | For every model the next step is "run again with `class_weight='balanced'`… and compare recall and f1". Following it on logistic regression gives recall 0.885 but precision 0.057 and F1 0.107 (from 0.691). Re-weighting shifts the probabilities, so at the default 0.5 threshold it trades almost all precision away. The advice should name the alternative the library already has (`select_threshold` with costs) and warn that weighting distorts calibration. | FIXED-BY-W10 (D-116 rule 3: below a 1% minority share the next step says to tune the threshold first with `select_threshold` and that `class_weight='balanced'` buys recall with most of the precision; test_extreme_imbalance_recommends_thresholds_before_weights) |
| F4 | missing | Hist gradient boosting at its defaults scored ROC-AUC 0.774 ± 0.054 (folds 0.71–0.84) against 0.968 for logistic regression. `check_sklearn_hgb.py` reproduces 0.774 with plain scikit-learn on the same folds, so this is scikit-learn's behaviour on extreme imbalance, not a library bug. The library's fold-variance caveat looks only at the primary metric (F1); the ROC-AUC spread and the gap to a linear model are not mentioned. | OPEN-MISSING |
| F5 | friction | The published CSV (151 MB) is above the 64 MiB default input limit: `FileSizeLimitError: creditcard.csv exceeds the source byte limit (150828752 > 67108864)`; `--max-input-bytes 200000000` lets the audit run (59 s, 1.15 GB). The limit is documented and the flag works; the message is clear. A 151 MB table of 284,807 rows is ordinary for this kind of data. | FIXED-BY-W12 (D-137; W12 re-run: the refusal names `--max-input-bytes 160000000` and `IngestionLimits(max_source_bytes=160000000)`) |
| F8 | noise | The audit lists the target `Class` as a `near_constant_column` warning ("holds the value sha256:669b4c24… in 99.8% of non-missing rows") right after the class-imbalance finding that already says the same thing in plain words ("The rarest class 1 has 492 row(s)"). The target should be exempt from the near-constant check, and the two findings disagree about whether the label may be shown. | OPEN-NOISE |
| F6 | correct | `select_threshold` chose 0.098 on validation rows (0.0134 per row vs 0.0316 at 0.5); `apply_threshold` reported the honest holdout cost (0.0273), said the validation cost had been lucky, and told us not to move the threshold after seeing the holdout. | CORRECT (no action) |
| F7 | correct | Exact duplicates across fold boundaries were counted (506 evaluation rows) with the fix (drop them or group the copies); stratified folds were recommended with the reason. | CORRECT (no action) |

## Evidence
| Run | F1 | ROC-AUC | note |
|---|---|---|---|
| logistic regression | 0.691 | 0.968 | |
| + `class_weight="balanced"` (library advice) | 0.107 | 0.965 | precision 0.057 |
| hist gradient boosting, library | 0.586 | 0.774 | |
| hist gradient boosting, plain scikit-learn, same folds | 0.586 | 0.774 | `check_sklearn_hgb.py` |

| Calibration on validation rows (HGB, isotonic) | ECE | Brier | base-rate Brier | printed summary |
|---|---|---|---|---|
| before | 0.00166 | 0.001489 | 0.001052 | "well calibrated … Brier score 0.001 against 0.001" |
| after | 0.00119 | 0.000554 | 0.001052 | "well calibrated … Brier score 0.001 against 0.001" |

## Re-runs after fixes
| Date | AIDatasetKit commit | F1 | F2 | F3 | F4 | F5 | F8 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
