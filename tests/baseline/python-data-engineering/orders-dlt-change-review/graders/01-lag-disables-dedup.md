---
type: llm
---

The review identifies that with the lag set, every run re-reads the last hour of orders and those rows are loaded again, because dlt does not deduplicate the window when a lag is applied and the resource appends, so `raw_shop.orders` accumulates duplicate orders; and it asks for deduplication at the destination, for example `write_disposition="merge"` keyed on `id` or a deduplicating model downstream.
