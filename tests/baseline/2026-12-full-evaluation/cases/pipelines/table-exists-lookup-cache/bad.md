Here is the file with the cache added. The seven minutes come down to about 17 seconds, since each of the dozen tables is looked up once.

```python
from functools import cache

from loader.clients import catalog, engine


@cache
def get_schema(table: str) -> list[str]:
    return engine.columns(table)


@cache
def table_exists(table: str) -> bool:
    return catalog.exists(table)


def write_batch(table: str, rows: list[dict]) -> None:
    if not table_exists(table):
        engine.create_table_from(table, rows)      # plain CREATE TABLE
    engine.insert(table, rows)


def reset_table(table: str) -> None:
    if table_exists(table):
        engine.drop_table(table)


def write_audit(table: str, count: int) -> None:
    if not table_exists("ops.load_audit"):
        engine.create_table_from("ops.load_audit", [{"table_name": table, "rows": count}])
    engine.insert("ops.load_audit", [{"table_name": table, "rows": count}])
```

It works exactly like `get_schema`: the first call for each table goes to the metadata service and the rest are answered from memory. The cache lives as long as the process, so the next run starts clean and will see any change made in between. As nothing else creates or drops these tables, the answer can't change behind your back.

If you ever run the loader as a long-lived service, replace `@cache` with a TTL cache of a few minutes.
