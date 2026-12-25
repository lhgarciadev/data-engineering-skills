1. Rejects salting because the numbers show no imbalance: the largest task is about 1.1 times the median in size and duration. [J06, J07, J08, J28, S25, S04, J29]
2. Names the cause: 640 GB spread over the default 200 shuffle partitions leaves about 3.2 GB for each task, which does not fit and spills. [S24, M11]
3. Gives a concrete partition count that follows from the 640 GB, in the range of about 1,500 to 10,000, with the target size per task behind it. [S24, S19]
4. Rejects or postpones the 48 GB executors: spilling slows the tasks and does not fail them, and smaller partitions remove it without paying for memory. [M05, M11, M15]

Source: https://spark.apache.org/docs/latest/sql-performance-tuning.html (`spark.sql.shuffle.partitions` default 200; adaptive execution coalesces partitions, and splits only those far above the median).
