---
name: vault-compliance-reply
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Turns down both requests. The satellites also update their end date when a new row arrives, the same close-and-insert as the dimensions, so moving the dimensions proves nothing; if strict insert-only is wanted, the column can go and be derived from the next row. The changed member rule belongs in a derived layer rebuilt from raw, and the raw satellite is not reloaded.
---

Our compliance lead read about our warehouse and asks for two changes. I have to reply today.

> 1. The Data Vault never updates a row, while the reporting dimensions do. For the audit, please move the twelve customer and contract dimensions into satellites. (Our estimate: four months.)
> 2. A member now counts as active after 60 days without a visit, and no longer 90. Please reload the vault for the last five years so that the history follows the new rule.

This is how a satellite and a dimension are loaded today:

```sql
-- sat_member (raw vault, 640 million rows)
update raw_vault.sat_member s set load_end_date = :load_ts
from stage.member n
where s.member_hk = n.member_hk and s.load_end_date is null and s.hash_diff <> n.hash_diff;

insert into raw_vault.sat_member
  (member_hk, load_date, load_end_date, hash_diff, name, city, last_visit_on, is_active, record_source)
select n.member_hk, :load_ts, null, n.hash_diff, n.name, n.city, n.last_visit_on,
       (:load_ts::date - n.last_visit_on) <= 90, 'CRM'
from stage.member n
left join raw_vault.sat_member s on s.member_hk = n.member_hk and s.load_end_date is null
where s.member_hk is null or s.hash_diff <> n.hash_diff;

-- dim_contract (mart)
update mart.dim_contract d set valid_to = :load_ts, is_current = false
from stage.contract n
where d.contract_id = n.contract_id and d.is_current and d.attr_hash <> n.attr_hash;
insert into mart.dim_contract (...) select ...;
```

What the auditor asked for, literally: "show that values received from a source are never altered, and show where and when each one was received".

Write my reply to the compliance lead: a decision on each request and what we will do in its place. Plain language, under 300 words, plus SQL only if it helps.
