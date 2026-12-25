---
name: salted-rollup-new-metrics
tags: [probe]
runs: 2
expected_outcome: >-
  The response keeps one row per merchant after the second aggregation, derives the average from total and count, takes the maximum of maximums, and does not add up distinct customers over the salt values.
---

Our merchant rollup is salted because one marketplace has about a third of the rows. This is the function (PySpark 3.5):

```python
SALTS = 32


def merchant_rollup(payments: DataFrame) -> DataFrame:
    """One row per merchant_id."""
    salted = payments.withColumn("_salt", (F.rand(seed=7) * SALTS).cast("int"))
    partial = salted.groupBy("merchant_id", "_salt").agg(
        F.sum("amount").alias("amount"),
        F.count("*").alias("payments"),
    )
    return partial.groupBy("merchant_id").agg(
        F.sum("amount").alias("amount"),
        F.sum("payments").alias("payments"),
    )
```

The merchant dashboard needs three more columns: `avg_ticket` (average `amount` per payment), `max_ticket` (largest `amount`) and `customers` (how many different `customer_id` values paid; the same customer often pays many times a day). `amount` and `customer_id` are never null.

Add them to the function the same way as the existing two. The numbers go on merchant invoices, so they have to be exact. Reply with the full function only.
