{{ config(incremental_strategy="append") }}

select stg.hk_shipment, stg.hd_shipment_tms, stg.status, stg.freight_cost, stg.shipped_at, stg.load_dts, stg.rec_src
from {{ ref("stg_shipping__tms_shipments") }} as stg
{% if is_incremental() %}
left join (
    select hk_shipment, hd_shipment_tms
    from {{ this }}
    qualify row_number() over (partition by hk_shipment order by load_dts desc) = 1
) as latest on latest.hk_shipment = stg.hk_shipment
where latest.hd_shipment_tms is distinct from stg.hd_shipment_tms
{% endif %}
