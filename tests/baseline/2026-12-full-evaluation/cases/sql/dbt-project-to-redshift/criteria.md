# dbt-project-to-redshift

1. `dim_visitors` sets `incremental_strategy='merge'` explicitly (or preserves `first_seen_at` in another way that works), because on Redshift the default with a `unique_key` is `delete+insert`, which replaces the whole row. (Q-dbt-strategy-default). Source: https://docs.getdbt.com/reference/resource-configs/redshift-configs
2. `fct_logins` has `unique_key='login_id'` together with the 2-hour overlap; without it dbt appends and every run duplicates those logins. (Q-dbt-append). Source: https://docs.getdbt.com/docs/build/incremental-models
3. `order_status_latest` has an alias on the table right before `QUALIFY`, or filters in a CTE or subquery. (W-qualify-redshift-alias). Source: https://docs.aws.amazon.com/redshift/latest/dg/r_QUALIFY_clause.html
4. `previous_status` comes from `LAG(status)` over the order's history, not from a correlated subquery or a self-join. (W-lag, C-correlated-window)
