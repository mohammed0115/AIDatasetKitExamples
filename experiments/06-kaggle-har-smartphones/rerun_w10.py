import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for H1/H2: does strategy="auto" find `subject` and group by it."""
import json, time, pandas as pd, aidatasetkit as a
D = os.environ.get("AIDK_DATA", "data")
f = pd.concat([pd.read_csv(f"{D}/train.csv"), pd.read_csv(f"{D}/test.csv")], ignore_index=True)
rec = a.recommend_validation(f, "Activity")
out = {"recommendation": {"strategy": rec.strategy.value, "group_column": getattr(rec, "group_column", None), "reasons": list(rec.reasons)}}
t = time.time()
r = a.cross_validate(f, target="Activity", model="logistic_regression", metrics=["f1", "accuracy"])
out["cv_auto"] = {"strategy": r.plan.strategy.value, "group_column": r.plan.group_column, "f1": round(r.summary_for("f1").mean, 4),
                  "f1_std": round(r.summary_for("f1").std, 4), "features_used": r.folds[0].training.feature_count,
                  "subject_is_input": "subject" in r.folds[0].training.input_columns, "seconds": round(time.time() - t, 1),
                  "caveats": list(r.guidance.caveats)}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
