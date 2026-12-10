# Experiment 08: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: OPEN, IN PROGRESS, FIXED (commit) or WONTFIX (reason).

| ID | Kind | Finding | Status |
|---|---|---|---|
| B1 | bug (leakage miss) | `status_days_before_arrival` (arrival date − `reservation_status_date`, a one-line feature) added to the booking-time columns lifts F1 from 0.756 to 0.9995 and ROC-AUC to 1.000, and neither the quality checks nor `cross_validate` flag it (0 leakage signals). The published `reservation_status_date` was not flagged either; it was harmless only because it was held back as 926-level text. A single numeric column that separates the target almost perfectly should be flagged whatever its name. | OPEN |
| B2 | missing (validation advice) | Arrival dates span July 2015 – August 2017, and time-ordered folds give F1 0.668 ± 0.036 against 0.756 ± 0.004 shuffled. The automatic strategy chose shuffled folds; a date split over `*_year`, `*_month` (month names) and `*_day_of_month` columns is not recognized as a date. Same theme as 09-Q3. | OPEN |
| B3 | missing (advice cannot discriminate) | The duplicate caveat and next step ("Remove exact duplicate rows…") are word for word the same as in 07-S2, but the effect is opposite: here deduplication drops F1 from 0.756 to 0.596, so the warning matters; there it would delete distinct patients. The library reports the count only; the score with duplicates removed (or grouped) is the number that tells the two cases apart, and it is not offered. | OPEN |
| B4 | severity | `reservation_status` is a deterministic mapping of the target (Canceled/No-Show → 1, Check-Out → 0) and F1 is 1.000 with it, yet it is a warning; the run is reported like any other with "the scores may be optimistic". Same as 01-L3 and 09-Q1. | OPEN |
| B5 | severity (silent feature loss) | `country` (178 levels), `agent` and `company` (numbers mixed with the text `NULL`) and `children` (numbers mixed with `NA`) were held back in every `cross_validate` run without a caveat. Same theme as 04-C1 and 13-D1. | OPEN |
| B6 | missing (availability) | `assigned_room_type` is known only at check-in: bookings whose room was changed were cancelled 5.4% of the time against 41.6% otherwise. Not flagged (the run without `reservation_status` keeps it). Same as 07-S3. | OPEN |
| B7 | correct | `load_table` warned for each column holding `NULL`/`NA` text, with counts and the exact fix (`LoadOptions(na_values=...)`). `reservation_status` was flagged with `deterministic_mapping`. With time-ordered folds the caveat explained what early folds and the last period do not cover. | OK |

## Re-runs after fixes
| Date | AIDatasetKit commit | B1 | B2 | B3 | B4 | B5 | B6 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
