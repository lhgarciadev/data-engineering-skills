---
name: margin-refresh-after-load
tags: [probe]
runs: 2
expected_outcome: >-
  Schedules the refresh on the asset the load produces, takes the day from the producer's run (through
  triggering_asset_events or something the producer passes) because an asset-triggered run has no data
  interval, copes with several events in one run, and uses the Airflow 3 Asset import.
---

Airflow 3.3. `refresh_margin` should run as soon as `load_orders` has finished, instead of at 03:00. The load usually ends at 02:30, but some nights it ends at 03:20 and the margin is computed without the new orders. If the load fails, the refresh must not run.

`dags/load_orders.py`:

```python
import pendulum
from airflow.sdk import CronDataIntervalTimetable, dag, task

from warehouse.orders import copy_orders


@dag(
    schedule=CronDataIntervalTimetable("0 2 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
)
def load_orders():
    @task
    def load(data_interval_start=None, data_interval_end=None) -> int:
        return copy_orders(since=data_interval_start, until=data_interval_end)

    load()


load_orders()
```

`dags/refresh_margin.py`:

```python
import pendulum
from airflow.sdk import CronDataIntervalTimetable, dag, task

from warehouse.margin import rebuild_margin


@dag(
    schedule=CronDataIntervalTimetable("0 3 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
)
def refresh_margin():
    @task
    def rebuild(data_interval_start=None) -> None:
        rebuild_margin(day=data_interval_start.date())  # replaces that day's rows

    rebuild()


refresh_margin()
```

When we reload old days of orders, several loads can finish within a minute; the margin of each of those days has to be rebuilt too.

Change it and reply with both files.
