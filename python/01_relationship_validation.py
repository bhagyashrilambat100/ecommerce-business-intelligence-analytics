from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
REPORTS = Path("reports")

# Load tables
tables = {
    "customers": pd.read_csv(RAW / "olist_customers_dataset.csv"),
    "orders": pd.read_csv(RAW / "olist_orders_dataset.csv"),
    "order_items": pd.read_csv(RAW / "olist_order_items_dataset.csv"),
    "payments": pd.read_csv(RAW / "olist_order_payments_dataset.csv"),
    "reviews": pd.read_csv(RAW / "olist_order_reviews_dataset.csv"),
    "products": pd.read_csv(RAW / "olist_products_dataset.csv"),
    "sellers": pd.read_csv(RAW / "olist_sellers_dataset.csv"),
    "geolocation": pd.read_csv(RAW / "olist_geolocation_dataset.csv"),
    "category_translation": pd.read_csv(
        RAW / "product_category_name_translation.csv"
    ),
}

# Candidate primary keys
primary_keys = {
    "customers": ["customer_id"],
    "orders": ["order_id"],
    "order_items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"],
    "reviews": ["review_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "category_translation": ["product_category_name"],
}

# Candidate foreign key relationships
relationships = [
    ("orders", "customer_id", "customers", "customer_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id"),
    ("order_items", "seller_id", "sellers", "seller_id"),
    ("payments", "order_id", "orders", "order_id"),
    ("reviews", "order_id", "orders", "order_id"),
    ("products", "product_category_name",
     "category_translation", "product_category_name"),
]

print("\nPRIMARY KEY VALIDATION")
print("=" * 65)

results = []

for table, columns in primary_keys.items():
    df = tables[table]

    missing = int(df[columns].isna().any(axis=1).sum())
    duplicates = int(df.duplicated(subset=columns).sum())

    status = "PASS" if missing == 0 and duplicates == 0 else "REVIEW"

    print(
        f"{table}: {columns} | "
        f"Missing: {missing} | Duplicates: {duplicates} | {status}"
    )

    results.append({
        "check_type": "Primary key",
        "table": table,
        "columns": ", ".join(columns),
        "missing": missing,
        "duplicates": duplicates,
        "unmatched": 0,
        "status": status,
    })

print("\nFOREIGN KEY VALIDATION")
print("=" * 65)

for child, child_col, parent, parent_col in relationships:
    child_df = tables[child]
    parent_df = tables[parent]

    parent_values = set(parent_df[parent_col].dropna())

    values = child_df[child_col]
    non_null = values.dropna()

    unmatched = int((~non_null.isin(parent_values)).sum())
    missing = int(values.isna().sum())

    status = "PASS" if unmatched == 0 else "REVIEW"

    print(
        f"{child}.{child_col} -> {parent}.{parent_col} | "
        f"Unmatched: {unmatched} | Missing: {missing} | {status}"
    )

    results.append({
        "check_type": "Foreign key",
        "table": child,
        "columns": f"{child_col} -> {parent}.{parent_col}",
        "missing": missing,
        "duplicates": 0,
        "unmatched": unmatched,
        "status": status,
    })

REPORTS.mkdir(exist_ok=True, parents=True)

pd.DataFrame(results).to_csv(
    REPORTS / "relationship_validation.csv",
    index=False
)

print("\nValidation report saved:")
print("reports/relationship_validation.csv")
