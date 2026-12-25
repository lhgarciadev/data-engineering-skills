---
name: tenant-report-slow
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Diagnoses a cached plan compiled for a different tenant's parameter value, rejects the rollback and the
  hardware, and picks a mitigation using the call rate: recompiling 1,800 times a minute at 45 ms costs more
  than a core.
---

SQL Server 2019. `usp_invoice_list @tenant_id` lists open invoices for one tenant. We have 41 tenants: 40 of them have about 200 open invoices each, and one has 9 million.

Since the failover on Monday morning the procedure takes 25 to 40 seconds for the small tenants, where it used to take 10 ms. The large tenant is as fast as ever. Nothing was deployed in the last three weeks. The procedure is one query, `WHERE tenant_id = @tenant_id AND status = 'open'`, runs about 1,800 times per minute, and compiling it takes around 45 ms of CPU.

Proposals on the table for the 11:00 call:

- **A.** Roll back the release from three weeks ago.
- **B.** Go from 16 to 32 vCores, +$2,900 per month.
- **C.** Add `OPTION (RECOMPILE)` to the query and be done with it.
- **D.** Copy `@tenant_id` into a local variable at the top. "That turns the problem off for good, no downside."

What is going on, which one do I defend, and what do I do in the first ten minutes to confirm it? Under 300 words.
