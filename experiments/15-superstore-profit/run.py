import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 15: AIDatasetKit on the Sample Superstore orders (9,994 rows: ship mode, segment, geography,
category, sales, quantity, discount, profit).

Tests: profit regression across the W13 regressors (linear, sparse linear, SVR, boosting) on the same folds;
segment clustering with k-means against a BIC-chosen Gaussian mixture; Isolation Forest anomalies and which
columns drive them. Profit is heavy-tailed (large losses on deep discounts), which is the point.
Data is supplied locally (not committed). Data dir: $AIDK_DATA (default ./data).
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.anomaly import detect_anomalies
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
from aidatasetkit.training.clustering import ClusteringRunner

D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/SampleSuperstore.csv")); f = t.frame
prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="Profit")
out = {"rows": len(f), "load_warnings": list(t.metadata.warnings),
       "quality": [(i.severity.value, i.code, i.column, i.message[:160]) for i in q.issues],
       "profit": {k: round(float(v), 2) for k, v in f["Profit"].describe().items()},
       "loss_share": round(float((f["Profit"] < 0).mean()), 4)}
features = ["Ship Mode", "Segment", "Region", "Category", "Sub-Category", "Sales", "Quantity", "Discount", "Profit"]
frame = f[features]

def cv(model, params=None):
    t0 = time.time()
    try:
        r = a.cross_validate(frame, target="Profit", model=model, task="regression", metrics=["mae", "r2"], model_params=params)
        row = {"model": r.model_name, "seconds": round(time.time() - t0, 1)}
        for s in r.summaries:
            row[s.name] = round(s.mean, 3); row[s.name + "_std"] = round(s.std, 3); row[s.name + "_baseline"] = round(s.baseline_mean, 3)
        row["warnings"] = list(r.warnings)[:3]
    except Exception as e:
        row = {"model": model, "error": f"{type(e).__name__}: {str(e)[:300]}"}
    print(row); return row

out["regression"] = [cv(m) for m in ["linear_regression", "elastic_net", "lasso", "svr", "random_forest",
                                     "hist_gradient_boosting", "xgboost", "lightgbm", "catboost"]]
# Sales and Discount as the only inputs a store knows before the order; segment-level clustering on them.
seg = f[["Sales", "Quantity", "Discount", "Profit"]]
out["clustering"] = []
for model, params in [("kmeans", {"n_clusters": 4}), ("gaussian_mixture", None)]:
    t0 = time.time()
    try:
        r = ClusteringRunner().run(seg, model=model, model_params=params)
        sizes = pd.Series(r.labels).value_counts().sort_index()
        prof_by = seg.assign(c=r.labels).groupby("c")[["Sales", "Discount", "Profit"]].median().round(2)
        out["clustering"].append({"model": r.model_name, "clusters": r.n_clusters, "sizes": sizes.tolist(),
                                  "medians": prof_by.to_dict(orient="index"), "seconds": round(time.time() - t0, 1),
                                  "evaluation": str(r.evaluation)[:300],
                                  "bic": getattr(r.estimator, "bic_", None) and {int(k): round(v) for k, v in r.estimator.bic_.items()}})
    except Exception as e:
        out["clustering"].append({"model": model, "error": f"{type(e).__name__}: {str(e)[:300]}"})
    print(out["clustering"][-1])
t0 = time.time()
an = detect_anomalies(f[["Sales", "Quantity", "Discount", "Profit", "Postal Code"]], contamination=0.01)
top = an.flagged_frame(f).head(10)
out["anomalies"] = {"method": an.method, "flagged": an.flagged_count, "seconds": round(time.time() - t0, 1),
                    "top_columns": pd.Series([c[0][0] for c in an.contributions.values()]).value_counts().to_dict(),
                    "top10": top[["anomaly_score", "top_columns", "Sub-Category", "Sales", "Discount", "Profit"]].round(3).astype(str).to_dict(orient="records")}
print(out["anomalies"])
json.dump(out, open("results.json", "w"), indent=2, default=str)
