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
LEDGER_COLUMNS = ["posting_id", "posting_date", "cost_centre", "account", "amount", "currency", "description"]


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


def export_ledger_lines(spark: SparkSession, month: str) -> str:
    path = f"{EXPORT_ROOT}/{month}/ledger_lines"
    (
        spark.table("finance.ledger_lines")
        .where(F.col("period") == month)
        .select(*LEDGER_COLUMNS)
        .orderBy("posting_date", "posting_id")
        .write.mode("overwrite")
        .option("header", True)
        .option("escape", '"')
        .csv(path)
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--month", required=True)  # YYYY-MM
    args = parser.parse_args()

    spark = SparkSession.builder.appName("finance_exports").getOrCreate()
    print("wrote", export_monthly_summary(spark, args.month))
    print("wrote", export_ledger_lines(spark, args.month))
    spark.stop()


if __name__ == "__main__":
    main()
```

`export_ledger_lines` follows the summary export (filter on `period`, the requested columns in that order, sorted by posting date and id so reruns are stable), with one deliberate difference in how it writes.

- **Executors write it, not the driver.** At ~220 million rows a month, `toPandas()` would pull the whole ledger into a 4 GB driver and fail at month end; Arrow would only make the transfer faster. `df.write.csv` streams each partition from its executor, so the result is a `ledger_lines/` folder of part files with headers, sorted across files in name order. Check that the reconciliation tool can read a folder; if it needs one file, merge the parts after the write rather than collecting.
- `description` is free text; `escape='"'` makes Spark double embedded quotes the way pandas does, so the CSV stays parseable by the same tool.
