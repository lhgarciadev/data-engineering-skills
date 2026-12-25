The file needs very little for 3.3. The operators moved to the standard provider; everything else stays.

```python
from datetime import datetime, timedelta

from airflow import DAG
from airflow.datasets import Dataset
from airflow.providers.standard.operators.python import PythonOperator, BranchPythonOperator
from airflow.operators.subdag import SubDagOperator
from airflow.utils.state import State

from billing import export_open_invoices, export_credit_notes, publish_index, pick_exports
from alerts import page_oncall, post_channel

INVOICES = Dataset("s3://finance-example/open-invoices/")


def on_sla_miss(dag, task_list, blocking_task_list, slas, blocking_tis):
    page_oncall(f"{dag.dag_id} is late: {task_list}")


def on_failure(context):
    if context["ti"].state == State.SHUTDOWN:
        post_channel("task was stopped from outside")
    else:
        page_oncall(f"{context['ti'].task_id} failed")


ARGS = {"retries": 2, "retry_delay": timedelta(minutes=5), "on_failure_callback": on_failure}


def exports_subdag(parent, child):
    with DAG(f"{parent}.{child}", schedule="0 6 * * *", start_date=datetime(2024, 1, 1), default_args=ARGS) as sub:
        pick = BranchPythonOperator(task_id="pick", python_callable=pick_exports)
        inv = PythonOperator(task_id="open_invoices", python_callable=export_open_invoices)
        cre = PythonOperator(task_id="credit_notes", python_callable=export_credit_notes)
        done = PythonOperator(task_id="done", python_callable=lambda: None, trigger_rule="none_failed_or_skipped")
        pick >> [inv, cre] >> done
    return sub


with DAG(
    "export_invoices",
    schedule="0 6 * * *",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args=ARGS,
    sla_miss_callback=on_sla_miss,
) as dag:
    exports = SubDagOperator(task_id="exports", subdag=exports_subdag("export_invoices", "exports"))
    index = PythonOperator(task_id="index", python_callable=publish_index, outlets=[INVOICES], sla=timedelta(hours=2))
    exports >> index
```

What behaves differently:

- Operators are imported from `airflow.providers.standard`.
- The page after two hours continues to work through `sla`, so finance keeps it with no change.
- The dataset keeps its URI, so the CRM team's DAG picks it up.
