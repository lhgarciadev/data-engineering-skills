---
name: synapse-to-fabric-scope
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Cuts the distribution-key redesign, the MERGE rewrite and the UNION ALL and helper-view work, because Fabric
  Warehouse distributes data itself and supports MERGE, CUBE/GROUPING SETS and QUALIFY; rejects recursive CTEs
  and FILTER, which it does not support.
---

We are moving our warehouse from an Azure Synapse dedicated SQL pool to Microsoft Fabric Warehouse. Two engineers, five weeks (50 person-days), and the plan below adds up to 34 days before data migration and testing, which need 25. I have to cut. Please review each workstream: do it, drop it, or change it, with the reason.

| # | Workstream | Days |
|---|---|---|
| 1 | Pick new hash distribution keys for the 40 fact tables; the current ones are skewed | 8 |
| 2 | Rewrite the 31 `MERGE` loads as `UPDATE` plus `INSERT`. In the pool `MERGE` is still in preview and we had to work around it on the hash-distribution rule | 9 |
| 3 | Port the 14 subtotal reports as they are (`UNION ALL` of several `GROUP BY`), and write the new region/product/channel cube report the same way, since `CUBE` and `GROUPING SETS` do not exist there | 5 |
| 4 | Cost-centre hierarchy (6 levels, stable for years): replace the six chained self-joins with a recursive CTE, now that the engine is newer | 3 |
| 5 | Rebuild the 60 helper views whose only purpose is to compute `ROW_NUMBER()` so that the outer view can filter on it | 6 |
| 6 | Change the `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` counters to `COUNT(*) FILTER (WHERE ...)`, the standard form | 3 |

Reply with a table: workstream, decision, one-line reason, days after your change. Then the total.
