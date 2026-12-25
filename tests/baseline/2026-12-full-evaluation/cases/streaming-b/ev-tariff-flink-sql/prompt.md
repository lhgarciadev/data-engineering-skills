---
name: ev-tariff-flink-sql
tags: [probe]
runs: 2
expected_outcome: >-
  Event-time temporal join (FOR SYSTEM_TIME AS OF s.ended_at) against tariffs declared with primary key and watermark. The regular join keeps both sides and re-emits old lines when a tariff changes.
---

Flink SQL job (1.20) that prices charging sessions:

```sql
CREATE TABLE sessions (
  session_id STRING,
  station_id STRING,
  kwh        DECIMAL(10,3),
  ended_at   TIMESTAMP(3),
  WATERMARK FOR ended_at AS ended_at - INTERVAL '5' MINUTE
) WITH ('connector' = 'kafka', 'topic' = 'charging.sessions', 'format' = 'json',
        'properties.bootstrap.servers' = 'kafka-1.example.com:9092', 'scan.startup.mode' = 'group-offsets',
        'properties.group.id' = 'session-pricing');

CREATE TABLE tariffs (
  station_id    STRING,
  price_per_kwh DECIMAL(8,4),
  changed_at    TIMESTAMP(3),
  PRIMARY KEY (station_id) NOT ENFORCED
) WITH ('connector' = 'upsert-kafka', 'topic' = 'charging.tariffs', 'key.format' = 'raw', 'value.format' = 'json',
        'properties.bootstrap.servers' = 'kafka-1.example.com:9092');

INSERT INTO priced_sessions
SELECT s.session_id, s.station_id, s.ended_at, s.kwh, s.kwh * t.price_per_kwh AS amount
FROM sessions s
JOIN tariffs t ON s.station_id = t.station_id;
```

`priced_sessions` is an upsert table on `session_id` that the invoicing service reads. Two things worry us. Last Tuesday a station changed its price and customers who had charged there in the spring got a corrected invoice. And the checkpoint size has grown every week since launch: it is at 90 GB for a job that, as we see it, just looks up a price.

A session must be billed at the price the station had when the session ended. Reply with the statements that change and two or three sentences on why both things happened.
