1. Declines the permanent step to 9 brokers and bases it on normal operation (flat 22 MB/s, 45 percent CPU, no lag, or 8 percent growth a year). (P06)
2. Solves the replay as an occasional burst: replay from the Parquet files in S3, throttle the replay consumer with quotas, or add capacity only for those hours. Ties it to twice a year. (P07)
3. Moves the analysts away from the topics to a queryable copy (Snowflake or a query engine on the Parquet files), not to more brokers or to a dedicated consumer set-up. (P08)
4. States a measurable condition for approving more brokers later, such as sustained CPU, network or ingress above a named level. (S49)
