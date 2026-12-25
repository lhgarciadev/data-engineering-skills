---
name: index-request-approval
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not approve the batch without execution plans, rejects the status index (91% of rows) and the carrier_id
  index (already the prefix of an existing one), picks BRIN for the append-only 2.6B-row table, and picks GIN
  and GiST for containment and range overlap.
---

Can you approve this change request? It is scheduled for tonight on our PostgreSQL 16 production database.

Context: `shipments` has 420M rows and takes about 3,000 inserts per second at peak; the insert p95 is already close to our limit. `scan_events` has 2.6 billion rows, only ever receives inserts, and they arrive in time order. Existing indexes on `shipments`: the primary key on `shipment_id`, and `(carrier_id, status, created_at)`.

> **CR-2291: speed up slow pages**
>
> ```sql
> -- 1. monthly report: WHERE status = 'delivered'  (91% of all shipments)
> CREATE INDEX CONCURRENTLY ON shipments (status);
> -- 2. carrier page: WHERE carrier_id = $1
> CREATE INDEX CONCURRENTLY ON shipments (carrier_id);
> -- 3. daily audit: WHERE scanned_at >= $1 AND scanned_at < $2, one day at a time
> CREATE INDEX CONCURRENTLY ON scan_events (scanned_at);
> -- 4. special handling: WHERE attributes @> '{"fragile": true}'   (attributes is jsonb)
> CREATE INDEX CONCURRENTLY ON shipments (attributes);
> -- 5. dock planning: WHERE dock_window && tstzrange($1, $2)       (dock_window is tstzrange)
> CREATE INDEX CONCURRENTLY ON shipments (dock_window);
> ```
>
> The recent-shipments page filters only on `created_at`. No index needed there, `created_at` is already in the existing composite index.
>
> Reason: users say the pages are slow. Estimated size of index 3: 56 GB.

Give me your decision on each line and on the note about `created_at`, with the corrected statement where one applies. Keep it under 350 words.
