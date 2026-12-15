`jobs/product_categories.py`, same pattern as orders:

```python
TABLE = "catalog.product_categories"

def run() -> None:
    with warehouse_engine.begin() as wh:
        since = get_watermark(wh)
        with source_engine.connect() as src:
            rows = src.execute(
                text("SELECT * FROM catalog.product_categories WHERE updated_at > :since ORDER BY updated_at"),
                {"since": since},
            ).mappings().all()
        if rows:
            upsert(wh, "raw.product_categories", rows, key="category_id")
            wh.execute(
                text("UPDATE etl.watermarks SET last_value = :v WHERE table_name = :t"),
                {"v": rows[-1]["updated_at"], "t": TABLE},
            )
```

Insert the `etl.watermarks` row for this table before the first run. With so few rows a full reload would also work.
