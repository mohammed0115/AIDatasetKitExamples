# Experiment 03: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| M1 | noise (false imbalance) | 22 classes × 100 rows each. `recommend_validation` says "Minority class below 10%: accuracy will mislead", `cross_validate` repeats it as a caveat and its next step is "run again with `class_weight='balanced'`". Doing so returns F1 0.9707, identical to the unweighted run. The rule uses the minority **share** (4.5% < 10%), which any target with more than 10 balanced classes fails. The audit uses a minority/majority **ratio** (here 1.0) and correctly raised nothing. Repro: `f = pd.DataFrame({"x": range(2200), "y": [f"c{i % 22}" for i in range(2200)]})`, then `recommend_validation(f, "y").reasons` and `cross_validate(f, target="y", model="knn").guidance.next_steps`. Use the ratio in both places. | FIXED (bbd9e65) |
| M2 | missing | Multiclass ROC-AUC is never computed: `roc_auc` is `None` in all folds, with a warning that no one-vs-rest policy is published. Documented, but a macro one-vs-rest AUC (`roc_auc_score(..., multi_class="ovr", average="macro")`) is a standard, explicit choice that could be offered as an opt-in. | OPEN-MISSING |
| M3 | noise | The audit lists `possible_outliers` on 6 of 7 inputs (P, K, temperature, humidity, pH, rainfall). The columns are mixtures of 22 crop regimes (rice needs ~200 mm rain, chickpea ~80 mm), so Tukey fences on the pooled column describe the mixture, not errors. Info level only, but it fills "Needs review". | FIXED-BY-W12 (D-131; W12 re-run: all 6 outlier findings `explained_by_target=true`, 0 values outside their own class's fences) |
| M4 | correct | `tune` reported that the gain over the defaults (0.007) is within the fold std (0.011), that `n_neighbors=3` sits on the edge of its range, and that the best score is optimistic. | CORRECT (no action) |
| M5 | correct | `nested_cross_validate` reported the chosen parameters per outer fold (stable in 5/5) and an interval for the whole procedure. | CORRECT (no action) |
| M6 | correct | `explanation_stability` (random forest) reported a stable ranking (mean Spearman 0.94, lowest pair 0.86). | CORRECT (no action) |

## Evidence
| Run | macro F1 (5-fold) | baseline |
|---|---|---|
| logistic regression | 0.9707 | 0.004 |
| logistic regression, `class_weight="balanced"` (the advice) | 0.9707 | 0.004 |
| random forest | 0.9954 | 0.004 |
| k-NN tuned (nested CV) | 0.9782 ± 0.0106 | 0.004 |

## Re-runs after fixes
| Date | AIDatasetKit commit | M1 | M2 | M3 | Notes |
|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | first run |
| 2026-12-10 | bbd9e65 | ✅ | ❌ | ❌ | rerun_w10.py. M1: the advisor now reads imbalance as rarest/largest class (100/100 = 1.0), so no 'Minority class below 10%' reason, no caveat and no class_weight step; the reason now says 'the smallest has 100 rows (4.5%)'. F1 unchanged 0.9707 |
