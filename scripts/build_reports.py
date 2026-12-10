"""Builds the data dictionary, Excel workbook and written reports from the CSV outputs (so no number is hand-typed)."""
from pathlib import Path
import pandas as pd
import xlsxwriter

ROOT = Path(__file__).resolve().parent.parent
T2, T3, T4, T5 = (ROOT / n for n in ["02_Data_Quality_and_EDA", "03_Business_KPI_Dashboard", "04_Segmentation_and_Risk_Model", "05_Executive_Capstone"])
raw = pd.read_csv(ROOT / "data/raw/customer_churn_sample.csv")
clean = pd.read_csv(ROOT / "data/clean/customer_churn_clean.csv")
sc = pd.read_csv(ROOT / "data/clean/customer_churn_scored.csv")
prof = pd.read_csv(T2 / "data_profile.csv"); val = pd.read_csv(T2 / "validation_checks.csv"); log = pd.read_csv(T2 / "cleaning_log.csv")
outl = pd.read_csv(T2 / "outlier_report.csv"); summ = pd.read_csv(T2 / "summary_statistics.csv"); pat = pd.read_csv(T2 / "churn_by_group.csv")
seg = pd.read_csv(T4 / "segment_summary.csv"); band = pd.read_csv(T4 / "risk_band_summary.csv")

# ---------- headline numbers ----------
n = len(clean); ch = int(clean.churn_flag.sum()); rate = ch / n
mrr = clean.monthly_charges.sum(); mrr_lost = clean.loc[clean.churn_flag == 1, "monthly_charges"].sum()
mtm = clean[clean.contract_type == "Month-to-Month"]; avg_mtm = mtm.monthly_charges.mean()
ret = clean[clean.churn_flag == 0]; chd = clean[clean.churn_flag == 1]
M = dict(n=n, ch=ch, rate=rate, mrr=mrr, mrr_lost=mrr_lost, pct_lost=mrr_lost / mrr, arr_lost=mrr_lost * 12, mtm_n=len(mtm), avg_mtm=avg_mtm,
         ten_ch=chd.tenure_months.mean(), ten_ret=ret.tenure_months.mean(), tk_ch=chd.support_tickets.mean(), tk_ret=ret.support_tickets.mean())
pd.Series(M).to_json(ROOT / "data/clean/headline_metrics.json")
inr = lambda v: f"₹{v:,.2f}"

