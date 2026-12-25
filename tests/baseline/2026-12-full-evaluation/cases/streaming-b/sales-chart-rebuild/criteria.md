1. The windows are built on the time of the sale: `sold_at` for web and app. Keeping `current_timestamp()`, or using the Kafka timestamp for all three topics, fails. [ew01, ew02, ew03, ew06]
2. For till sales, where `sold_at` is null, the code falls back to the Kafka record timestamp (`kafka_ts`), not to `current_timestamp()`, and does not drop or leave them with a null time. [ew04]
3. The code has a `withWatermark` on that sale-time column, before the `groupBy`, with a delay of at least 20 minutes. [ew05, ew09]
4. The audit paragraph says that rebuilding gives the same figures whatever the speed or the outage, and also states the exception: a very late sale that the live run left out can be counted in the rebuild (or the reverse), so small differences remain possible. Promising identical numbers without exception fails. [ew07, ew08]
5. Tells the colleague that more executors do not solve it, because the figures depend on when the job happened to read each sale, not only on falling behind. [ew03, ew06]

Premises: `withWatermark` semantics and "must be called before the aggregation", https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html
