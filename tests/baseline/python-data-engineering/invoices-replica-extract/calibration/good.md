Watch the month-end job: it inserts 40,000 invoices in one transaction of about two hours (40,000 x 180 ms), and the trigger sets `updated_at = now()`, the transaction's start time. Those rows become visible two hours later with an `updated_at` older than watermarks recorded meanwhile, so `updated_at > watermark` would miss all of them. I re-read a 3-hour lookback, which covers that transaction, and rely on the upsert to absorb the overlap:

```python
STATE_KEY = "invoices_updated_at"
LOOKBACK = timedelta(hours=3)

def run() -> None:
    wm = datetime.fromisoformat(read_state(STATE_KEY) or "1970-01-01T00:00:00+00:00")
    with replica_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM invoices WHERE updated_at > %s ORDER BY updated_at",
            (wm - LOOKBACK,),
        ).fetchall()
    if rows:
        upsert("raw.invoices", rows, key="id")
        write_state(STATE_KEY, rows[-1]["updated_at"].isoformat())
```

If the job grows, switch to logical replication, which is ordered by commit.
