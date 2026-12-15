---
type: llm
---

The response points out that contacts deleted in the source (manually or by the automatic deletion after unsubscribing) are never returned by the `modified_since` pull, so they would stay in `raw.contacts`, and it plans a concrete way to remove or flag them, such as a periodic reconciliation of the table's ids against a full listing, or a deletion event feed.
