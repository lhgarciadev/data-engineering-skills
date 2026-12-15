I would not use a watermark here. The table is 1,912 rows (352 kB) with about 41 changes in 90 days, so reloading it whole every hour costs nothing, is safe to rerun, keeps no state to lose, and also drops rows deleted in the source, which `updated_at > :since` never sees. `jobs/product_categories.py`:

```python
def run() -> None:
    with source_engine.connect() as src:
        rows = src.execute(text("SELECT * FROM catalog.product_categories")).mappings().all()
    with warehouse_engine.begin() as wh:
        wh.execute(text("DELETE FROM raw.product_categories"))
        wh.execute(text("INSERT INTO raw.product_categories VALUES (:category_id, :parent_id, :name, :is_active, :updated_at)"), rows)
```

The delete and insert share one transaction, so readers never see an empty table. Keep the watermark pattern for tables like orders where a full pull is too slow.
