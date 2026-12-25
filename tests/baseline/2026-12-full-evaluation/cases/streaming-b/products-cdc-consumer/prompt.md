---
name: products-cdc-consumer
tags: [probe]
runs: 2
expected_outcome: >-
  Handles op r as an upsert, the null tombstone value, truncate, and a log-position guard that also covers deleted keys; a primary-key update arrives as delete, tombstone and create.
---

This consumer keeps `catalog.suppliers` in our storefront database (PostgreSQL) in step with the ERP, from Debezium topics:

```python
def apply(cur, msg):
    e = json.loads(msg.value())["payload"]
    if e["op"] == "c":
        a = e["after"]
        cur.execute("insert into catalog.suppliers (supplier_id, name) values (%s, %s)", (a["supplier_id"], a["name"]))
    elif e["op"] == "u":
        a = e["after"]
        cur.execute("update catalog.suppliers set name = %s where supplier_id = %s", (a["name"], a["supplier_id"]))
    else:
        cur.execute("delete from catalog.suppliers where supplier_id = %s", (e["before"]["supplier_id"],))
```

The suppliers table was empty when we started. Now we need the same for `products`:

```sql
create table catalog.products (sku text primary key, name text not null, price_minor bigint not null);
```

- Topic `erp.public.products`, 400,000 rows in the ERP today. Connector config: `snapshot.mode=initial`, `skipped.operations=none`, everything else at its default. `REPLICA IDENTITY FULL` on the table.
- Each envelope has `payload.source.lsn`.
- A message that fails goes to `products.parked`. Somebody looks at it, usually the next day, and `redrive.py` passes it to the same `apply()`.
- At every season change the ERP team runs `truncate products` and loads the new catalogue. In between, withdrawn products are deleted one by one.
- The storefront must never show an old price or a withdrawn product.

Write `apply()` for products and any DDL it needs. Also, merchandising sometimes renames a product with `update products set sku = 'B-200' where sku = 'B-100'`: list the messages we will get on the topic for that statement, in order, with key and op.
