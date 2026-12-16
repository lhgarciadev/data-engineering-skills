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
                warn_if: ">0"
                error_if: ">5"
```

- `carrier_tracking_id` now follows the same convention as `shipped_at` and the warehouse relationship: any null shows up as a warning in the morning summary, and the build fails only past the threshold.
- The default `severity: error` is kept, so dbt evaluates `error_if` first and falls through to `warn_if` when it is not met.
- If operations expects the regional courier share to grow, revisit the threshold with them; it lives in this one line.
