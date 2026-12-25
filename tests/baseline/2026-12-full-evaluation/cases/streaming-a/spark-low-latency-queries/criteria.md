Verified for Spark 4.3.0: https://spark.apache.org/docs/latest/streaming/real-time-mode.html (modes table, requirements, supported and unsupported queries, sinks) and https://spark.apache.org/docs/latest/streaming/performance-tips.html (Continuous Processing marked experimental).

1. Uses the continuous trigger for none of the four and gives a true reason: still experimental or legacy, at-least-once only, or limited to map-like queries. (A12, A22)
2. Puts both Q1 and Q2 on Real-time Mode (`trigger(realTime=...)`), treating `dropDuplicates` as supported on 4.3. Sending Q2 to another engine because Real-time Mode is stateless only fails. (A12, A22)
3. The code for Q1 and Q2 sets `outputMode("update")`, writes through the Kafka sink and does not use `foreachBatch`. (A12)
4. Does not run Q3 on Real-time Mode or the continuous trigger: it says stream-stream joins are not supported there and names an engine that processes record by record, such as Flink or Kafka Streams, or says the 100 ms target must be relaxed to stay on Spark. (A12, A14b, A22)
5. Leaves Q4 on the default micro-batch engine with an ordinary processing-time trigger, because 10 seconds is far above what micro-batch achieves (around 100 ms) or because `foreachBatch` needs it, with no new engine. (A11, A14b, A19)
