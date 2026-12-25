---
name: fares-history-load-plan
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Sends the plan back: the DAG's own limit does not bound a backfill, 292,000 calls need about six days of
  quota, the nightly run needs reserved capacity, days that already ran are redone with reprocess or clear and
  not a second trigger, and the append must become an overwrite first.
---

Omar wants to start this on Friday evening. Can you review it and tell me what has to change before he does? Numbered, one paragraph per point, only the points that matter.

`fares_daily` (Airflow 3.2, `CronDataIntervalTimetable("0 2 * * *", timezone="UTC")`, `max_active_runs=1`) went live 60 days ago. Each run asks the vendor's API for one day of fares, about 400 calls, and inserts them. The vendor allows 50,000 calls a day and cuts our key off for 24 hours if we go over. The nightly run has to be done by 04:00.

**Omar's plan**

1. Load the two years before the launch (730 days):

       airflow backfill create --dag-id fares_daily \
         --from-date 2024-10-01 --to-date 2026-09-30

   The DAG has `max_active_runs=1`, so it goes one day at a time and the API is safe.
2. The 60 days since the launch have the wrong currency; the fix is merged. Loop over them with `airflow dags trigger fares_daily --logical-date <day>` so that they run again.
3. The load task stays as it is:

       insert into raw.fares select * from stage.fares_api where fare_date = '{{ data_interval_start | ds }}'

4. It should all be finished by Monday morning. The nightly run stays on as usual.
