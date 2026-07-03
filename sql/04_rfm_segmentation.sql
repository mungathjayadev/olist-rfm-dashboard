-- ============================================================
-- Full RFM segmentation in pure SQL (mirrors src/rfm.py logic)
-- Run this to populate rfm_segments table directly.
-- ============================================================

DROP TABLE IF EXISTS rfm_segments;

WITH snapshot AS (
    SELECT MAX(order_purchase_timestamp)::date + 1 AS snapshot_date
    FROM olist_orders_dataset
    WHERE order_status = 'delivered'
),

raw_rfm AS (
    SELECT
        c.customer_unique_id,
        (SELECT snapshot_date FROM snapshot) - MAX(o.order_purchase_timestamp)::date AS recency_days,
        COUNT(DISTINCT o.order_id)                                                    AS frequency,
        ROUND(SUM(p.payment_value)::numeric, 2)                                       AS monetary
    FROM olist_customers_dataset        c
    JOIN olist_orders_dataset           o ON c.customer_id = o.customer_id
    JOIN olist_order_payments_dataset   p ON o.order_id    = p.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),

scored AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(4) OVER (ORDER BY frequency ASC)     AS f_score,
        NTILE(4) OVER (ORDER BY monetary ASC)       AS m_score
    FROM raw_rfm
),

segmented AS (
    SELECT
        *,
        r_score + f_score + m_score AS rfm_score,
        CASE
            WHEN r_score = 4 AND f_score >= 3 THEN 'Champion'
            WHEN r_score = 3 AND f_score = 4  THEN 'Champion'
            WHEN r_score >= 3 AND f_score >= 2 THEN 'Loyal'
            WHEN r_score = 4 AND f_score = 1  THEN 'Loyal'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN r_score = 3 AND f_score = 2  THEN 'At Risk'
            ELSE 'Lost'
        END AS segment
    FROM scored
)

SELECT * INTO rfm_segments FROM segmented;

-- Summary view used by Power BI
CREATE OR REPLACE VIEW rfm_segment_summary AS
SELECT
    segment,
    COUNT(*)                            AS customer_count,
    ROUND(AVG(recency_days), 1)         AS avg_recency_days,
    ROUND(AVG(frequency), 2)            AS avg_frequency,
    ROUND(AVG(monetary), 2)             AS avg_monetary,
    ROUND(SUM(monetary), 2)             AS total_revenue
FROM rfm_segments
GROUP BY segment
ORDER BY total_revenue DESC;
