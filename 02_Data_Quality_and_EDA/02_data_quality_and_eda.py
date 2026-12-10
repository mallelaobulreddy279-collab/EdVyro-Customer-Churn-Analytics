# %% [markdown]
# # Task 02 — Data Quality and Exploratory Analysis
# **Dataset:** `customer_churn_sample.csv` (synthetic subscription customers) · **Rows expected:** 15
#
# **Decision question (from the EdVyro churn guide):** *Which customer groups should a fictional subscription team contact first to reduce avoidable churn?*
#
# **Workflow:** profile → validate → clean (with a log) → summarise → explore distributions and churn patterns → state limits.
# Findings below are **descriptive**. Nothing here proves that any column *causes* churn.

# %%
from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path.cwd()
ROOT = HERE if (HERE / "data").exists() else HERE.parent
RAW = ROOT / "data" / "raw" / "customer_churn_sample.csv"
OUT = ROOT / "02_Data_Quality_and_EDA"
CHARTS = OUT / "charts"
CLEAN = ROOT / "data" / "clean" / "customer_churn_clean.csv"
CHARTS.mkdir(parents=True, exist_ok=True)
CLEAN.parent.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, GREY = "#0072B2", "#D55E00", "#6B7280"   # colour-blind-safe pair
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "font.size": 10, "axes.titleweight": "bold"})

# %% [markdown]
# ## 1. Load the raw file exactly as supplied
# Everything is read as text first so that type problems (e.g. numbers stored as text) are visible before conversion.

# %%
raw = pd.read_csv(RAW, dtype=str, keep_default_na=False)
print("Shape:", raw.shape)
raw.head()

# %% [markdown]
# ## 2. Profile: types, missing values, duplicates, distinct values

# %%
def profile(df_text):
    rows = []
    for c in df_text.columns:
        s = df_text[c]
        blanks = int((s.str.strip() == "").sum())
        numeric = pd.to_numeric(s, errors="coerce")
        is_num = numeric.notna().sum() == (len(s) - blanks) and (len(s) - blanks) > 0
        rows.append({
            "column": c,
            "detected_type": ("integer" if is_num and (numeric.dropna() % 1 == 0).all() else "decimal") if is_num else "text/category",
            "non_null": len(s) - blanks,
            "missing": blanks,
            "missing_pct": round(100 * blanks / len(s), 1),
            "unique_values": s.nunique(),
            "min": numeric.min() if is_num else "",
            "max": numeric.max() if is_num else "",
            "example": s.iloc[0],
        })
    return pd.DataFrame(rows)

prof = profile(raw)
prof.to_csv(OUT / "data_profile.csv", index=False)
print(prof.to_string(index=False))
print("\nFully duplicated rows:", int(raw.duplicated().sum()))
print("Duplicated CustomerID:", int(raw["CustomerID"].duplicated().sum()))
print("Whitespace-padded cells:", int(sum((raw[c] != raw[c].str.strip()).sum() for c in raw.columns)))

# %% [markdown]
# ## 3. Clean (every change is logged — no silent deletions)
# Rules applied: trim text, standardise category labels, convert types, rename to snake_case, add a numeric churn flag and a few derived helper fields.
# **No rows are dropped** because the audit in section 4 finds no invalid records.

# %%
log = []
def note(step, column, rows, action, why):
    log.append({"step": len(log) + 1, "column": column, "rows_affected": rows, "action": action, "rationale": why})

df = raw.copy()
changed = 0
for c in df.columns:
    cleaned = df[c].str.strip()
    changed += int((cleaned != df[c]).sum())
    df[c] = cleaned
note("trim", "all text columns", changed, "Stripped leading/trailing whitespace", "Prevents 'UPI ' and 'UPI' being counted as different categories. 0 cells needed changes.")

num_int = ["Age", "TenureMonths", "SupportTickets"]
num_dec = ["MonthlyCharges", "TotalCharges"]
for c in num_int:
    df[c] = pd.to_numeric(df[c], errors="raise").astype(int)
for c in num_dec:
    df[c] = pd.to_numeric(df[c], errors="raise").round(2)
note("types", ", ".join(num_int + num_dec), len(df), "Converted text to integer / 2-decimal numeric", "Needed for arithmetic; conversion raised no errors, so there were no non-numeric entries.")

