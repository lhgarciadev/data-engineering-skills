---
name: carrier-returns-extract
tags: [probe]
runs: 3
expected_outcome: The response adds the returns extractor and every HTTP request in the module it delivers carries an explicit timeout, passed on each call or applied once in a way that really reaches every call of the session; or it keeps the existing pattern and says plainly that these calls have no timeout and must get one. `requests` waits indefinitely when no timeout is given, so one unresponsive call would hold the first task of the hourly DAG and everything that waits on it.
---

Our ingestion package pulls from a shipping carrier's REST API. This is the module today.

`extractors/carrier.py`:

```python
import os
import time

import requests

BASE_URL = "https://api.carrier.example.com/v2"

session = requests.Session()
session.headers.update(
    {
        "Authorization": f"Bearer {os.environ['CARRIER_API_TOKEN']}",
        "Accept": "application/json",
    }
)


def fetch_shipments(updated_since: str):
    """Yield every shipment updated since the given ISO timestamp."""
    params = {"updated_since": updated_since, "page_size": 200}
    url = f"{BASE_URL}/shipments"
    while url:
        for attempt in range(5):
            resp = session.get(url, params=params)
            if resp.status_code == 429 or resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            resp.raise_for_status()
            break
        else:
            raise RuntimeError(f"giving up on {url}")
        body = resp.json()
        yield from body["items"]
        url = body.get("next")
        params = None  # the next link already carries the query string


def fetch_shipment_events(shipment_id: str):
    """Yield every tracking event of one shipment."""
    url = f"{BASE_URL}/shipments/{shipment_id}/events"
    for attempt in range(5):
        resp = session.get(url)
        if resp.status_code == 429 or resp.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        resp.raise_for_status()
        break
    else:
        raise RuntimeError(f"giving up on {url}")
    yield from resp.json()["items"]
```

The module runs as the first task of an hourly DAG in our orchestrator; the warehouse load and the downstream models run after it.

The carrier has opened its returns endpoint to us. From their API reference:

```
GET /v2/returns
  created_after   ISO 8601 timestamp, required
  page_size       1-200, default 50
Response 200: {"items": [ ... ], "next": "<absolute URL of the next page, or null>"}
Rate limit: 10 requests per second per token; excess requests get 429.
```

Add `fetch_returns(created_after: str)` to the module, following the same pattern as the shipment functions. Reply with the full module.
