import pendulum
from airflow.decorators import dag, task
from airflow.operators.bash import BashOperator

from domains.customers.ingest import crm_accounts


@dag(
    dag_id="customers__crm_accounts__daily",
    schedule="0 5 * * *",
    start_date=pendulum.datetime(2025, 9, 1, tz="UTC"),
    catchup=False,
    default_args={"owner": "customers", "retries": 2, "retry_delay": pendulum.duration(minutes=10)},
    tags=["domain:customers", "source:crm"],
)
def pipeline():
    @task
    def ingest(ds=None):
        crm_accounts.run(ds)

    build = BashOperator(task_id="dbt_build", bash_command="dbt build --select path:domains/customers --vars 'ds: {{ ds }}'")
    ingest() >> build


pipeline()
