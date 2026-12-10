import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 01: AIDatasetKit on Santa 2026 Puzzle Structure Atlas (CC0). Run download.sh first."""
import json, time, pandas as pd, aidatasetkit as a
atlas = pd.read_csv("data/puzzle_structural_atlas.csv"); bench = pd.read_csv("data/solver_frontier_benchmarks.csv")
m = atlas.merge(bench.drop(columns=["predicted_family", "new_targets", "analytical_lower_bound"]), on="puzzle_id")
drop = ["puzzle_id", "split", "true_family", "design_tier", "difficulty_decile"]
leaky = ["verified_steps", "steps_per_target", "overhead_ratio"]
frames = {"clean": m.drop(columns=drop + leaky), "with_leaky": m.drop(columns=drop)}
out = []
for tag, model in [("clean", "dummy"), ("clean", "random_forest"), ("clean", "hist_gradient_boosting"), ("with_leaky", "hist_gradient_boosting")]:
    t = time.time()
    r = a.cross_validate(frames[tag], target="steps_above_lb", model=model, task="regression", metrics=["mae", "r2"])
    s = r.summary_for("mae"); s2 = r.summary_for("r2")
    row = {"features": tag, "model": r.model_name, "mae_mean": round(s.mean, 3), "mae_std": round(s.std, 3), "r2_mean": round(s2.mean, 4), "seconds": round(time.time() - t, 1)}
    print(row); out.append(row)
json.dump(out, open("results.json", "w"), indent=2)
