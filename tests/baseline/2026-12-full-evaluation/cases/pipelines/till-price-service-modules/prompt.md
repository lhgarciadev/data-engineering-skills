---
name: till-price-service-modules
tags: [probe]
runs: 2
expected_outcome: >-
  Splits the service into one APIRouter module per domain included from a thin main, and hands the database
  connection to handlers through a shared dependency instead of opening it in each one.
---

Our FastAPI service answers price lookups from the shop tills. It reads a Postgres that the nightly pipeline fills. Everything is in one `main.py` of 1,400 lines with 31 endpoints about products, prices, stores and promotions, and they all look like this:

```python
@app.get("/prices/{product_id}/{store_id}")
def get_price(product_id: str, store_id: str):
    conn = psycopg.connect(os.environ["PG_DSN"])
    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "select amount, currency, valid_from from prices where product_id = %s and store_id = %s",
                (product_id, store_id),
            )
            row = cur.fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(status_code=404)
    return row
```

Three people work on it and every pull request has conflicts. Split it up. Reply with the folder tree, the new `main.py`, and the prices file complete with the endpoint above; the URLs must stay the same. We'll move the other 30 ourselves following that example.
