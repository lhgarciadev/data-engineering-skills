**Decision: go ahead with the plan, webhooks as the target architecture**

The plan is sound and modern. Event-driven ingestion is the direction the industry is moving in, and it saves us from maintaining a polling job.

**History.** Use `GET /orders` with `offset`. Six workers on separate offset ranges should finish the 90 million orders comfortably in a weekend, and it exercises the same parsing code we will use later. I would add a retry for failed pages.

**Ongoing changes.** Subscribe to `order.created`, `order.updated` and `order.deleted`. Each delivery is inserted into the raw table as it arrives, so the margin report and the stock dashboard are always current. Because the platform retries for three days, we cannot lose events, and no extra control is needed on our side.

**Endpoint.** We need one small HTTPS service. I suggest opening the security request now so it does not hold us up; in the meantime we can run the weekend load.

**Alternatives considered.** Hourly polling is simpler, but it adds up to an hour of latency and wastes calls when nothing has changed. The export endpoint is intended for one-off downloads and would give us a second format to support.

**Timeline.** Weekend load in week 1, receiver in week 2, go live in week 7 after the review.

**Benefits:** real-time data, no polling, one code path.
