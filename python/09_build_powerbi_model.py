import sqlite3
from pathlib import Path
import pandas as pd

DB = "data/processed/olist_raw.db"
OUT = Path("powerbi/model_data")
OUT.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(DB)

# FACT: one row per order item
fact = pd.read_sql_query("""
SELECT
    oi.order_id,
    oi.order_item_id,
    o.customer_id,
    oi.product_id,
    oi.seller_id,
    o.order_purchase_timestamp,
    o.order_status,
    oi.price,
    oi.freight_value,
    p.product_category_name,
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'unknown'
    ) AS product_category,
    c.customer_city,
    c.customer_state,
    s.seller_city,
    s.seller_state
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
LEFT JOIN customers c ON o.customer_id = c.customer_id
LEFT JOIN products p ON oi.product_id = p.product_id
LEFT JOIN sellers s ON oi.seller_id = s.seller_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
""", con)

fact["order_purchase_timestamp"] = pd.to_datetime(
    fact["order_purchase_timestamp"], errors="coerce"
)
fact["order_date"] = fact["order_purchase_timestamp"].dt.date.astype("string")
fact["total_item_value"] = fact["price"] + fact["freight_value"]

# DIMENSION: customers
customers = pd.read_sql_query("""
SELECT customer_id, customer_unique_id,
       customer_city, customer_state
FROM customers
""", con).drop_duplicates("customer_id")

# DIMENSION: products
products = pd.read_sql_query("""
SELECT p.product_id,
       p.product_category_name,
       COALESCE(ct.product_category_name_english,
                p.product_category_name, 'unknown') AS product_category,
       p.product_name_lenght AS product_name_length,
       p.product_description_lenght AS product_description_length,
       p.product_photos_qty,
       p.product_weight_g,
       p.product_length_cm,
       p.product_height_cm,
       p.product_width_cm
FROM products p
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
""", con).drop_duplicates("product_id")

# DIMENSION: sellers
sellers = pd.read_sql_query("""
SELECT seller_id, seller_city, seller_state
FROM sellers
""", con).drop_duplicates("seller_id")

# FACT: payments (kept separate from order items)
payments = pd.read_sql_query("""
SELECT order_id, payment_sequential, payment_type,
       payment_installments, payment_value
FROM payments
""", con)

# DIMENSION: calendar
valid_dates = fact["order_purchase_timestamp"].dropna()
if not valid_dates.empty:
    dates = pd.date_range(
        valid_dates.min().normalize(),
        valid_dates.max().normalize(),
        freq="D"
    )
    dim_dates = pd.DataFrame({"date": dates})
    dim_dates["date_key"] = dim_dates["date"].dt.strftime("%Y%m%d").astype(int)
    dim_dates["year"] = dim_dates["date"].dt.year
    dim_dates["quarter"] = "Q" + dim_dates["date"].dt.quarter.astype(str)
    dim_dates["month_number"] = dim_dates["date"].dt.month
    dim_dates["month_name"] = dim_dates["date"].dt.month_name()
    dim_dates["year_month"] = dim_dates["date"].dt.strftime("%Y-%m")
    dim_dates["day"] = dim_dates["date"].dt.day
    dim_dates["day_name"] = dim_dates["date"].dt.day_name()
    dim_dates["date"] = dim_dates["date"].dt.strftime("%Y-%m-%d")
else:
    dim_dates = pd.DataFrame()

tables = {
    "fact_order_items": fact,
    "fact_payments": payments,
    "dim_customers": customers,
    "dim_products": products,
    "dim_sellers": sellers,
    "dim_dates": dim_dates,
}

print("\nPOWER BI MODEL EXPORT")
print("=" * 55)

for name, df in tables.items():
    path = OUT / f"{name}.csv"
    df.to_csv(path, index=False)
    print(f"{name}: {len(df):,} rows | {path}")

print("\nMODEL CHECKS")
print("=" * 55)
print("Order-item rows:", len(fact))
print("Unique order-item keys:", fact["order_id"].astype(str).str.cat(
    fact["order_item_id"].astype(str), sep="-"
).nunique())
print("Duplicate order-item rows:", fact.duplicated(
    ["order_id", "order_item_id"]
).sum())
print("Missing product IDs:", fact["product_id"].isna().sum())
print("Missing customer IDs:", fact["customer_id"].isna().sum())
print("\nExport completed.")

con.close()
