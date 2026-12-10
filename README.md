# Customer Churn Analytics | EdVyro Tasks 02–05

An end-to-end customer churn analytics portfolio project covering data quality, exploratory data analysis, business KPIs, customer segmentation, risk scoring, and executive reporting.

> **Dataset note:** The included sample contains 15 synthetic customer records. Results are for demonstration and learning; they should not be generalized to a real customer population.

## Project modules

| Module | Folder | Key deliverables |
|---|---|---|
| 02 — Data Quality & EDA | `02_Data_Quality_and_EDA/` | Executed notebook, Python script, data quality report, Excel workbook, validation and cleaning logs, summary CSVs, charts |
| 03 — Business KPI Dashboard | `03_Business_KPI_Dashboard/` | Offline interactive HTML dashboard, KPI definitions, preview image |
| 04 — Segmentation & Risk Model | `04_Segmentation_and_Risk_Model/` | Executed notebook, Python script, segment summaries, risk bands, contact priority list, recommendations, charts |
| 05 — Executive Capstone | `05_Executive_Capstone/` | 10-slide PowerPoint and executive brief |

## Dataset and outputs

- Raw sample: `data/raw/customer_churn_sample.csv`
- Cleaned data: `data/clean/customer_churn_clean.csv`
- Scored data: `data/clean/customer_churn_scored.csv`
- Data dictionary: `data/data_dictionary.csv`
- Headline metrics: `data/clean/headline_metrics.json`

## Headline findings (sample size: 15)

- Observed churn: **46.7%** (7 of 15 customers).
- Monthly recurring revenue at risk: **₹409.93** out of **₹1,269.85** (32.3%).
- All 7 month-to-month customers in this sample churned; none of the 8 one-year/two-year customers did. This is a descriptive pattern in a very small sample, not evidence of causation.
- The data quality audit reports no missing values, no duplicate records, no outliers, and 15/15 validation checks passed.

## Tools and technologies

Python, pandas, NumPy, Matplotlib, Jupyter Notebook, Excel, HTML, and PowerPoint.

## Run the project locally

Use Python 3.10+ (or a compatible Python environment). From the repository root:

```bash
pip install -r scripts/requirements.txt
python 02_Data_Quality_and_EDA/02_data_quality_and_eda.py
python 04_Segmentation_and_Risk_Model/04_segmentation_and_risk_score.py
```

The dashboard can be opened directly in a browser:

`03_Business_KPI_Dashboard/churn_dashboard.html`

The supporting build scripts are available in `scripts/`.

## Repository structure

```text
EdVyro_Customer_Churn_Analytics_Project/
├── 02_Data_Quality_and_EDA/
├── 03_Business_KPI_Dashboard/
├── 04_Segmentation_and_Risk_Model/
├── 05_Executive_Capstone/
├── data/
│   ├── raw/
│   └── clean/
├── scripts/
└── README.md
```

## Limitations

- The dataset is a small synthetic sample (n=15).
- Observed relationships are descriptive and do not establish causality.
- The risk score is a rule-based demonstration and has not been validated on an unseen dataset.
- Currency is treated as INR for this project.

## Author

Add your name, LinkedIn profile, and contact details here before publishing.

## License

Add a license only if you want to specify how others may reuse this project.
