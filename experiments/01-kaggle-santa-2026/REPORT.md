# Experiment 01: Santa 2026 Puzzle Structure Atlas

- **Data:** Kaggle `pablodiegoo/santa-2026-puzzle-structure-atlas` v6, CC0. Run `./download.sh`; the data is not committed.
- **Rows and features:** 1,000 scored puzzles, joined from the structural atlas (43 columns) and the solver benchmarks.
- **Target:** `steps_above_lb`, the steps a verified solution needs above the analytical lower bound.

**Library:** AIDatasetKit `73bee55`. **Machine:** CPU laptop. The audit took 5.6 s with 196 MB peak memory. Each cross-validation run took 7–21 s.

## What we tested
1. A full dataset audit, with three solution-derived columns deliberately left in (`./audit.sh`).
2. 5-fold cross-validation of a baseline against two models, with and without the leaky columns (`run.py`, `results.json`).

## Results
- **Structure predicts difficulty well.** With legitimate features only, random forest reaches MAE 5.05 against a 50.37 baseline (R² 0.983). The strongest signals are target magnitudes, such as `log10_median_target` (|r| 0.91), and the number of clusters (0.87).
- **Leakage would have faked a near-perfect model:** MAE 0.68 and R² 0.9995 with the solution-derived columns in.
- **The library caught 2 of the 3 leaky columns.** It missed `overhead_ratio`, and it raised 8 name-based false alarms. See FINDINGS.md.

## ملخص بالعربي
- المكتبة كشفت عمودين من ثلاثة أعمدة مسرّبة، وفاتها الثالث (`overhead_ratio`).
- أعطت ثمانية إنذارات كاذبة سببها أن أسماء الأعمدة فيها كلمة "target".
- لو تُركت الأعمدة المسرّبة، كانت النتيجة ستبدو أفضل بسبع مرات ونصف، وهي نتيجة وهمية.
- بالخصائص السليمة، يتنبأ النموذج بصعوبة اللغز بدقة عالية: معامل التحديد R² يساوي 0.98.
- كل عيب مسجّل في FINDINGS.md، وتُعاد التجربة بعد كل إصلاح.

## Re-runs after fixes
| Date | AIDatasetKit commit | L1 | L2 | L3 | Notes |
|---|---|---|---|---|---|
| 2026-12-10 | 73bee55 | ❌ | ❌ | ❌ | first run |
