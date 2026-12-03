# Project architecture

```text
Public datasets
  ├─ SScrap CSV: Delhi NCR, INR/kg, prediction target
  └─ Eurostat XLSX: EU27, EUR/tonne, separate analytics source
          ↓
training/prepare_dataset.py
          ↓
dataset/processed/recyclable_material_prices.csv
          ↓
training/train_model.py
          ↓
models/model_pipeline.joblib + model_metrics.json
          ↓
FastAPI backend/app.py
          ↓ JSON
React frontend
```

The model pipeline contains the categorical encoder, numeric imputer, date features, and Random Forest estimator together. This prevents preprocessing differences between training and API inference.

