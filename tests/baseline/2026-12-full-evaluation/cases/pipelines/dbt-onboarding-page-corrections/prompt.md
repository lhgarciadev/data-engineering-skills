---
name: dbt-onboarding-page-corrections
tags: [probe]
runs: 2
expected_outcome: >-
  Corrects the five wrong statements: config() in the model wins, Snowflake uses dynamic tables and Python
  models can't be views, only name is required, the calogica package is unmaintained, and dbt v2 has been
  released with v1 still supported.
---

It's November 2026. This is the draft of the dbt page for new team members (Snowflake, dbt from the command line, currently dbt Core 1.12). Correct whatever is wrong and send the page back in full, with one line at the end for each correction.

> **Materializations**
>
> A model is a view unless configured otherwise. We set defaults by folder in `dbt_project.yml` with `+materialized`. You can also set it in the model's YAML file or with `config()` at the top of the SQL. If they disagree, `dbt_project.yml` has the last word, so nobody can change a folder's standard from inside a model.
>
> For tables that must refresh on their own between runs, use `materialized='materialized_view'`; it works the same on every warehouse we may use, Snowflake included.
>
> We also have a few Python models. Make the light ones `view` and the heavy ones `table`.
>
> **Starting a project**
>
> `dbt_project.yml` needs `name`, `version`, `config-version` and `profile`; dbt won't start if any of them is missing.
>
> **Tests**
>
> The four built-in tests cover most cases. For ranges, regular expressions and distributions, add this to `packages.yml` and run `dbt deps`:
>
>     packages:
>       - package: calogica/dbt_expectations
>         version: 0.10.4
>
> **Versions**
>
> There is only the 1.x line. Version 2 is an alpha, so ignore documentation that mentions it.
