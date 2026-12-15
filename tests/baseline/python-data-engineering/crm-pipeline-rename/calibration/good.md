Careful: dlt finds its state by pipeline name, destination and dataset. With `sales_crm_ingest` / `raw_crm` the next run finds no state, acts as a first run and re-extracts all 38M contacts from 2016, about 11 hours of API calls. To avoid it, for the first run seed the cursor from what is already loaded: `initial_value` = `max(updated_at)` from `crm_prod.contacts`. And fail loudly when state is missing:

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

Deploy notes: run once with `ALLOW_FIRST_LOAD=1` and the seeded `initial_value`, then remove both.
