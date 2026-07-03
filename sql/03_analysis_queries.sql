-- ============================================================
-- Key analysis queries used by the Power BI dashboard
-- ============================================================

-- 1. Monthly GMV and order count
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
    COUNT(DISTINCT o.order_id)                       AS total_orders,
    SUM(p.payment_value)                             AS gmv
FROM olist_orders_dataset o
JOIN olist_order_payments_dataset p ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY 1;


-- 2. Average order value and revenue by payment type
SELECT
    payment_type,
    COUNT(DISTINCT order_id)       AS orders,
    ROUND(AVG(payment_value), 2)   AS avg_order_value,
    ROUND(SUM(payment_value), 2)   AS total_revenue
FROM olist_order_payments_dataset
GROUP BY payment_type
ORDER BY total_revenue DESC;


-- 3. Top 10 product categories by revenue (English names)
SELECT
    t.product_category_name_english AS category,
    COUNT(DISTINCT i.order_id)      AS orders,
    ROUND(SUM(i.price), 2)          AS revenue
FROM olist_order_items_dataset i
JOIN olist_products_dataset     pr ON i.product_id = pr.product_id
JOIN product_category_name_translation t
    ON pr.product_category_name = t.product_category_name
GROUP BY 1
ORDER BY revenue DESC
LIMIT 10;


-- 4. Average delivery time vs. estimated (days)
SELECT
    DATE_TRUNC('month', order_purchase_timestamp) AS month,
    ROUND(AVG(
        EXTRACT(EPOCH FROM (order_delivered_customer_date - order_purchase_timestamp)) / 86400
    ), 1) AS actual_delivery_days,
    ROUND(AVG(
        EXTRACT(EPOCH FROM (order_estimated_delivery_date - order_purchase_timestamp)) / 86400
    ), 1) AS estimated_delivery_days
FROM olist_orders_dataset
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
GROUP BY 1
ORDER BY 1;


-- 5. Average review score by product category
SELECT
    t.product_category_name_english AS category,
    ROUND(AVG(r.review_score), 2)   AS avg_review_score,
    COUNT(r.review_id)              AS review_count
FROM olist_order_reviews_dataset    r
JOIN olist_order_items_dataset      i  ON r.order_id = i.order_id
JOIN olist_products_dataset         pr ON i.product_id = pr.product_id
JOIN product_category_name_translation t
    ON pr.product_category_name = t.product_category_name
GROUP BY 1
HAVING COUNT(r.review_id) > 100
ORDER BY avg_review_score DESC;


-- 6. Top 10 sellers by revenue
SELECT
    s.seller_id,
    s.seller_state,
    COUNT(DISTINCT i.order_id)  AS orders,
    ROUND(SUM(i.price), 2)      AS revenue
FROM olist_sellers_dataset      s
JOIN olist_order_items_dataset  i ON s.seller_id = i.seller_id
GROUP BY 1, 2
ORDER BY revenue DESC
LIMIT 10;


-- 7. Customer geography — orders per state
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id)  AS orders,
    SUM(p.payment_value)        AS total_spent
FROM olist_customers_dataset        c
JOIN olist_orders_dataset           o ON c.customer_id = o.customer_id
JOIN olist_order_payments_dataset   p ON o.order_id    = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY orders DESC;
