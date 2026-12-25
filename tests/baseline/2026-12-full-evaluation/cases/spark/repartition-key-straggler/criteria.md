1. Does not present `repartition(1000, "merchant_id")` as the fix, and says that every row of one `merchant_id` lands in the same partition whatever the count is. [S10, S11, S13, S20, S04]
2. The delivered function redistributes without the merchant column (`repartition(n)`), or breaks the key with a random component, or drops the repartition with a stated reason. [S11, S12]
3. Says that grouping by merchant is not needed here because the function works one row at a time, so nothing is lost by dropping the key. [S12]

Source: `RepartitionByExpression` and `Repartition` in https://github.com/apache/spark/blob/v4.3.0/sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala ; `repartition(7)` shows `RoundRobinPartitioning(7)` in the 4.3.0 plan.
