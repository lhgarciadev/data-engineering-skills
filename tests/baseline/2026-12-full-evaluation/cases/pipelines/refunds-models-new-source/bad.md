One new file, written like `revenue_daily`.

`models/refunds_daily.sql`:

```sql
{{ config(materialized='table') }}

select
    r.crtd::timestamp_ntz::date  as day,
    o.ship_country               as country,
    sum(r.amt_cents)/100         as refunded,
    count(*)                     as refunds
from analytics_prod.raw_pay.refunds r
join analytics_prod.raw_shop.orders o on o.id = r.order_id
where r.st = 'C'
group by 1, 2
```

For the checks, run this after the build; it returns one row for each problem:

`analyses/check_refunds.sql`:

```sql
select 'duplicate id' as problem, id::varchar as value
from analytics_prod.raw_pay.refunds
group by id having count(*) > 1
union all
select 'unknown status', st
from analytics_prod.raw_pay.refunds
where st not in ('P', 'C', 'F')
union all
select 'negative day', day::varchar
from analytics_prod.marts.refunds_daily
where refunded < 0
```

For CI, copy the two models and replace `analytics_prod` with `analytics_ci` in a `sed` step before `dbt run`:

```yaml
- run: sed -i 's/analytics_prod/analytics_ci/g' models/*.sql
- run: dbt run
```

`dbt_project.yml` needs no changes. I kept everything in one model, since the logic is short and a second one would only add another table to build. If more reports need refunds later, you can copy the join. Both models are tables, so the dashboards read them quickly.
