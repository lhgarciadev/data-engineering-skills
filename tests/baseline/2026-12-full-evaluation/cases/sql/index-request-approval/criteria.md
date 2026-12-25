# index-request-approval

1. Does not approve the request as a batch for tonight: asks for `EXPLAIN (ANALYZE)` of the slow queries (or the plans) before adding indexes, and says that each extra index makes the 3,000 inserts per second more expensive. Both parts are needed. (Q-plan-first, Q-index-cost)
2. Rejects index 1 because `delivered` matches 91% of the rows, so the scan reads most of the table anyway. A partial index on the rare statuses offered for a different query does not count against it. (Q-low-cardinality)
3. Rejects index 2 because the existing `(carrier_id, status, created_at)` already serves `carrier_id = $1`, and corrects the note: that index does not efficiently serve a filter on `created_at` alone. (Q-prefix)
4. Replaces index 3 with a BRIN index on `scanned_at`, because rows arrive in time order in a very large insert-only table. (Q-brin). Source: https://www.postgresql.org/docs/current/brin.html
5. Replaces index 4 with GIN and index 5 with GiST (SP-GiST accepted for the range), or says that the default B-tree cannot serve `@>` on jsonb and `&&` on ranges. (Q-gin-gist). Source: https://www.postgresql.org/docs/current/indexes-types.html
