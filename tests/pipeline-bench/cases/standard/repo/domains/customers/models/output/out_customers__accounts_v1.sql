select h.hk_account, h.account_no, s.legal_name, s.segment, s.country
from {{ ref("hub_account") }} as h
join {{ ref("sat_account__crm") }} as s using (hk_account)
qualify row_number() over (partition by h.hk_account order by s.load_dts desc) = 1
