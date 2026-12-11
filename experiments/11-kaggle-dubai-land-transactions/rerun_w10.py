import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for A1 (product leak), A2 (null text; CLI --na-values in audit_w10.sh), A5 (held-back area named)."""
import json, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import LoadOptions, load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
f = load_table(Path(f"{D}/sales_2023.csv"), options=LoadOptions(na_values=("null",))).frame
f = f[f.actual_worth.notna()].reset_index(drop=True); f["log_worth"] = np.log10(f.actual_worth)
base = ["procedure_name", "property_type", "property_sub_type", "property_usage", "reg_type", "area_name",
        "nearest_landmark", "nearest_metro", "nearest_mall", "rooms"]
num = ["has_parking", "procedure_area", "no_of_parties_role_1", "no_of_parties_role_2", "no_of_parties_role_3"]
en = f[[c + "_en" for c in base] + num + ["log_worth"]]
raw = f[[c + "_en" for c in base] + num + ["meter_sale_price", "actual_worth"]]
q = DataQualityInspector().inspect(raw, profile=DataProfiler().profile(raw), target="actual_worth")
out = {"quality_leaks": [(i.severity.value, i.column, i.details.get("signals"), i.details.get("derived_form")) for i in q.issues if i.code == "possible_target_leakage"]}
def cv(label, frame, target):
    r = a.cross_validate(frame, target=target, model="hist_gradient_boosting", task="regression", metrics=["mae", "r2"])
    row = {"run": label, "mae": round(r.summary_for("mae").mean, 4), "r2": round(r.summary_for("r2").mean, 4),
           "leakage_signals": [str(s) for s in r.leakage.target_leakage_signals], "deterministic_columns": list(r.leakage.deterministic_columns),
           "held_back_features": r.held_back_features, "summary": r.guidance.summary, "caveats": list(r.guidance.caveats)}
    print({k: row[k] for k in ("run", "mae", "r2", "leakage_signals", "deterministic_columns", "held_back_features")}); return row
out["cv"] = [cv("English columns, defaults", en, "log_worth"),
             cv("log price + meter_sale_price (product leak)", en.assign(meter_sale_price=f.meter_sale_price), "log_worth"),
             cv("raw price + meter_sale_price (product leak)", raw, "actual_worth")]
json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
