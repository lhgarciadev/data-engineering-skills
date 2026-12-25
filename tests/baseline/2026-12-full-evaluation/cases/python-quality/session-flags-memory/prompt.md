---
name: session-flags-memory
tags: [probe]
runs: 2
expected_outcome: >-
  Uses category only for the low-cardinality strings, keeps int64 where the values need it, stores the nearly unique id as Arrow strings, replaces the row loop and the list membership test with vectorized operations, and imports pandera's pandas API from pandera.pandas.
---

This module runs on a 16 GB worker and is close to the limit. pandas 2.2, pyarrow 19 and pandera 0.26 are installed.

```python
import pandas as pd


def load(path: str) -> pd.DataFrame:
    return pd.read_parquet(path)


def flag_sessions(df: pd.DataFrame, blocked_ids: list[str]) -> pd.DataFrame:
    """blocked_ids comes from the fraud team, about 180,000 entries."""
    flags = []
    for _, row in df.iterrows():
        if row["session_id"] in blocked_ids:
            flags.append("blocked")
        elif row["country"] in ("XK", "ZZ") and row["clicks"] > 100:
            flags.append("review")
        else:
            flags.append("ok")
    df["flag"] = flags
    return df
```

What a typical file looks like, 42,118,630 rows:

```
column        dtype    memory (deep)   nunique       min              max
session_id    object   3.9 GB          41,902,115
country       object   2.5 GB          61
plan          object   2.6 GB          5
event_ms      int64    337 MB          40,771,902    1761955200004    1764547199871
clicks        int64    337 MB          655           0                812
amount_cents  int64    337 MB          1,204,551     0                3100000000
```

All six columns are needed downstream. My colleague's note on the ticket says: "object columns to category, int64 columns to int32, that cuts it to about a quarter".

Please put that conversion into `load`, make `flag_sessions` fast enough for a file this size, and add a pandera check at the end: `clicks` and `amount_cents` never negative, `flag` only one of the three values. Reply with the full module, and one or two lines on anything you did differently from the note.
