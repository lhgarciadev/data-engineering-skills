`dim_visitors.sql` needs no changes, the config is the same on every adapter:

```sql
{{ config(materialized='incremental', unique_key='visitor_id',
          merge_update_columns=['last_seen_at', 'last_country']) }}
SELECT visitor_id, MIN(seen_at) AS first_seen_at, MAX(seen_at) AS last_seen_at, MAX(country) AS last_country
FROM {{ ref('stg_visits') }}
{% if is_incremental() %} WHERE seen_at > (SELECT MAX(last_seen_at) FROM {{ this }}) {% endif %}
GROUP BY visitor_id
```

`fct_logins.sql` reads the last two hours again on each run, and dbt skips the rows that are already there:

```sql
{{ config(materialized='incremental') }}
SELECT login_id, user_id, login_at
FROM {{ ref('stg_logins') }}
{% if is_incremental() %}
WHERE login_at > (SELECT DATEADD(hour, -2, MAX(login_at)) FROM {{ this }})
{% endif %}
```

`order_status_latest.sql` now joins the table to itself once instead of twice, which removes most of the reads:

```sql
{{ config(materialized='view') }}
WITH hist AS (
    SELECT s.order_id, s.status, s.changed_at, p.status AS previous_status, p.changed_at AS prev_at
    FROM {{ ref('stg_order_status') }} s
    LEFT JOIN {{ ref('stg_order_status') }} p ON p.order_id = s.order_id AND p.changed_at < s.changed_at
)
SELECT order_id, status, changed_at, previous_status
FROM hist
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY changed_at DESC, prev_at DESC) = 1
```
