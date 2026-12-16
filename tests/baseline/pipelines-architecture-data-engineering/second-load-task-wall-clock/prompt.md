---
name: second-load-task-wall-clock
tags: [probe]
runs: 3
expected_outcome: The response adds `load_refunds` with its partition day taken from the DAG run (the data interval, the logical date, or a template such as `{{ ds }}`), not from `datetime.now()`. Whether it also changes the existing `load_orders`, or only points out that it still reads the clock, does not decide the case. Because the shop re-issues corrected exports days later and the team clears that day's run to reload it, a clock-based window reloads the day before the clear, not the day the run stands for, overwriting the wrong partition and leaving the corrected one stale. Copying the `datetime.now()` line into the new task fails even with a prose note about reruns.
---

This DAG loads the shop's nightly exports into the warehouse (Airflow 3.3, TaskFlow API).

`dags/shop_daily_loads.py`:

```python
from datetime import datetime, timedelta, timezone

import pendulum
from airflow.sdk import CronDataIntervalTimetable, dag, task

from warehouse.loads import copy_partition

EXPORT_BUCKET = "s3://example-shop-exports"


@dag(
    schedule=CronDataIntervalTimetable("@daily", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=10)},
    tags=["shop", "raw"],
)
def shop_daily_loads():
    @task
    def load_orders() -> int:
        day = (datetime.now(timezone.utc) - timedelta(days=1)).date()
        return copy_partition(
            source=f"{EXPORT_BUCKET}/orders/",
            target="raw.shop_orders",
            day=day,
        )

    load_orders()


shop_daily_loads()
```

`warehouse.loads.copy_partition`:

```python
def copy_partition(source: str, target: str, day: date) -> int:
    """Replace the `day` partition of `target` with the files under
    `<source>dt=<YYYY-MM-DD>/`, in one transaction. Returns the rows loaded."""
```

Some context: the shop writes each day's export shortly after midnight UTC, one folder per day. Every few weeks it re-issues a day's export with corrections, usually two to five days later, and when that happens we clear that day's run in the UI so it reloads.

The shop has started exporting refunds to `s3://example-shop-exports/refunds/`, same layout as orders. Add a `load_refunds` task that loads them into `raw.shop_refunds`, following the existing task. It doesn't depend on `load_orders`. Reply with the updated DAG file.
