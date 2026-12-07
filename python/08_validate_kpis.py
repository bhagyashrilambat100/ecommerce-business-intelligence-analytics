import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("data/processed/olist_raw.db")
REPORTS = Path("reports/kpi_validation")
REPORTS.mkdir(parents=True, exist_ok=True)

connection = sqlite3.connect(DB_PATH)

# 1. Overall KPIs
kpi_query = """
SELECT
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT CASE
        WHEN o.order_status = 'delivered'
        THEN o.order_id END) AS delivered_orders,
    ROUND(SUM(CASE WHEN o.order_status = 'delivered'
        THEN oi.price ELSE 0 END), 2) AS item_revenue,
    ROUND(SUM(CASE WHEN o.order_status = 'delivered'
        THEN oi.freight_value ELSE 0 END), 2) AS freight_revenue,
    ROUND(SUM(CASE WHEN o.order_status = 'delivered'
        THEN oi.price + oi.freight_value ELSE 0 END), 2)
        AS total_revenue
FROM orders o
LEFT JOIN order_items oi ON o.order_id = oi.order_id;
"""

kpis = pd.read_sql_query(kpi_query, connection)

kpis["average_item_revenue_per_delivered_order"] = (
    kpis["item_revenue"] / kpis["delivered_orders"]
).round(2)

kpis.to_csv(REPORTS / "overall_kpi_validation.csv", index=False)

print("\nOVERALL KPI VALIDATION")
print("=" * 55)
print(kpis.to_string(index=False))

# 2. Revenue reconciliation
difference = round(
    kpis.loc[0, "item_revenue"]
    + kpis.loc[0, "freight_revenue"]
    - kpis.loc[0, "total_revenue"], 2
)

print("\nREVENUE RECONCILIATION")
print("Difference:", difference)
print("Status:", "PASS" if difference == 0 else "REVIEW")

# 3. Monthly revenue with continuous calendar months
monthly_query = """
WITH RECURSIVE
bounds AS (
    SELECT
        date(substr(MIN(order_purchase_timestamp),1,7) || '-01') AS start_month,
        date(substr(MAX(order_purchase_timestamp),1,7) || '-01') AS end_month
    FROM orders
),
calendar(month_start) AS (
    SELECT start_month FROM bounds
    UNION ALL
    SELECT date(month_start, '+1 month')
    FROM calendar, bounds
    WHERE month_start < end_month
),
monthly_sales AS (
    SELECT
        date(substr(o.order_purchase_timestamp,1,7) || '-01') AS month_start,
        COUNT(DISTINCT o.order_id) AS delivered_orders,
        SUM(oi.price) AS item_revenue,
        SUM(oi.freight_value) AS freight_revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY month_start
),
filled AS (
    SELECT
        c.month_start,
        COALESCE(m.delivered_orders,0) AS delivered_orders,
        ROUND(COALESCE(m.item_revenue,0),2) AS item_revenue,
        ROUND(COALESCE(m.freight_revenue,0),2) AS freight_revenue,
        ROUND(COALESCE(m.item_revenue,0) +
              COALESCE(m.freight_revenue,0),2) AS total_revenue
    FROM calendar c
    LEFT JOIN monthly_sales m ON c.month_start = m.month_start
),
growth AS (
    SELECT *,
        LAG(total_revenue) OVER (ORDER BY month_start)
        AS previous_month_revenue
    FROM filled
)
SELECT
    strftime('%Y-%m',month_start) AS sales_month,
    delivered_orders,
    item_revenue,
    freight_revenue,
    total_revenue,
    previous_month_revenue,
    CASE
        WHEN previous_month_revenue > 0
        THEN ROUND(
            (total_revenue - previous_month_revenue)
            * 100.0 / previous_month_revenue, 2
        )
        ELSE NULL
    END AS revenue_growth_percentage
FROM growth
ORDER BY month_start;
"""

monthly = pd.read_sql_query(monthly_query, connection)
monthly.to_csv(REPORTS / "monthly_revenue_validation.csv", index=False)

print("\nMONTHLY REVENUE VALIDATION")
print("=" * 55)
print(monthly.to_string(index=False))

# 4. Order status distribution
status_query = """
SELECT order_status, COUNT(*) AS order_count
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;
"""

statuses = pd.read_sql_query(status_query, connection)
statuses.to_csv(REPORTS / "order_status_validation.csv", index=False)

print("\nORDER STATUS VALIDATION")
print("=" * 55)
print(statuses.to_string(index=False))

connection.close()

print("\nReports saved in:", REPORTS)
print("KPI VALIDATION COMPLETED")
