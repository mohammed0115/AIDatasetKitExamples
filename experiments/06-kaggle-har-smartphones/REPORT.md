# Experiment 06: Human Activity Recognition with Smartphones (wide and grouped, health)

- **Data:** Kaggle [`uciml/human-activity-recognition-with-smartphones`](https://www.kaggle.com/datasets/uciml/human-activity-recognition-with-smartphones) v2, CC0. Attribution: "Human Activity Recognition with Smartphones", UCI Machine Learning (Anguita, Ghio, Oneto, Parra & Reyes-Ortiz, 2013), via Kaggle. Run `./download.sh`; the data is not committed. Subjects are numbers 1–30; there are no names or other identifiers.
- **Rows and features:** 10,299 windows (`train.csv` + `test.csv`) × 561 sensor features scaled to [−1, 1], plus `subject` and `Activity`. **Wide and redundant:** 42 header names repeat, 21 columns are exact copies of another, 207 column pairs have |r| > 0.99. **Grouped:** 30 subjects with about 340 windows each.
- **Target:** `Activity`, 6 classes (13.7%–18.9% each).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 971.2 s with 771 MB peak memory; the audit took 38.7 s with 620 MB.

## What we tested
1. Loading the published CSV with `load_table`, and the audit (first on `train.csv`, then on both files combined by pandas).
2. The quality checks on 563 columns: is the redundancy reported? Is `subject` recognized as a grouping key?
3. `recommend_validation` with and without `group_column="subject"`.
4. 5-fold `cross_validate` of logistic regression and random forest with the automatic strategy (with and without `subject` as a feature) and with `strategy="group", group_column="subject"`.

## Results
| Model | folds | macro F1 | accuracy | baseline F1 |
|---|---|---|---|---|
| logistic regression, `subject` kept as a feature | auto (stratified, shuffled) | 0.986 | 0.985 | 0.053 |
| logistic regression | auto (stratified, shuffled) | 0.986 ± 0.003 | 0.985 | 0.053 |
| logistic regression | **grouped by subject** | **0.957 ± 0.015** | 0.958 | 0.053 |
| random forest | auto (stratified, shuffled) | 0.978 ± 0.003 | 0.978 | 0.053 |
| random forest | **grouped by subject** | **0.935 ± 0.027** | 0.937 | 0.053 |

- **Shuffled folds overstate the score for a new person** by 0.03 (logistic) to 0.04 F1 (random forest), and understate the spread five- to nine-fold. The library chose shuffled folds on its own and said nothing about `subject`; given `group_column="subject"`, it explained exactly why grouped folds are right.
- **`subject` was used as a model input** without comment (562 inputs), and profiled as an ordinary numeric column, not as an identifier.
- **The published CSV is refused** (`DuplicateHeadersError`, with a clear reason); the audit of the pandas-renamed copy was then refused for being 67.6 MB, just over the 64 MiB default.
- **Redundancy is not reported.** The multicollinearity check declined honestly ("562 numeric features exceed the 50 this check fits… No finding here is not evidence that the features are independent"), but the 21 exact duplicate columns, which need no model to find, were not reported either. The audit's verdict is READY with 1,075 info findings, 561 of them "contains negative values" on features scaled to [−1, 1].

## ملخص بالعربي
- بيانات حساسات الهاتف لثلاثين شخصًا، و561 خاصية، والهدف ستة أنشطة (مشي، جلوس، استلقاء…).
- التقسيم العشوائي الذي اختارته المكتبة بنفسها بالغ في تقدير الأداء لشخص جديد بنحو 0.03 إلى 0.04، مقارنة بالتقسيم حسب الشخص.
- المكتبة لم تتعرف على عمود "subject" كمعرّف للأشخاص، واستخدمته كخاصية في النموذج دون تنبيه.
- لم تبلغ عن 21 عمودًا مكررًا تمامًا، وأغرقت التقرير بـ 1,075 ملاحظة معلوماتية.
- الملف الأصلي رُفض بسبب أسماء أعمدة مكررة، وهذا رفض صحيح وواضح.
