import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for S1 (sentinel codes), S2 (duplicates by chance), S4 (FINAL name), S7 (leak severity/order). Same 200k sample."""
import json, numpy as np, pandas as pd, aidatasetkit as a
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
f = pd.read_csv(f"{D}/Covid Data.csv").sample(n=200_000, random_state=0).reset_index(drop=True)
f["died"] = np.where(f.DATE_DIED == "9999-99-99", "no", "yes")
q = DataQualityInspector().inspect(f, profile=DataProfiler().profile(f), target="died")
sent = [i for i in q.issues if i.code == "possible_sentinel_codes"]
out = {"sentinel_columns": {i.column: i.details.get("codes") for i in sent},
       "leakage": [(i.severity.value, i.column, i.details.get("signals"), i.details.get("name_only")) for i in q.issues if i.code == "possible_target_leakage"],
       "errors": [(i.code, i.column) for i in q.issues if i.severity.value == "error"]}
admission = f.drop(columns=["DATE_DIED", "INTUBED", "ICU"])
r = a.cross_validate(admission, target="died", model="hist_gradient_boosting", positive_label="yes", metrics=["f1", "roc_auc"])
lk = r.leakage
out["cv_admission"] = {"f1": round(r.summary_for("f1").mean, 4), "duplicate_rows_total": lk.duplicate_rows_total,
                       "duplicates_observed": lk.duplicate_rows_observed, "duplicates_expected_by_chance": lk.duplicate_rows_expected_by_chance,
                       "duplicates_expected": lk.duplicates_expected, "caveats": list(r.guidance.caveats), "next_steps": list(r.guidance.next_steps)}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
