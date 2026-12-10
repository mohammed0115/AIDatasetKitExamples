import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 04: AIDatasetKit on "100,000 UK Used Car Data set" (Kaggle adityadesai13, CC0).

Regression of a right-skewed price with a 195-level categorical (`model`), nine files with
an inconsistent schema (`tax` vs `tax(£)`), a year typo (2060) and exact duplicates.
Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from aidatasetkit.preprocessing import PreprocessingConfig
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor

D = os.environ.get("AIDK_DATA", "data")
BRANDS = ["audi", "bmw", "ford", "hyundi", "merc", "skoda", "toyota", "vauxhall", "vw"]
# Concatenated as published: hyundi.csv names its tax column "tax(£)", the other eight "tax".
f = pd.concat([pd.read_csv(f"{D}/{b}.csv").assign(brand=b) for b in BRANDS], ignore_index=True)
out = {"rows": len(f), "columns": list(f.columns), "price_skew": round(float(f.price.skew()), 3),
       "model_levels": int(f.model.nunique()), "exact_duplicates": int(f.duplicated().sum()),
       "year_max": int(f.year.max()), "model_values_with_leading_space": float(f.model.str.startswith(" ").mean())}

prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="price")
out["quality"] = [{"severity": i.severity.value, "code": i.code, "column": i.column, "message": i.message}
                  for i in q.issues]
print(json.dumps({k: v for k, v in out.items() if k != "quality"}), *[(i["code"], i["column"]) for i in out["quality"]], sep="\n")

def cv(label, model, **kw):
    t = time.time()
    r = a.cross_validate(f, target="price", model=model, task="regression", metrics=["mae", "rmse", "r2"], **kw)
    row = {"run": label, "model": r.model_name, "seconds": round(time.time() - t, 1)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 3); row[s.name + "_std"] = round(s.std, 3)
        row[s.name + "_baseline"] = None if s.baseline_mean is None else round(s.baseline_mean, 3)
    tr = r.folds[0].training
    row["held_back_features"] = list(tr.review_features); row["excluded_features"] = list(tr.excluded_features)
    row["transformed_feature_count"] = tr.transformed_feature_count
    row["duplicates_across_folds"] = r.leakage.duplicate_rows_total
    row["caveats"] = list(r.guidance.caveats); row["warnings"] = list(r.warnings)
    print({k: v for k, v in row.items() if k not in ("caveats", "warnings")})
    return row

onehot = PreprocessingConfig(high_cardinality_policy="onehot")
log_hgb = TransformedTargetRegressor(HistGradientBoostingRegressor(random_state=0), func=np.log1p, inverse_func=np.expm1)
out["cv"] = [
    cv("ridge, defaults", "ridge_regression"),
    cv("hgb, defaults", "hist_gradient_boosting"),
    cv("hgb, model one-hot", "hist_gradient_boosting", preprocessing_config=onehot),
    cv("own estimator: log-target hgb, model one-hot", log_hgb, preprocessing_config=onehot),
]
json.dump(out, open("results.json", "w"), indent=2, default=str)
