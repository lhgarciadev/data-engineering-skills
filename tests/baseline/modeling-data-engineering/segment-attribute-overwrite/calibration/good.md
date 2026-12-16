The report needs the segment each account had when a sale closed, and accounts change segment at the yearly review. An overwrite would move past revenue to the new segment, so `segment` is tracked as Type 2: a change closes the current row and adds a new one. The other attributes stay Type 1 and are overwritten on every row of the account.

```sql
alter table marts.dim_customer add column segment    varchar;
alter table marts.dim_customer add column valid_from date;
alter table marts.dim_customer add column valid_to   date;     -- exclusive; 9999-12-31 on the current row
alter table marts.dim_customer add column is_current boolean;
alter table marts.dim_customer drop unique (customer_id);     -- one row per account per segment period

-- one-off: segment as of today on existing rows (the CRM keeps no segment history)
update marts.dim_customer t set segment = s.segment, valid_from = '1900-01-01',
    valid_to = '9999-12-31', is_current = true
from staging.stg_crm_accounts s where t.customer_id = s.account_id;
```

```sql
-- 1. Type 1 attributes: overwrite on every row of the account
update marts.dim_customer t set
    customer_name = s.account_name, industry = s.industry, country = s.billing_country,
    city = s.billing_city, account_owner = s.owner_email, updated_at = current_timestamp()
from staging.stg_crm_accounts s
where t.customer_id = s.account_id
  and (t.customer_name is distinct from s.account_name or t.industry is distinct from s.industry
    or t.country is distinct from s.billing_country or t.city is distinct from s.billing_city
    or t.account_owner is distinct from s.owner_email);

-- 2. Segment changed: close the current row
update marts.dim_customer t set valid_to = current_date(), is_current = false,
    updated_at = current_timestamp()
from staging.stg_crm_accounts s
where t.customer_id = s.account_id and t.is_current and t.segment <> s.segment;

-- 3. New accounts and changed segments: insert the current row
insert into marts.dim_customer
    (customer_id, customer_name, industry, country, city, account_owner, segment,
     valid_from, valid_to, is_current, created_at, updated_at)
select s.account_id, s.account_name, s.industry, s.billing_country, s.billing_city, s.owner_email,
       s.segment, current_date(), '9999-12-31', true, current_timestamp(), current_timestamp()
from staging.stg_crm_accounts s
where not exists (select 1 from marts.dim_customer t
                  where t.customer_id = s.account_id and t.is_current);
```

Notes:
- The sales fact load must add `and c.is_current` to its join, or it duplicates every sale of a re-segmented account. Sales are loaded the night they close, so the current row is the one in effect.
- Sales already loaded keep their `customer_key`; until the first review after this deploy, all of them report under today's segment, since there is no earlier history to recover.
