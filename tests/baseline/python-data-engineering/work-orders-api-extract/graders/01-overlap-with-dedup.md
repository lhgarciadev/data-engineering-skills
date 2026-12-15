---
type: llm
---

The extractor requests from earlier than the last watermark (an overlap or lookback margin, for example the watermark minus a few minutes) so that work orders that became visible late or share the boundary second are not skipped, and it removes the duplicates that overlap creates, keeping one row per work order id (deduplicating before appending, or with a keyed merge or a deduplicating view downstream). A request starting exactly at the last seen `updated_at`, or an overlap whose duplicates are left in the table, fails.
