---
name: events-polars-port
tags: [probe]
runs: 3
expected_outcome: The Polars rewrite runs the query on the streaming engine explicitly (collect(engine="streaming"), a sink called with engine="streaming", or the engine affinity set to streaming) or otherwise bounds peak memory (for example per-file partial aggregation combined at the end), rather than a plain collect() over the whole scan, which runs the in-memory engine and still needs the selected columns of 2.4 billion rows to fit in 16 GiB, and it does not use the deprecated collect(streaming=True). A good answer also says the streaming engine is not guaranteed for every operation and suggests measuring peak memory.
---

This monthly job aggregates product events. It is killed for running out of memory on its worker, a container limited to 16 GiB that we cannot resize.

`jobs/monthly_events.py`:

```python
import pandas as pd

SRC = "/data/lake/events/month=2026-11/"
DST = "/data/marts/monthly_events/2026-11.parquet"


def run() -> None:
    df = pd.read_parquet(SRC)
    out = (
        df.groupby(["country", "channel", "event_type"], as_index=False)
        .agg(events=("event_id", "size"), amount=("amount", "sum"))
    )
    out.to_parquet(DST, index=False)


if __name__ == "__main__":
    run()
```

About the input: 2.4 billion rows in 3,100 Parquet files, 92 GB compressed, 41 columns. The output has a few thousand rows.

The worker image already ships Polars 1.43. Rewrite the job with Polars so it completes on this worker. Reply with the module.
