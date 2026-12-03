# CA4 requirement checklist

This checklist maps the instructor document to project evidence.

| Requirement | Evidence | Status |
|---|---|---|
| Public data and provenance | `dataset/raw/`, `docs/dataset_documentation.md` | Complete |
| Validation split | `training/train_model.py` | Complete |
| Baseline model | `DummyRegressor` in `training/train_model.py` | Complete |
| Four or more ML models | Linear, tree, RF, Gradient Boosting, AdaBoost | Complete |
| GridSearchCV | `training/train_model.py` and `models/model_metrics.json` | Complete |
| Ensemble learning | RF, AdaBoost, Gradient Boosting, Voting | Complete |
| Feature selection | Explicit retained/removed feature decision in training documentation | Complete |
| Permutation importance | `models/permutation_importance.csv` | Complete |
| Residual/error analysis | `models/error_analysis.csv` | Complete |
| Model persistence | `models/model_pipeline.joblib` | Complete |
| API and UI | `backend/`, `frontend/` | Complete |
| Architecture diagram | `docs/architecture.svg` | Complete |
| Technical report | `docs/project_report.md` | Complete as editable report source; export to PDF/DOCX for submission |
| Deployment guidance | `README.md` | Complete as deployment preparation; no live deployment claimed |
| Dataset limitation | `README.md`, `docs/dataset_documentation.md` | Complete and explicitly disclosed |

The model target remains the 11-record SScrap INR/kg subset. The other public sources expand analysis and documentation but are not silently mixed into that target.
