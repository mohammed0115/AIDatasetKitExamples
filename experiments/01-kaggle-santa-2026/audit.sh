#!/usr/bin/env bash
# Dataset audit with the three solution-derived columns still present (the leakage test).
set -euo pipefail; cd "$(dirname "$0")"
python - <<'PY'
import pandas as pd
a=pd.read_csv("data/puzzle_structural_atlas.csv"); b=pd.read_csv("data/solver_frontier_benchmarks.csv")
a.merge(b.drop(columns=["predicted_family","new_targets","analytical_lower_bound"]),on="puzzle_id").to_csv("data/scored_joined.csv",index=False)
PY
aidatasetkit audit data/scored_joined.csv --target steps_above_lb --task regression --model random_forest --output out/audit --fail-on never
