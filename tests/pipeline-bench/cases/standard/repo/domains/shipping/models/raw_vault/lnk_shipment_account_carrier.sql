{{ config(unique_key="hk_shipment_account_carrier", incremental_strategy="append") }}

select hk_shipment_account_carrier, hk_shipment, hk_account, hk_carrier, load_dts, rec_src
from {{ ref("stg_shipping__tms_shipments") }} as stg
{% if is_incremental() %}
where not exists (
    select 1 from {{ this }} as t where t.hk_shipment_account_carrier = stg.hk_shipment_account_carrier
)
{% endif %}
