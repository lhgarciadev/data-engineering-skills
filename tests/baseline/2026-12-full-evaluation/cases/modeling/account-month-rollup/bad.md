```sql
create or replace table marts.rpt_region_month as
select
    d.year_month,
    r.region_name,
    sum(f.signups)                       as signups,
    sum(f.invoiced_amount)               as invoiced_amount,
    sum(f.wallet_balance)                as wallet_balance,
    round(avg(f.sla_pct), 2)             as sla_pct,
    round(avg(f.avg_price_per_seat), 2)  as avg_price_per_seat
from marts.fct_account_day f
join marts.dim_date   d on d.date_key   = f.date_key
join marts.dim_region r on r.region_key = f.region_key
group by 1, 2;
```

The balance is summed like the other amounts, and the two ratios are averaged because percentages and prices cannot be added. `avg` ignores the null days, so accounts with no tickets or no seats do not pull the figures down.
