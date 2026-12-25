```python
import os
import time

import requests

BASE = "https://api.payments.example.com/v1"
MAX_ATTEMPTS = 31
WAIT_SECONDS = 10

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
    """Retry for a little over five minutes, long enough for a provider outage."""
    global TOKEN
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            r = session.request(method, BASE + path, json=payload, timeout=(5, 30),
                                headers={"Authorization": f"Bearer {TOKEN}"})
            if r.ok:
                return r.json()
            if r.status_code == 401:
                TOKEN = get_token()
            last_error = f"HTTP {r.status_code}: {r.text[:200]}"
        except requests.RequestException as exc:
            last_error = repr(exc)
        if attempt < MAX_ATTEMPTS:
            time.sleep(WAIT_SECONDS)
    raise RuntimeError(f"{method} {path} failed after {MAX_ATTEMPTS} attempts: {last_error}")


def send_adjustment(adj):
    return call("POST", "/adjustments", {"payout": adj["payout_id"], "cents": adj["cents"]})
```
