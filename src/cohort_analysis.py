"""Reusable cohort-retention calculations for synthetic order data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "customer_id",
    "order_id",
    "order_timestamp",
    "net_order_value",
    "product_category",
}

TIMING_LABELS = ["1–15 days", "16–30 days", "31–45 days", "46–60 days", "61–90 days"]


def load_orders(path: str | Path) -> pd.DataFrame:
    """Load and validate the public synthetic order file."""
    orders = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    orders = orders.copy()
    orders["order_timestamp"] = pd.to_datetime(orders["order_timestamp"], errors="raise")
    if orders["customer_id"].isna().any() or orders["order_id"].isna().any():
        raise ValueError("Customer and order identifiers must not be null")
    if orders["order_id"].duplicated().any():
        raise ValueError("Order identifiers must be unique")
    if (orders["net_order_value"] <= 0).any():
        raise ValueError("Net order values must be positive")
    return orders.sort_values(["customer_id", "order_timestamp", "order_id"]).reset_index(drop=True)


def build_customer_metrics(
    orders: pd.DataFrame,
    observation_end: str | pd.Timestamp | None = None,
    window_days: int = 90,
) -> pd.DataFrame:
    """Create customer-level first/second-purchase and retention metrics."""
    if window_days <= 0:
        raise ValueError("window_days must be positive")

    data = orders.sort_values(["customer_id", "order_timestamp", "order_id"]).copy()
    end = pd.Timestamp(observation_end) if observation_end is not None else data["order_timestamp"].max().normalize()

    ranked = data.assign(order_number=data.groupby("customer_id").cumcount() + 1)
    first = (
        ranked.loc[ranked["order_number"] == 1, ["customer_id", "order_timestamp"]]
        .rename(columns={"order_timestamp": "first_purchase"})
        .set_index("customer_id")
    )
    second = (
        ranked.loc[ranked["order_number"] == 2, ["customer_id", "order_timestamp"]]
        .rename(columns={"order_timestamp": "second_purchase"})
        .set_index("customer_id")
    )

    customers = first.join(second, how="left").reset_index()
    customers["days_to_second_purchase"] = (
        customers["second_purchase"] - customers["first_purchase"]
    ).dt.days
    customers["eligible_90d"] = customers["first_purchase"] <= end - pd.Timedelta(days=window_days)
    customers["retained_90d"] = (
        customers["eligible_90d"]
        & customers["days_to_second_purchase"].gt(0)
        & customers["days_to_second_purchase"].le(window_days)
    )
    customers["acquisition_cohort"] = customers["first_purchase"].dt.to_period("M").astype(str)
    customers["timing_group"] = pd.cut(
        customers["days_to_second_purchase"],
        bins=[0, 15, 30, 45, 60, 90],
        labels=TIMING_LABELS,
        include_lowest=False,
        right=True,
    )
    return customers


def summarise_cohorts(customers: pd.DataFrame) -> pd.DataFrame:
    """Summarise eligible population and 90-day retention by acquisition cohort."""
    eligible = customers.loc[customers["eligible_90d"]].copy()
    summary = (
        eligible.groupby("acquisition_cohort", as_index=False)
        .agg(
            eligible_customers=("customer_id", "nunique"),
            retained_customers=("retained_90d", "sum"),
        )
        .sort_values("acquisition_cohort")
    )
    summary["retention_rate_90d"] = summary["retained_customers"] / summary["eligible_customers"]
    return summary


def summarise_timing(customers: pd.DataFrame) -> pd.DataFrame:
    """Count timing groups among eligible customers retained within 90 days."""
    retained = customers.loc[customers["retained_90d"]].copy()
    counts = retained["timing_group"].value_counts(sort=False).reindex(TIMING_LABELS, fill_value=0)
    result = counts.rename_axis("timing_group").reset_index(name="customers")
    total = int(result["customers"].sum())
    result["share"] = result["customers"] / total if total else 0.0
    return result

