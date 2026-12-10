# Executive Brief — Customer Churn

**Audience:** customer-retention team · **Decision:** which customers to contact first, and with what offer.

## Answer
Contact **Month-to-Month customers first**, starting with new accounts that have raised 4+ support tickets. In this sample, all 7 Month-to-Month customers churned and none of the 8 One-Year or Two-Year customers did.

## Supporting metrics
| Metric | Value |
|---|---|
| Churn rate | 46.7% (7 of 15) |
| Retention rate | 53.3% |
| Revenue at risk (MRR lost) | ₹409.93 of ₹1,269.85 monthly recurring revenue (32.3%); ₹4,919.16 a year at that run-rate |
| Avg tenure, churned vs retained | 7.0 vs 29.1 months |
| Avg support tickets, churned vs retained | 4.3 vs 1.0 |

## Segments and risk score
Four rule-based segments; the two Month-to-Month segments hold all churn. A transparent 0–100 score (contract 40 + tenure 30 + tickets 30) puts all 7 churned customers in the High band (≥ 60) and all 8 retained customers in the Low band (< 35).

## Recommended actions
1. Call new, high-friction customers within 30 days of signup and fast-track their support tickets.
2. Offer a One-Year plan to Month-to-Month customers before the next billing date; ask why before discounting.
3. Do not discount committed long-term customers (0 churn observed).
4. Score current customers weekly and call everyone with a score of 60 or more.

## Expected impact (illustrative arithmetic, not a forecast)
If outreach kept 1 in 4 of customers like those lost, about ₹102.48 a month (₹1,229.79 a year) would be protected; 1 in 2 protects about ₹204.97 a month (₹2,459.58 a year). These figures exclude the cost of any discount.

## Uncertainty
Only 15 synthetic customers. Groups have 2–8 people. The 95% interval for the Month-to-Month churn rate is 65%–100%; for annual plans it is 0%–49%. Contract type, tenure and tickets overlap, so the data cannot say which one matters most or that any of them causes churn. The risk score was set on the same 15 rows and is not validated.

## Next measurement
Run a pilot: offer an annual plan to new Month-to-Month customers and keep a similar group as a comparison. Track **90-day churn** and the **% converted to annual plans**. In parallel, collect at least 500 customers with churn dates and re-fit the score on 70% of them, testing on the other 30%.
