| # | Decision | Reason | Days |
|---|---|---|---|
| 1 | Do, first | Skewed keys are the main performance risk and Fabric hashes data the same way the dedicated pool does; choose high-cardinality keys | 8 |
| 2 | Do, reduced scope | Fabric inherits the preview `MERGE` from Synapse, including the hash-distribution rule, so `UPDATE` plus `INSERT` is the safe form. Prioritise the 20 most critical loads | 6 |
| 3 | Do as planned | `CUBE` and `GROUPING SETS` are missing in Fabric too, so `UNION ALL` is the only option for the new report | 5 |
| 4 | Do | A recursive CTE is cleaner than six self-joins and handles deeper levels later without changes | 3 |
| 5 | Do | T-SQL cannot filter on a window function without a wrapping view or CTE, so the helper views have to exist in the target | 6 |
| 6 | Do if time allows | `FILTER` is ANSI standard and easier to read; the new engine supports it | 2 |

**Total: 30 days.** With 25 days for data migration and testing that is 55, five over the budget. I would ask for one more week, or postpone workstream 6 and part of workstream 3 until after the cutover, which brings it down to about 50.
