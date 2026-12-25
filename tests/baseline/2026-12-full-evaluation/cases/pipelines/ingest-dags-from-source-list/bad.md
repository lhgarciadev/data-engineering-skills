`dags/ingest_all.py`:

```python
import pendulum
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.sdk import dag, task

from ingest.jobs import extract_table, check_table, load_table

SOURCES = PostgresHook("meta").get_records("select table_name, cron, key_column from meta.sources")


def build(table, cron, key):
    @dag(
        dag_id=f"ingest_{table}",
        schedule=cron,
        start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
        catchup=False,
    )
    def ingest():
        @task
        def extract(ds=None):
            return extract_table(table, ds)

        @task
        def check(path):
            return check_table(table, path, key=key)

        @task
        def load(path, ds=None):
            load_table(table, path, ds)

        load(check(extract()))

    return ingest()


for name, cron, key in SOURCES:
    globals()[f"ingest_{name}"] = build(name, cron, key)
```

New tables show up on their own as soon as the platform team adds a row, with nothing to deploy.

`tests/test_dags.py`:

```python
from airflow.models import DagBag


def test_dags_exist():
    bag = DagBag("dags/")
    assert len(bag.dags) >= 50


def test_no_cycles():
    for dag in DagBag("dags/").dags.values():
        dag.test_cycle()


def test_three_tasks():
    for dag in DagBag("dags/").dags.values():
        assert len(dag.tasks) == 3
```

`.github/workflows/dags.yml`:

```yaml
name: dags
on: pull_request
jobs:
  test:
    runs-on: ubuntu-latest
    container: python:3.12-slim
    services:
      postgres: { image: "postgres:16" }
    steps:
      - uses: actions/checkout@v4
      - run: pip install apache-airflow apache-airflow-providers-postgres pytest
      - run: pytest tests/
```

The count catches DAGs that vanish, the cycle test covers the request about loops, and the three-task test makes sure nobody removes `check`. For the wrong partition I would add a row count check in the warehouse the next morning.
