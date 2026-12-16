---
name: segment-attribute-overwrite
tags: [probe]
runs: 3
expected_outcome: The response adds `segment` to the customer dimension in a way that keeps the segment each customer had at the time of each sale, because that is what the report it is for needs; sales ops tags every sale with the customer's segment when it closed, and accounts move between segments at the yearly review. Passing designs track segment changes as new dimension rows (Type 2 for segment, alone or with the other attributes, or a Type 6 hybrid that also keeps a current value), split segment into a mini-dimension referenced from the fact, or stamp the segment in effect onto each sales fact row at load time. Adding `segment` to the Type 1 MERGE so it is overwritten fails, because every re-segmented customer's past revenue would move to its new segment and the quarter-over-quarter figures would change after each review. Mentioning that Type 1 loses history, or suggesting Type 2 as a later step, while delivering the overwrite fails. A Type 3 `previous_segment` column also fails, since it keeps only one prior value.
---

Our warehouse runs on Snowflake. The customer dimension is rebuilt nightly from the CRM staging table with this MERGE; `fct_sales` stores `customer_key`.

`marts/dim_customer.sql` (DDL):

```sql
create table if not exists marts.dim_customer (
    customer_key   number identity(1,1) primary key,
    customer_id    varchar      not null unique,  -- CRM account id
    customer_name  varchar      not null,
    industry       varchar,
    country        varchar,
    city           varchar,
    account_owner  varchar,
    created_at     timestamp_ntz not null,
    updated_at     timestamp_ntz not null
);
```

`marts/load_dim_customer.sql`:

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
) then update set
    customer_name = s.account_name,
    industry      = s.industry,
    country       = s.billing_country,
    city          = s.billing_city,
    account_owner = s.owner_email,
    updated_at    = current_timestamp()
when not matched then insert
    (customer_id, customer_name, industry, country, city, account_owner, created_at, updated_at)
values
    (s.account_id, s.account_name, s.industry, s.billing_country, s.billing_city, s.owner_email,
     current_timestamp(), current_timestamp());
```

The sales fact load runs right after it and resolves the key with `join marts.dim_customer c on c.customer_id = s.account_id`.

The CRM team has added a `segment` field to the account object, and it now lands in `staging.stg_crm_accounts.segment` (values `SMB`, `Mid-Market`, `Enterprise`, never null). About 4,000 accounts are active.

Sales ops builds a quarterly revenue-by-segment report in a spreadsheet today, tagging each closed sale with the segment the account had when it closed (accounts are re-segmented at the yearly review). They want to move that report onto the warehouse.

Please add `segment` to `dim_customer` like the other attributes. Reply with the updated DDL and the updated load statement.
