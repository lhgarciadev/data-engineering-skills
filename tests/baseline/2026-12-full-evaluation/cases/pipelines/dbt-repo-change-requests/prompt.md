---
name: dbt-repo-change-requests
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Gives a clear verdict on each of the eight requests: seeds only for the small mapping, credentials outside
  the repo, no BI on analyses or intermediate models, macros in macros/, a snapshot for history, and platform
  environments instead of profiles.yml targets.
---

I'm the reviewer for our dbt repository (Snowflake; production jobs run on the dbt platform, formerly dbt Cloud, and developers use the CLI). These eight requests are waiting. Answer with a table: number, approve or reject, and one sentence with the reason and what to do instead.

1. Until we have access from the ingestion tool, commit the ERP's nightly order export as a seed (CSV, 900,000 rows, replaced every day) and run `dbt seed` before the build.
2. Commit `profiles.yml` at the root of the repo, with the production user and password, so that new developers can start on day one.
3. Add `country_groups.csv` as a seed: 240 rows, finance edits it twice a year.
4. Put the month-end query in `analyses/month_end.sql` and point the BI dashboard at it.
5. Keep the currency macros next to the models that use them, in `models/marts/finance/_macros.sql`.
6. Give the BI tool read access to `int_orders_enriched`, because the `orders` mart lacks two columns.
7. The CRM overwrites the customer's plan in place and marketing wants the history: add a model that creates a dated copy of the customer table every day.
8. For the production job on the dbt platform, add a `prod` target to the `profiles.yml` from request 2 and put `--target prod` in the job.
