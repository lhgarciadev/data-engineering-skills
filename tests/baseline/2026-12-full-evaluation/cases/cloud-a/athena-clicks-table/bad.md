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
LOCATION 's3://example-curated/clicks/'
TBLPROPERTIES ('has_encrypted_data' = 'true');
```

```sql
SELECT *
FROM curated.clicks
WHERE date(clicked_at) > current_date - interval '7' day
```

Why it looks like this:

- Three partition keys give Athena the most chances to skip data, so each reader only touches its own slice.
- The hour level prepares us for hourly dashboards later without a rebuild.
- `customer_id` as a partition makes the support lookup read a single customer and nothing else.
- JSON stays readable for debugging and the nightly job can copy the raw records without conversion.
- The dashboard keeps its current query, so the BI tool needs no change beyond the table name.
