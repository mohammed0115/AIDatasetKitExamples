import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 09: AIDatasetKit drift and missing data on Air Quality Data in India (Kaggle rohanrao, CC0; CPCB data).

city_day.csv: 26 cities, daily 2015-2020, 12 pollutants with heavy missingness, AQI and AQI_Bucket.
Tests: missing target rows, a deterministic leak (AQI_Bucket is a binning of AQI), time-ordered vs shuffled
folds, and drift between 2019 and the 2020 lockdown months (detect_drift, prediction_drift, check_performance).
Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, time, pandas as pd, aidatasetkit as a
from aidatasetkit.profiling import DataProfiler, DataQualityInspector, TaskDetector
from aidatasetkit.training import ModelTrainer

D = os.environ.get("AIDK_DATA", "data")
f = pd.read_csv(f"{D}/city_day.csv")
POLL = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene"]
out = {"rows": len(f), "cities": int(f.City.nunique()), "missing_share": f.isna().mean().round(3).to_dict(),
       "target_missing_rows": int(f.AQI_Bucket.isna().sum())}
prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="AQI_Bucket")
out["quality"] = [(i.severity.value, i.code, i.column, i.message[:180]) for i in q.issues if i.code not in ("possible_outliers", "zero_values")]
print(json.dumps(out, indent=1, default=str))

def run(label, fn):
    t = time.time()
    try:
        r = fn()
    except Exception as e:
        row = {"run": label, "error": f"{type(e).__name__}: {str(e)[:300]}"}; print(row); return row
    row = {"run": label, "model": r.model_name, "strategy": r.plan.strategy.value, "seconds": round(time.time() - t, 1)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4); row[s.name + "_baseline"] = round(s.baseline_mean, 4)
    row["leakage_signals"] = [str(s) for s in r.leakage.target_leakage_signals]; row["caveats"] = list(r.guidance.caveats)
    row["warnings"] = list(r.warnings)
    print({k: v for k, v in row.items() if k not in ("caveats", "warnings")})
    return row

labelled = f[f.AQI_Bucket.notna()].sort_values("Date").reset_index(drop=True)
feats = ["City"] + POLL
m = ["f1", "accuracy"]
out["cv"] = [
    run("missing target rows left in", lambda: a.cross_validate(f[feats + ["AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting", metrics=m)),
    run("labelled rows, pollutants + City, auto folds", lambda: a.cross_validate(labelled[feats + ["AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting", metrics=m)),
    run("same, with AQI kept (deterministic leak)", lambda: a.cross_validate(labelled[feats + ["AQI", "AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting", metrics=m)),
    run("labelled rows, time-ordered folds on Date", lambda: a.cross_validate(labelled[feats + ["Date", "AQI_Bucket"]], target="AQI_Bucket", model="hist_gradient_boosting",
                                                                         strategy="time_series", time_column="Date", metrics=m)),
    run("labelled rows, time-ordered folds on Date (converted with pandas.to_datetime)",
        lambda: a.cross_validate(labelled[feats + ["Date", "AQI_Bucket"]].assign(Date=pd.to_datetime(labelled.Date)), target="AQI_Bucket",
                                 model="hist_gradient_boosting", strategy="time_series", time_column="Date", metrics=m)),
]

# Drift: all of 2019 as reference, 2020 (Jan-Jul, includes the March-May lockdown) as current.
y = f.Date.str[:4]
ref, cur = f[y == "2019"], f[y == "2020"]
lock = f[(f.Date >= "2020-03-25") & (f.Date <= "2020-05-31")]
lock_ref = f[(f.Date >= "2019-03-25") & (f.Date <= "2019-05-31")]
def drift(label, r, c):
    d = a.detect_drift(r, c, exclude=["Date", "AQI_Bucket"])
    row = {"run": label, "ref_rows": len(r), "cur_rows": len(c), "severity": d.severity, "top_features": list(d.top_features),
           "recommendation": d.recommendation, "detail": d.recommendation_detail,
           "features": {x.name: {"level": x.level, "psi": None if x.psi is None else round(x.psi, 3),
                                 "missing_ref": x.reference_missing_rate, "missing_cur": x.current_missing_rate, "test": x.test}
                        for x in d.features}}
    print(label, row["severity"], row["top_features"], row["recommendation"])
    return row
out["drift"] = [drift("2019 vs 2020", ref, cur), drift("Mar 25-May 31: 2019 vs 2020 (lockdown)", lock_ref, lock),
                drift("2019 H1 vs 2019 H2 (same year, seasonal)", ref[ref.Date < "2019-07-01"], ref[ref.Date >= "2019-07-01"])]

# A model trained on 2015-2019 labelled rows, monitored on labelled 2020 rows.
train = labelled[labelled.Date < "2020-01-01"][feats + ["AQI_Bucket"]]
new = labelled[labelled.Date >= "2020-01-01"][feats + ["AQI_Bucket"]]
prof_t = TaskDetector().detect(train["AQI_Bucket"], target_name="AQI_Bucket")
model = ModelTrainer().train(train, target="AQI_Bucket", model="hist_gradient_boosting", target_profile=prof_t)
cv_ref = a.cross_validate(train, target="AQI_Bucket", model="hist_gradient_boosting", metrics=["f1"])
pd_ = a.prediction_drift(model, train.drop(columns="AQI_Bucket").sample(5000, random_state=0), new.drop(columns="AQI_Bucket"))
perf = a.check_performance(model, new, target="AQI_Bucket", baseline=cv_ref, n_resamples=500)
out["monitoring"] = {"train_rows": len(train), "new_rows": len(new), "cv_f1": round(cv_ref.primary.mean, 4),
                     "prediction_drift": [(o.name, o.level) for o in pd_.outputs],
                     "performance": {"decision": perf.decision, "current": round(perf.current, 4), "baseline": round(perf.baseline, 4),
                                     "interval": [round(perf.interval.low, 4), round(perf.interval.high, 4)], "summary": perf.guidance.summary}}
print(json.dumps(out["monitoring"], indent=1, default=str))
json.dump(out, open("results.json", "w"), indent=2, default=str)
