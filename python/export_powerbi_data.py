import sqlite3
from pathlib import Path
import pandas as pd

DB = "data/processed/olist_raw.db"
OUTPUT = Path("powerbi/data")
OUTPUT.mkdir(parents=True, exist_ok=True)

tables = [
    "customers",
    "orders",
    "order_items",
    "payments",
    "products",
    "reviews",
    "sellers",
    "category_translation"
]

con = sqlite3.connect(DB)

print("POWER BI DATA EXPORT")
print("=" * 55)

for table in tables:
    df = pd.read_sql_query(f'SELECT * FROM "{table}"', con)
    output_file = OUTPUT / f"{table}.csv"
    df.to_csv(output_file, index=False)

    print(f"{table}: {len(df):,} rows exported")

con.close()

print("=" * 55)
print("EXPORT COMPLETED SUCCESSFULLY")
