Careful: dlt finds its state by pipeline name, destination and dataset. Under `sales_crm_ingest` / `raw_crm` the next run finds no state, acts as a first run and re-extracts all 38M contacts from 2016 into the new, empty schema. Seeding the cursor would leave `raw_crm` without history, so budget the re-extraction: about 380,000 requests, roughly 11 hours at 10 req/s. Fail loudly when state is missing, so it only happens on purpose:

```python
def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="sales_crm_ingest",
        destination="postgres",
        dataset_name="raw_crm",
    )
    pipeline.sync_destination()
    if not pipeline.state.get("sources") and os.environ.get("ALLOW_FIRST_LOAD") != "1":
        raise RuntimeError("no incremental state found; set ALLOW_FIRST_LOAD=1 for a first load")
    print(pipeline.run(contacts()))
```

Deploy notes: run once with `ALLOW_FIRST_LOAD=1` off-hours; `crm_prod` keeps serving dashboards meanwhile. Repoint dashboards only after `raw_crm` has caught up, then drop `crm_prod`.
