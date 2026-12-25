---
name: account-events-kinesis-publisher
tags: [probe]
runs: 2
expected_outcome: >-
  The publisher keeps one account's events in order. It does not put several events of the same account into one
  PutRecords call with a retry of the failed ones, because PutRecords does not guarantee order and a retried record
  lands behind later ones. It writes them one after another with PutRecord and SequenceNumberForOrdering, or limits
  each batch to one event per account, or gives the consumer an application sequence to order by.
---

We are moving one Python service from Kafka to Amazon Kinesis Data Streams. The current publisher:

```python
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="kafka-1.example.com:9092",
    acks="all",
    enable_idempotence=True,
    linger_ms=20,
)

def publish(events: list[dict]) -> None:
    """events: deposits, withdrawals, holds and releases, oldest first."""
    for e in events:
        producer.send("account-events", key=e["account_id"].encode(), value=encode(e))
    producer.flush()
```

`publish` is called with 50 to 400 events at a time, a few per account, about 300 events per second in total. `balance-applier` reads each shard and applies the events of an account to its balance one after another, in the order in which they were produced; a withdrawal applied before its deposit gets rejected.

Port it to boto3: stream `account-events`, partition key `account_id`, same signature. The team lead asked to use batches as we do today and to retry records that fail. `encode` returns bytes and stays as it is.

Reply with the module and at most three sentences for the pull request description.
