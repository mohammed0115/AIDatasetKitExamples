# Experiment 07: COVID-19 patients in Mexico (sentinel-coded missing data, health)

- **Data:** Kaggle [`meirnizri/covid19-dataset`](https://www.kaggle.com/datasets/meirnizri/covid19-dataset) v1, CC0. Attribution: "COVID-19 Dataset" by Meir Nizri, Kaggle, from Mexican government open data (Secretaría de Salud). Run `./download.sh`; the data is not committed. Rows are anonymous patients: no names, no identifiers, no addresses.
- **Rows:** 1,048,575 patients × 21 columns. That is above this machine's ~300k-row budget, so `run.py` and the audit use a deterministic sample of 200,000 rows (`.sample(n=200_000, random_state=0)`).
- **Shape:** yes/no answers coded 1/2; missing values coded **97** (not applicable), **98** (unknown) and **99** (not specified): 82% of `INTUBED` and `ICU`, 50% of `PREGNANT` (every male). `DATE_DIED` is `dd/mm/yyyy` for deaths and `9999-99-99` for survivors.
- **Target:** `died` = `DATE_DIED != "9999-99-99"` (7.3% of the sample).

**Library:** AIDatasetKit `73bee55`. **Machine:** shared CPU laptop (4 cores, 7 GB RAM). `run.py` took 169.9 s with 587 MB peak memory; the audit took 23.3 s with 527 MB (on the sample; the full file is refused first, as shown in `audit.sh`).

## What we tested
1. Quality checks and the audit with `died` as the target and `DATE_DIED` still present.
2. 5-fold `cross_validate` (positive class "yes"): hist gradient boosting and logistic regression on admission-time columns with the codes as published, then with 97/98/99 mapped to missing; then with the in-hospital columns `INTUBED` and `ICU` added; then with `DATE_DIED`.

## Results
| Inputs (5-fold) | model | F1 | ROC-AUC | baseline F1 / AUC |
|---|---|---|---|---|
| admission-time, codes as published | hist gradient boosting | 0.529 | 0.959 | 0.000 / 0.500 |
| admission-time, 97/98/99 → missing | hist gradient boosting | 0.528 | 0.959 | 0.000 / 0.500 |
| admission-time, codes as published | logistic regression | 0.468 | 0.948 | 0.000 / 0.500 |
| admission-time, 97/98/99 → missing | logistic regression | **0.498** | **0.953** | 0.000 / 0.500 |
| + `INTUBED`, `ICU` (after admission) | hist gradient boosting | 0.610 | 0.967 | not flagged |
| + `DATE_DIED` (the target's source) | hist gradient boosting | 0.610 | 0.967 | flagged, and held back |

- **The sentinel codes were invisible.** The quality report found zero missing values. It raised multicollinearity warnings on `SEX`/`PREGNANT` (VIF 59.6) and `INTUBED`/`ICU` (VIF 599 and 567), which are the codes' footprint (`PREGNANT` = 97 exactly for men; `ICU` = 97 exactly for outpatients), without naming the cause. Mapping the codes to missing helped the linear model (F1 +0.03) and changed nothing for the trees.
- **The obvious leak was caught; the subtle ones were not.** `DATE_DIED` was flagged (`deterministic_mapping`) and, being high-cardinality text, held back. `INTUBED` and `ICU` (recorded after admission) raise F1 from 0.529 to 0.610 with no flag; the library documents that it cannot know when a column becomes available. `CLASIFFICATION_FINAL` was flagged only because its name contains "FINAL"; in the data, its class 2 (350 patients) died in 100% of cases.
- **The audit's verdict buries the leak.** It lists six multicollinearity decisions first; `possible_target_leakage on DATE_DIED` is in the "... and 3 more, in audit.json" tail, and none of the five key issues mentions it.
- **Duplicate advice is wrong for coarse categorical data.** 66.7% of the rows repeat an earlier row: different patients with the same answers. The library called this leakage ("152,170 evaluation rows duplicated in training") and advised removing duplicates, which would discard two-thirds of the patients.

## ملخص بالعربي
- بيانات مرضى كوفيد-19 في المكسيك (مجهولة الهوية)، والهدف التنبؤ بالوفاة.
- القيم المفقودة مكتوبة كرموز 97 و98 و99، والمكتبة لم تتعرف عليها إطلاقًا وقالت إنه لا توجد قيم مفقودة.
- اكتشفت المكتبة عمود تاريخ الوفاة كتسريب، لكنها لم تكتشف عمودي التنفس الصناعي والعناية المركزة اللذين يُعرفان بعد دخول المستشفى.
- اعتبرت تكرار الصفوف (67%) تسريبًا ونصحت بحذفها، مع أنها لمرضى مختلفين لهم الإجابات نفسها.
- النموذج الخطي تحسّن عندما حوّلنا الرموز إلى قيم مفقودة يدويًا.
