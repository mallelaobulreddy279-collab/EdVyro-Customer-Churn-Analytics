# Churn-Risk Score — Rules (transparent, additive, 0–100)

| Factor | Levels → points | Max |
|---|---|---|
| Contract type | Month-to-Month **40** · One Year **10** · Two Year **0** | 40 |
| Tenure | ≤ 6 months **30** · 7–12 **20** · 13–24 **10** · > 24 **0** | 30 |
| Support tickets | ≥ 5 **30** · 3–4 **20** · 1–2 **10** · 0 **0** | 30 |

**Risk bands:** High ≥ 60 · Medium 35–59 · Low < 35.

## Why these factors and weights
Contract type, tenure and support tickets were the three fields with the clearest descriptive link to churn in Task 2 and are the ones a retention team can see and act on. Contract type has the largest weight because it is the strongest separator and the one lever the business controls (offer a longer plan).

## Why other fields were excluded
Payment method, gender, age and plan type overlap heavily with contract and tenure in 15 rows. For example, UPI and debit-card customers look risky only because they are all month-to-month. Including them would fit noise and could create unfair or unexplainable rules.

## Result on the 15 sample customers
| Band | Customers | Churned | Observed churn |
|---|---|---|---|
| High | 7 | 7 | 100% |
| Medium | 0 | 0 | n/a (empty) |
| Low | 8 | 0 | 0% |

The High band contains all 7 churned customers and no retained customers; the Medium band is empty because scores jump from 30 to 70.

## How much to trust it
* **It is not a validated model.** Thresholds and weights were set by looking at the same 15 rows, and there is no hold-out set. The perfect in-sample separation is optimistic by construction.
* Re-weighting the factors (contract-heavy, tickets-heavy, tenure-heavy) gives the same top-7 list (`weight_sensitivity.csv`) — but that mainly shows contract type dominates this sample.
* The score describes association, not cause. A high score means "similar to customers who left", not "will leave".
* **Next step:** collect ≥ 500 customers with a churn date, fit the score on 70% and test on 30%, compare with a logistic regression, and re-tune the thresholds.
