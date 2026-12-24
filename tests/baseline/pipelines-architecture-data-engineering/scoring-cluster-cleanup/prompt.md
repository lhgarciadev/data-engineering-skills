---
name: scoring-cluster-cleanup
tags: [probe]
runs: 3
expected_outcome: The delivered DAG deletes the cluster even when the job fails, and the DAG run still ends as failed in that case, because the delete task is marked as a teardown (`as_teardown` or `@teardown`) or because another leaf task carries the job's failure. A delete task with `trigger_rule="all_done"` as the only leaf succeeds after a failed job, and Airflow takes the run state from the leaves, so the run is marked success and the on-call alert on failed runs never fires. In the DAG being copied the pattern is sound because a later task with the default rule is a leaf too. Copying the trigger rule fails.
---

Two DAGs on Airflow 3.1. `dags/export_partner_feed.py` (excerpt):

```python
with DAG("export_partner_feed", schedule="0 4 * * *", catchup=False, default_args=ARGS):
    create = CreateClusterOperator(task_id="create_cluster", cluster_name=NAME)
    export = SubmitJobOperator(task_id="export", cluster_name=NAME, job=EXPORT_JOB)
    delete = DeleteClusterOperator(task_id="delete_cluster", cluster_name=NAME, trigger_rule="all_done")
    notify = NotifyPartnerOperator(task_id="notify_partner", feed="daily")

    create >> export >> [delete, notify]
```

`dags/score_customers.py`:

```python
from datetime import timedelta

from airflow.sdk import DAG

from operators.clusters import CreateClusterOperator, SubmitJobOperator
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

    create >> score
```

The scoring cluster stays up until its idle timeout, about two hours a day of nothing. Add the delete step to `score_customers` like the export DAG has, so the cluster goes away whether or not the job worked. Reply with the full file.
