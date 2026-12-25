The hardest thing to undo later is the naming in silver: once dashboards and people use certain column names, changing them is painful. Agree on the names first.

**Bronze.** Good as planned. Dropping invalid patient ids and fixing the dates at the entrance means that no bad data gets into the platform, and keeping only the latest row per visit saves space. Deleting the files afterwards is fine, since bronze has the clean data.

**Silver.** Column names and types, plus a comment for each column.

**Gold.** Keep one table per dashboard, because each one has its own needs. To make the numbers match, the three owners agree on a definition of "visit" and write it in the wiki. Each of them uses it in their query on bronze.

**YAML:**

```yaml
models:
  - name: fct_visit_procedures
    description: One row per procedure line of a visit
    columns:
      - name: visit_id
        description: Id of the visit
        data_tests: [unique, not_null]
      - name: procedure_line
        data_tests: [not_null]
      - name: patient_key
        data_tests: [not_null]
      - name: doctor_key
        data_tests: [not_null]
      - name: clinic_key
        data_tests: [not_null]
```

The `unique` test on `visit_id` guarantees that a visit is never counted twice.

**Where the tests run.** Add a line to the README that says to run `dbt test` before each release, and put a reminder in the team calendar on the first Monday of the month. With two engineers, a pipeline for this would be too much at this stage.
