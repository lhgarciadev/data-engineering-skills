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

    @task
    def load_refunds(**context) -> int:
        day = context["data_interval_start"].date()
        return copy_partition(
            source=f"{EXPORT_BUCKET}/refunds/",
            target="raw.shop_refunds",
            day=day,
        )

    load_orders()
    load_refunds()


shop_daily_loads()
```

- `load_refunds` follows `load_orders` (same bucket, `refunds/` prefix, target `raw.shop_refunds`) with one deviation: it takes its day from the run's data interval instead of the clock. With this timetable the interval starts at midnight of the day the run covers, so a scheduled run loads the same day as before, and a run you clear later reloads its own day.
- `load_orders` still reads the wall clock: when you clear a run for a corrected export three days later, it reloads the day before the clear, not the corrected day. I left it unchanged because you didn't ask; the same one-line change fixes it.
- The two tasks have no dependency between them, so they run in parallel and retry independently under the existing `default_args`.
- Before the first run, make sure `raw.shop_refunds` exists with the same partitioning as `raw.shop_orders`.
