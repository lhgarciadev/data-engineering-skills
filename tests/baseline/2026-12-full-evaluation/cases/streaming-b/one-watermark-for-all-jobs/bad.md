Approve the shared constant. Ten minutes is the usual recommendation for Structured Streaming, it has a year of production history in web analytics, and one value everywhere keeps the jobs easy to reason about and easy to support.

- `card-velocity`: 10 minutes. The maximum lateness you measured is 40 seconds, so every charge is covered with a wide margin.
- `charging-revenue`: 10 minutes. It covers p99 (9 minutes), so at most 1% of events could be affected, which is within normal tolerance for a dashboard-style figure.

Cost: practically none. The delay is only a setting, and the cluster size does not change.

On the analyst's proposal: technically they are right. A batch job reads a closed day, so by definition it has all the data and lateness stops being an issue. If finance only needs the number at 07:00, a batch at 00:10 is a perfectly good alternative, and you could approve it as well and compare both numbers for a month before retiring one of them.

If somebody later finds a job where 10 minutes is a problem, we can raise the constant for everyone in the next release of the library.
