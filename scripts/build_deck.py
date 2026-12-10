from pathlib import Path
import json, pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION

ROOT = Path(__file__).resolve().parent.parent
M = json.load(open(ROOT / "data/clean/headline_metrics.json"))
for _k in ("n", "ch", "mtm_n"): M[_k] = int(M[_k])
sc = pd.read_csv(ROOT / "data/clean/customer_churn_scored.csv")
seg = pd.read_csv(ROOT / "04_Segmentation_and_Risk_Model/segment_summary.csv")
NAVY, BLUE, ORANGE, INK, MUTE, LIGHT, WHITE = (RGBColor.from_string(c) for c in ["1F3A5F", "0072B2", "D55E00", "1B2430", "5B6675", "F2F5F9", "FFFFFF"])
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
inr = lambda v: f"₹{v:,.2f}"

def text(sl, x, y, w, h, t, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    paras = t if isinstance(t, list) else [t]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); para.alignment = align
        r = para.add_run(); r.text = p; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = "Calibri"
        if i: para.space_before = Pt(6)
    if name: tb.name = name
    return tb

def rect(sl, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); s.fill.solid(); s.fill.fore_color.rgb = fill
    if line: s.line.color.rgb = line; s.line.width = Pt(0.75)
    else: s.line.fill.background()
    s.shadow.inherit = False; return s

def slide(title, notes=None, n=[1]):
    sl = prs.slides.add_slide(BLANK); n[0] += 1
    rect(sl, 0, 0, 13.333, 0.12, NAVY)
    text(sl, 0.6, 0.35, 12.1, 1.0, title, 28, True, NAVY, anchor=MSO_ANCHOR.MIDDLE, name="Title")
    text(sl, 0.6, 7.05, 9, 0.3, "Customer churn analysis · synthetic data (n = 15) · currency assumed INR", 10, color=MUTE)
    text(sl, 12.0, 7.05, 0.8, 0.3, str(n[0]), 10, color=MUTE, align=PP_ALIGN.RIGHT)
    if notes: sl.notes_slide.notes_text_frame.text = notes
    return sl

def card(sl, x, y, w, h, big, label, sub="", color=NAVY):
    rect(sl, x, y, w, h, LIGHT); rect(sl, x, y, 0.08, h, color)
    text(sl, x + 0.2, y + 0.1, w - 0.3, 0.9, big, 30, True, color, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, x + 0.2, y + 1.0, w - 0.3, 0.4, label, 13, True, INK)
    if sub: text(sl, x + 0.2, y + 1.4, w - 0.3, h - 1.45, sub, 11, color=MUTE)

def style_chart(ch, legend=True):
    ch.font.size = Pt(12); ch.font.name = "Calibri"; ch.has_legend = legend
    if legend: ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False

# 1 — title
sl = prs.slides.add_slide(BLANK); rect(sl, 0, 0, 13.333, 7.5, NAVY); rect(sl, 0.6, 3.55, 1.4, 0.07, ORANGE)
text(sl, 0.6, 1.9, 12, 1.6, "Who should we contact first to reduce avoidable churn?", 40, True, WHITE, anchor=MSO_ANCHOR.BOTTOM, name="Title")
text(sl, 0.6, 3.8, 11.5, 1.2, ["Executive analytics capstone — customer churn", "Data audit · KPIs · segments · transparent risk score · recommendations"], 18, color=RGBColor.from_string("D6E2F0"))
text(sl, 0.6, 6.6, 12, 0.4, "Synthetic dataset of 15 subscription customers. Findings are descriptive, not causal.", 12, color=RGBColor.from_string("9FB4CC"))

# 2 — executive summary
sl = slide("Contact Month-to-Month customers first — they account for every churn in the sample",
           "Answer first. Audience: retention team. Decision: whom to contact first. Metric: churn rate by contract type. Uncertainty: n=15. Next measurement: 90-day churn after an annual-plan offer.")
