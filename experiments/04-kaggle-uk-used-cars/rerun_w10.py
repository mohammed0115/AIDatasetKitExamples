import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for C1: is the held-back `model` column named, and what does the new top_levels policy give."""
import json, time, pandas as pd, aidatasetkit as a
from aidatasetkit.preprocessing import PreprocessingConfig
D = os.environ.get("AIDK_DATA", "data")
BRANDS = ["audi", "bmw", "ford", "hyundi", "merc", "skoda", "toyota", "vauxhall", "vw"]
f = pd.concat([pd.read_csv(f"{D}/{b}.csv").assign(brand=b) for b in BRANDS], ignore_index=True)
def cv(label, cfg=None):
    t = time.time()
    r = a.cross_validate(f, target="price", model="hist_gradient_boosting", task="regression", metrics=["mae", "r2"], preprocessing_config=cfg)
    row = {"run": label, "mae": round(r.summary_for("mae").mean, 1), "r2": round(r.summary_for("r2").mean, 4), "seconds": round(time.time() - t, 1),
           "held_back_features": r.held_back_features, "summary": r.guidance.summary,
           "held_back_caveats": [c for c in r.guidance.caveats if "model" in c and ("held back" in c or "not used" in c or "did not" in c)],
           "warnings": list(r.warnings)}
    print({k: v for k, v in row.items()}); return row
out = {"cv": [cv("hgb, defaults"), cv("hgb, top_levels (new policy)", PreprocessingConfig(high_cardinality_policy="top_levels"))]}
json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
