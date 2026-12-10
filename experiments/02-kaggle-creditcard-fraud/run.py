import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 02: AIDatasetKit on Credit Card Fraud Detection (Kaggle mlg-ulb, ODbL/DbCL).

Heavy class imbalance (0.17% fraud). Run download.sh first. Data dir: $AIDK_DATA (default ./data).
The full table is 284,807 rows; one logistic-regression cross-validation on it took 228 s and 1.2 GB,
so this script works on a deterministic 50% sample (pandas .sample(frac=0.5, random_state=0)).
"""
import json, time, pandas as pd, aidatasetkit as a

D = os.environ.get("AIDK_DATA", "data")
full = pd.read_csv(f"{D}/creditcard.csv")
f = full.sample(frac=0.5, random_state=0).sort_values("Time").reset_index(drop=True)
out = {"rows_full": len(full), "frauds_full": int(full.Class.sum()), "rows": len(f), "frauds": int(f.Class.sum()),
       "exact_duplicate_rows": int(f.duplicated().sum())}
del full

rec = a.recommend_validation(f, "Class", positive_label=1)
out["recommendation"] = {"strategy": rec.strategy.value, "n_splits": rec.n_splits, "reasons": list(rec.reasons)}

def cv(model, **kw):
    t = time.time()
    r = a.cross_validate(f, target="Class", model=model, positive_label=1,
                         metrics=["f1", "precision", "recall", "roc_auc"], **kw)
    row = {"model": r.model_name, **{k: str(v) for k, v in kw.items()}, "seconds": round(time.time() - t, 1)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4)
        row[s.name + "_baseline"] = None if s.baseline_mean is None else round(s.baseline_mean, 4)
    row["duplicates_across_folds"] = r.leakage.duplicate_rows_total
    row["caveats"] = list(r.guidance.caveats); row["next_steps"] = list(r.guidance.next_steps)
    print({k: v for k, v in row.items() if k not in ("caveats", "next_steps")})
    return row

out["cv"] = [cv("logistic_regression"), cv("logistic_regression", class_weight="balanced"),
             cv("hist_gradient_boosting")]

# Time-ordered split: train on the earliest 60%, choose calibration/threshold on the next 20%, report on the last 20%.
n = len(f); train, val, hold = f.iloc[: int(.6 * n)], f.iloc[int(.6 * n): int(.8 * n)], f.iloc[int(.8 * n):]
t = time.time()
cal = a.calibrate_probabilities(train, target="Class", model="hist_gradient_boosting", positive_label=1, method="isotonic")
before = a.calibration_report(cal.uncalibrated, val, target="Class")
after = a.calibration_report(cal.training, val, target="Class")
costs = {"false_positive": 1, "false_negative": 50}       # a missed fraud costs 50 reviews
sel = a.select_threshold(cal.training, val, target="Class", costs=costs)
ev = a.apply_threshold(sel, cal.training, hold, target="Class")
out["calibration"] = {"train_rows": len(train), "val_rows": len(val), "hold_rows": len(hold),
                      "val_frauds": int(val.Class.sum()), "hold_frauds": int(hold.Class.sum()),
                      "ece_before": round(before.expected_calibration_error, 5), "ece_after": round(after.expected_calibration_error, 5),
                      "brier_before": round(before.brier_score, 6), "brier_after": round(after.brier_score, 6),
                      "brier_reference": round(before.brier_reference, 6),
                      "summary_before": before.guidance.summary, "summary_after": after.guidance.summary,
                      "seconds": round(time.time() - t, 1)}
out["threshold"] = {"costs": costs, "threshold": round(sel.threshold, 5), "bayes_threshold": round(sel.bayes_threshold, 5),
                    "val_cost_per_row": round(sel.cost_per_row, 5), "val_cost_at_half": sel.cost_at_half,
                    "predicts_no_positive": sel.predicts_no_positive, "selection_summary": sel.guidance.summary,
                    "selection_caveats": list(sel.guidance.caveats),
                    "holdout": {"cost_per_row": round(ev.cost_per_row, 5), "precision": ev.precision, "recall": ev.recall,
                                "confusion": ev.confusion if isinstance(ev.confusion, dict) else ev.to_dict()["confusion"],
                                "summary": ev.guidance.summary, "caveats": list(ev.guidance.caveats)}}
print(json.dumps({k: out[k] for k in ("calibration", "threshold")}, indent=1, default=str))
json.dump(out, open("results.json", "w"), indent=2, default=str)