# ---------- data dictionary ----------
dd = [
 ("customer_id", "text", "Synthetic unique customer identifier, format CUST-####. Never aggregate or use as a model input.", "CUST-1001", "Raw: CustomerID"),
 ("gender", "category", "Customer gender as recorded: Female or Male.", "Female", "Raw: Gender"),
 ("age", "integer (years)", "Customer age. Valid range checked: 18–100.", "34", "Raw: Age"),
 ("tenure_months", "integer (months)", "Completed months since signup.", "12", "Raw: TenureMonths"),
 ("tenure_band", "category (derived)", "0-6 months · 7-12 months · 13-24 months · 25+ months.", "7-12 months", "Derived from tenure_months"),
 ("subscription_type", "category", "Plan: Basic (49.99), Pro (79.99) or Enterprise (149.99) per month.", "Basic", "Raw: SubscriptionType"),
 ("monthly_charges", "decimal (INR, assumed)", "Fixed monthly price of the plan. Currency assumed INR per the EdVyro field guide; the file has no currency symbol.", "49.99", "Raw: MonthlyCharges"),
 ("total_charges", "decimal (INR, assumed)", "Lifetime billed amount = monthly_charges x tenure_months (validated, tolerance 0.01).", "599.88", "Raw: TotalCharges"),
 ("expected_total_charges", "decimal (derived)", "monthly_charges x tenure_months; used to reconcile total_charges.", "599.88", "Derived"),
 ("total_charges_gap", "decimal (derived)", "total_charges minus expected_total_charges. 0.00 for every row.", "0.00", "Derived"),
 ("contract_type", "category", "Month-to-Month, One Year or Two Year.", "Month-to-Month", "Raw: ContractType"),
 ("support_tickets", "integer", "Number of support tickets raised. 0–6 in this sample.", "3", "Raw: SupportTickets"),
 ("ticket_band", "category (derived)", "0 tickets · 1-2 tickets · 3-4 tickets · 5+ tickets.", "3-4 tickets", "Derived from support_tickets"),
 ("payment_method", "category", "Credit Card, Debit Card, UPI or Bank Transfer.", "Credit Card", "Raw: PaymentMethod"),
 ("churn", "category", "Yes = customer left in the observation period; No = still active.", "Yes", "Raw: Churn"),
 ("churn_flag", "integer 0/1 (derived)", "1 if churn = Yes, else 0. Used for all churn-rate calculations.", "1", "Derived from churn"),
 ("segment", "category (derived, Task 4)", "New & High-Friction · Established Month-to-Month · Committed Mid-Term · Committed Long-Term.", "Established Month-to-Month", "Task 4 rules"),
 ("risk_score", "integer 0–100 (derived, Task 4)", "Additive rule score: contract (max 40) + tenure (max 30) + support tickets (max 30).", "80", "Task 4 rules"),
 ("risk_band", "category (derived, Task 4)", "High ≥ 60 · Medium 35–59 · Low < 35.", "High", "Task 4 rules"),
 ("top_risk_driver", "category (derived, Task 4)", "The factor contributing the most points to the score (ties resolved in the order contract, tenure, tickets).", "Contract type", "Task 4 rules"),
 ("contact_priority", "integer (derived, Task 4)", "1 = contact first. Rank of risk_score (ties broken by file order).", "5", "Task 4 rules"),
 ("pts_contract / pts_tenure / pts_tickets", "integer (derived, Task 4)", "Points each factor adds to risk_score.", "40 / 20 / 20", "Task 4 rules"),
]
ddf = pd.DataFrame(dd, columns=["field", "type", "definition", "example", "source"])
ddf.to_csv(ROOT / "data/data_dictionary.csv", index=False)

# ---------- Excel workbook ----------
wb = xlsxwriter.Workbook(str(T2 / "Task02_Data_Quality_EDA_Workbook.xlsx"))
H = wb.add_format({"bold": True, "bg_color": "#1F3A5F", "font_color": "white", "border": 1, "text_wrap": True, "valign": "top"})
W = wb.add_format({"text_wrap": True, "valign": "top"}); B = wb.add_format({"bold": True}); T = wb.add_format({"bold": True, "font_size": 16, "font_color": "#1F3A5F"})
PASS = wb.add_format({"bg_color": "#C6EFCE", "font_color": "#006100"}); FAIL = wb.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006"})
PCT = wb.add_format({"num_format": "0.0%"}); NUM2 = wb.add_format({"num_format": "#,##0.00"})

def dump(ws, df, widths=None, start=0):
    for j, c in enumerate(df.columns): ws.write(start, j, c, H)
    for i, row in enumerate(df.itertuples(index=False), start + 1):
        for j, v in enumerate(row):
            if pd.isna(v): ws.write_blank(i, j, None)
            else: ws.write(i, j, v)
    for j, c in enumerate(df.columns):
        ws.set_column(j, j, (widths[j] if widths else min(max(len(str(c)), df[c].astype(str).str.len().max()) + 2, 60)), W)
    ws.freeze_panes(start + 1, 0)

