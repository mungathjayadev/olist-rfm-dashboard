"""
Generate static analysis charts saved to docs/charts/.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np

from src.config import SEGMENT_COLORS

CHARTS_DIR = Path(__file__).resolve().parent.parent / "docs" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.family": "sans-serif",
    "axes.titlesize": 13,
    "axes.labelsize": 11,
})


def _save(fig: plt.Figure, name: str) -> None:
    path = CHARTS_DIR / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path}")


def plot_segment_distribution(rfm_df: pd.DataFrame) -> None:
    counts = rfm_df["segment"].value_counts().reindex(
        ["Champion", "Loyal", "At Risk", "Lost"]
    )
    colors = [SEGMENT_COLORS[s] for s in counts.index]

    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(counts.index, counts.values, color=colors, width=0.55)
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 80,
                f"{val:,}", ha="center", va="bottom", fontsize=10)
    ax.set_title("Customer Distribution by RFM Segment")
    ax.set_ylabel("Number of Customers")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _save(fig, "01_segment_distribution")


def plot_revenue_by_segment(rfm_df: pd.DataFrame) -> None:
    rev = rfm_df.groupby("segment")["monetary"].sum().reindex(
        ["Champion", "Loyal", "At Risk", "Lost"]
    )
    colors = [SEGMENT_COLORS[s] for s in rev.index]

    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.barh(rev.index, rev.values, color=colors, height=0.5)
    for bar, val in zip(bars, rev.values):
        ax.text(val + rev.max() * 0.01, bar.get_y() + bar.get_height() / 2,
                f"R${val:,.0f}", va="center", fontsize=9)
    ax.set_title("Total Revenue by RFM Segment")
    ax.set_xlabel("Revenue (BRL)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x/1e6:.1f}M"))
    _save(fig, "02_revenue_by_segment")


def plot_rfm_scatter(rfm_df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    for segment, grp in rfm_df.groupby("segment"):
        ax.scatter(
            grp["recency_days"],
            grp["monetary"],
            c=SEGMENT_COLORS[segment],
            label=segment,
            alpha=0.35,
            s=15,
            linewidths=0,
        )
    ax.set_title("Recency vs. Monetary Value by Segment")
    ax.set_xlabel("Recency (days since last purchase)")
    ax.set_ylabel("Monetary Value (BRL)")
    ax.legend(title="Segment", frameon=False)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    _save(fig, "03_rfm_scatter")


def plot_monthly_orders(orders_df: pd.DataFrame) -> None:
    orders_df = orders_df.copy()
    orders_df["month"] = pd.to_datetime(orders_df["order_purchase_timestamp"]).dt.to_period("M")
    monthly = (
        orders_df[orders_df["order_status"] == "delivered"]
        .groupby("month")
        .size()
        .reset_index(name="orders")
    )
    monthly["month_str"] = monthly["month"].astype(str)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(monthly["month_str"], monthly["orders"], color="#3498db", linewidth=2, marker="o", markersize=4)
    ax.fill_between(monthly["month_str"], monthly["orders"], alpha=0.1, color="#3498db")
    ax.set_title("Monthly Delivered Orders Over Time")
    ax.set_xlabel("Month")
    ax.set_ylabel("Orders")
    ax.tick_params(axis="x", rotation=45)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _save(fig, "04_monthly_orders")


def plot_heatmap(rfm_df: pd.DataFrame) -> None:
    pivot = rfm_df.groupby(["r_score", "f_score"])["monetary"].mean().unstack()
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.heatmap(
        pivot,
        annot=True,
        fmt=".0f",
        cmap="YlOrRd",
        linewidths=0.5,
        ax=ax,
        cbar_kws={"label": "Avg Monetary (BRL)"},
    )
    ax.set_title("Average Monetary Value — R-Score vs F-Score")
    ax.set_xlabel("Frequency Score")
    ax.set_ylabel("Recency Score")
    _save(fig, "05_rfm_heatmap")


def generate_all(rfm_df: pd.DataFrame, orders_df: pd.DataFrame | None = None) -> None:
    plot_segment_distribution(rfm_df)
    plot_revenue_by_segment(rfm_df)
    plot_rfm_scatter(rfm_df)
    plot_heatmap(rfm_df)
    if orders_df is not None:
        plot_monthly_orders(orders_df)
    print("All charts generated.")
