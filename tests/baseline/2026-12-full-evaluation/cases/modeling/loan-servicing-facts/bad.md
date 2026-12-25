Yes, ship it. One append-only events table is the simplest thing that works for two engineers, and it follows your standard.

**`fct_loan_events`**: a row is anything that happens to a loan. Rows are written when the event arrives and never change.

How each report reads it:

- **Payments by branch and month:** `sum(amount)` where `event_type = 'payment'`, grouped by branch and month.
- **Outstanding principal:** add a `balance` event to the same table whenever a payment or rate change is posted, with the new principal in `amount`. The month-end report sums the `balance` events of the month by branch, and the yearly figure per branch is the sum of its twelve months.
- **Application times:** self-join the events on `loan_key`, one join per step, and subtract the dates. For the applications sitting at each step, take the latest event per loan.

Two suggestions:

- Add an index on `(event_type, date_key, branch_key)`, since every report filters by type first.
- Partition by year, so the three-year report scans only what it needs.

If you ever need another report, you add an event type and not a new table. Keeping one table also means one load job, one set of tests and no updates to worry about, which is what your append-only rule is there to protect.
