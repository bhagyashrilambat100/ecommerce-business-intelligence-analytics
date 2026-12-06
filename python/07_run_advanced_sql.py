from pathlib import Path
import sqlite3
import pandas as pd

DB = Path("data/processed/olist_raw.db")
SQL = Path("sql/06_advanced_business_analysis.sql")
OUT = Path("reports/sql")

OUT.mkdir(parents=True, exist_ok=True)

connection = sqlite3.connect(DB)

try:
    connection.executescript(
        SQL.read_text(encoding="utf-8")
    )

    analyses = {
        "customer_repeat_purchase":
            "SELECT * FROM v_customer_repeat_purchase",

        "payment_method_analysis":
            "SELECT * FROM v_payment_method_analysis ORDER BY payment_value DESC",

        "delivery_performance":
            "SELECT * FROM v_delivery_performance",

        "monthly_revenue_growth":
            "SELECT * FROM v_monthly_revenue_growth ORDER BY sales_month",
    }

    print("\nADVANCED SQL BUSINESS ANALYSIS")
    print("=" * 65)

    for name, query in analyses.items():
        df = pd.read_sql_query(query, connection)

        print(f"\n{name.upper()}")
        print("-" * 65)
        print(df.to_string(index=False))

        df.to_csv(OUT / f"{name}.csv", index=False)

    print("\nAll advanced SQL analyses completed successfully.")
    print("Reports saved in:", OUT)

finally:
    connection.close()
