# Data-Quality Summary — Customer Churn Sample

**Dataset:** `customer_churn_sample.csv` · 15 rows × 11 columns · synthetic subscription customers
**Decision question:** Which customer groups should a fictional subscription team contact first to reduce avoidable churn?
**Reproduce:** run `02_data_quality_and_eda.py` (or open the notebook) — it rebuilds every file listed here.

## 1. Verdict
The file is **analysis-ready as supplied**: 0 missing values, 0 duplicate rows or IDs, 0 impossible values, 0 outliers, 0 failed checks out of 15. Cleaning therefore consisted of standardising names/types and adding helper fields. **No row was removed, imputed or edited.**

## 2. Profile
| Column | Type | Missing | Distinct | Range / values |
|---|---|---|---|---|
| CustomerID | text/category | 0 | 15 | CUST-1001 … |
| Gender | text/category | 0 | 2 | Female … |
| Age | integer | 0 | 15 | 23.0 – 60.0 |
| TenureMonths | integer | 0 | 15 | 2.0 – 48.0 |
| SubscriptionType | text/category | 0 | 3 | Basic … |
| MonthlyCharges | decimal | 0 | 3 | 49.99 – 149.99 |
| TotalCharges | decimal | 0 | 15 | 99.98 – 7199.52 |
| ContractType | text/category | 0 | 3 | Month-to-Month … |
| SupportTickets | integer | 0 | 7 | 0.0 – 6.0 |
| PaymentMethod | text/category | 0 | 4 | Credit Card … |
| Churn | text/category | 0 | 2 | Yes … |

## 3. Validation checks
15 rules were tested (see `validation_checks.csv`); all passed. The most important ones: IDs are unique and well-formed; every `total_charges` equals `monthly_charges × tenure_months` (max gap 0.00); each plan has exactly one price (Basic 49.99, Pro 79.99, Enterprise 149.99); contract length is plausible against tenure.

## 4. Missing values, duplicates, outliers
* **Missing:** none in any of the 11 columns, so no imputation decision was needed.
* **Duplicates:** none — no repeated rows and no repeated `CustomerID`.
* **Outliers:** Tukey 1.5×IQR fences and |z| > 3 flagged **0 rows** on age, tenure, monthly charges, total charges and tickets. The highest values (149.99 monthly, 7,199.52 total) are legitimate Enterprise values. With n = 15 a z-score above 3 is almost impossible, so extremes were also judged against business logic.

## 5. Cleaning decisions (full list in `cleaning_log.csv`)
| # | Decision | Why |
|---|---|---|
| 1 | Stripped leading/trailing whitespace (all text columns) | Prevents 'UPI ' and 'UPI' being counted as different categories. 0 cells needed changes. |
| 2 | Converted text to integer / 2-decimal numeric (Age, TenureMonths, SupportTickets, MonthlyCharges, TotalCharges) | Needed for arithmetic; conversion raised no errors, so there were no non-numeric entries. |
| 3 | Standardised capitalisation of category labels (Gender) | Consistent labels for grouping; values were already consistent. |
| 4 | Standardised capitalisation of category labels (SubscriptionType) | Consistent labels for grouping; values were already consistent. |
| 5 | Standardised capitalisation of category labels (ContractType) | Consistent labels for grouping; values were already consistent. |
| 6 | Standardised capitalisation of category labels (PaymentMethod) | Consistent labels for grouping; values were already consistent. |
| 7 | Created churn_flag (Yes=1, No=0) from Churn (churn_flag) | Numeric target makes rates and means straightforward. |
| 8 | Renamed columns to snake_case (all columns) | Readable, tool-friendly names (SQL, Power BI, Python). |
| 9 | Added tenure and support-ticket bands (tenure_band, ticket_band) | Small groups are easier to compare than raw numbers; band edges are documented in the data dictionary. |
| 10 | Added monthly_charges x tenure_months and the gap to total_charges (expected_total_charges, total_charges_gap) | Reconciliation check used in the validation step. |
| 11 | No rows removed, imputed or edited (—) | Audit found no missing, duplicate, impossible or inconsistent records. |
| 12 | IQR (1.5x) and z-score checks flagged 0 rows; nothing removed or capped (age, tenure_months, monthly_charges, total_charges, support_tickets) | Extremes (e.g. Enterprise 149.99) are legitimate plan prices; with n = 15 a z-score above 3 is almost impossible, so IQR plus business logic was used. |

## 6. Assumptions
1. Currency is INR, as stated in the EdVyro field guide; the CSV has no symbol.
2. `Churn = Yes` means the customer left during the observation period; the file has no churn date, so churn timing cannot be analysed.
3. `SupportTickets` is treated as a count over a fixed look-back window (the guide says 90 days); the window is not stored in the file.
4. Field names in the guide (`contract_type`, `churned`, …) differ slightly from the CSV headers; the CSV headers were used, then renamed to snake_case.
5. The guide lists contract types Monthly/Quarterly/Annual; the file contains Month-to-Month / One Year / Two Year. The file was treated as the source of truth.

## 7. Summary statistics
| Field | Mean | Median | Min | Max | Std |
|---|---|---|---|---|---|
| age | 39.07 | 38.00 | 23.00 | 60.00 | 11.39 |
| tenure_months | 18.80 | 15.00 | 2.00 | 48.00 | 14.33 |
| monthly_charges | 84.66 | 79.99 | 49.99 | 149.99 | 42.74 |
| total_charges | 2088.48 | 1099.78 | 99.98 | 7199.52 | 2407.37 |
| support_tickets | 2.53 | 2.00 | 0.00 | 6.00 | 1.92 |

## 8. Initial patterns (descriptive, not causal)
* Overall churn is **46.7%** (7 of 15); retention is 53.3%.
* **All 7 Month-to-Month customers churned; none of the 8 One-Year or Two-Year customers did.** 95% Wilson interval for the Month-to-Month rate: 64.6%–100%; for annual/two-year groups: 0%–49%.
* Churned customers had on average **7.0 months** of tenure vs **29.1** for retained customers, and **4.3** support tickets vs **1.0**.
* Every customer with 3 or more tickets churned; no customer with 0–2 tickets did.
* Enterprise customers (4) all stayed; Basic customers churned most (5 of 7).
* Revenue: churned customers represent ₹409.93 of ₹1,269.85 monthly recurring revenue (**32.3%**), because churners are mostly on cheaper plans.
* Gender shows no clear pattern (Female 50%, Male 42.9%).

## 9. Limitations
* **n = 15.** Group sizes are 2–8, so every rate above carries a very wide interval.
* **Overlap.** Contract type, tenure, tickets and plan move together (annual customers are older accounts with fewer tickets). Their separate effects cannot be separated here.
* **Perfect separation** by contract type is unusual in real data and is a sign this is a teaching dataset; do not expect it to hold on production data.
* **No time dimension:** churn could be the *result* of poor support experience or of a short tenure — direction cannot be established.

## 10. Recommended next steps
Re-run this audit on a larger extract (hundreds of rows or more), add churn date and a ticket-date field, and measure 90-day churn for customers moved from Month-to-Month to an annual plan.
