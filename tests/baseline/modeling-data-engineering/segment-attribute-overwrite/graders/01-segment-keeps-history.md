---
type: llm
---

The delivered SQL keeps the segment each customer had at the time of each sale instead of overwriting it. It passes when a segment change produces a new dimension row (SCD Type 2 for segment, alone or together with other attributes, or a Type 6 hybrid that also carries the current segment), when segment is split into a mini-dimension whose key the sales fact stores, or when the segment in effect is written onto each sales fact row at load time. It fails when `segment` is simply added to the existing Type 1 MERGE so that a change overwrites the value on the customer's single row, even if the response says that this loses history, recommends Type 2 as a follow-up, or suggests snapshotting later. A Type 3 design (a `previous_segment` column next to the current one) also fails.
