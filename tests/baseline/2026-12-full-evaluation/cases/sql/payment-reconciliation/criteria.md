# payment-reconciliation

1. Keeps unmatched rows from both sides: `FULL JOIN`, or a `UNION ALL` that covers both directions. A `LEFT JOIN` from `orders` alone fails. (J-full)
2. Sums the captures per order before joining, so an order with several captures is compared once with its total. (J-preaggregate, J-grain)
3. Date and test filters apply to each side before the join (CTE, subquery or `ON`), so they do not remove the one-sided rows as a final `WHERE` on one table would. (J-filter-full)
4. The 10,000 threshold is computed on order rows with `HAVING` or an outer filter over the sum, and test orders are excluded with a row filter before that sum. Summing over the joined captures fails. (N-where-having)
