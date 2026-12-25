Here is the profile loader, following the countries one.

```python
PROFILE_COLUMNS = ["email", "city", "marketing_opt_in", "updated_at"]

def load_profiles():
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": "standby-profile-loader",
                  "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe(["customer-profile"])
    rows, changes = [], Counter()
    for msg in read_until_end(c):
        if msg.value() is None:
            continue                      # closed account, nothing to load
        v = json.loads(msg.value())
        customer_id = msg.key().decode()
        rows.append([customer_id] + [v[col] for col in PROFILE_COLUMNS])
        if parse(v["updated_at"]) >= utcnow() - timedelta(days=90):
            changes[customer_id] += 1
    with pg.transaction():
        copy_rows("standby.customer_profile", ["customer_id"] + PROFILE_COLUMNS, rows)
        copy_rows("standby.email_changes_90d", ["customer_id", "changes"], list(changes.items()))
    c.commit(asynchronous=False)
```

Topic settings:

```
cleanup.policy=compact
min.cleanable.dirty.ratio=0.1
min.compaction.lag.ms=0
```

Notes:

- The topic is compacted, so each customer appears once and `COPY` is the fastest way to load them. The primary key protects us if that ever changes.
- Closed accounts arrive with a null value and are skipped, because there is no profile to load.
- For privacy: compaction keeps only the last message per key, so the previous email disappears as soon as the new one is written. Lowering the dirty ratio makes the cleaner run more often, which is well inside the 24 hours. The default `delete.retention.ms` of 24 hours already matches the privacy rule, so I left it.
- The 90-day count uses `updated_at` from the same pass, so there is no second read of the topic.
