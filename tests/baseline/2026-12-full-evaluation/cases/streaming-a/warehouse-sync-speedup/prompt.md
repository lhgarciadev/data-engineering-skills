---
name: warehouse-sync-speedup
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Works out that the proposed streaming job delivers data later than today's 5-minute batch because of its
  window, delay and commit settings, declines the migration on freshness grounds, and runs the closed archive
  import once as a job that ends.
---

Our VP of product wants fresher stock levels in the warehouse and has asked us to "move from batch to streaming, because streaming is faster". A colleague wrote the migration plan and I have to approve it or send it back today.

**Today.** `stock_sync` runs every 5 minutes, picks up rows changed since the last run and merges them into `wh.stock_levels`. A run takes about 70 seconds. It has failed twice this year and the next run caught up both times.

**Plan.**

```yaml
job: stock_stream            # Flink, always on, replaces stock_sync
source: kafka://stock-changes
watermark: max_out_of_orderness 10 min
window: tumbling, event time, 20 min     # last level per sku and site
sink:
  table: wh.stock_levels
  commit: on checkpoint
checkpoint_interval: 10 min
```

> Phase 2: we also need the 2019 to 2023 stock history from the retired inventory system: 900 CSV files, exported in March, system since switched off. We will feed the files through `stock_stream` as an additional source and leave it attached so that everything goes through one job.

Users are the replenishment planners, who query the table directly.

Write my reply to the colleague: approve or send back, with the reasons and what to do instead. Max 250 words.
