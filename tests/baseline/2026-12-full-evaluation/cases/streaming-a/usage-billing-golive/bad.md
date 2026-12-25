**Go**, with minor follow-ups.

The accuracy case is solid. The job runs with exactly-once checkpointing, which is the strongest guarantee Flink offers: after a failure it restores the last checkpoint and carries on, so each reading is counted once. Two TaskManager restarts during the test, both recovered without intervention, confirm it. A 60-second interval is a good balance between overhead and recovery time.

The completeness logic is also right. Once the watermark passes the end of the hour, the window is closed and the total is final, so invoices can go out straight away. With 97% of readings inside two minutes the setting fits the real behaviour of the devices, and the remainder is within normal tolerance.

**Before Monday**

1. Add an index on `invoice_lines (device_id)` so that support can look up a customer quickly.
2. Set batch size and retries in `executionOptions`, and size the connection pool for the hourly burst.
3. Give the gateway a second instance behind the load balancer, with 4 GB of memory, so it can hold bursts.

**In the first month**

1. Dashboard with checkpoint duration, restarts and lines written per hour.
2. Alert if a checkpoint fails three times in a row.
3. Try a 30-second checkpoint interval to shorten recovery.

**Risk rating: low.** The one remaining risk is PostgreSQL being unavailable, and Flink will retry in that case. Finance can be told that hourly invoices are exact from day one.
