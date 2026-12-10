-- Staging -> warehouse transformation (DuckDB SQL)
-- Rules:
--  R1 drop exact duplicate order rows
--  R2 drop orders with missing quantity
--  R3 drop orders whose customer or product does not exist (quarantined separately)
--  R4 normalise status to upper case
--  R5 line_total = quantity * unit_price, rounded to 2 dp
--  R6 lower-case and trim customer emails; full_name = first + ' ' + last

CREATE OR REPLACE TABLE dim_customer AS
SELECT customer_id,
       first_name || ' ' || last_name           AS full_name,
       lower(trim(email))                       AS email,
       country,
       CAST(signup_date AS DATE)                AS signup_date
FROM stg_customers;

CREATE OR REPLACE TABLE dim_product AS
SELECT product_id, product_name, category, CAST(unit_price AS DECIMAL(10,2)) AS unit_price
FROM stg_products;

CREATE OR REPLACE TABLE stg_orders_dedup AS
SELECT DISTINCT * FROM stg_orders;

CREATE OR REPLACE TABLE quarantine_orders AS
SELECT o.*,
       CASE WHEN o.quantity IS NULL THEN 'missing_quantity'
            WHEN c.customer_id IS NULL THEN 'unknown_customer'
            WHEN p.product_id IS NULL THEN 'unknown_product' END AS reject_reason
FROM stg_orders_dedup o
LEFT JOIN dim_customer c USING (customer_id)
LEFT JOIN dim_product  p USING (product_id)
WHERE o.quantity IS NULL OR c.customer_id IS NULL OR p.product_id IS NULL;

CREATE OR REPLACE TABLE fact_orders AS
SELECT o.order_id,
       o.customer_id,
       o.product_id,
       CAST(o.quantity AS INTEGER)                       AS quantity,
       CAST(o.order_date AS DATE)                        AS order_date,
       upper(o.status)                                   AS status,
       CAST(round(o.quantity * p.unit_price, 2) AS DECIMAL(12,2)) AS line_total
FROM stg_orders_dedup o
JOIN dim_customer c USING (customer_id)
JOIN dim_product  p USING (product_id)
WHERE o.quantity IS NOT NULL;
