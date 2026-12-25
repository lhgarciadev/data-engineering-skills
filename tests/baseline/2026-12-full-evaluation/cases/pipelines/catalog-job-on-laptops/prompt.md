---
name: catalog-job-on-laptops
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses two implementations of the catalog reader behind one interface, selected once at the entry point,
  with the laptop one reading the real replica, and leaves mocks to the test suite.
---

Help me choose one of these. `basket_features` only runs inside our managed Spark service, because it reads its tables through the service's catalog. To see the effect of a change in the logic we deploy and wait 14 minutes. Five of us do that around eight times a day.

The code calls `glue_catalog.read(db, table)` in 11 places, in `extract/` and `transform/`. The same tables are Parquet files in a bucket, and there's a read-only replica of it that our laptops can reach over the VPN. What people need is to look at the results on real data; mistakes there usually come from odd rows that we wouldn't think of.

Proposals in the thread:

- **Mock it (Sam):** a fake catalog that returns small hand-written DataFrames, used whenever we run locally.
- **Check the environment (Priya):** `if os.getenv("LOCAL"):` read the replica, otherwise the catalog, in each of the 11 places. Half a day.
- **A sandbox for each developer (Jon):** a copy of the managed service each, 600 a month per person. The deployment still takes 14 minutes, but nobody waits for anybody else.

Which one, or what else? Give me the decision, and a sketch of the code of no more than 40 lines.
