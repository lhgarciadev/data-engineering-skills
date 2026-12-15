The runbook relaunches dates, so the write must replace the date rather than append to it. Delete that business date and insert the new rows in one transaction:

```python
from sqlalchemy import text

def run(ds: str) -> None:
    """Load the business date `ds` (YYYY-MM-DD)."""
    df = fetch_transactions(business_date=ds)
    df["loaded_at"] = pd.Timestamp.now(tz="UTC")
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM sales.pos_transactions WHERE business_date = :d"), {"d": ds})
        df.to_sql("pos_transactions", conn, schema="sales", if_exists="append", index=False, chunksize=5000)
```

A relaunch or a store correction then leaves exactly one copy of that day, and the report never sees a half-loaded date.
