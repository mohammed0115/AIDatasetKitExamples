import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 14: AIDatasetKit on USDA-style state production tables (honey, milk, cheese, egg, yogurt, coffee).

Each table is one row per state x year (x month for most): `Value` is text with thousands separators
("400,000"), `Period` mixes month codes with "YEAR" and "MARKETING YEAR" totals in the same column, and the
state is a numeric ANSI code joined to `state_lookup.csv`. Tests: what the loader and the quality checks say
about the text numbers, whether the join reports unmatched keys, and whether ETS beats the naive baselines on
national monthly milk, per-state monthly milk and annual honey.
Data is supplied locally (not committed). Data dir: $AIDK_DATA (default ./data).
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
from aidatasetkit.transform import apply_join, join_tables_operation

D = os.environ.get("AIDK_DATA", "data")
MONTHS = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}
out = {"tables": {}}
tables = {}
for name in ["honey", "milk", "cheese", "egg", "yogurt", "coffee"]:
    t = load_table(Path(f"{D}/{name}_production.csv")); f = t.frame
    q = DataQualityInspector().inspect(f, profile=DataProfiler().profile(f))
    value = pd.to_numeric(f["Value"].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")
    out["tables"][name] = {
        "rows": len(f), "value_dtype": str(f["Value"].dtype), "load_warnings": list(t.metadata.warnings),
        "value_unparsed": f["Value"][value.isna()].astype(str).value_counts().head(5).to_dict(),
        "state_dtype": str(f["State_ANSI"].dtype), "state_missing": int(f["State_ANSI"].isna().sum()),
        "periods": sorted(f["Period"].astype(str).unique().tolist()) if "Period" in f else None,
        "quality": [(i.severity.value, i.code, i.column) for i in q.issues],
    }
    tables[name] = f.assign(value=value)
lookup = load_table(Path(f"{D}/state_lookup.csv")).frame

# Join milk to the state names: the key is float in milk (it has missing codes) and int in the lookup.
t0 = time.time()
try:
    j = apply_join(tables["milk"], lookup, join_tables_operation(left_on=["State_ANSI"], right_on=["State_ANSI"], how="left"))
    out["join_milk"] = {"rows_in": j.left_row_count, "rows_out": j.output_row_count,
                        "unmatched_state_name": int(j.frame["State"].isna().sum()), "warnings": [str(w) for w in getattr(j, "warnings", ())],
                        "seconds": round(time.time() - t0, 2)}
    milk = j.frame
except Exception as e:  # recorded, not hidden
    out["join_milk"] = {"error": f"{type(e).__name__}: {e}"}
    milk = tables["milk"].merge(lookup, on="State_ANSI", how="left")

def monthly(frame):
    m = frame[frame["Period"].isin(MONTHS)].copy()
    m["time"] = pd.to_datetime(dict(year=m["Year"], month=m["Period"].map(MONTHS), day=1))
    return m

def forecast(label, series, period, frequency, horizon):
    t = time.time()
    row = {"run": label, "observations": len(series), "first": str(series["time"].iloc[0]), "last": str(series["time"].iloc[-1])}
    try:
        r = a.fit_forecast(series, value_column="value", time_column="time", model=a.ETS(trend="add", seasonal="add" if period else None),
                           horizon=horizon, seasonal_period=period, frequency=frequency)
        ev = r.evaluation
        row.update(seconds=round(time.time() - t, 2), converged=r.converged, warnings=list(r.fit_warnings)[:3],
                   evaluation=None if ev is None else ev.to_dict().get("summary", ev.to_dict()) , note=r.evaluation_note,
                   guidance=list(getattr(r.guidance, "next_steps", ()) or ()) [:3],
                   forecast_first=float(r.forecast["forecast"].iloc[0]))
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {str(e)[:300]}"
    print({k: v for k, v in row.items() if k != "evaluation"})
    return row

mm = monthly(milk)
national = mm.groupby("time", as_index=False)["value"].sum().sort_values("time")
full = pd.date_range(national["time"].min(), national["time"].max(), freq="MS")
out["milk_monthly"] = {"months": len(national), "months_expected": len(full),
                       "states_per_month_min": int(mm.groupby("time")["State_ANSI"].nunique().min()),
                       "states_per_month_max": int(mm.groupby("time")["State_ANSI"].nunique().max())}
recent = national[national["time"] >= "2003-01-01"].reset_index(drop=True)  # a block where every month is present
runs = [forecast("milk national monthly (2003+), ETS add/add, period 12", recent, 12, "month", 12)]
top = mm[mm["time"] >= "2003-01-01"].groupby("State")["value"].sum().nlargest(3).index.tolist()
for state in top:
    s = mm[(mm["State"] == state) & (mm["time"] >= "2003-01-01")].groupby("time", as_index=False)["value"].sum()
    runs.append(forecast(f"milk {state} monthly (2003+)", s, 12, "month", 12))
honey = tables["honey"].merge(lookup, on="State_ANSI", how="left")
hn = honey.groupby("Year", as_index=False)["value"].sum().rename(columns={"Year": "time"})
runs.append(forecast("honey national annual", hn, None, None, 3))
for state in honey.groupby("State")["value"].sum().nlargest(2).index:
    s = honey[honey["State"] == state].groupby("Year", as_index=False)["value"].sum().rename(columns={"Year": "time"})
    runs.append(forecast(f"honey {state} annual", s, None, None, 3))
out["forecasts"] = runs
json.dump(out, open("results.json", "w"), indent=2, default=str)
