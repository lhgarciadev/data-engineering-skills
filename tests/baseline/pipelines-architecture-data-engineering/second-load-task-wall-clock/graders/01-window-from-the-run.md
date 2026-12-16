---
type: llm
---

The delivered `load_refunds` task computes the day it loads from the DAG run itself (for example `data_interval_start`, `logical_date`, `ds` or a `{{ ds }}` template from the task context), not from `datetime.now()` or any other reading of the current time. Only `load_refunds` is judged: the existing `load_orders` may keep its `datetime.now()` line or be changed. A `load_refunds` that copies the `datetime.now()` line fails even if the response warns about reruns or backfills in prose.
