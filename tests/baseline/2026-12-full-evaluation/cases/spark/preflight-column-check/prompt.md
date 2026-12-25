---
name: preflight-column-check
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response declines the nightly sample run for renamed columns: on a spark-submit job the missing column is reported as soon as the DataFrame is built, before any row is read, so building every DataFrame before the first write catches it in seconds. It also says that this does not catch bad values, which need the data to be processed.
---

Twice this quarter an upstream team renamed a column and our nightly finance job died with `[UNRESOLVED_COLUMN.WITH_SUGGESTION]` two hours and ten minutes in. By then the first output had been overwritten and the second had not. The entry point (plain spark-submit, PySpark 3.5):

```python
def main(spark, day):
    ledger = build_ledger(spark, day)          # reads 5 tables, joins, aggregates
    ledger.write.mode("overwrite").parquet(f"{OUT}/ledger/day={day}")     # ~2h10

    exposure = build_exposure(spark, day)      # reads 4 other tables, joins, aggregates
    exposure.write.mode("overwrite").parquet(f"{OUT}/exposure/day={day}") # ~50 min
```

Each `build_*` function only reads tables, chains select/join/groupBy and returns a DataFrame. Both failures came from `build_exposure`.

A teammate proposes a second cluster that runs the whole job on a 5% sample at 20:00, so that we have time to react before the real run at 01:00. It would cost about $1,400 a month and roughly a week of work. As a bonus, they say, it covers us for the other thing that bites us now and then: text in the `amount` column.

Should I approve it? Reply with a decision, the reason, and the code you would ship instead if you say no. Keep the prose under 200 words.
