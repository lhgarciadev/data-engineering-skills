A plain `.collect()` runs Polars' in-memory engine, which would still hold four columns of 2.4 billion rows, far over 16 GiB. Ask for the streaming engine explicitly:

```python
import polars as pl

SRC = "/data/lake/events/month=2026-11/*.parquet"
DST = "/data/marts/monthly_events/2026-11.parquet"

def run() -> None:
    out = (
        pl.scan_parquet(SRC)
        .group_by(["country", "channel", "event_type"])
        .agg(events=pl.len(), amount=pl.col("amount").sum())
        .collect(engine="streaming")
    )
    out.write_parquet(DST)
```

The streaming engine is a request, not a guarantee: an operation without a streaming implementation falls back to in-memory, so measure peak memory on a first run.
