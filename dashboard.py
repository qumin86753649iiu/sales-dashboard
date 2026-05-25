"""
Sales Data Dashboard
--------------------
Reads raw sales CSV, cleans & validates the data, computes KPIs,
generates charts, and exports a summary report.

Run: python dashboard.py
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "sales_data.csv"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

# ── 1. Load & clean ──────────────────────────────────────────────
df = pd.read_csv(DATA, parse_dates=["date"])
initial_rows = len(df)
initial_nulls = df.isnull().sum().sum()

# Fill missing categoricals with mode
df["region"] = df["region"].fillna(df["region"].mode()[0])
# Fill missing quantity with median per product
df["quantity"] = df.groupby("product")["quantity"].transform(
    lambda x: x.fillna(x.median())
)
# Drop rows where total_amount is missing (unrecoverable)
df = df.dropna(subset=["total_amount"])
# Flag suspicious total: less than 80% of unit_price * quantity
df["flag"] = df["total_amount"] < (df["unit_price"] * df["quantity"] * 0.8)

# ── 2. Compute KPIs ──────────────────────────────────────────────
df["revenue"] = df["total_amount"]
df["cost"] = df["unit_cost"] * df["quantity"]
df["profit"] = df["revenue"] - df["cost"]

kpi = {
    "Total Revenue": df["revenue"].sum(),
    "Total Cost": df["cost"].sum(),
    "Total Profit": df["profit"].sum(),
    "Profit Margin %": (df["profit"].sum() / df["revenue"].sum() * 100),
    "Avg Order Value": df["revenue"].mean(),
    "Total Orders": len(df),
    "Flagged Anomalies": int(df["flag"].sum()),
}

# ── 3. Analysis ──────────────────────────────────────────────────
monthly = df.set_index("date").resample("ME").agg(
    revenue=("revenue", "sum"),
    orders=("order_id", "count"),
    margin=("profit", "mean"),
).assign(margin_pct=lambda x: (x["margin"] / x["revenue"] * x["orders"]))

top_products = df.groupby("product")["revenue"].sum().sort_values(ascending=False)
region_perf = df.groupby("region").agg(
    revenue=("revenue", "sum"), orders=("order_id", "nunique")
)
rep_perf = df.groupby("sales_rep")["revenue"].sum().sort_values(ascending=False)

# ── 4. Visualizations ────────────────────────────────────────────
plt.style.use("ggplot")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Sales Dashboard Report", fontsize=16, fontweight="bold")

# A: Monthly revenue trend
ax = axes[0, 0]
ax.plot(monthly.index, monthly["revenue"] / 1000, marker="o", color="#2c7bb6")
ax.set_title("Monthly Revenue")
ax.set_ylabel("Revenue (K $)")
ax.tick_params(axis="x", rotation=30)

# B: Top products
ax = axes[0, 1]
bars = top_products.plot(kind="barh", ax=ax, color="#5a9e6f")
ax.set_title("Revenue by Product")
ax.set_xlabel("Revenue ($)")

# C: Region pie
ax = axes[1, 0]
wedges, texts, autotexts = ax.pie(
    region_perf["revenue"], labels=region_perf.index, autopct="%1.1f%%",
    colors=["#2c7bb6", "#fdae61", "#d7191c", "#5a9e6f"],
)
ax.set_title("Revenue by Region")

# D: Per-rep performance
ax = axes[1, 1]
bars = rep_perf.plot(kind="bar", ax=ax, color="#d7191c")
ax.set_title("Revenue by Sales Rep")
ax.set_ylabel("Revenue ($)")
ax.tick_params(axis="x", rotation=0)

plt.tight_layout()
fig.savefig(OUTPUT / "dashboard_charts.png", dpi=150)
plt.close()

# ── 5. Export summary ────────────────────────────────────────────
report = (
    f"=== Sales Dashboard Summary ===\n\n"
    f"Data: {initial_rows} rows loaded, {initial_nulls} missing values filled\n"
    f"Rows after cleaning: {len(df)}\n"
    f"Suspicious rows flagged: {df['flag'].sum()}\n\n"
    f"-- KPIs --\n"
    + "\n".join(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v:,}" for k, v in kpi.items())
    + f"\n\n-- Top Products --\n" + top_products.to_string()
    + f"\n\n-- Region Breakdown --\n" + region_perf.to_string()
    + f"\n\n-- Rep Performance --\n" + rep_perf.to_string()
)

print(report)
(OUTPUT / "summary_report.txt").write_text(report, encoding="utf-8")
df.to_csv(OUTPUT / "cleaned_data.csv", index=False)
print(f"\nOutput saved to: {OUTPUT}")
print(f"  - dashboard_charts.png")
print(f"  - summary_report.txt")
print(f"  - cleaned_data.csv")
