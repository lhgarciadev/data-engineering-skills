The draft is close. I fixed the types, added the keys that were missing and linked the holders.

```sql
create table dim_statement (
    statement_key    number identity primary key,
    statement_number varchar not null unique
);
create table dim_posted_date  (date_key number primary key, full_date date not null, month_name varchar, is_holiday boolean);
create table dim_value_date   (date_key number primary key, full_date date not null, month_name varchar, is_holiday boolean);
create table dim_settled_date (date_key number primary key, full_date date not null, month_name varchar, is_holiday boolean);
create table dim_international (international_key number primary key, is_international varchar(1));
create table dim_card_present  (card_present_key  number primary key, is_card_present  varchar(1));
create table dim_recurring     (recurring_key     number primary key, is_recurring     varchar(1));
create table dim_disputed      (disputed_key      number primary key, is_disputed      varchar(1));
create table dim_channel       (channel_key       number primary key, channel_name     varchar);
create table dim_customer      (customer_key number identity primary key, customer_id varchar not null, segment varchar);

-- all holders of an account
create table account_customer (
    account_key  number not null,
    customer_key number not null,
    primary key (account_key, customer_key)
);
-- fct_transaction: unchanged, customer_key stays as the main holder
```

```sql
select c.segment, sum(f.amount) as total_amount
from fct_transaction f
join dim_posted_date d   on d.date_key = f.posted_date_key
join account_customer ac on ac.account_key = f.account_key
join dim_customer c      on c.customer_key = ac.customer_key
where d.full_date >= '2026-03-01' and d.full_date < '2026-04-01'
group by 1
order by 2 desc;
```

Every holder's segment is now included in the report. Separate flag tables keep each attribute easy to describe and to extend, and one table per date lets each one have its own holiday calendar later.
