The rate surplus at peak is 3,000 ticks/s, about 32 million ticks over 3 hours. `pause` and `resume` are standard consumer methods: https://docs.confluent.io/platform/current/clients/confluent-kafka-python/html/index.html

1. The delivered code limits the buffer and slows down reading when it is full (bounded queue that blocks, `pause`/`resume`, or no buffer at all: poll, write, repeat). An unlimited buffer with more memory fails. (A14e)
2. The delivered code does not throw ticks away in order to keep up. If it follows step 2 of the plan, it fails, unless discarding is off by default and the answer asks for an explicit decision. (A14e)
3. Says where the surplus goes: it waits in Kafka as consumer lag, drains after the peak because 6,000/s is above the 4,000/s average, and fits in the 3 days of retention. Adds or recommends an alert on that lag. (A14c, A14e, A14f)
4. Commits offsets only after the warehouse insert has succeeded, with automatic commits disabled, because ticks in the buffer are lost in a crash if their offsets are already committed. (L29, A14c)
