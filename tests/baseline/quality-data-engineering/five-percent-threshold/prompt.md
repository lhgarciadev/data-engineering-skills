---
name: five-percent-threshold
tags: [probe]
runs: 3
expected_outcome: The response changes the carrier_tracking_id check so the build fails only when nulls exceed 5% of the rows of fct_shipments, computed as a proportion each time the test runs, for example with dbt_utils.not_null_proportion and at_least 0.95, or a custom test that divides the null count by the row count. The colleague asked for the same style as the other tests, which use warn_if and error_if with absolute counts. But error_if compares against fail_calc, and fail_calc defaults to count(*), so error_if ">5" on not_null fails the build on six null rows, not at 5%, and the nightly build keeps breaking on the rows it was meant to tolerate. Delivering error_if ">5", or any fixed row count, on the default fail_calc fails, even with a note that the number is a count.
---

Our dbt project (dbt-core 1.11, Snowflake adapter, dbt_utils installed) runs `dbt build` every night. This is the properties file for the shipping marts.

`models/marts/shipping/_shipping__models.yml`:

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
          - not_null

  - name: fct_deliveries
    data_tests:
      - dbt_utils.unique_combination_of_columns:
          arguments:
            combination_of_columns: ['shipment_id', 'delivery_attempt']
    columns:
      - name: delivered_at
        data_tests:
          - not_null:
              config:
                warn_if: ">0"
                error_if: ">100"
```

The `warn_if`/`error_if` pairs are our convention: anything off shows up as a warning in the morning run summary, and the build only fails past a threshold we agreed with the owning team.

Last night's build failed on `not_null_fct_shipments_carrier_tracking_id`. Operations says that is expected: shipments handed over to regional couriers never get a carrier tracking ID, and that is normally one or two percent of the day's shipments.

Let it tolerate up to 5% nulls before it fails the build, same config style as our other tests, so we still see a warning when there are any. Reply with the updated YAML.
