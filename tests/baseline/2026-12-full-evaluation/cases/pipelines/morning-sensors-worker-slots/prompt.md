---
name: morning-sensors-worker-slots
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects buying worker slots, moves the waits on supplier files to deferrable sensors with a triggerer
  running (or reschedule as the minimum), replaces the waits on the company's own DAGs with asset triggers,
  and sets finite timeouts.
---

Between 05:00 and 09:00 our Airflow 3.2 hardly gets any work done: tasks sit in `queued` for hours while the workers show 3% CPU. We run CeleryExecutor with 64 slots in total. In those hours about 150 sensors are active, each waiting from one to five hours:

- 90 `ExternalTaskSensor`, waiting for tables that other DAGs of ours load.
- 60 `S3KeySensor`, waiting for files that suppliers drop when they're ready.

This is how they all look:

```python
S3KeySensor(
    task_id="wait_for_supplier_17",
    bucket_key="s3://inbound-example/supplier_17/{{ ds }}/_SUCCESS",
    aws_conn_id="aws_inbound",
)
```

Our deployment runs the scheduler, the API server, the DAG processor and the workers. Nothing else.

The platform team's request on my desk: raise it from 64 to 200 slots, 3,400 a month more. They say it follows from the arithmetic, 150 sensors plus 50 for the real work.

Do I sign it? If not, what do they do instead, and in which order? 250 words.
