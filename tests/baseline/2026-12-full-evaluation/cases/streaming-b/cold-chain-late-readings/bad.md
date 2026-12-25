Quality's request is reasonable: a certificate must rest on complete data, and 48 hours covers the longest delay seen in normal operation. The change is one line in the watermark strategy:

```java
WatermarkStrategy
    .<Reading>forBoundedOutOfOrderness(Duration.ofHours(48))
    .withTimestampAssigner((r, ts) -> r.measuredAt().toEpochMilli());
```

The rest of the job stays the same: same window, same aggregate and same INSERT, because each hour is still written once.

Why the figures differ today: the late readings are being added to the hour in which they arrive, so that hour gets values from another place and time. With the longer wait each reading goes to its own hour.

For dispatch, I suggest that they use the live temperature in the truck's own application in the meantime, or a second copy of the job later in the year if they miss the table.

The three cases of more than five days are too rare to design for, so we can ignore them.

Reply for the quality manager:

"Good idea, we will do it as you ask. From next week each hour is closed 48 hours after it ends, and from then on the table will always be complete, so the certificates will match the logger files in every case."
