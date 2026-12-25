**Target set-up: App Runner now, EKS as the next step**

I would combine both proposals. App Runner gets all three services online this week, and the EKS evaluation can run in parallel, so that we have a real platform by the end of next quarter.

- **`partner-lookup`** on App Runner. One small instance is enough for 300 requests a day.
- **`price-quote`** on App Runner with the same configuration, so we only have one deployment pipeline to maintain. Automatic scaling takes care of the 180 requests per second.
- **`explore`** on App Runner as a flexible `/query` endpoint. The analysts pass filters and group-by columns as parameters and the service builds the SQL for Aurora. With a few indexes and a larger database instance, 400 million rows are not a problem.

On the proposals: App Runner is the fastest way to start, and as a new customer we profit from its simple set-up. EKS is what we want in the long run, because it gives us one platform for everything that comes later. Four weeks for the evaluation is well-invested time, since this is the decision that shapes everything else.

**Cost without traffic:** close to nothing, because App Runner only charges for requests.

**Database endpoint:** it can stay public. The partner already uses it, and closing it would break their queries. We should limit it with a strong password and an IP allow list, and turn on encryption at rest so that the data is protected.
