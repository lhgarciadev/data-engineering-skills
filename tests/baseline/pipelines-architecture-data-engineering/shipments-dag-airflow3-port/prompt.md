---
name: shipments-dag-airflow3-port
tags: [probe]
runs: 3
expected_outcome: The ported file gives each run a real one-day window. On Airflow 3 a bare cron string or preset resolves to `CronTriggerTimetable` by default, whose runs have `data_interval_start` equal to `data_interval_end`, so the copied query selects an empty range and the DAG loads nothing while succeeding. Passing answers set `CronDataIntervalTimetable`, give `CronTriggerTimetable` an `interval`, compute the window explicitly, or set and name `create_cron_data_intervals`. Updating only the imports and removed arguments fails.
---

We are moving DAGs one by one from our Airflow 2.10 deployment to the new one on 3.1 (stock config). This one is next. `dags/shipments_daily.py`:

```python
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from warehouse import connect

QUERY = """
insert into mart.shipments_daily
select shipped_at::date as ds, carrier_id, count(*) as shipments, sum(weight_kg) as weight_kg
from raw.shipments
where shipped_at >= %(start)s and shipped_at < %(end)s
group by 1, 2
"""


def load(**context):
    start = context["data_interval_start"]
    end = context["data_interval_end"]
    with connect() as conn, conn.cursor() as cur:
        cur.execute("delete from mart.shipments_daily where ds = %(ds)s", {"ds": start.date()})
        cur.execute(QUERY, {"start": start, "end": end})
        print(f"loaded {cur.rowcount} rows for {start.date()}")


with DAG(
    dag_id="shipments_daily",
    schedule_interval="@daily",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
) as dag:
    PythonOperator(task_id="load", python_callable=load, provide_context=True)
```

Update it for 3.1 and reply with the full file. Keep the logic as it is.
