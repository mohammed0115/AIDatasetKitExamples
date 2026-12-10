# Experiment 03: Crop Recommendation (multiclass, agriculture)

- **Data:** Kaggle [`atharvaingle/crop-recommendation-dataset`](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset) v1, Apache 2.0. Attribution: "Crop Recommendation Dataset" by Atharva Ingle, Kaggle. Run `./download.sh`; the data is not committed.
- **Rows and features:** 2,200 rows; 7 numeric inputs (soil N, P, K, temperature, humidity, pH, rainfall).
- **Target:** `label`, 22 crops with exactly 100 rows each (a perfectly balanced multiclass target).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 112.8 s with 243 MB peak memory; the audit took 3.1 s with 215 MB (`/usr/bin/time`).

## What we tested
1. A dataset audit with `label` as the target (`./audit.sh`).
2. `recommend_validation`, then 5-fold `cross_validate` of four models against the library's dummy baseline, with `f1`, `accuracy` and `roc_auc` requested (`run.py`, `results.json`).
3. The imbalance advice on a target that is not imbalanced: the same model again with `class_weight="balanced"`.
4. `tune` (k-NN default grid, 16 trials), `nested_cross_validate` (5 outer × 3 inner folds) and `explanation_stability` (random forest, 5 folds).

## Results
| Model (5-fold, stratified) | macro F1 | accuracy | baseline F1 / accuracy |
|---|---|---|---|
| logistic regression | 0.9707 | 0.9709 | 0.004 / 0.0455 |
| k-NN | 0.9712 | 0.9714 | 0.004 / 0.0455 |
| Gaussian naive Bayes | 0.9945 | 0.9945 | 0.004 / 0.0455 |
| random forest | **0.9954** | 0.9955 | 0.004 / 0.0455 |
| logistic regression, `class_weight="balanced"` | 0.9707 | 0.9709 | identical to unweighted, as expected on balanced classes |

- Every model beats the baseline by a wide margin; the problem is close to separable with these seven measurements.
- **Tuning:** the k-NN grid found `n_neighbors=3, weights="distance"` (F1 0.9782 vs 0.9712 at the defaults). The library itself said the gain (0.007) is within the fold-to-fold std (0.011) and that the best value sits on the edge of the grid. Nested CV gave the same 0.9782 (the same parameters were chosen in all 5 outer folds).
- **Explanation stability:** random-forest importance rankings agree across folds (mean Spearman 0.94).
- **What went wrong:** `recommend_validation` and `cross_validate` both called this perfectly balanced target imbalanced ("minority class below 10%: accuracy will mislead") and advised `class_weight="balanced"`, while the audit, which uses a minority/majority ratio, correctly raised no imbalance. ROC-AUC is not available for multiclass at all. See FINDINGS.md.

## ملخص بالعربي
- مجموعة بيانات زراعية: 22 محصولًا، 100 صف لكل محصول، وسبعة قياسات للتربة والطقس.
- كل النماذج تفوقت بوضوح على النموذج الأساسي، وأفضلها الغابة العشوائية بمقياس F1 يساوي 0.995.
- خطأ في المكتبة: وصفت الهدف بأنه غير متوازن ونصحت بأوزان الفئات، مع أن الفئات متساوية تمامًا. وإعادة التدريب بالأوزان أعطت النتيجة نفسها بالضبط.
- الضبط الآلي للمعاملات حسّن النتيجة قليلًا، والمكتبة قالت بصدق إن التحسن ضمن الضجيج.
- مقياس ROC-AUC غير متاح للتصنيف متعدد الفئات.
