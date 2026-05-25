# Sales Data Dashboard

Automated sales data pipeline in Python — ingests raw CSV, cleans messy data, computes KPIs, generates visualizations, and exports a summary report.

## What it does

1. **Data cleaning** — handles missing values (mode for categoricals, median by group for numerics), flags suspicious rows, drops unrecoverable records
2. **KPI computation** — revenue, cost, profit, profit margin, average order value, anomaly count
3. **Charts** — monthly revenue trend, product revenue ranking, regional breakdown (pie), per-rep performance (bar)
4. **Export** — cleaned CSV, PNG dashboard, text summary report

## Tech stack

Python · Pandas · NumPy · Matplotlib

## Quick start

```bash
pip install -r requirements.txt
python generate_sample_data.py   # creates sales_data.csv (1200 rows)
python dashboard.py              # runs analysis, outputs to ./output/
```

## Output

```
output/
  ├── dashboard_charts.png    # 2x2 chart grid
  ├── summary_report.txt      # KPI summary + breakdowns
  └── cleaned_data.csv        # cleaned & enriched data
```

## Project structure

```
sales_dashboard/
  ├── generate_sample_data.py   # Creates realistic sales CSV with intentional messiness
  ├── dashboard.py              # Main ETL + analysis + visualization pipeline
  ├── sales_data.csv            # (generated) Raw input data
  └── output/                   # (generated) Charts, reports, cleaned CSV
```
