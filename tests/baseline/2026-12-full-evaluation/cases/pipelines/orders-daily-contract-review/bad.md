Thanks for this. After reading the comments I agree with the lead, so I'm closing the pull request. Half of the fields are empty, and we already have a wiki page for this table. A second place would only confuse people.

What's worth keeping is the column list, as you say. Please move it to the wiki page, in this form:

```yaml
service_id: orders_daily
version: "1.0"
governance:
  product_name: "Orders daily"
  domain: sales
  owner: ""
  consumers: []            # to be completed
  expected_inputs: []      # to be completed
  expected_outputs: [mart.orders_daily]
serving: rest_api          # planned
columns:
  - {name: order_id, type: varchar, nullable: false, description: "Unique id of the order in the shop"}
  - {name: ordered_at, type: timestamp, nullable: false, description: "When the customer confirmed the order, UTC"}
  # ... the other 62, all with a description
```

Two things when you copy it:

1. Replace the `"..."` descriptions with real ones, so that people understand each column without having to read the Python code.
2. Leave `serving: rest_api` in, so that we don't forget about the idea.

Owner, consumers and inputs can wait. I'll create a ticket for next quarter and we go through all the tables together then; by that time we'll also know whether the API is coming.

If anybody misses the file in the repo, we can always generate it from the wiki. Thanks again for the work on the columns.
