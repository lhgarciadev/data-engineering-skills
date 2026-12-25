**Go with option 3, Debezium into Kafka.** Reading the transaction log is the only approach that is truly complete, and it gives near real-time data, which the business will ask for sooner or later. One of you already knows it, so the learning curve is small. Start with a three-broker cluster and one connector.

**While you build it, use option 1.** `invoice_id` is indexed and strictly increasing, so it cannot skip rows or be affected by clock problems. It is the safest watermark you can have, and it covers the 60,000 daily changes.

**Option 2** is a reasonable fallback. The application sets `updated_at` on every save, and a monthly script is an edge case that you can ignore or fix by hand when someone notices a difference.

**Change Tracking** adds overhead to a busy billing table, and it is one more thing the DBA has to maintain, so I would leave it off.

**The draft task is fine.** Saving the position first is a good pattern, since it keeps runs independent and a slow load does not hold up the next one. Add two retries for transient errors.
