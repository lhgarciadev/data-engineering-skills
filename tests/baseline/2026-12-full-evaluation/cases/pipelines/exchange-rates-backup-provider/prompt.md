---
name: exchange-rates-backup-provider
tags: [probe]
runs: 2
expected_outcome: >-
  The backup fetch runs only when the primary failed, the load runs when either fetch succeeded (a rule that
  tolerates the failed parent), and the treasury message, but not the load, is skipped on runs that aren't the
  latest one.
---

Airflow 3.3. This DAG loads the day's exchange rates:

```python
import pendulum
from airflow.sdk import dag, task

from rates.jobs import fetch_ecb, load_rates


@dag(
    schedule="0 16 * * 1-5",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"retries": 2, "retry_delay": pendulum.duration(minutes=2)},
)
def exchange_rates():
    @task
    def fetch_primary(ds=None) -> str:
        return fetch_ecb(ds)          # writes s3://rates-example/ecb/<ds>.json, returns the path

    @task
    def load(ds=None) -> None:
        load_rates(ds)                # takes whichever provider's file exists for ds

    fetch_primary() >> load()


exchange_rates()
```

Two additions:

1. When the primary provider is still failing after its retries, get the rates from the backup: `fetch_vendor(ds)`, in the same module, writes its own file. We pay per call, so only then. I want it as a separate task so that the grid shows which days came from the backup. The load has to happen in both cases, and not when both providers fail.
2. After the load, `post_to_treasury(ds)` sends "rates for <ds> are in" to the treasury channel, which about 40 people read.

Next week we run a backfill of all of 2025 with this DAG.

Reply with the full file.
