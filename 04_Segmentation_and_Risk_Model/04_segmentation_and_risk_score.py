# %% [markdown]
# # Task 04 — Behaviour Segmentation and Transparent Churn-Risk Score
# Input: `data/clean/customer_churn_clean.csv` (from Task 02).
# Output: four behaviour segments, a 0–100 rule-based risk score, risk bands and a contact-priority list.
#
# **Important honesty note:** with 15 customers there is no hold-out data, so the score is *not* a validated prediction model.
# It is a transparent prioritisation rule, checked descriptively against the churn labels that were used to design it.

# %%
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path.cwd()
ROOT = HERE if (HERE / "data").exists() else HERE.parent
OUT = ROOT / "04_Segmentation_and_Risk_Model"
(OUT / "charts").mkdir(exist_ok=True, parents=True)
df = pd.read_csv(ROOT / "data" / "clean" / "customer_churn_clean.csv")
BLUE, ORANGE, GREEN, GOLD = "#0072B2", "#D55E00", "#009E73", "#E69F00"
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold"})
print(df.shape)

# %% [markdown]
# ## 1. Behaviour segments (rule order matters — first match wins)
# | Segment | Rule | Why it is meaningful |
# |---|---|---|
# | **Committed Long-Term** | One/Two Year contract **and** tenure ≥ 24 months | Locked in, long history |
# | **Committed Mid-Term** | One/Two Year contract, tenure < 24 months | Locked in but younger relationship |
# | **New & High-Friction** | Month-to-Month, tenure ≤ 6 months **and** ≥ 4 support tickets | Early life + many problems |
# | **Established Month-to-Month** | Month-to-Month, everyone else | Free to leave any month |

# %%
def segment(r):
    if r.contract_type in ("One Year", "Two Year"):
        return "Committed Long-Term" if r.tenure_months >= 24 else "Committed Mid-Term"
    if r.tenure_months <= 6 and r.support_tickets >= 4:
        return "New & High-Friction"
    return "Established Month-to-Month"

df["segment"] = df.apply(segment, axis=1)
seg = (df.groupby("segment").agg(customers=("customer_id", "count"), churned=("churn_flag", "sum"),
        churn_rate_pct=("churn_flag", lambda s: round(100 * s.mean(), 1)),
        avg_tenure_months=("tenure_months", "mean"), avg_tickets=("support_tickets", "mean"),
        avg_age=("age", "mean"), mrr=("monthly_charges", "sum"), avg_monthly_charge=("monthly_charges", "mean")).round(1).reset_index())
order = ["New & High-Friction", "Established Month-to-Month", "Committed Mid-Term", "Committed Long-Term"]
seg = seg.set_index("segment").loc[order].reset_index()
seg.to_csv(OUT / "segment_summary.csv", index=False)
print(seg.to_string(index=False))

# %% [markdown]
# ## 2. Rule-based risk score (0–100, additive, fully explainable)
# | Factor | Levels → points | Max |
# |---|---|---|
# | Contract type | Month-to-Month 40 · One Year 10 · Two Year 0 | 40 |
# | Tenure | ≤ 6 mo 30 · 7–12 mo 20 · 13–24 mo 10 · > 24 mo 0 | 30 |
# | Support tickets (90 days) | ≥ 5: 30 · 3–4: 20 · 1–2: 10 · 0: 0 | 30 |
#
# **Bands:** High ≥ 60 · Medium 35–59 · Low < 35.
# **Deliberately left out:** payment method, gender, age, plan. With n = 15 these are tiny groups that overlap with contract and tenure,
# and adding them would only fit noise (payment method in particular looks "predictive" purely because UPI/Debit users happen to be month-to-month).

# %%
def contract_pts(c): return {"Month-to-Month": 40, "One Year": 10, "Two Year": 0}[c]
def tenure_pts(t): return 30 if t <= 6 else 20 if t <= 12 else 10 if t <= 24 else 0
def ticket_pts(k): return 30 if k >= 5 else 20 if k >= 3 else 10 if k >= 1 else 0

df["pts_contract"] = df["contract_type"].map(contract_pts)
df["pts_tenure"] = df["tenure_months"].map(tenure_pts)
df["pts_tickets"] = df["support_tickets"].map(ticket_pts)
df["risk_score"] = df[["pts_contract", "pts_tenure", "pts_tickets"]].sum(axis=1)
df["risk_band"] = pd.cut(df["risk_score"], bins=[-1, 34, 59, 100], labels=["Low", "Medium", "High"]).astype(str)
df["top_risk_driver"] = df[["pts_contract", "pts_tenure", "pts_tickets"]].idxmax(axis=1).map(
    {"pts_contract": "Contract type", "pts_tenure": "Short tenure", "pts_tickets": "Support tickets"})
df.loc[df["risk_score"] == 0, "top_risk_driver"] = "None"
df["contact_priority"] = df["risk_score"].rank(ascending=False, method="first").astype(int)
print(df.sort_values("risk_score", ascending=False)[["customer_id", "segment", "risk_score", "risk_band", "churn", "monthly_charges"]].to_string(index=False))

# %% [markdown]
# ## 3. Descriptive check against observed churn (not a validation)

# %%
band = (df.groupby("risk_band").agg(customers=("customer_id", "count"), churned=("churn_flag", "sum"),
        churn_rate_pct=("churn_flag", lambda s: round(100 * s.mean(), 1)), avg_score=("risk_score", "mean"), mrr=("monthly_charges", "sum")).round(1)
        .reindex(["High", "Medium", "Low"]).reset_index())
