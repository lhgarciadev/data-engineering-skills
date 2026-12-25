Tell him it's a **go**, with a few changes that make it fit the nightly copy better.

The partner asked for a REST API, it is a standard that any team can consume, and the work will be reused for the tills next year, so the six weeks are a good investment. I would adjust the design as follows:

- **Cursor instead of page number.** `GET /v1/prices?after=<id>&limit=5000` avoids slow offsets on a table of this size.
- **Compression.** Turn on gzip; JSON price rows shrink by about 90%.
- **A higher limit for this client.** Give their key its own quota between 02:30 and 05:00, so that other clients are not affected.
- **Changes only.** Add `updated_since`, so that after the first full copy they can fetch the 10% that moved.
- **Retries.** Document that a failed page can be requested again.

To the partner, offer an OpenAPI specification next week and a sandbox with one store's prices in three weeks, so that they can start to write their client. Full launch in six weeks.

For the tills, plan an extra endpoint, `GET /v1/prices/{product}/{store}`, within the same project. It is only a couple of days more, and having it ready will put us in a good position when they confirm.

If the nightly copy turns out to take too long, we can add more instances behind the load balancer. Otherwise there is no reason to hold him back today.
