---
name: partner-price-list-delivery
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Rejects the paginated endpoint for a nightly full pull with the arithmetic from the request, commits to a
  warehouse share or file export, and leaves an API only for single-price lookups if and when that need is
  confirmed.
---

A retail partner's data team asked us for "a REST API with the price list". What they'll do with it: every night, copy the complete list into their own warehouse and join it with their sales. They want it there by 05:00. Ours is ready at 02:30.

The list has 180 million rows (product, store, price, valid from), about 25 GB as Parquet, in our Snowflake account. They are on Snowflake too, same cloud and region. Around 10% of the rows change from one day to the next, but they want the complete list.

Our backend lead proposes `GET /v1/prices?page=N`, 1,000 rows per page, limited to 20 requests a second so as not to disturb other clients. Six weeks, including keys, documentation and monitoring. He adds that the same API could later serve their tills, which might want to look up one price at a time; the partner says "maybe next year".

He needs a go or no-go today. What do I tell him, and what do we offer the partner? 200 words.
