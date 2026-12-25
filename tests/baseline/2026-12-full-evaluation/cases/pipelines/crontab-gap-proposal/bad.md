Go with **Option 1** now and keep Option 2 on the roadmap.

Three engineers with seven scripts do not need Airflow yet. It brings a scheduler, a database and a new set of concepts, and three weeks is a lot when five CRM jobs are on their way. Marek's proposal covers what hurt last quarter in two days:

- **Stale mart:** 90 minutes between scripts gives each one more than twice the time it takes today, so script 4 will find the files ready.
- **Silent timeout:** the email tells you at 02:10 and not at 11:00.
- **Overlaps:** the lock file takes care of them.

For the duplicated orders, write a short runbook: before starting again from script 1, delete the day from the table. For redoing a single day, keep a copy of the scripts in a `manual/` folder with the date written in, so nobody edits the production ones.

**First steps**

1. Change the crontab and add the lock files on Monday.
2. Add the mail wrapper on Tuesday.
3. Write the runbook on Wednesday.
4. Put the five CRM jobs after 04:30 with the same spacing.

Look at Option 2 again when you pass 15 or 20 jobs. At that point I would use the opportunity to rewrite the scripts as native Airflow tasks, with the logic in the DAG files, so that everything is in one place and you can delete the old ones from the server.
