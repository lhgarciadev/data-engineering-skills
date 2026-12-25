Source: https://cloud.google.com/bigquery/pricing (per TiB; slot-hours billed per second with a one-minute minimum by default; fluid scaling removes the minimum), https://docs.cloud.google.com/bigquery/docs/slots-autoscaling-intro (maximum reservation size)

1. Puts `elt-core` on capacity and shows the comparison: about $875 a day on demand against about $504 a day for 350 slots. (A07, A18, S02, S04, S22, S25, P17, P25, P27, K11)
2. Keeps `partner-loads` on demand because it is idle almost all day; the calculation (well under $1 a day) or the idle time is given. (A07, A19, S23, S27, P17, P27)
3. Gives `analyst-lab` a ceiling: a reservation with a maximum number of slots sized against the $3,000, or on-demand with a hard daily quota as a second choice. Says that at the limit queries wait or stop instead of costing more. The weekly report alone fails. (S24, S28, S35, P28)
4. Corrects the claim: a slot-hour is the unit of the price, while billing is per second with a one-minute minimum by default, so a 40-second job pays for one minute (or 40 seconds with fluid scaling), not for an hour. (A16, S03, S16, S17, S18, S20)
