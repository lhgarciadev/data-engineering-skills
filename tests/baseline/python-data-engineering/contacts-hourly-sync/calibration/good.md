`ingest/contacts.py`, with one gap fixed: `modified_since` never returns deleted contacts (manual deletes, or the automatic one 30 days after unsubscribe), so they would stay in `raw.contacts` and the dashboard would keep counting them. A nightly reconciliation removes them.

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

Nightly job: page through `GET /contacts` without `modified_since`, collect every live id, and delete rows of `raw.contacts` whose id is not in that set.