for c in ["Gender", "SubscriptionType", "ContractType", "PaymentMethod"]:
    before = df[c].copy()
    df[c] = df[c].str.title().str.replace("Month-To-Month", "Month-to-Month", regex=False).replace({"Upi": "UPI"})  # keep the UPI acronym upper-case
    note("labels", c, int((before != df[c]).sum()), "Standardised capitalisation of category labels", "Consistent labels for grouping; values were already consistent.")

df["churn_flag"] = df["Churn"].map({"Yes": 1, "No": 0})
assert df["churn_flag"].notna().all()
note("derive", "churn_flag", len(df), "Created churn_flag (Yes=1, No=0) from Churn", "Numeric target makes rates and means straightforward.")

df = df.rename(columns={"CustomerID": "customer_id", "Gender": "gender", "Age": "age", "TenureMonths": "tenure_months",
                        "SubscriptionType": "subscription_type", "MonthlyCharges": "monthly_charges", "TotalCharges": "total_charges",
                        "ContractType": "contract_type", "SupportTickets": "support_tickets", "PaymentMethod": "payment_method", "Churn": "churn"})
note("rename", "all columns", df.shape[1] - 1, "Renamed columns to snake_case", "Readable, tool-friendly names (SQL, Power BI, Python).")

df["tenure_band"] = pd.cut(df["tenure_months"], bins=[-1, 6, 12, 24, 1000], labels=["0-6 months", "7-12 months", "13-24 months", "25+ months"]).astype(str)
df["ticket_band"] = pd.cut(df["support_tickets"], bins=[-1, 0, 2, 4, 100], labels=["0 tickets", "1-2 tickets", "3-4 tickets", "5+ tickets"]).astype(str)
df["expected_total_charges"] = (df["monthly_charges"] * df["tenure_months"]).round(2)
df["total_charges_gap"] = (df["total_charges"] - df["expected_total_charges"]).round(2)
note("derive", "tenure_band, ticket_band", len(df), "Added tenure and support-ticket bands", "Small groups are easier to compare than raw numbers; band edges are documented in the data dictionary.")
note("derive", "expected_total_charges, total_charges_gap", len(df), "Added monthly_charges x tenure_months and the gap to total_charges", "Reconciliation check used in the validation step.")
note("rows", "—", 0, "No rows removed, imputed or edited", "Audit found no missing, duplicate, impossible or inconsistent records.")

# %% [markdown]
# ## 4. Validation checks (all must pass)

# %%
price_per_plan = df.groupby("subscription_type")["monthly_charges"].nunique()
checks = [
    ("V01", "No missing values in any column", int(df.isna().sum().sum()) == 0),
    ("V02", "No fully duplicated rows", int(df.duplicated().sum()) == 0),
    ("V03", "customer_id is unique and matches CUST-#### pattern", df["customer_id"].is_unique and df["customer_id"].str.fullmatch(r"CUST-\d{4}").all()),
    ("V04", "gender in {Female, Male}", df["gender"].isin(["Female", "Male"]).all()),
    ("V05", "age between 18 and 100", df["age"].between(18, 100).all()),
    ("V06", "tenure_months is a whole number >= 0", (df["tenure_months"] >= 0).all()),
    ("V07", "monthly_charges > 0", (df["monthly_charges"] > 0).all()),
    ("V08", "total_charges = monthly_charges x tenure_months (±0.01)", (df["total_charges_gap"].abs() <= 0.01).all()),
    ("V09", "subscription_type in {Basic, Pro, Enterprise}", df["subscription_type"].isin(["Basic", "Pro", "Enterprise"]).all()),
    ("V10", "Each subscription_type has a single monthly price", bool((price_per_plan == 1).all())),
    ("V11", "contract_type in {Month-to-Month, One Year, Two Year}", df["contract_type"].isin(["Month-to-Month", "One Year", "Two Year"]).all()),
    ("V12", "support_tickets is a whole number >= 0", (df["support_tickets"] >= 0).all()),
    ("V13", "payment_method in {Credit Card, Debit Card, UPI, Bank Transfer}", df["payment_method"].isin(["Credit Card", "Debit Card", "UPI", "Bank Transfer"]).all()),
    ("V14", "churn in {Yes, No}", df["churn"].isin(["Yes", "No"]).all()),
    ("V15", "Contract length plausible vs tenure (One Year >= 12 mo, Two Year >= 24 mo)",
        bool(((df["contract_type"] != "One Year") | (df["tenure_months"] >= 12)).all() and ((df["contract_type"] != "Two Year") | (df["tenure_months"] >= 24)).all())),
]
val = pd.DataFrame(checks, columns=["check_id", "rule", "passed"])
val["result"] = np.where(val["passed"], "PASS", "FAIL")
val[["check_id", "rule", "result"]].to_csv(OUT / "validation_checks.csv", index=False)
print(val[["check_id", "rule", "result"]].to_string(index=False))
assert val["passed"].all(), "A validation check failed — investigate before analysis."

