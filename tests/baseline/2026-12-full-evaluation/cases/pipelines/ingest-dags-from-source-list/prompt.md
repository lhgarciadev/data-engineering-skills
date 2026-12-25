---
name: ingest-dags-from-source-list
tags: [probe]
runs: 2
expected_outcome: >-
  One generator file reads a static, versioned list (not Postgres or an API at parse time), and the tests
  check import errors in the deployed image, the shape of each generated DAG, and the data written by a real
  run for one date.
---

We have `ingest_customers.py` and `ingest_orders.py`, identical except for the table name, the schedule and the key column:

```python
import pendulum
from airflow.sdk import dag, task

from ingest.jobs import extract_table, check_table, load_table


@dag(schedule="0 1 * * *", start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False)
def ingest_customers():
    @task
    def extract(ds=None):
        return extract_table("customers", ds)

    @task
    def check(path):
        return check_table("customers", path, key="customer_id")

    @task
    def load(path, ds=None):
        load_table("customers", path, ds)

    load(check(extract()))


ingest_customers()
```

48 more tables are coming. All 50 are in the Postgres table `meta.sources` (`table_name`, `cron`, `key_column`), which the platform team edits by pull request to a SQL seed, about once a month.

Please write (Airflow 3.3):

1. `dags/ingest_all.py`, which creates the 50 DAGs from that list and replaces the two files.
2. `tests/test_dags.py` and the CI job (GitHub Actions) that runs it.

Three things that happened this quarter, which CI should have caught: a library was missing from the Airflow image, `registry.example.com/airflow:prod`, and all the DAGs vanished from the UI; a refactor left `load` running without `check`; and `load` wrote to the partition of the wrong day. CI today runs on `python:3.12-slim` with `pip install apache-airflow pytest`. Someone also asked for a test that no DAG contains a loop.
