Before a third hand-written extractor: with three sources and more coming, check whether a maintained connector already exists for this ticketing SaaS, either an embedded EL library such as dlt or a managed connector service. If one exists, the remaining questions are who operates it and how it is billed (rows synced versus your own maintenance time). If there is none, here is `extractors/tickets.py`, same shape as the other two:

```python
import time
import requests

BASE_URL = "https://api.tickets.example.com/v2"

def fetch_tickets(token: str, updated_since: str):
    headers = {"Authorization": f"Bearer {token}"}
    params = {"updated_since": updated_since, "per_page": 100}
    url = f"{BASE_URL}/tickets"
    while url:
        for attempt in range(5):
            resp = requests.get(url, headers=headers, params=params, timeout=(5, 30))
            if resp.status_code == 429 or resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            resp.raise_for_status()
            break
        else:
            raise RuntimeError(f"giving up on {url}")
        body = resp.json()
        yield from body["tickets"]
        url = body.get("next_page")
        params = None
```
