---
name: app-usage-metrics
tags: [probe]
runs: 2
expected_outcome: >-
  Three window-function queries: sessions with LAG and a running sum over one identical, unique ordering; a
  seven-day average over a complete calendar per app built with generate_series; streaks with the ROW_NUMBER
  difference over distinct days.
---

We are moving three usage metrics from an old SQL Server job to PostgreSQL 16. Source table, about 400M rows:

```sql
app_events (event_id bigint PRIMARY KEY, app text, device_id bigint, event_time timestamptz)
```

The phones send events in batches, so one device often has several events with exactly the same `event_time`.

The old job, for reference:

```sql
-- calendar
WITH d AS (SELECT @from AS day UNION ALL SELECT DATEADD(day, 1, day) FROM d WHERE day < @to) ...
-- previous event of the same device
SELECT e.event_id, MAX(p.event_time) AS prev_time
FROM app_events e LEFT JOIN app_events p ON p.device_id = e.device_id AND p.event_time < e.event_time
GROUP BY e.event_id;
-- streaks: a cursor over device_id, day
```

Please write the PostgreSQL version of the three, for November 2026:

1. **Sessions.** One row per event with a `session_no` per device; a new session starts after more than 30 minutes without events.
2. **Active devices, 7-day average.** One row per app and day with the number of active devices that day and the average of the last 7 days. Some of our apps have days without a single event; those days count as 0 and must appear.
3. **Longest streak.** For each device, the longest run of consecutive days with at least one event.

Reply with one SQL file, three statements, short comments.
