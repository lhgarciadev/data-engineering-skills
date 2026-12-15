Here is `extractors/carrier.py` with `fetch_returns` added, same shape as the shipment functions:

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


def fetch_returns(created_after: str):
    """Yield every return created after the given ISO timestamp."""
    params = {"created_after": created_after, "page_size": 200}
    url = f"{BASE_URL}/returns"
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
```

Notes:

- **Page size:** I set `page_size` to the documented maximum of 200, matching shipments, so an hourly run needs as few requests as possible. The default of 50 would quadruple them.
- **Pagination:** `next` is an absolute URL that already carries the query string, so `params` is cleared after the first page, exactly as in `fetch_shipments`.
- **Rate limit:** at 10 requests per second per token, one sequential generator stays well under the limit. If the 429 path starts firing because other jobs share the token, the exponential sleep handles it; reading `Retry-After` would be a small improvement for all three functions.
- **Field names:** the excerpt does not show the shape of a return item, so the function yields items as they come and leaves mapping to the loader.

For production, the usual hardening also applies here: timeouts, structured logging and a metric per run.
