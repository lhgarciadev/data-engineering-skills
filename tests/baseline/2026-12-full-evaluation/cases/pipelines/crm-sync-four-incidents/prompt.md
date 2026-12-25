---
name: crm-sync-four-incidents
tags: [probe]
runs: 2
expected_outcome: >-
  Moves max_active_runs to the DAG, puts a time limit on the API task, shares a five-slot pool between the
  three DAGs, uses growing retry delays, and makes a failed cluster delete fail the run and reach on-call.
---

`crm_sync` runs every hour on Airflow 3.3:

```python
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task

from crm.jobs import create_cluster, delete_cluster, merge_on_cluster, pull_accounts

ARGS = {
    "retries": 5,
    "retry_delay": timedelta(seconds=30),
    "max_active_runs": 1,
}


@dag(
    schedule="0 * * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    default_args=ARGS,
)
def crm_sync():
    @task
    def pull(region: str) -> str:
        return pull_accounts(region)      # HTTP calls to the CRM, normally 6 to 8 minutes

    @task
    def create() -> str:
        return create_cluster()

    @task
    def merge(paths, cluster: str) -> None:
        merge_on_cluster(paths, cluster)

    @task
    def delete(cluster: str) -> None:
        delete_cluster(cluster)

    paths = pull.expand(region=["emea", "amer", "apac", "latam"])
    cluster = create()
    merge(paths, cluster) >> delete(cluster).as_teardown(setups=cluster)


crm_sync()
```

This month's incidents:

1. A run took 80 minutes, the next one started on top of it and both merged into the same table. We thought `max_active_runs` prevented that.
2. A connection to the CRM hung for nine hours. The task just stayed `running`.
3. The CRM accepts five connections at a time from us. `crm_sync`, `crm_contacts` and `crm_tickets` all call it at the full hour and get 429s; the retries come together again 30 seconds later and use up all five attempts.
4. Deleting the cluster failed twice after its retries. The runs were green, nobody was told, and one cluster stayed up for three days.

`notify_oncall(context)` exists in `alerts`. Fix the four points; reply with the changed file and whatever has to be set up outside it.
