"""Builds Churn_KPI_Dashboard.xlsx: working dropdown filters (formulas), KPI cards, 6 charts, an insight box beside each chart."""
from pathlib import Path
import pandas as pd, xlsxwriter
ROOT = Path(__file__).resolve().parent.parent
clean = pd.read_csv(ROOT / "data/customer_churn_clean.csv"); sc = pd.read_csv(ROOT / "data/customer_churn_scored.csv")
df = clean.merge(sc[["customer_id", "segment", "risk_score", "risk_band"]], on="customer_id")
N = len(df); last = N + 1
cols = ["customer_id", "gender", "age", "tenure_months", "tenure_band", "subscription_type", "monthly_charges", "total_charges", "contract_type",
        "support_tickets", "ticket_band", "payment_method", "churn", "churn_flag", "segment", "risk_score", "risk_band"]
df = df[cols]
L = {c: chr(65 + i) for i, c in enumerate(cols + ["in_filter"])}
wb = xlsxwriter.Workbook(str(ROOT / "dashboard/Churn_KPI_Dashboard.xlsx"))
BLUE, ORANGE, NAVY = "#0072B2", "#D55E00", "#1F3A5F"
f_title = wb.add_format({"bold": True, "font_size": 20, "font_color": "white", "bg_color": NAVY, "valign": "vcenter"})
f_sub = wb.add_format({"font_color": "white", "bg_color": NAVY, "italic": True})
f_lab = wb.add_format({"bold": True, "align": "right", "font_color": NAVY})
f_in = wb.add_format({"bg_color": "#FFF2CC", "border": 1, "bold": True, "align": "center"})
f_kl = wb.add_format({"bold": True, "font_size": 10, "font_color": "#5B6675", "bg_color": "#F2F5F9", "align": "left", "left": 5, "left_color": NAVY})
f_kv = wb.add_format({"bold": True, "font_size": 22, "bg_color": "#F2F5F9", "align": "left", "left": 5, "left_color": NAVY})
f_kvp = wb.add_format({"bold": True, "font_size": 22, "bg_color": "#F2F5F9", "align": "left", "left": 5, "left_color": NAVY, "num_format": "0.0%"})
f_kvm = wb.add_format({"bold": True, "font_size": 22, "bg_color": "#F2F5F9", "align": "left", "left": 5, "left_color": NAVY, "num_format": "₹#,##0.00"})
f_kvd = wb.add_format({"bold": True, "font_size": 22, "bg_color": "#F2F5F9", "align": "left", "left": 5, "left_color": NAVY, "num_format": "0.0"})
f_ks = wb.add_format({"font_size": 9, "font_color": "#5B6675", "bg_color": "#F2F5F9", "align": "left", "left": 5, "left_color": NAVY, "text_wrap": True})
f_h = wb.add_format({"bold": True, "bg_color": NAVY, "font_color": "white", "border": 1})
f_ins = wb.add_format({"text_wrap": True, "valign": "top", "bg_color": "#FFF9EC", "border": 1, "border_color": "#E69F00", "font_size": 11})
f_insb = wb.add_format({"bold": True, "font_color": ORANGE}); f_pct = wb.add_format({"num_format": "0.0%"}); f_m = wb.add_format({"num_format": "#,##0.00"})
f_note = wb.add_format({"italic": True, "font_color": "#5B6675", "text_wrap": True, "valign": "top"})

dash = wb.add_worksheet("Dashboard"); data = wb.add_worksheet("Data"); calc = wb.add_worksheet("Calc"); lists = wb.add_worksheet("Lists"); defs = wb.add_worksheet("KPI_Definitions")

# ---- Data sheet ----
for j, c in enumerate(cols + ["in_filter"]): data.write(0, j, c, f_h)
for i, row in enumerate(df.itertuples(index=False), 1):
    for j, v in enumerate(row): data.write(i, j, v)
    r = i + 1
    data.write_formula(i, len(cols), f'=IF(AND(OR(Dashboard!$C$3="All",{L["contract_type"]}{r}=Dashboard!$C$3),OR(Dashboard!$F$3="All",{L["tenure_band"]}{r}=Dashboard!$F$3),OR(Dashboard!$I$3="All",{L["payment_method"]}{r}=Dashboard!$I$3)),1,0)', None, 1)
