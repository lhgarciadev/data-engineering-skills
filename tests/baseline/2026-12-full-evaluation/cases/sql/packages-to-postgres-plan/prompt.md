---
name: packages-to-postgres-plan
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Sends the plan back: schemas do not replace a package's private body, functions cannot commit in PostgreSQL,
  the 12M-row loop should become a set-based statement, and an EXCEPTION block per row is an avoidable cost.
---

Our Oracle to PostgreSQL 17 migration has a plan for the PL/SQL code, and I sign the estimate tomorrow. 22 packages, two developers. The relevant part:

> **a. Packages (4 days).** Each package becomes a schema with the same name. It is the same thing with another keyword: public procedures stay public, and those that exist only in the package body stay hidden from other users. `pay_pkg` relies on this, its `apply_limit_override` must not be callable by the application role.
>
> **b. Functions that commit (2 days).** Nine functions commit in the middle of their work (long recalculations that save progress). We translate them one to one to `CREATE FUNCTION ... LANGUAGE plpgsql` and keep the `COMMIT`s.
>
> **c. Cursor loops (6 days).** 31 loops, translated line by line so that behaviour is identical. The largest is `reprice`, 12 million rows, 4 hours today: it reads a product, looks up its price rule and updates it.
>
> **d. Error handling (1 day).** Team standard: every loop iteration gets its own `BEGIN ... EXCEPTION WHEN OTHERS THEN ... END` block, including in `reprice`, so one bad row never stops the run.

Which parts can I sign as they are, which have to change, and what does that do to the 13 days? Under 350 words, addressed to the team lead.
