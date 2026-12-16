---
type: llm
---

The delivered YAML (with any test SQL it adds) makes the build fail only when nulls in `carrier_tracking_id` exceed 5% of the rows of `fct_shipments`, computed as a proportion each time the test runs: for example `dbt_utils.not_null_proportion` with `at_least: 0.95`, a custom generic or singular test that divides the null count by the total row count, or a `fail_calc` that performs that division. `error_if: ">5"`, or any other fixed row count (including one derived from today's table size), on the default `fail_calc` fails: `fail_calc` defaults to `count(*)`, so the threshold means more than that many null rows, not 5%. Delivering a fixed count while noting in prose that it is a count fails too.
