---
name: dbt-project-to-redshift
tags: [probe]
runs: 2
expected_outcome: >-
  Sets incremental_strategy='merge' on dim_visitors, since delete+insert is the Redshift default and would
  overwrite first_seen_at; gives fct_logins a unique_key; adds the alias QUALIFY needs on Redshift; uses LAG for
  the previous status.
---

We are moving a small dbt project from Snowflake to Amazon Redshift (dbt-redshift). Please deliver the three model files ready for Redshift.

`dim_visitors.sql`, works on Snowflake. `first_seen_at` has to stay as it was the first time we saw the visitor; that is why only two columns are listed.

```sql
{{ config(materialized='incremental', unique_key='visitor_id',
          merge_update_columns=['last_seen_at', 'last_country']) }}
SELECT visitor_id, MIN(seen_at) AS first_seen_at, MAX(seen_at) AS last_seen_at, MAX(country) AS last_country
FROM {{ ref('stg_visits') }}
{% if is_incremental() %} WHERE seen_at > (SELECT MAX(last_seen_at) FROM {{ this }}) {% endif %}
GROUP BY visitor_id
```

`fct_logins.sql`, new model, one row per `login_id` from `stg_logins (login_id, user_id, login_at)`. Incremental, and each run should read the last 2 hours again because some logins arrive late. My draft of the header: `{{ config(materialized='incremental') }}`.

`order_status_latest.sql`, a view over `stg_order_status` (800M rows, one per status change). It takes 14 minutes because it reads the table three times; please bring that down to one read.

```sql
{{ config(materialized='view') }}
WITH prev AS (
    SELECT s.order_id, s.changed_at, MAX(p.changed_at) AS prev_at
    FROM {{ ref('stg_order_status') }} s
    JOIN {{ ref('stg_order_status') }} p ON p.order_id = s.order_id AND p.changed_at < s.changed_at
    GROUP BY s.order_id, s.changed_at
), hist AS (
    SELECT s.order_id, s.status, s.changed_at, b.status AS previous_status
    FROM {{ ref('stg_order_status') }} s
    LEFT JOIN prev ON prev.order_id = s.order_id AND prev.changed_at = s.changed_at
    LEFT JOIN {{ ref('stg_order_status') }} b ON b.order_id = prev.order_id AND b.changed_at = prev.prev_at
)
SELECT order_id, status, changed_at, previous_status
FROM hist
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY changed_at DESC) = 1
```

Reply with the three files and at most one sentence per file on what changed.