rows = [("Audience", "Customer-retention team of the subscription business"),
        ("Decision", "Which customers to contact first, and with what offer"),
        ("Supporting metric", f"All {M['mtm_n']} Month-to-Month customers churned (100%); 0 of {M['n']-M['mtm_n']} annual / two-year customers did. Churn overall: {M['rate']:.1%}"),
        ("Revenue at stake", f"{inr(M['mrr_lost'])} of {inr(M['mrr'])} monthly revenue ({M['pct_lost']:.1%}) has already left; run-rate {inr(M['arr_lost'])} per year"),
        ("Uncertainty", f"Only {M['n']} customers. Group sizes are 2–8; the 95% interval for the Month-to-Month churn rate is 65%–100%. Contract, tenure and tickets overlap, so causes cannot be separated"),
        ("Next measurement", "Offer an annual plan to new Month-to-Month customers; compare 90-day churn with a similar group not contacted")]
y = 1.55
for k, v in rows:
    rect(sl, 0.6, y, 2.6, 0.8, NAVY if k != "Supporting metric" else ORANGE); text(sl, 0.7, y, 2.4, 0.8, k, 15, True, WHITE, anchor=MSO_ANCHOR.MIDDLE)
    rect(sl, 3.2, y, 9.5, 0.8, LIGHT); text(sl, 3.35, y, 9.25, 0.8, v, 14, anchor=MSO_ANCHOR.MIDDLE); y += 0.9

# 3 — data quality
sl = slide("The data is clean: 15 of 15 validation checks passed and no rows were removed",
           "Audit covered missing values, duplicates, impossible values, outliers, and arithmetic consistency of total charges.")
for i, (b, l, s) in enumerate([("0", "Missing values", "11 columns × 15 rows checked"), ("0", "Duplicates", "No repeated rows or customer IDs"),
                               ("15/15", "Checks passed", "IDs, ranges, categories, plan prices, total = monthly × tenure"), ("0", "Outliers", "IQR and z-score; max 149.99 is the Enterprise list price")]):
    card(sl, 0.6 + i * 3.1, 1.6, 2.9, 2.3, b, l, s, BLUE)
text(sl, 0.6, 4.25, 12, 0.4, "What cleaning did", 18, True, NAVY)
text(sl, 0.6, 4.7, 12.1, 2.1, ["Trimmed text, standardised labels (kept the UPI acronym), converted types, renamed columns to snake_case.",
      "Added helper fields: numeric churn flag, tenure and ticket bands, expected vs billed total charges.",
      "Everything is logged in cleaning_log.csv; the Python notebook and Excel workbook reproduce the result."], 15, color=INK)

# 4 — KPIs
sl = slide("Nearly half of customers have churned, taking about a third of monthly revenue",
           "Churned customers are mostly on cheaper plans, so the share of revenue lost is lower than the share of customers lost.")
kp = [(f"{M['rate']:.1%}", "Churn rate", f"{M['ch']} of {M['n']} customers", ORANGE), (f"{1-M['rate']:.1%}", "Retention rate", f"{M['n']-M['ch']} customers still active", BLUE),
      (inr(M['mrr_lost']), "Revenue at risk (MRR lost)", f"{M['pct_lost']:.1%} of {inr(M['mrr'])} MRR", ORANGE), (f"{M['ten_ch']:.1f} vs {M['ten_ret']:.1f}", "Avg tenure (months)", "churned vs retained customers", NAVY)]
for i, (b, l, s, c) in enumerate(kp): card(sl, 0.6 + i * 3.1, 1.7, 2.9, 2.4, b, l, s, c)
text(sl, 0.6, 4.5, 12.1, 2.3, [f"Churned customers averaged {M['tk_ch']:.1f} support tickets versus {M['tk_ret']:.1f} for retained customers.",
      "Revenue at risk = monthly charges of churned customers (a monthly run-rate already lost). It is not a forecast.",
      "An interactive version with filters for contract, tenure and payment method is in the dashboard file."], 15)

# 5 — contract chart
sl = slide("Every churned customer was on a Month-to-Month contract",
           "Contract type is the single strongest separator. But customers who plan to stay may simply choose longer contracts, so this is association not cause.")
