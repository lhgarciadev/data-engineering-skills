---
name: meter-readings-arriving-late
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the nightly full rebuild and booking by arrival day, reprocesses a trailing window of about three or
  four days by overwriting those partitions, and deals explicitly with the small tail beyond it.
---

We compute `mart.energy_daily` from smart meter readings, partitioned by the day of the reading: five years, 1.1 TB, about 600 MB a day. The nightly DAG for day D takes the files that arrived on D, keeps the readings whose `reading_date` is D, and overwrites partition D.

The grid team found that our totals are about 6% low. The cause: 6% of the readings arrive after their day is over, when a meter loses its connection. We measured it over a quarter: 99.9% are here within three days, and the last 0.1% trickle in for up to 30 days.

Two proposals:

- **Rebuild everything every night.** Always right. The test run cost 140 and took three hours.
- **Count late readings on the day they arrive.** One line of code, nothing is lost, and the yearly total is exact.

The grid team uses the daily figures to compare consumption with the temperature of that day. Which proposal do we take? If neither, describe the change to the DAG in a few sentences. 200 words at most.
