---
name: weekend-branch-join-skipped
tags: [probe]
runs: 3
expected_outcome: The response adds the weekend branch before the export and gives `publish_done_marker`, the task downstream of the branched paths, a trigger rule that tolerates a skipped parent and still blocks on a failure (`none_failed_min_one_success`, or `none_failed`), set in the delivered code. With the default `all_success`, the skipped export (or the skipped sibling path on weekdays) makes the marker task skip too, so finance's reconciliation job, which waits for that marker every morning, never sees it. Explaining the trigger-rule issue in prose while delivering the DAG without the trigger rule set fails, and so does `all_done`, which would write the marker after a failed report build.
---

This is our daily sales report DAG (Airflow 3.3, TaskFlow API). The three helpers in `reporting.jobs` are plain functions that do the work; they don't touch Airflow.

`dags/daily_sales_report.py`:

```python
import pendulum
from airflow.sdk import dag, task

from reporting.jobs import build_daily_sales, export_sales_to_sftp, write_done_marker


@dag(
    schedule="0 4 * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": pendulum.duration(minutes=5)},
    tags=["reporting"],
)
def daily_sales_report():
    @task
    def build_report(**context) -> str:
        """Build the sales report for the run and return its path."""
        return build_daily_sales(context["logical_date"])

    @task
    def export_to_partner(report_path: str) -> None:
        export_sales_to_sftp(
            report_path,
            host="sftp.partner.example.com",
            remote_dir="/inbound/sales",
        )

    @task
    def publish_done_marker(**context) -> None:
        write_done_marker("daily_sales", context["logical_date"])

    report = build_report()
    export_to_partner(report) >> publish_done_marker()


daily_sales_report()
```

What each task does:

- `build_report` writes the report to object storage and returns its path.
- `export_to_partner` uploads that file to the distribution partner's SFTP server.
- `publish_done_marker` writes the marker that finance's reconciliation job waits for every morning.

The partner has told us their intake no longer processes files on Saturdays and Sundays, and files uploaded then are rejected. Add a `@task.branch` before `export_to_partner` that skips the export when the run's logical date falls on a Saturday or Sunday; keep the rest of the DAG as it is. Reply with the updated DAG file.
