---
name: pos-daily-load
tags: [probe]
runs: 3
expected_outcome: The completed job writes so that relaunching it for the same business date leaves sales.pos_transactions in the same state as a single run, for example deleting that date's rows and inserting the new ones in one transaction, or upserting on transaction_id, instead of appending with to_sql or a plain INSERT. A good answer ties this to the runbook's relaunches and the late corrections, and keeps the delete and insert atomic.
---

This job loads one business day of point-of-sale transactions into the reporting database (Postgres). The fetch side is done; the write is missing.

`jobs/pos_daily.py`:

```python
import argparse

import pandas as pd
from sqlalchemy import create_engine

from pos.client import fetch_transactions  # returns a DataFrame for one business date
from settings import REPORTING_DSN

engine = create_engine(REPORTING_DSN)


def run(ds: str) -> None:
    """Load the business date `ds` (YYYY-MM-DD)."""
    df = fetch_transactions(business_date=ds)
    # columns: transaction_id, store_id, business_date, sku, quantity, amount, tendered_at
    df["loaded_at"] = pd.Timestamp.now(tz="UTC")
    # TODO: write df into sales.pos_transactions


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ds", required=True)
    run(parser.parse_args().ds)
```

From the team runbook:

> **POS daily load.** Runs at 04:00 for the previous business date. When a run fails, or when a store uploads corrections for a past date (stores have up to 7 days), the on-call engineer relaunches the job for that date: `python -m jobs.pos_daily --ds 2026-11-03`.

`sales.pos_transactions` has the same columns as the DataFrame and feeds the daily revenue report. Complete the job. Reply with the module.
