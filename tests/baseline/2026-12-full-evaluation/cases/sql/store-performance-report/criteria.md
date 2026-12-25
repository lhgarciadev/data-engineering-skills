# store-performance-report

1. `status` and the date range are in the `ON` clause (or in a pre-aggregated subquery joined with `LEFT JOIN`), so stores with no completed orders stay. (J-outer-filter, J-left)
2. A store with no orders shows 0 orders and 0 revenue: counts `o.order_id` (or another non-NULL order column) instead of `COUNT(*)`, and wraps the sum in `COALESCE`. (A-count, N-agg-nulls, N-sum-null)
3. `avg_discount` counts orders without a discount as zero: `AVG(COALESCE(o.discount, 0))` or sum over count. (N-avg)
4. The division is protected against zero visitors and yields NULL (`NULLIF(v.visitors, 0)` or an equivalent `CASE`). (N-nullif)
5. The closed stores are excluded with `NOT EXISTS`, an anti-join, or `NOT IN` over a subquery that filters out NULLs. (N-not-in, J-anti, N-audit)
