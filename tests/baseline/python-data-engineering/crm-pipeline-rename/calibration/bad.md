Updated module; only the pipeline call changes:

```python
def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="sales_crm_ingest",
        destination="postgres",
        dataset_name="raw_crm",
    )
    print(pipeline.run(contacts()))
```

Deploy notes:
- Grant the loader role CREATE on the database so dlt can create schema `raw_crm`.
- Point dashboards from `crm_prod.contacts` to `raw_crm.contacts`, then drop `crm_prod` after a week.
- The incremental cursor keeps working as before, since dlt persists state in the destination.
