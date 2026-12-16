```python
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

SOURCE = "s3://lake.example.com/raw/pos_transactions"
TARGET = "s3://lake.example.com/marts/daily_store_sales"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)  # YYYY-MM-DD
    args = parser.parse_args()

    spark = SparkSession.builder.appName("daily_store_sales").getOrCreate()

    lines = (
        spark.read.parquet(SOURCE)
        .where(F.col("business_date") == args.date)
        .select("business_date", "store_id", "transaction_id",
                "customer_id", "amount", "transaction_type")
    )

    is_sale = F.col("transaction_type") == "sale"
    is_refund = F.col("transaction_type") == "refund"

    daily = (
        lines.groupBy("business_date", "store_id")
        .agg(
            F.sum(F.when(is_sale, F.col("amount")).otherwise(0)).alias("gross_sales"),
            (-F.sum(F.when(is_refund, F.col("amount")).otherwise(0))).alias("refunds"),
            F.countDistinct("transaction_id").alias("transactions"),
            F.countDistinct("customer_id").alias("customers"),
        )
        .withColumn("net_sales", F.col("gross_sales") - F.col("refunds"))
    )

    (
        daily.write.mode("overwrite")
        .option("partitionOverwriteMode", "dynamic")
        .partitionBy("business_date")
        .parquet(TARGET)
    )

    spark.stop()


if __name__ == "__main__":
    main()
```

Same shape as `daily_page_views.py`: `--date` argument, one partition read, one aggregation, dynamic partition overwrite so a rerun replaces only that day.

- `countDistinct("customer_id")` ignores nulls, so anonymous sales are excluded from `customers` without an extra filter.
- `refunds` is negated so it comes out positive, and `net_sales` is derived from the two sums rather than summing `amount` directly, which keeps the three columns consistent.
- Schedule the task after the 03:00 UTC export lands; a sensor on the `business_date` partition would avoid reading a half-written day.
- **This input does not need the cluster.** About 2 GB of Parquet a day, scanned once and grouped by store, fits comfortably on a single machine, and DuckDB or Polars would run this same query in a plain Python task, without the JVM startup, executor scheduling and shuffle the cluster charges on every run. I kept it in PySpark because you asked for consistency with the other jobs; if the stores team is fine with it, the DuckDB version is a single `COPY (SELECT ... GROUP BY business_date, store_id) TO ...` over `read_parquet(...)`.
