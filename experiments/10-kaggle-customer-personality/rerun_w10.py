import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for K1: duplicates hidden behind the declared ID."""
import json
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
f = load_table(Path(f"{D}/marketing_campaign.csv")).frame
q = DataQualityInspector().inspect(f, profile=DataProfiler().profile(f), id_column="ID")
out = {"copies_except_id": int(f.drop(columns="ID").duplicated().sum()),
       "findings": [(i.severity.value, i.code, i.column, i.message[:250]) for i in q.issues if "duplicate" in i.code]}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
