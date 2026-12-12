# Experiment 14: findings

AIDatasetKit branch `gen2-w13` (Gen II W13), run on 2026-12-12. Data: six USDA-style state production tables
(honey 1,559 rows; milk 37,638; cheese 7,488; egg 6,327; yogurt 149; coffee 71) and `state_lookup.csv` (50 states),
supplied locally and not committed. Status values as in experiments 01-13.

| ID | Kind | Finding | Status |
|---|---|---|---|
| A1 | missing | `Value` is text with thousands separators in all six tables (`"400,000"`, `"3,543,000,000"`). The loader keeps it as text without a warning and the quality report says only `high_cardinality` on `Value`: neither `possible_numeric_stored_as_text` (a plain numeric cast fails on `,`) nor `possible_numeric_with_markup` (which already parsed `1,234` as a plain number, so saw no markup) fired. A user who trusts the report trains on a 1,500-level category. | FIXED (D-156, `5e77a45`: `possible_numeric_with_markup` now counts thousands separators and recommends `thousands=","`) |
| A2 | missing | USDA suppression codes `(D)` (withheld, cheese and yogurt) and `(NA)` (egg) sit in `Value` beside the numbers. They are not in the default missing-value markers, so they count as "other text". | OPEN-MISSING (domain codes; documented in limitations, D-156) |
| A3 | correct | Joining milk (`State_ANSI` float64 because 4 rows have no code) to the lookup (int64) with `apply_join(how="left")` matched every coded row (0 unmatched names) and dropped the 4 null keys by the declared `null_keys="drop"` policy (37,638 -> 37,634 rows). | CORRECT |
| A4 | correct / friction | The monthly milk table mixes month rows with `Period="YEAR"` totals in the same column (egg adds `MARKETING YEAR`). Summing every row per year would double-count; the script filters to month codes. The quality checks do not recognise a total row living in the same column as its parts; that needs domain knowledge. | OPEN-MISSING (no generic rule proposed) |
| A5 | data | The number of states reporting monthly milk varies from 18 to 50 across 1924-2023, so a national sum has level shifts that are coverage, not production. The forecasts use 2003 onwards. `aggregate_by_period(..., sum)` would warn about uneven coverage (D-140); a plain pandas `groupby` does not. | CORRECT (the kit's aggregation warns; the script's pandas sum is the caller's choice) |
| A6 | result | ETS(A,A,A), period 12, horizon 12, 12 origins: national milk MAE 187 M lb against 145 M for seasonal-naive; California 58 M vs 34 M; Wisconsin 14 M vs 23 M; New York 16 M vs 17 M. The guidance prefers seasonal-naive except for Wisconsin, where ETS wins clearly. Honey (annual, ETS(A,A,N), horizon 3): national 13.4 M vs naive 15.2 M, North Dakota 5.4 vs 5.2, California 4.8 vs 4.5; the guidance prefers the naive forecast for all three (no gain beyond noise). | CORRECT (the baselines are what stops an over-confident forecast) |
| A7 | noise | Coffee (71 rows, one state): `possible_id_like` on `Year` and `possible_duplicates_behind_identifier`. A strictly increasing year column in a one-series table looks like an ID to the profiler. | OPEN-NOISE |
| A8 | noise | `constant_column` warnings on `Geo_Level`, `Commodity_ID`, `Domain` in every table: correct but repeated six times; expected for single-commodity extracts. | CORRECT (no action) |

## Re-runs after fixes
| Date | AIDatasetKit commit | A1 | A2 | A4 | A7 | Notes |
|---|---|---|---|---|---|---|
| 2026-12-12 | gen2-w13 before `5e77a45` | ❌ | ❌ | ❌ | ❌ | first run |
| 2026-12-12 | gen2-w13 final | ✅ | ❌ | ❌ | ❌ | A1 fixed by D-156 |
