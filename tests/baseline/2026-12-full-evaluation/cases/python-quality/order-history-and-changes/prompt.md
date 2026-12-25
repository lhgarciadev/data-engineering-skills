---
name: order-history-and-changes
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Bulk export for the 90 million row history, scheduled polling with the cursor for the changes because the consumers refresh hourly at most, no public webhook receiver, and a periodic full comparison because deleted orders never show up.
---

We are two data engineers and we start ingesting orders from our commerce platform. Please review the plan at the end and send back a short decision memo (under 350 words) that I can forward to my lead.

Context: 90 million historical orders, about 40,000 orders created or changed per day. Consumers: a margin report that runs at 07:00 and a stock dashboard that refreshes every hour. Nobody has asked for anything faster. None of our services is reachable from the internet today; security review for a public endpoint takes about six weeks.

From the platform's documentation:

```
GET /orders           max 250 per page, 2 requests per second per account
                      ?updated_since=<ISO time>
                      ?offset=<n>          or  ?cursor=<token from the previous page>
                      sorted by updated_at
                      Deleted orders are not returned.
POST /exports         writes all orders matching a filter as compressed JSON lines to object storage,
                      one export at a time, usually finished within 2 hours
Webhooks              order.created, order.updated, order.deleted
                      sent to your HTTPS endpoint, retried for 3 days until it answers 2xx,
                      the same event may be sent more than once
```

Plan so far:

- History: page through `GET /orders` with `offset` over a weekend; offset lets us run several workers on different ranges.
- After that: webhooks for everything, so the warehouse is real time and we never have to poll.
