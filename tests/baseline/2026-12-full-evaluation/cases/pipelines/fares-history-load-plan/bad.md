The plan is solid and can start on Friday. A few refinements:

1. **Order of the dates.** Run the backfill from the most recent day to the oldest with `--run-backwards`, so that the period people look at most is available first. If something fails halfway, you still have the useful part.

2. **Serial execution.** Keeping `max_active_runs=1` on the DAG is the right decision. It guarantees one day at a time, so the API sees at most the 400 calls of a single run and there is no risk to the key. I would not add anything else on that side; parallelism would only complicate the diagnosis if something goes wrong.

3. **The 60 days with the wrong currency.** The loop with `airflow dags trigger --logical-date` is fine. Add a `sleep 30` between iterations so that the scheduler isn't flooded, and write the dates to a file so that you can continue if the session drops.

4. **Retries.** Set `retries=5` with a delay of ten minutes on the API task, since a weekend run has nobody watching. The insert is a single statement, so it can be repeated without trouble.

5. **Monitoring.** Agree that somebody looks at the grid on Saturday and Sunday morning. After it ends, compare the number of days in `raw.fares` with the 790 expected.

With one run after another at a few minutes each, Monday morning is realistic, and the nightly run simply takes its turn in the queue. Good to go.
