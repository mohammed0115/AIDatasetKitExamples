import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 06: AIDatasetKit on Human Activity Recognition with Smartphones (Kaggle uciml, CC0).

Wide (561 features, 42 duplicated header names, 21 exactly duplicated columns, 207 pairs with |r| > 0.99)
and grouped (30 subjects, ~340 rows each). Does the library see the redundancy, and does it steer
towards subject-grouped validation? Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import csv, collections, json, time, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector

D = os.environ.get("AIDK_DATA", "data")
header = next(csv.reader(open(f"{D}/train.csv")))
out = {"duplicate_header_names": sum(1 for v in collections.Counter(header).values() if v > 1)}
try:
    load_table(Path(f"{D}/train.csv")); out["load_table"] = "accepted"
except Exception as e:
    out["load_table"] = f"{type(e).__name__}: {str(e)[:160]}"

# pandas renames repeated headers to name.1, name.2; the official train/test split is by subject.
f = pd.concat([pd.read_csv(f"{D}/train.csv"), pd.read_csv(f"{D}/test.csv")], ignore_index=True)
X = f.drop(columns=["subject", "Activity"])
c = np.corrcoef(X.to_numpy(), rowvar=False); iu = np.triu_indices_from(c, 1)
out.update({"rows": len(f), "features": X.shape[1], "subjects": int(f.subject.nunique()),
            "exact_duplicate_columns": int(X.T.duplicated().sum()),
            "pairs_abs_r_gt_0_99": int((np.abs(c[iu]) > 0.99).sum()), "pairs_abs_r_eq_1": int((np.abs(c[iu]) > 0.999999).sum())})
del c

t = time.time()
prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="Activity")
out["quality_seconds"] = round(time.time() - t, 1)
out["quality_codes"] = dict(collections.Counter(i.code for i in q.issues))
out["quality_subject"] = [(i.code, i.message) for i in q.issues if i.column == "subject"]
out["subject_profile"] = {"kind": prof.column("subject").detected_kind.value, "id_like": bool(prof.column("subject").is_id_like)}

rec = a.recommend_validation(f, "Activity")
rec_g = a.recommend_validation(f, "Activity", group_column="subject")
out["recommendation"] = {"strategy": rec.strategy.value, "reasons": list(rec.reasons)}
out["recommendation_with_group"] = {"strategy": rec_g.strategy.value, "reasons": list(rec_g.reasons)}
print(json.dumps(out, indent=1, default=str))

def cv(label, frame, model, **kw):
    t = time.time()
    r = a.cross_validate(frame, target="Activity", model=model, metrics=["f1", "accuracy"], **kw)
    row = {"run": label, "model": r.model_name, "strategy": r.plan.strategy.value, "seconds": round(time.time() - t, 1)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4); row[s.name + "_baseline"] = round(s.baseline_mean, 4)
    row["features_used"] = r.folds[0].training.feature_count
    row["caveats"] = list(r.guidance.caveats)
    print({k: v for k, v in row.items() if k != "caveats"})
    return row

with_subject = f                       # subject left in as a feature (what a naive run does)
no_subject = f.drop(columns=["subject"])
out["cv"] = [
    cv("auto strategy, subject kept as a feature", with_subject, "logistic_regression"),
    cv("auto strategy, subject dropped", no_subject, "logistic_regression"),
    cv("group by subject", f, "logistic_regression", strategy="group", group_column="subject"),
    cv("auto strategy, subject dropped", no_subject, "random_forest"),
    cv("group by subject", f, "random_forest", strategy="group", group_column="subject"),
]
json.dump(out, open("results.json", "w"), indent=2, default=str)
