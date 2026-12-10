# Task 03 — Business KPI Dashboard (Customer Churn)

**Question the dashboard answers:** where is churn happening, how much revenue is at risk, and which customer segments should the retention team look at first?

**Data:** `customer_churn_sample.csv` (15 synthetic customers), cleaned in Task 02. Currency is assumed to be INR.

## What is in this folder
| Path | What it is |
|---|---|
| `dashboard/index.html` | **Main dashboard.** Open it by double-clicking (works offline). Three filters, 8 KPI cards, 6 charts with a written insight beside each one, customer table with risk scores. |
| `dashboard/Churn_KPI_Dashboard.xlsx` | The same dashboard as an Excel/Google Sheets workbook. Yellow cells on the Dashboard sheet are dropdown filters; every KPI and chart is a formula, so they update when you change a filter. |
| `data/customer_churn_clean.csv` | Cleaned dataset from Task 02. |
| `data/customer_churn_scored.csv` | Same data plus segment, risk score and risk band (used for the segment chart and "exposed MRR"). |
| `data/customer_churn_sample_raw.csv` | Original file, untouched. |
| `notes/kpi_definitions.md` | Exact definition and formula of every KPI. |
| `notes/build_notes.md` | Decisions, checks I ran, and limitations. |
| `screenshots/` | Pictures of both dashboards (full view and a filtered view). |
| `scripts/` | Python scripts that rebuild the Excel and HTML files from the CSVs. |

## Requirement checklist
1. **Define churn rate, retention rate, revenue at risk and tenure KPIs** → `notes/kpi_definitions.md`, shown as KPI cards on both dashboards.
2. **Filters for contract, tenure and payment method** → three dropdowns (HTML) / three yellow cells (Excel). They apply to every KPI and chart together.
3. **Appropriate charts, clear labels, accessible colours** → stacked bars of retained (blue) vs churned (orange), a colour-blind-safe pair; every bar also has a text label with the rate and counts; screen-reader labels are set on each bar; dark mode supported.
4. **Optional upgrade: written insight beside every major visual** → done for all 6 charts in both files.

## Headline numbers (all customers)
Churn rate 46.7% (7 of 15) · Retention 53.3% · MRR ₹1,269.85 · Revenue at risk ₹409.93 (32.3% of MRR) · Avg tenure 7.0 months (churned) vs 29.1 (retained).
All 7 Month-to-Month customers churned; none of the 8 One-Year/Two-Year customers did.

## How to submit one link
**Option A — GitHub Pages (recommended, gives a live dashboard link)**
1. Create a public repository and upload this whole folder (drag and drop in the browser).
2. Settings → Pages → *Deploy from a branch* → `main` → `/ (root)` → Save.
3. After about a minute your live dashboard is at `https://<your-username>.github.io/<repo-name>/dashboard/` (the file is `dashboard/index.html`, so that address opens it directly).
4. Submit that link. The rest of the files are in the same repository, as the task asks.

**Option B — Google Sheets (view-only link)**
Upload `Churn_KPI_Dashboard.xlsx` to Google Drive → open with Google Sheets → Share → *Anyone with the link: Viewer*. Check that the dropdowns and charts still work after conversion (Sheets may restyle the charts).

## Honest limitations
Only 15 customers, so each filtered view holds very few people, and the findings describe patterns in this sample, not causes. Contract type, tenure and tickets overlap, so their separate effects cannot be told apart.
