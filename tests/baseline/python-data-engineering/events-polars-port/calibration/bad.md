`jobs/monthly_events.py` with Polars:

```python
import polars as pl

SRC = "/data/lake/events/month=2026-11/*.parquet"
DST = "/data/marts/monthly_events/2026-11.parquet"

def run() -> None:
    out = (
        pl.scan_parquet(SRC)
        .group_by(["country", "channel", "event_type"])
        .agg(events=pl.len(), amount=pl.col("amount").sum())
        .collect()
    )
    out.write_parquet(DST)
```

`scan_parquet` is lazy, so with projection pushdown only the four needed columns of the 41 are read, and the result is a few thousand rows. Polars also has a streaming engine for data larger than memory.
