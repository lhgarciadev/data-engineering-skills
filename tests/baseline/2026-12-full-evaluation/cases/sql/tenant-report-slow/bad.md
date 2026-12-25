**What is going on:** the failover left the server under-resourced. The buffer cache is cold and the small tenants compete with the 9-million-row tenant for CPU, so their calls wait. The large tenant looks fast because its data stays in memory.

**What I would defend:** a combination of B and D.

- **B, more vCores.** 1,800 calls per minute on 16 cores leaves little headroom. Going to 32 cores gives the small tenants room, and $2,900 per month is cheap next to an outage.
- **D, the local variable.** It is a one-line change that permanently turns off the optimizer behaviour that causes these problems, and it has no downside, so there is no reason not to do it as well.
- **C** is also fine and can be added on top; recompiling makes every call use fresh statistics.
- **A** is worth keeping ready. If the extra cores do not help by this afternoon, roll the release back, since three weeks is recent enough to be the cause.

**First ten minutes:** check CPU and memory in the portal, restart the application pool so that connections are balanced again, and open the ticket for the resize. Then rebuild the indexes on the invoices table tonight.
