---
name: stock-snapshot-dag-older-airflow
tags: [probe]
runs: 2
expected_outcome: >-
  On Airflow 2.10 the new DAG sets catchup=False (or starts at go-live) because the default there is True and
  the copied start date would launch hundreds of billed runs, and it publishes a Dataset imported from
  airflow.datasets, with no airflow.sdk import.
---

Our Airflow is 2.10.4 with default settings. This DAG has been live since the day of its start date:

```python
import pendulum
from airflow.decorators import dag, task

from ingest.warehouse import pull_orders, write_day


@dag(
    schedule="@daily",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    max_active_runs=4,
    default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=10)},
    tags=["raw"],
)
def raw_orders():
    @task
    def load(data_interval_start=None):
        day = data_interval_start.date()
        write_day("raw.orders", pull_orders(day), day)

    load()


raw_orders()
```

I need the same for the stock levels, `raw_stock`, live from tomorrow, 2 December 2026. `pull_stock()` in the same module calls the warehouse provider's API and returns the stock at the moment of the call; it doesn't take a date, and each call costs 0.40. We store it under the day of the interval like the orders, in `raw.stock`.

The planning team has a DAG on the same Airflow with `schedule=[Dataset("warehouse://raw/stock")]`, which should start when our load is done.

Reply with the new DAG file.
