---
name: clinic-lakehouse-layout
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Bronze keeps the raw data as received, silver cleans and validates it, and gold holds one shared visit fact with its dimensions that every dashboard reads, instead of three tables built from bronze. The dbt file tests uniqueness on visit and procedure line, tests the relations to the dimensions, and runs in CI before merge.
---

A chain of clinics, Databricks and dbt 1.10, two data engineers. Three dashboards show three different numbers of visits for the same month. This is the current plan for the rebuild:

- **Bronze:** load the export of the clinic system, drop rows with an invalid patient id, fix the date formats and keep the latest row per visit. The source files are deleted after the load to save space (the clinic system keeps no old exports).
- **Silver:** a copy of bronze with better column names.
- **Gold:** `dash_occupancy`, `dash_billing` and `dash_doctors`, each one built from bronze by the person who owns the dashboard.

And this is the only test in the project:

```yaml
models:
  - name: fct_visit_procedures   # planned: one row per procedure line of a visit
    columns:
      - name: visit_id
        data_tests: [unique, not_null]
      - name: procedure_line
      - name: patient_key        # dim_patient
      - name: doctor_key         # dim_doctor
      - name: clinic_key         # dim_clinic
```

It runs by hand when somebody remembers. About a third of the visits have more than one procedure.

Write the corrected plan: what each layer does, in two or three lines each, the corrected YAML file, and where the tests run. Tell me first which decision in the current plan would be the hardest to undo later.
