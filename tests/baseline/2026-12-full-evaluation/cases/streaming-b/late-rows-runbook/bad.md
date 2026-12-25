> **Late rides**
> 1. Structured Streaming drops late data. Any ride that arrives more than 10 minutes behind the newest `requested_at` is dropped by both jobs, `rides_hourly` and `rides_live`. Example: the newest `requested_at` seen so far is 14:50 and a ride with `requested_at` 14:20 comes in. It is 30 minutes late, which is over the 10-minute limit, so it is not included in the 14:00 row in either of the two outputs.
> 2. The row for 14:00 to 15:00 appears in `rides_hourly` with the first micro-batch after 15:00, normally within a few seconds. If it is not there at 15:05, check the cluster and restart the job from its checkpoint.
> 3. The growth of the state in `rides_live` comes from the state store files. The watermark removes hours older than 10 minutes, but the old files stay on disk. Workaround: restart the job every month with a new checkpoint, outside peak hours. As an improvement, switch the state store provider to RocksDB, which handles large state better.
> 4. To know how many rides were left out, compare the hourly counts with the source by hand using the query in the appendix. Spark does not report rides that are dropped, so this check has to be done after each incident.

I corrected the wording in points 1 and 3 and left the rest, since the behaviour you describe is right.
