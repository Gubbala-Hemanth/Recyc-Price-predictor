from fastapi.testclient import TestClient
from backend.app import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_available"] is True


def test_prediction():
    response = client.post("/predict", json={"material": "Copper", "weight_kg": 10, "observation_date": "2026-09-06"})
    assert response.status_code == 200
    body = response.json()
    assert body["predicted_price_per_kg_inr"] >= 0
    assert body["estimated_total_value_inr"] >= 0


def test_validation():
    assert client.post("/predict", json={"material": "Unknown", "weight_kg": 10}).status_code == 422
    assert client.post("/predict", json={"material": "Copper", "weight_kg": -1}).status_code == 422


def test_batch_prediction():
    response = client.post("/predict/batch", json={"items": [
        {"material": "Copper", "weight_kg": 10},
        {"material": "Plastic", "weight_kg": 20},
    ]})
    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 2
    assert body["total_estimated_value_inr"] == round(sum(item["estimated_total_value_inr"] for item in body["items"]), 2)


def test_analytics():
    response = client.get("/analytics")
    assert response.status_code == 200
    assert "models" in response.json()["metrics"]
    assert isinstance(response.json()["permutation_importance"], list)

