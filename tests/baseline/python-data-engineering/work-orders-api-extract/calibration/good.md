`updated_after` is strictly-after, second-resolution, and the index lags 1 to 3 minutes, so starting exactly at the last seen `updated_at` skips late-visible work orders. I re-read a 10-minute overlap and drop the duplicates it creates by `id` before appending:

```python
STATE_KEY = "work_orders_updated_after"
OVERLAP = timedelta(minutes=10)

def run() -> None:
    wm = datetime.fromisoformat(read_state(STATE_KEY) or "2020-01-01T00:00:00+00:00")
    params = {"updated_after": (wm - OVERLAP).isoformat(), "page_size": 500}
    latest = {}
    while True:
        body = get_json("/v2/work_orders", params=params)
        for r in body["work_orders"]:
            latest[r["id"]] = r
        if not body["next_page_token"]:
            break
        params = {"page_token": body["next_page_token"], "page_size": 500}
    if latest:
        append_rows("raw.work_orders", list(latest.values()))
        write_state(STATE_KEY, max(r["updated_at"] for r in latest.values()))
```

Rows re-read across runs still repeat, so analysts read `raw.work_orders` through a view keeping the latest `updated_at` per `id` (ROW_NUMBER).