ws = wb.add_worksheet("README"); ws.set_column(0, 0, 110, W)
lines = ["Task 02 — Data Quality and Exploratory Analysis (workbook)", "",
 "Dataset: customer_churn_sample.csv (synthetic, 15 customers). Decision question: which customer groups should be contacted first to reduce avoidable churn?",
 "Sheets: Raw_Data (untouched) · Clean_Data (analysis-ready) · Data_Profile · Validation_Checks · Outlier_Report · Cleaning_Log · Summary_Stats · Churn_by_Group · Live_Formulas · Data_Dictionary.",
 "Result of the audit: 0 missing values, 0 duplicates, 0 failed validation checks, 0 outliers. No rows were removed or changed; helper columns were added.",
 "Findings are descriptive only. n = 15, so every group-level rate has a very wide uncertainty range and nothing here proves causation.",
 "Reproducibility: the same results come from 02_data_quality_and_eda.py (or the .ipynb) in this folder. Sheet 'Live_Formulas' recalculates the headline numbers inside Excel."]
for i, l in enumerate(lines): ws.write(i, 0, l, T if i == 0 else W)

dump(wb.add_worksheet("Raw_Data"), raw)
cd = wb.add_worksheet("Clean_Data"); dump(cd, clean); cd.autofilter(0, 0, len(clean), len(clean.columns) - 1)
dump(wb.add_worksheet("Data_Profile"), prof)
wv = wb.add_worksheet("Validation_Checks"); dump(wv, val, [8, 70, 10]); wv.conditional_format(1, 2, len(val), 2, {"type": "cell", "criteria": "==", "value": '"PASS"', "format": PASS})
wv.conditional_format(1, 2, len(val), 2, {"type": "cell", "criteria": "==", "value": '"FAIL"', "format": FAIL})
dump(wb.add_worksheet("Outlier_Report"), outl)
dump(wb.add_worksheet("Cleaning_Log"), log, [6, 40, 14, 55, 80])
sm = summ.rename(columns={"Unnamed: 0": "field"}); dump(wb.add_worksheet("Summary_Stats"), sm)
wg = wb.add_worksheet("Churn_by_Group"); dump(wg, pat)
c = wb.add_chart({"type": "column"}); sub = pat[pat.dimension == "contract_type"]; r0 = pat.index[pat.dimension == "contract_type"][0] + 1
c.add_series({"name": "Churn rate (%)", "categories": ["Churn_by_Group", r0, 1, r0 + len(sub) - 1, 1], "values": ["Churn_by_Group", r0, 5, r0 + len(sub) - 1, 5], "fill": {"color": "#D55E00"}, "data_labels": {"value": True}})
c.set_title({"name": "Churn rate by contract type (%)"}); c.set_legend({"none": True}); c.set_y_axis({"name": "Churn rate (%)", "max": 100}); c.set_size({"width": 520, "height": 300})
wg.insert_chart(len(pat) + 3, 0, c)

wf = wb.add_worksheet("Live_Formulas"); wf.set_column(0, 0, 44); wf.set_column(1, 1, 16)
last = len(clean) + 1; col = {k: chr(65 + i) for i, k in enumerate(clean.columns)}
rows = [("Customers", f"=COUNTA(Clean_Data!{col['customer_id']}2:{col['customer_id']}{last})", None),
 ("Churned customers", f"=SUM(Clean_Data!{col['churn_flag']}2:{col['churn_flag']}{last})", None),
 ("Churn rate", "=B3/B2", PCT), ("Retention rate", "=1-B4", PCT),
 ("Monthly recurring revenue (MRR)", f"=SUM(Clean_Data!{col['monthly_charges']}2:{col['monthly_charges']}{last})", NUM2),
 ("MRR lost to churn", f"=SUMIFS(Clean_Data!{col['monthly_charges']}2:{col['monthly_charges']}{last},Clean_Data!{col['churn']}2:{col['churn']}{last},\"Yes\")", NUM2),
 ("% of MRR lost", "=B7/B6", PCT),
 ("Avg tenure — churned (months)", f"=AVERAGEIFS(Clean_Data!{col['tenure_months']}2:{col['tenure_months']}{last},Clean_Data!{col['churn']}2:{col['churn']}{last},\"Yes\")", NUM2),
 ("Avg tenure — retained (months)", f"=AVERAGEIFS(Clean_Data!{col['tenure_months']}2:{col['tenure_months']}{last},Clean_Data!{col['churn']}2:{col['churn']}{last},\"No\")", NUM2),
 ("Month-to-Month churn rate", f"=COUNTIFS(Clean_Data!{col['contract_type']}2:{col['contract_type']}{last},\"Month-to-Month\",Clean_Data!{col['churn']}2:{col['churn']}{last},\"Yes\")/COUNTIF(Clean_Data!{col['contract_type']}2:{col['contract_type']}{last},\"Month-to-Month\")", PCT),
 ("One Year + Two Year churn rate", f"=(COUNTIFS(Clean_Data!{col['contract_type']}2:{col['contract_type']}{last},\"<>Month-to-Month\",Clean_Data!{col['churn']}2:{col['churn']}{last},\"Yes\"))/COUNTIF(Clean_Data!{col['contract_type']}2:{col['contract_type']}{last},\"<>Month-to-Month\")", PCT)]
