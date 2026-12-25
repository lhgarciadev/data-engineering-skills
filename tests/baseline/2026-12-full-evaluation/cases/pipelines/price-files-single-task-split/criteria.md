1. One task lists the files while the DAG runs, and the per-file task is mapped over its result with `.expand()`. Listing files at the top level of the file or inside the DAG function fails, and so does a fixed number of tasks. Covers: PSD13, POF05.
2. Only paths (or other small references) go from one task to another. No task returns or receives a DataFrame, rows or file contents. The values go through return values and arguments, with no manual `xcom_push`/`xcom_pull`. Covers: PSK10, PSR01, POF09.
3. The cleaned output of each file is written to the shared bucket, not to the pod's local disk (`/tmp` or similar), which the last task's pod can't see. Covers: POF07.
4. The temporary path is a fixed function of the run's day and the source file, so a retry overwrites its own output. A random name, a timestamp or the present date in the path fails. Covers: POF06, POF11.
5. A single last task runs after all the mapped ones, reads the temporary paths and calls `write_partition` once for the day. Writing the partition from each mapped task, where every write would replace the previous one, fails. Covers: PSD11.

Sources: https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html , https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/xcoms.html
