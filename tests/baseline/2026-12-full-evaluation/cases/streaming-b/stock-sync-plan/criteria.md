1. Chooses the log-based option and ties it to facts of the request: at least two of hard deletes that polling cannot see, tables without `updated_at`, query load every 5 seconds on a primary at 70%, or the 10-second target. [sp24, sp25]
2. Rejects `no_data`: the WAL is recycled, so it does not hold rows written since 2017. The connector must take the initial snapshot first and then continue from that log position. [sp31]
3. Requires the indexer to tolerate repeated messages, and explains the trial: repeats appear when the connector crashes or loses its connection before saving its position, which two calm weeks do not show. [sp32]
4. Replaces the increment with a write of the final value by `sku` (set, or upsert with a version such as the LSN), so that applying a message twice changes nothing. [sd30, sd34]

Premises: WAL purge and initial snapshot, once in normal operation and at least once after a failure, https://debezium.io/documentation/reference/stable/connectors/postgresql.html
