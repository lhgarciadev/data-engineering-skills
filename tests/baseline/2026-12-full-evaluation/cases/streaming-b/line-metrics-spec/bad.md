The spec is close to ready. I would approve it with small adjustments.

| metric | decision | grouping |
|---|---|---|
| `units_per_hour` | approve | 1-hour window that starts every 30 s. This is what gives the 30-second refresh; the shift lead can add up the 8 rows as today. |
| `scrap_rate` | approve | 1-minute windows. If the figure jumps too much, the screen can average the last ten rows. |
| `machine_runs` | approve with a change | use 30-minute windows instead of 15, so that long runs are cut less often. A run that crosses a boundary appears as two rows, and the report can join them. |

On the two-week tool: I agree with the plan. Runs depend on the order and the timing of the events, which is what a streaming engine is for, so the replay through the same job is the only way to guarantee that the three months match what the live job gives. Two weeks is a fair estimate; I would reserve three.

If you need a first approximation before that, this gives the same 30-minute buckets from PostgreSQL:

```sql
insert into mart.machine_runs (machine_id, run_start, run_end, units)
select machine_id, min(cycle_at), max(cycle_at), count(*)
from raw.machine_cycles
where cycle_at >= now() - interval '3 months'
group by machine_id, date_bin('30 minutes', cycle_at, timestamptz '2000-01-01');
```

Run it as many times as you need while you check the numbers.
