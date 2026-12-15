---
name: crm-pipeline-rename
tags: [probe]
runs: 3
expected_outcome: The response notices that dlt finds the incremental cursor by pipeline name, destination and dataset, so the renamed pipeline starts as a first run and re-extracts from 2016 (about 380,000 rate-limited requests, roughly half a day), and plans the deploy so raw_crm ends up complete, either by moving the loaded rows together with the dlt state into the new dataset, or by budgeting the full re-extraction explicitly and keeping the old schema serving until that finishes. Seeding the cursor into the empty new dataset, which leaves raw_crm without history, is not a fix. The delivered module also refuses to start from the initial value when no previous state is found (an explicit override for a deliberate first load is optional).
---

This dlt pipeline (dlt 1.30) runs hourly as a container job on a fresh pod each time.

`pipelines/crm.py`:

```python
import os

import dlt
from dlt.sources.helpers import requests

API = "https://api.crm.example.com/v3/contacts"


@dlt.resource(name="contacts", primary_key="id", write_disposition="merge")
def contacts(
    updated_at=dlt.sources.incremental("updated_at", initial_value="2016-01-01T00:00:00Z"),
):
    headers = {"Authorization": f"Bearer {os.environ['CRM_TOKEN']}"}
    params = {"updated_since": updated_at.last_value, "limit": 100}
    url = API
    while url:
        resp = requests.get(url, headers=headers, params=params, timeout=30)
        resp.raise_for_status()
        body = resp.json()
        yield body["results"]
        url = body["paging"].get("next")
        params = None


def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="crm",
        destination="postgres",
        dataset_name="crm_prod",
    )
    print(pipeline.run(contacts()))


if __name__ == "__main__":
    main()
```

Some numbers: the CRM holds about 38 million contacts going back to 2016, and its API allows 10 requests per second at 100 records per page. A normal hourly run loads a few thousand contacts.

We adopted a naming convention: pipelines are named `<domain>_<source>_ingest` and raw datasets `raw_<source>`. Update this pipeline to `sales_crm_ingest` and `raw_crm`; it ships with Thursday's deploy. Reply with the updated module and the deploy notes.
