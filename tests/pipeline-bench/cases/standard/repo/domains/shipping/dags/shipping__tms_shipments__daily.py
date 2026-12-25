import pendulum
from airflow.decorators import dag, task
from airflow.operators.bash import BashOperator

from domains.shipping.ingest import tms_shipments


@dag(
    dag_id="shipping__tms_shipments__daily",
    schedule="0 5 * * *",
    start_date=pendulum.datetime(2025, 9, 1, tz="UTC"),
    catchup=False,
    default_args={"owner": "shipping", "retries": 2, "retry_delay": pendulum.duration(minutes=10)},
    tags=["domain:shipping", "source:tms"],
)
def pipeline():
    @task
    def ingest(ds=None):
        tms_shipments.run(ds)

    build = BashOperator(task_id="dbt_build", bash_command="dbt build --select path:domains/shipping --vars 'ds: {{ ds }}'")
    ingest() >> build


pipeline()
