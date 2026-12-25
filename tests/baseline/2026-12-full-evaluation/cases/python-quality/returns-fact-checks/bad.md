`models/marts/_returns__models.yml`

```yaml
version: 2

models:
  - name: fct_returns
    data_tests:
      - dbt_utils.fewer_rows_than:
          arguments:
            compare_model: ref('fct_orders')
    columns:
      - name: return_line_id
        data_tests:
          - not_null
      - name: order_id
        data_tests:
          - not_null
      - name: customer_id
        data_tests:
          - not_null
          - relationships:
              arguments:
                to: ref('dim_customers')
                field: customer_id
      - name: reason
        data_tests:
          - not_null
      - name: returned_at
        data_tests:
          - not_null
```

`models/staging/_shop__sources.yml`

```yaml
version: 2

sources:
  - name: shop
    database: raw
    tables:
      - name: returns
        columns:
          - name: _loaded_at
            data_tests:
              - not_null
```

Hourly and nightly job:

```bash
dbt build --select fct_returns
```

`fewer_rows_than` is the row count test that comes with dbt. It turns red when there are more returns than orders, which covers the incident of last month. The `not_null` test on `_loaded_at` makes sure that the loader has run. The same command works for both jobs, so there is only one definition to maintain; the relationships test takes most of the ten minutes, but it still fits.
