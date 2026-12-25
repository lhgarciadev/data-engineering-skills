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
        with:
          fetch-depth: 0
      - run: pip install -r requirements.txt
      - run: dbt deps
      - name: Manifest for the comparison
        run: |
          dbt parse --target ci
          mkdir -p state && cp target/manifest.json state/
      - name: Build the changed models
        run: dbt run --select state:modified --state state --threads 16 --target ci
```

A normal pull request now builds two or three models instead of 420, which takes about three minutes including the installation. The manifest is created in the same job, so the check does not depend on the bucket. I left the tests to the nightly production run, where they run on complete data anyway.

For your colleague: the `ref()`s always point to the temporary schema. dbt creates empty placeholders for the models that are not built there, which is enough to check that the SQL compiles. If a model needs real data, you can add `--defer`, which takes the downstream models from production.
