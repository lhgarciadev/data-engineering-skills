The runbook is good and I would approve it with a few improvements. The recovery is short, it does not depend on tribal knowledge, and the trick with the `uid` is an elegant way to skip the backlog.

Suggestions, in order of importance:

1. **Backup.** Since the job cannot process while its state is copied, the time of the savepoint matters. 02:00 is a good choice because there is little traffic. In peak season I would add a second one at 14:00 with the same pause of the producers, if the depots can accept 6 minutes without scans.

2. **Step 2 and 3.** Keep them. For the screens, being live in two minutes is worth more than processing old scans, and the counts come back from the savepoint, so nothing is lost. Add the exact command:

   `flink run -d -s <savepoint-path> --allowNonRestoredState parcel-counts.jar`

3. **Retention.** 12 hours is sufficient, because the job always starts with the newest scans and does not read old ones. You could even lower it to 6 hours to save disk.

4. **Step 4.** Correct, there is nothing to do in PostgreSQL. The rows already written are not touched and the new ones have a later `written_at`, so the history is complete.

5. **Practice.** Run the procedure once in staging before the season and write down how long each step takes. Add the names of the two people on call and a link to the job's dashboard.
