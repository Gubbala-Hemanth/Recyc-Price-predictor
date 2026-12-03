from pathlib import Path
import csv
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.schemas import (BatchPredictionRequest, BatchPredictionResponse,
                             PredictionRequest, PredictionResponse)
from backend.services.model_service import MODEL_PATH, get_pipeline, predict


app = FastAPI(title="RecycPrice AI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "model_available": MODEL_PATH.exists()}


@app.get("/analytics")
def analytics():
    metrics_path = MODEL_PATH.with_name("model_metrics.json")
    importance_path = MODEL_PATH.with_name("permutation_importance.csv")
    if not metrics_path.exists():
        raise HTTPException(status_code=503, detail="Analytics metrics are unavailable")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    importance = []
    if importance_path.exists():
        with importance_path.open(encoding="utf-8", newline="") as file:
            importance = list(csv.DictReader(file))
    return {"metrics": metrics, "permutation_importance": importance}


@app.post("/predict", response_model=PredictionResponse)
def make_prediction(request: PredictionRequest):
    try:
        price = predict(request.material, request.observation_date)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail="Trained model is unavailable") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Prediction failed") from exc
    return PredictionResponse(
        material=request.material,
        weight_kg=request.weight_kg,
        predicted_price_per_kg_inr=round(max(price, 0), 2),
        estimated_total_value_inr=round(max(price, 0) * request.weight_kg, 2),
        source_scope="SScrap verified Delhi NCR pickup-rate records; INR/kg",
        limitations=[
            "This is an estimate of a documented pickup rate, not a guaranteed transaction quote.",
            "The public source currently has sparse observations and does not support grade or quality modelling.",
            "The prediction should not be interpreted as a confidence probability.",
        ],
    )


@app.post("/predict/batch", response_model=BatchPredictionResponse)
def make_batch_prediction(request: BatchPredictionRequest):
    predictions = [make_prediction(item) for item in request.items]
    return BatchPredictionResponse(
        items=predictions,
        total_estimated_value_inr=round(sum(item.estimated_total_value_inr for item in predictions), 2),
    )

