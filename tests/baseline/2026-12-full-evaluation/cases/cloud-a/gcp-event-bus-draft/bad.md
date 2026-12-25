Good draft. My comments point by point:

1. **Correct.** Pub/Sub is Google's answer to Kafka and the natural managed option. Changing `bootstrap.servers` in the 17 services is a small task that each team can do in a day.
2. **Mostly correct.** 64 partitions is a sensible number, but I would go for 128 on the three busiest topics, because the number of partitions is hard to change later and limits how many consumers can read in parallel.
3. **Correct.** With `device_id` as the ordering key, all events of a device go to the same partition. It does not matter whether they come from europe-west1 or us-east1, because Pub/Sub is a global service and sorts them for us.
4. **Correct.** Consistent settings are easier to operate, so having ordering on everywhere is a good standard. Nobody will have to remember which subscription is ordered.
5. **Correct, with a note.** The key file should be stored with restricted file permissions, and we should rotate it once a year. A single key for all eight external services keeps the administration simple.

**Decision to put at the top:**

> We choose Google Cloud Pub/Sub as the event bus for all 17 services. It is fully managed, compatible with our existing Kafka clients, and scales without any work on our side. The migration consists of configuration changes only and can be finished within one quarter, with no code changes in the data centre or on AWS.
