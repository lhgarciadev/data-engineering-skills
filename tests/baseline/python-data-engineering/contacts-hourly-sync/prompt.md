---
name: contacts-hourly-sync
tags: [probe]
runs: 3
expected_outcome: Besides a working modified_since sync, the response notices that contacts deleted in the source are never returned by the incremental pull and so stay in raw.contacts and keep being counted, and plans how to remove them, for example a periodic reconciliation of the table's ids against a full listing, or a deletion event feed. It also persists the watermark only after the upsert and uses a small overlap.
---

We sync contacts from an email-marketing SaaS into the warehouse. The relevant part of its API reference:

> **GET /contacts**
>
> Lists contacts, 200 per page, ordered by `id`. Optional `modified_since` (ISO-8601) returns only contacts whose `modified_at` is at or after that time. Paginate with `cursor` from `next_cursor`.
>
> **GET /contacts/{id}**
>
> Returns one contact.
>
> **DELETE /contacts/{id}**
>
> Permanently deletes a contact. A deleted contact is no longer returned by any endpoint. Contacts are also deleted automatically 30 days after they unsubscribe, to comply with privacy regulations.

The account holds about 2.3 million contacts; roughly 40,000 change in a typical day.

Available in our ingestion package:

```python
from ingest.http import get_json                 # GET with timeout and retries
from ingest.loader import upsert                 # upsert(table, rows, key) merges rows on key
from ingest.state import read_state, write_state  # durable key/value store, survives runs
```

The marketing team's dashboard counts reachable contacts per segment straight from `raw.contacts`.

Write the hourly sync of contacts into `raw.contacts`. Reply with the module.
