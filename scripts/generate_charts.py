"""Generate privacy-safe charts from the public synthetic dataset."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cohort_analysis import (  # noqa: E402
    build_customer_metrics,
    load_orders,
    summarise_cohorts,
    summarise_timing,
)


def save_cohort_chart(summary: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.bar(summary["acquisition_cohort"], summary["retention_rate_90d"] * 100, color="#276FBF")
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_ylim(0, max(50, summary["retention_rate_90d"].max() * 115))
    ax.set_ylabel("90-day repeat-purchase rate")
    ax.set_xlabel("Acquisition cohort")
    ax.set_title("Synthetic 90-Day Retention by Acquisition Cohort")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(ROOT / "assets" / "retention_by_cohort.png", dpi=180)
    plt.close(fig)


def save_timing_chart(summary: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.bar(summary["timing_group"].astype(str), summary["customers"], color="#3CAEA3")
    ax.bar_label(bars, padding=3, fontsize=9)
    ax.set_ylabel("Retained customers")
    ax.set_xlabel("Days from first to second purchase")
    ax.set_title("Synthetic Second-Purchase Timing Within 90 Days")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(ROOT / "assets" / "second_purchase_timing.png", dpi=180)
    plt.close(fig)


def main() -> None:
    orders = load_orders(ROOT / "data" / "synthetic_orders.csv")
    customers = build_customer_metrics(orders, observation_end="2025-09-30")
    cohort_summary = summarise_cohorts(customers)
    timing_summary = summarise_timing(customers)
    (ROOT / "assets").mkdir(exist_ok=True)
    save_cohort_chart(cohort_summary)
    save_timing_chart(timing_summary)
    overall = customers.loc[customers["eligible_90d"], "retained_90d"].mean()
    print(f"Eligible synthetic customers: {int(customers['eligible_90d'].sum())}")
    print(f"Synthetic 90-day retention rate: {overall:.1%}")


if __name__ == "__main__":
    main()

