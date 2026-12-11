# Experiment 09: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| Q1 | severity | `AQI` → `AQI_Bucket` was detected as a `deterministic_mapping` (correct) but raised as a **warning**. A target that is a fixed function of one column is not a review item: F1 goes from 0.786 to 0.995 with it. Same pattern as 01-L3. | FIXED-BY-W10 (D-114; re-run: `AQI` is an error-level `deterministic_mapping`) |
| Q2 | friction (inconsistent) | The audit's date inference recognizes `Date` as `strict_iso8601` (29,531 of 29,531 values), yet the same audit lists `high_cardinality` on `Date` as a key issue, and `cross_validate(time_column="Date")` refuses it: "time_column='Date' has dtype str, which has no reliable time order. Convert it first". One part of the library knows the column is a date; the others do not use that. | OPEN-FRICTION (partly fixed by D-115: `time_column='Date'` now accepts the ISO text; the quality check still lists `high_cardinality` on `Date`) |
| Q3 | missing (validation advice) | `recommend_validation` / `strategy="auto"` chose shuffled stratified folds for daily data with a `Date` column (F1 0.786); forward-in-time folds give 0.661 ± 0.086. Without `time_column` the advisor never looks for a date-like column, even one the audit already identifies. Suggest: when a column is recognized as a date, say that shuffled folds may be optimistic and name `time_column`. | FIXED-BY-W10 (D-115 rule 2: the date column is named in the reasons and a note; by design it does not switch the strategy) |
| Q4 | noise | Under `strategy="time_series"` a caveat still says "keep the folds stratified", which contradicts the chosen strategy. Every run also warns that `roc_auc` was unavailable for 6 classes, although only `f1` and `accuracy` were requested. | FIXED-BY-W10 (D-115 rule 4 and D-116: unrequested metrics are not warned about, the ratio-based imbalance caveat has no "stratified" clause; verified on a 4-class time_series run) |
| Q5 | noise (drift severity) | `detect_drift` returned severity "high" and "collect labels" for all three pairs, including 2019 H1 vs 2019 H2 (ordinary seasonality). The lockdown pair has far larger shifts (PSI PM2.5 0.99 vs 0.28, NO2 0.65 vs 0.08, AQI 1.11 vs 0.36), but nothing in the severity or the recommendation distinguishes it. `City` is the top drifting feature in every pair (PSI 0.60–1.68): the set of reporting cities changes over time, which is composition, not a change in the air. There is no way to compare like with like (same season, or per city). | OPEN-NOISE (out of W11 scope) |
| Q6 | friction | The audit's key issues redact class labels and constant values: "The rarest class sha256:ee6d10be… has 1338 row(s)". The class is the public AQI category "Severe"; hashing it makes the key issue unreadable. Category labels of the target are not cell values about a person. | OPEN-FRICTION (privacy design; out of W11 scope) |
| Q7 | correct | `check_performance` on the labelled 2020 rows: F1 0.797 (0.774–0.819) vs cross-validated 0.773 → "improved", while `prediction_drift` was `major`. The report states that drift alone does not show the model got worse. | CORRECT (no action) |
| Q8 | correct | Rows with a missing target were refused with the reason and the fix ("Drop or fill them deliberately first"), not silently dropped. | CORRECT (no action) |

## Evidence
| Run | macro F1 | note |
|---|---|---|
| shuffled stratified | 0.786 ± 0.006 | chosen by `strategy="auto"` |
| + `AQI` | 0.995 ± 0.003 | deterministic leak, warning only |
| time-ordered on `Date` | 0.661 ± 0.086 | needs `pd.to_datetime` first |

| Drift pair | severity | PSI PM2.5 | PSI NO2 | PSI City |
|---|---|---|---|---|
| 2019 vs 2020 | high | 0.123 | 0.152 | 0.648 |
| lockdown window 2019 vs 2020 | high | 0.991 | 0.646 | 1.683 |
| 2019 H1 vs H2 (seasonal only) | high | 0.280 | 0.083 | 0.602 |

## Re-runs after fixes
| Date | AIDatasetKit commit | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
