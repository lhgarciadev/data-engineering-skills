---
name: plan-change-event-log
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Explains that the service is not event-sourced today because the subscriptions table is the authority and the topic only announces changes, and advises against the four-month rewrite. A history table written in the same transaction answers the ten questions a month, and the other service derives the current plan from the change events. Says when a full event log would be worth it.
---

Our billing service (five engineers, PostgreSQL) keeps one row per account in `subscriptions` and updates it in place. After the commit, the application publishes `SubscriptionChanged` (account, old plan, new plan, changed by, time) to a Kafka topic with seven days of retention.

Three things have come up:

- Support and finance ask "who changed this plan, when, and what was it before?" about ten times a month. Today we cannot answer if it is more than a week ago.
- The entitlements service needs the current plan of every account, without calling us. Its team is discussing whether we should publish an events topic or a "current plan" table for them, and who would maintain the second one by hand.
- Our staff engineer wrote: "We already do event sourcing, because every change goes to Kafka. Let's finish it: we rebuild billing on top of the log and drop the `subscriptions` table. Four months."

I need to answer the staff engineer and the entitlements team by tomorrow. Write one message with my decisions, under 280 words.
