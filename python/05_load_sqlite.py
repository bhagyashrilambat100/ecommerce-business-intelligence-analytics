from pathlib import Path
import sqlite3
import pandas as pd

RAW_DIR = Path("data/raw")
DB_DIR = Path("data/processed")
DB_PATH = DB_DIR / "olist_raw.db"

DB_DIR.mkdir(parents=True, exist_ok=True)

# Source CSV -> SQLite table
files = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

print("\nOLIST SQLITE DATABASE LOADER")
print("=" * 60)
print("Database:", DB_PATH)

connection = sqlite3.connect(DB_PATH)

try:
    for table_name, filename in files.items():
        csv_path = RAW_DIR / filename

        if not csv_path.exists():
            raise FileNotFoundError(
                f"Missing source file: {csv_path}"
            )

        df = pd.read_csv(csv_path, low_memory=False)

        df.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False,
            chunksize=1000
        )

        count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        print(f"{table_name:22} {count:>10,} rows loaded")

    # Create indexes to improve future SQL joins
    indexes = [
        ("idx_customers_id", "customers", "customer_id"),
        ("idx_orders_id", "orders", "order_id"),
        ("idx_orders_customer", "orders", "customer_id"),
        ("idx_items_order", "order_items", "order_id"),
        ("idx_items_product", "order_items", "product_id"),
        ("idx_items_seller", "order_items", "seller_id"),
        ("idx_payments_order", "payments", "order_id"),
        ("idx_reviews_order", "reviews", "order_id"),
        ("idx_reviews_id", "reviews", "review_id"),
        ("idx_products_id", "products", "product_id"),
        ("idx_products_category", "products", "product_category_name"),
        ("idx_sellers_id", "sellers", "seller_id"),
        ("idx_translation_category", "category_translation", "product_category_name"),
    ]

    for index_name, table, column in indexes:
        connection.execute(
            f'CREATE INDEX IF NOT EXISTS "{index_name}" '
            f'ON "{table}" ("{column}")'
        )

    connection.commit()

    integrity = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    print("\nDATABASE INTEGRITY:", integrity)
    print("DATABASE LOADING COMPLETED")

finally:
    connection.close()
