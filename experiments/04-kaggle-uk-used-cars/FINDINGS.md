# Experiment 04: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| C1 | severity (silent feature loss) | `cross_validate` holds back `model` (195 levels; the threshold is 50) and its guidance and warnings say nothing about it: the caveats mention only duplicates and the interval. The decision is visible only in `result.folds[i].training.review_features`. With `high_cardinality_policy="onehot"` MAE falls from 1,655 to 1,432 (−13.5%) and R² rises from 0.930 to 0.947. The audit does report "model was held back (high_cardinality)"; `cross_validate` should carry the same sentence. Same theme as 11-A5 and 13-D1. | FIXED-BY-W10 (D-112; re-run: `held_back_features: ['model']` on the result, named in the caveats and warnings) |
| C2 | missing | `HighCardinalityPolicy` has two values, `review` (hold the column back) and `onehot` (one column per level: 216 columns here). There is no fold-safe target, frequency or hashing encoding for a many-level nominal column; ordinal encoding exists only for orders the user declares. | FIXED-BY-W12 (D-142; W12 re-run: `high_cardinality_policy='frequency'` keeps `model` (195 levels): MAE 2,038.8 -> 1,544.2, R2 0.883 -> 0.940) |
| C3 | missing | `tax` and `tax(£)` are the same variable from different files: exactly one of the two is non-missing in all 99,187 rows. The quality report lists them as two independent `missing_values` findings (4.9% and 95.1%). A check for column pairs with complementary missingness would catch every schema drift between concatenated files. | OPEN-MISSING |
| C4 | missing | `year = 2060` (a Ford Fiesta) is not singled out: it is one of 1,737 `possible_outliers` on `year` (fences 2012–2024) together with many genuinely old cars. A plausibility check for calendar years after the load date would name it. | OPEN-MISSING |
| C5 | correct | Exact duplicates were reported (1,475 rows, 1.5%), and every cross-validation counted the 2,092 evaluation rows with a copy in their training fold and said the scores may be optimistic. | CORRECT (no action) |
| C6 | correct | A user-supplied scikit-learn estimator (`TransformedTargetRegressor` around `HistGradientBoostingRegressor`) was accepted as `model=`, cloned per fold and preprocessed like a registered model. | CORRECT (no action) |

## Re-runs after fixes
| Date | AIDatasetKit commit | C1 | C2 | C3 | C4 | Notes |
|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | first run |
