Merging this, thanks. Going from 14 minutes to 40 seconds speaks for itself, and there is no reason for the other 69 jobs to keep paying for shuffles that they do not need.

Why I am comfortable with 4 GB:

- It is a maximum, not a target. Spark still picks the join strategy from the table statistics, so a job that does not benefit is not affected.
- Every dimension in your table fits under it, including `dim_customer`, which means that no job owner has to think about join strategies any more.
- Executors have 8 GB, so there is room for the largest dimension and the tasks next to it.

As a small addition, please raise `spark.sql.broadcastTimeout` from 300 to 1200 in the same change. The first broadcast of the customer table can take a few minutes, and we do not want jobs to fail while it is being sent.

Approved. Please announce it in the data channel so that teams can remove their own hints.
