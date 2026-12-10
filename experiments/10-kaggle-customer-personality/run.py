import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 10: AIDatasetKit clustering on Customer Personality Analysis (Kaggle imakash3011, CC0).

Customer segmentation (2,240 customers of one retailer, no names). The file is tab-separated under a
.csv name, dates are dd-mm-yyyy, two columns are constant, birth years go back to 1893 and one income
is 666,666. Tests: loading, quality findings, which columns the clusterer really uses, k sweep with the
library's three internal metrics, segment profiles. Run download.sh first. Data dir: $AIDK_DATA.
"""
import json, time, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
from aidatasetkit.segmentation import assign_categorical_segments, profile_segments

D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/marketing_campaign.csv"))
f = t.frame
out = {"delimiter_detected": t.metadata.delimiter, "rows": len(f), "columns": f.shape[1], "load_warnings": list(t.metadata.warnings),
       "dt_customer_dtype": str(f.Dt_Customer.dtype), "dt_customer_example": f.Dt_Customer.iloc[0],
       "year_birth_min": int(f.Year_Birth.min()), "income_max": float(f.Income.max()), "income_missing": int(f.Income.isna().sum()),
       "marital_values": sorted(f.Marital_Status.unique().tolist())}
prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, id_column="ID")
out["quality"] = [(i.severity.value, i.code, i.column) for i in q.issues]
print(json.dumps(out, indent=1, default=str))

# Run A: the whole table as loaded (what a first attempt looks like). Run B: a deliberate feature set.
spend = [c for c in f.columns if c.startswith("Mnt")]
buys = [c for c in f.columns if c.startswith("Num") and "Visits" not in c]
b = f.assign(Age=2014 - f.Year_Birth, Spend=f[spend].sum(axis=1), Purchases=f[buys].sum(axis=1))[
    ["Income", "Age", "Spend", "Purchases", "Recency", "NumWebVisitsMonth", "Kidhome", "Teenhome"]]

def cluster(frame, label, model, **params):
    ai = a.AIDataFacade(task="clustering"); ai.load(frame); ai.check_quality()
    t = time.time()
    r = ai.cluster(model, **params)
    ev = {m.name: (None if m.value is None else round(m.value, 4)) for m in r.evaluation.metrics}
    row = {"run": label, "model": model, **params, "verdict": ai.verdict.value, "n_clusters": r.n_clusters,
           "noise": r.noise_count, "sizes": r.cluster_sizes, "metrics": ev, "seconds": round(time.time() - t, 2)}
    row.update(features_used=r.feature_count, excluded=list(r.excluded_features), held_back=list(r.review_features),
               feature_names=list(r.feature_names))
    print({k: v for k, v in row.items() if k not in ("feature_names",)})
    return row, r

out["runs"] = []
for k in (2, 3, 4, 5, 6):
    out["runs"].append(cluster(f, "A: whole table", "kmeans", n_clusters=k)[0])
for k in (2, 3, 4, 5, 6):
    out["runs"].append(cluster(b, "B: chosen features", "kmeans", n_clusters=k)[0])
row, r4 = cluster(b, "B: chosen features", "kmeans", n_clusters=4)
out["runs"].append(cluster(b, "B: chosen features", "dbscan", eps=0.8)[0])
out["runs"].append(cluster(b, "B: chosen features", "agglomerative", n_clusters=4)[0])

labels = getattr(r4, "labels", None)
if labels is not None:
    # profile_segments wants a SegmentAssignment, so the cluster labels go through assign_categorical_segments first.
    seg = assign_categorical_segments(b.assign(cluster=[f"c{x}" for x in labels]), "cluster")
    out["segments_k4"] = [s.to_dict() for s in profile_segments(seg, value_columns=["Income", "Spend", "Age", "Purchases"])]
    print(json.dumps(out["segments_k4"], default=str)[:3000])
json.dump(out, open("results.json", "w"), indent=2, default=str)
