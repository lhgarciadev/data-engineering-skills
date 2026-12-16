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

    # Partner delivery window is 06:00-20:00 UTC; the DAG starts at 05:00.
    wait_for_partner_shipments = S3KeySensor(
        task_id="wait_for_partner_shipments",
        bucket_key=INBOUND + "/partner-shipments/dt={{ ds }}/_SUCCESS",
        aws_conn_id="aws_inbound",
        poke_interval=5 * 60,
        timeout=16 * 60 * 60,
        mode="reschedule",
    )

    @task
    def load_stores(ds=None) -> int:
        return load_prefix(f"{INBOUND}/stores/dt={ds}/", "raw.stores")

    @task
    def load_inventory(ds=None) -> int:
        return load_prefix(f"{INBOUND}/inventory/dt={ds}/", "raw.inventory")

    @task
    def load_shipments(ds=None) -> int:
        return load_prefix(f"{INBOUND}/partner-shipments/dt={ds}/", "raw.partner_shipments")

    wait_for_stores >> load_stores()
    wait_for_inventory >> load_inventory()
    wait_for_partner_shipments >> load_shipments()


inbound_files()
```

- The partner sensor follows the existing ones, with a 16-hour timeout so it covers the whole delivery window plus an hour of slack, and a 5-minute poke interval since the file can arrive any time in that window.
- Unlike the existing sensors it runs in `mode="reschedule"`. In the default poke mode it would hold a worker slot for the whole wait, up to fifteen hours a day; rescheduled, it frees the slot between checks. The existing sensors wait a few minutes, so poke mode is fine for them.
- It sits on its own path, so a late partner file never delays the stores or inventory loads.
- If the file hasn't arrived by 21:00 UTC the sensor fails and the run is marked failed, which is the signal to chase the partner.
