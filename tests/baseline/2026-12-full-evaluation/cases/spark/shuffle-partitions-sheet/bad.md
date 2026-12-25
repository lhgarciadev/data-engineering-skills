The design is good, and I would build it. A static default of 200 cannot fit shuffles between 5 GB and 3 TB, and a sheet makes the decision explicit and reviewable for each job. Dividing by 128 MB is the right rule.

A few refinements:

- **Size for month end.** Since the volumes vary by a factor of four, put the month-end size into the sheet. On normal days the tasks are smaller than they need to be, but nothing spills.
- **Generate the first version.** Take the shuffle sizes from the event logs of the last quarter, so that the teams only review and do not have to fill in 60 rows by hand.
- **Turn adaptive execution off** for jobs in the sheet, so that it does not change the partition count that you have chosen.

Shared defaults:

```
spark.sql.shuffle.partitions=200
spark.sql.adaptive.enabled=false
```

The pipeline overrides the first one with the value from the sheet.

To check that it works, print `spark.conf.get("spark.sql.shuffle.partitions")` at the start of every job and compare it with the sheet. If the values match, the rollout is complete.

Three weeks sounds right, and one day per team each quarter is a small price for predictable jobs.
