# AIDatasetKit Examples

Real-world experiments with [AIDatasetKit](https://github.com/mohammed0115/AIDatasetKit) on public datasets: what the library found, what it missed, and what we learned. Each experiment is reproducible and honest about its results.

## Rules
- **No dataset files are committed.** Each experiment has a `download.sh` that fetches the data from its original source under its own licence.
- Each experiment pins the AIDatasetKit commit it ran on.
- Reports state results against a baseline, the leakage checks, and the library's limits, including what it got wrong.

## Experiments
| # | Dataset | Source / licence | Task | Status |
|---|---|---|---|---|
| 01 | Santa 2026: Puzzle Structure Atlas | Kaggle, CC0 | regression: steps above the lower bound; leakage detection | in progress |

## Run an experiment
```bash
cd experiments/01-kaggle-santa-2026
./download.sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

Licence: Apache-2.0 for the code and reports. Datasets keep their own licences.
