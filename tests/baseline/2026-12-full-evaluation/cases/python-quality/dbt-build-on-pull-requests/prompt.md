---
name: dbt-build-on-pull-requests
tags: [probe]
runs: 2
expected_outcome: >-
  Builds and tests only changed models and what depends on them, against the manifest of the last successful production run, with --defer so that references to unbuilt parents read production, and blocks the merge on failure.
---

Our pull request check builds the whole dbt project into a temporary schema and takes 55 minutes, for 420 models. A typical pull request changes two or three.

```yaml
name: dbt-pr
on: pull_request
jobs:
  build:
    runs-on: ubuntu-latest
    env:
      DBT_SCHEMA: pr_${{ github.event.number }}
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r requirements.txt
      - run: dbt deps
      - run: dbt build --target ci
```

The production job runs every night with `dbt build --target prod` and, when it succeeds, copies its `target/` folder to `s3://dbt.example.com/prod-artifacts/latest/`. The runner can read that bucket and the production schemas.

Get the check under ten minutes for a normal pull request without letting a broken downstream model through. Reply with the workflow and then answer my colleague in two or three sentences; the question was: "If we only build two models in the temporary schema, where do their `ref()`s to all the other models go?"
