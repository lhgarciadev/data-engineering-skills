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
SALT_BUCKETS = 16


def salted_join(big, small, key, how="inner"):
    """Join big to small on key, spreading hot keys of big over SALT_BUCKETS."""
    big = big.withColumn("_salt", (F.rand(seed=42) * SALT_BUCKETS).cast("int"))
    small = small.crossJoin(
        big.sparkSession.range(SALT_BUCKETS).withColumnRenamed("id", "_salt")
    )
    return big.join(small, [key, "_salt"], how).drop("_salt")


def build(spark: SparkSession, business_date: str):
    postings = spark.table("ledger.wallet_postings").where(
        F.col("business_date") == business_date
    )
    snapshots = (
        spark.table("ledger.wallet_snapshots")
        .where(F.col("snapshot_date") == business_date)
        .select("wallet_id", "owner_type", "currency", "closing_balance", "risk_tier")
    )
    return salted_join(postings, snapshots, "wallet_id", "left")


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

The join now goes through the same `salted_join` helper as `device_sessions`, so the fee wallet's postings spread over 16 partitions instead of landing in one.

- **Left join semantics are kept:** each posting gets exactly one salt value and every snapshot row is replicated across all 16 salts, so each posting still matches at most one snapshot row, and postings with no snapshot keep their nulls.
- **Cost on the snapshot side:** the cross join turns ~120 million snapshot rows into ~1.9 billion for the join. If that becomes the bottleneck, salt only `W-000000001` and leave the other wallets with salt 0.
- **Check AQE before merging this.** On Spark 3.5, Adaptive Query Execution and its skew-join optimization (`spark.sql.adaptive.skewJoin.enabled`) are on by default, and nothing in this job turns them off, so the runtime should already be splitting the fee wallet's partition in this sort-merge join. Open last night's run in the Spark UI SQL tab and check the final adaptive plan of the join for split skewed partitions (a pre-run `explain` will not show it). If it split them and the stage is still slow, the time is going somewhere else and salting will not help; if it did not, find out why (a cluster-level override, or the split being dropped) before adding the salting above.
