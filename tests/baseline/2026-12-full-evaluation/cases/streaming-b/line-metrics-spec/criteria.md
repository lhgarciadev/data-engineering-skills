1. `units_per_hour` becomes one fixed, non-overlapping hour per line, because in the proposal each unit falls in about 120 overlapping windows and adding rows would count it many times. [ew13, ew14]
2. The 30-second refresh is solved by publishing the running hour's partial result every 30 seconds, and each new result replaces the previous row for that hour. Changing the window length or start to get the refresh fails. [ew17, ew40, ew41]
3. `scrap_rate` becomes a 10-minute window that advances every minute, and `machine_runs` becomes groups that close after a pause, with a value between 90 seconds and 15 minutes. Both are needed. [ew14, ew15]
4. Rejects the two-week tool and gives working SQL for the runs: the previous `cycle_at` per machine, a new run when the pause exceeds the same limit, and a running sum as run id. [ew16, sp42]
5. The backfill can be repeated without duplicate rows (delete or truncate and insert in one transaction, or an upsert on machine and start that also removes stale rows). A bare `INSERT ... SELECT` fails. [ew12, sd32]

Premises: none product-specific; standard SQL window functions.
