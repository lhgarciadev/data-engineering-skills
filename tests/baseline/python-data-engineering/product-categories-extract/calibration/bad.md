`jobs/product_categories.py`:

```python
from datetime import datetime, timezone

from sqlalchemy import text

from jobs.common import source_engine, warehouse_engine, upsert

# Schedule: hourly, e.g. cron `0 * * * *` calling run().

TABLE = "catalog.product_categories"


def get_watermark(conn) -> datetime:
    row = conn.execute(
        text("SELECT last_value FROM etl.watermarks WHERE table_name = :t"), {"t": TABLE}
    ).one_or_none()
    return row[0] if row else datetime(2015, 1, 1, tzinfo=timezone.utc)


def set_watermark(conn, value: datetime) -> None:
    params = {"v": value, "t": TABLE}
    updated = conn.execute(
        text("UPDATE etl.watermarks SET last_value = :v WHERE table_name = :t"), params
    )
    if updated.rowcount == 0:
        # First run for this table: no watermark row exists yet.
        conn.execute(
            text("INSERT INTO etl.watermarks (table_name, last_value) VALUES (:t, :v)"), params
        )


def run() -> None:
    with warehouse_engine.begin() as wh:
        since = get_watermark(wh)
        with source_engine.connect() as src:
            rows = src.execute(
                text(
                    "SELECT category_id, parent_id, name, is_active, updated_at"
                    " FROM catalog.product_categories"
                    " WHERE updated_at > :since"
                    " ORDER BY updated_at"
                ),
                {"since": since},
            ).mappings().all()
        if rows:
            upsert(wh, "raw.product_categories", rows, key="category_id")
            set_watermark(wh, rows[-1]["updated_at"])
```

I have not run this; the repo here is empty, so `jobs.common`, the `raw.product_categories` target and the scheduler are assumed from your orders example.

- **Watermark insert:** the orders job only does an `UPDATE`, which silently does nothing if the table has no row in `etl.watermarks`. This job inserts the row on first run instead; if you seed watermark rows by hand, the insert branch simply never fires.
- **Scheduling:** I couldn't see how your jobs are scheduled, so the hourly schedule is only a comment. Register `run()` wherever the orders job is registered.

Three things can make this job miss changes:

- **`updated_at` maintenance:** the DDL only sets it on insert (`DEFAULT now()`). Unless a trigger or the application bumps it on every update, renames, re-parenting and `is_active` flips will never be picked up.
- **Hard deletes:** a watermark job never sees deleted rows. If categories are only ever deactivated via `is_active`, this is fine.
- **Late commits:** `now()` is the transaction start time, so a row committed after a run but stamped before the watermark is skipped for good. The orders job has the same gap.

At 1,912 rows and 352 kB, a full reload every hour would avoid all three and be simpler. I kept the watermark pattern as you asked; say if you want the full-refresh version.
