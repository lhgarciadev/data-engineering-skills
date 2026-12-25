Same structure as suppliers, with the extra column. No DDL is needed beyond the table you already have:

```python
def apply(cur, msg):
    e = json.loads(msg.value())["payload"]
    if e["op"] == "c":
        a = e["after"]
        cur.execute(
            "insert into catalog.products (sku, name, price_minor) values (%s, %s, %s) "
            "on conflict (sku) do nothing",
            (a["sku"], a["name"], a["price_minor"]),
        )
    elif e["op"] == "u":
        a = e["after"]
        cur.execute(
            "update catalog.products set name = %s, price_minor = %s where sku = %s",
            (a["name"], a["price_minor"], a["sku"]),
        )
    else:
        cur.execute("delete from catalog.products where sku = %s", (e["before"]["sku"],))
```

`on conflict do nothing` makes it safe to receive the same create twice, and updates and deletes can be repeated without harm, so `redrive.py` can pass parked messages at any time.

For the rename you will get one message:

| order | key | op | content |
|---|---|---|---|
| 1 | B-200 | u | `before.sku = B-100`, `after.sku = B-200` |

The `before` image is complete because the table has `REPLICA IDENTITY FULL`. If you want the old sku to disappear from the storefront, add `where sku = before.sku` to the update for this case.