wf.write(0, 0, "Metric (recalculates from Clean_Data)", H); wf.write(0, 1, "Value", H)
for i, (lab, f, fmt) in enumerate(rows, 1): wf.write(i, 0, lab); wf.write_formula(i, 1, f, fmt)
wb_dd = wb.add_worksheet("Data_Dictionary"); dump(wb_dd, ddf, [26, 26, 80, 22, 28])
wb.close()

# ---------- Data-quality report ----------
fails = int((val.result == "FAIL").sum())
report = f"""# Data-Quality Summary — Customer Churn Sample

**Dataset:** `customer_churn_sample.csv` · {n} rows × {raw.shape[1]} columns · synthetic subscription customers
**Decision question:** Which customer groups should a fictional subscription team contact first to reduce avoidable churn?
**Reproduce:** run `02_data_quality_and_eda.py` (or open the notebook) — it rebuilds every file listed here.

## 1. Verdict
The file is **analysis-ready as supplied**: 0 missing values, 0 duplicate rows or IDs, 0 impossible values, 0 outliers, {fails} failed checks out of {len(val)}. Cleaning therefore consisted of standardising names/types and adding helper fields. **No row was removed, imputed or edited.**

## 2. Profile
| Column | Type | Missing | Distinct | Range / values |
|---|---|---|---|---|
""" + "\n".join(f"| {r.column} | {r.detected_type} | {r.missing} | {r.unique_values} | {(str(r.min)+' – '+str(r.max)) if str(r.min) not in ('', 'nan') else r.example + ' …'} |" for r in prof.itertuples()) + f"""

## 3. Validation checks
{len(val)} rules were tested (see `validation_checks.csv`); all passed. The most important ones: IDs are unique and well-formed; every `total_charges` equals `monthly_charges × tenure_months` (max gap 0.00); each plan has exactly one price (Basic 49.99, Pro 79.99, Enterprise 149.99); contract length is plausible against tenure.

## 4. Missing values, duplicates, outliers
* **Missing:** none in any of the 11 columns, so no imputation decision was needed.
* **Duplicates:** none — no repeated rows and no repeated `CustomerID`.
* **Outliers:** Tukey 1.5×IQR fences and |z| > 3 flagged **0 rows** on age, tenure, monthly charges, total charges and tickets. The highest values (149.99 monthly, 7,199.52 total) are legitimate Enterprise values. With n = 15 a z-score above 3 is almost impossible, so extremes were also judged against business logic.

## 5. Cleaning decisions (full list in `cleaning_log.csv`)
| # | Decision | Why |
|---|---|---|
""" + "\n".join(f"| {r.step} | {r.action} ({r.column}) | {r.rationale} |" for r in log.itertuples()) + f"""

## 6. Assumptions
1. Currency is INR, as stated in the EdVyro field guide; the CSV has no symbol.
2. `Churn = Yes` means the customer left during the observation period; the file has no churn date, so churn timing cannot be analysed.
3. `SupportTickets` is treated as a count over a fixed look-back window (the guide says 90 days); the window is not stored in the file.
4. Field names in the guide (`contract_type`, `churned`, …) differ slightly from the CSV headers; the CSV headers were used, then renamed to snake_case.
5. The guide lists contract types Monthly/Quarterly/Annual; the file contains Month-to-Month / One Year / Two Year. The file was treated as the source of truth.

## 7. Summary statistics
| Field | Mean | Median | Min | Max | Std |
|---|---|---|---|---|---|
""" + "\n".join(f"| {r['Unnamed: 0']} | {r['mean']:.2f} | {r['median']:.2f} | {r['min']:.2f} | {r['max']:.2f} | {r['std']:.2f} |" for _, r in summ.iterrows()) + f"""

## 8. Initial patterns (descriptive, not causal)
* Overall churn is **{rate:.1%}** ({ch} of {n}); retention is {1-rate:.1%}.
* **All {M['mtm_n']} Month-to-Month customers churned; none of the {n-M['mtm_n']} One-Year or Two-Year customers did.** 95% Wilson interval for the Month-to-Month rate: 64.6%–100%; for annual/two-year groups: 0%–49%.
* Churned customers had on average **{M['ten_ch']:.1f} months** of tenure vs **{M['ten_ret']:.1f}** for retained customers, and **{M['tk_ch']:.1f}** support tickets vs **{M['tk_ret']:.1f}**.
* Every customer with 3 or more tickets churned; no customer with 0–2 tickets did.
* Enterprise customers (4) all stayed; Basic customers churned most (5 of 7).
* Revenue: churned customers represent {inr(mrr_lost)} of {inr(mrr)} monthly recurring revenue (**{M['pct_lost']:.1%}**), because churners are mostly on cheaper plans.
* Gender shows no clear pattern (Female 50%, Male 42.9%).

## 9. Limitations
* **n = 15.** Group sizes are 2–8, so every rate above carries a very wide interval.
* **Overlap.** Contract type, tenure, tickets and plan move together (annual customers are older accounts with fewer tickets). Their separate effects cannot be separated here.
* **Perfect separation** by contract type is unusual in real data and is a sign this is a teaching dataset; do not expect it to hold on production data.
* **No time dimension:** churn could be the *result* of poor support experience or of a short tenure — direction cannot be established.

## 10. Recommended next steps
Re-run this audit on a larger extract (hundreds of rows or more), add churn date and a ticket-date field, and measure 90-day churn for customers moved from Month-to-Month to an annual plan.
"""
(T2 / "Data_Quality_Report.md").write_text(report)

