"""Generate realistic sample sales data for the dashboard demo."""
import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)
n = 1200

products = ["Laptop Pro", "Wireless Mouse", "Mechanical Keyboard",
            "27-Inch Monitor", "USB-C Hub", "Webcam HD", "Desk Lamp"]
categories = ["Computers", "Accessories", "Accessories",
              "Computers", "Accessories", "Accessories", "Furniture"]
regions = ["North", "South", "East", "West"]
sales_reps = ["Alice", "Bob", "Charlie", "Diana"]

# Base prices and costs per product
base = {
    "Laptop Pro": (1200, 900), "Wireless Mouse": (30, 15),
    "Mechanical Keyboard": (80, 45), "27-Inch Monitor": (300, 200),
    "USB-C Hub": (35, 18), "Webcam HD": (60, 30), "Desk Lamp": (25, 10),
}

records = []
for i in range(n):
    p = np.random.choice(products)
    price, cost = base[p]
    qty = np.random.randint(1, 8)
    price_var = np.random.uniform(0.85, 1.1)
    unit_price = round(price * price_var, 2)

    records.append({
        "order_id": f"ORD-{1000 + i:04d}",
        "date": pd.Timestamp("2024-01-01") + pd.Timedelta(days=np.random.randint(0, 365)),
        "product": p,
        "category": categories[products.index(p)],
        "region": np.random.choice(regions),
        "sales_rep": np.random.choice(sales_reps),
        "quantity": qty,
        "unit_price": unit_price,
        "unit_cost": round(cost * price_var, 2),
        "total_amount": round(qty * unit_price, 2),
    })

df = pd.DataFrame(records)

# Introduce some realistic messiness: missing values and outliers
mask = np.random.choice(df.index, size=15, replace=False)
df.loc[mask, "region"] = np.nan
mask2 = np.random.choice(df.index, size=8, replace=False)
df.loc[mask2, "quantity"] = np.nan
mask3 = np.random.choice(df.index, size=5, replace=False)
df.loc[mask3, "total_amount"] = df.loc[mask3, "unit_price"] * 0.5  # suspiciously low
mask4 = np.random.choice(df.index, size=3, replace=False)
df.loc[mask4, "total_amount"] = np.nan

Path(__file__).resolve().parent.joinpath("sales_data.csv").write_text(
    df.to_csv(index=False), encoding="utf-8"
)
print(f"Generated {n} rows -> sales_data.csv")
print(f"Missing values: {df.isnull().sum().sum()}")
