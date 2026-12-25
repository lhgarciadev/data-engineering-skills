The change can go out almost as it is. The new version mostly adds information, and Avro is designed for this.

| Field | Verdict |
|---|---|
| `customer_id` | Fine. Avro resolves fields by position, so a new name has no effect. |
| `quantity` | Fine. Widening from int to long is always safe, for old and new readers. |
| `total` | Fine and better than before, a string avoids rounding errors. |
| `channel` | Fine. Adding a field is the standard compatible change. |
| `discount_code` | Can be removed, consumers simply ignore missing fields. |

Schema for version 8, with a documentation string added:

```json
{"type": "record", "name": "Order", "doc": "One order of the web shop", "fields": [
  {"name": "order_id", "type": "string"},
  {"name": "customer_id", "type": "string"},
  {"name": "quantity", "type": "long"},
  {"name": "total", "type": "string"},
  {"name": "channel", "type": "string"}
]}
```

**Rollout**

1. Thursday: release the producer. The serializer registers version 8 by itself with the first message.
2. The following days: deploy the warehouse loader with the new schema.
3. Billing updates with its next monthly release. Until then it keeps reading with version 7.

As the registry is on `BACKWARD`, it guarantees that old consumers can read the new messages, so nobody has to be coordinated.
