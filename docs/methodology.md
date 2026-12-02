# Methodology

## 1. Unit of analysis

The input is an order-level table with synthetic customer IDs, order IDs, timestamps, net order values and generic product categories. All records are fictional and generated locally.

## 2. Acquisition cohort

Each customer's first completed order defines:

- the first-purchase timestamp; and
- the monthly acquisition cohort.

The workflow sorts orders by customer and timestamp before identifying the first and second purchases.

## 3. 90-day retention

Let `T0` be the first-purchase timestamp and `T1` the second-purchase timestamp.

A customer is eligible when:

```text
T0 <= observation_end - 90 days
```

For eligible customers, the retention indicator is:

```text
retained_90d = 1 when 0 < (T1 - T0) <= 90 days
retained_90d = 0 otherwise
```

Customers acquired too recently are excluded, rather than coded as non-retained.

## 4. Second-purchase timing

For customers retained within 90 days, the interval `T1 - T0` is grouped into descriptive windows:

- 1–15 days
- 16–30 days
- 31–45 days
- 46–60 days
- 61–90 days

These windows describe observed behaviour. They do not prove that encouraging a purchase in any particular window will cause stronger retention.

## 5. Cohort summary

For each acquisition month, the analysis reports:

- eligible customers;
- customers with a repeat order within 90 days; and
- the 90-day repeat-purchase rate.

## 6. Portfolio safeguards

The included data and figures were produced from a purpose-built synthetic generator. Original client and coursework materials were not used as public inputs, and original numeric results are not reproduced.

