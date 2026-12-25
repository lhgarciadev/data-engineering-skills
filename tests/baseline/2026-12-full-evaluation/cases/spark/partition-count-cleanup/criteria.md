1. Approves change 1 because going from 800 to 200 merges existing partitions and skips a full shuffle of the data. Approving it for another reason (readability, same files) without the saved shuffle fails. [S06, S08, S09, S21, E10]
2. Rejects change 2 because the scoring would run inside the single output task instead of 800 parallel ones; the reason must refer to the scoring work, not only to file size. Suggesting to write several files is fine as an extra. [S08b, W09]
3. Rejects change 3 because `coalesce` cannot raise the count: it stays at 12 partitions with no error. [S07, S08b, S14, S15, S22]
4. For change 1, states what is given up: merged neighbours are not rebalanced, so file sizes can be less even than after `repartition` (saying that it is acceptable here is fine). [S07]

Source: `Dataset.coalesce` scaladoc, https://github.com/apache/spark/blob/v4.3.0/sql/api/src/main/scala/org/apache/spark/sql/Dataset.scala (no shuffle, stays at the current number when more are asked for, drastic coalesce runs the computation on fewer nodes). Increase confirmed as a no-op on 4.3.0.
