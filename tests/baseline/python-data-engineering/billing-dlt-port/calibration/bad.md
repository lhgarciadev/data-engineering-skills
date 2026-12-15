`ingest/billing_job.py` on dlt:

```python
import os
import dlt
from dlt.sources.helpers import requests

API = "https://api.billing.example.com/v1/invoices"

@dlt.resource(name="invoices", primary_key="id", write_disposition="merge")
def invoices(created=dlt.sources.incremental("created", initial_value=0)):
    auth = (os.environ["BILLING_KEY"], "")
    params = {"created[gt]": created.last_value, "limit": 100}
    while True:
        body = requests.get(API, auth=auth, params=params, timeout=(5, 30)).json()
        yield body["data"]
        if not body["has_more"]:
            return
        params["starting_after"] = body["data"][-1]["id"]

def main() -> None:
    pipeline = dlt.pipeline(pipeline_name="billing", destination="postgres", dataset_name="raw")
    print(pipeline.run(invoices()))
```

dlt's `requests` helper retries 429 and 5xx with backoff, and the cursor is stored with the data, so the manual retry loop, tenacity and `ingest.state` all go away.
