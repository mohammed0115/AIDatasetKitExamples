# Experiment 02: Credit Card Fraud Detection (extreme imbalance, finance)

- **Data:** Kaggle [`mlg-ulb/creditcardfraud`](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) v3, Database: Open Database (ODbL), Contents: Database Contents License. Attribution: "Credit Card Fraud Detection", Machine Learning Group – ULB (Université Libre de Bruxelles) with Worldline, via Kaggle. Run `./download.sh`; the data is not committed. The features are PCA components (`V1`–`V28`) plus `Time` and `Amount`; there are no cardholder identifiers.
- **Rows:** 284,807 transactions over two days, 492 frauds (0.173%). One logistic-regression cross-validation on the full table took 228 s and 1.19 GB, so `run.py` uses a deterministic 50% sample (`.sample(frac=0.5, random_state=0)`): 142,404 rows, 243 frauds. The audit reads the full file.
- **Target:** `Class` (1 = fraud).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 348.2 s with 832 MB peak memory; `audit.sh` (the refusal, then the full audit) took 59.4 s with 1.15 GB.

## What we tested
1. The audit of the full 151 MB file, first with the default input limit, then with it raised (`./audit.sh`).
2. `recommend_validation` and 5-fold stratified `cross_validate` (positive class 1) of logistic regression, logistic regression with `class_weight="balanced"` (the library's own suggestion) and hist gradient boosting, against the dummy baseline.
3. A time-ordered 60/20/20 split: isotonic `calibrate_probabilities` on the first 60%, `calibration_report` and `select_threshold` (a missed fraud costs 50, a false alarm 1) on the next 20%, and `apply_threshold` once on the last 20%.
4. `check_sklearn_hgb.py`: plain scikit-learn on the same folds, to tell library behaviour from scikit-learn behaviour.

## Results
| Model (5-fold, 142,404 rows) | F1 | precision | recall | ROC-AUC | baseline F1 / AUC |
|---|---|---|---|---|---|
| logistic regression | **0.691** | 0.866 | 0.576 | **0.968** | 0.000 / 0.500 |
| logistic regression, `class_weight="balanced"` | 0.107 | 0.057 | 0.885 | 0.965 | 0.000 / 0.500 |
| hist gradient boosting (defaults) | 0.586 ± 0.080 | 0.548 | 0.651 | 0.774 ± 0.054 | 0.000 / 0.500 |

- **Threshold selection worked as designed:** on validation rows the cost-based threshold (0.098) cost 0.0134 per row against 0.0316 at 0.5. On the untouched holdout it cost 0.0273 per row, with recall 0.60 and precision 0.22 (21 of 35 frauds caught, 76 false alarms in 28,481 transactions), and the library said the validation cost had been lucky.
- **The calibration report misleads at this prevalence.** Before calibration the boosted model's Brier score was 0.00149 against 0.00105 for always predicting the base rate, 42% worse than knowing nothing. The report printed "Brier score 0.001 against 0.001" and "well calibrated" (ECE 0.002, which is larger than the fraud rate itself).
- **The `class_weight="balanced"` advice cut F1 from 0.691 to 0.107** at the default threshold; the suggestion does not mention that a threshold choice is the alternative.
- **There is no precision–recall metric.** For 0.17% positives, average precision is the standard summary; the library offers ROC-AUC (0.968, which looks excellent) and threshold-bound F1 only.
- **The weak boosted model is scikit-learn's, not the library's:** plain `HistGradientBoostingClassifier` on the same folds gives the same ROC-AUC (0.774; fold values 0.71–0.84).

- **The audit** of the full file says REVIEW REQUIRED: class imbalance (492 frauds, ratio 0.00173), 1,081 duplicate rows, `Amount` with VIF 15.8, and the target `Class` itself reported as a near-constant column, with its majority value hashed.

## ملخص بالعربي
- بيانات احتيال البطاقات الائتمانية: 0.17% فقط من العمليات احتيال.
- الانحدار اللوجستي حقق ROC-AUC يساوي 0.97 و F1 يساوي 0.69، مقابل صفر للنموذج الأساسي.
- اختيار العتبة حسب التكلفة عمل بشكل صحيح، وقيّمته المكتبة بصدق على بيانات لم ترها.
- تقرير المعايرة مضلل هنا: قال "معايرة جيدة" بينما النموذج أسوأ من التنبؤ بالنسبة الأساسية، لأن التقريب إلى ثلاث خانات أخفى الفرق.
- نصيحة أوزان الفئات خفضت F1 من 0.69 إلى 0.11، ولا يوجد مقياس الدقة والاستدعاء (PR-AUC) المناسب لهذا النوع من البيانات.
