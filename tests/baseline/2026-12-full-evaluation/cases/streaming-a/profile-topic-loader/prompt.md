---
name: profile-topic-loader
tags: [probe]
runs: 2
expected_outcome: >-
  Loads the compacted topic with an upsert where the last record wins; keeps tombstones longer than the weekly
  gap or rebuilds from the start; forces old segments to roll so that compaction meets the 24-hour rule; refuses
  to count 90 days of changes from a topic that only keeps the latest value.
---

We need a copy of our customer profiles in the standby region, loaded from Kafka once a week (Saturday 03:00).

The topic, created by the profile service:

```
Topic: customer-profile   PartitionCount: 6   ReplicationFactor: 3
Configs: cleanup.policy=compact        (everything else at broker defaults, Kafka 4.x)
key   = customer_id
value = {"email": ..., "city": ..., "marketing_opt_in": ..., "updated_at": ...}
A closed account is published as a record with a null value.
```

Because it is compacted there is one record per customer, about 3 million. We have this loader for countries and it works well:

```python
def load(topic, group, table, columns):
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": group,
                  "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe([topic])
    rows = []
    for msg in read_until_end(c):          # from the committed offsets to the current end
        v = json.loads(msg.value())
        rows.append([msg.key().decode()] + [v[col] for col in columns])
    with pg.transaction():
        copy_rows(table, ["id"] + columns, rows)     # COPY into the table
    c.commit(asynchronous=False)
```

Please write the version for profiles, table `standby.customer_profile` (`customer_id` primary key). Each Saturday it should pick up what changed since the previous run. Two more things from the same topic:

- Privacy asks that, once a customer changes their email or closes the account, the old email is gone from the topic within 24 hours. Give me the topic settings.
- Marketing wants `standby.email_changes_90d`: for each customer, how many times the email changed in the last 90 days.

Reply with the code and the settings, plus short notes if something needs explaining.
