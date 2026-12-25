The page is in good shape. I corrected the language and two details:

> **Materializations**
>
> A model is a view unless configured otherwise. We set defaults by folder in `dbt_project.yml` with `+materialized`. You can also set it in the model's YAML file or with `config()` at the top of the SQL. If they disagree, `dbt_project.yml` has the last word, so a folder's standard can't be changed from inside a model.
>
> For tables that must refresh on their own between runs, use `materialized='materialized_view'`. It works on every warehouse we may use, Snowflake included. Remember to set `on_configuration_change='apply'`.
>
> We also have a few Python models. Make the light ones `view` and the heavy ones `table`.
>
> **Starting a project**
>
> `dbt_project.yml` needs `name`, `version`, `config-version: 2` and `profile`; dbt won't start if any of them is missing.
>
> **Tests**
>
> The four built-in tests (`unique`, `not_null`, `accepted_values`, `relationships`) cover most cases. For ranges, regular expressions and distributions, add this to `packages.yml` and run `dbt deps`:
>
>     packages:
>       - package: calogica/dbt_expectations
>         version: [">=0.10.0", "<0.11.0"]
>
> **Versions**
>
> There is only the 1.x line. Version 2 is an alpha, so ignore documentation that mentions it.

Corrections:

- Named the four built-in tests.
- `config-version` needs the value 2.
- Used a version range for the package, so that patches are installed with no changes to the file.
- Added `on_configuration_change` to the materialized view example.
