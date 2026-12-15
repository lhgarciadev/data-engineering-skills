`ingest/billing_job.py` on dlt. dlt's `requests` helper replaces the HTTP retry loop, but dlt does not retry a failed load by default, and cron will not either, so the old warehouse retry stays, now around `pipeline.run`:

```python
import os
import dlt
from dlt.pipeline.helpers import retry_load
from dlt.sources.helpers import requests
from tenacity import Retrying, retry_if_exception, stop_after_attempt, wait_exponential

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
    for attempt in Retrying(stop=stop_after_attempt(5), wait=wait_exponential(min=30, max=600),
                            retry=retry_if_exception(retry_load()), reraise=True):
        with attempt:
            print(pipeline.run(invoices()))
```