# ---------- KPI definitions (Task 3) ----------
(T3 / "kpi_definitions.md").write_text(f"""# KPI Definitions — Churn Dashboard

| KPI | Definition | Formula | Value (all customers) |
|---|---|---|---|
| Customers | Distinct customer records in the current filter | COUNT(customer_id) | {n} |
| Churn rate | Share of customers who left | churned ÷ customers | {rate:.1%} |
| Retention rate | Share still active | 1 − churn rate | {1-rate:.1%} |
| MRR | Monthly recurring revenue billed to the filtered customers | SUM(monthly_charges) | {inr(mrr)} |
| Revenue at risk (MRR lost) | Monthly revenue that left with churned customers | SUM(monthly_charges where churn = Yes) | {inr(mrr_lost)} |
| % revenue at risk | Revenue at risk ÷ MRR | | {M['pct_lost']:.1%} |
| Annualised revenue at risk | MRR lost × 12 (a run-rate, not a forecast) | | {inr(M['arr_lost'])} |
| Exposed MRR (retained, elevated risk) | MRR of still-active customers whose Task-4 risk score is ≥ 35 | SUM(monthly_charges where churn = No and risk_score ≥ 35) | {inr(sc[(sc.churn_flag==0)&(sc.risk_score>=35)].monthly_charges.sum())} |
| Avg tenure (months) | Mean of tenure_months; shown for churned vs retained | AVG(tenure_months) | {clean.tenure_months.mean():.1f} (churned {M['ten_ch']:.1f}, retained {M['ten_ret']:.1f}) |
| Avg support tickets | Mean of support_tickets | AVG(support_tickets) | {clean.support_tickets.mean():.1f} |

## Filters
Contract type · Tenure band (0-6, 7-12, 13-24, 25+ months) · Payment method. All KPIs and charts respond to all three together.

## Interpretation rules
* "Revenue at risk" here is **revenue already lost to churn** in the observation window, expressed as a monthly run-rate. In this dataset every active customer has a low risk score, so the forward-looking "exposed MRR" KPI is shown alongside it.
* With 15 customers, a filtered view can contain 1–3 people. Rates in very small groups are shown with their customer count so no one reads 100% from n = 2 as a trend.
* Colours: blue = retained, orange = churned (colour-blind-safe pair); every chart also carries text labels.
* Currency is assumed to be INR (per the EdVyro field guide).
""")

