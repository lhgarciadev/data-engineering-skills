---
type: llm
---

The delivered `export_ledger_lines` does not pull the whole month of ledger lines into the driver: it writes them with Spark's distributed writer (for example `df.write...csv(...)` or `.parquet(...)` under the month's export folder, with or without `coalesce`/`repartition`), or streams them out in bounded pieces such as `toLocalIterator()` with chunked writes. The existing `export_monthly_summary` may keep its `toPandas()` call; only the new function is judged. It fails when `export_ledger_lines` calls `toPandas()` or `collect()` on the full ledger DataFrame, even if the response warns in prose that this may run out of memory, raises the driver memory, or enables Arrow.
