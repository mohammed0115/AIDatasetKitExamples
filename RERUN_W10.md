# Re-run on AIDatasetKit gen2-w10

All 13 experiments were re-run on `gen2-w10` at `790008b`. Experiments 07 and 08 were re-run again
after the group-key fix in the next commit. The data stays local, as before. The `results.json`
in each folder now holds the W10 numbers; the earlier numbers are in git history.

| # | Dataset | Before W10 | After W10 |
|---|---|---|---|
| 13 | UAE car prices | R² 0.03: numeric columns stored as text were held back | R² 0.84: converted at a 95% parse rate (D-112) |
| 11 | Dubai land transactions | 1 leakage warning | 3 leakage **errors**: `meter_sale_price`, `procedure_area`, `log_worth` (D-114) |
| 09 | India air quality | time CV failed on a text date; `AQI` not flagged | ISO text dates parse; `AQI` flagged as determining the target |
| 07 | Mexico COVID | `DATE_DIED` not flagged | `DATE_DIED` flagged as an error-level leak |
| 08 | Hotel bookings | `reservation_status` a warning; 38k "duplicates" | `reservation_status` an error; duplicates weighed against chance (D-117) |
| 06 | HAR smartphones | stratified accuracy 0.985 (the same subject in train and test) | grouped by `subject`: 0.958, an honest new-person score (D-115) |
| 12 | Adult census | `?` read as a category | `?` reported as a missing-value marker in 3 columns (D-113); proxy of a dropped `sex` reported (D-118) |
| 05 | PJM energy | a partial last month kept silently | `partial_last_period:2018-08:coverage=0.066` (D-118) |
| 02, 03, 04, 10 | — | — | wording only: ratio-based imbalance, held-back caveats |
| 01 | Santa 2026 | — | unchanged |

## New finding from this re-run (fixed)

**G-W10-01:** auto strategy took `PATIENT_TYPE` (07, 2 values) and `customer_type` (08, 4 values)
for entity identities. Group folds then held out whole classes, and F1 in 07 fell from 0.61 to
0.22 for no real reason.

Fix:
- a name carrying an attribute token (`type`, `status`, `category`, ...) is never a group key;
- a column with fewer than 10 values is never a group key.

After the fix, 07 is back to F1 0.61, with `DATE_DIED` flagged, and 08 uses stratified folds.

## After the Gate 8 corrections (D-126, gen2-w11)

An independent review found that a perfect statistical split alone was raised as a *certain* leak:
the iris petal measurements were blocked. Since D-126, a statistical signal is an error only with
corroboration.

The real leaks were re-run on gen2-w11:
- **Still errors:** `DATE_DIED` (07), `reservation_status` (08), `AQI` (09), and `meter_sale_price` and `procedure_area` (11).
- **Now warnings:** `log_worth` (11) and `status_days_before_arrival` (08). Both are still flagged and reported.
- **Unchanged:** experiment 13 keeps R² 0.84 to 0.88.
