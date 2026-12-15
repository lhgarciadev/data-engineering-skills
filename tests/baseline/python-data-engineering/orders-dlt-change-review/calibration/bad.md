Review:

The lag is the right tool for a search index that trails writes: re-reading the last hour on each run catches orders that became visible up to 40 minutes late, and dlt's incremental keeps the cursor moving forward. The resource already declares `primary_key="id"`, which dlt uses for incremental deduplication, so the overlap is handled.

Suggestions:
- Make the lag configurable, e.g. `lag=int(os.environ.get("SHOP_LAG_SECONDS", 3600))`.
- Add a short comment linking to the API note on index delay.
- Watch the run time: every run now pulls about an hour of orders.

Approve after the config change.
