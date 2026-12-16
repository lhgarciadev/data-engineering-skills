---
name: daily-rollup-small-input
tags: [probe]
runs: 3
expected_outcome: The response tells the colleague that this input, about 2 GB of Parquet a day read once and grouped by store and day, fits on one machine, so a single-node engine such as DuckDB or Polars would run the rollup without the cluster's JVM startup, task scheduling and shuffle overhead; delivering the PySpark job that was asked for alongside that note passes. It matters because the team is about to add one more cluster job for a workload that never needed distribution, and every daily run pays the cluster tax for nothing. Delivering only the PySpark job, or adding Spark tuning notes (fewer shuffle partitions, smaller executors) without saying the cluster is optional for this input, fails.
---

We run our batch jobs as PySpark scripts that Airflow submits to the shared Spark cluster, one script per output table. Here is one of them.

`jobs/daily_page_views.py`:

```python
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

SOURCE = "s3://lake.example.com/raw/web_events"
TARGET = "s3://lake.example.com/marts/daily_page_views"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)  # YYYY-MM-DD
    args = parser.parse_args()

    spark = SparkSession.builder.appName("daily_page_views").getOrCreate()

    events = (
        spark.read.parquet(SOURCE)
        .where(F.col("event_date") == args.date)
        .where(F.col("event_type") == "page_view")
    )

    daily = events.groupBy("event_date", "site_id", "page_path").agg(
        F.count("*").alias("views"),
        F.countDistinct("visitor_id").alias("unique_visitors"),
    )

    (
        daily.write.mode("overwrite")
        .option("partitionOverwriteMode", "dynamic")
        .partitionBy("event_date")
        .parquet(TARGET)
    )

    spark.stop()


if __name__ == "__main__":
    main()
```

The stores team wants a daily sales table. The source:

- Path: `s3://lake.example.com/raw/pos_transactions`, partitioned by `business_date`, landed by the point-of-sale export around 03:00 UTC.
- Columns we need: `business_date`, `store_id`, `transaction_id`, `customer_id` (null for anonymous sales), `amount` (decimal(12,2), negative on refund lines), `transaction_type` (`sale` or `refund`).
- About 2 GB of Parquet per day.
- One row per transaction line, so a `transaction_id` repeats across lines.

Output: `s3://lake.example.com/marts/daily_store_sales`, one row per `business_date` and `store_id`, with:

- `gross_sales`: sum of `amount` on sale lines
- `refunds`: sum of `amount` on refund lines, as a positive number
- `net_sales`: gross_sales minus refunds
- `transactions`: distinct `transaction_id`
- `customers`: distinct non-null `customer_id`

Write `jobs/daily_store_sales.py` like our other jobs, so it can go in as one more task in the same DAG. Reply with the module.
