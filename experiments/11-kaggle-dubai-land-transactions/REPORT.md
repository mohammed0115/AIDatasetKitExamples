# Experiment 11: Dubai Land Department sales, Arabic and English (MENA, real estate)

- **Data:** Kaggle [`alexefimik/dubai-real-estate-transactions-dataset`](https://www.kaggle.com/datasets/alexefimik/dubai-real-estate-transactions-dataset) v1, CC0. Attribution: "Dubai Real Estate Transactions Dataset" by Alex Efimik, Kaggle, from Dubai Land Department open data. Run `./download.sh`; the data is not committed.
- **Subset (deterministic):** the full CSV is 637 MB, so `download.sh` streams it out of the zip and keeps only sales (`trans_group_en == "Sales"`) registered in 2023: 25,801 rows (1 January – 31 March 2023, where the file ends) × 46 columns. 34 rows without a price are dropped in `run.py`, leaving 25,767.
- **Shape:** every category is published twice, in Arabic (`*_ar`) and English (`*_en`); missing values are written as the word `null`; dates are `dd-mm-yyyy`. The table has no names of buyers or sellers.
- **Target:** `actual_worth` (AED), heavily right-skewed (skewness 8.4; median 1.55 million, maximum 97.2 million), so it is modelled as `log10(actual_worth)`.

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 232.8 s with 549 MB peak memory; the audit took 9.2 s with 302 MB.

## What we tested
1. Loading UTF-8 Arabic text with `load_table`; the same Arabic columns re-written as cp1256 and loaded with the default, with `detect_encoding=True` and with `encoding="cp1256"`.
2. The `null` markers: the default load, then `LoadOptions(na_values=("null",))`; the CLI audit of the file as published.
3. Quality checks: are the bilingual 1:1 pairs, the date column and a product leak noticed?
4. `cross_validate` (hist gradient boosting, 5 folds) with English columns, Arabic columns, and Arabic columns with Arabic headers; then with `meter_sale_price` added (`actual_worth = procedure_area × meter_sale_price`, median relative error 1.6 × 10⁻⁷).

## Results
| Features (target log10 price) | MAE (log10) | R² | baseline MAE |
|---|---|---|---|
| English, defaults (`area_name_en` held back: 131 levels) | 0.0799 | 0.917 | 0.322 |
| English, high-cardinality one-hot | **0.0669** | 0.935 | 0.322 |
| Arabic, one-hot | **0.0669** | 0.935 | 0.322 |
| Arabic with Arabic headers, one-hot | **0.0669** | 0.935 | 0.322 |
| English + `meter_sale_price` (product leak) | 0.0114 | 0.994 ← leaked, **not flagged** | 0.322 |

- **Arabic works.** UTF-8 Arabic loaded identically to pandas; Arabic-only features gave exactly the same scores as English ones; Arabic headers (`المساحة`) survive into the feature names; cp1256 was refused by default with a clear message, detected correctly with `detect_encoding=True`, and decoded to the same text.
- **A product leak was missed.** `meter_sale_price` is price per square metre; times `procedure_area` it is the price. No check flagged it, and it makes the model look 5.9 times better (MAE 0.0669 → 0.0114).
- **The published file cannot be audited from the CLI.** 34 `null` texts turn the price into a text column; the audit is BLOCKED ("the target has dtype String") and then reports a class-imbalance key issue on a price. The Python loader has `na_values`, the CLI does not.
- 12 of the 14 bilingual pairs are exact 1:1 relabellings; nothing in the audit or the quality report says so.

## ملخص بالعربي
- بيانات مبيعات العقارات في دبي (دائرة الأراضي والأملاك) للربع الأول من 2023، وكل عمود وصفي منشور بالعربية والإنجليزية.
- المكتبة تعاملت مع العربية بشكل صحيح: الأعمدة العربية أعطت النتيجة نفسها تمامًا مثل الإنجليزية، والعناوين العربية بقيت كما هي، وترميز Windows العربي (cp1256) اكتُشف بشكل صحيح.
- فاتها تسريب واضح: سعر المتر مضروبًا في المساحة يساوي السعر الكامل، فبدا النموذج أفضل بست مرات تقريبًا.
- الملف يكتب القيم المفقودة بكلمة "null"، فتوقف التدقيق من سطر الأوامر لأنه لا يقبل تحديد علامات القيم المفقودة.
- لم تنبّه إلى أن كل عمود عربي نسخة مطابقة لنظيره الإنجليزي.
