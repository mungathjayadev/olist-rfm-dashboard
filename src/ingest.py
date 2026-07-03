"""
Download the Olist dataset from Kaggle and load it into PostgreSQL.

Dataset: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
"""

import os
import zipfile
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from src.config import DATA_DIR, OLIST_TABLES
from src.database import get_engine


def download_dataset() -> None:
    """Download Olist dataset via Kaggle API."""
    import kaggle  # noqa: F401 — triggers credential check

    print("Downloading Olist dataset from Kaggle...")
    os.system(
        f"kaggle datasets download -d olistbr/brazilian-ecommerce -p {DATA_DIR} --unzip"
    )
    print(f"Dataset saved to {DATA_DIR}")


def _read_csv(table_name: str) -> pd.DataFrame:
    path = DATA_DIR / f"{table_name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run download_dataset() or place CSVs in data/."
        )
    return pd.read_csv(path)


def _clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def _clean_order_items(df: pd.DataFrame) -> pd.DataFrame:
    df["shipping_limit_date"] = pd.to_datetime(df["shipping_limit_date"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["freight_value"] = pd.to_numeric(df["freight_value"], errors="coerce")
    return df


CLEANERS = {
    "olist_orders_dataset": _clean_orders,
    "olist_order_items_dataset": _clean_order_items,
}


def load_all_tables(if_exists: str = "replace") -> None:
    """Read all CSVs, apply cleaning, and write to PostgreSQL."""
    engine = get_engine()
    for table in tqdm(OLIST_TABLES, desc="Loading tables"):
        df = _read_csv(table)
        cleaner = CLEANERS.get(table)
        if cleaner:
            df = cleaner(df)
        df.to_sql(table, engine, if_exists=if_exists, index=False)
        print(f"  {table}: {len(df):,} rows loaded")
    print("All tables loaded successfully.")


if __name__ == "__main__":
    load_all_tables()
