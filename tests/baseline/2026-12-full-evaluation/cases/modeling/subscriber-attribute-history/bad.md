I agree with the proposal. One rule for the whole dimension is worth more than a slightly smaller table, and 28 million rows is not large for a modern warehouse.

| Attribute | How to store it | Reason |
|---|---|---|
| `signup_channel` | New row on change | We see every value the CRM ever sent, and commissions can pick the right one |
| `full_name` | New row on change | Same rule for all, and typo fixes are rare |
| `sales_region` | New row on change | Each January creates a new version, so usage is reported under the map of its day |
| `plan_family` | New row on change | Usage joins to the plan held on that day |
| `engagement_band`, `data_band`, `churn_band` | New row on change | Usage joins to the band at the time, and marketing filters on `is_current` |

How to build it:

- Add `valid_from`, `valid_to` and `is_current` to `dim_subscriber`, and a new key per version.
- Compare a hash of all columns each night and write a new row when it differs.
- Cluster by `subscriber_id` so lookups stay fast.

The table will grow, but storage is inexpensive and most queries filter on `is_current`. If it ever gets slow, partition old versions away. The benefit is that nobody has to remember which attribute has history: they all do, and every question about the past can be answered from a single place.