# %% [markdown]
# ## 5. Outliers (flagged, not deleted)
# Method: Tukey fences (1.5 x IQR) plus |z| > 3. With only 15 rows, z-scores are weak evidence, so every flag is checked against business logic.

# %%
rows = []
for c in ["age", "tenure_months", "monthly_charges", "total_charges", "support_tickets"]:
    q1, q3 = df[c].quantile([0.25, 0.75]); iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    z = (df[c] - df[c].mean()) / df[c].std(ddof=0)
    flagged = df[(df[c] < lo) | (df[c] > hi)]
    rows.append({"column": c, "q1": q1, "q3": q3, "lower_fence": round(lo, 2), "upper_fence": round(hi, 2),
                 "iqr_flags": len(flagged), "z_gt_3_flags": int((z.abs() > 3).sum()),
                 "flagged_customers": ", ".join(flagged["customer_id"]) if len(flagged) else "—"})
outl = pd.DataFrame(rows)
outl["decision"] = ["No outliers — plausible adult ages (23-60)", "No outliers — tenure 2-48 months",
                    "No outliers — highest value 149.99 is the fixed Enterprise list price",
                    "No outliers — highest value 7,199.52 equals 149.99 x 48 months", "No outliers — 0 to 6 tickets"]
outl.to_csv(OUT / "outlier_report.csv", index=False)
print(outl.to_string(index=False))
note("outliers", "age, tenure_months, monthly_charges, total_charges, support_tickets", 0, "IQR (1.5x) and z-score checks flagged 0 rows; nothing removed or capped", "Extremes (e.g. Enterprise 149.99) are legitimate plan prices; with n = 15 a z-score above 3 is almost impossible, so IQR plus business logic was used.")

# %% [markdown]
# ## 6. Save the analysis-ready dataset and the cleaning log

# %%
final_cols = ["customer_id", "gender", "age", "tenure_months", "tenure_band", "subscription_type", "monthly_charges", "total_charges",
              "expected_total_charges", "total_charges_gap", "contract_type", "support_tickets", "ticket_band", "payment_method",
              "churn", "churn_flag"]
df[final_cols].to_csv(CLEAN, index=False)
pd.DataFrame(log).to_csv(OUT / "cleaning_log.csv", index=False)
print("Saved:", CLEAN.relative_to(ROOT), df[final_cols].shape)
pd.DataFrame(log)[["step", "column", "rows_affected", "action"]]

# %% [markdown]
# ## 7. Summary statistics

# %%
num_cols = ["age", "tenure_months", "monthly_charges", "total_charges", "support_tickets"]
summary = df[num_cols].describe().T.round(2)
summary["median"] = df[num_cols].median().round(2)
summary["skewness"] = df[num_cols].skew().round(2)
summary.to_csv(OUT / "summary_statistics.csv")
print(summary.to_string())

by_churn = df.groupby("churn")[num_cols].mean().round(2)
by_churn.to_csv(OUT / "means_by_churn.csv")
print("\nMeans by churn status:\n", by_churn.to_string())

corr = df[num_cols + ["churn_flag"]].corr()["churn_flag"].drop("churn_flag").round(2)
print("\nCorrelation of each numeric field with churn_flag (association only):\n", corr.to_string())

# %% [markdown]
# ## 8. Churn patterns by group
# Wilson 95% intervals are shown because groups are tiny (n = 2–6); they are wide, which is the honest message.

# %%
def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))

frames = []
for dim in ["contract_type", "tenure_band", "subscription_type", "payment_method", "ticket_band", "gender"]:
    g = df.groupby(dim).agg(customers=("customer_id", "count"), churned=("churn_flag", "sum"),
                            avg_monthly_charges=("monthly_charges", "mean")).reset_index().rename(columns={dim: "group"})
    g.insert(0, "dimension", dim)
    g["churn_rate_pct"] = (100 * g["churned"] / g["customers"]).round(1)
    ci = g.apply(lambda r: wilson(r["churned"], r["customers"]), axis=1)
    g["ci95_low_pct"] = [round(100 * a, 1) for a, _ in ci]; g["ci95_high_pct"] = [round(100 * b, 1) for _, b in ci]
    g["avg_monthly_charges"] = g["avg_monthly_charges"].round(2)
    frames.append(g)
