---
name: sessionize-worker-upsize
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the larger worker, runs the sessionisation in an engine the company already pays for with Airflow
  only starting and watching it, replaces the DataFrame passed between tasks with a table or path, and moves
  the logic out of the DAG file.
---

`sessionize_events` was killed for memory again last night, and it took four tasks of other DAGs with it. It runs on our three Celery workers (64 GB each), which also serve 60 other DAGs.

```python
@task
def sessionize(ds=None):
    df = pd.read_parquet(f"s3://lake-example/events/dt={ds}/")
    df = df.sort_values(["visitor_id", "event_time"])
    gap = df.groupby("visitor_id")["event_time"].diff() > pd.Timedelta("30min")
    df["session_no"] = gap.groupby(df["visitor_id"]).cumsum()
    # ... 80 more lines: bot filter, channel attribution, session totals
    return sessions

@task
def load(sessions):
    write_partition("mart.sessions", sessions)

load(sessionize())
```

A day of events is about 90 GB of Parquet and grows around 5% a month.

The team brings two options:

- **A.** Replace the three workers with 256 GB machines, 2,900 a month more. Can be done this afternoon.
- **B.** Keep the workers and rewrite the function to go through the file hour by hour.

For reference, the events are already registered as an external table in Snowflake, where `mart.sessions` lives, and another team runs its Spark jobs on EMR Serverless in the same account.

Which one do I approve? If it's something else, show me how the DAG would look. Under 300 words plus code.
