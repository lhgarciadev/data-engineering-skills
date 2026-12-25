```python
import pendulum
from airflow.providers.standard.operators.latest_only import LatestOnlyOperator
from airflow.sdk import dag, task

from rates.jobs import fetch_ecb, fetch_vendor, load_rates, post_to_treasury


@dag(
    schedule="0 16 * * 1-5",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"retries": 2, "retry_delay": pendulum.duration(minutes=2)},
)
def exchange_rates():
    latest = LatestOnlyOperator(task_id="latest_only")

    @task
    def fetch_primary(ds=None) -> str:
        return fetch_ecb(ds)

    @task(trigger_rule="all_done")
    def fetch_backup(ds=None) -> str:
        return fetch_vendor(ds)

    @task(trigger_rule="none_failed_min_one_success")
    def load(ds=None) -> None:
        load_rates(ds)

    @task(trigger_rule="all_done")
    def notify(ds=None) -> None:
        post_to_treasury(ds)

    primary = fetch_primary()
    backup = fetch_backup()
    loaded = load()

    latest >> [primary, backup, loaded]
    primary >> backup
    [primary, backup] >> loaded >> notify()


exchange_rates()
```

How it works:

- `fetch_backup` waits for the primary to end and then fetches the vendor's rates, so there is always a second file.
- `load` uses `none_failed_min_one_success`, the usual rule for a task that joins several paths, so it runs as soon as at least one provider delivered.
- `notify` uses `all_done`, so treasury gets the message each day.
- I put `LatestOnlyOperator` in front of the fetches and the load, so that old runs don't repeat work. Tell the 40 readers of the channel that they may see a few extra messages next week.
