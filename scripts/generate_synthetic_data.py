"""Generate a deterministic fictional order history for the public portfolio."""

from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "synthetic_orders.csv"
SEED = 20261202
CUSTOMERS = 600
OBSERVATION_END = datetime(2025, 9, 30, 18, 0, 0)
CATEGORIES = ["Daily Nutrition", "Performance Blend", "Snack Pack", "Wellness Essentials"]


def random_datetime(start: datetime, end: datetime, rng: random.Random) -> datetime:
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, seconds))


def generate_rows() -> list[dict[str, object]]:
    rng = random.Random(SEED)
    rows: list[dict[str, object]] = []
    order_counter = 1
    acquisition_start = datetime(2025, 1, 1, 8, 0, 0)
    acquisition_end = datetime(2025, 6, 30, 20, 0, 0)

    for customer_number in range(1, CUSTOMERS + 1):
        customer_id = f"SYN-{customer_number:04d}"
        first_purchase = random_datetime(acquisition_start, acquisition_end, rng)
        order_dates = [first_purchase]

        if rng.random() < 0.38:
            second_gap = rng.choices(
                population=[rng.randint(4, 15), rng.randint(16, 30), rng.randint(31, 45), rng.randint(46, 60), rng.randint(61, 90)],
                weights=[0.16, 0.24, 0.27, 0.20, 0.13],
                k=1,
            )[0]
            second_purchase = first_purchase + timedelta(days=second_gap, hours=rng.randint(0, 10))
            if second_purchase <= OBSERVATION_END:
                order_dates.append(second_purchase)
                if rng.random() < 0.42:
                    third_purchase = second_purchase + timedelta(days=rng.randint(18, 75), hours=rng.randint(0, 10))
                    if third_purchase <= OBSERVATION_END:
                        order_dates.append(third_purchase)

        for order_date in order_dates:
            rows.append(
                {
                    "customer_id": customer_id,
                    "order_id": f"ORD-{order_counter:05d}",
                    "order_timestamp": order_date.strftime("%Y-%m-%d %H:%M:%S"),
                    "net_order_value": f"{rng.uniform(24, 168):.2f}",
                    "product_category": rng.choice(CATEGORIES),
                }
            )
            order_counter += 1

    return sorted(rows, key=lambda row: (str(row["customer_id"]), str(row["order_timestamp"])))


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic orders to {OUTPUT}")


if __name__ == "__main__":
    main()

