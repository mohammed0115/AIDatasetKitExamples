# Experiment 07: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10, on a deterministic 200,000-row sample. Status values: OPEN, IN PROGRESS, FIXED (commit) or WONTFIX (reason).

| ID | Kind | Finding | Status |
|---|---|---|---|
| S1 | missing (sentinel codes) | 97/98/99 mean "not applicable / unknown / not specified" in 14 columns (`INTUBED` 163,162 of 200,000 cells, `ICU` 163,194, `PREGNANT` 100,901). The quality report says there are no missing values and never names the codes. Its only reaction is a set of multicollinearity warnings (`SEX` and `PREGNANT` VIF 59.6, `INTUBED` 599, `ICU` 567) that are the codes' footprint: `PREGNANT == 97` exactly for men, `ICU == 97` exactly for outpatients. A check for a few large values (97/98/99, 999, 9999, −1) that dominate an otherwise small-coded column would name them. Mapping them to missing lifts logistic regression from F1 0.468 to 0.498 (ROC-AUC 0.948 → 0.953). | OPEN |
| S2 | noise (wrong advice) | 133,426 of 200,000 rows (66.7%) repeat an earlier row. The quality check warns, `cross_validate` reports "152,170 evaluation row(s) duplicated in training… The scores may be optimistic", and the first next step is "Remove exact duplicate rows". Here every row is a different patient; with 13 yes/no answers and an age, identical rows are expected. Removing them would discard two-thirds of the patients and change the death rate. Compare the duplicate count with the number expected from the columns' cardinality before calling it leakage. | OPEN |
| S3 | missing (availability) | `INTUBED` and `ICU` are recorded after admission; adding them lifts F1 from 0.529 to 0.610 and ROC-AUC from 0.959 to 0.967, unflagged. The library documents that leakage detection is statistical, so this is expected, but there is no way to declare per column "known at prediction time" (for example in the schema contract) and have `cross_validate` enforce it. | OPEN |
| S4 | noise (right column, wrong reason) | `CLASIFFICATION_FINAL` was flagged as possible leakage only through the name signal `post_outcome_name` (the word "FINAL"). The data supports suspicion for one level, class 2 (350 patients, 100% died), but the finding cites no statistic, and any column called `*_final` would be flagged the same way. | OPEN |
| S5 | friction | The full file (1,048,575 × 22 cells) is refused by the audit at the 10,000,000-cell default (`CellLimitError`). The limit is documented and `--max-cells` exists. Same theme as 02-F5 and 06-H5. | OPEN |
| S7 | severity (ordering) | The audit verdict on the 200,000-row sample lists five `possible_multicollinearity` decisions (the sentinel footprint of S1) and hides the rest behind "... and 3 more, in audit.json"; `possible_target_leakage on DATE_DIED`, a deterministic mapping of the target, is in that hidden tail and is not among the five key issues either. A deterministic leak should sort first. The near-constant key issues also hash the value 2 (`sha256:cbe0b061…`), as in 09-Q6. | OPEN |
| S6 | correct | `DATE_DIED` was flagged with `deterministic_mapping` and `name_contains_target`, and, as high-cardinality text, held back: the run with it scores exactly the same as the run without it. Class imbalance (7.3%) was reported with the ratio. | OK |

## Re-runs after fixes
| Date | AIDatasetKit commit | S1 | S2 | S3 | S4 | S5 | S7 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
