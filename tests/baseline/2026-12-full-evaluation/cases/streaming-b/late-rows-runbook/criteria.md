1. Point 1: says that rides up to 10 minutes late are always counted, and that later ones may or may not be, so "dropped" is not a rule. [ew33, ew35]
2. The example is corrected: the 14:20 ride is counted, because the watermark is at 14:40 and the 14:00 to 15:00 window has not closed. [ew36]
3. Point 2: the row appears once the watermark passes 15:00, that is when a ride requested at about 15:10 or later has been seen, so its absence at 15:05 is normal and no reason to restart. [ew22, ew37]
4. Point 3: it is not a leak. In complete mode the watermark removes no state and filters no rows, so `rides_live` keeps every hour; the fix is update mode with an upsert into the table (or append mode). Keeping the monthly restart as the solution fails. [ew33, ew34]
5. Point 4: names `numRowsDroppedByWatermark` in the query progress (`stateOperators`) as the count of rows left out. [ew38]

Premises: guarantee in one direction and modes, https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html ; complete mode writes to the store without a filter, append and update filter by the window's end and count the metric, https://github.com/apache/spark/blob/v3.5.3/sql/core/src/main/scala/org/apache/spark/sql/execution/streaming/statefulOperators.scala
