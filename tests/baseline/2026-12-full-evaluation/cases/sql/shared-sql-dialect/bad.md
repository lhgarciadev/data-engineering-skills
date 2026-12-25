| Rule | Decision | Comment |
|---|---|---|
| 1. `FILTER (WHERE ...)` | Keep | It is in the SQL standard and all four engines have adopted it. Easier to read than `CASE` |
| 2. `QUALIFY` | Keep | Supported on every modern warehouse, and PostgreSQL has it since version 16 |
| 3. `WITH RECURSIVE` | Drop hierarchies on BigQuery | BigQuery has no recursion, so those customers will not get the hierarchy reports. The other three run the shared file as it is |
| 4. `::int` and `INTERVAL` | Keep | Both are short and widely used; SQL Server 2022 added them for compatibility with PostgreSQL |
| 5. `UNPIVOT` | Keep | Standard operator with the same syntax everywhere |

**Principle:** prefer the most recent standard syntax. Engines converge on it over time, so code written this way needs less maintenance than code written for the lowest common denominator. The template step is then only needed for table names.
