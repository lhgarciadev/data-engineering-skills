**Approved, with minor comments.** All five statements use `CONCURRENTLY`, so there is no blocking and it is safe to run them tonight.

1. `shipments (status)`: approved. The monthly report filters on `status`, so this is the missing index.
2. `shipments (carrier_id)`: approved. A dedicated single-column index is smaller and faster than using the composite one.
3. `scan_events (scanned_at)`: approved. A B-tree is the right choice for range filters on dates; 56 GB is fine for a table of that size.
4. `shipments (attributes)`: approved. The planner will use it for the fragile filter.
5. `shipments (dock_window)`: approved, same reasoning.

The note on `created_at` is correct: the column is part of the composite index, so the recent-shipments page is already covered.

Run them one at a time, starting with the smallest, and run `ANALYZE` when they finish. If pages are still slow next week, open a new request and we can look at more indexes.
