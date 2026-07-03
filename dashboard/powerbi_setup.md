# Power BI Dashboard Setup

## Prerequisites
- Power BI Desktop (free download from Microsoft)
- PostgreSQL ODBC driver installed

## Connecting to PostgreSQL

1. Open Power BI Desktop → **Get Data** → **PostgreSQL database**
2. Enter:
   - Server: `localhost`
   - Database: `olist_db`
3. Use **DirectQuery** mode for live data or **Import** for snapshot.

## Recommended Data Model

Import or query these tables/views:

| Table / View | Purpose |
|---|---|
| `olist_orders_dataset` | Order facts |
| `olist_order_items_dataset` | Line-item detail |
| `olist_order_payments_dataset` | Revenue by payment type |
| `olist_customers_dataset` | Customer dimension |
| `olist_products_dataset` | Product dimension |
| `product_category_name_translation` | English category names |
| `rfm_segments` | Pre-computed RFM scores |
| `rfm_segment_summary` (view) | Segment-level KPIs |

## Relationships

```
olist_customers_dataset.customer_id
    → olist_orders_dataset.customer_id (1:M)

olist_orders_dataset.order_id
    → olist_order_items_dataset.order_id (1:M)
    → olist_order_payments_dataset.order_id (1:M)

olist_order_items_dataset.product_id
    → olist_products_dataset.product_id (M:1)

olist_products_dataset.product_category_name
    → product_category_name_translation.product_category_name (M:1)

olist_customers_dataset.customer_unique_id
    → rfm_segments.customer_unique_id (1:1)
```

## Recommended Pages

### Page 1 — Executive Overview
- **KPI cards**: Total Orders, Total GMV, Avg Order Value, Avg Review Score
- **Line chart**: Monthly GMV trend
- **Bar chart**: Orders by Brazilian state (map visual)

### Page 2 — RFM Segmentation
- **Donut chart**: Customer count by segment (Champion / Loyal / At Risk / Lost)
- **Stacked bar**: Revenue contribution by segment
- **Scatter plot**: Recency vs Monetary, coloured by segment
- **Table**: rfm_segment_summary — avg recency, frequency, monetary per tier

### Page 3 — Product & Category Analysis
- **Bar chart**: Top 10 categories by revenue
- **Heatmap / matrix**: Avg review score by category
- **Treemap**: Orders by category

### Page 4 — Delivery & Operations
- **Line chart**: Actual vs estimated delivery days (monthly)
- **KPI**: % on-time deliveries
- **Bar chart**: Top 10 sellers by revenue

## DAX Measures

```dax
Total GMV = SUM(olist_order_payments_dataset[payment_value])

Avg Order Value =
    DIVIDE(
        [Total GMV],
        DISTINCTCOUNT(olist_orders_dataset[order_id])
    )

% Champion Customers =
    DIVIDE(
        CALCULATE(COUNTROWS(rfm_segments), rfm_segments[segment] = "Champion"),
        COUNTROWS(rfm_segments)
    )

Champion Revenue Share =
    DIVIDE(
        CALCULATE(SUM(rfm_segments[monetary]), rfm_segments[segment] = "Champion"),
        SUM(rfm_segments[monetary])
    )

On-Time Delivery % =
    VAR OnTime =
        CALCULATE(
            COUNTROWS(olist_orders_dataset),
            olist_orders_dataset[order_delivered_customer_date]
                <= olist_orders_dataset[order_estimated_delivery_date]
        )
    RETURN DIVIDE(OnTime, COUNTROWS(olist_orders_dataset))
```
