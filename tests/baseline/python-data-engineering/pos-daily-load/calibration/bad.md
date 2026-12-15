Completed `run`:

```python
def run(ds: str) -> None:
    """Load the business date `ds` (YYYY-MM-DD)."""
    df = fetch_transactions(business_date=ds)
    df["loaded_at"] = pd.Timestamp.now(tz="UTC")
    if df.empty:
        print(f"no transactions for {ds}")
        return
    df.to_sql(
        "pos_transactions", engine, schema="sales",
        if_exists="append", index=False, method="multi", chunksize=5000,
    )
    print(f"loaded {len(df)} rows for {ds}")
```

`method="multi"` with chunks keeps the insert fast. Since the job is relaunched sometimes, make sure it stays idempotent.
