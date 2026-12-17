"""Train and compare readiness models. Data is SYNTHETIC: replace make_data() with real records."""
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RANGES = {"cgpa": (5, 10), "dsa_solved": (0, 600), "aptitude": (20, 100), "mock_interview": (0, 10),
          "projects": (0, 5), "attendance": (40, 100), "communication": (1, 10)}
WEIGHTS = np.array([.15, .25, .15, .20, .10, .05, .10])
LABELS = ["unprepared", "at-risk", "ready"]

def make_data(n=3000, seed=42):
    rng = np.random.default_rng(seed)
    ability = rng.normal(0, 1, n)  # shared factor so features correlate
    df = pd.DataFrame({k: lo + (hi - lo) * np.clip(.5 + .17 * ability + rng.normal(0, .17, n), 0, 1)
                       for k, (lo, hi) in RANGES.items()})
    lo, hi = np.array(list(RANGES.values())).T
    score = ((df.values - lo) / (hi - lo)) @ WEIGHTS + rng.normal(0, .045, n)  # noise = unmeasured factors
    df["tier"] = np.select([score < .42, score < .60], LABELS[:2], LABELS[2])
    return df

def train():
    df = make_data()
    X, y = df[list(RANGES)], df["tier"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, stratify=y, random_state=42)
    models = {"logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
              "random_forest": RandomForestClassifier(n_estimators=150, min_samples_leaf=5, random_state=42)}
    cv = {k: cross_val_score(m, Xtr, ytr, cv=5, scoring="f1_macro").mean() for k, m in models.items()}
    best = max(cv, key=cv.get)  # chosen on training folds only, never on the test set
    model = models[best].fit(Xtr, ytr)
    pred = model.predict(Xte)
    metrics = {"model": best, "cv_f1": {k: round(float(v), 3) for k, v in cv.items()},
               "test_accuracy": round(float(accuracy_score(yte, pred)), 3),
               "test_f1": round(float(f1_score(yte, pred, average="macro")), 3),
               "confusion": confusion_matrix(yte, pred, labels=LABELS).tolist(), "data": "synthetic"}
    joblib.dump({"model": model, "targets": X[y == "ready"].median().to_dict(), "metrics": metrics}, "model.joblib")
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    train()
