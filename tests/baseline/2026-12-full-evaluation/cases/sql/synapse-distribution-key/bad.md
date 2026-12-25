Yes, go with `HASH(country_code)`.

The distribution column should match how people query the table. Every dashboard filters by country, so with this key each query goes straight to the distribution that holds that country and skips the rest. That is effectively partition pruning for free. The 44% country will be a bit slower, but it is also the one people expect to take longer.

```sql
WITH
(
    CLUSTERED COLUMNSTORE INDEX,
    DISTRIBUTION = HASH(country_code)
)
```

I looked at the alternatives. `customer_id` has 18 million values, which is far too many for 60 distributions and would create a lot of overhead. If the month filter turns out to matter more than the country filter, `HASH(order_date)` would be the next option to try.

**Before Monday:** nothing blocks the backfill. Create the table as above and start loading.

**Can wait:** the distribution column. If the dashboards are slow after the first weeks, run an `ALTER TABLE` to switch the key to `order_date` and compare. It is a tuning setting, so I would not spend design time on it now.
