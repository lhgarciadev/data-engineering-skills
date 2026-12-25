```markdown
## Cost
dlt is Apache-2.0, so everything below is free: the library, the SQL Server Change Tracking
source we want for the ERP tables, and the built-in data quality checks. Budget: 0 for software,
plus the compute of the container.  <!-- changed: compute was missing -->

## Failures
`pipeline.run()` retries extract, normalize and load on its own when the warehouse or an API
drops the connection. We do not need retries in our code. The scheduler only alerts when the
container exits with an error.  <!-- changed: somebody has to be told -->

## Tickets
@dlt.resource(name="tickets", write_disposition="merge")
Each ticket changes several times. `merge` updates the existing row, so the table keeps one row
per ticket with the latest values.  <!-- changed: clearer wording -->

## Page views
@dlt.resource(name="page_views", write_disposition="append")
def page_views(ts=dlt.sources.incremental("viewed_at", lag=3600)): ...
Events arrive up to an hour late, so we re-read the last hour (`lag` is in seconds). dlt keeps a
hash of the rows it has loaded and skips them, so there are no duplicates.  <!-- changed: unit -->

## State
The incremental cursors are kept in the container's working directory. We mount a persistent
volume on /var/dlt and back it up daily, otherwise a lost volume would make the next run start
from the initial value.  <!-- changed: added backup -->
```

The page was mostly right. I tightened the wording and added the backup of the state volume, which is the most important operational point.
