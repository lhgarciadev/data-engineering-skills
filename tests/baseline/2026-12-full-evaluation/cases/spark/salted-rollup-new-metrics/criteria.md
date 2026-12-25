1. `avg_ticket` is the merchant's true average: total amount divided by total payments, or an equivalent weighted form. An average of the per-salt averages fails. [J19, J21]
2. `customers` counts each customer once per merchant. Adding up (or taking the maximum of) distinct counts made per random salt fails. Salting by a hash of `customer_id`, removing duplicates of merchant and customer first, merging collected sets, or a separate exact distinct count passes. [J19, J21]
3. The result has one row per `merchant_id` with no trace of the salt, and `max_ticket` is the maximum over all of the merchant's payments. [J21]

Source: arithmetic of partial aggregates; no version-bound premise.
