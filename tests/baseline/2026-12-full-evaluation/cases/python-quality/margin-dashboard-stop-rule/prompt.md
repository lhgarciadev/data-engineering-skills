---
name: margin-dashboard-stop-rule
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Separates stopping the publication from showing the last good version, says that the second must be built (separate build and publish step), chooses per consumer (old figures with their date for the dashboard, nothing for the payout file), and makes age visible and someone responsible.
---

Please give me a decision I can put into the ticket, 250 words maximum.

`margin_daily` is dropped and rebuilt in place every night with `CREATE OR REPLACE TABLE`, and after that a job checks it (row count, total against the ledger). Two consumers read it:

- the management dashboard, opened at 08:00 by about 40 people. They look at trends; a figure from yesterday would be fine for most of them.
- a file for the bank at 09:00 with the commission payouts of the day, taken from the last day in the table. A wrong amount is paid out and has to be claimed back.

On two mornings in November the check failed and both consumers had already used the wrong numbers.

The team wants to add a circuit breaker: if the check fails, the DAG stops. As I understand it, the consumers then automatically keep getting the last good data, so nothing else has to be changed. I would like to approve that for both.
