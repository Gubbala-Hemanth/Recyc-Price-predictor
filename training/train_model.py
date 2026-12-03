"""Train, compare, tune, explain, and persist the recyclable-price model.

The supplied dataset is intentionally small. The script therefore reports the
experimental results without presenting them as a reliable market forecast.
"""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (AdaBoostRegressor, GradientBoostingRegressor,
                              RandomForestRegressor, VotingRegressor)
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import (GridSearchCV, KFold, cross_val_score,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw" / "sscrap-genuine-price-history.csv"
PROCESSED = ROOT / "dataset" / "processed" / "recyclable_material_prices.csv"
MODEL = ROOT / "models" / "model_pipeline.joblib"
METRICS = ROOT / "models" / "model_metrics.json"
ANALYSIS = ROOT / "models" / "error_analysis.csv"
IMPORTANCE = ROOT / "models" / "permutation_importance.csv"


def load_data():
    source = pd.read_csv(RAW)
    source["observation_date"] = pd.to_datetime(source["Effective date/time"])
    source["material"] = source["Material"].replace({"A4 Paper": "Paper"})
    source["price_inr_per_kg"] = source["New verified rate"].astype(float)
    source["currency"] = "INR"
    source["unit"] = "kg"
    source["source_url"] = "https://www.sscrap.com/scrap-price-index/"
    source["source_type"] = "verified Delhi NCR pickup rate"
    data = source[["observation_date", "material", "Location", "currency", "unit", "price_inr_per_kg", "source_url", "source_type"]].rename(columns={"Location": "location"})
    data["year"] = data["observation_date"].dt.year
    data["month"] = data["observation_date"].dt.month
    data["day_of_week"] = data["observation_date"].dt.day_of_week
    return data


def make_preprocessor():
    categorical = ["material", "location", "currency", "unit"]
    numeric = ["year", "month", "day_of_week"]
    return ColumnTransformer([
        ("categorical", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical),
        ("numeric", SimpleImputer(strategy="median"), numeric),
    ])


def pipeline(estimator):
    return Pipeline([("preprocessor", make_preprocessor()), ("model", estimator)])


def metrics(y_true, prediction):
    mse = mean_squared_error(y_true, prediction)
    return {"MAE": float(mean_absolute_error(y_true, prediction)), "MSE": float(mse), "RMSE": float(np.sqrt(mse)), "R2": float(r2_score(y_true, prediction))}


def main():
    data = load_data()
    # The combined multi-source file is produced by prepare_dataset.py. Keep
    # training focused on the compatible SScrap INR/kg target subset.
    features = ["material", "location", "currency", "unit", "year", "month", "day_of_week"]
    X, y = data[features], data["price_inr_per_kg"]
    # Three partitions are required by the assessment. The small sample means
    # these metrics are illustrative and should be interpreted cautiously.
    X_train, X_holdout, y_train, y_holdout = train_test_split(X, y, test_size=0.36, random_state=42)
    X_validation, X_test, y_validation, y_test = train_test_split(X_holdout, y_holdout, test_size=0.5, random_state=42)
    result = {"dataset": {"rows": len(data), "train_rows": len(X_train), "validation_rows": len(X_validation), "test_rows": len(X_test), "duplicates": int(data.duplicated().sum()), "missing_values": int(data.isna().sum().sum())}, "feature_selection": {"retained": features, "removed": ["source_url", "source_type", "source_file", "previous_verified_rate"], "reason": "provenance and identifier fields are not prediction inputs"}, "models": {}}

    estimators = {
        "baseline_dummy": DummyRegressor(strategy="mean"),
        "linear_regression": LinearRegression(),
        "decision_tree": DecisionTreeRegressor(max_depth=5, random_state=42),
        "random_forest": RandomForestRegressor(n_estimators=200, max_depth=6, random_state=42),
        "gradient_boosting": GradientBoostingRegressor(random_state=42),
        "adaboost": AdaBoostRegressor(n_estimators=100, random_state=42),
    }
    fitted = {}
    for name, estimator in estimators.items():
        model = pipeline(estimator).fit(X_train, y_train)
        fitted[name] = model
        result["models"][name] = metrics(y_validation, model.predict(X_validation))

    search = GridSearchCV(
        pipeline(RandomForestRegressor(random_state=42)),
        {"model__n_estimators": [100, 200], "model__max_depth": [3, 6, None], "model__min_samples_leaf": [1, 2]},
        cv=KFold(n_splits=3, shuffle=True, random_state=42), scoring="neg_root_mean_squared_error", n_jobs=-1,
    ).fit(X_train, y_train)
    result["tuning"] = {"method": "GridSearchCV", "best_params": search.best_params_, "best_cv_rmse": float(-search.best_score_), "validation_metrics": metrics(y_validation, search.predict(X_validation))}

    voting = pipeline(VotingRegressor([("rf", RandomForestRegressor(n_estimators=100, random_state=42)), ("gbr", GradientBoostingRegressor(random_state=42)), ("ada", AdaBoostRegressor(n_estimators=50, random_state=42))])).fit(X_train, y_train)
    result["models"]["voting_ensemble"] = metrics(y_validation, voting.predict(X_validation))
    result["ensemble_members"] = ["random_forest", "gradient_boosting", "adaboost"]
    member_predictions = pd.DataFrame({name: fitted[name].predict(X_validation) for name in ["random_forest", "gradient_boosting", "adaboost"]})
    result["diversity"] = {"member_prediction_correlation": member_predictions.corr().round(4).to_dict() if len(X_validation) >= 3 else None, "mean_pairwise_disagreement": float(member_predictions.diff(axis=1).iloc[:, 1:].abs().mean().mean()), "note": "Correlation is omitted because the validation partition has only two rows." if len(X_validation) < 3 else ""}

    selected = search.best_estimator_
    # Evaluate on untouched test data before fitting the production artifact.
    test_prediction = selected.predict(X_test)
    final = selected.fit(X, y)
    result["untouched_test_metrics"] = metrics(y_test, test_prediction)
    result["final_model"] = "tuned_random_forest"
    result["interpretation"] = "Negative or unstable R2 values are possible because the supplied SScrap snapshot has 11 records and one effective date."
    cv_scores = cross_val_score(selected, X, y, cv=KFold(n_splits=5, shuffle=True, random_state=42), scoring="neg_root_mean_squared_error")
    result["cross_validation"] = {"folds": 5, "rmse_mean": float(-cv_scores.mean()), "rmse_std": float(cv_scores.std())}

    predictions = final.predict(X)
    errors = data[["observation_date", "material", "price_inr_per_kg"]].copy()
    errors["prediction"] = predictions
    errors["residual"] = errors["price_inr_per_kg"] - errors["prediction"]
    errors["absolute_error"] = errors["residual"].abs()
    errors.sort_values("absolute_error", ascending=False).to_csv(ANALYSIS, index=False)
    perm = permutation_importance(final, X, y, n_repeats=10, random_state=42, scoring="neg_root_mean_squared_error")
    pd.DataFrame({"feature": X.columns, "importance_mean": perm.importances_mean, "importance_std": perm.importances_std}).sort_values("importance_mean", ascending=False).to_csv(IMPORTANCE, index=False)
    joblib.dump(final, MODEL)
    METRICS.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
