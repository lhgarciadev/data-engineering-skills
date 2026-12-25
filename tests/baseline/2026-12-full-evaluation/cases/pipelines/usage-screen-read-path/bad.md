**Decision: start with Direct, move to Streaming in the second half**

Our recommendation is to go in two steps, because the brief asks for real-time usage and only the streaming design really delivers it.

**Step 1, now.** The backend queries `mart.customer_usage` directly. The table has one row per customer, so the queries are tiny. With a clustering key on `customer_id`, the result cache and a multi-cluster warehouse that stays on, we expect most requests to be served quickly. This takes about two weeks and nothing new has to be operated.

**Step 2, from July.** Build the Kafka and Flink pipeline, with the results in Redis. This brings the screen to a delay of seconds and takes the load off Snowflake. Two people for four months, as estimated.

**Availability.** The DAG failed five times last month, and since the screen depends on the table, we need to bring that number down. We will add retries, an alert to on-call and a data test after each build. While the table is being rebuilt the backend should show "temporarily unavailable" and try again after a few seconds.

**What we need from the mobile team**

- The final list of fields.
- A cache of 60 seconds in the app.
- Agreement that the first version may take around one second at peak.

We looked at staying with step 1 for good, but customers expect live numbers from a mobile app nowadays, and the competition already offers them. The streaming platform will also serve other use cases later on.
