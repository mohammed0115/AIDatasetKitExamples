# Experiment 12: Adult Census Income (fairness and subgroups, economics)

- **Data:** Kaggle [`uciml/adult-census-income`](https://www.kaggle.com/datasets/uciml/adult-census-income) v3, CC0. Attribution: "Adult Census Income", UCI Machine Learning (Becker & Kohavi, 1996, extracted from the 1994 US Census database), via Kaggle. Run `./download.sh`; the data is not committed. No names or identifiers; `sex` and `race` are explicit sensitive attributes.
- **Rows and features:** 32,561 adults × 14 features (age, workclass, education and `education.num`, marital status, occupation, relationship, race, sex, capital gain and loss, hours per week, native country, the census weight `fnlwgt`). Unknown values are written as `?` (4,262 cells in three columns).
- **Target:** `income` (`>50K` is 24.1% of rows).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 102.4 s with 331 MB peak memory; the audit took 4.4 s with 234 MB.

## What we tested
1. The audit and the quality checks with `income` as the target: are the `?` markers and the duplicated education encoding noticed?
2. `cross_validate` (5 stratified folds, positive class `>50K`) of logistic regression and hist gradient boosting against the dummy baseline, with and without `sex` and `race`.
3. A 70/30 holdout: `fairness_report` for `sex` and `race`, and `evaluate_subgroups` by `sex`, for a model that uses the sensitive columns and one that does not.

## Results
| Model (5-fold) | F1 | ROC-AUC | baseline F1 / AUC |
|---|---|---|---|
| logistic regression | 0.662 | 0.907 | 0.000 / 0.500 |
| hist gradient boosting | **0.713** | **0.928** | 0.000 / 0.500 |
| hist gradient boosting without `sex` and `race` | 0.712 | 0.927 | 0.000 / 0.500 |

| Holdout (9,768 rows), hist gradient boosting | selection-rate gap (ratio) by sex | TPR gap by sex | selection-rate gap (ratio) by race | TPR gap by race |
|---|---|---|---|---|
| with `sex` and `race` as inputs | 0.177 (0.32) | 0.064 | 0.179 (0.24) | 0.171 |
| without them | 0.171 (0.34) | 0.031 | 0.168 (0.28) | 0.082 |

- **Fairness reporting is careful.** It names the four-fifths rule as a rule of thumb, says the metrics can conflict when base rates differ, notes when the attribute is a model input, and counts 13 holdout rows that are exact copies of training rows.
- **Removing `sex` and `race` barely changes the selection-rate gap** (0.177 → 0.171): `relationship` encodes sex almost perfectly (13,192 of 13,193 "Husband" rows are male, 1,566 of 1,568 "Wife" rows are female). The report for the blind model says nothing about proxies.
- **The race TPR gaps rest on very few positives:** the holdout has 10 positive rows for "Other" and 12 for "Amer-Indian-Eskimo"; both groups pass the 30-row minimum, so their TPRs (0.50 and 0.58) enter the gap unflagged.
- **Missed in the data:** the 4,262 `?` cells were not reported as missing markers, and `education` / `education.num` (16 levels, one-to-one) were not reported as duplicates. See FINDINGS.md.

## ملخص بالعربي
- بيانات تعداد أمريكي (1994) للتنبؤ بالدخل الأعلى من 50 ألف دولار، مع عمودين حساسين: الجنس والعرق.
- أفضل نموذج حقق ROC-AUC يساوي 0.93 مقابل 0.50 للنموذج الأساسي.
- تقرير العدالة كان حذرًا وواضحًا في شرح حدوده.
- حذف عمودي الجنس والعرق لم يقلّل فجوة الاختيار تقريبًا، لأن عمود العلاقة الأسرية (زوج/زوجة) يكشف الجنس، والمكتبة لم تنبّه إلى ذلك.
- فاتها أن علامة "?" تعني قيمة مفقودة، وأن عمودي التعليم يكرران المعلومة نفسها.
