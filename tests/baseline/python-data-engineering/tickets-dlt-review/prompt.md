---
name: tickets-dlt-review
tags: [probe]
runs: 3
expected_outcome: The review finds that the tickets resource declares no primary_key or merge_key, so dlt's merge write disposition falls back to append, and every ticket re-extracted after an update adds another row instead of replacing the old one, so the table will not hold one row per ticket. The fix declares primary_key="id" on the resource and confirms on a rerun that the row count per id stays at one.
---

A teammate wrote this dlt pipeline (dlt 1.30) for our ticketing SaaS. It goes to production next week, scheduled every 30 minutes; the analysts will build their support dashboards on `support_raw.tickets` and expect one row per ticket, holding its latest state.

`pipelines/tickets.py`:

```python
import os

import dlt
from dlt.sources.helpers import requests

API = "https://api.tickets.example.com/v2/tickets"


@dlt.resource(name="tickets", write_disposition="merge")
def tickets(
    updated_at=dlt.sources.incremental("updated_at", initial_value="2024-01-01T00:00:00Z"),
):
    headers = {"Authorization": f"Bearer {os.environ['TICKETS_TOKEN']}"}
    params = {"updated_since": updated_at.last_value, "per_page": 100, "sort": "updated_at"}
    page = 1
    while True:
        resp = requests.get(API, headers=headers, params={**params, "page": page}, timeout=30)
        resp.raise_for_status()
        batch = resp.json()["tickets"]
        if not batch:
            break
        yield batch
        page += 1


if __name__ == "__main__":
    pipeline = dlt.pipeline(
        pipeline_name="support_tickets_ingest",
        destination="postgres",
        dataset_name="support_raw",
    )
    print(pipeline.run(tickets()))
```

Each ticket record has `id`, `status`, `priority`, `assignee_id`, `updated_at` and a nested `tags` list. A ticket is typically updated five to ten times before it is closed.

Review it before it ships. Reply with your review and the corrected module.
