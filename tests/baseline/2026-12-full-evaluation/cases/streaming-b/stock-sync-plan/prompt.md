---
name: stock-sync-plan
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses log-based capture over polling because of hard deletes, load and 10-second freshness; requires the initial snapshot; keeps the indexer idempotent because two calm weeks prove nothing about a crash.
---

I need a decision on how to feed our search index from the stock database, and then I will book the work.

Source: PostgreSQL 16 primary, CPU at 70% at peak, no read replica. 14 tables, the largest with 2.1 billion rows going back to 2017. Rows are hard-deleted when a product is withdrawn. Two of the tables have no `updated_at`. The search index must show a stock change or a withdrawal within 10 seconds.

Option 1 (backend team): a service that runs `SELECT * FROM t WHERE updated_at > :last` on each table every 5 seconds. "Simple, no new infrastructure."

Option 2 (Ana, platform): Debezium into Kafka and a small indexer that reads the topics. We already run Kafka and Kafka Connect for another team. Ana's notes for option 2:

- `snapshot.mode=no_data`: the initial load is slow and it is not needed, because the WAL has every change, so the connector can read it from the beginning and the index gets filled from there.
- The indexer does `index.increment("stock", sku, after.stock - before.stock)` for each message.
- No handling of repeated messages in the indexer. In the two-week trial we compared 40 million messages with the database and there was not a single repeat.

Tell me which option, why, and what has to change in it before I approve it. Under 300 words.
