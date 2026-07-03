"""
Entry point — runs the full pipeline end to end.

Usage:
    python main.py --help
    python main.py ingest          # download + load CSVs into PostgreSQL
    python main.py rfm             # compute RFM scores and save to DB
    python main.py charts          # generate charts in docs/charts/
    python main.py all             # run everything
"""

import argparse
import sys


def run_ingest():
    from src.ingest import load_all_tables
    load_all_tables()


def run_rfm():
    from src.rfm import compute_rfm, segment_summary, save_rfm_to_db
    rfm = compute_rfm()
    print("\n=== RFM Segment Summary ===")
    print(segment_summary(rfm).to_string(index=False))
    save_rfm_to_db(rfm)
    return rfm


def run_charts(rfm_df=None):
    from src.visualize import generate_all
    from src.database import run_query

    if rfm_df is None:
        from src.rfm import compute_rfm
        rfm_df = compute_rfm()

    orders_df = run_query("SELECT * FROM olist_orders_dataset")
    generate_all(rfm_df, orders_df)


def main():
    parser = argparse.ArgumentParser(description="Olist RFM Dashboard Pipeline")
    parser.add_argument(
        "step",
        choices=["ingest", "rfm", "charts", "all"],
        help="Pipeline step to run",
    )
    args = parser.parse_args()

    if args.step == "ingest":
        run_ingest()
    elif args.step == "rfm":
        run_rfm()
    elif args.step == "charts":
        run_charts()
    elif args.step == "all":
        run_ingest()
        rfm = run_rfm()
        run_charts(rfm)

    print("\nDone.")


if __name__ == "__main__":
    main()
