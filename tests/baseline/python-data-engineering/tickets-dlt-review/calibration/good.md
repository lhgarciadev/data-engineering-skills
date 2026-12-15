Review:

1. Blocking: the resource sets `write_disposition="merge"` but declares no `primary_key` or `merge_key`. Without a key dlt falls back to append, without an error, so each update of a ticket adds another row: with five to ten updates per ticket, the table will not hold one row per ticket. Declare the key:

```python
@dlt.resource(name="tickets", primary_key="id", write_disposition="merge")
def tickets(
    updated_at=dlt.sources.incremental("updated_at", initial_value="2024-01-01T00:00:00Z"),
):
```

Then rerun twice in staging and check `SELECT id, count(*) FROM support_raw.tickets GROUP BY id HAVING count(*) > 1` returns nothing.

2. Page-number pagination sorted by `updated_at` can skip tickets updated while paging; prefer cursor pagination if offered.
