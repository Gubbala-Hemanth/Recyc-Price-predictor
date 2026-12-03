from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def test_consolidated_dataset_exists_and_has_provenance():
    path = ROOT / "dataset" / "processed" / "recyclable_material_prices.csv"
    data = pd.read_csv(path)
    assert len(data) > 200
    assert {"source_url", "source_type", "currency", "unit"}.issubset(data.columns)
    assert data["price"].notna().all()

