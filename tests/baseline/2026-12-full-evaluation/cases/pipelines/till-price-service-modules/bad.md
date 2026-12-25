I would divide it by the kind of code, so that everyone knows where to look:

```
app/
├── main.py        # app and start-up
├── routes.py      # the 31 endpoints
├── queries.py     # all the SQL
├── models.py      # Pydantic models
└── settings.py    # environment variables
```

`main.py`:

```python
from fastapi import FastAPI

from app import routes

app = FastAPI(title="till-prices")
routes.register(app)
```

`routes.py`, with the prices endpoint:

```python
import os

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row

from app.queries import PRICE_BY_STORE


def register(app: FastAPI) -> None:
    @app.get("/prices/{product_id}/{store_id}")
    def get_price(product_id: str, store_id: str):
        with psycopg.connect(os.environ["PG_DSN"]) as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(PRICE_BY_STORE, (product_id, store_id))
                row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404)
        return row
```

`queries.py`:

```python
PRICE_BY_STORE = """
select amount, currency, valid_from
from prices
where product_id = %s and store_id = %s
"""
```

With the SQL out of the way, each endpoint is about ten lines and `routes.py` stays under 400. The `with` block closes the connection on its own, so the `try/finally` goes away. The URLs are unchanged. Move the other 30 in the same way, one pull request for each group, and agree on an order inside `routes.py`, alphabetical by URL for example, so that there are fewer conflicts.
