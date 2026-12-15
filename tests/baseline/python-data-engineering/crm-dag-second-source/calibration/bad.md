Updated DAG, with deals mirroring contacts:

```python
    @task
    def read_deals_watermark(**context) -> str:
        wm = context["ti"].xcom_pull(task_ids="save_deals_watermark", key="deals_wm")
        return wm or DEFAULT_START

    @task
    def load_deals(since: str) -> str:
        rows = list(fetch_deals(updated_since=since))
        upsert("raw.crm_deals", rows, key="id")
        return max((r["updated_at"] for r in rows), default=since)

    @task
    def save_deals_watermark(new_wm: str, **context) -> None:
        context["ti"].xcom_push(key="deals_wm", value=new_wm)

    save_contacts_watermark(load_contacts(read_contacts_watermark()))
    save_deals_watermark(load_deals(read_deals_watermark()))
```

Add `fetch_deals` to the import. The two chains run in parallel. Later you could move watermarks into Airflow Variables so they are easier to inspect in the UI.
