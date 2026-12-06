from pathlib import Path
import sqlite3
import pandas as pd

DB_PATH = Path("data/processed/olist_raw.db")
SQL_PATH = Path("sql/05_core_business_kpis.sql")
REPORT_DIR = Path("reports/sql")

REPORT_DIR.mkdir(parents=True, exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

if not SQL_PATH.exists():
    raise FileNotFoundError(f"SQL file not found: {SQL_PATH}")

connection = sqlite3.connect(DB_PATH)

try:
    sql_script = SQL_PATH.read_text(encoding="utf-8")
    connection.executescript(sql_script)

    views = {
        "overall_kpis": "SELECT * FROM v_overall_kpis",
        "monthly_sales": """
            SELECT * FROM v_monthly_sales
            ORDER BY sales_month
        """,
        "category_performance": """
            SELECT * FROM v_category_performance
            ORDER BY item_revenue DESC
        """,
        "order_summary": """
            SELECT * FROM v_order_summary
            LIMIT 10
        """,
    }

    print("\nCORE BUSINESS SQL ANALYSIS")
    print("=" * 60)

    for name, query in views.items():
        df = pd.read_sql_query(query, connection)

        print(f"\n{name.upper()}")
        print("-" * 60)
        print(df.to_string(index=False))

        output_path = REPORT_DIR / f"{name}.csv"
        df.to_csv(output_path, index=False)

    print("\nAll SQL views executed successfully.")
    print("Reports exported to:", REPORT_DIR)

finally:
    connection.close()
