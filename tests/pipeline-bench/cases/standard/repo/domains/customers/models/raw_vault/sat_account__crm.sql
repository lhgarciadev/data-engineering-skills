{{ config(incremental_strategy="append") }}

select stg.hk_account, stg.hd_account_crm, stg.legal_name, stg.segment, stg.country, stg.load_dts, stg.rec_src
from {{ ref("stg_customers__crm_accounts") }} as stg
{% if is_incremental() %}
left join (
    select hk_account, hd_account_crm
    from {{ this }}
    qualify row_number() over (partition by hk_account order by load_dts desc) = 1
) as latest on latest.hk_account = stg.hk_account
where latest.hd_account_crm is distinct from stg.hd_account_crm
{% endif %}
