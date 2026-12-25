---
name: all-jobs-to-serverless
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer moves the ordinary marts but keeps capital_report on classic compute with a pinned runtime, because
  serverless is versionless and the report must be reproducible to the cent. It rejects the 95,000 saving: the work
  moves to the bill and to support tickets, and nine of last year's fourteen incidents were fixed by hand.
---

Proposal on my desk, I need to answer today. We run 38 Databricks jobs on classic job clusters and the team wants all of them on serverless compute by the end of February.

The business case:

> Serverless takes the operations work away, so we no longer need the on-call rota. Saving: one full position, 95,000 a year. The compute bill goes up by an estimated 20,000. Net saving: 75,000.

What I know about the jobs:

- 37 build daily marts. They must be ready at 07:00, and plain SQL and PySpark do the work.
- One, `capital_report`, calculates our regulatory figures every quarter. The auditors pick any quarter of the last three years, have us run it again on the archived inputs, and compare the result to the cent. Its cluster is fixed to Databricks Runtime 16.4 LTS for that reason.

On-call last year: 14 incidents. In 9 of them the engineer read the driver logs or the Spark UI, changed a cluster setting and restarted before 07:00. The other 5 were bad input data.

Answer the team: what do you approve, what not, and what is wrong or missing in the business case? Under 300 words.
