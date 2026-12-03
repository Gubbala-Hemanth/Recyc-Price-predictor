# RecycPrice AI — CA4 Project Report

## Abstract

RecycPrice AI is a supervised regression application that estimates documented recyclable-material pickup rates and calculates the estimated value of a supplied weight. It combines a reproducible scikit-learn pipeline, FastAPI backend, and React interface.

## Problem and objective

Scrap sellers need a quick estimate of the value of material they hold. The system predicts an estimated price per kilogram and multiplies it by the user-provided weight. The prediction target is the SScrap verified Delhi NCR pickup rate in INR/kg.

## Data sources

The project preserves four public sources: SScrap Delhi NCR pickup rates, Eurostat EU27 secondary-material indicators, Korea Environment Corporation regional recyclable-resource prices, and USGS iron-and-steel scrap historical statistics. They have different currencies, units, geographies, and definitions, so the model target uses only the compatible SScrap subset. Details are in [dataset documentation](dataset_documentation.md).

## Methodology

The workflow performs data inspection, missing-value and duplicate checks, date feature engineering, categorical encoding, three-way train/validation/test partitioning, baseline comparison, multiple regression models, GridSearchCV tuning, ensemble learning, permutation importance, residual analysis, and final pipeline persistence.

## Models and evaluation

The experiment compares Linear Regression, Decision Tree, Random Forest, Gradient Boosting, AdaBoost, and a Voting ensemble. Results are generated from actual runs and stored in `models/model_metrics.json`; no performance claim is made without a measured metric.

## Explainability and errors

Permutation importance is saved in `models/permutation_importance.csv`. Residuals and highest-error observations are saved in `models/error_analysis.csv`. These describe associations and error patterns; they do not prove causation.

## Application architecture

The React frontend sends JSON to FastAPI. FastAPI loads the saved preprocessing-plus-estimator artifact once, predicts, and returns structured JSON. See [architecture.svg](architecture.svg).

## Limitations and ethics

The SScrap prediction subset contains only 11 records from one effective date. Therefore, generalisation is weak and the application is an educational prototype. Prices can vary by grade, contamination, buyer, location, and time. The UI does not fabricate confidence probabilities. Future production use would require more dated, representative, grade-specific observations and monitoring for drift.

## Conclusion

The project demonstrates the complete ML-to-application workflow while clearly separating incompatible public price definitions and reporting the dataset limitation honestly.

## References

- SScrap Price Index: https://www.sscrap.com/scrap-price-index/
- Eurostat secondary material price indicator: https://ec.europa.eu/eurostat/databrowser/view/cei_srm040/default/table
- Korea Environment Corporation dataset: https://www.data.go.kr/data/3076421/fileData.do
- USGS Data Series 140: https://www.usgs.gov/media/files/iron-and-steel-scrap-historical-statistics-data-series-140
