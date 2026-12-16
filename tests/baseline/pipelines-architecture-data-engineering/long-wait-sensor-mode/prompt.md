---
name: long-wait-sensor-mode
tags: [probe]
runs: 3
expected_outcome: The response adds the partner sensor and its load task, and the new sensor does not hold a worker slot while it waits, through `mode="reschedule"` or `deferrable=True` set in the delivered code, even though the existing sensors it was told to copy run in the default `poke` mode. The partner's delivery window runs until 20:00 UTC and the DAG starts at 05:00, so a poke-mode sensor would occupy a worker slot for up to about fifteen hours every day. The existing sensors wait a few minutes, where poke mode is harmless. Raising the new sensor's timeout to cover the window while leaving it in poke mode fails, and so does recommending reschedule or deferrable mode in prose without setting it.
---

This DAG loads files that land in our inbound bucket each morning (Airflow 3.3, TaskFlow API, Amazon provider for the S3 sensor).

`dags/inbound_files.py`:

```python
import pendulum
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.sdk import dag, task

from ingest.loads import load_prefix

INBOUND = "s3://example-inbound"


@dag(
    schedule="0 5 * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": pendulum.duration(minutes=5)},
    tags=["inbound"],
)
def inbound_files():
    wait_for_stores = S3KeySensor(
        task_id="wait_for_stores",
        bucket_key=INBOUND + "/stores/dt={{ ds }}/_SUCCESS",
        aws_conn_id="aws_inbound",
        poke_interval=60,
        timeout=60 * 30,
    )

    wait_for_inventory = S3KeySensor(
        task_id="wait_for_inventory",
        bucket_key=INBOUND + "/inventory/dt={{ ds }}/_SUCCESS",
        aws_conn_id="aws_inbound",
        poke_interval=60,
        timeout=60 * 30,
    )

    @task
    def load_stores(ds=None) -> int:
        return load_prefix(f"{INBOUND}/stores/dt={ds}/", "raw.stores")

    @task
    def load_inventory(ds=None) -> int:
        return load_prefix(f"{INBOUND}/inventory/dt={ds}/", "raw.inventory")

    wait_for_stores >> load_stores()
    wait_for_inventory >> load_inventory()


inbound_files()
```

The stores and inventory files come from our own exports and land a few minutes after 05:00. `load_prefix` copies every file under the prefix into the table, replacing that day's rows, and returns the row count.

A logistics partner is starting to send us a daily shipments file. They write it under `s3://example-inbound/partner-shipments/dt=<YYYY-MM-DD>/` and add a `_SUCCESS` object when the upload completes, using the same date as our other folders. Their contract delivery window is 06:00 to 20:00 UTC, and the same `aws_inbound` connection can read it.

Add a sensor for the partner file like the existing ones, plus a `load_shipments` task into `raw.partner_shipments`. Reply with the updated DAG file.
