---
name: loan-servicing-facts
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Does not ship the single events table. Proposes three facts: payments (one row per payment, insert only), balances (one row per loan per month or day, including loans with no activity) and applications (one row per application with a date per milestone, updated in place as an accepted exception to the append-only rule). Balances are never summed over time.
---

We service loans: 180,000 active loans, 2.1 million payments a year, 40,000 new applications a year. PostgreSQL warehouse, two data engineers. I plan to cover all the reporting with one table:

```sql
create table marts.fct_loan_events (
    event_id    bigint primary key,
    loan_key    bigint not null,
    branch_key  int not null,
    date_key    int not null,
    event_type  text not null,   -- submitted, underwritten, approved, funded, payment, rate_change
    amount      numeric(14,2)
);
```

Our warehouse standard says fact tables are append-only and never updated, and this table respects it.

The reports people asked for:

- Payments received, by branch and month.
- Outstanding principal by branch at each month end for the last three years. Every active loan counts, and around 15% of loans have no movement in a given month (payment holidays, disputes). The report also shows a yearly figure per branch.
- For applications: average days from submitted to underwritten to approved to funded, and how many are sitting at each step right now.

Can I ship the single table? Give me a verdict and the table or tables you would build. For each one, say in one sentence what a row is and when rows are written or changed. Under 300 words, no DDL needed.
