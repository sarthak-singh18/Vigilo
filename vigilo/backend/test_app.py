from fastapi.testclient import TestClient
from app import app
from model import RANGES

client = TestClient(app)

def post(i):
    return client.post("/api/predict", json={k: v[i] for k, v in RANGES.items()})

def test_extremes():
    assert post(0).json()["tier"] == "unprepared"
    assert post(1).json()["tier"] == "ready"

def test_rejects_bad_input():
    assert client.post("/api/predict", json={"cgpa": 20}).status_code == 422
