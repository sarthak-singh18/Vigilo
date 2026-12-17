import os
import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from model import RANGES, make_data, train

if not os.path.exists("model.joblib"):
    train()
bundle = joblib.load("model.joblib")
model, targets = bundle["model"], bundle["targets"]
ADVICE = {"cgpa": "Prioritise core subjects this semester", "dsa_solved": "Solve 3 DSA problems a day, by topic",
          "aptitude": "Take two timed aptitude tests a week", "mock_interview": "Book a weekly mock interview",
          "projects": "Ship one deployed project", "attendance": "Raise class attendance",
          "communication": "Practise explaining solutions aloud"}

class Profile(BaseModel):
    cgpa: float = Field(ge=5, le=10)
    dsa_solved: float = Field(ge=0, le=600)
    aptitude: float = Field(ge=20, le=100)
    mock_interview: float = Field(ge=0, le=10)
    projects: float = Field(ge=0, le=5)
    attendance: float = Field(ge=40, le=100)
    communication: float = Field(ge=1, le=10)

def gaps(row):
    out = {k: max(0, (targets[k] - row[k]) / (hi - lo)) for k, (lo, hi) in RANGES.items()}
    return {k: round(float(v) * 100, 1) for k, v in out.items()}

app = FastAPI(title="Vigilo")

@app.post("/api/predict")
def predict(p: Profile):
    row = p.model_dump()
    X = pd.DataFrame([row])[list(RANGES)]
    probs = dict(zip(model.classes_, model.predict_proba(X)[0].round(3).tolist()))
    g = gaps(row)
    top = [k for k in sorted(g, key=g.get, reverse=True) if g[k] > 0][:3]
    return {"tier": model.predict(X)[0], "probabilities": probs, "gaps": g, "actions": [ADVICE[k] for k in top]}

@app.get("/api/cohort")
def cohort():
    X = make_data(200, seed=7)[list(RANGES)]
    tiers = pd.Series(model.predict(X)).value_counts().to_dict()
    avg = pd.DataFrame([gaps(r) for r in X.to_dict("records")]).mean().round(1).to_dict()
    return {"tiers": tiers, "gaps": avg, "metrics": bundle["metrics"]}

if os.path.isdir("static"):
    app.mount("/", StaticFiles(directory="static", html=True))
