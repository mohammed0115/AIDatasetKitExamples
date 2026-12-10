# Experiment 05: PJM East hourly electricity load (time series, energy)

- **Data:** Kaggle [`robikscube/hourly-energy-consumption`](https://www.kaggle.com/datasets/robikscube/hourly-energy-consumption) v3, CC0. Attribution: "Hourly Energy Consumption" by Rob Mulla, Kaggle (PJM Interconnection data). Only `PJME_hourly.csv` is extracted. Run `./download.sh`; the data is not committed.
- **Rows:** 145,366 hourly readings of PJM East load in MW, 2002-01-01 01:00 to 2018-08-03 00:00. The file is not time-sorted, 4 timestamps repeat (daylight-saving changes) and 30 hours are missing.
- **Task:** forecast monthly energy (sum of hourly MW, so MWh) 3 months ahead, and daily energy 7 days ahead.

**Library:** AIDatasetKit `73bee55` with the `forecasting` extra (statsmodels 0.15.0). **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 89.7 s with 254 MB peak memory; the audit took 5.4 s with 286 MB.

## What we tested
1. `fit_forecast` on the raw hourly series, and on the last year of it.
2. `aggregate_by_period` to months, once with the defaults and once with `closed_periods_only=True`.
3. `rolling_backtest` (expanding window, origins every 3 months from month 60, horizon 3) of ETS(A,A,A), damped multiplicative ETS and SARIMA(1,0,0)(0,1,1)₁₂ against the naive and seasonal-naive forecasts, on the same origins; then `fit_forecast` for the next 3 months, with and without the partial last month.
4. A daily series (Aug 2014 to Aug 2018, 1,463 days): ETS with weekly seasonality, horizon 7, origins every 28 days.
5. A dataset audit of the hourly file with the load as a regression target.

## Results
| Series | Model | MASE | seasonal-naive MASE | naive MASE | verdict vs seasonal-naive |
|---|---|---|---|---|---|
| monthly (closed periods) | ETS(A,A,A) | 0.937 | 1.010 | 1.858 | not distinguishable |
| monthly (closed periods) | ETS(A,Ad,M) | **0.884** | 1.010 | 1.858 | not distinguishable; intervals too narrow (84% vs 90%) |
| monthly (closed periods) | SARIMA(1,0,0)(0,1,1) | 0.987 | 1.010 | 1.858 | not distinguishable |
| daily, last 4 years | ETS(A,N,A), s=7 | **0.804** | 1.095 | 0.856 | better than seasonal-naive; not distinguishable from naive |

- **Honest verdicts.** At monthly resolution none of the three models beats "same month last year" beyond noise, and the library says so. Every model clearly beats the plain naive forecast.
- **The partial last month is the trap.** With the defaults, `aggregate_by_period` keeps August 2018 (49 of 744 hours, 1.93 million MWh against about 27 million for a full month) and returns no warning. `fit_forecast` then accepts it: its own evaluation MASE worsens from 0.979 to 1.519, the naive forecast becomes 1.93 million, and the 3-month forecast skips August and starts in September. `closed_periods_only=True` drops the month and says so.
- **Hourly data cannot be forecast:** the raw series is refused (more than 100,000 rows) and the last year alone is refused because `"hour"` is not an accepted frequency.

## ملخص بالعربي
- استهلاك الكهرباء كل ساعة لشبكة PJM الشرقية من 2002 إلى 2018.
- على المستوى الشهري لم يتفوق أي نموذج (ETS أو SARIMA) على التنبؤ الموسمي البسيط، والمكتبة قالت ذلك بصراحة.
- على المستوى اليومي تفوق نموذج ETS على التنبؤ الموسمي البسيط (MASE يساوي 0.80 مقابل 1.10).
- الفخ: التجميع الشهري الافتراضي أبقى شهر أغسطس 2018 الناقص (49 ساعة فقط) دون أي تحذير، فأفسد التنبؤ.
- البيانات بالساعة لا يمكن التنبؤ بها في المكتبة إطلاقًا.
