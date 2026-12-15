One thing first: the contacts watermark never carries over. `xcom_pull` with default arguments only reads the current DAG run, and `save_contacts_watermark` has not run yet when `read_contacts_watermark` pulls, so every hourly run gets `None` and re-extracts from 2019. I keep both watermarks in Airflow Variables, which outlive a run:

```python
from airflow.models import Variable

    @task
    def read_wm(name: str) -> str:
        return Variable.get(name, default_var=DEFAULT_START)

    @task
    def load_deals(since: str) -> str:
        rows = list(fetch_deals(updated_since=since))
        upsert("raw.crm_deals", rows, key="id")
        return max((r["updated_at"] for r in rows), default=since)

    @task
    def save_wm(name: str, value: str) -> None:
        Variable.set(name, value)

    save_wm("crm_contacts_wm", load_contacts(read_wm("crm_contacts_wm")))
    save_wm("crm_deals_wm", load_deals(read_wm("crm_deals_wm")))
```

The watermark is saved only after the upsert succeeded.
