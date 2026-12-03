# RecycPrice AI

RecycPrice AI is an educational end-to-end machine-learning application for estimating recyclable-material pickup rates and total selling value.

## Important data limitation

The supplied SScrap file contains 11 verified Delhi NCR pickup-rate records, currently covering one effective date. Additional public context datasets are included: Eurostat EU27 secondary-material indicators, a Korea Environment Corporation monthly recyclable-resource price survey, and USGS iron-and-steel scrap historical statistics. These sources retain their original currencies, units, and geographies and are not silently mixed into the INR/kg prediction target. The application is therefore a working demonstration of regression and deployment, not a reliable long-term market forecaster.

## Stack

- Python, Pandas, NumPy, scikit-learn, Joblib
- FastAPI and Pydantic
- React, Vite, Recharts
- Jupyter Notebook

## Setup

```powershell
& .venv\Scripts\Activate.ps1
pip install -r requirements.txt
& .venv\Scripts\python.exe training\prepare_dataset.py
& .venv\Scripts\python.exe training\train_model.py
```

## Run the API

```powershell
& .venv\Scripts\python.exe -m uvicorn backend.app:app --reload
```

Open `http://localhost:8000/docs` for interactive API documentation.

## Deployment guidance

For the frontend, use Vercel, Netlify, or any static hosting provider. Set `VITE_API_URL` to the deployed backend URL before building. For the backend, use Render, Railway, Azure App Service, or an equivalent Python service. Start it with `uvicorn backend.app:app --host 0.0.0.0 --port $PORT` and ensure `models/model_pipeline.joblib` is included in the deployed artifact. Configure CORS to allow the deployed frontend origin before production use. A live deployment is not claimed until it has been independently tested.

## Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

The frontend uses `VITE_API_URL` when set; otherwise it calls `http://localhost:8000`.

## Run tests

```powershell
& .venv\Scripts\python.exe -m pytest -q
```

## Notebook

Open `notebooks/final_ml_project.ipynb` in Jupyter or VS Code. It documents inspection, cleaning, EDA, model comparison, cross-validation, explainability, limitations, and model persistence.

## Architecture

React browser → FastAPI `/predict` → saved scikit-learn pipeline → JSON result → React result card.

See [docs/dataset_documentation.md](docs/dataset_documentation.md) and [docs/project_architecture.md](docs/project_architecture.md).
See [docs/requirement_checklist.md](docs/requirement_checklist.md) and [docs/project_report.md](docs/project_report.md).

