1. Persists only `clean`, which three writes depend on, and removes the persist from `raw` and `members`, which feed one consumer each; the reason is the number of uses. [F01, F02]
2. Calls `clean.unpersist()` before `rebuild_history`, because cached blocks take memory that the 1.1 TB shuffle needs. [F05, F06, F14, M02]
3. Drops the `_2` level because it stores everything twice, and a lost node only means recomputing or a somewhat slower run once a month. [F04]
4. Declines the 32 GB executors for now: there is no spill today, so look at spill and at what the cache really occupies after the change. [M15, M02]

Source: https://spark.apache.org/docs/latest/rdd-programming-guide.html (storage levels, removing data).
