1. Rejects a new row on every change and supports it with the growth caused by the weekly bands: 35% of 28M is about 10M new rows a week (around 500M a year), or an equivalent figure. (covers MOD-08, SC-13)
2. `signup_channel` keeps the first value and ignores later CRM changes, and `full_name` is simply overwritten. (covers MOD-08, SC-07, SC-09)
3. `sales_region` gets the current value plus one column with the previous one (or another design that puts both maps on every subscriber), not only a new row per change. (covers MOD-08, SC-11)
4. `plan_family` gets a new row per change AND today's plan is available for all past usage (a current-plan column overwritten on all of the subscriber's rows, or a second join by the subscriber's permanent key to the current row). (covers MOD-08, SC-10, SC-14)
5. The three bands move out of `dim_subscriber` to a small table of band combinations whose key is stored on the usage fact, and the subscriber row also carries the current band (or its key), so marketing can list subscribers without the fact. (covers MOD-08, SC-12, SC-15)

Sources: https://www.kimballgroup.com/2013/02/design-tip-152-slowly-changing-dimension-types-0-4-5-6-7/ and https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-5/
