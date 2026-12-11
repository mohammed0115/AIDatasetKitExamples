# Experiment 01: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: OPEN, IN PROGRESS, FIXED (commit) or WONTFIX (reason).

| ID | Kind | Finding | Status |
|---|---|---|---|
| L1 | bug (leakage miss) | `overhead_ratio` is derived from the solution: \|r\| = 0.951 with the target, and it moves with `verified_steps`. It was **not flagged** as possible target leakage. | FIXED (bbd9e65) |
| L2 | noise (false positive) | 8 legitimate structural columns were flagged as possible target leakage **because their names contain "target"** (`min_target`, `max_target`, `log10_*_target`, `target_span_log10`, `max_target_gcd`). Here "target" is a domain word: the values the puzzle asks for, known before solving. The name signal should drop to info when the statistics do not support leakage. | OPEN (partly addressed in bbd9e65: 2 of the 8 name-only columns are now info; the other 6 stay warnings because their correlation with the target reaches 0.5 (|r| 0.50-0.91), and the finding now cites it) |
| L3 | severity | `steps_per_target` equals `verified_steps / new_targets` exactly, and `verified_steps` is the source of the target. A deterministic derivation should be an **error**, not a warning. | OPEN |
| L4 | correct | `verified_steps` was flagged with the `extreme_association` signal. | OK |
| L5 | correct | `cross_validate` guidance lists the flagged columns and warns that scores may be optimistic. | OK |
| F1 | friction | The `CrossValidationResult` repr is very long and hides the scores. The useful numbers sit behind `summary_for(metric)`. A short `__str__`, or a `scores` table, would help. | OPEN |
| F2 | friction | `permutation_importance` needs a `TrainingResult`, not `(frame, model)` like `cross_validate`. The entry points are inconsistent. | OPEN |
| F3 | docs | The audit notes that readiness thresholds and leakage checks were calibrated on classification and are unverified for regression. This is honest, and it is a gap to close. | OPEN |

## Evidence: leakage inflates the score 7.5×
| Features | Model | MAE (5-fold) | R² |
|---|---|---|---|
| clean | dummy (baseline) | 50.37 ± 2.59 | −0.01 |
| clean | random forest | **5.05** ± 0.46 | 0.983 |
| clean | hist gradient boosting | 5.15 ± 0.30 | 0.981 |
| + 3 solution-derived columns | hist gradient boosting | 0.68 ± 0.05 | 0.9995 ← leaked |

## Evidence: W10 re-run (bbd9e65)
| Column | Before (73bee55) | After (bbd9e65) |
|---|---|---|
| overhead_ratio | not flagged | warning, strong_association |
| target_span_log10, max_target_gcd | warning (name) | info (name only) |
| min_target, max_target, log10_*_target | warning (name) | warning (name + correlation 0.50-0.91) |
| steps_per_target | warning | warning (not an error: derives the source, not the target) |

## Re-runs after fixes
| Date | AIDatasetKit commit | L1 | L2 | L3 | F1 | F2 | F3 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
| 2026-12-10 | bbd9e65 | ✅ | partial | ❌ | ❌ | ❌ | ❌ | rerun_w10.py. L1: overhead_ratio now flagged (strong_association, Spearman 0.94 with the target), before: not flagged. L2: target_span_log10 and max_target_gcd now info (name only); min/max/log10_* target columns stay warnings with supported_by_correlation. L3: steps_per_target = verified_steps / new_targets derives the target's source, not the target (target = verified_steps - bound, max deviation 28 steps), so the new derived-leak test (product/ratio of two inputs = target) does not apply; still a warning |
