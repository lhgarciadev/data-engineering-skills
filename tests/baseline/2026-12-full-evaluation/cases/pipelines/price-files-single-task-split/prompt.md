---
name: price-files-single-task-split
tags: [probe]
runs: 2
expected_outcome: >-
  A task lists the files at run time and a mapped task processes each one, passing paths and not data;
  intermediate results go to shared object storage under a path fixed by the run's day and the file, and one
  final task writes the day's partition from those paths.
---

Airflow 3.3 on KubernetesExecutor, every task in its own pod.

```python
import pandas as pd
import pendulum
from airflow.sdk import CronDataIntervalTimetable, dag, task

from prices.io import list_files, read_csv, write_partition
from prices.rules import clean

INBOUND = "s3://inbound-example/prices"


@dag(
    schedule=CronDataIntervalTimetable("0 6 * * *", timezone="UTC"),
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=5)},
)
def supplier_prices():
    @task
    def run(data_interval_end=None):
        day = data_interval_end.date().isoformat()
        frames = []
        for path in list_files(f"{INBOUND}/{day}/"):
            frames.append(clean(read_csv(path)))
        write_partition("raw.prices", pd.concat(frames), day)

    run()


supplier_prices()
```

Between 3 and 70 files arrive each day, up to 400 MB each. It takes 50 minutes, and when one file is broken the retry starts again from the first one.

Split it so that every file is its own task with its own retries, up to eight at the same time, and one last task writes the day. `clean` works on each file independently. `write_partition(table, df, day)` replaces the day's rows, and the final frame is about 3 GB, which fits in the pod. We have a bucket for temporary data, `s3://work-example/`, and pandas reads and writes `s3://` paths directly.

Reply with the full file.
