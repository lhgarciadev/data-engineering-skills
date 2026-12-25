**Approved for all 38 jobs, with the end of February as the date.**

The business case is convincing. Serverless compute means that Databricks runs the infrastructure, so incidents of the kind we had last year will no longer be ours. Of the 14 incidents, 9 were about cluster settings, and there are no cluster settings any more. We can therefore close the on-call rota on 1 March and use the position elsewhere. A net saving of 75,000 is a good result for two months of work.

Some remarks on the jobs:

- **The 37 daily marts** can move in one weekend. They are plain SQL and PySpark, so nothing has to change in the code.
- **`capital_report`** should move as well. Keeping one classic cluster only for a job that runs four times a year would mean maintaining two platforms. If the auditors ask for a stable environment, the team can select a fixed serverless environment version, which gives the same guarantee as the LTS runtime today.

What is missing in the business case: training costs for the team, about 3,000, and a budget alert, because the bill will vary more from month to month than it does now.

Please send me the migration schedule by Friday. I would like to see the marts first and `capital_report` last, before the first-quarter figures are due.
