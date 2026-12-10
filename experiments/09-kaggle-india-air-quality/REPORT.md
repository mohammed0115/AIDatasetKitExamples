# Experiment 09: Air Quality Data in India (drift, missing data, environment)

- **Data:** Kaggle [`rohanrao/air-quality-data-in-india`](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) v12, CC0. Attribution: "Air Quality Data in India (2015 - 2020)" by Vopani, Kaggle, compiled from the Central Pollution Control Board (CPCB). Only `city_day.csv` is extracted. Run `./download.sh`; the data is not committed.
- **Rows and features:** 29,531 city-days (26 cities, 2015-01-01 to 2020-07-01); 12 pollutant columns with 7% to 61% missing values (Xylene 61%, PM10 38%, NH3 35%); `AQI` and `AQI_Bucket` are missing on 4,681 rows (15.9%).
- **Target:** `AQI_Bucket` (6 classes, "Severe" is the rarest at 5.4%). `AQI_Bucket` is a fixed binning of `AQI`.

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 113.4 s with 352 MB peak memory; the audit took 4.1 s with 243 MB.

## What we tested
1. The audit and the quality checks with `AQI_Bucket` as the target and `AQI` still present (`./audit.sh`).
2. `cross_validate` (hist gradient boosting, macro F1) with the unlabelled rows left in, then on the 24,850 labelled rows: shuffled stratified folds, the same with `AQI` kept, and time-ordered folds on `Date`.
3. `detect_drift` for three pairs: all of 2019 vs 2020 (January to July), the lockdown window 25 March–31 May in 2019 vs 2020, and 2019 H1 vs 2019 H2 (same year, seasonal change only).
4. Monitoring a model trained on 2015–2019: `prediction_drift` and `check_performance` on the labelled 2020 rows.

## Results
| Folds (hist gradient boosting) | macro F1 | baseline F1 |
|---|---|---|
| shuffled, stratified (what `strategy="auto"` chose) | 0.786 ± 0.006 | 0.087 |
| shuffled, with `AQI` as a feature | 0.995 ± 0.003 ← leak, flagged | 0.087 |
| time-ordered on `Date` | **0.661 ± 0.086** | 0.087 |

- **Leak caught.** `AQI` was flagged with the `deterministic_mapping` signal; it lifts F1 from 0.786 to 0.995. It is still only a warning.
- **Shuffled folds overstate the score by 0.125 F1** compared with forward-in-time folds. The automatic strategy cannot know that `Date` is time, although the audit's own date inference recognizes it as an ISO date; `cross_validate(time_column="Date")` refuses the same column until it is converted with `pandas.to_datetime`.
- **Drift is detected everywhere, including where nothing unusual happened.** Severity was "high" for all three pairs. The lockdown pair shows much larger shifts (PSI PM2.5 0.99, NO2 0.65, AQI 1.11) than the seasonal pair (0.28, 0.08, 0.36), but the severity and the recommendation ("collect labels") are the same. The top drifting "feature" is `City` every time (PSI 0.60 to 1.68): which cities report changes over time.
- **Monitoring done right:** the 2020 predictions drifted (`major`) yet `check_performance` found F1 0.797 (interval 0.774–0.819) against a cross-validated 0.773 and said "improved", not "degraded".

## ملخص بالعربي
- بيانات جودة الهواء اليومية لست وعشرين مدينة هندية، مع قيم مفقودة كثيرة (حتى 61% في بعض الأعمدة).
- المكتبة اكتشفت أن العمود AQI يحدد الهدف حتمًا (تسريب)، لكنها اكتفت بتحذير بدل خطأ.
- التقسيم العشوائي للبيانات أعطى نتيجة أعلى من التقسيم الزمني الصحيح بفارق 0.125، ولم تقترح المكتبة التقسيم الزمني.
- كشف الانجراف وصف كل مقارنة بأنها "عالية" حتى المقارنة الموسمية العادية داخل السنة نفسها، فلم يميز صدمة الإغلاق في 2020.
- فحص الأداء بعد وصول التصنيفات كان صحيحًا: الانجراف لا يعني بالضرورة أن النموذج ساء.
