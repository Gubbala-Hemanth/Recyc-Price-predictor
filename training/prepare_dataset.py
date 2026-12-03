from pathlib import Path
import sys
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw"
OUTPUT = ROOT / "dataset" / "processed" / "recyclable_material_prices.csv"


def prepare_sscrap():
    source = pd.read_csv(RAW / "sscrap-genuine-price-history.csv")
    return pd.DataFrame({
        "observation_date": pd.to_datetime(source["Effective date/time"]),
        "material": source["Material"].replace({"A4 Paper": "Paper"}),
        "location": source["Location"],
        "currency": "INR",
        "unit": "kg",
        "price": source["New verified rate"],
        "source_url": "https://www.sscrap.com/scrap-price-index/",
        "source_type": "verified Delhi NCR pickup rate",
        "source_file": "sscrap-genuine-price-history.csv",
    })


def prepare_eurostat():
    source = pd.read_excel(RAW / "Secondary_Material_price_indicators_tables_2025_22-04-2025.xlsx", sheet_name="Average_PI")
    source = source.rename(columns={"TIME": "year", "Paper and cardboard": "Paper and cardboard", "Plastics": "Plastic", "Glass": "Glass"})
    rows = []
    for _, row in source.iterrows():
        if pd.isna(row.get("year")):
            continue
        for material in ["Paper and cardboard", "Plastic", "Glass"]:
            value = row.get(material)
            if pd.notna(value):
                rows.append({
                    "observation_date": pd.Timestamp(year=int(str(row["year"])[:4]), month=1, day=1),
                    "material": material,
                    "location": "EU27",
                    "currency": "EUR",
                    "unit": "tonne",
                    "price": float(value),
                    "source_url": "https://ec.europa.eu/eurostat/databrowser/view/cei_srm040/default/table",
                    "source_type": "Eurostat secondary material price indicator",
                    "source_file": "Secondary_Material_price_indicators_tables_2025_22-04-2025.xlsx",
                })
    return pd.DataFrame(rows)


def prepare_keco():
    source = pd.read_csv(RAW / "keco_recyclable_prices.csv", encoding="cp949")
    regions = ["수도권", "강원", "충북", "충남", "전북", "전남", "경북", "경남"]
    rows = []
    for _, row in source.iterrows():
        for region in regions:
            if pd.notna(row[region]):
                rows.append({
                    "observation_date": pd.to_datetime(row["시점"]),
                    "material": str(row["구분"]),
                    "location": region,
                    "currency": "KRW",
                    "unit": "kg",
                    "price": float(row[region]),
                    "source_url": "https://www.data.go.kr/data/3076421/fileData.do",
                    "source_type": "Korea Environment Corporation recyclable-resource price survey",
                    "source_file": "keco_recyclable_prices.csv",
                })
    return pd.DataFrame(rows)


def prepare_usgs():
    source = pd.read_excel(RAW / "usgs_iron_steel_scrap_2021.xlsx", sheet_name="Iron and Steel Scrap", skiprows=4)
    source = source.rename(columns={"Year": "year", "Unit value ($/t)": "price"})
    source = source[pd.to_numeric(source["year"], errors="coerce").notna() & pd.to_numeric(source["price"], errors="coerce").notna()]
    return pd.DataFrame({
        "observation_date": pd.to_datetime(source["year"].astype(int).astype(str) + "-01-01"),
        "material": "Steel",
        "location": "United States",
        "currency": "USD",
        "unit": "tonne",
        "price": source["price"].astype(float),
        "source_url": "https://www.usgs.gov/media/files/iron-and-steel-scrap-historical-statistics-data-series-140",
        "source_type": "USGS iron and steel scrap unit value",
        "source_file": "usgs_iron_steel_scrap_2021.xlsx",
    })


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    combined = pd.concat([prepare_sscrap(), prepare_eurostat(), prepare_keco(), prepare_usgs()], ignore_index=True)
    combined.to_csv(OUTPUT, index=False)
    print(f"Saved {len(combined)} records to {OUTPUT}")
    print(combined.groupby(["source_type", "material"]).size().to_string())


if __name__ == "__main__":
    main()

