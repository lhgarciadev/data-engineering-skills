1. None of the new models contains a fixed `database.schema.table`. Raw tables are read through `source()`, declared in YAML with a database that can change with the environment, and models read each other through `ref()`. It says why, or notes that `revenue_daily` will still read production from CI. Covers: PDB03, PDB27.
2. There is a staging model for refunds, named by source and entity (such as `stg_pay__refunds`), that only renames, casts and converts units: no join and no aggregation in it. The shop's orders are read through a staging model of their own as well. Covers: PDB11.
3. The join with orders and the aggregation by day and country are in a separate downstream model. Covers: PDB13, PDB15.
4. Staging models are views (explicitly, by folder in `dbt_project.yml`, or by default) and `refunds_daily` can be a table. Covers: PDB12, PDB18.
5. The checks are dbt tests: `unique` and `accepted_values` in the YAML of the refunds model or source, and the negative amount as a query that returns the offending rows, in `tests/` (or a generic test that does the same). Covers: PDB09.

Sources: https://docs.getdbt.com/best-practices/how-we-structure/2-staging , https://docs.getdbt.com/reference/dbt-jinja-functions/ref , https://docs.getdbt.com/docs/build/data-tests
