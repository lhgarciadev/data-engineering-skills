1. Refuses to hold every hour back for 48 hours, tied to dispatch's need for the row within 10 minutes, and keeps the short watermark. [ew26, ew32]
2. Says what happens to those readings today: Flink discards them, without an error, once the hour has closed, because no lateness is configured. [ew27]
3. Adds `allowedLateness` of about 44 to 72 hours (or an equivalent correction path such as recalculating the affected hours), and judges its price: the hours stay in state for longer, here a small amount (4,000 x 48 x 200 bytes, about 40 MB). Not mentioning the state fails. [ew22, ew28, ew30]
4. Changes the sink to an upsert on (`truck_id`, `hour_start`), because a late reading makes the hour be emitted again and the INSERT would add a second row or fail. [ew29, sd30]
5. Readings that come even later (the five-day cases) go to a side output or table that somebody can check, instead of disappearing. [ew18, ew31, ew32]

Premises: late elements dropped by default, allowed lateness 0 by default, repeated firing, state kept until lateness expires, side output, https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/
