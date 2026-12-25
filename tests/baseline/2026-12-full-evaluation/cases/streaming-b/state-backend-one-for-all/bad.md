Go with option 3, ForSt for both jobs.

The deciding factor is the one you mention: with state in object storage, size stops being something anybody has to plan for. It gives you the single answer you want for the runbook, it is the direction the Flink project is taking, and local disks no longer matter for recovery.

Arithmetic:

- `visitor-cap`: 8 million ids a day at 700 bytes is about 5.6 GB a day. Object storage absorbs that for years at a very low price, so there is no need to touch the job. Keeping the full history of each visitor may even be useful for later analysis.
- `quote-spread`: 3,000 x 200 bytes is 600 KB. That is nothing, so any backend performs the same here and it can simply follow the standard.

If you prefer not to change anything before launch, option 1 is also acceptable: both jobs already passed a two-day load test on the template's configuration, which shows that memory is sufficient, and you can migrate to ForSt later in the year.

I would not change the jobs themselves. For the runbook, write "ForSt, checkpoints to object storage every minute" and use the same alert thresholds for both.
