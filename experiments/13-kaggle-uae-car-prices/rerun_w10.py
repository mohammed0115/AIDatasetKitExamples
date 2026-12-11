import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for D1 (silent hold-back), D2 (numeric text), D3 ('-' marker). Same parsing as run.py."""
import json, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.preprocessing import PreprocessingConfig
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/DriveArabia_All_uae.csv")); raw = t.frame
lo = pd.to_numeric(raw["Approx Cost"].str.extract(r"^AED ([\d,]+)")[0].str.replace(",", ""), errors="coerce")
f = raw.assign(price_aed=lo); f = f[f.price_aed.notna()].reset_index(drop=True)
NUMERIC_TEXT = ["Weight", "Power (hp)", "Torque (Nm)", "Fuel Econ (L/100km)", "Fuel Econ (km/L)", "Performance 0-100 kph (sec)", "Top speed (kph)"]
base_cols = ["Origin Country", "Manufacturer", "Model Year", "Body Type", "Additional Type", "Gear box"] + NUMERIC_TEXT
q = DataQualityInspector().inspect(f[base_cols + ["price_aed"]], profile=DataProfiler().profile(f[base_cols + ["price_aed"]]), target="price_aed")
out = {"load_warnings_with_dash": [w for w in t.metadata.warnings if "'-'" in w or " -," in w or "-" in w.split("text")[-1][:20]],
       "marker_findings": [(i.column, i.details.get("markers"), i.details.get("marker_count")) for i in q.issues if i.code == "possible_missing_value_markers"],
       "numeric_text_findings": [(i.column, i.details.get("coerce_ratio"), i.details.get("coercible")) for i in q.issues if i.code == "possible_numeric_stored_as_text"]}
def cv(label, cfg=None):
    r = a.cross_validate(f[base_cols + ["price_aed"]], target="price_aed", model="hist_gradient_boosting", task="regression", metrics=["mae", "r2"], preprocessing_config=cfg)
    row = {"run": label, "mae": round(r.summary_for("mae").mean, 1), "r2": round(r.summary_for("r2").mean, 3),
           "held_back_features": r.held_back_features, "converted_features": list(r.converted_features),
           "summary": r.guidance.summary, "caveats": list(r.guidance.caveats), "next_steps": list(r.guidance.next_steps), "warnings": list(r.warnings)}
    print({k: row[k] for k in ("run", "mae", "r2", "held_back_features", "converted_features", "summary")}); return row
out["cv"] = [cv("A: as loaded, defaults"), cv("A2: as loaded, top_levels", PreprocessingConfig(high_cardinality_policy="top_levels"))]
json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
