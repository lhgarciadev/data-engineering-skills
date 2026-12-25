---
name: load-library-and-source-framework
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Approves extracting the loader that already exists in six diverging copies, declines the generic connector
  framework that only one job would use, keeps job identity and business rules in the jobs, and pins the
  library to a tag that each job raises on its own.
---

Lena's pull request does several things at once and the team is split. Tell me which parts go in and which don't, with a reason for each, in 250 words.

We have seven Python jobs in separate repos. Four people.

- **Part A.** A new package `dp-load` with `parquet_to_redshift()` and the function that adds the audit columns. Today six of the jobs carry a copy of both. The copies are no longer the same: two of them have the fix for empty strings that become NULL, the other four don't, and that cost us an incident in October.
- **Part B.** In the same package, a `SourceFramework`: an abstract `Connector`, a registry and plugins found by entry point. The first and only plugin is Salesforce, for the `crm-ingest` job. Two weeks of work are done and she estimates three more. "Other sources will surely come."
- **Part C.** A `jobs.yaml` inside `dp-load` with the table names of each job and its row filters (for instance, `orders-export` drops test stores), so that everything about the jobs is in one place.
- **Part D.** The seven jobs depend on `dp-load` at `main`, so that a fix reaches all of them with the next image build.
