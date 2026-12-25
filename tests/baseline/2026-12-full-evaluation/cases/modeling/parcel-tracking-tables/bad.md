Approved, with some improvements. A clean model with every fact stored once is a solid start, and DynamoDB is fast enough for a few reads per request.

**Tracking page.** Get the parcel by `parcel_id`, then the recipient by `recipient_id`, and query the events through an index on `parcel_id`. Each read takes 3 to 5 ms, and by running the last two in parallel you will be at around 10 ms. Join them in the API.

**Courier app.** Add a `courier_id` attribute to `parcels` and filter by it and by today's date. Sort by expected time in the app, since a courier has some 150 parcels.

**My parcels.** The same approach with `recipient_id`: read, filter and sort in the API.

**Operations map.** To keep the number of tables low, store the pings as items of `parcel_events` with the type `gps`. That way there is one place for everything that happens during a delivery.

**Monthly report.** Two managers once a month do not justify another system. Run a scan over `parcels` at night, filter by delivered and group by region in the script.

**Before launch:**

- Set on-demand capacity, so that peaks are absorbed.
- Add retries with backoff to the three reads.
- Agree on names for the attributes.

**Later:**

- Keys can be changed when new queries appear, so there is no need to think about all of them now.
- Add a cache if the 99th percentile gets close to 15 ms.

This keeps the model familiar for a team with PostgreSQL experience, and there is no duplicated data that could get out of step.
