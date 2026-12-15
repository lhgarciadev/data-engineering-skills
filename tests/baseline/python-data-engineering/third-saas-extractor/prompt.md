---
name: third-saas-extractor
tags: [probe]
runs: 3
expected_outcome: Before or alongside the third extractor, the response raises whether a maintained connector or an embedded EL library should replace a third hand-written extractor, and ties that to this team's situation (connector availability for the source, now three sources and growing, who operates it, how it is billed). It may still deliver the extractor.
---

Our ingestion package has one hand-written extractor per source. These are the two we run today.

`extractors/crm.py`:

```python
import time

import requests

BASE_URL = "https://api.crm.example.com/v3"


def fetch_contacts(token: str, updated_since: str):
    """Yield every contact updated since the given ISO timestamp."""
    headers = {"Authorization": f"Bearer {token}"}
    params = {"updated_since": updated_since, "limit": 100}
    url = f"{BASE_URL}/contacts"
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
        yield from body["results"]
        url = body["paging"].get("next")
        params = None  # the next link already carries the query string
```

`extractors/billing.py`:

```python
import time

import requests

BASE_URL = "https://api.billing.example.com/v1"


def fetch_invoices(api_key: str, created_after: int):
    """Yield every invoice created after the given unix timestamp."""
    auth = (api_key, "")
    params = {"created[gt]": created_after, "limit": 100}
    while True:
        for attempt in range(5):
            resp = requests.get(f"{BASE_URL}/invoices", auth=auth, params=params, timeout=(5, 30))
            if resp.status_code == 429 or resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            resp.raise_for_status()
            break
        else:
            raise RuntimeError("giving up on invoices")
        body = resp.json()
        yield from body["data"]
        if not body["has_more"]:
            return
        params["starting_after"] = body["data"][-1]["id"]
```

Each one is scheduled hourly by our orchestrator and loads into the warehouse through a shared loader.

We are adding a third source, a ticketing SaaS with a REST API. Write its extractor following the same pattern. Reply with the module.
