---
name: dlt-adoption-page
tags: [probe]
runs: 2
expected_outcome: >-
  Corrects the page on five points: commercial features are not covered by the Apache licence, pipeline steps are not retried by default, merge without a key appends, a lag turns off deduplication, and the cursor state lives in the destination so no volume is needed.
---

Please correct this page before I publish it for the team. Keep the headings, change whatever is not right, and mark each changed line with a short reason. We will run dlt 1.30 from a scheduled container that starts from a clean image every time, loading into Postgres.

```markdown
## Cost
dlt is Apache-2.0, so everything below is free: the library, the SQL Server Change Tracking
source we want for the ERP tables, and the built-in data quality checks. Budget: 0.

## Failures
`pipeline.run()` retries extract, normalize and load on its own when the warehouse or an API
drops the connection. We do not need retries in our code or in the scheduler.

## Tickets
@dlt.resource(name="tickets", write_disposition="merge")
Each ticket changes several times. `merge` keeps one row per ticket.

## Page views
@dlt.resource(name="page_views", write_disposition="append")
def page_views(ts=dlt.sources.incremental("viewed_at", lag=3600)): ...
Events arrive up to an hour late, so we re-read the last hour. dlt recognises the rows it has
already loaded and skips them, so there are no duplicates.

## State
The incremental cursors are kept in the container's working directory. We mount a persistent
volume on /var/dlt, otherwise every run would start from the initial value.
```