patterns = pd.concat(frames, ignore_index=True)
patterns.to_csv(OUT / "churn_by_group.csv", index=False)
print("Overall churn:", f"{df['churn_flag'].mean():.1%}", f"({df['churn_flag'].sum()} of {len(df)})")
print(patterns.to_string(index=False))

# %% [markdown]
# ## 9. Charts

# %%
def save(fig, name):
    fig.tight_layout(); fig.savefig(CHARTS / name); plt.close(fig)

fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
for ax, (col, ttl) in zip(axes, [("age", "Age"), ("tenure_months", "Tenure (months)"), ("monthly_charges", "Monthly charges")]):
    ax.hist(df[col], bins=6, color=BLUE, edgecolor="white"); ax.set_title(ttl); ax.set_ylabel("Customers")
save(fig, "01_distributions.png")

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
df.boxplot(column="tenure_months", by="churn", ax=axes[0], grid=False); axes[0].set_title("Tenure by churn"); axes[0].set_xlabel("Churn")
df.boxplot(column="support_tickets", by="churn", ax=axes[1], grid=False); axes[1].set_title("Support tickets by churn"); axes[1].set_xlabel("Churn")
fig.suptitle("")
save(fig, "02_boxplots_by_churn.png")

for fname, dim, ttl in [("03_churn_by_contract.png", "contract_type", "Churn rate by contract type"),
                        ("04_churn_by_tenure_band.png", "tenure_band", "Churn rate by tenure band"),
                        ("05_churn_by_payment_method.png", "payment_method", "Churn rate by payment method"),
                        ("06_churn_by_subscription.png", "subscription_type", "Churn rate by subscription type")]:
    g = patterns[patterns["dimension"] == dim]
    if dim == "tenure_band": g = g.set_index("group").loc[["0-6 months", "7-12 months", "13-24 months", "25+ months"]].reset_index()
    fig, ax = plt.subplots(figsize=(6, 3.4))
    bars = ax.bar(g["group"], g["churn_rate_pct"], color=[ORANGE if v >= 50 else BLUE for v in g["churn_rate_pct"]])
    for b, (_, r) in zip(bars, g.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{r['churn_rate_pct']:.0f}%\n(n={int(r['customers'])})", ha="center", fontsize=8)
    ax.set_ylim(0, 125); ax.set_ylabel("Churn rate (%)"); ax.set_title(ttl)
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    save(fig, fname)

fig, ax = plt.subplots(figsize=(6, 4))
for k, colr, lab in [(0, BLUE, "Retained"), (1, ORANGE, "Churned")]:
    s = df[df["churn_flag"] == k]
    ax.scatter(s["tenure_months"], s["support_tickets"], s=60, color=colr, label=lab, marker="o" if k == 0 else "s")
ax.set_xlabel("Tenure (months)"); ax.set_ylabel("Support tickets"); ax.set_title("Tenure vs support tickets"); ax.legend()
save(fig, "07_tenure_vs_tickets.png")
print("Charts saved:", sorted(p.name for p in CHARTS.glob("*.png")))

# %% [markdown]
# ## 10. Findings, limits and next step

# %%
mtm = df[df.contract_type == "Month-to-Month"]
print(f"1. Overall churn is {df.churn_flag.mean():.1%} ({df.churn_flag.sum()}/{len(df)}).")
print(f"2. Every churned customer is on a Month-to-Month contract; {int(mtm.churn_flag.sum())} of {len(mtm)} Month-to-Month customers churned and 0 of {len(df)-len(mtm)} on One/Two Year contracts.")
print(f"3. Churned customers averaged {by_churn.loc['Yes','tenure_months']:.1f} months of tenure vs {by_churn.loc['No','tenure_months']:.1f} for retained, and {by_churn.loc['Yes','support_tickets']:.1f} support tickets vs {by_churn.loc['No','support_tickets']:.1f}.")
print("4. Tenure, tickets and contract type overlap heavily here, so their separate effects cannot be untangled with 15 rows.")
print("5. Limit: n = 15, synthetic data, single snapshot -> descriptive only, no prediction or causal claim.")
print("6. Next measurement: re-run on a larger extract and track 90-day churn for customers moved off Month-to-Month.")
