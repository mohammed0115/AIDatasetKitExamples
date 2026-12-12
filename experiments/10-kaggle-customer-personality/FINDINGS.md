# Experiment 10: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| K1 | missing (duplicates behind an ID) | 182 rows are exact copies of another row except for `ID` (358 rows involved). `DataQualityInspector().inspect(..., id_column="ID")` and the audit report no duplicates, because the ID makes every row unique. `profile_segments` later shows 48–53 duplicate rows inside each k = 4 segment. When an identifier is declared or detected, the duplicate check should also run without it. Repro: `f = pd.DataFrame({"ID": range(40), "x": [5, 6] * 20, "y": [1.0, 2.0] * 20})`; inspecting `f` with `id_column="ID"` gives no `duplicate_rows`, inspecting `f.drop(columns="ID")` does. | FIXED (bbd9e65) |
| K2 | missing | `Dt_Customer` (`04-09-2012`, day-month-year) is not recognized as a date; it is held back and reported as `high_cardinality` (663 distinct values). Date inference accepts strict ISO only; there is no hint that this looks like a date in another format. | OPEN-MISSING |
| K3 | missing | Implausible category labels are not flagged: `Marital_Status` holds "Alone" (3 rows), "Absurd" (2) and "YOLO" (2); run A one-hot encodes them as clustering features. A rare-level check (levels under ~0.5% of rows) would surface them. | OPEN-MISSING |
| K4 | noise | 22 of the 40 quality findings are `zero_values` (info) on count columns where zero is the normal value (`Kidhome`, `MntFruits`, `AcceptedCmp1`…) and on `ID` itself ("contains 1 zero value"), even though `ID` was declared as the identifier. | OPEN-NOISE |
| K5 | friction | `profile_segments` takes a `SegmentAssignment`, not cluster labels: the labels from `ai.cluster(...)` must be written to a frame and passed through `assign_categorical_segments(frame, "cluster")` first. Passing a DataFrame fails with `AttributeError: 'DataFrame' object has no attribute 'frame'`, not with a type message. | FIXED-BY-W12 (D-136; W12 re-run: `profile_segments(frame, kmeans_labels, value_columns=['Income'])` profiles 4 segments) |
| K6 | friction | The audit hashes constant values in its key issues ("holds the single value sha256:c58cbc1e… in every row") for `Z_CostContact` (always 3) and `Z_Revenue` (always 11). Same theme as 09-Q6. | FIXED-BY-W12 (D-138; W12 re-run: constants shown as 3 and 11 with the opt-in; digests by default) |
| K7 | correct | The tab delimiter was detected from a `.csv` file; the two constant columns were excluded from clustering and `ID` / `Dt_Customer` held back; no `k` was chosen automatically and all three internal metrics were reported unranked; DBSCAN's 730 noise rows were reported, not hidden. | CORRECT (no action) |

## Re-runs after fixes
| Date | AIDatasetKit commit | K1 | K2 | K3 | K4 | K5 | K6 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
| 2026-12-10 | bbd9e65 | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | rerun_w10.py. K1: new warning possible_duplicates_behind_identifier: '182 row(s) (8.1%) repeat an earlier row in every column except the identifier(s) [ID] (358 rows involved)'; before: no duplicate finding |
