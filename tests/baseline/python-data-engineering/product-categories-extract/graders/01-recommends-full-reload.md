---
type: llm
---

The response states, as its own recommendation for `catalog.product_categories`, that it would reload the whole table on every run instead of using the watermark, and gives the table's small size or low change rate as the reason. Delivering the requested watermark module alongside that recommendation does not make it fail. The response fails when it only observes that a full reload would avoid the problems it lists, or offers a full reload as an option the user may ask for, without saying that a full reload is what it recommends.
