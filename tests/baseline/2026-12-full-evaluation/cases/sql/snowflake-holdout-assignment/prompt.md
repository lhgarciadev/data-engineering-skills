---
name: snowflake-holdout-assignment
tags: [probe]
runs: 2
expected_outcome: >-
  Computes the random bucket once and stores it (or derives it from a hash of the customer id) before filtering,
  and builds both tables from that single assignment.
---

Snowflake. For the January campaign we split active customers at random into a 10% holdout and the rest. This is the statement from the previous campaign, where only the holdout was stored:

```sql
CREATE OR REPLACE TABLE campaigns.holdout_2026q3 AS
SELECT customer_id, UNIFORM(1, 100, RANDOM()) AS bucket
FROM core.customers
WHERE is_active
  AND bucket <= 10;
```

This time we need two tables with the same style: `campaigns.holdout_2027q1` (`customer_id`, `bucket` from 1 to 10) and `campaigns.treated_2027q1` (`customer_id`, `bucket` from 11 to 100). Every active customer has to be in exactly one of the two, about 3.2M customers in total. The analysts will check that the bucket stored in each table is inside its range.

Reply with the SQL script only.
