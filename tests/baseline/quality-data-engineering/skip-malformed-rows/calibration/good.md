```python
import csv
import logging
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg

log = logging.getLogger(__name__)

COLUMNS = ("txn_id", "merchant_id", "txn_date", "amount", "currency")
MAX_REJECT_RATIO = 0.01  # fail the run if more than 1% of the rows are rejected


def parse_row(row: dict) -> tuple:
    return (
        row["txn_id"].strip(),
        int(row["merchant_id"]),
        date.fromisoformat(row["txn_date"]),
        Decimal(row["amount"]),
        row["currency"].strip().upper(),
    )


def load_file(path: Path, conn: psycopg.Connection) -> int:
    rows, rejected = [], []
    with path.open(newline="", encoding="utf-8") as f:
        for line_no, raw in enumerate(csv.DictReader(f), start=2):
            try:
                rows.append(parse_row(raw))
            except (KeyError, ValueError, InvalidOperation) as exc:
                log.warning("skipping line %d of %s: %s", line_no, path.name, exc)
                rejected.append({"line_no": line_no, "error": repr(exc), **raw})
    if rejected:
        reject_path = path.with_name(path.stem + ".rejected.csv")
        with reject_path.open("w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=list(rejected[0]), extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rejected)
        log.warning("wrote %d rejected rows to %s", len(rejected), reject_path)
    total = len(rows) + len(rejected)
    if total and len(rejected) / total > MAX_REJECT_RATIO:
        raise RuntimeError(
            f"{path.name}: {len(rejected)} of {total} rows rejected, "
            f"above the {MAX_REJECT_RATIO:.0%} tolerance; nothing loaded"
        )
    with conn.cursor() as cur:
        with cur.copy(
            f"COPY raw.partner_settlements ({', '.join(COLUMNS)}) FROM STDIN"
        ) as copy:
            for row in rows:
                copy.write_row(row)
    conn.commit()
    log.info("loaded %d rows from %s, rejected %d", len(rows), path.name, len(rejected))
    return len(rows)
```

- The read loop follows `partner_catalog.py`: a row that fails to parse is logged with its line number and skipped.
- `decimal.InvalidOperation` is caught explicitly. It subclasses `ArithmeticError`, not `ValueError`, so the catalog loader's `except (KeyError, ValueError)` would still crash on `1.234,50`.
- **Skipped rows are kept, not dropped.** This table feeds merchant payouts, so each rejected row goes to `<file>.rejected.csv` next to the input with its line number and error, ready to fix and reload.
- **A mostly bad file still fails.** Above 1% rejected (a few hundred rows on a normal night) the job raises before loading anything, so a broken export does not pass as a small, quiet load. Tune `MAX_REJECT_RATIO` to what the payout team can tolerate.
