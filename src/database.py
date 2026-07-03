import psycopg2
from sqlalchemy import create_engine, text
from contextlib import contextmanager
from src.config import DB_CONFIG, DATABASE_URL


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_engine():
    return create_engine(DATABASE_URL)


@contextmanager
def db_cursor():
    conn = get_connection()
    try:
        cur = conn.cursor()
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def execute_sql_file(filepath: str) -> None:
    with open(filepath, "r") as f:
        sql = f.read()
    with db_cursor() as cur:
        cur.execute(sql)
    print(f"Executed: {filepath}")


def run_query(query: str, params=None):
    import pandas as pd
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn, params=params)
