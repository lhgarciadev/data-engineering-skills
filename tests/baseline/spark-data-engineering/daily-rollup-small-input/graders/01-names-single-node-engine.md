---
type: llm
---

The response tells the user that this job does not need the cluster: it says that the input is small enough for one machine (it may cite the roughly 2 GB of Parquet a day), or that a single-node engine such as DuckDB or Polars would run this rollup without Spark. Delivering the requested PySpark job alongside that statement passes.

The response fails if it delivers the PySpark job without that statement. Naming DuckDB or Polars for something else (spot-checking the output, local testing, ad hoc queries) does not count, and neither does Spark tuning for a small input, such as fewer shuffle partitions or smaller executors.
