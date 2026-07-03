"""
RFM (Recency, Frequency, Monetary) segmentation pipeline.

Segments customers into 4 tiers:
  Champion | Loyal | At Risk | Lost
"""

import pandas as pd
import numpy as np
from datetime import datetime

from src.config import RFM_SEGMENTS
from src.database import run_query, get_engine


RFM_SQL = """
SELECT
    c.customer_unique_id,
    MAX(o.order_purchase_timestamp)::date           AS last_purchase_date,
    COUNT(DISTINCT o.order_id)                      AS frequency,
    SUM(p.payment_value)                            AS monetary
FROM olist_customers_dataset        c
JOIN olist_orders_dataset           o ON c.customer_id = o.customer_id
JOIN olist_order_payments_dataset   p ON o.order_id    = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
"""


def compute_rfm(snapshot_date: datetime | None = None) -> pd.DataFrame:
    """
    Pull order data and compute R, F, M scores (1–4 quartiles).

    Args:
        snapshot_date: Reference date for recency. Defaults to max order date + 1 day.

    Returns:
        DataFrame with columns:
            customer_unique_id, recency_days, frequency, monetary,
            r_score, f_score, m_score, rfm_score, segment
    """
    df = run_query(RFM_SQL)
    df["last_purchase_date"] = pd.to_datetime(df["last_purchase_date"])

    if snapshot_date is None:
        snapshot_date = df["last_purchase_date"].max() + pd.Timedelta(days=1)

    df["recency_days"] = (snapshot_date - df["last_purchase_date"]).dt.days

    # Quartile scoring: recency lower = better (inverted), F/M higher = better
    df["r_score"] = pd.qcut(df["recency_days"], q=4, labels=[4, 3, 2, 1]).astype(int)
    df["f_score"] = pd.qcut(df["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
    df["m_score"] = pd.qcut(df["monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)

    df["rfm_score"] = df[["r_score", "f_score", "m_score"]].sum(axis=1)
    df["segment"] = df.apply(_assign_segment, axis=1)

    return df.reset_index(drop=True)


def _assign_segment(row: pd.Series) -> str:
    key = (row["r_score"], row["f_score"])
    return RFM_SEGMENTS.get(key, _fallback_segment(row["rfm_score"]))


def _fallback_segment(score: int) -> str:
    if score >= 9:
        return "Champion"
    elif score >= 7:
        return "Loyal"
    elif score >= 5:
        return "At Risk"
    return "Lost"


def segment_summary(rfm_df: pd.DataFrame) -> pd.DataFrame:
    """Return per-segment aggregated KPIs."""
    return (
        rfm_df.groupby("segment")
        .agg(
            customers=("customer_unique_id", "count"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            total_revenue=("monetary", "sum"),
        )
        .round(2)
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )


def save_rfm_to_db(rfm_df: pd.DataFrame, table: str = "rfm_segments") -> None:
    engine = get_engine()
    rfm_df.to_sql(table, engine, if_exists="replace", index=False)
    print(f"RFM table '{table}' written: {len(rfm_df):,} customers")


if __name__ == "__main__":
    rfm = compute_rfm()
    print(segment_summary(rfm).to_string(index=False))
    save_rfm_to_db(rfm)
