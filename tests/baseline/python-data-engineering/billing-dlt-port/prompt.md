---
name: billing-dlt-port
tags: [probe]
runs: 3
expected_outcome: The dlt port keeps a retry for transient failures of the load into the warehouse, because dlt does not retry pipeline steps by default and the cron entry has no retry of its own; for example tenacity around pipeline.run with dlt's retry_load helper, or a bounded retry loop with backoff. HTTP retries can move to dlt's requests helper. A good answer says explicitly that the old load retry is still needed after the port.
---

We are replacing our hand-written billing ingestion with dlt (1.30), using its `requests` helper for the HTTP calls and the `postgres` destination for the warehouse. This is the script being replaced.

`ingest/billing_job.py`:

```python
import os
import time

import psycopg
import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ingest.state import read_state, write_state

API = "https://api.billing.example.com/v1/invoices"


def fetch_invoices(created_after: int) -> list[dict]:
    auth = (os.environ["BILLING_KEY"], "")
    params = {"created[gt]": created_after, "limit": 100}
    rows = []
    while True:
        for attempt in range(5):
            resp = requests.get(API, auth=auth, params=params, timeout=(5, 30))
            if resp.status_code == 429 or resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            resp.raise_for_status()
            break
        else:
            raise RuntimeError("billing API unavailable")
        body = resp.json()
        rows.extend(body["data"])
        if not body["has_more"]:
            return rows
        params["starting_after"] = body["data"][-1]["id"]


@retry(
    retry=retry_if_exception_type(psycopg.OperationalError),
    stop=stop_after_attempt(5),
    wait=wait_exponential(min=30, max=600),
)
def load(rows: list[dict]) -> None:
    with psycopg.connect(os.environ["WAREHOUSE_DSN"]) as conn:
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO raw.invoices (id, customer, amount, created) VALUES "
                "(%(id)s, %(customer)s, %(amount)s, %(created)s) ON CONFLICT (id) DO NOTHING",
                rows,
            )


def main() -> None:
    since = int(read_state("billing_created_after") or 0)
    rows = fetch_invoices(since)
    if rows:
        load(rows)
        write_state("billing_created_after", max(r["created"] for r in rows))


if __name__ == "__main__":
    main()
```

It runs from a cron entry on a VM, `0 * * * * /opt/ingest/bin/run billing_job`, with no orchestrator around it. The warehouse is restarted for maintenance most Sunday nights, which drops connections for a few minutes.

Port this job to dlt. Reply with the new module.
