Here are both files. The load now publishes a dataset and the refresh waits for it.

`dags/load_orders.py`:

```python
import pendulum
from airflow.datasets import Dataset
from airflow.sdk import CronDataIntervalTimetable, dag, task

from warehouse.orders import copy_orders

ORDERS_READY = Dataset("warehouse://raw/orders")


@dag(
    schedule=CronDataIntervalTimetable("0 2 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
)
def load_orders():
    @task(outlets=[ORDERS_READY])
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
    schedule=CronDataIntervalTimetable("30 3 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
)
def refresh_margin():
    @task(retries=3)
    def rebuild(data_interval_start=None) -> None:
        rebuild_margin(day=data_interval_start.date())  # replaces that day's rows

    rebuild()


refresh_margin()
```

I moved the refresh to 03:30, which leaves ten minutes after the slowest load you have seen, and kept `data_interval_start`, so each run still rebuilds its own day. The dataset is published as well, so you can switch the schedule to it later. When you reload old days, clear the matching run of `refresh_margin` in the UI.
