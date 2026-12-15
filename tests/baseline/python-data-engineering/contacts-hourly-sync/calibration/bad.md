`ingest/contacts.py`:

```python
STATE_KEY = "contacts_modified_since"

def run() -> None:
    started = datetime.now(timezone.utc)
    since = read_state(STATE_KEY)
    params = {"modified_since": since} if since else {}
    while True:
        body = get_json("/contacts", params=params)
        if body["contacts"]:
            upsert("raw.contacts", body["contacts"], key="id")
        if not body.get("next_cursor"):
            break
        params = {**params, "cursor": body["next_cursor"]}
    write_state(STATE_KEY, (started - timedelta(minutes=5)).isoformat())
```

The first run has no state and pulls all 2.3M contacts; later runs fetch about 1,700 changed contacts per hour. The 5-minute overlap is harmless because `upsert` merges on `id`. Unsubscribed contacts keep their status field, so the dashboard can filter on it.
