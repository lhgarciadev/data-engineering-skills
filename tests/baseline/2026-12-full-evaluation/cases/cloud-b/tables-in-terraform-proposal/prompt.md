---
name: tables-in-terraform-proposal
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects moving tables into Terraform. Terraform keeps the account-level container and perimeter, dbt keeps
  the tables, because the same apply that changes a warehouse could drop history, and because the two change
  at different speeds with different reviewers. Assigns databases and schemas to one side with protection.
---

We are a data team of six on Snowflake. Terraform manages the account (warehouses, databases, roles, network policies, storage integrations) in the `platform-infra` repo: two platform engineers review it, CI applies on merge, about three changes a month. dbt builds our 210 models, 35 of them incremental models with history that goes back to 2018 and whose sources only keep 90 days. Analytics engineers merge 10 to 15 dbt changes a week.

One of our seniors wrote this proposal and wants my yes:

> **One source of truth.** Today it takes two tools to know what is in Snowflake. I propose that we declare all schemas, tables, views and columns as Terraform resources in `platform-infra`, generated from the current account with a script. dbt then only inserts data into tables that already exist. Benefits: everything is code in one place, `terraform plan` shows any difference between code and reality, nobody creates tables by hand, and we can rebuild the whole account from scratch with one `apply`. A column change becomes a pull request in `platform-infra` like everything else.

I like "everything as code" but I want a second opinion. Do we do it? Write the reply I will post under the proposal: decision, reasons, and who owns what from now on, object by object. 300 words max.
