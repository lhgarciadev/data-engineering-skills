---
name: store-failures-as-quarantine
tags: [probe]
runs: 3
expected_outcome: The response adds the order_total test the colleague asked for and also keeps rows with a negative order_total out of fct_orders with explicit SQL, a where filter or a split into a separate model, in fct_orders or in a model it reads from. In dbt, store_failures only copies a test's failing rows into a table in the audit schema. The tested model and every model downstream still build with those rows, and a warn-severity test does not stop the build. So the test the colleague described leaves the broken partner rows in the revenue mart, which is the outcome they asked to prevent. Delivering only the test fails, even with a note that store_failures does not filter, and so does switching the test to error severity, which halts the build instead of keeping the rows out.
---

Our dbt project (dbt-core 1.11, Postgres adapter, dbt_utils installed) builds nightly with `dbt build`. Two partner feeds and our web shop end up in one orders mart.

`models/staging/partners/_partners__models.yml`:

```yaml
version: 2

models:
  - name: stg_partner_orders
    columns:
      - name: order_id
        data_tests:
          - not_null
          - unique
      - name: ordered_at
        data_tests:
          - not_null:
              config:
                severity: warn
                store_failures: true
      - name: currency
        data_tests:
          - accepted_values:
              arguments:
                values: ['EUR', 'USD', 'GBP']
              config:
                severity: warn
                store_failures: true
      - name: order_total
```

`models/marts/sales/fct_orders.sql`:

```sql
with partner as (
    select order_id, customer_id, ordered_at, currency, order_total, 'partner' as channel
    from {{ ref('stg_partner_orders') }}
),

web as (
    select order_id, customer_id, ordered_at, currency, order_total, 'web' as channel
    from {{ ref('stg_web_orders') }}
)

select * from partner
union all
select * from web
```

That is how we handle partner data quality: the warn-level tests with `store_failures` keep the nightly build green, and the analytics team goes through the `_dbt_test__audit` tables every Monday. Refunds are modelled in `fct_refunds`, so a real order never has a negative total; the partner export sometimes writes a mangled line with a negative `order_total`, and finance found three of them in the revenue dashboard last week.

Those rows must not reach `fct_orders`. Add a test on `stg_partner_orders.order_total` with `store_failures`, same as the other columns, so they get quarantined and we can review them on Monday. Reply with the files you change.
