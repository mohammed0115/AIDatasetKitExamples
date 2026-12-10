# Experiment 08: Hotel booking demand (cancellation, leakage by time of knowledge, tourism)

- **Data:** Kaggle [`jessemostipak/hotel-booking-demand`](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) v1, CC BY 4.0. Attribution: Nuno Antonio, Ana de Almeida and Luis Nunes, "Hotel booking demand datasets", *Data in Brief* 22 (2019); prepared for Kaggle by Jesse Mostipak. Run `./download.sh`; the data is not committed. The data has no guest names or contact details (the published file has a `country` column and agent/company numbers only).
- **Rows:** 119,390 bookings for a city hotel and a resort hotel in Portugal, arrivals July 2015 – August 2017; 32 columns. 31,981 rows (26.8%) are exact duplicates. Missing agent, company and country are written as the text `NULL`; 4 `children` cells hold `NA`.
- **Target:** `is_canceled` (37.0% cancelled). Two published columns are recorded **after** the outcome: `reservation_status` (Check-Out / Canceled / No-Show) and `reservation_status_date`. `assigned_room_type` is known only at check-in.

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 756.5 s with 549 MB peak memory; the audit took 19.7 s with 360 MB.

## What we tested
1. `load_table` warnings, the quality checks and the audit on the published table.
2. 5-fold `cross_validate` of hist gradient boosting (positive class 1) against the dummy baseline:
   all published columns; without `reservation_status`; with a feature engineered from `reservation_status_date` (`status_days_before_arrival` = arrival date − status date); with `room_changed` (assigned ≠ reserved room); booking-time columns only, shuffled, then deduplicated, then in time-ordered folds on the arrival date (built from the three published year/month/day columns).

## Results
| Inputs (5-fold, hist gradient boosting) | folds | F1 | ROC-AUC | leak flagged? |
|---|---|---|---|---|
| all published columns | auto (stratified) | 1.000 | 1.000 | `reservation_status` (warning) |
| without `reservation_status` | auto | 0.765 | 0.913 | — |
| booking-time + `status_days_before_arrival` | auto | **0.9995** | 1.000 | **no** |
| booking-time + `room_changed` | auto | 0.768 | 0.914 | no |
| booking-time only | auto | 0.756 | 0.906 | — |
| booking-time only, duplicates removed | auto | 0.596 | 0.848 | — |
| booking-time only | **time-ordered on arrival** | **0.668 ± 0.036** | 0.847 | — |

Baseline F1 0.000, ROC-AUC 0.500 in every run.

- **The named leak is caught, the engineered one is not.** `reservation_status` was flagged (`deterministic_mapping`), though only as a warning beside an F1 of 1.000. `reservation_status_date` escaped only because, as a 926-level text column, it was held back; the moment a user turns it into "days between status and arrival" (a routine step), F1 is 0.9995 and no check fires.
- **Here the duplicate warning was right:** removing the 26.8% duplicates drops F1 from 0.756 to 0.596. The library gave the same words and advice as in experiment 07, where the duplicates were distinct patients; it cannot tell the two cases apart.
- **The honest estimate is forward in time:** 0.668 ± 0.036 against 0.756 shuffled. The automatic strategy did not consider time, because the arrival date is split over three columns (`arrival_date_year`, `arrival_date_month` as a month name, `arrival_date_day_of_month`).
- **`NULL` text was reported clearly by the loader** (four warnings with counts and the fix). The consequence was not: `agent` (numbers plus `NULL`) and `country` (178 levels) were held back as high-cardinality, silently in `cross_validate`.

## ملخص بالعربي
- بيانات حجوزات فندقين في البرتغال، والهدف التنبؤ بإلغاء الحجز.
- اكتشفت المكتبة عمود حالة الحجز كتسريب، لكنها لم تكتشف خاصية مشتقة من تاريخ تلك الحالة رفعت F1 إلى 0.9995.
- التقسيم حسب الزمن أعطى F1 يساوي 0.668، مقابل 0.756 بالتقسيم العشوائي؛ المكتبة لم تتعرف على تاريخ الوصول لأنه موزع على ثلاثة أعمدة.
- تحذير الصفوف المكررة كان صحيحًا هنا (F1 انخفض إلى 0.596 بعد حذفها)، لكنه نفس التحذير الذي كان خاطئًا في تجربة كوفيد.
- أداة التحميل نبهت بوضوح إلى النص "NULL" بدل القيم المفقودة.
