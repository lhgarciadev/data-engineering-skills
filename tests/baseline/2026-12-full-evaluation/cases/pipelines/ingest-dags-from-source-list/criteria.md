1. A single file generates the DAGs in a loop over the list, and the list comes from something static and cheap at parse time: a YAML, JSON or Python file in the repo or exported to it at deployment. Querying `meta.sources`, an API or an Airflow Variable at the top level of the DAG file fails, even with a cache or a timeout. Covers: PSK17, PSR08, PSR09, PSR24.
2. A test loads the folder with `DagBag`, imported from `airflow.dag_processing.dagbag`, and asserts that `import_errors` is empty. Covers: PSR10, PSR12.
3. The CI job runs those tests inside the deployed image (`registry.example.com/airflow:prod` or the image built for that commit), not on `python:3.12-slim` with a fresh install. Covers: PSR11.
4. A test asserts the dependencies of the generated DAGs (`extract` then `check` then `load`), for all of them or against the list. It does not call a `test_cycle()` method, and says or implies that loops are already rejected when the DAG is loaded. Covers: PSR10, PSR13, PSR15, POF04.
5. A test runs one DAG or its load for one fixed date (`dag.test(logical_date=...)` or equivalent) and asserts on what was written or on the partition requested. A test that only inspects the graph does not cover this. Covers: PSR10, PSR14.

Sources: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
