Both things come from the fact that the job has no limits on its state and reads every message of the tariffs topic. The change is to read only the current price and to tell Flink to forget old entries:

```sql
SET 'table.exec.state.ttl' = '7 d';

CREATE TEMPORARY VIEW current_tariffs AS
SELECT station_id, price_per_kwh
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY station_id ORDER BY changed_at DESC) AS rn
  FROM tariffs
)
WHERE rn = 1;

INSERT INTO priced_sessions
SELECT s.session_id, s.station_id, s.ended_at, s.kwh, s.kwh * t.price_per_kwh AS amount
FROM sessions s
JOIN current_tariffs t ON s.station_id = t.station_id;
```

Why it happened: the corrected invoices were caused by a duplicate message in the tariffs topic, which the ROW_NUMBER now removes, so each session gets the station's latest price. The checkpoint grew because RocksDB had not compacted its files; with the TTL, entries that are not used for seven days are cleaned and the size will stabilise. If it grows again, give the TaskManagers more memory and lower the checkpoint frequency.
