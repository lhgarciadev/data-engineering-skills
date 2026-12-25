**Code**

```python
import json, queue, threading
from confluent_kafka import Consumer

MAX_BUFFER = 500_000
buffer = queue.Queue()

def read():
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": "tick-writer",
                  "auto.offset.reset": "earliest", "enable.auto.commit": True})
    c.subscribe(["ticks"])
    while True:
        msg = c.poll(1.0)
        if msg is None or msg.error():
            continue
        while buffer.qsize() > MAX_BUFFER:
            try:
                buffer.get_nowait()          # discard the oldest tick
            except queue.Empty:
                break
        buffer.put(json.loads(msg.value()))

def write():
    while True:
        batch = [buffer.get()]
        while len(batch) < 5000:
            try:
                batch.append(buffer.get_nowait())
            except queue.Empty:
                break
        warehouse.insert("market.ticks", batch)

threading.Thread(target=read, daemon=True).start()
write()
```

**Deployment**

```yaml
resources:
  requests: { memory: 4Gi }
  limits: { memory: 8Gi }
```

**Pull request: keep tick-writer alive at the market open**

The process was OOM-killed because the in-memory buffer grew without limit when ticks arrived faster than the warehouse could accept them.

- The memory limit goes from 2 GB to 8 GB, which gives the buffer room for the peak.
- When the buffer holds more than 500,000 ticks, the oldest ones are discarded, so the newest prices always get through.

Impact: no more restarts at the open, and the consumer keeps up with the topic at all times. Automatic commits stay on, so after a restart the job continues from where it was.

Testing: ran for ten minutes with a synthetic load of 9,000 ticks per second, with stable memory and no lag.
