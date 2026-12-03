# Dataset documentation

## Files used

### SScrap genuine price history

- File: `dataset/raw/sscrap-genuine-price-history.csv`
- Source: [SScrap Price Index](https://www.sscrap.com/scrap-price-index/)
- Scope: verified Delhi NCR pickup rates
- Currency and unit: INR per kilogram
- Fields: effective date, material, previous verified rate, new verified rate, location, and source note
- Records: 11 in the supplied file

This is a pickup-rate dataset, not a universal Indian market-price dataset. It contains one effective date in the supplied snapshot, so it cannot support genuine historical trend claims by itself.

### Eurostat secondary-material indicators

- File: `dataset/raw/Secondary_Material_price_indicators_tables_2025_22-04-2025.xlsx`
- Source: [Eurostat secondary material price indicator](https://ec.europa.eu/eurostat/databrowser/view/cei_srm040/default/table)
- Scope: EU27 trade-derived indicators
- Materials in the supplied workbook: paper and cardboard, plastics, and glass
- Currency and unit: EUR per tonne

The workbook is retained unchanged in `dataset/raw/`. Its values are not converted into INR and are not merged into the Delhi NCR prediction target because the geography, currency, unit, and price definition differ.

### Korea Environment Corporation recyclable-resource price survey

- File: `dataset/raw/keco_recyclable_prices.csv`
- Source: [Korea Environment Corporation dataset](https://www.data.go.kr/data/3076421/fileData.do)
- Scope: monthly survey of recycling businesses across Korean regions
- Currency and unit: KRW per kilogram
- Coverage: 26 recyclable categories and regional prices in the supplied file

The file is decoded using CP949 and reshaped into one row per material-region observation. It is retained as a separate KRW/kg source and is not silently converted to INR.

### USGS iron and steel scrap historical statistics

- File: `dataset/raw/usgs_iron_steel_scrap_2021.xlsx`
- Source: [USGS Data Series 140](https://www.usgs.gov/media/files/iron-and-steel-scrap-historical-statistics-data-series-140)
- Scope: United States historical iron and steel scrap statistics
- Currency and unit: USD per metric tonne for unit value
- Coverage: historical annual observations from the supplied workbook

The USGS series is useful for historical context and steel trend analysis, but its unit value and geography differ from the SScrap pickup-rate target.

## Modelling decision

The API model is trained only on the SScrap INR/kg subset. The Eurostat, KECO, and USGS data are used for documented analytics and trend context. No synthetic prices, fabricated historical rows, or unsupported quality/grade/location features are added.

The supplied sources do not contain enough verified observations for reliable material-grade or quality modelling. Those fields are therefore intentionally not accepted by the API.

