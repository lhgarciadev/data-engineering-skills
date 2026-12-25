---
name: invoice-sync-change-source
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses SQL Server Change Tracking, because the engine assigns the version on every insert and update; rejects
  the identity column (no updates) and updated_at (the billing script skips it); rejects Debezium and Kafka for
  a one-hour target; saves the version only after the load succeeds.
---

I have to choose how the warehouse finds out which invoices changed, and I would like your call.

Source: SQL Server 2022, `billing.invoices`, 25M rows, about 60,000 inserts and updates a day. Invoices are never deleted. The warehouse needs them at most one hour late. We are three people, we run Airflow and nothing else; there is no Kafka in the company.

Options collected so far:

1. **`invoice_id > :last_id`.** Identity column, indexed, always grows. The simplest.
2. **`updated_at > :last_ts`.** The application sets it on every save. The billing team also runs a monthly T-SQL script that corrects amounts on about 40,000 invoices; it does not set `updated_at`, and they told us not to count on that changing.
3. **Debezium into Kafka, then a consumer into the warehouse.** Reads the transaction log, so it misses nothing. One of us used it at a previous job.

The DBA added: "I can turn on Change Tracking for that table if it is useful, it takes me five minutes."

Our draft Airflow task saves the new position in a control table first and then loads the rows, "so that a slow load does not delay the next run".

Which way do we go, why not the others, and is the draft task fine? Under 250 words.
