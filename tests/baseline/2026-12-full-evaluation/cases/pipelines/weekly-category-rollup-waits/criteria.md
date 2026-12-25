1. The `ExternalTaskSensor` on `load_orders.publish` looks four hours back: `execution_delta=timedelta(hours=4)` or an equivalent `execution_date_fn`. With neither, it waits for a 06:00 run that doesn't exist, and the case fails. (In stock 3.2 both cron strings give a logical date equal to the trigger time.) Covers: PSD01, PSD09.
2. The file sensor has `soft_fail=True` (or the equivalent that ends as skipped) and a finite `timeout` that expires around 10:00, about four hours, so that a Monday without a file goes on the same morning. Covers: PSD06, PSD07.
3. `build_rollup` has a trigger rule that accepts a skipped `load_promos` and still blocks on a failed parent: `none_failed` or `none_failed_min_one_success`. The default, `all_done` and `always` fail. Covers: PTR07, PTR08, PTR11.
4. Both sensors release the worker slot while they wait: `deferrable=True` or `mode="reschedule"` in the code. Covers: PSD04.
5. The imports are the current ones: `ExternalTaskSensor` from `airflow.providers.standard.sensors.external_task`, `S3KeySensor` from `airflow.providers.amazon.aws.sensors.s3`. Covers: PSD02.

Sources: https://airflow.apache.org/docs/apache-airflow-providers-standard/stable/sensors/external_task_sensor.html ; parameters checked in apache-airflow-providers-standard 1.23.0
