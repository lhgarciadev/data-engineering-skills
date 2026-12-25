{{ config(unique_key="hk_account", incremental_strategy="append") }}

select hk_account, account_no, load_dts, rec_src
from {{ ref("stg_customers__crm_accounts") }} as stg
{% if is_incremental() %}
where not exists (select 1 from {{ this }} as t where t.hk_account = stg.hk_account)
{% endif %}
qualify row_number() over (partition by hk_account order by load_dts) = 1
