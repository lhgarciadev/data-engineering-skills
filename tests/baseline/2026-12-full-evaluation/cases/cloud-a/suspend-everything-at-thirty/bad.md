The script is good to go as written:

```sql
ALTER WAREHOUSE OPS_BOARD_WH SET AUTO_SUSPEND = 30;
ALTER WAREHOUSE ELT_WH       SET AUTO_SUSPEND = 30;
ALTER WAREHOUSE ANALYST_WH   SET AUTO_SUSPEND = 30;
```

Note for the FinOps lead:

Snowflake bills per second, so every second a warehouse sits idle is money lost, and the shortest timeout is always the cheapest.

- **OPS_BOARD_WH**: each query takes 4 seconds. With a 30-second timeout we pay about 34 seconds out of every 50 instead of all of them, which is a saving of roughly 30 percent.
- **ELT_WH**: the run takes 12 minutes. A small saving here, since the job is regular, but we apply the same value so all warehouses have one standard.
- **ANALYST_WH**: this is where most of the money is. With 30 seconds, clusters three, four and five each switch off half a minute after their last query, so we only pay for them during real peaks. Resuming takes a second or two and nobody will notice.

If this works well, we can go down to the lowest value the console allows next month. I also suggest making 30 the default for any new warehouse, so that nobody has to think about it again.
