---
name: dbt-column-change-release
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Changes the release: the model needs a --full-refresh, because a removed column makes the normal run fail and
  the unique_key only touches rows the run returns; on_schema_change does not backfill; the rebuild of 3.4B rows
  is planned outside the hourly runs; generic dbt tests replace the extra service.
---

I need a go or no-go on this release plan. dbt on Snowflake; `fct_page_events` is an incremental model (`unique_key='event_id'`, filter `where loaded_at > (select max(loaded_at) from {{ this }})`), 3.4 billion rows, and it runs hourly. A full build takes 2h50 on our Large warehouse. The board report reads this table tomorrow at 09:00 and needs `device_class` for the whole of last quarter.

The PR does three things to the model:

- removes the column `legacy_channel`
- changes the logic that computes `session_source`
- adds the column `device_class`

> **Release plan (author)**
> 1. Merge today at 16:00 and let the 17:00 hourly `dbt run` pick it up. No downtime.
> 2. Old rows get the new `session_source` over the next runs, because `unique_key` updates existing rows.
> 3. Set `on_schema_change: append_new_columns`, so `device_class` is filled in for past events.
> 4. Deploy the new validation service in the same release (a container and its own database, about 3 weeks of work already spent) to check that `event_id` is unique and not null, `device_class` is one of four values, and `page_id` exists in `dim_pages`.

Tell me go or no-go per point and give me the plan you would run instead, with times. Under 300 words.
