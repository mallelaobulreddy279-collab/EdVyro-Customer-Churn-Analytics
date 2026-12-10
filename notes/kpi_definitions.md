# KPI definitions

| KPI | Definition | Formula | All customers |
|---|---|---|---|
| Customers | Customers in the current filter | COUNT(customer_id) | 15 |
| Churn rate | Share of customers who left | churned ÷ customers | 46.7% (7/15) |
| Retention rate | Share still active | 1 − churn rate | 53.3% |
| MRR | Monthly recurring revenue billed | SUM(monthly_charges) | ₹1,269.85 |
| Revenue at risk | Monthly revenue of churned customers — revenue already lost, as a monthly run-rate | SUM(monthly_charges where churn = Yes) | ₹409.93 |
| % of MRR at risk | Revenue at risk ÷ MRR | | 32.3% |
| Annual run-rate lost | Revenue at risk × 12. A run-rate, not a forecast | | ₹4,919.16 |
| Avg tenure (months) | Mean tenure, shown for churned and retained customers separately | AVG(tenure_months) | churned 7.0 · retained 29.1 |
| Exposed MRR | Monthly revenue of retained customers whose risk score is 35 or more | SUM(monthly_charges where churn = No and risk_score ≥ 35) | ₹0.00 |
| Avg support tickets | Mean tickets per customer | AVG(support_tickets) | 2.5 |
| High-risk customers | Customers with a risk score of 60 or more (Excel only) | COUNT(risk_score ≥ 60) | 7 |

**Risk score (used for exposed MRR and the segment chart):** contract type (max 40) + tenure (max 30) + support tickets (max 30). Month-to-Month 40, One Year 10, Two Year 0; tenure ≤ 6 months 30, 7–12 20, 13–24 10, over 24 0; tickets ≥ 5 30, 3–4 20, 1–2 10, 0 0.

**Why "revenue at risk" is the revenue of churned customers:** the dataset records who has already left, so the monthly revenue they used to pay is the measurable loss. Exposed MRR is the forward-looking companion; it is ₹0 here because every retained customer scores below 35.

**Tenure bands:** 0-6, 7-12, 13-24 and 25+ months. **Ticket bands:** 0, 1-2, 3-4, 5+.
