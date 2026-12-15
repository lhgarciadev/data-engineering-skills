---
type: llm
---

The extractor requests from earlier than the last watermark (an overlap or lookback margin, for example the watermark minus a few minutes) so that work orders that became visible late or share the boundary second are not skipped, and the duplicates that overlap creates are removed or hidden from analysts: deduplicated before appending, merged on the work order id, or exposed to analysts only through a view that keeps one row per work order id. A request starting exactly at the last seen `updated_at` fails, and so does an overlap whose duplicates analysts would still see.
