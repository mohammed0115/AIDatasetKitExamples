# AIDatasetKit Examples

Real-world experiments with [AIDatasetKit](https://github.com/mohammed0115/AIDatasetKit) on public datasets: what the library found, what it missed, and what we learned. Each experiment is reproducible and honest about its results.

## Rules
- **No dataset files are committed.** Each experiment has a `download.sh` that fetches the data from its original source under its own licence.
- Each experiment pins the AIDatasetKit commit it ran on.
- Reports state results against a baseline, the leakage checks, and the library's limits, including what it got wrong.

## Experiments
| # | Dataset | Source / licence | Task | Status |
|---|---|---|---|---|
| 01 | Santa 2026: Puzzle Structure Atlas | Kaggle, CC0 | regression and leakage detection | done — 6 open findings |
| 02 | Credit Card Fraud Detection (finance) | Kaggle, ODbL | extreme imbalance (0.17%), calibration and cost threshold, 50% sample | done — 6 open findings |
| 03 | Crop Recommendation (agriculture) | Kaggle, Apache 2.0 | multiclass (22 crops), tuning, nested CV | done — 3 open findings |
| 04 | 100,000 UK used cars (transport) | Kaggle, CC0 | skewed regression, 195-level category, own sklearn estimator | done — 4 open findings |
| 05 | PJM East hourly load (energy) | Kaggle, CC0 | time series: ETS / SARIMA vs seasonal-naive, rolling backtest | done — 5 open findings |
| 06 | Human Activity Recognition with Smartphones (health) | Kaggle, CC0 | wide (561 features) multiclass, grouped by 30 subjects | done — 6 open findings |
| 07 | COVID-19 patients in Mexico (health) | Kaggle, CC0 | binary classification, 97/98/99 sentinel codes, 200k-row sample | done — 6 open findings |
| 08 | Hotel booking demand (tourism) | Kaggle, CC BY 4.0 | binary classification, post-outcome columns, duplicates, time order | done — 6 open findings |
| 09 | Air Quality Data in India (environment) | Kaggle, CC0 | drift 2019 vs 2020 lockdown, heavy missing data, time-ordered CV | done — 6 open findings |
| 10 | Customer Personality Analysis (retail) | Kaggle, CC0 | clustering / customer segmentation | done — 6 open findings |
| 11 | Dubai Land Department sales 2023 Q1, Arabic + English (MENA real estate) | Kaggle, CC0 | regression, Arabic/cp1256 handling, product leak | done — 5 open findings |
| 12 | Adult Census Income (economics) | Kaggle, CC0 | binary classification, fairness_report and subgroups | done — 4 open findings |
| 13 | UAE new-car price list, DriveArabia (MENA automotive) | Kaggle, CC0 | regression on dirty strings: ranges, units, markers | done — 6 open findings |

All open findings, grouped by theme and ranked by impact: [FINDINGS_INDEX.md](FINDINGS_INDEX.md).

## Run an experiment
```bash
cd experiments/01-kaggle-santa-2026
./download.sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

Licence: Apache-2.0 for the code and reports. Datasets keep their own licences.
