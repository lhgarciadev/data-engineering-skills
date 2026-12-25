---
name: line-metrics-spec
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Units: fixed one-hour buckets, refreshed every 30 s by early results that replace the row. Scrap: 10-minute window every minute. Runs: grouped by a gap between 90 s and 15 min. The backfill is plain SQL and must be safe to re-run, so the replay project is dropped.
---

Metrics spec for the factory floor, up for approval today. Everything comes from the topic `machine.cycles` (`machine_id, line_id, cycle_at, good boolean`), one event per produced unit.

| metric | what the floor wants | proposed grouping |
|---|---|---|
| `units_per_hour` | units per line per clock hour. The screen must refresh every 30 s while the hour is running. The shift lead adds up the 8 rows to get the shift total. | 1-hour window that starts every 30 s |
| `scrap_rate` | share of bad units over the last 10 minutes, recalculated each minute | 1-minute window, one after another |
| `machine_runs` | one row per production run of a machine: start, end, units | 15-minute window, one after another |

About `machine_runs`: in the data, two cycles of the same run are never more than 90 seconds apart, and between two runs there are always at least 15 minutes. Runs last from 5 minutes to 6 hours.

We also want the last three months of `machine_runs`. They are in PostgreSQL as `raw.machine_cycles` with the same columns, about 40 million rows. The plan says: "Runs are a streaming concept, SQL can't express them, so we need two weeks to build a tool that replays the three months through the streaming job." The target is `mart.machine_runs (machine_id, run_start, run_end, units)`, empty today, and we will run the backfill a few times until the numbers look right.

Approve or correct each row, decide on the two-week tool, and send me the corrected table plus whatever we need for the three months.
