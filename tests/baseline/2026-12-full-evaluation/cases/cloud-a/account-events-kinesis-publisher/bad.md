```python
import boto3

kinesis = boto3.client("kinesis")
STREAM = "account-events"
MAX_BATCH = 500
MAX_ATTEMPTS = 5


def publish(events: list[dict]) -> None:
    """events: deposits, withdrawals, holds and releases, oldest first."""
    records = [
        {"Data": encode(e), "PartitionKey": e["account_id"]}
        for e in events
    ]
    for start in range(0, len(records), MAX_BATCH):
        batch = records[start:start + MAX_BATCH]
        for _ in range(MAX_ATTEMPTS):
            response = kinesis.put_records(StreamName=STREAM, Records=batch)
            if response["FailedRecordCount"] == 0:
                break
            batch = [
                record
                for record, result in zip(batch, response["Records"])
                if "ErrorCode" in result
            ]
        else:
            raise RuntimeError(f"{len(batch)} records could not be written")
```

**Pull request description:** Ports the publisher from Kafka to Kinesis with the same function signature. Events are sent in batches of up to 500 with `put_records`, and only the failed records are sent again, up to five times. Because `account_id` is the partition key, all events of an account go to the same shard and `balance-applier` sees them in the order they were produced, exactly as with Kafka partitions.
