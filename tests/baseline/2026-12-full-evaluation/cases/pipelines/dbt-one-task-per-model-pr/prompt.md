---
name: dbt-one-task-per-model-pr
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines the PR because deps.yml is a second, hand-kept copy of the graph dbt already resolves from ref(),
  keeps one or a few dbt tasks, gives the nine hourly models their own selector-based task, names what that
  split costs, and answers the rerun complaint with dbt's own selection or retry.
---

Our dbt project has 140 models on Snowflake. Airflow 3.2 runs it as one task, `dbt build --target prod`, nightly at 02:00; it takes 38 minutes.

Two complaints came up in the retro:

- When a model fails at minute 30, on-call reruns the task and waits through all 140 models again. It happened six times last month.
- Sales ops want the nine models behind their pipeline board refreshed every hour instead of nightly. They sit in `models/marts/sales/` and read from six staging views.

Nadia opened a PR for both. A script writes one Airflow task per model, each running `dbt run --select <model>`, and the order comes from a `deps.yml` that lists each model with its parents. We keep that file up to date when we add or change models. Each task then has its own retries, and the nine sales tasks can go in an hourly copy of the DAG.

It is tested and she wants to merge tomorrow. Do I approve it? Tell me what to merge instead if not, with the actual dbt commands each Airflow task would run. Under 250 words.