cd = CategoryChartData(); order = ["Month-to-Month", "One Year", "Two Year"]; cd.categories = order
g = sc.groupby("contract_type").churn_flag.agg(["sum", "count"]).loc[order]
cd.add_series("Retained", [int(c - s) for s, c in zip(g["sum"], g["count"])]); cd.add_series("Churned", [int(s) for s in g["sum"]])
gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(0.6), Inches(1.5), Inches(7.2), Inches(5.3), cd); ch = gf.chart; style_chart(ch)
for s, col in zip(ch.plots[0].series, [BLUE, ORANGE]):
    s.format.fill.solid(); s.format.fill.fore_color.rgb = col
ch.plots[0].has_data_labels = True; ch.plots[0].data_labels.font.size = Pt(13); ch.plots[0].data_labels.font.color.rgb = WHITE; ch.plots[0].data_labels.position = XL_LABEL_POSITION.CENTER
ch.value_axis.has_major_gridlines = False; ch.value_axis.visible = False; ch.has_title = True; ch.chart_title.text_frame.text = "Customers by contract type"; ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
text(sl, 8.2, 1.7, 4.6, 5, ["Month-to-Month: 7 of 7 churned", "One Year: 0 of 4 churned", "Two Year: 0 of 4 churned",
      "Small numbers: even 0 of 4 is consistent with a true churn rate of up to 49%.", "Payment method (UPI, debit card) looks risky only because those customers are all month-to-month."], 15)

# 6 — tenure and tickets
sl = slide("Short tenure and 3+ support tickets go together with churn",
           "Ticket and tenure bands overlap with contract type; their separate effects cannot be isolated with 15 rows.")
cd = CategoryChartData(); tb = ["0-6 months", "7-12 months", "13-24 months", "25+ months"]; cd.categories = tb
gg = sc.groupby("tenure_band").churn_flag.agg(["sum", "count"]).loc[tb]; cd.add_series("Churn rate (%)", [round(100 * s / c, 0) for s, c in zip(gg["sum"], gg["count"])])
gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.5), Inches(6.1), Inches(5.3), cd); ch = gf.chart; style_chart(ch, False)
ch.plots[0].series[0].format.fill.solid(); ch.plots[0].series[0].format.fill.fore_color.rgb = ORANGE
ch.plots[0].has_data_labels = True; ch.plots[0].data_labels.font.size = Pt(13); ch.plots[0].data_labels.number_format = '0"%"'; ch.plots[0].data_labels.number_format_is_linked = False
ch.value_axis.maximum_scale = 110; ch.value_axis.has_major_gridlines = False; ch.value_axis.visible = False
ch.has_title = True; ch.chart_title.text_frame.text = "Churn rate by tenure band (%)"; ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
cd = CategoryChartData(); tk = ["0 tickets", "1-2 tickets", "3-4 tickets", "5+ tickets"]; cd.categories = tk
t = sc.assign(tb=pd.cut(sc.support_tickets, [-1, 0, 2, 4, 99], labels=tk)).groupby("tb", observed=True).churn_flag.agg(["sum", "count"]).loc[tk]
cd.add_series("Churn rate (%)", [round(100 * s / c, 0) for s, c in zip(t["sum"], t["count"])])
gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.9), Inches(1.5), Inches(6.0), Inches(5.3), cd); ch = gf.chart; style_chart(ch, False)
ch.plots[0].series[0].format.fill.solid(); ch.plots[0].series[0].format.fill.fore_color.rgb = BLUE
ch.plots[0].has_data_labels = True; ch.plots[0].data_labels.font.size = Pt(13); ch.plots[0].data_labels.number_format = '0"%"'; ch.plots[0].data_labels.number_format_is_linked = False
ch.value_axis.maximum_scale = 110; ch.value_axis.has_major_gridlines = False; ch.value_axis.visible = False
ch.has_title = True; ch.chart_title.text_frame.text = "Churn rate by support tickets (%)"; ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)

# 7 — segments table
sl = slide("Four behaviour segments: the two Month-to-Month groups hold all the churn",
           "Segments are defined by simple rules so any team member can apply them to current customers.")
