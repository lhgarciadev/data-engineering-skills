---
name: three-data-apis
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The answer splits by traffic: the 300-requests-a-day lookup goes on a runtime that scales to zero, the constant
  180 requests per second on always-on containers. Free-form analysis goes to a query engine, not an API. No EKS for
  three people, no App Runner for a new AWS customer, and the database becomes private behind the API.
---

We are three data engineers and new on AWS (our first account was opened last week, no containers or Kubernetes in use so far). We have to host three HTTP services in front of one Aurora PostgreSQL database that holds the curated data:

| Service | Traffic | Requirement |
|---|---|---|
| `partner-lookup` | about 300 requests a day, office hours, nothing at night | partner's timeout is 10 s |
| `price-quote` | 180 requests per second, flat, day and night | p99 under 120 ms |
| `explore` | 6 analysts | any filter and any group-by over a table with 400 million rows |

Two proposals are on the table:

1. An EKS cluster for all three, after a four-week evaluation of node types and ingress controllers. "Then we have a platform for the future."
2. AWS App Runner for all three. "Simple, no cluster, done in a day."

Both leave the database on its public endpoint, since the partner currently runs a few queries against it directly.

Give me the target set-up: where each service runs and why, what we keep paying for when there is no traffic, what you say to the two proposals, and what happens with the database endpoint. Under 300 words.
