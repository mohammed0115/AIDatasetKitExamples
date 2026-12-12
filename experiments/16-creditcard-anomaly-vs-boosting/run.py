import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 16: unsupervised anomaly detection against supervised boosting on the credit-card fraud data
of experiment 02 (Kaggle mlg-ulb, 0.17% fraud).

Same deterministic 50% sample as 02. Isolation Forest and the torch autoencoder see no labels; their scores
are compared with the fraud flag afterwards (ROC-AUC, average precision, recall in the top 1%). The
supervised side runs on 3 stratified folds: logistic regression, HistGradientBoosting at its defaults (the
02-F4 gap) and with the tuning that advice names, XGBoost, LightGBM and CatBoost.
Data dir: $AIDK_DATA (default ./data); the data is the one experiment 02 downloads, never committed.
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from sklearn.metrics import average_precision_score, roc_auc_score
from aidatasetkit.anomaly import detect_anomalies
from aidatasetkit.validation import tuning_advice

D = os.environ.get("AIDK_DATA", "data")
full = pd.read_csv(f"{D}/creditcard.csv")
f = full.sample(frac=0.5, random_state=0).sort_values("Time").reset_index(drop=True)
del full
y = f["Class"].to_numpy()
out = {"rows": len(f), "frauds": int(y.sum()), "anomaly": [], "supervised": []}
X = f.drop(columns=["Class", "Time"])

for method, params in [("isolation_forest", {}), ("autoencoder", {"max_epochs": 30, "max_seconds": 600})]:
    t0 = time.time()
    try:
        r = detect_anomalies(X, method=method, contamination=0.01, **params)
        s = r.scores.to_numpy(); top = np.argsort(-s)[: int(0.01 * len(s))]
        row = {"method": method, "seconds": round(time.time() - t0, 1), "roc_auc": round(roc_auc_score(y, s), 4),
               "average_precision": round(average_precision_score(y, s), 4),
               "recall_top_1pct": round(float(y[top].sum() / y.sum()), 4),
               "precision_top_1pct": round(float(y[top].mean()), 4),
               "top_columns_of_flagged_frauds": pd.Series([r.contributions[i][0][0] for i in r.flagged if y[i]]).value_counts().head(5).to_dict()}
    except Exception as e:
        row = {"method": method, "error": f"{type(e).__name__}: {str(e)[:300]}"}
    print(row); out["anomaly"].append(row)

results = []
def cv(label, model, params=None):
    t0 = time.time()
    try:
        r = a.cross_validate(f.drop(columns=["Time"]), target="Class", model=model, positive_label=1, n_splits=3,
                             strategy="stratified", metrics=["f1", "average_precision", "roc_auc"], model_params=params)
        results.append(r)
        row = {"run": label, "model": r.model_name, "seconds": round(time.time() - t0, 1)}
        for s in r.summaries:
            row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4)
    except Exception as e:
        row = {"run": label, "model": model, "error": f"{type(e).__name__}: {str(e)[:300]}"}
    print(row); out["supervised"].append(row)

cv("logistic regression", "logistic_regression")
cv("HGB defaults", "hist_gradient_boosting")
out["advice_after_defaults"] = list(tuning_advice(results))
cv("HGB tuned (lr 0.05, 15 leaves, balanced)", "hist_gradient_boosting",
   {"learning_rate": 0.05, "max_leaf_nodes": 15, "class_weight": "balanced"})
cv("XGBoost", "xgboost"); cv("LightGBM", "lightgbm"); cv("CatBoost", "catboost")
print(out["advice_after_defaults"])
json.dump(out, open("results.json", "w"), indent=2, default=str)
