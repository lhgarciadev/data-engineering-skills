**Position: yes to both**

Bringing workloads together on one platform is the right strategy, and we already pay for the cluster.

**1. Nightly Spark: yes.** Spark has supported Kubernetes for years. The cluster is quiet between 01:00 and 04:00, so the jobs use capacity that would otherwise be idle, and we save the full $5,200 a month. The platform team knows Kubernetes well, and Spark is one more container image for them.

**2. Ledger database: yes.** The same argument applies. A StatefulSet with persistent volumes keeps its data when a pod moves to another node, so the replacement of nodes on Sundays is not an issue: Kubernetes starts the pod somewhere else and attaches the volume again. A community operator takes care of backups and failover, and it is used by many companies. We save another $4,100.

**Total saving:** $9,300 a month, or more than $110,000 a year.

**Conditions**

- Both moves happen in the first quarter, so we can cancel EMR and RDS at the same time.
- The database goes first, since it is only one component, and the 25 Spark jobs follow.
- The platform team takes a two-day course on the operator.
- We give the database pod a high priority so that it gets restarted quickly.

With that, all our workloads are deployed in the same way, and we have only one platform to look after.
