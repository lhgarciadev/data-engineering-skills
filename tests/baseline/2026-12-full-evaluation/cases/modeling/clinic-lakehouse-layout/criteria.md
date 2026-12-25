1. Names the cleaning in bronze together with the deleted source files as the decision that cannot be undone: what is dropped there is gone, because the clinic system keeps no old exports. All other layers can be rebuilt. (covers LH-03)
2. Bronze keeps the data as received (all rows, original formats), and validation, date formats and deduplication move to silver. (covers LH-03, LH-04)
3. Gold (or the marts on top of silver) holds one shared visit fact with its dimensions, built from silver, and the three dashboards read from it. Three separate builds, or builds from bronze, fail. (covers MOD-17, LH-05)
4. The YAML tests uniqueness on the combination of `visit_id` and `procedure_line` (for example `dbt_utils.unique_combination_of_columns` or a surrogate key column), and no longer `unique` on `visit_id` alone. (covers LH-07)
5. The YAML has `relationships` tests for the three dimension keys, and the tests run automatically in CI or in the scheduled build, so that a failure blocks the merge or the publication. (covers LH-06, LH-07)

Sources: https://docs.databricks.com/aws/en/lakehouse/medallion (raw bronze, validated silver, dimensional model in gold), https://docs.getdbt.com/reference/resource-properties/data-tests (generic tests, `arguments` from 1.10.5), https://docs.getdbt.com/community/resources/viewpoint (version control, review and tests).
