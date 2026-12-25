---
name: scan-bill-tripled
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer reads the table and says that analysts' ad-hoc queries moved the bill, not the data volume. It rejects
  archiving, LIMIT and the retry ban as savings, puts a hard cap on bytes first, and moves the analysts to a
  capacity with a ceiling or a smaller table, leaving the scheduled load alone.
---

Our BigQuery bill went from about $4,000 to $12,000 a month between June and November. We are on on-demand pricing at $6.25 per TiB. These are the monthly numbers I pulled:

| | June | November |
|---|---|---|
| Stored data (logical) | 212 TB | 215 TB |
| Bytes billed, scheduled ELT service account | 380 TiB | 390 TiB |
| Bytes billed, BI dashboards service account | 60 TiB | 62 TiB |
| Bytes billed, 45 analysts from notebooks | 210 TiB | 1,460 TiB |

Most notebook queries hit `web.events`: 140 columns, partitioned by `event_date`, no clustering. A typical one:

```sql
SELECT * FROM web.events
WHERE event_date >= '2026-01-01'
LIMIT 1000
```

The plan my manager wants to send out on Monday, in this order:

1. "We have too much data": archive everything in `web.events` older than 2023 to a cold bucket (two weeks of work).
2. Every notebook query must carry a `LIMIT`, 1,000 rows at most.
3. Turn off the notebooks' automatic retry, because a query that fails with an error is billed twice, and forbid re-running a query whose result is still cached, because that is billed again as well.
4. Remind the analysts to be careful.

Rewrite the plan as we should send it: keep, drop or replace each point with one sentence of reason, and say what goes live on Monday and what comes after. Under 300 words.
