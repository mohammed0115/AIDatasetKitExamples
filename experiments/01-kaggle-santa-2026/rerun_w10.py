import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for findings L1-L3: leakage signals and severities on the joined table. Data dir: $AIDK_DATA (default ./data)."""
import json, pandas as pd, aidatasetkit as a
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
atlas = pd.read_csv(f"{D}/puzzle_structural_atlas.csv"); bench = pd.read_csv(f"{D}/solver_frontier_benchmarks.csv")
m = atlas.merge(bench.drop(columns=["predicted_family", "new_targets", "analytical_lower_bound"]), on="puzzle_id")
f = m.drop(columns=["puzzle_id", "split", "true_family", "design_tier", "difficulty_decile"])
q = DataQualityInspector().inspect(f, profile=DataProfiler().profile(f), target="steps_above_lb")
leaks = [{"severity": i.severity.value, "column": i.column, "signals": i.details.get("signals"),
          "certain": i.details.get("certain_signals"), "name_only": i.details.get("name_only")}
         for i in q.issues if i.code == "possible_target_leakage"]
r = a.cross_validate(f, target="steps_above_lb", model="hist_gradient_boosting", task="regression", metrics=["mae", "r2"])
out = {"leakage_issues": leaks, "cv_mae": round(r.summary_for("mae").mean, 3),
       "cv_leakage_signals": [str(s) for s in r.leakage.target_leakage_signals],
       "cv_deterministic_columns": list(r.leakage.deterministic_columns),
       "summary": r.guidance.summary, "first_caveat": r.guidance.caveats[0] if r.guidance.caveats else None}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
