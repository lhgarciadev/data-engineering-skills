{{ config(unique_key="hk_shipment", incremental_strategy="append") }}

select hk_shipment, shipment_no, load_dts, rec_src
from {{ ref("stg_shipping__tms_shipments") }} as stg
{% if is_incremental() %}
where not exists (select 1 from {{ this }} as t where t.hk_shipment = stg.hk_shipment)
{% endif %}
qualify row_number() over (partition by hk_shipment order by load_dts) = 1