hdr = ["Segment", "Rule", "Customers", "Churned", "Avg tenure", "Avg tickets", "Avg monthly"]
rules = {"New & High-Friction": "Month-to-Month, ≤ 6 months, ≥ 4 tickets", "Established Month-to-Month": "Other Month-to-Month customers", "Committed Mid-Term": "One/Two Year, tenure < 24 months", "Committed Long-Term": "One/Two Year, tenure ≥ 24 months"}
tbl = sl.shapes.add_table(len(seg) + 1, len(hdr), Inches(0.6), Inches(1.7), Inches(12.1), Inches(3.4)).table
for j, w in enumerate([2.6, 3.9, 1.1, 1.0, 1.2, 1.2, 1.1]): tbl.columns[j].width = Inches(w)
def cell(r, c, v, bold=False, fill=None, color=INK, align=PP_ALIGN.LEFT):
    ce = tbl.cell(r, c); ce.text = str(v); p = ce.text_frame.paragraphs[0]; p.alignment = align
    for run in p.runs: run.font.size = Pt(14); run.font.bold = bold; run.font.color.rgb = color; run.font.name = "Calibri"
    ce.vertical_anchor = MSO_ANCHOR.MIDDLE; ce.fill.solid(); ce.fill.fore_color.rgb = fill or WHITE
for j, h in enumerate(hdr): cell(0, j, h, True, NAVY, WHITE, PP_ALIGN.LEFT if j < 2 else PP_ALIGN.CENTER)
for i, r in enumerate(seg.itertuples(), 1):
    f = LIGHT if i % 2 else WHITE
    for j, v in enumerate([r.segment, rules[r.segment], r.customers, f"{int(r.churned)} ({r.churn_rate_pct:.0f}%)", f"{r.avg_tenure_months:.1f} mo", f"{r.avg_tickets:.1f}", inr(r.avg_monthly_charge)]):
        cell(i, j, v, j == 0, f, ORANGE if (j == 3 and r.churned > 0) else INK, PP_ALIGN.LEFT if j < 2 else PP_ALIGN.CENTER)
text(sl, 0.6, 5.5, 12.1, 1.3, ["Committed Long-Term customers pay the most (about ₹136 a month) and none churned — avoid discounting them.",
      "New & High-Friction customers are the clearest first call: short tenure, many tickets, no contract commitment."], 15)

# 8 — risk score
sl = slide("A transparent 0–100 risk score ranks customers for outreach",
           "Additive rule score; not a validated model. Weights set from Task 2 patterns. Payment method deliberately excluded.")
