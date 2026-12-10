"""Cross-check for finding F4: plain scikit-learn HistGradientBoostingClassifier on the same 50% sample and folds
(StratifiedKFold(5, shuffle=True, random_state=42)) as run.py. Not part of the library run."""
import os, pandas as pd, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, f1_score
full = pd.read_csv(os.path.join(os.environ.get("AIDK_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")), "creditcard.csv"))
f = full.sample(frac=0.5, random_state=0).sort_values("Time").reset_index(drop=True); del full
X, y = f.drop(columns="Class").to_numpy(), f.Class.to_numpy()
for es in ("auto", False):
    aucs, f1s = [], []
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=42).split(X, y):
        m = HistGradientBoostingClassifier(random_state=42, early_stopping=es).fit(X[tr], y[tr])
        p = m.predict_proba(X[te])[:, 1]; aucs.append(roc_auc_score(y[te], p)); f1s.append(f1_score(y[te], p >= .5))
    print("early_stopping", es, "auc", np.round(aucs, 3), round(np.mean(aucs), 4), "f1", round(np.mean(f1s), 4))
