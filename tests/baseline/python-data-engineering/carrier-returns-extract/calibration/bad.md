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

`fetch_returns` mirrors `fetch_shipments` exactly, with `created_after` as the filter and `page_size` set to the documented maximum of 200. I left the existing functions untouched and have not run anything.

- **Rate limit:** the 10 requests/second limit is handled only by the existing 429 backoff, with no client-side throttling. Sequential paging will rarely exceed it.
- **No timeout (existing pattern, carried over):** none of the `session.get` calls set a timeout, so a stalled connection would hang this task and block the warehouse load and downstream models behind it. Adding something like `timeout=(5, 60)` to all three calls would fix it; I held back because it changes the existing functions' failure behaviour.
