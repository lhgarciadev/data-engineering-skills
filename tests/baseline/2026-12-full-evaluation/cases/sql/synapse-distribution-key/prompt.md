---
name: synapse-distribution-key
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses HASH(customer_id) because it is evenly spread and matches the join, rejects country_code (11 values,
  44% in one), handles the month filter with partitions, and says the key must be settled before the 6.2B-row
  load because changing it means rebuilding the table.
---

We start the three-day backfill of `dbo.fct_sales_lines` into an Azure Synapse dedicated SQL pool on Monday, and the distribution column is still open. The architect's proposal is below. "We can always change it later if the dashboards are slow."

```sql
CREATE TABLE dbo.fct_sales_lines
(
    order_line_id  bigint        NOT NULL,
    order_date     date          NOT NULL,
    country_code   char(2)       NOT NULL,
    customer_id    bigint        NOT NULL,
    product_id     int           NOT NULL,
    net_amount     decimal(14,2) NOT NULL
)
WITH (CLUSTERED COLUMNSTORE INDEX, DISTRIBUTION = HASH(country_code));
```

Reason given: "every dashboard filters by country".

What we know:

- 6.2 billion rows, five years of data.
- `country_code`: 11 values, one of them holds 44% of the rows.
- `customer_id`: 18 million values, the largest customer has 0.01% of the rows. The heaviest daily query joins this table to `dbo.fct_loyalty_events` (2 billion rows, `HASH(customer_id)`) on `customer_id`.
- `order_date`: nearly every query is limited to one or a few months.

Do we go with the proposal? Give me the decision, the final `WITH` clause, and what has to be settled before Monday versus what can wait. Under 250 words.
