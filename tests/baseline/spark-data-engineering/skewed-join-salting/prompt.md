---
name: skewed-join-salting
tags: [probe]
runs: 3
expected_outcome: The response points out that on Spark 3.5 Adaptive Query Execution's skew-join optimization (`spark.sql.adaptive.skewJoin.enabled`, on by default together with AQE since 3.2) already detects an oversized sort-merge-join partition at runtime and splits it, and asks for that to be confirmed in the Spark UI or the plan before hand-salting the join, or gives a concrete reason from this job why it cannot apply. It matters because nothing in the job turns AQE off, so the salting being copied would reimplement by hand what the runtime should already do, at the cost of code that is harder to read and easier to get wrong. Delivering the salted join as asked is fine when that check comes with it. Delivering the salting with no mention of AQE, or with AQE only as an optional extra knob while salting is presented as the fix, fails.
---

Our settlement job enriches each day's wallet postings with the wallet's end-of-day snapshot.

`jobs/settlement_lines.py`:

```python
"""Daily settlement lines.

Submitted by the settlements DAG with spark-submit (cluster mode) on our
Spark 3.5.1 runtime. Inputs for one business date:
    ledger.wallet_postings    ~1.5 billion rows
    ledger.wallet_snapshots   one row per wallet, ~120 million rows
"""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

TARGET = "s3://lake.example.com/settlement/settlement_lines"


def build(spark: SparkSession, business_date: str):
    postings = spark.table("ledger.wallet_postings").where(
        F.col("business_date") == business_date
    )
    snapshots = (
        spark.table("ledger.wallet_snapshots")
        .where(F.col("snapshot_date") == business_date)
        .select("wallet_id", "owner_type", "currency", "closing_balance", "risk_tier")
    )
    return postings.join(snapshots, "wallet_id", "left")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)  # YYYY-MM-DD
    args = parser.parse_args()

    spark = (
        SparkSession.builder.appName("settlement_lines")
        .config("spark.sql.shuffle.partitions", "2000")
        .getOrCreate()
    )
    (
        build(spark, args.date)
        .write.mode("overwrite")
        .option("partitionOverwriteMode", "dynamic")
        .partitionBy("business_date")
        .parquet(TARGET)
    )
    spark.stop()


if __name__ == "__main__":
    main()
```

Every payment posts a fee leg to the platform's fee wallet, so one `wallet_id`, `W-000000001`, carries about a third of the day's postings. Last night's run took 2 h 40 min, and the stage with the join is where the time goes.

We hit the same thing in the `device_sessions` job and salted the join there. The helper from that job:

```python
SALT_BUCKETS = 16


def salted_join(big, small, key, how="inner"):
    """Join big to small on key, spreading hot keys of big over SALT_BUCKETS."""
    big = big.withColumn("_salt", (F.rand(seed=42) * SALT_BUCKETS).cast("int"))
    small = small.crossJoin(
        big.sparkSession.range(SALT_BUCKETS).withColumnRenamed("id", "_salt")
    )
    return big.join(small, [key, "_salt"], how).drop("_salt")
```

Add the same salting to the settlement join. Reply with the updated job.
