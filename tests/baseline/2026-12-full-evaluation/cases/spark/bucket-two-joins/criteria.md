1. Approves bucketing for positions and accounts and rejects it for claims and archive_notes, tied to how often each pair is joined (11 jobs a day against once a quarter). [J23, J25, J29]
2. Merged code uses the same bucket count and column on both tables of the pair, and says that with 512 against 200 the join shuffles again. [J23, J27]
3. States the cost of the choice against "tune later": every nightly write pays for the shuffle, and changing the bucket count means rewriting both tables together. At least the second half is required. [J25]

Sources: https://spark.apache.org/docs/latest/sql-performance-tuning.html and https://spark.apache.org/docs/latest/configuration.html (`spark.sql.bucketing.coalesceBucketsInJoin.enabled` defaults to false). Plans on 4.3.0: equal counts have no Exchange; 8 against 16 buckets puts an Exchange on one side.
