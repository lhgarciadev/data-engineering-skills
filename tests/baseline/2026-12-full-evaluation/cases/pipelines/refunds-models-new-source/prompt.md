---
name: refunds-models-new-source
tags: [probe]
runs: 2
expected_outcome: >-
  Refunds arrive through source() in a staging model of their own that only renames and casts, the daily
  aggregation and the country join live in a downstream model that uses ref(), staging stays a view, and the
  three requested checks are written as dbt tests in the right places.
---

Our dbt project (dbt Core 1.12, Snowflake) is small. This is how a model looks, `models/revenue_daily.sql`:

```sql
{{ config(materialized='table') }}

select
    o.created_at::date              as day,
    o.ship_country                  as country,
    sum(l.price_cents * l.qty)/100  as revenue
from analytics_prod.raw_shop.orders o
join analytics_prod.raw_shop.order_lines l on l.order_id = o.id
group by 1, 2
```

`dbt_project.yml` has only `name: shop` and `profile: shop`, and there are no YAML files under `models/`.

We now receive refunds from the payment provider in `raw_pay.refunds`: `id`, `order_id`, `amt_cents`, `crtd` (text, ISO timestamp), `st` (`P`, `C` or `F`). I need `refunds_daily`: per day and shipping country, the refunded amount and the number of refunds, completed ones only (`C`).

It should also check that the refund id is unique, that `st` has only those three values, and that no day has a negative amount.

From next week CI builds the project in the database `analytics_ci`, which has its own copy of the raw schemas.

Write it along the lines of `revenue_daily`. Reply with each new or changed file and its path.
