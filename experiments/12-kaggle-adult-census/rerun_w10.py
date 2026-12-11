import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for R1 (proxy of a dropped sensitive attribute) and R3 ('?' marker). Same 70/30 split as run.py."""
import json, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector, TaskDetector
from aidatasetkit.training import ModelTrainer
D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/adult.csv")); f = t.frame
q = DataQualityInspector().inspect(f, profile=DataProfiler().profile(f), target="income")
out = {"load_warnings_with_question_mark": [w for w in t.metadata.warnings if "?" in w],
       "marker_findings": [(i.column, i.details.get("markers"), i.details.get("marker_count")) for i in q.issues if i.code == "possible_missing_value_markers"]}
train = f.sample(frac=0.7, random_state=0); hold = f.drop(train.index)
prof = TaskDetector().detect(train["income"], target_name="income", positive_label=">50K")
tr = ModelTrainer().train(train.drop(columns=["sex", "race"]), target="income", model="hist_gradient_boosting", target_profile=prof)
for s in ("sex", "race"):
    fr = a.fairness_report(tr, hold, target="income", sensitive=s)
    out[s] = {"demographic_parity_difference": round(fr.demographic_parity_difference, 4), "proxy_columns": [list(p) for p in fr.proxy_columns],
              "first_caveat": fr.guidance.caveats[0], "first_step": fr.guidance.next_steps[0]}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
