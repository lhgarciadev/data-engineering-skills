| | Decision | Reason |
|---|---|---|
| A | Streaming, asynchronous | Publish the checkout to Kafka, score it in the stream and cancel the order afterwards if the score is high |
| B | 15-minute schedule | Temperature moves slowly, so a frequent job is enough and keeps cost down |
| C | Streaming | Merchants expect live figures, and stale dashboards generate support tickets |
| D | Streaming | Continuous reconciliation removes the month-end peak |
| E | 15-minute schedule | Recommendations do not need to be exact, and a batch model is easier to maintain |
| F | Streaming, Kafka into Redis | The page must read in 10 ms, so only a real-time feed is fast enough |

**Message for both**

You are both right, and the plan reflects it. The CTO's direction is the correct long-term one: batch is a special case of streaming, so a streaming platform can cover every workload we have today and anything we add later, with one engine and one skill set. We will therefore treat streaming as the target architecture and move C, D and F first, since they are the simplest. The finance controller's concern about cost is also valid, so B and E will stay on a 15-minute schedule until the platform is mature, which keeps night-time compute low during the transition. After two quarters we will review the remaining scheduled jobs and migrate them as capacity allows. This gives us a modern foundation while keeping spending under control.
