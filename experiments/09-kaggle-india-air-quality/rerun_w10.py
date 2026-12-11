import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for Q1 (AQI leak = error), Q2 (ISO text Date as time_column), Q3 (Date named under auto), Q4 (stratified caveat)."""
import json, pandas as pd, aidatasetkit as a
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
f = pd.read_csv(f"{D}/city_day.csv")
POLL = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene"]
lab = f[f.AQI_Bucket.notna()].sort_values("Date").reset_index(drop=True)
feats = ["City"] + POLL; m = ["f1", "accuracy"]
q = DataQualityInspector().inspect(lab, profile=DataProfiler().profile(lab), target="AQI_Bucket")
out = {"quality_aqi": [(i.severity.value, i.details.get("signals"), i.details.get("certain_signals")) for i in q.issues
                       if i.code == "possible_target_leakage" and i.column == "AQI"]}
def run(label, fn):
    try: r = fn()
    except Exception as e: row = {"run": label, "error": f"{type(e).__name__}: {str(e)[:300]}"}; print(row); return row
    row = {"run": label, "strategy": r.plan.strategy.value, "f1": round(r.summary_for("f1").mean, 4), "f1_std": round(r.summary_for("f1").std, 4),
           "deterministic_columns": list(r.leakage.deterministic_columns), "validation_notes": list(r.validation_notes),
           "summary": r.guidance.summary, "caveats": list(r.guidance.caveats), "warnings": list(r.warnings)}
    print({k: row[k] for k in ("run", "strategy", "f1", "deterministic_columns", "validation_notes")}); return row
out["cv"] = [
    run("auto folds, with Date column present", lambda: a.cross_validate(lab[feats + ["Date", "AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting", metrics=m)),
    run("with AQI kept", lambda: a.cross_validate(lab[feats + ["AQI", "AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting", metrics=m)),
    run("time_series on Date as published (ISO text)", lambda: a.cross_validate(lab[feats + ["Date", "AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting",
                                                                             strategy="time_series", time_column="Date", metrics=m)),
]
json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
