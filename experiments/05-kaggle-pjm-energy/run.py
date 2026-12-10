import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 05: AIDatasetKit forecasting on PJM East hourly load (Kaggle robikscube, CC0).

Hourly load 2002-2018 -> monthly and daily series -> ETS / ARIMA vs naive and seasonal-naive
(rolling_backtest, MASE). Also: what happens with the raw hourly series, a partial last month,
duplicated DST hours and missing hours. Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, time, pandas as pd, aidatasetkit as a
from aidatasetkit.trends import aggregate_by_period

D = os.environ.get("AIDK_DATA", "data")
h = pd.read_csv(f"{D}/PJME_hourly.csv", parse_dates=["Datetime"])
grid = pd.date_range(h.Datetime.min(), h.Datetime.max(), freq="h")
out = {"rows": len(h), "first": str(h.Datetime.min()), "last": str(h.Datetime.max()),
       "duplicated_timestamps": int(h.Datetime.duplicated().sum()), "missing_hours": len(grid.difference(h.Datetime)),
       "file_is_time_sorted": bool(h.Datetime.is_monotonic_increasing)}
h = h.sort_values("Datetime")

def err(fn):
    try: fn(); return "accepted"
    except Exception as e: return f"{type(e).__name__}: {e}"

# 1. The raw hourly series, as published (duplicates and gaps included).
out["raw_hourly_fit_forecast"] = err(lambda: a.fit_forecast(h, value_column="PJME_MW", time_column="Datetime",
                                                         model=a.ETS(), horizon=24, frequency="hour"))
last_year = h[h.Datetime >= "2017-08-01"]
out["raw_hourly_last_year_fit_forecast"] = err(lambda: a.fit_forecast(last_year, value_column="PJME_MW", time_column="Datetime",
                                                                   model=a.ETS(), horizon=24, frequency="hour", evaluate=False))

# 2. Monthly energy (MWh = sum of hourly MW). Default vs closed periods only.
agg = [{"column": "PJME_MW", "fn": "sum", "name": "mwh"}, {"column": "PJME_MW", "fn": "count", "name": "hours"}]
m_default = aggregate_by_period(h, time_column="Datetime", frequency="month", aggregations=agg, missing_periods="complete")
m_closed = aggregate_by_period(h, time_column="Datetime", frequency="month", aggregations=agg, missing_periods="complete",
                               closed_periods_only=True, as_of=h.Datetime.max())
out["monthly_default"] = {"periods": len(m_default.frame), "warnings": list(m_default.warnings),
                          "last_row": m_default.frame.tail(1).to_dict("records"), "first_row": m_default.frame.head(1).to_dict("records")}
out["monthly_closed"] = {"periods": len(m_closed.frame), "warnings": list(m_closed.warnings),
                         "last_row": m_closed.frame.tail(1).to_dict("records")}

def backtest(frame, label, model, **kw):
    t = time.time()
    r = a.rolling_backtest(frame, value_column="mwh", time_column="period", model=model, **kw)
    row = {"run": label, "seconds": round(time.time() - t, 1), "summary": r.guidance.summary,
           "caveats": list(r.guidance.caveats), "fit_warnings": [str(w) for w in r.fit_warnings[:3]]}
    for name, met in r.metrics.items():
        row[name] = {"mase": None if met.mase is None else round(met.mase, 4), "mae": round(met.mae, 1),
                     "smape": None if met.smape is None else round(met.smape, 4),
                     "coverage": met.coverage, "coverage_verdict": met.coverage_verdict}
    for b in ("naive", "seasonal_naive"):
        c = r.comparison(b); row["vs_" + b] = {"verdict": c.verdict, "model": round(c.model_score, 4), "baseline": round(c.baseline_score, 4)}
    print(label, row["vs_seasonal_naive"], row["model"])
    return row

kw = dict(frequency="month", seasonal_period=12, horizon=3, step=3, min_train_size=60)
mc = m_closed.frame[["period", "mwh"]]
md = m_default.frame[["period", "mwh"]]
out["monthly_backtests"] = [
    backtest(mc, "monthly closed: ETS(A,A,A)", a.ETS(trend="add", seasonal="add"), **kw),
    backtest(mc, "monthly closed: ETS(A,Ad,M)", a.ETS(trend="add", damped_trend=True, seasonal="mul"), **kw),
    backtest(mc, "monthly closed: SARIMA(1,0,0)(0,1,1)", a.ARIMA(order=(1, 0, 0), seasonal_order=(0, 1, 1)), **kw),
    backtest(md, "monthly default (partial last month kept): ETS(A,A,A)", a.ETS(trend="add", seasonal="add"), **kw),
]
f_def = a.fit_forecast(md, value_column="mwh", time_column="period", frequency="month", model=a.ETS(trend="add", seasonal="add"),
                       seasonal_period=12, horizon=3)
f_cl = a.fit_forecast(mc, value_column="mwh", time_column="period", frequency="month", model=a.ETS(trend="add", seasonal="add"),
                      seasonal_period=12, horizon=3)
out["forecast_next3_default"] = {"forecast": f_def.forecast.round(0).astype(str).to_dict("records"), "caveats": list(f_def.guidance.caveats)}
out["forecast_next3_closed"] = {"forecast": f_cl.forecast.round(0).astype(str).to_dict("records"), "caveats": list(f_cl.guidance.caveats)}

# 3. Daily energy, weekly seasonality, last 4 years only (to keep the backtest short).
d = aggregate_by_period(h[h.Datetime >= "2014-08-01"], time_column="Datetime", frequency="day", aggregations=agg[:1],
                        missing_periods="complete", closed_periods_only=True, as_of=h.Datetime.max()).frame[["period", "mwh"]]
out["daily_rows"] = len(d)
out["daily_backtests"] = [
    backtest(d, "daily: ETS(A,N,A) s=7", a.ETS(seasonal="add"), frequency="day", seasonal_period=7, horizon=7, step=28, min_train_size=730),
]
json.dump(out, open("results.json", "w"), indent=2, default=str)
print(json.dumps({k: v for k, v in out.items() if "backtests" not in k}, indent=1, default=str)[:4000])
