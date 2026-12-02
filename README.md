# Customer Retention Cohort Analysis

A privacy-safe portfolio reconstruction of customer-retention methods used in a team coursework project. The repository uses a newly generated synthetic order history and a generic analysis workflow; it does **not** contain client data, original team code, course materials or original project results.

## Portfolio scope

My contribution to the original coursework focused on the code and report sections for the first retention observation and hypothesis, plus the final presentation overview. This public version independently reconstructs only the transferable methods I can explain:

- acquisition-cohort construction;
- an explicit 90-day repeat-purchase definition;
- second-purchase timing analysis;
- cohort-level retention comparison; and
- privacy-safe charts generated from synthetic data.

The synthetic results are illustrative and intentionally do not reproduce or disclose the original project's numeric findings.

## Repository structure

```text
customer-retention-cohort-analysis/
├── README.md
├── LICENSE_PENDING.md
├── requirements.txt
├── data/
│   └── synthetic_orders.csv
├── notebooks/
│   └── cohort_analysis.ipynb
├── src/
│   └── cohort_analysis.py
├── scripts/
│   ├── generate_synthetic_data.py
│   └── generate_charts.py
├── tests/
│   └── test_cohort_analysis.py
├── docs/
│   └── methodology.md
└── assets/
    ├── retention_by_cohort.png
    └── second_purchase_timing.png
```

## Metric definition

A customer is eligible for the 90-day metric only when their first order occurs at least 90 days before the observation end date. An eligible customer is retained when they place another completed order more than zero and no more than 90 days after their first order.

This fixed observation window prevents recent acquisition cohorts from being treated as non-retained before they have had a full opportunity to repeat.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_synthetic_data.py
python scripts/generate_charts.py
pytest
jupyter notebook notebooks/cohort_analysis.ipynb
```

The included CSV and charts are deterministic outputs generated with a fixed random seed.

## Reading the outputs

- `retention_by_cohort.png` compares eligible customers and 90-day repeat rates by acquisition month.
- `second_purchase_timing.png` describes when a second order occurs among customers who repeat within 90 days.
- The notebook shows the full path from order-level data to customer-level metrics.

The analysis is descriptive. It does not establish that a timing window causes higher retention, and it does not claim commercial impact.

## Privacy and ownership boundaries

This repository excludes:

- customer or team source data;
- original notebooks, reports, presentations and charts;
- teammates' code or analysis;
- instructor-provided code, assignment instructions and grading material;
- names, student identifiers, contact details and application documents; and
- API keys, tokens, chat exports, call logs and environment files.

## Limitations

- The dataset is synthetic and simplified.
- The workflow measures observed repeat behaviour, not causal effects.
- Returns, cancellations, subscriptions and marketing attribution are outside scope.
- Results are not comparable with the original coursework findings.
- This is a portfolio reconstruction, not a production analytics system.

## Licence

This repository is publicly viewable, but no open-source licence is currently granted. See [LICENSE_PENDING.md](LICENSE_PENDING.md).

