# Experiment 06: findings

AIDatasetKit commit `73bee55` (Gen II W8), run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| H1 | missing (validation advice) | 30 subjects with ~340 rows each, and `recommend_validation` / `strategy="auto"` chose shuffled stratified folds without mentioning `subject`. Grouped folds give F1 0.957 ± 0.015 (logistic) and 0.935 ± 0.027 (random forest) against 0.986 ± 0.003 and 0.978 ± 0.003 shuffled. An integer column with few distinct values, each repeated hundreds of times, is a candidate group key; the advisor could name it and say that shuffled folds measure "new windows of known people", not "new people". | FIXED-BY-W10 (D-115; re-run: auto chose group folds on `subject`, F1 0.957, the honest new-person score) |
| H2 | missing | `subject` is profiled as numeric, `is_id_like=False`, gets no quality finding, and is used as a model input (562 inputs) in the automatic run. | FIXED-BY-W10 (D-115: the detected group column is not a model input under `auto`; re-run: 561 inputs, not 562) |
| H3 | missing | 21 columns are exact copies of another column (after pandas renames the 42 repeated headers) and 27 pairs have |r| = 1. The multicollinearity check declines above 50 features (its message is honest about it), but exact duplicate columns can be found by hashing each column in linear time and are not reported at all. | OPEN-MISSING |
| H4 | noise | The audit verdict is READY with 1,075 info findings: 561 `negative_values` ("contains 47 negative value(s)") on features documented as scaled to [−1, 1], and 507 `possible_outliers`. The one finding that matters here (multicollinearity not assessed) is lost among them. | FIXED-BY-W12 (D-130; W12 re-run: CLI summary 'Info: possible_outliers on 507 columns, negative_values on 561 columns (each column listed in audit.json)') |
| H5 | friction | The combined table (67.6 MB, 10,299 rows) is refused by the audit for exceeding the 64 MiB default input limit; `--max-input-bytes` fixes it. Same as 02-F5. | FIXED-BY-W12 (D-137; W12 re-run: the refusal names `--max-input-bytes 68000000` and `IngestionLimits(max_source_bytes=68000000)`) |
| H6 | performance | 5-fold logistic regression on 10,299 × 561 took 184–211 s per call, random forest 168–195 s. The whole run took 16 minutes on a shared 4-core laptop. No comparison with bare scikit-learn was made in this run, so this is recorded as an observation. | OPEN-FRICTION (performance; out of W11 scope) |
| H7 | correct | `load_table` refused the published CSV with `DuplicateHeadersError`, listing the repeated names and explaining why it does not rename them. With `group_column="subject"`, `recommend_validation` explained grouped folds correctly ("Rows belong to 30 groups in 'subject'…"). The multicollinearity check said explicitly that it had not run and that silence is not evidence of independence. | CORRECT (no action) |

## Re-runs after fixes
| Date | AIDatasetKit commit | H1 | H2 | H3 | H4 | H5 | H6 | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