for i, (t_, b_, pts) in enumerate([("Contract type", "Month-to-Month 40 · One Year 10 · Two Year 0", "max 40"), ("Tenure", "≤ 6 mo 30 · 7–12 mo 20 · 13–24 mo 10 · > 24 mo 0", "max 30"), ("Support tickets", "≥ 5: 30 · 3–4: 20 · 1–2: 10 · 0: 0", "max 30")]):
    rect(sl, 0.6, 1.6 + i * 1.15, 7.4, 1.0, LIGHT); rect(sl, 0.6, 1.6 + i * 1.15, 0.08, 1.0, BLUE)
    text(sl, 0.85, 1.65 + i * 1.15, 4.0, 0.4, t_, 16, True, NAVY); text(sl, 0.85, 2.05 + i * 1.15, 6.0, 0.5, b_, 13, color=INK); text(sl, 6.7, 1.65 + i * 1.15, 1.2, 0.9, pts, 14, True, BLUE, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
text(sl, 0.6, 5.1, 7.4, 1.8, ["Bands: High ≥ 60 · Medium 35–59 · Low < 35", "Left out on purpose: payment method, gender, age, plan — too few customers and they overlap with contract and tenure."], 14)
hi = sc[sc.risk_band == "High"]; lo = sc[sc.risk_band == "Low"]
card(sl, 8.4, 1.6, 4.3, 2.2, f"{len(hi)} of {len(hi)}", "High-band customers churned", f"Scores {hi.risk_score.min()}–{hi.risk_score.max()}; {inr(hi.monthly_charges.sum())} MRR", ORANGE)
card(sl, 8.4, 4.0, 4.3, 2.2, f"{int(lo.churn_flag.sum())} of {len(lo)}", "Low-band customers churned", f"Scores {lo.risk_score.min()}–{lo.risk_score.max()}", BLUE)
text(sl, 8.4, 6.3, 4.4, 0.7, "In-sample check only — rules were set on these same 15 rows.", 12, color=MUTE)

# 9 — recommendations
sl = slide("Recommendation: act on Month-to-Month customers, starting with new high-ticket accounts",
           "Impact figures are arithmetic on this sample, not forecasts. They exclude the cost of any discount offered.")
recs = [("1  Call new high-friction customers within 30 days", "Fast-track support for anyone with 4+ tickets in their first 6 months."),
        ("2  Offer a One-Year plan to Month-to-Month customers", "Before the next billing date; ask why they are unhappy before discounting."),
        ("3  Leave committed long-term customers alone", "Zero churn observed — discounts here only cost margin."),
        ("4  Score current customers weekly", "Use risk_score ≥ 60 as the call list; review thresholds once ≥ 500 customers are available.")]
for i, (a, b) in enumerate(recs):
    y = 1.55 + i * 1.2; rect(sl, 0.6, y, 7.3, 1.05, LIGHT); rect(sl, 0.6, y, 0.08, 1.05, ORANGE)
    text(sl, 0.85, y + 0.05, 6.9, 0.45, a, 16, True, NAVY); text(sl, 0.85, y + 0.5, 6.9, 0.5, b, 13, color=INK)
rect(sl, 8.3, 1.55, 4.4, 4.65, NAVY)
text(sl, 8.5, 1.65, 4.0, 0.4, "Illustrative impact (per month)", 15, True, WHITE)
sav = [(0.25, "Save 1 in 4"), (0.5, "Save 1 in 2")]
yy = 2.2
for p, lab in sav:
    text(sl, 8.5, yy, 4.0, 0.35, lab + " customers like those lost", 12, color=RGBColor.from_string("C8D6E8"))
    text(sl, 8.5, yy + 0.35, 4.0, 0.7, f"{inr(M['mrr_lost'] * p)} / month", 26, True, WHITE)
    text(sl, 8.5, yy + 1.0, 4.0, 0.4, f"≈ {inr(M['mrr_lost'] * p * 12)} a year", 13, color=RGBColor.from_string("F5B27A")); yy += 1.7
text(sl, 8.5, 5.55, 4.0, 0.6, "Arithmetic on this sample, not a forecast; excludes discount cost.", 11, color=RGBColor.from_string("C8D6E8"))
text(sl, 0.6, 6.45, 12.1, 0.5, f"Reference point: an average Month-to-Month customer pays {inr(M['avg_mtm'])} a month ≈ {inr(M['avg_mtm'] * 12)} a year.", 13, color=MUTE)

# 10 — limits & next
sl = slide("Limits and next measurement: treat this as a hypothesis to test, not a proven result",
           "Honest limits slide. Separate descriptive findings from predictions; no causal claims.")
text(sl, 0.6, 1.5, 5.9, 0.4, "Limitations", 20, True, ORANGE)
text(sl, 0.6, 2.0, 5.9, 4.8, ["15 synthetic customers: every group has 2–8 people and very wide uncertainty.", "Contract, tenure, tickets and plan overlap — we cannot say which one matters most.",
      "Perfect separation by contract type is unusual in real data.", "No churn dates, so we cannot say whether tickets came before churn.", "The risk score is not validated on unseen data."], 15)
text(sl, 6.9, 1.5, 5.9, 0.4, "Next measurement", 20, True, BLUE)
text(sl, 6.9, 2.0, 5.9, 4.8, ["Pilot: offer an annual plan to Month-to-Month customers; keep a similar group as a comparison.", "Metric: 90-day churn rate and % converted to annual plans.",
      "Data: collect ≥ 500 customers with churn date and ticket dates.", "Model: fit the score on 70%, test on 30%, compare with logistic regression.", "Review: update this deck when the pilot has 90 days of results."], 15)

prs.save(ROOT / "05_Executive_Capstone" / "Executive_Analytics_Capstone.pptx"); print("deck saved")
