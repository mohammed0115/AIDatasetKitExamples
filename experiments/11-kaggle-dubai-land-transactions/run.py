import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 11: AIDatasetKit on Arabic + English open data: Dubai Land Department transactions
(Kaggle alexefimik, CC0). Subset: the 25,801 sales registered January-March 2023 (see download.sh).

Every category is published twice, in Arabic (*_ar) and English (*_en). Tests: UTF-8 and cp1256 loading,
Arabic headers, whether the bilingual 1:1 pairs are noticed, whether the Arabic and the English copy of the
same features give the same model, dd-mm-yyyy dates, and a product leak: actual_worth = procedure_area x
meter_sale_price. Run download.sh first. Data dir: $AIDK_DATA (default ./data).
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from pathlib import Path
from aidatasetkit.ingestion import LoadOptions, load_table
from aidatasetkit.preprocessing import PreprocessingConfig
from aidatasetkit.profiling import DataProfiler, DataQualityInspector

D = os.environ.get("AIDK_DATA", "data")
t0 = load_table(Path(f"{D}/sales_2023.csv"))          # defaults: only empty cells are missing
text_numbers = [c for c in t0.frame.columns if t0.frame[c].dtype != "float64" and c in ("actual_worth", "rent_value", "project_number")]
# The export writes missing values as the word "null"; the loader keeps them as text unless told otherwise.
t = load_table(Path(f"{D}/sales_2023.csv"), options=LoadOptions(na_values=("null",)))
ref = pd.read_csv(f"{D}/sales_2023.csv")
out = {"default_load_numeric_columns_as_text": text_numbers, "default_load_warning_count": len(t0.metadata.warnings),
       "default_load_warning_example": t0.metadata.warnings[0] if t0.metadata.warnings else None}
f = t.frame
out["target_missing_rows_dropped"] = int(f.actual_worth.isna().sum())
f = f[f.actual_worth.notna()].reset_index(drop=True); ref = ref[ref.actual_worth.notna()].reset_index(drop=True)
out.update({"rows": len(f), "columns": f.shape[1], "encoding": t.metadata.encoding, "load_warnings": list(t.metadata.warnings),
       "arabic_cells_identical_to_pandas": bool((f["area_name_ar"].fillna("") == ref["area_name_ar"].fillna("")).all()),
       "example_ar": f.area_name_ar.iloc[0]})

# cp1256 round trip: the Arabic columns written as Arabic Windows would write them.
ar_cols = ["area_name_ar", "property_type_ar", "property_usage_ar", "procedure_name_ar"]
cp = Path(f"{D}/arabic_cp1256.csv"); f[ar_cols + ["actual_worth"]].head(2000).to_csv(cp, index=False, encoding="cp1256")
def try_load(**kw):
    try:
        tb = load_table(cp, options=LoadOptions(**kw)) if kw else load_table(cp)
        return {"encoding": tb.metadata.encoding, "same_text": bool((tb.frame.area_name_ar == f.area_name_ar.head(2000)).all())}
    except Exception as e:
        return f"{type(e).__name__}: {str(e)[:200]}"
out["cp1256_default"] = try_load(); out["cp1256_detect"] = try_load(detect_encoding=True); out["cp1256_named"] = try_load(encoding="cp1256")

# Bilingual pairs: is every *_ar a 1:1 relabelling of its *_en twin?
pairs = [(c, c[:-3] + "_en") for c in f.columns if c.endswith("_ar") and c[:-3] + "_en" in f.columns]
out["bilingual_pairs"] = {ar: bool(f[[ar, en]].dropna().drop_duplicates().groupby(ar).size().max() == 1 and
                                   f[[ar, en]].dropna().drop_duplicates().groupby(en).size().max() == 1) for ar, en in pairs}
out["product_leak_check"] = float(np.nanmedian(np.abs(f.procedure_area * f.meter_sale_price / f.actual_worth - 1)))
f["log_worth"] = np.log10(f.actual_worth)

prof = DataProfiler().profile(f)
q = DataQualityInspector().inspect(f, profile=prof, target="actual_worth", id_column="transaction_id")
out["quality"] = [(i.severity.value, i.code, i.column, i.message[:170]) for i in q.issues
                  if i.code not in ("possible_outliers", "zero_values", "missing_values", "high_cardinality")]
out["quality_counts"] = pd.Series([i.code for i in q.issues]).value_counts().to_dict()
out["date_kind"] = prof.column("instance_date").detected_kind.value
print(json.dumps(out, indent=1, ensure_ascii=False, default=str))

base = ["procedure_name", "property_type", "property_sub_type", "property_usage", "reg_type", "area_name",
        "nearest_landmark", "nearest_metro", "nearest_mall", "rooms"]
num = ["has_parking", "procedure_area", "no_of_parties_role_1", "no_of_parties_role_2", "no_of_parties_role_3"]
onehot = PreprocessingConfig(high_cardinality_policy="onehot")
def cv(label, frame, target, cfg=None, model="hist_gradient_boosting"):
    t = time.time()
    r = a.cross_validate(frame, target=target, model=model, task="regression", metrics=["mae", "r2"], preprocessing_config=cfg)
    tr = r.folds[0].training
    row = {"run": label, "target": target, "model": r.model_name, "seconds": round(time.time() - t, 1),
           "held_back": list(tr.review_features), "transformed_features": tr.transformed_feature_count,
           "feature_names_sample": list(tr.feature_names[:4]), "leakage_signals": [str(s) for s in r.leakage.target_leakage_signals]}
    for s in r.summaries:
        row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4); row[s.name + "_baseline"] = round(s.baseline_mean, 4)
    print(json.dumps({k: v for k, v in row.items()}, ensure_ascii=False))
    return row

en = f[[c + "_en" for c in base] + num + ["log_worth"]]
ar = f[[c + "_ar" for c in base] + num + ["log_worth"]]
ar_headers = ar.rename(columns={"area_name_ar": "المنطقة", "property_type_ar": "نوع_العقار", "procedure_area": "المساحة",
                                "log_worth": "لوغاريتم_القيمة"})
out["cv"] = [
    cv("English columns, defaults", en, "log_worth"),
    cv("English columns, one-hot", en, "log_worth", onehot),
    cv("Arabic columns, one-hot", ar, "log_worth", onehot),
    cv("Arabic columns and Arabic headers, one-hot", ar_headers, "لوغاريتم_القيمة", onehot),
    cv("raw price + meter_sale_price (product leak)", f[[c + "_en" for c in base] + num + ["meter_sale_price", "actual_worth"]],
       "actual_worth", onehot),
    cv("log price + meter_sale_price (product leak)", en.assign(meter_sale_price=f.meter_sale_price), "log_worth", onehot),
]
json.dump(out, open("results.json", "w"), indent=2, ensure_ascii=False, default=str)
