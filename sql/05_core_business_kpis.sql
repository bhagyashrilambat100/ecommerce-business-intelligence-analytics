-- =========================================================
-- OLIST E-COMMERCE BUSINESS INTELLIGENCE
-- STEP 7: CORE BUSINESS KPI ANALYSIS
-- Database: SQLite
-- =========================================================

-- QUERY 1: Order-level sales summary
DROP VIEW IF EXISTS v_order_summary;

CREATE VIEW v_order_summary AS
SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    COUNT(oi.order_item_id) AS total_items,
    ROUND(COALESCE(SUM(oi.price), 0), 2) AS item_revenue,
    ROUND(COALESCE(SUM(oi.freight_value), 0), 2) AS freight_revenue,
    ROUND(
        COALESCE(SUM(oi.price), 0) +
        COALESCE(SUM(oi.freight_value), 0),
        2
    ) AS total_order_value
FROM orders o
LEFT JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp;


-- QUERY 2: Overall business KPIs
DROP VIEW IF EXISTS v_overall_kpis;

CREATE VIEW v_overall_kpis AS
SELECT
    COUNT(*) AS total_orders,

    SUM(CASE
        WHEN order_status = 'delivered' THEN 1
        ELSE 0
    END) AS delivered_orders,

    ROUND(SUM(CASE
        WHEN order_status = 'delivered' THEN item_revenue
        ELSE 0
    END), 2) AS delivered_item_revenue,

    ROUND(SUM(CASE
        WHEN order_status = 'delivered' THEN freight_revenue
        ELSE 0
    END), 2) AS delivered_freight_revenue,

    ROUND(SUM(CASE
        WHEN order_status = 'delivered' THEN total_order_value
        ELSE 0
    END), 2) AS delivered_total_value,

    ROUND(AVG(CASE
        WHEN order_status = 'delivered' THEN item_revenue
    END), 2) AS average_delivered_order_item_value

FROM v_order_summary;


-- QUERY 3: Monthly delivered sales trend
DROP VIEW IF EXISTS v_monthly_sales;

CREATE VIEW v_monthly_sales AS
SELECT
    strftime('%Y-%m', order_purchase_timestamp) AS sales_month,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(item_revenue), 2) AS item_revenue,
    ROUND(SUM(freight_revenue), 2) AS freight_revenue,
    ROUND(SUM(total_order_value), 2) AS total_order_value
FROM v_order_summary
WHERE order_status = 'delivered'
GROUP BY strftime('%Y-%m', order_purchase_timestamp);


-- QUERY 4: Product category performance
DROP VIEW IF EXISTS v_category_performance;

CREATE VIEW v_category_performance AS
SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS product_category,

    COUNT(DISTINCT oi.order_id) AS delivered_orders,
    COUNT(oi.order_item_id) AS items_sold,

    ROUND(SUM(oi.price), 2) AS item_revenue,
    ROUND(SUM(oi.freight_value), 2) AS freight_revenue,

    ROUND(
        SUM(oi.price) + SUM(oi.freight_value),
        2
    ) AS total_value

FROM order_items oi

JOIN orders o
    ON oi.order_id = o.order_id

JOIN products p
    ON oi.product_id = p.product_id

LEFT JOIN category_translation t
    ON p.product_category_name = t.product_category_name

WHERE o.order_status = 'delivered'

GROUP BY
    COALESCE(
        t.product_category_name_english,
        p.product_category_name,
        'Unknown'
    );
