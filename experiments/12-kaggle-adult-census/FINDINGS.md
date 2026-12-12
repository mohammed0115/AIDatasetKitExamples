# Experiment 12: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| R1 | missing (proxy) | After `sex` and `race` are removed, the selection-rate gap by sex is still 0.171 (was 0.177). `relationship` is a near-perfect proxy for sex (13,192 of 13,193 "Husband" rows are male; 1,566 of 1,568 "Wife" rows are female). `fairness_report` notes when the sensitive column is an input, but for the blind model it gives no hint that other inputs can carry it. The library rightly infers no sensitive attribute; measuring the association between the named sensitive column and each input (it already has deterministic-mapping and association checks) would not infer anything. | FIXED (bbd9e65) |
| R2 | noise (unreliable gap) | Groups are flagged only by row count (`min_group_rows=30`). In the holdout, "Other" has 90 rows but 10 positives and "Amer-Indian-Eskimo" 97 rows but 12 positives; their TPRs (0.50, 0.58) enter the equal-opportunity gap (0.171) without a flag. TPR needs a minimum count of positives, FPR of negatives. | FIXED-BY-W12 (D-132; W12 re-run: race groups 'Amer-Indian-Eskimo' (12 positives) and 'Other' (10) are marked `few_positives`, named in a caveat and left out of the TPR gap (`rerun_w12_r2.py`)) |
| R3 | missing | `?` is the unknown marker in `workclass` (1,836), `occupation` (1,843) and `native.country` (583). The loader warns about the text `NA`/`n/a`/`null` but not `?`; the quality checks treat `?` as an ordinary category. | FIXED (bbd9e65) |
| R4 | missing | `education` and `education.num` are the same variable (16 levels, one-to-one). No finding reports it; the model gets both. Same theme as 11-A3. | OPEN-MISSING |
| R5 | correct | `fairness_report` names the four-fifths rule as a rule of thumb, says the metrics can conflict when base rates differ, says when the model reads the attribute directly, and counts the 13 holdout rows that are copies of training rows. `evaluate_subgroups` by sex: F1 0.666 (female) vs 0.723 (male) with the counts adding up to the holdout. | CORRECT (no action) |
| R6 | correct | `cross_validate` beat the baseline clearly (F1 0.713 vs 0.000, ROC-AUC 0.928 vs 0.500) and reported the 37 evaluation rows duplicated in training. | CORRECT (no action) |

## Re-runs after fixes
| Date | AIDatasetKit commit | R1 | R2 | R3 | R4 | Notes |
|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | first run |
| 2026-12-10 | bbd9e65 | ✅ | ❌ | ✅ | ❌ | rerun_w10.py. R1: with sex and race removed, fairness_report(sensitive='sex') now lists proxy_columns [relationship, Cramer's V 0.64] and its first caveat says the model can carry the attribute through it (gap 0.171, unchanged: detection, not mitigation). R3: the loader warns about '?' in workclass (1,836), occupation (1,843), native.country (583) and the quality report adds possible_missing_value_markers for the three columns; before: nothing. R2, R4 not in W10 scope |
