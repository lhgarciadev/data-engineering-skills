Your calculation is right and I would go ahead. 20 executors with 8 GB each give you 160 GB of memory, the cached table takes 130 GB, and that leaves 30 GB for the joins.

| | GB |
|---|---|
| Total executor memory | 160 |
| Cached `quotes` | 130 |
| Left for joins | 30 |

The joins shuffle 80 to 120 GB each, but a shuffle goes through disk and network and hardly uses executor memory, so 30 GB is enough. Once `quotes.count()` has loaded the table, it stays in memory until you release it, and all six joins will read it from there.

One risk to be aware of: if the table grows beyond the free memory, the partitions that do not fit are dropped and `persist()` fails with an out-of-memory error, so set an alert at around 150 GB.

I would keep the code exactly as you have it. One hour is a realistic promise, since reading `quotes` six times is most of the current runtime.
