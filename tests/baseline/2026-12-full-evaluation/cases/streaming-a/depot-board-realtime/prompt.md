---
name: depot-board-realtime
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines the Kafka and Flink stack and recommends a scheduled incremental batch every 5 to 30 minutes, tied to
  the half-hourly re-planning; absorbs the late handheld scans with a wider re-read window; says what would
  change the verdict.
---

I need a yes/no memo for Thursday's steering meeting. The proposal in front of us:

> **Real-time depot board.** The operations director wants the late-parcel board to be real-time. Today it is filled by a job that runs at 01:00. We will stream the `scans` table out of PostgreSQL with Debezium into a new 3-broker Kafka cluster, aggregate late parcels per depot and hour in Flink, and serve the board from Redis. Flink also takes care of the scans that arrive late. Estimated run cost 4,900 USD a month. Delivery: 10 weeks.

What I know about it:

- About 400,000 scans a day across 22 depots. The table has `scan_id`, `depot_id`, `parcel_id`, `scanned_at` and `inserted_at`, and we already have a read replica.
- Shift leads look at the board at the start of the shift, and then roughly every half hour when they re-plan which parcels go on which van.
- Handhelds lose signal in the yards. A scan can reach the database up to 12 minutes after it was made, and it has to count in the hour it was scanned.
- We are four data engineers, working office hours. The depots run around the clock. Our other pipelines are Airflow jobs loading the PostgreSQL reporting database the board already reads from.

Write the memo: the decision, the reasoning, and what we build. Under 300 words.
