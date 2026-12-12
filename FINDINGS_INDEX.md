# Findings index

All 69 OPEN findings from the 13 experiments in this repository, against AIDatasetKit `73bee55`. IDs are `<experiment>-<finding>`; the evidence is in each experiment's `FINDINGS.md`. Findings are grouped by theme and ranked by impact inside each theme (the first rows change results the most). Findings marked OK in the experiment files (things the library did right) are not listed here.

## Reconciliation against gen2-w12 (2026-12-12)

AIDatasetKit Gen II W12 (D-127..D-143, with the Gate 8 corrections) closes 21 of the 41 findings still open after W10; each `FINDINGS.md` row carries `FIXED-BY-W12` with the decision and the real-data evidence. The re-run used `experiments/rerun_w12.py` (one check per finding) and `experiments/rerun_w12_r2.py`, plus each experiment's `run.py` for 01, 03, 05, 06, 09, 10, 12 and 13 (`results.json`).

| Status | Count | IDs |
|---|---|---|
| FIXED-BY-W12 | 21 | 01-L2, 01-F1, 01-F2, 01-F3, 02-F5, 03-M3, 04-C2, 05-T3, 05-T5, 06-H4, 06-H5, 07-S3, 07-S5, 08-B6, 09-Q2, 09-Q5, 09-Q6, 10-K5, 10-K6, 12-R2, 13-D2 |
| Still OPEN (out of W12 scope) | 4 | 05-T2 (sub-daily forecasting), 02-F4 (a scikit-learn behaviour), 06-H6 and 13-D6 (performance) |

## Reconciliation against gen2-w10 (2026-12-11)

Every finding was checked against the W10 decisions (D-112..D-118) and the W10 re-run (`RERUN_W10.md`, each `results.json`). The status column of each `FINDINGS.md` now carries one of the statuses below, with the decision and the evidence. Rows that only record correct behaviour are `CORRECT (no action)`. Of the 69 findings listed below as OPEN against `73bee55`, 41 are still open; the theme tables below are kept as the original ranking.

| Status | Count | IDs |
|---|---|---|
| OPEN-BUG | 1 | 08-B1 |
| OPEN-MISSING | 18 | 02-F2, 02-F4, 03-M2, 04-C2, 04-C3, 04-C4, 05-T2, 05-T3, 06-H3, 07-S3, 08-B6, 10-K2, 10-K3, 11-A3, 11-A4, 12-R4, 13-D2, 13-D5 |
| OPEN-NOISE | 9 | 01-L2, 02-F8, 03-M3, 05-T4, 06-H4, 09-Q5, 10-K4, 12-R2, 13-D4 |
| OPEN-FRICTION | 12 | 01-F1, 01-F2, 02-F5, 05-T5, 06-H5, 06-H6, 07-S5, 09-Q2, 09-Q6, 10-K5, 10-K6, 13-D6 |
| OPEN-DOCS | 1 | 01-F3 |
| FIXED-BY-W10 | 21 | 02-F1, 02-F3, 04-C1, 06-H1, 06-H2, 07-S1, 07-S2, 07-S4, 07-S7, 08-B2, 08-B3, 08-B4, 08-B5, 09-Q1, 09-Q3, 09-Q4, 11-A1, 11-A2, 11-A5, 13-D1, 13-D3 |
| FIXED | 6 | 01-L1, 03-M1, 05-T1, 10-K1, 12-R1, 12-R3 |
| WONTFIX | 1 | 01-L3 |
| CORRECT | 22 | 01-L4, 01-L5, 02-F6, 02-F7, 03-M4, 03-M5, 03-M6, 04-C5, 04-C6, 05-T6, 05-T7, 06-H7, 07-S6, 08-B7, 09-Q7, 09-Q8, 10-K7, 11-A6, 11-A7, 12-R5, 12-R6, 13-D7 |
| **Total** | 91 | |

