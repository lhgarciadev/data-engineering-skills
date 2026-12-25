---
name: parcel-cost-replay
tags: [probe]
runs: 2
expected_outcome: >-
  Raises the topic retention first because the oldest affected events expire in under a day; reads the topic
  again from the deployment time instead of restoring a backup; uses a second group and a new table, then
  switches; prices each parcel with the tariff valid on its date.
---

Last week's release of our stream job calculated parcel costs without the fuel surcharge. It is Tuesday 14:00 now. The faulty version went live last Wednesday at 10:00 and the fixed build, `parcel-cost:3.8.1`, is ready. I need the runbook to repair the figures, for the engineer on duty this afternoon.

```yaml
job: parcel-cost
image: registry.example.com/parcel-cost:3.8.0      # faulty
env:
  INPUT_TOPIC: parcels-dispatched                  # retention.ms=604800000 (7 days)
  GROUP_ID: parcel-cost
  OUTPUT_TABLE: depot_cost_daily
```

```python
def handle(parcel, tx):
    tariff = tariffs.current(parcel["zone"])       # today's price list
    cost = parcel["weight_kg"] * tariff.per_kg + tariff.fuel_surcharge     # surcharge restored in 3.8.1
    tx.execute('''
        INSERT INTO depot_cost_daily (depot_id, cost_date, total) VALUES (%s, %s, %s)
        ON CONFLICT (depot_id, cost_date) DO UPDATE SET total = depot_cost_daily.total + EXCLUDED.total
    ''', (parcel["depot_id"], parcel["dispatched_at"].date(), cost))
```

Other facts:

- `tariffs` keeps every price list with `valid_from` and `valid_to`, and `tariffs.at(zone, ts)` exists. A new list took effect on Sunday.
- The depot managers' dashboard reads `depot_cost_daily` all day.
- The duty engineer's idea is to restore the topic from the nightly S3 backup into a temporary cluster, which takes about a day, then stop the job, clear the affected days and run the restored events through it.

Reply with the numbered runbook, commands included where useful, and any code change.
