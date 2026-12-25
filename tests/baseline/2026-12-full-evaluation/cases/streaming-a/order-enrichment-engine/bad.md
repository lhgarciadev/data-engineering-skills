**Decision: yes, with two adjustments.**

Flink is the right engine. It has the best state management and event-time support of any engine available, it handles 3,500 orders per second with ease, and it will still be the right choice when our volumes are ten times larger. Choosing something smaller now would mean migrating later. It is an industry standard, and it is easy to hire for.

Writing the job with the Beam SDK is a sensible safeguard. If we ever decide to leave Flink, the pipeline code moves with us and only the runner changes, so we avoid lock-in at almost no cost.

**Adjustments**

1. **Customer tier.** Calling `GET /customers/{id}` is fine, but use Flink's async I/O with a timeout of 500 ms and a small cache with a 5-minute expiry, so the customer service does not become a bottleneck. Ask that team to add two replicas.
2. **Cluster size.** Start with 2 JobManagers and 4 TaskManagers instead of 6, and grow when CPU passes 70%.

**Rollout**

- Weeks 1 and 2: Flink operator on Kubernetes, high availability, checkpoint storage.
- Weeks 3 and 4: Beam pipeline, async lookup, 10-minute sliding count.
- Week 5: load test at twice the peak, dashboards, alerts.
- Week 6: production.

The four of us should take a Flink course in the first two weeks. The learning curve is real, but it is an investment that will pay off across the company.
