Two files change. `models/staging/partners/_partners__models.yml`:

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
        data_tests:
          - dbt_utils.accepted_range:
              arguments:
                min_value: 0
                inclusive: true
              config:
                severity: warn
                store_failures: true
```

`models/marts/sales/fct_orders.sql`, partner CTE only:

```sql
with partner as (
    select order_id, customer_id, ordered_at, currency, order_total, 'partner' as channel
    from {{ ref('stg_partner_orders') }}
    where order_total >= 0 or order_total is null
),
```

- `dbt_utils.accepted_range` with `min_value: 0` flags every row whose `order_total` is below zero. Zero stays valid (`inclusive: true`), so a fully discounted order is not flagged.
- Same config as the other partner columns: `severity: warn` keeps the nightly `dbt build` green, and `store_failures: true` writes the failing rows to a table named after the test in your `<target schema>_dbt_test__audit` schema, ready for the Monday review.
- **The test alone would not keep them out of the mart.** `store_failures` only copies the failing rows into the audit table; `stg_partner_orders` and `fct_orders` still build with them. The `where` in `fct_orders` is what removes them. It sits in the mart, not in staging, so the test still sees the rows and the audit table still holds them.
- A null `order_total` is not flagged by `accepted_range`. If you want nulls caught too, add a `not_null` test with the same config.
