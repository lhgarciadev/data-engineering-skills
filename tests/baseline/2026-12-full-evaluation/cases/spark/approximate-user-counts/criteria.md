1. Decides per use and not once for all three: the approximate count goes to the dashboard, because it shows a rounded "4.2M", and at least the invoice does not get it. [F13, F17]
2. Keeps the invoice exact and says why with the money involved, for example 2% of 2.1 million users at $0.40 is about $17,000 on one invoice, or that an invoice must be reproducible and defensible. [F13]
3. Deals with the 3% alert: the default error (5% relative standard deviation) is larger than the change that it looks for, so it needs a much smaller `rsd` (about 0.01 or less) or an exact count. Approving the alert with the default setting fails. [F13]
4. Explains where the saving comes from: an exact distinct count has to move every distinct user between machines, while the approximate one sends only small mergeable sketches; a smaller `rsd` costs more memory. [F13, F17]

Source: https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.functions.approx_count_distinct.html (`rsd` default 0.05). The 4.3.0 plan shows a partial sketch aggregate before the exchange.
