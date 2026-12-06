-- =========================================================
-- STEP 8: ADVANCED BUSINESS ANALYSIS
-- Database: Olist SQLite
-- =========================================================

-- 1. CUSTOMER REPEAT PURCHASE ANALYSIS

DROP VIEW IF EXISTS v_customer_repeat_purchase;

CREATE VIEW v_customer_repeat_purchase AS
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS delivered_orders
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    CASE
        WHEN delivered_orders = 1 THEN 'One-time customer'
        ELSE 'Repeat customer'
    END AS customer_segment,
    COUNT(*) AS customers,
    SUM(delivered_orders) AS delivered_orders,
    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER (),
        2
    ) AS customer_percentage
FROM customer_orders
GROUP BY customer_segment;


-- 2. PAYMENT METHOD ANALYSIS

DROP VIEW IF EXISTS v_payment_method_analysis;

CREATE VIEW v_payment_method_analysis AS
SELECT
    p.payment_type,
    COUNT(*) AS payment_records,
    COUNT(DISTINCT p.order_id) AS unique_orders,
    ROUND(SUM(p.payment_value), 2) AS payment_value,
    ROUND(AVG(p.payment_value), 2) AS average_payment_value
FROM payments p
JOIN orders o
    ON p.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type;


-- 3. DELIVERY PERFORMANCE ANALYSIS

DROP VIEW IF EXISTS v_delivery_performance;

CREATE VIEW v_delivery_performance AS
SELECT
    COUNT(*) AS delivered_orders,

    SUM(
        CASE
            WHEN julianday(order_delivered_customer_date) >
                 julianday(order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS late_deliveries,

    SUM(
        CASE
            WHEN julianday(order_delivered_customer_date) <=
                 julianday(order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS on_time_or_early_deliveries,

    ROUND(
        AVG(
            julianday(order_delivered_customer_date) -
            julianday(order_purchase_timestamp)
        ),
        2
    ) AS average_delivery_days,

    ROUND(
        AVG(
            julianday(order_delivered_customer_date) -
            julianday(order_estimated_delivery_date)
        ),
        2
    ) AS average_days_vs_estimate,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN julianday(order_delivered_customer_date) >
                     julianday(order_estimated_delivery_date)
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS late_delivery_percentage

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_purchase_timestamp IS NOT NULL;


-- 4. MONTH-OVER-MONTH REVENUE GROWTH

DROP VIEW IF EXISTS v_monthly_revenue_growth;

CREATE VIEW v_monthly_revenue_growth AS
WITH monthly AS (
    SELECT
        sales_month,
        delivered_orders,
        item_revenue
    FROM v_monthly_sales
),
growth AS (
    SELECT
        sales_month,
        delivered_orders,
        item_revenue,
        LAG(item_revenue) OVER (
            ORDER BY sales_month
        ) AS previous_month_revenue
    FROM monthly
)
SELECT
    sales_month,
    delivered_orders,
    item_revenue,
    previous_month_revenue,
    ROUND(
        item_revenue - previous_month_revenue,
        2
    ) AS revenue_change,
    ROUND(
        100.0 * (item_revenue - previous_month_revenue) /
        NULLIF(previous_month_revenue, 0),
        2
    ) AS revenue_growth_percentage
FROM growth;
