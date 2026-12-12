# Experiment 15: findings

AIDatasetKit branch `gen2-w13` (Gen II W13), run on 2026-12-12. Data: Sample Superstore (9,994 orders x 13
columns), supplied locally and not committed. Profit is heavy-tailed: median 8.67, mean 28.7, from -6,600 to
8,400; 18.7% of orders lose money. 5-fold cross-validation, the same folds for every model.

| Model | MAE | R² (mean ± std) | Time |
|---|---:|---:|---:|
| baseline (mean) | 63.5 | -0.001 | |
| linear_regression | 60.6 | 0.197 ± 0.482 | 8.4 s |
| elastic_net | 51.2 | 0.189 ± 0.271 | 9.3 s |
| lasso | 58.0 | 0.194 ± 0.490 | 7.7 s |
| svr | 47.2 | 0.063 ± 0.033 | 64.3 s |
| random_forest | **19.2** | 0.689 ± 0.410 | 57.1 s |
| hist_gradient_boosting | 23.6 | 0.669 ± 0.151 | 14.0 s |
| xgboost | 21.7 | 0.662 ± 0.311 | 11.2 s |
| lightgbm | 23.7 | 0.661 ± 0.148 | 10.4 s |
| catboost | 25.5 | **0.788 ± 0.078** | 13.8 s |

| ID | Kind | Finding | Status |
|---|---|---|---|
| S1 | correct | Every run warns that 436 evaluation rows have an exact copy in their training fold (17 duplicate rows in the table, more once `City`, `State` and `Postal Code` are left out). The scores are optimistic by that much, and the warning says so. | CORRECT |
| S2 | result | Trees and boosting cut the MAE to a third of the baseline; the linear family barely moves R² (~0.19) because profit is a product of sales and a discount-driven margin, not a sum. CatBoost has the best and most stable R² (0.788 ± 0.078, native categories); random forest the best MAE. The R² spread (± 0.41 to 0.49 for random forest and linear) is a few extreme orders landing in one fold. | CORRECT (reported as measured) |
| S3 | friction | SVR has the best MAE of the linear family but R² 0.06: with `C=1` and epsilon 0.1 on an unscaled target with std 234, it fits the median and ignores the tail. The library scales the inputs, not the target. | OPEN-FRICTION (documented; tune `C`/`epsilon` or scale the target yourself) |
| S4 | defect | `gaussian_mixture` on Sales, Quantity, Discount, Profit chose 8 components by BIC, the top of its 2..8 search, with silhouette 0.12 (k-means k=4: 0.43). On heavy tails BIC keeps adding components to describe the tail; nothing told the user the choice sat on the edge of the search. | FIXED (`c423e6f`: `selection_note_` says the choice is the largest count searched and to widen the range or fix the count; D-148, limitations) |
| S5 | result | k-means k=4 gives a readable split: deep-discount loss makers (1,044 orders, median discount 0.7, profit -15.6), small orders, regular orders, and 27 very large orders (median sales 5,444, profit 2,240). | CORRECT |
| S6 | result | Isolation Forest (contamination 1%) flags 100 orders, led by `Sales` (47) and `Profit` (44); the top ten are the large copier/machine orders and the big losses (e.g. sales 4,500 at discount 0.7, profit -6,600). They are real, unusual orders, not errors, which is what the finding's "review" wording says. | CORRECT |
| S7 | noise | The script passed `Postal Code` to `detect_anomalies`; it is a numeric code and appears among the top columns of several flagged rows. `detect_anomalies` scores every numeric column it is given; it does not drop codes the profiler would call identifiers. | OPEN-MISSING (choose columns with `columns=`; documented) |

## Re-runs after fixes
| Date | AIDatasetKit commit | S3 | S4 | S7 | Notes |
|---|---|---|---|---|---|
| 2026-12-12 | gen2-w13 before `c423e6f` | ❌ | ❌ | ❌ | first run |
| 2026-12-12 | gen2-w13 final | ❌ | ✅ | ❌ | S4 fixed |
