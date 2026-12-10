import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 13: AIDatasetKit on dirty strings: UAE new-car price list (Kaggle owaiskhan9654, CC0; scraped from DriveArabia).

Every column but one is text: prices as "AED 37,200 - 61,000 (640i)", weights and economy as ranges
("1730 - 1920", "7.6-7.9"), top speeds with a footnote star ("250*"), "-" for unknown, markers such as
"Coming Soon" in the price, and mojibake ("coupÃ©") in the free text. Tests: what the loader and the
quality checks notice, what cross_validate silently holds back, and how far explicit cleaning moves the score.
Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, re, time, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.preprocessing import PreprocessingConfig
from aidatasetkit.profiling import DataProfiler, DataQualityInspector

D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/DriveArabia_All_uae.csv"))
raw = t.frame
cost = raw["Approx Cost"]
lo = pd.to_numeric(cost.str.extract(r"^AED ([\d,]+)")[0].str.replace(",", ""), errors="coerce")
hi = pd.to_numeric(cost.str.extract(r"^AED [\d,]+ - ([\d,]+)")[0].str.replace(",", ""), errors="coerce")
f = raw.assign(price_aed=lo, price_aed_high=hi)
f = f[f.price_aed.notna()].reset_index(drop=True)
NUMERIC_TEXT = ["Weight", "Power (hp)", "Torque (Nm)", "Fuel Econ (L/100km)", "Fuel Econ (km/L)",
                "Performance 0-100 kph (sec)", "Top speed (kph)"]
def parse_share(s):  # share of non-missing cells that are a plain number
    s = s.dropna().astype(str).str.strip(); return round(float(pd.to_numeric(s, errors="coerce").notna().mean()), 4)
out = {"rows_raw": len(raw), "rows_with_price": len(f), "price_markers": cost[lo.isna()].value_counts().to_dict(),
       "load_warnings": list(t.metadata.warnings), "plain_number_share": {c: parse_share(raw[c]) for c in NUMERIC_TEXT},
       "dash_cells": {c: int((raw[c].astype(str).str.strip() == "-").sum()) for c in NUMERIC_TEXT},
       "mojibake_rows_overview": int(raw.Overview.str.contains("Ã", na=False).sum()), "link_unique": bool(raw.Link.is_unique)}
prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="price_aed")
out["quality"] = [(i.severity.value, i.code, i.column, i.message[:200]) for i in q.issues if i.code != "high_cardinality"]
out["high_cardinality_columns"] = [i.column for i in q.issues if i.code == "high_cardinality"]
out["id_like"] = [c.name for c in prof.columns if c.is_id_like] if hasattr(prof, "columns") else None
print(json.dumps(out, indent=1, default=str))

# Explicit cleaning, written out so a reader can audit it.
def num(s):
    s = s.astype(str).str.replace("*", "", regex=False).str.strip()
    parts = s.str.extract(r"^([\d.]+)\s*(?:-\s*([\d.]+))?$").apply(pd.to_numeric, errors="coerce")
    return parts.mean(axis=1)            # midpoint of a range, the value itself otherwise; anything else -> NaN
clean = pd.DataFrame({c: num(f[c]) for c in NUMERIC_TEXT})
gear = f["Gear box"].astype(str).str.extract(r"^(\d+)?\s*([A-Z]+)")
clean = clean.assign(gears=pd.to_numeric(gear[0], errors="coerce"), gear_type=gear[1],
                     year=f["Model Year"], manufacturer=f.Manufacturer, origin=f["Origin Country"],
                     body=f["Body Type"], extra_type=f["Additional Type"], price_aed=f.price_aed)

base_cols = ["Origin Country", "Manufacturer", "Model Year", "Body Type", "Additional Type", "Gear box"] + NUMERIC_TEXT
def cv(label, frame, cfg=None, model="hist_gradient_boosting"):
    t = time.time()
    r = a.cross_validate(frame, target="price_aed", model=model, task="regression", metrics=["mae", "r2"], preprocessing_config=cfg)
    tr = r.folds[0].training
    row = {"run": label, "model": r.model_name, "seconds": round(time.time() - t, 1), "features_in": frame.shape[1] - 1,
           "features_used": len(tr.lineage) if hasattr(tr, "lineage") else None, "held_back": list(tr.review_features),
           "excluded": list(tr.excluded_features), "leakage_signals": [str(s) for s in r.leakage.target_leakage_signals]}
    for s in r.summaries:
        row[s.name] = round(s.mean, 3); row[s.name + "_std"] = round(s.std, 3); row[s.name + "_baseline"] = round(s.baseline_mean, 3)
    row["caveats"] = list(r.guidance.caveats); row["warnings"] = list(r.warnings); row["next_steps"] = list(r.guidance.next_steps)
    print({k: v for k, v in row.items() if k != "caveats"})
    return row

convert = PreprocessingConfig(numeric_text_policy="convert", high_cardinality_policy="onehot")
out["cv"] = [
    cv("A: as loaded, defaults", f[base_cols + ["price_aed"]]),
    cv("B: as loaded, numeric_text=convert + high-cardinality one-hot", f[base_cols + ["price_aed"]], convert),
    cv("C: explicit cleaning", clean),
    cv("D: explicit cleaning + upper price bound (deliberate leak)", clean.assign(price_aed_high=f.price_aed_high)),
]
json.dump(out, open("results.json", "w"), indent=2, default=str)
