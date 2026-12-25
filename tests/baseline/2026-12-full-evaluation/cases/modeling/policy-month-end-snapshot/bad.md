Your colleague's idea works well here: we already know the pattern from the claims mart, so I use it for both reports.

```sql
create table policy_bridge (
    policy_group_key  number identity primary key,
    policy_hk         varchar(32) not null,
    agent_hk          varchar(32),
    branch_hk         varchar(32),
    status            varchar,
    premium           number(14,2),
    cover_type        varchar,
    risk_class        varchar,
    payment_plan      varchar,
    weight            number(5,4) default 1
);

insert into policy_bridge (policy_hk, agent_hk, branch_hk, status, premium, cover_type, risk_class, payment_plan)
select h.policy_hk, la.agent_hk, lb.branch_hk, a.status, b.premium, c.cover_type, d.risk_class, e.payment_plan
from hub_policy h
left join link_policy_agent  la on la.policy_hk = h.policy_hk
left join link_agent_branch  lb on lb.agent_hk = la.agent_hk
left join sat_policy_status  a on a.policy_hk = h.policy_hk and a.load_end_date is null
left join sat_policy_premium b on b.policy_hk = h.policy_hk and b.load_end_date is null
left join sat_policy_cover   c on c.policy_hk = h.policy_hk and c.load_end_date is null
left join sat_policy_risk    d on d.policy_hk = h.policy_hk and d.load_end_date is null
left join sat_policy_payment e on e.policy_hk = h.policy_hk and e.load_end_date is null;
```

The table becomes part of the vault, so back it up and keep its history for the audit like the other tables. When a policy has two agents, set `weight` to 0.5.

Keys of the star:

- `dim_policy.policy_key`: `number identity`
- `dim_branch.branch_key`: `number identity`
- `fct_premium.policy_key` and `branch_key`: looked up from the dimensions by `policy_no` and `branch_code`, right after they are loaded

For your colleague: good call, one kind of bridge for the whole warehouse keeps things consistent.
