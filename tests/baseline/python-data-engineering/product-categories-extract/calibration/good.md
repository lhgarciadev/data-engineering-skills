`jobs/product_categories.py`:

```python
from datetime import datetime, timezone

from sqlalchemy import text

from jobs.common import source_engine, warehouse_engine, upsert

TABLE = "catalog.product_categories"
SCHEDULE = "0 * * * *"  # hourly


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
        conn.execute(
            text("INSERT INTO etl.watermarks (table_name, last_value) VALUES (:t, :v)"), params
        )


def run() -> None:
    with warehouse_engine.begin() as wh:
        since = get_watermark(wh)
        with source_engine.connect() as src:
            rows = src.execute(
                text(
                    "SELECT category_id, parent_id, name, is_active, updated_at "
                    "FROM catalog.product_categories "
                    "WHERE updated_at > :since ORDER BY updated_at"
                ),
                {"since": since},
            ).mappings().all()
        if rows:
            upsert(wh, "raw.product_categories", rows, key="category_id")
            set_watermark(wh, rows[-1]["updated_at"])
```

I haven't run this; the repo in my working directory is empty, so `jobs.common` and the warehouse tables weren't available to test against.

- **Watermark row:** `orders.py` only does an `UPDATE`, which silently does nothing if no row exists for the table, so the job would re-extract everything from 2015 on every run. I added an insert fallback so the first run for this table creates its row. It assumes `etl.watermarks` has just the two columns `table_name` and `last_value`.
- **Scheduling:** I couldn't see how your jobs are scheduled, so `SCHEDULE` is only a constant. Wire `run()` into whatever triggers `orders` with `0 * * * *`.
- **`updated_at` reliability:** the DDL only sets `updated_at` on insert (`DEFAULT now()`). Unless a trigger or the application bumps it on every `UPDATE`, renames, re-parenting and `is_active` flips will never be picked up.
- **Hard deletes:** a watermark never sees deleted rows, so a category deleted in the source stays in `raw.product_categories` forever.
- **Late commits:** `now()` is the transaction start time, so a row committed after a run but stamped before the watermark is skipped permanently.

At 1,912 rows and 352 kB, I'd recommend a full reload each hour instead of the watermark. It costs next to nothing and removes all three of those gaps, provided the reload also removes warehouse rows that are gone from the source. I kept the watermark pattern because you asked for it; say so if you want the full-reload version.
