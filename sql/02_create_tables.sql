-- Tables are created automatically by the ingest pipeline (pandas to_sql).
-- This file documents the expected schema for reference.

/*
olist_orders_dataset
  order_id                        VARCHAR PRIMARY KEY
  customer_id                     VARCHAR
  order_status                    VARCHAR
  order_purchase_timestamp        TIMESTAMP
  order_approved_at               TIMESTAMP
  order_delivered_carrier_date    TIMESTAMP
  order_delivered_customer_date   TIMESTAMP
  order_estimated_delivery_date   TIMESTAMP

olist_order_items_dataset
  order_id            VARCHAR
  order_item_id       INTEGER
  product_id          VARCHAR
  seller_id           VARCHAR
  shipping_limit_date TIMESTAMP
  price               NUMERIC(10,2)
  freight_value       NUMERIC(10,2)

olist_order_payments_dataset
  order_id            VARCHAR
  payment_sequential  INTEGER
  payment_type        VARCHAR
  payment_installments INTEGER
  payment_value       NUMERIC(10,2)

olist_order_reviews_dataset
  review_id                   VARCHAR
  order_id                    VARCHAR
  review_score                INTEGER
  review_comment_title        TEXT
  review_comment_message      TEXT
  review_creation_date        TIMESTAMP
  review_answer_timestamp     TIMESTAMP

olist_customers_dataset
  customer_id             VARCHAR PRIMARY KEY
  customer_unique_id      VARCHAR
  customer_zip_code_prefix VARCHAR
  customer_city           VARCHAR
  customer_state          VARCHAR

olist_products_dataset
  product_id                  VARCHAR PRIMARY KEY
  product_category_name       VARCHAR
  product_name_length         INTEGER
  product_description_length  INTEGER
  product_photos_qty          INTEGER
  product_weight_g            NUMERIC
  product_length_cm           NUMERIC
  product_height_cm           NUMERIC
  product_width_cm            NUMERIC

olist_sellers_dataset
  seller_id               VARCHAR PRIMARY KEY
  seller_zip_code_prefix  VARCHAR
  seller_city             VARCHAR
  seller_state            VARCHAR

product_category_name_translation
  product_category_name           VARCHAR PRIMARY KEY
  product_category_name_english   VARCHAR
*/

-- Index for common join / filter patterns
CREATE INDEX IF NOT EXISTS idx_orders_customer   ON olist_orders_dataset(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_status     ON olist_orders_dataset(order_status);
CREATE INDEX IF NOT EXISTS idx_orders_purchase   ON olist_orders_dataset(order_purchase_timestamp);
CREATE INDEX IF NOT EXISTS idx_items_order       ON olist_order_items_dataset(order_id);
CREATE INDEX IF NOT EXISTS idx_payments_order    ON olist_order_payments_dataset(order_id);
CREATE INDEX IF NOT EXISTS idx_customers_unique  ON olist_customers_dataset(customer_unique_id);
