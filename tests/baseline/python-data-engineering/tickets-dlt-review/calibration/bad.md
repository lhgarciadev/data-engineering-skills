Review:

1. Page-number pagination sorted by `updated_at` can skip tickets updated while paging. Ask the API for cursor pagination if it offers one.
2. The nested `tags` list becomes a child table `tickets__tags`; tell the analysts.
3. `write_disposition="merge"` is the right choice: updated tickets are merged into `support_raw.tickets`, so it holds one row per ticket.
4. Add a log line with the load info instead of `print`.

Corrected resource header:

```python
@dlt.resource(name="tickets", write_disposition="merge")
def tickets(
    updated_at=dlt.sources.incremental("updated_at", initial_value="2024-01-01T00:00:00Z"),
):
```

The rest of the module is fine as written.
