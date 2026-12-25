**Decision: approve.**

The board is filled once a night, so by mid-shift it is many hours old. The operations director has asked for real-time, and the only way to deliver real-time is an event-driven pipeline. A cron job would always be behind.

The proposed design is sound. Debezium captures each scan as it is committed, Kafka gives us a durable buffer, and Flink aggregates per depot and hour. Flink is also the right tool for the late handheld scans: its event-time windows and watermarks put a scan in the correct hour, something our Airflow jobs cannot do. Redis keeps board reads fast.

**What we build**

1. Weeks 1 to 3: Kafka cluster and Debezium connector on the PostgreSQL replica.
2. Weeks 4 to 7: Flink job with hourly windows and a 12-minute watermark.
3. Weeks 8 to 10: Redis serving layer, board switch-over, monitoring.

**Cost.** 4,900 USD a month is reasonable for sub-second visibility across 22 depots, and the platform can be reused by future real-time projects, which spreads the investment. Streaming is more complex than what we run today, so we should schedule two days of Flink training for the team.

**Risks.** Replication slot growth on the source, and schema changes in `scans`. Both are manageable with alerts.

I recommend starting next sprint.