## Top 10 across all experiments
| Rank | ID | Theme | Finding | Measured effect |
|---|---|---|---|---|
| 1 | 13-D1, 04-C1, 11-A5 | API friction | `cross_validate` holds back high-cardinality and numeric-as-text columns silently: no caveat, no warning. | UAE cars: 11 of 13 inputs dropped, R² 0.033 vs 0.880; UK cars MAE 1,655 → 1,432 |
| 2 | 11-A1, 08-B1, 01-L1 | leakage | Derived leaks are missed: price per m² × area = price; days between the status date and arrival; a ratio derived from the solution. | Dubai MAE 0.0669 → 0.0114; hotels F1 0.756 → 0.9995, unflagged |
| 3 | 06-H1, 09-Q3, 08-B2 | validation | The automatic strategy shuffles grouped (30 subjects) and dated data without mentioning the group or date column. | HAR F1 0.986 vs 0.957 by subject; air quality 0.786 vs 0.661, hotels 0.756 vs 0.668 forward in time |
| 4 | 07-S1, 12-R3, 13-D3, 11-A2 | missing data | Sentinel and text missing markers (97/98/99, `?`, `-`, `null`) are not recognized; the CLI cannot declare them. | COVID: "no missing values" for 82% coded cells; Dubai audit BLOCKED |
| 5 | 02-F1 | imbalance | `calibration_report` says "well calibrated" and "Brier 0.001 against 0.001" for a model 42% worse than the base rate. | Brier 0.001489 vs 0.001052 |
| 6 | 05-T1 | time series | `aggregate_by_period` keeps a partial last period (49 of 744 hours) with no warning. | Forecast MASE 0.979 → 1.519 |
| 7 | 07-S2, 08-B3 | leakage | The duplicate advice cannot tell distinct records with equal values from real copies: the same words where deletion is wrong (COVID) and where it matters (hotels). | COVID: 66.7% of patients would be removed; hotels F1 0.756 → 0.596 deduplicated |
| 8 | 02-F3, 03-M1 | imbalance | The `class_weight="balanced"` advice fires on balanced data and, on extreme imbalance, destroys precision. | Fraud F1 0.691 → 0.107 |
| 9 | 12-R1 | fairness | A proxy for the sensitive attribute (`relationship` for sex) is not detected when the attribute is dropped. | Sex gap 0.177 → 0.171 only |
| 10 | 01-L3, 09-Q1, 08-B4, 07-S7 | leakage | A target that is an exact function of one column is a warning, not an error, and the audit verdict can list it after multicollinearity items. | Air quality F1 0.786 → 0.995; hotels F1 1.000 |

## Leakage
| Rank | ID | Finding |
|---|---|---|
| 1 | 11-A1 | `meter_sale_price × procedure_area = actual_worth`; not flagged; MAE 0.0669 → 0.0114 on log price. |
| 2 | 08-B1 | Days between `reservation_status_date` and arrival lift F1 0.756 → 0.9995; not flagged. |
| 3 | 01-L1 | `overhead_ratio` is derived from the solution (\|r\| 0.951 with the target); not flagged. |
| 4 | 01-L3 | An exact derivation of the target's source is a warning, not an error. |
| 5 | 09-Q1, 08-B4 | `reservation_status` (F1 1.000) and `AQI → AQI_Bucket` deterministic mappings raised only as warnings; air quality F1 0.786 → 0.995. |
| 6 | 07-S7 | The audit verdict lists five multicollinearity decisions before the deterministic `DATE_DIED` leak, which ends up in "... and 3 more". |
| 7 | 07-S3, 08-B6 | No way to declare a column "known only after prediction time"; `INTUBED`/`ICU` lift F1 0.529 → 0.610 unflagged; `assigned_room_type` (known at check-in) likewise. |
| 8 | 07-S2, 08-B3 | Same duplicate advice for distinct patients with equal answers (deletion wrong) and for hotel duplicates (deletion lowers F1 0.756 → 0.596); no deduplicated score offered. |
| 9 | 01-L2 | 8 legitimate columns flagged because their names contain "target". |
| 10 | 07-S4 | `CLASIFFICATION_FINAL` flagged only because of the word "FINAL"; no statistic cited. |
| 11 | 10-K1 | 182 duplicate customers hidden behind a unique `ID`; not reported. |

## Validation strategy and grouped data
| Rank | ID | Finding |
|---|---|---|
| 1 | 06-H1 | Shuffled folds chosen for 30 subjects; grouped F1 0.957 vs 0.986 (logistic), 0.935 vs 0.978 (random forest). |
| 2 | 09-Q3 | Shuffled folds chosen for daily data with a `Date` column; forward-in-time F1 0.661 vs 0.786. |
| 3 | 08-B2 | A date split over year / month-name / day columns is not recognized; forward-in-time F1 0.668 vs 0.756. |
| 4 | 06-H2 | `subject` is not recognized as an identifier and is used as a model input. |
| 5 | 09-Q4 | A "keep the folds stratified" caveat under `strategy="time_series"`; ROC-AUC warning for metrics not requested. |

## Imbalance, metrics and calibration
| Rank | ID | Finding |
|---|---|---|
| 1 | 02-F1 | `calibration_report` rounding hides a model worse than the base rate; absolute ECE threshold meaningless at 0.17% prevalence. |
| 2 | 02-F3 | `class_weight="balanced"` advice cuts F1 0.691 → 0.107 at the default threshold; `select_threshold` not mentioned. |
| 3 | 03-M1 | Imbalance advice fires on 22 perfectly balanced classes. |
| 4 | 02-F2 | No precision–recall metric (average precision) for rare positives. |
| 5 | 03-M2 | No multiclass ROC-AUC (one-vs-rest macro). |
| 6 | 02-F4 | The fold-variance caveat looks only at the primary metric; ROC-AUC spread and the gap to a linear model are not mentioned. |

