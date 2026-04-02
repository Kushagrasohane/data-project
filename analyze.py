import pandas as pd
from pathlib import Path

# Base paths
BASE = Path(__file__).parent
DATA = BASE / "data"

# -------------------------------
# Load function with error handling
# -------------------------------
def load(file):
    try:
        return pd.read_csv(file)
    except FileNotFoundError:
        print(f"❌ File not found: {file}")
        return pd.DataFrame()
    except pd.errors.EmptyDataError:
        print(f"❌ Empty file: {file}")
        return pd.DataFrame()

# -------------------------------
# Load datasets
# -------------------------------
customers = load(DATA / "processed/customers_clean.csv")
orders = load(DATA / "processed/orders_clean.csv")
products = load(DATA / "raw/products.csv")

# 🔥 IMPORTANT FIX: Convert order_date to datetime
orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")

# -------------------------------
# Merge datasets
# -------------------------------
df = orders.merge(customers, on="customer_id", how="left")

df = df.merge(
    products,
    left_on="product",
    right_on="product_name",
    how="left"
)

# -------------------------------
# Report missing joins
# -------------------------------
missing_customers = df["name"].isna().sum()
missing_products = df["category"].isna().sum()

print(f"⚠️ Orders without matching customer: {missing_customers}")
print(f"⚠️ Orders without matching product: {missing_products}")

# -------------------------------
# 1. Monthly Revenue
# -------------------------------
monthly = (
    df[df["status"] == "completed"]
    .groupby("order_year_month")["amount"]
    .sum()
    .reset_index()
)

monthly.to_csv(DATA / "processed/monthly_revenue.csv", index=False)

# -------------------------------
# 2. Top Customers
# -------------------------------
top = (
    df[df["status"] == "completed"]
    .groupby(["customer_id", "name", "region"])["amount"]
    .sum()
    .reset_index()
)

top = top.sort_values("amount", ascending=False).head(10)
top.rename(columns={"amount": "total_spend"}, inplace=True)

# -------------------------------
# 3. Churn Calculation
# -------------------------------
latest_date = df["order_date"].max()

df["recent"] = (latest_date - df["order_date"]).dt.days <= 90

churn = df.groupby("customer_id")["recent"].any().reset_index()
churn["churned"] = ~churn["recent"]

top = top.merge(
    churn[["customer_id", "churned"]],
    on="customer_id",
    how="left"
)

top.to_csv(DATA / "processed/top_customers.csv", index=False)

# -------------------------------
# 4. Category Performance
# -------------------------------
cat = df.groupby("category").agg(
    total_revenue=("amount", "sum"),
    avg_order_value=("amount", "mean"),
    number_of_orders=("order_id", "count")
).reset_index()

cat.to_csv(DATA / "processed/category_performance.csv", index=False)

# -------------------------------
# 5. Regional Analysis
# -------------------------------
region = df.groupby("region").agg(
    number_of_customers=("customer_id", "nunique"),
    number_of_orders=("order_id", "count"),
    total_revenue=("amount", "sum")
).reset_index()

region["avg_revenue_per_customer"] = (
    region["total_revenue"] / region["number_of_customers"]
)

region.to_csv(DATA / "processed/regional_analysis.csv", index=False)

print("✅ Analysis completed successfully!")