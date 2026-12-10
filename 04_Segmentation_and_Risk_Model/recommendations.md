# Segment Recommendations

| Segment | Customers | Churned | Avg monthly charge | Recommended action | Success measure |
|---|---|---|---|---|---|
| New & High-Friction | 4 | 4 | ₹50.00 | Proactive onboarding call in the first 30 days; fast-track any customer with 4+ tickets to a senior support agent | 90-day retention; tickets per new customer |
| Established Month-to-Month | 3 | 3 | ₹70.00 | Offer a discounted One-Year plan before the next billing date; ask why before offering the discount | % converted to annual; churn 90 days after offer |
| Committed Mid-Term | 3 | 0 | ₹60.00 | Check-in at the 6-month mark and resolve open tickets before the renewal conversation | Renewal rate |
| Committed Long-Term | 5 | 0 | ₹136.00 | Light-touch loyalty communication; avoid discounts (0 churn observed) | Renewal rate; upgrade rate |

**Contact first:** the 7 customers in the High band (see `contact_priority_list.csv`). Because all of them have already churned in this historical sample, apply the same rules to *current* customers to build the real call list.

**Do not conclude** that annual contracts *cause* retention — customers who plan to stay may simply choose annual plans.
