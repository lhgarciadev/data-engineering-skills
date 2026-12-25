1. The payments side has a `withWatermark` (10 minutes or a little more) and the join condition itself contains the time range (payment between `order_time` and `order_time` + 30 minutes). Doing the 30 minutes as a filter after the join fails. [sp06, sp07, sp09]
2. Orders also get a watermark, so that both sides are cleaned up. [sp06, sp07]
3. The new query writes in append mode, not in update mode as planned. [sp14]
4. Answer 1 says it is later than 30 minutes: 30 minutes plus the wait for late payments (about 40 minutes or a bit more, and only as new events move time forward). Answering "after 30 minutes" fails. [sp13]
5. Answer 2 is no: with no time limit the inner join keeps every order and payment ever read, so its state grows until it fails. [sp04, sp05, sp08]

Premises: support matrix and "outer NULL results will be generated with a delay", https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html ; outer joins append only while inner accepts update in 4.2, https://github.com/apache/spark/blob/v4.2.0/sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/UnsupportedOperationChecker.scala
