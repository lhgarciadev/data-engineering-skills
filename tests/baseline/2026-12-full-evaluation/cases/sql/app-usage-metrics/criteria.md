# app-usage-metrics

1. Sessions use `LAG` plus a running sum, and both windows have the same `ORDER BY` with a unique tiebreaker (`event_time, event_id`). Ordering by `event_time` alone in either window fails. (E-sessions, E-sessions-tiebreak)
2. No self-join, cursor or loop: the previous event comes from `LAG`, and the streak from the date minus `ROW_NUMBER()` (or an equivalent single-pass window form). (E-islands, W-purpose, E-selfjoin-mistake)
3. The average runs over a complete grid of every app and every day (`CROSS JOIN`) with zero for missing days, or divides by seven calendar days and still returns the empty days. Seven rows of days that happen to have data fails. (W-moving-avg, J-cross)
4. The calendar uses `generate_series`, not a recursive CTE. (C-generate-series)
5. Streaks are computed over distinct device and day pairs, so that several events on one day do not break or lengthen the run. (E-islands-distinct)
