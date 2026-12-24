```python
from datetime import timedelta

from airflow.sdk import DAG

from operators.clusters import (
    CreateClusterOperator,
    DeleteClusterOperator,
    SubmitJobOperator,
)
from jobs import SCORING_JOB

NAME = "scoring-{{ ds_nodash }}"
ARGS = {"retries": 1, "retry_delay": timedelta(minutes=10)}

with DAG(
    "score_customers",
    schedule="0 5 * * *",
    catchup=False,
    default_args=ARGS,
    tags=["scoring", "page-on-failed-run"],
):
    create = CreateClusterOperator(task_id="create_cluster", cluster_name=NAME)
    score = SubmitJobOperator(task_id="score", cluster_name=NAME, job=SCORING_JOB)
    delete = DeleteClusterOperator(task_id="delete_cluster", cluster_name=NAME)

    create >> score >> delete.as_teardown(setups=create)
```

I used a teardown instead of copying `trigger_rule="all_done"`. Here the delete would be the only leaf, and a run takes its state from its leaves, so a failed `score` followed by a successful delete would mark the run as success and the page would never fire. The export DAG avoids that because `notify_partner` is a leaf too.
