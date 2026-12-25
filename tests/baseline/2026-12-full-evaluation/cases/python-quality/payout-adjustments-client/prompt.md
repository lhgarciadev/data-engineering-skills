---
name: payout-adjustments-client
tags: [probe]
runs: 2
expected_outcome: >-
  Fails permanent 4xx responses at once, honours Retry-After, uses growing waits with jitter otherwise, sends one idempotency key per adjustment across its retries, and renews the token before it expires.
---

Forty worker processes use this client every night to send about 4,000 payout adjustments to our payments provider.

```python
import os
import time

import requests

BASE = "https://api.payments.example.com/v1"
session = requests.Session()


def get_token():
    r = session.post(f"{BASE}/oauth/token", timeout=(5, 30), data={
        "grant_type": "client_credentials",
        "client_id": os.environ["PAY_CLIENT_ID"],
        "client_secret": os.environ["PAY_CLIENT_SECRET"],
    })
    r.raise_for_status()
    return r.json()["access_token"]


TOKEN = get_token()


def call(method, path, payload=None):
    global TOKEN
    for _ in range(5):
        try:
            r = session.request(method, BASE + path, json=payload, timeout=(5, 30),
                                headers={"Authorization": f"Bearer {TOKEN}"})
        except requests.RequestException:
            time.sleep(10)
            continue
        if r.ok:
            return r.json()
        if r.status_code == 401:
            TOKEN = get_token()
        time.sleep(10)
    raise RuntimeError(f"{method} {path} failed")


def send_adjustment(adj):
    return call("POST", "/adjustments", {"payout": adj["payout_id"], "cents": adj["cents"]})
```

From the provider's reference:

```
POST /oauth/token   -> {"access_token": "...", "expires_in": 900}
POST /adjustments   Creates an adjustment. Each accepted request moves money.
                    Optional header Idempotency-Key: a repeated key within 24 h
                    returns the first response and creates nothing.
Errors  400, 404, 422  the request is wrong
        429  too many requests, Retry-After in seconds
        500, 502, 503, 504  temporary
        401  invalid or expired token. A client with 50 responses of this kind in an hour is locked.
```

The provider has outages of up to five minutes and the run should survive them; today it gives up after 50 seconds. Rewrite the client so that it does. Reply with the module only.
