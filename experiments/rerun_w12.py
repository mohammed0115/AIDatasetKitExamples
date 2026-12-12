"""W12 re-run: one check per finding closed in Gen II W12, on the real data.

Usage: python -I rerun_w12.py <trials-dir>   (data in <trials-dir>/<exp>/data)
Prints one JSON object; counts and shares only, never cell values beyond
public category names (AQI buckets) shown under the opt-in reveal.
"""
import json, subprocess, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

import aidatasetkit as a
from aidatasetkit.core import KitConfig
from aidatasetkit.evidence import AuditBuilder
from aidatasetkit.profiling import DataProfiler, DataQualityInspector, TaskDetector
from aidatasetkit.profiling.date_inference import infer_strict_iso

T = Path(sys.argv[1])
out = {}


def data(exp):
    return T / exp / "data"


def leak_cols(report):
    return {str(i.column): i.details.get("signals") for i in report.by_code("possible_target_leakage")}


def step(name, fn):
    t = time.time()
    try:
        out[name] = fn()
    except Exception as e:  # report, keep going
        out[name] = {"error": f"{type(e).__name__}: {str(e)[:300]}"}
    out[name + "_seconds"] = round(time.time() - t, 1)
    print(name, "done", flush=True)


# 01-L2, 01-F1, 01-F2 ------------------------------------------------------- #
def exp01():
    d = data("santa-2026")
    atlas = pd.read_csv(d / "puzzle_structural_atlas.csv")
    bench = pd.read_csv(d / "solver_frontier_benchmarks.csv")
    m = atlas.merge(bench.drop(columns=["predicted_family", "new_targets", "analytical_lower_bound"]), on="puzzle_id")
    m = m.drop(columns=["puzzle_id", "split", "true_family", "design_tier", "difficulty_decile"])
    q = DataQualityInspector().inspect(m, target="steps_above_lb")
    flagged = leak_cols(q)
    target_named = [c for c in m.columns if "target" in c.lower()]
    clean = m.drop(columns=["verified_steps", "steps_per_target", "overhead_ratio"])
    r = a.cross_validate(clean, target="steps_above_lb", model="random_forest", task="regression", metrics=["mae", "r2"])
    from aidatasetkit.explain import permutation_importance
    pi = permutation_importance(clean, "random_forest", target="steps_above_lb", n_repeats=3)
    top = sorted(pi.importances, key=lambda f: f.rank)[:3]
    return {"columns_named_with_target": target_named,
            "flagged_columns_named_with_target": {c: flagged[c] for c in target_named if c in flagged},
            "real_leaks_flagged": {c: flagged.get(c) for c in ("verified_steps", "steps_per_target", "overhead_ratio")},
            "print_cross_validate": str(r).splitlines(),
            "permutation_importance_frame_form": {"n_rows": pi.to_dict()["n_rows"],
                                                  "top3": [(f.feature, round(f.importance, 3)) for f in top]}}


# 03-M3 --------------------------------------------------------------------- #
def exp03():
    f = pd.read_csv(data("03-kaggle-crop-recommendation") / "Crop_recommendation.csv")
    q = DataQualityInspector().inspect(f, target="label")
    return {str(i.column): {"outliers": i.details["outlier_count"],
                            "explained_by_target": i.details.get("explained_by_target", False),
                            "outside_own_class_fences": i.details.get("outside_own_class_fences")}
            for i in q.by_code("possible_outliers")}


# 05-T5, 05-T3 -------------------------------------------------------------- #
def exp05():
    raw = pd.read_csv(data("05-kaggle-pjm-energy") / "PJME_hourly.csv")
    iso = infer_strict_iso(raw)
    q = DataQualityInspector().inspect(raw)
    h = raw.assign(Datetime=pd.to_datetime(raw.Datetime))
    from aidatasetkit.trends import aggregate_by_period
    agg = aggregate_by_period(h, time_column="Datetime", frequency="month",
                                aggregations=[{"column": "PJME_MW", "fn": "sum", "name": "mwh"}])
    det = dict(agg.details)
    return {"strict_iso_columns": [(c.column, c.inferred_semantic_type, c.matched_count) for c in iso.columns],
            "high_cardinality_on_Datetime": any(i.column == "Datetime" for i in q.by_code("high_cardinality")),
            "sum_warnings": [w for w in agg.warnings if "for_sum" in w],
            "median_period_rows": det.get("median_period_rows"),
            "uneven_periods_first5": dict(list(det.get("uneven_periods", {}).items())[:5]),
            "duplicate_timestamps": det.get("duplicate_timestamps")}


