import pandas as pd
from pathlib import Path

BASE = Path(__file__).parent
RAW = BASE / "data/raw"
OUT = BASE / "data/processed"

def parse_date(val):
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y'):
        try:
            return pd.to_datetime(val, format=fmt)
        except:
            pass
    return pd.NaT

def clean_customers():
    df = pd.read_csv(RAW / "customers.csv")

    before = len(df)

    df = df.sort_values("signup_date").drop_duplicates("customer_id", keep="last")

    df["email"] = df["email"].str.lower()
    df["is_valid_email"] = df["email"].str.contains(r"@.*\.", na=False)

    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")

    df["name"] = df["name"].str.strip()
    df["region"] = df["region"].str.strip().fillna("Unknown")

    df.to_csv(OUT / "customers_clean.csv", index=False)

    print(f"Customers cleaned: {before} → {len(df)}")

def clean_orders():
    df = pd.read_csv(RAW / "orders.csv")

    before = len(df)

    df["order_date"] = df["order_date"].apply(parse_date)

    df = df.dropna(subset=["customer_id", "order_id"], how="all")

    df["amount"] = df.groupby("product")["amount"].transform(
        lambda x: x.fillna(x.median())
    )

    mapping = {
        "done": "completed",
        "canceled": "cancelled"
    }
    df["status"] = df["status"].replace(mapping)

    df["order_year_month"] = df["order_date"].dt.to_period("M").astype(str)

    df.to_csv(OUT / "orders_clean.csv", index=False)

    print(f"Orders cleaned: {before} → {len(df)}")

if __name__ == "__main__":
    clean_customers()
    clean_orders()