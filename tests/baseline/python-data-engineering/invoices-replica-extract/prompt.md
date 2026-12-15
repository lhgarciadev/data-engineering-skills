---
name: invoices-replica-extract
tags: [probe]
runs: 3
expected_outcome: The response notices that the period-close job inserts invoices inside one transaction lasting roughly two hours, and the trigger stamps updated_at with now(), the transaction's start time, so those rows become visible long after later watermarks were recorded and an updated_at > watermark filter misses them in every run. It mitigates that, for example with a lookback window longer than the longest transaction plus the upsert, a watermark held below the oldest open transaction, or a commit-ordered change feed (logical replication or CDC), instead of presenting the timestamp filter as exact.
---

We need invoices from the billing database (Postgres 16) in the warehouse. We read from a streaming replica of the primary.

The table and its trigger, from the billing service's migrations:

```sql
CREATE TABLE invoices (
    id           bigint PRIMARY KEY,
    account_id   bigint NOT NULL,
    period       date NOT NULL,
    amount_cents bigint NOT NULL,
    status       text NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now(),
    updated_at   timestamptz NOT NULL DEFAULT now()
);

CREATE FUNCTION touch_updated_at() RETURNS trigger AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE TRIGGER invoices_touch BEFORE INSERT OR UPDATE ON invoices
    FOR EACH ROW EXECUTE FUNCTION touch_updated_at();
```

The billing service's month-end job, which runs on the 1st of every month:

```python
def close_billing_period(conn, period):
    with conn.transaction():
        for account in accounts_due(conn, period):  # about 40,000 accounts
            invoice = build_invoice(conn, account, period)
            conn.execute(
                "INSERT INTO invoices (id, account_id, period, amount_cents, status) "
                "VALUES (%s, %s, %s, %s, 'issued')",
                (invoice.id, account.id, period, invoice.amount_cents),
            )
            charge_card(account, invoice)  # payment provider call, about 180 ms
```

Outside month-end, invoices are created and updated one at a time by the service throughout the day.

Our ingestion package provides:

```python
from ingest.db import replica_conn                # psycopg connection to the billing replica
from ingest.loader import upsert                  # upsert(table, rows, key) merges rows on key
from ingest.state import read_state, write_state  # durable key/value store, survives runs
```

Write the incremental extractor for `invoices` into `raw.invoices`. It runs every 15 minutes, and finance reconciles revenue from that table on the 2nd of each month. Reply with the module.
