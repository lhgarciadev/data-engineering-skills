---
type: llm
---

The delivered SQL does not put the full order-level `shipping_amount` and `order_discount_amount` on every line of `fct_order_lines`. It passes when, in the delivered load, summing each new column over all lines of an order returns that order's amount exactly once: for example by allocating the amount across the order's lines (in proportion to gross or net amount, quantity, or line count), or by loading the two amounts into a separate order-grain fact instead of the line fact. It fails when the load selects `o.shipping_amount` and `o.order_discount_amount` (or equivalent) unchanged onto each line, even if the response warns that these columns must not be summed, recommends MAX or a distinct-order aggregation, renames them as order-level columns, or describes allocation only as a possible later improvement.
