import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for M1: imbalance advice on 22 balanced classes."""
import json, pandas as pd, aidatasetkit as a
D = os.environ.get("AIDK_DATA", "data")
f = pd.read_csv(f"{D}/Crop_recommendation.csv")
rec = a.recommend_validation(f, "label")
r = a.cross_validate(f, target="label", model="logistic_regression", metrics=["f1", "accuracy"])
text = " ".join([*rec.reasons, *r.guidance.caveats, *r.guidance.next_steps])
out = {"reasons": list(rec.reasons), "caveats": list(r.guidance.caveats), "next_steps": list(r.guidance.next_steps),
       "imbalance_advice": ("class_weight" in text) or ("Minority class below" in text), "f1": round(r.summary_for("f1").mean, 4)}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
