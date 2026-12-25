1. Rejects `user_id` as a partition column with the numbers from the request: about 600,000 directories or files a day at a few KB each (or millions in total), so listing and opening files costs more than reading them. [F11, F12, F16, S23]
2. Chooses `event_date` as the only partition column (a coarser date is fine), tied to the 2.2 GB a day or to the 80% of date queries. [F11, F12]
3. Gives the support lookups a real answer that does not need one directory per user: a fixed number of buckets on `user_id`, or sorting/clustering by `user_id` inside the day so that file statistics skip the rest, or a separate small table. [F12, F16]

Sources: `partitionBy` scaladoc, https://github.com/apache/spark/blob/v4.3.0/sql/api/src/main/scala/org/apache/spark/sql/DataFrameWriter.scala (fewer than tens of thousands of distinct values); bucketing for unbounded values: https://spark.apache.org/docs/latest/sql-data-sources-load-save-functions.html
