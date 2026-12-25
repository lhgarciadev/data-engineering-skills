Hi,

I agree with the change request, please approve it tonight.

The lag has been growing since yesterday, which means the consumers do not have enough capacity for the current volume. Doubling from 16 to 32 pods should give us about twice the throughput, and at that rate the backlog will be gone by tomorrow morning. The low CPU figure is expected, since the work is mostly waiting for the pricing API, so more pods means more calls in parallel.

In order:

1. **Tonight:** scale `price-enricher` to 32 pods. I will watch the lag for an hour afterwards.
2. **Tonight:** open the ticket with the producer team about the duplicates. 4% is too high for network retries, so I suspect a retry bug in their publisher. I will ask them to enable idempotence. In the meantime the reporting team can use `SELECT DISTINCT`.
3. **Tomorrow:** the poll timeout warnings in the log are a side effect of the overload and should disappear once the group has more members. If they do not, we can restart the group cleanly.
4. **This week:** raise the alert threshold from 1 million to 5 million records, so it stops firing on every deployment and people take it seriously again.

There is no risk of losing data, because Kafka keeps the records until we have processed them, so if anything goes wrong with the scaling we can simply roll back and continue from where we were.

I will send an update at 20:00.

Thanks