## Time series and dates
| Rank | ID | Finding |
|---|---|---|
| 1 | 05-T1 | Partial last period kept silently; MASE 0.979 → 1.519. |
| 2 | 05-T3 | No completeness check inside a period (missing and doubled DST hours absorbed by `sum`). |
| 3 | 05-T2 | No sub-daily frequency; series over 100,000 rows refused. |
| 4 | 09-Q2 | `Date` recognized as ISO by the audit but refused as `time_column` and listed as high-cardinality. |
| 5 | 10-K2, 11-A4 | Day-month-year dates (`04-09-2012`) not recognized. |
| 6 | 05-T5 | ISO datetimes with a space separator not recognized. |
| 7 | 05-T4 | A statsmodels `FutureWarning` caused by the library is reported as a model-fit caveat. |
| 8 | 09-Q5 | `detect_drift` severity "high" for ordinary seasonality, the same as for the lockdown shift. |

## Missing data and placeholder values
| Rank | ID | Finding |
|---|---|---|
| 1 | 07-S1 | Sentinel codes 97/98/99 not recognized; "no missing values"; only multicollinearity side effects reported. |
| 2 | 11-A2 | `null` text blocks the regression audit; the CLI has no `--na-values`. |
| 3 | 12-R3 | `?` not recognized as a missing marker. |
| 4 | 13-D3 | `-` not recognized as a missing marker. |
| 5 | 04-C3 | Complementary missingness (`tax` / `tax(£)`, the same variable from different files) not detected. |

## Data types, cardinality and preprocessing
| Rank | ID | Finding |
|---|---|---|
| 1 | 13-D1 | 11 of 13 inputs held back silently by default; R² 0.033. |
| 2 | 04-C1 | 195-level `model` held back silently; MAE 1,655 vs 1,432 with it one-hot encoded. |
| 3 | 11-A5, 08-B5 | 131-level `area_name_en` and 178-level `country` held back silently; `agent`/`children` held back because of `NULL`/`NA` text. |
| 4 | 13-D2 | Numeric-as-text detection misses ranges, footnote marks and placeholders. |
| 5 | 04-C2 | Only "hold back" or one-hot for many-level categories; no target/frequency/hashing encoding. |
| 6 | 13-D6 | `convert` + `onehot` turns range strings into thousands of columns (138 s vs 8.8 s) without warning. |
| 7 | 13-D4 | A unique URL column and a free-text column are treated as categories. |

## Redundant and implausible values
| Rank | ID | Finding |
|---|---|---|
| 1 | 12-R1 | Proxy for a sensitive attribute not detected (fairness). |
| 2 | 06-H3 | 21 exact duplicate columns not reported (multicollinearity check declined above 50 features). |
| 3 | 11-A3, 12-R4 | One-to-one categorical pairs (Arabic/English labels, `education`/`education.num`) not reported. |
| 4 | 12-R2 | Fairness gaps computed on groups with 10–12 positives are not marked unreliable. |
| 5 | 04-C4 | Year 2060 not singled out from ordinary old cars. |
| 6 | 10-K3 | Implausible levels ("YOLO", "Absurd") not flagged. |

## Arabic text and encoding
| Rank | ID | Finding |
|---|---|---|
| 1 | 11-A3 | Arabic and English label columns that are one-to-one copies are not detected (Arabic text itself was loaded, profiled and modelled correctly: identical scores). |
| 2 | 13-D5 | Mojibake (`coupÃ©`) in 74 cells not reported. |

## Report noise
| Rank | ID | Finding |
|---|---|---|
| 1 | 06-H4 | 1,075 info findings, 561 of them "negative values" on features scaled to [−1, 1]. |
| 2 | 03-M3 | Tukey outliers on mixtures of 22 class regimes. |
| 3 | 10-K4 | `zero_values` on count columns and on the declared ID. |
| 4 | 09-Q6, 10-K6 | Class labels and constant values hashed in the key issues, making them unreadable. |
| 5 | 02-F8 | The target itself reported as a near-constant column, beside the imbalance finding. |

## Performance and limits
| Rank | ID | Finding |
|---|---|---|
| 1 | 02-F5, 06-H5, 07-S5 | Default input limits (64 MiB, 10,000,000 cells) refuse ordinary Kaggle tables (151 MB, 67.6 MB, 1 M × 22). |
| 2 | 06-H6 | 5-fold CV on 10,299 × 561 takes about 3 minutes per call. |

## API friction
| Rank | ID | Finding |
|---|---|---|
| 1 | 10-K5 | `profile_segments` needs a `SegmentAssignment`, not cluster labels. |
| 2 | 01-F2 | `permutation_importance` takes a `TrainingResult`, unlike `cross_validate`. |
| 3 | 01-F1 | The `CrossValidationResult` repr hides the scores. |

## Docs
| Rank | ID | Finding |
|---|---|---|
| 1 | 01-F3 | Readiness thresholds and leakage checks are unverified for regression. |

## Re-run on gen2-w10

See [RERUN_W10.md](RERUN_W10.md). The re-run found one new defect, G-W10-01 (an attribute such as `customer_type` was taken as a group key), and it is fixed on gen2-w10.
