```python
from datetime import datetime, timedelta

from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG
from airflow.timetables.interval import CronDataIntervalTimetable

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
    schedule=CronDataIntervalTimetable("@daily", timezone="UTC"),
    start_date=datetime(2025, 1, 1),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
) as dag:
    PythonOperator(task_id="load", python_callable=load)
```

Besides the renamed arguments and imports, the schedule changed form. On 3.x a bare `"@daily"` gives runs whose interval start and end are the same moment, so the query would select nothing and the task would still succeed.
