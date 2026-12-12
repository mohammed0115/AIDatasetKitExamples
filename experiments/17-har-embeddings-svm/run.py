import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Experiment 17: PCA, UMAP and t-SNE, SVM against boosting, and fold-parallel speed on the HAR smartphone
data of experiment 06 (10,299 rows x 561 features, 30 subjects, 6 activities).

All supervised runs use 5 folds grouped by subject (the validation 06 showed to be honest). Tests: how many
components carry 90/95% of the variance; whether the 2-D embeddings separate the activities (silhouette of the
true labels in the embedding); SVC/linear SVC against HistGradientBoosting/LightGBM/XGBoost, and logistic
regression on raw features against PCA(95%) inside the folds; cross_validate time with n_jobs=1 and 4 and
against bare scikit-learn on the same folds (06-H6).
Data dir: $AIDK_DATA (default ./data); the data is the one experiment 06 downloads, never committed.
"""
import json, time, numpy as np, pandas as pd, aidatasetkit as a
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from aidatasetkit.decomposition import pca, plot_embedding, tsne_embedding, umap_embedding
from aidatasetkit.preprocessing import PreprocessingConfig

D = os.environ.get("AIDK_DATA", "data")
f = pd.concat([pd.read_csv(f"{D}/train.csv"), pd.read_csv(f"{D}/test.csv")], ignore_index=True)
X = f.drop(columns=["subject", "Activity"]); y = f["Activity"]
out = {"rows": len(f), "features": X.shape[1]}

t0 = time.time(); p = pca(X)
out["pca"] = {"seconds": round(time.time() - t0, 1), "n_components_90": p.n_components_90, "n_components_95": p.n_components_95,
              "first_10_ratio": [round(v, 4) for v in p.explained_variance_ratio[:10]],
              "skipped_columns": len(p.fit_params.get("skipped_columns", []))}
print(out["pca"])
sample = f.sample(n=3000, random_state=0).reset_index(drop=True)
out["embeddings"] = []
for name, fn in [("pca", lambda d: pca(d, n_components=2)), ("umap", umap_embedding), ("tsne", tsne_embedding)]:
    t0 = time.time()
    try:
        e = fn(sample.drop(columns=["subject", "Activity"]))
        sil = silhouette_score(e.embedding[:, :2], sample["Activity"])
        plot_embedding(e, labels=sample["Activity"].tolist(), path=f"{D}/../embedding_{name}.png", title=f"HAR {name}")
        out["embeddings"].append({"method": name, "seconds": round(time.time() - t0, 1), "silhouette_true_labels": round(float(sil), 4)})
    except Exception as ex:
        out["embeddings"].append({"method": name, "error": f"{type(ex).__name__}: {str(ex)[:300]}"})
    print(out["embeddings"][-1])

frame = f.copy()
def cv(label, model, params=None, cfg=None, n_jobs=None):
    t0 = time.time()
    try:
        r = a.cross_validate(frame, target="Activity", model=model, strategy="group", group_column="subject", n_splits=5,
                             metrics=["f1", "accuracy"], model_params=params, preprocessing_config=cfg, n_jobs=n_jobs)
        row = {"run": label, "model": r.model_name, "seconds": round(time.time() - t0, 1),
               "features_used": len(r.folds[0].training.feature_names)}
        for s in r.summaries:
            row[s.name] = round(s.mean, 4); row[s.name + "_std"] = round(s.std, 4)
        return row, r
    except Exception as ex:
        return {"run": label, "model": model, "error": f"{type(ex).__name__}: {str(ex)[:300]}"}, None

out["supervised"] = []
for label, model, params, cfg in [
    ("logistic regression", "logistic_regression", None, None),
    ("logistic regression on PCA 95% (fitted per fold)", "logistic_regression", None, PreprocessingConfig(decomposition="pca", n_components=0.95)),
    ("SVC (RBF, calibrated)", "svc", None, None),
    ("linear SVC (calibrated)", "linear_svc", None, None),
    ("HistGradientBoosting", "hist_gradient_boosting", None, None),
    ("LightGBM", "lightgbm", None, None),
    ("XGBoost", "xgboost", None, None),
]:
    row, r = cv(label, model, params, cfg); print(row); out["supervised"].append(row)
    if model == "logistic_regression" and cfg is None:
        lr_result = r

# 06-H6: the same folds with bare scikit-learn (scaler + logistic regression), and the kit with n_jobs=4.
Xn = X.to_numpy(); yn = y.to_numpy(); t0 = time.time(); bare = []
for fold in lr_result.folds:
    tr, te = fold.assignment.train_positions, fold.assignment.evaluation_positions
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42)).fit(Xn[tr], yn[tr])
    bare.append(f1_score(yn[te], m.predict(Xn[te]), average="macro"))
bare_s = time.time() - t0
row4, _ = cv("logistic regression, n_jobs=4", "logistic_regression", n_jobs=4)
out["speed"] = {"bare_sklearn_seconds": round(bare_s, 1), "kit_n_jobs_1_seconds": out["supervised"][0].get("seconds"),
                "kit_n_jobs_4_seconds": row4.get("seconds"), "bare_f1_macro": round(float(np.mean(bare)), 4),
                "kit_f1": out["supervised"][0].get("f1"), "same_f1_n_jobs_4": row4.get("f1") == out["supervised"][0].get("f1")}
print(out["speed"])
json.dump(out, open("results.json", "w"), indent=2, default=str)
