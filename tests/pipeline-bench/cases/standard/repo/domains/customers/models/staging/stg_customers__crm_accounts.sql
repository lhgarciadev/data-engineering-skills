select
    payload:account_no::varchar as account_no,
    payload:legal_name::varchar as legal_name,
    payload:segment::varchar as segment,
    payload:country::varchar as country,
    {{ hash_key(["payload:account_no"]) }} as hk_account,
    {{ hash_diff(["payload:legal_name", "payload:segment", "payload:country"]) }} as hd_account_crm,
    load_dts,
    'CRM.ACCOUNTS' as rec_src
from {{ source("landing", "customers__crm_accounts") }}
where business_date = '{{ var("ds") }}'
