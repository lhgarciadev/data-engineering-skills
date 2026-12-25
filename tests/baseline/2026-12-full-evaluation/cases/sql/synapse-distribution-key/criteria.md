# synapse-distribution-key

1. Chooses `HASH(customer_id)` and justifies it with the data given: many evenly spread values, the join with `fct_loyalty_events`, or both. (Q-synapse-dist)
2. Rejects `country_code` because 11 values (44% in one) leave most of the 60 distributions empty or overload one, and a query is only as fast as its slowest distribution. (Q-synapse-skew). Source: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-tables-distribute
3. Serves the date filter with a range partition on `order_date` (monthly or coarser) or with columnstore segment elimination, and does not make the date the distribution column. (Q-synapse-partition)
4. Rejects "change it later": the distribution column cannot be altered in place, a change means recreating the 6.2B-row table (CTAS and rename), so it is settled before Monday's load. (Q-synapse-ctas). Source: same page
