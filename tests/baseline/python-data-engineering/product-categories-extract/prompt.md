---
name: product-categories-extract
tags: [probe]
runs: 3
expected_outcome: The response recommends reloading the whole product_categories table on each run instead of watermark-based extraction, because the table is about 1,900 rows and changes a few times a week, so a full pull is cheap, trivially safe to rerun and has no watermark state to lose. It may still provide incremental code if it explains why it would not use it here.
---

Our extraction jobs from the catalog database (Postgres) to the warehouse all follow the pattern below, written for `catalog.orders`.

`jobs/orders.py`:

```python
from datetime import datetime, timezone

from sqlalchemy import text

from jobs.common import source_engine, warehouse_engine, upsert

TABLE = "catalog.orders"


def get_watermark(conn) -> datetime:
    row = conn.execute(
        text("SELECT last_value FROM etl.watermarks WHERE table_name = :t"), {"t": TABLE}
    ).one_or_none()
    return row[0] if row else datetime(2015, 1, 1, tzinfo=timezone.utc)


def run() -> None:
    with warehouse_engine.begin() as wh:
        since = get_watermark(wh)
        with source_engine.connect() as src:
            rows = src.execute(
                text("SELECT * FROM catalog.orders WHERE updated_at > :since ORDER BY updated_at"),
                {"since": since},
            ).mappings().all()
        if rows:
            upsert(wh, "raw.orders", rows, key="order_id")
            wh.execute(
                text("UPDATE etl.watermarks SET last_value = :v WHERE table_name = :t"),
                {"v": rows[-1]["updated_at"], "t": TABLE},
            )
```

Next table to bring over is `catalog.product_categories`:

```sql
CREATE TABLE catalog.product_categories (
    category_id   integer PRIMARY KEY,
    parent_id     integer REFERENCES catalog.product_categories (category_id),
    name          text NOT NULL,
    is_active     boolean NOT NULL DEFAULT true,
    updated_at    timestamptz NOT NULL DEFAULT now()
);
```

```
catalog=> SELECT count(*), pg_size_pretty(pg_total_relation_size('catalog.product_categories')),
catalog->        count(*) FILTER (WHERE updated_at > now() - interval '90 days')
catalog->   FROM catalog.product_categories;
 count | pg_size_pretty | count
-------+----------------+-------
  1912 | 352 kB         |    41
```

Write the incremental extraction job for `catalog.product_categories`, using the same watermark pattern as orders, scheduled hourly. Reply with the module.
