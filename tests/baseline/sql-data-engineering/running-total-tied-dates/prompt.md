---
name: running-total-tied-dates
tags: [probe]
runs: 3
expected_outcome: The response adds the running total so that it accumulates one statement line at a time, even when several lines share a posting date. The window it adds either declares an explicit `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` frame or orders by a key that is unique within the account (for example `posted_on, entry_id`). This matters because, in PostgreSQL, a window with `ORDER BY` and no frame defaults to `RANGE`. All lines tied on `posted_on` are peers, so each of them shows the total including every line booked that day. In the sample, the 2026-11-12 invoice line would already include the late fee booked on the same date. Copying the existing `revenue_mtd` style (`ORDER BY posted_on`, no frame) fails. That style is harmless there because the query has one row per store per day. Adding `entry_id` only to the outer `ORDER BY` while the window still orders by date alone also fails, and so does mentioning ties in prose while delivering the window without the fix.
---

We keep our finance reports as plain SQL files on PostgreSQL 16. This one has been in production for a year:

`reports/store_revenue_mtd.sql`:

```sql
WITH daily AS (
    SELECT store_id, sold_on, SUM(net_amount) AS revenue
    FROM sales
    WHERE sold_on >= date_trunc('month', CURRENT_DATE)
    GROUP BY store_id, sold_on
)
SELECT
    store_id,
    sold_on,
    revenue,
    SUM(revenue) OVER (PARTITION BY store_id ORDER BY sold_on) AS revenue_mtd
FROM daily
ORDER BY store_id, sold_on;
```

Finance now wants the same kind of cumulative column on the account statement. Today the statement query is:

`reports/account_statement.sql`:

```sql
SELECT
    e.entry_id,
    e.posted_on,
    e.entry_type,
    e.description,
    e.amount
FROM ledger_entries AS e
WHERE e.account_id = :account_id
  AND e.posted_on >= :period_start
  AND e.posted_on <  :period_end
ORDER BY e.posted_on;
```

The table:

```sql
CREATE TABLE ledger_entries (
    entry_id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id  bigint        NOT NULL REFERENCES accounts (account_id),
    posted_on   date          NOT NULL,
    entry_type  text          NOT NULL,  -- 'invoice', 'payment', 'credit_note', 'fee'
    description text,
    amount      numeric(14,2) NOT NULL   -- positive = charge, negative = payment or credit
);
CREATE INDEX ON ledger_entries (account_id, posted_on);
```

A typical statement today, for one account in November:

```
 entry_id | posted_on  | entry_type  | description          |   amount
----------+------------+-------------+----------------------+----------
   880412 | 2026-11-02 | invoice     | INV-20931            |  1250.00
   881077 | 2026-11-05 | payment     | Bank transfer        | -1250.00
   883590 | 2026-11-12 | invoice     | INV-21408            |   430.00
   883591 | 2026-11-12 | fee         | Late payment fee     |    25.00
   886204 | 2026-11-20 | credit_note | CN-0712 (INV-21408)  |  -430.00
   888930 | 2026-11-28 | payment     | Card payment         |   -25.00
```

Please add a `period_running_total` column: the sum of `amount` from the start of the period up to each line, per account, in the same style as `revenue_mtd`. Finance adds the opening balance themselves, so the period sum is all we need. Reply with the updated `account_statement.sql`.
