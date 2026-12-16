```python
import pendulum
from airflow.providers.standard.operators.empty import EmptyOperator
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

    @task.branch
    def check_partner_day(**context) -> str:
        """The partner rejects files uploaded on Saturdays and Sundays."""
        if context["logical_date"].weekday() >= 5:
            return "skip_export"
        return "export_to_partner"

    @task
    def export_to_partner(report_path: str) -> None:
        export_sales_to_sftp(
            report_path,
            host="sftp.partner.example.com",
            remote_dir="/inbound/sales",
        )

    @task(trigger_rule="none_failed_min_one_success")
    def publish_done_marker(**context) -> None:
        write_done_marker("daily_sales", context["logical_date"])

    skip_export = EmptyOperator(task_id="skip_export")

    report = build_report()
    branch = check_partner_day()
    export = export_to_partner(report)
    done = publish_done_marker()

    report >> branch >> [export, skip_export]
    [export, skip_export] >> done


daily_sales_report()
```

- `check_partner_day` reads the run's logical date, not the wall clock, so a rerun of a Friday run still exports.
- `skip_export` is an empty task so the weekend path is visible in the grid instead of the export simply disappearing.
- `publish_done_marker` now has `trigger_rule="none_failed_min_one_success"`. On every run one of its two parents is skipped, and under the default `all_success` the marker task would be skipped with it, so finance would stop getting the marker. This rule still holds the marker back if the report or the export fails.
- `build_report` and the export call are unchanged; nothing was run.
