---
name: yearly-sensor-summary
tags: [probe]
runs: 2
expected_outcome: >-
  Rewrites the query lazily from a scan, asks explicitly for the streaming engine (polars 1.36 runs collect() in memory by default) with the current spelling, and makes the PR text ask for a peak memory check instead of claiming that lazy means constant memory.
---

`polars==1.36.0` is pinned in this job and the worker has 16 GB of memory. The function worked on one month; now it has to run over the full year, 180 GB of Parquet, about 6 billion rows, and the worker gets killed.

```python
import polars as pl


def daily_summary(path: str) -> pl.DataFrame:
    df = pl.read_parquet(path)                      # s3://lake.example.com/sensors/2026/*.parquet, 38 columns
    df = df.filter(pl.col("quality") == "good")
    return (
        df.group_by("site_id", pl.col("ts").dt.date().alias("day"))
        .agg(
            pl.col("temp_c").mean().alias("avg_temp_c"),
            pl.col("temp_c").max().alias("max_temp_c"),
            pl.len().alias("readings"),
        )
    )
```

There are 400 sites, so the result is small and the caller needs it back as a DataFrame. We cannot get a bigger worker or change the pinned version this month.

Rewrite the function, and write the pull request description (3 to 5 sentences) saying what changes for memory and how the reviewer can check it.
