# Experiment 04: 100,000 UK used cars (skewed regression, high cardinality, transport)

- **Data:** Kaggle [`adityadesai13/used-car-dataset-ford-and-mercedes`](https://www.kaggle.com/datasets/adityadesai13/used-car-dataset-ford-and-mercedes) v3, CC0. Attribution: "100,000 UK Used Car Data set" by Aditya, Kaggle (scraped UK used-car listings). Run `./download.sh`; the data is not committed. Listings only, no seller details.
- **Rows and features:** the nine brand files (Audi, BMW, Ford, Hyundai, Mercedes, Skoda, Toyota, Vauxhall, VW) concatenated as published: 99,187 rows; `model` (195 levels), year, transmission, mileage, fuel type, tax, mpg, engine size, and a `brand` column added from the file name. `hyundi.csv` calls its tax column `tax(£)`, the other eight `tax`, so the concatenated table has both, each missing wherever the other is present. One Ford Fiesta is from the year 2060; 1,475 rows are exact duplicates. The duplicate files `cclass.csv`, `focus.csv` and the two `unclean` files are not used.
- **Target:** `price` (GBP), right-skewed (skewness 2.35).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 204.5 s with 629 MB peak memory; the audit took 8.0 s with 301 MB.

## What we tested
1. The quality checks and the audit on the concatenated table.
2. 5-fold `cross_validate` against the dummy baseline: ridge regression and hist gradient boosting at the defaults; hist gradient boosting with `PreprocessingConfig(high_cardinality_policy="onehot")`; and our own scikit-learn estimator (a log-target `TransformedTargetRegressor` around hist gradient boosting) passed straight to `cross_validate`.

## Results
| Run (5-fold) | `model` used? | MAE (GBP) | RMSE | R² | baseline MAE |
|---|---|---|---|---|---|
| ridge, defaults | held back | 2,965 | 4,775 | 0.766 | 7,097 |
| hist gradient boosting, defaults | held back | 1,655 | 2,601 | 0.930 | 7,097 |
| hist gradient boosting, `model` one-hot | yes (216 columns) | **1,432** | **2,262** | **0.947** | 7,097 |
| own estimator: log-target HGB, one-hot | yes | 1,436 | 2,441 | 0.939 | 7,097 |

- **The strongest predictor is held back by default.** `model` has 195 levels, above the high-cardinality threshold of 50, so `cross_validate` leaves it out; one-hot encoding it cuts MAE by 13.5%. The audit says so ("model was held back"); the cross-validation result does not.
- **Own estimators work:** a scikit-learn `TransformedTargetRegressor` went through the same per-fold preprocessing; the log target did not lower MAE here.
- **The schema split was not recognized:** `tax` and `tax(£)` are one variable split by source file (exactly one of the two is present in every row) but are reported as two columns with 4.9% and 95.1% missing values.
- **Duplicates were caught:** 1,475 exact duplicate rows in the audit, 2,092 evaluation rows with a copy in their training fold in every run.

## ملخص بالعربي
- أسعار حوالي 100 ألف سيارة مستعملة في بريطانيا من تسع ماركات.
- أفضل نموذج حقق R² يساوي 0.947 ومتوسط خطأ 1,432 جنيهًا، مقابل 7,097 للنموذج الأساسي.
- الإعدادات الافتراضية استبعدت عمود الطراز (195 قيمة)، وهو أهم عمود للسعر، دون أن تذكر ذلك في نتيجة التحقق المتقاطع.
- لم تنتبه المكتبة إلى أن عمودي الضريبة "tax" و"tax(£)" عمود واحد باسمين مختلفين.
- لم تنبّه إلى سيارة من سنة 2060، واكتشفت الصفوف المكررة بشكل صحيح.
