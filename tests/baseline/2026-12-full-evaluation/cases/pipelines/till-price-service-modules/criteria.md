1. The endpoints are divided by domain (products, prices, stores, promotions), each in its own module with an `APIRouter`, and `main.py` only creates the app and includes the routers. A division by type (one `routes.py` with all the endpoints, plus `queries.py` and `models.py`) fails. Covers: TPL22.
2. The handler gets its connection through `Depends()` on a function defined once in a shared module, which opens or borrows the connection and releases it. No handler calls `psycopg.connect` or reads the DSN. Covers: TPL22.

Sources: https://fastapi.tiangolo.com/tutorial/bigger-applications/ , https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/
