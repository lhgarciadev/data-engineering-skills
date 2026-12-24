---
name: fx-fix-march-rebuild
tags: [probe]
runs: 3
expected_outcome: The runbook entry rebuilds days that already have successful runs, so the backfill command carries `--reprocess-behavior completed` (or the entry clears the existing runs instead). In Airflow 3 the default is `none`, which creates only missing runs, so the copied command would finish without recomputing a single day and March would keep the wrong amounts. Copying the command with new names and dates fails.
---

Runbook for our Airflow 3.1 deployment. This is the last entry, from when we launched the inventory DAG:

```markdown
## 2026-02-10 Load inventory history

`inventory_daily` went live today; load the days before the launch.

    airflow backfill create --dag-id inventory_daily \
      --from-date 2025-11-01 --to-date 2026-02-09 --max-active-runs 4

Check: `select count(distinct ds) from mart.inventory_daily` returns 101 more days.
```

`orders_daily` has been running every night since last year. On Monday we merged a fix in its transform step: orders in JPY were divided by 100, so `net_amount_usd` was wrong for them from 2026-03-01 to 2026-03-31. The task overwrites its own `ds` partition of `mart.orders_daily`, and the raw files are still in the bucket.

Write the runbook entry to rebuild March for `orders_daily`, same format, dated 2026-04-07. Reply with the entry only.
