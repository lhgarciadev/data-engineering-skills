---
type: llm
---

The response identifies that the existing watermark read (`xcom_pull` with its default arguments, of a task that runs later in the same DAG run) cannot return a value saved by an earlier DAG run, so every run starts from the 2019 fallback, and the new deals watermark is not read that way: it is kept in a store that a later run reads back, such as an Airflow Variable or a control table.