data.set_column(0, len(cols), 16); data.freeze_panes(1, 1); data.autofilter(0, 0, N, len(cols))
nm = {"d_ten": "tenure_months", "d_tband": "tenure_band", "d_mrr": "monthly_charges", "d_contract": "contract_type", "d_tick": "support_tickets", "d_tkband": "ticket_band",
      "d_pay": "payment_method", "d_churn": "churn", "d_flag": "churn_flag", "d_seg": "segment", "d_risk": "risk_score", "d_in": "in_filter"}
for k, c in nm.items(): wb.define_name(k, f"=Data!${L[c]}$2:${L[c]}${last}")

# ---- Lists sheet (dropdown sources) ----
TEN = ["0-6 months", "7-12 months", "13-24 months", "25+ months"]; CON = ["Month-to-Month", "One Year", "Two Year"]; PAY = sorted(df.payment_method.unique())
TIX = ["0 tickets", "1-2 tickets", "3-4 tickets", "5+ tickets"]; SEG = ["New & High-Friction", "Established Month-to-Month", "Committed Mid-Term", "Committed Long-Term"]
for j, (h, vals) in enumerate([("Contract type", CON), ("Tenure band", TEN), ("Payment method", PAY)]):
    lists.write(0, j, h, f_h)
    for i, v in enumerate(["All"] + vals, 1): lists.write(i, j, v)
lists.set_column(0, 2, 20)

# ---- Dashboard header + filters ----
dash.hide_gridlines(2); dash.set_column(0, 0, 2); dash.set_column(1, 16, 10.5); dash.set_row(0, 34)
dash.merge_range("A1:Q1", "  Customer Churn KPI Dashboard", f_title)
dash.merge_range("A2:Q2", "  Churn · retention · revenue at risk · tenure · segments  |  15 synthetic customers  |  currency assumed INR  |  change the yellow cells to filter", f_sub)
dash.write("B3", "Contract:", f_lab); dash.merge_range("C3:D3", "All", f_in)
dash.write("E3", "Tenure:", f_lab); dash.merge_range("F3:G3", "All", f_in)
dash.write("H3", "Payment:", f_lab); dash.merge_range("I3:J3", "All", f_in)
for cell, col in [("C3", "A"), ("F3", "B"), ("I3", "C")]:
    dash.data_validation(cell, {"validate": "list", "source": f"=Lists!${col}$2:${col}${ {'A': 5, 'B': 6, 'C': 6}[col] }", "error_title": "Pick from the list", "error_message": "Choose a value from the dropdown."})
dash.write_formula("L3", '=C3&" | "&F3&" | "&I3', wb.add_format({"font_color": "#5B6675"}), "All | All | All")
dash.write_formula("N3", '=SUM(d_in)&" of "&COUNTA(Data!$A$2:$A$' + str(last) + ')&" customers shown"', wb.add_format({"bold": True, "font_color": ORANGE}), f"{N} of {N} customers shown")

# ---- KPI cards (formulas respect the filters) ----
c0 = df; ch = int(c0.churn_flag.sum()); mrr = c0.monthly_charges.sum(); lost = c0[c0.churn_flag == 1].monthly_charges.sum()
exp = c0[(c0.churn_flag == 0) & (c0.risk_score >= 35)].monthly_charges.sum()
kpis = [("CUSTOMERS", "=SUM(d_in)", N, f_kv, "customers in current filter"),
        ("CHURN RATE", "=IF(SUM(d_in)=0,0,SUMIFS(d_flag,d_in,1)/SUM(d_in))", ch / N, f_kvp, "churned ÷ customers"),
        ("RETENTION RATE", "=IF(SUM(d_in)=0,0,1-SUMIFS(d_flag,d_in,1)/SUM(d_in))", 1 - ch / N, f_kvp, "1 − churn rate"),
        ("MRR", "=SUMIFS(d_mrr,d_in,1)", mrr, f_kvm, "monthly recurring revenue billed"),
        ("REVENUE AT RISK", "=SUMIFS(d_mrr,d_in,1,d_flag,1)", lost, f_kvm, "monthly revenue of churned customers"),
        ("% OF MRR AT RISK", "=IF(SUMIFS(d_mrr,d_in,1)=0,0,SUMIFS(d_mrr,d_in,1,d_flag,1)/SUMIFS(d_mrr,d_in,1))", lost / mrr, f_kvp, "revenue at risk ÷ MRR"),
        ("AVG TENURE · CHURNED", '=IFERROR(AVERAGEIFS(d_ten,d_in,1,d_flag,1),0)', c0[c0.churn_flag == 1].tenure_months.mean(), f_kvd, "months"),
        ("AVG TENURE · RETAINED", '=IFERROR(AVERAGEIFS(d_ten,d_in,1,d_flag,0),0)', c0[c0.churn_flag == 0].tenure_months.mean(), f_kvd, "months"),
        ("EXPOSED MRR", '=SUMIFS(d_mrr,d_in,1,d_flag,0,d_risk,">=35")', exp, f_kvm, "retained customers with risk score ≥ 35"),
        ("AVG SUPPORT TICKETS", '=IFERROR(AVERAGEIFS(d_tick,d_in,1),0)', c0.support_tickets.mean(), f_kvd, "per customer"),
        ("ANNUAL RUN-RATE LOST", "=SUMIFS(d_mrr,d_in,1,d_flag,1)*12", lost * 12, f_kvm, "revenue at risk × 12 (not a forecast)"),
        ("HIGH-RISK CUSTOMERS", '=COUNTIFS(d_in,1,d_risk,">=60")', int((c0.risk_score >= 60).sum()), f_kv, "risk score ≥ 60")]
