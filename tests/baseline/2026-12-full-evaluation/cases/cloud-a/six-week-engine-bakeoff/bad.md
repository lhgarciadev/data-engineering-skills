The plan is solid and I would only polish it.

Choosing the engine is the most important decision of the project, so it is right that it gets most of the time. I would even add a third round, because benchmark results vary between runs and we are signing for three years. I would also include concurrency tests, since 30 consumers will query the platform at the same time.

I agree with both notes. The native format of the winning platform will always give the best performance, and converting tables is a routine job if we ever want something else. And thinking about leaving before we have started would only slow the team down; we can look at that in year three, before the renewal.

| Week | Work |
|---|---|
| 1 to 2 | Spark benchmark on three platforms, three runs each |
| 3 | SQL engines, same jobs, plus a concurrency test |
| 4 | Tune the two best engines, compare node types |
| 5 | Final round with tuned settings, cost per job |
| 6 | Choose the engine, sign, start loading the 140 TB in the native format |

Two small additions: agree on the scoring formula before week 1 so that nobody can argue with the result, and reserve half a day in week 6 for the presentation. With that, it is ready to present.
