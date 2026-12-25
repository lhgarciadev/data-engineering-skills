---
name: ledger-and-spark-on-kubernetes
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer splits the proposal. Stateless Spark jobs on an open table format can move, if the platform team agrees
  to run and debug them, and can move back. The 3 TB ledger database does not go on a cluster whose nodes are replaced
  every week with nobody experienced in running databases there.
---

Our platform team runs a Kubernetes cluster for the web applications (four people, good at it) and proposes to put more on it, because "it is paid for already and these are just containers". I have to say yes or no in tomorrow's meeting.

1. **Nightly Spark.** 25 PySpark jobs with open-source Spark 3.5, reading and writing Iceberg tables on S3. They run on EMR today, from 01:00 to 04:00, for $5,200 a month. Nobody in the platform team has run Spark before. Failed jobs are handled by the data on-call, who uses the EMR console and logs.
2. **The ledger database.** PostgreSQL, 3 TB, eleven years of bookings, our system of record. On Amazon RDS today for $4,100 a month. It would become a StatefulSet with persistent volumes, using a community operator that nobody here has worked with.

About the cluster: nodes are replaced every Sunday with a new image, workloads are rescheduled at any time, and a Kubernetes upgrade takes place every four months.

Give me the position for the meeting: a decision for each of the two, the reason, and the conditions. Under 300 words.