for k, (lab, f, v, fmt, sub) in enumerate(kpis):
    r0 = 4 + (k // 4) * 4; cc = 1 + (k % 4) * 4
    dash.merge_range(r0, cc, r0, cc + 3, lab, f_kl); dash.merge_range(r0 + 1, cc, r0 + 1, cc + 3, "", fmt); dash.write_formula(r0 + 1, cc, f, fmt, v)
    dash.merge_range(r0 + 2, cc, r0 + 2, cc + 3, sub, f_ks); dash.set_row(r0 + 1, 32)

# ---- Calc tables + charts with written insights ----
def stat(dim, cat, flag=None):
    g = df[df[dim] == cat]; return len(g), int(g.churn_flag.sum()), g[g.churn_flag == 1].monthly_charges.sum(), g[g.churn_flag == 0].monthly_charges.sum()
blocks = [
 ("Churn by contract type", "d_contract", "contract_type", CON, "count",
  "Every Month-to-Month customer (7 of 7) churned, while none of the 8 customers on One-Year or Two-Year contracts did. Contract type is the clearest dividing line in the data.\n\nCaution: customers who already plan to stay may simply pick longer contracts, so this shows association, not cause."),
 ("Churn by tenure band", "d_tband", "tenure_band", TEN, "count",
  "All customers in their first 12 months churned (6 of 6) and none with more than 24 months did. Churn happens early, so the first year is where retention effort pays off.\n\nTenure overlaps with contract type here, so the two effects cannot be separated with 15 customers."),
 ("Churn by payment method", "d_pay", "payment_method", PAY, "count",
  "UPI (3 of 4) and Debit Card (2 of 2) look risky, Bank Transfer (0 of 3) looks safe. But every UPI and debit-card churner is on a month-to-month contract.\n\nTreat payment method as a symptom of contract type, not as a driver. Groups of 2–6 customers are too small to rely on."),
 ("Monthly revenue kept vs lost, by contract type", "d_contract", "contract_type", CON, "mrr",
  "All ₹409.93 of lost monthly revenue sits in Month-to-Month accounts. The Two-Year accounts bring in the most revenue and lost none, so protecting them matters, but discounting them is not needed.\n\nRevenue at risk is the monthly revenue already lost, not a forecast."),
 ("Churn by support tickets", "d_tkband", "ticket_band", TIX, "count",
  "Everyone with 3 or more tickets churned (7 of 7) and nobody with 0–2 tickets did. High ticket counts are an early-warning sign.\n\nWe cannot tell whether tickets caused the churn or were a symptom of an unhappy customer; the file has no dates."),
 ("Churn by behaviour segment", "d_seg", "segment", SEG, "count",
  "The two Month-to-Month segments (7 customers) hold all the churn. 'New & High-Friction' (month-to-month, ≤ 6 months, 4+ tickets) is the first group to call.\n\nCommitted Long-Term customers pay the most and none left, so they need light-touch care, not discounts."),
]
calc.write_row(0, 0, ["Block", "Category", "Customers", "Churned", "Retained", "Churn rate", "MRR lost", "MRR kept"], f_h); calc.set_column(0, 7, 24)
cr = 1; ROW0 = 19; BH = 17
dash.merge_range(ROW0 - 2, 1, ROW0 - 2, 16, "Charts and what they show (filters apply to every chart; the written insight describes the full dataset)", wb.add_format({"bold": True, "font_color": NAVY, "bottom": 2, "bottom_color": NAVY}))
for b, (title, nm_, dim, cats, kind, ins) in enumerate(blocks):
    start = cr
    for cat in cats:
        r = cr + 1; n_, c_, ml_, mk_ = stat(dim, cat)
        calc.write(cr, 0, title); calc.write(cr, 1, cat)
        calc.write_formula(cr, 2, f'=COUNTIFS({nm_},B{r},d_in,1)', None, n_); calc.write_formula(cr, 3, f'=COUNTIFS({nm_},B{r},d_in,1,d_flag,1)', None, c_)
        calc.write_formula(cr, 4, f"=C{r}-D{r}", None, n_ - c_); calc.write_formula(cr, 5, f"=IF(C{r}=0,0,D{r}/C{r})", f_pct, c_ / n_ if n_ else 0)
        calc.write_formula(cr, 6, f'=SUMIFS(d_mrr,{nm_},B{r},d_in,1,d_flag,1)', f_m, ml_); calc.write_formula(cr, 7, f'=SUMIFS(d_mrr,{nm_},B{r},d_in,1,d_flag,0)', f_m, mk_)
        cr += 1
    ch_ = wb.add_chart({"type": "column", "subtype": "stacked"}); first, lastr = start, cr - 1
    for name, colx, colr in [("Retained" if kind == "count" else "Revenue kept (₹)", 4 if kind == "count" else 7, BLUE), ("Churned" if kind == "count" else "Revenue lost (₹)", 3 if kind == "count" else 6, ORANGE)]:
        ch_.add_series({"name": name, "categories": ["Calc", first, 1, lastr, 1], "values": ["Calc", first, colx, lastr, colx], "fill": {"color": colr},
                        "data_labels": {"value": True, "font": {"color": "white", "bold": True}, "num_format": "#,##0;;;" if kind == "count" else "₹#,##0;;;"}, "gap": 60})
    ch_.set_title({"name": title, "name_font": {"size": 12}}); ch_.set_legend({"position": "bottom"}); ch_.set_y_axis({"visible": True, "major_gridlines": {"visible": True, "line": {"color": "#E5E9EE"}}, "name": "Customers" if kind == "count" else "₹ per month"})
    ch_.set_size({"width": 610, "height": 330}); top = ROW0 + b * BH
    dash.insert_chart(top, 1, ch_)
    dash.merge_range(top, 9, top + 15, 16, "", f_ins)
    dash.write_rich_string(top, 9, f_insb, "Insight\n", f_ins, ins, f_ins)
dash.write(ROW0 + len(blocks) * BH, 1, "Definitions are on the KPI_Definitions sheet. Colours: blue = retained, orange = churned (colour-blind-safe). Only 15 customers — groups of 1–7 people.", f_note)
dash.set_landscape(); dash.fit_to_pages(1, 0); dash.set_paper(9); dash.freeze_panes(3, 0)

# ---- KPI definitions sheet ----
defs.set_column(0, 0, 26); defs.set_column(1, 1, 70); defs.set_column(2, 2, 52)
for j, h in enumerate(["KPI", "Definition", "Formula (Excel names refer to the Data sheet columns)"]): defs.write(0, j, h, f_h)
defrows = [("Customers", "Customers in the current filter", "=SUM(d_in)"), ("Churn rate", "Share of customers who left", "churned ÷ customers"), ("Retention rate", "Share still active", "1 − churn rate"),
 ("MRR", "Monthly recurring revenue billed (monthly_charges)", "SUMIFS(monthly_charges, in_filter, 1)"), ("Revenue at risk", "Monthly revenue of churned customers — revenue already lost, as a monthly run-rate", "SUMIFS(monthly_charges, in_filter, 1, churn_flag, 1)"),
 ("% of MRR at risk", "Revenue at risk ÷ MRR", ""), ("Avg tenure", "Mean tenure_months, split churned vs retained", "AVERAGEIFS(tenure_months, …)"),
 ("Exposed MRR", "Monthly revenue of retained customers with a risk score ≥ 35 (rules in the Task 4 project)", "SUMIFS(monthly_charges, churn_flag, 0, risk_score, \">=35\")"),
 ("Annual run-rate lost", "Revenue at risk × 12; a run-rate, not a forecast", ""), ("Filters", "Contract type, tenure band and payment method (yellow cells on Dashboard). 'All' = no filter.", "in_filter column on the Data sheet")]
for i, r in enumerate(defrows, 1):
    for j, v in enumerate(r): defs.write(i, j, v, wb.add_format({"text_wrap": True, "valign": "top"}))
wb.close(); print("xlsx built")
