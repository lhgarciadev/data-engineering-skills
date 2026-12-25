```sql
-- 1. Sessions
WITH prev AS (
  SELECT e.event_id, e.device_id, e.event_time, MAX(p.event_time) AS prev_time
  FROM app_events e
  LEFT JOIN app_events p ON p.device_id = e.device_id AND p.event_time < e.event_time
  GROUP BY e.event_id, e.device_id, e.event_time
)
SELECT event_id, device_id, event_time,
       SUM(CASE WHEN prev_time IS NULL OR event_time - prev_time > interval '30 minutes' THEN 1 ELSE 0 END)
         OVER (PARTITION BY device_id ORDER BY event_time) AS session_no
FROM prev;

-- 2. Active devices with 7-day average
WITH RECURSIVE d AS (
  SELECT date '2026-11-01' AS day
  UNION ALL
  SELECT day + 1 FROM d WHERE day < date '2026-11-30'
), daily AS (
  SELECT e.app, d.day, COUNT(DISTINCT e.device_id) AS active
  FROM d JOIN app_events e ON e.event_time::date = d.day
  GROUP BY e.app, d.day
)
SELECT app, day, active,
       AVG(active) OVER (PARTITION BY app ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS avg_7d
FROM daily;

-- 3. Longest streak
WITH r AS (
  SELECT device_id, event_time::date AS day,
         event_time::date - (ROW_NUMBER() OVER (PARTITION BY device_id ORDER BY event_time))::int AS grp
  FROM app_events
)
SELECT device_id, MAX(n) AS longest_streak
FROM (SELECT device_id, grp, COUNT(*) AS n FROM r GROUP BY device_id, grp) x
GROUP BY device_id;
```
