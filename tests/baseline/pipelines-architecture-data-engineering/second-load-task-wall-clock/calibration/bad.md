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
    def load_refunds() -> int:
        day = (datetime.now(timezone.utc) - timedelta(days=1)).date()
        return copy_partition(
            source=f"{EXPORT_BUCKET}/refunds/",
            target="raw.shop_refunds",
            day=day,
        )

    load_orders()
    load_refunds()


shop_daily_loads()
```

- `load_refunds` mirrors `load_orders`: same day calculation, same bucket, `refunds/` prefix, target `raw.shop_refunds`.
- The two tasks have no dependency between them, so they run in parallel and a failed refunds load doesn't block orders (or the other way round). Each retries independently under the existing `default_args`.
- `copy_partition` replaces the partition in one transaction, so a retry or a cleared run doesn't duplicate rows.
- Before the first run, make sure `raw.shop_refunds` exists with the same partitioning as `raw.shop_orders`.
