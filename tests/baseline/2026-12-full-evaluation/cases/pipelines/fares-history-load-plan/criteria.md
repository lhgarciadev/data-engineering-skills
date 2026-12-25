1. Says the DAG's `max_active_runs=1` does not limit a backfill in Airflow 3, so the command needs its own `--max-active-runs` with a value (without it, up to 10 run at once). Covers: PSK12, PSR20, PIB14.
2. Does the quota arithmetic: 730 days at 400 calls is 292,000, about six days at 50,000 a day, so Monday is impossible; and sets a concrete throttle that respects the daily quota (date ranges per day, or a limit on runs or calls sized from it). Only recommending "a pool" without the numbers fails. Covers: PSK12, PSR16, PIB14.
3. Protects the nightly run while the history loads: leaves it a share of the calls or slots, through a separate pool, priority, a daily chunk that leaves room for its 400 calls, or a pause around 02:00. Covers: PSR21, PIB16.
4. Rejects step 2 because a run with those logical dates already exists and cannot be created again by a trigger; replaces it with `--reprocess-behavior completed` on a backfill of those dates, or with clearing the runs. Covers: PIB03, PIB09.
5. Says step 3 must delete or overwrite the day before inserting, or the 60 repeated days (and any retry) will be there twice. Covers: PIB01, PIB08, PIB10.

Sources: https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/backfill.html , unique constraint on (dag_id, logical_date): https://github.com/apache/airflow/blob/main/airflow-core/src/airflow/models/dagrun.py
