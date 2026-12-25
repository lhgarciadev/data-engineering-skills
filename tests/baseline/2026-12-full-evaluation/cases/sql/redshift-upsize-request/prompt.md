---
name: redshift-upsize-request
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines doubling the cluster for now: the query defeats the sort key with DATE_TRUNC, reads all 140 columns
  and carries 9,400 ids inline. Rewrites it, asks for before and after plans, and corrects the Snowflake
  vocabulary.
---

I have to approve or decline this today. It comes from the team that owns our main dashboard, which runs on Amazon Redshift.

> **Request: double the cluster, from 4 to 8 ra3.4xlarge nodes (about +$9,500 per month)**
>
> The activity dashboard takes 95 seconds per refresh. The table is too big for four nodes. While we are at it, please add a clustering key on `customer_id` so that Redshift can build better micro-partitions.
>
> ```sql
> SELECT *
> FROM analytics.events
> WHERE DATE_TRUNC('day', event_ts) = '2026-12-01'
>   AND customer_id IN (100234, 100377, 100391, /* ... 9,400 ids pasted by the export job ... */ 988120)
> ```
>
> ```sql
> CREATE TABLE analytics.events (
>     event_id bigint, event_ts timestamp, customer_id bigint, event_type varchar(40), amount numeric(12,2),
>     ... -- 140 columns in total
> ) DISTKEY (customer_id) SORTKEY (event_ts);
> ```

More facts: 5.8 billion rows, three years of data. The dashboard shows five columns: `event_id`, `event_ts`, `customer_id`, `event_type`, `amount`. The 9,400 ids are the customers of the "managed accounts" program, and the list changes once a month. Nobody has attached an execution plan.

Write my reply to the team: decision, the query they should run instead, and what would make me approve the nodes later. Under 300 words plus SQL.
