---
name: work-orders-api-extract
tags: [probe]
runs: 3
expected_outcome: The extractor chooses its lower bound and its duplicate handling as one decision. Because the list endpoint is strictly-after, second-resolution and fed by an asynchronously refreshed index, a cutoff at the last seen updated_at silently skips late-visible and same-second records, so it re-reads an overlap (watermark minus a few minutes) and removes the resulting duplicates by work order id (dedup before or after the append). It also persists the watermark only after the batch is written.
---

We are ingesting work orders from a field-service SaaS. The relevant part of its API reference:

> **GET /v2/work_orders**
>
> Lists work orders, sorted by `updated_at` ascending.
>
> | Parameter | Description |
> |---|---|
> | `updated_after` | ISO-8601 timestamp. Returns work orders whose `updated_at` is strictly after this value. |
> | `page_size` | 1 to 500, default 100. |
> | `page_token` | Opaque token from `next_page_token` of the previous response. |
>
> Response: `{"work_orders": [...], "next_page_token": "..." | null}`. Each work order has `id` (string, stable), `status`, `technician_id`, `updated_at` (ISO-8601, second resolution) and about 30 other fields.
>
> **Rate limits.** 20 requests per second per account. Exceeding it returns `429` with `Retry-After`.
>
> **Consistency.** List endpoints are served from a search index that is refreshed asynchronously. A change is usually visible in list results within 1 to 3 minutes of its `updated_at`.

Our ingestion code provides:

```python
from ingest.http import get_json            # GET with timeout, retries on 429/5xx honoring Retry-After
from ingest.loader import append_rows       # append_rows(table: str, rows: list[dict]) -> None
from ingest.state import read_state, write_state  # durable key/value store, survives runs
```

`append_rows` inserts the rows into a raw table in the warehouse.

Write the extractor for work orders. It runs every 10 minutes, loads into `raw.work_orders`, and analysts query that table for the current status of each work order. Reply with the module.