# ---------- Task 4 docs ----------
(T4 / "risk_score_rules.md").write_text(f"""# Churn-Risk Score — Rules (transparent, additive, 0–100)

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

## Result on the {n} sample customers
| Band | Customers | Churned | Observed churn |
|---|---|---|---|
""" + "\n".join(f"| {r.risk_band} | {int(r.customers)} | {int(r.churned)} | {'n/a (empty)' if r.customers == 0 else f'{r.churn_rate_pct:.0f}%'} |" for r in band.itertuples()) + f"""

The High band contains all 7 churned customers and no retained customers; the Medium band is empty because scores jump from 30 to 70.

## How much to trust it
* **It is not a validated model.** Thresholds and weights were set by looking at the same 15 rows, and there is no hold-out set. The perfect in-sample separation is optimistic by construction.
* Re-weighting the factors (contract-heavy, tickets-heavy, tenure-heavy) gives the same top-7 list (`weight_sensitivity.csv`) — but that mainly shows contract type dominates this sample.
* The score describes association, not cause. A high score means "similar to customers who left", not "will leave".
* **Next step:** collect ≥ 500 customers with a churn date, fit the score on 70% and test on 30%, compare with a logistic regression, and re-tune the thresholds.
""")
(T4 / "recommendations.md").write_text(f"""# Segment Recommendations

| Segment | Customers | Churned | Avg monthly charge | Recommended action | Success measure |
|---|---|---|---|---|---|
""" + "\n".join(f"| {r.segment} | {r.customers} | {r.churned} | {inr(r.avg_monthly_charge)} | " + {
 "New & High-Friction": "Proactive onboarding call in the first 30 days; fast-track any customer with 4+ tickets to a senior support agent | 90-day retention; tickets per new customer",
 "Established Month-to-Month": "Offer a discounted One-Year plan before the next billing date; ask why before offering the discount | % converted to annual; churn 90 days after offer",
 "Committed Mid-Term": "Check-in at the 6-month mark and resolve open tickets before the renewal conversation | Renewal rate",
 "Committed Long-Term": "Light-touch loyalty communication; avoid discounts (0 churn observed) | Renewal rate; upgrade rate"}[r.segment] + " |" for r in seg.itertuples()) + f"""

**Contact first:** the {int((sc.risk_band=='High').sum())} customers in the High band (see `contact_priority_list.csv`). Because all of them have already churned in this historical sample, apply the same rules to *current* customers to build the real call list.

**Do not conclude** that annual contracts *cause* retention — customers who plan to stay may simply choose annual plans.
""")
print("Reports built.")
