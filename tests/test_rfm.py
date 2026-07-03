"""Unit tests for RFM scoring and segmentation (no DB required)."""

import pandas as pd
import numpy as np
import pytest
from unittest.mock import patch
from datetime import datetime

from src.rfm import compute_rfm, segment_summary, _assign_segment, _fallback_segment


MOCK_SQL_RESULT = pd.DataFrame({
    "customer_unique_id": [f"cust_{i}" for i in range(100)],
    "last_purchase_date": pd.date_range("2017-01-01", periods=100, freq="7D"),
    "frequency": np.random.randint(1, 10, 100),
    "monetary": np.random.uniform(50, 2000, 100),
})


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_compute_rfm_returns_expected_columns(mock_q):
    rfm = compute_rfm()
    expected = {"customer_unique_id", "recency_days", "frequency", "monetary",
                "r_score", "f_score", "m_score", "rfm_score", "segment"}
    assert expected.issubset(set(rfm.columns))


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_scores_are_in_range_1_to_4(mock_q):
    rfm = compute_rfm()
    for col in ("r_score", "f_score", "m_score"):
        assert rfm[col].between(1, 4).all(), f"{col} has values outside [1,4]"


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_rfm_score_is_sum_of_components(mock_q):
    rfm = compute_rfm()
    assert (rfm["rfm_score"] == rfm["r_score"] + rfm["f_score"] + rfm["m_score"]).all()


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_all_customers_have_segment(mock_q):
    rfm = compute_rfm()
    valid = {"Champion", "Loyal", "At Risk", "Lost"}
    assert set(rfm["segment"].unique()).issubset(valid)


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_segment_summary_has_all_segments(mock_q):
    rfm = compute_rfm()
    summary = segment_summary(rfm)
    assert set(summary["segment"]) == {"Champion", "Loyal", "At Risk", "Lost"}


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_snapshot_date_affects_recency(mock_q):
    early = compute_rfm(snapshot_date=datetime(2018, 1, 1))
    late = compute_rfm(snapshot_date=datetime(2019, 1, 1))
    assert late["recency_days"].mean() > early["recency_days"].mean()


def test_fallback_segment_boundaries():
    assert _fallback_segment(12) == "Champion"
    assert _fallback_segment(9) == "Champion"
    assert _fallback_segment(8) == "Loyal"
    assert _fallback_segment(7) == "Loyal"
    assert _fallback_segment(6) == "At Risk"
    assert _fallback_segment(5) == "At Risk"
    assert _fallback_segment(4) == "Lost"
    assert _fallback_segment(3) == "Lost"


@patch("src.rfm.run_query", return_value=MOCK_SQL_RESULT)
def test_no_null_rfm_scores(mock_q):
    rfm = compute_rfm()
    assert rfm[["r_score", "f_score", "m_score", "rfm_score"]].notna().all().all()