# 06-H4, 06-H5 (and 02-F5, 07-S5): CLI ---------------------------------------- #
def cli(*args):
    p = subprocess.run([sys.executable, "-m", "aidatasetkit.cli", *args], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def exp06():
    d = data("06-kaggle-har-smartphones")
    har = d / "har_all.csv"
    if not har.exists():
        pd.concat([pd.read_csv(d / "train.csv"), pd.read_csv(d / "test.csv")], ignore_index=True).to_csv(har, index=False)
    code, refused = cli("audit", str(har), "--target", "Activity", "--output", str(T / "w12" / "har-refused"))
    code2, text = cli("audit", str(har), "--target", "Activity", "--max-input-bytes", "100000000",
                      "--output", str(T / "w12" / "har"), "--fail-on", "never")
    lines = [ln for ln in text.splitlines() if ln.startswith(("Findings", "Info:", "Needs review", "Verdict", "  - "))]
    return {"refusal": [ln for ln in refused.splitlines() if "limit" in ln][:2], "summary_lines": lines}


def limits02_07():
    _, r02 = cli("audit", str(data("02-kaggle-creditcard-fraud") / "creditcard.csv"), "--target", "Class",
                 "--output", str(T / "w12" / "cc"))
    _, r07 = cli("audit", str(data("07-kaggle-mexico-covid") / "Covid Data.csv"), "--target", "DATE_DIED",
                 "--max-input-bytes", "100000000", "--output", str(T / "w12" / "covid"))
    pick = lambda s: [ln for ln in s.splitlines() if "limit" in ln][:1]
    return {"02": pick(r02), "07": pick(r07)}


# 09-Q2, 09-Q6 (reveal), 09-Q5 is in run.py's drift output ------------------- #
def exp09():
    f = pd.read_csv(data("09-kaggle-india-air-quality") / "city_day.csv")
    lab = f[f.AQI_Bucket.notna()]
    out9 = {}
    for reveal in (False, True):
        cfg = KitConfig(reveal_category_labels=reveal)
        prof = DataProfiler(cfg).profile(lab)
        q = DataQualityInspector(cfg).inspect(lab, profile=prof, target="AQI_Bucket")
        tp = TaskDetector(cfg).detect(lab["AQI_Bucket"], target_name="AQI_Bucket")
        art = AuditBuilder().build(lab, profile=prof, quality=q, target=tp, kit_config=cfg)
        msgs = [x.message for x in art.findings if x.code == "class_imbalance"]
        out9[f"class_imbalance_message_reveal_{reveal}"] = msgs[:1]
        if not reveal:
            out9["high_cardinality_on_Date"] = any(i.column == "Date" for i in q.by_code("high_cardinality"))
    return out9


# 10-K5, 10-K6 -------------------------------------------------------------- #
def exp10():
    from aidatasetkit.ingestion import load_table
    from aidatasetkit.segmentation import profile_segments
    from sklearn.cluster import KMeans
    f = load_table(data("10-kaggle-customer-personality") / "marketing_campaign.csv").frame
    b = f[["Income", "Recency", "Kidhome", "Teenhome"]].dropna().reset_index(drop=True)
    labels = KMeans(4, n_init=10, random_state=0).fit_predict(b)
    prof = profile_segments(b, labels, value_columns=["Income"])
    res = {"profile_segments_frame_labels": [(p.segment, p.row_count) for p in prof]}
    for reveal in (False, True):
        cfg = KitConfig(reveal_category_labels=reveal)
        pr = DataProfiler(cfg).profile(f)
        q = DataQualityInspector(cfg).inspect(f, profile=pr, id_column="ID")
        art = AuditBuilder().build(f, profile=pr, quality=q, kit_config=cfg)
        res[f"constant_messages_reveal_{reveal}"] = [x.message for x in art.findings if x.code == "constant_column"]
    return res


# 13-D2 --------------------------------------------------------------------- #
def exp13():
    from aidatasetkit.ingestion import load_table
    raw = load_table(data("13-kaggle-uae-car-prices") / "DriveArabia_All_uae.csv").frame
    q = DataQualityInspector().inspect(raw)
    return {str(i.column): {k: round(v, 3) for k, v in i.details["pattern_shares"].items()}
            for i in q.by_code("possible_numeric_with_markup")}


# 04-C2 --------------------------------------------------------------------- #
def exp04():
    from aidatasetkit.preprocessing import PreprocessingConfig
    d = data("04-kaggle-uk-used-cars")
    f = pd.concat([pd.read_csv(p).assign(brand=p.stem) for p in sorted(d.glob("*.csv"))
                   if "unclean" not in p.stem], ignore_index=True, sort=False)
    f = f[["model", "year", "transmission", "mileage", "fuelType", "engineSize", "brand", "price"]].dropna()
    rows = {}
    for policy in ("review", "frequency"):
        r = a.cross_validate(f, target="price", model="hist_gradient_boosting", task="regression", metrics=["mae", "r2"],
                             preprocessing_config=PreprocessingConfig(high_cardinality_policy=policy))
        rows[policy] = {"mae": round(r.summary_for("mae").mean, 1), "r2": round(r.summary_for("r2").mean, 4),
                        "held_back": list(r.held_back_features), "inputs": list(r.folds[0].training.feature_names)[:12]}
    return rows


# 07-S3 / 08-B6 -------------------------------------------------------------- #
def exp08():
    f = pd.read_csv(data("08-kaggle-hotel-bookings") / "hotel_bookings.csv").sample(20000, random_state=0)
    feats = ["lead_time", "adults", "previous_cancellations", "booking_changes", "days_in_waiting_list",
             "adr", "total_of_special_requests", "reservation_status_date", "is_canceled"]
    g = f[feats].dropna()
    declared = ["reservation_status_date"]
    q = DataQualityInspector().inspect(g, target="is_canceled", available_after_outcome=declared)
    r = a.cross_validate(g, target="is_canceled", model="logistic_regression", positive_label=1,
                         available_after_outcome=declared, metrics=["f1"])
    return {"audit": [(i.severity.value, i.code, str(i.column)) for i in q.by_code("declared_post_outcome_column")],
            "cv_inputs_exclude_declared": "reservation_status_date" not in r.folds[0].training.input_columns,
            "cv_note": [n for n in r.validation_notes if "available_after_outcome" in n]}


# Gate 8 (W12) ---------------------------------------------------------------- #
def gate8():
    from aidatasetkit.core.exceptions import ConfigurationError, CrossValidationError
    from aidatasetkit.explain import permutation_importance
    from aidatasetkit.monitoring import detect_drift
    res = {}
    # D-141: a misspelt declaration on the hotel data is refused, not ignored.
    f = pd.read_csv(data("08-kaggle-hotel-bookings") / "hotel_bookings.csv").sample(5000, random_state=0)
    g = f[["lead_time", "adults", "adr", "reservation_status_date", "is_canceled"]].dropna()
    for name, call in [
        ("inspect", lambda: DataQualityInspector().inspect(g, target="is_canceled", available_after_outcome=["reservation_status_dat"])),
        ("cross_validate", lambda: a.cross_validate(g, target="is_canceled", model="logistic_regression", available_after_outcome=["reservation_status_dat"])),
    ]:
        try:
            call(); res[f"d141_typo_{name}"] = "accepted (BUG)"
        except (ConfigurationError, CrossValidationError) as e:
            res[f"d141_typo_{name}"] = f"{type(e).__name__}: {str(e)[:140]}"
    # D-135: HAR, 30 subjects; the frame form now plans group folds.
    d = data("06-kaggle-har-smartphones")
    har = pd.concat([pd.read_csv(d / "train.csv"), pd.read_csv(d / "test.csv")], ignore_index=True)
    cols = list(har.columns[:40]) + ["subject", "Activity"]
    ex = permutation_importance(har[cols], "logistic_regression", target="Activity", n_repeats=2)
    res["d135_har_caveats"] = [c for c in ex.guidance.caveats if "fold" in c or "group" in c]
    # D-133: India air quality, 2019 H1 vs H2 with importances (pollutants).
    aq = pd.read_csv(data("09-kaggle-india-air-quality") / "city_day.csv")
    ref = aq[aq.Date.str[:4] == "2019"]
    h1, h2 = ref[ref.Date < "2019-07-01"], ref[ref.Date >= "2019-07-01"]
    excl = ["Date", "AQI_Bucket", "City"]
    plain = detect_drift(h1, h2, exclude=excl)
    imp = {c: (1.0 if c == "PM2.5" else 0.01) for c in h1.columns if c not in excl}
    weighted = detect_drift(h1, h2, exclude=excl, feature_importance=imp)
    res["d133_seasonal"] = {"equal": (plain.severity, round(plain.median_psi, 3)),
                            "pm25_weighted": (weighted.severity, round(weighted.median_psi, 3)),
                            "pm25_psi": round(plain.feature("PM2.5").psi, 3)}
    return res


for name, fn in [("gate8", gate8), ("01", exp01), ("03", exp03), ("05", exp05), ("06", exp06), ("02_07_limits", limits02_07),
                 ("09", exp09), ("10", exp10), ("13", exp13), ("04", exp04), ("08", exp08)]:
    step(name, fn)
print(json.dumps(out, indent=1, default=str))
