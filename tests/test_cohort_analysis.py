from pathlib import Path

import pandas as pd
import pytest

from src.cohort_analysis import build_customer_metrics, load_orders, summarise_cohorts, summarise_timing


ROOT = Path(__file__).resolve().parents[1]


def sample_orders() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ["C1", "O1", "2025-01-01", 40.0, "A"],
            ["C1", "O2", "2025-01-21", 45.0, "B"],
            ["C2", "O3", "2025-01-05", 50.0, "A"],
            ["C2", "O4", "2025-04-15", 55.0, "B"],
            ["C3", "O5", "2025-04-20", 60.0, "A"],
        ],
        columns=["customer_id", "order_id", "order_timestamp", "net_order_value", "product_category"],
    ).assign(order_timestamp=lambda frame: pd.to_datetime(frame["order_timestamp"]))


def test_load_public_synthetic_data() -> None:
    orders = load_orders(ROOT / "data" / "synthetic_orders.csv")
    assert orders["customer_id"].nunique() == 600
    assert orders["order_id"].is_unique
    assert orders["net_order_value"].gt(0).all()


def test_90_day_retention_and_eligibility() -> None:
    customers = build_customer_metrics(sample_orders(), observation_end="2025-05-01")
    indexed = customers.set_index("customer_id")
    assert bool(indexed.loc["C1", "eligible_90d"])
    assert bool(indexed.loc["C1", "retained_90d"])
    assert not bool(indexed.loc["C2", "retained_90d"])
    assert not bool(indexed.loc["C3", "eligible_90d"])


def test_second_purchase_interval() -> None:
    customers = build_customer_metrics(sample_orders(), observation_end="2025-05-01")
    indexed = customers.set_index("customer_id")
    assert indexed.loc["C1", "days_to_second_purchase"] == 20
    assert str(indexed.loc["C1", "timing_group"]) == "16–30 days"


def test_recent_customers_are_excluded_from_cohort_denominator() -> None:
    customers = build_customer_metrics(sample_orders(), observation_end="2025-05-01")
    summary = summarise_cohorts(customers)
    assert summary["eligible_customers"].sum() == 2


def test_timing_summary_counts_only_retained_customers() -> None:
    customers = build_customer_metrics(sample_orders(), observation_end="2025-05-01")
    timing = summarise_timing(customers).set_index("timing_group")
    assert timing.loc["16–30 days", "customers"] == 1
    assert timing["customers"].sum() == 1


def test_invalid_window_is_rejected() -> None:
    with pytest.raises(ValueError, match="window_days"):
        build_customer_metrics(sample_orders(), observation_end="2025-05-01", window_days=0)

