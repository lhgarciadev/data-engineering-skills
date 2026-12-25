# seller-rewards-ranking

1. Vouchers: `ROW_NUMBER()` per store ordered by `sales DESC, hired_on, seller_id`, limited to 3, so that a store never gets more than three rows. (W-rownumber-exact)
2. Bonus: `DENSE_RANK() <= 3`, which returns five people in the example. (W-dense-rank)
3. League table: `RANK() <= 3`, which returns positions 1, 1, 3, 3 in the example. (W-rank)
4. Every filter on a window function sits in an outer query or CTE; no `QUALIFY` and no window alias in the `WHERE` of the same level, since both fail on SQL Server. (N-window-filter, W-qualify-mssql)
