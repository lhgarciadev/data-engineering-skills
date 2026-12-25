{{ config(unique_key="hk_carrier", incremental_strategy="append") }}

select hk_carrier, carrier_code, load_dts, rec_src
from {{ ref("stg_shipping__tms_shipments") }} as stg
{% if is_incremental() %}
where not exists (select 1 from {{ this }} as t where t.hk_carrier = stg.hk_carrier)
{% endif %}
qualify row_number() over (partition by hk_carrier order by load_dts) = 1
