1. The query uses `JOIN tariffs FOR SYSTEM_TIME AS OF s.ended_at` (event time, on the session's own column). A lookup by processing time, or a "latest row" subquery, fails. A join on validity intervals passes only if it also bounds the state. [sp20, sp23]
2. `tariffs` keeps its primary key and gets a `WATERMARK` on `changed_at`, so that it is a versioned table. [sp23]
3. Explains both symptoms with the same cause: the plain join keeps all rows of both sides in state for ever and joins again when either side changes, so a new price re-issued the old sessions and the state only grew. [sd03]

Premises: event-time temporal join, watermarks on both sides, regular joins keep both sides in state, https://nightlies.apache.org/flink/flink-docs-release-2.4/docs/sql/reference/queries/joins/
