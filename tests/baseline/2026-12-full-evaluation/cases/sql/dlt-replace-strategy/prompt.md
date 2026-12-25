---
name: dlt-replace-strategy
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Chooses insert-from-staging: speed is not a constraint (11 minutes in a 4-hour window), staging-optimized
  drops the tables with their views and constraints, and PostgreSQL's transactional TRUNCATE does not protect a
  load that truncates first and inserts outside that transaction.
---

We need to pick one option and close this ticket today.

A nightly dlt pipeline reloads six related CRM tables into PostgreSQL 16 (`write_disposition="replace"`, no other setting, so dlt's default `truncate-and-insert` strategy). The run takes 11 minutes inside a 4-hour window. Sales dashboards and the support tool query the tables at night too, because of the Asia team. The BI team has 14 views on top of these tables, and `crm.contacts` has a foreign key to `crm.accounts`.

Last Thursday the run failed on the fourth table. Until someone reran it in the morning, three tables had the new data and the others were empty.

Comments on the ticket:

> **Mara:** Let's set `replace_strategy` to `staging-optimized`. It loads aside and then publishes, and it is almost as fast as what we have now. Best of both.
>
> **Teo:** We don't need to change anything. TRUNCATE is transactional in Postgres, it rolls back if the load fails. Thursday must have been a glitch, just add a retry.

dlt's third option is `insert-from-staging`, which its docs describe as the slowest of the three.

Which option, and what do I answer to Mara and to Teo? Under 200 words, plus the config line.
