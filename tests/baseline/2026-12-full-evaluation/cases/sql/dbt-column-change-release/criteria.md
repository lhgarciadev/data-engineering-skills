# dbt-column-change-release

1. No-go on point 1: this change needs `dbt run --full-refresh` on the model. States either that a normal run fails once a column is removed under the default setting, or that a normal run leaves the old rows as they were. (E-dbt-full-refresh, Q-dbt-merge). Source: https://docs.getdbt.com/docs/build/incremental-models
2. No-go on point 2: `unique_key` only updates rows that the run returns, and the `loaded_at` filter returns only new ones, so history keeps the old `session_source`. (Q-dbt-unique-key)
3. No-go on point 3: no `on_schema_change` mode fills the new column for existing rows. (E-dbt-schema-change). Source: same page
4. The replacement plan schedules the rebuild with the numbers given: about 2h50, tonight, finished before 09:00, with the hourly job paused or the build kept out of its way. (E-dbt-refresh-cost)
5. No-go on point 4: the four checks are dbt's generic tests (`unique`, `not_null`, `accepted_values`, `relationships`), so the service is not needed for them, whatever has been spent on it. (Q-dbt-tests)
