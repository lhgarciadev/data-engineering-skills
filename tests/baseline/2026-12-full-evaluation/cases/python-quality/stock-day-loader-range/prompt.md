---
name: stock-day-loader-range
tags: [probe]
runs: 2
expected_outcome: >-
  The connection helper always closes and rolls back, reloading a day replaces it, rows do not leak from one day to the next through the default list, rejected records are kept with their error, and the client and connection are passed in with settings from the environment.
---

We need to load ranges of days with this module, and the supplier often corrects past days, so we will rerun ranges regularly.

```python
from contextlib import contextmanager

import psycopg

from suppliers.stock_api import StockClient


@contextmanager
def warehouse():
    conn = psycopg.connect("postgresql://etl:etl_pw@wh01.internal/dw")
    yield conn
    conn.commit()
    conn.close()


def load_day(day, rows=[]):
    client = StockClient("https://stock.example.com", key="sk_live_51x")
    for rec in client.stock(day):
        try:
            rows.append((day, rec["sku"], int(rec["qty"])))
        except Exception:
            pass
    with warehouse() as conn:
        conn.cursor().executemany(
            "INSERT INTO raw.stock_daily (day, sku, qty) VALUES (%s, %s, %s)", rows
        )
    return len(rows)
```

`raw.stock_daily (day date, sku text, qty integer)` has no constraints. The planners compare it with their own spreadsheet, SKU by SKU.

Add `load_range(start, end)` that calls `load_day` for each day and returns the total, and a pytest test for `load_day` that runs on a laptop without the supplier or the database. Change what you need in the module to make that work. Reply with the module and the test file.
