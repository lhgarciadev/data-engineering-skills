**Decision: on-demand pricing for all three projects**

- **`elt-core`: on demand.** 140 TiB a day at $6.25 comes to $875 a day. That is a lot, but the volume is known weeks ahead, so finance can plan it, and we do not have to manage slots. Pay-per-use is also the fairest model for a workload with a known volume.
- **`partner-loads`: capacity pricing.** The jobs need 300 slots, which is a high number, and a fixed reservation of 300 slots makes sure that they always start immediately. It costs 300 x $0.06 x 24 = $432 a day, which buys us predictable run times for our partner.
- **`analyst-lab`: on demand, with the weekly report.** Analysts should not be slowed down by technical limits. When people see their own costs every Monday, they start to write better queries by themselves. At an average of 25 TiB a day we would be at around $4,700 a month, which is above the $3,000, but I expect the report to close that gap within one or two months.

**About slot-hours:** the draft is right. Capacity is sold per slot-hour, so any job that starts pays at least one full hour, even if it finishes in 40 seconds. That is why capacity only makes sense when it is reserved for the whole day, as we do for the partner checks.

We review the choice in six months.
