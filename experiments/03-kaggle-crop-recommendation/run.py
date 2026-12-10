import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 03: AIDatasetKit on the Crop Recommendation dataset (Kaggle atharvaingle, Apache 2.0).

Multiclass (22 crops, exactly 100 rows each) from 7 soil and weather measurements.
Tests: multiclass metrics, the imbalance advice on a perfectly balanced target, tune and
nested cross-validation on a small grid, and explanation stability.
Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, time, pandas as pd, aidatasetkit as a

D = os.environ.get("AIDK_DATA", "data")
f = pd.read_csv(f"{D}/Crop_recommendation.csv")
counts = f.label.value_counts()
out = {"rows": len(f), "classes": int(f.label.nunique()), "min_class_rows": int(counts.min()), "max_class_rows": int(counts.max())}
rec = a.recommend_validation(f, "label")
out["recommendation"] = {"strategy": rec.strategy.value, "n_splits": rec.n_splits, "reasons": list(rec.reasons)}

def cv(model, **kw):
    t = time.time()
    r = a.cross_validate(f, target="label", model=model, metrics=["f1", "accuracy", "roc_auc"], **kw)
    row = {"model": r.model_name, **{k: str(v) for k, v in kw.items()}, "seconds": round(time.time() - t, 1)}
    for s in r.summaries:
        row[s.name] = None if s.mean is None else round(s.mean, 4)
        row[s.name + "_baseline"] = None if s.baseline_mean is None else round(s.baseline_mean, 4)
    row["warnings"] = list(r.warnings); row["caveats"] = list(r.guidance.caveats); row["next_steps"] = list(r.guidance.next_steps)
    print({k: v for k, v in row.items() if k not in ("warnings", "caveats", "next_steps")})
    return row

out["cv"] = [cv("logistic_regression"), cv("knn"), cv("gaussian_nb"), cv("random_forest"),
             cv("logistic_regression", class_weight="balanced")]

t = time.time()
s = a.tune(f, target="label", model="knn", method="grid")
out["tune_knn_default_space"] = {"seconds": round(time.time() - t, 1), "trials": len(s.trials), "best_params": s.best_params,
                                 "best_f1": round(s.best.mean, 4), "stop": s.stop_reason.value,
                                 "summary": s.guidance.summary, "caveats": list(s.guidance.caveats)}
t = time.time()
n = a.nested_cross_validate(f, target="label", model="knn", outer_splits=5, inner_splits=3)
out["nested_knn"] = {"seconds": round(time.time() - t, 1), "f1": round(n.summary.mean, 4), "std": round(n.summary.std, 4),
                     "stability": [p.to_dict() for p in n.stability], "summary": n.guidance.summary}
t = time.time()
st = a.explanation_stability(f, target="label", model="random_forest", n_splits=5)
out["explanation_stability_rf"] = {"seconds": round(time.time() - t, 1), "mean_rank_correlation": round(st.mean_rank_correlation, 3),
                                   "unstable": st.unstable, "summary": st.guidance.summary}
print(json.dumps({k: out[k] for k in ("tune_knn_default_space", "nested_knn", "explanation_stability_rf")}, indent=1, default=str))
json.dump(out, open("results.json", "w"), indent=2, default=str)
