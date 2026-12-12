"""W12 re-run for 12-R2: fairness groups with few positives are left out of the TPR gap."""
import json, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import aidatasetkit as a
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import TaskDetector
from aidatasetkit.training import ModelTrainer
f = load_table(Path(sys.argv[1]) / "12-kaggle-adult-census" / "data" / "adult.csv").frame
train = f.sample(frac=0.7, random_state=0); hold = f.drop(train.index)
prof = TaskDetector().detect(train["income"], target_name="income", positive_label=">50K")
tr = ModelTrainer().train(train, target="income", model="hist_gradient_boosting", target_profile=prof)
fr = a.fairness_report(tr, hold, target="income", sensitive="race")
print(json.dumps({"groups": [{k: g.to_dict().get(k) for k in ("value", "rows", "positives", "few_positives")} for g in fr.groups],
                  "equal_opportunity_difference": fr.equal_opportunity_difference,
                  "caveats_with_few": [c for c in fr.guidance.caveats if "positive" in c.lower()]}, indent=1, default=str))
