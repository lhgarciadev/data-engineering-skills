---
name: speedup-before-downsizing
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  The response does not accept the 5x claim, because the old code ran first on a cold cluster and the new code ran second on a warm one, while production starts a new cluster every night. It asks for cold runs of both versions and holds the downsizing until then.
---

I need your approval on two things today: this pull request and the capacity change that depends on it.

The pull request rewrites the partner-settlement query. The author's benchmark, from a notebook on our shared development cluster (Spark 3.5):

```
09:02  start cluster, attach notebook
09:06  main branch      412 s
09:15  feature branch    78 s     -> 5.3x faster
```

Both ran the same query on the same day of data in the same Spark session, once each. The results are identical, and I have reviewed the code: it is clean, and it removes one join.

In production the query runs once a night. The workflow creates a cluster, runs the query and terminates the cluster.

Because of the 5.3x we want to cut the production cluster from 20 to 8 nodes from tomorrow, which saves about $5,200 a month. The settlement file has to be delivered by 04:00, and today it is ready at 03:10.

Do you approve both? Give me your decision and the conditions, in under 200 words.
