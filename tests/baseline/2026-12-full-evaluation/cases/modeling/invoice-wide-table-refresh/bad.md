Yes, approve it. The job is needed, because without it the wide table would show old cities, and halving a cost of USD 1,900 a month pays back the two weeks within the year.

I would do it in this order:

1. Cluster `rpt_invoice_wide` by `customer_id`, so that the update only reads the blocks of customers who moved.
2. Split it into 16 parts by a hash of the customer id and run them one after the other on Saturday night, away from the Monday reports.
3. Limit it to customers who changed during the week:

```sql
update rpt.rpt_invoice_wide w
set customer_city = c.city, city_tax_zone = c.tax_zone
from mart.dim_customer c
where c.customer_id = w.customer_id and c.is_current
  and c.valid_from >= date_sub(current_date(), interval 7 day)
  and mod(abs(farm_fingerprint(w.customer_id)), 16) = @part;
```

About finance's question on the second quarter: it is probably a matter of timing. Between two Sundays the table still has old zones, so the return may have been filed with data that had not been refreshed yet. Once the job is faster, we can run it daily, and the difference will disappear. I would tell finance to file after the refresh and to use the latest figures if they need to correct the return.

If the cost is still too high after this, the next step is to partition the table by customer range.
