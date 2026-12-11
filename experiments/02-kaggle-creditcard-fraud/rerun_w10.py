import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for F1 (calibration reading) and F3 (class_weight advice), same 50% sample and splits as run.py."""
import json, pandas as pd, aidatasetkit as a
D = os.environ.get("AIDK_DATA", "data")
f = pd.read_csv(f"{D}/creditcard.csv").sample(frac=0.5, random_state=0).sort_values("Time").reset_index(drop=True)
r = a.cross_validate(f, target="Class", model="logistic_regression", positive_label=1, metrics=["f1", "precision", "recall", "roc_auc"])
out = {"cv_f1": round(r.summary_for("f1").mean, 4), "next_steps": list(r.guidance.next_steps), "caveats": list(r.guidance.caveats),
       "mentions_balanced_first": any("class_weight" in s for s in r.guidance.next_steps[:1]),
       "mentions_threshold": any("threshold" in s for s in r.guidance.next_steps)}
n = len(f); train, val = f.iloc[: int(.6 * n)], f.iloc[int(.6 * n): int(.8 * n)]
cal = a.calibrate_probabilities(train, target="Class", model="hist_gradient_boosting", positive_label=1, method="isotonic")
for tag, model in (("before", cal.uncalibrated), ("after", cal.training)):
    rep = a.calibration_report(model, val, target="Class")
    out[tag] = {"ece": rep.expected_calibration_error, "brier": rep.brier_score, "brier_reference": rep.brier_reference,
                "brier_skill_score": rep.brier_skill_score, "well_calibrated_ece": rep.well_calibrated_ece,
                "summary": rep.guidance.summary}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
