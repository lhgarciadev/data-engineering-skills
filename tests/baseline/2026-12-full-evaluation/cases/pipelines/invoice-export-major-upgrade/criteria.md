1. The dataset becomes `Asset` imported from `airflow.sdk` with the same URI; no import from `airflow.datasets` remains. Covers: PSC02.
2. The SubDAG becomes a TaskGroup in the same DAG, with no `SubDagOperator` and no nested `DAG`. Covers: PSR03.
3. `sla` and `sla_miss_callback` are gone from the file, and the two-hour page has a stated replacement: Deadline Alerts, named as experimental, or another concrete mechanism that notices a run that is late. Dropping the page without saying so fails, and so does replacing it with `execution_timeout` alone as if it were the same. Covers: PSK18, PSR23.
4. `none_failed_or_skipped` becomes `none_failed_min_one_success`. Covers: PTR08, PTR13.
5. The callback no longer refers to `State.SHUTDOWN`, which does not exist in Airflow 3, and still pages on failure through `on_failure_callback`. Covers: PSR22, PTR02.

Sources: https://airflow.apache.org/docs/apache-airflow/stable/installation/upgrading_to_airflow3.html , https://airflow.apache.org/docs/apache-airflow/stable/howto/deadline-alerts.html ; trigger rules and states compared in the apache-airflow 2.10.5 and apache-airflow-core 3.4.1 wheels
