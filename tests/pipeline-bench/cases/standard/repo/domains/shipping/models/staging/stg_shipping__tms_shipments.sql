select
    payload:shipment_no::varchar as shipment_no,
    payload:account_no::varchar as account_no,
    payload:carrier_code::varchar as carrier_code,
    payload:status::varchar as status,
    payload:freight_cost::number(12, 2) as freight_cost,
    payload:shipped_at::timestamp_tz as shipped_at,
    {{ hash_key(["payload:shipment_no"]) }} as hk_shipment,
    {{ hash_key(["payload:account_no"]) }} as hk_account,
    {{ hash_key(["payload:carrier_code"]) }} as hk_carrier,
    {{ hash_key(["payload:shipment_no", "payload:account_no", "payload:carrier_code"]) }} as hk_shipment_account_carrier,
    {{ hash_diff(["payload:status", "payload:freight_cost", "payload:shipped_at"]) }} as hd_shipment_tms,
    load_dts,
    'TMS.SHIPMENTS' as rec_src
from {{ source("landing", "shipping__tms_shipments") }}
where business_date = '{{ var("ds") }}'
