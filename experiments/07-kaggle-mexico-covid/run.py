import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 07: AIDatasetKit on sentinel-coded missing data: COVID-19 patients, Mexico (Kaggle meirnizri, CC0;
Mexican government open data). No names or identifiers.

1,048,575 patients; yes/no answers coded 1/2, and missing coded 97 (not applicable), 98 (unknown) and 99
(not specified); the death date is "9999-99-99" for survivors and dd/mm/yyyy otherwise. Target: died.
Tests: does anything notice the sentinel codes, the date that is the target, and the in-hospital columns
(INTUBED, ICU) that only exist after admission? Run download.sh first. Data dir: $AIDK_DATA.
The full table is above the ~300k-row budget of this machine, so a deterministic sample of 200,000 rows
(pandas .sample(n=200_000, random_state=0)) is used.
"""
import collections, json, time, numpy as np, pandas as pd, aidatasetkit as a
from aidatasetkit.profiling import DataProfiler, DataQualityInspector

D = os.environ.get("AIDK_DATA", "data")
full = pd.read_csv(f"{D}/Covid Data.csv")
f = full.sample(n=200_000, random_state=0).reset_index(drop=True)
out = {"rows_full": len(full), "rows": len(f)}
del full
f["died"] = np.where(f.DATE_DIED == "9999-99-99", "no", "yes")
SENT = [97, 98, 99]
out["sentinel_cells"] = {c: int(f[c].isin(SENT).sum()) for c in f.columns if f[c].dtype != object and f[c].isin(SENT).any() and c != "AGE"}
out["nan_cells"] = int(f.isna().sum().sum()); out["died_share"] = round(float((f.died == "yes").mean()), 4)

prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="died")
out["quality_codes"] = dict(collections.Counter(i.code for i in q.issues))
out["quality"] = [(i.severity.value, i.code, i.column, i.message[:170]) for i in q.issues
                  if i.code not in ("zero_values",)]
out["profile_kinds"] = {c: prof.column(c).detected_kind.value for c in ["INTUBED", "ICU", "PREGNANT", "DATE_DIED", "AGE", "CLASIFFICATION_FINAL"]}
print(json.dumps(out, indent=1, default=str))

def cv(label, frame, model="hist_gradient_boosting", **kw):
    t = time.time()
    r = a.cross_validate(frame, target="died", model=model, positive_label="yes", metrics=["f1", "recall", "precision", "roc_auc"], **kw)
    row = {"run": label, "model": r.model_name, "seconds": round(time.time() - t, 1),
           "leakage_signals": [str(s) for s in r.leakage.target_leakage_signals], "held_back": list(r.folds[0].training.review_features)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4); row[s.name + "_baseline"] = round(s.baseline_mean, 4)
    row["caveats"] = list(r.guidance.caveats); row["next_steps"] = list(r.guidance.next_steps)
    print({k: v for k, v in row.items() if k not in ("caveats", "next_steps")})
    return row

admission = f.drop(columns=["DATE_DIED", "INTUBED", "ICU"])                  # what is known when a patient arrives
with_icu = f.drop(columns=["DATE_DIED"])                                      # + in-hospital outcomes
nan_coded = admission.replace({c: {97: np.nan, 98: np.nan, 99: np.nan} for c in admission.columns if c not in ("AGE", "died")})
out["cv"] = [
    cv("with DATE_DIED (the target's source)", f),
    cv("admission-time columns, codes as published", admission),
    cv("admission-time columns, 97/98/99 -> NaN", nan_coded),
    cv("admission-time columns, logistic regression, codes as published", admission, model="logistic_regression"),
    cv("admission-time columns, logistic regression, 97/98/99 -> NaN", nan_coded, model="logistic_regression"),
    cv("+ INTUBED and ICU (known only after admission)", with_icu),
]
json.dump(out, open("results.json", "w"), indent=2, default=str)
