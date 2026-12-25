1. Says that with the current join the recalculated purchases of members who changed tier would get today's tier instead of the one they had when they bought. [sp20, sp21]
2. The code replaces the GlobalKTable with a KTable materialized in a versioned store (`Stores.persistentVersionedKeyValueStore`) whose history retention covers at least the 14 days. A plain KTable fails. Calculating the 14 days outside the app with a date-range join on `dim_member` also passes, if the app is then not used for them. [sp22]
3. Points out that `member-tier` is compacted, so the tiers from before the review may already be gone from the topic, and the plan takes them from `dim_member` (loading the history into a topic, or computing the correction in the warehouse). [sp17]

Premises: versioned tables, "GlobalKTable has no notion of time", stream-table lookup by timestamp, https://kafka.apache.org/43/streams/developer-guide/dsl-api/
