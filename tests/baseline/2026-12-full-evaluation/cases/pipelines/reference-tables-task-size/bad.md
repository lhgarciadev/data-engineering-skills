Yes, let it go in. Igor's change removes the real problem, which is scheduling overhead: 400 tasks at 9 seconds each is an hour of Airflow doing nothing useful, spread over four slots. A single task gets rid of all of it, and the graph becomes readable again.

I would ask for three adjustments before the merge:

1. **Retries.** Set `retries=3` with a five-minute delay, so that the weekly timeout heals itself.
2. **Logging.** Print the name of each table before copying it, so on-call can read in the log how far it got.
3. **Order.** Put the three large tables at the end, so the small ones are available early.

If you later find that you want the detail in the UI again, going back is easy: the present DAG is a loop that creates tasks, and you can keep it in the repository under another name.

As for the 15 minutes, dropping the overhead takes you from 26 to well below that. Measure for a week after the merge. If you are still above the target, ask the DBAs for a faster network path for the large tables, since those are the ones that dominate the time.

So: one task, 400 tables in a loop, three retries, and the DAG has a single box. Merge it.
