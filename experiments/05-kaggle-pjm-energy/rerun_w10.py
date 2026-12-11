import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for T1: does the default monthly aggregation warn about the partial last month."""
import json, pandas as pd
from aidatasetkit.trends import aggregate_by_period
D = os.environ.get("AIDK_DATA", "data")
h = pd.read_csv(f"{D}/PJME_hourly.csv", parse_dates=["Datetime"]).sort_values("Datetime")
agg = [{"column": "PJME_MW", "fn": "sum", "name": "mwh"}, {"column": "PJME_MW", "fn": "count", "name": "hours"}]
m = aggregate_by_period(h, time_column="Datetime", frequency="month", aggregations=agg, missing_periods="complete")
out = {"warnings": list(m.warnings), "partial_edge_periods": m.metrics.get("partial_edge_periods") if isinstance(m.metrics, dict) else None,
       "last_row": m.frame.tail(1).to_dict("records")}
print(json.dumps(out, indent=1, default=str)); json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
