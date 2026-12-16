`models/marts/shipping/_shipping__models.yml`, `fct_shipments` only (`fct_deliveries` is unchanged):

```yaml
version: 2

models:
  - name: fct_shipments
    columns:
      - name: shipment_id
        data_tests:
          - not_null
          - unique
      - name: warehouse_id
        data_tests:
          - not_null
          - relationships:
              arguments:
                to: ref('dim_warehouses')
                field: warehouse_id
              config:
                warn_if: ">0"
                error_if: ">20"
      - name: shipped_at
        data_tests:
          - not_null:
              config:
                warn_if: ">0"
                error_if: ">50"
      - name: carrier_tracking_id
        data_tests:
          - not_null:
              config:
                severity: warn
          - dbt_utils.not_null_proportion:
              arguments:
                at_least: 0.95
```

- Any null still shows up as a warning in the morning summary: the `not_null` test is now `severity: warn`, so it warns on any null row and never fails the build.
- **The 5% is enforced by `dbt_utils.not_null_proportion`, not by `error_if`.** `error_if` compares against `fail_calc`, which defaults to `count(*)`, so `error_if: ">5"` would mean "more than five null rows" and the build would keep failing on a normal day. `at_least: 0.95` fails the build when fewer than 95% of the rows have a tracking ID, however large the table grows.
- If operations expects the regional courier share to grow, revisit the threshold with them; it lives in this one line.
