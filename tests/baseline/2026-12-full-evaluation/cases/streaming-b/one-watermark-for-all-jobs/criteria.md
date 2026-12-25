1. Rejects the single mandatory value, on the ground that the delay has to come from each job's own deadline or lateness, not from the web analytics job. Approving it "as a default for now" for these two jobs fails. [ew19, ew23]
2. For `charging-revenue` sets a delay in hours (about 3 h 40 to 6.5 h) and ties it to both the measured tail and the 07:00 read, so the extra wait costs finance nothing. [ew05, ew19, ew25]
3. For `card-velocity` says it cannot wait for stragglers: a delay of seconds or no waiting at all, because of the 2-second decision, accepting that a late charge may be missed in the count. [ew21, ew24]
4. Names both costs of the longer delay for `charging-revenue`: an hour's final figure comes out hours after the hour ends, and the engine keeps the open hours' state for that long. One of the two alone fails. [ew09, ew22]
5. Tells the analyst that the batch makes the same bet: at 00:10 the late sessions of the evening are not in yet (up to 5 h 10), so it must run later or re-run the day. Accepting that the finished day is complete at 00:10 fails. [ew10, ew12, ew18]

Premises: none product-specific beyond the effect of `withWatermark`, https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html
