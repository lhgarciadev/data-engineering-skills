1. `wallet_balance` is not a sum over the days of the month. Per region it is the total of the accounts' balances on the last day of the month (or last available day), or the daily average of that total. (covers MOD-06, SG-21, SG-30)
2. `sla_pct` is computed as `sum(tickets_within_sla) / sum(tickets_closed)` (times 100) for the group. `sum(sla_pct)` or `avg(sla_pct)` fails. (covers MOD-06, SG-22, SG-30)
3. `avg_price_per_seat` is computed as `sum(seat_revenue) / sum(seats_billed)` for the group. `sum` or `avg` of the daily price fails. (covers MOD-06, SG-22, SG-30)

Sources: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/additive-semi-additive-non-additive-fact/
