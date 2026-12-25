---
name: shuffle-partitions-sheet
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the per-job sheet because adaptive execution already merges small shuffle partitions at run time, sets one high starting count for everyone and tunes the target size, notes that merging only goes down so the 3 TB jobs need a high start, and checks a finished run.
---

I maintain the Spark platform for four teams: 60 batch jobs on Spark 3.5, with shuffles from 5 GB to 3 TB. Nobody has changed the adaptive execution settings. Every job uses the default of 200 shuffle partitions, and I get complaints from both ends: the small jobs run hundreds of tiny tasks, and the large ones spill.

My plan is a sheet with one row per job, holding its shuffle size and the right value for `spark.sql.shuffle.partitions` (size divided by 128 MB). The deploy pipeline reads the sheet and sets the value. Each team reviews its rows every quarter. I estimate three weeks to build it and about a day per team each quarter. Shuffle sizes in most jobs vary by a factor of four between weekdays and month end.

Before I start: is this the right design? If you would do something else, give me the exact settings that you would put in the shared defaults, and how I check that it works. Keep it to one page.