band[["customers", "churned", "mrr"]] = band[["customers", "churned", "mrr"]].fillna(0)   # Medium band is empty in this sample
band.to_csv(OUT / "risk_band_summary.csv", index=False)
print(band.to_string(index=False))

# rank-based AUC (probability a churner scores higher than a non-churner; ties count 0.5)
pos, neg = df.loc[df.churn_flag == 1, "risk_score"], df.loc[df.churn_flag == 0, "risk_score"]
auc = np.mean([(p > n) + 0.5 * (p == n) for p in pos for n in neg])
print(f"\nIn-sample rank separation (AUC) = {auc:.2f}  <- optimistic: rules were designed on these same 15 rows")
churners_high = int(((df.risk_band == "High") & (df.churn_flag == 1)).sum())
print(f"High band captures {churners_high} of {int(df.churn_flag.sum())} churners; false alarms in High band: {int(((df.risk_band=='High') & (df.churn_flag==0)).sum())}")

# sensitivity: does the band assignment survive reasonable changes to the weights?
variants = {"base 40/30/30": (1, 1, 1), "contract-heavy": (1.5, 0.75, 0.75), "tickets-heavy": (0.75, 0.75, 1.5), "tenure-heavy": (0.75, 1.5, 0.75)}
rows = []
for name, (a, b, c) in variants.items():
    s = df.pts_contract * a + df.pts_tenure * b + df.pts_tickets * c
    top7 = set(df.loc[s.rank(ascending=False, method="first") <= 7, "customer_id"])
    rows.append({"weights": name, "top7_are_churners": len(top7 & set(df.loc[df.churn_flag == 1, "customer_id"]))})
sens = pd.DataFrame(rows); sens.to_csv(OUT / "weight_sensitivity.csv", index=False)
print("\n(No customer lands in Medium: scores jump from 30 to 70, so the band is empty in this sample.)")
print("\nSensitivity of top-7 ranking to weight choices:\n", sens.to_string(index=False))

# %% [markdown]
# ## 4. Save scored dataset + charts

# %%
scored_cols = ["customer_id", "segment", "risk_score", "risk_band", "top_risk_driver", "contact_priority", "pts_contract", "pts_tenure", "pts_tickets"]
scored = df[["customer_id", "gender", "age", "tenure_months", "tenure_band", "subscription_type", "monthly_charges", "total_charges", "contract_type",
             "support_tickets", "payment_method", "churn", "churn_flag"]].join(df[scored_cols[1:]])
scored.sort_values("contact_priority").to_csv(ROOT / "data" / "clean" / "customer_churn_scored.csv", index=False)
df.sort_values("contact_priority")[["contact_priority", "customer_id", "segment", "risk_score", "risk_band", "top_risk_driver", "contract_type",
        "tenure_months", "support_tickets", "monthly_charges", "churn"]].to_csv(OUT / "contact_priority_list.csv", index=False)

fig, ax = plt.subplots(figsize=(6.4, 3.4))
colors = {"New & High-Friction": ORANGE, "Established Month-to-Month": GOLD, "Committed Mid-Term": BLUE, "Committed Long-Term": GREEN}
ax.barh(seg["segment"][::-1], seg["customers"][::-1], color=[colors[s] for s in seg["segment"][::-1]])
for i, (s, n, c) in enumerate(zip(seg["segment"][::-1], seg["customers"][::-1], seg["churn_rate_pct"][::-1])):
    ax.text(n + 0.1, i, f"{n} customers · {c:.0f}% churned", va="center", fontsize=8)
ax.set_xlim(0, 8.5); ax.set_title("Customers per behaviour segment"); ax.set_xlabel("Customers")
fig.tight_layout(); fig.savefig(OUT / "charts" / "01_segments.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.6))
d = df.sort_values("risk_score", ascending=False)
ax.bar(d["customer_id"].str[-4:], d["risk_score"], color=[ORANGE if c == 1 else BLUE for c in d["churn_flag"]])
ax.axhline(60, ls="--", color="#444", lw=1); ax.axhline(35, ls=":", color="#444", lw=1)
ax.text(14.4, 61, "High ≥ 60", ha="right", fontsize=8); ax.text(14.4, 36, "Medium ≥ 35", ha="right", fontsize=8)
ax.set_title("Risk score by customer (orange = churned)"); ax.set_xlabel("Customer ID (CUST-xxxx)"); ax.set_ylabel("Risk score (0-100)")
plt.setp(ax.get_xticklabels(), rotation=60, fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "charts" / "02_risk_scores.png"); plt.close(fig)
print("Saved scored dataset and charts.")

# %% [markdown]
# ## 5. Recommendations by segment (actions, not predictions)
# | Segment | Action | Measure |
# |---|---|---|
# | New & High-Friction | Proactive onboarding call + fast-track support within the first 30 days | 90-day retention, tickets per customer |
# | Established Month-to-Month | Offer a discounted One-Year plan before the next billing date | % converted to annual, churn after 90 days |
# | Committed Mid-Term | Check-in at 6 months before renewal; resolve open tickets | Renewal rate |
# | Committed Long-Term | Light-touch loyalty communication; do not discount | Renewal rate, upgrade rate |
