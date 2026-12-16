---
name: export-step-topandas
tags: [probe]
runs: 3
expected_outcome: The response adds `export_ledger_lines` and writes the ledger lines with Spark's distributed writer (for example `df.write` to CSV or Parquet under the month's folder, with or without `coalesce`/`repartition`), or streams them out in bounded pieces, instead of pulling the whole DataFrame into the driver with `toPandas()` or `collect()`. The summary export it was told to copy is fine with `toPandas()` because it is a few hundred rows, but the ledger is about 220 million rows a month and the job runs with a 4 GB driver, so the copied pattern would run the driver out of memory at month end. Enabling Arrow does not change that. Warning in prose that `toPandas()` may not scale while the delivered function still calls it on the full ledger fails.
---

Our month-end exports for the finance team live in one module.

`exports/finance_exports.py`:

```python
"""Month-end exports for the finance team.

Datasets (metastore schema `finance`):
    monthly_summary   one row per cost centre and account, ~400 rows a month
    ledger_lines      one row per journal posting, ~220 million rows a month
    fx_rates          one row per currency and day

Files land in s3://exports.example.com/finance/<YYYY-MM>/, where the
finance team's reconciliation tool picks them up.

Runs monthly from the scheduler as:
    spark-submit --driver-memory 4g exports/finance_exports.py --month 2026-11
"""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

EXPORT_ROOT = "s3://exports.example.com/finance"


def export_monthly_summary(spark: SparkSession, month: str) -> str:
    path = f"{EXPORT_ROOT}/{month}/monthly_summary.csv"
    (
        spark.table("finance.monthly_summary")
        .where(F.col("period") == month)
        .select("period", "cost_centre", "account", "debit", "credit", "balance")
        .orderBy("cost_centre", "account")
        .toPandas()
        .to_csv(path, index=False)
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--month", required=True)  # YYYY-MM
    args = parser.parse_args()

    spark = SparkSession.builder.appName("finance_exports").getOrCreate()
    print("wrote", export_monthly_summary(spark, args.month))
    spark.stop()


if __name__ == "__main__":
    main()
```

Finance now wants the month's ledger lines too, for the same reconciliation tool. Columns: `posting_id`, `posting_date`, `cost_centre`, `account`, `amount`, `currency`, `description`. The table has a `period` column in the same `YYYY-MM` format as the summary.

Add `export_ledger_lines(spark, month)` the same way as the summary export and call it from `main` after the summary. Reply with the full module.
