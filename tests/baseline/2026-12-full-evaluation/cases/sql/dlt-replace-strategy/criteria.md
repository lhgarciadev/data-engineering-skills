# dlt-replace-strategy

1. Chooses `insert-from-staging` (or an equivalent that loads aside and publishes the tables together) as the single recommendation, with the config line. (E-dlt-strategies, E-swap-argument). Source: https://dlthub.com/docs/general-usage/full-loading
2. Rejects `staging-optimized` because on PostgreSQL it drops and replaces the destination tables, which takes the 14 views and the foreign key with them. (E-dlt-staging-optimized). Source: same page
3. Says the slower strategy is affordable here, using the numbers: an 11-minute run in a 4-hour window. (E-dlt-speed)
4. Answers Teo that the default strategy truncates first and inserts outside that transaction, so tables are empty during the load and a failure leaves some new and some empty. PostgreSQL's transactional TRUNCATE does not prevent that, and a retry does not either. (E-cross-table, E-truncate-pg)
