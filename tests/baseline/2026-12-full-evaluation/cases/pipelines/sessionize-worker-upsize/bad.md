Approve **A** now and plan **B** for the next sprint.

A is a change you can make this afternoon and it stops the incidents today. With 256 GB per worker, the 90 GB of Parquet fits in memory with room to spare, and the other 60 DAGs benefit from the bigger machines too. At 5% growth a month you have more than a year before you need to look at it again. 2,900 a month is less than the engineering time a rewrite would take.

Meanwhile, tidy the function so that it uses less memory:

```python
@task(pool="heavy", execution_timeout=timedelta(hours=2))
def sessionize(ds=None):
    cols = ["visitor_id", "event_time", "channel", "user_agent"]
    df = pd.read_parquet(f"s3://lake-example/events/dt={ds}/", columns=cols)
    df["visitor_id"] = df["visitor_id"].astype("category")
    df = df.sort_values(["visitor_id", "event_time"])
    gap = df.groupby("visitor_id")["event_time"].diff() > pd.Timedelta("30min")
    df["session_no"] = gap.groupby(df["visitor_id"]).cumsum()
    # ... bot filter, channel attribution, session totals as today
    return sessions

@task
def load(sessions):
    write_partition("mart.sessions", sessions)

load(sessionize())
```

Give the `heavy` pool a single slot so that only one memory-hungry task runs at a time and the neighbours are left alone. Reading only the columns you need should cut memory by about half.

I would leave Snowflake and EMR out of it. Both mean rewriting 120 lines of pandas that work, and the second belongs to another team.
