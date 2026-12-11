import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""W10 re-run for B1 (derived date leak), B2 (date over year/month columns), B3 (duplicates), B4 (status = error), B5 (held back named)."""
import json, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import load_table
from aidatasetkit.profiling import DataProfiler, DataQualityInspector
D = os.environ.get("AIDK_DATA", "data")
f = load_table(Path(f"{D}/hotel_bookings.csv")).frame
months = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}
arrival = pd.to_datetime(dict(year=f.arrival_date_year, month=f.arrival_date_month.map(months), day=f.arrival_date_day_of_month))
f = f.assign(status_days_before_arrival=(arrival - pd.to_datetime(f.reservation_status_date)).dt.days)
base = f.drop(columns=["reservation_status", "reservation_status_date", "status_days_before_arrival", "assigned_room_type"])
def cv(label, frame):
    r = a.cross_validate(frame, target="is_canceled", model="hist_gradient_boosting", positive_label=1, metrics=["f1", "roc_auc"])
    lk = r.leakage
    row = {"run": label, "f1": round(r.summary_for("f1").mean, 4), "strategy": r.plan.strategy.value,
           "leakage_signals": [str(s) for s in lk.target_leakage_signals], "deterministic_columns": list(lk.deterministic_columns),
           "held_back_features": r.held_back_features, "validation_notes": list(r.validation_notes),
           "duplicates_observed": lk.duplicate_rows_observed, "duplicates_expected_by_chance": lk.duplicate_rows_expected_by_chance,
           "summary": r.guidance.summary, "caveats": list(r.guidance.caveats), "next_steps": list(r.guidance.next_steps)}
    print({k: row[k] for k in ("run", "f1", "leakage_signals", "deterministic_columns", "held_back_features", "duplicates_observed", "duplicates_expected_by_chance")})
    return row
out = {"cv": [cv("all published columns", f.drop(columns=["status_days_before_arrival"])),
              cv("+ status_days_before_arrival", base.assign(status_days_before_arrival=f.status_days_before_arrival)),
              cv("booking-time columns only", base)]}
json.dump(out, open("results_w10.json", "w"), indent=2, default=str)
