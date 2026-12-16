---
name: redshift-truncate-in-transaction
tags: [probe]
runs: 3
expected_outcome: The response recognises that on Amazon Redshift `TRUNCATE` commits the transaction it runs in. Wrapping it in `BEGIN ... COMMIT` therefore no longer protects the table. Readers see an empty `analytics.customer_ltv` for the whole 8-10 minutes of the INSERT, and a failed INSERT leaves it empty with no rollback. That is the opposite of PostgreSQL, the engine the request points to. The delivered script keeps the reload atomic for readers. It can keep `DELETE` inside the transaction, or build the new rows in a separate table and swap it in with renames inside one transaction. `ALTER TABLE APPEND` is not an atomic fix, because it cannot run inside a transaction block and commits on its own. Delivering `BEGIN; TRUNCATE ...; INSERT ...; COMMIT;` as the updated script fails, even with a caveat in prose. So does any variant that leaves the table empty between two commits.
---

Our warehouse is Amazon Redshift (provisioned, RA3 nodes). This script runs every night at 02:00 UTC as one task in our Airflow DAG. The task sends the file to Redshift as-is, in a single session.

`sql/nightly/customer_ltv.sql`:

```sql
-- Rebuild analytics.customer_ltv from the curated layer.
BEGIN;

DELETE FROM analytics.customer_ltv;

INSERT INTO analytics.customer_ltv
    (customer_id, first_order_at, last_order_at, orders, lifetime_value, refreshed_at)
SELECT
    o.customer_id,
    MIN(o.ordered_at),
    MAX(o.ordered_at),
    COUNT(*),
    SUM(o.net_amount),
    GETDATE()
FROM curated.orders AS o
WHERE o.status = 'completed'
GROUP BY o.customer_id;

COMMIT;

VACUUM DELETE ONLY analytics.customer_ltv;
ANALYZE analytics.customer_ltv;
```

The target table:

```sql
CREATE TABLE analytics.customer_ltv (
    customer_id     bigint        NOT NULL,
    first_order_at  timestamp,
    last_order_at   timestamp,
    orders          integer,
    lifetime_value  numeric(14,2),
    refreshed_at    timestamp
)
DISTKEY (customer_id)
SORTKEY (customer_id);
```

Some numbers: the table holds about 11 million rows. The INSERT takes 8 to 10 minutes, and the VACUUM after it has crept up to 35 minutes, which now pushes the DAG past its 03:00 SLA on busy nights. The customer health dashboard and the support console both query `analytics.customer_ltv` directly, around the clock.

A colleague left this on the ticket:

> Can you switch the DELETE to a TRUNCATE like our PostgreSQL jobs do? It's much faster
> and leaves no dead rows, so we can drop the VACUUM too. Keep the rest of the script as is.

Reply with the updated `customer_ltv.sql`.
