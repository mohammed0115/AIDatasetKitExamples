# Experiment 05: findings

AIDatasetKit commit `73bee55` (Gen II W8), statsmodels 0.15.0, run on 2026-12-10. Status values: FIXED (commit), FIXED-BY-W10 (decision and evidence), WONTFIX (reason), CORRECT (no action), or OPEN-BUG / OPEN-MISSING / OPEN-NOISE / OPEN-FRICTION / OPEN-DOCS. Reconciled against gen2-w10 on 2026-12-11.

| ID | Kind | Finding | Status |
|---|---|---|---|
| T1 | bug (silent partial period) | `aggregate_by_period(..., frequency="month", missing_periods="complete")` keeps the last month, 2018-08, built from 49 of its 744 hours (1,927,258 MWh against 27,302,373 for July), and returns `warnings == ()`. The library knows the last timestamp (2018-08-03 00:00), so the period is known to be open. `fit_forecast` then takes the series as is: its evaluation MASE goes from 0.979 to 1.519, the naive forecast becomes 1.93 million, the 3-month forecast starts at 2018-09, and no caveat names the last point. `closed_periods_only=True` exists and fixes it, but it is opt-in. Warn by default when the first or last period is incomplete. | FIXED (bbd9e65) |
| T2 | missing | Sub-daily series are not supported: `fit_forecast(..., frequency="hour")` raises "frequency must be one of ['day', 'month', 'quarter', 'week', 'year']", and a series over 100,000 rows is refused. A year of hourly data (8,760 rows) cannot be modelled at its own resolution. limitations.md mentions the 100,000 cap and the "Gen I vocabulary" but never says "no hourly data". | OPEN-MISSING (out of W11 scope) |
| T3 | missing | Nothing checks completeness inside a period. A `count` aggregation shows 743 hours in 2002-01 and the 4 duplicated daylight-saving hours, but a `sum` silently absorbs gaps and doubles; no warning reports uneven sub-period coverage. | FIXED-BY-W12 (D-140; W12 re-run (Gate 8): hourly cadence detected; 30 months with a missing hour (the DST hours) and 4 doubled timestamps warned for a monthly sum) |
| T4 | noise | For ETS(A,Ad,M) the caveats report "statsmodels raised 1 distinct warning(s) while fitting ... at 46 origin(s)": a statsmodels `FutureWarning` about passing an integer seed for the simulated intervals. It is caused by how the library passes the seed, not by the fit, yet it reads like a model problem. Pass a `numpy.random.Generator` (or filter this one warning). | OPEN-NOISE |
| T5 | friction | The audit does not recognize `Datetime` ("2002-12-31 01:00:00", ISO 8601 with a space) as a timestamp: date inference accepts only the `T` separator, so the column gets a `high_cardinality` warning and the verdict becomes "ready with warnings" because of the time axis. | FIXED-BY-W12 (D-128; W12 re-run: `Datetime` inferred as a strict ISO datetime (145,366 values), not high-cardinality) |
| T6 | correct | `rolling_backtest` reported "not distinguishable" from seasonal-naive for all three monthly models (best MASE 0.884 vs 1.010), "better" for the daily ETS, and flagged the damped multiplicative ETS intervals as too narrow (coverage 84% vs nominal 90%, binomial p = 0.032). | CORRECT (no action) |
| T7 | correct | The raw hourly series was refused with a concrete fix ("aggregate it to a coarser period first"), and `closed_periods_only=True` reported the dropped period (`closed_periods_only_dropped_open_period:2018-08`). | CORRECT (no action) |

## Evidence: the partial last month
| Monthly series | last period | fit_forecast evaluation MASE (ETS(A,A,A)) | first forecast month |
|---|---|---|---|
| default aggregation | 2018-08, 49 hours, 1.93 M MWh | 1.519 | 2018-09 |
| `closed_periods_only=True` | 2018-07, 744 hours, 27.3 M MWh | 0.979 | 2018-08 |

## Re-runs after fixes
| Date | AIDatasetKit commit | T1 | T2 | T3 | T4 | T5 | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | ❌ | ❌ | first run |
| 2026-12-10 | bbd9e65 | ✅ | ❌ | ❌ | ❌ | ❌ | rerun_w10.py. T1: default monthly aggregation now warns partial_last_period:2018-08:coverage=0.066 (before: warnings == ()). The first re-run at 1cd8b2f also warned partial_first_period:2002-01:coverage=0.999 because the file starts at 01:00 (hour-ending); bbd9e65 tolerates one step at an edge, and only the real partial month remains |
