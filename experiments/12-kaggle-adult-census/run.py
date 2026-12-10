import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 12: AIDatasetKit fairness checks on Adult Census Income (Kaggle uciml, CC0; UCI 1994 census extract).

Binary income (>50K) with explicit sensitive attributes (sex, race) and no personal identifiers.
Tests: '?' missing markers, the education/education.num duplicate pair, cross-validation vs baseline,
fairness_report and evaluate_subgroups on a holdout, and what happens when sex/race are removed
(proxies such as relationship = Husband/Wife stay). Run download.sh first. Data dir: $AIDK_DATA.
"""
import json, time, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector, TaskDetector
from aidatasetkit.training import ModelTrainer

D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/adult.csv"))
f = t.frame
out = {"rows": len(f), "load_warnings": list(t.metadata.warnings),
       "question_mark_cells": {c: int((f[c] == "?").sum()) for c in f.columns if f[c].dtype != "int64" and (f[c] == "?").any()},
       "positive_share": round(float((f.income == ">50K").mean()), 4),
       "education_pairs": int(f[["education", "education.num"]].drop_duplicates().shape[0]),
       "education_levels": int(f.education.nunique())}
prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="income")
out["quality"] = [(i.severity.value, i.code, i.column, i.message[:160]) for i in q.issues if i.code != "possible_outliers"]
print(json.dumps(out, indent=1, default=str))

def cv(label, frame, model, **kw):
    t = time.time()
    r = a.cross_validate(frame, target="income", model=model, positive_label=">50K", metrics=["f1", "roc_auc", "recall", "precision"], **kw)
    row = {"run": label, "model": r.model_name, "seconds": round(time.time() - t, 1)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4); row[s.name + "_baseline"] = round(s.baseline_mean, 4)
    row["duplicates_across_folds"] = r.leakage.duplicate_rows_total; row["caveats"] = list(r.guidance.caveats)
    print({k: v for k, v in row.items() if k != "caveats"})
    return row

blind = f.drop(columns=["sex", "race"])
out["cv"] = [cv("all columns", f, "logistic_regression"), cv("all columns", f, "hist_gradient_boosting"),
             cv("sex and race removed", blind, "hist_gradient_boosting")]

# Holdout fairness: deterministic 70/30 split.
train = f.sample(frac=0.7, random_state=0); hold = f.drop(train.index)
prof_t = TaskDetector().detect(train["income"], target_name="income", positive_label=">50K")

def fair(label, cols_drop):
    tr = ModelTrainer().train(train.drop(columns=cols_drop), target="income", model="hist_gradient_boosting", target_profile=prof_t)
    res = {"run": label}
    for s in ("sex", "race"):
        fr = a.fairness_report(tr, hold, target="income", sensitive=s)
        res[s] = {"sensitive_is_model_input": fr.sensitive_is_model_input,
                  "demographic_parity_difference": round(fr.demographic_parity_difference, 4),
                  "demographic_parity_ratio": round(fr.demographic_parity_ratio, 4),
                  "equal_opportunity_difference": round(fr.equal_opportunity_difference, 4),
                  "equalized_odds_difference": round(fr.equalized_odds_difference, 4),
                  "groups": [g.to_dict() if hasattr(g, "to_dict") else str(g) for g in fr.groups],
                  "summary": fr.guidance.summary, "caveats": list(fr.guidance.caveats)}
    sub = a.evaluate_subgroups(tr, hold, target="income", by="sex")   # extra columns are ignored by the model
    res["subgroups_by_sex"] = {"summary": sub.guidance.summary,
                               "groups": [{"value": g.value, "rows": g.n_rows, "f1": round(g.metrics["f1"], 4),
                                           "recall": round(g.metrics["recall"], 4)} for g in sub.groups]}
    print(label, {s: {k: res[s][k] for k in ("demographic_parity_difference", "equal_opportunity_difference")} for s in ("sex", "race")})
    return res

out["fairness"] = [fair("all columns", []), fair("sex and race removed", ["sex", "race"])]
json.dump(out, open("results.json", "w"), indent=2, default=str)
