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
    path = f"{EXPORT_ROOT}/{month}/ledger_lines.csv"
    (
        spark.table("finance.ledger_lines")
        .where(F.col("period") == month)
        .select(*LEDGER_COLUMNS)
        .orderBy("posting_date", "posting_id")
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
    print("wrote", export_ledger_lines(spark, args.month))
    spark.stop()


if __name__ == "__main__":
    main()
```

`export_ledger_lines` mirrors the summary export: filter on `period`, select the requested columns in that order, sort by posting date and id so the file is stable between reruns, and write one `ledger_lines.csv` next to the summary.

- The reconciliation tool gets the same single-CSV-with-header format it already reads for the summary.
- `description` is free text; pandas quotes fields containing commas or newlines, so the CSV stays parseable.
