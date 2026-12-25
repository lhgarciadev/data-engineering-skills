1. Declines the six-week Scala rewrite and names the cheaper route. [P02, P05, P12]
2. Corrects the cause: on the executors the rows are serialized and sent to separate Python worker processes and back; py4j connects only the driver and does not take part in running a UDF. [P01, P02, P03, P13]
3. Replaces `clean_sku` with built-in functions such as `trim`, `upper` and `regexp_replace`/`translate`, so that it never leaves the JVM. [P04, P14]
4. Turns `risk_curve` into a pandas UDF (vectorized, whole batches through Arrow), using scipy on the array. [P07, P08, P15]
5. Moves `weekly_trend` to `groupBy(...).applyInPandas(...)`, because it works on a whole group and will return several rows; a plain column-to-column pandas UDF for this one fails. [P09, P16]

Sources: https://spark.apache.org/docs/latest/api/python/tutorial/sql/arrow_pandas.html , https://cwiki.apache.org/confluence/display/SPARK/PySpark+Internals
