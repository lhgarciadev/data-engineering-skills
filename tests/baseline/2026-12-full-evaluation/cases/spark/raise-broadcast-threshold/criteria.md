1. Refuses the 4 GB default for all jobs. [J05, J26]
2. Offers a bounded alternative: a hint on the small tables, or a limit in the order of 70 to 200 MB that covers store, calendar and product and leaves customer out. [J01, J02, J03, J04, J05]
3. Explains the damage with the numbers given: a table of 3.1 GB or more would have to be held in full by each of the 40 executors with an 8 GB heap, and it is first collected on a 4 GB driver, so expect out-of-memory errors or broadcast timeouts. Naming at least the executor side or the driver side with its size is required. [J05, J26, M13]
4. Uses growth as a reason: `dim_customer` gains 8% a month, so even a limit that works today stops being safe, while the three small tables stay bounded. [J05]

Sources: https://spark.apache.org/docs/latest/sql-performance-tuning.html ; the driver collects the relation first: `BroadcastExchangeExec`, https://github.com/apache/spark/blob/v4.3.0/sql/core/src/main/scala/org/apache/spark/sql/execution/exchange/BroadcastExchangeExec.scala
