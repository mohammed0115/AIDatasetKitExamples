# Experiment 13: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| D1 | severity (silent feature loss) | With the defaults, `cross_validate` holds back 11 of 13 inputs (8 high-cardinality, 3 numeric-as-text) and trains on `Origin Country` and `Model Year` only: R² 0.033. The reasons exist inside `result.folds[i].training.review_features` and the preprocessing plan, but `result.guidance` (summary, caveats, next steps) and `result.warnings` (empty) say nothing; the summary only says the model beat the baseline (MAE 117,157 vs 153,712). When most inputs are held back the guidance must say which and why. Same theme as 04-C1 and 11-A5. | FIXED-BY-W10 (D-112; re-run: R² 0.84 against 0.03) |
| D2 | missing | `possible_numeric_stored_as_text` fires only when ~99% of values are plain numbers. Ranges (`1915 - 2055`), footnote suffixes (`250*`) and `-` placeholders are not recognized: `Weight` (33% plain numbers), `Top speed (kph)` (64%), `Performance 0-100 kph (sec)` (70%) and `Fuel Econ (L/100km)` (72%) are reported only as high-cardinality categories. A "mostly numeric with a pattern" hint (range, unit or footnote) would point at the fix. | FIXED-BY-W12 (D-139; W12 re-run (Gate 8): `possible_numeric_with_markup` on Weight (63% ranges), Performance 0-100 (28% ranges), Top speed (26% suffixes)) |
| D3 | missing | The loader's missing-marker warning covers `NA`, `n/a` and `null` but not `-` (49 cells in each fuel-economy column, 16 in `0-100 kph`, 12 in `Weight`) or `?` (see 12-R3). | FIXED-BY-W10 (D-113; re-run: the loader and `possible_missing_value_markers` name `-` in Weight, Torque, Fuel Econ and 0-100 kph) |
| D4 | noise | `Link` is a unique URL per row (7,648 of 7,648) but `is_id_like` is `False`; it is reported only as high-cardinality. `Overview` is free text (2,480 distinct paragraphs) and is also reported as a high-cardinality category. Neither gets a role-specific message. | OPEN-NOISE |
| D5 | missing | 74 `Overview` cells contain mojibake (`coupÃ©`: UTF-8 bytes read as Latin-1 at the source). Nothing reports it; a check for the common `Ã`/`â€` sequences is cheap. | OPEN-MISSING |
| D6 | performance | Run B (`numeric_text_policy="convert"`, `high_cardinality_policy="onehot"`) took 138 s against 8.8 s for the explicitly cleaned table, because every distinct range string becomes a one-hot column (e.g. 1,215 `Weight` strings). No warning about the size of the encoded matrix was given. | OPEN-FRICTION (performance; out of W11 scope) |
| D7 | correct | The deliberate leak (`price_aed_high`, the upper bound of the same price range) was flagged with `extreme_association` and `name_contains_target`, and the run's caveats say the scores may be optimistic. `Sale Country` (always "uae") was excluded as constant. | CORRECT (no action) |

## Re-runs after fixes
| Date | AIDatasetKit commit | D1 | D2 | D3 | D4 | D5 | D6 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
