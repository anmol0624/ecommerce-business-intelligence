# Olist Sales & Delivery Analysis

This project examines sales activity and delivery performance in Olist’s historical marketplace data. It is a practice case study, not work carried out for Olist.

## Business question
Where are delivered merchandise sales strongest, and where should operations teams investigate delivery service quality?

## Verified findings
- 99,441 orders; 96,478 delivered.
- R$13,221,498.11 delivered merchandise value (excluding freight); R$137.04 per delivered order. Not net revenue, profit or all payment receipts.
- 6,534 out of 96,470 eligible deliveries arrived after the estimated calendar date (6.77%).
- Latest known reviews for eligible deliveries averaged 4.29/5 for on-time and 2.27/5 for late; association is not causation.
- Health & beauty led delivered item value (R$1.233 million).
- Among states with at least 100 eligible deliveries, AL (Alagoas) had 21.41% lateness; investigate carrier routes and seller dispatch performance before taking action.
- Repeat rate among distinct delivered customers was 3.00% over this dataset's historical observation window; not a churn measure.

## Run
Open `outputs/dashboard.html` directly in a modern browser (offline, no server). Change purchase year and customer state; download filtered monthly-state KPI CSV.

Reproduce from the project directory:
```sh
python -m pip install -r requirements.txt
python src/download.py
python src/analyze.py
python src/render.py
```
Dataset: [Olist on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Original CSVs not bundled; see source terms and attribution before publishing. API download may require a Kaggle login in some environments; manually extract CSVs into data/ if needed.

## Architecture
Raw CSVs → pandas cleaning, checked joins and aggregation → one-row-per-order fact table & category/month/state aggregate → SQLite analytical SQL → dashboard JSON + portable HTML.

Avoided revenue fan-out by aggregating item and payment tables separately before merging; one latest review per order. SQL checks selected KPIs; assertions validate grain, order counts, eligibility, and GMV reconciliation against delivered item data. Orders outside full years are retained; do not compare partial-year totals without qualification.

## Power BI / Excel extension
Power BI Desktop is not part of this package. Import outputs/monthly_state_kpis.csv and category_kpis.csv. For a proper model, create DimMonth and DimState from distinct values, relationships one-to-many to both tables, no direct fact-to-fact joins. Use the included DAX measures. Import order_facts.csv after reproducing the pipeline for order-level exploration in Power BI or Excel (PivotTables). In Excel, create a PivotTable with month on rows and delivered_gmv as Sum; format BRL. Use state as a slicer. These are build instructions, not a completed PBIX or Excel workbook.

## Files
- src/analyze.py: pandas and SQLite pipeline
- src/analysis.sql: five executable analytical queries
- src/download.py: official data download
- src/dashboard.html + src/render.py: reusable dashboard template
- outputs/: standalone dashboard, aggregates, run metrics and SQL results
- power_bi_measures.txt: suggested DAX measures

## Questions to be ready to explain
Why two grains? One order can have multiple items, payments and reviews. Join at the correct grain before summing monetary metrics. Why use delivery eligibility? Missing estimated or actual dates cannot prove lateness. Why no profit? Product acquisition cost and expenses are not available. Why historical? Source orders span 2016–2018.

Resume summary to use after reproducing and understanding the analysis: "Analyzed 99,441 historical marketplace orders using Python and SQL; developed an interactive business intelligence dashboard tracking R$13.22M delivered merchandise value and delivery performance."
