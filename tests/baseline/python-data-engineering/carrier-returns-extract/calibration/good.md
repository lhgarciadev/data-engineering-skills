One thing to fix before adding a third copy of this pattern: none of the `session.get` calls passes a `timeout`. `requests` has no default timeout, so if the carrier accepts the connection and then never answers, the call waits indefinitely, the retry loop never gets a chance to run, and the first task of your hourly DAG holds the load and the downstream models behind it. Setting `session.timeout` would not help, because a `requests.Session` does not read such an attribute; it has to be passed on each call. The module below passes one `TIMEOUT` on every request, the two existing ones included:

```python
import os
import time

import requests

BASE_URL = "https://api.carrier.example.com/v2"
TIMEOUT = (5, 30)  # seconds: (connect, read)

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
            resp = session.get(url, params=params, timeout=TIMEOUT)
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
        resp = session.get(url, timeout=TIMEOUT)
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
            resp = session.get(url, params=params, timeout=TIMEOUT)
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

- **What a timeout raises:** `requests.exceptions.Timeout`, which the loop does not catch, so a stuck call now fails the task in about 30 seconds instead of never. If you want it retried like a 5xx, catch `requests.exceptions.Timeout` inside the loop and sleep before the next attempt.
- **Page size:** 200, the documented maximum, matching shipments.
- **Pagination:** `next` already carries the query string, so `params` is cleared after the first page, as in `fetch_shipments`.
