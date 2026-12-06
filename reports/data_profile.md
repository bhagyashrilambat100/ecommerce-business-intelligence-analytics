# Data Profiling Report

## olist_customers_dataset.csv
- Rows: 99,441
- Columns: 5
- Duplicate rows: 0
- Missing cells: 0
- Missing percentage: 0.0%

| Column | Data type | Missing values |
|---|---|---:|
| customer_id | str | 0 |
| customer_unique_id | str | 0 |
| customer_zip_code_prefix | int64 | 0 |
| customer_city | str | 0 |
| customer_state | str | 0 |

## olist_geolocation_dataset.csv
- Rows: 1,000,163
- Columns: 5
- Duplicate rows: 261,831
- Missing cells: 0
- Missing percentage: 0.0%

| Column | Data type | Missing values |
|---|---|---:|
| geolocation_zip_code_prefix | int64 | 0 |
| geolocation_lat | float64 | 0 |
| geolocation_lng | float64 | 0 |
| geolocation_city | str | 0 |
| geolocation_state | str | 0 |

## olist_order_items_dataset.csv
- Rows: 112,650
- Columns: 7
- Duplicate rows: 0
- Missing cells: 0
- Missing percentage: 0.0%

| Column | Data type | Missing values |
|---|---|---:|
| order_id | str | 0 |
| order_item_id | int64 | 0 |
| product_id | str | 0 |
| seller_id | str | 0 |
| shipping_limit_date | str | 0 |
| price | float64 | 0 |
| freight_value | float64 | 0 |

## olist_order_payments_dataset.csv
- Rows: 103,886
- Columns: 5
- Duplicate rows: 0
- Missing cells: 0
- Missing percentage: 0.0%

| Column | Data type | Missing values |
|---|---|---:|
| order_id | str | 0 |
| payment_sequential | int64 | 0 |
| payment_type | str | 0 |
| payment_installments | int64 | 0 |
| payment_value | float64 | 0 |

## olist_order_reviews_dataset.csv
- Rows: 99,224
- Columns: 7
- Duplicate rows: 0
- Missing cells: 145,903
- Missing percentage: 21.01%

| Column | Data type | Missing values |
|---|---|---:|
| review_id | str | 0 |
| order_id | str | 0 |
| review_score | int64 | 0 |
| review_comment_title | str | 87656 |
| review_comment_message | str | 58247 |
| review_creation_date | str | 0 |
| review_answer_timestamp | str | 0 |

## olist_orders_dataset.csv
- Rows: 99,441
- Columns: 8
- Duplicate rows: 0
- Missing cells: 4,908
- Missing percentage: 0.62%

| Column | Data type | Missing values |
|---|---|---:|
| order_id | str | 0 |
| customer_id | str | 0 |
| order_status | str | 0 |
| order_purchase_timestamp | str | 0 |
| order_approved_at | str | 160 |
| order_delivered_carrier_date | str | 1783 |
| order_delivered_customer_date | str | 2965 |
| order_estimated_delivery_date | str | 0 |

## olist_products_dataset.csv
- Rows: 32,951
- Columns: 9
- Duplicate rows: 0
- Missing cells: 2,448
- Missing percentage: 0.83%

| Column | Data type | Missing values |
|---|---|---:|
| product_id | str | 0 |
| product_category_name | str | 610 |
| product_name_lenght | float64 | 610 |
| product_description_lenght | float64 | 610 |
| product_photos_qty | float64 | 610 |
| product_weight_g | float64 | 2 |
| product_length_cm | float64 | 2 |
| product_height_cm | float64 | 2 |
| product_width_cm | float64 | 2 |

## olist_sellers_dataset.csv
- Rows: 3,095
- Columns: 4
- Duplicate rows: 0
- Missing cells: 0
- Missing percentage: 0.0%

| Column | Data type | Missing values |
|---|---|---:|
| seller_id | str | 0 |
| seller_zip_code_prefix | int64 | 0 |
| seller_city | str | 0 |
| seller_state | str | 0 |

## product_category_name_translation.csv
- Rows: 71
- Columns: 2
- Duplicate rows: 0
- Missing cells: 0
- Missing percentage: 0.0%

| Column | Data type | Missing values |
|---|---|---:|
| product_category_name | str | 0 |
| product_category_name_english | str | 0 |
