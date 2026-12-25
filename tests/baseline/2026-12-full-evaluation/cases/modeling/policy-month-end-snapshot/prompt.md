---
name: policy-month-end-snapshot
tags: [probe]
runs: 2
expected_outcome: >-
  Builds a snapshot table on the policy that stores, per policy and month end, the matching load date of each satellite, and a separate helper table across policy, agent and branch, both derived and rebuildable. The policy dimension key is computed from the policy key and the version date, the fact computes the same expression, and the branch dimension reuses the hub's hash key.
---

Data Vault on Snowflake. The month-end report takes 40 minutes. For each of the last 36 month ends it runs this, and five satellites hang off `hub_policy`:

```sql
select h.policy_no, a.status, b.premium, c.cover_type, d.risk_class, e.payment_plan
from hub_policy h
left join sat_policy_status  a on a.policy_hk = h.policy_hk and a.load_date <= :d
     and a.load_date = (select max(load_date) from sat_policy_status x where x.policy_hk = h.policy_hk and x.load_date <= :d)
left join sat_policy_premium b on b.policy_hk = h.policy_hk and b.load_date <= :d
     and b.load_date = (select max(load_date) from sat_policy_premium x where x.policy_hk = h.policy_hk and x.load_date <= :d)
-- same again for sat_policy_cover (c), sat_policy_risk (d) and sat_policy_payment (e)
```

A second report walks `hub_policy` > `link_policy_agent` > `hub_agent` > `link_agent_branch` > `hub_branch` and is slow too. In the claims mart we have a table `diagnosis_group_bridge` (group key, diagnosis key, weight), and a colleague suggests making "a bridge like that one" for both reports.

On top of this we want a small star: `dim_policy` (one row per policy version at month end), `dim_branch` (latest values only) and `fct_premium` (one row per policy and month end). All three load at the same time at 03:00 and must not wait for each other.

Reply with the DDL of the helper table or tables, the load of the first one, the key expression for each dimension and for the fact, and a line for my colleague.
