# Experiment 11: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| A1 | bug (leakage miss) | `meter_sale_price` × `procedure_area` = `actual_worth` (median relative error 1.6 × 10⁻⁷). Neither the quality checks nor `cross_validate` flagged it, on the raw price (R² 0.956) or on log10 price, where it cuts MAE from 0.0669 to 0.0114 (5.9×) and lifts R² from 0.935 to 0.994. The leakage checks are univariate; a target that is a product or ratio of two inputs is invisible to them. A cheap test: regress log(target) on log of each pair of positive numeric inputs, or check `a·b` and `a/b` against the target. | FIXED-BY-W10 (D-114; re-run: `meter_sale_price`, `procedure_area` error-level `product_or_ratio_of_inputs`) |
| A2 | bug (audit blocked) | The Dubai Land Department export writes missing values as `null`. `aidatasetkit audit sales_2023.csv --target actual_worth --task regression` loads `actual_worth` as text (34 `null` cells), returns **BLOCKED** ("Regression was requested but the target has dtype <StringDtype>"), and its first key issue is a class-imbalance finding on the price ("The rarest class sha256:… has 1 row(s), 0.00735 times the 136 row(s) of the largest class"). `rent_value`, which is `null` in every row, is reported as a **constant column**, not as 100% missing. `LoadOptions(na_values=("null",))` fixes it in Python, but the CLI has no flag for it. Add `--na-values`, and do not compute class imbalance on a target that mostly parses as numbers. | FIXED-BY-W10 (D-113: CLI `--na-values`, no class imbalance on a target that mostly parses as numbers, a column of markers is missing not constant; verified by W10 tests, the CLI audit was not re-run on the real file) |
| A3 | missing | 12 of 14 `*_ar` / `*_en` column pairs are exact one-to-one relabellings (`area_name_ar` ↔ `area_name_en`, 131 levels each, and 11 more). No finding reports redundant categorical columns; a model given both encodes each one twice. The leakage check already tests deterministic mappings against the target; the same test between features would find these. | OPEN-MISSING |
| A4 | missing | `instance_date` (`24-02-2001`, day-month-year) is profiled as categorical; date inference accepts strict ISO only (same as 10-K2). | OPEN-MISSING |
| A5 | friction | With default settings `area_name_en` (131 areas) is held back as high-cardinality, silently: the run reports no caveat. One-hot encoding it improves MAE from 0.0799 to 0.0669. Same theme as 04-C1 and 13-D1. | FIXED-BY-W10 (D-112: held-back columns are named in the caveats) |
| A6 | correct | Arabic text: UTF-8 loading is byte-for-byte the same as pandas; Arabic-only features give exactly the English scores (MAE 0.0669, R² 0.9354 in both); Arabic headers survive into feature names; cp1256 is refused by default with a message listing the supported encodings, detected as cp1256 with `detect_encoding=True`, and decoded to identical text. | CORRECT (no action) |
| A7 | correct | `log_worth` was flagged as a `deterministic_mapping` of `actual_worth` when both were present; `transaction_id` was flagged as id-like; the loader warned about every `null` column and named the fix (`na_values`). | CORRECT (no action) |

## Evidence: the product leak
| Features (target log10 price) | MAE | R² | leakage signal |
|---|---|---|---|
| English categories + area, one-hot | 0.0669 ± 0.0013 | 0.935 | none |
| + `meter_sale_price` | 0.0114 ± 0.0004 | 0.994 | **none** |

## Re-runs after fixes
| Date | AIDatasetKit commit | A1 | A2 | A3 | A4 | A5 | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
