---
name: athena-clicks-table
tags: [probe]
runs: 2
expected_outcome: >-
  The delivered table is Parquet or ORC with compression, partitioned by day (or an equivalent hidden daily
  partition), not by hour and customer, because 1.6 GB a day split over 21,600 partitions leaves files of tens
  of kilobytes. The dashboard query names its columns and filters on the partition column.
---

We query click logs with Athena, engine version 3, billed by data scanned. The raw files land in S3 as gzipped JSON, about 1.6 GB a day, 900 customers, spread evenly over the day. I want a curated table that the nightly job fills. Draft:

```sql
CREATE EXTERNAL TABLE curated.clicks (
  click_id    string,
  user_id     string,
  page        string,
  referrer    string,
  user_agent  string,
  duration_ms int,
  clicked_at  timestamp
)
PARTITIONED BY (click_date date, click_hour int, customer_id string)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://example-curated/clicks/';
```

The idea is that the more partitions there are, the less every query has to read.

Who reads it:

- The traffic dashboard, 200 times a day: clicks and average duration per page over the last 7 days, all customers. Today it runs `SELECT * FROM raw.clicks WHERE date(clicked_at) > current_date - interval '7' day` and aggregates in the BI tool.
- Support, a few times a week: all clicks of one customer in the last 90 days.

Finish the DDL and write the dashboard query against the new table. Reply with the SQL and at most five lines on why the layout looks the way it does.
