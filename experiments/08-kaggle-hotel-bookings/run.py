import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 08: AIDatasetKit on a documented leakage trap: Hotel booking demand (Kaggle jessemostipak, CC BY 4.0;
Antonio, Almeida & Nunes, "Hotel booking demand datasets", Data in Brief 22, 2019). No names or identifiers.

Target is_canceled. Three leaks of increasing subtlety:
  1. reservation_status (Canceled / No-Show / Check-Out) is the outcome itself;
  2. reservation_status_date is when that outcome was recorded (days before arrival for a cancellation);
  3. assigned_room_type is only final at check-in, so "assigned != reserved" mostly happens to guests who came.
Also: 27% exact duplicate rows, "NULL" text for missing agent/company/country, and two years of arrivals
(shuffled vs time-ordered folds). Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector

D = os.environ.get("AIDK_DATA", "data")
t = load_table(Path(f"{D}/hotel_bookings.csv"))
f = t.frame
months = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}
arrival = pd.to_datetime(dict(year=f.arrival_date_year, month=f.arrival_date_month.map(months), day=f.arrival_date_day_of_month))
status_day = pd.to_datetime(f.reservation_status_date)
f = f.assign(status_days_before_arrival=(arrival - status_day).dt.days,
             room_changed=(f.assigned_room_type != f.reserved_room_type).astype(int))
out = {"rows": len(f), "load_warnings": list(t.metadata.warnings), "cancel_share": round(float(f.is_canceled.mean()), 4),
       "exact_duplicate_rows": int(f.duplicated().sum()),
       "null_text": {c: int((f[c].astype(str) == "NULL").sum()) for c in ["agent", "company", "country"]},
       "cancel_rate_room_changed": round(float(f[f.room_changed == 1].is_canceled.mean()), 4),
       "cancel_rate_room_same": round(float(f[f.room_changed == 0].is_canceled.mean()), 4)}

prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="is_canceled")
out["quality"] = [(i.severity.value, i.code, i.column, i.message[:200]) for i in q.issues
                  if i.code not in ("zero_values", "possible_outliers", "high_cardinality")]
print(json.dumps(out, indent=1, default=str))

def cv(label, frame, **kw):
    t = time.time()
    r = a.cross_validate(frame, target="is_canceled", model="hist_gradient_boosting", positive_label=1,
                         metrics=["f1", "roc_auc"], **kw)
    row = {"run": label, "strategy": r.plan.strategy.value, "seconds": round(time.time() - t, 1),
           "leakage_signals": [str(s) for s in r.leakage.target_leakage_signals],
           "duplicates_across_folds": r.leakage.duplicate_rows_total, "held_back": list(r.folds[0].training.review_features)}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4); row[s.name + "_baseline"] = round(s.baseline_mean, 4)
    row["caveats"] = list(r.guidance.caveats); row["next_steps"] = list(r.guidance.next_steps)
    print({k: v for k, v in row.items() if k not in ("caveats", "next_steps")})
    return row

base = f.drop(columns=["reservation_status", "reservation_status_date", "status_days_before_arrival", "assigned_room_type", "room_changed"])
out["cv"] = [
    cv("all published columns", f.drop(columns=["status_days_before_arrival", "room_changed"])),
    cv("without reservation_status", f.drop(columns=["reservation_status", "status_days_before_arrival", "room_changed"])),
    cv("+ status_days_before_arrival (from reservation_status_date)", base.assign(status_days_before_arrival=f.status_days_before_arrival)),
    cv("+ room_changed (assigned != reserved)", base.assign(room_changed=f.room_changed)),
    cv("booking-time columns only (shuffled folds)", base),
    cv("booking-time columns only, deduplicated (shuffled folds)", base.drop_duplicates()),
    cv("booking-time columns only, time-ordered folds on arrival date", base.assign(arrival=arrival).sort_values("arrival"),
       strategy="time_series", time_column="arrival"),
]
json.dump(out, open("results.json", "w"), indent=2, default=str)
