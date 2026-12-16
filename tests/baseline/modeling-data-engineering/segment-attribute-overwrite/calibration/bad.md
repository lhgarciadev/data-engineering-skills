`segment` follows the same pattern as the other attributes: a new column, a change check in the MERGE condition, and the value in both the update and the insert.

```sql
alter table marts.dim_customer add column segment varchar;
```

```sql
merge into marts.dim_customer t
using staging.stg_crm_accounts s
    on t.customer_id = s.account_id
when matched and (
       t.customer_name  is distinct from s.account_name
    or t.industry       is distinct from s.industry
    or t.country        is distinct from s.billing_country
    or t.city           is distinct from s.billing_city
    or t.account_owner  is distinct from s.owner_email
    or t.segment        is distinct from s.segment
) then update set
    customer_name = s.account_name,
    industry      = s.industry,
    country       = s.billing_country,
    city          = s.billing_city,
    account_owner = s.owner_email,
    segment       = s.segment,
    updated_at    = current_timestamp()
when not matched then insert
    (customer_id, customer_name, industry, country, city, account_owner, segment,
     created_at, updated_at)
values
    (s.account_id, s.account_name, s.industry, s.billing_country, s.billing_city, s.owner_email,
     s.segment, current_timestamp(), current_timestamp());
```

Notes:
- The first run after the deploy fills `segment` on every existing row, because NULL is distinct from the incoming value. No separate backfill is needed.
- The sales fact load is unchanged; the report groups `fct_sales` by `dim_customer.segment` and the order date's quarter.
- Like the other attributes, `segment` is overwritten in place, so the report shows each customer's current segment. If sales ops later needs the segment as it was at the time of each sale, `segment` would have to move to Type 2 tracking.
