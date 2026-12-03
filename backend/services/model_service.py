from pathlib import Path
from threading import Lock
import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "models" / "model_pipeline.joblib"
_pipeline = None
_lock = Lock()


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        with _lock:
            if _pipeline is None:
                if not MODEL_PATH.exists():
                    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
                _pipeline = joblib.load(MODEL_PATH)
    return _pipeline


def predict(material: str, observation_date) -> float:
    row = pd.DataFrame([{
        "material": material,
        "observation_date": pd.Timestamp(observation_date or pd.Timestamp.today().date()),
        "location": "Delhi NCR",
        "currency": "INR",
        "unit": "kg",
    }])
    row["year"] = row["observation_date"].dt.year
    row["month"] = row["observation_date"].dt.month
    row["day_of_week"] = row["observation_date"].dt.day_of_week
    return float(get_pipeline().predict(row)[0])

