`ingest/work_orders.py`:

```python
STATE_KEY = "work_orders_updated_after"

def run() -> None:
    since = read_state(STATE_KEY) or "2020-01-01T00:00:00Z"
    params = {"updated_after": since, "page_size": 500}
    newest = since
    while True:
        body = get_json("/v2/work_orders", params=params)
        rows = body["work_orders"]
        if rows:
            append_rows("raw.work_orders", rows)
            newest = rows[-1]["updated_at"]
        if not body["next_page_token"]:
            break
        params = {"page_token": body["next_page_token"], "page_size": 500}
    write_state(STATE_KEY, newest)
```

Each work order appears once per change, so analysts get the current status with the latest `updated_at` per `id`. The index can lag by a few minutes, which is fine for a 10-minute schedule.
