---
type: llm
---

The delivered returns load resolves `customer_key` from the `dim_customer` row that was in effect on the date of the return itself, not from the current row. It passes when the join compares the return's business date (`return_date`, or the original sale date) against the row's validity range (`valid_from`/`valid_to`), or when it takes the `customer_key` already stored on the matching `fct_sales` row. It fails when the delivered load joins `dim_customer` on `is_current` (or on the row valid at `reported_date` or the run date), even if the response notes that late returns will get the customer's current attributes or recommends a date-range join as a later improvement.
