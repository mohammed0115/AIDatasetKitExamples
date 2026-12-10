# Experiment 10: Customer Personality Analysis (clustering, retail)

- **Data:** Kaggle [`imakash3011/customer-personality-analysis`](https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis) v1, CC0. Attribution: "Customer Personality Analysis" by Akash Patel, Kaggle. Run `./download.sh`; the data is not committed. The table has a numeric customer ID and no names or contact details.
- **Rows and features:** 2,240 customers × 29 columns: demographics (birth year, education, marital status, income, children), spend per product group, purchases per channel, campaign responses. The file is tab-separated under a `.csv` name; `Dt_Customer` is `dd-mm-yyyy`; `Z_CostContact` and `Z_Revenue` are constant; 3 birth years are 1900 or earlier; one income is 666,666; `Marital_Status` includes "YOLO", "Absurd" and "Alone".
- **Task:** customer segmentation (no target). The audit uses `Response` (last campaign accepted, 14.9%) as a target so the leakage and imbalance checks run.

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 16.8 s with 304 MB peak memory; the audit took 3.3 s with 216 MB.

## What we tested
1. Loading with `load_table` (delimiter detection) and the quality checks with `id_column="ID"`.
2. Run A: `AIDataFacade(task="clustering")` on the whole table, k-means for k = 2…6: what the library keeps, holds back and drops.
3. Run B: a deliberate 8-column feature set (income, age, total spend, total purchases, recency, web visits, children): k-means for k = 2…6, DBSCAN (`eps=0.8`) and agglomerative (k = 4).
4. Segment profiles of the k = 4 partition with `profile_segments`.

## Results
| Run | Model | k | silhouette | Davies–Bouldin | Calinski–Harabasz |
|---|---|---|---|---|---|
| A: whole table | k-means | 2 | 0.247 | 1.82 | 588 |
| A: whole table | k-means | 4 | 0.172 | 2.15 | 352 |
| B: 8 chosen features | k-means | 2 | **0.290** | 1.41 | 1011 |
| B: 8 chosen features | k-means | 4 | 0.231 | 1.59 | 694 |
| B: 8 chosen features | agglomerative | 4 | 0.204 | 1.58 | 596 |
| B: 8 chosen features | DBSCAN, eps 0.8 | 20 clusters + 730 noise rows | 0.034 | 1.14 | 145 |

- **Loading was right:** the tab delimiter was detected from a `.csv` file; constants were excluded from clustering, and `ID` and `Dt_Customer` were held back.
- **No k was chosen for us.** All three metrics prefer k = 2 here, and silhouettes of 0.2–0.3 describe weak structure; the library reports the numbers and does not rank them, as documented.
- **The k = 4 segments are readable:** low income / low spend young (mean income 30,342, spend 126), high income / high spend (78,281, 1,370), older mid income (61,156, 843), older low spend (41,107, 125).
- **Missed:** 182 customers are exact copies of another row apart from `ID`; neither the quality checks nor the audit said so, and every segment carries about 50 of them. See FINDINGS.md.

## ملخص بالعربي
- تقسيم 2,240 عميلًا لمتجر تجزئة إلى شرائح، دون هدف.
- المكتبة قرأت الملف المفصول بعلامات الجدولة تلقائيًا، واستبعدت الأعمدة الثابتة، وأوقفت عمود المعرّف وعمود التاريخ.
- لم تختر المكتبة عدد الشرائح نيابة عنا، وعرضت المقاييس الثلاثة بأمانة؛ والبنية ضعيفة (silhouette بين 0.2 و0.3).
- فاتها أن 182 عميلًا نسخة مطابقة لعملاء آخرين باستثناء رقم المعرّف.
- لم تنبّه إلى قيم غريبة مثل "YOLO" و"Absurd" في الحالة الاجتماعية، ولا إلى أن التاريخ بصيغة يوم-شهر-سنة.
