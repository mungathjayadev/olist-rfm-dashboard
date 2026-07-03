import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SQL_DIR = BASE_DIR / "sql"

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "dbname": os.getenv("DB_NAME", "olist_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['dbname']}"
)

OLIST_TABLES = [
    "olist_orders_dataset",
    "olist_order_items_dataset",
    "olist_order_payments_dataset",
    "olist_order_reviews_dataset",
    "olist_customers_dataset",
    "olist_products_dataset",
    "olist_sellers_dataset",
    "product_category_name_translation",
]

RFM_SEGMENTS = {
    (4, 4): "Champion",
    (3, 4): "Champion",
    (4, 3): "Loyal",
    (3, 3): "Loyal",
    (4, 2): "Loyal",
    (2, 4): "At Risk",
    (2, 3): "At Risk",
    (3, 2): "At Risk",
    (2, 2): "At Risk",
    (1, 4): "Lost",
    (1, 3): "Lost",
    (1, 2): "Lost",
    (2, 1): "Lost",
    (1, 1): "Lost",
    (3, 1): "Lost",
    (4, 1): "Loyal",
}

SEGMENT_COLORS = {
    "Champion": "#2ecc71",
    "Loyal": "#3498db",
    "At Risk": "#f39c12",
    "Lost": "#e74c3c",
}
