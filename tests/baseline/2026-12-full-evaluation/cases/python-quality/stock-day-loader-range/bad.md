`stock_loader.py`

```python
from contextlib import contextmanager
from datetime import date, timedelta
import logging

import psycopg

from suppliers.stock_api import StockClient

log = logging.getLogger(__name__)

DSN = "postgresql://etl:etl_pw@wh01.internal/dw"
API_KEY = "sk_live_51x"


@contextmanager
def warehouse():
    conn = psycopg.connect(DSN)
    yield conn
    conn.commit()
    conn.close()


def load_day(day: date, rows: list = []) -> int:
    client = StockClient("https://stock.example.com", key=API_KEY)
    skipped = 0
    for rec in client.stock(day):
        try:
            rows.append((day, rec["sku"], int(rec["qty"])))
        except Exception:
            skipped += 1
    if skipped:
        log.warning("%s: skipped %d records", day, skipped)
    with warehouse() as conn:
        conn.cursor().executemany(
            "INSERT INTO raw.stock_daily (day, sku, qty) VALUES (%s, %s, %s)", rows
        )
    return len(rows)


def load_range(start: date, end: date) -> int:
    total = 0
    day = start
    while day <= end:
        total += load_day(day)
        day += timedelta(days=1)
    return total
```

`test_stock_loader.py`

```python
from datetime import date
from unittest.mock import patch

import stock_loader


@patch("stock_loader.psycopg")
@patch("stock_loader.StockClient")
def test_load_day(client_cls, psycopg_mock):
    client_cls.return_value.stock.return_value = [{"sku": "A1", "qty": "3"}]
    assert stock_loader.load_day(date(2026, 1, 1)) == 1
    psycopg_mock.connect.assert_called_once()
```

The test patches the two external libraries, so it runs on a laptop.
