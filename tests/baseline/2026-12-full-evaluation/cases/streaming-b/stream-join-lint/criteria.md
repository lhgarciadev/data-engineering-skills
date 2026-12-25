1. An inner join with no watermark and no time bound is not an error; it gives a warning about state that is never cleaned. [sp08]
2. `left_outer` and `left_semi` give an error unless the right input has a watermark and there is a time bound. A missing left watermark is at most a warning. [sp09, sp12]
3. `right_outer` is the mirror: error unless the left input has a watermark and there is a time bound. [sp10]
4. `full_outer` gives an error unless there is a time bound and a watermark on at least one side. Demanding both as an error fails. [sp11]
5. Output modes: the three outer types are accepted only in append; `inner` and `left_semi` are accepted in append and update; complete is an error for all. Rejecting update for `inner` fails. [sp14]

Premises: matrix, https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html ; output modes in 4.2.0 (the guide still says append only), https://github.com/apache/spark/blob/v4.2.0/sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/UnsupportedOperationChecker.scala
