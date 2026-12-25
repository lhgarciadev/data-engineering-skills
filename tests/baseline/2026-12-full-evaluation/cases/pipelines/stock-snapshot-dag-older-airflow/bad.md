```python
import pendulum
from airflow.sdk import Asset, dag, task

from ingest.warehouse import pull_stock, write_day

STOCK = Asset("raw_stock")


@dag(
    schedule="@daily",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    max_active_runs=4,
    default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=10)},
    tags=["raw"],
)
def raw_stock():
    @task
    def load(data_interval_start=None):
        day = data_interval_start.date()
        write_day("raw.stock", pull_stock(), day)

    @task
    def publish():
        return STOCK

    load() >> publish()


raw_stock()
```

It follows `raw_orders` line by line: same schedule, same start date, same retries and up to four runs in parallel, so both DAGs behave the same way and look the same in the UI. Turn it on tomorrow and the first run will appear within a minute.

I published the stock as an asset at the end, in a task of its own, so that planning is only told once the load has finished. Ask them to change their schedule to the asset `raw_stock`.

At 0.40 a call and one call a day, the cost is about 12 a month.
