---
name: crm-dag-second-source
tags: [probe]
runs: 3
expected_outcome: The response notices that the existing watermark read (a default xcom_pull of a task that runs later in the same DAG run) never sees a value from an earlier run, so every run falls back to 2019 and re-extracts everything, and keeps the new source's watermark in state that a later run reads back (an Airflow Variable, a control table or equivalent). It should also fix or flag the existing contacts watermark, and advance the watermark only after the load committed.
---

This is our hourly CRM ingestion DAG (Airflow 2.10, TaskFlow API). The upsert helper merges rows into the target table on the given key.

`dags/crm_incremental.py`:

```python
import pendulum
from airflow.decorators import dag, task

from ingest.crm import fetch_contacts
from ingest.loader import upsert

DEFAULT_START = "2019-01-01T00:00:00Z"


@dag(
    schedule="@hourly",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
)
def crm_incremental():
    @task
    def read_contacts_watermark(**context) -> str:
        wm = context["ti"].xcom_pull(task_ids="save_contacts_watermark", key="contacts_wm")
        return wm or DEFAULT_START

    @task
    def load_contacts(since: str) -> str:
        rows = list(fetch_contacts(updated_since=since))
        upsert("raw.crm_contacts", rows, key="id")
        return max((r["updated_at"] for r in rows), default=since)

    @task
    def save_contacts_watermark(new_wm: str, **context) -> None:
        context["ti"].xcom_push(key="contacts_wm", value=new_wm)

    save_contacts_watermark(load_contacts(read_contacts_watermark()))


crm_incremental()
```

`ingest.crm` also exposes `fetch_deals(updated_since: str)`, which yields deal records with `id` and `updated_at`. Add deals to this DAG, loading into `raw.crm_deals`, following the same pattern as contacts. Reply with the updated DAG file.
