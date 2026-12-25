---
name: meter-usage-load
tags: [probe]
runs: 2
expected_outcome: >-
  Matches each reading to the account version in force on the usage date with an end date that is excluded, loads readings of accounts the CRM has not sent yet against a placeholder account row that is completed in place later, and does not lose readings dated before an account's first version.
---

PostgreSQL 16. We are adding device readings to the energy mart. The account dimension has history:

```sql
create table mart.dim_account (
    account_sk  bigint generated always as identity primary key,
    account_id  text not null,
    tariff      text not null,
    city        text not null,
    valid_from  date not null,
    valid_to    date            -- start date of the next version; null on the open one
);
```

`load_dim_account.sql`, nightly, from the CRM export:

```sql
update mart.dim_account d set valid_to = current_date
from staging.crm_accounts s
where s.account_id = d.account_id and d.valid_to is null
  and (s.tariff, s.city) is distinct from (d.tariff, d.city);

insert into mart.dim_account (account_id, tariff, city, valid_from)
select s.account_id, s.tariff, s.city, current_date
from staging.crm_accounts s
where not exists (select 1 from mart.dim_account d
                  where d.account_id = s.account_id and d.valid_to is null);
```

`load_fct_payment.sql`, which runs right after it:

```sql
insert into mart.fct_payment (payment_id, account_sk, paid_on, amount)
select p.payment_id, a.account_sk, p.paid_on, p.amount
from staging.payments p
join mart.dim_account a
  on a.account_id = p.account_id
 and p.paid_on between a.valid_from and coalesce(a.valid_to, date '9999-12-31');
```

The new source is `staging.device_usage` (`reading_id`, `account_id`, `used_on`, `kwh`), one new batch per night. What we know about it:

- Devices without coverage upload up to 60 days after `used_on`.
- Field crews install a device the day the customer signs; the account shows up in the CRM export one to five days later.
- The first CRM export was loaded on 2025-01-01, so no account has a version before that date. The first batch goes back to 2024-10-01.
- Finance compares total kWh per night with the device platform, and reports kWh by the tariff the account had on the day of use.

Write `load_fct_usage.sql` in the style of the payment load, plus any change `load_dim_account.sql` needs. SQL only, with short comments.
