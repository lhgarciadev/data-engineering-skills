```sql
-- load_fct_usage.sql
-- same pattern as load_fct_payment.sql, runs right after load_dim_account.sql
insert into mart.fct_usage (reading_id, account_sk, used_on, kwh)
select u.reading_id, a.account_sk, u.used_on, u.kwh
from staging.device_usage u
join mart.dim_account a
  on a.account_id = u.account_id
 and u.used_on between a.valid_from and coalesce(a.valid_to, date '9999-12-31');

-- readings whose account is not in the CRM export yet: keep them aside for review
create table if not exists mart.usage_rejected (like staging.device_usage);

insert into mart.usage_rejected
select u.*
from staging.device_usage u
where not exists (select 1 from mart.dim_account a where a.account_id = u.account_id);
```

```sql
-- load_dim_account.sql
-- no change needed: new accounts are inserted with valid_from = current_date
-- the night the CRM sends them, and usage from that day on will find them
```
