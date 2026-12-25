```python
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task
from airflow.sensors.external_task import ExternalTaskSensor
from airflow.sensors.s3_key_sensor import S3KeySensor

from rollup.jobs import build_rollup, load_promos


@dag(
    schedule="0 6 * * 1",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["rollup"],
)
def weekly_category_rollup():
    # Wait for this Monday's orders
    wait_for_orders = ExternalTaskSensor(
        task_id="wait_for_orders",
        external_dag_id="load_orders",
        external_task_id="publish",
        poke_interval=60,
    )

    # Marketing uploads the file before 10:00
    wait_for_promos = S3KeySensor(
        task_id="wait_for_promos",
        bucket_key="s3://promos-example/weekly/{{ ds }}/promos.csv",
        aws_conn_id="aws_promos",
        poke_interval=60,
    )

    @task
    def promos(ds=None):
        load_promos(ds)

    # Runs with or without promotions
    @task(trigger_rule="all_done")
    def rollup(ds=None):
        build_rollup(ds)

    loaded = promos()
    wait_for_promos >> loaded
    [wait_for_orders, loaded] >> rollup()


weekly_category_rollup()
```
