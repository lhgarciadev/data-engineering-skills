---
name: orders-sync-missing-rows
tags: [probe]
runs: 3
expected_outcome: >-
  The extractor re-reads an overlap longer than the source's longest write transaction (or uses a commit-order mechanism). Changing the comparison to >= only re-reads the boundary and still skips rows that commit late.
---

`sync_orders.py` copies orders from the shop's PostgreSQL to the warehouse every 5 minutes:

```python
from warehouse import upsert, get_watermark, set_watermark

QUERY = """
select order_id, status, price, updated_at
from orders
where updated_at > %(since)s
order by updated_at
"""


def sync(src):
    since = get_watermark("orders")
    rows = src.execute(QUERY, {"since": since}).fetchall()
    if not rows:
        return
    upsert("raw.orders", rows, key="order_id")
    set_watermark("orders", max(r.updated_at for r in rows))
```

A few hundred orders a day keep an old price in the warehouse. All of them were touched by the shop's repricing job, which goes through a category in one transaction (`update orders set price = ..., updated_at = now() where category_id = ...`, 5 to 10 minutes for the big ones) while customers keep ordering. I think we lose the rows that fall exactly on the watermark, so `>` should be `>=`.

Make the change and reply with the full file.
