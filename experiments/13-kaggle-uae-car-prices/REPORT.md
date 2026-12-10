# Experiment 13: UAE new-car price list (dirty strings, MENA, automotive)

- **Data:** Kaggle [`owaiskhan9654/uae-car-used-dataset`](https://www.kaggle.com/datasets/owaiskhan9654/uae-car-used-dataset) v2, CC0. Attribution: "UAE CAR Used Dataset" by Owais Ahmad, Kaggle (scraped from the DriveArabia UAE price guide). Only `DriveArabia_All_uae.csv` is extracted. Run `./download.sh`; the data is not committed.
- **Rows and features:** 7,648 model/trim/year rows × 18 columns; 17 of the 18 columns are text. Prices look like `AED 79,200 - 92,400 (640i)`; weights and fuel economy are ranges (`1915 - 2055`, `7.6-7.9`); top speeds carry a footnote star (`250*`); `-` marks unknowns; 108 rows have a marker instead of a price (`Not Sold Here`, `Coming Soon`, `Not Sold in UAE.` and 7 other spellings); 74 overview texts contain mojibake (`coupÃ©`).
- **Target:** `price_aed`, the lower bound of `Approx Cost`, parsed in `run.py` (7,540 rows with a price; skewness 23.2).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 184.9 s with 652 MB peak memory; the audit took 6.9 s with 280 MB.

## What we tested
1. What `load_table` and the quality checks notice in the raw strings.
2. `cross_validate` (hist gradient boosting, 5 folds, regression) on the same 13 candidate inputs four ways: (A) as loaded with the defaults; (B) as loaded with `numeric_text_policy="convert"` and `high_cardinality_policy="onehot"`; (C) after explicit cleaning written in `run.py` (range midpoints, star stripped, `-` as missing, gear count and type split); (D) C plus the upper price bound, as a deliberate leak.
3. A dataset audit of the raw columns plus the parsed price.

## Results
| Run | inputs actually used | MAE (AED) | R² | baseline MAE |
|---|---|---|---|---|
| A: as loaded, defaults | **2 of 13** | 117,157 | 0.033 | 153,712 |
| B: as loaded, convert + one-hot | 13 of 13 | 34,471 | 0.865 | 153,712 |
| C: explicit cleaning | 11 of 14 | **32,357** | **0.880** | 153,712 |
| D: C + upper price bound (leak) | 12 of 15 | 23,176 ← flagged | 0.880 | 153,712 |

- **The default run quietly drops 11 of 13 inputs.** Eight are held back as high-cardinality text and three as "numbers stored as text"; only `Origin Country` and `Model Year` reach the model. The guidance reports "better than the baseline" and says nothing about the dropped inputs.
- **Number detection stops at plain numbers.** It flagged `Power`, `Torque` and `Fuel Econ (km/L)` (99%+ plain numbers) but not the range or footnote columns: `Weight` (33% plain numbers), `Top speed` (64%), `0-100 kph` (70%), `Fuel Econ (L/100km)` (72%).
- **Explicit cleaning wins and is fast:** 8.8 s, against 138 s for B, which one-hot encodes every distinct range string.
- **The leak was caught:** the upper price bound was flagged (`extreme_association`, `name_contains_target`) and the run's caveats say the score may be optimistic.

## ملخص بالعربي
- قائمة أسعار السيارات الجديدة في الإمارات، وكل الأعمدة تقريبًا نصوص غير نظيفة: نطاقات أسعار، ونجمة بعد السرعة، وشرطة بدل القيمة المفقودة.
- الإعدادات الافتراضية استبعدت بصمت 11 عمودًا من 13، فكان النموذج شبه عديم الفائدة (R² يساوي 0.03) دون أي تنبيه.
- التنظيف الصريح للأعمدة رفع R² إلى 0.88.
- المكتبة اكتشفت الأرقام المخزنة كنص فقط عندما تكون أرقامًا بسيطة، وفاتتها النطاقات مثل "1915 - 2055".
- المكتبة اكتشفت التسريب المتعمد (الحد الأعلى للسعر) بشكل صحيح.
