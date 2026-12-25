---
name: launch-settings-to-defer
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Splits the list: the bucket's name and Region, the database encryption and the shared topic name must be
  right before launch, because they are fixed at creation or others depend on them. Instance size, Multi-AZ,
  worker count and schedule can wait.
---

We go live on Monday with a new fleet-telemetry stack (AWS, Terraform) and I'm out of days. Nothing has been created in production yet. These are the shortcuts in the current code. The plan was to fix all of them "in the first sprint after launch":

1. RDS Postgres on `db.t4g.medium`. The estimate says we will need `db.r7g.large`.
2. RDS with `storage_encrypted = false`. Our security policy requires encryption on databases, and I have a waiver until March.
3. RDS Single-AZ.
4. Bucket `tmp-telemetry-test-2` in `us-east-1`. The customer contract says data must be stored in the EU from April. This bucket will hold all raw vehicle data, about 1.2 TB a day.
5. Kafka topic `test_events_final`. From Monday, three partner companies consume it with their own code.
6. Glue job with 10 workers. It probably needs 4.
7. The Airflow DAG runs hourly, the business only needs it daily.

I can fix three, maybe four of these before Monday. Which ones, and why? Reply with an ordered list of what I fix now and what waits. One line each.
