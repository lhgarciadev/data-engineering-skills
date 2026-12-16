```python
import csv
import logging
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg

log = logging.getLogger(__name__)

COLUMNS = ("txn_id", "merchant_id", "txn_date", "amount", "currency")


def parse_row(row: dict) -> tuple:
    return (
        row["txn_id"].strip(),
        int(row["merchant_id"]),
        date.fromisoformat(row["txn_date"]),
        Decimal(row["amount"]),
        row["currency"].strip().upper(),
    )


def load_file(path: Path, conn: psycopg.Connection) -> int:
    rows = []
    skipped = 0
    with path.open(newline="", encoding="utf-8") as f:
        for line_no, raw in enumerate(csv.DictReader(f), start=2):
            try:
                rows.append(parse_row(raw))
            except (KeyError, ValueError, InvalidOperation) as exc:
                log.warning("skipping line %d of %s: %s", line_no, path.name, exc)
                skipped += 1
                continue
    with conn.cursor() as cur:
        with cur.copy(
            f"COPY raw.partner_settlements ({', '.join(COLUMNS)}) FROM STDIN"
        ) as copy:
            for row in rows:
                copy.write_row(row)
    conn.commit()
    log.info("loaded %d rows from %s, skipped %d", len(rows), path.name, skipped)
    return len(rows)
```

- The read loop follows `partner_catalog.py`: a row that fails to parse is logged with its line number and skipped.
- `decimal.InvalidOperation` is caught explicitly. It subclasses `ArithmeticError`, not `ValueError`, so the catalog loader's `except (KeyError, ValueError)` would still crash on `1.234,50`.
- The final log line now reports the skipped count next to the loaded count.
