---
name: table-exists-lookup-cache
tags: [probe]
runs: 2
expected_outcome: >-
  Speeds up the repeated lookups without keeping a stale "doesn't exist": every path that creates or drops a
  table in the run updates or clears what is remembered, instead of a plain functools.cache on table_exists.
---

A run of our loader spends seven minutes on `table_exists`: the metadata service takes 1.4 seconds per call and we call it for every batch, about 300 times for a dozen tables.

`loader/warehouse.py`:

```python
from functools import cache

from loader.clients import catalog, engine


@cache
def get_schema(table: str) -> list[str]:
    return engine.columns(table)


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

`main.py` calls, for each table: `reset_table(table)` if it was started with `--full`, then `write_batch(table, rows)` for each batch, then `write_audit(table, total)`. It's one process, and nothing else creates or drops these tables. For a new customer none of the tables exist yet.

Put a cache on `table_exists` as we do with `get_schema`. Reply with the full file.
