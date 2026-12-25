---
name: work-orders-change-capture
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the identity column because it misses updates, prefers Change Tracking to an unreliable updated_at, advances the marker only after the load is committed, and keeps it in a control table in the warehouse because the runner is disposable and the orchestrator changes in March.
---

Please approve or correct this design, it goes to the DBA this afternoon. I need the decisions with one sentence of reasoning each, 250 words at most.

Source: `dbo.WorkOrders` on our SQL Server 2019 production database, 60 million rows, about 200,000 changes a day.

```sql
CREATE TABLE dbo.WorkOrders (
    Id          bigint IDENTITY PRIMARY KEY,
    Status      varchar(20) NOT NULL,      -- open, assigned, done, invoiced
    AssignedTo  int NULL,
    ClosedAt    datetime2 NULL,
    UpdatedAt   datetime2 NULL             -- set by the web app; the mobile app and the nightly invoicing procedure do not touch it
);
```

The warehouse table feeds a report of open work per technician. The DBA is willing to enable database features if we ask now; later it means a change window.

Design:

1. Every 30 minutes, read `WHERE Id > :last_id`. `Id` is indexed and always grows, so it is safer than a date.
2. Save the new `last_id` right after the read, before the load, so a failing load does not read the same rows again.
3. Keep `last_id` in `state.json` in the job's working directory. The job runs in a container that the runner creates for each run. If that turns out to be a problem, we use a variable of our current orchestrator, which we leave for another product in March.
