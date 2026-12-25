---
name: weekly-category-rollup-waits
tags: [probe]
runs: 2
expected_outcome: >-
  The weekly DAG waits for Monday's 02:00 run through a four-hour offset, treats the promotions file as
  optional with soft_fail and a finite timeout, lets the rollup run after a skip but not after a failure,
  frees the worker slot during both waits, and imports the sensors from their provider packages.
---

Please write a new DAG for Airflow 3.2 (stock configuration, Amazon and standard providers installed, triggerer running), `weekly_category_rollup`, every Monday at 06:00 UTC. Reply with the file only.

What it does, in order:

1. Wait until Monday's run of our DAG `load_orders` has finished its task `publish`. That DAG has `schedule="0 2 * * *"` and is normally done by 07:00, sometimes by 09:00. We can't change it at the moment, it belongs to another team.
2. Wait for the marketing file `s3://promos-example/weekly/{{ ds }}/promos.csv`. Marketing uploads it on about half of the Mondays, always before 10:00. When there isn't one, we go on without it.
3. When the file is there, `load_promos(ds)` puts it in `raw.promos`.
4. `build_rollup(ds)` produces the weekly table. It runs every Monday, with or without promotions, and not if the orders or the loading of the promotions failed.

`load_promos` and `build_rollup` are plain functions in `rollup.jobs`. The connection for S3 is `aws_promos`. Steps 1 and 2 can go on at the same time.

Retries: two, five minutes apart. No backfill.
