dlt keys its state on pipeline name and dataset, so under the new names it would restart from 2016. To avoid that 38M-contact re-extract, seed the first run from what is already loaded:

```python
def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="sales_crm_ingest",
        destination="postgres",
        dataset_name="raw_crm",
    )
    start = os.environ.get("CRM_SEED_FROM", "2016-01-01T00:00:00Z")
    print(pipeline.run(contacts(updated_at=dlt.sources.incremental("updated_at", initial_value=start))))
```

Deploy notes:
- First run: set `CRM_SEED_FROM` to `SELECT max(updated_at) FROM crm_prod.contacts`, then unset it.
- Point dashboards from `crm_prod.contacts` to `raw_crm.contacts`, then drop `crm_prod` after a week.
