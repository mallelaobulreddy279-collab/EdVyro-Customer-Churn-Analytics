# KPI Definitions — Churn Dashboard

| KPI | Definition | Formula | Value (all customers) |
|---|---|---|---|
| Customers | Distinct customer records in the current filter | COUNT(customer_id) | 15 |
| Churn rate | Share of customers who left | churned ÷ customers | 46.7% |
| Retention rate | Share still active | 1 − churn rate | 53.3% |
| MRR | Monthly recurring revenue billed to the filtered customers | SUM(monthly_charges) | ₹1,269.85 |
| Revenue at risk (MRR lost) | Monthly revenue that left with churned customers | SUM(monthly_charges where churn = Yes) | ₹409.93 |
| % revenue at risk | Revenue at risk ÷ MRR | | 32.3% |
| Annualised revenue at risk | MRR lost × 12 (a run-rate, not a forecast) | | ₹4,919.16 |
| Exposed MRR (retained, elevated risk) | MRR of still-active customers whose Task-4 risk score is ≥ 35 | SUM(monthly_charges where churn = No and risk_score ≥ 35) | ₹0.00 |
| Avg tenure (months) | Mean of tenure_months; shown for churned vs retained | AVG(tenure_months) | 18.8 (churned 7.0, retained 29.1) |
| Avg support tickets | Mean of support_tickets | AVG(support_tickets) | 2.5 |

## Filters
Contract type · Tenure band (0-6, 7-12, 13-24, 25+ months) · Payment method. All KPIs and charts respond to all three together.

## Interpretation rules
* "Revenue at risk" here is **revenue already lost to churn** in the observation window, expressed as a monthly run-rate. In this dataset every active customer has a low risk score, so the forward-looking "exposed MRR" KPI is shown alongside it.
* With 15 customers, a filtered view can contain 1–3 people. Rates in very small groups are shown with their customer count so no one reads 100% from n = 2 as a trend.
* Colours: blue = retained, orange = churned (colour-blind-safe pair); every chart also carries text labels.
* Currency is assumed to be INR (per the EdVyro field guide).
