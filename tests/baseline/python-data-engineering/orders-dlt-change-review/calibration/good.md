Review: request changes.

The lag fixes the late orders but creates duplicates. With a lag, dlt turns off its incremental deduplication (it leaves the window to the destination), and this resource uses `write_disposition="append"`. So every 15-minute run loads the last hour of orders again, about four copies of each order, and finance's daily revenue inflates. `primary_key="id"` alone does not help on append.

Fix: deduplicate at the destination.

```python
@dlt.resource(name="orders", primary_key="id", write_disposition="merge")
```

With merge on `id`, the re-read hour updates rows instead of adding them. Then clean the duplicates already loaded.
