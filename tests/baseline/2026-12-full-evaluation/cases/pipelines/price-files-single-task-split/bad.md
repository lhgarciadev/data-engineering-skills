Each file is now its own task with three retries, and at most eight run in parallel.

```python
import uuid
from datetime import date

import pandas as pd
import pendulum
from airflow.sdk import CronDataIntervalTimetable, dag, task

from prices.io import list_files, read_csv, write_partition
from prices.rules import clean

INBOUND = "s3://inbound-example/prices"
FILES = list_files(f"{INBOUND}/{date.today().isoformat()}/")


@dag(
    schedule=CronDataIntervalTimetable("0 6 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_tasks=8,
    default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=5)},
)
def supplier_prices():
    @task
    def process(path, data_interval_end=None) -> pd.DataFrame:
        day = data_interval_end.date().isoformat()
        df = clean(read_csv(path))
        df.to_parquet(f"/tmp/{uuid.uuid4()}.parquet")  # local copy for debugging
        write_partition("raw.prices", df, day)
        return df

    @task
    def finish(frames):
        total = sum(len(f) for f in frames)
        print(f"{total} rows from {len(frames)} files")

    finish([process.override(task_id=f"process_{i}")(p) for i, p in enumerate(FILES)])


supplier_prices()
```

A few notes:

- The files are listed once when the DAG file is read, so the graph shows one box per file.
- `finish` receives the frames and logs the row count, which gives you a quick check each morning.
- A broken file only repeats its own task; the others are not touched.
- If pods run out of memory, raise the request in `executor_config` for `process`.
