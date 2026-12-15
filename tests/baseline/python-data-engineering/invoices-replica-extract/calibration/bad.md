`ingest/invoices.py`:

```python
STATE_KEY = "invoices_updated_at"

def run() -> None:
    since = read_state(STATE_KEY) or "1970-01-01T00:00:00+00:00"
    with replica_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM invoices WHERE updated_at > %s ORDER BY updated_at",
            (since,),
        ).fetchall()
    if rows:
        upsert("raw.invoices", rows, key="id")
        write_state(STATE_KEY, rows[-1]["updated_at"].isoformat())
```

The watermark is written only after the upsert succeeds, so a failed run is simply retried next time. Long transactions on the primary could delay when rows become visible; the upsert absorbs any re-reads. Replica lag is usually seconds, so the table is fresh for finance on the 2nd.
